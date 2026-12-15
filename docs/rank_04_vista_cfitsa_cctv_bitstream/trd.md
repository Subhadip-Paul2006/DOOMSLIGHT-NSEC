# Rank 04 — VISTA-CFITSA CCTV Bitstream Forensics: Technical Requirements Document

**Rank:** 04 — CCTV Bitstream Forensics Layer  
**Canonical Package:** `ps05.engines.vista` (CFITSA inside VRE; never a sixth engine)  
**Normative Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act  
**Status:** Complete specification — zero placeholders

---

## 1. Normative Authority and Claim Types

`TRD.md` controls this rank's requirements. `OBSERVED` means derived from verified bytes or authenticated third-party records; `DECLARED` means a person's unverified statement; `INFERRED` is a calibrated hypothesis; `UNKNOWN` is a meaningful output. A valid signature on a declaration never changes its claim type to `OBSERVED`.

All Rank 04 findings are `INFERRED` unless cryptographically verified (CEIPL dual-hash match → `OBSERVED` for the integrity fact itself; the interpretation remains `INFERRED`).

---

## 2. Testable Requirements (REQ-R04-001 .. REQ-R04-030)

### Layer 1 — DvrBitstreamParser (zero-re-encode DVR demux)

| ID | Requirement and pass criterion |
|---|---|
| REQ-R04-001 | The `DvrBitstreamParser` shall demux `.dav`, H.264, and H.265 CCTV bitstreams **without re-encoding** the original exhibit bytes; a before/after dual-digest integration test proves exhibit bytes are unchanged. |
| REQ-R04-002 | The parser shall execute the CEIPL pre-decode dual-hash gate (SHA-256 + SHA3-512) against the registered exhibit baseline before any demux read. |
| REQ-R04-003 | A short read or either expected-hash mismatch shall raise `IntegrityFailure` and the dispatch count shall remain zero (no downstream layer runs). |
| REQ-R04-004 | Peak application read buffer per active stream shall be at most 1 MiB, excluding storage driver buffers. |
| REQ-R04-005 | The parser shall emit a `DvrBitstreamDemux` record carrying `source_hash_sha256`, `source_hash_sha3_512`, container format, codec, stream count, packet boundaries, and PTS/DTS timeline. |
| REQ-R04-006 | All reads shall be through independently re-opened `EvidenceStreamHandle.open_reader()` cursors; no shared file-pointer state across layers (TRD § 23.17 / REO-014). |
| REQ-R04-007 | The parser shall never transcode, rewrite, or overwrite the original exhibit; original bytes are strictly read-only (AGENTS.md Invariant 4). |

### Layer 2 — GopVpfAnalyzer (VPF double-encoding + GOP cadence)

| ID | Requirement and pass criterion |
|---|---|
| REQ-R04-008 | The `GopVpfAnalyzer` shall compute a VPF double-encoding score `v ∈ [0,1]` from macroblock quantization-pattern divergence. |
| REQ-R04-008.1 | `v < 0.30` ⇒ single-generation encode; `0.30 ≤ v < 0.60` ⇒ indeterminate; `v ≥ 0.60` ⇒ likely double-encoded / re-exported. |
| REQ-R04-009 | The analyzer shall run an FFT over the I/P/B frame-type sequence `s[n]` (I=2, P=1, B=0) and report the dominant cadence period `P_dom = N / argmax S[k]`. |
| REQ-R04-010 | A GOP cadence anomaly shall be flagged when dominant-bin energy falls below threshold relative to total spectral energy, or when secondary peaks exceed the dominant peak. |
| REQ-R04-011 | The `GopVpfReport` shall carry `vpf_score`, `cadence_period_frames`, `cadence_anomaly` (bool), `anomaly_flags` (list), and `confidence`. |
| REQ-R04-012 | All reads shall be read-only over demuxed packet data; no bitstream modification. |

### Layer 3 — OpticalFlowTubeTracker (Rank 03 mask → TamperingTube3D)

| ID | Requirement and pass criterion |
|---|---|
| REQ-R04-013 | The tracker shall consume Rank 03 `KeyframeLocalizationMask[]` and `SpatialTamperingContour[]` as **read-only, schema-gated** artifacts; Rank 04 shall never re-compute Rank 03 localization (Rank 03 handoff invariant 6). |
| REQ-R04-014 | The tracker shall propagate masks across intervening frames via dense optical flow, building `TamperingTube3D[]` space-time contour volumes. |
| REQ-R04-015 | For each tube with centroid trajectory `p(t)`, kinematic jerk `jerk(t) = \|d²p/dt²\|` shall be computed; a tube is kinematically implausible when `max(jerk) > J_thresh` (default 50 px/s²) sustained over ≥2 consecutive frames. |
| REQ-R04-016 | Each propagated per-frame mask shall carry SHA-256 recorded in `localization_artifact_hashes`, chained to `evidence_custody_ledger` via `parent_sha256`. |
| REQ-R04-017 | The `TamperingTube3D` record shall carry tube ID, region ID, frame span, per-frame mask URIs + SHA-256, centroid trajectory, jerk score, and `kinematically_implausible` flag. |

### Layer 4 — OsdPtsDriftChecker (OSD clock vs PTS RANSAC regression)

| ID | Requirement and pass criterion |
|---|---|
| REQ-R04-018 | The checker shall extract OSD clock text candidates per frame using the `osd_roi_hint` from `CCTVProfileConfig` (or VSCR hint) and parse displayed date/time to epoch seconds. |
| REQ-R04-019 | The checker shall regress OSD clock readings `c(t)` against PTS times `t` via RANSAC: `cᵢ = a · tᵢ + b + εᵢ`, inlier threshold `τ_osd = 2.0 s` default. |
| REQ-R04-020 | Frames with `|εᵢ| ≥ τ_osd` after RANSAC convergence shall be reported as outlier frames (candidate clock jumps, splices, overlay forgery). |
| REQ-R04-021 | The drift rate `a` shall be ≈ 1.0 for an unmanipulated OSD clock; `a ≪ 1` or `a ≫ 1` indicates clock manipulation. |
| REQ-R04-022 | OSD OCR is corroborating evidence only; it shall never be the sole basis for CCTV classification (AGENTS.md Invariant 3 — multi-signal corroboration ≥2 categories). |
| REQ-R04-023 | The `OsdPtsDriftReport` shall carry `drift_rate`, `intercept`, `tau_osd_s`, `inlier_count`, `outlier_frame_indices[]`, `residuals[]`, and `confidence`. |

### Layer 5 — CfitsaIntegrityLedger (per-frame ledger + Rank 10 gating)

| ID | Requirement and pass criterion |
|---|---|
| REQ-R04-024 | The ledger shall seal every per-frame integrity judgment into a WORM-hashed append-only chain: `dᵢ = H(0x00 || JCF(entryᵢ))`, `previous = dᵢ₋₁`, entry 0 previous = genesis. |
| REQ-R04-025 | Each ledger entry shall record `parent_sha256 → evidence_custody_ledger`, binding the CFITSA chain to the exhibit custody chain. |
| REQ-R04-026 | The ledger root hash `R = dₙ` shall be sealed and published as the Rank 10 gating precondition. |
| REQ-R04-027 | Rank 10 shall verify the chain by recomputing each `dᵢ` and confirming reproduction of `R`, and shall confirm every `parent_sha256` matches `evidence_custody_ledger`; any failure blocks the CFITSA integrity opinion. |
| REQ-R04-028 | The ledger shall be append-only; any entry modification breaks the chain and fails Rank 10 gating. |
| REQ-R04-029 | The `CfitsaIntegrityLedger` shall carry ledger entries, root hash, seal status, and `rank10_gate_satisfied` (bool). |
| REQ-R04-030 | Any pre-decode CEIPL hash mismatch shall immediately halt all downstream Rank 04 processing and surface a critical `INTEGRITY_FAILURE` alert (AGENTS.md Invariant 6). |

---

## 3. Mathematical Formulations

### 3.1 CEIPL pre-decode dual-hash gate

For exhibit bytes `E` with registered baseline `(h₂₅₆, h₃₅₁₂)`:

```
h₂₅₆(E) = SHA-256(E)   must equal h₂₅₆
h₃₅₁₂(E) = SHA3-512(E)  must equal h₃₅₁₂
```

Either mismatch ⇒ `IntegrityFailure`, dispatch count remains zero, all downstream layers halted.

### 3.2 VPF double-encoding score

Let `Q` be the macroblock quantization-step histogram of the demuxed bitstream. Single-generation encodes show unimodal quantization distributions; double-encoded macroblocks show bimodal divergence from the reference single-generation model `Q₀`:

```
v = D_KL(Q ‖ Q₀) / (1 + D_KL(Q ‖ Q₀)),   v ∈ [0,1]
```

Thresholds: `v < 0.30` single-generation; `0.30 ≤ v < 0.60` indeterminate; `v ≥ 0.60` likely double-encoded.

### 3.3 GOP cadence via FFT

Encode the GOP frame-type sequence as `s[n] ∈ {0,1,2}` (B=0, P=1, I=2) over `N` frames. The cadence spectrum:

```
S[k] = | Σ_{n=0}^{N-1} s[n] · e^{-2πi·k·n/N} |²,   k = 0 … N-1
```

Dominant cadence period:

```
P_dom = N / argmax_{k ∈ [1, ⌊N/2⌋]} S[k]
```

Cadence anomaly flagged when `S[argmax] / Σ_k S[k] < E_thresh` (dominant energy too diffuse) or when a secondary peak `S[k₂] > S[argmax]` for `k₂` not harmonically related to `argmax`.

### 3.4 Optical-flow tube tracking and kinematic jerk

For tube `T` with centroid trajectory `p(t) = (x(t), y(t))` over frames `t₀ … tₙ` and frame interval `Δt`:

```
jerk(t) = \| p(t+1) − 2·p(t) + p(t−1) \| / Δt²
```

Tube flagged kinematically implausible when `max_t jerk(t) > J_thresh` (default 50 px/s²) sustained over ≥2 consecutive frames.

Mask propagation: Rank 03 `KeyframeLocalizationMask.mask_rle` (COCO-RLE) is decoded to a binary mask, warped from keyframe `k` to `k+1` via flow back-projection `cv2.remap` equivalent, then re-encoded to COCO-RLE; per-frame mask SHA-256 recorded in `localization_artifact_hashes`.

### 3.5 OSD-to-PTS RANSAC regression

Given `N` frames with PTS times `tᵢ` and parsed OSD clock readings `cᵢ` (epoch seconds):

```
cᵢ = a · tᵢ + b + εᵢ
```

RANSAC fits `(a, b)` by repeatedly sampling minimal subsets, counting inliers where `|εᵢ| < τ_osd` (default 2.0 s), keeping the model with the largest inlier set. Outlier frames (`|εᵢ| ≥ τ_osd`) are candidate clock jumps/splices.

Drift rate `a ≈ 1.0` ⇒ unmanipulated; `a ≪ 1` or `a ≫ 1` ⇒ clock manipulation.

### 3.6 WORM-hashed integrity ledger chain

For ledger entry `i` with canonical JSON `JCF(entryᵢ)`:

```
d₀ = H(0x00 || JCF(entry₀)), previous₀ = GENESIS
dᵢ = H(0x00 || JCF(entryᵢ)), previousᵢ = dᵢ₋₁   (i > 0)
Root R = dₙ
```

Each entry also records `parent_sha256 → evidence_custody_ledger`. Rank 10 verifies by recomputing all `dᵢ` and confirming reproduction of `R` and custody-chain binding.

---

## 4. Pydantic v2 Contracts

All Rank 04 models live in `ps05/engines/vista/models/cfitsa.py` (4 model files) and are schema-gated: a model output that fails Pydantic validation becomes a permanent `SCHEMA_VALIDATION_FAILURE`, never silently emitted.

### 4.1 DvrBitstreamDemux

```python
class DvrBitstreamDemux(BaseModel):
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    container_format: str  # ".dav" / "h264" / "h265"
    video_codec: str
    audio_codec: Optional[str] = None
    stream_count: int = Field(ge=1)
    packet_boundaries: list[list[int]]  # [[offset, size], ...]
    pts_dts_timeline: list[list[float]]  # [[pts_s, dts_s], ...]
    duration_s: float = Field(ge=0.0)
    osd_roi_hint: Optional[Tuple[float, float, float, float]] = None
    source_hash_sha256: str  # 64 lowercase hex
    source_hash_sha3_512: str  # 128 lowercase hex
    demux_sha256: str  # SHA-256 of this demux record
    parent_sha256: str  # exhibit SHA-256 (CEIPL lineage)
    created_at: datetime
```

### 4.2 GopVpfReport

```python
class GopVpfReport(BaseModel):
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    vpf_score: float = Field(ge=0.0, le=1.0)
    vpf_classification: Literal["SINGLE_GENERATION", "INDETERMINATE", "DOUBLE_ENCODED"]
    cadence_period_frames: Optional[float] = None
    cadence_anomaly: bool
    anomaly_flags: list[str]  # e.g. ["CADENCE_BREAK", "VPF_DOUBLE_ENCODE"]
    confidence: float = Field(ge=0.0, le=1.0)
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime
```

### 4.3 TamperingTube3D

```python
class TamperingTube3D(BaseModel):
    schema_version: Literal["1.0"]
    tube_id: str
    evidence_id: str
    analysis_run_id: str
    region_id: str  # links to Rank 03 ManipulatedRegionReport.region_id
    taxonomy: Literal["SPLICING","COPY_MOVE","DIFFUSION_INPAINTING","OBJECT_REMOVAL","FACE_SWAP_BLEND","TEXT_OVERLAY_FORGERY"]
    frame_span: list[int]  # [start_frame_index, end_frame_index]
    centroid_trajectory: list[list[float]]  # [[x, y], ...] per frame
    jerk_score: float  # max kinematic jerk, px/s²
    kinematically_implausible: bool
    per_frame_mask_uris: list[str]  # COCO-RLE mask per frame
    per_frame_mask_sha256: list[str]  # per-frame mask SHA-256
    parent_sha256: str  # exhibit SHA-256
    created_at: datetime
```

### 4.4 OsdPtsDriftReport

```python
class OsdPtsDriftReport(BaseModel):
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    drift_rate: float  # a in c(t) = a·t + b; ≈1.0 unmanipulated
    intercept: float  # b
    tau_osd_s: float  # inlier threshold, default 2.0
    inlier_count: int
    outlier_frame_indices: list[int]  # candidate splice/clock-jump frames
    residuals: list[float]  # εᵢ per frame
    confidence: float = Field(ge=0.0, le=1.0)
    parent_sha256: str
    created_at: datetime
```

### 4.5 CfitsaIntegrityLedgerEntry

```python
class CfitsaIntegrityLedgerEntry(BaseModel):
    schema_version: Literal["1.0"]
    entry_index: int = Field(ge=0)
    entry_hash: str  # 64 hex: dᵢ = H(0x00 || JCF(entryᵢ))
    previous_hash: str  # dᵢ₋₁, GENESIS for i=0
    parent_sha256: str  # evidence_custody_ledger binding
    evidence_id: str
    analysis_run_id: str
    finding_refs: list[str]  # Finding.finding_id values sealed in this entry
    layer_outputs: dict[str, str]  # layer name → output SHA-256
    timestamp_utc: datetime
```

### 4.6 CfitsaIntegrityLedger

```python
class CfitsaIntegrityLedger(BaseModel):
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    entries: list[CfitsaIntegrityLedgerEntry]
    root_hash: str  # R = dₙ, Rank 10 gating precondition
    seal_status: Literal["SEALED", "BROKEN", "UNSEALED"]
    rank10_gate_satisfied: bool
    parent_sha256: str
    created_at: datetime
```

### 4.7 CfitsaBitstreamAnalysis (integrated dossier)

```python
class CfitsaBitstreamAnalysis(BaseModel):
    schema_version: Literal["1.0"]
    evidence_id: str
    case_id: str
    analysis_run_id: str
    cctv_profile_active: bool
    demux: DvrBitstreamDemux
    vpf_report: GopVpfReport
    tubes: list[TamperingTube3D]
    osd_drift: OsdPtsDriftReport
    ledger: CfitsaIntegrityLedger
    cfitsa_findings: list[str]  # CFITSAFinding.finding_id references
    integrity_opinion: Literal["AUTHENTIC", "TAMPERED_SUSPECTED", "INCONCLUSIVE"] = "INCONCLUSIVE"
    rank10_gate_satisfied: bool
    created_at: datetime
```

### 4.8 Finding categories emitted by Rank 04

| Category | Meaning |
|---|---|
| `CFITSA_DVR_DEMUX_OK` | Demux completed, hash gate passed |
| `CFITSA_INTEGRITY_HALT` | CEIPL hash mismatch, processing halted |
| `CFITSA_VPF_DOUBLE_ENCODE` | VPF score ≥ 0.60, likely re-exported |
| `CFITSA_GOP_CADENCE_ANOMALY` | GOP cadence break detected |
| `CFITSA_TUBE_KINEMATIC_IMPLAUSIBLE` | Tube jerk exceeds threshold |
| `CFITSA_OSD_PTS_DRIFT_OUTLIER` | OSD clock vs PTS outlier frame |
| `CFITSA_LEDGER_SEALED` | Ledger sealed, Rank 10 gate satisfied |
| `CFITSA_LEDGER_BROKEN` | Ledger chain verification failed |

---

## 5. SQLAlchemy 2.0 Async + Alembic Schema

Migration `0004_rank04` adds the following tables alongside existing `case_investigations`, `evidence_objects`, `cdvf_dual_engine_runs`, `evidence_custody_ledger`, `imlf_localization_runs`, `manipulated_regions`, `copy_move_pairs`, `localization_artifact_hashes`. All tables append-only to the application role; a separate migration role owns DDL.

```sql
-- Rank 04 CFITSA bitstream forensics tables

CREATE TABLE cfitsa_demux_runs (
    id uuid PRIMARY KEY,
    case_id uuid NOT NULL REFERENCES case_investigations(case_id),
    evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
    analysis_run_id uuid NOT NULL,
    container_format varchar(32) NOT NULL,
    video_codec varchar(32) NOT NULL,
    audio_codec varchar(32),
    stream_count integer NOT NULL CHECK(stream_count >= 1),
    duration_s double precision NOT NULL CHECK(duration_s >= 0),
    osd_roi_hint jsonb,
    source_hash_sha256 char(64) NOT NULL,
    source_hash_sha3_512 char(128) NOT NULL,
    demux_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL REFERENCES evidence_objects(sha256),
    created_at timestamptz NOT NULL,
    payload_jcs_sha256 char(64) NOT NULL,
    UNIQUE(evidence_id, id)
);
CREATE INDEX ix_cfitsa_demux_case_evidence ON cfitsa_demux_runs(case_id, evidence_id);

CREATE TABLE cfitsa_vpf_reports (
    id uuid PRIMARY KEY,
    demux_run_id uuid NOT NULL REFERENCES cfitsa_demux_runs(id),
    vpf_score double precision NOT NULL CHECK(vpf_score BETWEEN 0 AND 1),
    vpf_classification varchar(32) NOT NULL CHECK(vpf_classification IN ('SINGLE_GENERATION','INDETERMINATE','DOUBLE_ENCODED')),
    cadence_period_frames double precision,
    cadence_anomaly boolean NOT NULL,
    anomaly_flags jsonb NOT NULL DEFAULT '[]',
    confidence double precision NOT NULL CHECK(confidence BETWEEN 0 AND 1),
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_cfitsa_vpf_demux ON cfitsa_vpf_reports(demux_run_id);

CREATE TABLE cfitsa_tampering_tubes (
    id uuid PRIMARY KEY,
    demux_run_id uuid NOT NULL REFERENCES cfitsa_demux_runs(id),
    tube_id varchar(64) NOT NULL,
    region_id varchar(64) NOT NULL,
    taxonomy varchar(64) NOT NULL CHECK(taxonomy IN ('SPLICING','COPY_MOVE','DIFFUSION_INPAINTING','OBJECT_REMOVAL','FACE_SWAP_BLEND','TEXT_OVERLAY_FORGERY')),
    frame_span jsonb NOT NULL,  # [start, end]
    jerk_score double precision NOT NULL,
    kinematically_implausible boolean NOT NULL,
    per_frame_mask_uris jsonb NOT NULL,
    per_frame_mask_sha256 jsonb NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_cfitsa_tubes_demux ON cfitsa_tampering_tubes(demux_run_id);
CREATE INDEX ix_cfitsa_tubes_region ON cfitsa_tampering_tubes(region_id);

CREATE TABLE cfitsa_osd_drift_reports (
    id uuid PRIMARY KEY,
    demux_run_id uuid NOT NULL REFERENCES cfitsa_demux_runs(id),
    drift_rate double precision NOT NULL,
    intercept double precision NOT NULL,
    tau_osd_s double precision NOT NULL,
    inlier_count integer NOT NULL,
    outlier_frame_indices jsonb NOT NULL DEFAULT '[]',
    residuals jsonb NOT NULL DEFAULT '[]',
    confidence double precision NOT NULL CHECK(confidence BETWEEN 0 AND 1),
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_cfitsa_osd_demux ON cfitsa_osd_drift_reports(demux_run_id);

CREATE TABLE cfitsa_integrity_ledgers (
    id uuid PRIMARY KEY,
    demux_run_id uuid NOT NULL REFERENCES cfitsa_demux_runs(id),
    root_hash char(64) NOT NULL,
    seal_status varchar(32) NOT NULL CHECK(seal_status IN ('SEALED','BROKEN','UNSEALED')),
    rank10_gate_satisfied boolean NOT NULL DEFAULT false,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL,
    UNIQUE(demux_run_id, id)
);
CREATE INDEX ix_cfitsa_ledger_demux ON cfitsa_integrity_ledgers(demux_run_id);

CREATE TABLE cfitsa_ledger_entries (
    id uuid PRIMARY KEY,
    ledger_id uuid NOT NULL REFERENCES cfitsa_integrity_ledgers(id),
    entry_index integer NOT NULL CHECK(entry_index >= 0),
    entry_hash char(64) NOT NULL,
    previous_hash char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL REFERENCES evidence_objects(sha256),
    evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
    analysis_run_id uuid NOT NULL,
    finding_refs jsonb NOT NULL DEFAULT '[]',
    layer_outputs jsonb NOT NULL DEFAULT '{}',
    timestamp_utc timestamptz NOT NULL,
    UNIQUE(ledger_id, entry_index)
);
CREATE INDEX ix_cfitsa_ledger_entries_ledger ON cfitsa_ledger_entries(ledger_id);
CREATE INDEX ix_cfitsa_ledger_entries_index ON cfitsa_ledger_entries(ledger_id, entry_index);

CREATE TABLE cfitsa_bitstream_analyses (
    id uuid PRIMARY KEY,
    demux_run_id uuid NOT NULL REFERENCES cfitsa_demux_runs(id),
    case_id uuid NOT NULL REFERENCES case_investigations(case_id),
    evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
    analysis_run_id uuid NOT NULL,
    cctv_profile_active boolean NOT NULL,
    integrity_opinion varchar(32) NOT NULL CHECK(integrity_opinion IN ('AUTHENTIC','TAMPERED_SUSPECTED','INCONCLUSIVE')),
    rank10_gate_satisfied boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL,
    payload_jcs_sha256 char(64) NOT NULL,
    UNIQUE(evidence_id, id)
);
CREATE INDEX ix_cfitsa_analysis_case_evidence ON cfitsa_bitstream_analyses(case_id, evidence_id);
```

---

## 6. Adversarial Defense

Rank 04 is hardened against the following adversarial scenarios specific to CCTV bitstream forensics:

| Attack | Defense |
|---|---|
| **Transcode-on-ingest to hide tampering** | `DvrBitstreamParser` is zero-re-encode; exhibit bytes never modified; before/after dual-digest proves immutability (REQ-R04-001, R04-007). |
| **Separate CCTV decoder to bypass general-video checks** | No sixth engine; general and CCTV share `SharedVREPipeline`; CCTV profile is conditional on `cctv_profile_eligible` (AGENTS.md Invariant 1, 2). |
| **Filename-only CCTV classification** | VSCR requires ≥2 indicator categories; OSD overlay alone never suffices (AGENTS.md Invariant 3; REQ-R04-022). |
| **VPF double-encoding to mask re-export** | `GopVpfAnalyzer` detects VPF score ≥ 0.60 and GOP cadence breaks (REQ-R04-008 to R04-011). |
| **Frame insertion / dropped segments** | GOP cadence FFT (REQ-R04-009, R04-010) and OSD-PTS RANSAC outliers (REQ-R04-019, R04-020) flag temporal discontinuities. |
| **Splice / inpaint boundary artifacts** | Optical-flow tube kinematic jerk detection flags physically implausible contour motion (REQ-R04-015). |
| **OSD clock manipulation** | OSD-to-PTS RANSAC drift rate `a ≈ 1.0` required; `a ≪ 1` or `a ≫ 1` indicates manipulation (REQ-R04-021). |
| **Ledger tampering / rollback** | WORM hash chain `dᵢ = H(0x00 || JCF(entryᵢ))`; any modification breaks the chain and fails Rank 10 gating (REQ-R04-024 to R04-028). |
| **Rank 10 bypass** | Rank 10 consumes ledger root hash as precondition; unverified or broken chains block the CFITSA integrity opinion (REQ-R04-027). |
| **Pre-decode hash mismatch** | CEIPL dual-hash gate raises `IntegrityFailure`; dispatch count stays zero; all downstream layers halted; critical alert surfaced (REQ-R04-003, R04-030). |
| **Silent schema-invalid findings** | Every `Finding` is Pydantic-validated; validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`, never silently emitted (TRD § 22 / base.py output gate). |

---

## 7. Document Authority & Zero-Placeholder Commitment

Per the platform hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), this `trd.md` is the normative source for Rank 04. `architecture.md` and `implementation.md` are derived from and must conform to it. Every requirement above is testable; every schema, DDL, formula, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.