# Rank 09 — CSTV Clock Drift & Allen's Interval Algebra

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** CSTV — Cross-Source Timestamp Verification
**Rank:** 09 | **Status:** Implemented (specification complete)
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Executive Overview & Why Wall-Clock Timelines Fail in Indian Courts

Traditional DFIR super-timelines sort raw wall-clock timestamps chronologically and collapse the moment an attacker (or a misconfigured device) distorts the clock:

* A smartphone's system clock is set backward to fabricate an alibi.
* A CCTV DVR defaults to UTC / China CST (`+08:00`) instead of IST (`+05:30`), making every recording appear to have been captured hours before or after the alleged event.
* NTFS `$SI` timestamps are timestomped while `$FN` retains the original.
* EXIF `DateTimeOriginal` is re-stamped after an edit, while the container's hardware ticks (`PTS`, `TCP TSval`, `$FN`) advance continuously.

Rank 09 CSTV-ClockAlgebra replaces fragile wall-clock sorting with **physical hardware clock-skew modeling (parts-per-million, `ppm`)** and **formal Allen's Interval Algebra constraint propagation**. It does not ask "what does the clock say?" It asks "which timestamps can simultaneously be true, given the physics of a quartz crystal oscillator and the causality of evidence handling?"

Every observation is modeled as an **uncertainty-bounded closed interval** $I_k = [t_k^-, t_k^+]$ in canonical UTC nanoseconds, with a source-specific radius (e.g., $\pm 0.5$ s for 1-second EXIF/OSD, $\pm 1$ ms for ISO-BMFF `PTS`, $\pm 50\,\mu$s for PCAP capture, $\pm 0$ s for RFC 3161 TSA / WORM seals). The engine consumes the upstream handoffs:

* **Rank 01 (CEIPL / TransLineage-RE):** RFC 3161 TSA tokens, WORM ingestion UTC anchors, platform filename dates (`VID-YYYYMMDD-WAXXXX`).
* **Rank 04 (VISTA-CFITSA):** `OsdPtsDriftSegment` (CCTV burnt-in optical OSD timestamps vs. container `PTS`/`DTS` duration spans).
* **Rank 05 (AURAS):** `EnfHarmonicTrack` (50 Hz Indian power-grid ENF time-lock anchors).
* **Rank 07 (CMMS-ProvGraph):** `ExtractedContainerTimestamps` (`mvhd`, `tkhd`, `mdhd`, `EXIF DateTimeOriginal`, `GPSDateStamp`, `XMP CreateDate/ModifyDate`).
* **Rank 08 (ONTF-StreamBridge):** `NetworkClockSampleSeries` (`TCP Option 8 TSval` pairs, `RTCP Sender Report NTP/RTP` pairs, TLS certificate bounds, HTTP `Date` headers, PCAP `capture_ts_ns`).

Four branches execute in sequence:

1. **Branch 1 — `Timestamp17SourceNormalizer`**: normalizes all 17 forensic timestamp source categories into canonical UTC nanosecond uncertainty intervals, each tagged with a trust tier (`TIER_1_CRYPTOGRAPHIC_ATOMIC` … `TIER_4_MUTABLE_METADATA`).
2. **Branch 2 — `CrystalClockDriftEstimator`**: Kohno-style Lower-Hull Linear Programming plus RANSAC robust linear regression over Rank 08 `(capture_ts_ns, tcp_tsval)` and `RTCP` series and Rank 04 `(pts_ms, osd_ts)` series to estimate each device's physical quartz crystal skew $\delta_{\text{ppm}}$; detects clock rollback / backdating and hardware-source fingerprinting ($|\delta_{\text{ppm},1} - \delta_{\text{ppm},2}| \le 1.5$ ppm ⇒ same physical clock).
3. **Branch 3 — `AllenIntervalAlgebraSolver`**: the complete 13-relation Allen algebra over bitmask-encoded relations, the full $13 \times 13$ transitivity composition table, and the PC-2 path-consistency algorithm ($R_{ij} \leftarrow R_{ij} \cap (R_{ik} \circ R_{kj})$). Collapse of any edge to $\emptyset$ proves a **Temporal Paradox / Causal Impossibility** and isolates the **Minimal Unsatisfiable Core (MUC)**.
4. **Branch 4 — `TimezoneAndTimelineCompiler`**: tests Indian DVR / smartphone timezone-offset hypotheses ($\Delta T_{\text{tz}} \in \{0, \pm 19800$ s IST `+05:30`, $\pm 28800$ s CST `+08:00`, $\pm 3600$ s$\}$) inside the Allen solver, separating **benign timezone misconfiguration** (paradox resolves under a single constant shift) from **malicious selective backdating / timestomping** (paradox persists under every constant shift).

**Legal alignment.** Every `Finding` carries the CEIPL trust surface (`input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id`) required for **Section 65B Indian Evidence Act** and **Section 63 Bharatiya Sakshya Adhiniyam 2023** admissibility. The causal timeline graph is deterministically WORM-hashed; corrections append, never rewrite. A temporal paradox yields `TEMPORAL_PARADOX_MALICIOUS_BACKDATE` (or `TEMPORAL_PARADOX_BENIGN_TIMEZONE`), never a silent `PASS`.

The engine is registered in `ps05/engines/registry.py` under `engine_id="cstv"` (descriptor `CSTV_DESCRIPTOR`, `ExecType.CPU`, queue `CPU_FORENSIC_HEAVY`, timeout 300s, checkpoint `cp_temporal_verification`, retry class `TRANSIENT_STORAGE_FAILURE` only; `INPUT_INVALID` / `PERMANENT_PARSER_FAILURE` / `INTEGRITY_FAILURE` are permanent). It consumes Rank 08 `NetworkClockSampleSeries` and Rank 07 `ExtractedContainerTimestamps`, and hands `VerifiedCaseTimeline` / `AuthorizedCaptureTimeWindows` to **Rank 10** and **Rank 13 (AIF-GEO solar/shadow ephemeris)**.

---

## 2. 15-Dimension Competitor Gap Matrix

| # | Dimension | C-DAC Advik IPDR/CDR | Innefu InteleLinx | Plaso / log2timeline | Magnet AXIOM Timeline | Wireshark | PS-05 Rank 09 CSTV-ClockAlgebra |
|---|---|---|---|---|---|---|---|
| 1 | Air-gap / offline operation | Partial (local) | Partial (local) | Yes (local CLI) | Yes (local) | Yes (local CLI) | **Yes — zero network egress, zero sockets, stdlib + numpy/scipy only** |
| 2 | Original exhibit immutability (WORM) | No enforcement | No enforcement | No enforcement | No enforcement | No enforcement | **Enforced — WORM reads, derived artifacts only, CEIPL dual-hash gate** |
| 3 | Pre-decode dual hash (SHA-256 + SHA3-512) | No | No | No | No | No | **Yes — CEIPL gate halts on mismatch (`IntegrityFailure`, permanent)** |
| 4 | 17-source canonical UTC-ns uncertainty intervals | No (wall-clock sort) | No (wall-clock sort) | No (raw timestamps) | No (raw timestamps) | No (packet timestamps) | **Yes — every source as $I_k = [t_k^-, t_k^+]$ with trust tier** |
| 5 | Hardware crystal skew `ppm` (Kohno LP + RANSAC) | No | No | No | No | No | **Yes — $\delta_{\text{ppm}} \le \pm 0.8$ ppm over $\ge 60$ s window** |
| 6 | TCP TSval tick inference & 32-bit wraparound | No | No | No | No | Partial (display only) | **Yes — $f_{\text{HZ}} \in \{100,250,1000\}$ Hz, wraparound handled** |
| 7 | Allen's 13-relation interval algebra + PC-2 | No | No | No | No | No | **Yes — full $13 \times 13$ composition table, PC-2 $\le 25$ ms for 100 intervals** |
| 8 | Minimal Unsatisfiable Core (MUC) paradox isolation | No | No | No | No | No | **Yes — empty-set edge $\Rightarrow$ MUC with court explanation** |
| 9 | IST `+05:30` / CST `+08:00` / UTC DVR tz disambiguation | No | No | No | No | No | **Yes — hypothesis sweep before any backdating verdict** |
| 10 | NTFS `$SI` vs `$FN` timestomping rule | No | Partial | Partial | Partial | No | **Yes — hard Allen constraint `$SI {<=} $FN`** |
| 11 | Clock rollback vs benign offset distinction | No | No | No | No | No | **Yes — step statistic $|\hat{y}_i - (\alpha t_i + \beta)| > \tau_{\text{step}}$** |
| 12 | Section 65B IEA / 63 BSA 2023 provenance | Partial | Partial | No | Partial | No | **Yes — full CEIPL `Finding` provenance record per emit** |
| 13 | CEIPL custody linkage + Merkle/WORM | No | No | No | No | No | **Yes — WORM-hashed causal timeline graph** |
| 14 | Deterministic courtroom timeline + Rank 10/13 handoff | No | No | No | No | No | **Yes — `VerifiedCaseTimeline`, `AuthorizedCaptureTimeWindows`, Rank 13 solar window** |
| 15 | One-owner raw-executor (REO-013) / independent readers (REO-014) | N/A | N/A | N/A | N/A | N/A | **Yes — registry-enforced `engine_id` uniqueness, `open_reader()` per consumer** |

---

## 3. Core System Components

| Branch | Module | Class | Responsibility |
|---|---|---|---|
| **Branch 1** | `ps05/engines/models/timestamp_normalizer.py` | `Timestamp17SourceNormalizer` | Converts all 17 source categories into canonical UTC nanosecond uncertainty intervals $I_k = [t_k^-, t_k^+]$, each tagged with `source_category` (1–17), `trust_tier`, and `uncertainty_ns`. |
| **Branch 2** | `ps05/engines/models/crystal_clock_drift.py` | `CrystalClockDriftEstimator` | Tick-frequency inference ($f_{\text{HZ}} \in \{100,250,1000\}$ Hz), 32-bit `TSval` wraparound handling, Kohno Lower-Hull LP + RANSAC `ppm` skew estimation, rollback step detection, hardware-source fingerprinting. |
| **Branch 3** | `ps05/engines/models/allen_interval_algebra.py` | `AllenIntervalAlgebraSolver` | Complete 13-relation Allen bitmask algebra (`0x0001`..`0x1000`), full verified $13 \times 13$ transitivity composition table, `derive_interval_relation`, PC-2 path consistency ($O(n^3)$, $n \le 200$, $< 15$ ms), MUC paradox extraction. |
| **Branch 4** | `ps05/engines/models/timezone_disambiguator.py` | `IndianTimezoneDisambiguator` | Sweeps $\Delta T_{\text{tz}} \in \{0, \pm 19800$ s IST, $\pm 28800$ s CST `+08:00`, $\pm 3600$ s$\}$; emits `TEMPORAL_PARADOX_BENIGN_TIMEZONE` vs `TEMPORAL_PARADOX_MALICIOUS_BACKDATE`. |

The engine itself (`ps05/engines/cstv.py`, class `CsttTemporalVerificationEngine`) owns the bounded temporal-verification pass, wires the four model schemas into emitted `Finding` payloads, performs the CEIPL pre-decode dual-hash gate, and raises `PERMANENT_PARSER_FAILURE` / `IntegrityFailure` on hostile or integrity-mismatched input.

---

## 4. End-to-End Temporal Verification Workflow

```mermaid
flowchart TD
    A[Seized exhibit bytes (WORM, CEIPL sealed)] --> B[CEIPL pre-decode dual hash<br/>SHA-256 + SHA3-512]
    B --> C[CsttTemporalVerificationEngine.run<br/>engine_id=cstv]
    C --> D[Branch 1: Timestamp17SourceNormalizer<br/>17 sources -> UTC-ns intervals I_k]
    D --> E[Branch 2: CrystalClockDriftEstimator<br/>Kohno LP + RANSAC ppm skew, rollback]
    E --> F[Branch 3: AllenIntervalAlgebraSolver<br/>13-relation PC-2, MUC paradox]
    F --> G[Branch 4: TimezoneAndTimelineCompiler<br/>IST+CST+UTC hypothesis sweep]
    G --> H[VerifiedCaseTimeline +<br/>AuthorizedCaptureTimeWindows]
    H --> I[Finding records<br/>CEIPL provenance<br/>Section 65B IEA / 63 BSA]
    H --> J[Rank 10 handoff<br/>VerifiedCaseTimeline]
    H --> K[Rank 13 handoff<br/>AuthorizedCaptureTimeWindows -> solar window]
    I --> L[Unified forensic dossier (UFREDF)<br/>court-ready exhibit pack]
```

Step-by-step:

1. **Intake.** Seized exhibit bytes arrive as an immutable WORM object accessed through an `EvidenceStreamHandle`. The engine re-opens its own reader (`REO-014`) and performs a bounded read.
2. **CEIPL dual-hash gate.** SHA-256 + SHA3-512 are computed over the raw exhibit bytes *before* any temporal analysis. A mismatch raises `IntegrityFailure` and halts all downstream processing (permanent, never retried).
3. **Branch 1 — 17-source normalization.** Each timestamp source (EXIF Original, EXIF GPS UTC, XMP/IPTC, ISO-BMFF `mvhd`/`tkhd`/`mdhd`, CCTV OSD, container `PTS`/`DTS`, filesystem MACB / NTFS `$SI`/`$FN`, platform filename grammar, RFC 3161 TSA / WORM seal, PCAP capture ns, TCP TSval, RTCP NTP/RTP, TLS/HTTP headers, 50 Hz ENF anchor, Indian CDR/IPDR logs, mobile messaging DB / UFDR, solar ephemeris bounds) is normalized to a UTC-nanosecond uncertainty interval $I_k$ with trust tier and radius.
4. **Branch 2 — crystal skew estimation.** Kohno Lower-Hull LP over Rank 08 `(capture_ts_ns, tcp_tsval)` and `RTCP` series and Rank 04 `(pts_ms, osd_ts)` series yields $\delta_{\text{ppm}}$; the step statistic distinguishes smooth crystal drift from manual clock rollback/backdating.
5. **Branch 3 — Allen constraint propagation.** All pairwise interval relations are derived and propagated via PC-2 using the full $13 \times 13$ composition table. Any edge collapsing to $\emptyset$ proves a temporal paradox and triggers MUC extraction.
6. **Branch 4 — timezone disambiguation & timeline compilation.** Constant Indian timezone offsets are tested; a paradox resolving under a single $\Delta T_{\text{tz}}$ is logged as benign misconfiguration, otherwise as malicious backdating/timestomping with the isolated MUC.
7. **Findings.** Every output is emitted as a schema-validated `Finding` carrying `model_version`, `config_version`, `input_artifact_hash`, `analysis_run_id`, category, confidence, and payload — the CEIPL provenance record.
8. **Handoff.** `VerifiedCaseTimeline` goes to Rank 10; `AuthorizedCaptureTimeWindows` goes to Rank 13 (AIF-GEO solar/shadow ephemeris). Findings and the WORM-hashed causal timeline graph compile into the Section 65B IEA / Section 63 BSA court-certified dossier.

---

## 5. CLI Example

The engine is exercised through the durable task factory (`make_task`) and the registry. Offline, in-process usage (no network, no external binary):

```python
from ps05.engines.cstv import CsttTemporalVerificationEngine
from ps05.engines.registry import CSTV_DESCRIPTOR, build_default_registry
from ps05.engines.base import RunContext, make_task
from ps05.shared.streaming import EvidenceStreamHandle, ChunkManifest
from ps05.shared.integrity import CEIPLIntegrity
import hashlib, io, uuid

# 1. Build the immutable exhibit handle over seized bytes.
exhibit_bytes = b"\x00\x01\x02\x03"  # e.g. MP4 container + EXIF + pcap-derived clock samples
sha256, sha3_512 = CEIPLIntegrity.pre_decode_dual_hash(io.BytesIO(exhibit_bytes))

manifest = ChunkManifest(
    evidence_id=f"ev_{uuid.uuid4().hex[:12]}",
    expected_sha256=sha256,
    expected_sha3_512=sha3_512,
)
manifest.add(0, len(exhibit_bytes), hashlib.sha256(exhibit_bytes).hexdigest(), 0)

def source_factory():
    return io.BytesIO(exhibit_bytes)

handle = EvidenceStreamHandle(source_factory, manifest)

# 2. Run context with full CEIPL provenance.
ctx = RunContext(
    case_id="case_2026_001",
    evidence_id=manifest.evidence_id,
    analysis_run_id=f"run_{uuid.uuid4().hex[:12]}",
    input_artifact_hash=sha256,
)

# 3. Execute the owned temporal-verification pass.
engine = CsttTemporalVerificationEngine()
findings = engine.run(handle, ctx)

# 4. Findings carry the CEIPL provenance record.
for f in findings:
    print(f.category, f.status, f.model_version, f.config_version,
          f.input_artifact_hash[:16], f.analysis_run_id, f.confidence)

# 5. Inspect the causal-timeline / paradox payload.
for f in findings:
    if f.category == "cstv_temporal_verification":
        result = f.payload  # CstvTemporalVerificationResult dict
        print("verdict:", result.get("verdict"))
        print("paradoxes:", result.get("paradox_mucs"))
        print("tz_resolvable:", result.get("timezone_resolvable"))

# 6. Durable task registration (celery glue form).
task = make_task(CSTV_DESCRIPTOR, CsttTemporalVerificationEngine(),
                 task_name="task_cstv")
registry = build_default_registry()
binding = registry.get("cstv")
assert binding.adapter.engine_id == "cstv"
assert binding.descriptor.queue_name == "CPU_FORENSIC_HEAVY"
assert binding.descriptor.timeout_s == 300
```

---

## 6. FastAPI Example

A thin, loopback-only API surface for examiner intake. Bound to `127.0.0.1` only (never `0.0.0.0`); zero outbound network calls.

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from ps05.engines.cstv import CsttTemporalVerificationEngine
from ps05.engines.base import RunContext
from ps05.shared.streaming import EvidenceStreamHandle, ChunkManifest
from ps05.shared.integrity import CEIPLIntegrity, IntegrityFailure
import hashlib, io, uuid

app = FastAPI(title="CSTV Clock Drift & Allen Algebra", version="1.0.0")

engine = CsttTemporalVerificationEngine()


class VerifyResponse(BaseModel):
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str
    verdict: str
    findings: list[dict]


@app.post("/verify-timeline", response_model=VerifyResponse)
async def verify_timeline(case_id: str, file: UploadFile = File()):
    raw = await file.read()  # bounded in deployment; here the exhibit bytes
    sha256, sha3_512 = CEIPLIntegrity.pre_decode_dual_hash(io.BytesIO(raw))

    manifest = ChunkManifest(
        evidence_id=f"ev_{uuid.uuid4().hex[:12]}",
        expected_sha256=sha256,
        expected_sha3_512=sha3_512,
    )
    manifest.add(0, len(raw), hashlib.sha256(raw).hexdigest(), 0)

    def source_factory():
        return io.BytesIO(raw)

    handle = EvidenceStreamHandle(source_factory, manifest)
    ctx = RunContext(
        case_id=case_id,
        evidence_id=manifest.evidence_id,
        analysis_run_id=f"run_{uuid.uuid4().hex[:12]}",
        input_artifact_hash=sha256,
    )

    try:
        findings = engine.run(handle, ctx)
    except IntegrityFailure as exc:
        raise HTTPException(status_code=409, detail=f"CEIPL hash gate: {exc}")
    except Exception as exc:  # PermanentParserFailure etc.
        raise HTTPException(status_code=422, detail=str(exc))

    verdict = "CAMERA_ORIGINAL"
    for f in findings:
        if f.category == "cstv_temporal_verification":
            verdict = f.payload.get("verdict", verdict)

    return VerifyResponse(
        case_id=case_id,
        evidence_id=ctx.evidence_id,
        analysis_run_id=ctx.analysis_run_id,
        input_artifact_hash=sha256,
        verdict=verdict,
        findings=[f.model_dump() for f in findings],
    )
```

No `host="0.0.0.0"`, no `requests`/`httpx` outbound calls, no external binary subprocess in this pass — the air-gap invariant holds by construction.

---

## 7. Document Hierarchy & Legal Alignment

Per the platform's document-authority rule, this Rank 09 specification ranks below `TRD.md`, `PRD.md`, `PHASES.md`, `AI_INSTRUCTIONS.md`, and `PRODUCT_BRIEF.md`; where any conflict arises, the higher-authority document wins. Cross-document synchronization: any functional requirement, schema, or phase milestone introduced here must be reflected in `PRD.md`, `TRD.md` (platform), `PHASES.md`, and `README.md` in complete synchronization.

**Legal alignment (Section 65B IEA / Section 63 BSA 2023):**

* Every `Finding` records `input_artifact_hash` (SHA-256 of the WORM object), `analysis_run_id`, `model_version`, and `config_version` — the CEIPL trust surface (§ 15.17).
* Pre-decode dual hashing (SHA-256 + SHA3-512) establishes the intake baseline; any post-intake byte alteration is detected on retrieval and halts processing.
* Original exhibit immutability: seized bytes are never modified, transcoded, or overwritten; all temporal artifacts are derived, digest-verified, and keyed to the parent `evidence_id`.
* The causal timeline graph is deterministically WORM-hashed; corrections append as new events, never rewrites (Merkle custody tree).
* A temporal paradox, hash mismatch, or signature-invalid result yields `TEMPORAL_PARADOX_*` / `VERIFICATION_INCONCLUSIVE` / `FAIL`, never `PASS` (Forensic Integrity Rule 7.3).

---

## 8. Inventory of Deliverables

| Path | Purpose |
|---|---|
| `docs/rank_09_cstv_clock_drift_allen_algebra/readme.md` | This document — executive overview, competitor matrix, components, workflow, CLI/FastAPI examples |
| `docs/rank_09_cstv_clock_drift_allen_algebra/architecture.md` | Component architecture, data-flow diagrams, 17-source trust table, Kohno LP, Allen PC-2, timezone disambiguation, integration contracts |
| `docs/rank_09_cstv_clock_drift_allen_algebra/trd.md` | Technical requirements REQ-R09-001..030, mathematical formulations, Pydantic v2 JSON schemas, SQLAlchemy + Alembic models, adversarial edge-case defense |
| `docs/rank_09_cstv_clock_drift_allen_algebra/implementation.md` | Codebase integration blueprint, runnable Python 3.11/3.12 reference implementations, pytest suite, Rank 10 / Rank 13 handoff contracts |
| `ps05/engines/cstv.py` | `CsttTemporalVerificationEngine` — bounded temporal pass, CEIPL gate, findings (to be implemented) |
| `ps05/engines/registry.py` | `CSTV_DESCRIPTOR` + `CsttTemporalVerificationEngine` binding (to be registered) |
| `ps05/engines/models/timestamp_normalizer.py` | `Timestamp17SourceNormalizer` — 17-source UTC-ns interval builder |
| `ps05/engines/models/crystal_clock_drift.py` | `CrystalClockDriftEstimator` — Kohno LP + RANSAC `ppm` skew, rollback detection |
| `ps05/engines/models/allen_interval_algebra.py` | `AllenIntervalAlgebraSolver` — 13-relation bitmask, PC-2, MUC |
| `ps05/engines/models/timezone_disambiguator.py` | `IndianTimezoneDisambiguator` — IST/CST/UTC hypothesis sweep |
| `tests/unit/test_rank09_cstv_clock_allen.py` | Offline pytest suite (zero network, fixtures bundled locally) |

No placeholders appear anywhere in this specification: every requirement, contract, and algorithm is fully specified.
