"""Pixel oracles do not use the engine's coefficient-transform shortcuts."""

from __future__ import annotations

from hashlib import sha256
from math import cos, pi, sqrt

import pytest
from doomslight_nsec.engines import image_tamper_localization as aif
from doomslight_nsec.engines._triage import fingerprint as fp
from doomslight_nsec.engines._triage.contracts import ORDER, Image
from doomslight_nsec.image_raster import PamRaster
from pydantic import ValidationError


def sample(w: int = 129, h: int = 104) -> PamRaster:
    return PamRaster(
        w,
        h,
        "GRAYSCALE",
        bytes(
            255 * int((x // 12 + y // 13) % 2 == 0 and x > 9 and y > 8)
            for y in range(h)
            for x in range(w)
        ),
    )


def test_frozen_v1_vector() -> None:
    raw = sample(128, 104)
    img = fp.fingerprint(raw)
    assert img.fingerprint and img.quality == pytest.approx(27.45450407815)
    assert len(img.fingerprint.variants) == 8
    assert (
        img.fingerprint.packed_sha256
        == "b72fa32dce81baa7981e3333f210e3c1b03e6d7d78be1ea5f83201b6be9c290b"
    )
    assert (
        img.fingerprint.variants[0]
        == "ffc0ffbc5fc0ffe001c2ffc0003f05c2e83d01c215c2003d5fc0e83dfe3da83d"
    )
    assert img.gray_sha256 == sha256(raw.gray).hexdigest()
    for variant in img.fingerprint.variants:
        assert len(variant) == 64 and bytes.fromhex(variant).hex() == variant
    assert img == fp.fingerprint(raw)
    assert Image.model_validate_json(img.model_dump_json()) == img


def test_luma_and_opaque_channel() -> None:
    for mode, depth in (("RGB", 3), ("RGB_ALPHA", 4)):
        header = f"P7\nWIDTH 3\nHEIGHT 1\nDEPTH {depth}\nMAXVAL 255\nTUPLTYPE {mode}\nENDHDR\n".encode()
        pixels = b"".join(
            bytes((r, g, b, 255)[:depth])
            for r, g, b in ((255, 0, 0), (0, 255, 0), (0, 0, 255))
        )
        assert aif.decode_pam_snapshot(header + pixels).gray == bytes([76, 150, 29])


def test_area_and_border_oracle() -> None:
    data = bytes(i % 2 * 255 for i in range(128 * 80))
    raw = PamRaster(128, 80, "GRAYSCALE", data)
    # Exact box means and the two neutral 12-row margins are 127.5, rounded up.
    assert fp._working(raw) == bytes([128]) * 4096
    assert fp._working(sample(64, 64)) == sample(64, 64).gray


def test_dct_and_packing_against_explicit_cosine_sum() -> None:
    pixels = fp._working(sample())
    coeffs = fp._dct(pixels)
    for r, c in ((0, 0), (1, 0), (1, 1), (16, 16), (16, 17), (37, 24), (63, 63)):
        expected = (
            sqrt((1 if r == 0 else 2) * (1 if c == 0 else 2))
            / 64
            * sum(
                value
                * cos((2 * (n // 64) + 1) * r * pi / 128)
                * cos((2 * (n % 64) + 1) * c * pi / 128)
                for n, value in enumerate(pixels)
            )
        )
        assert coeffs[r][c] / 1e8 == pytest.approx(expected, abs=1e-7)
    block = tuple(coeffs[r][c] for r in range(1, 17) for c in range(1, 17))
    assert len(block) == 256
    assert fp._pack(tuple(range(256))) == "00" * 16 + "ff" * 16
    assert fp._pack((1,) * 256) == "ff" * 32
    with pytest.raises(ValueError):
        fp._pack(block[:-1])
    assert fp._pack(block) == fp._variants(tuple(row[1:17] for row in coeffs[1:17]))[0]


@pytest.mark.parametrize("view", range(8))
def test_pixels_match_exact_named_variant(view: int) -> None:
    raw = sample()
    rows = [raw.gray[i : i + raw.width] for i in range(0, len(raw.gray), raw.width)]
    assert ORDER == (
        "id",
        "rot90",
        "rot180",
        "rot270",
        "hflip",
        "vflip",
        "hflip_rot90",
        "vflip_rot90",
    )
    if view in (4, 6):
        rows = [row[::-1] for row in rows]
    if view in (5, 7):
        rows.reverse()
    for _ in range((0, 1, 2, 3, 0, 0, 1, 1)[view]):
        rows = [bytes(column) for column in zip(*reversed(rows), strict=True)]
    transformed = PamRaster(len(rows[0]), len(rows), "GRAYSCALE", b"".join(rows))
    if view in (1, 3, 6, 7):
        assert (transformed.width, transformed.height) == (raw.height, raw.width)
    identity = fp.fingerprint(raw)
    actual = fp.fingerprint(transformed)
    assert (
        identity.fingerprint
        and actual.fingerprint
        and identity.quality == actual.quality
    )
    assert identity.fingerprint.variants[view] == actual.fingerprint.variants[0]


@pytest.mark.parametrize("kind", ["black", "white", "horizontal", "vertical", "low"])
def test_no_artificial_signal(kind: str) -> None:
    data = bytes(
        {
            "black": 0,
            "white": 255,
            "horizontal": 255 * (y % 2),
            "vertical": 255 * (x % 2),
            "low": 127 + (x * y) % 2,
        }[kind]
        for y in range(64)
        for x in range(64)
    )
    image = fp.fingerprint(PamRaster(64, 64, "GRAYSCALE", data))
    assert image.reason == "LOW_DETAIL" and image.fingerprint is None
    assert image.quality is not None and 0 <= image.quality < 15
    if kind != "low":
        assert image.quality == 0


@pytest.mark.parametrize(
    "bad", [float("nan"), float("inf"), -1, 256, b"", [999], bytearray([1])]
)
def test_invalid_sample_storage(bad: object) -> None:
    with pytest.raises(ValueError):
        PamRaster(1, 1, "GRAYSCALE", bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -1, 100.01])
def test_finite_quality_only(bad: float) -> None:
    image = fp.fingerprint(sample())
    with pytest.raises(ValidationError):
        Image.model_validate({**image.model_dump(), "quality": bad})


def test_quality_clips_only_at_bound() -> None:
    assert fp._quality(1, 1, bytes(4095) + b"\xff") == 100
    assert fp._quality(0, 0, bytes(4096)) == 0
    with pytest.raises(ValueError):
        fp._quality(2, 1, bytes(4096))
