"""Bounded 32 x 8-bit multi-index; bucket hits are never match decisions."""

from __future__ import annotations

import re

from .contracts import MAX_EXHIBITS, ORDER, RADIUS, Edge, best_pair


class SearchIncomplete(Exception):
    """Do not return even previously discovered matches after overflow."""


def _parse(key: str, variants: tuple[str, ...]) -> tuple[bytes, ...]:
    if (
        type(key) is not str
        or not key.strip()
        or len(key) > 128
        or type(variants) is not tuple
        or len(variants) != len(ORDER)
        or not all(type(h) is str and re.fullmatch("[0-9a-f]{64}", h) for h in variants)
    ):
        raise ValueError("malformed exhibit or fingerprints")
    return tuple(bytes.fromhex(h) for h in variants)


class MultiIndex:
    """One case, one batch. Reject changed re-inserts. Overflow poisons the index."""

    def __init__(self) -> None:
        self._views: dict[str, tuple[bytes, ...]] = {}
        self._buckets: dict[tuple[int, int], set[tuple[str, int]]] = {}
        self._incomplete = False

    def insert(self, key: str, variants: tuple[str, ...]) -> None:
        if self._incomplete:
            raise SearchIncomplete
        hashes = _parse(key, variants)
        if key in self._views:
            if self._views[key] != hashes:
                raise ValueError("changed exhibit")
            return
        if len(self._views) >= MAX_EXHIBITS:
            self._incomplete = True
            raise SearchIncomplete
        self._views[key] = hashes
        for view, data in enumerate(hashes):
            for part in enumerate(data):
                self._buckets.setdefault(part, set()).add((key, view))

    def lookup(
        self, key: str, variants: tuple[str, ...], *, radius: int = RADIUS
    ) -> tuple[Edge, ...]:
        if self._incomplete:
            raise SearchIncomplete
        if type(radius) is not int or radius != RADIUS:
            raise ValueError("fixed radius 31")
        hashes = _parse(key, variants)
        if key in self._views and self._views[key] != hashes:
            raise ValueError("changed exhibit")
        hits = {
            eid
            for h in hashes
            for part in enumerate(h)
            for eid, _ in self._buckets.get(part, ())
            if eid != key
        }
        edges = []
        for eid in sorted(hits):
            left, right = (
                (hashes, self._views[eid]) if key < eid else (self._views[eid], hashes)
            )
            d, i, j = best_pair(left, right)
            if d <= RADIUS:
                edges.append(
                    Edge(
                        left=min(key, eid),
                        right=max(key, eid),
                        distance=d,
                        normalized=d / 256,
                        left_view=ORDER[i],
                        right_view=ORDER[j],
                    )
                )
        return tuple(sorted(edges, key=Edge.sort_key))
