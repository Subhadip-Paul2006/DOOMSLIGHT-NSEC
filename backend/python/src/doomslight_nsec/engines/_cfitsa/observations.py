"""Strict FFprobe wire projection and conservative, media-relative classifications."""

from __future__ import annotations

import json
from hashlib import sha256
from itertools import pairwise
from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, StrictInt, field_validator, model_validator

from ...bounded_tools import STDOUT_CAP
from ...forensic_contracts import ClaimType, Digest, Text, _Contract

MAX_STREAMS = 8
MAX_FRAMES = 256  # Metadata only; decoded pictures are never retained.
MAX_INPUT = 256_000_000
Index = Annotated[StrictInt, Field(ge=0, lt=2**31)]
Order = Annotated[StrictInt, Field(ge=0, lt=MAX_FRAMES)]
Missing = Literal["ABSENT", "N/A", "NOPTS"] | None
Tick = Annotated[StrictInt, Field(gt=-(2**63), lt=2**63)] | Missing
Duration = Annotated[StrictInt, Field(ge=0, lt=2**63)] | Missing
Position = Annotated[StrictInt, Field(ge=0, lt=MAX_INPUT)] | Missing
Size = Annotated[StrictInt, Field(gt=0, le=MAX_INPUT)] | Missing


class Stream(_Contract):
    index: Index
    codec_type: Literal["video"]
    codec_name: Literal["rawvideo"]
    time_base: Annotated[str, Field(pattern=r"^[1-9][0-9]{0,9}/[1-9][0-9]{0,9}$")]
    nb_frames: Annotated[StrictInt, Field(gt=0, lt=2**31)] | Missing = "ABSENT"

    @field_validator("time_base")
    @classmethod
    def _rational(cls, value: str) -> str:
        if any(int(i) >= 2**31 for i in value.split("/")):
            raise ValueError("invalid stream rational")
        return value


class Packet(_Contract):
    type: Literal["packet"]
    stream_index: Index
    pts: Tick = "ABSENT"
    dts: Tick = "ABSENT"
    pos: Position = "ABSENT"
    size: Size = "ABSENT"
    flags: Annotated[str, Field(pattern="^[A-Z_]{1,12}$")] | None = None
    data_hash: Annotated[str, Field(pattern=r"^SHA256:[0-9a-f]{64}$")] | None = None


class Frame(_Contract):
    type: Literal["frame"]
    media_type: Literal["video"]
    stream_index: Index
    pts: Tick = "ABSENT"
    pkt_dts: Tick = "ABSENT"
    duration: Duration = "ABSENT"
    pkt_duration: Duration = "ABSENT"
    pkt_pos: Position = "ABSENT"
    pkt_size: Size = "ABSENT"
    key_frame: Annotated[StrictInt, Field(ge=0, le=1)] | Missing = "ABSENT"
    pict_type: Literal["I", "P", "B", "S", "SI", "SP", "BI", "?"] | None = None
    repeat_pict: Index | Missing = "ABSENT"
    coded_picture_number: Index | Missing = "ABSENT"
    flags: Index | Missing = "ABSENT"
    decode_error_flags: Index | Missing = "ABSENT"
    # Optional explicit per-frame verdict, not inferred from corrupt/concealed data.
    decode_failed: StrictBool | Missing = "ABSENT"

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if (
            isinstance(self.duration, int)
            and isinstance(self.pkt_duration, int)
            and self.duration != self.pkt_duration
        ):
            raise ValueError("conflicting durations")
        return self

    def interval(self) -> int | None:
        value = self.duration if isinstance(self.duration, int) else self.pkt_duration
        return value if isinstance(value, int) and value > 0 else None


class Gap(_Contract):
    previous: Order
    current: Order
    start_tick: Annotated[StrictInt, Field(ge=-(2**63), lt=2**63)]
    end_tick: Annotated[StrictInt, Field(ge=-(2**63), lt=2**63)]
    baseline_ticks: Annotated[StrictInt, Field(gt=0, lt=2**63)]
    reason: Literal[
        "MISSING_FRAME_CANDIDATE",
        "TIMESTAMP_DISCONTINUITY",
        "INSUFFICIENT_CADENCE",
        "OVERLAPPING_DURATION",
    ]
    claim_type: Literal[ClaimType.INFERRED] = ClaimType.INFERRED


class Timeline(_Contract):
    stream_index: Index
    # Global zero-based indexes in the corresponding packet/frame tuple.
    probe_order: tuple[Order, ...]
    presentation_order: tuple[Order, ...] | None
    pts_category: Literal["DUPLICATE_PTS_CANDIDATE"] = "DUPLICATE_PTS_CANDIDATE"
    packet_category: Literal["DUPLICATE_PACKET_PAYLOAD_CANDIDATE"] = (
        "DUPLICATE_PACKET_PAYLOAD_CANDIDATE"
    )
    repeated_pts: tuple[tuple[Order, Order], ...]
    repeated_packet_payload: tuple[tuple[Order, Order], ...]
    gaps: tuple[Gap, ...]
    frame_status: tuple[
        Literal["FRAME_STATUS_UNKNOWN", "UNDECODABLE_FRAME", "NO_ERROR_REPORTED"], ...
    ]
    limitations: tuple[Text, ...]
    claim_type: Literal[ClaimType.INFERRED] = ClaimType.INFERRED
    visual_identity: Literal["UNAVAILABLE"] = "UNAVAILABLE"


def timeline(
    stream: Stream, frames: tuple[Frame, ...], packets: tuple[Packet, ...]
) -> Timeline:
    order = tuple(
        i for i, frame in enumerate(frames) if frame.stream_index == stream.index
    )
    if not order or (
        isinstance(stream.nb_frames, int) and stream.nb_frames != len(order)
    ):
        raise ValueError("incomplete frame set")
    selected = [(i, p) for i, p in enumerate(packets) if p.stream_index == stream.index]
    if len(selected) != len(order):
        raise ValueError("incomplete rawvideo packet set")
    hashes: dict[tuple[str, int], int] = {}
    repeats: list[tuple[int, int]] = []
    limits: set[str] = set()
    for i, packet in selected:
        if packet.data_hash is not None and isinstance(packet.size, int):
            identity = (packet.data_hash, packet.size)
            first = hashes.setdefault(identity, i)
            if i != first:
                repeats.append((first, i))
        else:
            limits.add("PACKET_HASH_OR_SIZE_UNAVAILABLE")
        if packet.flags and ("C" in packet.flags or "D" in packet.flags):
            limits.add("PACKET_FLAG_UNCERTAINTY")

    seen: dict[int, int] = {}
    duplicates: list[tuple[int, int]] = []
    statuses: list[
        Literal["FRAME_STATUS_UNKNOWN", "UNDECODABLE_FRAME", "NO_ERROR_REPORTED"]
    ] = []
    prior = None
    for i in order:
        frame = frames[i]
        if frame.decode_failed is True:
            statuses.append("UNDECODABLE_FRAME")
            limits.add("FRAME_DECODE_FAILURE")
        elif (
            isinstance(frame.decode_error_flags, int) and frame.decode_error_flags > 0
        ) or (isinstance(frame.flags, int) and frame.flags):
            statuses.append("FRAME_STATUS_UNKNOWN")
            limits.add("FRAME_FLAG_UNCERTAINTY")
        elif frame.decode_failed is False or frame.decode_error_flags == 0:
            statuses.append("NO_ERROR_REPORTED")
        else:
            statuses.append("FRAME_STATUS_UNKNOWN")
        if frame.interval() is None:
            limits.add("DURATION_UNAVAILABLE")
        if not isinstance(frame.pts, int):
            limits.add("PTS_UNAVAILABLE")
            continue
        if prior is not None and frame.pts < prior:
            limits.add("PTS_REORDER_OR_DISCONTINUITY")
        prior = frame.pts
        first = seen.setdefault(frame.pts, i)
        if first != i:
            duplicates.append((first, i))
            limits.add("DUPLICATE_PTS_CANDIDATE")

    presentation = (
        None
        if "PTS_UNAVAILABLE" in limits
        else tuple(sorted(order, key=lambda i: _tick(frames[i])))
    )
    gaps = []
    # Never sort across a potential clock reset to manufacture a gap.
    if not limits.difference({"PACKET_HASH_OR_SIZE_UNAVAILABLE"}):
        stable = 0
        previous_duration = None
        for a, b in pairwise(order):
            start, end = _tick(frames[a]), _tick(frames[b])
            duration = frames[a].interval()
            assert duration is not None
            if previous_duration != duration:
                stable = 0
            previous_duration = duration
            interval = end - start
            if interval == duration:
                stable += 1
                continue
            reason: Literal[
                "MISSING_FRAME_CANDIDATE",
                "TIMESTAMP_DISCONTINUITY",
                "INSUFFICIENT_CADENCE",
                "OVERLAPPING_DURATION",
            ]
            if interval < duration:
                reason = "OVERLAPPING_DURATION"
            elif interval > 4 * duration or interval % duration:
                reason = "TIMESTAMP_DISCONTINUITY"
            elif stable < 2 or frames[b].interval() != duration:
                reason = "INSUFFICIENT_CADENCE"
            else:
                reason = "MISSING_FRAME_CANDIDATE"
            gaps.append(
                Gap(
                    previous=a,
                    current=b,
                    start_tick=min(start + duration, end),
                    end_tick=max(start + duration, end),
                    baseline_ticks=duration,
                    reason=reason,
                )
            )
            stable = 0
    return Timeline(
        stream_index=stream.index,
        probe_order=order,
        presentation_order=presentation,
        repeated_pts=tuple(duplicates),
        repeated_packet_payload=tuple(repeats),
        gaps=tuple(gaps),
        frame_status=tuple(statuses),
        limitations=tuple(sorted(limits)),
    )


def _tick(frame: Frame) -> int:
    assert isinstance(frame.pts, int)
    return frame.pts


class FrameReport(_Contract):
    """Array ordinals are observed probe order, never invented decoder indexes."""

    case_id: Text
    evidence_id: Text
    analysis_run_id: Text
    config_digest: Digest
    source_hash_sha256: Digest
    source_hash_sha3_512: Annotated[str, Field(pattern=r"^[0-9a-f]{128}$")]
    byte_size: Annotated[StrictInt, Field(gt=0, le=MAX_INPUT)]
    profile_sha256: Digest
    metadata_envelope_sha256: Digest | None
    parser: Literal["vre.dvr_bitstream_parser"] = "vre.dvr_bitstream_parser"
    version: Literal["0.1.0"] = "0.1.0"
    tool: Literal["ffprobe"] = "ffprobe"
    tool_version: Annotated[str, Field(pattern=r"^[A-Za-z0-9._+~-]{1,128}$")]
    raw_json_sha256: Digest
    format_name: Literal["matroska,webm"]
    clock: Literal["MEDIA_RELATIVE"] = "MEDIA_RELATIVE"
    integrity: Literal[ClaimType.OBSERVED] = ClaimType.OBSERVED
    streams: Annotated[tuple[Stream, ...], Field(min_length=1, max_length=MAX_STREAMS)]
    frames: Annotated[tuple[Frame, ...], Field(min_length=1, max_length=MAX_FRAMES)]
    packets: Annotated[tuple[Packet, ...], Field(min_length=1, max_length=MAX_FRAMES)]
    timelines: Annotated[
        tuple[Timeline, ...], Field(min_length=1, max_length=MAX_STREAMS)
    ]

    @model_validator(mode="after")
    def _bindings(self) -> Self:
        indexes = {stream.index for stream in self.streams}
        if len(indexes) != len(self.streams):
            raise ValueError("duplicate stream")
        items: tuple[Frame | Packet, ...] = (*self.frames, *self.packets)
        for item in items:
            if item.stream_index not in indexes:
                raise ValueError("unbound observation")
            pos, size = (
                (item.pos, item.size)
                if isinstance(item, Packet)
                else (item.pkt_pos, item.pkt_size)
            )
            if (isinstance(pos, int) and pos >= self.byte_size) or (
                isinstance(size, int) and size > self.byte_size
            ):
                raise ValueError("impossible packet bounds")
            if (
                isinstance(pos, int)
                and isinstance(size, int)
                and pos + size > self.byte_size
            ):
                raise ValueError("impossible packet end")
        if self.timelines != tuple(
            timeline(s, self.frames, self.packets) for s in self.streams
        ):
            raise ValueError("unbound timeline")
        return self


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    if len(pairs) != len(dict(pairs)):
        raise ValueError("duplicate member")
    return dict(pairs)


def _normalize(record: object) -> dict[str, object]:
    if not isinstance(record, dict):
        raise TypeError("expected object")
    out = dict(record)
    for key, value in out.items():
        if value == "ABSENT":
            raise ValueError("reserved sentinel")
        if (
            key
            in (
                "nb_frames",
                "size",
                "pos",
                "pkt_pos",
                "pkt_size",
                "pts",
                "dts",
                "pkt_dts",
                "duration",
                "pkt_duration",
            )
            and isinstance(value, str)
            and value not in ("N/A", "NOPTS")
        ):
            if (
                len(value) > 20
                or not value.removeprefix("-").isascii()
                or not value.removeprefix("-").isdigit()
            ):
                raise ValueError("invalid integer")
            out[key] = int(value)
    return out


def parse(raw: bytes, **identity: object) -> FrameReport:
    if len(raw) > STDOUT_CAP:
        raise OverflowError
    document = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    if not isinstance(document, dict) or set(document) != {
        "program_version",
        "format",
        "streams",
        "packets_and_frames",
    }:
        raise ValueError("missing fields")
    version = document["program_version"]
    if not isinstance(version, dict) or set(version) != {"version"}:
        raise ValueError("missing version")
    if not isinstance(document["format"], dict) or set(document["format"]) != {
        "format_name"
    }:
        raise ValueError("missing format")
    if document["format"] != {"format_name": "matroska,webm"}:
        raise NotImplementedError
    source = document["streams"]
    entries = document["packets_and_frames"]
    if not isinstance(source, list) or not isinstance(entries, list):
        raise TypeError("expected arrays")
    if len(source) > MAX_STREAMS or len(entries) > 2 * MAX_FRAMES:
        raise OverflowError
    if any(
        isinstance(s, dict) and "codec_name" in s and s["codec_name"] != "rawvideo"
        for s in source
    ):
        raise NotImplementedError
    streams = tuple(Stream.model_validate(_normalize(s)) for s in source)
    frames = []
    packets = []
    for entry in entries:
        values = _normalize(entry)
        if values.get("type") == "packet":
            packets.append(Packet.model_validate(values))
        else:
            frames.append(Frame.model_validate(values))
        if max(len(frames), len(packets)) > MAX_FRAMES:
            raise OverflowError
    frame_tuple = tuple(frames)
    packet_tuple = tuple(packets)
    return FrameReport.model_validate(
        {
            **identity,
            "tool_version": version["version"],
            "raw_json_sha256": sha256(raw).hexdigest(),
            "format_name": "matroska,webm",
            "streams": streams,
            "frames": frame_tuple,
            "packets": packet_tuple,
            "timelines": tuple(
                timeline(stream, frame_tuple, packet_tuple) for stream in streams
            ),
        }
    )
