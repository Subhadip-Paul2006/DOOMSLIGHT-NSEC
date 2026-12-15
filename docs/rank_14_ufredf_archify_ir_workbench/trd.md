# Rank 14 — UFREDF-Archify Workbench: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** UFREDF — Unified Forensic Reporting & Evidence Dossier Framework
**Rank:** 14 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib + `cryptography` + `pydantic` + `rfc8785` only
**Dependencies:** `cryptography>=42.0`, `pydantic>=2.7`, `rfc8785>=1.0`, `SQLAlchemy>=2.0`, `alembic>=1.13`, `FastAPI>=0.104`, `WeasyPrint` (PDF render, offline)

---

## REQ-R14 — Requirements

### R1 — Aggregation (DossierEvidenceAggregator)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-001 | `DossierEvidenceAggregator.collect(findings_map)` accepts `Dict[str, PydanticFindingBase]` keyed by subsystem rank id (e.g. `"rank_01_ceipl"`). | Unit test: 13 keys accepted; missing key raises `KeyError`. |
| REQ-R14-002 | Every collected finding carries CEIPL dual-hash lineage: `sha256` + `sha3_512` of its canonical JSON. | Test recomputes `hashlib.sha256(jcs_bytes).hexdigest() == finding.sha256`. |
| REQ-R14-003 | Subsystems not run for the modality are recorded as `NOT_APPLICABLE_FOR_MODALITY` badge entries — never silently dropped, never fabricated. | Test: feed 7 of 13 ranks → 6 badge entries with `badge == "NOT_APPLICABLE_FOR_MODALITY"`. |
| REQ-R14-004 | `ReproducibilityManifest` captures `ps05_version`, `python_version`, `engine_versions: Dict[str, str]`, `model_weight_hashes: Dict[str, str]` (SHA-256 hex per weight file), `calibration_profile_hashes: Dict[str, str]`, `rng_seed: int | None`, `generated_at_utc_ns`. | Test: manifest round-trips through Pydantic; all fields present and typed. |
| REQ-R14-005 | Aggregator output: `DossierAggregate` with `evidence_id`, `case_id`, `findings`, `badges`, `manifest`, `collected_at_utc_ns`. | Test: all fields present; `badges` count == unrun subsystems count. |

### R2 — Archify JSON IR (ArchifyIrCompiler)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-006 | `ArchifyIrCompiler.compile(aggregate)` produces `ArchifyDossierIR` conforming to `archify.config.json`: `ir_version == "1.2.0"`, `engine == "offline-static"`, `trust_boundary.immutable_vault_isolation == True`. | Test: compile fixture; assert top-level fields equal the contract. |
| REQ-R14-007 | IR nodes map 1:1 to Rank 01–13 findings per architecture §2.1 (exhibit, container_link, social_hop, gnn_subgraph, localization_mask, tampering_tube, enf_rip, pcap_flow, allen_paradox, solar_proof). | Test: 13 node types present for 13 ranks; badge entries produce node type `evidence.not_applicable`. |
| REQ-R14-008 | IR edges per architecture §2.2 (custody_links, social_relates_to, gnn_contains, mask_localizes, tube_spans, enf_corroborates, pcap_carves, allen_constrains, solar_gates). | Test: edge list contains one edge per finding→exhibit relation; edge type set matches contract. |
| REQ-R14-009 | IR panels per architecture §2.3 (custody, signals, vision, overrides, statutory). | Test: panel ids present; each panel non-empty after compile. |
| REQ-R14-010 | Serialization via RFC 8785 Canonical JSON (JCS): `canonical_json(ir_dict)` is bit-identical regardless of key order or whitespace. | Test: `canonical_json(a) == canonical_json(b)` for dicts differing only in key order; `len(set(canonical_json(x) for x in variants)) == 1`. |
| REQ-R14-011 | `ArchifyDossierIR.archify_ir_sha256 = sha256(canonical_json_bytes)` computed before signing. | Test: recompute from serialized bytes; matches stored digest. |

### R3 — Cryptographic sealing (Ed25519 + Merkle)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-012 | Ed25519 key pair generated per dossier (or per signing session) via `cryptography.hazmat.primitives.asymmetric.ed25519.Ed25519PrivateKey.generate()`. | Test: generated key signs and verifies; public key serializes to 32 bytes raw. |
| REQ-R14-013 | Domain separation: message = `b"PS05-JCS-v1\x00" + canonical_json_bytes`. Sign that exact byte string. | Test: signature verifies only with same domain prefix; tampered prefix fails. |
| REQ-R14-014 | Three signatures per dossier: Part A (IO), Part B (Examiner), root node. Each stored as base64 in `statutory_signoffs` / IR `signatures[]`. | Test: three distinct signatures; each verifies against its signer's public key. |
| REQ-R14-015 | `MerkleCustodyLedger` implements RFC 6962 binary Merkle tree over dossier leaves (exhibit digests, override entries, signoff hashes). | Test: `root_hash` deterministic; `inclusion_proof(leaf_index)` verifies against root. |
| REQ-R14-016 | Composite digest `H_dossier = sha256(JCS(Layer1) || JCS(Overrides) || JCS(PartA) || JCS(PartB) || MerkleRoot)`. | Test: recompute `H_dossier` from components; matches IR field. Any component change → different `H_dossier`. |
| REQ-R14-017 | Every leaf hash = `sha256(canonical_json(leaf_payload))`. | Test: leaf recomputation matches stored leaf hash. |
| REQ-R14-018 | Proof size O(log N): `len(inclusion_proof(i)) == ceil(log2(leaf_count))` (balanced tree padding with empty hash). | Test: 1000 leaves → proof length <= 11 (2^10=1024). |

### R4 — PDF rendering (Section63BsaPdfCompiler)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-019 | Single PDF with two visually separated layers: Layer 1 (blue band, immutable machine findings) sections 1–6; Layer 2 (amber band, statutory review) sections 7–10. | Test: PDF text extract contains all 10 section headings; band markers present. |
| REQ-R14-020 | Layer 1 banner on every page: "Automated Forensic Analysis — Final Admissibility & Weight Rest Exclusively With the Human Examiner & Hon'ble Court." | Test: banner string found on each rendered page. |
| REQ-R14-021 | Layer 2 footer: Ed25519 signature block + QR verification payload (`archify_ir_sha256` + signature reference). | Test: footer text + QR-like payload present. |
| REQ-R14-022 | All untrusted strings HTML-escaped before rendering (EXIF captions, WhatsApp text, file names). No Jinja2 template injection surface. | Test: inject `<script>` in caption → rendered PDF contains escaped `&lt;script&gt;`, no executable markup. |
| REQ-R14-023 | Fonts: Noto Sans (EN) + Noto Devanagari (HI) embedded locally; no network font loading; no embedded PDF JavaScript; no external resource references. | Test: PDF has no JS entry; fonts subset embedded. |
| REQ-R14-024 | Offline HTML → PDF via WeasyPrint (or equivalent pure-offline engine); UTF-8 output. | Test: render returns bytes starting with PDF magic `%PDF-`. |
| REQ-R14-025 | Layer 1 content never overwritten by Layer 2 overrides; overrides appear only in Layer 2 §8. | Test: apply override; Layer 1 machine verdict unchanged in extracted text. |

### R5 — Examiner RBAC state machine (ExaminerWorkbenchStateMachine)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-026 | States: `AGGREGATED → EXAMINER_REVIEWING → PART_A_SIGNED → PART_B_SIGNED → DOSSIER_LOCKED`. | Test: state enum has exactly these 5 values; initial state `AGGREGATED`. |
| REQ-R14-027 | `AGGREGATED → EXAMINER_REVIEWING` only by `FSL_EXAMINER`. | Test: other roles → `AUTHORIZATION_FAILURE`. |
| REQ-R14-028 | `EXAMINER_REVIEWING → PART_A_SIGNED` only by `INVESTIGATING_OFFICER`; Part A fields complete. | Test: examiner attempt → `AUTHORIZATION_FAILURE`. |
| REQ-R14-029 | `PART_A_SIGNED → PART_B_SIGNED` only by `FSL_EXAMINER`; Part A signed. | Test: IO attempt → `AUTHORIZATION_FAILURE`. |
| REQ-R14-030 | `PART_B_SIGNED → DOSSIER_LOCKED` only by `LAB_DIRECTOR`; Part B signed. | Test: any other role → `AUTHORIZATION_FAILURE`. |
| REQ-R14-031 | Mutations after `DOSSIER_LOCKED` → `IntegrityFailure` (permanent, never retried). | Test: post-lock sign attempt raises `IntegrityFailure`. |
| REQ-R14-032 | IO signing Part B → `AUTHORIZATION_FAILURE`; Examiner signing Part A → `AUTHORIZATION_FAILURE`. | Test: both cross-sign attempts raise `AUTHORIZATION_FAILURE`. |

### R6 — Non-destructive overrides

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-033 | Override entry: `override_id` (UUID v4), `examiner_id`, `target_subsystem`, `original_machine_verdict`, `examiner_qualified_verdict`, `reason_code`, `justification_text`, `utc_ns`, `merkle_entry_hash`. | Test: entry serializes/deserializes via Pydantic; all fields present. |
| REQ-R14-034 | Override appended to `MerkleCustodyLedger` (new leaf), never overwriting Layer 1 machine output. | Test: pre-override verdict still verifiable via inclusion proof; ledger leaf count +1. |
| REQ-R14-035 | Override reason codes from closed enum: `OOD_DISTANCE_EXCEEDS_THRESHOLD`, `VISUAL_AMBIGUITY`, `CALIBRATION_DRIFT`, `MANUAL_DISCRETION`, `TECHNICAL_LIMITATION`. | Test: invalid reason code → `ValidationError`. |

### R7 — Offline verifier (OfflineDossierVerifier)

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-036 | Re-hash RFC 8785 IR; verify `archify_ir_sha256`. | Test: tampered IR byte → mismatch detected. |
| REQ-R14-037 | Verify every artifact SHA-256 / SHA3-512 against CEIPL lineage. | Test: modified artifact digest → `IntegrityMismatch`. |
| REQ-R14-038 | Verify Ed25519 Part A / Part B / root-node signatures. | Test: swapped signatures → verification failure. |
| REQ-R14-039 | Identify tampered fields precisely (field-level diff report). | Test: change one field → report names exactly that field. |
| REQ-R14-040 | Verification completes < 50 ms for a dossier with ≤ 500 leaves. | Test: benchmark asserts elapsed < 0.05 s. |

### R8 — API & database

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-041 | `dossiers_router` (`/dossiers`) on `127.0.0.1` only; endpoints per architecture §5.4. | Test: TestClient hits `http://127.0.0.1/dossiers/...`; bind address never `0.0.0.0`. |
| REQ-R14-042 | SQLAlchemy 2.0 Async tables: `ufredf_dossiers`, `examiner_bookmarks`, `examiner_overrides`, `statutory_signoffs`, `dossier_artifact_bundles`. | Test: Alembic `upgrade head` creates all 5 tables; columns match §8.2 DDL. |
| REQ-R14-043 | No existing `ps05/db/models.py` column modified; new tables append only. | Test: diff of models.py before/after shows only additions. |
| REQ-R14-044 | All endpoints authenticate via existing platform auth middleware; role checks enforced per §5. | Test: unauthorized role → 403. |

### R9 — Security defenses

| ID | Requirement | Verification |
|---|---|---|
| REQ-R14-045 | `host_fs_direct_access: false` — compiler consumes only `parsed_json_ir` + `derived_visual_artifacts`; never opens host filesystem paths or raw storage partitions. | Test: monkeypatch `open` in compiler path → `AccessDenied` / never called. |
| REQ-R14-046 | Air-gap: zero `socket`, `urllib`, `requests`, `httpx`, `subprocess` calls anywhere in `ps05/engines/ufredf.py` + API module. | Test: AST grep for forbidden imports/calls → empty. |
| REQ-R14-047 | Integrity mismatch halting: any pre-deploy hash mismatch → permanent halt, critical alert, never retried silently. | Test: `IntegrityFailure` raised, not caught-and-retried. |
| REQ-R14-048 | All timestamps UTC with nanosecond precision (`utc_ns`); no local-time storage. | Test: every `utc_ns` field is `int`; no `datetime.now()` without tz. |
| REQ-R14-049 | UUID v4 for all new primary keys (`dossier_id`, `override_id`, `bookmark_id`, `signoff_id`, `bundle_id`). | Test: UUID parse succeeds; version == 4. |

---

## 8. Cryptographic Formulations

### 8.1 RFC 8785 Canonical JSON (JCS)

All IR payloads and leaf entries are serialized with `ps05.shared.integrity.canonical_json` (RFC 8785 / JCS):

```
canonical_json(value) -> bytes
```

Properties: key-order independent, whitespace-independent, Unicode-preserved, number canonicalization per JCS. Output is deterministic for a given logical value.

### 8.2 CEIPL dual-hash lineage (per artifact)

```
sha256_artifact = sha256(canonical_json(artifact_payload)).hexdigest()   # 64 hex chars
sha3_512_artifact = sha3_512(canonical_json(artifact_payload)).hexdigest()  # 128 hex chars
```

Stored on every finding node as `sha256` / `sha3_512`.

### 8.3 Ed25519 signature with domain separation

```
domain_prefix = b"PS05-JCS-v1\x00"
sign_message = domain_prefix + canonical_json_bytes
signature = Ed25519PrivateKey.sign(private_key, sign_message)  # 64 bytes
verify = Ed25519PublicKey.verify(public_key, signature, sign_message)
```

Three signatures per dossier: Part A (investigating officer), Part B (FSL examiner), root node (dossier integrity). Stored base64 in `statutory_signoffs` and IR `signatures[]`.

### 8.4 Merkle custody ledger (RFC 6962)

```
leaf_hash(i) = sha256(canonical_json(leaf_payload_i))
empty_hash = sha256(b"")  // padding leaf for non-power-of-2 trees
root_hash = MerkleTree([leaf_hash(i) for i in range(n)]).root
inclusion_proof(i) = [sibling_hash at each level]   // length == ceil(log2(n))
verify_proof(leaf_hash, proof, root) -> bool
```

Leaves: exhibit digests, override entries, signoff hashes, badge entries.

### 8.5 Composite dossier digest H_dossier

```
H_dossier = sha256(
    JCS(Layer1_MachineFindings) ||
    JCS(Overrides_Log) ||
    JCS(PartA_Schedule) ||
    JCS(PartB_Schedule) ||
    MerkleRoot
).hexdigest()
```

Any single component change flips `H_dossier`; `H_dossier` is the value embedded in the PDF QR payload and the IR `archify_ir_sha256`.

### 8.6 Reproducibility manifest digest

```
manifest_digest = sha256(canonical_json({
    "ps05_version": ...,
    "python_version": ...,
    "engine_versions": {...},
    "model_weight_hashes": {...},
    "calibration_profile_hashes": {...},
    "rng_seed": ...,
    "generated_at_utc_ns": ...,
}))
```

---

## 9. Pydantic v2 Schemas

Located conceptually in `ps05/engines/models/archify_ir_compiler.py`, `ps05/engines/models/examiner_workbench.py`, `ps05/api/dossiers.py`. All models inherit `pydantic.BaseModel` with `model_config = ConfigDict(frozen=True, str_strip_whitespace=True)` where immutability is required.

### 9.1 Core envelope

```python
class ReproducibilityManifest(BaseModel):
    model_config = ConfigDict(frozen=True)
    ps05_version: str
    python_version: str
    engine_versions: dict[str, str]
    model_weight_hashes: dict[str, str]      # filename -> sha256 hex
    calibration_profile_hashes: dict[str, str]
    rng_seed: int | None
    generated_at_utc_ns: int

class DossierAggregate(BaseModel):
    model_config = ConfigDict(frozen=True)
    evidence_id: str
    case_id: str
    findings: dict[str, PydanticFindingBase]
    badges: list[NotApplicableBadge]
    manifest: ReproducibilityManifest
    collected_at_utc_ns: int

class NotApplicableBadge(BaseModel):
    model_config = ConfigDict(frozen=True)
    rank_id: str
    subsystem: str
    badge: Literal["NOT_APPLICABLE_FOR_MODALITY"] = "NOT_APPLICABLE_FOR_MODALITY"
    reason: str
```

### 9.2 Archify IR

```python
class ArchifyNode(BaseModel):
    model_config = ConfigDict(frozen=True)
    node_id: str
    node_type: Literal[
        "evidence.exhibit", "evidence.container_link", "evidence.social_hop",
        "finding.gnn_subgraph", "finding.localization_mask", "finding.tampering_tube",
        "signal.enf_rip", "network.pcap_flow", "temporal.allen_paradox",
        "geo.solar_proof", "evidence.not_applicable",
    ]
    fields: dict[str, Any]
    sha256: str           # 64 hex
    sha3_512: str         # 128 hex

class ArchifyEdge(BaseModel):
    model_config = ConfigDict(frozen=True)
    edge_id: str
    edge_type: Literal[
        "custody_links", "social_relates_to", "gnn_contains", "mask_localizes",
        "tube_spans", "enf_corroborates", "pcap_carves", "allen_constrains",
        "solar_gates",
    ]
    source_node_id: str
    target_node_id: str

class ArchifyPanel(BaseModel):
    model_config = ConfigDict(frozen=True)
    panel_id: Literal["panel_custody", "panel_signals", "panel_vision", "panel_overrides", "panel_statutory"]
    panel_type: str
    contents: list[str]   # node_ids

class ArchifyDossierIR(BaseModel):
    model_config = ConfigDict(frozen=True)
    ir_version: Literal["1.2.0"] = "1.2.0"
    engine: Literal["offline-static"] = "offline-static"
    trust_boundary: dict[str, Any]  # {"immutable_vault_isolation": True, "host_fs_direct_access": False}
    nodes: list[ArchifyNode]
    edges: list[ArchifyEdge]
    panels: list[ArchifyPanel]
    signatures: list[dict[str, str]]  # {schedule_part, signer_role, signature_b64, signed_at_utc_ns}
    merkle_root_sha256: str
    h_dossier: str
    archify_ir_sha256: str
```

### 9.3 Examiner workbench

```python
class ExaminerRole(str, Enum):
    INVESTIGATING_OFFICER = "INVESTIGATING_OFFICER"
    FSL_EXAMINER = "FSL_EXAMINER"
    LAB_DIRECTOR = "LAB_DIRECTOR"

class DossierState(str, Enum):
    AGGREGATED = "AGGREGATED"
    EXAMINER_REVIEWING = "EXAMINER_REVIEWING"
    PART_A_SIGNED = "PART_A_SIGNED"
    PART_B_SIGNED = "PART_B_SIGNED"
    DOSSIER_LOCKED = "DOSSIER_LOCKED"

class OverrideReasonCode(str, Enum):
    OOD_DISTANCE_EXCEEDS_THRESHOLD = "OOD_DISTANCE_EXCEEDS_THRESHOLD"
    VISUAL_AMBIGUITY = "VISUAL_AMBIGUITY"
    CALIBRATION_DRIFT = "CALIBRATION_DRIFT"
    MANUAL_DISCRETION = "MANUAL_DISCRETION"
    TECHNICAL_LIMITATION = "TECHNICAL_LIMITATION"

class ExaminerOverride(BaseModel):
    model_config = ConfigDict(frozen=True)
    override_id: UUID4
    dossier_id: str
    examiner_id: str
    target_subsystem: str
    original_machine_verdict: str
    examiner_qualified_verdict: str
    reason_code: OverrideReasonCode
    justification_text: str
    utc_ns: int
    merkle_entry_hash: str

class DossierSignoff(BaseModel):
    model_config = ConfigDict(frozen=True)
    signoff_id: UUID4
    dossier_id: str
    signer_id: str
    signer_role: ExaminerRole
    schedule_part: Literal["A", "B"]
    ed25519_signature_b64: str
    signed_at_utc_ns: int
```

### 9.4 Verifier output

```python
class VerificationResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    dossier_id: str
    valid: bool
    archify_ir_sha256_match: bool
    artifact_integrity: dict[str, bool]   # artifact_id -> match
    signatures_valid: dict[str, bool]     # part -> valid
    merkle_proofs_valid: dict[str, bool]
    tampered_fields: list[str]
    elapsed_ms: float
```

---

## 10. SQLAlchemy 2.0 Async Tables & Alembic Migrations

Appended to `ps05/db/models.py` (no existing columns modified). Migration: `alembic revision --autogenerate -m "rank_14_ufredf_dossiers"` then `alembic upgrade head`.

```python
# uuid primary keys, created_at/updated_at per platform convention in ps05/db/models.py

class UfredfDossier(Base):
    __tablename__ = "ufredf_dossiers"
    dossier_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    case_id = Column(String, ForeignKey("cases.case_id"), nullable=False, index=True)
    evidence_id = Column(String, ForeignKey("evidence_custody_ledger.evidence_id"), nullable=False, index=True)
    state = Column(Enum(DossierState), nullable=False, default=DossierState.AGGREGATED)
    archify_ir_sha256 = Column(String(64), nullable=False)
    merkle_root_sha256 = Column(String(64), nullable=False)
    h_dossier = Column(String(64), nullable=False)
    created_at_utc_ns = Column(BigInteger, nullable=False)
    locked_at_utc_ns = Column(BigInteger, nullable=True)

class ExaminerBookmark(Base):
    __tablename__ = "examiner_bookmarks"
    bookmark_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=False, index=True)
    examiner_id = Column(String, nullable=False)
    target_ref = Column(String, nullable=False)
    commentary = Column(Text, nullable=True)
    utc_ns = Column(BigInteger, nullable=False)

class ExaminerOverride(Base):
    __tablename__ = "examiner_overrides"
    override_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=False, index=True)
    examiner_id = Column(String, nullable=False)
    target_subsystem = Column(String, nullable=False)
    original_machine_verdict = Column(String, nullable=False)
    examiner_qualified_verdict = Column(String, nullable=False)
    reason_code = Column(String, nullable=False)
    justification_text = Column(Text, nullable=False)
    utc_ns = Column(BigInteger, nullable=False)
    merkle_entry_hash = Column(String(64), nullable=False)

class StatutorySignoff(Base):
    __tablename__ = "statutory_signoffs"
    signoff_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=False, index=True)
    signer_id = Column(String, nullable=False)
    signer_role = Column(String, nullable=False)   # ExaminerRole
    schedule_part = Column(String(1), nullable=False)   # "A" | "B"
    ed25519_signature_b64 = Column(String, nullable=False)
    signed_at_utc_ns = Column(BigInteger, nullable=False)

class DossierArtifactBundle(Base):
    __tablename__ = "dossier_artifact_bundles"
    bundle_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=False, index=True)
    artifact_type = Column(String, nullable=False)   # archify_json | pdf | merkle_proof
    storage_urn = Column(String, nullable=False)
    sha256 = Column(String(64), nullable=False)
    sha3_512 = Column(String(128), nullable=False)
    exported_at_utc_ns = Column(BigInteger, nullable=False)
```

Alembic `env.py` remains unchanged (platform default). `upgrade head` creates exactly these 5 tables; `downgrade` drops them in reverse dependency order.

---

## 11. API Endpoints (`ps05/api/dossiers.py`)

Bound to `127.0.0.1` only. All endpoints require existing platform authentication; role checks enforced per §5.

| Method | Path | Actor | Transition / Effect |
|---|---|---|---|
| `POST` | `/dossiers/{dossier_id}/review/start` | `FSL_EXAMINER` | `AGGREGATED → EXAMINER_REVIEWING` |
| `POST` | `/dossiers/{dossier_id}/overrides` | `FSL_EXAMINER` | append `ExaminerOverride` (Merkle-chained) |
| `POST` | `/dossiers/{dossier_id}/sign/part-a` | `INVESTIGATING_OFFICER` | `EXAMINER_REVIEWING → PART_A_SIGNED` |
| `POST` | `/dossiers/{dossier_id}/sign/part-b` | `FSL_EXAMINER` | `PART_A_SIGNED → PART_B_SIGNED` |
| `POST` | `/dossiers/{dossier_id}/lock` | `LAB_DIRECTOR` | `PART_B_SIGNED → DOSSIER_LOCKED` |
| `GET` | `/dossiers/{dossier_id}/pdf` | authenticated | return dual-layer PDF bytes |
| `GET` | `/dossiers/{dossier_id}/archify` | authenticated | return `*.archify.json` + bundle |

Cross-sign attempts (`IO` signs Part B, Examiner signs Part A) → `403 AUTHORIZATION_FAILURE`. Post-lock mutation → `409 IntegrityFailure`.

---

## 12. Air-Gap & Security Defenses

| Defense | Implementation | Enforcement point |
|---|---|---|
| Zero network | No `socket`, `urllib`, `requests`, `httpx` imports/calls in `ps05/engines/ufredf.py` + `ps05/api/dossiers.py` | AST lint gate in CI |
| Zero subprocess | No `subprocess`, `os.system`, `Popen` calls | AST lint gate |
| host_fs_direct_access | Compiler receives only `parsed_json_ir` + `derived_visual_artifacts`; never opens raw paths | Contract assertion at compile entry |
| Integrity halt | `IntegrityFailure` raised on any hash mismatch; never caught-and-retried | Raise-only, no try/except swallow |
| Domain separation | `b"PS05-JCS-v1\x00"` prefix on every Ed25519 sign | Central `sign_canonical()` helper |
| RBAC separation | Role → schedule_part matrix (§5); cross-sign → `AUTHORIZATION_FAILURE` | Middleware guard per endpoint |
| Immutable Layer 1 | Overrides append-only to Merkle ledger; Layer 1 never overwritten | Append-only ledger semantics |
| UTC-only timestamps | All `utc_ns` fields `int`; no naive `datetime` | Pydantic validator rejects naive datetimes |
| HTML escaping | All untrusted strings escaped before PDF render | `html.escape()` at render boundary |
| No PDF JS / external refs | WeasyPrint render stripped of JS; fonts embedded locally | Render post-check |

---

## 13. BSA 63 / IEA 65B Alignment

| Statutory element | PS-05 realization | Location |
|---|---|---|
| Section 63 BSA Schedule Part-A — Custodian declaration | Part A schedule: officer ID, acquisition method, lawful control, storage integrity, UTC window, Ed25519 signature | Layer 2 §9 |
| Section 63 BSA Schedule Part-B — Expert examiner | Part B schedule: examiner opinion, verified findings, qualifications, limitations, OOD abstention notes, Ed25519 signature | Layer 2 §10 |
| Section 65B IEA certificate | Appendix fields appended to Part B: computer output certificate, device identity, validity period, signature | Layer 2 §10 footer |
| Chain of custody | CEIPL dual-hash + Merkle custody ledger + WORM URNs | Layer 1 §3 |
| Reproducibility | `ReproducibilityManifest` with weight hashes, seeds, engine versions | Layer 1 §4 |

---

## 14. Traceability Matrix

| REQ-R14 | Implemented in | Verified by |
|---|---|---|
| 001–005 | `DossierEvidenceAggregator` (`ps05/engines/ufredf.py` Branch 1) | `tests/unit/test_rank14_*.py` aggregation tests |
| 006–011 | `ArchifyIrCompiler` (`ps05/engines/models/archify_ir_compiler.py`) | IR schema + JCS determinism tests |
| 012–018 | Ed25519 + `MerkleCustodyLedger` (`ps05/engines/ufredf.py` Branch 2) | signature + proof verification tests |
| 019–025 | `Section63BsaPdfCompiler` (`ps05/engines/models/bsa63_pdf_renderer.py` Branch 3) | PDF structure + escape tests |
| 026–035 | `ExaminerWorkbenchStateMachine` (`ps05/engines/models/examiner_workbench.py` Branch 4) | state-machine + RBAC + override tests |
| 036–040 | `OfflineDossierVerifier` | < 50 ms benchmark + tamper detection tests |
| 041–044 | `ps05/api/dossiers.py` | FastAPI TestClient + Alembic DDL tests |
| 045–049 | All modules (air-gap lint, UTC validators, UUID v4) | AST lint + pydantic validation tests |

*End of trd.md.*
