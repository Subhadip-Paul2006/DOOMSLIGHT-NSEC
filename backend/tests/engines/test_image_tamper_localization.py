"""Synthetic PAM fixtures through custody, registry and public Rank 03 dispatch."""

from __future__ import annotations

import ast
import io
import struct
import subprocess
from hashlib import sha256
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
)
from doomslight_nsec import ExecutionStatus as Status
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from doomslight_nsec.engines import image_tamper_localization as aif
from pydantic import ValidationError

Box = tuple[int, int, int, int]
PAM = "image/x-portable-arbitrarymap"


def pam(
    width: int = 19,
    height: int = 13,
    boxes: tuple[Box, ...] = (),
    mode: str = "GRAYSCALE",
) -> bytes:
    """Midgray field with known, high-frequency test patterns; no source image."""
    channels = {"GRAYSCALE": 1, "RGB": 3, "RGB_ALPHA": 4}[mode]
    header = (
        f"P7\nWIDTH {width}\nHEIGHT {height}\nDEPTH {channels}\n"
        f"MAXVAL 255\nTUPLTYPE {mode}\nENDHDR\n"
    ).encode()
    pixels = bytearray()
    for y in range(height):
        for x in range(width):
            inside = any(a <= x < b and c <= y < d for a, c, b, d in boxes)
            value = 255 * ((x + y) % 2) if inside else 128
            pixels.extend(bytes([value]) * min(3, channels))
            if channels == 4:
                pixels.append(255)
    return header + pixels


def intake(
    settings: Settings, data: bytes, media: str = PAM
) -> tuple[custody.EvidenceCustodyEngine, EvidenceDescriptor, ExecutionContext]:
    reader = custody.EvidenceCustodyEngine(settings)
    evidence = reader.register_original(
        custody.IntakeRequest(
            case_id="case",
            evidence_id="pattern",
            media_type=media,
            collector_id="test",
            acquisition_method="fixture",
            exhibit_label="not.jpg",
            source_description="generated",
            party="test",
            declared_size=len(data),
            idempotency_key="original",
            declared_metadata={"bayer": "RGGB", "hops": 999, "device": "cuda"},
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
    return reader, evidence, ctx


def dispatch(settings: Settings, data: bytes, media: str = PAM) -> ResultEnvelope:
    reader, ev, ctx = intake(settings, data, media)
    registry = EngineRegistry()
    registry.register(aif.AifStage(reader, settings))
    return Orchestrator(registry).run("rank_03", ev, ctx)


def profile(result: ResultEnvelope) -> aif.LocalizationProfile:
    assert result.status is Status.OK, result.errors
    (finding,) = result.findings
    assert finding.confidence is None
    return aif.LocalizationProfile.model_validate(finding.payload["profile"])


@pytest.mark.parametrize("mode", ["GRAYSCALE", "RGB", "RGB_ALPHA"])
@pytest.mark.parametrize(("w", "h"), [(19, 13), (20, 14), (19, 14), (20, 13)])
def test_two_exact_patterns(settings: Settings, mode: str, w: int, h: int) -> None:
    boxes = ((2, 2, 8, 7), (12, 8, 16, 11))
    p = profile(dispatch(settings, pam(w, h, boxes, mode)))
    assert p.input_mode == mode
    assert (p.geometry.width, p.geometry.height) == (w, h)
    assert (p.geometry.working_width, p.geometry.working_height) == (w, h)
    spatial = p.spatial
    assert spatial.status == "CANDIDATES" and spatial.mask and spatial.response
    assert (
        spatial.mask.dtype == "uint8-binary" and spatial.response.dtype == "float32-le"
    )
    assert spatial.mask.width == spatial.response.width == w
    assert spatial.mask.height == spatial.response.height == h
    assert [r.bbox for r in spatial.regions] == list(boxes)
    assert [r.area_px for r in spatial.regions] == [30, 12]
    assert spatial.regions[0].bbox_polygon == ((2, 2), (8, 2), (8, 7), (2, 7))
    for region in spatial.regions:
        assert all(0 <= x <= w and 0 <= y <= h for x, y in region.bbox_polygon)
        assert region.parent_sha256 == p.parent_sha256
        assert region.mask_sha256 == spatial.mask.sha256
        assert not hasattr(region, "taxonomy")
    response = struct.unpack(f"<{w * h}f", spatial.response.raw())
    assert all(0 <= value <= 1 for value in response)
    expected = bytes(
        any(a <= x < b and c <= y < d for a, c, b, d in boxes)
        for y in range(h)
        for x in range(w)
    )
    assert spatial.mask.raw() == expected == bytes(v >= 0.625 for v in response)
    assert response[3 * w + 4] == 1
    assert response[2 * w + 2] == pytest.approx(766 / 1020)
    assert response[0] == 0
    assert p.summary.above_threshold_px == 42
    assert p.summary.mean == pytest.approx(sum(response) / (w * h))


@pytest.mark.parametrize("value", [0, 1, 128, 254, 255])
def test_uniform_no_mask(settings: Settings, value: int) -> None:
    data = pam(9, 7)[:-63] + bytes([value]) * 63
    p = profile(dispatch(settings, data))
    assert p.spatial.response and p.spatial.response.raw() == bytes(4 * 63)
    assert p.summary.mean == p.summary.peak == 0
    assert p.spatial.status == "INSUFFICIENT_EVIDENCE" and p.spatial.reason
    assert p.spatial.mask is None and not p.spatial.regions


@pytest.mark.parametrize("pattern", ["edge", "smooth", "single", "pervasive"])
def test_insufficient_spatial_support(settings: Settings, pattern: str) -> None:
    samples = {
        "edge": lambda x, y: 255 * (x >= 7),
        "smooth": lambda x, y: 40 + x + 2 * y,
        "single": lambda x, y: 255 * (x == 7 and y == 3),
        "pervasive": lambda x, y: 255 * ((x + y) % 2),
    }
    data = pam(13, 9)[:-117] + bytes(
        samples[pattern](x, y) for y in range(9) for x in range(13)
    )
    p = profile(dispatch(settings, data))
    assert p.spatial.response and p.spatial.mask is None and not p.spatial.regions
    assert p.spatial.status == "INSUFFICIENT_EVIDENCE" and p.spatial.reason
    if pattern in ("single", "pervasive"):
        assert p.summary.peak == 1  # A global maximum cannot trigger a mask.


@pytest.mark.parametrize(("width", "height"), [(1, 1), (1, 9), (4, 2), (2, 7)])
def test_too_small(settings: Settings, width: int, height: int) -> None:
    p = profile(dispatch(settings, pam(width, height)))
    assert p.spatial.response is p.spatial.mask is None and not p.spatial.regions
    assert p.summary.mean is p.summary.peak is p.summary.above_threshold_px is None
    assert p.spatial.reason == "TOO_SMALL"


def test_registry_and_determinism(settings: Settings) -> None:
    data = pam(boxes=((1, 3, 6, 9),))
    reader, ev, ctx = intake(settings, data)
    registry = EngineRegistry()
    registry.register(reader)
    stage = aif.AifStage(reader, settings)
    registry.register(stage)
    assert registry.lookup_by_engine_id("aif") is stage
    with pytest.raises(RegistrationError):
        registry.register(stage)
    run = Orchestrator(registry)
    first, second = run.run_many(["rank_01", "rank_03"], ev, ctx)
    assert first.status is Status.OK
    assert second.sha256() == run.run("rank_03", ev, ctx).sha256()
    p = profile(second)
    other = profile(
        run.run("rank_03", ev, ctx.model_copy(update={"run_id": "another"}))
    )
    assert other.spatial == p.spatial and other.summary == p.summary
    assert p.case_id == ev.case_id and p.analysis_run_id == ctx.run_id
    assert p.evidence_id == ev.evidence_id
    assert p.parent_sha256 == ev.sha256 == sha256(data).hexdigest()
    assert p.parent_sha3_512 == ev.sha3_512
    assert p.spatial.response and p.spatial.mask
    for artifact in (p.spatial.response, p.spatial.mask):
        assert artifact.parent_sha256 == ev.sha256
        assert artifact.sha256 == sha256(artifact.raw()).hexdigest()
    assert reader.read_verified(ev) == data
    with pytest.raises(ValidationError):
        p.spatial.regions[0].area_px = 0


@pytest.mark.parametrize(
    "case", ["sha256", "sha3_512", "size", "uri", "reader", "mutable", "custody"]
)
def test_integrity_halts_before_dispatch(
    settings: Settings, case: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = pam()
    reader, ev, ctx = intake(settings, data)
    snapshot = Mock(return_value=data)
    if case == "reader":
        snapshot.side_effect = RuntimeError("private reader detail")
    if case == "mutable":
        snapshot.return_value = bytearray(data)
    if case != "custody":
        monkeypatch.setattr(reader, "read_verified", snapshot)
    updates: dict[str, dict[str, str | int]] = {
        "sha256": {"sha256": "1" * 64, "storage_uri": "urn:sha256:" + "1" * 64},
        "sha3_512": {"sha3_512": "1" * 128},
        "size": {"byte_size": len(data) + 1},
        "uri": {"storage_uri": "urn:other"},
        "custody": {"evidence_id": "different"},
    }
    bad = ev.model_copy(update=updates.get(case, {}))
    decode = Mock(side_effect=AssertionError("decoder must not run"))
    measure = Mock(side_effect=AssertionError("measurement must not run"))
    monkeypatch.setattr(aif, "decode_pam", decode)
    monkeypatch.setattr(aif, "measure", measure)
    registry = EngineRegistry()
    registry.register(aif.AifStage(reader, settings))
    (result,) = Orchestrator(registry).run_many(["rank_03", "rank_03"], bad, ctx)
    assert result.status is Status.INTEGRITY_FAILURE and not result.findings
    assert "private reader detail" not in result.model_dump_json()
    decode.assert_not_called()
    measure.assert_not_called()


@pytest.mark.parametrize(
    ("data", "code"),
    [
        (b"", "INVALID_PAM"),
        (b"P7\n", "INVALID_PAM"),
        (b"not an image", "INVALID_PAM"),
        (pam()[:-1], "INVALID_PAM"),
        (pam() + pam(), "INVALID_PAM"),
        (pam().replace(b"WIDTH 19", b"WIDTH 0"), "INVALID_PAM"),
        (pam().replace(b"WIDTH 19", b"WIDTH +19"), "INVALID_PAM"),
        (pam().replace(b"WIDTH 19", b"WIDTH 19\nWIDTH 19"), "INVALID_PAM"),
        (pam().replace(b"WIDTH 19", b"WIDTH " + b"1" * 512), "INVALID_PAM"),
        (pam().replace(b"WIDTH 19", b"WIDTH 1025"), "LIMIT_EXCEEDED"),
        (
            pam()
            .replace(b"WIDTH 19", b"WIDTH 512")
            .replace(b"HEIGHT 13", b"HEIGHT 129"),
            "LIMIT_EXCEEDED",
        ),
        (pam().replace(b"MAXVAL 255", b"MAXVAL 65535"), "UNSUPPORTED_PAM"),
        (pam().replace(b"MAXVAL 255", b"MAXVAL 100"), "UNSUPPORTED_PAM"),
        (pam().replace(b"GRAYSCALE", b"PALETTE"), "UNSUPPORTED_PAM"),
        (pam().replace(b"DEPTH 1", b"DEPTH 2"), "UNSUPPORTED_PAM"),
        (pam(mode="RGB_ALPHA")[:-1] + b"\x00", "UNSUPPORTED_PAM"),
        (pam(mode="RGB_ALPHA")[:-1] + b"\xfe", "UNSUPPORTED_PAM"),
    ],
)
def test_reject_bad_raster(settings: Settings, data: bytes, code: str) -> None:
    r = dispatch(settings, data)
    assert r.errors[0].code == code and not r.findings
    assert r.status is (
        Status.UNSUPPORTED if code == "UNSUPPORTED_PAM" else Status.ERROR
    )


@pytest.mark.parametrize("media", ["image/jpeg", "image/png", "video/webm"])
def test_do_not_assume_media_type(settings: Settings, media: str) -> None:
    assert dispatch(settings, pam(), media).status is Status.UNSUPPORTED


def test_no_phantom_forensics_or_models(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    forbidden = Mock(side_effect=AssertionError("no external tools"))
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    p = profile(dispatch(settings, pam(mode="RGB")))
    assert p.processing_device == "cpu" and not p.fallback_used
    assert p.provider.status == "UNAVAILABLE" and p.provider.device is None
    assert p.provider.model_digest is None and p.provider.output is None
    assert p.signals.adjpeg == "UNAVAILABLE_NO_JPEG_PROFILE"
    assert p.signals.cfa == "UNAVAILABLE_NO_VERIFIED_PATTERN"
    assert p.signals.prnu == "UNAVAILABLE_NO_VERIFIED_ANCHOR"
    assert p.signals.ms_ela == "UNSUPPORTED_NON_JPEG"
    assert p.spatial.mask is None
    forbidden.assert_not_called()


def test_local_ownership() -> None:
    owner = Path(str(aif.__file__))
    for path in (owner, *(owner.parent / "_imlf").glob("*.py")):
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, ast.ImportFrom):
                assert "engines" not in (node.module or "").split(".")
                if node.level == 1:
                    assert (node.module or "").split(".")[0] in {
                        "_imlf",
                        "geometry",
                        "signals",
                        "raster",
                    }
            elif isinstance(node, ast.Import):
                assert all("engines" not in item.name.split(".") for item in node.names)


def test_exact_limit_and_one_extra_row(settings: Settings) -> None:
    data = pam(256, 256, ((50, 16, 178, 128),), "RGB_ALPHA")
    p = profile(dispatch(settings, data))
    assert p.spatial.response and p.spatial.mask
    assert len(p.spatial.response.raw()) == 262144
    assert len(p.spatial.mask.raw()) == 65536
    assert p.spatial.regions[0].bbox == (50, 16, 178, 128)
    too_large = dispatch(
        Settings.for_offline_tests(settings.worm_root_dir.parent / "other"),
        pam(256, 257),
    )
    assert (
        too_large.status is Status.ERROR
        and too_large.errors[0].code == "LIMIT_EXCEEDED"
    )


def test_preflight_admission(settings: Settings) -> None:
    reader, ev, ctx = intake(settings, pam())
    forbidden = Mock(side_effect=AssertionError("no reader"))
    stage = aif.AifStage(forbidden, settings)
    oversized = ev.model_copy(update={"byte_size": 1024 * 1024 + 1})
    assert stage.run(oversized, ctx).errors[0].code == "LIMIT_EXCEEDED"
    dev = settings.model_copy(update={"env": "development"})
    assert aif.AifStage(forbidden, dev).run(ev, ctx).status is Status.ERROR
    assert (
        stage.run(ev, ctx.model_copy(update={"offline_only": False})).status
        is Status.ERROR
    )
    forbidden.read_verified.assert_not_called()
    # Model preferences are not a GPU request for this CPU signal calculation.
    gpu = settings.model_copy(update={"device": "cuda", "fallback_to_cpu": False})
    p = profile(
        aif.AifStage(reader, gpu).run(ev, ctx.model_copy(update={"device": "cuda"}))
    )
    assert (
        p.processing_device == "cpu"
        and not p.fallback_used
        and p.provider.device is None
    )


def test_fail_closed_on_decoder_exception(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        aif, "decode_pam", Mock(side_effect=RuntimeError("private decoder detail"))
    )
    result = dispatch(settings, pam())
    assert (
        result.status is Status.ERROR
        and result.errors[0].code == "ENGINE_ERROR"
        and not result.findings
    )
    assert "private decoder detail" not in result.model_dump_json()


@pytest.mark.parametrize("times", [(1, 11), (1, 2, 11)])
def test_timeout_drops_output(
    settings: Settings, monkeypatch: pytest.MonkeyPatch, times: tuple[int, ...]
) -> None:
    monkeypatch.setattr(aif, "monotonic", Mock(side_effect=times))
    result = dispatch(settings, pam())
    assert (
        result.status is Status.ERROR
        and result.errors[0].code == "TIMEOUT"
        and not result.findings
    )


def test_full_response_independent_border_reference(settings: Settings) -> None:
    w, h = 7, 5
    pixels = bytes((i * i * 13 + 5 * i + 21) % 256 for i in range(w * h))
    p = profile(dispatch(settings, pam(w, h)[: -w * h] + pixels))

    def at(x: int, y: int) -> int:
        return pixels[max(0, min(h - 1, y)) * w + max(0, min(w - 1, x))]

    expected = bytearray()
    for y in range(h):
        for x in range(w):
            avg = (at(x, y - 1) + at(x, y + 1) + at(x - 1, y) + at(x + 1, y)) / 4
            expected.extend(struct.pack("<f", abs(at(x, y) - avg) / 255))
    assert p.spatial.response and p.spatial.response.raw() == expected
