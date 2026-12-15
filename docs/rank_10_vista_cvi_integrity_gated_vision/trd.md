# Rank 10 — VISTA-CVI Integrity-Gated Vision: Technical Requirements

**Rank:** 10 — VISTA-CVI (VISTA Cross-View Integrity) Integrity-Gated Vision  
**Canonical Package:** `ps05.engines.vista.cvi` (engine_id `vista_cvi`, registered in `ps05/engines/registry.py`)  
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Status:** Complete specification — zero placeholders

All requirements below are testable. Every schema, DDL, formula, threshold, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.

---

## 1. Testable Requirements (REQ-R10-001 .. REQ-R10-030)

### Registry, execution & engine-ownership invariants

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-001** | The `vista_cvi` engine is registered exactly once in `ps05/engines/registry.py` under descriptor `VISTA_CVI_DESCRIPTOR`, `ExecType.CPU`, queue `CPU_FORENSIC_HEAVY`, timeout 300s, checkpoint `cp_vision_integrity_gate`, retry class `TRANSIENT_STORAGE_FAILURE` only, `workload_class="vision_integrity_gate"`, `profile_ref="RES_CPU_FORENSIC_HEAVY"`, `model_version="VISTA_CVI_v1"`, `config_version="VISTA_CVI_v1"`. | AGENTS.md §1.3 Invariant 1 | `build_default_registry()` + `registry.get("vista_cvi")` |
| **REQ-R10-002** | No second engine may register `(stage_id="vision_integrity_gate", queue_name="CPU_FORENSIC_HEAVY")` or `engine_id="vista_cvi"`; the registry raises `EngineRegistrationError` on any duplicate. | AGENTS.md §1.3 Invariant 1 | `EngineRegistry.register` duplicate-row test |
| **REQ-R10-003** | Every consumer obtains its own cursor via `handle.open_reader()` (REO-014); Rank 10 never mutates a shared reader or another pass's cursor. | AGENTS.md §1.3 Invariant 2 | REO-014 independent-reader test |
| **REQ-R10-004** | VISTA-CVI is a cross-cutting integrity-gating and composition layer over the five canonical VISTA engines (VRE, AFB, AVSC, VDF, VCI). It is **not** a sixth VISTA engine; it owns no video-decoding raw-execution responsibility and never duplicates the shared VRE decoder. | AGENTS.md §1.3 Invariant 1 | Engine-ownership audit; exactly five VISTA engines present |
| **REQ-R10-005** | Conditional CCTV Profile activation: CFITSA, OSD-clock-OCR, and multi-channel correlation features are enabled only when `cctv_profile_eligible == True`; disabled by default. | AGENTS.md §1.3 Invariant 2 | CCTV-profile flag gating test |

### Integrity gate, exhibit immutability, cryptographic lineage, CCTV corroboration, air-gap

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-006** | Before any vision processing, SHA-256 + SHA3-512 are computed over the raw exhibit bytes (CEIPL pre-decode dual-hash gate) against `ctx.input_artifact_hash`; a mismatch raises `IntegrityFailure` (permanent, never retried) and hard-blocks all downstream dependents. | AGENTS.md §1.3 Invariant 6 | CEIPL gate mismatch test |
| **REQ-R10-007** | Seized exhibit bytes are never modified, transcoded, or overwritten; all vision artifacts are derived, digest-verified, and keyed to the parent `evidence_id`. | AGENTS.md §1.3 Invariant 4 | Original immutability test |
| **REQ-R10-008** | Every emitted `IntegrityBoundDetection`, `GapAwareTrackSummary`, `IndianAnprPlateRecord`, and timeline event carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` — the CEIPL trust surface. | AGENTS.md §1.3 Invariant 5 | Finding provenance field test |
| **REQ-R10-009** | Multi-signal CCTV corroboration: a video is never classified as CCTV based solely on filename, extension, or isolated visual text overlays; at least two distinct signal categories must corroborate before CCTV-specific features are trusted. | AGENTS.md §1.3 Invariant 3 | Multi-signal CCTV classification test |
| **REQ-R10-010** | Air-gap: module imports only stdlib + numpy/scipy local linear algebra; no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`. | AGENTS.md §1.3 Invariant (air-gap) | Air-gap import test |

### ρ_taint integrity-bound detection (Branch 1)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-011** | Per detection bounding box `B` and VDF/VRE tamper mask `M_tamper`, compute `ρ_taint = |B ∩ M_tamper| / |B|` as a `float` in `[0, 1]`; `box_area_pixels = |B|`, `tamper_overlap_pixels = |B ∩ M_tamper|`. | Architecture §2.1 | ρ_taint computation test (injected masks) |
| **REQ-R10-012** | Emits `IntegrityBoundDetection` schema with fields: `detection_id`, `frame_idx`, `pts_ns`, `label`, `bbox` (list[4 int]), `box_area_pixels`, `tamper_overlap_pixels`, `rho_taint`, `integrity_bound` (bool), `bound_threshold` (float), `status` (`ADMISSIBLE`|`INCONCLUSIVE`), plus the six CEIPL provenance fields. | Architecture §2 | Pydantic schema validation test |
| **REQ-R10-013** | Integrity-bound gate: if `ρ_taint > τ_taint` (default `0.15`) → `integrity_bound=False`, `status=INCONCLUSIVE`, detection suppressed from court output; if `ρ_taint ≤ τ_taint` → `integrity_bound=True`, `status=ADMISSIBLE`. | Architecture §2.2 | Gate threshold boundary test (0.14 vs 0.16) |
| **REQ-R10-014** | Deterministic: identical frame bytes + identical tamper mask yield identical `ρ_taint` across repeated runs and across processes; no randomization, no wall-clock dependence. | Architecture §2.3 | Determinism test |
| **REQ-R10-015** | `IntegrityBoundDetection` carries full CEIPL provenance: `evidence_id`, `frame_idx`, `pts_ns`, `input_artifact_hash`, `analysis_run_id`. | REQ-R10-008 | Provenance field presence test |

### Gap-aware Kalman tracking (Branch 2)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-016** | `GapAwareByteTracker` runs one constant-velocity Kalman filter per track ID with state `x = [x, y, vx, vy]ᵀ`, transition matrix `F = [[1,0,1,0],[0,1,0,1],[0,0,1,0],[0,0,0,1]]`, prediction `P ← F·P·Fᵀ + Q`, standard Kalman update on matched detections, association via Mahalanobis-distance gate. | Architecture §3.1 | Kalman predict/update test |
| **REQ-R10-017** | `TRACK_BROKEN_AT_GAP`: when a track misses `g` consecutive frames with no re-association within the association gate, and either `g > τ_gap` (default `8` frames) or re-association fails → `broken_flag=True`; the track is terminated. | Architecture §3.2 | Gap-break threshold test |
| **REQ-R10-018** | Gap-aware prediction: across a gap of `g` frames, predict forward `g` times (predict-only, no measurement update); covariance inflates by `Q` per skipped frame so uncertainty grows with gap length; `max_gap_frames` records the largest gap, `gap_count` counts missed-frame intervals. | Architecture §3.2 | Gap inflation test |
| **REQ-R10-019** | Scene-cut reset: a VRE scene-cut boundary resets all active tracks; broken tracks are never resurrected across a scene cut. A track re-associating within `τ_gap` resumes normally (prediction corrected by measurement). | Architecture §3.2 | Scene-cut reset test |
| **REQ-R10-020** | Emits `GapAwareTrackSummary` with fields: `track_id`, `label`, `start_frame`, `end_frame`, `pts_start_ns`, `pts_end_ns`, `gap_count`, `max_gap_frames`, `broken_flag` (bool), `mean_rho_taint` (float), `bboxes` (list[list[4 int]]), plus CEIPL provenance fields. | Architecture §3 | Pydantic schema validation test |

### Indian ANPR RTO / BH-series position-aware voting (Branch 3)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-021** | `IndianAnprPlateRecord` schema with fields: `plate_id`, `frame_idx`, `plate_text`, `state_code`, `series` (`BH`\|`RTO`\|`OTHER`), `plate_confidence` (float in [0,1]), `per_char_confidence` (list[float]), `confusion_applied` (list[bool]), `format_valid` (bool), `rho_taint`, `integrity_bound` (bool), `track_id`, plus CEIPL provenance fields. | Architecture §4 | Pydantic schema validation test |
| **REQ-R10-022** | Position-aware OCR confusion map applied per character position: `{0↔O, 1↔I, 8↔B, 5↔S}`. Position-weighted voting selects the max-likelihood plate satisfying the applicable Indian format regex (state-code RTO or BH-series); `confusion_applied[i]` records whether the confusion map changed the OCR read at position `i`. | Architecture §4.1–4.3 | Confusion-map voting test |
| **REQ-R10-023** | HSRP / BH-series validation: plate format checked against Central Motor Vehicles Rules (CMVR) 1989 state-code format and MoRTH BH-series regex; `format_valid=False` for non-conforming plates; chromium/hologram HSRP heuristics recorded where inspectable. | Architecture §4.2 | Format validation test (valid vs invalid plates) |
| **REQ-R10-024** | `plate_confidence` = normalized position-weighted vote sum; low-confidence characters flagged via `per_char_confidence` below a configured threshold. | Architecture §4.3 | Confidence computation test |
| **REQ-R10-025** | Cross-modal gating: an ANPR record is accepted only if co-located with a VCI vehicle track (bbox IoU > 0.5 with a tracked vehicle) **and** passes the integrity bound (`ρ_taint ≤ τ_taint`); otherwise `integrity_bound=False`. | Architecture §4.2 | IoU + integrity-bound gating test |

### Drift-corrected IST timeline & top-level result (Branch 4)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-026** | Drift-corrected IST mapping: `T_verified(t) = T_0 + (1 + δ_ppm·10⁻⁶)·PTS(t) + ΔT_tz`, where `T_0` is the Rank 09 CSTV verified anchor (UTC ns), `δ_ppm` is the Rank 09 `CrystalClockDriftProfile` skew, `ΔT_tz = +19800` s for IST (+05:30). Output `t_verified_utc_ns` and IST ISO-8601 (`+05:30`). | Architecture §5.1 | IST mapping test (injected δ_ppm, PTS) |
| **REQ-R10-027** | `CviEventTimelineCompiler` consumes the Rank 09 CSTV `VerifiedCaseTimeline` (`AuthorizedCaptureTimeWindows`, `T_0`, `δ_ppm`) plus VISTA detections/tracks/plates; emits per-event verified IST timeline with uncertainty intervals; causal violations escalate as `TEMPORAL_PARADOX_*` with a MUC-style examiner explanation. | Architecture §5 | Timeline compiler test |
| **REQ-R10-028** | Emits `VistaCviAnalysisResult` top-level result with fields: `evidence_id`, `case_id`, `analysis_run_id`, `verdict`, `cctv_profile_eligible` (bool), `rho_taint_threshold` (float), `detections` (list[IntegrityBoundDetection]), `tracks` (list[GapAwareTrackSummary]), `plates` (list[IndianAnprPlateRecord]), `timeline` (dict), `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`. | Architecture §5 / §6 | Top-level result test |

### Schemas, persistence, air-gap reaffirmation, zero placeholders

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R10-029** | Pydantic v2 frozen schemas `IntegrityBoundDetection`, `GapAwareTrackSummary`, `IndianAnprPlateRecord`, `VistaCviAnalysisResult` live under `ps05/engines/models/` with `ConfigDict(frozen=True)`; SQLAlchemy 2.0 ORM tables + Alembic migration for `vista_cvi_analysis_runs`, `vista_cvi_integrity_bounds`, `vista_cvi_tracks`, `vista_cvi_anpr_plates`, `vista_cvi_event_timeline`; any `ValidationError` surfaces as `SCHEMA_VALIDATION_FAILURE` (permanent). | TRD §3 | Schema validation + Alembic upgrade/downgrade test |
| **REQ-R10-030** | No placeholders (`TODO`, `TBD`, `...`, `pass`-stubs) appear in any requirement, schema, contract, or algorithm; offline pytest suite runs at exit code 0 without network. | Platform convention | Zero-placeholder grep + pytest suite |

---

## 2. Mathematical Formulations

### 2.1 ρ_taint integrity taint ratio

For detection bounding box `B` (pixel set) and tamper mask `M_tamper` (pixel set flagged tampered by VDF deepfake analysis or VRE CFITSA temporal anomalies):

$$\rho_{taint} = \frac{|B \cap M_{tamper}|}{|B|}$$

where `|B| = box_area_pixels` and `|B ∩ M_tamper| = tamper_overlap_pixels`. `ρ_taint ∈ [0, 1]`; `0` = fully authentic box, `1` = fully tampered box. Integrity-bound gate: `integrity_bound = (ρ_taint ≤ τ_taint)` with `τ_taint = 0.15` default.

### 2.2 Gap-aware Kalman tracking

Constant-velocity per-track model:

$$x_k = F x_{k-1} + w_k, \quad F = \begin{bmatrix}1&0&1&0\\0&1&0&1\\0&0&1&0\\0&0&0&1\end{bmatrix}$$

$$P_k = F P_{k-1} Fᵀ + Q$$

Prediction-only across a gap of `g` frames inflates `P` by `Q` per skipped frame. Association via Mahalanobis-distance gate; `TRACK_BROKEN_AT_GAP` when gap `g > τ_gap` (default 8) or re-association fails. Scene-cut boundaries reset all tracks; broken tracks are never resurrected across a scene cut.

### 2.3 Position-aware RTO / BH-series voting

Per-character OCR confusion map `{0↔O, 1↔I, 8↔B, 5↔S}` applied at each character position `i`. For candidate plate `p` with per-position confidences `conf(c_i)` and position weights `w_i`:

$$\text{plate}_{*} = \arg\max_{p \in \text{format-compliant}} \sum_i w_i \cdot conf(c_i)$$

`plate_confidence` = normalized vote sum; `format_valid` requires match to CMVR 1989 state-code format or MoRTH BH-series regex. Cross-modal gate: IoU > 0.5 with a VCI vehicle track **and** `ρ_taint ≤ τ_taint`.

### 2.4 Drift-corrected IST mapping

Consuming the Rank 09 CSTV handoff anchor `T_0` (UTC ns) and skew `δ_ppm` (ppm), with IST offset `ΔT_tz = +19800` s (+05:30):

$$T_{verified}(t) = T_0 + (1 + \delta_{ppm} \cdot 10^{-6}) \cdot PTS(t) + \Delta T_{tz}$$

Output `t_verified_utc_ns` converted to IST ISO-8601 (`+05:30`). Uncertainty per event propagates from the CSTV interval radius plus Kalman track covariance at that frame. Causal violations escalate as `TEMPORAL_PARADOX_*`.

---

## 3. Schemas & Persistence

### 3.1 Pydantic v2 JSON schemas (frozen)

All models live in `ps05/engines/models/` and are validated at the output-schema gate (`EngineTask.run` in `ps05/engines/base.py`). A finding failing validation is `SCHEMA_VALIDATION_FAILURE`, never silently emitted. All use `ConfigDict(frozen=True)`.

**`IntegrityBoundDetection`** — one integrity-bounded detection:
| Field | Type | Constraint |
|---|---|---|
| `detection_id` | `str` | `min_length=1` |
| `frame_idx` | `int` | `ge=0` |
| `pts_ns` | `int` | UTC nanoseconds |
| `label` | `str` | `min_length=1` (person/vehicle/face/plate/…) |
| `bbox` | `list[int]` | exactly 4 ints `[x1, y1, x2, y2]` |
| `box_area_pixels` | `int` | `ge=0` |
| `tamper_overlap_pixels` | `int` | `ge=0`, `≤ box_area_pixels` |
| `rho_taint` | `float` | `0.0 ≤ x ≤ 1.0` |
| `integrity_bound` | `bool` | `ρ_taint ≤ τ_taint` |
| `bound_threshold` | `float` | default `0.15` |
| `status` | `str` | `ADMISSIBLE`\|`INCONCLUSIVE` |
| `evidence_id` / `case_id` / `analysis_run_id` | `str` | CEIPL lineage |
| `input_artifact_hash` / `model_version` / `config_version` | `str` | CEIPL trust surface |

**`GapAwareTrackSummary`** — one tracked object across frames:
| Field | Type | Constraint |
|---|---|---|
| `track_id` | `str` | `min_length=1` |
| `label` | `str` | `min_length=1` |
| `start_frame` / `end_frame` | `int` | `ge=0`, `end_frame ≥ start_frame` |
| `pts_start_ns` / `pts_end_ns` | `int` | UTC nanoseconds |
| `gap_count` | `int` | `ge=0` |
| `max_gap_frames` | `int` | `ge=0` |
| `broken_flag` | `bool` | `TRACK_BROKEN_AT_GAP` |
| `mean_rho_taint` | `float` | `0.0 ≤ x ≤ 1.0` |
| `bboxes` | `list[list[int]]` | each inner list 4 ints |
| `evidence_id` / `case_id` / `analysis_run_id` | `str` | CEIPL lineage |
| `input_artifact_hash` / `model_version` / `config_version` | `str` | CEIPL trust surface |

**`IndianAnprPlateRecord`** — one validated Indian license plate:
| Field | Type | Constraint |
|---|---|---|
| `plate_id` | `str` | `min_length=1` |
| `frame_idx` | `int` | `ge=0` |
| `plate_text` | `str` | `min_length=1` |
| `state_code` | `str` | 2-letter RTO/UT code or `""` for BH-series |
| `series` | `str` | `BH`\|`RTO`\|`OTHER` |
| `plate_confidence` | `float` | `0.0 ≤ x ≤ 1.0` |
| `per_char_confidence` | `list[float]` | each `0.0 ≤ x ≤ 1.0`, length = len(plate_text) |
| `confusion_applied` | `list[bool]` | length = len(plate_text) |
| `format_valid` | `bool` | CMVR/BH-series regex match |
| `rho_taint` | `float` | `0.0 ≤ x ≤ 1.0` |
| `integrity_bound` | `bool` | `ρ_taint ≤ τ_taint` |
| `track_id` | `str | None` | linked VCI vehicle track |
| `evidence_id` / `case_id` / `analysis_run_id` | `str` | CEIPL lineage |
| `input_artifact_hash` / `model_version` / `config_version` | `str` | CEIPL trust surface |

**`VistaCviAnalysisResult`** — top-level court-ready result:
| Field | Type | Constraint |
|---|---|---|
| `evidence_id` | `str` | `min_length=1` |
| `case_id` | `str` | `min_length=1` |
| `analysis_run_id` | `str` | `min_length=1` |
| `verdict` | `str` | `INTEGRITY_GATED_CONFIRMED`\|`INTEGRITY_GATED_INCONCLUSIVE`\|`INTEGRITY_GATED_REJECTED`\|`FAIL` |
| `cctv_profile_eligible` | `bool` | conditional CCTV profile flag |
| `rho_taint_threshold` | `float` | default `0.15` |
| `detections` | `list[IntegrityBoundDetection]` | |
| `tracks` | `list[GapAwareTrackSummary]` | |
| `plates` | `list[IndianAnprPlateRecord]` | |
| `timeline` | `dict` | drift-corrected IST events |
| `input_artifact_hash` / `model_version` / `config_version` | `str` | CEIPL trust surface |

### 3.2 SQLAlchemy 2.0 ORM models + Alembic tables

| Table | Purpose | Key columns |
|---|---|---|
| `vista_cvi_analysis_runs` | one run per exhibit pass | `id` PK, `evidence_id`, `case_id`, `analysis_run_id`, `verdict`, `cctv_profile_eligible`, `rho_taint_threshold`, `created_at` UTC |
| `vista_cvi_integrity_bounds` | integrity-bounded detections | `id` PK, `run_id` FK, `detection_id`, `frame_idx`, `pts_ns`, `label`, `bbox` (JSON), `rho_taint`, `integrity_bound`, `status`, `evidence_id` |
| `vista_cvi_tracks` | gap-aware track summaries | `id` PK, `run_id` FK, `track_id`, `label`, `start_frame`, `end_frame`, `pts_start_ns`, `pts_end_ns`, `gap_count`, `max_gap_frames`, `broken_flag`, `mean_rho_taint`, `bboxes` (JSON), `evidence_id` |
| `vista_cvi_anpr_plates` | validated ANPR plates | `id` PK, `run_id` FK, `plate_id`, `frame_idx`, `plate_text`, `state_code`, `series`, `plate_confidence`, `format_valid`, `integrity_bound`, `track_id`, `evidence_id` |
| `vista_cvi_event_timeline` | drift-corrected IST events | `id` PK, `run_id` FK, `event_id`, `pts_ns`, `t_verified_utc_ns`, `t_verified_ist`, `uncertainty_ns`, `detection_ids` (JSON), `track_ids` (JSON), `plate_ids` (JSON), `paradox_flag` (bool), `evidence_id` |

Alembic migration `001_vista_cvi_integrity_schema` creates all five tables with FK `run_id → vista_cvi_analysis_runs.id` and `ondelete="CASCADE"`; downgrade drops in reverse order. Runs are write-once (corrections append as new rows, never rewrites — WORM-aligned).

---

## 4. Adversarial Edge-Case Defense

| Attack / Edge | Defense | Requirement |
|---|---|---|
| Detection box overlaps a deepfake/tampered region | `ρ_taint` gate downgrades to `INCONCLUSIVE` when `ρ_taint > 0.15` | REQ-R10-011/012/013 |
| Track bridges an occlusion gap with an unverified prediction | Gap-aware Kalman covariance inflation; `TRACK_BROKEN_AT_GAP` at `g > 8`; scene-cut reset | REQ-R10-016..019 |
| OCR confuses `0/O`, `1/I`, `8/B`, `5/S` on an Indian plate | Position-aware confusion map + CMVR/BH-series format voting | REQ-R10-021..024 |
| Plate read with no supporting vehicle track | Cross-modal gate: IoU > 0.5 with VCI track + integrity bound required | REQ-R10-025 |
| CCTV DVR clock off by hours vs IST | Drift-corrected IST mapping using Rank 09 `δ_ppm` + `ΔT_tz=+19800` s | REQ-R10-026/027 |
| Timeline causal violation (event before capture anchor) | `TEMPORAL_PARADOX_*` escalation with MUC-style examiner explanation | REQ-R10-027 |
| Hash mismatch / byte tampering post-intake | CEIPL dual-hash gate `IntegrityFailure` (permanent) | REQ-R10-006 |
| Original exhibit modified after intake | Read-only WORM; per-detection `input_artifact_hash` binds to exhibit | REQ-R10-007/008 |
| Sixth VISTA engine / duplicate VRE decoder | CVI is a gating layer, not an engine; no decoder duplication | REQ-R10-004 |
| CCTV classified on filename/extension alone | Multi-signal corroboration (≥2 signal categories) required | REQ-R10-009 |
| Network egress / cloud dependency | Air-gap: stdlib + numpy/scipy only; no socket/urllib/requests/subprocess | REQ-R10-010 |

---

## 5. Acceptance Criteria

1. `registry.get("vista_cvi")` returns the `VistaCviIntegrityGateEngine` bound to `VISTA_CVI_DESCRIPTOR`; duplicate registration raises `EngineRegistrationError` (REQ-R10-001/002).
2. Every vision record carries the six CEIPL provenance fields (REQ-R10-008).
3. `ρ_taint` computed correctly for injected tamper masks; boundary `0.14`→ADMISSIBLE, `0.16`→INCONCLUSIVE at `τ=0.15` (REQ-R10-011/013).
4. `IntegrityBoundDetection`, `GapAwareTrackSummary`, `IndianAnprPlateRecord`, `VistaCviAnalysisResult` pass Pydantic v2 frozen schema validation; `ValidationError` → `SCHEMA_VALIDATION_FAILURE` (REQ-R10-012/020/021/028).
5. Gap-aware Kalman: predict-only across gaps inflates covariance; `TRACK_BROKEN_AT_GAP` at `g > 8`; scene-cut resets tracks; no resurrection across cuts (REQ-R10-016..019).
6. Position-aware OCR confusion map `{0/O,1/I,8/B,5/S}` corrects confusable reads; CMVR/BH-series `format_valid` enforced; cross-modal IoU + integrity gate (REQ-R10-021..025).
7. Drift-corrected IST: `T_verified(t) = T_0 + (1+δ_ppm·10⁻⁶)·PTS(t) + 19800` matches injected `δ_ppm`/PTS; outputs IST `+05:30` ISO-8601 (REQ-R10-026/027).
8. CCTV profile gated on `cctv_profile_eligible == True`; multi-signal corroboration required; no sixth VISTA engine (REQ-R10-004/005/009).
9. Air-gap: no `socket`/`urllib`/`requests`/`subprocess` imports; tests pass offline at exit code 0 (REQ-R10-010/030).
10. Alembic `upgrade head` creates the five VISTA-CVI tables; `downgrade base` drops them; Pydantic schema validation gates findings (REQ-R10-029).
11. No `TODO`/`TBD`/`...`/`pass`-stubs anywhere (REQ-R10-030).

---
