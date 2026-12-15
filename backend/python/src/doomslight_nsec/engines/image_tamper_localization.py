"""Rank 03 AIF: bounded synthetic image measurements, not a tamper classifier."""

from __future__ import annotations

from hashlib import sha3_512, sha256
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
    VerifiedEvidenceReader,
)
from ..image_raster import PamRaster, PamRejection
from ..runtime_settings import Settings
from ._imlf.raster import InvalidPam, UnsupportedPam, decode_pam
from ._imlf.signals import LocalizationProfile, measure

__all__ = ["AifStage", "LocalizationProfile", "decode_pam_snapshot"]

_MAX_SOURCE = 1024 * 1024
_TIMEOUT = 10


def decode_pam_snapshot(source: bytes) -> PamRaster:
    """Expose the existing bounded decoder for verified snapshots, not localization."""
    if type(source) is not bytes or len(source) > _MAX_SOURCE:
        raise ValueError("expected bounded immutable bytes")
    try:
        image = decode_pam(source)
    except InvalidPam:
        raise PamRejection("INVALID_PAM") from None
    except UnsupportedPam:
        raise PamRejection("UNSUPPORTED_PAM") from None
    except OverflowError:
        raise PamRejection("PIXEL_LIMIT") from None
    return PamRaster(image.width, image.height, image.mode, image.gray)


class _Unverified(Exception):
    """A trusted reader could not return a snapshot."""


def _read(reader: VerifiedEvidenceReader, evidence: EvidenceDescriptor) -> bytes:
    try:
        return reader.read_verified(evidence)
    except Exception as exc:
        raise _Unverified from exc


class AifStage:
    """One CPU stage, with no external codecs, model dispatch or storage writes."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_03,
        engine_id="aif",
        version="0.1.0",
        stage_id="classical_signal_forensics",
        requires_gpu=False,
        supported_media_types=("image/x-portable-arbitrarymap",),
        queue_name="CPU_FORENSIC_HEAVY",
        workload_class="aif_signal_forensics",
        timeout_s=_TIMEOUT,
    )

    def __init__(self, reader: VerifiedEvidenceReader, settings: Settings) -> None:
        self._reader = reader
        self._settings = Settings.model_validate(settings.model_dump())

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        deadline = monotonic() + _TIMEOUT
        desc = self.descriptor
        integrity = "NOT_ATTEMPTED"

        def result(
            status: ExecutionStatus,
            code: str | None = None,
            finding: FindingRecord | None = None,
        ) -> ResultEnvelope:
            return ResultEnvelope(
                rank_id=desc.rank_id,
                engine_id=desc.engine_id,
                engine_version=desc.version,
                evidence_id=evidence.evidence_id,
                input_sha256=evidence.sha256,
                run_id=ctx.run_id,
                config_digest=ctx.config_digest(),
                status=status,
                findings=(finding,) if finding else (),
                errors=(
                    ErrorDetail(
                        code=code,
                        message="No image measurements released.",
                        details={
                            "case_id": evidence.case_id,
                            "stage_id": desc.stage_id,
                            "byte_integrity": integrity,
                            "expected_sha3_512": evidence.sha3_512,
                        },
                    ),
                )
                if code
                else (),
            )

        if self._settings.env != "test" or ctx.offline_only is not True:
            return result(ExecutionStatus.ERROR, "INVALID_OFFLINE_CONTEXT")
        if evidence.byte_size > min(
            _MAX_SOURCE, self._settings.execution_policy.max_synthetic_input_bytes
        ):
            return result(ExecutionStatus.ERROR, "LIMIT_EXCEEDED")
        if (
            evidence.case_id != ctx.case_id
            or evidence.storage_uri != "urn:sha256:" + evidence.sha256
        ):
            return result(ExecutionStatus.INTEGRITY_FAILURE, "BINDING_MISMATCH")
        try:
            source = _read(self._reader, evidence)
        except _Unverified:
            integrity = "INCOMPLETE"
            return result(ExecutionStatus.INTEGRITY_FAILURE, "CUSTODY_UNVERIFIED")
        if (
            type(source) is not bytes
            or len(source) != evidence.byte_size
            or sha256(source).hexdigest() != evidence.sha256
            or sha3_512(source).hexdigest() != evidence.sha3_512
        ):
            integrity = "FAILED"
            return result(ExecutionStatus.INTEGRITY_FAILURE, "DIGEST_MISMATCH")
        integrity = "VERIFIED"
        if evidence.media_type not in desc.supported_media_types:
            return result(ExecutionStatus.UNSUPPORTED, "UNSUPPORTED_MEDIA_TYPE")
        if monotonic() >= deadline:
            return result(ExecutionStatus.ERROR, "TIMEOUT")
        try:
            raster = decode_pam(source)
        except InvalidPam:
            return result(ExecutionStatus.ERROR, "INVALID_PAM")
        except UnsupportedPam:
            return result(ExecutionStatus.UNSUPPORTED, "UNSUPPORTED_PAM")
        except OverflowError:
            return result(ExecutionStatus.ERROR, "LIMIT_EXCEEDED")
        profile = measure(raster, evidence, ctx)
        finding = FindingRecord(
            finding_id="aif-local-residual",
            category_code=desc.stage_id,
            engine_id=desc.engine_id,
            evidence_id=evidence.evidence_id,
            status=ExecutionStatus.OK,
            confidence=None,
            provenance_sha256=evidence.sha256,
            uncertainty_note="Uncalibrated texture response. Candidates require examiner review; no authenticity verdict.",
            payload={"profile": profile.model_dump(mode="json")},
        )
        response = result(ExecutionStatus.OK, finding=finding)
        if monotonic() >= deadline:
            return result(ExecutionStatus.ERROR, "TIMEOUT")
        return response
