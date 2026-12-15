"""CSTV's immutable input and evidence graph. Integer units are nanoseconds."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from fractions import Fraction
from itertools import combinations
from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, StrictInt, model_validator

from ...forensic_contracts import Digest, RankId, Text, _Contract
from ...temporal_handoff import ExtractedContainerTimestamps, IngestionClock

NS = 10**9
MAX_INTERVALS = 200
MAX_ANCHORS = 64
MAX_SAMPLES = 32
MAX_PAIRS = 19_900
ZONES = (-28800, -19800, -3600, 0, 3600, 19800, 28800)
Key = Annotated[Text, Field(max_length=256)]
Category = Annotated[StrictInt, Field(ge=1, le=17)]
Nanoseconds = Annotated[StrictInt, Field(ge=-(2**63), lt=2**63)]
Radius = Annotated[StrictInt, Field(ge=0, le=30 * 86400 * NS)]
Delta = Annotated[StrictInt, Field(gt=-(2**65), lt=2**65)]


class TrustTier(StrEnum):
    ATOMIC = "TIER_1_CRYPTOGRAPHIC_ATOMIC"
    HARDWARE = "TIER_2_DEVICE_HARDWARE_MONOTONIC"
    MUTABLE = "TIER_3_MUTABLE_DEVICE_CLOCK"
    METADATA = "TIER_4_MUTABLE_METADATA"


A, H, D, M = TrustTier
# Numbered by the design, not by currently available providers. No calibrated
# bound for the local ingestion clock. Counter uncertainty depends on frequency.
SOURCES: tuple[tuple[str, RankId, TrustTier, int | None], ...] = (
    ("TSA seal", RankId.RANK_01, A, 0),
    ("Ingestion", RankId.RANK_01, D, None),
    ("Filename date", RankId.RANK_01, D, 86400 * NS),
    ("OSD", RankId.RANK_04, D, NS // 2),
    ("PTS/DTS", RankId.RANK_04, D, 10**6),
    ("ENF", RankId.RANK_05, H, 20 * 10**6),
    ("Movie header", RankId.RANK_07, D, NS),
    ("Track header", RankId.RANK_07, D, NS),
    ("Media duration/timebase", RankId.RANK_07, D, None),
    ("EXIF DateTimeOriginal", RankId.RANK_07, M, NS // 2),
    ("EXIF GPS", RankId.RANK_07, M, NS),
    ("XMP CreateDate/ModifyDate", RankId.RANK_07, M, NS // 2),
    ("Capture timestamp", RankId.RANK_08, H, 50_000),
    ("TCP ticks", RankId.RANK_08, H, None),
    ("RTCP NTP mapping", RankId.RANK_08, H, 10**6),
    ("TLS / HTTP", RankId.RANK_08, H, NS),
    ("Messaging / call record", RankId.RANK_08, D, 60 * NS),
)


def digest(*items: object) -> str:
    return hashlib.sha256(
        json.dumps(
            items, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode()
    ).hexdigest()


class Capability(_Contract):
    category: Category
    name: Key
    rank: RankId
    tier: TrustTier
    radius_ns: Radius | None
    available: StrictBool
    reason: Key


class Exhibit(_Contract):
    case_id: Key
    evidence_id: Key
    sha256: Digest


class ClockObservation(_Contract):
    observation_id: Key
    category: Category
    source_system: Key
    field: Key
    clock_id: Key
    provenance: Key
    tier: TrustTier
    raw: Annotated[Text, Field(max_length=4096)]
    uncertainty_ns: Radius
    domain: Literal["utc", "wall"]
    origin: Literal["synthetic", "cmms"] = "synthetic"

    @model_validator(mode="after")
    def _compatible(self) -> Self:
        _, rank, tier, radius = SOURCES[self.category - 1]
        if self.category in (5, 9, 14) or self.tier is not tier:
            raise ValueError("relative clock or incorrect trust tier")
        if self.uncertainty_ns < (radius or 0):
            raise ValueError("uncertainty narrower than source resolution")
        if tier in (A, H) and self.domain != "utc":
            raise ValueError("trusted time cannot be shifted")
        if self.origin == "cmms" and rank is not RankId.RANK_07:
            raise ValueError("incorrect provider")
        return self


# Integer proleptic Gregorian wall coordinate, NOT an assertion of UTC.
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_DATE = re.compile(
    r"([0-9]{4})([-:])([0-9]{2})\2([0-9]{2})[T ]([0-9]{2}):([0-9]{2}):([0-9]{2})"
    r"(?:\.([0-9]{1,9}))?(Z|[+-][0-9]{2}:?[0-9]{2})?"
)


def parse(raw: str) -> tuple[int, int | None]:
    match = _DATE.fullmatch(raw)
    if not match:
        raise ValueError("unsupported timestamp syntax")
    year, _, month, day, hour, minute, second, fraction, zone = match.groups()
    delta = (
        datetime(
            int(year),
            int(month),
            int(day),
            int(hour),
            int(minute),
            int(second),
            tzinfo=timezone.utc,
        )
        - _EPOCH
    )
    wall = (delta.days * 86400 + delta.seconds) * NS + int(
        (fraction or "").ljust(9, "0")
    )
    if not zone or zone in ("-00:00", "-0000"):
        return wall, None
    if zone == "Z":
        return wall, 0
    minutes = int(zone[-2:])
    offset = (int(zone[1:3]) * 60 + minutes) * 60
    if minutes >= 60 or offset > 14 * 3600:
        raise ValueError("invalid UTC offset")
    return wall, offset if zone[0] == "+" else -offset


def iso(ns: int) -> str:
    seconds, nanos = divmod(ns, NS)
    return (_EPOCH + timedelta(seconds=seconds)).isoformat()[:-6] + f".{nanos:09d}Z"


class TemporalIntervalNode(Exhibit):
    observation: ClockObservation
    node_id: Digest
    offset_s: Annotated[StrictInt, Field(ge=-50400, le=50400)]
    center_ns: Nanoseconds
    t_minus_ns: Nanoseconds
    t_plus_ns: Nanoseconds
    utc: Text

    @model_validator(mode="after")
    def _normalized(self) -> Self:
        obs = self.observation
        wall, declared = parse(obs.raw)
        if obs.domain == "utc" and declared != 0:
            raise ValueError("explicit UTC required")
        if (
            declared is None and (obs.domain != "wall" or self.offset_s not in ZONES)
        ) or (declared is not None and declared != self.offset_s):
            raise ValueError("unsupported interpretation")
        if (
            self.center_ns != wall - self.offset_s * NS
            or self.t_minus_ns != self.center_ns - obs.uncertainty_ns
            or self.t_plus_ns != self.center_ns + obs.uncertainty_ns
            or self.utc != iso(self.center_ns)
            or self.node_id
            != digest(
                self.case_id,
                self.evidence_id,
                self.sha256,
                obs.model_dump(mode="json"),
                self.offset_s,
            )
        ):
            raise ValueError("invalid normalized interval")
        return self


class AuthorizedAnchorMatch(_Contract):
    """Links to full endpoints in one evidence-bound request, never by proximity."""

    match_id: Key
    source_id: Key
    reference_id: Key
    event_id: Key
    authority: Key
    basis: Literal["direct", "absolute_utc", "one_sided_delay", "unknown"]
    authorized: StrictBool
    verified: StrictBool


class TemporalRequest(Exhibit):
    observations: Annotated[
        tuple[ClockObservation, ...], Field(max_length=MAX_INTERVALS)
    ] = ()
    anchors: Annotated[
        tuple[AuthorizedAnchorMatch, ...], Field(max_length=MAX_ANCHORS)
    ] = ()

    @model_validator(mode="after")
    def _unique(self) -> Self:
        if len({o.observation_id for o in self.observations}) != len(self.observations):
            raise ValueError("duplicate observation")
        if len({a.match_id for a in self.anchors}) != len(self.anchors):
            raise ValueError("duplicate match")
        identities: dict[str, tuple[str, str, TrustTier]] = {}
        for obs in self.observations:
            identity = (obs.source_system, obs.domain, obs.tier)
            if identities.setdefault(obs.clock_id, identity) != identity:
                raise ValueError("clock identity changed")
        return self

    def approval_digest(self, match: AuthorizedAnchorMatch) -> str:
        """Bind the policy decision to the exact exhibit, event and both observations."""
        lookup = {o.observation_id: o for o in self.observations}
        return digest(
            "CSTV/direct/v1",
            self.case_id,
            self.evidence_id,
            self.sha256,
            match.model_dump(mode="json"),
            *(
                lookup[k].model_dump(mode="json") if k in lookup else None
                for k in (match.source_id, match.reference_id)
            ),
        )


class Hypotheses(_Contract):
    observation_id: Key
    remaining: Annotated[tuple[StrictInt, ...], Field(max_length=7)]
    match_ids: tuple[Key, ...]

    @model_validator(mode="after")
    def _zones(self) -> Self:
        if tuple(z for z in ZONES if z in self.remaining) != self.remaining:
            raise ValueError("unsupported timezone hypotheses")
        return self


class Exclusion(_Contract):
    match_id: Key
    reason: Key


class ClockOffsetEstimate(_Contract):
    match_id: Key
    source_clock: Key
    reference_clock: Key
    lower_ns: Delta
    upper_ns: Delta
    point_ns: Delta | None

    @model_validator(mode="after")
    def _point(self) -> Self:
        if self.lower_ns > self.upper_ns or self.point_ns != (
            self.lower_ns if self.lower_ns == self.upper_ns else None
        ):
            raise ValueError("invalid offset bounds")
        return self


class CrystalClockDriftProfile(_Contract):
    source_clock: Key
    reference_clock: Key
    segment_id: Digest
    match_ids: Annotated[tuple[Key, ...], Field(min_length=1, max_length=MAX_SAMPLES)]
    span_ns: Annotated[StrictInt, Field(ge=0, lt=2**64)]
    ppm_bounds: tuple[Fraction, Fraction] | None
    drift_ppm: Fraction | None
    method: Literal["DIRECT_INTERVAL_AFFINE"] = "DIRECT_INTERVAL_AFFINE"
    status: Literal["ALIGNED", "AMBIGUOUS", "INSUFFICIENT_ANCHORS", "ANCHOR_CONFLICT"]

    @model_validator(mode="after")
    def _bounds(self) -> Self:
        if self.segment_id != digest(
            self.source_clock, self.reference_clock, self.match_ids
        ):
            raise ValueError("wrong segment identity")
        bounds = self.ppm_bounds
        if self.status == "ALIGNED":
            if (
                not bounds
                or bounds[0] > bounds[1]
                or bounds[1] - bounds[0] > 1
                or bounds[0] < -1000
                or bounds[1] > 1000
                or len(set(self.match_ids)) < 3
                or self.span_ns < 60 * NS
            ):
                raise ValueError("insufficiently constrained drift")
            if self.drift_ppm != (bounds[0] if bounds[0] == bounds[1] else None):
                raise ValueError("invalid point drift")
        elif self.drift_ppm is not None or bounds is not None:
            raise ValueError("unresolved segment")
        return self


class ClockReset(_Contract):
    before: Key
    after: Key
    reference_from_ns: Nanoseconds
    reference_to_ns: Nanoseconds
    lower_ns: Delta
    upper_ns: Delta
    direction: Literal["forward", "backward"]

    @model_validator(mode="after")
    def _direction(self) -> Self:
        if (
            self.before == self.after
            or self.reference_from_ns >= self.reference_to_ns
            or self.lower_ns > self.upper_ns
            or (self.direction == "forward" and self.lower_ns <= 0)
            or (self.direction == "backward" and self.upper_ns >= 0)
        ):
            raise ValueError("inconsistent clock step")
        return self


class ClockConflict(_Contract):
    conflict_id: Digest
    observation_ids: tuple[Key, ...]
    match_ids: tuple[Key, ...]
    reason: Key
    status: Literal["UNRESOLVED"] = "UNRESOLVED"


Relation = Literal[
    "DEFINITELY_BEFORE", "DEFINITELY_AFTER", "POSSIBLY_OVERLAPPING", "INDETERMINATE"
]


class Comparison(_Contract):
    left: Digest
    right: Digest
    relation: Relation


class CstvTemporalVerificationResult(TemporalRequest):
    status: Literal[
        "ALIGNED",
        "AMBIGUOUS",
        "ANCHOR_CONFLICT",
        "TIMEZONE_AMBIGUOUS",
        "TIMEZONE_CONFLICT",
        "INSUFFICIENT_ANCHORS",
        "CLOCK_RESET_DETECTED",
        "VERIFICATION_INCONCLUSIVE",
    ]
    reasons: tuple[Text, ...]
    catalogue: Annotated[tuple[Capability, ...], Field(min_length=17, max_length=17)]
    nodes: Annotated[tuple[TemporalIntervalNode, ...], Field(max_length=MAX_INTERVALS)]
    hypotheses: tuple[Hypotheses, ...]
    excluded: tuple[Exclusion, ...]
    offsets: tuple[ClockOffsetEstimate, ...]
    profiles: tuple[CrystalClockDriftProfile, ...]
    resets: tuple[ClockReset, ...]
    conflicts: tuple[ClockConflict, ...]
    relations: Annotated[tuple[Comparison, ...], Field(max_length=MAX_PAIRS)]
    ingestion: IngestionClock | None = None
    metadata: ExtractedContainerTimestamps | None = None

    @model_validator(mode="after")
    def _linked(self) -> Self:
        observations = {o.observation_id: o for o in self.observations}
        identity = (self.case_id, self.evidence_id, self.sha256)
        for item in (*self.nodes, self.ingestion, self.metadata):
            if item and (item.case_id, item.evidence_id, item.sha256) != identity:
                raise ValueError("wrong temporal exhibit")
        if any(
            n.observation != observations.get(n.observation.observation_id)
            for n in self.nodes
        ):
            raise ValueError("unbound observation")
        anchors = {m.match_id: m for m in self.anchors}
        nodes = {n.observation.observation_id: n for n in self.nodes}
        if len(nodes) != len(self.nodes) or tuple(
            t.category for t in self.catalogue
        ) != tuple(range(1, 18)):
            raise ValueError("duplicate node or invalid source catalogue")
        for item_conflict in self.conflicts:
            if (
                not set(item_conflict.match_ids) <= anchors.keys()
                or not set(item_conflict.observation_ids) <= observations.keys()
                or item_conflict.conflict_id
                != digest(
                    item_conflict.reason,
                    item_conflict.match_ids,
                    item_conflict.observation_ids,
                )
            ):
                raise ValueError("unbound conflict")
        for zone in self.hypotheses:
            if (
                zone.observation_id not in observations
                or not set(zone.match_ids) <= anchors.keys()
            ):
                raise ValueError("unbound hypothesis")
        excluded = {e.match_id for e in self.excluded}
        pairs = {o.match_id: o for o in self.offsets}
        if (
            len(pairs) != len(self.offsets)
            or not excluded <= anchors.keys()
            or excluded.intersection(pairs)
        ):
            raise ValueError("invalid offset links")
        for key, offset in pairs.items():
            m = anchors.get(key)
            if (
                not m
                or not m.authorized
                or not m.verified
                or m.basis not in ("direct", "absolute_utc")
                or m.source_id not in nodes
                or m.reference_id not in nodes
            ):
                raise ValueError("unbound offset")
            s, r = nodes[m.source_id], nodes[m.reference_id]
            if (
                s.observation.clock_id != offset.source_clock
                or r.observation.clock_id != offset.reference_clock
                or s.observation.tier is A
                or r.observation.tier is not A
                or offset.lower_ns != s.t_minus_ns - r.t_plus_ns
                or offset.upper_ns != s.t_plus_ns - r.t_minus_ns
            ):
                raise ValueError("offset does not match direct observation")
        seen = set()
        for profile in self.profiles:
            for key in profile.match_ids:
                if (
                    key in seen
                    or key not in pairs
                    or profile.source_clock != pairs[key].source_clock
                    or profile.reference_clock != pairs[key].reference_clock
                ):
                    raise ValueError("invalid segment links")
                seen.add(key)
        if any(
            step.before not in pairs or step.after not in pairs for step in self.resets
        ):
            raise ValueError("invalid step links")
        if len(self.relations) != len(nodes) * (len(nodes) - 1) // 2 or any(
            rel.left != x.node_id or rel.right != y.node_id
            for rel, (x, y) in zip(
                self.relations, combinations(self.nodes, 2), strict=True
            )
        ):
            raise ValueError("incomplete comparison graph")
        if self.status == "ALIGNED":
            if (
                self.reasons
                or seen != anchors.keys()
                or nodes.keys() != observations.keys()
                or nodes.keys()
                != {v for m in self.anchors for v in (m.source_id, m.reference_id)}
                or any(len(zone.remaining) != 1 for zone in self.hypotheses)
                or self.excluded
                or self.conflicts
                or self.resets
                or not self.profiles
                or any(p.status != "ALIGNED" for p in self.profiles)
            ):
                raise ValueError("alignment not established")
        elif not self.reasons:
            raise ValueError("missing abstention reason")
        return self
