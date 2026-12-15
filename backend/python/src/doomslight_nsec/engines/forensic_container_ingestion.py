"""Rank 12 public owner: verified originals -> bounded offline fixture intake."""

from __future__ import annotations

import json
from hashlib import sha256
from io import BytesIO
from time import monotonic
from zipfile import BadZipFile, LargeZipFile, ZipFile

from ..forensic_contracts import (
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    OriginalStreamProvider,
    RankId,
    ResultEnvelope,
)
from ..runtime_settings import Settings
from ._container_intake.archive import (
    INPUT_LIMIT,
    Facts,
    attachment,
    central,
    detect,
    members,
)
from ._container_intake.contracts import (
    EXTRACTOR,
    PROFILE,
    VERSION,
    ChildContext,
    ContainerContext,
    Diagnostic,
    Pair,
    Rejected,
)
from ._container_intake.report import read_report, time_gate
from ._container_intake.staging import measure, staging

__all__ = ["ContainerContext", "ForensicContainerIngestion"]
_TIMEOUT = 10


def _address(*parts: str) -> str:
    data = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()
    return sha256(data).hexdigest()


def _verified(
    reader: OriginalStreamProvider,
    evidence: EvidenceDescriptor,
    deadline: float,
    snapshot: BytesIO | None = None,
) -> None:
    if evidence.storage_uri != "urn:sha256:" + evidence.sha256:
        raise Rejected("INTEGRITY_FAILURE", "PARENT_DESCRIPTOR")
    expected = Pair(evidence.byte_size, evidence.sha256, evidence.sha3_512)
    try:
        with reader.open_reader(evidence) as cursor:
            observed = measure(cursor, expected.size, deadline, snapshot)
    except Rejected:
        raise
    except Exception:  # noqa: BLE001 - trusted custody boundary, suppress private diagnostics
        raise Rejected("INTEGRITY_FAILURE", "CUSTODY_REFUSAL") from None
    if observed != expected:
        raise Rejected("INTEGRITY_FAILURE", "PARENT_FIXITY")
    if snapshot is not None:
        snapshot.seek(0)


class ForensicContainerIngestion:
    """Offline synthetic-only extractor; no vendor parser, queue or registry changes."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_12,
        engine_id=EXTRACTOR,
        version=VERSION,
        stage_id="container_intake",
        requires_gpu=False,
        supported_media_types=("*/*",),
        timeout_s=_TIMEOUT,
    )

    def __init__(self, reader: OriginalStreamProvider, settings: Settings) -> None:
        self._reader = reader
        self._settings = Settings.model_validate(settings.model_dump())

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        facts = Facts()
        deadline = monotonic() + _TIMEOUT
        settings = self._settings
        container_id = _address(
            "rank12/parent", evidence.case_id, evidence.evidence_id, evidence.sha256
        )

        def response(
            error: Rejected | None = None,
            *,
            children: tuple[ChildContext, ...] = (),
            directory: str | None = None,
            verified: bool = False,
        ) -> ResultEnvelope:
            status = ExecutionStatus.OK
            if error:
                if error.state == "INTEGRITY_FAILURE":
                    status = ExecutionStatus.INTEGRITY_FAILURE
                elif error.state in (
                    "PARSER_UNAVAILABLE",
                    "UNSUPPORTED_FORMAT",
                    "UNSUPPORTED_MEMBER",
                ):
                    status = ExecutionStatus.UNSUPPORTED
                elif error.state == "NO_SUPPORTED_MEMBERS":
                    status = ExecutionStatus.ABSTAINED
                else:
                    status = ExecutionStatus.ERROR
            findings: tuple[FindingRecord, ...] = ()
            diagnostic = (
                Diagnostic(code=error.code, record=error.record) if error else None
            )
            if verified:
                skipped = (
                    (1 if children else facts.members)
                    if status
                    in (
                        ExecutionStatus.OK,
                        ExecutionStatus.ABSTAINED,
                        ExecutionStatus.UNSUPPORTED,
                    )
                    else 0
                )
                report = ContainerContext(
                    state=error.state if error else "EXTRACTED",
                    container_id=container_id,
                    evidence_id=evidence.evidence_id,
                    case_id=evidence.case_id,
                    run_id=ctx.run_id,
                    parent_sha256=evidence.sha256,
                    parent_sha3_512=evidence.sha3_512,
                    parent_byte_size=evidence.byte_size,
                    observed_format=facts.format,
                    profile=PROFILE if facts.supported else None,
                    supported=facts.supported,
                    member_count=facts.members,
                    extracted_count=len(children),
                    skipped_count=skipped,
                    rejected_count=facts.members - len(children) - skipped,
                    diagnostics=(diagnostic,) if diagnostic else (),
                    children=children,
                )
                findings = (
                    FindingRecord(
                        finding_id="bounded-container-intake",
                        category_code=self.descriptor.stage_id,
                        engine_id=EXTRACTOR,
                        evidence_id=evidence.evidence_id,
                        status=status,
                        confidence=None,
                        provenance_sha256=evidence.sha256,
                        uncertainty_note="Synthetic profile only. No authenticity or source finding.",
                        payload={
                            "report": report.model_dump(mode="json"),
                            "artifact_directory": directory,
                        },
                    ),
                )
            detail = (
                ()
                if error is None
                else (
                    ErrorDetail(
                        code=error.state,
                        message="No complete extraction was published.",
                        details={"reason": error.code, "record": error.record},
                    ),
                )
            )
            return ResultEnvelope(
                rank_id=RankId.RANK_12,
                engine_id=EXTRACTOR,
                engine_version=VERSION,
                evidence_id=evidence.evidence_id,
                run_id=ctx.run_id,
                input_sha256=evidence.sha256,
                config_digest=ctx.config_digest(),
                status=status,
                findings=findings,
                errors=detail,
                abstention_reason=error.code
                if error and status == ExecutionStatus.ABSTAINED
                else None,
            )

        if (
            settings.env != "test"
            or ctx.offline_only is not True
            or ctx.device != "cpu"
            or settings.device != "cpu"
            or settings.storage_backend != "posix_worm"
        ):
            return response(
                Rejected("UNSUPPORTED_FORMAT", "OFFLINE_TEST_CONTEXT_REQUIRED")
            )
        if evidence.case_id != ctx.case_id:
            return response(Rejected("INTEGRITY_FAILURE", "CASE_MISMATCH"))
        if evidence.byte_size > min(
            INPUT_LIMIT, settings.execution_policy.max_synthetic_input_bytes
        ):
            return response(Rejected("LIMIT_EXCEEDED", "INPUT_SIZE_LIMIT"))

        with BytesIO() as source:
            try:
                _verified(self._reader, evidence, deadline, source)
            except Rejected as error:
                return response(error)
            refixity_attempted = refixity_ok = False
            try:
                facts.format = detect(source.read(8))
                if facts.format == "EWF":
                    raise Rejected("PARSER_UNAVAILABLE", "NO_APPROVED_EWF_PARSER")
                if facts.format != "ZIP":
                    raise Rejected("UNSUPPORTED_FORMAT", "UNKNOWN_CONTAINER")
                count, offset = central(source)
                try:
                    with ZipFile(source, "r", allowZip64=False) as archive:
                        listing = members(source, archive, count, offset)
                        facts.members = len(listing)
                        if not listing:
                            raise Rejected("NO_SUPPORTED_MEMBERS", "EMPTY_ZIP")
                        if "report.xml" not in listing:
                            raise Rejected(
                                "UNSUPPORTED_FORMAT", "NO_ALLOWLISTED_REPORT"
                            )
                        plan = read_report(
                            archive, listing["report.xml"], facts, deadline
                        )
                        for item in plan:
                            if item.path not in listing:
                                raise Rejected(
                                    "MALFORMED_RECORD",
                                    "MISSING_REFERENCED_MEMBER",
                                    item.ordinal,
                                )
                            if item.pair.size != listing[item.path].file_size:
                                raise Rejected(
                                    "MALFORMED_RECORD",
                                    "DECLARED_SIZE_MISMATCH",
                                    item.ordinal,
                                )
                        payload_paths = listing.keys() - {"report.xml"}
                        if any(not attachment(path) for path in payload_paths):
                            raise Rejected(
                                "UNSUPPORTED_MEMBER", "MEMBER_NOT_ALLOWLISTED"
                            )
                        if payload_paths != {item.path for item in plan}:
                            raise Rejected("MALFORMED_RECORD", "UNREFERENCED_MEMBER")
                        if not plan:
                            raise Rejected("NO_SUPPORTED_MEMBERS", "NO_ATTACHMENTS")
                        children: list[ChildContext] = []
                        with staging(
                            settings.derived_artifacts_dir, settings.worm_root_dir
                        ) as stage:
                            for item in plan:
                                child_id = _address(
                                    "rank12/child", container_id, item.path
                                )
                                name = child_id + ".txt"
                                with (
                                    archive.open(listing[item.path], "r") as src,
                                    stage.create(name) as dst,
                                ):
                                    observed = measure(
                                        src, item.pair.size, deadline, dst, text=True
                                    )
                                if observed != item.pair:
                                    raise Rejected(
                                        "INTEGRITY_FAILURE",
                                        "CHILD_DIGEST_DISCREPANCY",
                                        item.ordinal,
                                    )
                                stage.verify(name, observed, deadline)
                                children.append(
                                    ChildContext(
                                        exhibit_id=child_id,
                                        artifact_name=name,
                                        path=item.path,
                                        record_id=item.key,
                                        parent_evidence_id=evidence.evidence_id,
                                        parent_sha256=evidence.sha256,
                                        parent_sha3_512=evidence.sha3_512,
                                        declared_size=item.pair.size,
                                        actual_size=observed.size,
                                        sha256=observed.sha256,
                                        sha3_512=observed.sha3_512,
                                        label=item.label,
                                        label_source="REPORT_DECLARATION"
                                        if item.label is not None
                                        else None,
                                    )
                                )
                            # Re-fixity through a new custody stream, never the parsed snapshot.
                            refixity_attempted = True
                            _verified(self._reader, evidence, deadline)
                            refixity_ok = True
                            for item, child in zip(plan, children, strict=True):
                                stage.verify(child.artifact_name, item.pair, deadline)
                            result = response(
                                children=tuple(children),
                                directory=stage.path.name,
                                verified=True,
                            )
                            time_gate(deadline)
                            stage.publish()
                            return result
                except (
                    BadZipFile,
                    LargeZipFile,
                    UnicodeError,
                    EOFError,
                    ValueError,
                    NotImplementedError,
                    RuntimeError,
                ):
                    raise Rejected("MALFORMED_CONTAINER", "CORRUPT_ZIP") from None
            except Rejected as error:
                # Reject even an unsupported-format report if fresh fixity no longer holds.
                if not refixity_attempted:
                    try:
                        _verified(self._reader, evidence, deadline)
                        refixity_ok = True
                    except Rejected as integrity:
                        if error.code == integrity.code == "PROCESSING_DEADLINE":
                            return response(error)
                        return response(integrity)
                return response(error, verified=refixity_ok)
