"""Original pixel boundaries and exact aspect-preserving binary-mask transport."""

from __future__ import annotations

from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

MAX_SIDE = 1024
MAX_PIXELS = 65_536
Extent = Annotated[StrictInt, Field(gt=0, le=MAX_SIDE)]
Pad = Annotated[StrictInt, Field(ge=0, le=MAX_SIDE)]
Point = tuple[int | Fraction, int | Fraction]
Box = tuple[int | Fraction, int | Fraction, int | Fraction, int | Fraction]


class Geometry(BaseModel):
    """Continuous (x,y) edges; pixel (i,j) has center (i+1/2,j+1/2)."""

    model_config = ConfigDict(
        frozen=True, extra="forbid", revalidate_instances="always"
    )
    origin: Literal["top_left_x_right_y_down_half_open"] = (
        "top_left_x_right_y_down_half_open"
    )
    width: Extent
    height: Extent
    working_width: Extent
    working_height: Extent
    left: Pad = 0
    top: Pad = 0
    right: Pad = 0
    bottom: Pad = 0

    @property
    def scale(self) -> Fraction:
        return Fraction(self.working_width - self.left - self.right, self.width)

    @model_validator(mode="after")
    def check(self) -> Self:
        if (
            max(self.width * self.height, self.working_width * self.working_height)
            > MAX_PIXELS
        ):
            raise ValueError("pixel limit")
        if (
            self.scale <= 0
            or self.scale * self.height != self.working_height - self.top - self.bottom
        ):
            raise ValueError("empty or distorted content")
        return self

    def point(self, p: Point, *, inverse: bool = False) -> Point:
        """Reject invalid or padded points, never crop or clamp silently."""
        if any(type(n) not in (int, Fraction) for n in p):
            raise ValueError("coordinates must be exact")
        x, y = p
        if inverse:
            x, y = (x - self.left) / self.scale, (y - self.top) / self.scale
        if not (0 <= x <= self.width and 0 <= y <= self.height):
            raise ValueError("point outside content")
        if inverse:
            return x, y
        return x * self.scale + self.left, y * self.scale + self.top

    def bbox(self, b: Box, *, inverse: bool = False) -> Box:
        x, y, r, s = b
        if x >= r or y >= s:
            raise ValueError("empty box")
        return (
            *self.point((x, y), inverse=inverse),
            *self.point((r, s), inverse=inverse),
        )

    def polygon(
        self, vertices: tuple[Point, ...], *, inverse: bool = False
    ) -> tuple[Point, ...]:
        if len(vertices) < 3:
            raise ValueError("not a polygon")
        return tuple(self.point(p, inverse=inverse) for p in vertices)

    def mask(self, data: bytes, *, inverse: bool = False) -> bytes:
        """Point-sample nearest centers; ties go right/down. Padding is zero."""
        w, h = self.width, self.height
        tw, th = self.working_width, self.working_height
        cw, ch = tw - self.left - self.right, th - self.top - self.bottom
        src, dst = (tw * th, w * h) if inverse else (w * h, tw * th)
        if type(data) is not bytes or len(data) != src or any(v > 1 for v in data):
            raise ValueError("invalid binary plane")
        out = bytearray(dst)
        if inverse:
            for i, value in enumerate(data):
                y, x = divmod(i, tw)
                if value and not (
                    self.left <= x < self.left + cw and self.top <= y < self.top + ch
                ):
                    raise ValueError("positive padding")
            for y in range(h):
                row = (self.top + (2 * y + 1) * ch // (2 * h)) * tw
                for x in range(w):
                    out[y * w + x] = data[row + self.left + (2 * x + 1) * cw // (2 * w)]
        else:
            for y in range(ch):
                row = (2 * y + 1) * h // (2 * ch) * w
                for x in range(cw):
                    out[(self.top + y) * tw + self.left + x] = data[
                        row + (2 * x + 1) * w // (2 * cw)
                    ]
        return bytes(out)
