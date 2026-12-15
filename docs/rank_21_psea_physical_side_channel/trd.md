# Rank 21 — PSEA Physical Side-Channel & Emissions Analysis: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF) — Specialist PSEA Adapter (CCHDF-A8)  
**Rank:** 21 | **Status:** Complete specification — zero placeholders — FINAL RANK of the 21-rank sovereign stack  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > `AI_INSTRUCTIONS.md` > `PRODUCT_BRIEF.md` > `README.md` §4.34  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA) 2023; Section 65B Indian Evidence Act (IEA) 1872; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `numpy` + `scipy` + `pydantic` + `sqlalchemy` only; no neural weights, no Rank 15 dependency

---

## 1. Requirements (REQ-R21-001 .. REQ-R21-030)

### 1.1 Operational Boundary & Air-Gap (REQ-R21-001 .. 005)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R21-001 | The `psea` engine shall operate 100% offline: zero network egress, zero socket calls, no remote model fetch, no live wireless hardware contact. | Air-gap self-test asserts no outbound socket / HTTP; engine modules import only stdlib + `numpy` + `scipy` + `pydantic`. |
| REQ-R21-002 | The engine shall be read-only over original exhibit bytes: never modify, transcode, or overwrite seized exhibits (AGENTS.md Invariant 4). | All file opens use `"rb"`; no write path to exhibit directories; `IntegrityFailure` on any attempted mutation. |
| REQ-R21-003 | Pre-decode dual-hash gate (SHA-256 + SHA3-512) over exhibit bytes; hash mismatch → permanent halt, QUARANTINE, never retried (AGENTS.md Invariant 6). | `CEIPLDualHashGate.verify()` raises `IntegrityFailure` on mismatch; engine aborts before any branch analysis. |
| REQ-R21-004 | Bounded streaming memory: chunked FFT/windowed reads, ≤ 1.5 GB RAM, no whole-file mmap of telemetry exhibits. | Memory profiler assertion on max exhibit size; `chunk_size` parameter bounded. |
| REQ-R21-005 | Zero-execution policy: recovered signals/payloads stored `0400` read-only, never executed, never transmitted as RF (§4.34.4 Invariant 5). | Quarantine directory mode `0o400`; no `subprocess`/`os.system`/`eval` over recovered bytes. |

### 1.2 Branch 1 — RF / EMSEC / TEMPEST (REQ-R21-006 .. 010)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R21-006 | Ingest SigMF (`.sigmf-meta` + `.sigmf-data`) and raw `complex64`/`uint8` SDR I/Q captures; validate center frequency and sample rate from SigMF meta. | Parser round-trip on sample SigMF; rejects malformed meta with `SigMFParseError`. |
| REQ-R21-007 | Compute Welch Power Spectral Density with Hann / Blackman-Harris windowing on overlapping complex FFT segments. | Unit test: known sinusoid injection yields peak at expected bin; window normalization verified. |
| REQ-R21-008 | Cell-Averaging CFAR adaptive thresholding with guard cells and training cells on both sides of the cell under test. | CFAR false-alarm rate matches `P_fa` on synthetic Gaussian noise (Monte Carlo). |
| REQ-R21-009 | Harmonic comb scoring to distinguish periodic EMSEC clock leakage (e.g., 60/75 Hz raster, CPU/SMPS harmonics) from thermal Gaussian noise. | Comb-ratio threshold separates injected comb signal from noise floor in unit test. |
| REQ-R21-010 | Report SNR in relative dB unless an accredited lab calibration certificate is attached; absolute dBm claims require calibration (Invariant 9). | `snr_db` field populated; `calibration_required` flag set when no calibration report present. |

### 1.3 Branch 2 — Acoustic / Ultrasonic / Mechanical (REQ-R21-011 .. 015)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R21-011 | Nyquist gate: sample rate < 44.1 kHz → `ultrasonic_supported = False`, graceful abstention on 18–24 kHz ultrasonic scan (no fabricated claim on 16 kHz Rank 05 speech files). | 16 kHz input produces `ultrasonic_supported=False` and skips ultrasonic branch; 48 kHz input proceeds. |
| REQ-R21-012 | Ultrasonic side-channel beacon detection: high-Q bandpass on [18 kHz, 24 kHz] + STFT energy envelope; `R_ultra = E_ultrasonic / E_total_bandpass`. | Synthetic 20 kHz chirp injected into noise yields `R_ultra` above threshold; clean audio below threshold. |
| REQ-R21-013 | Mechanical RPM harmonic tracker: fundamental `f_rpm` in [50, 350] Hz + harmonics 2f..6f; spin-up/spin-down edge localization. | Synthetic 120 Hz fan tone yields RPM track; silence yields none. |
| REQ-R21-014 | Keystroke acoustic transient detector: broadband impulse-pair isolation (press + release) + inter-keystroke timing (IKT) distribution. | Synthetic key-click pairs yield transient count; broadband pink noise yields zero. |
| REQ-R21-015 | Music / speech harmonics must not be mistaken for ultrasonic beacons: sustained STFT energy envelope required; single-tap rejection. | Speech spectrogram in 18–24 kHz band does not trigger `UltrasonicBeacon` finding. |

### 1.4 Branch 3 — Radiometric Thermal (REQ-R21-016 .. 020)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R21-016 | Newton's Law of Cooling regression: `T(t) = T_amb + (T_0 - T_amb) * exp(-t / tau)` via non-linear least-squares (`scipy.optimize.curve_fit`). | Synthetic cooling curve with known `tau` recovers `estimated_tau_sec` within `sigma_tau`. |
| REQ-R21-017 | Estimate time-since-power-off: `t_elapsed = -tau * ln((T_obs - T_amb) / (T_0 - T_amb))` with uncertainty propagated from fit covariance. | Known `t_elapsed` synthetic input recovers estimate within reported bounds. |
| REQ-R21-018 | Report cooling-fit `R^2` and `tau ± sigma_tau` uncertainty bounds; low-R² fits flagged `INCONCLUSIVE`. | Poor-fit synthetic data yields `cooling_fit_r2` below gate threshold and `INCONCLUSIVE` verdict. |
| REQ-R21-019 | Thermodynamic step-splice detector: flag jump when `|Delta T / Delta t| > R_phys_max` (physically impossible instantaneous change). | Injected step jump flagged; smooth cooling curve yields no jump finding. |
| REQ-R21-020 | Thermal loop detector: cross-correlate cooling-noise cycles; identical repeating cycle => looped/duplicated segment flagged. | Duplicated thermal segment yields `thermal_loop_detected = True`; natural curve yields `False`. |

### 1.5 Branch 4 — Multi-Domain Fusion & Abstention (REQ-R21-021 .. 025)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R21-021 | Align RF bursts, ultrasonic chirps, motor spin-down events, and thermal anomalies onto the Rank 09 CSTV 17-source UTC timeline using Allen-interval relations. | Synthetic events map to timeline; Allen relation labels correct. |
| REQ-R21-022 | Cross-correlate physical events with Rank 08 ONTF PCAP bursts: `|t_physical - t_pcap| <= 150 ms` coincidence window; Poisson coincidence test p-value. | Aligned burst pair yields coincidence; offset > 150 ms yields none. |
| REQ-R21-023 | Calibration & SNR abstention gate: missing calibration report or sub-threshold SNR → `ABSTAINED_UNCALIBRATED` / `ABSTAINED_INSUFFICIENT_SNR`, never extrapolated hardware claim. | Uncalibrated input yields abstention verdict with reason; no absolute dBm emitted. |
| REQ-R21-024 | Verdict enum: `{CLEAN, SUSPECT, CONFIRMED_PHYSICAL_LEAKAGE, INCONCLUSIVE, QUARANTINE, ABSTAINED_UNCALIBRATED, ABSTAINED_INSUFFICIENT_SNR}`; `REQUIRES_HUMAN_REVIEW` for `SUSPECT` / `CONFIRMED_PHYSICAL_LEAKAGE` / `QUARANTINE`. | State machine unit test covers all transitions. |
| REQ-R21-025 | Detection ≠ intent: engine records physical anomalies only; no claim of who created/transmitted the signature; no decoded-plaintext claim (§4.34.4 Invariant 3). | Finding schema has no `intent` or `decoded_plaintext` fields; docstring states separation principle. |

### 1.6 CEIPL Lineage & UFREDF Handoff (REQ-R21-026 .. 030)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R21-026 | Every finding carries the 20-field CEIPL trust surface: `finding_id`, `engine_id` (`psea`), `stage_id` (`psea_side_channel`), `case_id`, `evidence_id`, `analysis_run_id`, `input_artifact_hash`, `model_version`, `config_version`, `category`, `confidence`, `payload`, `status`, `verdict`, `carrier_number`, `carrier_domain`, `detected_at_utc`, `merkle_child_sha256`, `zero_execution_policy_applied`. | Schema unit test asserts all 20 fields present and typed. |
| REQ-R21-027 | WORM-hashed spectrograms and cooling-curve fits sealed as Rank 01 CEIPL child exhibits; `merkle_child_sha256` links child to parent artifact. | Child exhibit write returns SHA-256; finding references it. |
| REQ-R21-028 | Normalized `ConcealmentFinding` records emitted to Rank 14 `UFREDF` Archify for Section 63 BSA Part-B dossier inclusion. | Finding record serializes to Rank 14-compatible JSON IR. |
| REQ-R21-029 | All findings persisted to SQLAlchemy 2.0 `psea_findings` table via Alembic migration; `analysis_run_id` indexes custody-run linkage. | Migration upgrade/downgrade round-trip; ORM insert/query test passes. |
| REQ-R21-030 | Prompt-injection defense: untrusted extracted signal metadata never becomes LLM system instructions (§4.34.4 Invariant 7-adjacent). | Finding payloads treated as data; no template interpolation into system prompts. |

---

## 2. Mathematical Formulations

### 2.1 Cell-Averaging CFAR (CA-CFAR) — RF / EMSEC branch

For cell under test at index `k` with power `P(k)`:

- Training cells: `N_train` cells on both sides of `k`, excluding guard cells.
- Guard cells: `N_guard` cells immediately adjacent to `k` to prevent target signal leakage into noise estimate.
- Average noise power:
  ```
  P_noise(k) = (1 / N_train) * sum_{m in training_cells(k)} P(m)
  ```
- Threshold scaling factor for desired false-alarm probability `P_fa`:
  ```
  alpha = N_train * (P_fa^(-1 / N_train) - 1)
  ```
- Detection threshold:
  ```
  T_CFAR(k) = alpha * P_noise(k)
  ```
- Peak flagged when:
  ```
  P(k) > T_CFAR(k)
  ```
- SNR reported in relative dB:
  ```
  snr_db = 10 * log10(P(k) / P_noise(k))
  ```
  Absolute dBm only when a calibration report maps relative power to calibrated input power (Invariant 9).

### 2.2 Harmonic Comb Scoring — EMSEC clock leakage

Given PSD peaks at frequencies `f_i` and candidate fundamental `f0`:

```
comb_ratio(f0) = sum_{k=1..K} P[k * f0] / sum_{bins not near k*f0} P[bin]
```

A comb is scored as EMSEC clock leakage when `comb_ratio` exceeds the adaptive threshold derived from local noise-floor bins, and the peak spacing is uniform within tolerance. Thermal Gaussian noise yields a flat comb ratio near baseline.

### 2.3 Ultrasonic Side-Channel Energy Ratio — Acoustic branch

After high-Q bandpass on [18 kHz, 24 kHz]:

```
R_ultra = E_ultrasonic_band / E_total_bandpass
```

where `E_ultrasonic_band` is the integrated STFT energy in [18 kHz, 24 kHz] and `E_total_bandpass` is the integrated energy over the full analysis band. A burst is flagged when `R_ultra > R_ultra_threshold` sustained over `N_frames` consecutive STFT frames. Nyquist gate: `sample_rate_hz < 44.1 kHz` → `ultrasonic_supported = False`, scan skipped.

### 2.4 Mechanical RPM Harmonic Tracking — Acoustic branch

For candidate fundamental `f_rpm` in [50, 350] Hz, track harmonics `h * f_rpm` for `h in {1..6}`:

```
rpm_score(f_rpm) = sum_{h=1..6} P[h * f_rpm] / P_noise_band
```

A stable mechanical rotation track is reported when `rpm_score` exceeds threshold and the fundamental frequency drifts within physical motor bounds over the observation window. Spin-up/spin-down edges localized by derivative of `f_rpm(t)`.

### 2.5 Newton's Law of Cooling — Thermal branch

Cooling model:
```
T(t) = T_amb + (T_0 - T_amb) * exp(-t / tau)
```

Fitted by non-linear least-squares (`scipy.optimize.curve_fit`) over observed samples `(t_i, T_i)`, returning `estimated_tau_sec` with covariance-derived `sigma_tau_sec` and cooling-fit `R^2`.

Time-since-power-off estimate from observed temperature `T_obs`:
```
t_elapsed = -tau * ln((T_obs - T_amb) / (T_0 - T_amb))
```
Valid only when `T_amb < T_obs < T_0`; otherwise `INCONCLUSIVE`. Uncertainty propagated from fit covariance via first-order error propagation.

### 2.6 Thermodynamic Step-Splice Detection

For adjacent samples `(t_i, T_i)`, `(t_{i+1}, T_{i+1})`:

```
rate_i = |T_{i+1} - T_i| / |t_{i+1} - t_i|
```

A splice jump is flagged when `rate_i > R_phys_max`, where `R_phys_max` is the maximum physically plausible temperature change rate for the sensor (calibration-dependent). Natural cooling yields smooth rates below `R_phys_max`.

### 2.7 Thermal Loop Detection

Cross-correlation of the cooling-noise residual `r(t) = T(t) - T_fit(t)` against itself at lag `L`:

```
rho(L) = sum_t r(t) * r(t + L) / sqrt(sum_t r(t)^2 * sum_t r(t+L)^2)
```

A repeated cooling-noise cycle (indicating a looped/duplicated thermal segment) is flagged when `rho(L)` exceeds threshold for a physically meaningful lag `L` (e.g., matching clip duration).

### 2.8 Rank 08 / Rank 09 Cross-Domain Coincidence — Fusion arbiter

For physical event timestamp `t_phys` and PCAP burst timestamp `t_pcap`:

```
delta = |t_phys - t_pcap|
coincident = (delta <= 150 ms)
```

Poisson coincidence test: under the null hypothesis of independent Poisson processes with rates `lambda_phys` and `lambda_pcap` over observation window `W`, the expected number of coincidences within window `2 * 150 ms` is:

```
E = lambda_phys * lambda_pcap * W * (2 * 150 ms)
```

Observed coincidence count `C` significantly exceeding `E` (low p-value) supports cross-domain correlation. CSTV UTC timeline alignment uses Allen-interval relations: `before`, `meets`, `overlaps`, `during`, `starts`, `finishes`, `equals`.

---

## 3. Pydantic v2 Schemas

Four branch report schemas plus the unified result schema, all `frozen = True`, `extra = "forbid"`, with `model_version` / `config_version` versioning.

### 3.1 `RfEmsecAnomalyReport`

```python
class RfEmsecAnomalyReport(BaseModel):
    report_id: str  # uuid4
    center_freq_hz: float
    sample_rate_hz: float
    cfar_peaks: list[CFARPeak]  # {freq_hz, power_db, snr_db, timestamp_utc}
    harmonic_combs: list[HarmonicComb]  # {f0_hz, comb_ratio, snr_db}
    burst_events: list[RFBurstEvent]  # {start_utc, end_utc, duty_cycle, center_freq_hz}
    snr_db: float
    calibration_required: bool
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str  # CLEAN / SUSPECT / CONFIRMED_PHYSICAL_LEAKAGE / INCONCLUSIVE / ABSTAINED_*
```

### 3.2 `AcousticEmanationReport`

```python
class AcousticEmanationReport(BaseModel):
    report_id: str
    sample_rate_hz: float
    ultrasonic_supported: bool
    ultrasonic_bursts: list[UltrasonicBurst]  # {start_utc, end_utc, f_center_hz, r_ultra, snr_db}
    mechanical_rpm_tracks: list[RPMTrack]  # {fundamental_hz, harmonics[], spin_up_utc, spin_down_utc, confidence}
    keystroke_transient_count: int
    ikt_distribution_ms: list[float] | None
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str
```

### 3.3 `ThermalCoolingAuditReport`

```python
class ThermalCoolingAuditReport(BaseModel):
    report_id: str
    estimated_tau_sec: float | None
    sigma_tau_sec: float | None
    estimated_time_since_poweroff_sec: float | None
    cooling_fit_r2: float | None
    thermodynamic_splice_jumps: list[SpliceJump]  # {timestamp_utc, delta_t_over_delta_t, rate_c_per_sec}
    thermal_loop_detected: bool
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str
```

### 3.4 `PseaSideChannelResult` (unified)

```python
class PseaSideChannelResult(BaseModel):
    result_id: str
    engine_id: str = "psea"
    stage_id: str = "psea_side_channel"
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str  # SHA-256 + SHA3-512 composite
    model_version: str
    config_version: str
    branch_reports: dict[str, list]  # "rf_emsec" | "acoustic_ultrasonic" | "thermal_cooling"
    cross_domain_correlations: list[CrossDomainCorrelation]  # {event_type, t_phys, t_pcap, delta_ms, p_coincidence, cstV_utc, allen_relation}
    abstention_flags: list[AbstentionFlag]  # {reason: PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED | ...}
    worm_child_exhibit_refs: list[str]  # CEIPL child exhibit SHA-256 refs
    verdict: str  # 7-state enum
    confidence: float = Field(ge=0.0, le=1.0)
    requires_human_review: bool
    zero_execution_policy_applied: bool = True
    detected_at_utc: str  # ISO 8601
    merkle_child_sha256: str | None
```

### 3.5 Finding normalization (20-field CEIPL trust surface)

Each branch finding normalizes to:

```
finding_id, engine_id="psea", stage_id="psea_side_channel", case_id,
evidence_id, analysis_run_id, input_artifact_hash, model_version,
config_version, category, confidence, payload, status, verdict,
carrier_number, carrier_domain, detected_at_utc,
merkle_child_sha256, zero_execution_policy_applied, requires_human_review
```

`carrier_domain` ∈ `{"rf_emsec", "acoustic_ultrasonic", "acoustic_rpm", "acoustic_keystroke", "thermal_cooling"}`.

---

## 4. SQLAlchemy 2.0 DDL + Alembic Migration

### 4.1 ORM model (`ps05/engines/models/psea_findings.py`)

```python
from sqlalchemy import String, Float, Boolean, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import datetime

class PseaFindingBase(DeclarativeBase): pass

class PseaFinding(PseaFindingBase):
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
```

### 4.2 Alembic migration `0001_psea_findings.py`

```python
"""create psea_findings table

Revision ID: 0001_psea_findings
Revises: 0000_*
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa
import sqlalchemy.sql.functions as func

revision = "0001_psea_findings"
down_revision = None  # set to prior head in chain
branch_labels = None
depends_on = None

def upgrade():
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
        sa.Column("zero_execution_policy_applied", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("requires_human_review", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at_utc", sa.DateTime(timezone=True), nullable=False, server_default=func.now()),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_psea_findings_case_verdict", "psea_findings", ["case_id", "verdict"])
    op.create_index("ix_psea_findings_evidence_domain", "psea_findings", ["evidence_id", "carrier_domain"])

def downgrade():
    op.drop_index("ix_psea_findings_evidence_domain", table_name="psea_findings")
    op.drop_index("ix_psea_findings_case_verdict", table_name="psea_findings")
    op.drop_table("psea_findings")
```

Migration is verified by `alembic upgrade head` / `alembic downgrade base` round-trip in the offline test harness; no network required.

---

## 5. Calibration & Courtroom Admissibility Defenses

### 5.1 Calibration Gate (Invariant 9)

Absolute physical claims (dBm, °C/s, Hz absolute) require an accredited laboratory calibration report mapping sensor gain / radiometric response / acoustic sensitivity to SI units. Without it:

- SNR reported in **relative dB only** (RF branch).
- Ultrasonic / RPM / thermal results reported with sensor-relative units and uncertainty bounds; `calibration_required = True`.
- Verdict may be `ABSTAINED_UNCALIBRATED` when the calibration gate blocks a hardware claim.

### 5.2 Section 63 BSA 2023 / Section 65B IEA 1872 Alignment

Electronic records are admissible when authenticity is proved by verifiable structural facts. Rank 21 satisfies this by:

1. **CEIPL WORM dual-hash chain** — every exhibit and child exhibit bound by SHA-256 + SHA3-512; any pre-decode mismatch halts permanently (REQ-R21-003).
2. **Merkle custody linkage** — every finding carries `merkle_child_sha256` binding the derived artifact to the parent exhibit (REQ-R21-027).
3. **Calibration-gated, uncertainty-quantified output** — `tau ± sigma_tau`, `snr_db` with bounds, `R^2` gates; no extrapolation beyond calibration (REQ-R21-023).
4. **Zero-execution policy** — recovered signals never executed or transmitted (REQ-R21-005).
5. **20-field CEIPL trust surface** on every finding, feeding Rank 14 `UFREDF` Section 63 BSA Part-B dossier (REQ-R21-026, REQ-R21-028).

### 5.3 Detection ≠ Intent (§4.34.4 Invariant 3)

The platform records physical side-channel anomalies only. A detected RF burst, ultrasonic chirp, motor spin-down, or thermal splice establishes presence of a physical signature; it does not establish who created or transmitted it, never constitutes a claim of decoded plaintext, and never attributes intent. Intent is the court's province.

---

*End of trd.md.*
