"""Immutable candidate-only records. No verdict, parent election or inheritance."""

from __future__ import annotations

from hashlib import sha256
from typing import Annotated, Final, Literal, Self

from pydantic import Field, StrictInt, model_validator

from ...forensic_contracts import Digest, EvidenceDescriptor, Text, _Contract
from ...image_raster import PamMode

MAX_EXHIBITS: Final = 16
MAX_EDGES: Final = MAX_EXHIBITS * (MAX_EXHIBITS - 1) // 2
PAM: Final = "image/x-portable-arbitrarymap"
RADIUS: Final = 31
Symmetry = Literal[
    "id", "rot90", "rot180", "rot270", "hflip", "vflip", "hflip_rot90", "vflip_rot90"
]
ORDER: Final[tuple[Symmetry, ...]] = (
    "id",
    "rot90",
    "rot180",
    "rot270",
    "hflip",
    "vflip",
    "hflip_rot90",
    "vflip_rot90",
)
Quality = Annotated[float, Field(strict=True, ge=0, le=100)]
Identity = tuple[
    Digest,
    Annotated[str, Field(strict=True, pattern=r"^[0-9a-f]{128}$")],
    Annotated[StrictInt, Field(ge=0)],
]
Dimensions = Annotated[StrictInt, Field(ge=1, le=1024)]
Variants = Annotated[tuple[Digest, ...], Field(min_length=8, max_length=8)]


class Fingerprint(_Contract):
    variants: Variants
    packed_sha256: Digest

    @model_validator(mode="after")
    def _bound(self) -> Self:
        if (
            sha256(bytes.fromhex("".join(self.variants))).hexdigest()
            != self.packed_sha256
        ):
            raise ValueError("fingerprint payload mismatch")
        return self


class Image(_Contract):
    status: Literal[
        "UNSUPPORTED_IMAGE",
        "INSUFFICIENT_FINGERPRINT_QUALITY",
        "NO_CANDIDATE_WITHIN_THRESHOLD",
        "NEAR_DUPLICATE_CANDIDATE",
    ]
    reason: (
        Literal[
            "UNSUPPORTED_MEDIA_TYPE",
            "INVALID_PAM",
            "UNSUPPORTED_PAM",
            "PIXEL_LIMIT",
            "TOO_SMALL",
            "LOW_DETAIL",
        ]
        | None
    ) = None
    width: Dimensions | None = None
    height: Dimensions | None = None
    mode: PamMode | None = None
    gray_sha256: Digest | None = None
    quality: Quality | None = None
    fingerprint: Fingerprint | None = None

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.status == "UNSUPPORTED_IMAGE":
            if self.reason not in (
                "UNSUPPORTED_MEDIA_TYPE",
                "INVALID_PAM",
                "UNSUPPORTED_PAM",
                "PIXEL_LIMIT",
            ) or any(
                x is not None
                for x in (
                    self.width,
                    self.height,
                    self.mode,
                    self.gray_sha256,
                    self.quality,
                    self.fingerprint,
                )
            ):
                raise ValueError("unsupported raster has no observations")
            return self
        if (
            not self.width
            or not self.height
            or self.width * self.height > 65536
            or not self.mode
            or not self.gray_sha256
        ):
            raise ValueError("missing bounded raster")
        if self.status == "INSUFFICIENT_FINGERPRINT_QUALITY":
            small = min(self.width, self.height) < 64
            if self.fingerprint or not (
                (small and self.reason == "TOO_SMALL" and self.quality is None)
                or (
                    not small
                    and self.reason == "LOW_DETAIL"
                    and self.quality is not None
                    and self.quality < 15
                )
            ):
                raise ValueError("invalid abstention")
        elif (
            self.reason
            or not self.fingerprint
            or min(self.width, self.height) < 64
            or self.quality is None
            or self.quality < 15
        ):
            raise ValueError("ineligible fingerprint")
        return self


class Member(_Contract):
    evidence: EvidenceDescriptor
    event_id: Digest
    media_status: Literal["PAM_DECLARED", "UNSUPPORTED_IMAGE"]

    @model_validator(mode="after")
    def _link(self) -> Self:
        if self.evidence.storage_uri != "urn:sha256:" + self.evidence.sha256 or (
            self.media_status == "PAM_DECLARED"
        ) != (self.evidence.media_type == PAM):
            raise ValueError("unbound member")
        return self


class Group(_Contract):
    kind: Literal["EXACT_CONTENT_DUPLICATE", "SINGLETON"]
    identity: Identity
    members: Annotated[tuple[Member, ...], Field(min_length=1, max_length=MAX_EXHIBITS)]
    image: Image

    @model_validator(mode="after")
    def _identity(self) -> Self:
        if (len(self.members) > 1) != (self.kind == "EXACT_CONTENT_DUPLICATE"):
            raise ValueError("inconsistent group size")
        ids = []
        for member in self.members:
            ev = member.evidence
            ids.append(ev.evidence_id)
            if (ev.sha256, ev.sha3_512, ev.byte_size) != self.identity:
                raise ValueError("incorrect exact group")
        if ids != sorted(set(ids)) or (
            self.image.reason == "UNSUPPORTED_MEDIA_TYPE"
        ) == any(m.media_status == "PAM_DECLARED" for m in self.members):
            raise ValueError("invalid membership")
        return self


def best_pair(
    left: tuple[bytes, ...], right: tuple[bytes, ...]
) -> tuple[int, int, int]:
    a = tuple(int.from_bytes(h, "big") for h in left)
    b = tuple(int.from_bytes(h, "big") for h in right)
    return min(
        ((x ^ y).bit_count(), i, j) for i, x in enumerate(a) for j, y in enumerate(b)
    )


class Edge(_Contract):
    kind: Literal["NEAR_DUPLICATE_CANDIDATE"] = "NEAR_DUPLICATE_CANDIDATE"
    left: Text
    right: Text
    distance: Annotated[StrictInt, Field(ge=0, le=RADIUS)]
    normalized: Annotated[float, Field(strict=True, ge=0, le=1)]
    left_view: Symmetry
    right_view: Symmetry

    @model_validator(mode="after")
    def _pair(self) -> Self:
        if not self.left < self.right or self.normalized != self.distance / 256:
            raise ValueError("invalid oriented pair")
        return self

    def sort_key(self) -> tuple[int, str, str, int, int]:
        return (
            self.distance,
            self.left,
            self.right,
            ORDER.index(self.left_view),
            ORDER.index(self.right_view),
        )


def connected(edges: tuple[Edge, ...]) -> tuple[tuple[str, ...], ...]:
    """Only endpoints of actual candidate edges; never complete the graph."""
    links: dict[str, set[str]] = {}
    for edge in edges:
        links.setdefault(edge.left, set()).add(edge.right)
        links.setdefault(edge.right, set()).add(edge.left)
    components = []
    while links:
        todo = [min(links)]
        visited = set()
        while todo:
            vertex = todo.pop()
            if vertex in links:
                visited.add(vertex)
                todo.extend(links.pop(vertex))
        components.append(tuple(sorted(visited)))
    return tuple(components)


class TriageReport(_Contract):
    algorithm: Literal["rank17_dct256_v1"] = "rank17_dct256_v1"
    views: tuple[Symmetry, ...] = ORDER
    radius: Literal[31] = 31
    groups: Annotated[tuple[Group, ...], Field(min_length=1, max_length=MAX_EXHIBITS)]
    edges: Annotated[tuple[Edge, ...], Field(max_length=MAX_EDGES)]
    components: tuple[tuple[Text, ...], ...]

    @model_validator(mode="after")
    def _validate_graph(self) -> Self:
        keys = [g.identity for g in self.groups]
        members = [m for g in self.groups for m in g.members]
        eligible = {
            m.evidence.evidence_id: g
            for g in self.groups
            if g.image.fingerprint
            for m in g.members
            if m.media_status == "PAM_DECLARED"
        }
        if (
            self.views != ORDER
            or keys != sorted(set(keys))
            or len(members) > MAX_EXHIBITS
            or len({m.evidence.case_id for m in members}) != 1
            or len({m.evidence.evidence_id for m in members}) != len(members)
        ):
            raise ValueError("invalid batch identity")
        if (
            tuple(sorted(self.edges, key=Edge.sort_key)) != self.edges
            or len({(e.left, e.right) for e in self.edges}) != len(self.edges)
            or self.components != connected(self.edges)
        ):
            raise ValueError("inconsistent candidate graph")
        matched: set[str] = set()
        for e in self.edges:
            if (
                e.left not in eligible
                or e.right not in eligible
                or eligible[e.left].identity == eligible[e.right].identity
            ):
                raise ValueError("non-candidate edge")
            a, b = (
                eligible[e.left].image.fingerprint,
                eligible[e.right].image.fingerprint,
            )
            assert a and b
            if best_pair(
                tuple(map(bytes.fromhex, a.variants)),
                tuple(map(bytes.fromhex, b.variants)),
            ) != (e.distance, ORDER.index(e.left_view), ORDER.index(e.right_view)):
                raise ValueError("incorrect candidate distance")
            matched.update((e.left, e.right))
        if any(
            (g.image.status == "NEAR_DUPLICATE_CANDIDATE") != (eid in matched)
            for eid, g in eligible.items()
        ):
            raise ValueError("inconsistent candidate status")
        return self
