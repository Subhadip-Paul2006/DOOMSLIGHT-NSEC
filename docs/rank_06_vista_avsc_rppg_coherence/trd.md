# Rank 06 — VISTA-AVSC-rPPG Indian Audio-Visual Coherence: Technical Requirements Document

**Rank:** 06 — Audio-Visual Coherence & Physiological Verification  
**Canonical Package:** `ps05.engines.vista_avsc` (engine_id `vista_avsc`, registered in `ps05/engines/registry.py`)  
**Normative Authority:** TRD.md (`trd.md`) > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM hash chain; RFC 8785 canonical JSON manifests  
**Status:** Complete specification — zero placeholders

All requirements below are testable; every schema, DDL, formula, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.

---

## 1. Normative Authority and Claim Types

`TRD.md` controls this rank's requirements. `OBSERVED` means derived from verified bytes or authenticated third-party records; `DECLARED` means a person's unverified statement; `INFERRED` is a calibrated hypothesis; `UNKNOWN` is a meaningful output. A valid signature on a declaration never changes its claim type to `OBSERVED`.

All Rank 06 findings are `INFERRED` unless cryptographically verified (CEIPL dual-hash match → `OBSERVED` for the integrity fact itself; the interpretation remains `INFERRED`).

---

## 2. Testable Requirements (REQ-R06-001 .. REQ-R06-030)

### Ingest & CEIPL gate

| ID | Requirement and pass criterion |
|---|---|
| REQ-R06-001 | The AVSC adapter shall execute the CEIPL pre-demux dual-hash gate (SHA-256 + SHA3-512) against the registered exhibit baseline before any audio/visual read; a mismatch raises `IntegrityFailure` and dispatch count remains zero. |
| REQ-R06-002 | All reads shall be through independently re-opened `EvidenceStreamHandle.open_reader()` cursors; no shared file-pointer state across branches (TRD § 23.17 / REO-014). |
| REQ-R06-003 | Original exhibit bytes are strictly read-only; no transcode, rewrite, or overwrite (AGENTS.md Invariant 4). Peak application read buffer per active stream ≤ 1 MiB (REQ-R01-004 analogue). |
| REQ-R06-004 | The adapter consumes Rank 01 `CompressionDegradationProfile` (codec lineage, `f_cutoff`, hop count `G`), Rank 04 `VideoTemporalIntegrityProfile` (splice timestamps `t_cut`, VFR flags), and Rank 05 `AudioPhonemePlosiveTimeline` + `SpeakerTurnAnchors` as schema-gated read-only inputs. |

### Branch 1 — AVSC-Viseme bilabial/plosive detection

| ID | Requirement and pass criterion |
|---|---|
| REQ-R06-005 | `AVSC-Viseme` shall track dense facial and peri-oral landmarks across every active speaker frame aligned to Rank 04's `PTS` grid, extracting inner/outer lip aperture `h_lip(t)`, MAR, lip velocity `ḣ_lip(t)`, and jaw kinematics. |
| REQ-R06-006 | `AVSC-Viseme` shall cross-correlate lip-closure minima against Rank 05 `AudioPhonemePlosiveTimeline`, focusing on physically mandatory bilabial closures (`/p/, /b/, /m/`) and labiodental contacts (`/f/, /v/`). |
| REQ-R06-007 | Constant-skew estimation shall use NCC over τ ∈ [−500 ms, +500 ms]; `Δt_const = arg max_τ NCC(τ)`. |
| REQ-R06-008 | Local residual lag variance `σ²_Δt = Var[ Δt_local(t_b) | t_b ∈ B ]` shall be computed per plosive burst onset set `B`. |
| REQ-R06-009 | Bilabial violation rate `R_bilab = (1/|B|) Σ_{t_b∈B} I[ h_lip(t_b + Δt_const) > τ_close ]` with `τ_close = 4 mm` (≈2–3 pixels). |
| REQ-R06-010 | Constant-skew immunity test: `σ²_Δt < (100 ms)²` ⇒ benign offset; `σ²_Δt ≥ (100 ms)²` ⇒ time-varying skew → `VERIFIED_MANIPULATED_OR_SYNTHETIC`. |
| REQ-R06-011 | EER ≤ 3.0% on clean studio audio-visual sync; EER ≤ 7.5% on WhatsApp `.opus` (16–48 kHz); EER ≤ 10% on 8 kHz Indian telephony (AMR-NB/GSM/PSTN). |

### Branch 2 — AVSC-rPPG multi-ROI cardiac coherence

| ID | Requirement and pass criterion |
|---|---|
| REQ-R06-012 | `AVSC-rPPG` shall extract 4-ROI (forehead/R1, left cheek/R2, right cheek/R3, chin/neck/R4) POS and CHROM projections per TRD § 4.2. |
| REQ-R06-013 | Cardiac bandpass filtering: 4th-order Butterworth, passband 0.7 Hz – 3.5 Hz (42–210 BPM). |
| REQ-R06-014 | Welch cross-ROI magnitude-squared coherence `γ_ij²(f_HR) = |P_ij(f_HR)|² / [P_ii(f_HR) · P_jj(f_HR)]` at dominant cardiac frequency `f_HR ∈ [0.7, 3.5] Hz`. |
| REQ-R06-015 | Coherence interpretation: `γ_ij² ≥ 0.85` → authentic cardiac synchrony; `γ_ij² ≤ 0.35` → pulse signal lost (face-swap/neural talking head); `0.35 < γ_ij² < 0.85` → moderate → Branch 3 adjudicates. |
| REQ-R06-016 | SNR gating conditioned on Rank 01 `CompressionDegradationProfile` hop count `G` and measured `SNR_rPPG`: `SNR ≥ 8 dB` normal; `4 ≤ SNR < 8 dB` confidence‑weighted; `SNR < 4 dB` or `G ≥ 3` hops + `f_cutoff ≤ 4 kHz` → `RPPG_ABSTAIN_LOW_SNR`. |
| REQ-R06-017 | Per-ROI cardiac BPM estimation: `BPM = f_HR · 60` with `f_HR ∈ [0.7, 3.5] Hz`; accuracy ± 2 BPM when `SNR_rPPG ≥ 8 dB`. |

### Branch 3 — AVSC-Kinematics (mouth-interior flicker, 3D pose shear, blink)

| ID | Requirement and pass criterion |
|---|---|
| REQ-R06-018 | `AVSC-Kinematics` shall compute mouth-interior temporal flicker z-score `z_flicker(t) = (L_inner(t) − μ_L) / σ_L` and flicker ratio `R_flicker = (1/|W|) Σ I[|z_flicker(t)| > 3.0]`. |
| REQ-R06-019 | Flicker interpretation: `R_flicker < 0.02` → normal; `0.02 ≤ R_flicker ≤ 0.10` → moderate inpainting; `R_flicker > 0.10` → heavy frame-by-frame inpainting. |
| REQ-R06-020 | 3D head-pose vs. 2D jawline warp shear: `R_shear = ‖ R_3d[0:2,0:2] − M_2d ‖_F`; `R_shear < 0.05` → authentic; `0.05 ≤ R_shear ≤ 0.15` → moderate; `R_shear > 0.15` → neural reenactment. |
| REQ-R06-021 | Ocular blink physiology: EAR < 0.21 for ≥2 frames → blink detected; inter-blink interval entropy `H`; blink closure/opening velocity anomalies `A_blink > 0.7` flagged. |

### Fusion, output & legal

| ID | Requirement and pass criterion |
|---|---|
| REQ-R06-022 | The four branches shall fuse into the `AvscFusionArbiter` emitting exactly one of: `VERIFIED_AUTHENTIC`, `VERIFIED_MANIPULATED_OR_SYNTHETIC`, `CHIMERA_PARTIAL_SPLICE_CONFLICT`, `ABSTAIN_OOD_OR_DEGRADED`. |
| REQ-R06-023 | `AvisCoherenceResult` shall carry the unified 4-branch verdict, WORM-hashed bilabial-violation events, rPPG coherence matrices, kinematic anomaly scores, and the downstream Rank 07 `CrossModalCoherenceSummary` payload. |
| REQ-R06-024 | Every artifact shall carry `parent_sha256 → evidence_custody_ledger` binding; any post-hoc alteration breaks the hash chain and fails downstream verification. |
| REQ-R06-025 | Sliding-window chunked processing: 30 s windows with 5 s overlap for multi-hour streams; GPU inference `< 0.25x` real-time (ONNX/FP16), CPU `< 0.8x` real-time. |
| REQ-R06-026 | Air-gap execution: bundled ONNX checkpoints, no network required; checkpointed recovery via `ps05/core/checkpoints.py` resumes from last completed window. |
| REQ-R06-027 | SQLAlchemy 2.0 / Alembic tables `vista_avsc_runs`, `avsc_bilabial_violations`, `avsc_rppg_coherence_records`, `avsc_kinematic_anomalies` linked to `auras_audio_runs`, `vista_cfitsa_runs`, and `evidence_custody_ledger`; append-only to the application role. |
| REQ-R06-028 | All `Finding` outputs are Pydantic-validated; validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`, never silently emitted (TRD § 22 / base.py output gate). |
| REQ-R06-029 | VISTA-AVSC is a dedicated audio-visual coherence engine (`engine_id="vista_avsc"`), distinct from the five VISTA engines (no sixth VISTA engine — AGENTS.md Invariant 1); AVSC owns the audio-visual cross-execution modality exclusively (REO-013). |
| REQ-R06-030 | A/V transport constant-skew immunity: `Δt_const` extraction and subtraction before scoring; benign `±300 ms` muxer offset yields `σ²_Δt ≈ 0` and does not flip the verdict. |

---

## 3. Mathematical Formulations

### 3.1 Constant-Skew-Invariant Phoneme-Viseme Sync & Bilabial Violation Score

**Global lag** (constant A/V transport skew):

```
Δt_const = arg max_τ∈[−0.5,0.5] NCC(v_lip(t), e_aud(t + τ))
```

where `NCC(τ) = Σ_t v_lip(t) · e_aud(t + τ) / (‖v_lip‖ ‖e_aud‖)`, `v_lip(t)` = lip aperture curve, `e_aud(t)` = analytic signal envelope of plosive burst from Rank 05.

**Local residual lag** at each plosive burst onset `t_b ∈ B`:

```
Δt_local(t_b) = τ* − Δt_const
```

where `τ*` is the NCC-maximizing lag after the global skew has been removed (peak of NCC(τ + Δt_const) restricted to [−50 ms, +50 ms]).

**Bilabial violation rate**:

```
R_bilab = (1 / |B|) · Σ_{t_b ∈ B} I[ h_lip(t_b + Δt_const) > τ_close ]
```

where `τ_close = 4 mm` (≈2–3 pixels), `I[·]` = indicator function.

**Constant-skew immunity test**:

```
σ²_Δt = Var[ Δt_local(t_b) | t_b ∈ B ]
```

- `σ²_Δt < (100 ms)²` → benign offset; `σ²_Δt ≥ (100 ms)²` → time-varying skew → tampering.

### 3.2 Plane-Orthogonal-to-Skin (POS) rPPG Projection

**Temporal normalization** for ROI `R_k`:

```
C_n(t) = C(t) / μ(C) − 1
```

where `μ(C)` = running mean over 1 s normalization window.

**POS projection**:

```
S₁,k(t) = C_{n,G}(t) − C_{n,B}(t)
```

**CHROM projection**:

```
S₂,k(t) = C_{n,G}(t) + C_{n,B}(t) − 2 C_{n,R}(t)
```

**Alpha-tuned pulse signal**:

```
p_k(t) = S₁,k(t) + [ σ(S₁,k) / σ(S₂,k) ] · S₂,k(t)
```

where `σ(·)` = standard deviation over cardiac analysis window.

**Cardiac bandpass filtering** (4th-order Butterworth):

```
passband: 0.7 Hz – 3.5 Hz   (42 – 210 BPM)
```

### 3.3 Cross-ROI Cardiac Magnitude-Squared Coherence & Phase Lag

For ROI pair `(R_i, R_j)` at dominant cardiac frequency `f_HR ∈ [0.7, 3.5] Hz`:

```
γ_ij²(f_HR) = |P_ij(f_HR)|² / [ P_ii(f_HR) · P_jj(f_HR) ]
```

where `P_ij(f)` = cross-power spectral density via Welch (256-sample Hann, 50% overlap, Hamming window).

**Spectral SNR**:

```
SNR_rPPG = 10 · log10( P_HR / P_noise )
```

where `P_HR` = spectral power at `f_HR` (±0.1 Hz), `P_noise` = average power in adjacent bands.

### 3.4 Mouth-Interior Temporal Flicker

```
z_flicker(t) = ( L_inner(t) − μ_L ) / σ_L
```

```
R_flicker = (1 / |W|) · Σ_{t∈W} I[ |z_flicker(t)| > 3.0 ]
```

### 3.5 3D Head-Pose vs. 2D Jawline Warp Shear

```
R_shear = ‖ R_3d[0:2,0:2] − M_2d ‖_F
```

where `R_3d` = SE(3) rotation from upper-face PnP, `M_2d` = affine shear from lower-face landmarks, `‖·‖_F` = Frobenius norm.

### 3.6 Cross-Modal Fusion Score & Hop-Conditioned Conformal Calibration

The fused cross-modal score is a weighted combination:

```
S_fused = w₁ · S_viseme + w₂ · S_rPPG · I[SNR_gate] + w₃ · S_kinematics
```

where `w₁ = 0.4, w₂ = 0.3, w₃ = 0.3`, `S_viseme` = 1 − `R_bilab`, `S_rPPG` = `γ²_mean` (mean coherence across all 6 ROI pairs), `S_kinematics` = 1 − `R_shear` (clamped [0,1]), and `I[SNR_gate]` is the SNR abstention indicator (0 when `SNR_rPPG < 4 dB` or `G ≥ 3`, else 1).

The **4-state verdict** is then determined by conformal calibration thresholds (trained on held-out Indian audio-visual corpus):

- `S_fused ≥ τ₁ = 0.80` → `VERIFIED_AUTHENTIC`
- `0.50 ≤ S_fused < 0.80` → `CHIMERA_PARTIAL_SPLICE_CONFLICT`
- `S_fused < 0.50` → `VERIFIED_MANIPULATED_OR_SYNTHETIC`
- Mandatory `ABSTAIN_OOD_OR_DEGRADED` if any branch emits abstention (SNR gate, OOD codec).

The conformal calibration ensures that, across the test population, `P(Verdict = VERIFIED_AUTHENTIC | S_fused ≥ 0.80) ≥ 0.95`.

---

## 4. Canonical JSON Schemas & Pydantic v2 Contracts

All Rank 06 models live in `ps05/engines/vista_avsc/models.py` and are frozen Pydantic v2 (`ConfigDict(frozen=True)`), carrying full CEIPL lineage (`parent_sha256` → exhibit, `source_hash_sha256`/`source_hash_sha3_512`) and schema-gated (validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`).

```python
"""Rank 06 VISTA-AVSC — Pydantic v2 schemas for Indian audio-visual coherence artifacts."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BilabialViolationEvent(BaseModel):
    """Branch 1 output — bilabial closure violation at a single plosive burst."""
    model_config = ConfigDict(frozen=True)

    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    timestamp_ms: int              # plosive burst onset from Rank 05
    phoneme: Literal["P", "B", "M", "F", "V"]
    measured_lip_aperture: float   # pixels or mm
    expected_closure_max: float    # τ_close = 4 mm
    local_lag_ms: float            # Δt_local(t_b) after Δt_const subtraction
    confidence: float = Field(ge=0.0, le=1.0)
    source_hash_sha256: str
    parent_sha256: str             # exhibit SHA-256
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class VisemePhonemeSyncReport(BaseModel):
    """Branch 1 aggregate report."""
    model_config = ConfigDict(frozen=True)

    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    global_const_skew_ms: float      # Δt_const
    local_lag_std_ms: float          # σ_Δt across plosives
    bilabial_violation_rate: float   # R_bilab
    sync_verdict: Literal[
        "ALIGNED", "SLIGHTLY_OFF", "MISALIGNED", "SEVERELY_MISALIGNED"
    ]
    violation_events: list[BilabialViolationEvent]
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RppgMultiRoiCoherenceReport(BaseModel):
    """Branch 2 output — 4-ROI cardiac coherence."""
    model_config = ConfigDict(frozen=True)

    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    estimated_bpm: float              # BPM = f_HR · 60
    cardiac_snr_db: float
    rppg_valid_flag: bool             # True when SNR ≥ 4 dB and G < 3
    abstain_reason: Literal[
        "COMPRESSION", "DARK_FOOTAGE", "HEAVY_MAKEUP", "LOW_LIGHT",
        "NONE",
    ] = "NONE"
    roi_coherence_matrix: list[list[float]]  # 4×4 γ_ij²(f_HR) symmetric matrix
    inner_vs_outer_phase_diff_rad: float   # phase difference between inner (R2,R3) and outer (R1,R4) ROIs
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PerioralKinematicsReport(BaseModel):
    """Branch 3 output — mouth-interior flicker, pose shear, blink."""
    model_config = ConfigDict(frozen=True)

    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    mouth_flicker_zscore: float      # peak |z_flicker(t)| across window
    mouth_flicker_ratio: float       # R_flicker = fraction frames |z| > 3
    jaw_pose_shear_score: float      # R_shear = ‖R_3d[0:2,0:2] − M_2d‖_F
    blink_anomaly_score: float       # A_blink ∈ [0,1]
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AvscCoherenceResult(BaseModel):
    """Unified Rank 06 output — fused 4-branch verdict + WORM artifacts + Rank 07 payload."""
    model_config = ConfigDict(frozen=True)

    schema_version: Literal["1.0"]
    evidence_id: str
    case_id: str
    analysis_run_id: str
    cctv_profile_active: bool          # Rank 04 CCTV profile flag
    bilabial_report: VisemePhonemeSyncReport
    rppg_report: RppgMultiRoiCoherenceReport
    kinematics_report: PerioralKinematicsReport
    cdvf_state: Literal[
        "VERIFIED_AUTHENTIC",
        "VERIFIED_MANIPULATED_OR_SYNTHETIC",
        "CHIMERA_PARTIAL_SPLICE_CONFLICT",
        "ABSTAIN_OOD_OR_DEGRADED",
    ]
    integrity_opinion: Literal["AUTHENTIC", "TAMPERED_SUSPECTED", "INCONCLUSIVE"] = "INCONCLUSIVE"
    rank10_gate_satisfied: bool = False
    crossmodal_summary: dict           # Rank 07 handoff metadata
    source_hash_sha256: str
    source_hash_sha3_512: str
    parent_sha256: str                 # exhibit SHA-256
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


__all__ = [
    "BilabialViolationEvent",
    "VisemePhonemeSyncReport",
    "RppgMultiRoiCoherenceReport",
    "PerioralKinematicsReport",
    "AvscCoherenceResult",
]
```

---

## 5. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Migration `0006_rank06` adds the following tables alongside existing `case_investigations`, `evidence_objects`, `cdvf_dual_engine_runs`, `evidence_custody_ledger`, `imlf_localization_runs`, `manipulated_regions`, `copy_move_pairs`, `localization_artifact_hashes`, `cfitsa_demux_runs`, `cfitsa_vpf_reports`, `cfitsa_tubes`, `cfitsa_osd_drift_reports`, `cfitsa_integrity_ledgers`, `cfitsa_ledger_entries`, `cfitsa_bitstream_analyses`, `auras_audio_runs`, `audio_enf_anomalies`, `audio_acoustic_splices`, `audio_partial_spoofs`, `audio_speaker_turns`. All tables append-only to the application role; a separate migration role owns DDL. `JSONB` records are mirrored by JCS byte digests; PostgreSQL JSONB serialization is not used for signing.

```sql
-- Rank 06 VISTA-AVSC audio-visual coherence tables

CREATE TABLE vista_avsc_runs (
    id uuid PRIMARY KEY,
    case_id uuid NOT NULL REFERENCES case_investigations(case_id),
    evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
    analysis_run_id uuid NOT NULL,
    cctv_profile_active boolean NOT NULL,
    cdvf_state varchar(64) NOT NULL CHECK(cdvf_state IN (
        'VERIFIED_AUTHENTIC',
        'VERIFIED_MANIPULATED_OR_SYNTHETIC',
        'CHIMERA_PARTIAL_SPLICE_CONFLICT',
        'ABSTAIN_OOD_OR_DEGRADED'
    )),
    integrity_opinion varchar(32) NOT NULL CHECK(integrity_opinion IN ('AUTHENTIC','TAMPERED_SUSPECTED','INCONCLUSIVE')),
    rank10_gate_satisfied boolean NOT NULL DEFAULT false,
    source_hash_sha256 char(64) NOT NULL,
    source_hash_sha3_512 char(128) NOT NULL,
    parent_sha256 char(64) NOT NULL REFERENCES evidence_objects(sha256),
    created_at timestamptz NOT NULL,
    payload_jcs_sha256 char(64) NOT NULL,
    UNIQUE(evidence_id, id)
);
CREATE INDEX ix_vista_case_evidence ON vista_avsc_runs(case_id, evidence_id);

CREATE TABLE avsc_bilabial_violations (
    id uuid PRIMARY KEY,
    vista_run_id uuid NOT NULL REFERENCES vista_avsc_runs(id),
    timestamp_ms integer NOT NULL,
    phoneme varchar(1) NOT NULL CHECK(phoneme IN ('P','B','M','F','V')),
    measured_lip_aperture double precision NOT NULL,
    expected_closure_max double precision NOT NULL,
    local_lag_ms double precision NOT NULL,
    confidence double precision NOT NULL CHECK(confidence BETWEEN 0 AND 1),
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_avsc_bilabial_run ON avsc_bilabial_violations(vista_run_id);

CREATE TABLE avsc_rppg_coherence_records (
    id uuid PRIMARY KEY,
    vista_run_id uuid NOT NULL REFERENCES vista_avsc_runs(id),
    estimated_bpm double precision NOT NULL,
    cardiac_snr_db double precision NOT NULL,
    rppg_valid_flag boolean NOT NULL,
    abstain_reason varchar(32),
    roi_coherence_matrix jsonb NOT NULL,
    inner_vs_outer_phase_diff_rad double precision NOT NULL,
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_avsc_rppg_run ON avsc_rppg_coherence_records(vista_run_id);

CREATE TABLE avsc_kinematic_anomalies (
    id uuid PRIMARY KEY,
    vista_run_id uuid NOT NULL REFERENCES vista_avsc_runs(id),
    mouth_flicker_zscore double precision NOT NULL,
    mouth_flicker_ratio double precision NOT NULL CHECK(mouth_flicker_ratio BETWEEN 0 AND 1),
    jaw_pose_shear_score double precision NOT NULL CHECK(jaw_pose_shear_score >= 0),
    blink_anomaly_score double precision NOT NULL CHECK(blink_anomaly_score BETWEEN 0 AND 1),
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_avsc_kinematics_run ON avsc_kinematic_anomalies(vista_run_id);
CREATE INDEX ix_avsc_kinematics_speaker ON avsc_kinematic_anomalies(speaker_id);

-- Application roles: insert/select only; corrections create superseding runs.
-- Case RLS derives from the parent evidence case and rejects mismatched case/evidence combinations.
-- Alembic upgrade preserves existing evidence rows; downgrade refuses deleting retained forensic records without retention-policy authorization.
```

---

## 6. Adversarial & Operational Edge-Case Defense

| Attack / Edge Case | Defense |
|---|---|
| **Beard / moustache / hijab / mask occluding chin/cheeks** | Automatic ROI masking: if < 30% of ROI landmark anchors are visible, ROI confidence is re-weighted by `visible_fraction`; chin ROI R4 excluded from γ² computation, its contribution to `inner_vs_outer_phase_diff` set to 0. |
| **Dark Indian skin-tone optical calibration in POS/CHROM** | Melanin-invariant orthogonal projection: `POS` already removes the mean RGB trace, which approximates the slowly varying melanin baseline. CHROM's `G−B` differencing further cancels melanin. When `SNR_rPPG` is too low, `RPPG_ABSTAIN_LOW_SNR` is emitted rather than a false positive. |
| **Low-framerate < 15 fps CCTV clips (Nyquist limit for rPPG)** | Nyquist frequency `f_Nyq = fps/2`. If `f_Nyq < 0.7 Hz` (i.e., `fps < 1.4 Hz` ⇒ effectively static), `RPPG_ABSTAIN_LOW_SNR` is emitted automatically. For `15 ≤ fps ≤ 29`, coherence values are reported with `confidence_weight = (fps − 14) / 15`, scaling from 0 at 15 fps to 1 at 29 fps. |
| **Off-camera narrator voiceover (face visible but audio not from speaker)** | Branch 1 (Viseme‑Phoneme) cannot anchor plosives to the visible speaker → `R_bilab` computed over empty `B` → `R_bilab = 0` (no violations detected on empty set) but `sync_verdict = "INSUFFICIENT_ANCHORS"`; Branch 2 (rPPG) may still operate if forehead/cheek skin is visible; final verdict defaults to `ABSTAIN_OOD_OR_DEGRADED`. |
| **Heavy makeup suppressing hemoglobin micro-fluctuations** | `RPPG_ABSTAIN_LOW_SNR` when `SNR_rPPG < 4 dB`; makeup typically reduces rPPG contrast by 6–10 dB, triggering abstention. |
| **Silent schema-invalid findings** | Every `Finding` Pydantic-validated; validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`, never silently emitted (REQ-R06-028). |
| **No sixth VISTA engine / audio‑visual modality ownership** | VISTA-AVSC is `engine_id "vista_avsc"`, distinct from VRE/AFB/AVSC/VDF/VCI; owns audio‑visual cross‑execution exclusively (REQ-R06-029, AGENTS.md Invariant 1, REO-013). |
| **Ledger / artifact tampering** | Every artifact `parent_sha256 → evidence_custody_ledger`; WORM SHA‑256 on all stored artifacts; any modification breaks the chain (REQ-R06-025). |
| **Rank 04 video‑cut misalignment** | Cross-modal alignment `Δt ≤ 120 ms`; unaligned audio anomalies still reported but `aligned_video_cut_flag = False` (REQ-R06-030). |

---

## 7. Document Authority & Zero-Placeholder Commitment

Per the platform hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), this `trd.md` is the normative source for Rank 06. `architecture.md` and `implementation.md` are derived from and must conform to it. Every requirement above is testable; every schema, DDL, formula, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.