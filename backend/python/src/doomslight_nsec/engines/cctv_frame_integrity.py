"""VRE-owned, synthetic-only CCTV frame and presentation-time inspection."""

from __future__ import annotations

import os
import re
import stat
import subprocess
from fractions import Fraction
from hashlib import sha3_512, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from typing import Annotated, BinaryIO, Literal

from pydantic import Field, StrictBool

from .. import bounded_tools
from ..forensic_contracts import (
    Digest,
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    OriginalStreamProvider,
    RankId,
    ResultEnvelope,
    Text,
    _Contract,
)
from ..runtime_settings import Settings
from ..temporal_handoff import ExtractedContainerTimestamps
from ._cfitsa.observations import MAX_INPUT, FrameReport, parse

__all__ = ["CctvProfile", "FrameReport", "VreFrameStage"]
CHUNK = 64 * 1024
TIMEOUT = 10
# Explicit demuxer + codec boundaries. Never accept paths, URLs or switches from metadata.
_ARGS = (
    "-v",
    "error",
    "-protocol_whitelist",
    "file",
    "-f",
    "matroska",
    "-codec_whitelist",
    "rawvideo",
    "-threads",
    "1",
    "-max_alloc",
    "16777216",
    "-max_pixels",
    "2073600",
    "-select_streams",
    "v",
    "-show_packets",
    "-show_data_hash",
    "sha256",
    "-show_program_version",
    "-show_streams",
    "-show_frames",
    "-show_entries",
    "program_version=version:stream=index,codec_type,codec_name,time_base,nb_frames:stream_tags=:stream_disposition=:packet=stream_index,pos,size,pts,dts,data_hash,flags:frame=media_type,stream_index,key_frame,pts,pkt_dts,duration,pkt_duration,pkt_pos,pkt_size,pict_type,decode_error_flags,flags,coded_picture_number,repeat_pict:frame_side_data=:format=format_name",
    "-of",
    "json",
)
_REPORT_BYTES = 768 * 1024
_ByteIntegrity = Literal["NOT_ATTEMPTED", "INCOMPLETE", "FAILED", "VERIFIED"]


class CctvProfile(_Contract):
    """A trusted caller's synthetic VSCR handoff; never inferred from owner labels."""

    enabled: StrictBool
    cctv_profile_eligible: StrictBool
    case_id: Text
    evidence_id: Text
    analysis_run_id: Text
    sha256: Digest
    categories: Annotated[
        tuple[Literal["CONTAINER", "ACQUISITION", "CAPTURE_DEVICE", "OVERLAY"], ...],
        Field(max_length=4),
    ]


class _BudgetExpired(TimeoutError):
    pass


class _Integrity(Exception):
    pass


def _remaining(deadline: float) -> float:
    seconds = deadline - monotonic()
    if seconds <= 0:
        raise _BudgetExpired
    return seconds


def _snapshot(
    provider: OriginalStreamProvider,
    evidence: EvidenceDescriptor,
    sink: BinaryIO,
    deadline: float,
) -> bytes:
    h2, h3 = sha256(), sha3_512()
    remaining = evidence.byte_size
    prefix = b""
    try:
        with provider.open_reader(evidence) as cursor:
            while remaining:
                _remaining(deadline)
                count = min(CHUNK, remaining)
                data = cursor.read(count)
                if type(data) is not bytes or len(data) != count:
                    raise _Integrity
                if not prefix:
                    prefix = data[:8192]
                h2.update(data)
                h3.update(data)
                if sink.write(data) != count:
                    raise _Integrity
                remaining -= count
            tail = cursor.read(1)
            if type(tail) is not bytes or tail:
                raise _Integrity
    except (_Integrity, _BudgetExpired):
        raise
    except Exception:  # noqa: BLE001 - sanitize all trusted reader failures
        # An observed reader failure outranks elapsed time, even on a late return.
        raise _Integrity from None
    if (
        remaining
        or sink.tell() != evidence.byte_size
        or h2.hexdigest() != evidence.sha256
        or h3.hexdigest() != evidence.sha3_512
    ):
        raise _Integrity
    return prefix


def _check_container(prefix: bytes, size: int) -> None:
    """Require a finite, complete single Segment. No scanning for embedded URLs."""

    def length(at: int) -> tuple[int, int]:
        if at >= len(prefix) or prefix[at] == 0:
            raise ValueError("invalid EBML size")
        width = 9 - prefix[at].bit_length()
        if at + width > len(prefix):
            raise ValueError("truncated size")
        limit = 1 << (width * 7)
        value = int.from_bytes(prefix[at : at + width], "big") - limit
        if value == limit - 1:
            raise NotImplementedError
        return at + width, value

    if not prefix.startswith(b"\x1a\x45\xdf\xa3"):
        raise NotImplementedError
    start, header = length(4)
    segment = start + header
    if (
        segment + 4 > len(prefix)
        or prefix[segment : segment + 4] != b"\x18\x53\x80\x67"
    ):
        raise ValueError("missing segment")
    start, extent = length(segment + 4)
    if extent <= 0 or start + extent != size:
        raise ValueError("inconsistent segment size")


def _local_scratch(path: Path, settings: Settings) -> None:
    if (
        not path.is_absolute()
        or str(path).replace("\\", "/").startswith("//")
        or path == path.parent
        or any(
            ":" in part
            or "\\" in part
            or part.endswith((" ", "."))
            or re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", part)
            for part in path.parts[1:]
        )
    ):
        raise ValueError("unsafe temporary directory")
    if os.name == "nt":
        import ctypes

        if (
            len(path.drive) != 2
            or ctypes.windll.kernel32.GetDriveTypeW(path.anchor) != 3
        ):
            raise ValueError("non-local temporary directory")
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if (
            not stat.S_ISDIR(info.st_mode)
            or getattr(info, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError("redirected directory")
    if any(
        path.is_relative_to(base.absolute())
        for base in (settings.worm_root_dir, settings.derived_artifacts_dir)
    ):
        raise ValueError("scratch overlaps custody")


def _match_metadata(
    metadata: ExtractedContainerTimestamps, report: FrameReport
) -> None:
    # Only the technical rational may corroborate a same-stream time base.
    clocks = {stream.index: Fraction(stream.time_base) for stream in report.streams}
    for field in metadata.fields:
        if (
            field.available
            and field.tool == "ffprobe"
            and field.name == "time_base"
            and field.source == "STREAM"
            and field.stream_index is not None
            and field.stream_index in clocks
            and (
                field.raw_value is None
                or not re.fullmatch(r"[1-9][0-9]{0,9}/[1-9][0-9]{0,9}", field.raw_value)
                or Fraction(field.raw_value) != clocks[field.stream_index]
            )
        ):
            raise ValueError("conflicting time base")


class VreFrameStage:
    """The only registered VRE stage in this slice; trusted, CPU-only synthetic input."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_04,
        engine_id="vre",
        stage_id="dvr_bitstream_parser",
        version="0.1.0",
        requires_gpu=False,
        supported_media_types=("video/x-matroska",),
        queue_name="DEFENSIVE_PARSER_SANDBOX",
        workload_class="cctv_bitstream_demux",
        timeout_s=TIMEOUT,
        checkpoint="cp_cfitsa_demux",
    )

    def __init__(
        self,
        reader: OriginalStreamProvider,
        settings: Settings,
        *,
        profile: CctvProfile | None = None,
        metadata: ExtractedContainerTimestamps | None = None,
    ) -> None:
        self._reader = reader
        self._settings = Settings.model_validate(settings.model_dump())
        self._profile = profile
        self._metadata = metadata

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        deadline = monotonic() + TIMEOUT
        settings = self._settings
        desc = self.descriptor
        byte_integrity: _ByteIntegrity = "NOT_ATTEMPTED"
        raw: bytes | None = None
        report: FrameReport | None = None

        def result(
            status: ExecutionStatus,
            code: str | None = None,
            finding: FindingRecord | None = None,
        ) -> ResultEnvelope:
            return ResultEnvelope(
                rank_id=desc.rank_id,
                engine_id=desc.engine_id,
                engine_version=desc.version,
                evidence_id=evidence.evidence_id,
                input_sha256=evidence.sha256,
                run_id=ctx.run_id,
                config_digest=ctx.config_digest(),
                status=status,
                findings=(finding,) if finding else (),
                abstention_reason=code if status is ExecutionStatus.ABSTAINED else None,
                errors=(
                    ErrorDetail(
                        code=code,
                        message="No complete VRE frame report.",
                        details={
                            "case_id": evidence.case_id,
                            "expected_sha3_512": evidence.sha3_512,
                            "expected_byte_size": evidence.byte_size,
                            "byte_integrity": byte_integrity,
                            "stage_id": desc.stage_id,
                            "tool": "ffprobe",
                            "tool_version": report.tool_version if report else None,
                            "raw_output_sha256": (
                                sha256(raw).hexdigest()
                                if raw is not None
                                and len(raw) <= bounded_tools.STDOUT_CAP
                                else None
                            ),
                        },
                    ),
                )
                if code
                else (),
            )

        error = ExecutionStatus.ERROR
        try:
            if (
                settings.env != "test"
                or ctx.offline_only is not True
                or settings.device != "cpu"
                or ctx.device != "cpu"
            ):
                return result(error, "INVALID_OFFLINE_CONTEXT")
            if evidence.byte_size > min(
                MAX_INPUT, settings.execution_policy.max_synthetic_input_bytes
            ):
                return result(error, "LIMIT_EXCEEDED")
            if (
                evidence.case_id != ctx.case_id
                or evidence.storage_uri != "urn:sha256:" + evidence.sha256
            ):
                raise _Integrity
            if self._profile is None:
                return result(ExecutionStatus.ABSTAINED, "PROFILE_UNAVAILABLE")
            profile = CctvProfile.model_validate(self._profile)
            binding = (ctx.case_id, evidence.evidence_id, ctx.run_id, evidence.sha256)
            if (
                profile.case_id,
                profile.evidence_id,
                profile.analysis_run_id,
                profile.sha256,
            ) != binding:
                raise _Integrity
            if (
                not profile.enabled
                or not profile.cctv_profile_eligible
                or len(set(profile.categories)) < 2
            ):
                return result(ExecutionStatus.ABSTAINED, "PROFILE_INELIGIBLE")
            metadata = None
            if self._metadata is not None:
                metadata = ExtractedContainerTimestamps.model_validate(self._metadata)
                if (
                    (
                        metadata.case_id,
                        metadata.evidence_id,
                        metadata.run_id,
                        metadata.sha256,
                    )
                    != binding
                    or metadata.sha3_512 != evidence.sha3_512
                    or metadata.config_digest != ctx.config_digest()
                ):
                    raise _Integrity
            try:
                _local_scratch(ctx.temp_dir, settings)
            except (ValueError, OSError):
                return result(error, "SCRATCH_UNAVAILABLE")
            with TemporaryDirectory(prefix="vre-", dir=ctx.temp_dir) as work:
                path = Path(work) / "verified.mkv"
                with path.open("xb", buffering=0) as sink:
                    # A later parser failure cannot undo an established byte match.
                    byte_integrity = "INCOMPLETE"
                    header = _snapshot(self._reader, evidence, sink, deadline)
                    byte_integrity = "VERIFIED"
                _remaining(deadline)
                if evidence.media_type not in desc.supported_media_types:
                    raise NotImplementedError
                _check_container(header, evidence.byte_size)
                executable = bounded_tools.resolve_tool(
                    "ffprobe", settings.ffprobe_binary
                )
                raw = bounded_tools.run_tool(
                    executable,
                    (*_ARGS, str(path)),
                    None,
                    timeout=_remaining(deadline),
                    reject_stderr=True,
                )
                _remaining(deadline)
            report = parse(
                raw,
                case_id=evidence.case_id,
                evidence_id=evidence.evidence_id,
                analysis_run_id=ctx.run_id,
                config_digest=ctx.config_digest(),
                source_hash_sha256=evidence.sha256,
                source_hash_sha3_512=evidence.sha3_512,
                byte_size=evidence.byte_size,
                profile_sha256=sha256(
                    profile.deterministic_canonical_json()
                ).hexdigest(),
                metadata_envelope_sha256=metadata.envelope_sha256 if metadata else None,
            )
            if metadata is not None:
                _match_metadata(metadata, report)
            if len(report.deterministic_canonical_json()) > _REPORT_BYTES:
                raise OverflowError
            finding = FindingRecord(
                finding_id="vre-frame-timeline",
                category_code=desc.stage_id,
                engine_id=desc.engine_id,
                evidence_id=evidence.evidence_id,
                status=ExecutionStatus.OK,
                confidence=None,
                uncertainty_note="Relative technical candidates only; no pixel identity, deletion or authenticity verdict.",
                provenance_sha256=evidence.sha256,
                payload={"report": report.model_dump(mode="json")},
            )
            response = result(ExecutionStatus.OK, finding=finding)
            _remaining(deadline)
            return response
        except _Integrity:
            if byte_integrity == "INCOMPLETE":
                byte_integrity = "FAILED"
            return result(ExecutionStatus.INTEGRITY_FAILURE, "INTEGRITY_FAILURE")
        except bounded_tools.ToolError as exc:
            return result(
                error,
                {
                    bounded_tools.Failure.TOOL_NOT_CONFIGURED: "TOOL_UNAVAILABLE",
                    bounded_tools.Failure.TOOL_ERROR: "PROBE_FAILED",
                    bounded_tools.Failure.DIAGNOSTIC: "PROBE_DIAGNOSTIC",
                }.get(exc.reason, exc.reason.value),
            )
        except (subprocess.TimeoutExpired, TimeoutError):
            return result(error, "TIMEOUT")
        except OverflowError:
            return result(error, "LIMIT_EXCEEDED")
        except NotImplementedError:
            return result(ExecutionStatus.UNSUPPORTED, "UNSUPPORTED_MEDIA")
        except (TypeError, ValueError, RecursionError):
            return result(error, "INVALID_PROBE_DATA")
        except (OSError, subprocess.SubprocessError):
            return result(error, "PROBE_FAILED")
