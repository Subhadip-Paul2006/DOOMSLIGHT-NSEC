"""Windowed PCM observations, not a grid detector or recording verdict."""

from __future__ import annotations

import math
import struct
from hashlib import sha256
from time import monotonic
from typing import Literal

from pydantic import BaseModel, ConfigDict

from ...forensic_contracts import (
    ClaimType,
    Digest,
    EvidenceDescriptor,
    ExecutionContext,
)
from .wave import Wave

_WINDOW_MS = 100
_BINS_HZ = (50, 100, 150, 200, 440, 880, 4000)
_SILENCE_FS = 0.001
_MIN_RMS_FS = 0.01
_MIN_STEP_FS = 0.05
_MIN_RATIO = 2.0
_DOMINANCE = 0.85
_FS = 32768


class _Record(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)


class Metrics(_Record):
    peak_fs: float
    rms_fs: float
    dc_fs: float
    channel_dc_fs: tuple[float, ...]
    rail_samples: int


class Bin(_Record):
    hz: int
    amplitude_fs: float
    observed: bool


class Span(_Record):
    """Media-relative half-open frame interval (not channel sample indices)."""

    start_frame: int
    end_frame: int


class Window(Span):
    rms_fs: float
    bins: tuple[Bin, ...] | None
    dominant_bin_hz: int | None
    state: Literal["SILENCE_CANDIDATE", "LOW_LEVEL", "ACTIVE", "SHORT_WINDOW"]


class SilenceCandidate(Span):
    claim_type: Literal[ClaimType.INFERRED] = ClaimType.INFERRED
    parent_sha256: Digest
    window_frames: int
    max_rms_fs: float
    rms_ceiling_fs: float = _SILENCE_FS


class Candidate(Span):
    claim_type: Literal[ClaimType.INFERRED] = ClaimType.INFERRED
    parent_sha256: Digest
    boundary_frame: int
    window_frames: int
    before_rms_fs: float
    after_rms_fs: float
    before_bin_hz: int | None
    after_bin_hz: int | None
    rule: Literal["LEVEL_STEP", "BIN_CHANGE", "SILENCE_ONSET", "SOUND_ONSET"]
    threshold: str


class AudioProfile(_Record):
    case_id: str
    evidence_id: str
    analysis_run_id: str
    parent_sha256: Digest
    parent_sha3_512: str
    byte_integrity: Literal["VERIFIED"] = "VERIFIED"
    pcm_sha256: Digest
    source_encoding: Literal["pcm_s16le", "g711_mulaw"]
    decoder: Literal["pcm_s16le", "ffmpeg"]
    decoder_version: str | None
    recording_codec: None = None
    capture_time: None = None
    sample_rate_hz: int
    channels: int
    frames: int
    duration_s: float
    pcm_width_bits: Literal[16] = 16
    pcm_format: Literal["s16le_interleaved"] = "s16le_interleaved"
    processing_device: Literal["cpu"] = "cpu"
    fallback_used: Literal[False] = False
    metrics_claim: Literal[ClaimType.OBSERVED] = ClaimType.OBSERVED
    metrics: Metrics
    window_ms: Literal[100] = 100
    windows: tuple[Window, ...]
    silence: tuple[SilenceCandidate, ...]
    candidates: tuple[Candidate, ...]
    comparison: Literal["MEASURED", "ABSTAIN_INSUFFICIENT_SIGNAL"]
    grid_reference: Literal["UNAVAILABLE"] = "UNAVAILABLE"
    phase_tracking: Literal["NOT_IMPLEMENTED"] = "NOT_IMPLEMENTED"
    spoof: Literal["ABSTAIN_MODEL_NOT_AVAILABLE"] = "ABSTAIN_MODEL_NOT_AVAILABLE"
    diarization: Literal["ABSTAIN_MODEL_NOT_AVAILABLE"] = "ABSTAIN_MODEL_NOT_AVAILABLE"


def _projection(values: list[float], hz: int, rate: int) -> float:
    """Goertzel at an integer bin. Periodic Hann coherent gain = 1/2."""
    coeff = 2 * math.cos(math.tau * hz / rate)
    last = prior = 0.0
    for x in values:
        last, prior = x + coeff * last - prior, last
    power = last * last + prior * prior - coeff * last * prior
    return 4 * math.sqrt(max(0.0, power)) / len(values)


def _spectrum(
    samples: list[int], wave: Wave, hann: list[float], rms: float
) -> tuple[tuple[Bin, ...], int | None]:
    # Never average waveforms across channels. Equal but inverted stereo is audible.
    powers = {hz: 0.0 for hz in _BINS_HZ if 2 * hz < wave.rate}
    for channel in range(wave.channels):
        track = samples[channel :: wave.channels]
        mean = sum(track) / len(track)
        values = [(x - mean) * w / _FS for x, w in zip(track, hann, strict=True)]
        for hz in powers:
            powers[hz] += _projection(values, hz, wave.rate) ** 2
    amplitudes = {hz: math.sqrt(power / wave.channels) for hz, power in powers.items()}
    bins = tuple(
        Bin(
            hz=hz,
            amplitude_fs=a,
            observed=a >= 0.01 and a >= 0.2 * rms and rms >= _MIN_RMS_FS,
        )
        for hz, a in amplitudes.items()
    )
    strong = [
        b.hz
        for b in bins
        if b.observed and b.amplitude_fs >= _DOMINANCE * math.sqrt(2) * rms
    ]
    return bins, strong[0] if len(strong) == 1 else None


def _transition(left: Window, right: Window, parent: str) -> Candidate | None:
    if {left.state, right.state} - {"ACTIVE", "SILENCE_CANDIDATE"}:
        return None
    rule: Literal["LEVEL_STEP", "BIN_CHANGE", "SILENCE_ONSET", "SOUND_ONSET"]
    if left.state != right.state:
        rule = "SOUND_ONSET" if right.state == "ACTIVE" else "SILENCE_ONSET"
        threshold = f"RMS <= {_SILENCE_FS} FS vs >= {_MIN_RMS_FS} FS"
    elif left.state == "ACTIVE":
        low, high = sorted((left.rms_fs, right.rms_fs))
        if high - low >= _MIN_STEP_FS and high >= _MIN_RATIO * low:
            rule = "LEVEL_STEP"
            threshold = f"abs(delta RMS) >= {_MIN_STEP_FS} FS and ratio >= {_MIN_RATIO}"
        elif (
            left.dominant_bin_hz
            and right.dominant_bin_hz
            and left.dominant_bin_hz != right.dominant_bin_hz
        ):
            rule = "BIN_CHANGE"
            threshold = f"different bins with amplitude >= {_DOMINANCE} * sqrt(2) * RMS"
        else:
            return None
    else:
        return None
    return Candidate(
        start_frame=left.start_frame,
        end_frame=right.end_frame,
        boundary_frame=right.start_frame,
        window_frames=left.end_frame - left.start_frame,
        parent_sha256=parent,
        before_rms_fs=left.rms_fs,
        after_rms_fs=right.rms_fs,
        before_bin_hz=left.dominant_bin_hz,
        after_bin_hz=right.dominant_bin_hz,
        rule=rule,
        threshold=threshold,
    )


def measure(
    wave: Wave, evidence: EvidenceDescriptor, ctx: ExecutionContext, deadline: float
) -> AudioProfile:
    width = wave.rate * _WINDOW_MS // 1000
    hann = [0.5 - 0.5 * math.cos(math.tau * i / width) for i in range(width)]
    windows: list[Window] = []
    silence: list[SilenceCandidate] = []
    events: list[Candidate] = []
    peak = squares = rails = 0
    channel_sums = [0] * wave.channels
    compared = False
    stride = 2 * wave.channels
    for start in range(0, wave.frames, width):
        if monotonic() >= deadline:
            raise TimeoutError
        end = min(start + width, wave.frames)
        samples = [
            x
            for (x,) in struct.iter_unpack(
                "<h", wave.pcm[start * stride : end * stride]
            )
        ]
        energy = sum(x * x for x in samples)
        squares += energy
        peak = max(peak, max(map(abs, samples)))
        for index in range(wave.channels):
            channel_sums[index] += sum(samples[index :: wave.channels])
        rails += sum(x in (-32768, 32767) for x in samples)
        rms = math.sqrt(energy / len(samples)) / _FS
        bins = None
        dominant = None
        state: Literal["SILENCE_CANDIDATE", "LOW_LEVEL", "ACTIVE", "SHORT_WINDOW"]
        if end - start < width:
            state = "SHORT_WINDOW"
        else:
            bins, dominant = _spectrum(samples, wave, hann, rms)
            if rms <= _SILENCE_FS:
                state = "SILENCE_CANDIDATE"
                first, highest = start, rms
                if silence and silence[-1].end_frame == start:
                    prior = silence.pop()
                    first, highest = prior.start_frame, max(prior.max_rms_fs, rms)
                silence.append(
                    SilenceCandidate(
                        start_frame=first,
                        end_frame=end,
                        parent_sha256=evidence.sha256,
                        window_frames=width,
                        max_rms_fs=highest,
                    )
                )
            else:
                state = "LOW_LEVEL" if rms < _MIN_RMS_FS else "ACTIVE"
        window = Window(
            start_frame=start,
            end_frame=end,
            rms_fs=rms,
            bins=bins,
            dominant_bin_hz=dominant,
            state=state,
        )
        if windows:
            previous = windows[-1]
            event = _transition(previous, window, evidence.sha256)
            if event:
                events.append(event)
            if event or previous.state == window.state == "ACTIVE":
                compared = True
        windows.append(window)
    count = wave.frames * wave.channels
    return AudioProfile(
        case_id=evidence.case_id,
        evidence_id=evidence.evidence_id,
        analysis_run_id=ctx.run_id,
        parent_sha256=evidence.sha256,
        parent_sha3_512=evidence.sha3_512,
        pcm_sha256=sha256(wave.pcm).hexdigest(),
        source_encoding=wave.source_encoding,
        decoder="ffmpeg" if wave.source_encoding == "g711_mulaw" else "pcm_s16le",
        decoder_version=wave.decoder_version,
        sample_rate_hz=wave.rate,
        channels=wave.channels,
        frames=wave.frames,
        duration_s=wave.frames / wave.rate,
        metrics=Metrics(
            peak_fs=peak / _FS,
            rms_fs=math.sqrt(squares / count) / _FS,
            dc_fs=sum(channel_sums) / count / _FS,
            channel_dc_fs=tuple(total / wave.frames / _FS for total in channel_sums),
            rail_samples=rails,
        ),
        windows=tuple(windows),
        silence=tuple(silence),
        candidates=tuple(events),
        comparison="MEASURED" if compared else "ABSTAIN_INSUFFICIENT_SIGNAL",
    )
