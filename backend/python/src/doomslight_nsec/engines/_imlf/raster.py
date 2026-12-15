"""Strict single-frame, uncompressed PAM subset for generated fixtures."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from .geometry import MAX_PIXELS, MAX_SIDE

Mode = Literal["GRAYSCALE", "RGB", "RGB_ALPHA"]
_HEADER = re.compile(
    rb"P7\nWIDTH ([1-9][0-9]{0,8})\nHEIGHT ([1-9][0-9]{0,8})\n"
    rb"DEPTH ([1-9][0-9]?)\nMAXVAL ([1-9][0-9]{0,4})\n"
    rb"TUPLTYPE ([A-Z_]{1,24})\nENDHDR\n"
)


class InvalidPam(ValueError):
    """Not a complete frame in our strict header grammar."""


class UnsupportedPam(ValueError):
    """Recognizable header but unsupported sample or channel layout."""


@dataclass(frozen=True)
class Raster:
    width: int
    height: int
    mode: Mode
    gray: bytes


def decode_pam(source: bytes) -> Raster:
    # Total length is bounded before calling. Inspect at most 128 header bytes.
    header = _HEADER.match(source, 0, 128)
    if header is None:
        raise InvalidPam
    w, h, depth, maximum = (int(header[i]) for i in range(1, 5))
    if w > MAX_SIDE or h > MAX_SIDE or w * h > MAX_PIXELS:
        raise OverflowError
    mode: Mode
    match (header[5], depth):
        case (b"GRAYSCALE", 1):
            mode = "GRAYSCALE"
        case (b"RGB", 3):
            mode = "RGB"
        case (b"RGB_ALPHA", 4):
            mode = "RGB_ALPHA"
        case _:
            raise UnsupportedPam
    if maximum != 255:
        raise UnsupportedPam
    if len(source) != header.end() + depth * w * h:
        raise InvalidPam
    pixels = source[header.end() :]
    if depth == 4 and any(a != 255 for a in pixels[3::4]):
        raise UnsupportedPam
    gray = pixels
    if depth != 1:
        # Code-space weighting, rounded half up, not linear luminance.
        gray = bytes(
            (299 * pixels[i] + 587 * pixels[i + 1] + 114 * pixels[i + 2] + 500) // 1000
            for i in range(0, len(pixels), depth)
        )
    return Raster(w, h, mode, gray)
