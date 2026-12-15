"""Exact interval feasibility for authorized direct pairs. Not a latency LP."""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, pairwise
from math import ceil
from typing import NamedTuple

from .contracts import (
    MAX_SAMPLES,
    NS,
    AuthorizedAnchorMatch,
    ClockConflict,
    ClockOffsetEstimate,
    ClockReset,
    CrystalClockDriftProfile,
    TemporalIntervalNode,
    digest,
)
from .normalization import check, conflict

# Engineering envelope for this synthetic direct-clock slice. Never clip the
# reported slope to this prior or use it to select a point estimate.
LIMIT_PPM = 1000
PPM = 10**6


class Pair(NamedTuple):
    match: AuthorizedAnchorMatch
    s: TemporalIntervalNode
    r: TemporalIntervalNode


def _offset(p: Pair) -> ClockOffsetEstimate:
    lo = p.s.t_minus_ns - p.r.t_plus_ns
    hi = p.s.t_plus_ns - p.r.t_minus_ns
    return ClockOffsetEstimate(
        match_id=p.match.match_id,
        source_clock=p.s.observation.clock_id,
        reference_clock=p.r.observation.clock_id,
        lower_ns=lo,
        upper_ns=hi,
        point_ns=lo if lo == hi else None,
    )


def _step(a: Pair, b: Pair) -> ClockReset | None:
    """Bound signed offset change after accounting for resolution and smooth skew."""
    r_min = b.r.t_minus_ns - a.r.t_plus_ns
    r_max = b.r.t_plus_ns - a.r.t_minus_ns
    s_min = b.s.t_minus_ns - a.s.t_plus_ns
    s_max = b.s.t_plus_ns - a.s.t_minus_ns
    allowance = ceil(Fraction(r_max * LIMIT_PPM, PPM))
    lo = s_min - r_max - allowance
    hi = s_max - r_min + allowance
    if s_max >= 0 and lo <= NS and hi >= -NS:
        return None
    # For a proven reversal constrain the upper residual by positive elapsed
    # reference time at the slowest admitted rate. The change occurs somewhere
    # between observations, not necessarily at the upper endpoint.
    if s_max < 0:
        hi = min(hi, s_max)
    return ClockReset(
        before=a.match.match_id,
        after=b.match.match_id,
        reference_from_ns=a.r.t_minus_ns,
        reference_to_ns=b.r.t_plus_ns,
        lower_ns=lo,
        upper_ns=hi,
        direction="forward" if lo > 0 else "backward",
    )


def _profile(
    samples: list[Pair], conflicts: list[ClockConflict], deadline: float
) -> CrystalClockDriftProfile:
    first = samples[0]
    ids = tuple(p.match.match_id for p in samples)
    span = max(0, samples[-1].r.t_minus_ns - first.r.t_plus_ns)
    source = first.s.observation.clock_id
    reference = first.r.observation.clock_id
    bounds = None
    status: str = "INSUFFICIENT_ANCHORS"
    if len(samples) > 1:
        # For positive a, a common intercept b must belong to every
        # [S_i^- - a R_i^+, S_i^+ - a R_i^-]. Pairwise intersection of closed
        # intervals is sufficient. Eliminate b using differences, never epoch floats.
        lower, upper = None, None
        for p, q in combinations(samples, 2):
            check(deadline)
            lower_i = Fraction(
                q.s.t_minus_ns - p.s.t_plus_ns, q.r.t_plus_ns - p.r.t_minus_ns
            )
            upper_i = Fraction(
                q.s.t_plus_ns - p.s.t_minus_ns, q.r.t_minus_ns - p.r.t_plus_ns
            )
            lower = lower_i if lower is None else max(lower, lower_i)
            upper = upper_i if upper is None else min(upper, upper_i)
        assert lower is not None and upper is not None
        lo, hi = (lower - 1) * PPM, (upper - 1) * PPM
        if lower > upper or upper <= 0 or lo > LIMIT_PPM or hi < -LIMIT_PPM:
            conflicts.append(
                conflict(
                    "No compatible smooth direct-clock slope",
                    *(p.match for p in samples),
                )
            )
            status = "ANCHOR_CONFLICT"
        elif len(samples) >= 3 and span >= 60 * NS:
            if lo < -LIMIT_PPM or hi > LIMIT_PPM or hi - lo > 1:
                status = "AMBIGUOUS"
            else:
                bounds = (lo, hi)
                status = "ALIGNED"
    return CrystalClockDriftProfile.model_validate(
        {
            "source_clock": source,
            "reference_clock": reference,
            "segment_id": digest(source, reference, ids),
            "match_ids": ids,
            "span_ns": span,
            "ppm_bounds": bounds,
            "drift_ppm": bounds[0] if bounds and bounds[0] == bounds[1] else None,
            "status": status,
        }
    )


def estimate(
    matches: list[AuthorizedAnchorMatch],
    nodes: dict[str, TemporalIntervalNode],
    conflicts: list[ClockConflict],
    deadline: float,
) -> tuple[list[ClockOffsetEstimate], list[CrystalClockDriftProfile], list[ClockReset]]:
    groups: dict[tuple[str, str], list[Pair]] = defaultdict(list)
    offsets = []
    profiles = []
    resets = []
    for m in matches:
        pair = Pair(m, nodes[m.source_id], nodes[m.reference_id])
        groups[(pair.s.observation.clock_id, pair.r.observation.clock_id)].append(pair)
        offsets.append(_offset(pair))
    for key in sorted(groups):
        check(deadline)
        ordered = sorted(groups[key], key=lambda p: p.r.t_minus_ns)
        if len(ordered) > MAX_SAMPLES:
            raise OverflowError("too many clock samples")
        overlap = next(
            ((p, q) for p, q in pairwise(ordered) if p.r.t_plus_ns >= q.r.t_minus_ns),
            None,
        )
        if overlap:
            conflicts.append(
                conflict(
                    "Indeterminate reference order", overlap[0].match, overlap[1].match
                )
            )
            continue
        segment = [ordered[0]]
        for p, q in pairwise(ordered):
            reset = _step(p, q)
            if reset:
                resets.append(reset)
                profiles.append(_profile(segment, conflicts, deadline))
                segment = []
            segment.append(q)
        profiles.append(_profile(segment, conflicts, deadline))
    return offsets, profiles, resets
