"""Immutable, JSON-safe boundaries. No file access or engine discovery."""

from __future__ import annotations

import base64
import hashlib
import json
import math
from collections.abc import Mapping
from contextlib import AbstractContextManager
from enum import StrEnum
from pathlib import Path
from types import MappingProxyType
from typing import Annotated, Literal, Protocol, Self, runtime_checkable

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    PlainSerializer,
    StrictBool,
    StrictBytes,
    StrictInt,
    ValidationInfo,
    model_validator,
)


class RankId(StrEnum):
    RANK_01 = "rank_01"
    RANK_02 = "rank_02"
    RANK_03 = "rank_03"
    RANK_04 = "rank_04"
    RANK_05 = "rank_05"
    RANK_06 = "rank_06"
    RANK_07 = "rank_07"
    RANK_08 = "rank_08"
    RANK_09 = "rank_09"
    RANK_10 = "rank_10"
    RANK_11 = "rank_11"
    RANK_12 = "rank_12"
    RANK_13 = "rank_13"
    RANK_14 = "rank_14"
    RANK_15 = "rank_15"
    RANK_16 = "rank_16"
    RANK_17 = "rank_17"
    RANK_18 = "rank_18"
    RANK_19 = "rank_19"
    RANK_20 = "rank_20"
    RANK_21 = "rank_21"
    RANK_22 = "rank_22"
    RANK_23 = "rank_23"
    RANK_24 = "rank_24"


class ClaimType(StrEnum):
    OBSERVED = "OBSERVED"
    DECLARED = "DECLARED"
    INFERRED = "INFERRED"
    UNKNOWN = "UNKNOWN"


class ExecutionStatus(StrEnum):
    OK = "OK"
    ABSTAINED = "ABSTAINED"
    UNSUPPORTED = "UNSUPPORTED"
    ERROR = "ERROR"
    INTEGRITY_FAILURE = "INTEGRITY_FAILURE"


def _immutable(value: object) -> object:
    """Detach all containers. Frozen model attributes alone don't protect nested JSON."""
    if isinstance(value, Mapping):
        if any(not isinstance(key, str) for key in value):
            raise ValueError("expected string keys")
        return MappingProxyType({key: _immutable(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_immutable(item) for item in value)
    if value is None or type(value) in (str, int, bool):
        return value
    if isinstance(value, float) and math.isfinite(value):
        return value
    raise ValueError("expected finite JSON values")


def _plain(value: object) -> object:
    if isinstance(value, Mapping):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, tuple):
        return [_plain(v) for v in value]
    return value


JsonObject = Annotated[
    Mapping[str, object], AfterValidator(_immutable), PlainSerializer(_plain)
]
Text = Annotated[str, Field(strict=True, min_length=1, pattern=r"\S")]
Digest = Annotated[str, Field(strict=True, pattern=r"^[0-9a-f]{64}$")]
Device = Literal["cpu", "cuda", "mps"]


class _Contract(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        allow_inf_nan=False,
        revalidate_instances="always",
    )

    def deterministic_canonical_json(self) -> bytes:
        return json.dumps(
            self.model_dump(mode="json"),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")


class ErrorDetail(_Contract):
    code: Text
    message: Text
    retryable: StrictBool = False
    details: JsonObject = Field(default_factory=dict)


class EvidenceDescriptor(_Contract):
    schema_version: Literal["1.0.0"] = "1.0.0"
    evidence_id: Text
    case_id: Text
    media_type: Text
    byte_size: Annotated[StrictInt, Field(ge=0)]
    sha256: Digest
    sha3_512: Annotated[str, Field(strict=True, pattern=r"^[0-9a-f]{128}$")]
    storage_uri: Text
    declared_metadata: JsonObject = Field(default_factory=dict)


class ReadCursor(Protocol):
    def read(self, size: int, /) -> bytes: ...


class OriginalStreamProvider(Protocol):
    """Independent, read-only cursor bound to the original custody descriptor."""

    def open_reader(
        self, evidence: EvidenceDescriptor
    ) -> AbstractContextManager[ReadCursor]: ...


class VerifiedEvidenceReader(Protocol):
    """Trusted custody service: return only the bytes verified on this read."""

    def read_verified(self, evidence: EvidenceDescriptor) -> bytes: ...


class EngineDescriptor(_Contract):
    rank_id: RankId
    engine_id: Text
    version: Text
    stage_id: Text
    requires_gpu: StrictBool
    supported_media_types: Annotated[tuple[Text, ...], Field(min_length=1)]
    queue_name: Text | None = None
    workload_class: Text | None = None
    timeout_s: Annotated[StrictInt, Field(gt=0)] | None = None
    checkpoint: Text | None = None
    retry_error_classes: tuple[Text, ...] = ()


class ExecutionContext(_Contract):
    run_id: Text
    case_id: Text
    device: Device
    offline_only: Literal[True] = True
    seed: StrictInt
    temp_dir: Path

    def config_digest(self) -> str:
        """Hash repeatable execution parameters, not run IDs or scratch paths."""
        settings = self.model_dump(
            mode="json", include={"device", "offline_only", "seed"}
        )
        raw = json.dumps(settings, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
        return hashlib.sha256(raw).hexdigest()


class FindingRecord(_Contract):
    finding_id: Text
    engine_id: Text
    evidence_id: Text
    status: ExecutionStatus
    category_code: Text | None = None
    severity: Literal["info", "low", "medium", "high", "critical"] | None = None
    confidence: Annotated[float, Field(strict=True, ge=0, le=1)] | None
    uncertainty_note: Text | None = None
    provenance_sha256: Digest
    payload: JsonObject = Field(default_factory=dict)


class ResultEnvelope(_Contract):
    schema_version: Literal["1.0.0"] = "1.0.0"
    # An invalid request may lack identity or a digest. Never invent those values.
    run_id: Text | None
    rank_id: RankId | None
    engine_id: Text | None
    engine_version: Text | None
    evidence_id: Text | None
    status: ExecutionStatus
    findings: tuple[FindingRecord, ...] = ()
    errors: tuple[ErrorDetail, ...] = ()
    warnings: tuple[Text, ...] = ()
    abstention_reason: Text | None = None
    input_sha256: Digest | None
    config_digest: Digest | None

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.status is ExecutionStatus.ERROR:
            if not self.errors:
                raise ValueError("ERROR requires an error detail")
        elif None in (
            self.run_id,
            self.rank_id,
            self.engine_id,
            self.engine_version,
            self.evidence_id,
            self.input_sha256,
            self.config_digest,
        ):
            raise ValueError("missing result identity")
        if self.status is ExecutionStatus.OK and self.errors:
            raise ValueError("OK cannot contain errors")
        if (self.status is ExecutionStatus.ABSTAINED) != (
            self.abstention_reason is not None
        ):
            raise ValueError("only abstentions require an abstention reason")
        for item in self.findings:
            if (item.engine_id, item.evidence_id) != (self.engine_id, self.evidence_id):
                raise ValueError("finding has a different source")
        return self

    def sha256(self) -> str:
        return hashlib.sha256(self.deterministic_canonical_json()).hexdigest()


class RankEngine(Protocol):
    @property
    def descriptor(self) -> EngineDescriptor: ...

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope: ...


class NativeErrorCode(StrEnum):
    OK = "OK"
    LIMIT_EXCEEDED = "LIMIT_EXCEEDED"
    TIMEOUT = "TIMEOUT"
    INVALID_INPUT = "INVALID_INPUT"
    UNSUPPORTED = "UNSUPPORTED"
    INTERNAL = "INTERNAL"


def _decode_bytes(value: object, info: ValidationInfo) -> object:
    if info.mode == "json" and isinstance(value, str):
        return base64.b64decode(value, validate=True)
    return value


def _encode_bytes(value: bytes) -> str:
    return base64.b64encode(value).decode("ascii")


WireBytes = Annotated[
    StrictBytes,
    BeforeValidator(_decode_bytes),
    PlainSerializer(_encode_bytes, when_used="json"),
]


class NativeLimits(_Contract):
    max_input_bytes: Annotated[StrictInt, Field(gt=0)]
    timeout_ms: Annotated[StrictInt, Field(gt=0)]


class NativeCallRequest(_Contract):
    schema_version: Literal["1.0.0"] = "1.0.0"
    payload: WireBytes
    limits: NativeLimits

    @model_validator(mode="after")
    def _bounded(self) -> Self:
        if len(self.payload) > self.limits.max_input_bytes:
            raise ValueError("payload exceeds max_input_bytes")
        return self


class NativeCallResponse(_Contract):
    schema_version: Literal["1.0.0"] = "1.0.0"
    code: NativeErrorCode
    payload: WireBytes = b""

    @model_validator(mode="after")
    def _no_partial_output(self) -> Self:
        if self.code is not NativeErrorCode.OK and self.payload:
            raise ValueError("failed native operations must discard output")
        return self


@runtime_checkable
class NativeBackendContract(Protocol):
    def call(self, request: NativeCallRequest) -> NativeCallResponse: ...
