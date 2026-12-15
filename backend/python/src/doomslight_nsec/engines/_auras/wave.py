"""A fixed WAVE subset, never general container or codec discovery."""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass
from time import monotonic
from typing import Literal

from ... import bounded_tools

MAX_DURATION_S = 30

# Only an already delimited G.711 payload reaches the raw demuxer.
_MULAW_ARGS = (
    "-nostdin",
    "-hide_banner",
    "-loglevel",
    "error",
    "-xerror",
    "-max_alloc",
    "16777216",
    "-threads",
    "1",
    "-filter_threads",
    "1",
    "-protocol_whitelist",
    "pipe",
    "-f",
    "mulaw",
    "-ar",
    "8000",
    "-ch_layout",
    "mono",
    "-i",
    "pipe:0",
    "-map",
    "0:a:0",
    "-c:a",
    "pcm_s16le",
    "-f",
    "s16le",
    "pipe:1",
)


@dataclass(frozen=True)
class Wave:
    rate: int
    channels: int
    frames: int
    pcm: bytes
    source_encoding: Literal["pcm_s16le", "g711_mulaw"]
    decoder_version: str | None


class InvalidWave(ValueError):
    """Malformed or inconsistent RIFF fields."""


class UnsupportedWave(Exception):
    """Outside this deliberately narrow decoder profile."""


def _mulaw(data: bytes, binary: str, deadline: float) -> tuple[bytes, str]:
    expected = len(data) * 2
    if expected > bounded_tools.STDOUT_CAP:
        raise OverflowError
    executable = bounded_tools.resolve_tool("ffmpeg", binary)
    header = bounded_tools.run_tool(
        executable,
        ("-version",),
        None,
        timeout=deadline - monotonic(),
        reject_stderr=True,
    )
    match = re.match(rb"ffmpeg version ([A-Za-z0-9._+-]{1,96})\s", header)
    if not match:
        raise bounded_tools.ToolError(bounded_tools.Failure.TOOL_ERROR)
    pcm = bounded_tools.run_tool(
        executable,
        _MULAW_ARGS,
        data,
        timeout=deadline - monotonic(),
        reject_stderr=True,
    )
    if len(pcm) != expected:
        raise bounded_tools.ToolError(bounded_tools.Failure.TOOL_ERROR)
    return pcm, match[1].decode("ascii")


def _extra_chunk(source: bytes, offset: int) -> None:
    # Recognize, but never parse or skip, common optional ancillary chunks.
    if (
        source[offset : offset + 4] in {b"JUNK", b"LIST", b"bext", b"iXML", b"cue "}
        and len(source) >= offset + 8
    ):
        length = int.from_bytes(source[offset + 4 : offset + 8], "little")
        if offset + 8 + length + length % 2 <= len(source):
            raise UnsupportedWave


def decode_wave(source: bytes, binary: str, deadline: float) -> Wave:
    """Only fmt + [fact for mu-law] + data, with exact RIFF padding and extent."""
    if not source:
        raise InvalidWave
    if not source.startswith(b"RIFF"):
        raise UnsupportedWave
    if len(source) < 36 or source[8:12] != b"WAVE":
        raise InvalidWave
    if int.from_bytes(source[4:8], "little") != len(source) - 8:
        raise InvalidWave
    _extra_chunk(source, 12)
    if source[12:16] != b"fmt ":
        raise InvalidWave
    size, codec, channels, rate, byte_rate, align, bits = struct.unpack_from(
        "<IHHIIHH", source, 16
    )
    if not all((rate, channels, bits, align)) or size < 16 or size + 20 > len(source):
        raise InvalidWave
    if (
        codec not in (1, 7)
        or channels not in (1, 2)
        or rate not in (8000, 16000, 48000)
    ):
        raise UnsupportedWave
    if align != channels * ((bits + 7) // 8) or byte_rate != rate * align:
        raise InvalidWave
    offset = 20 + size
    declared_frames = None
    if codec == 1:
        if size != 16 or bits != 16:
            raise UnsupportedWave
    else:
        if (size, channels, rate, bits) != (18, 1, 8000, 8):
            raise UnsupportedWave
        if (
            source[36:38] != b"\x00\x00"
            or source[offset : offset + 8] != b"fact\x04\x00\x00\x00"
            or len(source) < offset + 12
        ):
            raise InvalidWave
        declared_frames = int.from_bytes(source[offset + 8 : offset + 12], "little")
        offset += 12
    _extra_chunk(source, offset)
    if len(source) < offset + 8 or source[offset : offset + 4] != b"data":
        raise InvalidWave
    count = int.from_bytes(source[offset + 4 : offset + 8], "little")
    start = offset + 8
    stop = start + count
    _extra_chunk(source, stop + count % 2)
    if (
        not count
        or count % align
        or len(source) != stop + count % 2
        or (count % 2 and source[-1] != 0)
    ):
        raise InvalidWave
    frames = count // align
    if declared_frames is not None and frames != declared_frames:
        raise InvalidWave
    if frames > MAX_DURATION_S * rate:
        raise OverflowError
    if codec == 1:
        return Wave(rate, channels, frames, source[start:stop], "pcm_s16le", None)
    pcm, version = _mulaw(source[start:stop], binary, deadline)
    return Wave(rate, channels, frames, pcm, "g711_mulaw", version)
