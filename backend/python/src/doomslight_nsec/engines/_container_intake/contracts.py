"""Bounded, frozen Rank 12 output. Only staging bytes establish child observations."""

from __future__ import annotations

from typing import Annotated, Final, Literal, NamedTuple, Self

from pydantic import Field, StrictInt, model_validator

from ...forensic_contracts import Digest, Text, _Contract

PROFILE: Final = "doomslight_synthetic_zip_text_v1"
POLICY: Final = "rank12_synthetic_policy_v1"
EXTRACTOR: Final = "forensic_container_ingestion"
VERSION: Final = "0.1.0"

State = Literal[
    "EXTRACTED",
    "UNSUPPORTED_FORMAT",
    "PARSER_UNAVAILABLE",
    "MALFORMED_CONTAINER",
    "MALFORMED_RECORD",
    "LIMIT_EXCEEDED",
    "INTEGRITY_FAILURE",
    "UNSUPPORTED_MEMBER",
    "NO_SUPPORTED_MEMBERS",
    "STAGING_FAILURE",
]
Format = Literal["ZIP", "EWF", "UNKNOWN"]
Sha3 = Annotated[str, Field(strict=True, pattern=r"^[0-9a-f]{128}$")]
Count = Annotated[StrictInt, Field(ge=0)]


class Pair(NamedTuple):
    size: int
    sha256: str
    sha3_512: str


class Rejected(Exception):
    def __init__(self, state: State, code: str, record: int | None = None) -> None:
        super().__init__(code)
        self.state, self.code, self.record = state, code, record


class Diagnostic(_Contract):
    code: Text
    record: Annotated[StrictInt, Field(ge=1, le=33)] | None = None


class ChildContext(_Contract):
    exhibit_id: Digest
    artifact_name: Annotated[str, Field(pattern=r"^[0-9a-f]{64}\.txt$")]
    path: Annotated[Text, Field(max_length=160)]
    record_id: Annotated[Text, Field(max_length=48)]
    record_id_source: Literal["REPORT_DECLARATION"] = "REPORT_DECLARATION"
    parent_evidence_id: Text
    parent_sha256: Digest
    parent_sha3_512: Sha3
    declared_size: Count
    actual_size: Count
    sha256: Digest
    sha3_512: Sha3
    category: Literal["text/plain"] = "text/plain"
    category_source: Literal["EXTENSION_HINT"] = "EXTENSION_HINT"
    label: Annotated[str, Field(max_length=80)] | None = None
    label_source: Literal["REPORT_DECLARATION"] | None = None
    profile: Literal["doomslight_synthetic_zip_text_v1"] = PROFILE
    extractor_version: Literal["0.1.0"] = VERSION
    state: Literal["EXTRACTED"] = "EXTRACTED"

    @model_validator(mode="after")
    def _linked(self) -> Self:
        if (
            self.declared_size != self.actual_size
            or self.artifact_name != self.exhibit_id + ".txt"
            or (self.label is None) != (self.label_source is None)
        ):
            raise ValueError("invalid child linkage")
        return self


class ContainerContext(_Contract):
    state: State
    container_id: Digest
    case_id: Text
    evidence_id: Text
    run_id: Text
    parent_sha256: Digest
    parent_sha3_512: Sha3
    parent_byte_size: Count
    observed_format: Format
    profile: Literal["doomslight_synthetic_zip_text_v1"] | None = None
    supported: bool
    extractor: Literal["forensic_container_ingestion"] = EXTRACTOR
    extractor_version: Literal["0.1.0"] = VERSION
    policy: Literal["rank12_synthetic_policy_v1"] = POLICY
    member_count: Count
    extracted_count: Count
    skipped_count: Count
    rejected_count: Count
    diagnostics: tuple[Diagnostic, ...] = ()
    children: tuple[ChildContext, ...] = ()
    original_refixity_verified: Literal[True] = True
    limitations: tuple[str, ...] = (
        "Synthetic offline profile only. No vendor compatibility.",
        "No identity, origin, messaging history or authenticity finding.",
        "Verified staging copies only. Not a WORM or custody registration.",
    )

    @model_validator(mode="after")
    def _linked(self) -> Self:
        paths = tuple(child.path for child in self.children)
        if (
            self.extracted_count != len(paths)
            or self.extracted_count + self.skipped_count + self.rejected_count
            != self.member_count
            or self.supported != (self.profile is not None)
            or (self.state == "EXTRACTED") != bool(paths)
            or (self.state != "EXTRACTED") != bool(self.diagnostics)
            or paths != tuple(sorted(set(paths)))
            or any(
                (child.parent_evidence_id, child.parent_sha256, child.parent_sha3_512)
                != (self.evidence_id, self.parent_sha256, self.parent_sha3_512)
                for child in self.children
            )
            or (bool(paths) and not self.supported)
        ):
            raise ValueError("invalid container lineage or count")
        return self
