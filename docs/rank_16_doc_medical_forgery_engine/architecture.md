# Rank 16 — DocForensics-India: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** DocForensics-India — Wave 3 document forensics  
**Rank:** 16 | **Status:** Complete specification — zero placeholders  
**Canonical Package:** `ps05/engines/doc_forensics.py` (engine_id `doc_forensics`, stage_id `doc_forensics_analysis`) + `ps05/engines/models/{pdf_xref_analyzer.py, baseline_stroke_splicer.py, cdp_halftone_validator.py, indian_doc_validators.py}`  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `cryptography` + `pydantic` + `numpy` only  

---

## 1. End-to-End Architecture Diagrams

### 1.1 Mermaid — document intake through verdict

```mermaid
flowchart TB
    classDef exhibit fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef gate fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef branch fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef verdict fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef handoff fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef worm fill:#eceff1,stroke:#455a64,stroke-width:2px

    subgraph EX["Original Exhibit (read-only, seized bytes)"]
        E1["Exhibit bytes: PDF / scanned image / multi-page TIFF"]
        E2["CEIPL pre-decode dual-hash<br/>SHA-256 + SHA3-512"]
    end

    subgraph GATE["CEIPL Integrity Gate (halt on mismatch)"]
        G1["IntegrityFailure? -> QUARANTINE, permanent halt"]
    end

    subgraph ORCH["DocForensicsIndia orchestrator<br/>(stage_id: doc_forensics_analysis)"]
        O1["Run 4 branches in parallel<br/>bounded 1 MiB stream buffer"]
    end

    subgraph B1["Branch 1 — PDF XRef Revision Analyzer"]
        B11["%%EOF incremental-revision walk (/Prev chain)"]
        B12["Shadow-Attack /ByteRange invariant"]
        B13["Exploit reject: /JS /Launch /RichMedia /OpenAction"]
        B14["MaxRevisionDepth bound (circular /Prev)"]
    end

    subgraph B2["Branch 2 — Baseline & Stroke Splicer"]
        B21["Page rasterize @ fixed DPI"]
        B22["Per-line baseline MAD z-score"]
        B23["Stroke-width inconsistency profile"]
        B24["Font-subset anomaly detection"]
    end

    subgraph B3["Branch 3 — CDP / Halftone Validator"]
        B31["Radial 2D-FFT halftone spectrum"]
        B32["Peak ratio P_peak / P_median"]
        B33["CDP Shannon entropy per block"]
        B34["Stamp-clone / copy-move localization"]
    end

    subgraph B4["Branch 4 — Indian Document Validator"]
        B41["Aadhaar Verhoeff D5 checksum (12-digit)"]
        B42["PAN 5+4+1 structural regex"]
        B43["MLC report field consistency"]
        B44["Court-order seal / header detection"]
    end

    subgraph VER["Verdict Aggregation (5-state enum)"]
        V1["CLEAN / SUSPECT / CONFIRMED_FORGERY<br/>INCONCLUSIVE / QUARANTINE"]
        V2["REQUIRES_HUMAN_REVIEW flag -> Rank 14 UFREDF"]
    end

    subgraph HAND["Rank 17 Handoff + Rank 14 Dossier"]
        H1["PDQ perceptual hash + BLAKE3 digest"]
        H2["Chat-priority metadata (messaging refs)"]
        H3["CEIPL-lineaged DocForensicsResult -> UFREDF"]
    end

    subgraph WORM["CEIPL WORM Vault"]
        W1["input_artifact_hash + analysis_run_id<br/>Merkle custody root per finding"]
    end

    E1 --> E2 --> GATE
    GATE -->|pass| ORCH
    ORCH --> B1 & B2 & B3 & B4
    B1 --> VER
    B2 --> VER
    B3 --> VER
    B4 --> VER
    VER --> HAND
    HAND --> H3 --> WORM
    HAND --> H1
    HAND --> H2

    linkStyle default stroke-width:2px,fill:none,stroke:#999
    class E1,E2 exhibit;
    class G1 gate;
    class O1 branch;
    class B11,B12,B13,B14 branch;
    class B21,B22,B23,B24 branch;
    class B31,B32,B33,B34 branch;
    class B41,B42,B43,B44 branch;
    class V1,V2 verdict;
    class H1,H2,H3 handoff;
    class W1 worm;
```

### 1.2 ASCII — Branch 1 PDF XRef Shadow-Attack architecture

```
ORIGINAL EXHIBIT (PDF, read-only)
        |
        v
CEIPL DUAL-HASH GATE  (SHA-256 + SHA3-512, 1 MiB bounded stream)
        |  mismatch -> IntegrityFailure -> QUARANTINE (permanent halt)
        v
PDF PARSER GUARD
  - Reject /JS, /Launch, /RichMedia, /OpenAction, embedded files  -> PdfExploitRejected
  - Bounded buffer, no full-file mmap
        |
        v
%%EOF INCREMENTAL-REVISION WALK  (backward via /Prev chain)
  - MaxRevisionDepth bound (default 64)
  - Circular /Prev loop -> MaxRevisionDepthExceeded
        |
        v
FOR EACH REVISION i:
  - Read XRef trailer: /Prev, /Root, /Size, /ByteRange, /Length, object count
  - SHADOW-ATTACK INVARIANT:
      ByteRange [start,length] must exactly delimit the signed digest region
      for incremental save i. Mismatch -> ByteRangeMismatch (CONFIRMED_FORGERY signal)
        |
        v
PdfRevisionSummary[] (one per revision: index, /Prev, /ByteRange, /Length, exploit flags)
        |
        v
DocForensicsResult + CEIPL lineage
```

### 1.3 ASCII — Branch 2 Baseline & Stroke Splice

```
PAGE RASTER (fixed DPI, config 200)
        |
        v
TEXT-LINE BASELINE DETECTION  (Hough-style projection on ink density)
        |
        v
BASELINE OFFSET SERIES  [offset_1 ... offset_n]
        |
        v
MEDIAN + MAD  (median, MAD = median(|offset_i - median|))
        |
        v
z_i = (offset_i - median) / (1.4826 * MAD)
        |  |z_i| > z_max (default 3.5) -> BaselineSplice candidate
        v
STROKE-WIDTH PROFILE per glyph run
        |  inconsistent width within run -> StrokeWidthInconsistency
        v
FONT-SUBSET CHECK  (embedded subset covers rendered glyphs?)
        |  missing glyph -> FontSubsetAnomaly
        v
FontSubsetAnomaly[], BaselineAndStrokeSplice[]
```

### 1.4 ASCII — Branch 3 CDP / Halftone Validator

```
PAGE RASTER (fixed DPI)
        |
        v
RADIAL 2D-FFT  -> radial spectrum P(r)
        |
        v
HALFTONE PEAK RATIO = P_peak / P_median(r_annulus)
        |  ratio > T_peak -> HalftoneAnomaly (print-scan history inconsistent)
        v
COPY-DETECTION PATTERN (CDP) blocks
        |  Shannon entropy per block
        |  low/high entropy anomaly -> CdpEntropyAnomaly
        v
BLOCK-MATCHING on residual map
        |  clone-block count + bounding boxes -> stamp-clone / copy-move
        v
CdpHalftoneAssessment (peak ratio, CDP entropy, clone blocks, boxes)
```

### 1.5 ASCII — Branch 4 Offline Indian Document Validation

```
EXTRACTED TEXT (OCR / PDF text layer, coordinates preserved)
        |
        v
AADHAAR (12 digits)  -> Verhoeff D5 dihedral checksum
        |  invalid check digit -> AadhaarChecksumInvalid
        v
PAN  -> regex ^[A-Z]{5}[0-9]{4}[A-Z]{1}$  (+ checksum where applicable)
        |  invalid -> PanStructureInvalid
        v
MLC REPORT  -> doctor reg no., date, patient, medicine list present & consistent
        |  missing/inconsistent -> MlcFieldInconsistency
        v
COURT ORDER  -> header/footer seal blocks present & matched
        |  missing/mismatched -> CourtOrderSealAnomaly
        v
Indian validation results (all offline, no UIDAI / NSDL network call)
```

---

## 2. Branch Contracts & Output Schemas

Each branch is a stateless, pure function of the exhibit bytes (plus run context) and emits frozen Pydantic v2 findings:

| Branch | Input | Primary output | Finding type(s) |
|---|---|---|---|
| Branch 1 | PDF bytes | `PdfRevisionSummary[]` | `ByteRangeMismatch`, `PdfExploitRejected`, `MaxRevisionDepthExceeded` |
| Branch 2 | Page rasters | `FontSubsetAnomaly[]`, `BaselineAndStrokeSplice[]` | `FontSubsetAnomaly`, `StrokeWidthInconsistency`, `BaselineSplice` |
| Branch 3 | Page rasters | `CdpHalftoneAssessment` | `HalftoneAnomaly`, `CdpEntropyAnomaly`, `StampClone` |
| Branch 4 | Extracted text | Indian validation results | `AadhaarChecksumInvalid`, `PanStructureInvalid`, `MlcFieldInconsistency`, `CourtOrderSealAnomaly` |

All findings carry the CEIPL trust surface: `finding_id`, `engine_id`, `stage_id`, `case_id`, `evidence_id`, `analysis_run_id`, `model_version`, `config_version`, `input_artifact_hash`, `category`, `confidence`, `payload`, `status`.

---

## 3. Verdict Aggregation State Machine

```
Branch signals (4 branches)  -->  Aggregator  -->  5-state verdict

Rules (evaluated in order):
  1. PdfExploitRejected OR IntegrityFailure  --> QUARANTINE  (halt, examiner review)
  2. ByteRangeMismatch + corroborating splice/halftone/ID signal
                                              --> CONFIRMED_FORGERY
  3. One or more SUSPECT signals, no confirmation --> SUSPECT
  4. Zero signals, all branches pass          --> CLEAN
  5. Signals present but below threshold      --> INCONCLUSIVE

Orthogonal flag (independent of 5-state):
  REQUIRES_HUMAN_REVIEW = (verdict in {SUSPECT, CONFIRMED_FORGERY, QUARANTINE})
  --> routed to Rank 14 UFREDF examiner workbench for statutory sign-off
```

**Confidence semantics:** each finding carries `confidence` in [0,1]. The aggregator's final confidence is the max corroborated branch confidence; `CONFIRMED_FORGERY` requires ≥2 independent branches above `T_confirm` (default 0.75).

---

## 4. Security & Anti-Exploit Hardening

| Threat | Defense | Requirement |
|---|---|---|
| PDF `/FlateDecode` decompression bomb | Bounded 1 MiB stream buffer; cumulative decompressed-byte ceiling; ratio limit `R_max` | REQ-R16-021 |
| Circular `/Prev` XRef loop | `MaxRevisionDepth` bound (default 64); `MaxRevisionDepthExceeded` | REQ-R16-022 |
| `/JS`, `/Launch`, `/RichMedia`, `/OpenAction` | Hard reject before parsing; `PdfExploitRejected` permanent | REQ-R16-023 |
| Embedded file attachment | Reject `/EmbeddedFiles` / `/AF` relationships | REQ-R16-023 |
| Unicode homoglyphs in text layer | NFKC normalization + homoglyph map (Latin/Greek/Cyrillic/Devanagari lookalikes); flag `HomoglyphAnomaly` | REQ-R16-024 |
| Zip-slip / path traversal in attachments | `SafeZipPathAndBombGuard` (inherited from Rank 12 patterns) | REQ-R16-025 |
| Original exhibit mutation | Read-only stream; never transcode/overwrite; CEIPL pre-decode hash gate | REQ-R16-001, REQ-R16-002 |
| Network egress / model download | Air-gap: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict`; socket guard allows localhost only | REQ-R16-026, REQ-R16-027 |
| Unsafe model format | Rank 15 `SignedModelWeightRegistry` read-only: `.onnx` / `.safetensors` / `.json_pack` only | REQ-R16-028 |

---

## 5. Cross-Subsystem Integration Contracts

### 5.1 From Rank 01 (CEIPL WORM)
- Pre-decode dual-hash gate (SHA-256 + SHA3-512) on original exhibit bytes.
- Every finding registered with `input_artifact_hash`; `analysis_run_id` links to the custody run.
- Merkle custody root computed per finding; stored in WORM vault before any branch output is accepted.

### 5.2 From Rank 15 (Air-Gapped Signed Weight Registry)
- Any OCR/vision weights used by Branches 2–3 load **read-only** via `SignedModelWeightRegistry` (`.onnx` / `.safetensors` / `.json_pack`).
- Rank 16 writes nothing to `/models`; any write attempt raises `AirGapViolationEvent`.
- Rank 15 manifest schema is forward-compatible; no Rank 15 code change required.

### 5.3 To Rank 14 (UFREDF Archify Workbench)
- `DocForensicsResult` (frozen Pydantic v2) feeds the Rank 14 `ReproducibilityManifest` and dossier.
- `REQUIRES_HUMAN_REVIEW` findings route to the Rank 14 examiner workbench state machine (`AGGREGATED -> ... -> DOSSIER_LOCKED`).
- Section 63 BSA Part-A / Part-B declarations cite `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`.

### 5.4 To Rank 17 (PDQ / BLAKE3 Dedup + Chat-Priority)
- `DocForensicsResult` carries per-document perceptual hashes (PDQ-ready) and BLAKE3 content digests.
- Chat-priority metadata populated when the document references a messaging exhibit (WhatsApp/Telegram `file_hash` / `forwarded_score` lineage from Rank 12).
- Rank 17 performs bulk dedup and prioritizes non-duplicate, chat-referenced exhibits for GPU deepfake workers.

---

## 6. Data Flow & CEIPL Lineage

```
Exhibit bytes
   |
   v (SHA-256 + SHA3-512, bounded stream)
input_artifact_hash  --------------------------+
   |                                           |
   v                                           v
[Branch 1..4 pure analyses]                   Merkle custody root
   |                                           |
   v                                           v
DocForensicsResult (frozen Pydantic v2)  --->  WORM vault (commit_immutable)
   |                                           ^
   v                                           |
Per-branch findings + 5-state verdict         CEIPL trust surface on every row:
  - input_artifact_hash                       finding_id, engine_id, stage_id,
  - analysis_run_id                           case_id, evidence_id,
  - model_version, config_version           input_artifact_hash, model_version,
  - case_id, evidence_id                    config_version
```

*End of architecture.md.*
