"""CMMS read-only adapter contract tests: synthetic inputs, never installed media tools."""

from __future__ import annotations

import io
import json
import os
import struct
import subprocess
import sys
import threading
import time
import wave
from hashlib import sha3_512, sha256
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest
from doomslight_nsec import (
    EngineRegistry,
    ExecutionContext,
    ExecutionStatus,
    Orchestrator,
    RankId,
    RegistrationError,
    ResultEnvelope,
    Settings,
)
from doomslight_nsec.engines import container_provenance_graph as cmms
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from doomslight_nsec.engines._cmms import process
from doomslight_nsec.forensic_contracts import ClaimType
from pydantic import ValidationError

EXIF = cmms.Tool.EXIFTOOL
FF = cmms.Tool.FFPROBE
BOTH = (EXIF, FF)
R = cmms.Reason
MP4 = struct.pack(">I4s4sI4s", 20, b"ftyp", b"isom", 0, b"mp42") + struct.pack(
    ">I4s", 8, b"moov"
)
# Header with little-endian TIFF IFD0, tag 0x010f = Make, inline ASCII.
TIFF = (
    b"II*\x00\x08\x00\x00\x00\x01\x00\x0f\x01\x02\x00\x04\x00\x00\x00Lab\x00" + bytes(4)
)
JPEG = (
    b"\xff\xd8\xff\xe1"
    + struct.pack(">H", 8 + len(TIFF))
    + b"Exif\x00\x00"
    + TIFF
    + b"\xff\xd9"
)
LABEL = "synthetic lab & (unit) ; $x.mp4"
SCRIPT_LIKE = '<sample attr="$x">; | & (literal)</sample>'
EXIF_RECORD = {
    "SourceFile": "-",
    "EXIF:IFD0:Make": "Lab",
    "EXIF:IFD0:Model": "A",
    "XMP:XMP-tiff:Model": "B",
    "XMP:XMP-tiff:Copy1:Model": "C",
    "QuickTime:Keys:Model": "D",
    "QuickTime:MovieHeader:CreateDate": "2026:12:15 10:00:01",
    "XMP:XMP-xmp:CreatorTool": SCRIPT_LIKE,
    "Other:Private": "unclassified",
}
EXIF_JSON = json.dumps([EXIF_RECORD], indent=2).encode() + b"\n"
PROBE_RECORD: dict[str, Any] = {
    "format": {
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "nb_streams": 2,
        "duration": "3.250",
        "tags": {
            "creation_time": "2026-12-15T01:00:00Z",
            "encoder": "SyntheticMuxer",
            "major_brand": "mp42",
        },
    },
    "streams": [
        {
            "index": 0,
            "codec_type": "video",
            "codec_name": "h264",
            "width": 640,
            "height": 480,
            "time_base": "1/90000",
            "duration": "3.250",
        },
        {
            "index": 1,
            "codec_type": "audio",
            "codec_name": "aac",
            "sample_rate": "48000",
            "channels": 2,
            "time_base": "1/48000",
            "tags": {"language": "ben"},
        },
    ],
}
PROBE_JSON = json.dumps(PROBE_RECORD).encode()


class FakeRunner:
    """Simulate tools behind the production selection, path and CLI boundary."""

    def __init__(self) -> None:
        self.calls: list[tuple[cmms.Tool, tuple[str, ...], bytes]] = []
        self.versions = {
            EXIF: b"13.20\n",
            FF: b"ffprobe version 7.1.1 Copyright synthetic\n",
        }
        self.outputs: dict[cmms.Tool, bytes | Exception] = {
            EXIF: EXIF_JSON,
            FF: PROBE_JSON,
        }

    def __call__(
        self, executable: Path, arguments: tuple[str, ...], data: bytes
    ) -> bytes:
        assert executable.is_absolute()
        assert executable.parent.name == "tools & (offline)"
        tool = cmms.Tool(executable.stem)
        self.calls.append((tool, arguments, data))
        if arguments[-1] in ("-ver", "-version"):
            assert data == b""
            return self.versions[tool]
        out = self.outputs[tool]
        if isinstance(out, Exception):
            raise out
        return out


@pytest.fixture
def tools(settings: Settings, tmp_path: Path) -> Settings:
    root = tmp_path / "tools & (offline)"
    root.mkdir()
    paths: dict[str, str] = {}
    for tool in BOTH:
        path = root / (tool.value + (".exe" if os.name == "nt" else ""))
        path.write_bytes(b"Not an executable. Used exclusively with FakeRunner.")
        path.chmod(0o755)
        paths[tool.value + "_binary"] = str(path)
    return Settings.model_validate({**settings.model_dump(), **paths})


class Lab:
    def __init__(self, settings: Settings, data: bytes = MP4) -> None:
        self.cfg = settings
        self.reader = custody.EvidenceCustodyEngine(settings)
        self.ctx = ExecutionContext(
            case_id="case",
            run_id="test",
            seed=7,
            device="cpu",
            temp_dir=settings.worm_root_dir.parent,
        )
        self.data = data
        req = custody.IntakeRequest(
            case_id="case",
            evidence_id="example",
            collector_id="unit",
            party="lab",
            exhibit_label=LABEL,
            acquisition_method="synthetic",
            source_description="not an input path",
            declared_size=len(data),
            idempotency_key="initial",
            media_type="application/octet-stream",
            declared_metadata={
                "Model": "not tool output",
                "filename": LABEL,
                "EXIFTOOL_BINARY": "untrusted",
            },
        )
        self.evidence = self.reader.register_original(req, io.BytesIO(data)).evidence
        self.runner = FakeRunner()

    @property
    def path(self) -> Path:
        key = self.evidence.sha256
        return self.cfg.worm_root_dir / "sha256" / key[:2] / key[2:4] / key

    def engine(self, selected: tuple[cmms.Tool, ...] = BOTH) -> cmms.CmmsMetadataEngine:
        return cmms.CmmsMetadataEngine(
            self.reader, self.cfg, selected=selected, runner=self.runner
        )

    def run(self, selected: tuple[cmms.Tool, ...] = BOTH) -> ResultEnvelope:
        registry = EngineRegistry()
        registry.register(self.engine(selected))
        return Orchestrator(registry).run("rank_07", self.evidence, self.ctx)

    def report(self, selected: tuple[cmms.Tool, ...] = BOTH) -> cmms.ExtractionReport:
        return decode(self.run(selected))


def decode(result: ResultEnvelope) -> cmms.ExtractionReport:
    assert result.findings, result
    return cmms.ExtractionReport.model_validate(result.findings[0].payload)


def field(
    result: cmms.AdapterResult, name: str, index: int | None = None
) -> cmms.MetadataField:
    matches = [f for f in result.fields if f.name == name and f.stream_index == index]
    assert len(matches) == 1
    return matches[0]


def test_registry_contract_and_repeatability(tools: Settings) -> None:
    lab = Lab(tools)
    reg = EngineRegistry()
    reg.register(lab.reader)
    engine = lab.engine()
    reg.register(engine)
    assert reg.lookup_by_engine_id("cmms") is engine
    assert reg.lookup(RankId.RANK_07) is engine
    assert engine.descriptor.stage_id == "metadata_snap"
    with pytest.raises(RegistrationError):
        reg.register(lab.engine())
    results = Orchestrator(reg).run_many(["rank_01", "rank_07"], lab.evidence, lab.ctx)
    assert [r.status for r in results] == [ExecutionStatus.OK] * 2
    envelope = results[-1]
    assert envelope.sha256() == lab.run((FF, EXIF)).sha256()
    assert ResultEnvelope.model_validate_json(envelope.model_dump_json()) == envelope
    finding = envelope.findings[0]
    assert finding.provenance_sha256 == lab.evidence.sha256
    assert (
        finding.confidence is None and finding.category_code == "cmms_metadata_snapshot"
    )
    report = decode(envelope)
    assert (report.evidence_id, report.case_id, report.run_id) == (
        "example",
        "case",
        "test",
    )
    assert (report.sha256, report.sha3_512) == (
        sha256(MP4).hexdigest(),
        sha3_512(MP4).hexdigest(),
    )
    assert report.stage_id == "metadata_snap"
    for a, tool, version, raw in zip(
        report.adapters, BOTH, ("13.20", "7.1.1"), (EXIF_JSON, PROBE_JSON), strict=True
    ):
        assert a.evidence_id == report.evidence_id and a.input_sha256 == report.sha256
        assert a.tool == tool and a.tool_version == version and a.adapter_version
        assert a.raw_json is not None and a.raw_json.encode() == raw
        assert a.raw_sha256 == sha256(raw).hexdigest()
        assert a.reason is None
        assert all(f.tool == tool and f.source_key and f.warning for f in a.fields)
        with pytest.raises(ValidationError):
            a.tool_version = "wrong"  # type: ignore[misc]
        with pytest.raises(ValidationError):
            cmms.AdapterResult.model_validate({**a.model_dump(), "raw_json": "{}"})
    assert "verdict" not in report.model_dump()
    assert "not tool output" not in envelope.model_dump_json()


def test_group_identity_unknown_tags_and_conflicts(tools: Settings) -> None:
    report = Lab(tools).report()
    ex, ff = report.adapters
    make = field(ex, "make")
    assert (make.raw_value, make.source_key, make.source) == (
        "Lab",
        "EXIF:IFD0:Make",
        "EXIF",
    )
    assert (
        make.claim_type is custody.ClaimType.DECLARED
        and make.trust == cmms.Trust.DECLARED_ONLY
    )
    assert field(ex, "creator_tool").raw_value == SCRIPT_LIKE
    unknown = field(ex, "unknown")
    assert unknown.source_key == "Other:Private" and unknown.raw_value == "unclassified"
    assert (
        unknown.trust is cmms.Trust.UNKNOWN and unknown.claim_type is ClaimType.UNKNOWN
    )
    assert field(ex, "date_time_original").reason is R.NOT_PRESENT
    models = [f for f in ex.fields if f.name == "model"]
    assert {f.source for f in models} == {"EXIF", "XMP", "QUICKTIME"}
    assert {f.raw_value for f in models} == {"A", "B", "C", "D"}
    assert all(f.claim_type is ClaimType.DECLARED for f in models)
    conflicts = {c.name: c for c in report.conflicts}
    assert set(conflicts) == {"model", "creation_time"}
    assert conflicts["model"].candidates == tuple(models)
    assert conflicts["creation_time"].candidates == (
        field(ex, "creation_time"),
        field(ff, "creation_time"),
    )
    assert field(ex, "creation_time").raw_value == "2026:12:15 10:00:01"
    for conflict in conflicts.values():
        assert conflict.resolution == "UNRESOLVED" and conflict.normalization == "NONE"
        assert conflict.reason and all(
            f.trust == cmms.Trust.DECLARED_ONLY for f in conflict.candidates
        )


def test_stream_and_tag_semantics(tools: Settings) -> None:
    _, ff = Lab(tools).report().adapters
    assert field(ff, "format_name").raw_value == "mov,mp4,m4a,3gp,3g2,mj2"
    assert (
        field(ff, "nb_streams").raw_value == 2
        and field(ff, "duration").raw_value == "3.250"
    )
    for name, index, value in [
        ("width", 0, 640),
        ("height", 0, 480),
        ("index", 0, 0),
        ("codec_name", 0, "h264"),
        ("codec_type", 1, "audio"),
        ("sample_rate", 1, "48000"),
        ("channels", 1, 2),
        ("time_base", 1, "1/48000"),
    ]:
        f = field(ff, name, index)
        assert f.available and f.raw_value == value and f.source == "STREAM"
        assert (
            f.trust is cmms.Trust.TOOL_REPORTED and f.claim_type is ClaimType.OBSERVED
        )
    assert field(ff, "width", 1).reason is R.NOT_PRESENT
    assert field(ff, "creation_time").claim_type is ClaimType.DECLARED
    assert field(ff, "encoder").source == "FORMAT_TAG"
    assert field(ff, "language", 1).source == "STREAM_TAG"
    assert field(ff, "language", 1).trust is cmms.Trust.DECLARED_ONLY


def test_synthetic_jpeg_and_no_metadata(tools: Settings) -> None:
    lab = Lab(tools, JPEG)
    lab.runner.outputs[EXIF] = b'[{"SourceFile":"-","EXIF:IFD0:Make":"Lab"}]'
    ex, ff = lab.report().adapters
    assert field(ex, "make").raw_value == "Lab"
    assert ff.reason is R.UNSUPPORTED_FORMAT
    assert {tool for tool, _, _ in lab.runner.calls} == {EXIF}
    lab.runner.outputs[EXIF] = b'[{"SourceFile":"-"}]'
    result = lab.run()
    assert result.status is ExecutionStatus.ABSTAINED and result.abstention_reason
    ex = decode(result).adapters[0]
    assert ex.raw_json and ex.reason is R.NOT_PRESENT
    assert all(not f.available and f.reason is R.NOT_PRESENT for f in ex.fields)


def test_wav_limits_to_ffprobe(tools: Settings) -> None:
    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
        wav.writeframes(bytes(160))
    lab = Lab(tools, output.getvalue())
    lab.runner.outputs[FF] = (
        b'{"format":{"format_name":"wav","nb_streams":1},"streams":[{"index":0,"codec_type":"audio","sample_rate":"8000"}]}'
    )
    ex, ff = lab.report().adapters
    assert (
        ex.reason is R.UNSUPPORTED_FORMAT
        and field(ff, "sample_rate", 0).raw_value == "8000"
    )
    assert {tool for tool, _, _ in lab.runner.calls} == {FF}
    args = lab.runner.calls[-1][1]
    assert args[args.index("-f") + 1] == "wav" and "-enable_drefs" not in args


def test_no_selection_no_resolution(
    tools: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    lab = Lab(tools)

    def reject(*args: object, **kwargs: object) -> None:
        pytest.fail("an unselected executable should not be resolved")

    monkeypatch.setattr(process, "resolve_tool", reject)
    result = cmms.CmmsMetadataEngine(lab.reader, tools, runner=lab.runner).run(
        lab.evidence, lab.ctx
    )
    assert result.status is ExecutionStatus.ABSTAINED
    assert all(a.reason is R.NOT_REQUESTED for a in decode(result).adapters)
    assert not lab.runner.calls
    with pytest.raises(ValueError):
        lab.engine((EXIF, EXIF))


@pytest.mark.parametrize("tool", BOTH)
def test_optional_selection_and_missing(
    tools: Settings, tmp_path: Path, tool: cmms.Tool, monkeypatch: pytest.MonkeyPatch
) -> None:
    key = tool.value + "_binary"
    untouched = FF if tool is EXIF else EXIF
    lab = Lab(tools)
    spy = Mock(wraps=process.resolve_tool)
    monkeypatch.setattr(process, "resolve_tool", spy)
    single = lab.report((tool,))
    assert spy.call_count == 1
    assert {t for t, _, _ in lab.runner.calls} == {tool}
    assert single.adapters[BOTH.index(untouched)].reason is R.NOT_REQUESTED
    data = tools.model_dump(by_alias=True)
    del data[key.upper()]
    lab.cfg = Settings.model_validate(data)
    assert (
        lab.report((tool,)).adapters[BOTH.index(tool)].reason is R.TOOL_NOT_CONFIGURED
    )
    lab.cfg = tools.model_copy(
        update={key: str(tmp_path / (tool.value + (".exe" if os.name == "nt" else "")))}
    )
    lab.runner.calls.clear()
    partial = lab.run()
    assert partial.status is ExecutionStatus.OK and partial.warnings
    missing = decode(partial).adapters[BOTH.index(tool)]
    assert missing.reason is R.TOOL_NOT_FOUND
    assert all(
        f.reason is R.TOOL_NOT_FOUND
        and not f.available
        and f.raw_value is None
        and f.claim_type is ClaimType.UNKNOWN
        for f in missing.fields
    )
    assert {t for t, _, _ in lab.runner.calls} == {untouched}
    assert str(tmp_path) not in partial.model_dump_json()


@pytest.mark.parametrize(
    "payload", [b"", b"nonsense", b"#EXTM3U\nuntested", b"file:///untrusted"]
)
def test_bad_input_no_runner(tools: Settings, payload: bytes) -> None:
    lab = Lab(tools, payload)
    result = lab.run()
    assert result.status is ExecutionStatus.UNSUPPORTED and not lab.runner.calls
    assert all(a.reason is R.INPUT_UNSUPPORTED for a in decode(result).adapters)


@pytest.mark.parametrize(
    "change",
    [
        {"storage_uri": "https://example.invalid/outside"},
        {"storage_uri": "../outside"},
        {"storage_uri": r"\\synthetic\share\elsewhere"},
        {"evidence_id": "fake"},
        {"declared_metadata": {"Make": "forged"}},
        {"sha3_512": "a" * 128},
        {"sha256": "f" * 64},
    ],
)
def test_unregistered_or_changed_descriptor(
    tools: Settings, change: dict[str, Any]
) -> None:
    lab = Lab(tools)
    lab.evidence = lab.evidence.model_copy(update=change)
    result = lab.run()
    assert result.status is ExecutionStatus.INTEGRITY_FAILURE
    assert not result.findings and not lab.runner.calls


def test_no_launch_on_bad_reader_or_storage(tools: Settings) -> None:
    lab = Lab(tools)
    wrong = Mock()
    wrong.read_verified.return_value = MP4[:-1] + b"!"
    engine = cmms.CmmsMetadataEngine(wrong, tools, selected=BOTH, runner=lab.runner)
    assert engine.run(lab.evidence, lab.ctx).status is ExecutionStatus.INTEGRITY_FAILURE
    lab.path.write_bytes(MP4 + b"!")
    assert lab.run().status is ExecutionStatus.INTEGRITY_FAILURE
    lab.path.unlink()
    assert lab.run().status is ExecutionStatus.INTEGRITY_FAILURE
    assert lab.runner.calls == []


def test_reject_redirected_store(tools: Settings, tmp_path: Path) -> None:
    lab = Lab(tools)
    folder = lab.path.parent
    outside = tmp_path / "elsewhere"
    folder.rename(outside)
    if os.name == "nt":
        from importlib import import_module

        import_module("_winapi").CreateJunction(str(outside), str(folder))
    else:
        folder.symlink_to(outside, target_is_directory=True)
    try:
        assert lab.run().status is ExecutionStatus.INTEGRITY_FAILURE
        assert not lab.runner.calls
    finally:
        if os.name == "nt":
            folder.rmdir()
        else:
            folder.unlink()


def test_read_only_invocations_and_original_fixity(tools: Settings) -> None:
    lab = Lab(tools)

    def state() -> dict[Path, tuple[Any, ...]]:
        return {
            p: (
                p.stat().st_ino,
                p.stat().st_mtime_ns,
                sha256(p.read_bytes()).hexdigest(),
                sha3_512(p.read_bytes()).hexdigest(),
            )
            for p in tools.worm_root_dir.rglob("*")
            if p.is_file()
        }

    before = state()
    assert lab.run().status is ExecutionStatus.OK
    assert before == state()
    assert before[lab.path][2:] == (lab.evidence.sha256, lab.evidence.sha3_512)
    for tool, args, stdin in lab.runner.calls:
        assert all(
            str(lab.path) not in a and LABEL not in a and SCRIPT_LIKE not in a
            for a in args
        )
        if tool == EXIF:
            assert args[:2] == ("-config", "")
            if stdin:
                assert args[-1] == "-" and "-a" in args and "-G0:1:4" in args
                assert not any("=" in a or "overwrite" in a for a in args)
        elif stdin:
            assert args[-2:] == ("-i", "pipe:0")
            assert "-nofind_stream_info" in args
            assert not {
                "-show_packets",
                "-show_frames",
                "-show_data",
                "-show_entries_all",
            }.intersection(args)
            for opt, value in [
                ("-protocol_whitelist", "pipe"),
                ("-format_whitelist", "mov"),
                ("-enable_drefs", "0"),
                ("-use_absolute_path", "0"),
                ("-f", "mov"),
            ]:
                assert args[args.index(opt) + 1] == value
        if stdin:
            assert stdin == lab.data


@pytest.mark.parametrize(
    "name",
    [
        "ffprobe",
        "ffprobe -h",
        "../ffprobe",
        r"\\host\share\ffprobe.exe",
        "https://example.invalid/ffprobe",
        "file:///tmp/ffprobe",
        sys.executable,
    ],
)
def test_untrusted_executable_rejected(tools: Settings, name: str) -> None:
    lab = Lab(tools.model_copy(update={"ffprobe_binary": name}))
    assert lab.report((FF,)).adapters[1].reason is R.TOOL_NOT_CONFIGURED
    assert not lab.runner.calls


@pytest.mark.parametrize("tool", BOTH)
@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"\xff",
        b"no json",
        b"42",
        b"[]",
        b"{}",
        b"null",
        b'{"streams":[]}',
        b"[{},{}]",
        b'[{"EXIF:Model":"A","EXIF:Model":"B"}]',
        b'[{"EXIF:Model":{"nested":1}}]',
        rb'[{"EXIF:Model":"\ud800"}]',
        b'[{"EXIF:Model":NaN}]',
        b'[{"EXIF:Model":true}]',
        b'{"format":{"format_name":"mov"},"streams":[{"index":true}]}',
        b'{"format":{"format_name":"mov"},"streams":[{"index":1,"width":-4}]}',
        b'{"format":{"format_name":"mov"},"streams":[{"index":1},{"index":1}]}',
        b'{"format":{"format_name":"mov","duration":"never"},"streams":[]}',
    ],
)
def test_malformed_output(tools: Settings, tool: cmms.Tool, raw: bytes) -> None:
    lab = Lab(tools)
    lab.runner.outputs[tool] = raw
    result = lab.run((tool,))
    adapter = decode(result).adapters[BOTH.index(tool)]
    assert (
        adapter.reason is R.MALFORMED_OUTPUT
        and result.status is ExecutionStatus.ABSTAINED
    )
    assert not any(f.available for f in adapter.fields)


@pytest.mark.parametrize("tool", BOTH)
@pytest.mark.parametrize("bad", ["timeout", "nonzero", "large", "version", "error"])
def test_partial_tools_and_sanitization(
    tools: Settings, tool: cmms.Tool, bad: str
) -> None:
    lab = Lab(tools)
    if bad == "version":
        lab.runner.versions[tool] = b"private data"
        reason = R.VERSION_UNAVAILABLE
    elif bad == "large":
        lab.runner.outputs[tool] = b" " * (process.STDOUT_CAP + 1)
        reason = R.OUTPUT_LIMIT
    elif bad == "timeout":
        lab.runner.outputs[tool] = subprocess.TimeoutExpired(
            "private data", 1, output=EXIF_JSON
        )
        reason = R.TIMEOUT
    elif bad == "error":
        lab.runner.outputs[tool] = OSError("private data")
        reason = R.TOOL_ERROR
    else:
        lab.runner.outputs[tool] = subprocess.CalledProcessError(
            2, "private data", stderr=b"private data"
        )
        reason = R.TOOL_ERROR
    result = lab.run()
    assert result.status is ExecutionStatus.OK and result.warnings
    assert "private data" not in result.model_dump_json()
    failed = decode(result).adapters[BOTH.index(tool)]
    assert failed.reason is reason and failed.raw_json is None
    assert all(f.reason is reason for f in failed.fields)


def test_real_process_boundary(monkeypatch: pytest.MonkeyPatch) -> None:
    # Trusted isolated Python child, not a media executable. No real credentials.
    actual = subprocess.Popen
    observed = []

    def track(*args: Any, **kwargs: Any) -> Any:
        assert isinstance(args[0], (list, tuple)) and kwargs["shell"] is False
        assert set(kwargs["env"]) <= {"SystemRoot", "LC_ALL", "LANG"}
        child = actual(*args, **kwargs)
        observed.append(child)
        return child

    monkeypatch.setattr(process.subprocess, "Popen", track)

    def call(code: str, data: bytes = b"", timeout: float = 4.0) -> bytes:
        return process.run_tool(
            Path(sys.executable), ("-I", "-S", "-B", "-c", code), data, timeout=timeout
        )

    initial = {t.ident for t in threading.enumerate()}
    assert (
        call("import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())", JPEG)
        == JPEG
    )
    for expression, reason in [
        ("import sys; sys.exit(7)", R.TOOL_ERROR),
        ("import sys;sys.stdout.buffer.write(b'x'*1000000)", R.OUTPUT_LIMIT),
        ("import sys;sys.stderr.buffer.write(b'x'*1000000)", R.OUTPUT_LIMIT),
    ]:
        with pytest.raises(cmms.ToolFailure) as err:
            call(expression)
        assert err.value.reason is reason
    start = time.monotonic()
    with pytest.raises(cmms.ToolFailure) as err:
        call(
            "import time; print('partial',flush=True); time.sleep(20)",
            bytes(1024 * 1024),
            0.25,
        )
    assert err.value.reason is R.TIMEOUT and time.monotonic() - start < 5
    assert len(observed) == 5
    for child in observed:
        assert child.poll() is not None
        assert (
            child.stdin is not None
            and child.stdout is not None
            and child.stderr is not None
        )
        assert child.stdin.closed and child.stdout.closed and child.stderr.closed
    assert not any(
        t.name.startswith("cmms-") and t.ident not in initial
        for t in threading.enumerate()
    )


def test_reject_mixed_share_before_filesystem(monkeypatch: pytest.MonkeyPatch) -> None:
    queried = Mock(return_value=3)
    if os.name == "nt":
        import ctypes

        monkeypatch.setattr(ctypes.windll.kernel32, "GetDriveTypeW", queried)

    def forbidden(*args: object, **kwargs: object) -> None:
        pytest.fail("share reached filesystem")

    monkeypatch.setattr(Path, "lstat", forbidden)
    with pytest.raises(cmms.ToolFailure) as err:
        process.resolve_tool(FF, r"/\unreachable\tools\ffprobe.exe")
    assert err.value.reason is R.TOOL_NOT_CONFIGURED
    queried.assert_not_called()


def test_redirected_tool_rejected(tools: Settings, tmp_path: Path) -> None:
    lab = Lab(tools)
    assert tools.ffprobe_binary
    exe = Path(tools.ffprobe_binary)
    alias = tmp_path / "redirect"
    if os.name == "nt":
        from importlib import import_module

        import_module("_winapi").CreateJunction(str(exe.parent), str(alias))
    else:
        alias.symlink_to(exe.parent, target_is_directory=True)
    try:
        lab.cfg = tools.model_copy(update={"ffprobe_binary": str(alias / exe.name)})
        assert lab.report((FF,)).adapters[1].reason is R.TOOL_NOT_CONFIGURED
        assert not lab.runner.calls
    finally:
        if os.name == "nt":
            alias.rmdir()
        else:
            alias.unlink()


def test_invalid_offline_context_cannot_launch(tools: Settings) -> None:
    lab = Lab(tools)
    ctx = lab.ctx.model_copy(update={"offline_only": False})
    result = lab.engine().run(lab.evidence, ctx)
    assert result.status is not ExecutionStatus.OK and not lab.runner.calls


def test_unknown_probe_keys_retain_scope_without_promotion(tools: Settings) -> None:
    lab = Lab(tools)
    lab.runner.outputs[FF] = (
        b'{"format":{"format_name":"mov","custom":"first","tags":{"custom":"second"}},"streams":[]}'
    )
    _, ff = lab.report().adapters
    extra = [f for f in ff.fields if f.source_key == "custom"]
    assert {f.source for f in extra} == {"FORMAT", "FORMAT_TAG"}
    assert {f.raw_value for f in extra} == {"first", "second"}
    assert all(
        f.claim_type is ClaimType.UNKNOWN and f.trust is cmms.Trust.UNKNOWN
        for f in extra
    )
    assert field(ff, "codec_name").reason is R.NOT_PRESENT


def test_frozen_output_rejects_inconsistent_identity_and_status(
    tools: Settings,
) -> None:
    report = Lab(tools).report()
    ex = report.adapters[0]
    with pytest.raises(ValidationError):
        cmms.ExtractionReport.model_validate({**report.model_dump(), "sha3_512": "x"})
    with pytest.raises(ValidationError):
        cmms.AdapterResult.model_validate({**ex.model_dump(), "reason": "NOT_PRESENT"})
    with pytest.raises(ValidationError):
        cmms.MetadataField.model_validate(
            {
                **field(ex, "make").model_dump(),
                "source": "STREAM",
                "claim_type": "OBSERVED",
                "trust": "TOOL_REPORTED",
            }
        )


def test_claim_comparison_stays_linear_and_duplicates_fail(tools: Settings) -> None:
    lab = Lab(tools)
    repeated = {f"EXIF:IFD0:Copy{i}:Make": f"maker-{i}" for i in range(128)}
    lab.runner.outputs[EXIF] = json.dumps([repeated]).encode()
    report = lab.report((EXIF,))
    assert len(report.conflicts) == 1 and len(report.conflicts[0].candidates) == 128
    repeated["EXIF:Model"] = "outside limit"
    lab.runner.outputs[EXIF] = json.dumps([repeated]).encode()
    assert lab.report((EXIF,)).adapters[0].reason is R.MALFORMED_OUTPUT
    lab.runner.outputs[FF] = (
        b'{"format":{"format_name":"mov","tags":{"encoder":"A","encoder":"B"}},"streams":[]}'
    )
    assert lab.report((FF,)).adapters[1].reason is R.MALFORMED_OUTPUT


def test_selected_reader_uses_verified_snapshot_even_if_object_changes(
    tools: Settings,
) -> None:
    lab = Lab(tools)

    def capture(executable: Path, arguments: tuple[str, ...], data: bytes) -> bytes:
        if not lab.runner.calls:
            # The test harness changes its synthetic source after verification.
            lab.path.write_bytes(b"changed outside the engine")
        return lab.runner(executable, arguments, data)

    engine = cmms.CmmsMetadataEngine(lab.reader, tools, selected=BOTH, runner=capture)
    assert engine.run(lab.evidence, lab.ctx).status is ExecutionStatus.OK
    assert [d for _, _, d in lab.runner.calls if d] == [MP4, MP4]
    lab.runner.calls.clear()
    assert engine.run(lab.evidence, lab.ctx).status is ExecutionStatus.INTEGRITY_FAILURE
    assert not lab.runner.calls


@pytest.mark.parametrize(
    "key,value",
    [
        ("raw_value", "1999-01-01T00:00:00Z"),
        ("name", "duration"),
        ("source_key", "other"),
        ("stream_index", 1),
    ],
)
def test_raw_timestamp_binding(tools: Settings, key: str, value: object) -> None:
    report = Lab(tools).report((FF,)).model_dump(mode="json")
    fields = report["adapters"][1]["fields"]
    tag = next(f for f in fields if f["name"] == "creation_time" and f["available"])
    tag[key] = value
    with pytest.raises(ValidationError):
        cmms.ExtractionReport.model_validate(report)


def test_extract_temporal_handoff(tools: Settings) -> None:
    lab = Lab(tools)
    result = lab.run()
    snapshot = cmms.timestamps_from_result(result)
    assert snapshot.run_id == lab.ctx.run_id and snapshot.case_id == lab.ctx.case_id
    assert snapshot.evidence_id == lab.evidence.evidence_id
    assert (
        snapshot.sha256 == lab.evidence.sha256
        and snapshot.sha3_512 == lab.evidence.sha3_512
    )
    claims = [f for f in snapshot.fields if f.name == "creation_time" and f.available]
    assert tuple(f.raw_value for f in claims) == (
        "2026:12:15 10:00:01",
        "2026-12-15T01:00:00Z",
    )
    assert tuple(f.raw_sha256 for f in claims) == (
        sha256(EXIF_JSON).hexdigest(),
        sha256(PROBE_JSON).hexdigest(),
    )
    assert all(f.claim_type is ClaimType.DECLARED and f.conflicting for f in claims)
    assert any(
        f.name == "duration"
        and f.stream_index == 0
        and f.claim_type is ClaimType.OBSERVED
        for f in snapshot.fields
    )
    assert any(
        f.name == "date_time_original" and f.reason == "NOT_PRESENT"
        for f in snapshot.fields
    )
    for change in (
        {"input_sha256": "0" * 64},
        {"run_id": "wrong"},
        {"rank_id": RankId.RANK_01},
    ):
        with pytest.raises(ValueError):
            cmms.timestamps_from_result(result.model_copy(update=change))
