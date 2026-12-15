"""Public read-only projection of the existing synthetic PAM intake."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

PamMode = Literal["GRAYSCALE", "RGB", "RGB_ALPHA"]


class PamRejection(ValueError):
    """A known input refusal, not an unexpected decoder failure."""

    def __init__(
        self, reason: Literal["INVALID_PAM", "UNSUPPORTED_PAM", "PIXEL_LIMIT"]
    ) -> None:
        self.reason = reason
        super().__init__(reason)


@dataclass(frozen=True, slots=True)
class PamRaster:
    """Top-left origin; exactly one uint8 code-space luma byte per source pixel."""

    width: int
    height: int
    mode: PamMode
    gray: bytes

    def __post_init__(self) -> None:
        if (
            type(self.width) is not int
            or type(self.height) is not int
            or not 1 <= self.width <= 1024
            or not 1 <= self.height <= 1024
            or self.width * self.height > 65_536
            or type(self.mode) is not str
            or self.mode not in ("GRAYSCALE", "RGB", "RGB_ALPHA")
            or type(self.gray) is not bytes
            or len(self.gray) != self.width * self.height
        ):
            raise ValueError("invalid bounded uint8 raster")


PamDecoder = Callable[[bytes], PamRaster]
