"""Binary wire invariants and adversarial consistency of synthetic results."""

from __future__ import annotations

import math
import struct
from hashlib import sha3_512, sha256

import pytest
from doomslight_nsec import EvidenceDescriptor, ExecutionContext, Settings
from doomslight_nsec.engines._imlf.raster import Raster, decode_pam
from doomslight_nsec.engines._imlf.signals import (
    LocalizationProfile,
    Plane,
    measure,
    plane,
    region_bytes,
    summarize,
)
from pydantic import ValidationError


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, -0.01, 1.01])
def test_reject_invalid_floats(value: float) -> None:
    with pytest.raises(ValidationError, match="invalid response"):
        plane(struct.pack("<f", value), "float32-le", 1, 1, "0" * 64)


@pytest.mark.parametrize("data", [b"", b"\x02", b"\xff", b"\x01\x00"])
def test_reject_invalid_mask(data: bytes) -> None:
    with pytest.raises(ValidationError):
        plane(data, "uint8-binary", 1, 1, "0" * 64)


def test_no_broadcast_or_parentless_derivatives() -> None:
    with pytest.raises(ValidationError):
        plane(struct.pack("<f", 0.8), "float32-le", 12, 9, "0" * 64)
    with pytest.raises(ValidationError):
        plane(b"\x01", "uint8-binary", 1, 1, "")
    control = plane(b"\x01", "uint8-binary", 1, 1, "0" * 64)
    for field, value in (
        ("data_base64", "AQ=A"),
        ("data_base64", "AR=="),
        ("sha256", "0" * 64),
        ("width", True),
    ):
        with pytest.raises(ValidationError):
            Plane.model_validate({**control.model_dump(), field: value})
    with pytest.raises(ValueError):
        summarize(control)


def test_non_rectangular_component_threshold_edge_and_no_row_wrap() -> None:
    # End of row 1 must not join the start of row 2. The L is not a filled box.
    support = {6, 7, 8, 13}
    data = [0.625 if i in support | {5, 11} else 0.624 for i in range(24)]
    summary, spatial = summarize(
        plane(struct.pack("<24f", *data), "float32-le", 6, 4, "0" * 64)
    )
    assert summary.above_threshold_px == 6 and spatial.mask
    assert spatial.mask.raw() == bytes(i in support for i in range(24))
    (region,) = spatial.regions
    assert region.bbox == (0, 1, 3, 3) and region.area_px == 4
    assert spatial.regions_sha256 == sha256(region_bytes(spatial.regions)).hexdigest()


def test_no_partial_region_list_on_overflow() -> None:
    # 65 separate 2x2 patterns, fewer than half the pixels positive.
    raw = b"".join(
        struct.pack("<f", float(x % 4 < 2 and y % 4 < 2))
        for y in range(20)
        for x in range(52)
    )
    summary, spatial = summarize(plane(raw, "float32-le", 52, 20, "0" * 64))
    assert summary.above_threshold_px == 260
    assert spatial.response and spatial.reason == "REGION_LIMIT"
    assert spatial.mask is None and not spatial.regions


def test_rgb_order() -> None:
    raw = b"P7\nWIDTH 3\nHEIGHT 1\nDEPTH 3\nMAXVAL 255\nTUPLTYPE RGB\nENDHDR\n"
    data = raw + bytes([255, 0, 0, 0, 255, 0, 0, 0, 255])
    assert decode_pam(data).gray == bytes([76, 150, 29])


def test_reject_inconsistent_serialized_profile(settings: Settings) -> None:
    # Test the wire boundary independently; no filesystem or custody calls here.
    data = bytes(
        (255 * ((x + y) % 2)) if 2 <= x < 5 and 1 <= y < 4 else 128
        for y in range(6)
        for x in range(8)
    )
    digest = sha256(data).hexdigest()
    descriptor = EvidenceDescriptor(
        evidence_id="synthetic",
        case_id="case",
        media_type="image/x-portable-arbitrarymap",
        byte_size=len(data),
        sha256=digest,
        sha3_512=sha3_512(data).hexdigest(),
        storage_uri="urn:sha256:" + digest,
    )
    ctx = ExecutionContext(
        run_id="test",
        case_id="case",
        device="cpu",
        seed=1,
        temp_dir=settings.worm_root_dir,
    )
    p = measure(Raster(8, 6, "GRAYSCALE", data), descriptor, ctx)
    assert LocalizationProfile.model_validate_json(p.model_dump_json()) == p
    assert p.spatial.mask and p.spatial.response
    for field, value in (
        ("summary", {"mean": 0.0, "peak": 0.0, "above_threshold_px": 0}),
        ("parent_sha256", "f" * 64),
        (
            "geometry",
            {"width": 6, "height": 8, "working_width": 6, "working_height": 8},
        ),
        ("provider", {"output": p.spatial.mask.model_dump()}),
    ):
        with pytest.raises(ValidationError):
            LocalizationProfile.model_validate({**p.model_dump(), field: value})
    for field, tampered in (
        ("response", 1.0),
        ("response", None),
        ("response", p.summary.model_dump()),
        ("regions", ()),
        ("regions_sha256", "f" * 64),
        ("mask", None),
        ("mask", plane(bytes(48), "uint8-binary", 8, 6, digest)),
        ("mask", plane(p.spatial.mask.raw(), "uint8-binary", 6, 8, digest)),
    ):
        with pytest.raises(ValidationError):
            LocalizationProfile.model_validate(
                {
                    **p.model_dump(),
                    "spatial": {**p.spatial.model_dump(), field: tampered},
                }
            )
