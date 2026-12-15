"""End-to-end synthetic custody -> exact grouping -> candidate-only triage."""

from __future__ import annotations

import ast
import io
import subprocess
from hashlib import sha3_512, sha256
from pathlib import Path
from unittest.mock import Mock

import pytest
from doomslight_nsec import (
    EngineRegistry,
    EvidenceDescriptor,
    ExecutionContext,
    Orchestrator,
    ResultEnvelope,
    Settings,
)
from doomslight_nsec import ExecutionStatus as Status
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from doomslight_nsec.engines import image_tamper_localization as aif
from doomslight_nsec.engines import perceptual_hash_triage as triage
from doomslight_nsec.image_raster import PamDecoder
from doomslight_nsec.temporal_handoff import TemporalEvidenceReader
from pydantic import ValidationError

PAM = "image/x-portable-arbitrarymap"


def pam(
    mode: str = "GRAYSCALE",
    width: int = 128,
    height: int = 104,
    level: int | None = None,
    pattern: int = 0,
) -> bytes:
    depth = {"GRAYSCALE": 1, "RGB": 3, "RGB_ALPHA": 4}[mode]
    header = (
        f"P7\nWIDTH {width}\nHEIGHT {height}\nDEPTH {depth}\n"
        f"MAXVAL 255\nTUPLTYPE {mode}\nENDHDR\n"
    ).encode()
    pixels = bytearray()
    for y in range(height):
        for x in range(width):
            value = (
                level
                if level is not None
                else 255
                * int(
                    (x // (12 + pattern) + y // (13 - pattern)) % 2 == 0
                    and x > 9
                    and y > 8
                )
            )
            pixels.extend(bytes([value]) * min(3, depth))
            if depth == 4:
                pixels.append(255)
    return header + pixels


def register(
    reader: custody.EvidenceCustodyEngine, key: str, data: bytes, media: str = PAM
) -> EvidenceDescriptor:
    return reader.register_original(
        custody.IntakeRequest(
            case_id="case",
            evidence_id=key,
            media_type=media,
            collector_id="lab",
            acquisition_method="generated",
            exhibit_label="sample",
            source_description="fixture",
            party="test",
            declared_size=len(data),
            idempotency_key=key,
            declared_metadata={"sample": key, "nested": [1, 2]},
        ),
        io.BytesIO(data),
    ).evidence


def run(
    settings: Settings,
    reader: TemporalEvidenceReader,
    batch: tuple[EvidenceDescriptor, ...],
    decoder: PamDecoder = aif.decode_pam_snapshot,
) -> ResultEnvelope:
    registry = EngineRegistry()
    registry.register(
        triage.PerceptualHashTriage(reader, settings, decoder, peers=batch[1:])
    )
    ctx = ExecutionContext(
        run_id="test",
        case_id="case",
        seed=2,
        device="cpu",
        temp_dir=settings.worm_root_dir.parent,
    )
    return Orchestrator(registry).run("rank_17", batch[0], ctx)


def report(result: ResultEnvelope) -> triage.TriageReport:
    assert result.status is Status.OK, result.errors
    (finding,) = result.findings
    assert finding.confidence is None
    return triage.TriageReport.model_validate(finding.payload["report"])


def test_exact_then_reencoded_and_near_miss(settings: Settings) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    data = (pam(), pam("RGB"), pam(), pam("RGB_ALPHA"), pam(pattern=1))
    batch = tuple(
        register(reader, key, raw) for key, raw in zip("ebcad", data, strict=True)
    )
    decode = Mock(wraps=aif.decode_pam_snapshot)
    result = report(run(settings, reader, batch, decode))
    assert decode.call_count == 4
    assert len(result.groups) == 4
    (same,) = (g for g in result.groups if g.kind == "EXACT_CONTENT_DUPLICATE")
    assert [m.evidence.evidence_id for m in same.members] == ["c", "e"]
    assert [(e.left, e.right, e.distance) for e in result.edges] == [
        ("a", "b", 0),
        ("a", "c", 0),
        ("a", "e", 0),
        ("b", "c", 0),
        ("b", "e", 0),
    ]
    assert result.components == (("a", "b", "c", "e"),)
    assert [g.identity for g in result.groups] == sorted(
        {(sha256(raw).hexdigest(), sha3_512(raw).hexdigest(), len(raw)) for raw in data}
    )
    assert [
        g.image.status
        for g in result.groups
        if g.members[0].evidence.evidence_id == "d"
    ] == ["NO_CANDIDATE_WITHIN_THRESHOLD"]
    near_miss = next(
        g.image.fingerprint
        for g in result.groups
        if g.members[0].evidence.evidence_id == "d"
    )
    assert same.image.fingerprint and near_miss
    assert (
        min(
            (int(x, 16) ^ int(y, 16)).bit_count()
            for x in same.image.fingerprint.variants
            for y in near_miss.variants
        )
        == 102
    )
    by_id = {m.evidence.evidence_id: m for g in result.groups for m in g.members}
    for source, raw in zip(batch, data, strict=True):
        assert by_id[source.evidence_id].evidence == source
        assert (
            by_id[source.evidence_id].event_id
            == reader.events(source.evidence_id)[0].event_id
        )
        assert reader.read_verified(source) == raw
        assert reader.derivatives(source.evidence_id) == ()
    assert report(run(settings, reader, batch[::-1])) == result
    assert report(run(settings, reader, batch)) == result

    assert (
        result.deterministic_canonical_json()
        == report(
            run(settings, reader, batch[2:] + batch[:2])
        ).deterministic_canonical_json()
    )
    assert "blake3" not in result.model_dump_json().lower()
    assert all(e.kind == "NEAR_DUPLICATE_CANDIDATE" for e in result.edges)
    for term in (
        "AUTHENTIC",
        "FAKE",
        "MANIPULATED",
        "TAMPERED",
        "ORIGINAL",
        "VERIFIED_DERIVATIVE",
        "SAME_SOURCE",
    ):
        assert f'"{term}"' not in result.model_dump_json()
    first = result.edges[0]
    with pytest.raises(ValidationError):
        triage.TriageReport.model_validate(
            result.model_copy(
                update={
                    "edges": (
                        first.model_copy(
                            update={"left_view": "rot90", "right_view": "rot90"}
                        ),
                        *result.edges[1:],
                    )
                }
            )
        )
    with pytest.raises(ValidationError):
        result.radius = 0  # type: ignore[misc,assignment]
    with pytest.raises(TypeError):
        by_id["a"].evidence.declared_metadata["sample"] = "change"  # type: ignore[index]


@pytest.mark.parametrize(
    "field",
    [
        "sha256",
        "sha3_512",
        "byte_size",
        "metadata",
        "event",
        "missing",
        "mutable",
        "reader",
        "uri",
        "case",
    ],
)
def test_halt_entire_batch_before_decode(settings: Settings, field: str) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    raw = pam()
    a, z = [register(reader, key, raw) for key in ("a", "z")]
    real = reader.read_with_ingestion
    calls = []

    def read(ev: EvidenceDescriptor) -> object:
        calls.append(ev.evidence_id)
        if ev == a:
            return real(ev)
        data, event = real(z)
        if field == "reader":
            raise RuntimeError("sensitive")
        if field == "missing":
            return b"", event
        if field == "mutable":
            return bytearray(data), event
        if field == "metadata":
            return real(ev)
        if field == "event":
            return data, real(a)[1]
        return data, event.model_copy(update={"sha256": ev.sha256})

    replacement: dict[str, dict[str, object]] = {
        "sha256": {"sha256": "0" * 64, "storage_uri": "urn:sha256:" + "0" * 64},
        "sha3_512": {"sha3_512": "0" * 128},
        "byte_size": {"byte_size": len(raw) - 1},
        "uri": {"storage_uri": "file:refused"},
        "case": {"case_id": "other"},
        "metadata": {"declared_metadata": {}},
    }
    altered = EvidenceDescriptor.model_validate(
        {**z.model_dump(), **replacement.get(field, {})}
    )
    decoder = Mock(side_effect=AssertionError("no image reads"))
    provider = Mock(read_with_ingestion=Mock(side_effect=read))
    result = run(settings, provider, (a, altered), decoder)
    assert result.status is Status.INTEGRITY_FAILURE and not result.findings
    assert "sensitive" not in result.model_dump_json()
    decoder.assert_not_called()
    assert calls == (["a"] if field in ("uri", "case") else ["a", "z"])
    assert reader.read_verified(z) == raw


def test_each_sibling_media_type_checked(settings: Settings) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    a = register(reader, "a", pam(), "image/jpeg")
    b = register(reader, "b", pam())
    c = register(reader, "c", pam("RGB"))
    d = register(reader, "d", pam("RGB"), "video/mp4")
    decode = Mock(wraps=aif.decode_pam_snapshot)
    result = report(run(settings, reader, (a, b, c, d), decode))
    (edge,) = result.edges
    assert (edge.left, edge.right) == ("b", "c")
    assert {
        m.evidence.evidence_id
        for g in result.groups
        for m in g.members
        if m.media_status == "UNSUPPORTED_IMAGE"
    } == {"a", "d"}
    assert decode.call_count == 2
    assert all(g.kind == "EXACT_CONTENT_DUPLICATE" for g in result.groups)


@pytest.mark.parametrize(
    ("data", "media", "reason"),
    [
        (b"not-pam", PAM, "INVALID_PAM"),
        (b"", PAM, "INVALID_PAM"),
        (pam()[:-1], PAM, "INVALID_PAM"),
        (pam() + b"x", PAM, "INVALID_PAM"),
        (pam(), "image/jpeg", "UNSUPPORTED_MEDIA_TYPE"),
        (pam("RGB_ALPHA")[:-1] + b"\x00", PAM, "UNSUPPORTED_PAM"),
        (pam().replace(b"MAXVAL 255", b"MAXVAL 256"), PAM, "UNSUPPORTED_PAM"),
        (pam(width=1025, height=1), PAM, "PIXEL_LIMIT"),
        (pam(width=257, height=256), PAM, "PIXEL_LIMIT"),
        (pam(width=63), PAM, "TOO_SMALL"),
        (pam(level=0), PAM, "LOW_DETAIL"),
        (pam(pattern=6), PAM, "LOW_DETAIL"),
    ],
    ids=[
        "garbage",
        "empty",
        "truncated",
        "trailing",
        "media",
        "alpha",
        "range",
        "side",
        "area",
        "short",
        "black",
        "texture",
    ],
)
def test_exact_identity_survives_unusable_images(
    settings: Settings, data: bytes, media: str, reason: str
) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    batch = tuple(register(reader, key, data, media) for key in ("one", "two"))
    result = report(run(settings, reader, batch))
    (group,) = result.groups
    assert group.kind == "EXACT_CONTENT_DUPLICATE" and group.image.reason == reason
    assert (
        group.image.fingerprint is None and not result.edges and not result.components
    )


def test_repeated_id_and_batch_overflow(settings: Settings) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    evidence = register(reader, "item", pam())
    provider = Mock()
    for count, code in ((2, "DUPLICATE_EVIDENCE_ID"), (17, "SEARCH_INCOMPLETE")):
        result = run(settings, provider, (evidence,) * count)
        assert (
            result.status is Status.ERROR
            and result.errors[0].code == code
            and not result.findings
        )
    oversized = evidence.model_copy(update={"evidence_id": "x" * 129})
    result = run(settings, provider, (oversized,))
    assert not result.findings and result.errors[0].code == "SEARCH_INCOMPLETE"
    provider.read_with_ingestion.assert_not_called()
    boundary = register(reader, "a" * 128, pam("RGB"))
    assert len(report(run(settings, reader, (boundary, evidence))).edges) == 1


def test_full_batch_all_pairs(settings: Settings) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    batch = []
    for i in range(16):
        # Different R values in a black pixel keep rounded luminance at 0.
        raw = bytearray(pam("RGB"))
        raw[raw.index(b"ENDHDR\n") + 7 + 3 * i] = 1
        batch.append(register(reader, str(i), bytes(raw)))
    result = report(run(settings, reader, tuple(reversed(batch))))
    assert (
        len(result.groups) == 16
        and len(result.edges) == 120
        and len(result.components) == 1
    )
    assert all(edge.distance == 0 for edge in result.edges)


def test_limit_and_timeout(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    a = register(reader, "a", pam())
    limited = settings.model_copy(
        update={
            "execution_policy": settings.execution_policy.model_copy(
                update={"max_synthetic_input_bytes": a.byte_size - 1}
            )
        }
    )
    decoder = Mock()
    assert run(limited, reader, (a,), decoder).errors[0].code == "SEARCH_INCOMPLETE"
    monkeypatch.setattr(triage, "monotonic", Mock(side_effect=[0, 1, 12]))
    stopped = run(settings, reader, (a,), decoder)
    assert not stopped.findings and stopped.errors[0].code == "SEARCH_INCOMPLETE"
    decoder.assert_not_called()


def test_unexpected_failure_discards_matches(settings: Settings) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    batch = tuple(
        register(reader, str(i), pam(mode))
        for i, mode in enumerate(("GRAYSCALE", "RGB", "RGB_ALPHA"))
    )
    decoder = Mock(
        side_effect=[aif.decode_pam_snapshot(pam())] * 2 + [RuntimeError("private")]
    )
    result = run(settings, reader, batch, decoder)
    assert result.status is Status.ERROR and result.errors[0].code == "ENGINE_ERROR"
    assert not result.findings and "private" not in result.model_dump_json()


def test_only_local_contracts(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    reader = custody.EvidenceCustodyEngine(settings)
    a = register(reader, "a", pam())
    sources = [
        Path(triage.__file__),
        *Path(triage.__file__).with_name("_triage").glob("*.py"),
        Path(triage.__file__).parents[1] / "image_raster.py",
    ]
    allowed = {
        "__future__",
        "hashlib",
        "time",
        "math",
        "statistics",
        "typing",
        "re",
        "dataclasses",
        "collections",
        "pydantic",
    }
    for source in sources:
        code = source.read_text(encoding="utf-8")
        assert ".env" not in code.replace("self._settings.env", "")
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom):
                module = (node.module or "").split(".")[0]
                if node.level:
                    assert module in {
                        "forensic_contracts",
                        "image_raster",
                        "temporal_handoff",
                        "runtime_settings",
                        "_triage",
                        "contracts",
                    }
                else:
                    assert module in allowed
            elif isinstance(node, ast.Import):
                assert all(n.name.split(".")[0] in allowed for n in node.names)
    monkeypatch.setattr(
        subprocess, "Popen", Mock(side_effect=AssertionError("no commands"))
    )
    result = run(settings, reader, (a,))
    (finding,) = result.findings
    assert (
        finding.payload["report_sha256"]
        == sha256(report(result).deterministic_canonical_json()).hexdigest()
    )
