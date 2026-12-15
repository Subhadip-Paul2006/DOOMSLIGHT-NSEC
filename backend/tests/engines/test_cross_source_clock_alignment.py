"""Synthetic direct-clock tests. No real clock authority, capture or external tools."""

from __future__ import annotations

import io
import json
import os
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest
from doomslight_nsec import (
    EngineRegistry,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    Orchestrator,
    RankId,
    RegistrationError,
    Settings,
    UnknownEngineError,
)
from doomslight_nsec.engines import container_provenance_graph as cmms
from doomslight_nsec.engines import cross_source_clock_alignment as c
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from pydantic import ValidationError

NS = 10**9
ZERO = datetime(2026, 1, 1, tzinfo=timezone.utc)
DATA = b"\xff\xd8\xffsynthetic"
SHA = sha256(DATA).hexdigest()
IDS = {"case_id": "case", "evidence_id": "lab", "sha256": SHA}
UTC = c.TrustTier.ATOMIC
WALL = c.TrustTier.MUTABLE
META = c.TrustTier.METADATA


def time_at(ns: int) -> str:
    s, ns = divmod(ns, NS)
    return (ZERO + timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S") + f".{ns:09d}Z"


def observed(
    index: int = 0, t: int = 0, ref: bool = False, **kw: Any
) -> c.ClockObservation:
    return c.ClockObservation.model_validate(
        {
            "observation_id": ("r" if ref else "s") + str(index),
            "category": 1 if ref else 2,
            "tier": UTC if ref else WALL,
            "source_system": "synthetic-direct",
            "field": "readout",
            "clock_id": "reference" if ref else "camera",
            "domain": "utc" if ref else "wall",
            "provenance": "synthetic-fixture",
            "raw": time_at(t),
            "uncertainty_ns": 0,
            **kw,
        }
    )


def match(i: int, **kw: Any) -> c.AuthorizedAnchorMatch:
    return c.AuthorizedAnchorMatch.model_validate(
        {
            "match_id": f"m{i}",
            "event_id": f"event{i}",
            "authority": "test-lab",
            "source_id": f"s{i}",
            "reference_id": f"r{i}",
            "basis": "direct",
            "verified": True,
            "authorized": True,
            **kw,
        }
    )


def request(
    *obs: c.ClockObservation, anchors: tuple[c.AuthorizedAnchorMatch, ...] = ()
) -> c.TemporalRequest:
    return c.TemporalRequest.model_validate(
        {**IDS, "observations": obs, "anchors": anchors}
    )


def run(req: c.TemporalRequest) -> c.CstvTemporalVerificationResult:
    return c.verify(
        req, approved=frozenset(req.approval_digest(m) for m in req.anchors)
    )


def series(
    offsets: list[int], step: int = 30 * NS, radius: int = 0
) -> c.TemporalRequest:
    obs: list[c.ClockObservation] = []
    for i, offset in enumerate(offsets):
        obs.extend(
            (
                observed(i, step * i + offset, uncertainty_ns=radius),
                observed(i, step * i, True),
            )
        )
    return request(*obs, anchors=tuple(match(i) for i in range(len(offsets))))


def test_raw_identity_and_ns() -> None:
    raw = "1970-01-01T05:30:00.000000001+05:30"
    observation = observed(raw=raw, uncertainty_ns=2)
    result = run(request(observation))
    (node,) = result.nodes
    assert (node.center_ns, node.t_minus_ns, node.t_plus_ns) == (1, -1, 3)
    assert node.observation == observation and node.observation.raw == raw
    assert (node.evidence_id, node.sha256, node.case_id) == ("lab", SHA, "case")
    assert node.utc == "1970-01-01T00:00:00.000000001Z" and node.offset_s == 19800
    assert node.node_id == run(request(observation)).nodes[0].node_id
    assert result.status == "INSUFFICIENT_ANCHORS"
    corruptions: list[dict[str, object]] = [
        {"t_plus_ns": -1},
        {"center_ns": 2},
        {"node_id": "0" * 64},
    ]
    for bad in corruptions:
        with pytest.raises(ValidationError):
            c.TemporalIntervalNode.model_validate({**node.model_dump(), **bad})
    with pytest.raises(ValidationError):
        node.center_ns = 100  # type: ignore[misc]


@pytest.mark.parametrize(
    "bad",
    [
        {"category": 0},
        {"category": 18},
        {"category": True},
        {"category": 9},
        {"tier": UTC},
        {"tier": META},
        {"category": 10, "tier": META, "uncertainty_ns": 0},
        {"uncertainty_ns": -1},
        {"uncertainty_ns": 1.0},
        {"uncertainty_ns": True},
        {"clock_id": "  "},
        {"domain": "relative"},
        {"domain": "duration"},
        {"domain": "monotonic"},
        {"domain": "counter"},
    ],
)
def test_invalid_source(bad: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        observed(**bad)


@pytest.mark.parametrize(
    "value",
    [
        "3.25",
        "2026-02-29T12:34:56Z",
        "2026-01-01T23:59:60Z",
        "2026-01-01T01:00:00+14:01",
        "2026-01-01T12:34:56+01:60",
        "2026-01-01T12:34:56+99:00",
        "9999-12-31T23:59:59-01:00",
        "2026-01-01T12:34:56.1234567891Z",
        "2026-01-01 12:00:00 Europe/London",
        "2026-12:15T01:00:00Z",
    ],
)
def test_invalid_time_is_preserved(value: str) -> None:
    result = run(request(observed(raw=value)))
    assert not result.nodes and result.observations[0].raw == value and result.reasons
    assert result.status != "ALIGNED"


def test_catalogue_absence() -> None:
    result = run(request())
    assert [p.category for p in result.catalogue] == list(range(1, 18))
    assert not result.nodes and all(
        not p.available and p.reason for p in result.catalogue
    )
    assert {p.rank for p in result.catalogue} == {
        "rank_01",
        "rank_04",
        "rank_05",
        "rank_07",
        "rank_08",
    }
    assert not result.profiles and not result.offsets and result.reasons


def test_order_requires_disjoint_same_clock() -> None:
    result = run(
        request(
            observed(0, 0, uncertainty_ns=3),
            observed(1, 4, uncertainty_ns=1),
            observed(2, 7),
            observed(3, 8, True),
        )
    )
    a, b, d, e = (
        next(n for n in result.nodes if n.observation.observation_id == s)
        for s in ("s0", "s1", "s2", "r3")
    )
    assert c.compare(a, b) == "POSSIBLY_OVERLAPPING"
    assert (
        c.compare(a, d) == "DEFINITELY_BEFORE" and c.compare(d, a) == "DEFINITELY_AFTER"
    )
    assert c.compare(d, e) == "INDETERMINATE"
    assert len(result.relations) == 6


def test_one_anchor_offset_bounds() -> None:
    req = request(
        observed(t=42, uncertainty_ns=5),
        observed(ref=True, uncertainty_ns=2),
        anchors=(match(0),),
    )
    report = run(req)
    (offset,) = report.offsets
    assert (offset.lower_ns, offset.upper_ns, offset.point_ns) == (35, 49, None)
    assert (
        report.status == "INSUFFICIENT_ANCHORS" and report.profiles[0].drift_ppm is None
    )


@pytest.mark.parametrize("slope", [-35, 0, 47])
def test_direct_known_ppm_and_order(slope: int) -> None:
    req = series([7 * NS + i * 30_000 * slope for i in range(4)])
    report = run(req)
    assert report.status == "ALIGNED" and not report.resets
    (profile,) = report.profiles
    assert profile.drift_ppm == slope and profile.ppm_bounds == (slope, slope)
    assert profile.span_ns == 90 * NS and len(profile.match_ids) == 4
    assert report.offsets[0].point_ns == 7 * NS
    again = run(
        request(*reversed(req.observations), anchors=tuple(reversed(req.anchors)))
    )
    assert again.deterministic_canonical_json() == report.deterministic_canonical_json()
    assert (
        c.CstvTemporalVerificationResult.model_validate_json(report.model_dump_json())
        == report
    )


def test_no_pretend_point_estimate() -> None:
    (profile,) = run(series([0, 30_000, 60_000], radius=10)).profiles
    assert profile.ppm_bounds and profile.ppm_bounds[0] < 1 < profile.ppm_bounds[1]
    assert profile.drift_ppm is None


@pytest.mark.parametrize(
    "count,step,radius", [(1, 60, 0), (2, 60, 0), (3, 29, 0), (4, 30, NS)]
)
def test_not_enough_information(count: int, step: int, radius: int) -> None:
    result = run(series([0] * count, step * NS, radius))
    assert (
        result.status != "ALIGNED"
        and result.profiles[0].drift_ppm is None
        and result.reasons
    )


@pytest.mark.parametrize(
    "kw",
    [
        {"verified": False},
        {"authorized": False},
        {"basis": "unknown"},
        {"basis": "one_sided_delay"},
    ],
)
def test_untrusted_anchors(kw: dict[str, Any]) -> None:
    req = request(observed(), observed(ref=True), anchors=(match(0, **kw),))
    result = run(req)
    assert not result.offsets and result.excluded[0].reason
    req = request(observed(), observed(ref=True), anchors=(match(0),))
    assert not c.verify(req).offsets
    approved = frozenset([req.approval_digest(match(0))])
    changed = request(observed(t=1), observed(ref=True), anchors=(match(0),))
    assert not c.verify(changed, approved=approved).offsets


def test_no_pairing_by_proximity_or_weak_reference() -> None:
    assert not run(request(observed(), observed(ref=True))).offsets
    weak = observed(ref=True, category=10, tier=META, uncertainty_ns=NS)
    assert not run(request(observed(), weak, anchors=(match(0),))).offsets


def test_mixed_clocks_are_not_pooled() -> None:
    req = series([0, 0, 0])
    result = run(
        request(observed(clock_id="other"), *req.observations[1:], anchors=req.anchors)
    )
    assert len(result.profiles) == 2 and all(
        p.drift_ppm is None for p in result.profiles
    )
    assert result.status != "ALIGNED"


def test_conflict_same_event_and_reuse() -> None:
    req = series([0, 0, 0])
    with pytest.raises(ValidationError):
        request(*req.observations, anchors=(match(0), match(0)))
    for change in ({"event_id": "event1"}, {"reference_id": "r1"}, {"source_id": "s1"}):
        result = run(
            request(*req.observations, anchors=(match(0, **change), match(1), match(2)))
        )
        assert result.status == "ANCHOR_CONFLICT" and result.conflicts
        assert not result.profiles and not result.offsets
        assert (
            set(result.conflicts[0].match_ids) >= {"m0", "m1"}
            and len(result.observations) == 6
        )


def test_conflicting_residuals() -> None:
    result = run(series([0, 20_000, 0]))
    assert result.status == "ANCHOR_CONFLICT" and result.conflicts and not result.resets
    assert all(p.drift_ppm is None for p in result.profiles)


@pytest.mark.parametrize("jump", [3 * NS, -2 * NS, -80 * NS])
def test_clock_steps_split_without_accusation(jump: int) -> None:
    result = run(series([0, 0, 0, jump, jump, jump]))
    assert result.status == "CLOCK_RESET_DETECTED"
    (reset,) = result.resets
    assert (reset.before, reset.after) == ("m2", "m3")
    assert reset.direction == ("backward" if jump < 0 else "forward")
    assert reset.lower_ns <= jump <= reset.upper_ns
    assert [p.drift_ppm for p in result.profiles] == [0, 0]
    assert result.profiles[0].segment_id != result.profiles[1].segment_id
    assert "malicious" not in result.model_dump_json().lower()


def test_smooth_over_long_gap_and_broad_uncertainty() -> None:
    assert not run(series([0, 2 * NS, 4 * NS], step=100_000 * NS)).resets
    assert not run(series([0, NS, NS + 1], radius=NS)).resets
    outlier = run(series([0, 0, 500 * NS, 0, 0]))
    assert outlier.status != "ALIGNED" and len(outlier.resets) == 2


def test_explicit_zone_and_sign() -> None:
    values = ("2026:01:01 08:00:00+08:00", "2026:01:01 08:00:00+05:30")
    a, b = run(request(*(observed(i, raw=s) for i, s in enumerate(values)))).nodes
    assert b.center_ns - a.center_ns == 9000 * NS and a.center_ns == 1767225600 * NS


def test_timezone_disambiguation_needs_absolute_constraint() -> None:
    obs = observed(raw="2026:01:01 08:00:00")
    for anchors in ((), (match(0),)):
        result = run(request(obs, observed(ref=True), anchors=anchors))
        assert result.status == "TIMEZONE_AMBIGUOUS" and not result.offsets
        assert len(result.hypotheses[0].remaining) == 7 and len(result.nodes) == 1
    strict = (match(0, basis="absolute_utc"),)
    req = request(obs, observed(ref=True), anchors=strict)
    resolved = run(req)
    assert resolved.hypotheses[0].remaining == (28800,)
    assert resolved.offsets[0].point_ns == 0
    assert c.verify(req).status == "TIMEZONE_AMBIGUOUS"
    failed = run(request(obs, observed(ref=True, t=9 * NS), anchors=strict))
    assert failed.status == "TIMEZONE_CONFLICT" and not failed.offsets
    assert not failed.hypotheses[0].remaining and failed.conflicts


def lab(
    settings: Settings, data: bytes = DATA
) -> tuple[custody.EvidenceCustodyEngine, EvidenceDescriptor, ExecutionContext]:
    gate = custody.EvidenceCustodyEngine(settings, clock=lambda: ZERO)
    req = custody.IntakeRequest(
        case_id="case",
        evidence_id="lab",
        exhibit_label="fixture",
        acquisition_method="synthetic",
        source_description="test",
        collector_id="unit",
        party="lab",
        media_type="application/octet-stream",
        declared_size=len(data),
        idempotency_key="initial",
        declared_metadata={"anchors": ["not-an-authorization"]},
    )
    ev = gate.register_original(req, io.BytesIO(data)).evidence
    return (
        gate,
        ev,
        ExecutionContext(
            case_id="case",
            run_id="run",
            seed=1,
            device="cpu",
            temp_dir=settings.worm_root_dir.parent,
        ),
    )


def test_registry_and_provenance(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    gate, ev, ctx = lab(settings)
    reg = EngineRegistry()
    req = series([0, 0, 0])
    engine = c.CstvEngine(
        gate,
        fixture=req,
        approved=frozenset(req.approval_digest(a) for a in req.anchors),
    )
    reg.register(gate)
    reg.register(engine)
    assert reg.lookup_by_engine_id("cstv") is engine and reg.lookup("rank_09") is engine
    d = engine.descriptor
    assert (
        d.queue_name == "CPU_FORENSIC_HEAVY"
        and d.stage_id == "temporal_verification"
        and d.timeout_s == 300
    )
    for changed in (
        {"rank_id": RankId.RANK_08, "stage_id": "other"},
        {"rank_id": RankId.RANK_08, "engine_id": "other"},
    ):
        fake = Mock()
        fake.descriptor = d.model_copy(update=changed)
        with pytest.raises(RegistrationError):
            reg.register(fake)
    with pytest.raises(UnknownEngineError):
        reg.lookup("rank_08")
    db = settings.worm_root_dir / "custody.sqlite3"
    before = db.read_bytes()
    with monkeypatch.context() as m:
        for target in (
            "socket.socket",
            "socket.getaddrinfo",
            "subprocess.Popen",
            "os.system",
        ):
            m.setattr(target, Mock(side_effect=AssertionError("external operation")))
        orchestrator = Orchestrator(reg)
        first, second = orchestrator.run_many(("rank_01", "rank_09"), ev, ctx)
        assert first.status is second.status is ExecutionStatus.OK
        assert second.sha256() == orchestrator.run("rank_09", ev, ctx).sha256()
    (finding,) = second.findings
    payload = finding.payload
    assert (
        payload["analysis_run_id"] == ctx.run_id
        and payload["config_version"] == ctx.config_digest()
    )
    assert (
        payload["model_version"] == d.version
        and payload["input_artifact_hash"] == ev.sha256
    )
    assert payload["case_id"] == ev.case_id and payload["evidence_id"] == ev.evidence_id
    assert finding.confidence is None and finding.provenance_sha256 == ev.sha256
    report = c.CstvTemporalVerificationResult.model_validate(payload["report"])
    assert report.ingestion and not report.ingestion.trusted_time
    assert not any(item.available for item in report.catalogue)
    assert gate.read_verified(ev) == DATA and db.read_bytes() == before
    assert c.CstvEngine(gate).run(ev, ctx).status is ExecutionStatus.ABSTAINED


def test_cmms_integration(settings: Settings, tmp_path: Path) -> None:
    paths = {}
    for tool in cmms.Tool:
        file = tmp_path / (tool.value + (".exe" if os.name == "nt" else ""))
        file.write_bytes(b"fake runner only")
        file.chmod(0o755)
        paths[tool.value + "_binary"] = str(file)
    cfg = Settings.model_validate({**settings.model_dump(), **paths})
    data = bytes.fromhex("000000106674797069736f6d00000000")
    gate, ev, ctx = lab(cfg, data)

    def fake(executable: Path, arguments: tuple[str, ...], data: bytes) -> bytes:
        file, args, content = executable, arguments, data
        if args[-1] in ("-ver", "-version"):
            return b"13.2" if file.stem == "exiftool" else b"ffprobe version 7.2"
        assert content == bytes.fromhex("000000106674797069736f6d00000000")
        if file.stem == "exiftool":
            return json.dumps(
                [
                    {
                        "EXIF:ExifIFD:DateTimeOriginal": "2026:01:01 12:00:00",
                        "XMP:XMP-xmp:CreateDate": "2026-01-01T00:00:00.123456789Z",
                        "QuickTime:MovieHeader:CreateDate": "2026-01-01T00:00:04Z",
                    }
                ]
            ).encode()
        return b'{"format":{"format_name":"mov","duration":"3.5","tags":{"creation_time":"2025-10-01T00:00:00Z"}},"streams":[]}'

    reg = EngineRegistry()
    reg.register(gate)
    reg.register(
        cmms.CmmsMetadataEngine(gate, cfg, selected=tuple(cmms.Tool), runner=fake)
    )
    orchestrator = Orchestrator(reg)
    prior, raw = orchestrator.run_many(("rank_01", "rank_07"), ev, ctx)
    assert prior.status is raw.status is ExecutionStatus.OK
    projection = cmms.timestamps_from_result(raw)
    reg.register(c.CstvEngine(gate, metadata=projection))
    result = orchestrator.run("rank_09", ev, ctx)
    assert result.status is ExecutionStatus.ABSTAINED and result.abstention_reason
    report = c.CstvTemporalVerificationResult.model_validate(
        result.findings[0].payload["report"]
    )
    assert report.metadata == projection and report.status == "ANCHOR_CONFLICT"
    assert report.conflicts and not report.offsets and not report.profiles
    assert len(report.hypotheses) == 1 and len(report.hypotheses[0].remaining) == 7
    assert {o.category for o in report.observations} == {7, 10, 12}
    assert {p.category for p in report.catalogue if p.available} == {7, 10, 12}
    assert {n.observation.category for n in report.nodes} == {7, 12}
    assert any(
        f.raw_value == "3.5" and f.trust == "TOOL_REPORTED" for f in projection.fields
    )
    assert all(n.observation.tier in (META, WALL) for n in report.nodes)
    for change in (
        {"sha256": "0" * 64},
        {"sha3_512": "0" * 128},
        {"run_id": "other"},
        {"case_id": "other"},
        {"config_digest": "f" * 64},
    ):
        broken = c.CstvEngine(gate, metadata=projection.model_copy(update=change))
        assert broken.run(ev, ctx).status is ExecutionStatus.INTEGRITY_FAILURE


def test_complete_hash_gate_and_stop(settings: Settings) -> None:
    data = bytes(4 * 1024 * 1024) + b"tail"
    cfg = Settings.model_validate(
        {
            **settings.model_dump(),
            "execution_policy": {"max_synthetic_input_bytes": len(data)},
        }
    )
    gate, ev, ctx = lab(cfg, data)
    reg = EngineRegistry()
    reg.register(c.CstvEngine(gate))
    orch = Orchestrator(reg, execution_policy=cfg.execution_policy)
    assert orch.run("rank_09", ev, ctx).status is ExecutionStatus.ABSTAINED
    invalid_descriptors: tuple[dict[str, object], ...] = (
        {"sha256": "a" * 64},
        {"sha3_512": "a" * 128},
        {"evidence_id": "other"},
        {"declared_metadata": {}},
    )
    for updates in invalid_descriptors:
        assert (
            orch.run("rank_09", ev.model_copy(update=updates), ctx).status
            is ExecutionStatus.INTEGRITY_FAILURE
        )
    forged = Mock()
    forged.read_with_ingestion.return_value = (
        data[:-1] + b"X",
        gate.read_with_ingestion(ev)[1],
    )
    assert c.CstvEngine(forged).run(ev, ctx).status is ExecutionStatus.INTEGRITY_FAILURE
    path = cfg.worm_root_dir / "sha256" / ev.sha256[:2] / ev.sha256[2:4] / ev.sha256
    path.write_bytes(data[:-1] + b"X")  # deliberate test-only bit change beyond 4 MiB
    (result,) = orch.run_many(["rank_09", "rank_08"], ev, ctx)
    assert result.status is ExecutionStatus.INTEGRITY_FAILURE and not result.findings
    assert not result.errors[0].retryable


def test_budget_and_schema(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    gate, ev, ctx = lab(settings)
    with pytest.raises(ValidationError):
        request(*(observed(i) for i in range(201)))
    with pytest.raises(ValidationError):
        series([0] * 65)
    with pytest.raises(ValidationError):
        request(observed(), observed(1, source_system="replacement"))
    with pytest.raises(ValidationError):
        request(observed(), observed())
    req = series([0] * 33)
    engine = c.CstvEngine(
        gate,
        fixture=req,
        approved=frozenset(req.approval_digest(a) for a in req.anchors),
    )
    assert engine.run(ev, ctx).errors[0].code == "LIMIT_EXCEEDED"
    bad = request(observed()).model_copy(
        update={"observations": (observed(), observed())}
    )
    result = c.CstvEngine(gate, fixture=bad).run(ev, ctx)
    assert (
        result.errors[0].code == "SCHEMA_VALIDATION_FAILURE"
        and not result.errors[0].retryable
    )
    monkeypatch.setattr(c, "monotonic", lambda: -1000)
    assert c.CstvEngine(gate).run(ev, ctx).errors[0].code == "LIMIT_EXCEEDED"


def test_lp_reference_objective_only() -> None:
    # Dimensional check for the documented future one-sided offset LP.
    # Exact line, then one delayed capture (negative residual in S-R).
    t = (0, 1, 2)
    coefficients = (sum(t), len(t))
    assert coefficients == (3, 3)
    for y in ((2, 4, 6), (2, 3, 6)):
        alpha, beta = 2, 2
        residuals = [alpha * x + beta - v for x, v in zip(t, y, strict=True)]
        assert min(residuals) >= 0
        objective = alpha * coefficients[0] + beta * coefficients[1] - sum(y)
        assert objective == sum(residuals) == 4 - y[1]
        # At both endpoints feasibility requires b>=2 and 2a+b>=6;
        # summing and multiplying by 3/2 proves 3a+3b>=12.
        assert objective == 12 - sum(y)


def test_reference_switch_is_not_a_shared_alignment() -> None:
    req = series([0, 0, 0, 3 * NS, 3 * NS, 3 * NS])
    observations = tuple(
        o.model_copy(update={"clock_id": "other-reference"})
        if o.observation_id in ("r3", "r4", "r5")
        else o
        for o in req.observations
    )
    result = run(request(*observations, anchors=req.anchors))
    assert (
        result.status == "ANCHOR_CONFLICT" and result.conflicts and not result.profiles
    )


def test_discontinuity_disables_clock_order() -> None:
    result = run(series([0, 0, 0, -80 * NS, -80 * NS, -80 * NS]))
    source = {n.node_id for n in result.nodes if n.observation.clock_id == "camera"}
    assert source and all(
        r.relation == "INDETERMINATE"
        for r in result.relations
        if r.left in source or r.right in source
    )
    with pytest.raises(ValidationError):
        c.CstvTemporalVerificationResult.model_validate(
            result.model_copy(
                update={
                    "resets": (
                        result.resets[0].model_copy(update={"direction": "forward"}),
                    )
                }
            )
        )


def test_report_integrity() -> None:
    result = run(series([0, 0, 0]))
    assert len(result.offsets) == 3
    for key in ("anchors", "offsets", "nodes", "relations"):
        with pytest.raises(ValidationError):
            c.CstvTemporalVerificationResult.model_validate(
                result.model_copy(update={key: ()})
            )
    offset = result.offsets[0].model_copy(update={"match_id": "dangling"})
    with pytest.raises(ValidationError):
        c.CstvTemporalVerificationResult.model_validate(
            result.model_copy(update={"offsets": (offset, *result.offsets[1:])})
        )


def test_maximum_pair_count() -> None:
    report = run(request(*(observed(i, i) for i in range(200))))
    assert len(report.relations) == 19_900 and report.status == "INSUFFICIENT_ANCHORS"
