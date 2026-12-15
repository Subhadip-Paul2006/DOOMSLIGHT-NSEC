"""Synthetic AURAS acceptance through real custody and public dispatch."""

from __future__ import annotations

import ast
import io
import math
import os
import struct
import subprocess
from hashlib import sha256
from inspect import signature
from pathlib import Path
from unittest.mock import Mock

import pytest
from doomslight_nsec import (
    EngineRegistry,
    EvidenceDescriptor,
    ExecutionContext,
    Orchestrator,
    RegistrationError,
    ResultEnvelope,
    Settings,
    bounded_tools,
)
from doomslight_nsec import (
    ExecutionStatus as Status,
)
from doomslight_nsec.engines import audio_integrity_and_grid_frequency as audio
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from pydantic import ValidationError


def tone(
    hz: float = 100,
    amplitude: int = 16384,
    rate: int = 8000,
    windows: int = 3,
    phase: float = 0,
) -> list[int]:
    return [
        round(amplitude * math.sin(math.tau * hz * i / rate + phase))
        for i in range(rate // 10 * windows)
    ]


def chunk(name: bytes, data: bytes) -> bytes:
    return name + struct.pack("<I", len(data)) + data + bytes(len(data) % 2)


def riff(body: bytes) -> bytes:
    return b"RIFF" + struct.pack("<I", 4 + len(body)) + b"WAVE" + body


def wav(samples: list[int], rate: int = 8000, channels: int = 1) -> bytes:
    fmt = struct.pack(
        "<HHIIHH", 1, channels, rate, rate * channels * 2, channels * 2, 16
    )
    pcm = struct.pack(f"<{len(samples)}h", *samples)
    return riff(chunk(b"fmt ", fmt) + chunk(b"data", pcm))


def mulaw(count: int = 800) -> bytes:
    fmt = struct.pack("<HHIIHHH", 7, 1, 8000, 8000, 1, 8, 0)
    return riff(
        chunk(b"fmt ", fmt)
        + chunk(b"fact", struct.pack("<I", count))
        + chunk(b"data", b"\x80" * count)
    )


def fixture(
    settings: Settings, data: bytes, media: str = "audio/wav"
) -> tuple[custody.EvidenceCustodyEngine, EvidenceDescriptor, ExecutionContext]:
    reader = custody.EvidenceCustodyEngine(settings)
    exhibit = reader.register_original(
        custody.IntakeRequest(
            case_id="case",
            evidence_id="sound",
            media_type=media,
            collector_id="test",
            acquisition_method="fixture",
            exhibit_label="misleading.mp3",
            source_description="generated",
            party="lab",
            declared_size=len(data),
            idempotency_key="intake",
        ),
        io.BytesIO(data),
    ).evidence
    ctx = ExecutionContext(
        run_id="analysis",
        case_id="case",
        device="cpu",
        seed=7,
        temp_dir=settings.worm_root_dir.parent,
    )
    return reader, exhibit, ctx


def dispatch(
    settings: Settings, data: bytes, media: str = "audio/wav"
) -> ResultEnvelope:
    reader, exhibit, ctx = fixture(settings, data, media)
    registry = EngineRegistry()
    registry.register(audio.AurasStage(reader, settings))
    return Orchestrator(registry).run("rank_05", exhibit, ctx)


def profile(result: ResultEnvelope) -> audio.AudioProfile:
    assert result.status is Status.OK, result.errors
    assert len(result.findings) == 1 and result.findings[0].confidence is None
    return audio.AudioProfile.model_validate(result.findings[0].payload["profile"])


@pytest.mark.parametrize("rate", [8000, 16000, 48000])
@pytest.mark.parametrize("channels", [1, 2])
def test_tone(settings: Settings, rate: int, channels: int) -> None:
    samples = tone(440, rate=rate)
    if channels == 2:
        samples = [value for sample in samples for value in (sample, -sample)]
    data = wav(samples, rate, channels)
    p = profile(dispatch(settings, data))
    assert (
        p.channels == channels
        and p.sample_rate_hz == rate
        and p.frames == rate * 3 // 10
    )
    assert (
        p.duration_s == 0.3
        and p.pcm_width_bits == 16
        and p.source_encoding == "pcm_s16le"
    )
    assert p.metrics.peak_fs == pytest.approx(0.5, abs=0.0001)
    assert p.metrics.rms_fs == pytest.approx(0.5 / math.sqrt(2), abs=0.0001)
    assert p.metrics.dc_fs == pytest.approx(0) and p.metrics.rail_samples == 0
    assert len(p.windows) == 3 and not p.candidates
    for i, w in enumerate(p.windows):
        assert (w.start_frame, w.end_frame) == (i * rate // 10, (i + 1) * rate // 10)
        assert w.rms_fs == pytest.approx(p.metrics.rms_fs)
        assert w.dominant_bin_hz == 440 and w.bins is not None
        assert [b.hz for b in w.bins if b.observed] == [440]
        assert all(0 < b.hz < rate / 2 for b in w.bins)
        assert (4000 in {b.hz for b in w.bins}) == (rate > 8000)


def test_integrity_and_registry(settings: Settings) -> None:
    data = wav(tone())
    reader, ev, ctx = fixture(settings, data)
    engine = audio.AurasStage(reader, settings)
    registry = EngineRegistry()
    registry.register(reader)
    registry.register(engine)
    assert registry.lookup_by_engine_id("auras") is engine
    assert not engine.descriptor.requires_gpu
    assert engine.descriptor.queue_name == "AUDIO_DSP"
    with pytest.raises(RegistrationError):
        registry.register(engine)
    run = Orchestrator(registry)
    first = run.run_many(["rank_01", "rank_05"], ev, ctx)
    assert len(first) == 2 and first[0].status is Status.OK
    result = first[1]
    assert result.sha256() == run.run("rank_05", ev, ctx).sha256()
    assert result.engine_id == "auras" and result.config_digest == ctx.config_digest()
    p = profile(result)
    assert p.case_id == ctx.case_id and p.evidence_id == ev.evidence_id
    assert p.analysis_run_id == ctx.run_id
    assert p.parent_sha256 == ev.sha256 == result.findings[0].provenance_sha256
    assert p.parent_sha3_512 == ev.sha3_512 and p.byte_integrity == "VERIFIED"
    assert p.pcm_sha256 == sha256(data[44:]).hexdigest()
    assert p.decoder == "pcm_s16le" and p.decoder_version is None
    assert reader.read_verified(ev) == data
    with pytest.raises(ValidationError):
        p.windows[0].rms_fs = 0.0


def test_no_provider_or_invented_output(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    forbidden = Mock(side_effect=AssertionError("PCM does not need a subprocess"))
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    result = dispatch(settings, wav(tone()))
    p = profile(result)
    assert (
        p.spoof == "ABSTAIN_MODEL_NOT_AVAILABLE"
        and p.diarization == "ABSTAIN_MODEL_NOT_AVAILABLE"
    )
    assert p.processing_device == "cpu" and not p.fallback_used
    assert p.phase_tracking == "NOT_IMPLEMENTED" and p.grid_reference == "UNAVAILABLE"
    assert p.recording_codec is None and p.capture_time is None
    for token in (
        b"probability",
        b"verdict",
        b"speaker_id",
        b"phase_jump",
        b"outdoor",
        b"wideband",
        b"battery",
        b"authentic",
        b"rank10",
        b"room_cluster",
    ):
        assert token not in result.deterministic_canonical_json().lower()
    forbidden.assert_not_called()


def test_unapproved_weights_not_an_input(settings: Settings) -> None:
    with pytest.raises(ValidationError, match="extra_forbidden"):
        Settings.model_validate(
            {**settings.model_dump(), "spoof_weights": "unsupported.bin"}
        )
    with pytest.raises(TypeError, match="weights"):
        signature(audio.AurasStage).bind(Mock(), settings, weights=object())


@pytest.mark.parametrize("fallback", [True, False])
@pytest.mark.parametrize("where", ["context", "settings"])
def test_gpu_rejected_without_fallback(
    settings: Settings, fallback: bool, where: str
) -> None:
    reader, ev, ctx = fixture(settings, wav(tone()))
    options = settings.model_copy(
        update={
            "device": "cuda" if where == "settings" else "cpu",
            "fallback_to_cpu": fallback,
        }
    )
    if where == "context":
        ctx = ctx.model_copy(update={"device": "cuda"})
    result = audio.AurasStage(reader, options).run(ev, ctx)
    assert result.status is Status.UNSUPPORTED and not result.findings
    assert result.errors[0].code == "CPU_ONLY"


@pytest.mark.parametrize(
    "change", ["sha256", "sha3_512", "byte_size", "claimed", "missing", "reader_error"]
)
def test_predecode_mismatch(
    settings: Settings, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    data = wav(tone())
    reader, ev, ctx = fixture(settings, data)
    spy = Mock(side_effect=AssertionError("decoded unverified bytes"))
    monkeypatch.setattr(audio, "decode_wave", spy)
    source = Mock()
    source.read_verified.return_value = data
    if change == "claimed":
        ev = ev.model_copy(update={"evidence_id": "unregistered"})
    elif change == "reader_error":
        source.read_verified.side_effect = OSError("private")
    elif change == "missing":
        source.read_verified.return_value = data[:-1]
    elif change == "byte_size":
        ev = ev.model_copy(update={change: ev.byte_size + 2})
    else:
        ev = ev.model_copy(update={change: "0" * len(getattr(ev, change))})
        if change == "sha256":
            ev = ev.model_copy(update={"storage_uri": "urn:sha256:" + ev.sha256})
    registry = EngineRegistry()
    registry.register(
        audio.AurasStage(reader if change == "claimed" else source, settings)
    )
    results = Orchestrator(registry).run_many(["rank_05", "rank_06"], ev, ctx)
    assert len(results) == 1 and results[0].status is Status.INTEGRITY_FAILURE
    assert (
        not results[0].findings
        and b"private" not in results[0].deterministic_canonical_json()
    )
    assert results[0].errors[0].details["byte_integrity"] != "VERIFIED"
    spy.assert_not_called()


def test_no_cross_rank_imports() -> None:
    engine = Path(audio.__file__)
    for path in [engine, *(engine.parent / "_auras").glob("*.py")]:
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, (ast.ImportFrom, ast.Import)):
                root = (node.module or "") if isinstance(node, ast.ImportFrom) else ""
                names = [root] + [item.name for item in node.names]
                assert not any(
                    "engines." in name
                    or name
                    in {
                        "_custody",
                        "_cmms",
                        "_cfitsa",
                        "_cstv",
                        "evidence_custody_and_lineage",
                    }
                    for name in names
                )


@pytest.mark.parametrize(
    ("data", "code"),
    [
        (b"", "INVALID_WAVE"),
        (b"RIFF", "INVALID_WAVE"),
        (b"not a WAV", "UNSUPPORTED_WAVE"),
        (b"fLaC\x00\x00\x00", "UNSUPPORTED_WAVE"),
        (wav([]), "INVALID_WAVE"),
        (wav([1])[:-1], "INVALID_WAVE"),
        (wav([1]) + b"trailing", "INVALID_WAVE"),
        (wav([1, 2, 3], channels=2), "INVALID_WAVE"),
        (wav([1], rate=0), "INVALID_WAVE"),
        (wav([1], rate=400), "UNSUPPORTED_WAVE"),
        (wav([1], channels=0), "INVALID_WAVE"),
        (wav([1, 2, 3], channels=3), "UNSUPPORTED_WAVE"),
        (wav([1])[:8] + b"JUNK" + wav([1])[12:], "INVALID_WAVE"),
        (wav([1])[:20] + b"\x03\x00" + wav([1])[22:], "UNSUPPORTED_WAVE"),
        (wav([1])[:28] + b"\x01\x00\x00\x00" + wav([1])[32:], "INVALID_WAVE"),
        (wav([1])[:32] + b"\x01\x00" + wav([1])[34:], "INVALID_WAVE"),
        (wav([1])[:40] + b"\x04\x00\x00\x00" + wav([1])[44:], "INVALID_WAVE"),
        (riff(wav([1])[12:36] + chunk(b"data", b"x")), "INVALID_WAVE"),
        (
            riff(
                chunk(b"fmt ", struct.pack("<HHIIHH", 1, 1, 8000, 8000, 1, 8))
                + chunk(b"data", b"xx")
            ),
            "UNSUPPORTED_WAVE",
        ),
        (mulaw(1)[:-1] + b"x", "INVALID_WAVE"),
        (mulaw(3)[:46] + struct.pack("<I", 2) + mulaw(3)[50:], "INVALID_WAVE"),
        (mulaw(131073), "LIMIT_EXCEEDED"),
        (wav([0] * 240001), "LIMIT_EXCEEDED"),
    ],
    ids=lambda x: f"{len(x)}-bytes" if isinstance(x, bytes) else x,
)
def test_invalid_or_unsupported(settings: Settings, data: bytes, code: str) -> None:
    result = dispatch(settings, data)
    expected = Status.UNSUPPORTED if code.startswith("UNSUPPORTED") else Status.ERROR
    assert result.status is expected and not result.findings
    assert (
        result.errors[0].code == code
        and result.errors[0].details["byte_integrity"] == "VERIFIED"
    )


def test_declared_format(settings: Settings) -> None:
    result = dispatch(settings, wav(tone()), "video/mp4")
    assert result.status is Status.UNSUPPORTED
    assert result.errors[0].code == "UNSUPPORTED_MEDIA_TYPE"


def test_limit_before_custody(settings: Settings) -> None:
    _, ev, ctx = fixture(settings, wav(tone()))
    reader = Mock()
    stage = audio.AurasStage(reader, settings)
    for size in (1024 * 1024 + 1, 2**40):
        result = stage.run(ev.model_copy(update={"byte_size": size}), ctx)
        assert result.errors[0].code == "LIMIT_EXCEEDED"
        assert result.errors[0].details["byte_integrity"] == "NOT_ATTEMPTED"
    reader.read_verified.assert_not_called()


def test_30_second_limit(settings: Settings) -> None:
    p = profile(dispatch(settings, wav([0] * 240000)))
    assert len(p.windows) == 300 and len(p.silence) == 1
    assert p.silence[0].start_frame == 0 and p.silence[0].end_frame == 240000
    assert p.metrics.rms_fs == p.metrics.peak_fs == 0
    assert all(w.bins and not any(b.observed for b in w.bins) for w in p.windows)
    assert p.comparison == "ABSTAIN_INSUFFICIENT_SIGNAL" and not p.candidates


def test_partial_window(settings: Settings) -> None:
    p = profile(dispatch(settings, wav(tone(windows=1) + [8192] * 37)))
    tail = p.windows[1]
    assert (
        tail.state == "SHORT_WINDOW"
        and tail.bins is None
        and tail.dominant_bin_hz is None
    )
    assert (tail.start_frame, tail.end_frame) == (800, 837) and tail.rms_fs == 0.25
    assert p.duration_s == 837 / 8000 and p.comparison == "ABSTAIN_INSUFFICIENT_SIGNAL"
    assert not p.candidates


@pytest.mark.parametrize("freq", [50, 100, 150, 200, 440, 880])
def test_known_bin(settings: Settings, freq: int) -> None:
    p = profile(dispatch(settings, wav(tone(freq))))
    for w in p.windows:
        assert w.bins and w.dominant_bin_hz == freq
        bins = [b for b in w.bins if b.observed]
        assert len(bins) == 1 and bins[0].amplitude_fs == pytest.approx(
            0.5, abs=0.00001
        )


def test_multi_tone(settings: Settings) -> None:
    samples = [
        sum(x) for x in zip(*(tone(f, 6000) for f in (50, 100, 150, 200)), strict=True)
    ]
    p = profile(dispatch(settings, wav(samples)))
    for w in p.windows:
        assert w.bins and w.dominant_bin_hz is None
        assert [b.hz for b in w.bins if b.observed] == [50, 100, 150, 200]
        assert all(
            b.amplitude_fs == pytest.approx(6000 / 32768, abs=0.00002)
            for b in w.bins[:4]
        )
    assert p.grid_reference == "UNAVAILABLE"


@pytest.mark.parametrize("frequency", [75, 321.037, 3765.5])
def test_non_bank_tones(settings: Settings, frequency: float) -> None:
    p = profile(dispatch(settings, wav(tone(frequency, windows=15))))
    assert not p.candidates
    for w in p.windows:
        assert w.bins and not any(b.observed for b in w.bins)


def test_low_level_abstention(settings: Settings) -> None:
    p = profile(dispatch(settings, wav(tone(100, 100) + tone(200, 200))))
    assert 0 < p.metrics.rms_fs < 0.01
    assert p.comparison == "ABSTAIN_INSUFFICIENT_SIGNAL" and not p.candidates
    assert all(w.state == "LOW_LEVEL" and w.dominant_bin_hz is None for w in p.windows)


def test_dc_and_both_rails(settings: Settings) -> None:
    p = profile(dispatch(settings, wav([8192] * 800 + [-32768, 32767] * 400)))
    assert p.metrics.dc_fs == pytest.approx((800 * 8192 - 400) / 1600 / 32768)
    assert p.metrics.rail_samples == 800 and p.metrics.peak_fs == 1
    assert p.windows[0].rms_fs == 0.25 and p.windows[1].dominant_bin_hz is None
    assert all(w.bins and not any(b.observed for b in w.bins) for w in p.windows)


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        (tone(), tone(), None),
        (tone(), tone(phase=math.pi), None),
        (tone(), tone(amplitude=4096), "LEVEL_STEP"),
        (tone(), tone(200), "BIN_CHANGE"),
        (tone(), [0] * 2400, "SILENCE_ONSET"),
        ([0] * 2400, tone(), "SOUND_ONSET"),
    ],
    ids=[
        "steady",
        "phase_unsupported",
        "level",
        "frequency",
        "to_silence",
        "from_silence",
    ],
)
def test_transition(
    settings: Settings, left: list[int], right: list[int], expected: str | None
) -> None:
    data = wav(left + right)
    p = profile(dispatch(settings, data))
    assert p.phase_tracking == "NOT_IMPLEMENTED"
    if expected is None:
        assert not p.candidates
        return
    assert len(p.candidates) == 1
    event = p.candidates[0]
    assert event.rule == expected and event.claim_type == "INFERRED"
    assert event.parent_sha256 == sha256(data).hexdigest()
    assert (event.start_frame, event.boundary_frame, event.end_frame) == (
        1600,
        2400,
        3200,
    )
    assert event.window_frames == 800 and event.threshold
    assert (
        event.before_rms_fs == p.windows[2].rms_fs
        and event.after_rms_fs == p.windows[3].rms_fs
    )
    if expected == "BIN_CHANGE":
        assert (event.before_bin_hz, event.after_bin_hz) == (100, 200)
    if expected in {"SOUND_ONSET", "SILENCE_ONSET"}:
        assert len(p.silence) == 1
        start = 0 if expected == "SOUND_ONSET" else 2400
        assert (p.silence[0].start_frame, p.silence[0].end_frame) == (
            start,
            start + 2400,
        )


def test_missing_tool(settings: Settings, tmp_path: Path) -> None:
    binary = tmp_path / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    result = dispatch(
        settings.model_copy(update={"ffmpeg_binary": str(binary)}), mulaw()
    )
    assert (
        result.status is Status.ERROR
        and result.errors[0].code == "FFMPEG_TOOL_NOT_FOUND"
    )
    assert (
        result.errors[0].details["byte_integrity"] == "VERIFIED" and not result.findings
    )


def test_unconfigured_tool(settings: Settings) -> None:
    result = dispatch(settings, mulaw())
    assert result.errors[0].code == "FFMPEG_TOOL_NOT_CONFIGURED"


class Child:
    def __init__(
        self,
        output: bytes,
        err: bytes = b"",
        code: int = 0,
        stall: bool = False,
        stdin: bool = True,
    ) -> None:
        self.stdout = io.BytesIO(output)
        self.stderr = io.BytesIO(err)
        self.stdin = io.BytesIO() if stdin else None
        self.code = code
        self.stall = stall
        self.killed = False
        self.reaped = False

    def poll(self) -> int | None:
        return self.code if self.reaped or self.killed else None

    def wait(self, timeout: float) -> int:
        if self.stall and not self.killed:
            raise subprocess.TimeoutExpired("ffmpeg", timeout)
        self.reaped = True
        return self.code

    def kill(self) -> None:
        self.killed = True


@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        ("exit", "TOOL_ERROR"),
        ("timeout", "TIMEOUT"),
        ("large", "OUTPUT_LIMIT"),
        ("noisy", "OUTPUT_LIMIT"),
        ("diagnostic", "DIAGNOSTIC"),
        ("short", "TOOL_ERROR"),
        ("extra", "TOOL_ERROR"),
        ("version", "TOOL_ERROR"),
        ("success", ""),
    ],
)
def test_decoder_boundary(
    settings: Settings, monkeypatch: pytest.MonkeyPatch, failure: str, expected: str
) -> None:
    version = Child(
        b"other\n" if failure == "version" else b"ffmpeg version fixture-1\n",
        stdin=False,
    )
    success = struct.pack("<h", 32124) * 800
    output = {
        "large": bytes(bounded_tools.STDOUT_CAP + 1),
        "short": success[:-2],
        "extra": success + b"xx",
    }.get(failure, success)
    err = {"noisy": bytes(bounded_tools.STDERR_CAP + 1), "diagnostic": b"private"}.get(
        failure, b""
    )
    decode = Child(output, err, int(failure == "exit"), failure == "timeout")
    mock = Mock(side_effect=[version, decode])
    monkeypatch.setattr(subprocess, "Popen", mock)
    monkeypatch.setattr(
        bounded_tools, "resolve_tool", lambda name, path: Path("ffmpeg")
    )
    result = dispatch(settings, mulaw())
    if expected:
        assert result.status is Status.ERROR and not result.findings
        assert result.errors[0].code == "FFMPEG_" + expected
        assert b"private" not in result.deterministic_canonical_json()
    else:
        p = profile(result)
        assert (
            p.decoder_version == "fixture-1"
            and p.pcm_sha256 == sha256(success).hexdigest()
        )
    assert version.reaped and version.stdout.closed and version.stderr.closed
    if failure == "version":
        assert mock.call_count == 1
        return
    assert (
        decode.reaped
        and decode.stdout.closed
        and decode.stderr.closed
        and decode.stdin
        and decode.stdin.closed
    )
    if failure == "timeout":
        assert decode.killed
    args = mock.call_args.args[0]
    assert mock.call_args.kwargs["shell"] is False
    assert args[args.index("-protocol_whitelist") + 1] == "pipe"
    assert args[args.index("-i") + 1] == "pipe:0" and args[-1] == "pipe:1"
    assert args[args.index("-f") + 1] == "mulaw" and "s16le" in args


def test_opposite_dc(settings: Settings) -> None:
    p = profile(dispatch(settings, wav([12000, -12000] * 1600, channels=2)))
    assert p.metrics.dc_fs == 0 and p.metrics.channel_dc_fs == (
        12000 / 32768,
        -12000 / 32768,
    )
    assert p.metrics.rms_fs == 12000 / 32768


@pytest.mark.parametrize("position", ["before", "between", "after"])
def test_extra_chunks_unsupported(settings: Settings, position: str) -> None:
    header = wav([0] * 800)
    extra = chunk(b"JUNK", b"123")
    at = {"before": 12, "between": 36, "after": len(header)}[position]
    result = dispatch(settings, riff(header[12:at] + extra + header[at:]))
    assert (
        result.status is Status.UNSUPPORTED
        and result.errors[0].code == "UNSUPPORTED_WAVE"
    )


def test_candidate_caps_and_silence_lineage(settings: Settings) -> None:
    data = wav(([12] * 800 + tone(windows=1)) * 150)
    p = profile(dispatch(settings, data))
    assert (len(p.windows), len(p.candidates), len(p.silence)) == (300, 299, 150)
    assert all(
        x.parent_sha256 == p.parent_sha256
        and x.window_frames == 800
        and x.claim_type == "INFERRED"
        and x.max_rms_fs == 12 / 32768
        and x.rms_ceiling_fs == 0.001
        for x in p.silence
    )
    assert p.candidates[-1].end_frame == p.frames


def test_expired_budget(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(audio, "monotonic", Mock(side_effect=[0, 11]))
    result = dispatch(settings, wav(tone()))
    assert result.status is Status.ERROR and result.errors[0].code == "TIMEOUT"
    assert (
        not result.findings and result.errors[0].details["byte_integrity"] == "VERIFIED"
    )


def test_policy_tighter_than_stage(settings: Settings) -> None:
    reader, ev, ctx = fixture(settings, wav(tone()))
    tight = settings.execution_policy.model_copy(
        update={"max_synthetic_input_bytes": ev.byte_size - 1}
    )
    stage = audio.AurasStage(
        reader, settings.model_copy(update={"execution_policy": tight})
    )
    assert stage.run(ev, ctx).errors[0].code == "LIMIT_EXCEEDED"
    assert (
        audio.AurasStage(reader, settings.model_copy(update={"env": "production"}))
        .run(ev, ctx)
        .errors[0]
        .code
        == "INVALID_OFFLINE_CONTEXT"
    )


def native_smoke(root: Path, binary: Path) -> None:
    """Opt-in audit using only bounded, locally configured FFmpeg and generated bytes."""
    from doomslight_nsec import bounded_tools

    binary = bounded_tools.resolve_tool("ffmpeg", str(binary))
    for count in (801, 131072):
        options = Settings.for_offline_tests(root / str(count)).model_copy(
            update={"ffmpeg_binary": str(binary)}
        )
        source = mulaw(count)
        reader, ev, ctx = fixture(options, source)
        registry = EngineRegistry()
        registry.register(audio.AurasStage(reader, options))
        result = Orchestrator(registry).run("rank_05", ev, ctx)
        assert result.status is Status.OK, result.errors
        p = audio.AudioProfile.model_validate(result.findings[0].payload["profile"])
        assert p.decoder == "ffmpeg" and p.decoder_version
        assert (
            p.source_encoding == "g711_mulaw"
            and p.sample_rate_hz == 8000
            and p.frames == count
        )
        assert p.metrics.peak_fs == p.metrics.dc_fs == 32124 / 32768
        assert p.pcm_sha256 == sha256(struct.pack("<h", 32124) * count).hexdigest()
        assert (
            reader.read_verified(ev) == source
            and p.parent_sha256 == sha256(source).hexdigest()
        )
        print("FFmpeg", p.decoder_version, p.frames, p.pcm_sha256, p.metrics.dc_fs)
