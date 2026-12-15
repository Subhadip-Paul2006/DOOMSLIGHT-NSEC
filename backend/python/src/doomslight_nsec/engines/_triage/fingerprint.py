"""rank17_dct256_v1: defined here, not an external PDQ interoperability claim."""

from __future__ import annotations

from hashlib import sha256
from math import cos, isfinite, pi, sqrt
from statistics import median

from ...image_raster import PamRaster
from .contracts import Fingerprint, Image


# Exact area weights. A source pixel has length 128; each output pixel
# spans 2*side units. Odd padding splits into two half-pixel margins.
def _spans(length: int, side: int) -> list[list[tuple[int, int]]]:
    spans: list[list[tuple[int, int]]] = [[] for _ in range(64)]
    for i in range(length):
        start = (side - length) * 64 + 128 * i
        end = start + 128
        stride = 2 * side
        for j in range(start // stride, (end - 1) // stride + 1):
            spans[j].append((i, min(end, (j + 1) * stride) - max(start, j * stride)))
    return spans


def _working(image: PamRaster) -> bytes:
    w, h, gray = image.width, image.height, image.gray
    side = max(w, h)
    xs, ys = _spans(w, side), _spans(h, side)
    # Work about the exact global mean. Zero contribution outside
    # the image then means neutral padding, not a synthetic black edge.
    total, n = sum(gray), len(gray)
    centered = [v * n - total for v in gray]
    rows = [
        [sum(centered[offset + x] * weight for x, weight in span) for span in xs]
        for offset in range(0, n, w)
    ]
    area = (2 * side) ** 2
    return bytes(
        (sum(rows[y][x] * weight for y, weight in span) + total * area + n * area // 2)
        // (n * area)
        for span in ys
        for x in range(64)
    )


_SCALE = 1 << 40


def _basis(k: int) -> tuple[int, ...]:
    factor = sqrt((2 if k else 1) / 64)
    half = [round(_SCALE * factor * cos((2 * x + 1) * k * pi / 128)) for x in range(32)]
    return (*half, *(v if k % 2 == 0 else -v for v in reversed(half)))


_BASIS = tuple(_basis(k) for k in range(64))
Matrix = tuple[tuple[int, ...], ...]


def _dct(samples: bytes) -> Matrix:
    """Separable orthonormal DCT-II, fixed-point basis, 1e-8 coefficient units."""
    if type(samples) is not bytes or len(samples) != 4096:
        raise ValueError("expected a 64x64 uint8 plane")
    rows = tuple(
        tuple(sum(a * b for a, b in zip(row, basis, strict=True)) for basis in _BASIS)
        for row in (samples[i : i + 64] for i in range(0, 4096, 64))
    )
    columns = tuple(zip(*rows, strict=True))
    return tuple(
        tuple(
            round(
                sum(a * b for a, b in zip(col, basis, strict=True))
                * 100_000_000
                / (_SCALE**2)
            )
            for col in columns
        )
        for basis in _BASIS
    )


def _quality(retained: int, full: int, samples: bytes) -> float:
    if type(samples) is not bytes or len(samples) != 4096 or not 0 <= retained <= full:
        raise ValueError("invalid quality inputs")
    total = sum(samples)
    if not full or not total:
        return 0.0
    # Population standard deviation / mean; variance numerator is exact.
    contrast = sqrt(len(samples) * sum(v * v for v in samples) - total**2) / total
    score = 100 * (retained / full) * contrast
    if not isfinite(score):
        raise ValueError("non-finite quality")
    return min(100.0, score)


def _pack(coefficients: tuple[int, ...]) -> str:
    if len(coefficients) != 256 or any(type(x) is not int for x in coefficients):
        raise ValueError("expected 256 quantized coefficients")
    cutoff = median(coefficients)
    bits = 0
    for value in coefficients:
        bits = (bits << 1) | int(value >= cutoff)
    return bits.to_bytes(32, "big").hex()


def _variants(block: Matrix) -> tuple[str, ...]:
    """DCT reversal negates odd frequencies. Clockwise = transpose then hflip."""
    if len(block) != 16 or any(len(row) != 16 for row in block):
        raise ValueError("expected the 16x16 AC block")
    # transpose, negate odd rows, negate odd columns (frequency indices start at 1)
    operations = (
        (False, False, False),
        (True, False, True),
        (False, True, True),
        (True, True, False),
        (False, False, True),
        (False, True, False),
        (True, True, True),
        (True, False, False),
    )
    return tuple(
        _pack(
            tuple(
                (block[c][r] if transpose else block[r][c])
                * (-1 if (vertical and r % 2 == 0) ^ (horizontal and c % 2 == 0) else 1)
                for r in range(16)
                for c in range(16)
            )
        )
        for transpose, vertical, horizontal in operations
    )


def fingerprint(image: PamRaster) -> Image:
    if type(image) is not PamRaster:
        raise ValueError("expected the shared raster")
    parent = sha256(image.gray).hexdigest()
    if min(image.width, image.height) < 64:
        return Image(
            status="INSUFFICIENT_FINGERPRINT_QUALITY",
            reason="TOO_SMALL",
            width=image.width,
            height=image.height,
            mode=image.mode,
            gray_sha256=parent,
        )
    samples = _working(image)
    coeffs = _dct(samples)
    block = tuple(row[1:17] for row in coeffs[1:17])
    retained = sum(abs(v) for row in block for v in row)
    quality = _quality(retained, sum(abs(v) for row in coeffs for v in row), samples)
    if quality < 15:
        return Image(
            status="INSUFFICIENT_FINGERPRINT_QUALITY",
            reason="LOW_DETAIL",
            width=image.width,
            height=image.height,
            mode=image.mode,
            gray_sha256=parent,
            quality=quality,
        )
    views = _variants(block)
    hashes = Fingerprint(
        variants=views, packed_sha256=sha256(bytes.fromhex("".join(views))).hexdigest()
    )
    return Image(
        status="NO_CANDIDATE_WITHIN_THRESHOLD",
        width=image.width,
        height=image.height,
        mode=image.mode,
        gray_sha256=parent,
        quality=quality,
        fingerprint=hashes,
    )
