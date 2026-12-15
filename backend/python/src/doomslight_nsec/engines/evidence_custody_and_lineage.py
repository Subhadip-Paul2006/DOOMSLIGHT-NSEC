"""Offline synthetic custody. Registration is the only route from claims to facts."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from io import BytesIO

from ..forensic_contracts import (
    ClaimType,
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    RankId,
    ResultEnvelope,
)
from ..runtime_settings import Settings
from ..temporal_handoff import IngestionClock
from ._custody import ledger, storage
from ._custody.contracts import (
    ConfigurationFailure,
    CustodyEvent,
    CustodyFailure,
    DerivativeRecord,
    DerivativeRequest,
    History,
    IdempotencyConflict,
    IntakeRequest,
    IntegrityFailure,
    InvalidRequest,
    Manifest,
    Registration,
    StorageFailure,
    UnsupportedBackend,
    digest,
)

__all__ = [
    "ClaimType",
    "ConfigurationFailure",
    "CustodyEvent",
    "CustodyFailure",
    "DerivativeRecord",
    "DerivativeRequest",
    "EvidenceCustodyEngine",
    "IdempotencyConflict",
    "IntakeRequest",
    "IntegrityFailure",
    "InvalidRequest",
    "Manifest",
    "Registration",
    "StorageFailure",
    "UnsupportedBackend",
]


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _registration(request: IntakeRequest, m: Manifest) -> Registration:
    if (
        request.declared_size != m.byte_size
        or request.expected_sha256 not in (None, m.sha256)
        or request.expected_sha3_512 not in (None, m.sha3_512)
    ):
        raise IntegrityFailure()
    evidence = EvidenceDescriptor(
        evidence_id=request.evidence_id,
        case_id=request.case_id,
        media_type=request.media_type,
        byte_size=m.byte_size,
        sha256=m.sha256,
        sha3_512=m.sha3_512,
        storage_uri=f"urn:sha256:{m.sha256}",
        declared_metadata=request.declared_metadata,
    )
    return Registration(
        intake=request,
        evidence=evidence,
        manifest=m,
        history=History(declared_platform=request.declared_platform),
    )


class EvidenceCustodyEngine:
    """One rank owner; use register_original before dispatching its descriptor."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_01,
        engine_id="evidence_custody_and_lineage",
        version="0.1.0",
        stage_id="custody",
        requires_gpu=False,
        supported_media_types=("*/*",),
    )

    def __init__(
        self, settings: Settings, *, clock: Callable[[], datetime] = _utc_now
    ) -> None:
        if settings.storage_backend != "posix_worm":
            raise UnsupportedBackend()
        try:
            settings = Settings.model_validate(settings.model_dump())
            if settings.env == "production" or settings.device != "cpu":
                raise ConfigurationFailure()
            self._vault, derived = storage.roots(
                settings.worm_root_dir, settings.derived_artifacts_dir
            )
        except (TypeError, ValueError, OSError, RuntimeError):
            raise ConfigurationFailure() from None
        self._originals = storage.Store(self._vault, self._vault)
        self._derived = storage.Store(derived, self._vault)
        self._limit = settings.execution_policy.max_synthetic_input_bytes
        self._clock = clock
        with ledger.transaction(self._vault, initialize_with=derived):
            self._originals.recover()
            self._derived.recover()

    def _now(self) -> datetime:
        now = self._clock()
        if now.utcoffset() is None:
            raise ConfigurationFailure()
        return now.astimezone(timezone.utc)

    def _checkpoint(self, name: str) -> None:
        """Private test seam for process interruption; never invoked by input data."""

    def _parent(
        self,
        db: sqlite3.Connection,
        evidence_id: str,
        *,
        snapshot: BytesIO | None = None,
    ) -> Registration:
        parent = self._registered(db, evidence_id)
        storage.verify(
            storage.address(self._vault, parent.evidence.sha256),
            parent.manifest,
            snapshot=snapshot,
        )
        return parent

    def _registered(self, db: sqlite3.Connection, evidence_id: str) -> Registration:
        parent = ledger.load(db, "original", evidence_id)
        if (
            not isinstance(parent, Registration)
            or parent.manifest.byte_size > self._limit
        ):
            raise IntegrityFailure()
        if digest(parent) != digest(_registration(parent.intake, parent.manifest)):
            raise IntegrityFailure()
        return parent

    @contextmanager
    def open_reader(self, evidence: EvidenceDescriptor) -> Iterator[storage.Reader]:
        """Verified, fresh original cursor. Consumers must hash the bytes they use."""
        with ledger.transaction(self._vault, read_only=True) as db:
            parent = self._registered(db, evidence.evidence_id)
            if digest(parent.evidence) != digest(evidence):
                raise IntegrityFailure()
        path = storage.address(self._vault, parent.evidence.sha256)
        with storage.open_verified(path, parent.manifest) as cursor:
            yield cursor

    def read_verified(self, evidence: EvidenceDescriptor) -> bytes:
        """Independent bounded snapshot. Do not reopen a path after verification."""
        return self.read_with_ingestion(evidence)[0]

    def read_with_ingestion(
        self, evidence: EvidenceDescriptor
    ) -> tuple[bytes, IngestionClock]:
        """Bind the registration event to the same verified immutable snapshot."""
        with (
            ledger.transaction(self._vault, read_only=True) as db,
            BytesIO() as snapshot,
        ):
            parent = self._parent(db, evidence.evidence_id, snapshot=snapshot)
            if digest(parent.evidence) != digest(evidence):
                raise IntegrityFailure()
            first = ledger.events(db, parent.evidence.evidence_id)[0]
            return snapshot.getvalue(), IngestionClock(
                event_id=first.event_id,
                occurred_at=first.occurred_at,
                evidence_id=first.evidence_id,
                case_id=first.case_id,
                sha256=first.original_sha256,
            )

    def register_original(
        self, request: IntakeRequest, source: storage.Reader
    ) -> Registration:
        try:
            request = IntakeRequest.model_validate(request)
        except (TypeError, ValueError, RecursionError):
            raise InvalidRequest() from None
        with ledger.transaction(self._vault) as db:
            prior = ledger.load(
                db, "original", request.evidence_id, request.idempotency_key
            )
            if prior is not None and (
                not isinstance(prior, Registration)
                or digest(request) != digest(prior.intake)
            ):
                raise IdempotencyConflict()
            if request.declared_size > self._limit:
                raise IntegrityFailure()
            with self._originals.stage(
                source,
                request.declared_size,
                self._checkpoint,
                replay=prior is not None,
            ) as (path, m):
                if prior is not None and prior.manifest != m:
                    raise IdempotencyConflict()
                record = _registration(request, m)
                self._originals.publish(
                    path, m, known=ledger.known(db, "original", m.sha256)
                )
                if prior is not None:
                    if digest(record) != digest(prior):
                        raise IntegrityFailure()
                    return prior
                self._checkpoint("published")
                ledger.save(db, record)
                self._checkpoint("transaction")
                ledger.append(db, record, self._now(), request.collector_id)
        self._checkpoint("committed")
        return record

    def register_derivative(
        self, request: DerivativeRequest, source: storage.Reader
    ) -> DerivativeRecord:
        try:
            request = DerivativeRequest.model_validate(request)
        except (TypeError, ValueError, RecursionError):
            raise InvalidRequest() from None
        with ledger.transaction(self._vault) as db:
            parent = self._parent(db, request.parent_evidence_id)
            if (
                parent.evidence.case_id != request.case_id
                or parent.evidence.sha256 != request.parent_sha256
                or request.declared_size > self._limit
            ):
                raise IntegrityFailure()
            prior = ledger.load(
                db, "derived", request.derivative_id, request.idempotency_key
            )
            if prior is not None and (
                not isinstance(prior, DerivativeRecord)
                or digest(request) != digest(prior.request)
            ):
                raise IdempotencyConflict()
            with self._derived.stage(
                source,
                request.declared_size,
                self._checkpoint,
                replay=prior is not None,
            ) as (path, m):
                if prior is not None and prior.output_sha256 != m.sha256:
                    raise IdempotencyConflict()
                # The caller's stream may block or execute callbacks; replay the
                # parent after reading it and before publishing any derivative.
                storage.verify(
                    storage.address(self._vault, request.parent_sha256), parent.manifest
                )
                self._derived.publish(
                    path, m, known=ledger.known(db, "derived", m.sha256)
                )
                if prior is not None:
                    return prior
                self._checkpoint("published")
                child = DerivativeRecord(
                    request=request, output_sha256=m.sha256, created_at=self._now()
                )
                ledger.save(db, child)
                self._checkpoint("transaction")
                ledger.append(
                    db, parent, child.created_at, request.actor_id, child=child
                )
        self._checkpoint("committed")
        return child

    def events(self, evidence_id: str) -> tuple[CustodyEvent, ...]:
        with ledger.transaction(self._vault) as db:
            return ledger.events(db, evidence_id)

    def correct(self, evidence_id: str, *, actor_id: str, reason: str) -> CustodyEvent:
        with ledger.transaction(self._vault) as db:
            parent = self._parent(db, evidence_id)
            return ledger.append(db, parent, self._now(), actor_id, correction=reason)

    def derivatives(self, evidence_id: str) -> tuple[DerivativeRecord, ...]:
        with ledger.transaction(self._vault) as db:
            return ledger.derivatives(db, evidence_id)

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        """The registry receives a descriptor only. Never follow its supplied URI."""
        desc = self.descriptor
        findings: tuple[FindingRecord, ...] = ()
        errors: tuple[ErrorDetail, ...] = ()
        try:
            with ledger.transaction(self._vault) as db:
                parent = self._parent(db, evidence.evidence_id)
                if (
                    evidence.case_id != ctx.case_id
                    or ctx.device != "cpu"
                    or digest(parent.evidence) != digest(evidence)
                ):
                    raise IntegrityFailure()
            status = ExecutionStatus.OK
            findings = (
                FindingRecord(
                    finding_id="original-byte-fixity",
                    engine_id=desc.engine_id,
                    evidence_id=evidence.evidence_id,
                    status=status,
                    confidence=None,
                    category_code="BYTE_IDENTITY",
                    provenance_sha256=evidence.sha256,
                    payload={
                        "claim_type": ClaimType.OBSERVED.value,
                        "sha3_512": evidence.sha3_512,
                        "byte_size": evidence.byte_size,
                        "platform_status": ClaimType.UNKNOWN.value,
                        "minimum_hops": 0,
                        "maximum_hops": None,
                        "hop_order": None,
                    },
                    uncertainty_note="Byte agreement only; capture, authorship and platform history are unverified.",
                ),
            )
        except CustodyFailure as exc:
            status = ExecutionStatus.INTEGRITY_FAILURE
            errors = (
                ErrorDetail(
                    code=exc.code,
                    message="Original fixity not established. Processing stopped.",
                ),
            )
        return ResultEnvelope(
            run_id=ctx.run_id,
            rank_id=desc.rank_id,
            engine_id=desc.engine_id,
            engine_version=desc.version,
            evidence_id=evidence.evidence_id,
            status=status,
            findings=findings,
            errors=errors,
            input_sha256=evidence.sha256,
            config_digest=ctx.config_digest(),
        )
