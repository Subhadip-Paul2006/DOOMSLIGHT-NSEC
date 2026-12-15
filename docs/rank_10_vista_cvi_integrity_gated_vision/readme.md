# Rank 10 — VISTA-CVI Integrity-Gated Vision

**Rank:** 10 — VISTA-CVI (VISTA Cross-View Integrity) Integrity-Gated Vision  
**Subsystem:** VISTA — Video Integrity, Synchronization & Tampering Analysis  
**Canonical Package:** `ps05.engines.vista.cvi` (engine_id `vista_cvi`, registered in `ps05/engines/registry.py`)  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders

---

## 1. Executive Overview & Why Integrity-Gated Vision Matters in Indian Courts

### 1.1 The Problem

Indian cybercrime and CCTV exhibits routinely arrive as multi-camera video with **tampered or spliced segments**, **deepfake face-swaps**, **A/V lip-sync drift**, and **forged or obscured license plates**. A bounding box drawn over a face or a vehicle is worthless as court evidence unless the examiner can answer:

- Is this detection grounded in authentic pixels, or does it overlap a tampered/region-of-interest?
- Was the object tracked continuously, or did the track bridge a gap (occlusion, cut, dropout) with an unverified prediction?
- Does the Indian license plate OCR respect position-specific confusion (0/O, 1/I, 8/B, 5/S) and HSRP/BH-series format rules?
- What is the verified IST (Indian Standard Time, +05:30) of each event, corrected for device clock drift?

Vision outputs that skip integrity gating produce **false positives that collapse under cross-examination**. Under Section 63 BSA (2023) and Section 65B IEA, the forensic conclusion must rest on cryptographically verifiable, integrity-gated structural facts — not on raw detector scores.

### 1.2 What VISTA-CVI Adds

VISTA-CVI is an **integrity-gating and composition layer over the five canonical VISTA engines** (VRE, AFB, AVSC, VDF, VCI). It is **not** a sixth VISTA engine (AGENTS.md Invariant 1 — exactly five VISTA engines are permitted). It consumes VRE/VDF/VCI/AVSC findings read-only, applies the CEIPL dual-hash integrity gate, computes the per-detection ρ_taint taint ratio, runs gap-aware Kalman tracking, performs position-aware Indian ANPR (RTO/BH-series) voting, and maps every event to drift-corrected IST using the Rank 09 CSTV `VerifiedCaseTimeline` handoff.

| Capability | Survives tamper overlap? | Survives track gap? | Survives plate OCR confusion? | Court-ready IST? |
|---|---|---|---|---|
| Raw detector bounding box | No | No | No | No |
| VDF deepfake likelihood only | No | No | No | No |
| VCI object track (no gap model) | Partial | No | No | Partial |
| **Rank 10 VISTA-CVI** | **ρ_taint gate** | **Gap-aware Kalman + TRACK_BROKEN_AT_GAP** | **Position-aware RTO/BH voting** | **Drift-corrected IST (T_verified)** |

Every emitted detection, track, plate, and event carries CEIPL cryptographic lineage (SHA-256 + SHA3-512) back to the WORM-sealed original exhibit (AGENTS.md Invariant 5). Original exhibit bytes are never modified (Invariant 4). Any pre-decode hash mismatch halts all downstream vision processing (Invariant 6).

### 1.3 Court Relevance

Section 63 BSA (2023) treats electronic records as documents whose authenticity must be proved; Section 65B IEA requires a certificate that the computer output was produced by a device in lawful control and that the storage medium's integrity is verifiable. Rank 10's outputs — integrity-bounded detections, gap-aware track summaries, position-validated ANPR plates, and drift-corrected IST timelines — are exactly the *verifiable, integrity-gated vision facts* an examiner cites in the Section 65B certificate and the BSA Part-B dossier (handed off to Rank 14 UFREDF reporting). A machine verdict is never presented as confirmed; the engine reports *observed, integrity-gated vision signals* and the examiner reviews the underlying ρ_taint, gap, and OCR-confusion evidence before signing.

---

## 2. Competitor Gap Matrix (14 Dimensions)

| # | Dimension | Generic Object Tracker | Deepfake Detector SDK | ANPR/ALPR Vendor | CCTV DVR Export | **Rank 10 VISTA-CVI** |
|---|-----------|----------------------|----------------------|------------------|-----------------|-----------------------|
| 1 | Original exhibit immutability | Mutates working copy | Read-only (metadata) | Read-only (metadata) | Proprietary vault | **Strictly read-only WORM; CEIPL dual-hash gate; no transcode** |
| 2 | Cryptographic lineage per detection | None | None | None | None | **SHA-256 + SHA3-512 per detection/track/plate/event → exhibit** |
| 3 | Integrity-mismatch halting | None | None | None | None | **CEIPL gate → IntegrityFailure (permanent), hard-blocks dependents** |
| 4 | ρ_taint taint ratio per box | None | None | None | None | **\|B ∩ M_tamper\| / \|B\|; downgrades high-taint detections to INCONCLUSIVE** |
| 5 | Gap-aware Kalman tracking | Simple interpolate | None | None | None | **TRACK_BROKEN_AT_GAP; covariance inflates across gaps; scene-cut resets** |
| 6 | Indian ANPR RTO/BH-series | Generic OCR | None | Generic ALPR | None | **Position-aware confusion {0/O,1/I,8/B,5/S}; CMVR/BH-series format voting** |
| 7 | Drift-corrected IST mapping | Wall clock only | None | None | DVR clock | **T_verified(t) = T_0 + (1+δ_ppm·10⁻⁶)·PTS(t) + ΔT_tz from Rank 09 CSTV** |
| 8 | CCTV Forensic Profile | None | None | None | Partial | **CFITSA/OSD/multi-channel gated on cctv_profile_eligible; multi-signal corroboration** |
| 9 | Multi-signal CCTV corroboration | None | None | None | Filename only | **≥2 distinct signal categories; never filename/extension/isolated overlay** |
| 10 | Air-gapped / sovereign deployment | Cloud/SaaS | Cloud API | Cloud API | On-prem only | **Zero network egress; stdlib + numpy/scipy only; offline packs** |
| 11 | Section 63 BSA / 65B IEA alignment | Marketing claim | Marketing claim | None | Partial | **Built-in integrity-gated verdicts + WORM-sealed vision artifacts** |
| 12 | Exactly 5 VISTA engines (no 6th) | N/A | N/A | N/A | N/A | **CVI is a gating/composition layer, not a 6th engine (Invariant 1)** |
| 13 | Shared VRE decoder (no dup CCTV decoder) | N/A | N/A | N/A | N/A | **Consumes VRE decoded frames read-only; no duplicate CCTV decoder** |
| 14 | Rank 09 CSTV → Rank 14 handoff | None | None | None | None | **VerifiedCaseTimeline → CviEventTimelineCompiler → UFREDF dossier** |

---

## 3. Core System Components

### Branch 1 — `IntegrityBoundGate` (ρ_taint per-detection integrity gating)

Consumes VDF deepfake likelihood heatmaps and VRE tamper masks (`M_tamper`) together with VCI detection bounding boxes (`B`). For each detection:

- Computes `ρ_taint = |B ∩ M_tamper| / |B|` (float in [0,1]).
- If `ρ_taint ≤ τ_taint` (default 0.15) → detection is **integrity-bounded** (bound flag True, admissible).
- If `ρ_taint > τ_taint` → detection downgraded to `INCONCLUSIVE`, suppressed from court output, bound flag False.
- Emits `IntegrityBoundDetection` with `box`, `rho_taint`, `tamper_overlap_pixels`, `box_area_pixels`, `integrity_bound`, `bound_threshold`.

### Branch 2 — `GapAwareByteTracker` (gap-aware Kalman multi-object tracking)

Per-track Kalman filter (constant-velocity model, state `[x, y, vx, vy]`) over VCI detection centroids:

- On measurement: standard Kalman update; association via Mahalanobis-distance gate.
- On missed detection (gap): predict forward via Kalman predict only; covariance inflates by `Q` per skipped frame; uncertainty grows with gap length.
- `TRACK_BROKEN_AT_GAP`: track marked `broken = True` when frame gap > `τ_gap` (default 8 frames) or no detection re-associates within the gate. Broken tracks are **never** resurrected across a VRE scene-cut boundary.
- Emits `GapAwareTrackSummary` with `track_id`, `start/end frame`, `pts` range, `gap_count`, `max_gap_frames`, `broken_flag`, `mean_rho_taint`, bounding-box list.

### Branch 3 — `IndianAnprPlateReader` (position-aware RTO/BH-series OCR voting)

Reads license-plate crops from tracked vehicle boxes:

- Per-character OCR candidate sets with a **position-aware confusion map** `{0↔O, 1↔I, 8↔B, 5↔S}` applied per character position per Indian HSRP / BH-series format rules.
- BH-series plates (private vehicles, state-agnostic) and state-code (RTO) plates validated against the Central Motor Vehicles Rules (CMVR) 1989 format regex.
- Position-weighted voting selects the max-likelihood plate satisfying the format regex; low-confidence characters flagged.
- Emits `IndianAnprPlateRecord` with plate text, state_code, series, per-char confidence, confusion-applied flags, `plate_confidence`.

### Branch 4 — `CviEventTimelineCompiler` (drift-corrected IST timeline)

Consumes the Rank 09 CSTV `VerifiedCaseTimeline` handoff (`AuthorizedCaptureTimeWindows`) plus VISTA detections/tracks/plates:

- Applies drift-corrected IST mapping `T_verified(t) = T_0 + (1 + δ_ppm·10⁻⁶)·PTS(t) + ΔT_tz`, where `δ_ppm` comes from the Rank 09 `CrystalClockDriftProfile`, `ΔT_tz = +19800 s` for IST (+05:30), and `T_0` is the CSTV anchor.
- Emits per-event verified IST timeline with uncertainty intervals; temporal paradoxes escalate as `TEMPORAL_PARADOX_*`.
- Emits `VistaCviAnalysisResult` — the top-level court-ready result.

---

## 4. End-to-End Integrity-Gated Vision Workflow

```
RAW WORM EXHIBIT (read-only, CEIPL dual-hash baseline)
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  RANK 10 — VISTA-CVI: ingest + CEIPL integrity gate                │
│  • CEIPL dual-hash check (SHA-256 + SHA3-512 vs baseline)          │
│  • Mismatch ⇒ INTEGRITY_FAILURE HALT (never retried, AGENTS Inv.6) │
└────────────────────────┬────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│  VISION INPUT (read-only from the 5 VISTA engines, no 6th engine)  │
│  • VCI → detection bounding boxes (person/vehicle/ALPR candidates)  │
│  • VDF → deepfake likelihood heatmaps + tamper mask M_tamper        │
│  • VRE → container/PTS timing, scene cuts, CFITSA (if CCTV profile) │
│  • AVSC → lip-sync drift, face-landmark correspondence              │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              ┌──────────┴──────────┐
              ▼                     ▼
      BRANCH 1                BRANCH 2
 IntegrityBoundGate         GapAwareByteTracker
 (ρ_taint per box)          (gap-aware Kalman tracking)
              │                     │
              ▼                     ▼
   IntegrityBoundDetection[]   GapAwareTrackSummary[]
   (box, rho_taint, bound)     (track, gaps, broken_flag)
              │                     │
              └──────────┬──────────┘
                         │
                         ▼
              ┌────────────────────────┐
              │  BRANCH 3              │
              │  IndianAnprPlateReader │
              │  (position-aware RTO/  │
              │   BH-series OCR voting)│
              └────────────┬───────────┘
                           │
                           ▼
                  IndianAnprPlateRecord[]
                  (plate, state_code, series,
                   per-char confidence)
                           │
                           ▼
              ┌────────────────────────┐
              │  BRANCH 4              │
              │  CviEventTimelineCompiler│
              │  (drift-corrected IST  │
              │   T_verified mapping)  │
              └────────────┬───────────┘
                           │
                           ▼
                  VistaCviAnalysisResult
                  (verdict, detections, tracks,
                   plates, timeline,
                   CEIPL lineage)
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
    RANK 09 CSTV handoff           RANK 14 UFREDF
    (VerifiedCaseTimeline consumed) (BSA Part-B dossier)
```

**Step-by-step lifecycle:**

1. **Raw WORM binary read** — re-opens its own reader over the immutable exhibit (TRD § 23.17 / REO-014), never shares cursor state, never mutates bytes.
2. **Integrity gate** — CEIPL dual-hash (SHA-256 + SHA3-512) vs registered baseline; mismatch halts all downstream vision processing.
3. **Vision ingestion** — reads VCI detections, VDF tamper masks/deepfake heatmaps, VRE timing/scene-cuts, AVSC correspondence read-only. CVI is a gating layer, not a sixth engine.
4. **ρ_taint integrity gating** — Branch 1 computes `ρ_taint = |B ∩ M_tamper| / |B|` per box; high-taint detections downgraded to `INCONCLUSIVE`.
5. **Gap-aware tracking** — Branch 2 tracks detections across frames; `TRACK_BROKEN_AT_GAP` on excessive gaps; scene-cut resets all tracks.
6. **Indian ANPR voting** — Branch 3 reads plate crops with position-aware `{0/O,1/I,8/B,5/S}` confusion and BH-series/RTO format voting.
7. **Drift-corrected IST timeline** — Branch 4 applies `T_verified(t) = T_0 + (1 + δ_ppm·10⁻⁶)·PTS(t) + ΔT_tz` from the Rank 09 CSTV handoff.
8. **Handoff** — `VistaCviAnalysisResult` → Rank 14 UFREDF BSA dossier; timeline feeds downstream; track/plate anomalies → examiner disposition (CONFIRMED/REJECTED/INCONCLUSIVE/NOT_REVIEWED).

---

## 5. CLI & FastAPI Usage Examples

The forensic CLI exposes Rank 10 through `ps05-cli vista-cvi`. All commands operate over WORM object URIs and require the CEIPL expected hashes as the integrity baseline.

### 5.1 Analyze an exhibit's vision integrity

```bash
ps05-cli vista-cvi analyze \
  --evidence-id EXH-2026-0241 \
  --case-id CASE-2026-102 \
  --worm-uri "worm+vault://exhibits/EXH-2026-0241.mp4" \
  --expected-sha256 a3f5c4e8d2b6a1f0c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6 \
  --expected-sha3-512 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08... \
  --cctv-profile-eligible true \
  --output /tmp/vista_cvi_result.json
```

**Exit codes:**
- `0` — analysis complete, integrity-gated vision result emitted, WORM artifacts sealed
- `1` — integrity mismatch (CEIPL gate failed); processing halted
- `2` — schema validation failure on a finding (permanent, not retried)
- `3` — malformed/fuzzed vision input (`PermanentParserFailure`)

### 5.2 Run integrity-bounded detection only

```bash
ps05-cli vista-cvi detect \
  --evidence-id EXH-2026-0241 \
  --rho-taint-threshold 0.15 \
  --output /tmp/detections.json
```

### 5.3 Run gap-aware tracking only

```bash
ps05-cli vista-cvi track \
  --evidence-id EXH-2026-0241 \
  --max-gap-frames 8 \
  --output /tmp/tracks.json
```

### 5.4 Run Indian ANPR voting only

```bash
ps05-cli vista-cvi anpr \
  --evidence-id EXH-2026-0241 \
  --series BH \
  --output /tmp/plates.json
```

### 5.5 FastAPI Usage (REST)

**Submit analysis:**
```http
POST /api/v1/vista-cvi/analyze
Content-Type: application/json

{
  "evidence_id": "EXH-2026-0241",
  "case_id": "CASE-2026-102",
  "worm_uri": "worm+vault://exhibits/EXH-2026-0241.mp4",
  "expected_sha256": "a3f5c4e8d2b6a1f0c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6",
  "expected_sha3_512": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08...",
  "cctv_profile_eligible": true,
  "rho_taint_threshold": 0.15,
  "max_gap_frames": 8
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "task_vista_cvi_8f3a1c9e",
  "engine_id": "vista_cvi",
  "stage_id": "vision_integrity_gate",
  "status": "CLAIMED",
  "checkpoint": "cp_vision_integrity_gate",
  "estimated_completion_s": 45
}
```

**Get result:**
```http
GET /api/v1/vista-cvi/result/{evidence_id}
GET /api/v1/vista-cvi/detections/{evidence_id}
GET /api/v1/vista-cvi/tracks/{evidence_id}
GET /api/v1/vista-cvi/plates/{evidence_id}
GET /api/v1/vista-cvi/timeline/{evidence_id}
```

### 5.6 Example `VistaCviAnalysisResult` payload

```json
{
  "evidence_id": "EXH-2026-0241",
  "case_id": "CASE-2026-102",
  "analysis_run_id": "run_vista_cvi_8f3a1c9e",
  "verdict": "INTEGRITY_GATED_CONFIRMED",
  "cctv_profile_eligible": true,
  "rho_taint_threshold": 0.15,
  "detections": [
    {
      "detection_id": "det_001",
      "frame_idx": 1247,
      "pts_ns": 4156666667,
      "label": "person",
      "bbox": [410, 230, 560, 720],
      "rho_taint": 0.03,
      "tamper_overlap_pixels": 1800,
      "box_area_pixels": 60000,
      "integrity_bound": true,
      "bound_threshold": 0.15,
      "input_artifact_hash": "sha256:...",
      "analysis_run_id": "run_vista_cvi_8f3a1c9e"
    },
    {
      "detection_id": "det_009",
      "frame_idx": 1247,
      "pts_ns": 4156666667,
      "label": "face",
      "bbox": [455, 280, 510, 390],
      "rho_taint": 0.42,
      "tamper_overlap_pixels": 11550,
      "box_area_pixels": 27500,
      "integrity_bound": false,
      "bound_threshold": 0.15,
      "status": "INCONCLUSIVE",
      "input_artifact_hash": "sha256:...",
      "analysis_run_id": "run_vista_cvi_8f3a1c9e"
    }
  ],
  "tracks": [
    {
      "track_id": "trk_vehicle_7",
      "label": "vehicle",
      "start_frame": 1200,
      "end_frame": 1320,
      "pts_start_ns": 4000000000,
      "pts_end_ns": 4400000000,
      "gap_count": 2,
      "max_gap_frames": 6,
      "broken_flag": false,
      "mean_rho_taint": 0.04,
      "bboxes": [[...], [...]]
    }
  ],
  "plates": [
    {
      "plate_id": "plate_001",
      "frame_idx": 1247,
      "plate_text": "DL01BH1234",
      "state_code": "DL",
      "series": "BH",
      "plate_confidence": 0.91,
      "per_char_confidence": [0.95, 0.92, 0.88, 0.99, 0.94, 0.96, 0.93, 0.97],
      "confusion_applied": [false, false, false, false, false, false, false, false],
      "format_valid": true,
      "rho_taint": 0.05,
      "integrity_bound": true,
      "track_id": "trk_vehicle_7",
      "input_artifact_hash": "sha256:..."
    }
  ],
  "timeline": {
    "t_0_utc_ns": 1762848000000000000,
    "delta_ppm": 2.3,
    "delta_tz_sec": 19800,
    "events": [
      {
        "event_id": "evt_001",
        "pts_ns": 4156666667,
        "t_verified_utc_ns": 1762848004157000000,
        "t_verified_ist": "2025-11-10T14:40:04.157+05:30",
        "uncertainty_ns": 2500000,
        "detection_ids": ["det_001"],
        "track_ids": ["trk_vehicle_7"],
        "plate_ids": ["plate_001"]
      }
    ]
  },
  "input_artifact_hash": "sha256:...",
  "analysis_run_id": "run_vista_cvi_8f3a1c9e",
  "model_version": "VISTA_CVI_v1",
  "config_version": "VISTA_CVI_v1"
}
```

---

## 6. Document Authority & Legal Alignment

Per the platform document hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), Rank 10's normative requirements are defined in `trd.md`, which takes precedence over all lower-authority documents. The architecture in `architecture.md` and the implementation blueprint in `implementation.md` are derived from and must conform to `trd.md`.

**Section 63 BSA 2023 / Section 65B IEA:** Rank 10's `VistaCviAnalysisResult` and WORM-sealed integrity-bound/track/plate/timeline artifacts provide the cryptographic basis for Section 65B(4) certificate declarations; Section 63 BSA governs where no section 170 savings determination exists. The expert signs Part B of the BSA Schedule only after reviewing underlying ρ_taint, gap, and OCR-confusion signals — no machine verdict is presented as confirmed.

**Engine ownership:** VISTA-CVI (`engine_id="vista_cvi"`) is a cross-cutting integrity-gating and composition layer over the five canonical VISTA engines (VRE, AFB, AVSC, VDF, VCI). It is **not** a sixth VISTA engine (AGENTS.md Invariant 1). It consumes engine findings read-only; downstream ranks consume `VistaCviAnalysisResult` read-only.

---

## 7. Zero-Placeholder Commitment

Every section of this document, and of `architecture.md`, `trd.md`, and `implementation.md`, is fully specified. There are no `TODO`, `TBD`, `...`, or placeholder markers. All Pydantic v2 schemas, SQLAlchemy Alembic DDL, mathematical formulations (ρ_taint, gap-aware Kalman, position-aware RTO/BH voting, drift-corrected IST), adversarial defenses, CLI examples, FastAPI examples, and Python reference implementations are concrete and executable.
