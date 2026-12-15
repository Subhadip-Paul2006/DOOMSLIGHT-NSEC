"""Independent radius oracle, including all 64 orientation pairs."""

from __future__ import annotations

import random
from itertools import combinations

import pytest
from doomslight_nsec.engines._triage.contracts import (
    MAX_EXHIBITS,
    ORDER,
    best_pair,
    connected,
)
from doomslight_nsec.engines._triage.matching import (
    MultiIndex,
    SearchIncomplete,
)


def repeat(n: int) -> tuple[str, ...]:
    return (f"{n:064x}",) * 8


@pytest.mark.parametrize("distance", [*range(33), 256])
def test_exact_radius(distance: int) -> None:
    index = MultiIndex()
    left = repeat(0)
    # One bit in each successive 8-bit chunk, including every 16-bit chunk.
    right = repeat(
        sum(1 << (i * 8) for i in range(distance)) if distance < 256 else 2**256 - 1
    )
    index.insert("left", left)
    matches = index.lookup("right", right)
    assert best_pair(
        tuple(map(bytes.fromhex, left)), tuple(map(bytes.fromhex, right))
    ) == (distance, 0, 0)
    if distance <= 31:
        (edge,) = matches
        assert edge.distance == distance and edge.normalized == distance / 256
        assert edge.left_view == edge.right_view == "id"
    else:
        assert matches == ()


def test_collision_and_transitive_component() -> None:
    index = MultiIndex()
    index.insert("a", repeat(0))
    index.insert("b", repeat(2**16 - 1))
    # a-c differ by 32 bits but share 28 whole bytes.
    (bc,) = index.lookup("c", repeat(2**32 - 1))
    assert (bc.left, bc.right, bc.distance) == ("b", "c", 16)
    (ab,) = index.lookup("a", repeat(0))
    assert (ab.left, ab.right, ab.distance) == ("a", "b", 16)
    assert connected((bc, ab)) == (("a", "b", "c"),)
    assert connected(()) == ()


@pytest.mark.parametrize("position", range(8))
def test_non_identity_hit_on_either_side(position: int) -> None:
    index = MultiIndex()
    left = list(repeat(0))
    right = list(repeat(2**256 - 1))
    left[position] = right[7 - position] = "f0" * 32
    index.insert("b", tuple(right))
    (match,) = index.lookup("a", tuple(left))
    assert (match.distance, match.left_view, match.right_view) == (
        0,
        ORDER[position],
        ORDER[7 - position],
    )


@pytest.mark.parametrize("radius", [-1, 0, 30, 32, 256, 257, True, 31.0])
def test_radius_frozen(radius: int) -> None:
    with pytest.raises(ValueError, match="fixed radius"):
        MultiIndex().lookup("a", repeat(0), radius=radius)


@pytest.mark.parametrize(
    "bad", ["", "0" * 63, "0" * 65, "A" * 64, "z" * 64, "0" * 63 + " ", "0" * 63 + "\n"]
)
def test_malformed(bad: str) -> None:
    index = MultiIndex()
    for operation in (index.insert, index.lookup):
        with pytest.raises(ValueError):
            operation("id", (bad,) * 8)
        with pytest.raises(ValueError):
            operation("id", repeat(0)[:-1])
    assert not index.lookup("probe", repeat(0))


def test_no_silent_capacity_loss() -> None:
    index = MultiIndex()
    assert index.lookup("empty", repeat(0)) == ()
    for k in range(MAX_EXHIBITS):
        index.insert(str(k), repeat(0))
    index.insert("0", repeat(0))
    with pytest.raises(ValueError, match="changed"):
        index.insert("0", repeat(1))
    assert len(index.lookup("probe", repeat(0))) == MAX_EXHIBITS
    with pytest.raises(SearchIncomplete):
        index.insert("overflow", repeat(0))
    with pytest.raises(SearchIncomplete):
        index.lookup("probe", repeat(0))


@pytest.mark.parametrize("seed", [1, 37, 110])
def test_brute_force_oracle(seed: int) -> None:
    rng = random.Random(seed)
    inputs = {
        str(i): tuple(rng.getrandbits(256) for _ in ORDER) for i in range(MAX_EXHIBITS)
    }
    for i in range(1, MAX_EXHIBITS):
        values = list(inputs[str(i)])
        values[rng.randrange(8)] = rng.choice(inputs[str(i - 1)]) ^ sum(
            1 << k for k in rng.sample(range(256), rng.randrange(35))
        )
        inputs[str(i)] = tuple(values)
    expected = []
    for a, b in combinations(sorted(inputs), 2):
        d, l, r = min(
            ((u ^ v).bit_count(), i, j)
            for i, u in enumerate(inputs[a])
            for j, v in enumerate(inputs[b])
        )
        if d <= 31:
            expected.append((d, a, b, l, r))
    assert expected
    for keys in (
        list(inputs),
        list(reversed(inputs)),
        rng.sample(list(inputs), len(inputs)),
    ):
        index = MultiIndex()
        found: list[tuple[int, str, str, int, int]] = []
        for key in keys:
            hashes = tuple(f"{n:064x}" for n in inputs[key])
            edges = index.lookup(key, hashes)
            assert list(edges) == sorted(edges, key=lambda e: e.sort_key())
            found.extend(edge.sort_key() for edge in edges)
            index.insert(key, hashes)
        assert sorted(found) == sorted(expected)
