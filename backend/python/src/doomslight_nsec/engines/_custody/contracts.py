"""Frozen claims, measured data, local receipts and failure categories."""

from __future__ import annotations

from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import AwareDatetime, Field, StrictInt, model_validator

from ...forensic_contracts import (
    ClaimType,
    Digest,
    EvidenceDescriptor,
    JsonObject,
    Text,
    _Contract,
)

CHUNK_BYTES = 1024 * 1024
Identifier = Annotated[
    str, Field(strict=True, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}$")
]
SHA3 = Annotated[str, Field(strict=True, pattern=r"^[0-9a-f]{128}$")]
Size = Annotated[StrictInt, Field(ge=0)]


class CustodyFailure(Exception):
    """Never carry caller input, raw exceptions or filesystem paths."""

    code = "CUSTODY_FAILED"

    def __init__(self) -> None:
        super().__init__(self.code)


class InvalidRequest(CustodyFailure):
    code = "INVALID_REQUEST"


class ConfigurationFailure(CustodyFailure):
    code = "UNSAFE_CONFIGURATION"


class UnsupportedBackend(ConfigurationFailure):
    code = "UNSUPPORTED_BACKEND"


class StorageFailure(CustodyFailure):
    code = "PERSISTENCE_FAILED"


class IntegrityFailure(StorageFailure):
    code = "INTEGRITY_FAILURE"


class IdempotencyConflict(CustodyFailure):
    code = "IDEMPOTENCY_CONFLICT"


class IntakeRequest(_Contract):
    case_id: Identifier
    evidence_id: Identifier
    exhibit_label: Text
    acquisition_method: Text
    source_description: Text
    collector_id: Identifier
    party: Text
    media_type: Text
    declared_size: Size
    idempotency_key: Identifier
    expected_sha256: Digest | None = None
    expected_sha3_512: SHA3 | None = None
    declared_metadata: JsonObject = Field(default_factory=dict)
    declared_platform: Text | None = None


class DerivativeRequest(_Contract):
    case_id: Identifier
    parent_evidence_id: Identifier
    parent_sha256: Digest
    derivative_id: Identifier
    actor_id: Identifier
    transform_name: Text
    transform_version: Text
    parameters: JsonObject = Field(default_factory=dict)
    declared_size: Size
    idempotency_key: Identifier


class Chunk(_Contract):
    offset: Size
    length: Annotated[StrictInt, Field(gt=0, le=CHUNK_BYTES)]
    sha256: Digest
    chunk_id: Text


class Manifest(_Contract):
    byte_size: Size
    sha256: Digest
    sha3_512: SHA3
    chunks: tuple[Chunk, ...]

    @model_validator(mode="after")
    def _check_coverage(self) -> Self:
        offset = 0
        for part in self.chunks:
            if (
                part.offset != offset
                or part.length != min(CHUNK_BYTES, self.byte_size - offset)
                or part.chunk_id != f"{offset}:{part.sha256}"
            ):
                raise ValueError("invalid chunk identity or coverage")
            offset += part.length
        if offset != self.byte_size:
            raise ValueError("incomplete manifest")
        return self


class History(_Contract):
    """A declaration is not a transfer receipt. No calibrated inference in ML-01."""

    declared_platform: Text | None
    declaration_type: Literal[ClaimType.DECLARED] = ClaimType.DECLARED
    platform_status: Literal[ClaimType.UNKNOWN] = ClaimType.UNKNOWN
    minimum_hops: Literal[0] = 0
    maximum_hops: None = None
    hop_order: None = None


class Registration(_Contract):
    intake: IntakeRequest
    evidence: EvidenceDescriptor
    manifest: Manifest
    history: History


class DerivativeRecord(_Contract):
    request: DerivativeRequest
    output_sha256: Digest
    created_at: AwareDatetime
    relationship: Literal["DERIVED_FROM"] = "DERIVED_FROM"
    # The two byte strings are measured; the transform itself is not witnessed.
    claim_type: Literal[ClaimType.DECLARED] = ClaimType.DECLARED


class CustodyEvent(_Contract):
    evidence_id: Identifier
    case_id: Identifier
    sequence: Annotated[StrictInt, Field(gt=0)]
    event_type: Literal["REGISTERED", "DERIVATIVE_REGISTERED", "CORRECTION"]
    actor_id: Identifier
    occurred_at: AwareDatetime
    original_sha256: Digest
    idempotency_key: Identifier
    previous_sha256: Digest | None
    record_sha256: Digest
    reason: Text | None = None

    @property
    def event_id(self) -> str:
        return digest(self)


def digest(record: _Contract) -> str:
    return sha256(record.deterministic_canonical_json()).hexdigest()
