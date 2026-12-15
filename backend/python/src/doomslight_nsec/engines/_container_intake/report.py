"""Streaming strict report grammar. Expat never resolves external entities."""

from __future__ import annotations

import re
from codecs import getincrementaldecoder
from dataclasses import dataclass
from time import monotonic
from typing import Never
from zipfile import ZipFile, ZipInfo

from .archive import CHUNK, MAX_XML, Facts, attachment, path_key
from .contracts import Pair, Rejected

MAX_RECORDS = 16
MAX_XML_DEPTH = 2
_ID = re.compile(r"[A-Za-z0-9_-]{1,48}", re.ASCII)
_SIZE = re.compile(r"0|[1-9][0-9]{0,6}", re.ASCII)
_HEX = re.compile(r"[0-9a-f]+", re.ASCII)
_REQUIRED = {"id", "path", "size", "sha256", "sha3_512"}


@dataclass(frozen=True, slots=True)
class Record:
    ordinal: int
    key: str
    path: str
    pair: Pair
    label: str | None


def time_gate(deadline: float) -> None:
    if monotonic() >= deadline:
        raise Rejected("LIMIT_EXCEEDED", "PROCESSING_DEADLINE")


def _record(attrs: dict[str, str], ordinal: int) -> Record:
    if len(attrs.get("label", "")) > 80 or len(attrs.get("id", "")) > 48:
        raise Rejected("LIMIT_EXCEEDED", "METADATA_STRING_LIMIT", ordinal)
    if not _REQUIRED <= attrs.keys() <= _REQUIRED | {"label"}:
        raise Rejected("MALFORMED_RECORD", "RECORD_FIELDS", ordinal)
    key, path, size = attrs["id"], attrs["path"], attrs["size"]
    a, b = attrs["sha256"], attrs["sha3_512"]
    label = attrs.get("label")
    if (
        not _ID.fullmatch(key)
        or not _SIZE.fullmatch(size)
        or len(a) != 64
        or len(b) != 128
        or not _HEX.fullmatch(a)
        or not _HEX.fullmatch(b)
        or (label is not None and not label.isprintable())
    ):
        raise Rejected("MALFORMED_RECORD", "RECORD_VALUE", ordinal)
    try:
        path_key(path)
    except Rejected as error:
        if error.state == "LIMIT_EXCEEDED":
            raise Rejected(error.state, error.code, ordinal) from None
        raise Rejected("MALFORMED_RECORD", "RECORD_PATH", ordinal) from None
    if not attachment(path):
        raise Rejected("MALFORMED_RECORD", "RECORD_PATH", ordinal)
    return Record(ordinal, key, path, Pair(int(size), a, b), label)


def _forbidden(*_args: object) -> Never:
    raise Rejected("MALFORMED_CONTAINER", "FORBIDDEN_XML_CONSTRUCT")


def read_report(
    archive: ZipFile, entry: ZipInfo, facts: Facts, deadline: float
) -> tuple[Record, ...]:
    try:
        from xml.parsers import expat
    except ImportError:
        raise Rejected("PARSER_UNAVAILABLE", "EXPAT_UNAVAILABLE") from None
    if expat.version_info < (2, 6, 0):
        raise Rejected("PARSER_UNAVAILABLE", "EXPAT_VERSION_FLOOR")
    parser = expat.ParserCreate("UTF-8")
    if not parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER):
        raise Rejected("PARSER_UNAVAILABLE", "ENTITY_POLICY_UNAVAILABLE")

    depth = 0
    records: list[Record] = []
    paths: set[str] = set()
    keys: set[str] = set()

    def start(tag: str, attrs: dict[str, str]) -> None:
        nonlocal depth
        depth += 1
        if depth > MAX_XML_DEPTH:
            raise Rejected("LIMIT_EXCEEDED", "REPORT_DEPTH_LIMIT")
        if depth == 1:
            if tag != "doomslight-export" or attrs.get("version") != "1":
                raise Rejected("UNSUPPORTED_FORMAT", "UNKNOWN_REPORT_PROFILE")
            facts.supported = True
            if attrs.keys() != {"version"}:
                raise Rejected("MALFORMED_CONTAINER", "REPORT_ROOT_FIELDS")
            return
        index = len(records) + 1
        if index > MAX_RECORDS:
            raise Rejected("LIMIT_EXCEEDED", "REPORT_RECORD_LIMIT", index)
        if tag != "member":
            raise Rejected("MALFORMED_RECORD", "UNKNOWN_RECORD", index)
        item = _record(attrs, index)
        if item.key.casefold() in keys or item.path.casefold() in paths:
            raise Rejected("MALFORMED_RECORD", "DUPLICATE_RECORD", index)
        keys.add(item.key.casefold())
        paths.add(item.path.casefold())
        records.append(item)

    def end(_tag: str) -> None:
        nonlocal depth
        depth -= 1

    def characters(value: str) -> None:
        if value.strip(" \t\r\n"):
            if depth == 2:
                raise Rejected(
                    "MALFORMED_RECORD", "UNEXPECTED_RECORD_TEXT", len(records)
                )
            raise Rejected("MALFORMED_CONTAINER", "UNEXPECTED_REPORT_TEXT")

    def declaration(version: str, encoding: str | None, _standalone: int) -> None:
        if version != "1.0" or (encoding and encoding.lower() != "utf-8"):
            raise Rejected("MALFORMED_CONTAINER", "REPORT_ENCODING")

    parser.StartDoctypeDeclHandler = _forbidden
    parser.EntityDeclHandler = _forbidden
    parser.UnparsedEntityDeclHandler = _forbidden
    parser.ExternalEntityRefHandler = _forbidden
    parser.SkippedEntityHandler = _forbidden
    parser.ProcessingInstructionHandler = _forbidden
    parser.CommentHandler = _forbidden
    parser.StartCdataSectionHandler = _forbidden
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = characters
    parser.XmlDeclHandler = declaration

    decoder = getincrementaldecoder("utf-8")("strict")
    count = 0
    try:
        with archive.open(entry, "r") as stream:
            while chunk := stream.read(CHUNK):
                time_gate(deadline)
                count += len(chunk)
                if count > MAX_XML:
                    raise Rejected("LIMIT_EXCEEDED", "REPORT_SIZE_LIMIT")
                decoder.decode(chunk)
                parser.Parse(chunk, False)
            decoder.decode(b"", True)
            parser.Parse(b"", True)
    except UnicodeError:
        raise Rejected("MALFORMED_CONTAINER", "REPORT_ENCODING") from None
    except expat.ExpatError:
        raise Rejected("MALFORMED_CONTAINER", "INVALID_XML") from None
    if count != entry.file_size:
        raise Rejected("MALFORMED_CONTAINER", "REPORT_SIZE_MISMATCH")
    return tuple(sorted(records, key=lambda item: item.path))
