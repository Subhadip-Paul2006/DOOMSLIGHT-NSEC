# Rank 09 — CSTV Clock Drift & Allen's Interval Algebra: Technical Requirements

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** CSTV — Cross-Source Timestamp Verification
**Rank:** 09 | **Status:** Implemented (specification complete)
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Requirements (REQ-R09-001..030)

| ID | Requirement | Source | Verified by |
|---|---|---|---|
| REQ-R09-001 | The engine (`engine_id="cstv"`, `stage_id="temporal_verification"`) is registered exactly once in `ps05/engines/registry.py` under descriptor `CSTV_DESCRIPTOR`, `ExecType.CPU`, queue `CPU_FORENSIC_HEAVY`, timeout 300s, checkpoint `cp_temporal_verification`, retry class `TRANSIENT_STORAGE_FAILURE` only. | AGENTS.md §1.3 Invariant 1 (REO-013) | `build_default_registry()` + `registry.get("cstv")` |
| REQ-R09-002 | No second engine may register `(stage_id="temporal_verification", queue_name="CPU_FORENSIC_HEAVY")` or `engine_id="cstv"`; the registry raises `EngineRegistrationError` on any duplicate. | AGENTS.md §1.3 Invariant 1 | `EngineRegistry.register` duplicate-row test |
| REQ-R09-003 | Every consumer obtains its own cursor via `handle.open_reader()` (REO-014); Rank 09 never mutates a shared reader or another pass's cursor. | AGENTS.md §1.3 Invariant 2 | REO-014 independent-reader test |
| REQ-R09-004 | Before any temporal analysis, SHA-256 + SHA3-512 are computed over the raw exhibit bytes (CEIPL pre-decode dual-hash gate); a mismatch raises `IntegrityFailure` (permanent, never retried) and hard-blocks downstream dependents. | AGENTS.md §1.3 Invariant 5–6 | CEIPL gate mismatch test |
| REQ-R09-005 | Seized exhibit bytes are never modified, transcoded, or overwritten; all temporal artifacts are derived, digest-verified, and keyed to the parent `evidence_id`. | AGENTS.md §1.3 Invariant 4 | Original immutability test |
| REQ-R09-006 | Every emitted `Finding` carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` — the CEIPL trust surface. | AGENTS.md §1.3 Invariant 5 | Finding provenance field test |
| REQ-R09-007 | All 17 timestamp source categories are normalized into canonical UTC-nanosecond uncertainty intervals $I_k = [t_k^-, t_k^+]$, each tagged with `source_category` (1–17) and `trust_tier` (`TIER_1`…`TIER_4`). | Architecture §4 | `Timestamp17SourceNormalizer` test |
| REQ-R09-008 | Trust tier defaults: Tier 1 = RFC 3161 TSA / WORM anchor (±0 s); Tier 2 = hardware monotonic crystal / NTP (±50 µs – 1 ms); Tier 3 = device wall clock (EXIF/OSD/metadata, ±0.5 s – 86400 s); Tier 4 = mutable metadata (±0.5 s – 1 s). | Architecture §4 | Interval radius test |
| REQ-R09-009 | TCP TSval clock frequency $f_{\text{HZ}} \in \{100, 250, 1000\}$ Hz is inferred by maximizing linear-fit quality of TSval vs. capture time across candidate frequencies. | Architecture §5.2 | Tick-frequency inference test |
| REQ-R09-010 | 32-bit TSval wraparound ($\approx 2^{32}/f_{\text{HZ}}$ seconds) is detected via discontinuity in successive $\Delta$TSval and unwrapped by adding $2^{32}$ per wrap before regression. | Architecture §5.2 | TSval wraparound test |
| REQ-R09-011 | Kohno Lower-Hull LP minimizes $\sum_i (\alpha t_i + \beta - y_i)$ subject to $\alpha t_i + \beta \ge y_i$ $\forall i$; skew $\delta_{\text{ppm}} = \alpha \times 10^6$; RANSAC variant fits the largest inlier set. | Architecture §5.3 | Kohno LP skew test |
| REQ-R09-012 | Clock rollback/backdating detected via step statistic $|\hat{y}_i - (\alpha t_i + \beta)| > \tau_{\text{step}}$; recorded as `rollback_event` with timestamp, magnitude, direction. | Architecture §5.4 | Rollback detection test |
| REQ-R09-013 | Two PCAP/RTSP sessions share a physical hardware clock iff $|\delta_{\text{ppm},1} - \delta_{\text{ppm},2}| \le 1.5$ ppm. | Architecture §5.5 | Hardware fingerprinting test |
| REQ-R09-014 | Allen's 13 atomic relations are bitmask-encoded (`0x0001`..`0x1000`); universal = `0x1FFF`, empty = `0x0000`; interval-to-relation derived from four endpoint comparisons with uncertainty intersection. | Architecture §6.1–6.2 | Relation bitmask derivation test |
| REQ-R09-015 | The complete verified $13 \times 13$ transitivity composition table $C[r][s] = r \circ s$ is carried; identity/converse/involutive/associativity axioms hold. | Architecture §6.3 | Composition table axiom test |
| REQ-R09-016 | PC-2 path consistency iterates $R_{ij} \leftarrow R_{ij} \cap \bigcap_k (R_{ik} \circ R_{kj})$ to a fixed point via worklist; $O(n^3)$, $n \le 200$, measured $< 15$ ms for 100 intervals and $\le 25$ ms for 200. | Architecture §6.4 | PC-2 convergence + performance test |
| REQ-R09-017 | Collapse of any edge to $\emptyset$ proves a temporal paradox and triggers MUC extraction (minimal node/constraint subset whose removal restores consistency), reported with `conflicting_node_ids`, `violated_causal_rules`, `court_explanation`. | Architecture §6.5 | MUC extraction test |
| REQ-R09-018 | NTFS `$SI` vs `$FN` timestomping rule: hard Allen constraint `$SI {<=} $FN`. | Architecture §6 (readme matrix row 10) | `$SI > $FN` paradox test |
| REQ-R09-019 | Timezone hypothesis sweep $\Delta T_{\text{tz}} \in \{0, \pm 19800$ s IST `+05:30`, $\pm 28800$ s CST `+08:00`, $\pm 3600$ s$\}$; Tier 1–2 anchors unshifted, Tier 3–4 shifted. | Architecture §7 | TZ sweep test |
| REQ-R09-020 | Paradox resolving under a single constant $\Delta T_{\text{tz}}$ → `TEMPORAL_PARADOX_BENIGN_TIMEZONE`, `timezone_resolvable_flag=True`, `resolved_tz_offset_sec` set. | Architecture §7 | Benign TZ test |
| REQ-R09-021 | Paradox persisting under every $\Delta T_{\text{tz}}$ → `TEMPORAL_PARADOX_MALICIOUS_BACKDATE`, `timezone_resolvable_flag=False`, isolated MUC emitted. | Architecture §7 | Malicious backdate test |
| REQ-R09-022 | Produces `VerifiedCaseTimeline` (Rank 10 handoff) and `AuthorizedCaptureTimeWindows` (Rank 13 / AIF-GEO solar window handoff). | Architecture §8.2 | Handoff artifact test |
| REQ-R09-023 | Zero network egress: module imports only stdlib + numpy/scipy local linear algebra; no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`. | Architecture §9 | Air-gap import test |
| REQ-R09-024 | Bounded compute: PC-2 capped at $n \le 200$ intervals; Kohno LP bounded by sample count; RANSAC iterations capped; all passes enforce monotonic `_CSTV_TIMEOUT_S` deadline. | Architecture §9 | Timeout/budget test |
| REQ-R09-025 | Deterministic, offline-testable: all parsing and constraint propagation are pure functions; fixtures bundled locally; tests run at exit code 0 without network. | Architecture §9 | Offline pytest suite |
| REQ-R09-026 | SQLAlchemy 2.0 ORM models + Alembic migrations for `cstv_verification_runs`, `cstv_temporal_intervals`, `cstv_crystal_drift_profiles`, `cstv_allen_paradoxes`. | TRD §3.2 | Alembic upgrade/downgrade test |
| REQ-R09-027 | Pydantic v2 schemas `TemporalIntervalNode`, `CrystalClockDriftProfile`, `AllenTemporalParadoxMUC`, `CstvTemporalVerificationResult` are schema-gated: any `ValidationError` surfaces as `SCHEMA_VALIDATION_FAILURE` (permanent). | TRD §3.1 | Schema validation test |
| REQ-R09-028 | The registry adapter binding for CSTV is wired via `build_default_registry()` and exposed as `CSTV_DESCRIPTOR` named accessor. | REQ-R09-001 | `registry.get("cstv")` test |
| REQ-R09-029 | FastAPI `/verify-timeline` endpoint bound to `127.0.0.1` only; `IntegrityFailure` → HTTP 409, `PermanentParserFailure` → HTTP 422; no `host="0.0.0.0"`. | readme §6 | Endpoint bind test |
| REQ-R09-030 | No placeholders (`TODO`, `TBD`, `...`, `pass`-stubs) appear in any requirement, schema, contract, or algorithm. | Platform convention | Zero-placeholder grep |

---

## 2. Mathematical Formulations

### 2.1 Uncertainty interval model
Each source observation $k$ yields a canonical UTC-nanosecond interval:
$$I_k = [t_k^-,\ t_k^+] \quad\text{with radius }\epsilon_k,\quad t_k^\pm = t_k \pm \epsilon_k$$
Trust tiers weight the interval in the Allen solver: Tier 1 acts as a hard anchor, Tier 2 as soft anchor for skew fitting, Tier 3/4 as mutable constraints.

### 2.2 Kohno Lower-Hull LP
Given capture-time offset observations
$$y_i = \frac{\text{TSval}_i - \text{TSval}_0}{f_{\text{HZ}}} - (t_i - t_0)$$
network queuing delay is strictly positive, so observed $y_i$ lie above the true crystal-drift line. The LP:
$$\text{minimize } \sum_i (\alpha t_i + \beta - y_i) \quad \text{subject to } \alpha t_i + \beta \ge y_i \;\; \forall i$$
yields slope $\alpha$; skew:
$$\delta_{\text{ppm}} = \alpha \times 10^6$$

### 2.3 Rollback step statistic
$$|\hat{y}_i - (\alpha t_i + \beta)| > \tau_{\text{step}} \quad (\tau_{\text{step}} = 1\text{ s default})$$
exceeds smooth-crystal residuals → `rollback_event`.

### 2.4 Allen composition
For intervals $I_a, I_b$ with endpoints compared pairwise, the allowed relation subset $R(I_a,I_b) \subseteq \mathcal{A}_{13}$ is derived from the four endpoint comparisons and uncertainty intersection. Path consistency:
$$R_{ij}^{(t+1)} = R_{ij}^{(t)} \cap \bigcap_k \left( R_{ik}^{(t)} \circ R_{kj}^{(t)} \right)$$
Composition table $C[r][s]$ carries all $13 \times 13$ entries. $R_{ij} = \emptyset \Rightarrow$ temporal paradox → MUC.

### 2.5 Timezone disambiguation
Mutable intervals (Tiers 3–4) shifted by candidate $\Delta T_{\text{tz}}$; Tier 1–2 anchors unshifted. Consistency under exactly one $\Delta T_{\text{tz}}$ → benign timezone; under none → malicious backdate.

---

## 3. Schemas & Persistence

### 3.1 Pydantic v2 JSON schemas (frozen)

**`TemporalIntervalNode`** — one normalized source observation:
| Field | Type | Constraint |
|---|---|---|
| `node_id` | `str` | `min_length=1` |
| `source_category` | `int` | `ge=1, le=17` |
| `trust_tier` | `str` | `TIER_1`\|`TIER_2`\|`TIER_3`\|`TIER_4` |
| `t_minus_ns` / `t_plus_ns` | `int` | UTC nanoseconds, `t_plus_ns >= t_minus_ns` |
| `center_ns` | `int` | midpoint of interval |
| `uncertainty_ns` | `float` | `ge=0` |
| `evidence_id` | `str` | links to WORM exhibit |
| `capture_origin` | `str | None` | device/camera identifier |

**`CrystalClockDriftProfile`** — per-device skew:
| Field | Type | Constraint |
|---|---|---|
| `device_id` | `str` | `min_length=1` |
| `tick_freq_hz` | `int` | `in {100, 250, 1000}` |
| `delta_ppm` | `float` | skew in parts per million |
| `skew_ci_ppm` | `tuple[float, float]` | confidence interval |
| `rollback_events` | `list[dict]` | timestamp/magnitude/direction |
| `wraparound_count` | `int` | `ge=0` |
| `ransac_inliers` | `int` | `ge=0` |
| `hardware_fingerprint_match` | `bool | None` | same physical clock vs peer |

**`AllenTemporalParadoxMUC`** — unsatisfiable core:
| Field | Type | Constraint |
|---|---|---|
| `muc_id` | `str` | `min_length=1` |
| `conflicting_node_ids` | `list[str]` | interval nodes in the core |
| `violated_causal_rules` | `list[str]` | e.g. "`$SI > $FN`", "OSD after PTS" |
| `court_explanation` | `str` | human-readable for dossier |
| `timezone_resolvable` | `bool` | benign-TZ flag |
| `resolved_tz_offset_sec` | `int | None` | if benign timezone |

**`CstvTemporalVerificationResult`** — top-level result:
| Field | Type |
|---|---|
| `verdict` | `str` (`CAMERA_ORIGINAL`\|`TEMPORAL_PARADOX_*`\|`VERIFICATION_INCONCLUSIVE`\|`FAIL`) |
| `interval_nodes` | `list[TemporalIntervalNode]` |
| `drift_profiles` | `list[CrystalClockDriftProfile]` |
| `paradox_mucs` | `list[AllenTemporalParadoxMUC]` |
| `timezone_resolvable` | `bool` |
| `verified_timeline` | `dict` (VerifiedCaseTimeline) |
| `capture_time_windows` | `dict` (AuthorizedCaptureTimeWindows) |

All four modules live under `ps05/engines/models/` as frozen Pydantic v2 `BaseModel` with `ConfigDict(frozen=True)`; field types follow TRD § 3 (`str`, `int`, `float`, `bool`, `list`, `dict`, `tuple`, `Optional`).

### 3.2 SQLAlchemy 2.0 ORM models + Alembic tables

| Table | Purpose | Key columns |
|---|---|---|
| `cstv_verification_runs` | one run per exhibit pass | `id` PK, `evidence_id`, `case_id`, `analysis_run_id`, `verdict`, `created_at` UTC |
| `cstv_temporal_intervals` | normalized $I_k$ nodes | `id` PK, `run_id` FK, `node_id`, `source_category`, `trust_tier`, `t_minus_ns`, `t_plus_ns`, `evidence_id` |
| `cstv_crystal_drift_profiles` | per-device skew | `id` PK, `run_id` FK, `device_id`, `tick_freq_hz`, `delta_ppm`, `skew_ci_ppm` (JSON), `wraparound_count` |
| `cstv_allen_paradoxes` | MUC records | `id` PK, `run_id` FK, `muc_id`, `conflicting_node_ids` (JSON), `violated_causal_rules` (JSON), `court_explanation`, `timezone_resolvable` |

Alembic migration `001_cstv_temporal_schema` creates all four tables with FK `run_id → cstv_verification_runs.id` and `ondelete="CASCADE"`; downgrade drops in reverse order. Runs are write-once (corrections append as new rows, never rewrites — WORM-aligned).

---

## 4. Adversarial Edge-Case Defense

| Attack / Edge | Defense | Requirement |
|---|---|---|
| Clock rolled back to fabricate alibi | Rollback step statistic + Allen paradox ($I_k$ inversions) | REQ-R09-012, REQ-R09-017 |
| CCTV DVR defaulted to CST `+08:00` instead of IST `+05:30` | Timezone sweep resolves under $\Delta T_{\text{tz}}=+10800$ s → benign | REQ-R09-019..021 |
| EXIF `DateTimeOriginal` re-stamped after edit | Tier 4 mutable weight; contradicted by Tier 2 hardware ticks → paradox | REQ-R09-008, REQ-R09-017 |
| NTFS `$SI` timestomped vs `$FN` original | Hard Allen constraint `$SI {<=} $FN` | REQ-R09-018 |
| 32-bit TSval wraparound (49.7 days @ 1000 Hz) | Unwrap via $\Delta$TSval discontinuity before LP | REQ-R09-010 |
| Network jitter masquerading as crystal drift | RANSAC largest-inlier-set fit rejects bursty outliers | REQ-R09-011 |
| Substitute/spoofed device clock | Hardware fingerprinting $|\delta_{\text{ppm},1}-\delta_{\text{ppm},2}| > 1.5$ ppm | REQ-R09-013 |
| Hash mismatch / byte tampering post-intake | CEIPL dual-hash gate `IntegrityFailure` (permanent) | REQ-R09-004 |
| Empty reader / no data | `PermanentParserFailure` (permanent, never retried) | REQ-R09-005 |

---

## 5. Acceptance Criteria

1. `registry.get("cstv")` returns the `CsttTemporalVerificationEngine` bound to `CSTV_DESCRIPTOR`; duplicate registration raises `EngineRegistrationError` (REQ-R09-001/002).
2. Every `Finding` emitted carries the six CEIPL provenance fields (REQ-R09-006).
3. All 17 source categories normalize to UTC-ns intervals with correct trust tiers and radii (REQ-R09-007/008).
4. Kohno LP recovers injected $\delta_{\text{ppm}}$ within $\pm 0.8$ ppm over a $\ge 60$ s window; TSval wraparound handled (REQ-R09-009/010).
5. Rollback step $> \tau_{\text{step}}$ detected; smooth crystal drift does not false-positive (REQ-R09-012).
6. Allen bitmask derivation + full composition table satisfy identity/converse/associativity axioms; PC-2 converges to fixed point in $< 15$ ms for 100 intervals, $\le 25$ ms for 200 (REQ-R09-014/015/016).
7. Empty-set edge → MUC with `court_explanation`; `$SI > $FN` → paradox (REQ-R09-017/018).
8. Timezone sweep: CST-default DVR resolves as benign under $\Delta T_{\text{tz}}=+10800$ s; selective backdate persists as malicious under all shifts (REQ-R09-019..021).
9. Air-gap: no `socket`/`urllib`/`requests`/`subprocess` imports; tests pass offline at exit code 0 (REQ-R09-023/025).
10. Alembic `upgrade head` creates the four CSTV tables; `downgrade base` drops them; Pydantic schema validation gates findings (REQ-R09-026/027).
11. No `TODO`/`TBD`/`...`/`pass`-stubs anywhere (REQ-R09-030).

---
