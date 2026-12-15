"""Exact pixel-boundary coordinates and nearest-center mask sampling."""

from fractions import Fraction

import pytest
from doomslight_nsec.engines._imlf.geometry import Geometry


def test_letterbox_odd_non_square() -> None:
    g = Geometry(
        width=5,
        height=3,
        working_width=14,
        working_height=9,
        left=1,
        right=3,
        top=2,
        bottom=1,
    )
    assert g.scale == 2
    assert g.point((0, 0)) == (1, 2)
    assert g.point((5, 3)) == (11, 8)
    assert g.point((Fraction(1, 2), Fraction(1, 2))) == (2, 3)
    assert g.point((2, 3), inverse=True) == (Fraction(1, 2), Fraction(1, 2))
    assert g.bbox((1, 0, 5, 2)) == (3, 2, 11, 6)
    assert g.bbox((3, 2, 11, 6), inverse=True) == (1, 0, 5, 2)
    vertices = ((0, 0), (2, 1), (1, 3))
    expected = ((1, 2), (5, 4), (3, 8))
    assert g.polygon(vertices) == expected
    assert g.polygon(expected, inverse=True) == vertices
    source = bytes([0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 1])
    scaled = g.mask(source)
    active = {(x, y) for y in range(9) for x in range(14) if scaled[14 * y + x]}
    assert active == (
        {(x, y) for x in (3, 4) for y in (2, 3)}
        | {(x, y) for x in range(5, 9) for y in (4, 5)}
        | {(x, y) for x in (1, 2, 3, 4, 9, 10) for y in (6, 7)}
    )
    assert g.mask(scaled, inverse=True) == source
    with pytest.raises(ValueError, match="padding"):
        g.mask(b"\x01" + scaled[1:], inverse=True)
    with pytest.raises(ValueError, match="outside"):
        g.point((0, 1), inverse=True)


def test_fractional_scale_and_lossy_downsample() -> None:
    g = Geometry(width=6, height=4, working_width=9, working_height=6)
    assert g.scale == Fraction(3, 2)
    assert g.point((5, 1)) == (Fraction(15, 2), Fraction(3, 2))
    assert g.point((Fraction(15, 2), Fraction(3, 2)), inverse=True) == (5, 1)
    mask = bytes([1, 0, 0, 0, 0, 1] * 4)
    assert g.mask(mask) == bytes([1, 0, 0, 0, 0, 0, 0, 1, 1] * 6)
    assert g.mask(g.mask(mask), inverse=True) == mask
    smaller = Geometry(width=6, height=4, working_width=3, working_height=2)
    assert smaller.scale == Fraction(1, 2)
    assert smaller.mask(mask) == bytes([0, 0, 1] * 2)
    assert smaller.mask(smaller.mask(mask), inverse=True) != mask


def test_one_pixel() -> None:
    g = Geometry(width=1, height=1, working_width=3, working_height=3)
    assert g.bbox((0, 0, 1, 1)) == (0, 0, 3, 3)
    assert g.mask(b"\x01") == b"\x01" * 9
    assert g.mask(b"\x01" * 9, inverse=True) == b"\x01"
    for data in (b"", b"\x02", b"\x00\x01"):
        with pytest.raises(ValueError):
            g.mask(data)
    for point in ((-1, 0), (0, 2)):
        with pytest.raises(ValueError):
            g.point(point)
    with pytest.raises(ValueError):
        g.bbox((0, 0, 0, 1))
    with pytest.raises(ValueError):
        g.polygon(((0, 0), (1, 1)))


@pytest.mark.parametrize(
    ("w", "h", "tw", "th", "left"),
    [
        (0, 3, 10, 6, 0),
        (5, 3, 10, 7, 0),
        (5, 3, 10, 6, -1),
        (5, 3, 10, 6, 10),
        (257, 257, 257, 257, 0),
        (64, 64, 512, 512, 0),
    ],
)
def test_reject_invalid_transforms(w: int, h: int, tw: int, th: int, left: int) -> None:
    with pytest.raises(ValueError):
        Geometry(width=w, height=h, working_width=tw, working_height=th, left=left)
