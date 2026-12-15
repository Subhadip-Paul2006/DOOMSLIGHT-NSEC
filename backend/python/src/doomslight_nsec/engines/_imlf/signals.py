"""A local high-pass measurement, not sensor attribution or a forgery verdict."""

from __future__ import annotations

import base64
import json
import math
import struct
from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

from ...forensic_contracts import (
    ClaimType,
    Digest,
    EvidenceDescriptor,
    ExecutionContext,
    Text,
)
from .geometry import MAX_PIXELS, Extent, Geometry
from .raster import Mode, Raster

_THRESHOLD = 0.625
_MIN_AREA = 4
_MAX_REGIONS = 64
Dtype = Literal["float32-le", "uint8-binary"]


class _Record(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        allow_inf_nan=False,
        validate_default=True,
        revalidate_instances="always",
    )


class Plane(_Record):
    """An H x W single-channel raster. SHA-256 covers the exact decoded wire bytes."""

    schema_version: Literal["aif.plane.v1"] = "aif.plane.v1"
    layout: Literal["row_major_single_channel"] = "row_major_single_channel"
    parent_sha256: Digest
    width: Extent
    height: Extent
    dtype: Dtype
    data_base64: Annotated[
        str, Field(strict=True, max_length=4 * ((4 * MAX_PIXELS + 2) // 3))
    ]
    sha256: Digest

    def raw(self) -> bytes:
        return base64.b64decode(self.data_base64, validate=True)

    @model_validator(mode="after")
    def check(self) -> Self:
        n = self.width * self.height
        size = n * (4 if self.dtype == "float32-le" else 1)
        if n > MAX_PIXELS or len(self.data_base64) != 4 * ((size + 2) // 3):
            raise ValueError("invalid plane size")
        data = self.raw()
        if (
            len(data) != size
            or base64.b64encode(data).decode("ascii") != self.data_base64
        ):
            raise ValueError("invalid plane encoding")
        if sha256(data).hexdigest() != self.sha256:
            raise ValueError("invalid plane digest")
        if self.dtype == "float32-le":
            if any(not 0 <= v <= 1 for (v,) in struct.iter_unpack("<f", data)):
                raise ValueError("invalid response")
        elif any(v > 1 for v in data):
            raise ValueError("not binary")
        return self


def plane(raw: bytes, dtype: Dtype, width: int, height: int, parent: str) -> Plane:
    return Plane(
        parent_sha256=parent,
        width=width,
        height=height,
        dtype=dtype,
        data_base64=base64.b64encode(raw).decode("ascii"),
        sha256=sha256(raw).hexdigest(),
    )


class WholeImageSummary(_Record):
    units: Literal["normalized_response_0_to_1"] = "normalized_response_0_to_1"
    mean: float | None
    peak: float | None
    above_threshold_px: StrictInt | None


class CandidateRegion(_Record):
    """Box polygon encloses the component; the mask, not that box, defines support."""

    claim_type: Literal[ClaimType.INFERRED] = ClaimType.INFERRED
    parent_sha256: Digest
    mask_sha256: Digest
    supporting_signal: Literal["local_residual"] = "local_residual"
    area_px: StrictInt
    bbox: tuple[StrictInt, StrictInt, StrictInt, StrictInt]
    bbox_polygon: tuple[tuple[StrictInt, StrictInt], ...]


def region_bytes(regions: tuple[CandidateRegion, ...]) -> bytes:
    """Exact UTF-8 bytes of a nonempty component manifest, in scan order."""
    return json.dumps(
        [r.model_dump(mode="json") for r in regions],
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()


class SpatialEvidence(_Record):
    status: Literal["INSUFFICIENT_EVIDENCE", "CANDIDATES"]
    reason: (
        Literal[
            "TOO_SMALL", "NO_SUPPORTED_COMPONENT", "PERVASIVE_RESPONSE", "REGION_LIMIT"
        ]
        | None
    )
    response: Plane | None
    mask: Plane | None = None
    regions: Annotated[tuple[CandidateRegion, ...], Field(max_length=_MAX_REGIONS)] = ()
    regions_sha256: Digest | None = None
    threshold_policy: Literal[
        "residual.v1: >=0.625; 4-connected; area>=4; reject >50% positive or >64 regions"
    ] = "residual.v1: >=0.625; 4-connected; area>=4; reject >50% positive or >64 regions"


class SignalBank(_Record):
    local_residual: Literal["AVAILABLE", "UNAVAILABLE_TOO_SMALL"]
    method: Literal["abs(4*C-N-S-E-W)/1020; replicated border"] = (
        "abs(4*C-N-S-E-W)/1020; replicated border"
    )
    adjpeg: Literal["UNAVAILABLE_NO_JPEG_PROFILE"] = "UNAVAILABLE_NO_JPEG_PROFILE"
    nadjpeg: Literal["UNAVAILABLE_NO_JPEG_PROFILE"] = "UNAVAILABLE_NO_JPEG_PROFILE"
    cfa: Literal["UNAVAILABLE_NO_VERIFIED_PATTERN"] = "UNAVAILABLE_NO_VERIFIED_PATTERN"
    prnu: Literal["UNAVAILABLE_NO_VERIFIED_ANCHOR"] = "UNAVAILABLE_NO_VERIFIED_ANCHOR"
    ms_ela: Literal["UNSUPPORTED_NON_JPEG"] = "UNSUPPORTED_NON_JPEG"


class ProviderAbstention(_Record):
    """No signed registry/adapter: never inspect caches or dispatch a provider."""

    status: Literal["UNAVAILABLE"] = "UNAVAILABLE"
    reason: Literal["NO_APPROVED_MASK_PROVIDER"] = "NO_APPROVED_MASK_PROVIDER"
    identity: None = None
    version: None = None
    model_digest: None = None
    device: None = None
    output: None = None


def residual(raster: Raster) -> bytes:
    w, h, p = raster.width, raster.height, raster.gray
    # Integer numerator in [0,1020]. Never stretch low-contrast or constant input.
    out = bytearray(4 * w * h)
    for i, value in enumerate(p):
        y, x = divmod(i, w)
        neighbors = (
            (p[i - 1] if x else value)
            + (p[i + 1] if x + 1 < w else value)
            + (p[i - w] if y else value)
            + (p[i + w] if y + 1 < h else value)
        )
        struct.pack_into("<f", out, 4 * i, abs(4 * value - neighbors) / 1020)
    return bytes(out)


def _regions(response: Plane, positives: bytearray) -> SpatialEvidence:
    """Flood fill actual support, never fill a bounding rectangle."""
    w, h = response.width, response.height
    accepted = bytearray(w * h)
    boxes: list[tuple[int, int, int, int, int]] = []
    for start in range(w * h):
        if not positives[start]:
            continue
        positives[start] = 0
        component = [start]
        y0, x0 = divmod(start, w)
        x1, y1 = x0, y0
        # Append to the work list as neighbors are discovered; each is queued once.
        for index in component:
            y, x = divmod(index, w)
            x0, y0, x1, y1 = min(x, x0), min(y, y0), max(x, x1), max(y, y1)
            for adj, inside in (
                (index - 1, x > 0),
                (index + 1, x + 1 < w),
                (index - w, y > 0),
                (index + w, y + 1 < h),
            ):
                if inside and positives[adj]:
                    positives[adj] = 0
                    component.append(adj)
        if len(component) < _MIN_AREA:
            continue
        if len(boxes) == _MAX_REGIONS:
            return SpatialEvidence(
                status="INSUFFICIENT_EVIDENCE", reason="REGION_LIMIT", response=response
            )
        for i in component:
            accepted[i] = 1
        boxes.append((x0, y0, x1 + 1, y1 + 1, len(component)))
    if not boxes:
        return SpatialEvidence(
            status="INSUFFICIENT_EVIDENCE",
            reason="NO_SUPPORTED_COMPONENT",
            response=response,
        )
    mask = plane(bytes(accepted), "uint8-binary", w, h, response.parent_sha256)
    regions = tuple(
        CandidateRegion(
            parent_sha256=response.parent_sha256,
            mask_sha256=mask.sha256,
            area_px=area,
            bbox=(a, b, c, d),
            bbox_polygon=((a, b), (c, b), (c, d), (a, d)),
        )
        for a, b, c, d, area in boxes
    )
    return SpatialEvidence(
        status="CANDIDATES",
        reason=None,
        response=response,
        mask=mask,
        regions=regions,
        regions_sha256=sha256(region_bytes(regions)).hexdigest(),
    )


def summarize(response: Plane | None) -> tuple[WholeImageSummary, SpatialEvidence]:
    if response is None:
        return WholeImageSummary(
            mean=None, peak=None, above_threshold_px=None
        ), SpatialEvidence(
            status="INSUFFICIENT_EVIDENCE", reason="TOO_SMALL", response=None
        )
    if response.dtype != "float32-le":
        raise ValueError("response must be float32")
    n = response.width * response.height
    samples = struct.unpack(f"<{n}f", response.raw())
    positives = bytearray(v >= _THRESHOLD for v in samples)
    count = sum(positives)
    summary = WholeImageSummary(
        mean=math.fsum(samples) / n, peak=max(samples), above_threshold_px=count
    )
    if count * 2 > n:
        return summary, SpatialEvidence(
            status="INSUFFICIENT_EVIDENCE",
            reason="PERVASIVE_RESPONSE",
            response=response,
        )
    return summary, _regions(response, positives)


class LocalizationProfile(_Record):
    schema_version: Literal["aif.synthetic.v1"] = "aif.synthetic.v1"
    case_id: Text
    evidence_id: Text
    analysis_run_id: Text
    parent_sha256: Digest
    parent_sha3_512: Annotated[str, Field(strict=True, pattern=r"^[0-9a-f]{128}$")]
    byte_integrity: Literal["VERIFIED"] = "VERIFIED"
    decoder: Literal["strict_pam_u8_v1"] = "strict_pam_u8_v1"
    input_mode: Mode
    conversion: Literal["gray identity; opaque RGB(A) (299R+587G+114B+500)//1000"] = (
        "gray identity; opaque RGB(A) (299R+587G+114B+500)//1000"
    )
    processing_device: Literal["cpu"] = "cpu"
    fallback_used: Literal[False] = False
    geometry: Geometry
    resize: Literal["identity; scale_x=scale_y=1; no interpolation"] = (
        "identity; scale_x=scale_y=1; no interpolation"
    )
    signals: SignalBank
    summary: WholeImageSummary
    spatial: SpatialEvidence
    provider: ProviderAbstention = ProviderAbstention()

    @model_validator(mode="after")
    def validate_derivation(self) -> Self:
        """Reject inconsistent serialized summaries, masks, regions, or parents."""
        g = self.geometry
        if g.scale != 1 or any((g.left, g.right, g.top, g.bottom)):
            raise ValueError("baseline never resizes")
        response = self.spatial.response
        small = min(g.width, g.height) < 3
        if small != (response is None) or small != (
            self.signals.local_residual == "UNAVAILABLE_TOO_SMALL"
        ):
            raise ValueError("invalid signal availability")
        if response and (response.width, response.height, response.parent_sha256) != (
            g.width,
            g.height,
            self.parent_sha256,
        ):
            raise ValueError("unbound response")
        if (self.summary, self.spatial) != summarize(response):
            raise ValueError("inconsistent spatial derivation")
        return self


def measure(
    raster: Raster, evidence: EvidenceDescriptor, ctx: ExecutionContext
) -> LocalizationProfile:
    w, h = raster.width, raster.height
    response = (
        None
        if min(w, h) < 3
        else plane(residual(raster), "float32-le", w, h, evidence.sha256)
    )
    summary, spatial = summarize(response)
    return LocalizationProfile(
        case_id=evidence.case_id,
        evidence_id=evidence.evidence_id,
        analysis_run_id=ctx.run_id,
        parent_sha256=evidence.sha256,
        parent_sha3_512=evidence.sha3_512,
        input_mode=raster.mode,
        geometry=Geometry(width=w, height=h, working_width=w, working_height=h),
        signals=SignalBank(
            local_residual="AVAILABLE" if response else "UNAVAILABLE_TOO_SMALL"
        ),
        summary=summary,
        spatial=spatial,
    )
