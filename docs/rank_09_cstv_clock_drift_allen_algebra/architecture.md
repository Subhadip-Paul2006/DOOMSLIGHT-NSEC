# Rank 09 — CSTV Clock Drift & Allen's Interval Algebra: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** CSTV — Cross-Source Timestamp Verification
**Rank:** 09 | **Status:** Implemented (specification complete)
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Architecture Overview

The CSTV Clock-Algebra engine sits in the `ps05.engines` hexagonal layer, behind the `EngineRegistry`, and consumes the upstream temporal handoffs from Rank 08 (ONTF `NetworkClockSampleSeries`), Rank 07 (CMMS-ProvGraph `ExtractedContainerTimestamps`), Rank 04 (VISTA-CFITSA `OsdPtsDriftSegment`), Rank 05 (AURAS `EnfHarmonicTrack`), and Rank 01 (CEIPL WORM/TSA anchors). It produces `VerifiedCaseTimeline` and `AuthorizedCaptureTimeWindows` for Rank 10 and Rank 13 (AIF-GEO), and emits court-admissible `Finding` records carrying the CEIPL trust surface.

The architecture is driven by four structural invariants:

1. **REO-013 (one owner per raw-execution modality):** `engine_id="cstv"` is the sole raw-executor of `temporal_verification` on the `CPU_FORENSIC_HEAVY` queue. The registry rejects any duplicate `(stage_id, queue_name)` row or duplicate `engine_id`.
2. **REO-014 (independent re-opened readers):** Every consumer calls `handle.open_reader()` to obtain its own cursor. No shared file-pointer state exists across passes; Rank 09 never mutates the WORM object.
3. **CEIPL pre-decode dual-hash gate:** SHA-256 + SHA3-512 over raw exhibit bytes precede any temporal analysis; mismatch → `IntegrityFailure`, permanent, never retried, hard-blocks dependents.
4. **Zero network egress:** No socket, no outbound HTTP/DNS, no subprocess. All computation is pure functions over bytes (numpy/scipy for local linear algebra only).

---

## 2. End-to-End Data-Flow Diagram

```mermaid
flowchart LR
    subgraph WORM["Immutable WORM exhibit store (CEIPL)"]
    E[Seized exhibit bytes<br/>SHA-256 + SHA3-512 baseline]
    end

    subgraph Handle["EvidenceStreamHandle (TRD 23.17)"]
    R[open_reader() → independent cursor<br/>Bounded read surface, chunk-ID keyed]
    end

    subgraph CSTV["CsttTemporalVerificationEngine<br/>engine_id=cstv, temporal_verification"]
    B1[Branch 1<br/>Timestamp17SourceNormalizer<br/>17 sources -> UTC-ns intervals]
    B2[Branch 2<br/>CrystalClockDriftEstimator<br/>Kohno LP + RANSAC ppm skew]
    B3[Branch 3<br/>AllenIntervalAlgebraSolver<br/>13-relation PC-2 + MUC]
    B4[Branch 4<br/>TimezoneAndTimelineCompiler<br/>IST/CST/UTC sweep + timeline]
    end

    subgraph Models["Pydantic model schemas<br/>ps05/engines/models/"]
    TN[timestamp_normalizer<br/>TemporalIntervalNode]
    CD[crystal_clock_drift<br/>CrystalClockDriftProfile]
    AL[allen_interval_algebra<br/>AllenTemporalParadoxMUC]
    TZ[timezone_disambiguator<br/>TimezoneHypothesisResult]
    CT[cstv result<br/>CstvTemporalVerificationResult]
    end

    subgraph In["Upstream handoffs (read-only)"]
    R08[Rank 08 ONTF<br/>NetworkClockSampleSeries<br/>TCP TSval + RTCP NTP/RTP]
    R07[Rank 07 CMMS-ProvGraph<br/>ExtractedContainerTimestamps<br/>mvhd/tkhd/mdhd/EXIF/XMP]
    R04[Rank 04 VISTA-CFITSA<br/>OsdPtsDriftSegment<br/>OSD vs PTS/DTS]
    R05[Rank 05 AURAS<br/>EnfHarmonicTrack<br/>50 Hz ENF anchor]
    R01[Rank 01 CEIPL<br/>RFC 3161 TSA / WORM UTC anchor]
    end

    subgraph Out["Findings + handoffs"]
    Fdg[Finding records<br/>CEIPL provenance<br/>Section 65B IEA / 63 BSA]
    VCT[VerifiedCaseTimeline<br/>Rank 10 CSTV-CVI]
    ACTW[AuthorizedCaptureTimeWindows<br/>Rank 13 AIF-GEO solar window]
    end

    E --> Handle
    Handle --> CSTV
    R08 --> B1 & B2
    R07 --> B1
    R04 --> B1 & B2
    R05 --> B1
    R01 --> B1
    CSTV --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B1 --> TN
    B2 --> CD
    B3 --> AL
    B4 --> TZ
    TN & CD & AL & TZ --> CT
    CT --> Fdg
    CT --> VCT
    CT --> ACTW
```

---

## 3. ASCII Pipeline Diagram (offline-renderable)

```
SEIZED EXHIBIT (WORM)
    │
    ▼
┌─────────────────────────────┐
│ CEIPL dual-hash gate        │  SHA-256 + SHA3-512 over raw bytes
│ (pre-decode, bounded read)  │  mismatch -> IntegrityFailure (halt)
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐  Branch 1
│ Timestamp17SourceNormalizer │  17 sources -> UTC-ns intervals
│   source 1..17  -> I_k      │  I_k = [t_k^-, t_k^+] + trust tier
└─────────────────────────────┘
    │ intervals I_k
    ▼
┌─────────────────────────────┐  Branch 2
│ CrystalClockDriftEstimator  │  Kohno LP + RANSAC -> delta_ppm
│   TCP TSval / RTCP / OSD    │  rollback step statistic
└─────────────────────────────┘
    │ skew profiles
    ▼
┌─────────────────────────────┐  Branch 3
│ AllenIntervalAlgebraSolver  │  13-relation bitmask + PC-2
│   R_ij = R_ij ∩ (R_ik ∘ R_kj)│  empty edge -> paradox -> MUC
└─────────────────────────────┘
    │ constraint network
    ▼
┌─────────────────────────────┐  Branch 4
│ TimezoneAndTimelineCompiler │  IST +05:30 / CST +08:00 / UTC
│   hypothesis sweep          │  benign tz vs malicious backdate
└─────────────────────────────┘
    │
    ▼
VerifiedCaseTimeline  --> Rank 10 (CSTV-CVI integrity)
AuthorizedCaptureTimeWindows --> Rank 13 (AIF-GEO solar ephemeris)
Findings (CEIPL payload) --> Section 65B IEA / 63 BSA dossier
```

---

## 4. 17-Source Trust Hierarchy & Uncertainty Interval Architecture

Complete mapping of all 17 timestamp source categories to clock domain, trust tier, and default uncertainty radius $\epsilon_k$. Every observation is materialized as a closed interval $I_k = [t_k^-, t_k^+]$ in canonical UTC nanoseconds.

| # | Source category | Rank | Clock domain | Trust tier | Default $\epsilon_k$ | Consumed by |
|---|---|---|---|---|---|---|
| 1 | RFC 3161 TSA / WORM seal UTC | 01 | Network/Atomic UTC | `TIER_1_CRYPTOGRAPHIC_ATOMIC` | $\pm 0$ ns (cryptographically bound) | B1, B3 |
| 2 | WORM ingestion UTC anchor | 01 | Network/Atomic UTC | `TIER_1_CRYPTOGRAPHIC_ATOMIC` | $\pm 0$ ns | B1, B3 |
| 3 | Platform filename grammar `VID-YYYYMMDD-WAXXXX` | 01 | Device OS Wall Clock | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 86\,400$ s (day granularity) | B1 |
| 4 | CCTV OSD timestamp (`OsdPtsDriftSegment`) | 04 | Device OS Wall Clock | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 0.5$ s (1-second OSD granularity) | B1, B2, B3 |
| 5 | Container `PTS` / `DTS` | 04 | Container Metadata | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 1$ ms | B1, B2, B3 |
| 6 | 50 Hz Indian ENF harmonic track | 05 | Physical Grid | `TIER_2_DEVICE_HARDWARE_MONOTONIC` | $\pm 20$ ms (one 50 Hz cycle) | B1, B2 |
| 7 | ISO-BMFF `mvhd` creation/modification | 07 | Container Metadata | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 1$ s | B1, B3 |
| 8 | ISO-BMFF `tkhd` creation/modification | 07 | Container Metadata | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 1$ s | B1, B3 |
| 9 | ISO-BMFF `mdhd` duration / timescale | 07 | Container Metadata | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 1$ s | B1 |
| 10 | EXIF `DateTimeOriginal` | 07 | Device OS Wall Clock | `TIER_4_MUTABLE_METADATA` | $\pm 0.5$ s | B1, B3 |
| 11 | EXIF `GPSDateStamp` / GPS time | 07 | Device OS Wall Clock | `TIER_4_MUTABLE_METADATA` | $\pm 1$ s | B1, B3 |
| 12 | XMP `CreateDate` / `ModifyDate` | 07 | Device OS Wall Clock | `TIER_4_MUTABLE_METADATA` | $\pm 0.5$ s | B1, B3 |
| 13 | PCAP `capture_ts_ns` | 08 | Hardware Monotonic Crystal | `TIER_2_DEVICE_HARDWARE_MONOTONIC` | $\pm 50\,\mu$s | B1, B2 |
| 14 | TCP `TSval` / `TSecr` | 08 | Hardware Monotonic Crystal | `TIER_2_DEVICE_HARDWARE_MONOTONIC` | $\pm 1/f_{\text{HZ}}$ ($\pm 1$ ms @ 1000 Hz) | B1, B2 |
| 15 | RTCP NTP / RTP sender report | 08 | Network/Atomic UTC | `TIER_2_DEVICE_HARDWARE_MONOTONIC` | $\pm 1$ ms | B1, B2 |
| 16 | TLS `NotBefore` / `NotAfter`, HTTP `Date` | 08 | Network/Atomic UTC | `TIER_2_DEVICE_HARDWARE_MONOTONIC` | $\pm 1$ s | B1, B3 |
| 17 | Mobile messaging DB / UFDR / Indian CDR/IPDR | 08 | Network/Atomic UTC (carrier) | `TIER_3_MUTABLE_DEVICE_CLOCK` | $\pm 60$ s | B1, B3 |

Trust-tier semantics:
* `TIER_1_CRYPTOGRAPHIC_ATOMIC` — cryptographically bound to an external authority (RFC 3161 TSA, WORM seal); treated as a hard anchor in Allen constraints.
* `TIER_2_DEVICE_HARDWARE_MONOTONIC` — hardware-monotonic crystal or network time; drives `ppm` skew estimation.
* `TIER_3_MUTABLE_DEVICE_CLOCK` — device wall clock, mutable by the user/OS; suspect to rollback/backdating.
* `TIER_4_MUTABLE_METADATA` — embedded metadata (EXIF/XMP), trivially re-injectable; lowest evidentiary weight.

---

## 5. Hardware Crystal Clock-Drift (`ppm`) & Rollback Detection Architecture

Branch 2 (`CrystalClockDriftEstimator`) estimates each device's physical quartz crystal oscillator skew $\delta_{\text{ppm}}$ from paired hardware-monotonic observations.

### 5.1 Input series
* **TCP TSval series** from Rank 08: pairs $(t_i^{\text{capture}}, \text{TSval}_i)$ where $t_i^{\text{capture}}$ is the PCAP capture time (UTC ns) and $\text{TSval}_i$ is the TCP timestamp-option value.
* **RTCP NTP/RTP series** from Rank 08: pairs $(t_i^{\text{rtcp}}, \text{NTP}_i)$.
* **OSD/PTS series** from Rank 04: pairs $(\text{PTS}_i^{\text{ms}}, \text{OSD}_i^{\text{s}})$.

### 5.2 Tick-frequency inference
The TCP `TSval` clock frequency $f_{\text{HZ}} \in \{100, 250, 1000\}$ Hz (Linux/Android/iOS/Windows/DVR kernels) is inferred by maximizing the linear fit quality of $\text{TSval}$ vs. capture time across candidate frequencies. The 32-bit `TSval` counter wraps every $\approx 2^{32}/f_{\text{HZ}}$ seconds (≈ 49.7 days @ 1000 Hz, ≈ 497 days @ 100 Hz); wraparound is detected via discontinuity in successive $\Delta \text{TSval}$ and unwrapped by adding $2^{32}$ per wrap before regression.

### 5.3 Kohno Lower-Hull Linear Programming
Given capture-time offset observations
$$y_i = \frac{\text{TSval}_i - \text{TSval}_0}{f_{\text{HZ}}} - (t_i - t_0)$$
(minutes/seconds offset of the TCP clock relative to capture time), network queuing delay is strictly positive, so the observed $y_i$ lie *above* the true crystal-drift line. Kohno's estimator solves:

$$\text{minimize } \sum_i (\alpha t_i + \beta - y_i) \quad \text{subject to } \alpha t_i + \beta \ge y_i \;\; \forall i$$

The lower-hull constraint $\alpha t_i + \beta \ge y_i$ (the fitted line sits above all observations) absorbs positive queuing latency as slack, yielding the physical oscillator slope $\alpha$. The skew is
$$\delta_{\text{ppm}} = \alpha \times 10^6$$
with confidence interval $\text{skew\_ci\_ppm}$ from the LP dual bounds / residual spread. A RANSAC variant fits the same line over the largest inlier set to reject bursty network jitter and outliers.

### 5.4 Clock rollback / step-discontinuity statistic
A manual clock rollback/backdating appears as a residual jump:
$$|\hat{y}_i - (\alpha t_i + \beta)| > \tau_{\text{step}}$$
where $\tau_{\text{step}}$ is the rollback threshold (e.g., 1 s). Smooth crystal drift produces bounded residuals; a step discontinuity exceeds $\tau_{\text{step}}$ and is recorded as a `rollback_event` with timestamp, magnitude, and direction.

### 5.5 Hardware-source fingerprinting
Two PCAP/RTSP sessions originated from the same physical hardware clock iff
$$|\delta_{\text{ppm},1} - \delta_{\text{ppm},2}| \le 1.5\text{ ppm}$$
(a quartz-crystal tolerance band). A larger gap indicates a spoofed or substitute device.

---

## 6. Allen's 13-Relation Constraint Network & PC-2 Solver Architecture

Branch 3 (`AllenIntervalAlgebraSolver`) reasons over uncertainty intervals using Allen's Interval Algebra.

### 6.1 The 13 atomic relations (bitmask encoding)
Each relation is a single bit in a `uint16` mask:

| Bit | Relation | Meaning | Hex |
|---|---|---|---|
| 1 | $X \;<\; Y$ | X before Y | `0x0001` |
| 2 | $X \;>\; Y$ | X after Y | `0x0002` |
| 3 | $X\;m\;Y$ | X meets Y | `0x0004` |
| 4 | $X\;\text{mi}\;Y$ | X met-by Y | `0x0008` |
| 5 | $X\;o\;Y$ | X overlaps Y | `0x0010` |
| 6 | $X\;\text{oi}\;Y$ | X overlapped-by Y | `0x0020` |
| 7 | $X\;s\;Y$ | X starts Y | `0x0040` |
| 8 | $X\;\text{si}\;Y$ | X started-by Y | `0x0080` |
| 9 | $X\;d\;Y$ | X during Y | `0x0100` |
| 10 | $X\;\text{di}\;Y$ | X contains Y | `0x0200` |
| 11 | $X\;f\;Y$ | X finishes Y | `0x0400` |
| 12 | $X\;\text{fi}\;Y$ | X finished-by Y | `0x0800` |
| 13 | $X\;=\;Y$ | X equals Y | `0x1000` |

The universal relation is `0x1FFF` (all 13); the empty relation `0x0000` denotes impossibility.

### 6.2 Interval-to-relation derivation
For two intervals $I_a = [a^-, a^+]$ and $I_b = [b^-, b^+]$, the exact allowed subset $R(I_a, I_b) \subseteq \mathcal{A}_{13}$ is derived by comparing the four endpoints:
* $a^+ < b^-$ ⇒ only `<` possible
* $a^- > b^+$ ⇒ only `>` possible
* $a^+ = b^-$ ⇒ `m` (meets)
* $a^- = b^+$ ⇒ `mi` (met-by)
* overlapping cases yield combinations of `o`, `oi`, `s`, `si`, `d`, `di`, `f`, `fi`, `=` per the standard Allen endpoint rules, intersected with the uncertainty bounds (e.g., if $a^+ \ge b^-$ and $a^- \le b^+$ then `o`/`oi` are admissible).

Uncertainty widens the relation set: $I_a$ and $I_b$ with large $\epsilon$ admit multiple relations (e.g., both `o` and `=`), correctly reflecting that imprecise clocks cannot distinguish fine ordering.

### 6.3 Full $13 \times 13$ transitivity composition table
The solver carries the complete, verified composition table $C[r][s] = r \circ s$ giving the relation-set implied by $X\;r\;Y \land Y\;s\;Z \Rightarrow X\;(r\circ s)\;Z$. Algebraic axioms enforced:
* **Identity:** $X\;=\;Y \circ r = r$ and $r \circ =\;=\; r$.
* **Converse involution:** $(r \circ s)^{\text{converse}} = s^{\text{converse}} \circ r^{\text{converse}}$.
* **Associativity sanity:** $(r \circ s) \circ t$ and $r \circ (s \circ t)$ agree on the relation-set level for sampled triples.

### 6.4 PC-2 path consistency
Given $n \le 200$ case intervals, the constraint network $R_{ij}$ is initialized from pairwise derivations plus hard causal laws. PC-2 iterates to a fixed point:

$$R_{ij}^{(t+1)} = R_{ij}^{(t)} \cap \bigcap_{k} \left( R_{ik}^{(t)} \circ R_{kj}^{(t)} \right)$$

using a worklist queue of revised edges. Worst case $O(n^3)$; measured $< 15$ ms for $n \le 100$, $\le 25$ ms for $n \le 200$ (TRD REQ-R09-014). Termination is guaranteed because relation masks only shrink over the finite lattice $(\mathcal{P}(\mathcal{A}_{13}), \subseteq)$.

### 6.5 Paradox proof & Minimal Unsatisfiable Core (MUC)
If PC-2 collapses any edge to $\emptyset$:
$$\exists (i, j) : R_{ij} = \emptyset$$
then the network is temporally inconsistent — at least one timestamp is forged, backdated, or timestomped. The solver backtracks to extract a **Minimal Unsatisfiable Core**: the smallest subset of interval nodes and causal constraints whose removal restores consistency. Each MUC member is reported with `conflicting_node_ids`, `violated_causal_rules`, and a human-readable `court_explanation` suitable for a Section 65B/63 BSA dossier.

---

## 7. Indian Timezone Disambiguation Architecture (`+05:30` IST vs. `+08:00` CST vs. UTC)

Before accusing a suspect of malicious backdating, Branch 4 (`TimezoneAndTimelineCompiler`) systematically tests constant Indian timezone-offset hypotheses inside the Allen solver:

$$\Delta T_{\text{tz}} \in \mathcal{T}_{\text{India}} = \{0,\; +19800\text{ s (IST }+05{:}30\text{)},\; -19800\text{ s},\; +28800\text{ s (CST }+08{:}00\text{ factory default on Hikvision/Dahua/CP Plus)},\; -28800\text{ s},\; +3600\text{ s},\; -3600\text{ s}\}$$

Mutable device-wall-clock intervals (trust tiers `TIER_3` and `TIER_4`) are shifted by each candidate $\Delta T_{\text{tz}}$; hardware-monotonic and cryptographic anchors (tiers 1–2) are **not** shifted.

* **Benign timezone misconfiguration:** $\exists \Delta T_{\text{tz}}$ such that the full network regains PC-2 consistency ($R_{ij} \neq \emptyset \;\forall i,j$). Verdict: `TEMPORAL_PARADOX_BENIGN_TIMEZONE` with `resolved_tz_offset_sec = \Delta T_{\text{tz}}` and `timezone_resolvable_flag = True`. No backdating alert is raised.
* **Malicious selective backdating / timestomping:** $\forall \Delta T_{\text{tz}} \in \mathcal{T}_{\text{India}}$ the network remains inconsistent. Verdict: `TEMPORAL_PARADOX_MALICIOUS_BACKDATE` with `timezone_resolvable_flag = False` and the isolated MUC. This distinguishes a Hikvision DVR misconfigured to China CST `+08:00` (resolves cleanly) from a selectively backdated EXIF `DateTimeOriginal` that no constant shift can reconcile.

---

## 8. Cross-Subsystem Integration Contracts

### 8.1 Consumed (read-only handoffs)
| Source | Rank | Artifact | Fields used by CSTV |
|---|---|---|---|
| ONTF | 08 | `NetworkClockSampleSeries` | `tsval_samples` (`tsval`, `tsecr`, `arrival_ms`, `src`, `dst`), `ntp_samples`, `delta_t_const_ms`, `residual_variance_ms2`, `feeds_cst_v` |
| CMMS-ProvGraph | 07 | `ExtractedContainerTimestamps` | `mvhd_creation_time`, `mvhd_modification_time`, `tkhd_*`, `mdhd_duration_s`, `mdhd_timescale`, `exif_date_time_original`, `exif_date_time_digitized`, `xmp_create_date`, `xmp_modify_date`, `quicktime_creation_date`, `source_boxes` |
| VISTA-CFITSA | 04 | `OsdPtsDriftSegment` | `pts_ms`, `osd_ts`, duration spans |
| AURAS | 05 | `EnfHarmonicTrack` | 50 Hz ENF time-lock anchor timestamps |
| CEIPL | 01 | WORM / RFC 3161 TSA anchor | ingestion UTC, TSA token time, filename `VID-YYYYMMDD-WAXXXX` |

All handoffs are consumed via independently re-opened readers (REO-014); Rank 09 never holds or mutates another pass's cursor.

### 8.2 Produced (downstream handoffs)
| Target | Rank | Artifact | Fields |
|---|---|---|---|
| CSTV-CVI integrity | 10 | `VerifiedCaseTimeline` | unified UTC/IST courtroom timeline, per-exhibit interval graph, skew profiles, paradox MUCs, timezone resolution |
| AIF-GEO solar/shadow ephemeris | 13 | `AuthorizedCaptureTimeWindows` | verified capture-time window per exhibit, used to bound solar-ephemeris/shadow consistency checks |
| UFREDF dossier | 14/19 | CstvTemporalVerificationResult | full finding payload, CEIPL provenance, Section 65B IEA / 63 BSA alignment |

### 8.3 Registry binding
`CsttTemporalVerificationEngine` is bound in `build_default_registry()` under `CSTV_DESCRIPTOR`:
* `engine_id="cstv"`, `stage_id="temporal_verification"`, `exec_type=CPU`, `queue_name="CPU_FORENSIC_HEAVY"`, `workload_class="cstv_temporal_verification"`, `profile_ref="RES_CPU_FORENSIC_HEAVY"`, `timeout_s=300`, `retry_error_classes=(TRANSIENT_STORAGE_FAILURE,)`, `checkpoint="cp_temporal_verification"`, `model_version="CSTV_v1"`, `config_version="CSTV_v1"`.

No other engine may register `temporal_verification` / `CPU_FORENSIC_HEAVY` or `engine_id="cstv"` — the registry raises `EngineRegistrationError` on any duplicate.

---

## 9. Air-Gap & Offline Guarantees

* **Zero network egress:** the module imports only `hashlib`, `struct`, `math`, `typing`, `datetime`, plus `numpy`/`scipy.optimize.linprog` for local linear algebra. No `socket`, no `urllib`, no `requests`, no `httpx`.
* **No external binary execution:** no `subprocess`, no `os.system`. Deep analysis is in-process only.
* **No phone-home:** no telemetry endpoints, no update checks, no model-weight downloads.
* **Deterministic, offline-testable:** all parsing and constraint propagation are pure functions; fixtures bundled locally; tests run at exit code 0 without network.
* **Bounded compute:** PC-2 capped at $n \le 200$ intervals; Kohno LP bounded by sample count; RANSAC iterations capped; all passes enforce a monotonic `_CSTV_TIMEOUT_S` deadline.

---

## 10. Document Hierarchy & Legal Alignment

Per the platform's document-authority rule, this Rank 09 architecture ranks below `TRD.md`, `PRD.md`, `PHASES.md`, `AI_INSTRUCTIONS.md`, and `PRODUCT_BRIEF.md`; where any conflict arises, the higher-authority document wins. Cross-document synchronization: every component, schema, and requirement here must be reflected in `PRD.md`, `TRD.md` (platform), `PHASES.md`, and `README.md` in complete synchronization.

**Legal alignment (Section 65B IEA / Section 63 BSA 2023):**

* Every `Finding` records `input_artifact_hash` (SHA-256 of the WORM object), `analysis_run_id`, `model_version`, and `config_version` — the CEIPL trust surface (§ 15.17).
* Pre-decode dual hashing (SHA-256 + SHA3-512) establishes the intake baseline; any post-intake byte alteration halts processing.
* Original exhibit immutability: seized bytes are never modified; all temporal artifacts are derived and keyed to the parent `evidence_id`.
* The causal timeline graph is deterministically WORM-hashed; corrections append as new events, never rewrites (Merkle custody tree).
* A temporal paradox, hash mismatch, or signature-invalid result yields `TEMPORAL_PARADOX_*` / `VERIFICATION_INCONCLUSIVE` / `FAIL`, never `PASS` (Forensic Integrity Rule 7.3).
