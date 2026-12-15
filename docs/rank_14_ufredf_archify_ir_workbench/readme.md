# Rank 14 — UFREDF-Archify Workbench: Court-Ready Forensic Dossier & Statutory Reporting

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** UFREDF — Unified Forensic Reporting & Evidence Dossier Framework
**Rank:** 14 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/ufredf.py` (engine_id `ufredf`, stage_id `ufredf_dossier_compile`) + `ps05/api/dossiers.py` + `ps05/cli/main.py`
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA) 2023 Schedule Part-A (Custodian) + Part-B (Expert); Section 65B Indian Evidence Act (IEA) 1872; CEIPL WORM dual-hash chain; RFC 8785 Canonical JSON; Ed25519 digital signatures
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib + `cryptography` + `pydantic` only

---

## 1. Executive Overview & Why Dual-Layer Reporting Protects Indian Prosecutions

### 1.1 The Problem

Indian forensic software outputs are routinely excluded or heavily challenged in criminal courts for two root causes:

1. **Conflation of machine probability with human testimony.** Commercial tools (`Amped FIVE`, `Sensity AI`, `Resemble Intelligence`, `Magnet AXIOM`) export static PDFs that present a single black-box score ("94% probability of deepfake") as if it were an expert opinion. Under Indian evidence law, an automated score is not admissible as proof; only a human examiner's reasoned opinion, grounded in verifiable signals, carries weight.

2. **No cryptographic reproducibility.** Static PDFs cannot be re-verified as structured machine graphs. There is no way for a judge, prosecutor, or defense expert to mathematically confirm that zero bytes of the report, heatmap, or examiner sign-off were altered after the report was locked. There is no Ed25519 signature envelope, no Merkle custody root, no RFC 8785 canonical JSON Intermediate Representation (IR) that can be independently hashed.

PS-05 Rank 14 solves both problems with the **UFREDF-Archify Workbench** — a 4-branch engine that separates immutable machine computation (Layer 1) from signed human statutory testimony (Layer 2), producing court-admissible dossiers under Section 63 BSA (2023) Schedule Part-A/Part-B and Section 65B IEA.

### 1.2 What Rank 14 Adds

Rank 14 completes **Wave 2** by building the **4-Branch `UFREDF-ArchifyWorkbench` Engine**:

| Branch | Module | Class | Responsibility |
|---|---|---|---|
| **Branch 1** | `ps05/engines/ufredf.py` | `DossierEvidenceAggregator` | Collects all immutable WORM-hashed outputs from Ranks 01–13 for a case/exhibit (CEIPL custody, TransLineage-RE, CDVF-HybridGNN, AIF-IMLF masks, VISTA-CFITSA GOP/VPF/OSD, AURAS ENF/RIR/ADDE, VISTA-AVSC lip-sync/rPPG, CMMS atom trees/DQT, ONTF PCAP/JA4/carved links, CSTV Allen MUCs, VISTA-CVI tracks/ANPR, C2PA/PRNU provenance, UFDR/XRY/E01 hash-swap alerts, AIF-GEO solar/shadow proofs); locks a **Reproducibility Manifest** (engine version, container image hash, ONNX/PyTorch model-weight SHA-256 digests, calibration profile version, RNG seed, UTC timestamps) into every dossier |
| **Branch 2** | `ps05/engines/models/archify_ir_compiler.py` | `ArchifyIrCompiler` | Compiles aggregated case findings into a schema-validated **Archify JSON IR** (`*.archify.json`) conforming to `archify.config.json`, serialized via **RFC 8785 Canonical JSON (JCS)** and sealed with an **Ed25519 digital signature + Merkle root** |
| **Branch 3** | `ps05/engines/models/bsa63_pdf_renderer.py` | `Section63BsaPdfCompiler` | Renders an offline, print-ready PDF dossier (English + Hindi/Devanagari Unicode FIR/Police Station metadata via local Noto fonts) strictly partitioned into **two legally separated layers**: Layer 1 (Immutable Machine Findings) + Layer 2 (Examiner-in-the-Loop Statutory Review & Section 63 BSA Schedule Certificate) |
| **Branch 4** | `ps05/engines/models/examiner_workbench.py` | `ExaminerWorkbenchService` | Powers the `UFD/UFW` examiner review workflow via FastAPI (`ps05/api/dossiers.py`): state machine `AGGREGATED -> EXAMINER_REVIEWING -> PART_A_SIGNED -> PART_B_SIGNED -> DOSSIER_LOCKED`; non-destructive examiner bookmarking/override logged to Merkle custody ledger |

**Key handoffs:**
- **From Ranks 01–13:** each completed subsystem emits Pydantic findings keyed to the CEIPL trust surface (`input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id`). Rank 14 consumes them read-only; never mutates upstream outputs.
- **To Rank 15 (`docs/rank_15_airgap_signed_weight_registry/`):** `ReproducibilityManifest.model_weight_hashes` feeds the air-gapped signed model-weight registry that opens Wave 3.

### 1.3 Court Relevance

Under **Section 63 BSA 2023**, electronic records are admissible as documents when their authenticity is proved by verifiable structural facts — not by unchecked device metadata or black-box AI scores. Under **Section 65B IEA**, a certificate must state that the computer output was produced by a device in lawful control, that the storage medium's integrity is verifiable, and that the information was supplied in the ordinary course of activity.

Rank 14's dual-layer design ensures:
- **Layer 1 (Machine Findings)** is cryptographically immutable — every hash, Merkle root, and Ed25519 signature can be independently verified offline in `< 50 ms` by any party (judge, prosecutor, defense expert).
- **Layer 2 (Examiner Statutory Review)** is where the human examiner signs Part A (Custodian/IO acquisition declaration) and Part B (FSL Expert verification & opinion declaration). The examiner's signature is legally the admissible opinion; the machine findings are the supporting evidence they reviewed.
- **Non-destructive overrides** preserve the original machine verdict intact while appending the override to the Merkle ledger — so cross-examination can never claim the examiner "erased" an automated finding.

A machine verdict is never presented as confirmed. The final admissibility and weight rest exclusively with the human examiner and the Hon'ble Court, as required by the mandatory statutory non-adjudication banner embedded on every dossier.

---

## 2. 15-Dimension Competitor Gap Matrix

| # | Dimension | Amped FIVE Bookmarking/Report | Sensity AI Court Report | Resemble Intelligence | Magnet AXIOM Report | C-DAC DEMS | **Rank 14 UFREDF-Archify** |
|---|---|---|---|---|---|---|---|
| 1 | Native Section 63 BSA Part-A (Custodian) schedule | No | No | No | No | No | **Yes — `Section63BsaPartADeclaration`** |
| 2 | Native Section 63 BSA Part-B (Expert) schedule | No | No | No | No | No | **Yes — `Section63BsaPartBDeclaration`** |
| 3 | Section 65B IEA legacy-case compatibility appendix | No | No | No | Partial | No | **Yes — `Section65bIeaAppendix`** |
| 4 | RFC 8785 Canonical JSON (JCS) Archify IR | No | No | No | No | No | **Yes — `ArchifyIrCompiler`, `archify.config.json`-compliant** |
| 5 | Ed25519 dual-signature envelope (IO + Examiner + Lab node) | No | No | No | No | No | **Yes — `sign_canonical` + `verify_canonical`** |
| 6 | Merkle root + inclusion proofs over dossier artifacts | No | No | No | No | No | **Yes — `MerkleCustodyLedger` (RFC 6962)** |
| 7 | Non-destructive examiner override audit log | Partial (bookmarks only, mutable) | No | No | Partial (mutable annotations) | No | **Yes — override appended to Merkle ledger, Layer 1 never overwritten** |
| 8 | Model-weight SHA-256 reproducibility manifest | No | No | No | No | No | **Yes — `ReproducibilityManifest.model_weight_hashes`** |
| 9 | Offline English + Hindi/Devanagari PDF rendering | English only | English only | English only | English only | English only | **Yes — Noto fonts, UTF-8/Devanagari** |
| 10 | 13-subsystem multimodal synthesis (Ranks 01–13) | Single modality | Audio only | Audio only | Disk/mobile only | Ingestion only | **Yes — all 13 ranks aggregated** |
| 11 | Offline cryptographic verifier (`< 50 ms`) | No | No | No | No | No | **Yes — `OfflineDossierVerifier`** |
| 12 | Examiner RBAC state machine (IO vs FSL vs Lab Director) | No | No | No | No | Partial | **Yes — `ExaminerWorkbenchStateMachine`** |
| 13 | Post-lock zero mutability (DOSSIER_LOCKED) | No | No | No | No | No | **Yes — state machine enforcement** |
| 14 | Statutory non-adjudication banner on every page | No | No | No | No | No | **Yes — mandatory banner** |
| 15 | Zero placeholders / production-grade specification | N/A | N/A | N/A | N/A | N/A | **Yes — zero `TODO`/`TBD`/ellipsis stubs** |

---

## 3. Core System Components

### Branch 1 — `DossierEvidenceAggregator` (13-rank evidence collector + Reproducibility Manifest)

`ps05/engines/ufredf.py`, class `DossierEvidenceAggregator`:

- Consumes completed DAG artifacts from Ranks 01–13 through the shared `EvidenceStreamHandle` / CEIPL custody surface, keyed by `case_id` + `evidence_id`.
- Aggregates per-rank findings: CEIPL dual-hash custody, TransLineage-RE social-hop DAG, CDVF-HybridGNN subgraphs, AIF-IMLF localization masks, VISTA-CFITSA GOP/VPF/OSD ledger, AURAS 50 Hz ENF/RIR/ADDE, VISTA-AVSC lip-sync/rPPG, CMMS atom trees/DQT, ONTF PCAP/JA4/carved links, CSTV 17-source Allen paradox MUCs, VISTA-CVI gated tracks/ANPR, C2PA/PRNU provenance, UFDR/XRY/E01 hash-swap alerts, AIF-GEO solar/shadow/terrain proofs.
- Subsystems not run for a given modality are recorded with an explicit `NOT_APPLICABLE_FOR_MODALITY` badge — never silently omitted or fabricate.
- Locks a `ReproducibilityManifest` into every dossier: `ps05_version`, `python_version`, `engine_versions`, `model_weight_hashes` (SHA-256 digests of ONNX/PyTorch weights), `calibration_profile_hashes`, `rng_seed`, UTC execution timestamps.
- Output: `DossierAggregate` Pydantic model feeding Branch 2.

### Branch 2 — `ArchifyIrCompiler` (`archify.config.json`-compliant RFC 8785 canonical JSON IR + Ed25519 signer/verifier)

`ps05/engines/models/archify_ir_compiler.py`, class `ArchifyIrCompiler`:

- Compiles the `DossierAggregate` into an `ArchifyDossierIR` — a schema-validated JSON Intermediate Representation conforming strictly to `archify.config.json` (ir_version `1.2.0`, trust boundary `immutable_vault_isolation: true`, court admissibility `Section 65B IEA / Section 63 BSA 2023`).
- Serialized via **RFC 8785 Canonical JSON (JCS)** using `ps05.shared.integrity.canonical_json` — deterministic byte representation: identical inputs produce bit-identical `archify_ir_sha256`.
- Sealed with an Ed25519 digital signature (`ps05.shared.integrity.sign_canonical` / `verify_canonical`) and an RFC 6962 Merkle root (`MerkleCustodyLedger`) over all artifact hashes.
- Computes the composite dossier digest:
  $$H_{\text{dossier}} = \text{SHA256}( \text{JCS}(\text{Layer1}_{\text{IR}}) \Vert \text{JCS}(\text{Overrides}) \Vert \text{JCS}(\text{PartA}) \Vert \text{JCS}(\text{PartB}) \Vert \text{MerkleRoot}(\text{Artifacts}) )$$
- Output: `*.archify.json` + Ed25519 signature bundle + Merkle inclusion proofs.

### Branch 3 — `Section63BsaPdfCompiler` (dual-layer offline HTML→PDF statutory court dossier + QR digest + Part-A/Part-B schedule generator)

`ps05/engines/models/bsa63_pdf_renderer.py`, class `Section63BsaPdfCompiler`:

- Renders an offline, print-ready PDF dossier via WeasyPrint (with a pure-stdlib HTML fallback) from strictly auto-escaped HTML/CSS — no Jinja2 template injection from untrusted EXIF/caption strings.
- **Two legally separated layers:**
  - **Layer 1 (Immutable Machine Findings):** WORM hashes, multi-hop social-media lineage DAG, physical signal proofs (50 Hz ENF, GOP/VPF, PRNU PCE, PCAP JA4, Allen MUC, Solar Ephemeris), calibrated neural conformal intervals with OOD abstention badges, embedded high-resolution visual overlays — marked with the mandatory statutory non-adjudication banner (*"Automated Forensic Analysis — Final Admissibility & Weight Rest Exclusively With the Human Examiner & Hon'ble Court"*).
  - **Layer 2 (Examiner-in-the-Loop Statutory Review & Section 63 BSA Schedule Certificate):** Pre-populated **Part A** (Custodian / Investigating Officer Acquisition Declaration) and **Part B** (FSL Expert Examiner Verification & Opinion Declaration) fields, explicit Examiner Override & Bookmark Log, Ed25519 signature metadata, embedded QR verification payload, Section 65B(4) IEA legacy-case compatibility schedule.
- Embeds a QR verification payload containing `archify_ir_sha256` + Ed25519 signature reference for offline courtroom verification.

### Branch 4 — `ExaminerWorkbenchService` (FastAPI review/bookmark/override API + `DOSSIER_LOCKED` state machine)

`ps05/engines/models/examiner_workbench.py`, class `ExaminerWorkbenchService`:

- Powers the `UFD/UFW` examiner review workflow via FastAPI (`ps05/api/dossiers.py`).
- Enforces the strict statutory review state machine: `AGGREGATED -> EXAMINER_REVIEWING -> PART_A_SIGNED -> PART_B_SIGNED -> DOSSIER_LOCKED`.
- **RBAC separation of duties:**
  - `INVESTIGATING_OFFICER` — signs Part A only; may not sign Part B.
  - `FSL_EXAMINER` — reviews, bookmarks, overrides, signs Part B; may not sign Part A.
  - `LAB_DIRECTOR` — countersigns and locks `DOSSIER_LOCKED`; zero post-lock mutability.
- **Non-Destructive Override Law:** an examiner may bookmark frames, attach technical commentary, or formally override/qualify an automated engine verdict, but every override is **appended to the Merkle Custody Ledger** with `examiner_id`, `reason_code`, `justification_text`, and `utc_ns` — the original immutable Layer 1 machine output is NEVER overwritten or erased.
- Post-lock: any mutation attempt raises `IntegrityFailure` (permanent).

---

## 4. End-to-End Case-to-Courtroom Workflow

```mermaid
flowchart TD
    classDef layer1 fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef layer2 fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef lock fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef halt fill:#ffebee,stroke:#c62828,stroke-width:2px

    R01[["Rank 01 CEIPL<br/>WORM dual-hash<br/>SHA-256 + SHA3-512"]]:::layer1
    R02[["Rank 02 CDVF<br/>HybridGNN subgraphs"]]:::layer1
    R03[["Rank 03 AIF-IMLF<br/>localization masks"]]:::layer1
    R04[["Rank 04 VISTA-CFITSA<br/>GOP/VPF/OSD ledger"]]:::layer1
    R05[["Rank 05 AURAS<br/>ENF/RIR/ADDE"]]:::layer1
    R06[["Rank 06 VISTA-AVSC<br/>lip-sync/rPPG"]]:::layer1
    R07[["Rank 07 CMMS<br/>atom trees/DQT"]]:::layer1
    R08[["Rank 08 ONTF<br/>PCAP/JA4/carved links"]]:::layer1
    R09[["Rank 09 CSTV<br/>Allen paradox MUCs"]]:::layer1
    R10[["Rank 10 VISTA-CVI<br/>gated tracks/ANPR"]]:::layer1
    R11[["Rank 11 C2PA<br/>blind provenance"]]:::layer1
    R12[["Rank 12 UFDR/XRY/E01<br/>hash-swap alerts"]]:::layer1
    R13[["Rank 13 AIF-GEO<br/>solar/shadow/terrain"]]:::layer1

    R01 --> A[["DossierEvidenceAggregator<br/>collects Ranks 01–13<br/>+ Reproducibility Manifest"]]
    R02 --> A
    R03 --> A
    R04 --> A
    R05 --> A
    R06 --> A
    R07 --> A
    R08 --> A
    R09 --> A
    R10 --> A
    R11 --> A
    R12 --> A
    R13 --> A

    A --> B[["ArchifyIrCompiler<br/>RFC 8785 canonical JSON IR<br/>Ed25519 signature + Merkle root"]]:::layer1
    B --> C[["ExaminerWorkbenchService<br/>AGGREGATED state<br/>RBAC state machine"]]

    C --> D[["IO signs Part A<br/>INVESTIGATING_OFFICER<br/>PART_A_SIGNED"]]:::layer2
    D --> E[["FSL Examiner reviews<br/>bookmarks + overrides<br/>signs Part B<br/>PART_B_SIGNED"]]:::layer2
    E --> F[["Lab Director countersigns<br/>DOSSIER_LOCKED<br/>zero post-lock mutability"]]:::lock

    F --> G[["Section63BsaPdfCompiler<br/>dual-layer PDF<br/>Layer 1: machine findings<br/>Layer 2: Part A + Part B<br/>QR + statutory banner"]]:::layer2
    F --> H[["*.archify.json<br/>Ed25519 bundle +<br/>Merkle inclusion proofs"]]:::layer1
    G --> I[["OfflineDossierVerifier<br/>< 50 ms verification<br/>tamper field identification"]]
    H --> I

    linkStyle default stroke-width:2px,fill:none,stroke:#999
```

Step-by-step:

1. **DAG completion.** Ranks 01–13 each complete their analysis for a case/exhibit and emit Pydantic findings keyed to the CEIPL trust surface (`input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id`).
2. **Aggregation.** `DossierEvidenceAggregator` collects all rank outputs, records optional subsystems as `NOT_APPLICABLE_FOR_MODALITY`, and locks the `ReproducibilityManifest`.
3. **Archify IR compilation.** `ArchifyIrCompiler` serializes the aggregate to RFC 8785 canonical JSON, computes `H_dossier`, applies Ed25519 signatures, and builds the Merkle root over artifact hashes.
4. **Examiner review.** `ExaminerWorkbenchService` advances `AGGREGATED -> EXAMINER_REVIEWING`. The FSL examiner bookmarks frames, attaches commentary, and/or records non-destructive overrides (each Merkle-chained, Layer 1 intact).
5. **Part A signing.** The Investigating Officer signs Part A (Custodian acquisition declaration) → `PART_A_SIGNED`. IO may not sign Part B.
6. **Part B signing.** The FSL examiner signs Part B (Expert verification & opinion declaration) → `PART_B_SIGNED`. Examiner may not sign Part A.
7. **Lock.** The Lab Director countersigns → `DOSSIER_LOCKED`. Zero post-lock mutability.
8. **Export.** `Section63BsaPdfCompiler` renders the dual-layer PDF (Layer 1 machine findings + Layer 2 statutory schedules + QR + non-adjudication banner); `*.archify.json` + Ed25519 bundle + Merkle proofs are exported.
9. **Courtroom verification.** Any party runs `ps05 verify-dossier <file>` — offline, `< 50 ms` — re-hashing the IR, verifying artifact hashes, and validating Part A / Part B / node Ed25519 signatures. Any 1-character tamper is detected and the tampered field identified.

---

## 5. CLI & FastAPI Usage Examples

### Compile a dossier (CLI)

```bash
# Aggregate Ranks 01–13 findings + compile Archify IR + sign
ps05 compile-dossier \
  --case-id CASE-2024-001 \
  --evidence-id EV-2024-001 \
  --input-artifact-hash a1b2c3d4... \
  --analysis-run-id run-2024-04-15-001 \
  --output dist/reports/case-001.archify.json

# Verify offline (judge / prosecutor / defense)
ps05 verify-dossier dist/reports/case-001.archify.json
# -> ir_hash_valid: true
#    artifact_hashes_valid: true
#    part_a_sig_valid: true
#    part_b_sig_valid: true
#    node_sig_valid: true
#    tampered_fields: []
```

### FastAPI examiner endpoints (`ps05/api/dossiers.py`)

```http
POST /dossiers/{dossier_id}/review/start
Authorization: Bearer <fsl_examiner_token>
# -> AGGREGATED -> EXAMINER_REVIEWING

POST /dossiers/{dossier_id}/overrides
Content-Type: application/json
{
  "examiner_id": "FSL-EXAM-007",
  "target_subsystem": "AIF-IMLF",
  "original_machine_verdict": "SYNTHETIC_LIKELY_0.94",
  "examiner_qualified_verdict": "INCONCLUSIVE_OOD",
  "reason_code": "OOD_DISTANCE_EXCEEDS_THRESHOLD",
  "justification": "Sample outside training distribution; Mahalanobis distance 12.4 > 9.0 threshold.",
  "utc_ns": "2024-04-15T09:00:00.000000000Z"
}
# -> override appended to Merkle ledger; Layer 1 machine verdict intact

POST /dossiers/{dossier_id}/sign/part-a
Authorization: Bearer <io_token>
{
  "officer_id": "IO-2024-042",
  "acquisition_method": "write-blocker imaging",
  "utc_ns": "2024-04-15T09:00:00.000000000Z"
}
# -> PART_A_SIGNED

POST /dossiers/{dossier_id}/sign/part-b
Authorization: Bearer <fsl_examiner_token>
{
  "examiner_id": "FSL-EXAM-007",
  "opinion": "Consistent with claimed capture instant under Section 63 BSA Schedule Part-B.",
  "utc_ns": "2024-04-15T09:30:00.000000000Z"
}
# -> PART_B_SIGNED

POST /dossiers/{dossier_id}/lock
Authorization: Bearer <lab_director_token>
# -> DOSSIER_LOCKED; zero post-lock mutability

GET /dossiers/{dossier_id}/pdf
# -> dual-layer PDF (Layer 1 machine findings + Layer 2 Part A + Part B + QR)

GET /dossiers/{dossier_id}/archify
# -> *.archify.json + Ed25519 bundle + Merkle proofs
```

### Offline verification output

```json
{
  "dossier_id": "dossier-2024-001",
  "archify_ir_sha256": "e3b0c442...",
  "ir_hash_valid": true,
  "artifact_hashes_valid": true,
  "part_a_sig_valid": true,
  "part_b_sig_valid": true,
  "node_sig_valid": true,
  "tampered_fields": [],
  "verification_ms": 23,
  "state": "DOSSIER_LOCKED"
}
```

*End of readme.md. All thresholds, tolerances, formulas, schemas, and handoff contracts above are normative and implemented in trd.md and implementation.md with zero placeholders.*
