# Rank 10 — VISTA-CVI Integrity-Gated Vision: Architecture

**Rank:** 10 — VISTA-CVI (VISTA Cross-View Integrity) Integrity-Gated Vision  
**Canonical Package:** `ps05.engines.vista.cvi` (engine_id `vista_cvi`)  
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain  
**Status:** Complete specification — zero placeholders

---

## 1. End-to-End Integrity-Gated Vision Architecture Diagrams

### 1.1 Mermaid architecture diagram

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef engine fill:#bbf,stroke:#333,stroke-width:2px
    classDef gate fill:#f96,stroke:#333,stroke-width:2px
    classDef downstream fill:#bfb,stroke:#333,stroke-width:2px

    WORM[("WORM Exhibit<br/>read-only,<br/>CEIPL dual-hash<br/>baseline")]:::readOnly
    HANDLE[EvidenceStreamHandle<br/>re-open own reader<br/>TRD § 23.17 / REO-014]:::engine
    GATE[CEIPL Dual-Hash Gate<br/>SHA-256 + SHA3-512<br/>mismatch ⇒ INTEGRITY_FAILURE HALT]:::gate

    WORM --> HANDLE
    HANDLE --> GATE

    subgraph VISTA_ENGINES["The 5 Canonical VISTA Engines (read-only inputs)"]
        direction TB
        VRE[VRE<br/>defensive decode, PTS/DTS,<br/>scene cuts, CFITSA (CCTV profile)]:::engine
        VDF[VDF<br/>deepfake likelihood,<br/>tamper mask M_tamper]:::engine
        VCI[VCI<br/>detection boxes,<br/>vehicle/ALPR candidates]:::engine
        AVSC[AVSC<br/>lip-sync drift,<br/>face-landmark correspondence]:::engine
    end

    GATE --> VRE
    GATE --> VDF
    GATE --> VCI
    GATE --> AVSC

    subgraph CVI["Rank 10 VISTA-CVI — Integrity-Gating Layer (NOT a 6th engine)"]
        direction TB
        B1[Branch 1<br/>IntegrityBoundGate<br/>ρ_taint = \|B ∩ M_tamper\| / \|B\|<br/>τ_taint = 0.15 default]:::engine
        B2[Branch 2<br/>GapAwareByteTracker<br/>Kalman constant-velocity<br/>TRACK_BROKEN_AT_GAP]:::engine
        B3[Branch 3<br/>IndianAnprPlateReader<br/>position-aware {0/O,1/I,8/B,5/S}<br/>RTO / BH-series voting]:::engine
        B4[Branch 4<br/>CviEventTimelineCompiler<br/>T_verified(t) = T_0 +<br/>(1+δ_ppm·10⁻⁶)·PTS(t) + ΔT_tz]:::engine
    end

    VDF --> B1
    VCI --> B1
    VCI --> B2
    VDF --> B2
    VRE --> B2
    VCI --> B3
    VRE --> B4
    CSTV[Rank 09 CSTV<br/>VerifiedCaseTimeline<br/>CrystalClockDriftProfile]:::downstream
    CSTV --> B4

    B1 --> OUT1[IntegrityBoundDetection[]<br/>box, rho_taint, bound]
    B2 --> OUT2[GapAwareTrackSummary[]<br/>track, gaps, broken_flag]
    B3 --> OUT3[IndianAnprPlateRecord[]<br/>plate, state_code, series]
    B4 --> OUT4[VistaCviAnalysisResult<br/>verdict, timeline, CEIPL lineage]

    subgraph HANDOFF["Downstream Handoffs"]
        direction TB
        DO[Section 63 BSA Part-B dossier<br/>→ Rank 14 UFREDF]:::downstream
        EX[Examiner disposition<br/>CONFIRMED / REJECTED /<br/>INCONCLUSIVE / NOT_REVIEWED]:::downstream
    end

    OUT4 --> DO
    OUT4 --> EX

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style WORM font-size:14px
    style GATE font-size:14px,stroke:#f66
    style VISTA_ENGINES font-size:13px
    style CVI font-size:13px,stroke:#f96
```

### 1.2 ASCII architecture diagram

```
                           WORM EXHIBIT (read-only, CEIPL dual-hash baseline)
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ EvidenceStreamHandle        │
                    │ re-open own reader (REO-014) │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ CEIPL Dual-Hash Gate        │
                    │ SHA-256 + SHA3-512 vs baseline│
                    │ mismatch ⇒ INTEGRITY_FAILURE │
                    └──────────────┬──────────────┘
                                   │
          ┌────────────────────────┼────────────────────────┐
          ▼                        ▼                        ▼
   ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
   │ VRE          │      │ VDF          │      │ VCI          │
   │ decode, PTS, │      │ deepfake,    │      │ detections,  │
   │ scene cuts,  │      │ M_tamper     │      │ ALPR cands   │
   │ CFITSA       │      │ heatmaps     │      └──────┬───────┘
   └──────┬───────┘      └──────┬───────┘             │
          │                     │                     │
          ▼                     ▼                     ▼
   ┌─────────────────────────────────────────────────────────┐
   │  Rank 10 VISTA-CVI Integrity-Gating Layer (5 engines,   │
   │  NOT a 6th VISTA engine — AGENTS.md Invariant 1)        │
   │                                                         │
   │  Branch 1  IntegrityBoundGate    ρ_taint per box        │
   │  Branch 2  GapAwareByteTracker   gap-aware Kalman       │
   │  Branch 3  IndianAnprPlateReader RTO/BH-series voting   │
   │  Branch 4  CviEventTimelineCompiler drift-corrected IST │
   └──────────────────────────┬──────────────────────────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │ VistaCviAnalysisResult│
                    │ verdict, detections,│
                    │ tracks, plates,     │
                    │ timeline, CEIPL     │
                    └──────────┬────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
     Rank 14 UFREDF     Examiner Disposition   Rank 09 CSTV
     BSA Part-B dossier CONFIRMED/REJECTED/   (consumes VerifiedCaseTimeline)
                        INCONCLUSIVE/NOT_REVIEWED
```

### 1.3 Data-flow invariants (TRD § 23.15 / AGENTS.md §1.3)

1. **Exactly five VISTA engines, no sixth** — VISTA-CVI is a cross-cutting integrity-gating and composition layer over VRE, AFB, AVSC, VDF, VCI. It registers its own `engine_id="vista_cvi"` descriptor (stage `vision_integrity_gate`, queue `CPU_FORENSIC_HEAVY`) but owns no video-decoding raw-execution responsibility; it never duplicates the VRE decoder (AGENTS.md Invariant 1 — one shared VRE decoding implementation; no duplicate CCTV decoders).
2. **Conditional CCTV Profile activation** — CFITSA, OSD-clock, and multi-channel correlation features are enabled only when `cctv_profile_eligible == True` (AGENTS.md Invariant 2).
3. **Multi-signal CCTV corroboration** — a video is never classified as CCTV based solely on filename, extension, or isolated visual text overlays. At least two distinct signal categories must corroborate (AGENTS.md Invariant 3).
4. **Original exhibit immutability** — `ps05/engines/vista/cvi.py` re-opens its own reader via `EvidenceStreamHandle.open_reader()`; no shared cursor; no transcode/rewrite/overwrite (AGENTS.md Invariant 4).
5. **Cryptographic lineage** — every `IntegrityBoundDetection`, `GapAwareTrackSummary`, `IndianAnprPlateRecord`, and timeline event carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` (AGENTS.md Invariant 5).
6. **Integrity-mismatch halting** — CEIPL pre-decode dual-hash mismatch halts downstream vision processing and triggers critical alerts (AGENTS.md Invariant 6).
7. **Read-only inter-engine contract** — VISTA-CVI consumes VRE/VDF/VCI/AVSC findings as schema-gated read-only inputs and emits `VistaCviAnalysisResult` read-only outputs. No branch mutates any upstream artifact.
8. **Rank 09 → Rank 10 handoff** — `CviEventTimelineCompiler` consumes the Rank 09 CSTV `VerifiedCaseTimeline` (`AuthorizedCaptureTimeWindows`) and `CrystalClockDriftProfile` (δ_ppm) as verified inputs.

---

## 2. ρ_taint Integrity-Bound Detection Topology (Branch 1)

### 2.1 Taint ratio formulation

For a detection bounding box `B` (pixel set) and a tamper mask `M_tamper` (pixel set of regions flagged tampered by VDF deepfake analysis or VRE CFITSA temporal anomalies):

$$
\rho_{taint} = \frac{|B \cap M_{tamper}|}{|B|}
$$

- `|B|` = box area in pixels (`box_area_pixels`).
- `|B ∩ M_tamper|` = tampered pixel count inside the box (`tamper_overlap_pixels`).
- `ρ_taint ∈ [0, 1]`. `0` = fully authentic box; `1` = fully tampered box.

### 2.2 Integrity-bound gate

```
if rho_taint <= τ_taint (default 0.15):
    integrity_bound = True   # admissible in court output
    status = ADMISSIBLE
else:
    integrity_bound = False  # suppressed / downgraded
    status = INCONCLUSIVE
```

A detection whose box overlaps a tampered region beyond the threshold is **never** emitted as a confirmed court fact; it is reported as `INCONCLUSIVE` and the examiner reviews the underlying VDF/VRE evidence.

### 2.3 Determinism

`ρ_taint` is computed purely from the box coordinates and the tamper mask bitmask; identical frame bytes + identical tamper mask yield identical `ρ_taint` across runs and processes (REQ-R10-014). No randomization, no wall-clock dependence.

---

## 3. Gap-Aware Kalman Tracking Topology (Branch 2)

### 3.1 State model

Per-track Kalman filter with a constant-velocity model:

State: `x = [x, y, vx, vy]ᵀ` (centroid position + velocity in pixels/frame)

State transition:
$$x_k = F x_{k-1} + w_k, \quad F = \begin{bmatrix}1&0&1&0\\0&1&0&1\\0&0&1&0\\0&0&0&1\end{bmatrix}$$

Covariance prediction:
$$P_k = F P_{k-1} Fᵀ + Q$$

where `Q` is the process-noise covariance. On a measurement (matched detection), the standard Kalman update applies with measurement noise `R`; association uses a Mahalanobis-distance gate.

### 3.2 Gap handling (TRACK_BROKEN_AT_GAP)

When a track misses `g` consecutive frames (no detection re-associates within the gate):

- Predict forward `g` times via `x ← F·x`, `P ← F·P·Fᵀ + Q` per skipped frame — covariance inflates with gap length, so uncertainty grows the longer the gap.
- If `g > τ_gap` (default 8 frames) OR no re-association within the association gate → `broken_flag = True`, `TRACK_BROKEN_AT_GAP`.
- Broken tracks are **never** resurrected across a VRE scene-cut boundary; scene cuts reset all active tracks.
- `max_gap_frames` records the largest gap observed in the track; `gap_count` counts total missed-frame intervals.

A track that re-associates within `τ_gap` resumes normally (prediction corrected by measurement); a track beyond `τ_gap` is terminated as broken.

---

## 4. Indian ANPR RTO / BH-Series Position-Aware Voting (Branch 3)

### 4.1 Position-aware OCR confusion map

Indian license plates use characters that are visually confusable under OCR. The position-aware confusion map is applied per character position:

| OCR read | Position-aware candidates |
|---|---|
| `0` | `{0, O}` |
| `O` | `{0, O}` |
| `1` | `{1, I}` |
| `I` | `{1, I}` |
| `8` | `{8, B}` |
| `B` | `{8, B}` |
| `5` | `{5, S}` |
| `S` | `{5, S}` |

The correct candidate per position is chosen by voting under the Indian format constraint (see § 4.2), not by raw OCR score alone.

### 4.2 Format validation (CMVR 1989 / BH-series)

Indian plate formats enforced:

- **State-code (RTO) plates**: `<STATE><DISTRICT><SERIES><NUMBER>`, e.g. `DL01C1234` — 2-letter state/UT code, 2-digit district, 1-2 letter series, 1-4 digit number.
- **BH-series (Bharat) plates**: `<YY>BH####<X>` style for private vehicles portable across states (introduced MoRTH 2020), validated against the BH-series regex; state-agnostic.

A candidate plate is accepted only if it matches the applicable format regex **and** is co-located with a VCI vehicle track (bbox IoU > 0.5 with a tracked vehicle) and passes the integrity bound (`ρ_taint ≤ τ_taint`).

### 4.3 Position-weighted voting

For each character position `i`, OCR yields candidate set `C_i` with confidences. The selected plate maximizes:

$$
\text{plate}_{*} = \arg\max_{\text{plate} \in \text{format-compliant}} \sum_i w_i \cdot \text{conf}(c_i)
```

where `w_i` is a position weight (higher for the series/number positions that carry identity), and `conf(c_i)` is the position-aware-confusion-adjusted confidence. `plate_confidence` = normalized vote sum; per-char `confusion_applied` flags record whether the confusion map changed the OCR read.

---

## 5. Drift-Corrected IST Timeline Topology (Branch 4)

### 5.1 Drift-corrected IST mapping

Consumes the Rank 09 CSTV handoff: `VerifiedCaseTimeline` anchor `T_0` (UTC nanoseconds) and `CrystalClockDriftProfile` skew `δ_ppm` (parts per million). IST offset `ΔT_tz = +19800 s` (+05:30).

For a frame/PTS timestamp `PTS(t)`:

$$
T_{verified}(t) = T_0 + (1 + \delta_{ppm} \cdot 10^{-6}) \cdot PTS(t) + \Delta T_{tz}
```

- `T_0` = CSTV verified anchor (UTC ns).
- `δ_ppm` = device crystal drift from Rank 09 Kohno LP / RANSAC fit.
- `ΔT_tz` = +19800 s for IST (+05:30); configurable per timezone sweep if needed.
- Result `t_verified_utc_ns` converted to IST ISO-8601 (`+05:30`) for the dossier.

Uncertainty per event propagates from the CSTV interval radius plus the Kalman track covariance at that frame.

### 5.2 Temporal paradox escalation

If the drift-corrected timeline violates an Allen-style causal constraint (e.g., an event's verified time precedes the capture anchor, or plate/track ordering contradicts PTS order), the event is escalated as `TEMPORAL_PARADOX_*` and the `CviEventTimelineCompiler` emits a MUC-style explanation for the examiner.

---

## 6. Cross-Subsystem Integration Contracts

### 6.1 Rank 10 → Rank 09 (CSTV — consumed input)

`CviEventTimelineCompiler` reads the Rank 09 `VerifiedCaseTimeline`:

```python
class VerifiedCaseTimelineInput(BaseModel):
    evidence_id: str
    t_0_utc_ns: int                      # CSTV verified anchor (UTC ns)
    delta_ppm: float                     # CrystalClockDriftProfile skew (ppm)
    delta_tz_sec: int                    # +19800 for IST (+05:30)
    capture_time_windows: dict           # AuthorizedCaptureTimeWindows
    interval_nodes: list                 # TemporalIntervalNode[] (17 source categories)
```

Rank 10 treats these as verified, read-only inputs and applies the drift-corrected IST mapping. Rank 10 never recomputes Rank 09's clock drift.

### 6.2 Rank 10 → Rank 14 (UFREDF — produced output)

`VistaCviAnalysisResult` is handed to Rank 14 UFREDF for the Section 63 BSA / 65B IEA court-certified dossier. The `input_artifact_hash` on every sub-record binds the vision result to the WORM-sealed exhibit.

### 6.3 Rank 10 → Examiner Workbench (UFD/UFW)

Detection/track/plate/timeline records feed the examiner disposition management (`CONFIRMED`, `REJECTED`, `INCONCLUSIVE`, `NOT_REVIEWED`). High-`ρ_taint` detections and broken tracks default to `INCONCLUSIVE` pending manual review.

---

## 7. Zero-Placeholder Commitment

Every section above is fully specified: diagrams, ρ_taint formulation, Kalman state model, gap handling, position-aware OCR confusion map, CMVR/BH-series format rules, drift-corrected IST mapping, and cross-subsystem handoff contracts. There are no `TODO`, `TBD`, `...`, or placeholder markers. The mathematical formulations, Pydantic v2 schemas, SQLAlchemy DDL, and adversarial defenses are concrete in `trd.md`; runnable reference code and the pytest suite are in `implementation.md`.
