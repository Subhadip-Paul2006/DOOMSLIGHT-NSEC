"""Strict, bounded single-disk ZIP profile; no archive pathname is an output."""

from __future__ import annotations

import re
import stat
from dataclasses import dataclass
from io import BytesIO
from struct import Struct
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from .contracts import Format, Rejected

INPUT_LIMIT = 1024 * 1024
MAX_MEMBERS = 32
MAX_MEMBER = 128 * 1024
MAX_TOTAL = 384 * 1024
MAX_RATIO = 16
MAX_XML = 16 * 1024
MAX_DEPTH = 6
MAX_PATH = 160
CHUNK = 16 * 1024

_EOCD = Struct("<4s4H2IH")
_LOCAL = Struct("<4s5H3I2H")
_STACKED = (
    b"PK\x01\x02",
    b"Rar!",
    b"7z\xbc\xaf\x27\x1c",
    b"\x1f\x8b",
    b"\xfd7zXZ",
    b"BZh",
)
_PART = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}", re.ASCII)
_DEVICE = re.compile(r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", re.ASCII)


@dataclass(slots=True)
class Facts:
    format: Format = "UNKNOWN"
    supported: bool = False
    members: int = 0


def detect(header: bytes) -> Format:
    if header.startswith((b"EVF\x09\x0d\x0a\xff\x00", b"EVF2\x0d\x0a\x81\x00")):
        return "EWF"
    if header.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")):
        return "ZIP"
    return "UNKNOWN"


def path_key(name: str) -> str:
    if len(name) > MAX_PATH or name.count("/") >= MAX_DEPTH:
        raise Rejected("LIMIT_EXCEEDED", "PATH_LIMIT")
    if any(
        not _PART.fullmatch(part)
        or part.endswith(".")
        or _DEVICE.fullmatch(part.split(".")[0].upper())
        for part in name.split("/")
    ):
        raise Rejected("MALFORMED_CONTAINER", "UNSAFE_MEMBER_PATH")
    return name.casefold()


def central(source: BytesIO) -> tuple[int, int]:
    end = source.seek(0, 2)
    if end < _EOCD.size:
        raise Rejected("MALFORMED_CONTAINER", "CENTRAL_DIRECTORY")
    source.seek(end - _EOCD.size)
    signature, disk, central_disk, disk_count, count, length, offset, notes = (
        _EOCD.unpack(source.read(_EOCD.size))
    )
    if signature != b"PK\x05\x06":
        raise Rejected("MALFORMED_CONTAINER", "CENTRAL_DIRECTORY")
    if disk or central_disk or disk_count != count or notes:
        raise Rejected("UNSUPPORTED_FORMAT", "ZIP_VARIANT")
    if count == 0xFFFF or offset == 0xFFFFFFFF or length == 0xFFFFFFFF:
        raise Rejected("UNSUPPORTED_FORMAT", "ZIP64")
    if count > MAX_MEMBERS or length > MAX_MEMBERS * (46 + MAX_PATH):
        raise Rejected("LIMIT_EXCEEDED", "MEMBER_DIRECTORY_LIMIT")
    if (
        offset + length != end - _EOCD.size
        or count * 46 > length
        or (count == 0 and offset != 0)
    ):
        raise Rejected("MALFORMED_CONTAINER", "CENTRAL_EXTENT")
    return count, offset


def _local_span(source: BytesIO, entry: ZipInfo, end: int) -> tuple[int, int]:
    start = entry.header_offset
    if start < 0 or start + _LOCAL.size > end:
        raise Rejected("MALFORMED_CONTAINER", "LOCAL_EXTENT")
    source.seek(start)
    (sig, version, flags, method, _time, _date, crc, stored, size, name, extra) = (
        _LOCAL.unpack(source.read(_LOCAL.size))
    )
    if extra:
        raise Rejected("UNSUPPORTED_FORMAT", "LOCAL_EXTRA")
    if (
        sig != b"PK\x03\x04"
        or version != entry.extract_version
        or flags != entry.flag_bits
        or method != entry.compress_type
        or crc != entry.CRC
        or stored != entry.compress_size
        or size != entry.file_size
        or name != len(entry.orig_filename)
    ):
        raise Rejected("MALFORMED_CONTAINER", "LOCAL_METADATA_MISMATCH")
    if source.read(name) != entry.orig_filename.encode("ascii"):
        raise Rejected("MALFORMED_CONTAINER", "LOCAL_NAME_MISMATCH")
    stop = source.tell() + stored
    if stop > end:
        raise Rejected("MALFORMED_CONTAINER", "LOCAL_EXTENT")
    return start, stop


def _entry(entry: ZipInfo) -> None:
    if (
        entry.is_dir()
        or entry.create_system not in (0, 3)
        or entry.external_attr & 0x418
        or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)
    ):
        raise Rejected("UNSUPPORTED_MEMBER", "SPECIAL_MEMBER")
    if entry.flag_bits & 1:
        raise Rejected("UNSUPPORTED_MEMBER", "ENCRYPTED_MEMBER")
    if (
        entry.flag_bits & ~0x800
        or entry.extract_version not in (10, 20)
        or entry.extra
        or entry.comment
        or entry.volume
    ):
        raise Rejected("UNSUPPORTED_FORMAT", "MEMBER_VARIANT")
    if entry.file_size > MAX_MEMBER:
        raise Rejected("LIMIT_EXCEEDED", "MEMBER_SIZE_LIMIT")
    if entry.file_size > MAX_RATIO * max(1, entry.compress_size):
        raise Rejected("LIMIT_EXCEEDED", "COMPRESSION_RATIO_LIMIT")
    if entry.compress_type != ZIP_STORED:
        raise Rejected("UNSUPPORTED_MEMBER", "COMPRESSION_METHOD")
    if entry.file_size != entry.compress_size:
        raise Rejected("MALFORMED_CONTAINER", "STORED_SIZE_MISMATCH")


def members(
    source: BytesIO, archive: ZipFile, count: int, end: int
) -> dict[str, ZipInfo]:
    entries = archive.infolist()
    if len(entries) != count:
        raise Rejected("MALFORMED_CONTAINER", "CENTRAL_COUNT")
    by_name = {}
    folded = set()
    spans = []
    total = 0
    for entry in entries:
        original = entry.orig_filename
        key = path_key(original)
        if entry.filename != original or key in folded:
            raise Rejected("MALFORMED_CONTAINER", "DUPLICATE_OR_ALIASED_PATH")
        folded.add(key)
        _entry(entry)
        if original == "report.xml" and entry.file_size > MAX_XML:
            raise Rejected("LIMIT_EXCEEDED", "REPORT_SIZE_LIMIT")
        total += entry.file_size
        if total > MAX_TOTAL:
            raise Rejected("LIMIT_EXCEEDED", "TOTAL_SIZE_LIMIT")
        by_name[original] = entry
        spans.append(_local_span(source, entry, end))
    for key in folded:
        parts = key.split("/")
        if any("/".join(parts[:i]) in folded for i in range(1, len(parts))):
            raise Rejected("MALFORMED_CONTAINER", "FILE_ANCESTOR_COLLISION")
    position = 0
    for start, stop in sorted(spans):
        if start != position:
            raise Rejected("MALFORMED_CONTAINER", "NONCONTIGUOUS_MEMBERS")
        position = stop
    if position != end:
        raise Rejected("MALFORMED_CONTAINER", "LOCAL_EXTENT")
    return by_name


def attachment(path: str) -> bool:
    return path.startswith("attachments/") and path.endswith(".txt")


def nested(chunk: bytes) -> bool:
    return chunk.startswith(_STACKED) or detect(chunk) != "UNKNOWN"
