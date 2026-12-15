"""Synthetic, in-memory data only. These are not real rank implementations."""

from __future__ import annotations

from hashlib import sha3_512, sha256
from random import Random

from doomslight_nsec import (
    EngineDescriptor,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    RankId,
    ResultEnvelope,
)


def synthetic_evidence(seed: int = 7) -> EvidenceDescriptor:
    data = Random(seed).randbytes(64)
    return EvidenceDescriptor(
        evidence_id="sample-1",
        case_id="case-1",
        media_type="application/octet-stream",
        byte_size=len(data),
        sha256=sha256(data).hexdigest(),
        sha3_512=sha3_512(data).hexdigest(),
        storage_uri="memory://sample-1",
        declared_metadata={"source": "synthetic", "items": [{"seed": seed}]},
    )


class OkStubEngine:
    def __init__(self, rank: RankId = RankId.RANK_01, name: str = "ok") -> None:
        self.descriptor = EngineDescriptor(
            rank_id=rank,
            engine_id=name,
            stage_id="synthetic",
            version="0.1.0",
            requires_gpu=False,
            supported_media_types=("application/octet-stream",),
        )

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        desc = self.descriptor
        finding = FindingRecord(
            finding_id="sample-finding",
            engine_id=desc.engine_id,
            evidence_id=evidence.evidence_id,
            status=ExecutionStatus.OK,
            confidence=0.75,
            uncertainty_note="Synthetic, not calibrated",
            provenance_sha256=evidence.sha256,
            payload={"z": "বাংলা", "a": {"seed": ctx.seed}},
        )
        return ResultEnvelope(
            run_id=ctx.run_id,
            rank_id=desc.rank_id,
            engine_id=desc.engine_id,
            engine_version=desc.version,
            evidence_id=evidence.evidence_id,
            status=ExecutionStatus.OK,
            findings=(finding,),
            input_sha256=evidence.sha256,
            config_digest=ctx.config_digest(),
        )


class AbstainStubEngine(OkStubEngine):
    def __init__(self) -> None:
        super().__init__(RankId.RANK_02, "abstain")

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        result = super().run(evidence, ctx)
        return result.model_copy(
            update={
                "status": ExecutionStatus.ABSTAINED,
                "abstention_reason": "insufficient evidence",
                "findings": (),
            }
        )


class FailingStubEngine(OkStubEngine):
    def __init__(self) -> None:
        super().__init__(RankId.RANK_03, "fail")

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        raise RuntimeError("sensitive internal details")
