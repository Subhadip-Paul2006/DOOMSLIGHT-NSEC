"""Offline synthetic VRE stage tests, never camera or user evidence."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import sha3_512, sha256
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest
from doomslight_nsec import (
    EngineRegistry,
    ExecutionContext,
    Orchestrator,
    RegistrationError,
    ResultEnvelope,
    Settings,
    bounded_tools,
)
from doomslight_nsec import ExecutionStatus as Status
from doomslight_nsec.engines import cctv_frame_integrity as vre
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from doomslight_nsec.forensic_contracts import (
    ClaimType,
    EvidenceDescriptor,
    OriginalStreamProvider,
    ReadCursor,
)
from doomslight_nsec.temporal_handoff import ExtractedContainerTimestamps, TemporalField
from pydantic import ValidationError


def media(pts: tuple[int, ...] = (0, 40, 80, 160)) -> bytes:
    def element(tag: str, body: bytes) -> bytes:
        return bytes.fromhex(tag) + (len(body) | 0x4000).to_bytes(2, "big") + body

    header = element(
        "1a45dfa3",
        element("4282", b"matroska")
        + element("4287", b"\x04")
        + element("4285", b"\x02"),
    )
    info = element(
        "1549a966",
        element("2ad7b1", (1000000).to_bytes(3, "big"))
        + element("4d80", b"fixture")
        + element("5741", b"fixture"),
    )
    video = element(
        "e0",
        element("b0", b"\x02") + element("ba", b"\x02") + element("2eb524", b"I420"),
    )
    track = (
        element("d7", b"\x01")
        + element("73c5", b"\x01")
        + element("83", b"\x01")
        + element("86", b"V_UNCOMPRESSED")
        + element("23e383", (40000000).to_bytes(4, "big"))
        + video
    )
    tracks = element("1654ae6b", element("ae", track))
    frames = b"".join(
        element(
            "a3",
            b"\x81" + value.to_bytes(2, "big") + b"\x80" + b"\x10" * 4 + b"\x80" * 2,
        )
        for value in pts
    )
    cluster = element("1f43b675", element("e7", b"\x00") + frames)
    return header + element("18538067", info + tracks + cluster)


def register(
    settings: Settings,
) -> tuple[custody.EvidenceCustodyEngine, EvidenceDescriptor]:
    provider = custody.EvidenceCustodyEngine(settings)
    data = media()
    original = provider.register_original(
        custody.IntakeRequest(
            case_id="synthetic",
            evidence_id="original",
            media_type="video/x-matroska",
            collector_id="test",
            acquisition_method="fixture",
            exhibit_label="synthetic",
            source_description="generated",
            party="lab",
            declared_size=len(data),
            idempotency_key="intake",
        ),
        io.BytesIO(data),
    )
    return provider, original.evidence


def test_independent_verified_cursors(tmp_path: Path) -> None:
    provider, evidence = register(Settings.for_offline_tests(tmp_path))
    with provider.open_reader(evidence) as one, provider.open_reader(evidence) as two:
        assert one.read(14) == media()[:14]
        assert two.read(3) == media()[:3]
        assert one.read(5) == media()[14:19]
        assert getattr(one, "writable", lambda: False)() is False
    assert provider.read_verified(evidence) == media()
    with (
        pytest.raises(custody.IntegrityFailure),
        provider.open_reader(evidence.model_copy(update={"sha3_512": "0" * 128})),
    ):
        pytest.fail("forged descriptor was accepted")


def probe(pts: tuple[Any, ...] = (0, 40, 80, 160), stream: int = 0) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    for i, value in enumerate(pts):
        entries.extend(
            [
                {
                    "type": "packet",
                    "stream_index": stream,
                    "pts": value,
                    "dts": i * 40,
                    "pos": str(i * 7),
                    "size": "6",
                    "flags": "K__",
                    "data_hash": "SHA256:"
                    + sha256(b"\x10" * 4 + b"\x80" * 2).hexdigest(),
                },
                {
                    "type": "frame",
                    "stream_index": stream,
                    "media_type": "video",
                    "pts": value,
                    "pkt_dts": i * 40,
                    "duration": 40,
                    "pkt_pos": str(i * 7),
                    "pkt_size": "6",
                    "pict_type": "I",
                    "key_frame": 1,
                    "repeat_pict": 0,
                },
            ]
        )
    return {
        "program_version": {"version": "synthetic-1"},
        "format": {"format_name": "matroska,webm"},
        "streams": [
            {
                "index": stream,
                "codec_type": "video",
                "codec_name": "rawvideo",
                "time_base": "1/1000",
            }
        ],
        "packets_and_frames": entries,
    }


class Lab:
    def __init__(self, tmp: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.scratch = tmp / "scratch with spaces"
        self.scratch.mkdir()
        self.executable = tmp / ("ffprobe.exe" if os.name == "nt" else "ffprobe")
        self.executable.touch(mode=0o700)
        self.settings = Settings.for_offline_tests(tmp).model_copy(
            update={"ffprobe_binary": str(self.executable)}
        )
        self.ctx = ExecutionContext(
            device="cpu",
            run_id="run",
            case_id="synthetic",
            seed=0,
            temp_dir=self.scratch,
        )
        self.provider, self.evidence = register(self.settings)
        self.reader: OriginalStreamProvider = self.provider
        self.profile: vre.CctvProfile | None = self.approval()
        self.metadata: ExtractedContainerTimestamps | None = None
        self.doc = probe()
        self.raw: bytes | None = None
        self.runner = Mock(side_effect=self.stub)
        monkeypatch.setattr(bounded_tools, "run_tool", self.runner)
        self.gate = Mock(wraps=self.provider.run)
        monkeypatch.setattr(self.provider, "run", self.gate)
        self.path: Path | None = None

    def approval(self) -> vre.CctvProfile:
        return vre.CctvProfile(
            enabled=True,
            cctv_profile_eligible=True,
            case_id=self.ctx.case_id,
            evidence_id=self.evidence.evidence_id,
            analysis_run_id=self.ctx.run_id,
            sha256=self.evidence.sha256,
            categories=("ACQUISITION", "CAPTURE_DEVICE"),
        )

    def stub(
        self,
        exe: Path,
        args: tuple[str, ...],
        data: bytes | None,
        *,
        timeout: float,
        reject_stderr: bool,
    ) -> bytes:
        assert (
            exe == self.executable
            and data is None
            and 0 < timeout <= 10
            and reject_stderr
        )
        assert args[args.index("-protocol_whitelist") + 1] == "file"
        assert args[args.index("-f") + 1] == "matroska"
        assert args[args.index("-codec_whitelist") + 1] == "rawvideo"
        assert (
            "-show_frames" in args
            and "-show_packets" in args
            and "-show_streams" in args
        )
        assert not any("genpts" in token or "discardcorrupt" in token for token in args)
        self.path = Path(args[-1])
        assert (
            self.path.is_relative_to(self.scratch) and self.path.read_bytes() == media()
        )
        return self.raw if self.raw is not None else json.dumps(self.doc).encode()

    def run(self) -> ResultEnvelope:
        registry = EngineRegistry()
        owner = vre.VreFrameStage(
            self.reader, self.settings, profile=self.profile, metadata=self.metadata
        )
        registry.register(owner)
        registry.register(self.provider)
        with pytest.raises(RegistrationError):
            registry.register(owner)
        assert registry.lookup_by_engine_id("vre") is owner
        pipeline = Orchestrator(
            registry, execution_policy=self.settings.execution_policy
        )
        self.gate.reset_mock()
        results = pipeline.run_many(("rank_04", "rank_01"), self.evidence, self.ctx)
        if results[0].status != Status.OK:
            assert (
                len(results) == 1 and not self.gate.called and not results[0].findings
            )
        else:
            assert len(results) == 2 and self.gate.called
        if self.scratch.is_dir():
            assert not list(self.scratch.iterdir())
        return results[0]

    def failure(self, code: str) -> ResultEnvelope:
        result = self.run()
        assert result.errors and result.errors[0].code == code, result
        assert not result.errors[0].retryable
        assert str(self.scratch) not in result.model_dump_json()
        return result

    def report(self) -> vre.FrameReport:
        result = self.run()
        assert result.status == Status.OK, result
        (finding,) = result.findings
        assert (
            finding.confidence is None
            and finding.provenance_sha256 == self.evidence.sha256
        )
        return vre.FrameReport.model_validate(finding.payload["report"])


@pytest.fixture
def lab(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Lab:
    return Lab(tmp_path, monkeypatch)


def test_verified_timeline_and_determinism(
    lab: Lab, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = lab.report()
    monkeypatch.setenv("TZ", "Asia/Kolkata")
    monkeypatch.setattr("time.time", lambda: 0)
    again = lab.report()
    assert first.deterministic_canonical_json() == again.deterministic_canonical_json()
    assert (
        first.analysis_run_id == lab.ctx.run_id
        and first.evidence_id == lab.evidence.evidence_id
    )
    assert (
        first.source_hash_sha256 == lab.evidence.sha256
        and first.source_hash_sha3_512 == lab.evidence.sha3_512
    )
    assert first.clock == "MEDIA_RELATIVE" and first.integrity == ClaimType.OBSERVED
    assert (
        first.frames[2].pts == 80
        and first.frames[2].pkt_dts == 80
        and first.frames[2].pkt_size == 6
    )
    assert first.tool_version == "synthetic-1"
    assert (
        lab.path
        and not lab.path.exists()
        and lab.provider.read_verified(lab.evidence) == media()
    )
    with pytest.raises(ValidationError):
        first.frames[0].pts = 9  # type: ignore[misc]
    obj = first.model_dump(mode="json")
    obj["timelines"][0]["gaps"] = []
    with pytest.raises(ValidationError):
        vre.FrameReport.model_validate(obj)


def test_true_gap_and_repeated_packets_never_pixels(lab: Lab) -> None:
    (only,) = lab.report().timelines
    (gap,) = only.gaps
    assert (
        gap.reason == "MISSING_FRAME_CANDIDATE" and gap.claim_type == ClaimType.INFERRED
    )
    assert (
        gap.previous,
        gap.current,
        gap.start_tick,
        gap.end_tick,
        gap.baseline_ticks,
    ) == (2, 3, 120, 160, 40)
    assert only.repeated_packet_payload == ((0, 1), (0, 2), (0, 3))
    assert not only.repeated_pts and only.visual_identity == "UNAVAILABLE"
    assert only.frame_status == ("FRAME_STATUS_UNKNOWN",) * 4


def test_multistream_order_and_ticks(lab: Lab) -> None:
    other = probe((-1, 3, 4, 5), 9)
    other["streams"][0]["time_base"] = "1001/30000"
    lab.doc["streams"].extend(other["streams"])
    lab.doc["packets_and_frames"].extend(other["packets_and_frames"])
    report = lab.report()
    a, b = report.timelines
    assert (a.stream_index, b.stream_index) == (0, 9)
    assert report.streams[1].time_base == "1001/30000"
    assert b.probe_order == (4, 5, 6, 7) and report.frames[4].pts == -1
    assert b.repeated_packet_payload == ((4, 5), (4, 6), (4, 7))
    assert not b.repeated_pts


@pytest.mark.parametrize("missing", ["ABSENT", None, "N/A", "NOPTS"])
def test_missing_pts(lab: Lab, missing: object) -> None:
    frame = lab.doc["packets_and_frames"][3]
    if missing == "ABSENT":
        del frame["pts"]
    else:
        frame["pts"] = missing
    report = lab.report()
    assert report.frames[1].pts == missing and not report.timelines[0].gaps
    assert (
        "PTS_UNAVAILABLE" in report.timelines[0].limitations
        and report.timelines[0].presentation_order is None
    )


def test_reordering_never_a_reset(lab: Lab) -> None:
    lab.doc = probe((-40, 40, 0, 80))
    lab.doc["packets_and_frames"][5].update(
        pict_type="B", pkt_dts=-7, coded_picture_number=1
    )
    report = lab.report()
    timeline = report.timelines[0]
    assert timeline.presentation_order == (0, 2, 1, 3) and timeline.probe_order == (
        0,
        1,
        2,
        3,
    )
    assert not timeline.gaps and "PTS_REORDER_OR_DISCONTINUITY" in timeline.limitations
    assert report.frames[2].pkt_dts == -7 and report.frames[2].coded_picture_number == 1


def test_variable_cadence_and_fallback(lab: Lab) -> None:
    lab.doc = probe((0, 10, 37, 97))
    for frame, duration in zip(
        lab.doc["packets_and_frames"][1::2], (10, 27, 60, 15), strict=True
    ):
        del frame["duration"]
        frame["pkt_duration"] = duration
    assert not lab.report().timelines[0].gaps
    del lab.doc["packets_and_frames"][1]["pkt_duration"]
    status = lab.report().timelines[0]
    assert "DURATION_UNAVAILABLE" in status.limitations and not status.gaps


@pytest.mark.parametrize(
    ("pts", "reason"),
    [
        ((0, 80), "INSUFFICIENT_CADENCE"),
        ((0, 40, 80, 500), "TIMESTAMP_DISCONTINUITY"),
        ((0, 40, 80, 159), "TIMESTAMP_DISCONTINUITY"),
        ((0, 40, 80, 90), "OVERLAPPING_DURATION"),
    ],
)
def test_ambiguous_delta(lab: Lab, pts: tuple[int, ...], reason: str) -> None:
    lab.doc = probe(pts)
    assert lab.report().timelines[0].gaps[0].reason == reason


def test_pts_without_packet_identity(lab: Lab) -> None:
    lab.doc = probe((0, 40, 40, 80))
    for packet in lab.doc["packets_and_frames"][::2]:
        del packet["data_hash"]
    timeline = lab.report().timelines[0]
    assert (
        timeline.repeated_pts == ((1, 2),) and timeline.visual_identity == "UNAVAILABLE"
    )
    assert not timeline.repeated_packet_payload and not timeline.gaps


def test_individual_decode_evidence(lab: Lab) -> None:
    rows = lab.doc["packets_and_frames"]
    rows[1].update(decode_error_flags=1, decode_failed=True)
    rows[3].update(decode_error_flags=4)
    rows[5].update(decode_error_flags=0)
    report = lab.report()
    assert (
        report.frames[0].decode_error_flags == 1
        and report.frames[1].decode_error_flags == 4
    )
    assert report.timelines[0].frame_status == (
        "UNDECODABLE_FRAME",
        "FRAME_STATUS_UNKNOWN",
        "NO_ERROR_REPORTED",
        "FRAME_STATUS_UNKNOWN",
    )
    assert not report.timelines[0].gaps


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"{}",
        b"[",
        b"null",
        b"\xff",
        b'{"streams":[],"streams":[]}',
        b"[" * 1500,
        json.dumps(probe()).encode()[:-5],
    ],
)
def test_corrupt_json(lab: Lab, raw: bytes) -> None:
    lab.raw = raw
    detail = lab.failure("INVALID_PROBE_DATA").errors[0].details
    assert detail["byte_integrity"] == "VERIFIED"
    assert detail["raw_output_sha256"] == sha256(raw).hexdigest()
    assert detail["tool_version"] is None


@pytest.mark.parametrize(
    ("record", "key", "value"),
    [
        ("stream", "time_base", "0/1"),
        ("stream", "time_base", "1/0"),
        ("stream", "nb_frames", 3),
        ("frame", "pts", True),
        ("frame", "pts", 1.0),
        ("frame", "pts", -(2**63)),
        ("frame", "pkt_pos", len(media())),
        ("frame", "duration", -1),
        ("frame", "pkt_duration", 20),
        ("frame", "stream_index", 77),
        ("packet", "data_hash", "md5:bad"),
        ("packet", "size", 0),
        ("packet", "pos", -1),
    ],
)
def test_invalid_numeric_or_binding(
    lab: Lab, record: str, key: str, value: object
) -> None:
    objects = {
        "stream": lab.doc["streams"][0],
        "packet": lab.doc["packets_and_frames"][0],
        "frame": lab.doc["packets_and_frames"][1],
    }
    objects[record][key] = value
    lab.failure("INVALID_PROBE_DATA")


def test_no_success_on_empty_or_incomplete_observations(lab: Lab) -> None:
    del lab.doc["streams"][0]["time_base"]
    lab.failure("INVALID_PROBE_DATA")
    lab.doc = probe()
    lab.doc["packets_and_frames"].pop()
    lab.failure("INVALID_PROBE_DATA")
    lab.doc = probe(())
    lab.failure("INVALID_PROBE_DATA")
    lab.doc = probe()
    lab.doc["streams"][0]["codec_name"] = "unknown"
    assert lab.failure("UNSUPPORTED_MEDIA").status == Status.UNSUPPORTED


class Source:
    def __init__(self, data: bytes, *, broken: bool = False) -> None:
        self.data = data
        self.broken = broken
        self.calls: list[int] = []

    @contextmanager
    def open_reader(self, evidence: EvidenceDescriptor) -> Iterator[ReadCursor]:
        lab_source = self

        class Cursor:
            def read(self, count: int) -> bytes:
                lab_source.calls.append(count)
                if lab_source.broken:
                    raise OSError("private local path")
                return stream.read(count)

        with io.BytesIO(self.data) as stream:
            yield Cursor()


def replace_source(lab: Lab, data: bytes) -> Source:
    source = Source(data)
    lab.reader = source
    digest = sha256(data).hexdigest()
    lab.evidence = lab.evidence.model_copy(
        update={
            "byte_size": len(data),
            "sha256": digest,
            "storage_uri": "urn:sha256:" + digest,
            "sha3_512": sha3_512(data).hexdigest(),
        }
    )
    lab.profile = lab.approval()
    return source


@pytest.mark.parametrize(
    "fault", ["sha256", "sha3_512", "short", "extra", "io", "late"]
)
def test_integrity_halts_before_probe_and_downstream(lab: Lab, fault: str) -> None:
    source = replace_source(lab, media() + b"x" * 150000)
    if fault == "sha256":
        lab.evidence = lab.evidence.model_copy(
            update={"sha256": "f" * 64, "storage_uri": "urn:sha256:" + "f" * 64}
        )
    elif fault == "sha3_512":
        lab.evidence = lab.evidence.model_copy(update={"sha3_512": "c" * 128})
    elif fault == "short":
        source.data = source.data[:-1]
    elif fault == "extra":
        source.data += b"x"
    elif fault == "late":
        source.data = source.data[:-1] + b"y"
    else:
        source.broken = True
    lab.profile = lab.approval()
    result = lab.failure("INTEGRITY_FAILURE")
    assert (
        result.status == Status.INTEGRITY_FAILURE
        and result.input_sha256 == lab.evidence.sha256
    )
    assert result.errors[0].details["expected_sha3_512"] == lab.evidence.sha3_512
    assert result.errors[0].details["byte_integrity"] == "FAILED"
    assert source.calls and max(source.calls) <= 65536 and not lab.runner.called
    if fault in ("sha256", "sha3_512", "late"):
        assert sum(source.calls) == lab.evidence.byte_size + 1
    assert "private" not in result.model_dump_json()


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (media()[:-3], "INVALID_PROBE_DATA"),
        (media() + b"x", "INVALID_PROBE_DATA"),
        (b"\x1a\x45\xdf\xa3\x00", "INVALID_PROBE_DATA"),
        (b"#EXTM3U\nhttp://invalid/", "UNSUPPORTED_MEDIA"),
        (b"not video", "UNSUPPORTED_MEDIA"),
    ],
)
def test_malformed_truncated_or_unsupported(
    lab: Lab, data: bytes, expected: str
) -> None:
    replace_source(lab, data)
    lab.failure(expected)
    lab.runner.assert_not_called()


def test_exact_frame_cap(lab: Lab) -> None:
    # This synthetic projection checks the parser limit, not packet offsets.
    lab.doc = probe(tuple(range(256)))
    for record in lab.doc["packets_and_frames"]:
        record.pop("pos" if record["type"] == "packet" else "pkt_pos")
    report = lab.report()
    assert len(report.frames) == len(report.packets) == 256
    assert report.frames[-1].pts == 255 and report.timelines[0].probe_order[-1] == 255


def test_byte_and_probe_caps(lab: Lab) -> None:
    source = replace_source(lab, b"x" * (1024 * 1024 + 1))
    lab.failure("LIMIT_EXCEEDED")
    assert not source.calls
    lab.runner.assert_not_called()
    replace_source(lab, media())
    lab.raw = b"x" * (bounded_tools.STDOUT_CAP + 1)
    lab.failure("LIMIT_EXCEEDED")
    lab.raw = None
    lab.doc = probe(tuple(range(257)))
    lab.failure("LIMIT_EXCEEDED")
    lab.doc = probe()
    lab.doc["streams"] *= 9
    lab.failure("LIMIT_EXCEEDED")


def test_refuse_redirected_inputs_before_access(lab: Lab) -> None:
    original = lab.evidence
    source = Source(media())
    lab.reader = source
    for uri in (
        "https://invalid/",
        "file:///not-allowed",
        "pipe:0",
        r"\\invalid\share",
    ):
        lab.evidence = original.model_copy(update={"storage_uri": uri})
        lab.failure("INTEGRITY_FAILURE")
    lab.evidence = original
    lab.ctx = lab.ctx.model_copy(update={"temp_dir": Path("//invalid/share")})
    lab.failure("SCRATCH_UNAVAILABLE")
    assert not source.calls and not lab.runner.called


def test_profile_gate(lab: Lab) -> None:
    saved = lab.approval()
    lab.profile = None
    unavailable = lab.failure("PROFILE_UNAVAILABLE")
    assert unavailable.status == Status.ABSTAINED
    assert unavailable.errors[0].details["byte_integrity"] == "NOT_ATTEMPTED"
    for change in (
        {"enabled": False},
        {"cctv_profile_eligible": False},
        {"categories": ("OVERLAY", "OVERLAY")},
    ):
        lab.profile = saved.model_copy(update=change)
        lab.failure("PROFILE_INELIGIBLE")
    lab.profile = saved.model_copy(update={"analysis_run_id": "different"})
    lab.failure("INTEGRITY_FAILURE")
    lab.runner.assert_not_called()


def test_container_handoff_is_relative_and_bound(lab: Lab) -> None:
    field = TemporalField(
        tool="ffprobe",
        tool_version="lab",
        raw_sha256="b" * 64,
        name="time_base",
        source="STREAM",
        source_key="time_base",
        stream_index=0,
        raw_value="2/2000",
        available=True,
        reason=None,
        conflicting=False,
        claim_type=ClaimType.OBSERVED,
        trust="TOOL_REPORTED",
    )
    record = ExtractedContainerTimestamps(
        case_id=lab.evidence.case_id,
        evidence_id=lab.evidence.evidence_id,
        sha256=lab.evidence.sha256,
        sha3_512=lab.evidence.sha3_512,
        run_id=lab.ctx.run_id,
        config_digest=lab.ctx.config_digest(),
        envelope_sha256="c" * 64,
        fields=(field,),
    )
    lab.metadata = record
    assert lab.report().metadata_envelope_sha256 == "c" * 64
    lab.metadata = record.model_copy(
        update={"fields": (field.model_copy(update={"raw_value": "1/30"}),)}
    )
    detail = lab.failure("INVALID_PROBE_DATA").errors[0].details
    assert detail["byte_integrity"] == "VERIFIED"
    assert detail["tool_version"] == "synthetic-1"
    lab.runner.reset_mock()
    lab.metadata = record.model_copy(update={"run_id": "other"})
    lab.failure("INTEGRITY_FAILURE")
    lab.runner.assert_not_called()


def test_tool_location_failures(lab: Lab) -> None:
    for name, expected in [
        (None, "TOOL_UNAVAILABLE"),
        ("https://bad/ffprobe", "TOOL_UNAVAILABLE"),
        (str(lab.scratch / lab.executable.name), "TOOL_NOT_FOUND"),
    ]:
        lab.settings = lab.settings.model_copy(update={"ffprobe_binary": name})
        lab.failure(expected)
    lab.runner.assert_not_called()


@pytest.mark.parametrize(
    ("reason", "code"),
    [
        ("PERMISSION_DENIED", "PERMISSION_DENIED"),
        ("TIMEOUT", "TIMEOUT"),
        ("TOOL_ERROR", "PROBE_FAILED"),
        ("OUTPUT_LIMIT", "OUTPUT_LIMIT"),
        ("DIAGNOSTIC", "PROBE_DIAGNOSTIC"),
    ],
)
def test_whole_probe_errors_are_not_frames(lab: Lab, reason: str, code: str) -> None:
    lab.runner.side_effect = bounded_tools.ToolError(bounded_tools.Failure(reason))
    result = lab.failure(code)
    detail = result.errors[0].details
    assert detail["byte_integrity"] == "VERIFIED"
    assert detail["expected_byte_size"] == len(media())
    assert detail["expected_sha3_512"] == sha3_512(media()).hexdigest()
    assert result.input_sha256 == sha256(media()).hexdigest()
    assert (detail["stage_id"], detail["tool"]) == ("dvr_bitstream_parser", "ffprobe")
    assert detail["raw_output_sha256"] is None and detail["tool_version"] is None
    assert lab.provider.read_verified(lab.evidence) == media()


@pytest.mark.parametrize(
    ("program", "reason"),
    [
        ("import sys;sys.exit(5)", "TOOL_ERROR"),
        ("import time;time.sleep(15)", "TIMEOUT"),
        ("import sys;sys.stdout.buffer.write(b'x'*500000)", "OUTPUT_LIMIT"),
        ("import sys;sys.stderr.buffer.write(b'x'*20000)", "OUTPUT_LIMIT"),
        ("import sys;print('{}');print('truncated',file=sys.stderr)", "DIAGNOSTIC"),
    ],
)
def test_devnull_process_limits(
    monkeypatch: pytest.MonkeyPatch, program: str, reason: str
) -> None:
    popen = subprocess.Popen
    children = []

    def capture(*args: Any, **kwargs: Any) -> Any:
        assert kwargs["shell"] is False and kwargs["stdin"] == subprocess.DEVNULL
        assert set(kwargs["env"]) <= {"SystemRoot", "LC_ALL"}
        child = popen(*args, **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(subprocess, "Popen", capture)
    with pytest.raises(bounded_tools.ToolError) as caught:
        bounded_tools.run_tool(
            Path(sys.executable),
            ("-I", "-B", "-S", "-c", program),
            None,
            timeout=0.3 if reason == "TIMEOUT" else 5,
            reject_stderr=True,
        )
    assert caught.value.reason.value == reason and len(children) == 1
    child = children[0]
    assert child.stdout is not None and child.stderr is not None
    assert child.poll() is not None and child.stdout.closed and child.stderr.closed


def test_os_permission_denied(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        subprocess, "Popen", Mock(side_effect=PermissionError("private"))
    )
    with pytest.raises(bounded_tools.ToolError) as caught:
        bounded_tools.run_tool(Path(sys.executable), (), None, timeout=2)
    assert (
        caught.value.reason == bounded_tools.Failure.PERMISSION_DENIED
        and "private" not in str(caught.value)
    )


def test_elapsed_budget_stops_parse(lab: Lab, monkeypatch: pytest.MonkeyPatch) -> None:
    now = [0.0]
    monkeypatch.setattr(vre, "monotonic", lambda: now[0])

    def slow(*args: Any, **kwargs: Any) -> bytes:
        now[0] = 11.0
        return b"{}"

    lab.runner.side_effect = slow
    assert lab.failure("TIMEOUT").errors[0].details["byte_integrity"] == "VERIFIED"


def test_timeout_before_full_read_is_not_verified(
    lab: Lab, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = replace_source(lab, media() + b"x" * 70000)
    monkeypatch.setattr(vre, "monotonic", lambda: 11.0 if source.calls else 0.0)
    result = lab.failure("TIMEOUT")
    assert result.errors[0].details["byte_integrity"] == "INCOMPLETE"
    assert source.calls == [65536]
    lab.runner.assert_not_called()


def native_smoke(tmp_path: Path, executable: Path) -> None:
    """Explicit opt-in; caller supplies an installed absolute trusted tool, no PATH lookup."""
    settings = Settings.for_offline_tests(tmp_path).model_copy(
        update={"ffprobe_binary": str(executable)}
    )
    owner, evidence = register(settings)
    ctx = ExecutionContext(
        case_id=evidence.case_id,
        run_id="smoke",
        seed=0,
        device="cpu",
        temp_dir=tmp_path,
    )
    profile = vre.CctvProfile(
        enabled=True,
        cctv_profile_eligible=True,
        categories=("ACQUISITION", "CAPTURE_DEVICE"),
        case_id=ctx.case_id,
        evidence_id=evidence.evidence_id,
        analysis_run_id=ctx.run_id,
        sha256=evidence.sha256,
    )
    registry = EngineRegistry()
    registry.register(vre.VreFrameStage(owner, settings, profile=profile))
    runner = Orchestrator(registry)
    result = runner.run("rank_04", evidence, ctx)
    assert result.status == Status.OK, result
    report = vre.FrameReport.model_validate(result.findings[0].payload["report"])
    assert [f.pts for f in report.frames] == [0, 40, 80, 160]
    assert report.streams[0].time_base == "1/1000"
    assert report.timelines[0].gaps[0].reason == "MISSING_FRAME_CANDIDATE"
    assert report.timelines[0].repeated_packet_payload == ((0, 1), (0, 2), (0, 3))
    assert (
        report.timelines[0].visual_identity == "UNAVAILABLE"
        and not report.timelines[0].repeated_pts
    )
    assert (
        runner.run("rank_04", evidence, ctx) == result
        and owner.read_verified(evidence) == media()
    )
    assert not list(tmp_path.glob("vre-*"))
    print(
        "native",
        report.tool_version,
        report.frames[0].model_dump(),
        report.timelines[0].frame_status,
    )

    # Confirm actual tool diagnostics and direct-child budgets, not just runner mocks.
    path = tmp_path / "synthetic probe.mkv"
    try:
        for data, seconds, expected in (
            (media(), 0.000001, {"TIMEOUT"}),
            (media(tuple(range(650))), 5.0, {"OUTPUT_LIMIT"}),
            (
                media().replace(b"\xb0@\x01\x02", b"\xb0@\x01\x03"),
                5.0,
                {"DIAGNOSTIC", "TOOL_ERROR"},
            ),
        ):
            path.write_bytes(data)
            try:
                bounded_tools.run_tool(
                    executable,
                    (*vre._ARGS, str(path)),
                    None,
                    timeout=seconds,
                    reject_stderr=True,
                )
            except bounded_tools.ToolError as exc:
                assert exc.reason.value in expected, exc.reason
                print("negative native", exc.reason.value)
            else:
                raise AssertionError(
                    "native probe unexpectedly accepted the adverse case"
                )
    finally:
        path.unlink(missing_ok=True)


def test_overlap_interval_is_chronological(lab: Lab) -> None:
    lab.doc = probe((0, 40, 80, 90))
    (gap,) = lab.report().timelines[0].gaps
    assert gap.reason == "OVERLAPPING_DURATION" and (gap.start_tick, gap.end_tick) == (
        90,
        120,
    )


@pytest.mark.parametrize("fault", ["short", "extra", "io"])
def test_integrity_outweighs_elapsed_time(
    lab: Lab, monkeypatch: pytest.MonkeyPatch, fault: str
) -> None:
    now = [0.0]
    monkeypatch.setattr(vre, "monotonic", lambda: now[0])

    class LateSource:
        @contextmanager
        def open_reader(self, evidence: EvidenceDescriptor) -> Iterator[ReadCursor]:
            yield self

        def read(self, count: int) -> bytes:
            if fault == "extra" and count > 1:
                return media()
            now[0] = 12.0
            if fault == "io":
                raise OSError
            return b"x" if fault == "extra" else b""

    lab.reader = LateSource()
    lab.failure("INTEGRITY_FAILURE")
    lab.runner.assert_not_called()
