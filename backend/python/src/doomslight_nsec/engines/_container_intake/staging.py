"""Validated fresh local directory and exclusive files; no recursive cleanup."""

from __future__ import annotations

import os
import re
import stat
from codecs import getincrementaldecoder
from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import sha3_512, sha256
from pathlib import Path
from tempfile import mkdtemp
from typing import BinaryIO

from ...forensic_contracts import ReadCursor
from .archive import CHUNK, nested
from .contracts import Pair, Rejected
from .report import time_gate


def measure(
    source: ReadCursor,
    limit: int,
    deadline: float,
    target: BinaryIO | None = None,
    *,
    text: bool = False,
) -> Pair:
    first, second, count = sha256(), sha3_512(), 0
    decoder = getincrementaldecoder("utf-8")("strict") if text else None
    while True:
        time_gate(deadline)
        want = min(CHUNK, limit - count + 1)
        data = source.read(want)
        if type(data) is not bytes or len(data) > want or count + len(data) > limit:
            raise Rejected("INTEGRITY_FAILURE", "STREAM_EXTENT")
        if not data:
            break
        if decoder is not None:
            if count == 0 and nested(data):
                raise Rejected("UNSUPPORTED_MEMBER", "NESTED_ARCHIVE")
            try:
                value = decoder.decode(data)
            except UnicodeError:
                raise Rejected("UNSUPPORTED_MEMBER", "NON_TEXT_ATTACHMENT") from None
            if any(not c.isprintable() and c not in "\r\n\t" for c in value):
                raise Rejected("UNSUPPORTED_MEMBER", "NON_TEXT_ATTACHMENT")
        count += len(data)
        first.update(data)
        second.update(data)
        if target is not None and target.write(data) != len(data):
            raise Rejected("STAGING_FAILURE", "SHORT_WRITE")
    if decoder is not None:
        try:
            decoder.decode(b"", True)
        except UnicodeError:
            raise Rejected("UNSUPPORTED_MEMBER", "NON_TEXT_ATTACHMENT") from None
    return Pair(count, first.hexdigest(), second.hexdigest())


def _linked(observed: os.stat_result) -> bool:
    return stat.S_ISLNK(observed.st_mode) or bool(
        getattr(observed, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _identity(observed: os.stat_result) -> tuple[int, int]:
    return observed.st_dev, observed.st_ino


def _directory(path: Path) -> tuple[int, int]:
    meta = path.lstat()
    if _linked(meta) or not stat.S_ISDIR(meta.st_mode):
        raise Rejected("STAGING_FAILURE", "UNSAFE_DIRECTORY")
    return _identity(meta)


def _directories(path: Path) -> tuple[int, int]:
    if not path.is_absolute() or path.drive.startswith("\\\\") or ".." in path.parts:
        raise Rejected("STAGING_FAILURE", "UNSAFE_STORAGE_ROOT")
    for parent in reversed(path.parents):
        _directory(parent)
    return _directory(path)


def _regular(path: Path) -> tuple[int, int]:
    info = path.lstat()
    if _linked(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise Rejected("STAGING_FAILURE", "UNSAFE_STAGED_FILE")
    return _identity(info)


class Stage:
    """An invocation-private directory in the explicitly trusted test root."""

    def __init__(self, root: Path, vault: Path) -> None:
        self._root = root
        self._root_id = _directories(root)
        _directories(vault)
        if root == vault or root in vault.parents or vault in root.parents:
            raise Rejected("STAGING_FAILURE", "OVERLAPPING_ROOTS")
        self.path = Path(mkdtemp(prefix=".ml09-", dir=root))
        # If this identity cannot be established, do not delete an uncertain path.
        self._id = _directory(self.path)
        self._owned: dict[str, tuple[int, int]] = {}
        self._published = False
        self._guard()

    def _guard(self) -> None:
        if (
            _directories(self._root) != self._root_id
            or _directory(self.path) != self._id
        ):
            raise Rejected("STAGING_FAILURE", "STAGING_REPLACED")

    @contextmanager
    def create(self, name: str) -> Iterator[BinaryIO]:
        if name != "complete" and not re.fullmatch(r"[0-9a-f]{64}\.txt", name):
            raise Rejected("STAGING_FAILURE", "UNSAFE_CHILD_IDENTIFIER")
        self._guard()
        target = self.path / name
        with target.open("xb") as writer:
            identity = _identity(os.fstat(writer.fileno()))
            self._owned[name] = identity
            if _regular(target) != identity:
                raise Rejected("STAGING_FAILURE", "STAGED_FILE_REPLACED")
            yield writer

    def verify(self, name: str, expected: Pair, deadline: float) -> None:
        self._guard()
        target = self.path / name
        identity = self._owned[name]
        if _regular(target) != identity:
            raise Rejected("INTEGRITY_FAILURE", "CHILD_READBACK_IDENTITY")
        with target.open("rb") as reader:
            if _identity(os.fstat(reader.fileno())) != identity:
                raise Rejected("INTEGRITY_FAILURE", "CHILD_READBACK_IDENTITY")
            if measure(reader, expected.size, deadline) != expected:
                raise Rejected("INTEGRITY_FAILURE", "CHILD_READBACK_FIXITY")

    def publish(self) -> None:
        with self.create("complete"):
            pass
        self._published = True

    def cleanup(self) -> None:
        if self._published:
            return
        self._guard()
        for name, identity in self._owned.items():
            path = self.path / name
            if _regular(path) != identity:
                raise Rejected("STAGING_FAILURE", "CLEANUP_IDENTITY")
            path.unlink()
        self.path.rmdir()


@contextmanager
def staging(root: Path, vault: Path) -> Iterator[Stage]:
    try:
        stage = Stage(root, vault)
        try:
            yield stage
        finally:
            stage.cleanup()
    except OSError:
        raise Rejected("STAGING_FAILURE", "LOCAL_STORAGE_FAILURE") from None
