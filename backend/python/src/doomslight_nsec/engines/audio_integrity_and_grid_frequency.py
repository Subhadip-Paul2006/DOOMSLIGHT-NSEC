"""AURAS: bounded synthetic WAVE observations, independent of VISTA."""

from __future__ import annotations

import subprocess
from hashlib import sha3_512, sha256
from time import monotonic

from .. import bounded_tools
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
from ..runtime_settings import Settings
from ._auras.signals import AudioProfile, measure
from ._auras.wave import InvalidWave, UnsupportedWave, decode_wave

__all__ = ["AudioProfile", "AurasStage"]
_TIMEOUT = 10
_MAX_SOURCE = 1024 * 1024


class _Unverified(Exception):
    """The caller could not establish an integrity fact."""


def _read(reader: VerifiedEvidenceReader, evidence: EvidenceDescriptor) -> bytes:
    # The shared interface declares no provider-specific exception hierarchy.
    try:
        return reader.read_verified(evidence)
    except Exception as exc:
        raise _Unverified from exc


class AurasStage:
    """Trusted Rank 01 reader; test-only CPU work. No model or registry side effects."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_05,
        engine_id="auras",
        stage_id="audio_signal_profile",
        version="0.1.0",
        requires_gpu=False,
        supported_media_types=("audio/wav", "audio/x-wav"),
        queue_name="AUDIO_DSP",
        workload_class="audio_heavy",
        timeout_s=_TIMEOUT,
    )

    def __init__(self, reader: VerifiedEvidenceReader, settings: Settings) -> None:
        self._reader = reader
        self._settings = Settings.model_validate(settings.model_dump())

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        deadline = monotonic() + _TIMEOUT
        settings = self._settings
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
                        message="No complete audio profile.",
                        details={
                            "case_id": evidence.case_id,
                            "expected_sha3_512": evidence.sha3_512,
                            "expected_byte_size": evidence.byte_size,
                            "byte_integrity": integrity,
                            "stage_id": desc.stage_id,
                        },
                    ),
                )
                if code
                else (),
            )

        if settings.env != "test" or ctx.offline_only is not True:
            return result(ExecutionStatus.ERROR, "INVALID_OFFLINE_CONTEXT")
        if settings.device != "cpu" or ctx.device != "cpu":
            return result(ExecutionStatus.UNSUPPORTED, "CPU_ONLY")
        if evidence.byte_size > min(
            settings.execution_policy.max_synthetic_input_bytes, _MAX_SOURCE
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

        try:
            if monotonic() >= deadline:
                raise TimeoutError
            wave = decode_wave(source, settings.ffmpeg_binary, deadline)
            profile = measure(wave, evidence, ctx, deadline)
            finding = FindingRecord(
                finding_id="auras-signal-profile",
                category_code=desc.stage_id,
                engine_id=desc.engine_id,
                evidence_id=evidence.evidence_id,
                confidence=None,
                status=ExecutionStatus.OK,
                provenance_sha256=evidence.sha256,
                uncertainty_note="Signal observations only; transitions are candidates. Model capabilities abstain.",
                payload={"profile": profile.model_dump(mode="json")},
            )
            response = result(ExecutionStatus.OK, finding=finding)
            if monotonic() >= deadline:
                raise TimeoutError
            return response
        except InvalidWave:
            return result(ExecutionStatus.ERROR, "INVALID_WAVE")
        except UnsupportedWave:
            return result(ExecutionStatus.UNSUPPORTED, "UNSUPPORTED_WAVE")
        except OverflowError:
            return result(ExecutionStatus.ERROR, "LIMIT_EXCEEDED")
        except bounded_tools.ToolError as exc:
            return result(ExecutionStatus.ERROR, "FFMPEG_" + exc.reason.value)
        except (TimeoutError, subprocess.TimeoutExpired):
            return result(ExecutionStatus.ERROR, "TIMEOUT")
        except (OSError, subprocess.SubprocessError):
            return result(ExecutionStatus.ERROR, "FFMPEG_TOOL_ERROR")
