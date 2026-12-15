"""Producer-owned projections for the temporal pass, not authenticated clock claims."""

from __future__ import annotations

from typing import Annotated, Literal, Protocol, Self

from pydantic import (
    AwareDatetime,
    Field,
    StrictBool,
    StrictInt,
    StrictStr,
    model_validator,
)

from .forensic_contracts import ClaimType, Digest, EvidenceDescriptor, Text, _Contract


class IngestionClock(_Contract):
    case_id: Text
    evidence_id: Text
    sha256: Digest
    event_id: Digest
    occurred_at: AwareDatetime
    clock_basis: Literal["LOCAL_UNATTESTED"] = "LOCAL_UNATTESTED"
    trusted_time: Literal[False] = False


class TemporalEvidenceReader(Protocol):
    """Both products must be verified together in one read-only transaction."""

    def read_with_ingestion(
        self, evidence: EvidenceDescriptor
    ) -> tuple[bytes, IngestionClock]: ...


class TemporalField(_Contract):
    tool: Literal["exiftool", "ffprobe"]
    tool_version: Text | None
    raw_sha256: Digest | None
    name: Literal[
        "date_time_original", "creation_time", "modify_date", "duration", "time_base"
    ]
    source: Literal[
        "EXIF",
        "XMP",
        "QUICKTIME",
        "FORMAT",
        "STREAM",
        "FORMAT_TAG",
        "STREAM_TAG",
        "UNKNOWN",
    ]
    source_key: Annotated[Text, Field(max_length=256)]
    stream_index: Annotated[StrictInt, Field(ge=0, lt=2**31)] | None
    raw_value: Annotated[StrictStr, Field(max_length=4096)] | None
    available: StrictBool
    reason: Text | None
    conflicting: StrictBool
    claim_type: ClaimType
    trust: Literal["UNKNOWN", "DECLARED_ONLY", "TOOL_REPORTED"]

    @model_validator(mode="after")
    def _semantics(self) -> Self:
        technical = self.source in ("FORMAT", "STREAM")
        if (self.raw_value is not None) != self.available or (
            self.reason is None
        ) != self.available:
            raise ValueError("inconsistent temporal availability")
        if not self.available:
            if (
                self.claim_type is not ClaimType.UNKNOWN
                or self.trust != "UNKNOWN"
                or self.conflicting
            ):
                raise ValueError("unavailable field cannot support a claim")
            return self
        if not self.raw_sha256 or not self.tool_version or self.source == "UNKNOWN":
            raise ValueError("missing timestamp provenance")
        if (self.tool == "exiftool") != (self.source in ("EXIF", "XMP", "QUICKTIME")):
            raise ValueError("mismatched temporal extractor")
        if (self.stream_index is not None) != (self.source in ("STREAM", "STREAM_TAG")):
            raise ValueError("mismatched stream")
        if technical != (self.name in ("duration", "time_base")):
            raise ValueError("invalid temporal domain")
        if technical:
            if (
                self.claim_type is not ClaimType.OBSERVED
                or self.trust != "TOOL_REPORTED"
                or self.conflicting
            ):
                raise ValueError("technical values are only tool reports")
        elif self.claim_type is not ClaimType.DECLARED or self.trust != "DECLARED_ONLY":
            raise ValueError("timestamp claims are declarations")
        return self


class ExtractedContainerTimestamps(_Contract):
    """Projection of the validated CMMS report, not a new rank implementation."""

    case_id: Text
    evidence_id: Text
    sha256: Digest
    sha3_512: Annotated[StrictStr, Field(pattern=r"^[0-9a-f]{128}$")]
    run_id: Text
    config_digest: Digest
    envelope_sha256: Digest
    fields: Annotated[tuple[TemporalField, ...], Field(min_length=1, max_length=300)]

    @model_validator(mode="after")
    def _linked(self) -> Self:
        claims: dict[str, set[str | None]] = {}
        seen = set()
        for field in self.fields:
            key = (field.tool, field.source, field.source_key, field.stream_index)
            if key in seen:
                raise ValueError("duplicate temporal identity")
            seen.add(key)
            if field.claim_type is ClaimType.DECLARED:
                claims.setdefault(field.name, set()).add(field.raw_value)
        for field in self.fields:
            if field.conflicting != (
                field.available and len(claims.get(field.name, ())) > 1
            ):
                raise ValueError("incorrect conflict flag")
        return self
