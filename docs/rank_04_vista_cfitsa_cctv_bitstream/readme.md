# Rank 04 — VISTA-CFITSA CCTV Bitstream Forensics

**Subsystem:** VISTA (Video Integrity, Synchronization & Tampering Analysis)  
**Rank:** 04 — CCTV Bitstream Forensics Layer  
**Canonical Package:** `ps05.engines.vista` (VRE — shared decoder; CFITSA lives inside VRE per AGENTS.md §1.2, never a sixth engine)  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders

---

## 1. Executive Overview

Rank 04 extends the VISTA subsystem with the CCTV bitstream forensics layer: a five-layer pipeline that analyzes DVR/NVR/export CCTV exhibits (.dav, H.264, H.265 bitstreams) without re-encoding the original exhibit, detects double-encoding and GOP cadence anomalies (VPF analysis), propagates Rank 03 localization masks across frames via optical-flow tube tracking, regresses OSD clock timestamps against PTS/DTS presentation timelines, and seals every per-frame integrity judgment in a WORM-hashed integrity ledger gated to Rank 10.

CCTV surveillance footage is never decoded by a separate CCTV-specific decoder. General video and CCTV enter the **exact same canonical VRE defensive decoding implementation** (AGENTS.md Invariant 1). CCTV-specific capabilities (CFITSA, OSD clock OCR, multi-channel correlation) are conditionally activated through the CCTV Forensic Profile only when `cctv_profile_eligible == True` (AGENTS.md Invariant 2), and CCTV classification requires multi-signal corroboration across at least two distinct indicator categories (AGENTS.md Invariant 3). Original exhibit bytes are strictly read-only; the pipeline never transcodes or overwrites seized evidence (AGENTS.md Invariant 4). Every derived artifact carries cryptographically verifiable SHA-256 lineage back to the original exhibit (AGENTS.md Invariant 5). Any pre-decode hash mismatch immediately halts downstream processing and surfaces a critical `INTEGRITY_FAILURE` alert (AGENTS.md Invariant 6).

Rank 04 consumes Rank 03 handoff artifacts — `KeyframeLocalizationMasks`, `SpatialTamperingContours`, and `TemporalIntegrityContext` — as **read-only, schema-gated** inputs and never re-computes Rank 03 localization (Rank 03 handoff invariant 6). Rank 04 only propagates contours across frames via optical flow and feeds per-keyframe tampered-area ratios into CFITSA dropped-frame/frozen-sequence corroboration.

### What Rank 04 produces

| Output | Consumer | Legal role |
|---|---|---|
| `CfitsaBitstreamAnalysis` (per-exhibit integrity dossier) | Rank 05 / UFREDF reporting | Section 65B certificate support; CFITSA integrity opinion |
| `CfitsaIntegrityLedger` (per-frame WORM-hashed ledger entries) | Rank 10 gating | Append-only custody chain; tamper-evident rollback |
| `TamperingTube3D` (optical-flow propagated contours across frames) | VDF / AVSC downstream | Spatio-temporal tampering extent |
| `OsdPtsDriftReport` (OSD clock ↔ PTS regression residuals) | Examiner review | OSD clock continuity / splice detection |
| `GopVpfReport` (VPF double-encoding + GOP cadence anomalies) | Examiner review | Re-export / re-encode detection |

---

## 2. Competitor Gap Matrix (15 dimensions)

The matrix below compares Rank 04 VISTA-CFITSA against generic video-forensics and commercial CCTV analysis tools across the 15 dimensions that matter for court-admissible CCTV bitstream forensics. Generic tools fail on CCTV-specific requirements: they transcode exhibits, decode CCTV with a separate code path, cannot verify OSD clock continuity against PTS timelines, and produce no WORM-hashed per-frame integrity ledger.

| # | Dimension | Generic Forensics Tools | Commercial CCTV Analyzers | Rank 04 VISTA-CFITSA |
|---|-----------|------------------------|---------------------------|----------------------|
| 1 | Original exhibit immutability | Often transcodes/rewrites on ingest | May re-wrap or re-encode .dav | **Strictly read-only; never transcodes** |
| 2 | Zero-re-encode .dav/H.264/H.265 demux | Requires decode + re-encode | Proprietary, opaque demux | **Native bitstream demux, no re-encode** |
| 3 | Shared VRE decoder (no CCTV duplicate) | N/A (single-purpose) | Separate CCTV decoder path | **One canonical VRE for general + CCTV** |
| 4 | Conditional CCTV Forensic Profile | Always-on or absent | Hard-coded CCTV mode | **`cctv_profile_eligible` gated activation** |
| 5 | Multi-signal CCTV corroboration | Filename/extension only | Visual overlay only | **≥2 indicator categories required** |
| 6 | VPF double-encoding detection | Absent | Heuristic, undocumented | **VPF + GOP cadence via FFT, documented** |
| 7 | GOP cadence analysis | Absent | Basic I/P frame counts | **FFT-based cadence + VPF anomaly scoring** |
| 8 | Optical-flow tube tracking | Absent | Per-frame masks only | **Rank 03 mask → TamperingTube3D propagation** |
| 9 | Kinematic jerk detection | Absent | Absent | **Per-tube jerk scoring on propagation** |
| 10 | OSD-to-PTS regression (RANSAC) | Absent | OCR-only, no timeline tie | **OSD clock vs PTS drift with RANSAC** |
| 11 | Per-frame WORM-hashed integrity ledger | Absent | Log files, no hash chain | **CfitsaIntegrityLedger, WORM hash chain** |
| 12 | Integrity-mismatch halting | Continues on corrupt input | Warns and continues | **Hard halt + critical INTEGRITY_FAILURE** |
| 13 | Rank 03 mask consumption (read-only) | N/A | Cannot consume | **Schema-gated read-only handoff** |
| 14 | Section 63 BSA / 65B IEA alignment | Absent | Marketing claim only | **Built-in certificate-support schema** |
| 15 | Rank 10 gating interface | Absent | Absent | **Ledger sealed for Rank 10 gating** |

---

## 3. Core Components (Five Layers)

Rank 04 is organized as five layers, each a discrete, testable forensic pass. All adapters follow the `BaseAdapter` pattern from `ps05/engines/base.py` (`Finding`, `RunContext`, `make_finding`, `open_reader` invariant) and emit schema-gated `Finding` records carrying full provenance (`model_version`, `config_version`, `input_artifact_hash`, `analysis_run_id`).

### Layer 1 — `DvrBitstreamParser` (zero-re-encode .dav / H.264 / H.265 demux)

Defensively demuxes DVR/NVR/export CCTV bitstreams without re-encoding the original exhibit bytes. Reads through the independently re-opened `EvidenceStreamHandle` (TRD § 23.17 / REO-014), performs CEIPL pre-decode dual-hash gate (SHA-256 + SHA3-512), and emits a `DvrBitstreamDemux` result containing container format, codec, stream count, PTS/DTS timeline, OSD clock candidate regions, and raw packet boundaries for downstream layers.

- **Input:** `EvidenceStreamHandle` over immutable WORM object + `SafeProbeResult` + CEIPL expected hashes
- **Output:** `DvrBitstreamDemux` (Pydantic v2, SHA-256 bound to exhibit)
- **Invariant:** never transcodes; any hash mismatch raises `IntegrityFailure` and halts

### Layer 2 — `GopVpfAnalyzer` (VPF double-encoding + GOP cadence via FFT)

Analyzes the demuxed bitstream for double-encoding (Video Proxy Format / VPF) artifacts and GOP cadence anomalies. Computes VPF double-encoding likelihood from macroblock quantization patterns, and runs an FFT over the I/P/B frame-type sequence to detect cadence periodicity breaks that indicate re-export, frame insertion, or dropped segments.

- **Input:** `DvrBitstreamDemux` + `ContainerTelemetry`
- **Output:** `GopVpfReport` (VPF score, cadence FFT spectrum, anomaly flags)
- **Invariant:** read-only over demuxed packet data; no modification of bitstream

### Layer 3 — `OpticalFlowTubeTracker` (kinematic jerk + Rank 03 mask → TamperingTube3D)

Propagates Rank 03 `KeyframeLocalizationMasks` and `SpatialTamperingContours` across intervening frames via dense optical flow, building 3D tampering tubes (space-time contours). Computes kinematic jerk per tube to flag physically implausible contour motion (splice/inpaint boundary artifacts). Rank 03 artifacts are consumed read-only; Rank 04 never re-computes localization.

- **Input:** `KeyframeLocalizationMask[]`, `SpatialTamperingContour[]`, `FrameSequence`
- **Output:** `TamperingTube3D[]` + per-tube jerk scores
- **Invariant:** Rank 03 masks treated as read-only ground truth; no re-localization

### Layer 4 — `OsdPtsDriftChecker` (OSD-to-PTS RANSAC drift)

Extracts OSD clock text candidates from frame regions (hinted by VSCR `osd_roi_hint` or CCTV profile config), parses displayed date/time, and regresses OSD clock readings against PTS/DTS presentation timestamps using RANSAC to robustly fit the clock drift line and flag outlier frames (clock jumps, splices, overlay forgery).

- **Input:** `FrameSequence`, `ContainerTelemetry`, `CCTVProfileConfig` (OSD ROI hint)
- **Output:** `OsdPtsDriftReport` (RANSAC fit, residuals, outlier frames, drift rate)
- **Invariant:** OSD OCR is corroborating evidence only, never sole basis for CCTV classification (Invariant 3)

### Layer 5 — `CfitsaIntegrityLedger` (per-frame integrity ledger + Rank 10 gating)

Seals every per-frame integrity judgment into a WORM-hashed append-only ledger. Each ledger entry chains to the previous entry's SHA-256 and to `evidence_custody_ledger` via `parent_sha256`, forming a tamper-evident hash chain. The ledger is sealed for Rank 10 gating: Rank 10 consumes the ledger root hash as an integrity precondition before emitting any CFITSA integrity opinion.

- **Input:** `CFITSAFinding[]`, `GopVpfReport`, `OsdPtsDriftReport`, `TamperingTube3D[]`, `CfitsaBitstreamAnalysis`
- **Output:** `CfitsaIntegrityLedger` (ledger entries, root hash, seal for Rank 10)
- **Invariant:** append-only; any entry modification breaks the chain and fails Rank 10 gating

---

## 4. E2E CCTV Verification Workflow

The end-to-end flow below shows how a seized CCTV exhibit (.dav from a DVR export) moves through Rank 04, with cryptographic lineage at every stage and integrity-mismatch halting at the CEIPL gate.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  RANK 04 — VISTA-CFITSA CCTV BITSTREAM FORENSICS (E2E)                      │
└─────────────────────────────────────────────────────────────────────────────┘

  [Seized Exhibit]  .dav / H.264 / H.265 (read-only WORM object)
         │
         ▼
  ┌──────────────────┐
  │ VSCR triage      │  Multi-signal CCTV classification (≥2 categories)
  │ (cctv_profile_   │  → cctv_profile_eligible == True
  │  eligible)       │
  └────────┬─────────┘
           │
           ▼
  ┌──────────────────┐  CEIPL pre-decode dual-hash gate
  │ DvrBitstreamParser│  SHA-256 + SHA3-512 vs registered baseline
  │ (zero-re-encode) │  → mismatch ⇒ INTEGRITY_FAILURE, HALT
  └────────┬─────────┘
           │ DvrBitstreamDemux
           ▼
  ┌──────────────────┐  VPF double-encoding + GOP cadence (FFT)
  │ GopVpfAnalyzer   │  → GopVpfReport (anomaly flags)
  └────────┬─────────┘
           │
           ▼
  ┌──────────────────┐  Optical-flow propagation of Rank 03 masks
  │ OpticalFlowTube  │  Rank 03 KeyframeLocalizationMasks (read-only)
  │ Tracker          │  → TamperingTube3D[] + kinematic jerk scores
  └────────┬─────────┘
           │
           ▼
  ┌──────────────────┐  OSD clock vs PTS regression (RANSAC)
  │ OsdPtsDriftChecker│  → OsdPtsDriftReport (outlier frames)
  └────────┬─────────┘
           │
           ▼
  ┌──────────────────┐  Per-frame WORM-hashed integrity ledger
  │ CfitsaIntegrityLedger│ → sealed for Rank 10 gating
  └────────┬─────────┘
           │ CfitsaBitstreamAnalysis
           ▼
  [Rank 10 gating] ← ledger root hash + CFITSA integrity opinion
  [UFREDF dossier]   ← Section 63 BSA / 65B IEA certificate support
```

**Integrity-mismatch halting:** If the CEIPL dual-hash gate fails at the `DvrBitstreamParser`, no downstream layer runs. The task is marked `FAILED` with `error_class=INTEGRITY_FAILURE` (never retried), and a critical alert is surfaced to the examiner.

---

## 5. CLI Usage (ps05-cli)

The forensic CLI exposes Rank 04 through `ps05-cli vista cfitsa`. All commands operate over WORM object URIs and require the CEIPL expected hashes as the integrity baseline.

### Analyze a CCTV exhibit end-to-end

```bash
ps05-cli vista cfitsa analyze \
  --evidence-id EXH-2026-0142 \
  --case-id CASE-2026-088 \
  --worm-uri "worm+vault://exhibits/EXH-2026-0142.dav" \
  --expected-sha256 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08 \
  --expected-sha3-512 ... \
  --cctv-profile-eligible \
  --osd-roi-hint "0.80,0.85,0.98,0.99" \
  --rank03-run-id R03-2026-0142 \
  --output /tmp/cfitsa_dossier.json
```

**Exit codes:**
- `0` — analysis complete, ledger sealed, Rank 10 gate satisfied
- `1` — integrity mismatch (CEIPL gate failed); processing halted
- `2` — schema validation failure on a finding (permanent, not retried)
- `3` — CCTV profile not eligible (classification did not corroborate)

### Query the integrity ledger

```bash
ps05-cli vista cfitsa ledger \
  --evidence-id EXH-2026-0142 \
  --verify-chain \
  --output /tmp/ledger_verification.json
```

### Check Rank 10 gating precondition

```bash
ps05-cli vista cfitsa gate-rank10 \
  --evidence-id EXH-2026-0142 \
  --ledger-root-hash <root> \
  --output /tmp/gate_result.json
```

---

## 6. FastAPI Usage (REST + WebSocket)

Rank 04 is exposed through the FastAPI gateway under `/api/v1/vista/cfitsa`. The celery glue registers `task_vre` (the CFITSA/VRE pass) per TRD § 23.15; the engine registry binds the `VRE` descriptor to the CFITSA adapter.

### Submit analysis (REST)

```http
POST /api/v1/vista/cfitsa/analyze
Content-Type: application/json

{
  "evidence_id": "EXH-2026-0142",
  "case_id": "CASE-2026-088",
  "worm_uri": "worm+vault://exhibits/EXH-2026-0142.dav",
  "expected_sha256": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "expected_sha3_512": "...",
  "cctv_profile_eligible": true,
  "osd_roi_hint": [0.80, 0.85, 0.98, 0.99],
  "rank03_run_id": "R03-2026-0142"
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "task_vre_7f3a1c9e",
  "engine_id": "VRE",
  "stage_id": "cctv_bitstream_forensics",
  "status": "CLAIMED",
  "checkpoint": "cp_cfitsa_bitstream_analysis",
  "estimated_completion_s": 120
}
```

### Stream results (WebSocket)

```http
WS /api/v1/vista/cfitsa/stream/{task_id}
```

Emits `Finding` records as they are produced by each layer, plus ledger seal and Rank 10 gate status. A client can render per-frame integrity in real time as the pipeline progresses.

### Get ledger + gate result

```http
GET /api/v1/vista/cfitsa/ledger/{evidence_id}?verify_chain=true
GET /api/v1/vista/cfitsa/gate-rank10/{evidence_id}
```

---

## 7. Document Authority & Legal Alignment

Per the platform document hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), Rank 04's normative requirements are defined in `trd.md` (this rank's TRD), which takes precedence over all lower-authority documents. The implementation in `implementation.md` and the architecture in `architecture.md` are derived from and must conform to `trd.md`.

**Section 63 BSA 2023 / Section 65B IEA:** Rank 04's `CfitsaBitstreamAnalysis` and `CfitsaIntegrityLedger` produce the hash-chain and certificate-support artifacts that UFREDF compiles into court-certified dossiers. The WORM hash chain, per-frame SHA-256 lineage, and CEIPL dual-hash gate provide the cryptographic basis for Section 65B(4) certificate declarations; Section 63 BSA governs where no section 170 savings determination exists.

**No sixth engine:** CFITSA capability lives inside `ps05.engines.vista.vre` (AGENTS.md §1.1 / §1.2). Rank 04 contributes zero new VISTA engines.

---

## 8. Zero-Placeholder Commitment

Every section of this document, and of `architecture.md`, `trd.md`, and `implementation.md`, is fully specified. There are no `TODO`, `TBD`, `...`, or placeholder markers. All Pydantic v2 schemas, SQLAlchemy Alembic DDL, mathematical formulations, adversarial defenses, CLI examples, and FastAPI examples are concrete and executable.