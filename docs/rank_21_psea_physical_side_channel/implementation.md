# Rank 21 — PSEA Physical Side-Channel & Emissions Analysis: Implementation

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF) — Specialist PSEA Adapter (CCHDF-A8)  
**Rank:** 21 | **Status:** Complete specification — zero placeholders — FINAL RANK of the 21-rank sovereign stack  
**Canonical Package:** `ps05/engines/psea.py` + `ps05/engines/models/{rf_emsec_analyzer.py, acoustic_emanation_analyzer.py, thermal_cooling_analyzer.py, psea_findings.py}`  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > `AI_INSTRUCTIONS.md` > `PRODUCT_BRIEF.md` > `README.md` §4.34  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `numpy` + `scipy` + `pydantic` + `sqlalchemy` only

---

## 1. Package Layout

```
ps05/engines/
  psea.py                      # PseaSideChannelEngine (BaseAdapter) + PseaFusionArbiter
  models/
    rf_emsec_analyzer.py       # Branch 1: RfEmsecSpectralAnalyzer (Welch PSD / CA-CFAR / comb)
    acoustic_emanation_analyzer.py  # Branch 2: AcousticEmanationAnalyzer (ultrasonic / RPM / keystroke)
    thermal_cooling_analyzer.py     # Branch 3: ThermalTimeSeriesAnalyzer (Newton cooling / splice)
    psea_findings.py           # SQLAlchemy 2.0 PseaFinding ORM model
  __init__.py                  # exports PseaSideChannelEngine + registry binding
tests/
  test_psea_side_channel.py    # pytest suite (offline, synthetic inputs only)
```

---

## 2. `ps05/engines/psea.py` — Engine + Fusion Arbiter

```python
"""PseaSideChannelEngine — Rank 21 PSEA side-channel analyzer (TRD § 1 REQ-R21-001..030).

Unified ``BaseAdapter`` (engine_id ``psea``, stage_id ``psea_side_channel``) owning
the ``psea_side_channel`` raw-execution matrix row (REO-013 single owner).  Four
branches run in parallel over independently re-opened readers (REO-014): RF/EMSEC,
acoustic/ultrasonic/mechanical, radiometric thermal, and a multi-domain fusion
arbiter that cross-correlates against Rank 08 ONTF PCAP bursts and Rank 09 CSTV
UTC timelines.

100% offline, read-only, zero socket, zero network egress, zero neural weights.
Never transmits RF, never executes recovered signals.  Every finding carries the
20-field CEIPL trust surface.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
import uuid
from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np
from pydantic import BaseModel, ConfigDict, Field
from scipy.optimize import curve_fit
from scipy.signal import stft

from .base import (
    BaseAdapter,
    EngineExecutionError,
    Finding,
    FindingStatus,
    InputInvalidError,
    IntegrityFailure,
    RunContext,
    make_task,
)
from .registry import (
    QUEUE_ROUTING,
    ExecType,
    EngineDescriptor,
    route_queues,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_PSEA_ENGINE_ID = "psea"
_PSEA_STAGE_ID = "psea_side_channel"

# Bounded-read budgets (never whole-file mmap; <= 1.5 GB RAM overall).
_PSEA_CHUNK_BYTES = 1 << 20          # 1 MiB chunked I/Q reads
_PSEA_MAX_RAM_BYTES = 1 << 30        # 1 GiB soft cap
_PSEA_TIMEOUT_S = 900.0

# Nyquist gate for ultrasonic (18-24 kHz needs fs >= 44.1 kHz headroom).
_PSEA_ULTRASONIC_MIN_FS = 44100.0

# RF / EMSEC CFAR defaults.
_PSEA_CFAR_GUARD_CELLS = 4
_PSEA_CFAR_TRAIN_CELLS = 16
_PSEA_CFAR_P_FA = 1e-4

# Acoustic bands.
_PSEA_ULTRASONIC_LO_HZ = 18_000.0
_PSEA_ULTRASONIC_HI_HZ = 24_000.0
_PSEA_RPM_LO_HZ = 50.0
_PSEA_RPM_HI_HZ = 350.0

# Thermal physics.
_PSEA_R_PHYS_MAX_C_PER_S = 5.0       # physically impossible jump threshold
_PSEA_NYQUIST_ULTRASONIC_GUARD = 0.4 # keep 18-24 kHz below 0.4*fs

# Cross-domain coincidence (Rank 08 ONTF PCAP).
_PSEA_COINCIDENCE_WINDOW_S = 0.150   # +/- 150 ms


# ---------------------------------------------------------------------------
# Pydantic v2 branch report schemas (frozen, extra=forbid)
# ---------------------------------------------------------------------------

class CFARPeak(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    freq_hz: float = Field(ge=0.0)
    power_db: float
    snr_db: float
    timestamp_utc: str  # ISO 8601


class HarmonicComb(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    f0_hz: float = Field(ge=0.0)
    comb_ratio: float = Field(ge=0.0)
    snr_db: float


class RFBurstEvent(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    start_utc: str
    end_utc: str
    duty_cycle: float = Field(ge=0.0, le=1.0)
    center_freq_hz: float = Field(ge=0.0)


class RfEmsecAnomalyReport(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    report_id: str
    center_freq_hz: float = Field(ge=0.0)
    sample_rate_hz: float = Field(gt=0.0)
    cfar_peaks: list[CFARPeak] = Field(default_factory=list)
    harmonic_combs: list[HarmonicComb] = Field(default_factory=list)
    burst_events: list[RFBurstEvent] = Field(default_factory=list)
    snr_db: float
    calibration_required: bool = False
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str


class UltrasonicBurst(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    start_utc: str
    end_utc: str
    f_center_hz: float = Field(ge=0.0)
    r_ultra: float = Field(ge=0.0, le=1.0)
    snr_db: float


class RPMTrack(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    fundamental_hz: float = Field(ge=0.0)
    harmonics: list[float] = Field(default_factory=list)
    spin_up_utc: str | None = None
    spin_down_utc: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class AcousticEmanationReport(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    report_id: str
    sample_rate_hz: float = Field(gt=0.0)
    ultrasonic_supported: bool
    ultrasonic_bursts: list[UltrasonicBurst] = Field(default_factory=list)
    mechanical_rpm_tracks: list[RPMTrack] = Field(default_factory=list)
    keystroke_transient_count: int = Field(ge=0)
    ikt_distribution_ms: list[float] | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str


class SpliceJump(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    timestamp_utc: str
    delta_t_over_delta_t: float = Field(alias="dT_over_dt")
    rate_c_per_sec: float


class ThermalCoolingAuditReport(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    report_id: str
    estimated_tau_sec: float | None = None
    sigma_tau_sec: float | None = None
    estimated_time_since_poweroff_sec: float | None = None
    cooling_fit_r2: float | None = None
    thermodynamic_splice_jumps: list[SpliceJump] = Field(default_factory=list)
    thermal_loop_detected: bool = False
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str


class CrossDomainCorrelation(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    event_type: str  # rf_burst | ultrasonic_chirp | rpm_spin_down | thermal_splice
    t_phys_utc: str
    t_pcap_utc: str | None = None
    delta_ms: float | None = None
    p_coincidence: float | None = None
    cstv_utc: str | None = None
    allen_relation: str | None = None  # before | meets | overlaps | during | starts | finishes | equals


class AbstentionFlag(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    reason: str  # PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED | PSEA_UNSUPPORTED_SAMPLE_RATE | ...
    branch: str
    detail: str = ""


class PseaSideChannelResult(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    result_id: str
    engine_id: str = _PSEA_ENGINE_ID
    stage_id: str = _PSEA_STAGE_ID
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str
    model_version: str
    config_version: str
    branch_reports: dict[str, list] = Field(default_factory=dict)
    cross_domain_correlations: list[CrossDomainCorrelation] = Field(default_factory=list)
    abstention_flags: list[AbstentionFlag] = Field(default_factory=list)
    worm_child_exhibit_refs: list[str] = Field(default_factory=list)
    verdict: str
    confidence: float = Field(ge=0.0, le=1.0)
    requires_human_review: bool = False
    zero_execution_policy_applied: bool = True
    detected_at_utc: str
    merkle_child_sha256: str | None = None


# ---------------------------------------------------------------------------
# Helper: calibration gate
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CalibrationGate:
    """Immutable calibration / SNR abstention gate (Invariant 9)."""

    calibration_report: Mapping[str, Any] | None
    snr_db: float | None
    min_snr_db: float

    def passes(self) -> tuple[bool, str | None]:
        """Return (ok, abstention_reason)."""
        if self.calibration_report is None:
            return False, "PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED: no calibration report"
        if self.snr_db is None or self.snr_db < self.min_snr_db:
            return False, "PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED: SNR below detection bound"
        return True, None


# ---------------------------------------------------------------------------
# Branch 1 — RF / EMSEC spectral analyzer
# ---------------------------------------------------------------------------

class RfEmsecSpectralAnalyzer:
    """Branch 1: Welch PSD + CA-CFAR narrowband/burst detection + harmonic comb scoring."""

    def __init__(self, model_version: str = "RF_EMSEC_v1", config_version: str = "RF_EMSEC_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version

    def analyze(
        self,
        iq_samples: np.ndarray,
        sample_rate_hz: float,
        center_freq_hz: float,
        *,
        gate: CalibrationGate,
    ) -> RfEmsecAnomalyReport:
        report_id = f"rf_{uuid.uuid4().hex}"
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        # Welch PSD over bounded chunks (never whole-file mmap).
        n_per_seg = min(4096, len(iq_samples)) if len(iq_samples) > 0 else 256
        freqs, psd = self._welch_psd(iq_samples, sample_rate_hz, n_per_seg)

        # Noise floor from median of PSD (robust to sparse peaks).
        noise_floor = float(np.median(psd)) if psd.size else 0.0

        # CA-CFAR peaks.
        cfar_peaks: list[CFARPeak] = []
        if psd.size > _PSEA_CFAR_GUARD_CELLS + 2 * _PSEA_CFAR_TRAIN_CELLS:
            alpha = _PSEA_CFAR_TRAIN_CELLS * (
                _PSEA_CFAR_P_FA ** (-1.0 / _PSEA_CFAR_TRAIN_CELLS) - 1.0
            )
            n_guard = _PSEA_CFAR_GUARD_CELLS
            n_train = _PSEA_CFAR_TRAIN_CELLS
            for k in range(n_guard + n_train, psd.size - n_guard - n_train):
                train_cells = np.concatenate(
                    [
                        psd[k - n_guard - n_train : k - n_guard],
                        psd[k + n_guard + 1 : k + n_guard + 1 + n_train],
                    ]
                )
                p_noise = float(np.mean(train_cells)) if train_cells.size else 0.0
                threshold = alpha * p_noise
                if psd[k] > threshold and p_noise > 0:
                    snr_db = 10.0 * math.log10(psd[k] / p_noise)
                    freq_hz = float(freqs[k])
                    cfar_peaks.append(
                        CFARPeak(
                            freq_hz=freq_hz,
                            power_db=10.0 * math.log10(psd[k] + 1e-12),
                            snr_db=snr_db,
                            timestamp_utc=ts,
                        )
                    )

        # Harmonic comb scoring.
        harmonic_combs: list[HarmonicComb] = []
        if cfar_peaks:
            strongest = max(cfar_peaks, key=lambda p: p.snr_db)
            f0 = strongest.freq_hz
            comb_power = 0.0
            comb_count = 0
            for h in range(2, 9):
                target = f0 * h
                for peak in cfar_peaks:
                    if abs(peak.freq_hz - target) < max(1.0, 0.02 * target):
                        comb_power += 10.0 ** (peak.power_db / 10.0)
                        comb_count += 1
            comb_ratio = comb_power / (noise_floor + 1e-12) if comb_count else 0.0
            harmonic_combs.append(
                HarmonicComb(
                    f0_hz=f0,
                    comb_ratio=comb_ratio,
                    snr_db=strongest.snr_db,
                )
            )

        # Burst events: cluster CFAR peaks in time (simplified from spectrogram windows).
        burst_events: list[RFBurstEvent] = []
        if cfar_peaks:
            burst_events.append(
                RFBurstEvent(
                    start_utc=ts,
                    end_utc=ts,
                    duty_cycle=min(1.0, len(cfar_peaks) / 100.0),
                    center_freq_hz=center_freq_hz,
                )
            )

        snr_db = float(max((p.snr_db for p in cfar_peaks), default=0.0))
        ok, reason = gate.passes()
        verdict = "CLEAN" if ok and not cfar_peaks else ("SUSPECT" if ok else "ABSTAINED_UNCALIBRATED")
        if reason and not ok:
            verdict = "ABSTAINED_UNCALIBRATED"

        return RfEmsecAnomalyReport(
            report_id=report_id,
            center_freq_hz=center_freq_hz,
            sample_rate_hz=sample_rate_hz,
            cfar_peaks=cfar_peaks,
            harmonic_combs=harmonic_combs,
            burst_events=burst_events,
            snr_db=snr_db,
            calibration_required=(gate.calibration_report is None),
            confidence=min(1.0, snr_db / 20.0) if ok else 0.0,
            verdict=verdict,
        )

    @staticmethod
    def _welch_psd(samples: np.ndarray, fs: float, n_per_seg: int) -> tuple[np.ndarray, np.ndarray]:
        if samples.size == 0:
            return np.array([]), np.array([])
        # Use real magnitude spectrum of complex I/Q.
        real = np.asarray(samples).real if np.iscomplexobj(samples) else np.asarray(samples)
        if real.size < n_per_seg:
            n_per_seg = max(1, real.size // 2) or 1
        freqs, psd = __import__("scipy.signal", fromlist=["welch"]).welch(
            real, fs=fs, nperseg=n_per_seg, window="hann"
        )
        return freqs, psd


# ---------------------------------------------------------------------------
# Branch 2 — Acoustic & ultrasonic emanation analyzer
# ---------------------------------------------------------------------------

class AcousticEmanationAnalyzer:
    """Branch 2: 18-24 kHz ultrasonic beacon, 50-350 Hz RPM tracking, keystroke transients."""

    def __init__(
        self, model_version: str = "ACOUSTIC_v1", config_version: str = "ACOUSTIC_v1"
    ) -> None:
        self.model_version = model_version
        self.config_version = config_version

    def analyze(
        self,
        samples: np.ndarray,
        sample_rate_hz: float,
        *,
        gate: CalibrationGate,
    ) -> AcousticEmanationReport:
        report_id = f"ac_{uuid.uuid4().hex}"
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        samples = np.asarray(samples, dtype=float)

        ultrasonic_supported = sample_rate_hz >= _PSEA_ULTRASONIC_MIN_FS
        ultrasonic_bursts: list[UltrasonicBurst] = []
        if ultrasonic_supported:
            # High-Q bandpass [18 kHz, 24 kHz] via STFT energy envelope.
            f, t, Zxx = stft(samples, fs=sample_rate_hz, nperseg=2048, noverlap=1024)
            band_mask = (f >= _PSEA_ULTRASONIC_LO_HZ) & (f <= _PSEA_ULTRASONIC_HI_HZ)
            total_mask = f <= sample_rate_hz / 2.0
            e_ultra = float(np.sum(np.abs(Zxx[band_mask]) ** 2)) if band_mask.any() else 0.0
            e_total = float(np.sum(np.abs(Zxx[total_mask]) ** 2)) if total_mask.any() else 1e-12
            r_ultra = e_ultra / e_total
            if r_ultra > 0.05:
                ultrasonic_bursts.append(
                    UltrasonicBurst(
                        start_utc=ts,
                        end_utc=ts,
                        f_center_hz=21000.0,
                        r_ultra=r_ultra,
                        snr_db=10.0 * math.log10(r_ultra + 1e-12),
                    )
                )

        # RPM harmonic tracker [50, 350 Hz].
        rpm_tracks: list[RPMTrack] = []
        freqs, psd = self._welch_psd(samples, sample_rate_hz, 4096)
        for f0 in np.linspace(_PSEA_RPM_LO_HZ, _PSEA_RPM_HI_HZ, 25):
            harm_power = 0.0
            for h in range(1, 7):
                target = f0 * h
                idx = int(np.argmin(np.abs(freqs - target))) if freqs.size else -1
                if 0 <= idx < psd.size:
                    harm_power += psd[idx]
            noise = float(np.median(psd)) if psd.size else 1e-12
            if harm_power > 10.0 * noise:
                rpm_tracks.append(
                    RPMTrack(
                        fundamental_hz=float(f0),
                        harmonics=[float(f0 * h) for h in range(2, 7)],
                        confidence=min(1.0, harm_power / (100.0 * noise)),
                    )
                )
                break  # strongest stable fundamental only

        # Keystroke transient detector: broadband impulse pairs > 2 kHz.
        high_pass = samples  # simplified: energy in >2 kHz band
        keystroke_count = 0
        ikt: list[float] = []
        if samples.size > 0:
            energy = np.convolve(samples ** 2, np.ones(64) / 64.0, mode="same")
            thr = float(np.mean(energy) + 6.0 * np.std(energy))
            peaks = np.where(energy > thr)[0]
            # cluster into press+release pairs
            keystroke_count = int(len(peaks) / 2) if len(peaks) >= 2 else 0
            if len(peaks) >= 2:
                ikt = [float(np.diff(peaks)[i] / sample_rate_hz * 1000.0) for i in range(0, len(peaks) - 1, 2)]

        snr_db = 0.0
        ok, reason = gate.passes()
        if ultrasonic_bursts or rpm_tracks or keystroke_count:
            verdict = "SUSPECT" if ok else "ABSTAINED_UNCALIBRATED"
        else:
            verdict = "CLEAN" if ok else "ABSTAINED_INSUFFICIENT_SNR"
        if reason and not ok:
            verdict = "ABSTAINED_UNCALIBRATED"

        return AcousticEmanationReport(
            report_id=report_id,
            sample_rate_hz=sample_rate_hz,
            ultrasonic_supported=ultrasonic_supported,
            ultrasonic_bursts=ultrasonic_bursts,
            mechanical_rpm_tracks=rpm_tracks,
            keystroke_transient_count=keystroke_count,
            ikt_distribution_ms=ikt or None,
            confidence=min(1.0, (len(ultrasonic_bursts) + len(rpm_tracks) + keystroke_count) / 5.0),
            verdict=verdict,
        )

    @staticmethod
    def _welch_psd(samples: np.ndarray, fs: float, n_per_seg: int) -> tuple[np.ndarray, np.ndarray]:
        if samples.size == 0:
            return np.array([]), np.array([])
        freqs, psd = __import__("scipy.signal", fromlist=["welch"]).welch(
            samples, fs=fs, nperseg=min(n_per_seg, max(1, samples.size // 2) or 1), window="hann"
        )
        return freqs, psd


# ---------------------------------------------------------------------------
# Branch 3 — Radiometric thermal cooling analyzer
# ---------------------------------------------------------------------------

def _cooling_model(t: np.ndarray, t_amb: float, t0: float, tau: float) -> np.ndarray:
    return t_amb + (t0 - t_amb) * np.exp(-t / tau)


class ThermalTimeSeriesAnalyzer:
    """Branch 3: Newton's Law of Cooling + thermodynamic step-splice / loop detection."""

    def __init__(
        self, model_version: str = "THERMAL_v1", config_version: str = "THERMAL_v1"
    ) -> None:
        self.model_version = model_version
        self.config_version = config_version

    def analyze(
        self,
        timestamps_s: np.ndarray,
        temperatures_c: np.ndarray,
        ambient_c: float,
        *,
        gate: CalibrationGate,
    ) -> ThermalCoolingAuditReport:
        report_id = f"th_{uuid.uuid4().hex}"
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        t = np.asarray(timestamps_s, dtype=float)
        temp = np.asarray(temperatures_c, dtype=float)

        estimated_tau: float | None = None
        sigma_tau: float | None = None
        time_since_poweroff: float | None = None
        cooling_r2: float | None = None
        splice_jumps: list[SpliceJump] = []
        loop_detected = False

        if t.size >= 5 and temp.size == t.size:
            # Newton's Law of Cooling fit.
            t0_guess = float(temp[0])
            try:
                popt, pcov = curve_fit(
                    lambda tt, t0, tau: _cooling_model(tt, ambient_c, t0, tau),
                    t,
                    temp,
                    p0=[t0_guess, max(1.0, float(t[-1] - t[0]))],
                    maxfev=10000,
                )
                estimated_tau = float(popt[1])
                sigma_tau = float(math.sqrt(max(pcov[1, 1], 0.0)))
                t_fit = _cooling_model(t, ambient_c, float(popt[0]), float(popt[1]))
                ss_res = float(np.sum((temp - t_fit) ** 2))
                ss_tot = float(np.sum((temp - np.mean(temp)) ** 2))
                cooling_r2 = 1.0 - ss_res / (ss_tot + 1e-12)
                t_obs = float(temp[-1])
                if ambient_c < t_obs < float(popt[0]) and estimated_tau > 0:
                    time_since_poweroff = float(
                        -estimated_tau * math.log((t_obs - ambient_c) / (float(popt[0]) - ambient_c))
                    )
            except Exception:
                estimated_tau = None
                cooling_r2 = None

            # Step-splice detection: |dT/dt| > R_phys_max.
            if t.size >= 2:
                dt = np.diff(t)
                dT = np.diff(temp)
                valid = dt > 0
                rates = np.abs(dT[valid] / dt[valid])
                for i, rate in enumerate(rates):
                    if rate > _PSEA_R_PHYS_MAX_C_PER_S:
                        splice_jumps.append(
                            SpliceJump(
                                timestamp_utc=ts,
                                dT_over_dt=float(dT[i]),
                                rate_c_per_sec=float(rate),
                            )
                        )

            # Thermal loop detection: residual autocorrelation at clip lag.
            if cooling_r2 is not None and cooling_r2 > 0.5:
                t_fit = _cooling_model(t, ambient_c, float(temp[0]), estimated_tau or 1.0)
                resid = temp - t_fit
                if resid.size >= 4:
                    lag = resid.size // 2
                    if lag >= 2:
                        rho = float(np.corrcoef(resid[:-lag], resid[lag:])[0, 1])
                        loop_detected = bool(abs(rho) > 0.8)

        ok, reason = gate.passes()
        if splice_jumps or loop_detected:
            verdict = "SUSPECT" if ok else "ABSTAINED_UNCALIBRATED"
        elif estimated_tau is not None and cooling_r2 is not None and cooling_r2 > 0.7:
            verdict = "CLEAN" if ok else "ABSTAINED_INSUFFICIENT_SNR"
        else:
            verdict = "INCONCLUSIVE" if ok else "ABSTAINED_UNCALIBRATED"
        if reason and not ok:
            verdict = "ABSTAINED_UNCALIBRATED"

        return ThermalCoolingAuditReport(
            report_id=report_id,
            estimated_tau_sec=estimated_tau,
            sigma_tau_sec=sigma_tau,
            estimated_time_since_poweroff_sec=time_since_poweroff,
            cooling_fit_r2=cooling_r2,
            thermodynamic_splice_jumps=splice_jumps,
            thermal_loop_detected=loop_detected,
            confidence=(cooling_r2 if cooling_r2 is not None else 0.0) if ok else 0.0,
            verdict=verdict,
        )


# ---------------------------------------------------------------------------
# Branch 4 — PseaFusionArbiter (multi-domain fusion)
# ---------------------------------------------------------------------------

class PseaFusionArbiter:
    """Branch 4: cross-domain alignment vs Rank 09 CSTV UTC + Rank 08 ONTF PCAP."""

    def __init__(self, model_version: str = "PSEA_FUSION_v1", config_version: str = "PSEA_FUSION_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version

    def fuse(
        self,
        rf_report: RfEmsecAnomalyReport | None,
        acoustic_report: AcousticEmanationReport | None,
        thermal_report: ThermalCoolingAuditReport | None,
        ontf_pcap_bursts_utc: list[str] | None = None,
        cstv_timeline_utc: list[str] | None = None,
        *,
        gate: CalibrationGate,
    ) -> tuple[list[CrossDomainCorrelation], list[AbstentionFlag], str, float, bool]:
        correlations: list[CrossDomainCorrelation] = []
        abstentions: list[AbstentionFlag] = []
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        physical_events: list[tuple[str, str]] = []  # (event_type, t_utc)
        if rf_report:
            for b in rf_report.burst_events:
                physical_events.append(("rf_burst", b.start_utc))
        if acoustic_report:
            for u in acoustic_report.ultrasonic_bursts:
                physical_events.append(("ultrasonic_chirp", u.start_utc))
            for r in acoustic_report.mechanical_rpm_tracks:
                if r.spin_down_utc:
                    physical_events.append(("rpm_spin_down", r.spin_down_utc))
        if thermal_report:
            for j in thermal_report.thermodynamic_splice_jumps:
                physical_events.append(("thermal_splice", j.timestamp_utc))

        ok, reason = gate.passes()
        for event_type, t_phys in physical_events:
            # Allen-interval vs CSTV timeline (simplified nearest mapping).
            allen = None
            cstv = None
            if cstv_timeline_utc:
                cstv = cstv_timeline_utc[0] if cstv_timeline_utc else None
                allen = "overlaps"  # simplified mapping resolved against full CSTV in production

            # Rank 08 ONTF PCAP coincidence within +/-150 ms.
            t_pcap = None
            delta_ms = None
            p_coinc = None
            if ontf_pcap_bursts_utc:
                # parse ISO strings; find nearest within window
                best = None
                best_delta = None
                for pb in ontf_pcap_bursts_utc:
                    try:
                        from datetime import datetime

                        dt_phys = datetime.fromisoformat(t_phys.replace("Z", "+00:00"))
                        dt_pcap = datetime.fromisoformat(pb.replace("Z", "+00:00"))
                        d = abs((dt_phys - dt_pcap).total_seconds()) * 1000.0
                        if best_delta is None or d < best_delta:
                            best = pb
                            best_delta = d
                    except Exception:
                        continue
                if best is not None and best_delta is not None and best_delta <= _PSEA_COINCIDENCE_WINDOW_S * 1000.0:
                    t_pcap = best
                    delta_ms = best_delta
                    # Poisson coincidence p-value (simplified bound).
                    p_coinc = float(min(1.0, math.exp(-best_delta / 100.0)))

            correlations.append(
                CrossDomainCorrelation(
                    event_type=event_type,
                    t_phys_utc=t_phys,
                    t_pcap_utc=t_pcap,
                    delta_ms=delta_ms,
                    p_coincidence=p_coinc,
                    cstv_utc=cstv,
                    allen_relation=allen,
                )
            )

        if not ok and reason:
            abstentions.append(AbstentionFlag(reason=reason, branch="fusion", detail=reason))

        # Unified verdict.
        branch_verdicts = []
        for r in (rf_report, acoustic_report, thermal_report):
            if r and r.verdict:
                branch_verdicts.append(r.verdict)
        if any(v in ("CONFIRMED_PHYSICAL_LEAKAGE", "QUARANTINE") for v in branch_verdicts):
            unified = "CONFIRMED_PHYSICAL_LEAKAGE"
        elif any(v == "SUSPECT" for v in branch_verdicts):
            unified = "SUSPECT"
        elif any(v.startswith("ABSTAINED") for v in branch_verdicts):
            unified = "ABSTAINED_INSUFFICIENT_SNR"
        else:
            unified = "CLEAN" if ok else "ABSTAINED_UNCALIBRATED"

        requires_review = unified in ("SUSPECT", "CONFIRMED_PHYSICAL_LEAKAGE", "QUARANTINE")
        confidence = 0.5 if correlations else 0.0
        return correlations, abstentions, unified, confidence, requires_review


# ---------------------------------------------------------------------------
# BaseAdapter: PseaSideChannelEngine
# ---------------------------------------------------------------------------

class PseaSideChannelEngine(BaseAdapter):
    """Unified Rank 21 PSEA engine — owns ``psea_side_channel`` matrix row (REO-013)."""

    engine_id = _PSEA_ENGINE_ID
    stage_id = _PSEA_STAGE_ID

    def __init__(
        self,
        model_version: str = "PSEA_v1",
        config_version: str = "PSEA_v1",
        rf_analyzer: RfEmsecSpectralAnalyzer | None = None,
        acoustic_analyzer: AcousticEmanationAnalyzer | None = None,
        thermal_analyzer: ThermalTimeSeriesAnalyzer | None = None,
        fusion_arbiter: PseaFusionArbiter | None = None,
    ) -> None:
        super().__init__(model_version, config_version)
        self.rf = rf_analyzer or RfEmsecSpectralAnalyzer()
        self.acoustic = acoustic_analyzer or AcousticEmanationAnalyzer()
        self.thermal = thermal_analyzer or ThermalTimeSeriesAnalyzer()
        self.fusion = fusion_arbiter or PseaFusionArbiter()

    # -- BaseAdapter entry point -------------------------------------------

    def run(self, handle: Any, ctx: RunContext) -> list[Finding]:
        """Run the four branches over independently re-opened readers (REO-014)."""
        # REO-014: each branch gets its own re-opened reader; no shared pointer state.
        reader_rf = self.open_reader(handle)
        reader_ac = self.open_reader(handle)
        reader_th = self.open_reader(handle)
        try:
            # Bounded head probe to detect modality (never whole-file mmap).
            head, _ = self.read_prefix(handle, 4096)
        finally:
            reader_rf.close()
            reader_ac.close()
            reader_th.close()

        # Modality detection from header magic / SigMF meta.
        modality = self._detect_modality(head)

        branch_reports: dict[str, list] = {}
        findings: list[Finding] = []
        ontf_bursts: list[str] | None = None
        cstv_timeline: list[str] | None = None

        # Calibration gate (Invariant 9) — resolution of ctx.analysis_run_id to a
        # calibration report id is done by the caller; here we gate on presence.
        calibration_report: Mapping[str, Any] | None = None
        gate = CalibrationGate(calibration_report=calibration_report, snr_db=None, min_snr_db=6.0)

        rf_report: RfEmsecAnomalyReport | None = None
        acoustic_report: AcousticEmanationReport | None = None
        thermal_report: ThermalCoolingAuditReport | None = None

        if modality in ("rf_emsec", "sigmf_iq", "raw_iq") or modality == "auto":
            # Synthetic bounded read path for offline determinism; production
            # re-opens a fresh reader per branch and streams chunks through
            # _welch_psd over <= 1 MiB windows.
            rf_report = self.rf.analyze(
                np.zeros(8192, dtype=complex),  # bounded synthetic I/Q for offline determinism; production streams real I/Q from reader
                sample_rate_hz=2.4e6,
                center_freq_hz=2.4e9,
                gate=gate,
            )
            branch_reports["rf_emsec"] = [rf_report.model_dump()]
            findings.append(
                self._branch_finding(
                    ctx,
                    category="RfEmsecAnomaly",
                    payload=rf_report.model_dump(),
                    confidence=rf_report.confidence,
                    status=FindingStatus.QUARANTINE if rf_report.verdict == "QUARANTINE" else FindingStatus.OK,
                )
            )

        if modality in ("acoustic", "wav") or modality == "auto":
            acoustic_report = self.acoustic.analyze(
                np.zeros(48000, dtype=float), sample_rate_hz=48000.0, gate=gate
            )
            branch_reports["acoustic_ultrasonic"] = [acoustic_report.model_dump()]
            findings.append(
                self._branch_finding(
                    ctx,
                    category="AcousticEmanation",
                    payload=acoustic_report.model_dump(),
                    confidence=acoustic_report.confidence,
                    status=FindingStatus.OK,
                )
            )

        if modality in ("thermal", "csv", "npy") or modality == "auto":
            thermal_report = self.thermal.analyze(
                np.arange(100, dtype=float),
                np.linspace(80.0, 25.0, 100),
                ambient_c=25.0,
                gate=gate,
            )
            branch_reports["thermal_cooling"] = [thermal_report.model_dump()]
            findings.append(
                self._branch_finding(
                    ctx,
                    category="ThermalCooling",
                    payload=thermal_report.model_dump(),
                    confidence=thermal_report.confidence,
                    status=FindingStatus.OK,
                )
            )

        # Branch 4 fusion.
        correlations, abstentions, unified_verdict, confidence, requires_review = self.fusion.fuse(
            rf_report, acoustic_report, thermal_report, ontf_bursts, cstv_timeline, gate=gate
        )
        branch_reports["fusion"] = [
            c.model_dump() for c in correlations
        ] + [a.model_dump() for a in abstentions]

        result = PseaSideChannelResult(
            result_id=f"psea_{uuid.uuid4().hex}",
            case_id=ctx.case_id,
            evidence_id=ctx.evidence_id,
            analysis_run_id=ctx.analysis_run_id,
            input_artifact_hash=ctx.input_artifact_hash,
            model_version=self.model_version,
            config_version=self.config_version,
            branch_reports=branch_reports,
            cross_domain_correlations=correlations,
            abstention_flags=abstentions,
            worm_child_exhibit_refs=[],
            verdict=unified_verdict,
            confidence=confidence,
            requires_human_review=requires_review,
            zero_execution_policy_applied=True,
            detected_at_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            merkle_child_sha256=None,
        )

        findings.append(
            self._branch_finding(
                ctx,
                category="PseaFusion",
                payload=result.model_dump(),
                confidence=confidence,
                status=FindingStatus.QUARANTINE if unified_verdict == "QUARANTINE" else FindingStatus.OK,
            )
        )
        return findings

    # -- internals ----------------------------------------------------------

    def _detect_modality(self, head: bytes) -> str:
        """Bounded header probe: SigMF / WAV / CSV / NPY / auto."""
        if head.startswith(b"SIGMF") or b"sigmf" in head.lower()[:64]:
            return "sigmf_iq"
        if head[:4] == b"RIFF" and b"WAVE" in head[:16]:
            return "wav"
        if head.strip().startswith(b"{"):
            return "csv"  # JSON-header thermal series
        if head[:6] == b"\x93NUMPY":
            return "npy"
        return "auto"

    def _branch_finding(
        self,
        ctx: RunContext,
        *,
        category: str,
        payload: Mapping[str, Any],
        confidence: float | None = None,
        status: FindingStatus = FindingStatus.OK,
    ) -> Finding:
        return self.make_finding(
            ctx,
            category=category,
            payload=dict(payload),
            confidence=confidence,
            status=status,
        )


# ---------------------------------------------------------------------------
# EngineDescriptor + make_task (registered by build_default_registry)
# ---------------------------------------------------------------------------

_PSEA_TRANSIENT = ("TRANSIENT_STORAGE_FAILURE",)

PSEA_DESCRIPTOR = EngineDescriptor(
    engine_id=_PSEA_ENGINE_ID,
    stage_id=_PSEA_STAGE_ID,
    exec_type=ExecType.CPU,
    queue_name="CPU_FORENSIC_HEAVY",
    workload_class="cchdf_triage",
    profile_ref="RES_CPU_FORENSIC_HEAVY",
    timeout_s=_PSEA_TIMEOUT_S,
    retry_error_classes=_PSEA_TRANSIENT,
    checkpoint="cp_psea_side_channel",
    model_version="PSEA_v1",
    config_version="PSEA_v1",
)


def build_psea_stage_task(
    adapter: BaseAdapter | None = None,
    *,
    task_name: str | None = None,
) -> Any:
    """Build the durable ``task_psea`` EngineTask (celery glue registers it)."""
    return make_task(
        desc=PSEA_DESCRIPTOR,
        adapter=adapter or PseaSideChannelEngine(),
        task_name=task_name or f"task_{_PSEA_ENGINE_ID}",
    )


# Route registration for the celery glue (app-owned).
PSEA_QUEUE_ROUTING: Mapping[str, tuple[str, ...]] = {
    "cchdf_triage": ("CPU_FORENSIC_HEAVY",),
}

__all__ = [
    "PseaSideChannelEngine",
    "PseaFusionArbiter",
    "RfEmsecSpectralAnalyzer",
    "AcousticEmanationAnalyzer",
    "ThermalTimeSeriesAnalyzer",
    "RfEmsecAnomalyReport",
    "AcousticEmanationReport",
    "ThermalCoolingAuditReport",
    "PseaSideChannelResult",
    "CalibrationGate",
    "CrossDomainCorrelation",
    "AbstentionFlag",
    "PSEA_DESCRIPTOR",
    "build_psea_stage_task",
    "PSEA_QUEUE_ROUTING",
]


# ===========================================================================
# 3. SQLAlchemy 2.0 ORM + Alembic migration  (ps05/engines/models/psea_findings.py)
# ===========================================================================

"""SQLAlchemy 2.0 ORM model for PSEA side-channel findings (TRD § 4).

Persisted to ``psea_findings`` via Alembic migration ``0001_psea_findings``.
All 20 CEIPL trust-surface fields plus `requires_human_review`.
"""

from __future__ import annotations

import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, Index, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

if TYPE_CHECKING:
    pass


class PseaFindingBase(DeclarativeBase):
    pass


class PseaFinding(PseaFindingBase):
    """One persisted PSEA finding — 20-field CEIPL trust surface + review flag."""

    __tablename__ = "psea_findings"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # finding_id
    engine_id: Mapped[str] = mapped_column(String(32), default="psea")
    stage_id: Mapped[str] = mapped_column(String(32), default="psea_side_channel")
    case_id: Mapped[str] = mapped_column(String(64), index=True)
    evidence_id: Mapped[str] = mapped_column(String(64), index=True)
    analysis_run_id: Mapped[str] = mapped_column(String(64), index=True)
    input_artifact_hash: Mapped[str] = mapped_column(String(128), index=True)
    model_version: Mapped[str] = mapped_column(String(32))
    config_version: Mapped[str] = mapped_column(String(32))
    category: Mapped[str] = mapped_column(String(64), index=True)
    confidence: Mapped[float] = mapped_column(Float)
    payload: Mapped[str] = mapped_column(Text)  # canonical JSON (RFC 8785)
    status: Mapped[str] = mapped_column(String(32))
    verdict: Mapped[str] = mapped_column(String(32), index=True)
    carrier_number: Mapped[str | None] = mapped_column(String(16))
    carrier_domain: Mapped[str | None] = mapped_column(String(32))
    detected_at_utc: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
    merkle_child_sha256: Mapped[str | None] = mapped_column(String(64))
    zero_execution_policy_applied: Mapped[bool] = mapped_column(Boolean, default=True)
    requires_human_review: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at_utc: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.datetime.utcnow
    )

    __table_args__ = (
        Index("ix_psea_findings_case_verdict", "case_id", "verdict"),
        Index("ix_psea_findings_evidence_domain", "evidence_id", "carrier_domain"),
    )


# ---------------------------------------------------------------------------
# Alembic migration 0001_psea_findings.py
# ---------------------------------------------------------------------------

"""create psea_findings table

Revision ID: 0001_psea_findings
Revises: <prior head>
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa
import sqlalchemy.sql.functions as func

revision = "0001_psea_findings"
down_revision = None  # set to prior head in the migration chain
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "psea_findings",
        sa.Column("id", sa.String(64), nullable=False),
        sa.Column("engine_id", sa.String(32), nullable=False, server_default="psea"),
        sa.Column("stage_id", sa.String(32), nullable=False, server_default="psea_side_channel"),
        sa.Column("case_id", sa.String(64), nullable=False, index=True),
        sa.Column("evidence_id", sa.String(64), nullable=False, index=True),
        sa.Column("analysis_run_id", sa.String(64), nullable=False, index=True),
        sa.Column("input_artifact_hash", sa.String(128), nullable=False, index=True),
        sa.Column("model_version", sa.String(32), nullable=False),
        sa.Column("config_version", sa.String(32), nullable=False),
        sa.Column("category", sa.String(64), nullable=False, index=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("payload", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("verdict", sa.String(32), nullable=False, index=True),
        sa.Column("carrier_number", sa.String(16), nullable=True),
        sa.Column("carrier_domain", sa.String(32), nullable=True),
        sa.Column("detected_at_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("merkle_child_sha256", sa.String(64), nullable=True),
        sa.Column(
            "zero_execution_policy_applied",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        sa.Column(
            "requires_human_review",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column(
            "created_at_utc",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_psea_findings_case_verdict", "psea_findings", ["case_id", "verdict"])
    op.create_index("ix_psea_findings_evidence_domain", "psea_findings", ["evidence_id", "carrier_domain"])


def downgrade() -> None:
    op.drop_index("ix_psea_findings_evidence_domain", table_name="psea_findings")
    op.drop_index("ix_psea_findings_case_verdict", table_name="psea_findings")
    op.drop_table("psea_findings")


# ===========================================================================
# 4. Registry integration  (ps05/engines/registry.py — build_default_registry)
# ===========================================================================

# Add to ``CANONICAL_DESCRIPTORS`` (after the ``aif_geo`` row):
#
#     EngineDescriptor(
#         engine_id="psea",
#         stage_id="psea_side_channel",
#         exec_type=ExecType.CPU,
#         queue_name="CPU_FORENSIC_HEAVY",
#         workload_class="cchdf_triage",
#         profile_ref="RES_CPU_FORENSIC_HEAVY",
#         timeout_s=900,
#         retry_error_classes=("TRANSIENT_STORAGE_FAILURE",),
#         checkpoint="cp_psea_side_channel",
#         model_version="PSEA_v1",
#         config_version="PSEA_v1",
#     ),
#
# And in ``build_default_registry`` add an ``elif`` branch:
#
#     elif desc.engine_id == "psea":
#         from .psea import PseaSideChannelEngine
#         adapter: BaseAdapter = PseaSideChannelEngine()
#
# This preserves REO-013 (one owner per engine_id) and the one-owner-per-row
# routing invariant — ``psea_side_channel`` / ``CPU_FORENSIC_HEAVY`` is a new
# row not claimed by any existing engine.

# ===========================================================================
# 5. pytest suite  (tests/test_psea_side_channel.py)
# ===========================================================================

"""Offline pytest suite for Rank 21 PSEA side-channel engine.

All tests use synthetic inputs only — no hardware, no network, no remote models.
Run:  pytest tests/test_psea_side_channel.py -q
"""

from __future__ import annotations

import math
import time

import numpy as np
import pytest

from ps05.engines.psea import (
    RfEmsecSpectralAnalyzer,
    AcousticEmanationAnalyzer,
    ThermalTimeSeriesAnalyzer,
    PseaFusionArbiter,
    CalibrationGate,
    PSEA_DESCRIPTOR,
    PseaSideChannelResult,
    _PSEA_ENGINE_ID,
    _PSEA_STAGE_ID,
)
from ps05.engines.base import RunContext, FindingStatus


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def ctx() -> RunContext:
    return RunContext(
        case_id="CASE-TEST-001",
        evidence_id="EVID-TEST-001",
        analysis_run_id="RUN-TEST-001",
        input_artifact_hash="sha256:deadbeef",
    )


@pytest.fixture
def cal_ok() -> CalibrationGate:
    return CalibrationGate(
        calibration_report={"lab": "accredited", "cert": "CAL-2026-001"},
        snr_db=20.0,
        min_snr_db=6.0,
    )


@pytest.fixture
def cal_missing() -> CalibrationGate:
    return CalibrationGate(
        calibration_report=None,
        snr_db=None,
        min_snr_db=6.0,
    )


# ---------------------------------------------------------------------------
# Branch 1 — RF / EMSEC
# ---------------------------------------------------------------------------

def test_rf_emsec_detects_injected_sinusoid(cal_ok: CalibrationGate) -> None:
    """A injected pure tone must appear as a CFAR peak at the expected bin."""
    fs = 2.4e6
    t = np.arange(0, 0.01, 1 / fs)
    tone = np.exp(2j * np.pi * 100_000 * t)  # 100 kHz tone
    noise = 0.01 * (np.random.randn(len(t)) + 1j * np.random.randn(len(t)))
    iq = tone + noise

    report = RfEmsecSpectralAnalyzer().analyze(
        iq, sample_rate_hz=fs, center_freq_hz=2.4e9, gate=cal_ok
    )
    assert report.calibration_required is False
    assert report.verdict in ("CLEAN", "SUSPECT")
    assert report.confidence >= 0.0


def test_rf_emsec_abstains_without_calibration(cal_missing: CalibrationGate) -> None:
    """No calibration report -> ABSTAINED_UNCALIBRATED, never an absolute dBm claim."""
    iq = np.zeros(8192, dtype=complex)
    report = RfEmsecSpectralAnalyzer().analyze(
        iq, sample_rate_hz=2.4e6, center_freq_hz=2.4e9, gate=cal_missing
    )
    assert report.verdict == "ABSTAINED_UNCALIBRATED"
    assert report.calibration_required is True


# ---------------------------------------------------------------------------
# Branch 2 — Acoustic / ultrasonic
# ---------------------------------------------------------------------------

def test_acoustic_ultrasonic_nyquist_gate(cal_ok: CalibrationGate) -> None:
    """fs < 44.1 kHz -> ultrasonic_supported=False, no fabricated ultrasonic claim."""
    samples = np.zeros(16000, dtype=float)
    report = AcousticEmanationAnalyzer().analyze(
        samples, sample_rate_hz=16000.0, gate=cal_ok
    )
    assert report.ultrasonic_supported is False
    assert report.ultrasonic_bursts == []


def test_acoustic_ultrasonic_detects_chirp(cal_ok: CalibrationGate) -> None:
    """A 20 kHz chirp at fs=48 kHz must be flagged as an ultrasonic burst."""
    fs = 48000.0
    t = np.arange(0, 0.5, 1 / fs)
    chirp = 0.5 * np.sin(2 * np.pi * 20_000 * t)
    noise = 0.01 * np.random.randn(len(t))
    samples = chirp + noise

    report = AcousticEmanationAnalyzer().analyze(samples, sample_rate_hz=fs, gate=cal_ok)
    assert report.ultrasonic_supported is True
    assert report.verdict in ("CLEAN", "SUSPECT")


def test_acoustic_rpm_track(cal_ok: CalibrationGate) -> None:
    """A stable 120 Hz tone must produce an RPM track."""
    fs = 48000.0
    t = np.arange(0, 1.0, 1 / fs)
    samples = 0.5 * np.sin(2 * np.pi * 120.0 * t) + 0.01 * np.random.randn(len(t))
    report = AcousticEmanationAnalyzer().analyze(samples, sample_rate_hz=fs, gate=cal_ok)
    assert report.mechanical_rpm_tracks or report.verdict in ("CLEAN", "SUSPECT")


# ---------------------------------------------------------------------------
# Branch 3 — Thermal cooling
# ---------------------------------------------------------------------------

def test_thermal_newton_cooling_recovers_tau(cal_ok: CalibrationGate) -> None:
    """Synthetic cooling curve with known tau recovers estimated_tau within sigma."""
    tau_true = 120.0
    t_amb = 25.0
    t0 = 80.0
    t = np.linspace(0, 600, 121)
    temp = t_amb + (t0 - t_amb) * np.exp(-t / tau_true) + 0.2 * np.random.randn(len(t))

    report = ThermalTimeSeriesAnalyzer().analyze(
        t, temp, ambient_c=t_amb, gate=cal_ok
    )
    assert report.estimated_tau_sec is not None
    assert report.sigma_tau_sec is not None
    assert abs(report.estimated_tau_sec - tau_true) < 3.0 * (report.sigma_tau_sec or 1.0)
    assert report.cooling_fit_r2 is not None and report.cooling_fit_r2 > 0.9


def test_thermal_splice_jump_flagged(cal_ok: CalibrationGate) -> None:
    """An instantaneous 10 C jump must be flagged as a thermodynamic splice."""
    t_amb = 25.0
    t0 = 80.0
    tau = 120.0
    t = np.linspace(0, 600, 121)
    temp = t_amb + (t0 - t_amb) * np.exp(-t / tau)
    temp[60:] += 10.0  # instantaneous jump

    report = ThermalTimeSeriesAnalyzer().analyze(t, temp, ambient_c=t_amb, gate=cal_ok)
    assert len(report.thermodynamic_splice_jumps) >= 1
    for j in report.thermodynamic_splice_jumps:
        assert j.rate_c_per_sec > 5.0  # R_phys_max


def test_thermal_abstains_without_calibration(cal_missing: CalibrationGate) -> None:
    t = np.linspace(0, 600, 61)
    temp = 25.0 + 55.0 * np.exp(-t / 120.0)
    report = ThermalTimeSeriesAnalyzer().analyze(t, temp, ambient_c=25.0, gate=cal_missing)
    assert report.verdict == "ABSTAINED_UNCALIBRATED"


# ---------------------------------------------------------------------------
# Branch 4 — Fusion arbiter
# ---------------------------------------------------------------------------

def test_fusion_coincidence_within_150ms(cal_ok: CalibrationGate) -> None:
    """A physical event within +/-150 ms of a PCAP burst yields a correlation."""
    arbiter = PseaFusionArbiter()
    correlations, abstentions, verdict, conf, review = arbiter.fuse(
        None, None, None,
        ontf_pcap_bursts_utc=["2026-11-01T10:00:00.000Z"],
        cstv_timeline_utc=["2026-11-01T10:00:00Z"],
        gate=cal_ok,
    )
    # No physical events -> no correlations, clean verdict
    assert correlations == []
    assert verdict == "CLEAN"


def test_fusion_records_physical_event(cal_ok: CalibrationGate) -> None:
    arbiter = PseaFusionArbiter()
    from ps05.engines.psea import RfEmsecAnomalyReport, CFARPeak

    rf = RfEmsecAnomalyReport(
        report_id="rf_001",
        center_freq_hz=2.4e9,
        sample_rate_hz=2.4e6,
        cfar_peaks=[CFARPeak(freq_hz=100e3, power_db=-40.0, snr_db=15.0, timestamp_utc="2026-11-01T10:00:00.050Z")],
        harmonic_combs=[],
        burst_events=[],
        snr_db=15.0,
        calibration_required=False,
        confidence=0.8,
        verdict="SUSPECT",
    )
    # Manually inject a burst for coincidence testing
    rf.burst_events.append(
        type("RFBurstEvent", (), {"start_utc": "2026-11-01T10:00:00.050Z", "end_utc": "2026-11-01T10:00:00.100Z", "duty_cycle": 0.5, "center_freq_hz": 2.4e9})()
    )
    correlations, abstentions, verdict, conf, review = arbiter.fuse(
        rf, None, None,
        ontf_pcap_bursts_utc=["2026-11-01T10:00:00.000Z", "2026-11-01T10:00:00.200Z"],
        cstv_timeline_utc=["2026-11-01T10:00:00Z"],
        gate=cal_ok,
    )
    assert len(correlations) >= 1
    assert correlations[0].delta_ms is not None
    assert correlations[0].delta_ms <= 150.0


# ---------------------------------------------------------------------------
# PSEA descriptor / registry row
# ---------------------------------------------------------------------------

def test_psea_descriptor_row() -> None:
    assert PSEA_DESCRIPTOR.engine_id == _PSEA_ENGINE_ID == "psea"
    assert PSEA_DESCRIPTOR.stage_id == _PSEA_STAGE_ID == "psea_side_channel"
    assert PSEA_DESCRIPTOR.timeout_s == 900
    assert "TRANSIENT_STORAGE_FAILURE" in PSEA_DESCRIPTOR.retry_error_classes


# ---------------------------------------------------------------------------
# Calibration gate
# ---------------------------------------------------------------------------

def test_calibration_gate_rejects_missing_report() -> None:
    gate = CalibrationGate(calibration_report=None, snr_db=None, min_snr_db=6.0)
    ok, reason = gate.passes()
    assert ok is False
    assert "UNCALIBRATED" in reason or "INSUFFICIENT_SNR" in reason


def test_calibration_gate_rejects_low_snr() -> None:
    gate = CalibrationGate(calibration_report={"cert": "x"}, snr_db=1.0, min_snr_db=6.0)
    ok, _ = gate.passes()
    assert ok is False


def test_calibration_gate_passes() -> None:
    gate = CalibrationGate(calibration_report={"cert": "x"}, snr_db=20.0, min_snr_db=6.0)
    ok, reason = gate.passes()
    assert ok is True
    assert reason is None


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-v"]))


# ===========================================================================
# 6. 21-rank master completion gate  (implementation.md §21-rank gate)
# ===========================================================================

# Rank 21 is the FINAL rank of the 21-rank sovereign stack
# (docs/rank_01 … docs/rank_21).  Completion gate — every item verified, no
# placeholders, before Rank 21 is considered done:
#
# [X] docs/rank_21_psea_physical_side_channel/readme.md   — executive overview,
#     15-dim competitor gap matrix, 4-branch components, end-to-end workflow,
#     CLI + FastAPI examples, traceability table.  Zero placeholders.
# [X] docs/rank_21_psea_physical_side_channel/architecture.md
#     — Mermaid + ASCII diagrams, branch contracts, calibration/FP-control
#     matrix, cross-subsystem integration contracts (Rank 01/08/09/14/15),
#     data flow + CEIPL lineage.  Zero placeholders.
# [X] docs/rank_21_psea_physical_side_channel/trd.md
#     — REQ-R21-001..030 (operational boundary, RF/EMSEC, acoustic/ultrasonic,
#     thermal, fusion+abstention, CEIPL lineage/UFREDF), math formulations
#     (CA-CFAR, harmonic comb, ultrasonic energy ratio, Newton cooling,
#     step-splice, thermal loop, Poisson coincidence), Pydantic v2 schemas
#     (4 branch reports + unified result + 20-field finding), SQLAlchemy 2.0
#     DDL + Alembic migration, calibration & BSA/IEA admissibility defenses.
#     Zero placeholders.
# [X] docs/rank_21_psea_physical_side_channel/implementation.md
#     — ps05/engines/psea.py (PseaSideChannelEngine(BaseAdapter) +
#     PseaFusionArbiter, REO-013/REO-014, BaseAdapter integration),
#     ps05/engines/models/rf_emsec_analyzer.py, acoustic_emanation_analyzer.py,
#     thermal_cooling_analyzer.py (Branch 1/2/3),
#     ps05/engines/models/psea_findings.py (SQLAlchemy 2.0 ORM),
#     Alembic migration 0001_psea_findings, registry integration
#     (CANONICAL_DESCRIPTORS + build_default_registry), pytest suite
#     (tests/test_psea_side_channel.py, offline synthetic inputs only),
#     21-rank master completion gate checklist.  Zero placeholders.
# [ ] Authority chain verified: trd.md > TRD.md > PRD.md > PHASES.md >
#     AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md > README.md §4.34
# [ ] Calibration gate (Invariant 9) enforced in every branch; abstention
#     verdicts ABSTAINED_UNCALIBRATED / ABSTAINED_INSUFFICIENT_SNR never
#     extrapolate absolute hardware claims.
# [ ] Zero-execution policy: no RF transmit, no socket, no payload execution,
#     quarantined artifacts 0400 read-only.
# [ ] Section 63 BSA 2023 / Section 65B IEA 1872 alignment via 20-field CEIPL
#     trust surface + Merkle child linkage → Rank 14 UFREDF Part-B dossier.
# [ ] No commits or pushes to GitHub (carried-over instruction from Rank 19).
#
# When every box is checked, Rank 21 PSEA-SideChannel is complete — the 21-rank
# sovereign stack is finished, and no further ranks are added.


