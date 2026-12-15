"""CSTV owner. Verify authorized synthetic pairs; never infer associations."""

from __future__ import annotations

from hashlib import sha3_512, sha256
from itertools import combinations
from time import monotonic

from ..forensic_contracts import (
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    RankId,
    ResultEnvelope,
)
from ..temporal_handoff import (
    ExtractedContainerTimestamps,
    IngestionClock,
    TemporalEvidenceReader,
)
from ._cstv.contracts import (
    MAX_INTERVALS,
    AuthorizedAnchorMatch,
    ClockObservation,
    Comparison,
    CstvTemporalVerificationResult,
    Exclusion,
    TemporalIntervalNode,
    TemporalRequest,
    TrustTier,
)
from ._cstv.estimation import estimate
from ._cstv.normalization import (
    authorize,
    catalogue,
    check,
    compare,
    conflict,
    invalid_links,
    metadata_observations,
    normalize,
)

__all__ = [
    "CSTV_DESCRIPTOR",
    "AuthorizedAnchorMatch",
    "ClockObservation",
    "CstvEngine",
    "CstvTemporalVerificationResult",
    "TemporalIntervalNode",
    "TemporalRequest",
    "TrustTier",
    "compare",
    "verify",
]

CSTV_DESCRIPTOR = EngineDescriptor(
    rank_id=RankId.RANK_09,
    engine_id="cstv",
    version="0.1.0",
    stage_id="temporal_verification",
    requires_gpu=False,
    supported_media_types=("*/*",),
    queue_name="CPU_FORENSIC_HEAVY",
    workload_class="cstv_temporal_verification",
    timeout_s=300,
    checkpoint="cp_temporal_verification",
    retry_error_classes=("TRANSIENT_STORAGE_FAILURE",),
)


def _analyze(
    request: TemporalRequest,
    approved: frozenset[str],
    deadline: float,
    ingestion: IngestionClock | None = None,
    metadata: ExtractedContainerTimestamps | None = None,
) -> CstvTemporalVerificationResult:
    check(deadline)
    if len(approved) > 64 or any(type(v) is not str or len(v) != 64 for v in approved):
        raise ValueError("invalid approval set")
    req = TemporalRequest.model_validate(request)
    if any(o.origin != "synthetic" for o in req.observations):
        raise ValueError("external records cannot impersonate an upstream provider")
    incoming = metadata_observations(metadata) if metadata else ()
    if len(req.observations) + len(incoming) > MAX_INTERVALS:
        raise OverflowError("too many observations")
    req = TemporalRequest(
        case_id=req.case_id,
        evidence_id=req.evidence_id,
        sha256=req.sha256,
        observations=tuple(
            sorted(req.observations + incoming, key=lambda o: o.observation_id)
        ),
        anchors=tuple(sorted(req.anchors, key=lambda m: m.match_id)),
    )
    accepted, excluded = authorize(req, approved)
    conflicts = []
    reasons: list[str] = []
    if metadata:
        disputed = tuple(
            o.observation_id
            for o in incoming
            if any(f.conflicting and f.source_key == o.field for f in metadata.fields)
        )
        if any(f.conflicting for f in metadata.fields):
            conflicts.append(
                conflict(
                    "Unresolved CMMS declarations; event identity unknown",
                    observations=disputed,
                )
            )
        if any(
            f.available and f.name not in ("duration", "time_base")
            for f in metadata.fields
        ) and sum(
            f.available and f.name not in ("duration", "time_base")
            for f in metadata.fields
        ) > len(incoming):
            reasons.append(
                "Unsupported metadata timestamps preserved without ISO-box inference"
            )
    nodes, hypotheses = normalize(req, accepted, conflicts, reasons, deadline)
    usable = []
    for m in accepted:
        if m.source_id not in nodes or m.reference_id not in nodes:
            excluded.append(
                Exclusion(match_id=m.match_id, reason="Unresolved endpoint")
            )
        else:
            usable.append(m)
    conflicts.extend(invalid_links(usable, nodes))
    offsets, profiles, resets = estimate(
        [] if conflicts else usable, nodes, conflicts, deadline
    )
    ordered = tuple(nodes[k] for k in sorted(nodes))
    # A reset breaks even nominal same-clock chronology. Invalidate
    # comparisons for that clock rather than attributing unattached readings
    # to a segment, or guessing their order across a backwards jump.
    broken = {
        o.source_clock for o in offsets if any(r.before == o.match_id for r in resets)
    }
    relations = []
    for a, b in combinations(ordered, 2):
        check(deadline)
        relations.append(
            Comparison(
                left=a.node_id,
                right=b.node_id,
                relation="INDETERMINATE"
                if a.observation.clock_id in broken or b.observation.clock_id in broken
                else compare(a, b),
            )
        )
    if any(not h.remaining for h in hypotheses):
        status = "TIMEZONE_CONFLICT"
    elif conflicts:
        status = "ANCHOR_CONFLICT"
    elif any(len(h.remaining) > 1 for h in hypotheses):
        status = "TIMEZONE_AMBIGUOUS"
    elif resets:
        status = "CLOCK_RESET_DETECTED"
    elif any(p.status == "AMBIGUOUS" for p in profiles):
        status = "AMBIGUOUS"
    elif not profiles or any(p.status != "ALIGNED" for p in profiles):
        status = "INSUFFICIENT_ANCHORS"
    elif (
        reasons
        or excluded
        or set(nodes) != {v for m in usable for v in (m.source_id, m.reference_id)}
    ):
        status = "VERIFICATION_INCONCLUSIVE"
    else:
        status = "ALIGNED"
    if status != "ALIGNED":
        reasons.extend(d.reason for d in conflicts)
        reasons.extend(e.reason for e in excluded)
        reasons.append(
            {
                "TIMEZONE_CONFLICT": "No permitted timezone remains",
                "ANCHOR_CONFLICT": "Incompatible evidence; no winner selected",
                "TIMEZONE_AMBIGUOUS": "Multiple timezone hypotheses remain",
                "CLOCK_RESET_DETECTED": "No continuous fit across an observed clock step",
                "AMBIGUOUS": "Interval bounds do not support a stable rate",
                "INSUFFICIENT_ANCHORS": "Need three independent direct anchors spanning at least 60 s per segment",
                "VERIFICATION_INCONCLUSIVE": "The requested observation set is not fully covered",
            }[status]
        )
    report = CstvTemporalVerificationResult.model_validate(
        dict(
            **req.model_dump(),
            status=status,
            reasons=tuple(dict.fromkeys(reasons)),
            catalogue=catalogue(req),
            nodes=ordered,
            hypotheses=hypotheses,
            excluded=excluded,
            offsets=offsets,
            profiles=profiles,
            resets=resets,
            conflicts=conflicts,
            relations=relations,
            ingestion=ingestion,
            metadata=metadata,
        )
    )
    check(deadline)
    return report


def verify(
    request: TemporalRequest, *, approved: frozenset[str] = frozenset()
) -> CstvTemporalVerificationResult:
    """Pure synthetic contract probe. No exhibit fixity or real provider implied."""
    return _analyze(request, approved, monotonic() + 300)


class CstvEngine:
    """Inject only in-process, trusted custody, CMMS projections and authorization policy."""

    descriptor = CSTV_DESCRIPTOR

    def __init__(
        self,
        reader: TemporalEvidenceReader,
        *,
        metadata: ExtractedContainerTimestamps | None = None,
        fixture: TemporalRequest | None = None,
        approved: frozenset[str] = frozenset(),
    ) -> None:
        self._reader = reader
        self._metadata = metadata
        self._fixture = fixture
        self._approved = frozenset(approved)

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        desc = self.descriptor
        deadline = monotonic() + 300

        def result(
            status: ExecutionStatus,
            *,
            code: str | None = None,
            finding: FindingRecord | None = None,
            reason: str | None = None,
        ) -> ResultEnvelope:
            return ResultEnvelope(
                rank_id=desc.rank_id,
                engine_id=desc.engine_id,
                engine_version=desc.version,
                run_id=ctx.run_id,
                evidence_id=evidence.evidence_id,
                input_sha256=evidence.sha256,
                config_digest=ctx.config_digest(),
                status=status,
                findings=(finding,) if finding else (),
                errors=(
                    ErrorDetail(
                        code=code, message="CSTV stopped without an alignment."
                    ),
                )
                if code
                else (),
                abstention_reason=reason,
            )

        def failed() -> ResultEnvelope:
            return result(ExecutionStatus.INTEGRITY_FAILURE, code="INTEGRITY_FAILURE")

        if (
            ctx.device != "cpu"
            or ctx.offline_only is not True
            or not 0 < evidence.byte_size <= 16 * 1024 * 1024
        ):
            return result(ExecutionStatus.ERROR, code="INPUT_INVALID")
        identity = (ctx.case_id, evidence.evidence_id, evidence.sha256)
        if (
            evidence.case_id != ctx.case_id
            or evidence.storage_uri != "urn:sha256:" + evidence.sha256
        ):
            return failed()
        try:
            data, stamp = self._reader.read_with_ingestion(evidence)
            stamp = IngestionClock.model_validate(stamp)
            if (stamp.case_id, stamp.evidence_id, stamp.sha256) != identity or (
                type(data) is not bytes
                or len(data) != evidence.byte_size
                or sha256(data).hexdigest() != evidence.sha256
                or sha3_512(data).hexdigest() != evidence.sha3_512
            ):
                return failed()
        except Exception:  # noqa: BLE001 - trusted reader failures must not leak path details
            return failed()
        try:
            check(deadline)
            req = (
                TemporalRequest.model_validate(self._fixture)
                if self._fixture is not None
                else TemporalRequest(
                    case_id=ctx.case_id,
                    evidence_id=evidence.evidence_id,
                    sha256=evidence.sha256,
                )
            )
            if (req.case_id, req.evidence_id, req.sha256) != identity:
                return failed()
            metadata = None
            if self._metadata is not None:
                metadata = ExtractedContainerTimestamps.model_validate(self._metadata)
                if (
                    (metadata.case_id, metadata.evidence_id, metadata.sha256)
                    != identity
                    or metadata.sha3_512 != evidence.sha3_512
                    or metadata.run_id != ctx.run_id
                    or metadata.config_digest != ctx.config_digest()
                ):
                    return failed()
            report = _analyze(req, self._approved, deadline, stamp, metadata)
            status = (
                ExecutionStatus.OK
                if report.status == "ALIGNED"
                else ExecutionStatus.ABSTAINED
            )
            finding = FindingRecord(
                finding_id="clock-alignment",
                engine_id=desc.engine_id,
                evidence_id=evidence.evidence_id,
                status=status,
                category_code="cstv_temporal_verification",
                confidence=None,
                provenance_sha256=evidence.sha256,
                uncertainty_note="Conditional synthetic interval fit only, not capture authentication.",
                payload={
                    "analysis_run_id": ctx.run_id,
                    "case_id": ctx.case_id,
                    "evidence_id": evidence.evidence_id,
                    "model_version": desc.version,
                    "config_version": ctx.config_digest(),
                    "input_artifact_hash": evidence.sha256,
                    "sha3_512": evidence.sha3_512,
                    "report": report.model_dump(mode="json"),
                },
            )
            envelope = result(
                status,
                finding=finding,
                reason=report.reasons[-1] if report.reasons else None,
            )
            check(deadline)
            return envelope
        except (TypeError, ValueError, RecursionError):
            return result(ExecutionStatus.ERROR, code="SCHEMA_VALIDATION_FAILURE")
        except (TimeoutError, OverflowError):
            return result(ExecutionStatus.ERROR, code="LIMIT_EXCEEDED")
