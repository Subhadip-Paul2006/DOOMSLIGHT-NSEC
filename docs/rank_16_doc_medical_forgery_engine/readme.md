# Rank 16 — DocForensics-India: Sovereign Document & Medical Forgery Engine

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** DocForensics-India — Wave 3 document forensics  
**Rank:** 16 | **Status:** Complete specification — zero placeholders  
**Canonical Package:** `ps05/engines/doc_forensics.py` (engine_id `doc_forensics`, stage_id `doc_forensics_analysis`) + `ps05/engines/models/{pdf_xref_analyzer.py, baseline_stroke_splicer.py, cdp_halftone_validator.py, indian_doc_validators.py}`  
**Engines:** `doc_forensics` — 4-Branch document & medical forgery detection engine  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA) 2023; Section 65B Indian Evidence Act (IEA) 1872; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `cryptography` + `pydantic` + `numpy` only  
**Model loading:** Read-only via Rank 15 `SignedModelWeightRegistry` (`.onnx` / `.safetensors` / `.json_pack`); Rank 16 writes nothing to `/models`

---

## 1. Executive Overview & Why Document Forgery Detection Is Critical to Indian Cyber Cases

### 1.1 The Problem

Indian cyber and economic-offence cases increasingly hinge on **doctored paper and PDF exhibits**: forged Medico-Legal Case (MLC) reports, fabricated court orders, tampered bank statements, scanned Aadhaar/PAN identity documents, and synthetic prescriptions. Today, PS-05 examiners have no native pipeline to determine whether a document exhibit:

- was assembled by **incremental PDF revision saves** (Shadow-Attack `/ByteRange` tampering between revisions),
- carries **font-subset / baseline splice** anomalies indicating cut-and-paste text insertion,
- shows **print-scan halftone / Copy-Detection Pattern (CDP)** inconsistency or digital stamp cloning,
- bears a **fabricated Aadhaar number** (failed Verhoeff D5 checksum) or an invalid **PAN** (failing the 5+4+1 structural rule),
- or is a **re-issued / re-dated** medical certificate whose issuer-stamp and baseline geometry do not match the authentic template.

Without a dedicated document-forensics rank, these exhibits reach the examiner as unverified pixels, and the court receives no cryptographic line from exhibit bytes to the forgery finding. Rank 16 closes this gap with a **100% offline, zero-network, Section 63 BSA / Section 65B IEA-aligned** engine that produces court-citable, CEIPL-lineaged findings.

### 1.2 What Rank 16 Adds

Rank 16 introduces the **4-Branch `DocForensicsIndia` engine** registered under `ps05/engines/doc_forensics.py` (engine_id `doc_forensics`, stage_id `doc_forensics_analysis`):

| Branch | Module | Class | Responsibility |
|---|---|---|---|
| **Branch 1** | `ps05/engines/models/pdf_xref_analyzer.py` | `PdfXrefRevisionAnalyzer` | Binary PDF %%EOF / XRef incremental-revision walker; Shadow-Attack `/ByteRange` invariant verification; circular-`/Prev` loop and `/JS`/`/Launch`/`/RichMedia` exploit rejection |
| **Branch 2** | `ps05/engines/models/baseline_stroke_splicer.py` | `BaselineAndStrokeSplicer` | Font-subset / glyph-baseline splice detection; per-line baseline MAD z-score analysis; stroke-width inconsistency and stamped-text overlay localization |
| **Branch 3** | `ps05/engines/models/cdp_halftone_validator.py` | `CdpHalftoneValidator` | Radial 2D-FFT halftone screen-frequency analysis; Copy-Detection Pattern Shannon entropy; digital stamp-clone / copy-move localization |
| **Branch 4** | `ps05/engines/models/indian_doc_validators.py` | `IndianDocumentValidator` | Offline Aadhaar Verhoeff D5 checksum; PAN 5+4+1 structural regex; MLC report field consistency (doctor reg, date, patient, medicine); court-order header/footer seal detection |

**Key handoffs:**
- **From Rank 15 (`docs/rank_15_airgap_signed_weight_registry/`):** any OCR/vision weights used by Branches 2–3 load read-only through `SignedModelWeightRegistry`; Rank 16 writes nothing to `/models` and any write attempt raises `AirGapViolationEvent`.
- **To Rank 17 (`docs/rank_17_two_stage_phash_pdq_triage/`):** `DocForensicsResult` carries per-document perceptual hashes (PDQ-ready) and BLAKE3 content digests for dedup triage, plus chat-priority metadata when the document references a messaging exhibit.

### 1.3 Court Relevance

Under **Section 63 BSA 2023**, electronic records (including scanned documents and PDFs) are admissible as documents when authenticity is proved by verifiable structural facts — not by unchecked device metadata or visual appearance alone. Under **Section 65B IEA**, a certificate must state that the computer output was produced by a device in lawful control, that the storage medium's integrity is verifiable, and that the information was supplied in the ordinary course of activity.

Rank 16 satisfies this by:
- **CEIPL dual-hash gate** (SHA-256 + SHA3-512) on the original exhibit before any decode — a mismatch halts with `IntegrityFailure` (permanent, never retried).
- Every derived finding carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` — the exact CEIPL trust surface an examiner cites in the Section 65B certificate and the BSA Part-B dossier (handed to Rank 14 UFREDF reporting).
- **Five-state verdict enum** (`CLEAN / SUSPECT / CONFIRMED_FORGERY / INCONCLUSIVE / QUARANTINE`) — machine verdicts are never conflated with examiner opinion; `REQUIRES_HUMAN_REVIEW` routes to Rank 14 UFREDF examiner workbench.

---

## 2. 15-Dimension Competitor Gap Matrix

| # | Dimension | Adobe Acrobat Preflight | Amped Authenticate | Authentix / Forensically | C-DAC DEMS | Manual pixel diff | **Rank 16 DocForensics-India** |
|---|------|---|---|---|---|---|---|
| 1 | Binary PDF incremental-revision / XRef walk | Metadata-only | No | No | No | No | **Yes — `%%EOF` revision chain + `/ByteRange` Shadow-Attack invariant** |
| 2 | Circular `/Prev` loop rejection | Partial | No | No | No | No | **Yes — bounded revision walk, `MaxRevisionDepthExceeded`** |
| 3 | `/JS` `/Launch` `/RichMedia` exploit blocking | Warning only | No | No | No | No | **Yes — hard reject, `PdfExploitRejected`, halts pipeline** |
| 4 | Font-subset / baseline splice detection | No | Partial (visual) | Partial | No | Manual | **Yes — per-line baseline MAD z-score + stroke-width profile** |
| 5 | Print-scan halftone radial 2D-FFT | No | Partial | No | No | No | **Yes — peak-ratio screen-frequency anomaly scoring** |
| 6 | Copy-Detection Pattern Shannon entropy | No | No | No | No | No | **Yes — CDP entropy + irregular-block localization** |
| 7 | Digital stamp-clone / copy-move localization | No | Partial | No | No | Manual | **Yes — block-matching + CDP region cross-check** |
| 8 | Aadhaar Verhoeff D5 checksum (12-digit) | No | No | No | No | Manual | **Yes — deterministic D5 dihedral algebra, offline** |
| 9 | PAN 5+4+1 structural validation | No | No | No | No | Manual | **Yes — regex + checksum, offline** |
| 10 | MLC report field consistency (doctor/date/medicine) | No | No | No | No | Manual | **Yes — Indian medical-report field validator** |
| 11 | Court-order seal/header detection | No | No | No | No | Manual | **Yes — stamp-clone + header/footer structural check** |
| 12 | CEIPL dual-hash WORM lineage per finding | No | No | No | Partial | No | **Yes — `input_artifact_hash` + Merkle custody root** |
| 13 | Five-state verdict + human-review routing | No | No | No | No | No | **Yes — `CLEAN/SUSPECT/CONFIRMED_FORGERY/INCONCLUSIVE/QUARANTINE`** |
| 14 | Section 63 BSA / 65B IEA provenance | Marketing claim | No | No | Partial | No | **Yes — full CEIPL trust surface on every finding** |
| 15 | Air-gap / zero-network / offline-only | Cloud/SaaS | Cloud | Local | Local | Local | **Yes — zero egress, stdlib + pinned deps only** |

---

## 3. Core System Components

### Branch 1 — `PdfXrefRevisionAnalyzer` (`ps05/engines/models/pdf_xref_analyzer.py`)

- Streams PDF bytes with a **bounded 1 MiB buffer**; never memory-maps or fully loads multi-hundred-MB exhibits.
- Walks `%%EOF` markers backward through the XRef trailer chain (`/Prev`), enforcing `MaxRevisionDepth` (default 64) — circular `/Prev` loops raise `MaxRevisionDepthExceeded`.
- Rejects `/JS`, `/Launch`, `/RichMedia`, `/OpenAction`, `/AcroForm` JavaScript, and embedded file attachments before parsing — `PdfExploitRejected` is permanent.
- Computes the **Shadow-Attack invariant**: for each revision `i`, the byte range declared by `/ByteRange` must exactly delimit the signed digest region; any mismatch between the byte-range span and the incremental-save span raises `ByteRangeMismatch`.
- Emits `PdfRevisionSummary` (one per revision) with revision index, `/Prev` offset, `/ByteRange`, `/Length`, object count, XRef stream presence, and exploit flags.

### Branch 2 — `BaselineAndStrokeSplicer` (`ps05/engines/models/baseline_stroke_splicer.py`)

- Rasterizes each PDF page / document image at a fixed DPI (configurable, default 200).
- Detects per-text-line baselines via Hough-style projection; computes **median absolute deviation (MAD)** of baseline offsets and the **baseline z-score** per line: `z = (offset_i − median) / (1.4826 · MAD)`. Lines with `|z| > z_max` (default 3.5) are flagged as baseline splice candidates.
- Computes per-region stroke-width profiles; inconsistent stroke widths within a single glyph run indicate stamped/overlaid text (`StrokeWidthInconsistency`).
- Detects font-subset anomalies: embedded font subsets missing required glyphs for the rendered text (`FontSubsetAnomaly`), suggesting cut-and-paste from another document.

### Branch 3 — `CdpHalftoneValidator` (`ps05/engines/models/cdp_halftone_validator.py`)

- Applies a **radial 2D-FFT** to each page raster; halftone screen frequency appears as an annular peak in the radial spectrum. The **peak ratio** `P_peak / P_median` beyond threshold `T_peak` flags an inconsistent print-scan generation history (`HalftoneAnomaly`).
- Computes **Copy-Detection Pattern (CDP)** Shannon entropy over local blocks; low-entropy / high-entropy CDP regions indicate printed-then-rescanned or stamped-clone areas (`CdpEntropyAnomaly`).
- Localizes digital stamp-clone / copy-move via block-matching on the CDP/residual map; cross-checks against Branch 2 splice candidates.
- Emits `CdpHalftoneAssessment` with halftone peak ratio, CDP entropy, clone-block count, and localized bounding boxes.

### Branch 4 — `IndianDocumentValidator` (`ps05/engines/models/indian_doc_validators.py`)

- **Aadhaar (12-digit):** Verhoeff D5 dihedral checksum over the 12-digit number; invalid check digit → `AadhaarChecksumInvalid`. Fully offline, no UIDAI network call.
- **PAN:** `^[A-Z]{5}[0-9]{4}[A-Z]{1}$` structural regex + checksum where applicable; invalid → `PanStructureInvalid`.
- **MLC report:** validates presence/consistency of doctor registration number, date, patient name, and medicine list; missing/inconsistent fields → `MlcFieldInconsistency`. No medical diagnosis is ever made.
- **Court order:** header/footer seal structural detection; missing or mismatched seal blocks → `CourtOrderSealAnomaly`.
- All validators run offline against local reference tables only.

---

## 4. End-to-End Analysis Workflow

```
EXHIBIT (PDF / scanned image / TIFF)
        |
        v
[CEIPL dual-hash gate: SHA-256 + SHA3-512]  -->  mismatch -> IntegrityFailure (halt)
        |
        v
[DocForensicsIndia orchestrator: run all 4 branches]
        |
        +-- Branch 1: PdfXrefRevisionAnalyzer  --> PdfRevisionSummary[]
        +-- Branch 2: BaselineAndStrokeSplicer --> FontSubsetAnomaly[], BaselineAndStrokeSplice[]
        +-- Branch 3: CdpHalftoneValidator     --> CdpHalftoneAssessment
        +-- Branch 4: IndianDocumentValidator  --> Indian validation results
        |
        v
[Verdict aggregation: 5-state enum]
        |
        v
DocForensicsResult (CEIPL-lineaged: input_artifact_hash, analysis_run_id, ...)
        |
        +---> Rank 17: PDQ/BLAKE3 dedup + chat-priority triage
        +---> Rank 14: UFREDF examiner dossier (REQUIRES_HUMAN_REVIEW)
```

**Verdict rules:**
- Any `PdfExploitRejected` or `IntegrityFailure` → `QUARANTINE` (halt, examiner review).
- Any `CONFIRMED_FORGERY` signal (ByteRange mismatch + splice + halftone + invalid Indian ID corroborated) → `CONFIRMED_FORGERY`.
- One or more `SUSPECT` signals without corroboration → `SUSPECT`.
- No signals, all branches pass → `CLEAN`.
- Signals present but below confirmation threshold / missing CEIPL lineage → `INCONCLUSIVE`.
- `REQUIRES_HUMAN_REVIEW` is an orthogonal flag set when `SUSPECT`/`CONFIRMED_FORGERY` or `QUARANTINE`, routed to Rank 14 UFREDF workbench.

---

## 5. CLI & FastAPI Examples

### CLI (offline)

```bash
# Analyze a single document exhibit (read-only, zero network)
ps05 doc-forensics analyze \
  --exhibit /mnt/vault/exhibits/MLC_2026_0412.pdf \
  --case-id CASE-2026-0881 \
  --evidence-id EVID-2026-0881-03 \
  --analysis-run-id RUN-2026-12-08-001 \
  --output /mnt/vault/findings/MLC_2026_0412.docforensics.json

# Batch directory of scanned documents
ps05 doc-forensics batch \
  --input-dir /mnt/vault/exhibits/bank_statements/ \
  --case-id CASE-2026-0882 \
  --verdict-threshold suspect

# Air-gap self-test (validates offline-only, no egress)
ps05 airgap selftest --scope doc_forensics
```

### FastAPI endpoint (`ps05/api/doc_forensics.py`)

```http
POST /api/v1/doc-forensics/analyze
Authorization: Bearer <case-scoped token>
Content-Type: application/json

{
  "exhibit_hash": "sha256:...",
  "case_id": "CASE-2026-0881",
  "evidence_id": "EVID-2026-0881-03",
  "analysis_run_id": "RUN-2026-12-08-001",
  "branches": ["xref", "baseline_stroke", "cdp_halftone", "indian_id"],
  "verdict_threshold": "suspect"
}
```

Response returns a `DocForensicsResult` (Pydantic v2, frozen) with CEIPL trust surface and per-branch findings, ready for Rank 14 UFREDF dossier inclusion.

---

## 6. Traceability

| Concern | Where specified |
|---|---|
| Requirements REQ-R16-001..030 | `trd.md` §1 |
| Math formulations (ByteRange invariant, MAD z-score, halftone peak ratio, Verhoeff D5) | `trd.md` §2 |
| Pydantic v2 schemas (5 schemas) | `trd.md` §3 |
| SQLAlchemy 2.0 DDL + Alembic migration | `trd.md` §4 |
| Architecture diagrams & branch contracts | `architecture.md` |
| Concrete Python code + pytest suite | `implementation.md` |
| Rank 17 handoff (PDQ/BLAKE3 + chat-priority) | `readme.md` §1.2, `implementation.md` §Rank-17-handoff |

---

*End of readme.md.*
