# Rank 16 — DocForensics-India: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** DocForensics-India — Wave 3 document forensics  
**Rank:** 16 | **Status:** Complete specification — zero placeholders  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA), 1872  
**Air-gap:** 100% offline — zero outbound network calls, zero socket calls to external hosts, no remote model fetch  

---

## 1. Formal Technical Requirements & Invariants (REQ-R16-001 .. REQ-R16-030)

| ID | Requirement | Invariant / Threshold |
|---|---|---|
| REQ-R16-001 | Original exhibit immutability: sealed exhibit bytes are read-only; never transcoded or overwritten | Pre-decode CEIPL dual-hash computed before any decode; any write attempt -> `ExhibitImmutabilityViolation` |
| REQ-R16-002 | Pre-decode CEIPL dual-hash gate: SHA-256 + SHA3-512 over exhibit bytes | Mismatch vs. recorded baseline -> `IntegrityFailure`, permanent halt, never retried silently |
| REQ-R16-003 | Bounded stream parser: 1 MiB max buffer; no full-file memory-map | `read_chunk` digest-verified; RAM <= 512 MB on multi-hundred-MB exhibits |
| REQ-R16-004 | PDF exploit rejection: `/JS`, `/Launch`, `/RichMedia`, `/OpenAction`, embedded-file relationships | Hard reject before parse; `PdfExploitRejected` is permanent; pipeline halts |
| REQ-R16-005 | Circular `/Prev` XRef-loop rejection | `MaxRevisionDepth` bound (default 64); exceeded -> `MaxRevisionDepthExceeded` |
| REQ-R16-006 | Shadow-Attack invariant: for each incremental revision `i`, `/ByteRange [start,length]` must exactly delimit the signed digest region | Mismatch between declared byte-range span and incremental-save span -> `ByteRangeMismatch` (CONFIRMED_FORGERY signal) |
| REQ-R16-007 | PDF `%%EOF` revision chain walked backward via `/Prev`; each revision emits `PdfRevisionSummary` | One summary per revision: index, `/Prev`, `/ByteRange`, `/Length`, object count, XRef-stream presence, exploit flags |
| REQ-R16-008 | Font-subset anomaly: embedded font subset must cover every glyph in the rendered text layer | Missing glyph -> `FontSubsetAnomaly` (cut-and-paste splice indicator) |
| REQ-R16-009 | Baseline splice detection: per-line baseline offset `z_i = (offset_i - median) / (1.4826 * MAD)` | `|z_i| > z_max` (default 3.5) -> `BaselineSplice` candidate |
| REQ-R16-010 | Stroke-width inconsistency: inconsistent stroke width within a single glyph run | Detected -> `StrokeWidthInconsistency` (stamped/overlaid text indicator) |
| REQ-R16-011 | Halftone analysis: radial 2D-FFT peak ratio `P_peak / P_median(r_annulus)` | Ratio > `T_peak` (default 8.0) -> `HalftoneAnomaly` (inconsistent print-scan generation) |
| REQ-R16-012 | Copy-Detection Pattern (CDP): Shannon entropy per local block | Low/high-entropy anomaly -> `CdpEntropyAnomaly` |
| REQ-R16-013 | Stamp-clone / copy-move localization: block-matching on CDP/residual map | Clone blocks + bounding boxes emitted; cross-checked vs Branch 2 splice candidates |
| REQ-R16-014 | Aadhaar validation: Verhoeff D5 dihedral checksum over 12-digit number | Invalid check digit -> `AadhaarChecksumInvalid`; fully offline, no UIDAI call |
| REQ-R16-015 | PAN validation: `^[A-Z]{5}[0-9]{4}[A-Z]{1}$` structural regex (+ checksum where applicable) | Invalid -> `PanStructureInvalid`; fully offline, no NSDL call |
| REQ-R16-016 | MLC report field consistency: doctor registration no., date, patient name, medicine list present & consistent | Missing/inconsistent -> `MlcFieldInconsistency`; no medical diagnosis ever made |
| REQ-R16-017 | Court-order validation: header/footer seal blocks present & matched | Missing/mismatched -> `CourtOrderSealAnomaly` |
| REQ-R16-018 | Unicode homoglyph defense: NFKC normalization + homoglyph map (Latin/Greek/Cyrillic/Devanagari lookalikes) | Homoglyph run detected -> `HomoglyphAnomaly` |
| REQ-R16-019 | Five-state document verdict enum: `CLEAN`, `SUSPECT`, `CONFIRMED_FORGERY`, `INCONCLUSIVE`, `QUARANTINE` | Machine verdicts never conflated with examiner opinion; verdict computed per aggregation rules |
| REQ-R16-020 | `REQUIRES_HUMAN_REVIEW` orthogonal flag | Set when verdict in {SUSPECT, CONFIRMED_FORGERY, QUARANTINE}; routed to Rank 14 UFREDF examiner workbench |
| REQ-R16-021 | Confirmation threshold: `CONFIRMED_FORGERY` requires >=2 independent branches above `T_confirm` (default 0.75) | Below threshold -> `SUSPECT` or `INCONCLUSIVE` |
| REQ-R16-022 | CEIPL trust surface on every finding: `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` | Absent lineage -> `INCONCLUSIVE` |
| REQ-R16-023 | Air-gap enforcement: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` | Set before any model-library import; socket guard allows localhost/allowlist only |
| REQ-R16-024 | Read-only model loading via Rank 15 `SignedModelWeightRegistry`: `.onnx` / `.safetensors` / `.json_pack` only | `.pt`/`.pth`/`.pkl`/`.joblib` -> `UnsafeModelFormatError`; Rank 16 writes nothing to `/models` |
| REQ-R16-025 | Zip-slip / path-traversal rejection on embedded attachments | `..` or escape -> `PathTraversalError` |
| REQ-R16-026 | Deterministic math: fixed seeds across `random`/`numpy`; deterministic FFT; pinned thread counts | Re-run reproduces identical verdicts |
| REQ-R16-027 | Deterministic re-run parity: `<= 1e-5` max abs diff on identical hardware | Same exhibit, re-run at any time |
| REQ-R16-028 | Section 63 BSA / 65B IEA provenance per finding | Every finding cites exact page/region evidence and CEIPL hash lineage |
| REQ-R16-029 | CLI + FastAPI entry points: `ps05 doc-forensics analyze`, `ps05 doc-forensics batch`, `ps05 airgap selftest --scope doc_forensics` | All offline, exit codes 0/1/2 |
| REQ-R16-030 | Audit logging: every analysis run and every egress violation written to SQL tables | `doc_forensics_analysis_runs`, `doc_forensics_egress_audit_logs` |

---

## 2. Cryptographic & Forensic Formulations

### 2.1 CEIPL pre-decode dual-hash gate

For exhibit bytes `E`, read in 1 MiB bounded chunks:

```
H_sha256 = SHA256(E)
H_sha3_512 = SHA3-512(E)
input_artifact_hash = { "sha256": H_sha256, "sha3_512": H_sha3_512 }
```

Any mismatch vs. the WORM-recorded baseline raises `IntegrityFailure` and halts all downstream forensic processing (REQ-R16-002).

### 2.2 Shadow-Attack `/ByteRange` invariant

For each incremental PDF revision `i` with trailer fields `/ByteRange = [s_i, l_i]`, `/Length = L_i`, and the signed digest region `D_i`:

```
ByteRange_valid(i)  <=>  [s_i, s_i + l_i) == span(D_i)
```

A violation — where the declared byte-range does not exactly bound the signed digest region, or where an incremental save appends objects outside the authenticated range — raises `ByteRangeMismatch`, a `CONFIRMED_FORGERY` signal (REQ-R16-006).

The revision walk is bounded:

```
depth_i <= MaxRevisionDepth  (default 64)
```

Exceeded depth or a circular `/Prev` chain raises `MaxRevisionDepthExceeded` (REQ-R16-005).

### 2.3 Baseline splice: MAD z-score

For per-line baseline offsets `o_1 ... o_n`:

```
med = median(o)
MAD = median(|o_i - med|)
z_i = (o_i - med) / (1.4826 * MAD)
```

A line with `|z_i| > z_max` (default 3.5) is a `BaselineSplice` candidate (REQ-R16-009). The constant `1.4826` makes MAD a consistent estimator of standard deviation under normality.

### 2.4 Halftone peak ratio (radial 2D-FFT)

For page raster `I`, compute the 2D FFT, then radial average `P(r)` over annuli. Let `r*` be the radius of the dominant halftone screen peak:

```
P_peak = P(r*)
P_median = median{ P(r) : r in [r* - delta, r* + delta]^c }
PeakRatio = P_peak / P_median
```

`PeakRatio > T_peak` (default 8.0) raises `HalftoneAnomaly`, indicating an inconsistent print-scan generation history (REQ-R16-011).

### 2.5 Copy-Detection Pattern Shannon entropy

For each local CDP block `b`:

```
H(b) = - sum_c p_c(b) * log2 p_c(b)
```

Blocks with entropy below `H_min` or above `H_max` raise `CdpEntropyAnomaly` (REQ-R16-012).

### 2.6 Verhoeff D5 dihedral checksum (Aadhaar, 12-digit)

The Verhoeff algorithm uses the dihedral group `D5`. Let `d` be the multiplication table, `p` the permutation table, `inv` the inverse table. For digits `a_1 ... a_n` processed right-to-left with check digit `c`:

```
c = inv[ p^0( a_n ) ∘ p^1( a_{n-1} ) ∘ ... ∘ p^{n-1}( a_1 ) ]
```

where `∘` is the D5 group operation and `p^k` is the k-fold permutation. The 12-digit Aadhaar number is valid iff the computed check digit equals the trailing digit (REQ-R16-014). Fully offline — no UIDAI network call.

### 2.7 PAN structural validation

```
PAN_regex = ^[A-Z]{5}[0-9]{4}[A-Z]{1}$
```

A PAN matches the structure and (where a checksum is defined) the checksum; otherwise `PanStructureInvalid` (REQ-R16-015). Fully offline — no NSDL network call.

### 2.8 Deterministic re-run parity

```
max_abs_diff( verdict_run_1, verdict_run_2 ) <= 1e-5
```

on identical hardware, same exhibit, fixed seeds across `random`/`numpy`, deterministic FFT, pinned thread counts (REQ-R16-026, REQ-R16-027).

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models inherit `pydantic.BaseModel` with `ConfigDict(frozen=True, str_strip_whitespace=True)`.

### 3.1 `PdfRevisionSummary` (one per PDF incremental revision)

```python
class PdfRevisionSummary(BaseModel):
    model_config = ConfigDict(frozen=True)
    revision_index: int                                  # ge 0
    prev_offset: int                                     # ge 0, /Prev trailer offset
    byte_range_start: int                                # ge 0, /ByteRange[0]
    byte_range_length: int                               # ge 0, /ByteRange[1]
    object_count: int                                    # ge 0
    xref_stream_present: bool
    length: int                                          # /Length
    byte_range_valid: bool                               # Shadow-Attack invariant
    exploit_flags: list[str]                             # e.g. ["JAVASCRIPT", "LAUNCH"]
    max_revision_depth_exceeded: bool
```

### 3.2 `FontSubsetAnomaly`

```python
class FontSubsetAnomaly(BaseModel):
    model_config = ConfigDict(frozen=True)
    page_number: int                                     # ge 1
    font_name: str
    missing_glyphs: list[str]                            # glyphs in text layer not in subset
    bbox: list[float]                                    # [x0, y0, x1, y1]
    confidence: float                                    # ge 0, le 1
```

### 3.3 `BaselineAndStrokeSplice`

```python
class BaselineAndStrokeSplice(BaseModel):
    model_config = ConfigDict(frozen=True)
    page_number: int                                     # ge 1
    line_index: int                                      # ge 0
    baseline_z_score: float                              # |z| per REQ-R16-009
    stroke_width_inconsistent: bool
    bbox: list[float]
    confidence: float                                    # ge 0, le 1
```

### 3.4 `CdpHalftoneAssessment`

```python
class CdpHalftoneAssessment(BaseModel):
    model_config = ConfigDict(frozen=True)
    page_number: int                                     # ge 1
    halftone_peak_ratio: float                           # P_peak / P_median
    cdp_entropy_min: float
    cdp_entropy_max: float
    clone_block_count: int                               # ge 0
    clone_blocks: list[list[float]]                      # bounding boxes [x0,y0,x1,y1]
    halftone_anomaly: bool
    cdp_entropy_anomaly: bool
    stamp_clone_detected: bool
```

### 3.5 `DocForensicsResult` (top-level frozen result)

```python
from typing import Literal

DocVerdict = Literal["CLEAN", "SUSPECT", "CONFIRMED_FORGERY", "INCONCLUSIVE", "QUARANTINE"]


class DocForensicsResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    result_id: str                                       # UUID4
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: dict[str, str]                  # {sha256, sha3_512}
    model_version: str
    config_version: str
    engine_id: str                                       # "doc_forensics"
    stage_id: str                                        # "doc_forensics_analysis"
    verdict: DocVerdict
    confidence: float                                    # ge 0, le 1
    requires_human_review: bool
    pdf_revisions: list[PdfRevisionSummary]
    font_subset_anomalies: list[FontSubsetAnomaly]
    baseline_stroke_splices: list[BaselineAndStrokeSplice]
    cdp_halftone_assessments: list[CdpHalftoneAssessment]
    aadhaar_valid: bool | None
    pan_valid: bool | None
    mlc_fields_consistent: bool | None
    court_order_seal_valid: bool | None
    homoglyph_anomalies: list[dict]                      # page + text snippet
    pdq_hash: str | None                                 # perceptual hash for Rank 17 dedup
    blake3_digest: str                                   # content digest
    created_utc: str                                     # ISO 8601 UTC
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Appended to `ps05/db/models.py` (no existing columns modified). Migration: `alembic revision --autogenerate -m "rank_16_doc_forensics"` then `alembic upgrade head`.

```python
from sqlalchemy.dialects import postgresql
from sqlalchemy import (
    BigInteger, Column, ForeignKey, String, Text, Boolean,
    Enum, JSON, DateTime, Float, Integer,
)
import uuid
from ps05.db.models import Base, _TimestampsMixin, JSONB, UUID


class DocForensicsAnalysisRun(Base, _TimestampsMixin):
    __tablename__ = "doc_forensics_analysis_runs"
    run_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(String, nullable=False, index=True)
    evidence_id = Column(String, nullable=False, index=True)
    analysis_run_id = Column(String, nullable=False, index=True)
    input_artifact_hash = Column(JSONB, nullable=False)   # {sha256, sha3_512}
    model_version = Column(String, nullable=False)
    config_version = Column(String, nullable=False)
    verdict = Column(String(32), nullable=False)          # CLEAN | SUSPECT | CONFIRMED_FORGERY | INCONCLUSIVE | QUARANTINE
    confidence = Column(Float, nullable=False)
    requires_human_review = Column(Boolean, nullable=False, default=False)
    pdq_hash = Column(String, nullable=True)
    blake3_digest = Column(String(64), nullable=False)
    created_utc = Column(String, nullable=False)


class DocForensicsFinding(Base, _TimestampsMixin):
    __tablename__ = "doc_forensics_findings"
    finding_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("doc_forensics_analysis_runs.run_id"), nullable=False, index=True)
    branch = Column(String(32), nullable=False)           # xref | baseline_stroke | cdp_halftone | indian_id
    category = Column(String(64), nullable=False)         # e.g. ByteRangeMismatch, BaselineSplice, AadhaarChecksumInvalid
    confidence = Column(Float, nullable=False)
    payload = Column(JSONB, nullable=False)               # branch-specific finding payload
    page_number = Column(Integer, nullable=True)
    bbox = Column(JSONB, nullable=True)                   # [x0, y0, x1, y1]
    created_utc = Column(String, nullable=False)


class DocForensicsEgressAuditLog(Base, _TimestampsMixin):
    __tablename__ = "doc_forensics_egress_audit_logs"
    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp_utc_ns = Column(BigInteger, nullable=False)
    blocked_host = Column(String, nullable=False)
    blocked_port = Column(BigInteger, nullable=False)
    caller_module = Column(String, nullable=False)
    action_taken = Column(String, nullable=False)         # "BLOCKED" | "LOGGED"
```

All new tables carry `uuid` primary keys and `created_at`/`updated_at` per the platform convention in `ps05/db/models.py`.

### Alembic migration (`alembic/versions/0016_rank16_doc_forensics.py`)

```python
"""rank_16_doc_forensics

Revision ID: 0016_rank16_doc_forensics
Revises: 0002_rank07_cmms_provenance_graph
Create Date: 2026-12-08
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

import uuid

# revision identifiers, used by Alembic.
revision: str = "0016_rank16_doc_forensics"
down_revision: Union[str, None] = "0002_rank07_cmms_provenance_graph"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "doc_forensics_analysis_runs",
        sa.Column("run_id", postgresql.UUID(as_uuid=True), nullable=False, default=uuid.uuid4),
        sa.Column("case_id", sa.String(), nullable=False),
        sa.Column("evidence_id", sa.String(), nullable=False),
        sa.Column("analysis_run_id", sa.String(), nullable=False),
        sa.Column("input_artifact_hash", postgresql.JSONB(as_text_type=sa.Text()), nullable=False),
        sa.Column("model_version", sa.String(), nullable=False),
        sa.Column("config_version", sa.String(), nullable=False),
        sa.Column("verdict", sa.String(length=32), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("requires_human_review", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("pdq_hash", sa.String(), nullable=True),
        sa.Column("blake3_digest", sa.String(length=64), nullable=False),
        sa.Column("created_utc", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("run_id"),
    )
    op.create_index("ix_doc_forensics_analysis_runs_case_id", "doc_forensics_analysis_runs", ["case_id"])
    op.create_index("ix_doc_forensics_analysis_runs_evidence_id", "doc_forensics_analysis_runs", ["evidence_id"])
    op.create_index("ix_doc_forensics_analysis_runs_analysis_run_id", "doc_forensics_analysis_runs", ["analysis_run_id"])

    op.create_table(
        "doc_forensics_findings",
        sa.Column("finding_id", postgresql.UUID(as_uuid=True), nullable=False, default=uuid.uuid4),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("branch", sa.String(length=32), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("payload", postgresql.JSONB(as_text_type=sa.Text()), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("bbox", postgresql.JSONB(as_text_type=sa.Text()), nullable=True),
        sa.Column("created_utc", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["run_id"], ["doc_forensics_analysis_runs.run_id"]),
        sa.PrimaryKeyConstraint("finding_id"),
    )
    op.create_index("ix_doc_forensics_findings_run_id", "doc_forensics_findings", ["run_id"])

    op.create_table(
        "doc_forensics_egress_audit_logs",
        sa.Column("log_id", postgresql.UUID(as_uuid=True), nullable=False, default=uuid.uuid4),
        sa.Column("timestamp_utc_ns", sa.BigInteger(), nullable=False),
        sa.Column("blocked_host", sa.String(), nullable=False),
        sa.Column("blocked_port", sa.BigInteger(), nullable=False),
        sa.Column("caller_module", sa.String(), nullable=False),
        sa.Column("action_taken", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
        sa.PrimaryKeyConstraint("log_id"),
    )


def downgrade() -> None:
    op.drop_table("doc_forensics_egress_audit_logs")
    op.drop_table("doc_forensics_findings")
    op.drop_table("doc_forensics_analysis_runs")
```

---

## 5. Supply-Chain & Threat Model Defenses

| Threat | Defense | Requirement |
|---|---|---|
| Original exhibit mutation / transcode | Read-only stream; CEIPL pre-decode dual-hash gate; `ExhibitImmutabilityViolation` | REQ-R16-001, REQ-R16-002 |
| Hash mismatch silently ignored | `IntegrityFailure` permanent halt; never retried | REQ-R16-002 |
| PDF `/FlateDecode` bomb | 1 MiB bounded buffer; cumulative decompressed-byte ceiling; `R_max` ratio | REQ-R16-003, REQ-R16-021 |
| Circular `/Prev` XRef loop | `MaxRevisionDepth` bound (64); `MaxRevisionDepthExceeded` | REQ-R16-005 |
| Shadow-Attack `/ByteRange` tampering | ByteRange == signed digest span invariant per revision | REQ-R16-006 |
| `/JS`, `/Launch`, `/RichMedia`, `/OpenAction` RCE | Hard reject pre-parse; `PdfExploitRejected` permanent | REQ-R16-004 |
| Embedded file attachment | Reject `/EmbeddedFiles` / `/AF`; zip-slip guard | REQ-R16-004, REQ-R16-025 |
| Unicode homoglyph spoofing | NFKC + homoglyph map (Latin/Greek/Cyrillic/Devanagari) | REQ-R16-018 |
| Covert DNS-tunneling exfiltration | Socket guard blocks external DNS; no external host reachable | REQ-R16-023 |
| Accidental model auto-download / telemetry | `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` | REQ-R16-023 |
| Pickle RCE trojan (`.pt`/`.pth`/`.pkl`) | Rank 15 read-only whitelist: `.onnx`/`.safetensors`/`.json_pack` only | REQ-R16-024 |
| Deterministic drift between courtroom runs | Fixed seeds + deterministic FFT + pinned threads | REQ-R16-026, REQ-R16-027 |

---

## 6. Traceability Matrix

| REQ-R16 | Implemented in | Verified by |
|---|---|---|
| 001–003 | `DocForensicsIndia` orchestrator + `ps05/shared/integrity.py` dual-hash gate | immutability + dual-hash + bounded-stream tests |
| 004–007 | `PdfXrefRevisionAnalyzer` (`ps05/engines/models/pdf_xref_analyzer.py`) | exploit-reject + circular-Prev + ByteRange invariant tests |
| 008–010 | `BaselineAndStrokeSplicer` (`ps05/engines/models/baseline_stroke_splicer.py`) | font-subset + MAD z-score + stroke-width tests |
| 011–013 | `CdpHalftoneValidator` (`ps05/engines/models/cdp_halftone_validator.py`) | halftone peak-ratio + CDP entropy + clone-block tests |
| 014–017 | `IndianDocumentValidator` (`ps05/engines/models/indian_doc_validators.py`) | Verhoeff D5 + PAN regex + MLC + court-order tests |
| 018 | Homoglyph defense in text layer | homoglyph detection tests |
| 019–022 | Verdict aggregator + CEIPL trust surface | 5-state enum + human-review routing tests |
| 023–025 | Air-gap enforcer + Rank 15 read-only registry + zip-slip guard | egress block + unsafe-format + path-traversal tests |
| 026–027 | Deterministic runtime guard | re-run parity <= 1e-5 tests |
| 028 | CEIPL lineage fields on all schemas | Section 63 BSA / 65B IEA provenance tests |
| 029 | `ps05/cli/main.py` + `ps05/api/doc_forensics.py` | CLI exit-code + FastAPI endpoint tests |
| 030 | SQL tables + audit logging | DB insert + egress-log tests |

*End of trd.md.*
