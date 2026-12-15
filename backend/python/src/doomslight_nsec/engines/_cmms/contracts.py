"""Immutable metadata views; no classification, scoring or trust in tag contents."""

from __future__ import annotations

from enum import StrEnum
from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, StrictInt, StrictStr, model_validator

from ...forensic_contracts import ClaimType, Digest, Text, _Contract


class Tool(StrEnum):
    EXIFTOOL = "exiftool"
    FFPROBE = "ffprobe"


class Reason(StrEnum):
    NOT_REQUESTED = "NOT_REQUESTED"
    NOT_PRESENT = "NOT_PRESENT"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    INPUT_UNSUPPORTED = "INPUT_UNSUPPORTED"
    TOOL_NOT_CONFIGURED = "TOOL_NOT_CONFIGURED"
    TOOL_NOT_FOUND = "TOOL_NOT_FOUND"
    TIMEOUT = "TIMEOUT"
    TOOL_ERROR = "TOOL_ERROR"
    OUTPUT_LIMIT = "OUTPUT_LIMIT"
    MALFORMED_OUTPUT = "MALFORMED_OUTPUT"
    VERSION_UNAVAILABLE = "VERSION_UNAVAILABLE"


class ToolFailure(Exception):
    def __init__(self, reason: Reason) -> None:
        self.reason = reason
        super().__init__(reason.value)


class Trust(StrEnum):
    DECLARED_ONLY = "DECLARED_ONLY"
    TOOL_REPORTED = "TOOL_REPORTED"
    UNKNOWN = "UNKNOWN"


class Source(StrEnum):
    EXIF = "EXIF"
    XMP = "XMP"
    QUICKTIME = "QUICKTIME"
    FORMAT = "FORMAT"
    STREAM = "STREAM"
    FORMAT_TAG = "FORMAT_TAG"
    STREAM_TAG = "STREAM_TAG"
    UNKNOWN = "UNKNOWN"


def classification(source: Source, available: bool) -> tuple[ClaimType, Trust]:
    if not available or source is Source.UNKNOWN:
        return ClaimType.UNKNOWN, Trust.UNKNOWN
    if source in (Source.FORMAT, Source.STREAM):
        return ClaimType.OBSERVED, Trust.TOOL_REPORTED
    return ClaimType.DECLARED, Trust.DECLARED_ONLY


class MetadataField(_Contract):
    name: Text
    source_key: Text
    source: Source
    tool: Tool
    stream_index: StrictInt | None = None
    raw_value: StrictStr | StrictInt | None = None
    available: StrictBool
    reason: Reason | None = None
    claim_type: ClaimType
    trust: Trust
    warning: Text

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if (self.raw_value is not None) != self.available or (
            self.reason is None
        ) != self.available:
            raise ValueError("invalid availability")
        if self.source is not Source.UNKNOWN:
            embedded = self.source in (Source.EXIF, Source.XMP, Source.QUICKTIME)
            if embedded != (self.tool is Tool.EXIFTOOL):
                raise ValueError("field source does not match tool")
        if (self.claim_type, self.trust) != classification(
            self.source, self.available and self.name != "unknown"
        ):
            raise ValueError("inconsistent trust classification")
        return self


class AdapterResult(_Contract):
    tool: Tool
    adapter_version: Literal["1.0.0"] = "1.0.0"
    tool_version: Text | None = None
    evidence_id: Text
    input_sha256: Digest
    fields: tuple[MetadataField, ...]
    raw_json: StrictStr | None = None
    raw_sha256: Digest | None = None
    reason: Reason | None = None
    warnings: tuple[Text, ...] = ()

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        digest = (
            sha256(self.raw_json.encode()).hexdigest()
            if self.raw_json is not None
            else None
        )
        if (
            digest != self.raw_sha256
            or not self.fields
            or any(f.tool != self.tool for f in self.fields)
        ):
            raise ValueError("invalid raw digest or field owner")
        supported = any(
            f.available and f.trust is not Trust.UNKNOWN for f in self.fields
        )
        if supported != (self.reason is None):
            raise ValueError("incorrect extraction status")
        if self.reason is None or self.reason is Reason.NOT_PRESENT:
            if self.tool_version is None or self.raw_json is None:
                raise ValueError("missing source output")
        elif self.raw_json is not None or any(f.available for f in self.fields):
            raise ValueError("partial extraction from a failed tool")
        return self


class Conflict(_Contract):
    name: Text
    candidates: tuple[MetadataField, ...]
    reason: Text
    normalization: Literal["NONE"] = "NONE"
    resolution: Literal["UNRESOLVED"] = "UNRESOLVED"


def compare_claims(results: tuple[AdapterResult, ...]) -> tuple[Conflict, ...]:
    # One bounded group per canonical key, not a quadratic set of pairings.
    by_name: dict[str, list[MetadataField]] = {}
    for result in results:
        for field in result.fields:
            if field.claim_type is ClaimType.DECLARED:
                by_name.setdefault(field.name, []).append(field)
    return tuple(
        Conflict(
            name=name,
            candidates=tuple(items),
            reason=(
                "Timestamp strings differ; time zones, precision and event equivalence are unverified."
                if name in ("creation_time", "date_time_original", "modify_date")
                else "Declared values differ. Sources may be correlated or refer to different scopes."
            ),
        )
        for name, items in sorted(by_name.items())
        if len({item.raw_value for item in items}) > 1
    )


class ExtractionReport(_Contract):
    case_id: Text
    run_id: Text
    stage_id: Literal["metadata_snap"] = "metadata_snap"
    evidence_id: Text
    sha256: Digest
    sha3_512: Annotated[StrictStr, Field(pattern=r"^[0-9a-f]{128}$")]
    adapters: tuple[AdapterResult, ...]
    conflicts: tuple[Conflict, ...]

    @model_validator(mode="after")
    def _linked(self) -> Self:
        if tuple(a.tool for a in self.adapters) != tuple(Tool) or any(
            (a.evidence_id, a.input_sha256) != (self.evidence_id, self.sha256)
            for a in self.adapters
        ):
            raise ValueError("invalid evidence or extractor mapping")
        # Resolve the producer profiles lazily so contracts remain importable
        # while the adapter classes themselves are being defined.
        from .adapters import ADAPTERS, replay_fields

        for profile, adapter in zip(ADAPTERS, self.adapters, strict=True):
            try:
                if adapter.raw_json is not None:
                    expected = replay_fields(profile, adapter.raw_json)
                elif adapter.reason is not None:
                    expected = profile.unavailable(adapter.reason)
                else:
                    raise ValueError("missing metadata")
            except (ToolFailure, TypeError, RecursionError, OverflowError):
                raise ValueError("invalid metadata source") from None
            if expected != adapter.fields:
                raise ValueError("field projection differs from raw metadata")
        if self.conflicts != compare_claims(self.adapters):
            raise ValueError("inconsistent comparison")
        return self
