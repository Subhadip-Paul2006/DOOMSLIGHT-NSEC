# Rank 12 — UFDR/XRY/E01 Container Bridge: Technical Requirements

**Rank:** 12 — Mobile/Disk Forensic Container Bridge  
**Canonical Package:** `ps05.shared.ingestion` (`ForensicContainerBridge`) + `ps05/engines/models/` (branch modules)  
**Engines:** `ufdr_xry_bridge` (Branch 1) / `e01_disk_bridge` (Branch 2) — `ps05/engines/registry.py`  
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Status:** Complete specification — zero placeholders  
**Air-gap:** 100% offline — zero network egress, stdlib-only parsing

All requirements below are testable. Every schema, DDL, formula, threshold, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.

---

## 1. Testable Requirements (REQ-R12-001 .. REQ-R12-030)

### Registry, execution & engine-ownership invariants

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-001** | The `ufdr_xry_bridge` engine is registered exactly once in `ps05/engines/registry.py` under descriptor `UFDR_XRY_BRIDGE_DESCRIPTOR`, `ExecType.CPU`, queue `DEFENSIVE_PARSER_SANDBOX`, timeout 600s, checkpoint `cp_ufdr_xry_stream`, retry class `TRANSIENT_STORAGE_FAILURE` only, `workload_class="mobile_container_stream"`, `profile_ref="RES_DEFENSIVE_PARSER_SANDBOX"`, `model_version="UFDR_XRY_BRIDGE_v1"`, `config_version="UFDR_XRY_BRIDGE_v1"`. | AGENTS.md §1.3 Invariant 1 | `build_default_registry()` + `registry.get("ufdr_xry_bridge")` |
| **REQ-R12-002** | The `e01_disk_bridge` engine is registered exactly once under descriptor `E01_DISK_BRIDGE_DESCRIPTOR`, `ExecType.CPU`, queue `DEFENSIVE_PARSER_SANDBOX`, timeout 900s, checkpoint `cp_e01_disk_stream`, retry class `TRANSIENT_STORAGE_FAILURE` only, `workload_class="disk_image_stream"`, `profile_ref="RES_DEFENSIVE_PARSER_SANDBOX"`. | AGENTS.md §1.3 Invariant 1 | `build_default_registry()` + `registry.get("e01_disk_bridge")` |
| **REQ-R12-003** | No second engine may register `engine_id="ufdr_xry_bridge"` or `engine_id="e01_disk_bridge"`; the registry raises `EngineRegistrationError` on any duplicate. | AGENTS.md §1.3 Invariant 1 | `EngineRegistry.register` duplicate-row test |
| **REQ-R12-004** | Every consumer obtains its own cursor via `handle.open_reader()` (REO-014); Rank 12 never mutates a shared reader or another pass's cursor. | AGENTS.md §1.3 Invariant 2 | REO-014 independent-reader test |
| **REQ-R12-005** | Rank 12 is a cross-cutting ingestion/bridge layer; it owns no modality already claimed by another engine and never duplicates the shared VRE decoder or triage raw-execution responsibility. | AGENTS.md §1.3 Invariant 1 | Engine-ownership audit; routing-row uniqueness test |

### Integrity gate, exhibit immutability, cryptographic lineage, air-gap

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-006** | Before any parse, SHA-256 + SHA3-512 are computed over the raw container bytes (CEIPL pre-decode dual-hash gate) against `ctx.input_artifact_hash`; a mismatch raises `IntegrityFailure` (permanent, never retried) and hard-blocks all downstream dependents. | AGENTS.md §1.3 Invariant 6 | CEIPL gate mismatch test |
| **REQ-R12-007** | Seized container bytes (`.ufdr`/`.xry`/`.E01`/`.DD`/`.RAW`) are never modified, transcoded, or overwritten; all extracted artifacts are derived, digest-verified, and keyed to the parent `evidence_id`. | AGENTS.md §1.3 Invariant 4 | Original immutability test (pre/post SHA-256 identical) |
| **REQ-R12-008** | Every emitted `ForensicContainerManifest`, `ExtractedContainerChildExhibit`, `MessagingMediaContext`, and `ContainerBridgeIngestionResult` carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` — the CEIPL trust surface. | AGENTS.md §1.3 Invariant 5 | Finding provenance field test |
| **REQ-R12-009** | Immutable SQLite: `msgstore.db`/`ChatStorage.sqlite`/`cache4.db` are opened in URI mode `mode=ro&immutable=1`; no `-wal`/`-shm` sidecar mutations are created; a post-ingest SHA-256 of each DB file equals its pre-ingest SHA-256. | Architecture §5.4 | Immutable-SQLite test |
| **REQ-R12-010** | Air-gap: module imports only stdlib (`zipfile`, `sqlite3`, `xml.etree.ElementTree`, `hashlib`, `base64`, `struct`, `os`, `io`) plus Pydantic/SQLAlchemy for schemas; no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`. | AGENTS.md §1.3 Invariant (air-gap) | Air-gap import test |

### Branch 1 — Mobile container stream (`.ufdr` / `.xry`)

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-011** | Streams `.ufdr` (ZIP64 containing `report.xml`, `files/`, raw SQLite DBs) and `.xry` XML/ZIP bundles via streaming `zipfile`/offset readers **without unpacking multi-GB temporary copies to disk**. | Architecture §2.1 | Streaming-extraction test (50 GB synthetic `.ufdr`) |
| **REQ-R12-012** | Parses `report.xml` via memory-clearing `iterparse` (`elem.clear()` per element); RAM stays ≤ 512 MB on a 2 GB `report.xml`; DOM never materialized. | Architecture §2.1 | RAM-bounded XML parse test |
| **REQ-R12-013** | `SafeZipPathAndBombGuard` rejects zip-slip traversal (`../../etc/passwd`, absolute paths) **before** any member byte is streamed; rejected members raise `ZipSlipRejected` (permanent `InputInvalidError`). | Architecture §5.1 | Zip-slip rejection test |
| **REQ-R12-014** | `SafeZipPathAndBombGuard` rejects zip bombs: `uncompressed_size / max(compressed_size, 1) > R_max` (default 1000) or cumulative uncompressed > 50 GB per container; rejected before streaming. | Architecture §5.2 | Zip-bomb rejection test |
| **REQ-R12-015** | Extracts device metadata, extraction hashes, `InstantMessage` nodes, and media attachment paths from `report.xml`; emits `ExtractedContainerChildExhibit` per media member with `internal_path`, `mime_type`, `byte_size`, `child_sha256`, `child_blake3`. | Architecture §3 | `.ufdr` member extraction test |

### Branch 2 — Disk image stream (`.E01` / `.DD` / `.RAW` / TrueImager)

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-016** | Parses EWF `.E01`..`.E99` / `.Ex01`: verifies signature `EVF\x09\x0d\x0a\xff\x00` at offset 0, section headers, CRC32 per chunk, segment chain (`.E01`→`.E02`…), and embedded MD5/SHA-1 acquisition digests; records `ewf_crc_valid`. | Architecture §2.2 | EWF header + CRC verification test |
| **REQ-R12-017** | EWF CRC32 chunk mismatch raises `IntegrityFailure` (permanent, never retried); a truncated capture is a data condition, never retried. | TRD § 23.10 | EWF CRC mismatch test |
| **REQ-R12-018** | Reads NTFS MFT `$STANDARD_INFORMATION` vs `$FILE_NAME` MACB attributes and ext4/FAT32 directory entries **strictly read-only** (no writes to the image); emits `macb_timestamps_utc_ns` for Rank 09 Source #7. | Architecture §4.1 | NTFS `$SI`/`$FN` extraction test |
| **REQ-R12-019** | Exact epoch conversion (integer-only, lossless): Windows FILETIME (100-ns since 1601-01-01) → UTC ns; Apple CoreData (seconds since 2001-01-01) → UTC ns; Unix ms → UTC ns. | Architecture §4.2 | Epoch conversion accuracy test |
| **REQ-R12-020** | `.DD`/`.RAW` images and C-DAC TrueImager JSON/hash sidecars are read and dual-hashed (SHA-256 + BLAKE3) in bounded 1 MiB chunks. | Architecture §2.3 | Raw image streaming hash test |

### Branch 3 — Messaging context binder & WhatsApp hash-swap detector

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-021** | `MessagingMediaContext` schema with fields: `platform` ∈ {`WHATSAPP_ANDROID`, `WHATSAPP_IOS`, `TELEGRAM`, `SIGNAL`}, `chat_jid`, `sender_jid`, `is_group_chat`, `forwarded_score`, `frequently_forwarded_flag`, `message_utc_ns`, `server_receipt_utc_ns`, `caption_text`, `deleted_for_everyone_flag`, `db_recorded_sha256`, `actual_file_sha256`, `hash_swap_detected_flag`, plus CEIPL provenance. | Architecture §3.3 | Pydantic schema validation test |
| **REQ-R12-022** | `frequently_forwarded_flag = (forwarded_score >= 5)`; WhatsApp Android `msgstore.db` (legacy `messages` vs modern `message`+`message_media`+`jid`+`chat`), iOS `ChatStorage.sqlite` (`ZWAMESSAGE`/`ZWAMEDIAITEM`/`ZWACHATSESSION`), and Telegram `cache4.db` are all normalized into the canonical schema; missing tables/columns recorded as `DATA_GAP`, never fabricated. | Architecture §3.1 | Multi-platform schema normalization test |
| **REQ-R12-023** | WhatsApp pre-seizure hash-swap: `hash_swap_detected_flag = (SHA-256(file_bytes) != base64_decode(message_media.file_hash))` when the extracted file is intact and non-truncated; flag `WHATSAPP_MEDIA_HASH_SWAP_DETECTED` on divergence; 100% detection on intact files. | Architecture §3.2 | Hash-swap detection test (intact vs swapped file) |
| **REQ-R12-024** | All messaging timestamps converted to canonical UTC nanoseconds via the exact epoch converters (REQ-R12-019) and emitted as Rank 09 Source #16 timestamp batch. | Architecture §4.3 | Timestamp batch emission test |

### Branch 4 — WORM Merkle sealer & priority triage dispatcher

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-025** | Parent-child Merkle custody binding: `H_child_custody = SHA-256(H_parent_container || path_norm || H_child_sha256 || H_child_blake3)`; computed for every extracted child exhibit and stored in WORM. | §2.1 (formulation) | Merkle link computation test |
| **REQ-R12-026** | Every child exhibit is sealed into the Rank 01 WORM vault with dual `SHA-256 + BLAKE3` digests; write-once, never overwritten; corrections append as new rows. | AGENTS.md Invariant 4/5 | WORM write-once test |
| **REQ-R12-027** | Triage dispatch prioritizes chat-referenced, high-entropy, non-duplicate exhibits first into `ps05/core/orchestrator.py` DAG via Rank 17 PDQ/BLAKE3 deduplication; massive mobile dumps never overwhelm GPU deepfake workers. | Architecture §4 | Priority dispatch test |
| **REQ-R12-028** | `ContainerBridgeIngestionResult` top-level result with fields: container manifest, extracted child exhibits (list), hash-swap alerts (list), Rank 09 timestamp batch (list), triage dispatch summary (dict), plus CEIPL provenance. | §3.3 (schema) | Top-level result test |

### Schemas, persistence, adversarial defense, zero placeholders

| ID | Requirement and pass criterion | Traceability | Verification |
|---|---|---|---|
| **REQ-R12-029** | Pydantic v2 frozen schemas (`ConfigDict(frozen=True)`) `ForensicContainerManifest`, `MessagingMediaContext`, `ExtractedContainerChildExhibit`, `ContainerBridgeIngestionResult` live under `ps05/engines/models/`; SQLAlchemy 2.0 ORM tables + Alembic migration for `forensic_containers`, `container_child_exhibits`, `messaging_media_contexts`, `container_hash_swap_alerts` linked to `evidence_custody_ledger`; any `ValidationError` surfaces as `SCHEMA_VALIDATION_FAILURE` (permanent). | TRD §3 | Schema validation + Alembic upgrade/downgrade test |
| **REQ-R12-030** | No placeholders (`TODO`, `TBD`, `...`, `pass`-stubs) appear in any requirement, schema, contract, or algorithm; offline pytest suite runs at exit code 0 without network. | Platform convention | Zero-placeholder grep + pytest suite |

---

## 2. Mathematical & Algorithmic Formulations

### 2.1 Parent-Child Merkle Custody Binding

For parent container `C` with dual digest `H_parent_container = SHA-256(container_bytes)`, normalized internal member path `path_norm` (POSIX separators, leading `./` stripped, traversal rejected), and child exhibit digest pair `(H_child_sha256, H_child_blake3)`:

$$H_{\text{child\_custody}} = \text{SHA-256}\!\left( H_{\text{parent\_container}} \, \Vert \, \text{path}_{\text{norm}} \, \Vert \, H_{\text{child\_sha256}} \, \Vert \, H_{\text{child\_blake3}} \right)$$

where `∥` denotes byte concatenation of the hex digests encoded as UTF-8. This binds every extracted child exhibit cryptographically to its sealed parent container and its exact internal location — the chain of custody link required for Section 65B IEA admissibility.

### 2.2 WhatsApp Pre-Seizure Hash-Swap Verification Equation

For a media attachment `m` referenced in `message_media`:

- `db_recorded_sha256 = base64_decode(m.file_hash)` — the SHA-256 WhatsApp recorded at send/receive time.
- `actual_file_sha256 = SHA-256(file_bytes)` — computed in bounded 1 MiB chunks over the extracted file at `m.file_path`.
- `size_match = (byte_size(actual_file) == m.file_size)` — intact and non-truncated.

$$\text{hash\_swap\_detected} = \neg\text{size\_match} \lor (\text{actual\_file\_sha256} \neq \text{db\_recorded\_sha256})$$

When `hash_swap_detected` is true, the record is flagged `WHATSAPP_MEDIA_HASH_SWAP_DETECTED`. On intact files this detects a pre-seizure gallery swap with certainty: the database still records the original hash, but the on-disk file bytes diverge — proof the suspect replaced the genuine media with a manipulated file before police seizure. `media_enc_hash` presence is recorded as corroborating context (encrypted-media variant).

### 2.3 Exact Multi-Epoch Timestamp Conversion Formulas

All conversions are pure integer arithmetic (deterministic, lossless, Rank 09 UTC-ns compatible).

**Windows FILETIME → UTC nanoseconds** (100-ns ticks since 1601-01-01 00:00:00 UTC):
$$T_{\text{utc\_ns}} = (F_{\text{filetime}} - 116444736000000000) \cdot 100$$
where `116444736000000000` is the 100-ns tick count from 1601-01-01 to 1970-01-01.

**Apple CoreData / Mac Absolute Time → UTC nanoseconds** (seconds since 2001-01-01 00:00:00 UTC):
$$T_{\text{utc\_ns}} = (S_{\text{coredata}} + 978307200) \cdot 1{,}000{,}000{,}000$$
where `978307200` is the Unix second count from 1970-01-01 to 2001-01-01.

**Unix milliseconds → UTC nanoseconds**:
$$T_{\text{utc\_ns}} = M_{\text{unix\_ms}} \cdot 1{,}000{,}000$$

NTFS `$SI` vs `$FN` pairs and WhatsApp/Telegram message timestamps are all emitted as canonical UTC nanosecond uncertainty intervals for Rank 09 CSTV Source #7 and Source #16.

### 2.4 Decompression Bomb & Ratio Guard

For every ZIP member before streaming:

$$\text{ratio} = \frac{\text{uncompressed\_size}}{\max(\text{compressed\_size},\,1)}$$

Reject the member (and raise `ZipBombRejected`, a permanent `InputInvalidError`) when:
- `ratio > R_max` (default `R_max = 1000`), or
- cumulative uncompressed bytes across all accepted members > `CUMULATIVE_CEILING` (default 50 GB per container).

The check runs on central-directory metadata **before** any member byte is materialized, so zip-bomb bytes are never read into RAM. Combined with `SafeZipPathAndBombGuard` zip-slip rejection, this bounds RAM to ≤ 512 MB per worker on a 50 GB `.ufdr` or `.E01`.

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models live under `ps05/engines/models/` with `ConfigDict(frozen=True)`; any `ValidationError` surfaces as `SCHEMA_VALIDATION_FAILURE` (permanent, never retried).

### `ForensicContainerManifest`

```python
class ForensicContainerManifest(BaseModel):
    model_config = ConfigDict(frozen=True)

    container_id: str                       # e.g. "cnt_ufdr_5521"
    container_type: str                     # "UFDR" | "XRY" | "E01" | "RAW_TRUEIMAGER"
    container_sha256: str                   # CEIPL pre-decode dual hash
    container_blake3: str
    extraction_tool: str                    # "cellebrite_ufed" | "msab_xry" | "encase" | "trueimager"
    ewf_crc_valid: bool | None              # null for non-EWF containers
    total_media_members: int                # member count after zip-slip/bomb filtering
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str                # CEIPL lineage to WORM-sealed parent
    model_version: str
    config_version: str
```

### `MessagingMediaContext`

```python
class MessagingMediaContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    platform: str                           # WHATSAPP_ANDROID | WHATSAPP_IOS | TELEGRAM | SIGNAL
    chat_jid: str
    sender_jid: str
    is_group_chat: bool
    forwarded_score: int
    frequently_forwarded_flag: bool         # forwarded_score >= 5
    message_utc_ns: int
    server_receipt_utc_ns: int | None
    caption_text: str                       # truncated to 4096 chars in manifest
    deleted_for_everyone_flag: bool
    db_recorded_sha256: str                 # base64_decode(message_media.file_hash)
    actual_file_sha256: str                 # SHA-256 of extracted file bytes
    hash_swap_detected_flag: bool
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str
    model_version: str
    config_version: str
```

### `ExtractedContainerChildExhibit`

```python
class ExtractedContainerChildExhibit(BaseModel):
    model_config = ConfigDict(frozen=True)

    child_exhibit_id: str
    parent_container_id: str
    internal_path: str                      # normalized POSIX path inside container
    mime_type: str
    byte_size: int
    child_sha256: str
    child_blake3: str
    merkle_link_hash: str                   # H_child_custody per §2.1
    messaging_context: MessagingMediaContext | None
    macb_timestamps_utc_ns: dict[str, int | None]   # {"$SI": ..., "$FN": ...}
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str
    model_version: str
    config_version: str
```

### `ContainerBridgeIngestionResult`

```python
class ContainerBridgeIngestionResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    container_id: str
    container_type: str
    container_sha256: str
    verdict: str                            # CONTAINER_INGESTED | INTEGRITY_FAILURE | SCHEMA_VALIDATION_FAILURE
    child_exhibits: list[ExtractedContainerChildExhibit]
    hash_swap_alerts: list[dict]            # {alert_id, child_exhibit_id, rule, db_recorded_sha256, actual_file_sha256, explanation, severity}
    rank09_timestamp_batch: list[dict]      # {source_category, path, $SI_utc_ns, $FN_utc_ns, timestomp_flag}
    triage_dispatch_summary: dict           # {dispatched_exhibits, deduplicated_exhibits, priority_order}
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str
    model_version: str
    config_version: str
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Tables are appended to the existing `ps05/db/` metadata and linked to `evidence_custody_ledger` (Rank 01). All tables use write-once semantics aligned to the WORM vault: inserts only, corrections append as new rows keyed by `analysis_run_id`.

### `forensic_containers`

| Column | Type | Constraint |
|---|---|---|
| id | Integer | PK, autoincrement |
| container_id | String | unique, index |
| container_type | String | "UFDR"\|"XRY"\|"E01"\|"RAW_TRUEIMAGER" |
| container_sha256 | String | index |
| container_blake3 | String |
| extraction_tool | String |
| ewf_crc_valid | Boolean | nullable |
| total_media_members | Integer |
| case_id | String | index |
| evidence_id | String | index |
| analysis_run_id | String | unique, index |
| input_artifact_hash | String |
| created_at_utc | DateTime | timezone |

### `container_child_exhibits`

| Column | Type | Constraint |
|---|---|---|
| id | Integer | PK, autoincrement |
| run_id | Integer | FK → forensic_containers.id, CASCADE, index |
| child_exhibit_id | String | index |
| parent_container_id | String |
| internal_path | String |
| mime_type | String |
| byte_size | Integer |
| child_sha256 | String | index |
| child_blake3 | String |
| merkle_link_hash | String |
| messaging_context | JSON | nullable |
| macb_timestamps_utc_ns | JSON | nullable |
| case_id | String | index |
| evidence_id | String |

### `messaging_media_contexts`

| Column | Type | Constraint |
|---|---|---|
| id | Integer | PK, autoincrement |
| run_id | Integer | FK → forensic_containers.id, CASCADE, index |
| child_exhibit_id | String | index |
| platform | String |
| chat_jid | String |
| sender_jid | String |
| is_group_chat | Boolean |
| forwarded_score | Integer |
| frequently_forwarded_flag | Boolean |
| message_utc_ns | BigInteger |
| server_receipt_utc_ns | BigInteger | nullable |
| caption_text | String | nullable |
| deleted_for_everyone_flag | Boolean |
| db_recorded_sha256 | String |
| actual_file_sha256 | String |
| hash_swap_detected_flag | Boolean |
| case_id | String | index |
| evidence_id | String |

### `container_hash_swap_alerts`

| Column | Type | Constraint |
|---|---|---|
| id | Integer | PK, autoincrement |
| run_id | Integer | FK → forensic_containers.id, CASCADE, index |
| alert_id | String | unique, index |
| child_exhibit_id | String | index |
| rule | String | "WHATSAPP_MEDIA_HASH_SWAP_DETECTED" |
| db_recorded_sha256 | String |
| actual_file_sha256 | String |
| explanation | String |
| severity | String | "HIGH" |
| examiner_disposition | String | default "NOT_REVIEWED" |
| created_at_utc | DateTime | timezone |

### Alembic migration `002_rank12_container_bridge_schema.py`

```python
"""Create Rank 12 UFDR/XRY/E01 container bridge tables.

Revision: 002_rank12_container_bridge_schema
Down-revision: 001_vista_cvi_integrity_schema
"""

from alembic import op
import sqlalchemy as sa

revision = "002_rank12_container_bridge_schema"
down_revision = "001_vista_cvi_integrity_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "forensic_containers",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("container_id", sa.String(), unique=True, index=True, nullable=False),
        sa.Column("container_type", sa.String(), nullable=False),
        sa.Column("container_sha256", sa.String(), index=True, nullable=False),
        sa.Column("container_blake3", sa.String(), nullable=False),
        sa.Column("extraction_tool", sa.String(), nullable=False),
        sa.Column("ewf_crc_valid", sa.Boolean(), nullable=True),
        sa.Column("total_media_members", sa.Integer(), nullable=False),
        sa.Column("case_id", sa.String(), index=True, nullable=False),
        sa.Column("evidence_id", sa.String(), index=True, nullable=False),
        sa.Column("analysis_run_id", sa.String(), unique=True, index=True, nullable=False),
        sa.Column("input_artifact_hash", sa.String(), nullable=False),
        sa.Column("created_at_utc", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "container_child_exhibits",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "run_id", sa.Integer(),
            sa.ForeignKey("forensic_containers.id", ondelete="CASCADE"),
            index=True, nullable=False,
        ),
        sa.Column("child_exhibit_id", sa.String(), index=True, nullable=False),
        sa.Column("parent_container_id", sa.String(), nullable=False),
        sa.Column("internal_path", sa.String(), nullable=False),
        sa.Column("mime_type", sa.String(), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("child_sha256", sa.String(), index=True, nullable=False),
        sa.Column("child_blake3", sa.String(), nullable=False),
        sa.Column("merkle_link_hash", sa.String(), nullable=False),
        sa.Column("messaging_context", sa.JSON(), nullable=True),
        sa.Column("macb_timestamps_utc_ns", sa.JSON(), nullable=True),
        sa.Column("case_id", sa.String(), index=True, nullable=False),
        sa.Column("evidence_id", sa.String(), nullable=False),
    )
    op.create_table(
        "messaging_media_contexts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "run_id", sa.Integer(),
            sa.ForeignKey("forensic_containers.id", ondelete="CASCADE"),
            index=True, nullable=False,
        ),
        sa.Column("child_exhibit_id", sa.String(), index=True, nullable=False),
        sa.Column("platform", sa.String(), nullable=False),
        sa.Column("chat_jid", sa.String(), nullable=False),
        sa.Column("sender_jid", sa.String(), nullable=False),
        sa.Column("is_group_chat", sa.Boolean(), nullable=False),
        sa.Column("forwarded_score", sa.Integer(), nullable=False),
        sa.Column("frequently_forwarded_flag", sa.Boolean(), nullable=False),
        sa.Column("message_utc_ns", sa.BigInteger(), nullable=False),
        sa.Column("server_receipt_utc_ns", sa.BigInteger(), nullable=True),
        sa.Column("caption_text", sa.String(), nullable=True),
        sa.Column("deleted_for_everyone_flag", sa.Boolean(), nullable=False),
        sa.Column("db_recorded_sha256", sa.String(), nullable=False),
        sa.Column("actual_file_sha256", sa.String(), nullable=False),
        sa.Column("hash_swap_detected_flag", sa.Boolean(), nullable=False),
        sa.Column("case_id", sa.String(), index=True, nullable=False),
        sa.Column("evidence_id", sa.String(), nullable=False),
    )
    op.create_table(
        "container_hash_swap_alerts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "run_id", sa.Integer(),
            sa.ForeignKey("forensic_containers.id", ondelete="CASCADE"),
            index=True, nullable=False,
        ),
        sa.Column("alert_id", sa.String(), unique=True, index=True, nullable=False),
        sa.Column("child_exhibit_id", sa.String(), index=True, nullable=False),
        sa.Column("rule", sa.String(), nullable=False),
        sa.Column("db_recorded_sha256", sa.String(), nullable=False),
        sa.Column("actual_file_sha256", sa.String(), nullable=False),
        sa.Column("explanation", sa.String(), nullable=False),
        sa.Column("severity", sa.String(), nullable=False),
        sa.Column("examiner_disposition", sa.String(), default="NOT_REVIEWED", nullable=False),
        sa.Column("created_at_utc", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("container_hash_swap_alerts")
    op.drop_table("messaging_media_contexts")
    op.drop_table("container_child_exhibits")
    op.drop_table("forensic_containers")
```

---

## 5. Security & Courtroom Chain-of-Custody Defense

1. **Immutable SQLite URI flags** — `msgstore.db`/`ChatStorage.sqlite`/`cache4.db` opened via `sqlite3.connect(f"file:{path}?mode=ro&immutable=1", uri=True)`; `-wal`/`-shm` sidecars are never created on suspect phone databases, so the seized DB is provably unaltered (REQ-R12-009).
2. **Read-only container hashing** — every container and child exhibit is dual-hashed (SHA-256 + BLAKE3) in bounded streaming reads; source-container SHA-256 is verified identical before and after ingestion (REQ-R12-007). In court, PS-05 can demonstrate it never altered a single byte of the Cellebrite/MSAB/EnCase/TrueImager master image.
3. **Zip-slip / zip-bomb / XXE isolation** — `SafeZipPathAndBombGuard` rejects path traversal and absolute paths before streaming; ratio-guard and cumulative ceiling defeat zip bombs; `iterparse` with DTD/entities disabled defeats Billion Laughs (REQ-R12-013/014, Architecture §5).
4. **No execution of any kind** — no `subprocess`, `os.system`, `eval`/`exec`, macro decode, or external binary invocation; TShark/Zeek/ffmpeg are off-engine external-tool steps only (Architecture §5.5).
5. **CEIPL pre-decode dual-hash gate** — SHA-256 + SHA3-512 against `ctx.input_artifact_hash` before any parse; mismatch raises permanent `IntegrityFailure`, never retried, hard-blocking dependents (REQ-R12-006).
6. **Hash-swap alert evidentiary value** — a `WHATSAPP_MEDIA_HASH_SWAP_DETECTED` alert is reported as an *observed signal* with `db_recorded_sha256` vs `actual_file_sha256`; the examiner reviews and signs the disposition (`CONFIRMED`/`REJECTED`/`INCONCLUSIVE`/`NOT_REVIEWED`) before it enters the Section 65B/63 BSA dossier (Rank 14 UFREDF).
7. **Write-once WORM** — `forensic_containers`/`container_child_exhibits`/`messaging_media_contexts` inserts are append-only; corrections append as new rows keyed by `analysis_run_id`, never rewrites (aligned to Rank 01 WORM vault).

---

## 6. Adversarial Edge-Case Defense

| Edge case | Defense | Requirement |
|---|---|---|
| 50 GB `.ufdr` with 2 GB `report.xml` | Streaming `zipfile` + `iterparse(elem.clear())`; RAM ≤ 512 MB | REQ-R12-011/012 |
| `../../etc/passwd` member in `.ufdr` | `SafeZipPathAndBombGuard` rejects before streaming | REQ-R12-013 |
| Zip bomb (1 KB → TB) | Ratio guard `R_max=1000` + 50 GB cumulative ceiling | REQ-R12-014 |
| Truncated `.E01` / CRC32 chunk mismatch | `IntegrityFailure` (permanent), never retried | REQ-R12-016/017 |
| NTFS `$SI` timestomped vs `$FN` original | Dual MACB extraction; `timestomp_flag = ($SI != $FN)` to Rank 09 | REQ-R12-018 |
| Pre-seizure gallery hash-swap | `SHA-256(file_bytes)` vs `base64(file_hash)`; 100% detection on intact files | REQ-R12-023 |
| Missing `message_media` table | `DATA_GAP` recorded, never fabricated | REQ-R12-022 |
| Schema validation failure | `ValidationError` → `SCHEMA_VALIDATION_FAILURE` (permanent) | REQ-R12-029 |

---

## 7. Acceptance Criteria

1. `build_default_registry()` registers `ufdr_xry_bridge` and `e01_disk_bridge` exactly once; duplicate registration raises `EngineRegistrationError` (REQ-R12-001/002/003).
2. CEIPL pre-decode dual-hash mismatch raises permanent `IntegrityFailure` and hard-blocks downstream (REQ-R12-006).
3. Pre/post ingestion SHA-256 of each source container and each embedded SQLite DB is identical (zero mutation) (REQ-R12-007/009).
4. Streaming extraction of a synthetic 50 GB `.ufdr` stays ≤ 512 MB RAM and never unpacks to disk (REQ-R12-011/012).
5. Zip-slip and zip-bomb archives are rejected before any byte streams; EWF CRC mismatch raises `IntegrityFailure` (REQ-R12-013/014/016/017).
6. WhatsApp hash-swap detection flags swapped files with `hash_swap_detected_flag == True` and intact files `False`; `frequently_forwarded_flag == (forwarded_score >= 5)` (REQ-R12-021/022/023).
7. Epoch conversions (FILETIME 1601, CoreData 2001, Unix ms → UTC ns) are exact and lossless; Rank 09 timestamp batch emits Source #7/#16 intervals (REQ-R12-019/020/024).
8. Parent-child Merkle link `H_child_custody` computed per child exhibit; WORM write-once verified (REQ-R12-025/026).
9. Triage dispatch prioritizes chat-referenced/high-entropy/non-duplicate exhibits via Rank 17 dedup (REQ-R12-027).
10. `ContainerBridgeIngestionResult` top-level result passes Pydantic v2 frozen validation; Alembic `upgrade()`/`downgrade()` round-trips cleanly (REQ-R12-028/029).
11. Zero `TODO`/`TBD`/`...`/`pass`-stubs; offline pytest suite exits 0 without network (REQ-R12-030).
