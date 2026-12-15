"""Local-only object store. Never derive a path from caller labels or URIs."""

from __future__ import annotations

import os
import re
import stat
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from hashlib import sha3_512, sha256
from pathlib import Path, PureWindowsPath
from typing import BinaryIO, Protocol, cast
from uuid import uuid4

from .contracts import (
    CHUNK_BYTES,
    Chunk,
    ConfigurationFailure,
    IdempotencyConflict,
    IntegrityFailure,
    Manifest,
    StorageFailure,
)


class Reader(Protocol):
    def read(self, size: int, /) -> bytes: ...


Checkpoint = Callable[[str], None]
_TRANSFER = 64 * 1024


def _inspect(path: Path, *, directory: bool) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ConfigurationFailure()
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ConfigurationFailure()
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise IntegrityFailure()
    return True


def _directory(path: Path, *, create: bool = False) -> None:
    for part in (*reversed(path.parents), path):
        if not _inspect(part, directory=True) and create:
            part.mkdir(exist_ok=True)
            _inspect(part, directory=True)


def _root(path: Path) -> Path:
    # Reject device paths, shares, drive-relative paths and alternate data streams
    # before attempting stat or resolution. Ordinary relative template paths work.
    windows = PureWindowsPath(path)
    if (
        path == Path(".")
        or str(path).startswith(("//", "\\"))
        or (windows.drive and not path.is_absolute())
        or (os.name == "nt" and path.root and not path.drive)
        or any(
            p in ("..", "~")
            or p.endswith((" ", "."))
            or ":" in p
            or re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", p)
            for p in path.parts
            if p != path.anchor
        )
    ):
        raise ConfigurationFailure()
    canonical = path.absolute()
    if canonical.parent == canonical:
        raise ConfigurationFailure()
    if os.name == "nt":
        import ctypes

        if ctypes.windll.kernel32.GetDriveTypeW(canonical.anchor) != 3:
            raise ConfigurationFailure()
    _directory(canonical)
    return canonical.resolve()


def roots(vault: Path, derived: Path) -> tuple[Path, Path]:
    vault, derived = _root(vault), _root(derived)
    if vault.is_relative_to(derived) or derived.is_relative_to(vault):
        raise ConfigurationFailure()
    _directory(vault, create=True)
    _directory(derived, create=True)
    if vault.samefile(derived):
        raise ConfigurationFailure()
    return vault, derived


def ledger_path(vault: Path) -> Path:
    _directory(vault)
    db = vault / "custody.sqlite3"
    for suffix in ("", "-journal", "-wal", "-shm"):
        _inspect(db.with_name(db.name + suffix), directory=False)
    if not _inspect(db, directory=False) and _inspect(vault / "sha256", directory=True):
        raise IntegrityFailure()
    return db


def address(root: Path, digest: str) -> Path:
    if not re.fullmatch("[a-f0-9]{64}", digest):
        raise IntegrityFailure()
    return root / "sha256" / digest[:2] / digest[2:4] / digest


def _measure(
    source: Reader,
    size: int,
    sink: BinaryIO | None = None,
    checkpoint: Checkpoint | None = None,
    *,
    replay: bool = False,
) -> Manifest:
    h2, h3 = sha256(), sha3_512()
    chunks: list[Chunk] = []
    offset = 0
    while offset < size:
        chunk = sha256()
        length = remaining = min(CHUNK_BYTES, size - offset)
        while remaining:
            count = min(_TRANSFER, remaining)
            data = source.read(count)
            if type(data) is not bytes or len(data) > count:
                raise IntegrityFailure()
            if not data:
                raise IdempotencyConflict() if replay else IntegrityFailure()
            h2.update(data)
            h3.update(data)
            chunk.update(data)
            if sink is not None and sink.write(data) != len(data):
                raise StorageFailure()
            remaining -= len(data)
            if checkpoint:
                checkpoint("staging")
        value = chunk.hexdigest()
        chunks.append(
            Chunk(
                offset=offset, length=length, sha256=value, chunk_id=f"{offset}:{value}"
            )
        )
        offset += length
    tail = source.read(1)
    if type(tail) is not bytes:
        raise IntegrityFailure()
    if tail:
        raise IdempotencyConflict() if replay else IntegrityFailure()
    return Manifest(
        byte_size=offset,
        sha256=h2.hexdigest(),
        sha3_512=h3.hexdigest(),
        chunks=tuple(chunks),
    )


def verify(path: Path, expected: Manifest, *, snapshot: BinaryIO | None = None) -> None:
    with _open_original(path) as stream:
        if _measure(stream, expected.byte_size, snapshot) != expected:
            raise IntegrityFailure()


@contextmanager
def open_verified(path: Path, expected: Manifest) -> Iterator[Reader]:
    """Rewind the checked descriptor itself, never reopen a verified name."""
    with _open_original(path) as stream:
        if _measure(stream, expected.byte_size) != expected:
            raise IntegrityFailure()
        stream.seek(0)
        yield stream


@contextmanager
def _open_original(path: Path) -> Iterator[BinaryIO]:
    _directory(path.parent)
    if not _inspect(path, directory=False):
        raise IntegrityFailure()
    with path.open("rb", buffering=0) as stream:
        yield stream


@contextmanager
def _rewound(stream: Reader) -> Iterator[None]:
    position: int | None = None
    cursor = cast(BinaryIO, stream)
    try:
        if getattr(stream, "seekable", lambda: False)():
            position = cursor.tell()
            cursor.seek(0)
        yield
    finally:
        if position is not None:
            cursor.seek(position)


class Store:
    """A single vault's SQLite write lock covers staging and orphan cleanup."""

    def __init__(self, root: Path, vault: Path) -> None:
        self.root = root
        namespace = sha256(os.fsencode(os.path.normcase(vault))).hexdigest()
        self.staging = root / ".custody-staging" / namespace

    def recover(self) -> None:
        _directory(self.staging, create=True)
        for path in self.staging.iterdir():
            if re.fullmatch("[0-9a-f]{32}[.]part", path.name):
                # A crash between link and unlink can leave a second name for
                # the same inode. Remove only our staging name, never the CAS.
                info = path.lstat()
                if (
                    not stat.S_ISREG(info.st_mode)
                    or getattr(info, "st_file_attributes", 0)
                    & stat.FILE_ATTRIBUTE_REPARSE_POINT
                ):
                    raise ConfigurationFailure()
                path.unlink()

    @contextmanager
    def stage(
        self, source: Reader, size: int, checkpoint: Checkpoint, *, replay: bool
    ) -> Iterator[tuple[Path, Manifest]]:
        _directory(self.staging)
        path = self.staging / (uuid4().hex + ".part")
        # An abrupt termination (modelled with BaseException) deliberately
        # leaves a recoverable file, never a partial object at a final address.
        with path.open("xb", buffering=0) as dst:
            try:
                with _rewound(source):
                    manifest = _measure(source, size, dst, checkpoint, replay=replay)
                os.fsync(dst.fileno())
            except Exception:
                dst.close()
                path.unlink()
                raise
        try:
            checkpoint("staged")
            verify(path, manifest)
            yield path, manifest
        except Exception:
            path.unlink(missing_ok=True)
            raise
        else:
            path.unlink(missing_ok=True)

    def publish(self, path: Path, manifest: Manifest, *, known: bool) -> None:
        target = address(self.root, manifest.sha256)
        _directory(target.parent, create=not known)
        if not known:
            try:
                os.link(path, target)
            except FileExistsError:
                pass
            else:
                path.unlink()
        # Both newly linked objects and dedup hits must replay exactly.
        verify(target, manifest)
