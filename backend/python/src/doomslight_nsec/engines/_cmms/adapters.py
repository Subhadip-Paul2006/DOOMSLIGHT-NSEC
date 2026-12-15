"""Small read-only ExifTool and FFprobe JSON profiles. No content-derived CLI options."""

from __future__ import annotations

import json
import re
import subprocess
from hashlib import sha256
from typing import Protocol

from ...forensic_contracts import EvidenceDescriptor
from . import process
from .contracts import (
    AdapterResult,
    MetadataField,
    Reason,
    Source,
    Tool,
    ToolFailure,
    Trust,
    classification,
)


class Extractor(Protocol):
    @property
    def tool(self) -> Tool: ...
    @property
    def formats(self) -> tuple[str, ...]: ...
    @property
    def version_args(self) -> tuple[str, ...]: ...

    def arguments(self, profile: str) -> tuple[str, ...]: ...
    def fields(self, document: object) -> tuple[MetadataField, ...]: ...
    def unavailable(self, reason: Reason) -> tuple[MetadataField, ...]: ...


def detect_profile(data: bytes) -> str:
    """Routing only. No authenticity or structural validity is inferred."""
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if (
        len(data) >= 16
        and data[4:8] == b"ftyp"
        and 16 <= int.from_bytes(data[:4], "big") <= len(data)
    ):
        return "mov"
    if data.startswith(b"RIFF") and data[8:12] == b"WAVE":
        return "wav"
    return "unknown"


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for name, value in pairs:
        if not name.strip() or len(name) > 256 or name in result:
            raise ValueError
        name.encode("utf-8")
        result[name] = value
    return result


def _integer(value: str) -> int:
    if len(value) > 20:
        raise ValueError
    return int(value)


def _invalid(value: str) -> None:
    raise ValueError


def _field(
    tool: Tool,
    source: Source,
    key: str,
    name: str,
    value: object = None,
    index: int | None = None,
    reason: Reason | None = None,
) -> MetadataField:
    if reason is None:
        if type(value) not in (str, int):
            raise ValueError
        if isinstance(value, str):
            value.encode("utf-8")
            if not value.strip() or len(value) > 4096:
                raise ValueError
    claim, trust = classification(source, reason is None and name != "unknown")
    warning = (
        "Embedded declaration, not authenticated."
        if trust is Trust.DECLARED_ONLY
        else "Technical value reported by a tool, not independently verified."
        if trust is Trust.TOOL_REPORTED
        else "Unclassified source or key; raw value only."
    )
    return MetadataField(
        name=name,
        source_key=key,
        source=source,
        tool=tool,
        stream_index=index,
        raw_value=value if isinstance(value, (str, int)) else None,
        available=reason is None,
        reason=reason,
        claim_type=claim,
        trust=trust,
        warning=warning if reason is None else f"Unavailable: {reason.value}.",
    )


_EXIF_NAMES = {
    "Make": "make",
    "Model": "model",
    "Software": "software",
    "CreatorTool": "creator_tool",
    "DateTimeOriginal": "date_time_original",
    "CreateDate": "creation_time",
    "CreationDate": "creation_time",
    "ModifyDate": "modify_date",
}


class ExifTool:
    tool = Tool.EXIFTOOL
    formats = ("jpeg", "png", "mov")
    version_args = ("-config", "", "-ver")

    def arguments(self, profile: str) -> tuple[str, ...]:
        return (
            "-config",
            "",
            "-j",
            "-G0:1:4",
            "-a",
            "-s",
            "-n",
            *("-" + tag for tag in _EXIF_NAMES),
            "-",
        )

    def unavailable(self, reason: Reason) -> tuple[MetadataField, ...]:
        return tuple(
            _field(self.tool, Source.UNKNOWN, key, name, reason=reason)
            for key, name in _EXIF_NAMES.items()
            if key != "CreationDate"
        )

    def fields(self, document: object) -> tuple[MetadataField, ...]:
        if (
            not isinstance(document, list)
            or len(document) != 1
            or not isinstance(document[0], dict)
        ):
            raise ValueError
        obj = document[0]
        if len(obj) > 128:
            raise ValueError
        result = []
        for key, value in sorted(obj.items()):
            if key == "SourceFile":
                if value != "-":
                    raise ValueError
                continue
            group, _, tag = key.rpartition(":")
            if tag in ("Error", "Warning"):
                raise ToolFailure(Reason.TOOL_ERROR)
            source = {
                "EXIF": Source.EXIF,
                "XMP": Source.XMP,
                "QuickTime": Source.QUICKTIME,
            }.get(group.split(":")[0], Source.UNKNOWN)
            if tag not in _EXIF_NAMES:
                source = Source.UNKNOWN
            if source is not Source.UNKNOWN and not isinstance(value, str):
                raise ValueError
            name = _EXIF_NAMES[tag] if source is not Source.UNKNOWN else "unknown"
            result.append(_field(self.tool, source, key, name, value))
        present = {f.name for f in result}
        result.extend(
            f for f in self.unavailable(Reason.NOT_PRESENT) if f.name not in present
        )
        return tuple(result)


_FORMAT = ("format_name", "nb_streams", "duration")
_FORMAT_TAGS = ("creation_time", "encoder", "major_brand", "compatible_brands")
_STREAM = (
    "index",
    "codec_type",
    "codec_name",
    "width",
    "height",
    "sample_rate",
    "channels",
    "duration",
    "time_base",
)
_STREAM_TAGS = ("creation_time", "encoder", "language")
_PROFILES = (
    (Source.FORMAT, _FORMAT),
    (Source.FORMAT_TAG, _FORMAT_TAGS),
    (Source.STREAM, _STREAM),
    (Source.STREAM_TAG, _STREAM_TAGS),
)


def _validate_value(name: str, value: object) -> None:
    if name in ("index", "width", "height", "channels", "nb_streams"):
        if type(value) is not int or not 0 <= value <= 2**31 - 1:
            raise ValueError
        return
    patterns = {
        "sample_rate": r"[0-9]{1,10}",
        "duration": r"[0-9]{1,16}(?:\.[0-9]{1,12})?",
        "time_base": r"[0-9]{1,10}/[1-9][0-9]{0,9}",
    }
    if not isinstance(value, str) or (
        name in patterns and not re.fullmatch(patterns[name], value)
    ):
        raise ValueError


class FFprobe:
    tool = Tool.FFPROBE
    formats = ("mov", "wav")
    version_args = ("-version",)

    def arguments(self, profile: str) -> tuple[str, ...]:
        # Force a single known demuxer rather than auto-detecting playlists.
        demuxer: tuple[str, ...]
        if profile == "mov":
            demuxer = (
                "-f",
                "mov",
                "-format_whitelist",
                "mov",
                "-enable_drefs",
                "0",
                "-use_absolute_path",
                "0",
            )
        elif profile == "wav":
            demuxer = ("-f", "wav", "-format_whitelist", "wav")
        else:
            raise ToolFailure(Reason.UNSUPPORTED_FORMAT)
        entries = ":".join(
            key + "=" + ",".join(names)
            for key, (_, names) in zip(
                ("format", "format_tags", "stream", "stream_tags"),
                _PROFILES,
                strict=True,
            )
        )
        return (
            "-v",
            "error",
            "-protocol_whitelist",
            "pipe",
            *demuxer,
            "-nofind_stream_info",
            "-show_entries",
            entries,
            "-of",
            "json",
            "-i",
            "pipe:0",
        )

    def unavailable(self, reason: Reason) -> tuple[MetadataField, ...]:
        return tuple(
            _field(self.tool, source, key, key, reason=reason)
            for source, names in _PROFILES
            for key in names
        )

    def _section(
        self, obj: dict[str, object], index: int | None
    ) -> list[MetadataField]:
        result = []
        tags = obj.get("tags", {})
        if not isinstance(tags, dict) or len(tags) > 32 or len(obj) > 32:
            raise ValueError
        profiles = _PROFILES[:2] if index is None else _PROFILES[2:]
        for (source, names), values in zip(profiles, (obj, tags), strict=True):
            for key in names:
                if key not in values:
                    result.append(
                        _field(
                            self.tool,
                            source,
                            key,
                            key,
                            index=index,
                            reason=Reason.NOT_PRESENT,
                        )
                    )
                    continue
                value = values[key]
                _validate_value(key, value)
                result.append(_field(self.tool, source, key, key, value, index))
            for key in sorted(values.keys() - set(names) - {"tags"}):
                result.append(
                    _field(self.tool, source, key, "unknown", values[key], index)
                )
        return result

    def fields(self, document: object) -> tuple[MetadataField, ...]:
        if not isinstance(document, dict) or set(document) - {
            "format",
            "streams",
            "programs",
            "stream_groups",
        }:
            raise ValueError
        if (
            document.get("programs", []) != []
            or document.get("stream_groups", []) != []
        ):
            raise ValueError
        fmt = document.get("format")
        streams = document.get("streams")
        if (
            not isinstance(fmt, dict)
            or "format_name" not in fmt
            or not isinstance(streams, list)
            or len(streams) > 32
            or fmt.get("nb_streams", len(streams)) != len(streams)
        ):
            raise ValueError
        result = self._section(fmt, None)
        seen: set[int] = set()
        for stream in streams:
            if not isinstance(stream, dict):
                raise TypeError
            index = stream.get("index")
            if type(index) is not int or index in seen:
                raise ValueError
            seen.add(index)
            result.extend(self._section(stream, index))
        if not streams:
            result.extend(
                f
                for f in self.unavailable(Reason.NOT_PRESENT)
                if f.source in (Source.STREAM, Source.STREAM_TAG)
            )
        return tuple(result)


ADAPTERS: tuple[Extractor, ...] = (ExifTool(), FFprobe())


def _version(tool: Tool, output: bytes) -> str:
    if not output or len(output) > 16384:
        raise ToolFailure(Reason.VERSION_UNAVAILABLE)
    line = output.splitlines()[0].strip()
    pattern = (
        rb"([0-9]{1,4}\.[0-9]{1,6}(?:\.[0-9]{1,4})?)"
        if tool is Tool.EXIFTOOL
        else rb"ffprobe version ([A-Za-z0-9.+_-]{1,80})(?: .*)?"
    )
    match = re.fullmatch(pattern, line)
    if not match:
        raise ToolFailure(Reason.VERSION_UNAVAILABLE)
    return match.group(1).decode("ascii")


def replay_fields(adapter: Extractor, text: str) -> tuple[MetadataField, ...]:
    """Reconstruct the bounded view, also when accepting a serialized report."""
    if len(text.encode("utf-8")) > process.STDOUT_CAP:
        raise ValueError("oversized metadata")
    document = json.loads(
        text,
        object_pairs_hook=_object,
        parse_int=_integer,
        parse_float=_invalid,
        parse_constant=_invalid,
    )
    return adapter.fields(document)


def extract(
    adapter: Extractor,
    evidence: EvidenceDescriptor,
    data: bytes,
    profile: str,
    configured: str | None,
    runner: process.Runner,
    *,
    selected: bool,
) -> AdapterResult:
    tool = adapter.tool
    version = None
    reason = None
    try:
        if not selected:
            raise ToolFailure(Reason.NOT_REQUESTED)
        if profile == "unknown":
            raise ToolFailure(Reason.INPUT_UNSUPPORTED)
        if profile not in adapter.formats:
            raise ToolFailure(Reason.UNSUPPORTED_FORMAT)
        executable = process.resolve_tool(tool, configured)
        version = _version(tool, runner(executable, adapter.version_args, b""))
        raw = runner(executable, adapter.arguments(profile), data)
        if len(raw) > process.STDOUT_CAP:
            raise ToolFailure(Reason.OUTPUT_LIMIT)
        text = raw.decode("utf-8")
        fields = replay_fields(adapter, text)
        found = any(f.available and f.trust is not Trust.UNKNOWN for f in fields)
        return AdapterResult(
            tool=tool,
            tool_version=version,
            evidence_id=evidence.evidence_id,
            input_sha256=evidence.sha256,
            fields=fields,
            raw_json=text,
            raw_sha256=sha256(raw).hexdigest(),
            reason=None if found else Reason.NOT_PRESENT,
            warnings=() if found else ("No supported metadata present.",),
        )
    except ToolFailure as exc:
        reason = exc.reason
    except subprocess.TimeoutExpired:
        reason = Reason.TIMEOUT
    except (ValueError, TypeError, RecursionError, OverflowError):
        reason = Reason.MALFORMED_OUTPUT
    except (OSError, RuntimeError, subprocess.SubprocessError):
        reason = Reason.TOOL_ERROR
    return AdapterResult(
        tool=tool,
        tool_version=version,
        evidence_id=evidence.evidence_id,
        input_sha256=evidence.sha256,
        fields=adapter.unavailable(reason),
        reason=reason,
        warnings=()
        if reason is Reason.NOT_REQUESTED
        else (f"{tool.value}: {reason.value}",),
    )
