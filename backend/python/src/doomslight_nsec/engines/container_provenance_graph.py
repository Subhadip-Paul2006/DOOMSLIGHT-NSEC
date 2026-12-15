"""Rank 07, CMMS: read-only metadata snapshots, not provenance verdicts."""

from __future__ import annotations

from hashlib import sha3_512, sha256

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
from ..temporal_handoff import ExtractedContainerTimestamps, TemporalField
from ._cmms import process
from ._cmms.adapters import ADAPTERS, Extractor, detect_profile, extract
from ._cmms.contracts import (
    AdapterResult,
    Conflict,
    ExtractionReport,
    MetadataField,
    Reason,
    Source,
    Tool,
    ToolFailure,
    Trust,
    compare_claims,
)

__all__ = [
    "AdapterResult",
    "CmmsMetadataEngine",
    "Conflict",
    "ExtractedContainerTimestamps",
    "ExtractionReport",
    "Extractor",
    "MetadataField",
    "Reason",
    "Source",
    "Tool",
    "ToolFailure",
    "Trust",
    "timestamps_from_result",
]


def timestamps_from_result(result: ResultEnvelope) -> ExtractedContainerTimestamps:
    """Project only temporal fields from a trusted in-process CMMS result."""
    result = ResultEnvelope.model_validate(result)
    desc = CmmsMetadataEngine.descriptor
    if (
        result.rank_id != desc.rank_id
        or result.engine_id != desc.engine_id
        or result.engine_version != desc.version
        or result.config_digest is None
        or len(result.findings) != 1
        or result.errors
        or result.status
        not in (
            ExecutionStatus.OK,
            ExecutionStatus.ABSTAINED,
            ExecutionStatus.UNSUPPORTED,
        )
    ):
        raise ValueError("expected a CMMS extraction")
    finding = result.findings[0]
    report = ExtractionReport.model_validate(finding.payload)
    if (
        finding.provenance_sha256 != report.sha256
        or finding.category_code != "cmms_metadata_snapshot"
        or finding.status != result.status
        or (result.input_sha256, result.run_id, result.evidence_id)
        != (report.sha256, report.run_id, report.evidence_id)
        or (result.status is ExecutionStatus.OK)
        != any(a.reason is None for a in report.adapters)
    ):
        raise ValueError("inconsistent CMMS identity or status")
    conflicts = {c.name for c in report.conflicts}
    return ExtractedContainerTimestamps(
        case_id=report.case_id,
        evidence_id=report.evidence_id,
        run_id=report.run_id,
        sha256=report.sha256,
        sha3_512=report.sha3_512,
        config_digest=result.config_digest,
        envelope_sha256=result.sha256(),
        fields=tuple(
            TemporalField.model_validate(
                {
                    **field.model_dump(exclude={"warning"}),
                    "raw_sha256": adapter.raw_sha256,
                    "tool_version": adapter.tool_version,
                    "conflicting": field.available and field.name in conflicts,
                }
            )
            for adapter in report.adapters
            for field in adapter.fields
            if field.name
            in (
                "date_time_original",
                "creation_time",
                "modify_date",
                "duration",
                "time_base",
            )
        ),
    )


class CmmsMetadataEngine:
    """Wire to the trusted custody service, never to a caller-supplied path loader."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_07,
        engine_id="cmms",
        version="0.1.0",
        stage_id="metadata_snap",
        requires_gpu=False,
        supported_media_types=(
            "image/jpeg",
            "image/png",
            "video/mp4",
            "video/quicktime",
            "audio/wav",
        ),
    )

    def __init__(
        self,
        reader: VerifiedEvidenceReader,
        settings: Settings,
        *,
        selected: tuple[Tool, ...] = (),
        runner: process.Runner = process.run_tool,
    ) -> None:
        if (
            not isinstance(selected, tuple)
            or any(not isinstance(t, Tool) for t in selected)
            or len(set(selected)) != len(selected)
        ):
            raise ValueError("select each known extractor at most once")
        self._selected = frozenset(selected)
        self._settings = settings
        self._reader = reader
        self._runner = runner

    def _binary(self, tool: Tool) -> str | None:
        if tool not in self._selected:
            return None
        return (
            self._settings.exiftool_binary
            if tool is Tool.EXIFTOOL
            else self._settings.ffprobe_binary
        )

    def _verified(self, evidence: EvidenceDescriptor) -> bytes | None:
        if evidence.storage_uri != "urn:sha256:" + evidence.sha256:
            return None
        try:
            data = self._reader.read_verified(evidence)
        except Exception:  # noqa: BLE001 - fail closed and never surface reader diagnostics
            return None
        if (
            type(data) is not bytes
            or len(data) != evidence.byte_size
            or sha256(data).hexdigest() != evidence.sha256
            or sha3_512(data).hexdigest() != evidence.sha3_512
        ):
            return None
        return data

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        desc = self.descriptor

        def envelope(
            status: ExecutionStatus,
            *,
            findings: tuple[FindingRecord, ...] = (),
            errors: tuple[ErrorDetail, ...] = (),
            warnings: tuple[str, ...] = (),
        ) -> ResultEnvelope:
            return ResultEnvelope(
                run_id=ctx.run_id,
                rank_id=desc.rank_id,
                engine_id=desc.engine_id,
                engine_version=desc.version,
                evidence_id=evidence.evidence_id,
                input_sha256=evidence.sha256,
                config_digest=ctx.config_digest(),
                status=status,
                findings=findings,
                errors=errors,
                warnings=warnings,
                abstention_reason="No selected extractor returned supported metadata."
                if status is ExecutionStatus.ABSTAINED
                else None,
            )

        if (
            ctx.offline_only is not True
            or ctx.device != "cpu"
            or self._settings.device != "cpu"
            or self._settings.env == "production"
            or evidence.byte_size
            > min(
                1024 * 1024, self._settings.execution_policy.max_synthetic_input_bytes
            )
        ):
            return envelope(
                ExecutionStatus.UNSUPPORTED,
                warnings=("Only bounded synthetic offline CPU inputs are supported.",),
            )
        data = self._verified(evidence) if evidence.case_id == ctx.case_id else None
        if data is None:
            return envelope(
                ExecutionStatus.INTEGRITY_FAILURE,
                errors=(
                    ErrorDetail(
                        code="INTEGRITY_FAILURE",
                        message="Custody verification failed. Extraction stopped.",
                    ),
                ),
            )
        profile = detect_profile(data)
        results = tuple(
            extract(
                adapter,
                evidence,
                data,
                profile,
                self._binary(adapter.tool),
                self._runner,
                selected=adapter.tool in self._selected,
            )
            for adapter in ADAPTERS
        )
        report = ExtractionReport(
            case_id=ctx.case_id,
            run_id=ctx.run_id,
            evidence_id=evidence.evidence_id,
            sha256=evidence.sha256,
            sha3_512=evidence.sha3_512,
            adapters=results,
            conflicts=compare_claims(results),
        )
        requested = [a for a in results if a.reason is not Reason.NOT_REQUESTED]
        status = ExecutionStatus.ABSTAINED
        if any(a.reason is None for a in requested):
            status = ExecutionStatus.OK
        elif requested and all(
            a.reason in (Reason.INPUT_UNSUPPORTED, Reason.UNSUPPORTED_FORMAT)
            for a in requested
        ):
            status = ExecutionStatus.UNSUPPORTED
        finding = FindingRecord(
            finding_id="cmms-metadata-snapshot",
            engine_id=desc.engine_id,
            evidence_id=evidence.evidence_id,
            status=status,
            category_code="cmms_metadata_snapshot",
            confidence=None,
            provenance_sha256=evidence.sha256,
            payload=report.model_dump(mode="json"),
            uncertainty_note="Untrusted metadata and tool reports only. No origin, authenticity or transfer inference.",
        )
        return envelope(
            status,
            findings=(finding,),
            warnings=tuple(w for a in results for w in a.warnings),
        )
