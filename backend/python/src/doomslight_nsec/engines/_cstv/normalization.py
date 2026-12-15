"""Calendar coordinates, policy checks and conservative timezone hypotheses."""

from __future__ import annotations

from itertools import combinations
from time import monotonic

from ...forensic_contracts import RankId
from ...temporal_handoff import ExtractedContainerTimestamps, TemporalField
from .contracts import (
    NS,
    SOURCES,
    ZONES,
    AuthorizedAnchorMatch,
    Capability,
    ClockConflict,
    ClockObservation,
    Exclusion,
    Hypotheses,
    Relation,
    TemporalIntervalNode,
    TemporalRequest,
    TrustTier,
    digest,
    iso,
    parse,
)


def check(deadline: float) -> None:
    if monotonic() >= deadline:
        raise TimeoutError("temporal budget exhausted")


def compare(a: TemporalIntervalNode, b: TemporalIntervalNode) -> Relation:
    """Order readings, not real events on different or uncalibrated clocks."""
    if (
        a.case_id,
        a.evidence_id,
        a.sha256,
        a.observation.clock_id,
        a.observation.source_system,
        a.observation.domain,
    ) != (
        b.case_id,
        b.evidence_id,
        b.sha256,
        b.observation.clock_id,
        b.observation.source_system,
        b.observation.domain,
    ):
        return "INDETERMINATE"
    if a.t_plus_ns < b.t_minus_ns:
        return "DEFINITELY_BEFORE"
    if a.t_minus_ns > b.t_plus_ns:
        return "DEFINITELY_AFTER"
    return "POSSIBLY_OVERLAPPING"


def conflict(
    reason: str, *matches: AuthorizedAnchorMatch, observations: tuple[str, ...] = ()
) -> ClockConflict:
    ids = tuple(sorted(m.match_id for m in matches))
    obs = tuple(
        sorted(
            set(observations)
            | {v for m in matches for v in (m.source_id, m.reference_id)}
        )
    )
    return ClockConflict(
        conflict_id=digest(reason, ids, obs),
        reason=reason,
        match_ids=ids,
        observation_ids=obs,
    )


def _category(field: TemporalField) -> int | None:
    # FFprobe tags alone do not identify a specific ISO box. Never infer an
    # mdhd, mvhd or tkhd solely from duration, stream index or creation_time.
    group, _, tag = field.source_key.rpartition(":")
    if field.source == "EXIF" and tag == "DateTimeOriginal":
        return 10
    if field.source == "XMP" and tag in ("CreateDate", "ModifyDate"):
        return 12
    if field.source == "QUICKTIME" and tag in ("CreateDate", "ModifyDate"):
        if group.split(":")[:2] == ["QuickTime", "MovieHeader"]:
            return 7
        if group.split(":")[:2] == ["QuickTime", "TrackHeader"]:
            return 8
    return None


def metadata_observations(
    metadata: ExtractedContainerTimestamps,
) -> tuple[ClockObservation, ...]:
    converted = []
    for f in metadata.fields:
        category = _category(f)
        if not category or f.raw_value is None or f.raw_sha256 is None:
            continue
        _, _, tier, radius = SOURCES[category - 1]
        if radius is None:
            raise ValueError("no source precision")
        key = digest(
            "cmms", f.tool, f.source, f.source_key, f.stream_index, f.raw_sha256
        )
        converted.append(
            ClockObservation(
                observation_id=key,
                clock_id="cmms:" + key,
                source_system=f.source,
                field=f.source_key,
                raw=f.raw_value,
                category=category,
                tier=tier,
                domain="wall",
                uncertainty_ns=radius,
                provenance=f.raw_sha256,
                origin="cmms",
            )
        )
    return tuple(converted)


def catalogue(req: TemporalRequest) -> tuple[Capability, ...]:
    present = {o.category for o in req.observations if o.origin == "cmms"}
    result = []
    for k, (name, rank, tier, radius) in enumerate(SOURCES, 1):
        if rank in (RankId.RANK_04, RankId.RANK_05, RankId.RANK_08):
            reason = f"NOT_AVAILABLE: {rank.value} provider not integrated"
        elif k == 2:
            reason = "NOT_AVAILABLE: local intake clock has no independently verified time bound"
        elif k == 9:
            reason = "NOT_AVAILABLE: relative time is not UTC"
        elif k in present:
            reason = (
                "Metadata observation only; interpretation and trust remain separate"
            )
        else:
            reason = f"NOT_AVAILABLE: no typed {rank.value} source supplied"
        result.append(
            Capability(
                category=k,
                rank=rank,
                tier=tier,
                name=name,
                radius_ns=radius,
                available=k in present,
                reason=reason,
            )
        )
    return tuple(result)


def _node(
    req: TemporalRequest, obs: ClockObservation, wall: int, zone: int
) -> TemporalIntervalNode:
    center = wall - zone * NS
    if (
        not -(2**63)
        <= center - obs.uncertainty_ns
        <= center + obs.uncertainty_ns
        < 2**63
    ):
        raise ValueError("unsupported date")
    return TemporalIntervalNode(
        case_id=req.case_id,
        evidence_id=req.evidence_id,
        sha256=req.sha256,
        node_id=digest(
            req.case_id, req.evidence_id, req.sha256, obs.model_dump(mode="json"), zone
        ),
        observation=obs,
        offset_s=zone,
        center_ns=center,
        t_minus_ns=center - obs.uncertainty_ns,
        t_plus_ns=center + obs.uncertainty_ns,
        utc=iso(center),
    )


def authorize(
    req: TemporalRequest, approved: frozenset[str]
) -> tuple[list[AuthorizedAnchorMatch], list[Exclusion]]:
    lookup = {o.observation_id: o for o in req.observations}
    accepted = []
    excluded = []
    for match in req.anchors:
        s, r = lookup.get(match.source_id), lookup.get(match.reference_id)
        if (
            not match.verified
            or not match.authorized
            or req.approval_digest(match) not in approved
        ):
            reason = "Missing verification or independent match authorization"
        elif match.basis not in ("direct", "absolute_utc"):
            reason = "Undocumented or one-sided latency basis"
        elif (
            not s
            or not r
            or s.clock_id == r.clock_id
            or s.tier is TrustTier.ATOMIC
            or r.tier is not TrustTier.ATOMIC
        ):
            reason = "Missing, identical or untrusted clock endpoint"
        else:
            accepted.append(match)
            continue
        excluded.append(Exclusion(match_id=match.match_id, reason=reason))
    return accepted, excluded


def normalize(
    req: TemporalRequest,
    accepted: list[AuthorizedAnchorMatch],
    conflicts: list[ClockConflict],
    reasons: list[str],
    deadline: float,
) -> tuple[dict[str, TemporalIntervalNode], list[Hypotheses]]:
    nodes: dict[str, TemporalIntervalNode] = {}
    naive: list[tuple[ClockObservation, int]] = []
    hypotheses = []
    for obs in req.observations:
        check(deadline)
        try:
            wall, zone = parse(obs.raw)
            if obs.domain == "utc" and zone != 0:
                raise ValueError("explicit UTC required")
            if zone is None:
                # A representational limit must never select a timezone.
                if (
                    wall - 28800 * NS - obs.uncertainty_ns < -(2**63)
                    or wall + 28800 * NS + obs.uncertainty_ns >= 2**63
                ):
                    raise ValueError("unsupported date")
                naive.append((obs, wall))
            else:
                nodes[obs.observation_id] = _node(req, obs, wall, zone)
        except ValueError:
            reasons.append("Invalid or unsupported timestamp: " + obs.observation_id)
    for obs, wall in naive:
        check(deadline)
        # A free clock intercept is confounded with timezone. Only an explicit
        # absolute constraint warrants eliminating an otherwise viable zone.
        locks = [
            m
            for m in accepted
            if m.source_id == obs.observation_id
            and m.basis == "absolute_utc"
            and m.reference_id in nodes
        ]
        feasible = []
        for z in ZONES:
            center = wall - z * NS
            lo = max(
                [center - obs.uncertainty_ns]
                + [nodes[m.reference_id].t_minus_ns for m in locks]
            )
            hi = min(
                [center + obs.uncertainty_ns]
                + [nodes[m.reference_id].t_plus_ns for m in locks]
            )
            if lo <= hi:
                feasible.append(z)
        hypotheses.append(
            Hypotheses(
                observation_id=obs.observation_id,
                remaining=tuple(feasible),
                match_ids=tuple(m.match_id for m in locks),
            )
        )
        if len(feasible) == 1:
            nodes[obs.observation_id] = _node(req, obs, wall, feasible[0])
        elif not feasible:
            conflicts.append(
                conflict("No timezone satisfies the absolute constraint", *locks)
            )
        else:
            reasons.append("Timezone not uniquely constrained: " + obs.observation_id)
    return nodes, hypotheses


def invalid_links(
    matches: list[AuthorizedAnchorMatch], nodes: dict[str, TemporalIntervalNode]
) -> list[ClockConflict]:
    errors = []
    # Without a certified transform between reference clocks their models
    # cannot be combined, even if both declare the same nominal time scale.
    if len({nodes[m.reference_id].observation.clock_id for m in matches}) > 1:
        errors.append(conflict("Incompatible reference identities", *matches))
    for m in matches:
        s, r = nodes[m.source_id], nodes[m.reference_id]
        if m.basis == "absolute_utc" and (
            s.t_plus_ns < r.t_minus_ns or r.t_plus_ns < s.t_minus_ns
        ):
            errors.append(conflict("Absolute reference excludes declared timestamp", m))
    for a, b in combinations(matches, 2):
        if a.event_id != b.event_id:
            if a.reference_id == b.reference_id or a.source_id == b.source_id:
                errors.append(conflict("Observation reused for different events", a, b))
            continue
        sa, sb = nodes[a.source_id], nodes[b.source_id]
        ra, rb = nodes[a.reference_id], nodes[b.reference_id]
        if ra.t_plus_ns < rb.t_minus_ns or rb.t_plus_ns < ra.t_minus_ns:
            errors.append(conflict("Same event has disjoint reference intervals", a, b))
        elif sa.observation.clock_id == sb.observation.clock_id:
            errors.append(
                conflict("Same clock event is not an independent anchor", a, b)
            )
    return errors
