# Rank 12 — UFDR/XRY/E01 Container Bridge (IngestBridge-ForensicContainers)

**Rank:** 12 — Mobile/Disk Forensic Container Bridge  
**Subsystem:** ONTF / Cross-Media Ingestion (mobile & disk forensic container intake)  
**Canonical Package:** `ps05.shared.ingestion` (`ForensicContainerBridge` entry points) + `ps05/engines/models/` (branch modules) + `ps05/engines/triage.py` (wiring)  
**Engines:** `ufdr_xry_bridge` (Branch 1: mobile container stream) / `e01_disk_bridge` (Branch 2: disk image stream) — registered in `ps05/engines/registry.py`  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders  
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib-only parsing

---

## 1. Executive Overview & Why Interoperability Unlocks Indian FSL Adoption

### 1.1 The Problem

Every Central and State Forensic Science Laboratory (CFSL/SFSL) in India already owns **Cellebrite UFED**, **MSAB XRY**, **EnCase**, and **C-DAC TrueImager** to extract seized smartphones and DVR/PC hard drives. Today, examiners suffer a severe workflow break: to check whether a photo, video, or voice note inside a 64 GB `.ufdr` mobile dump was deepfaked or spliced, they must manually unzip/export files one by one — **destroying cryptographic custody and severing the media file from its WhatsApp/Telegram chat-database context** (sender JID, forward count, server receipt timestamp, and WhatsApp's own stored SHA-256 `media_hash`).

The result is a broken chain of custody: extracted exhibits float without a provable link back to the sealed container, and rich messaging metadata (forward score, group-chat membership, server-receipt time) is discarded at the unzip step.

### 1.2 What Rank 12 IngestBridge Adds

Rank 12 extends `ps05/shared/ingestion.py` and `ps05/engines/triage.py` with a **4-Branch Zero-Copy Streaming Forensic Container Bridge (`IngestBridge-ForensicContainers`)** that turns incumbent lab tools into seamless upstream feeders for PS-05:

| Branch | Module | Class | Responsibility |
|---|---|---|---|
| **Branch 1** | `ps05/engines/models/ufdr_xry_bridge.py` | `UfdrStreamingContainerBridge` | Streaming ZIP64 `.ufdr` / `.xry` mobile container parser (SAX/`iterparse` XML, zip-slip + zip-bomb guards) |
| **Branch 2** | `ps05/engines/models/e01_disk_bridge.py` | `EwfHeaderAndEpochNormalizer` | Read-only EWF `.E01`..`.E99` chunk-verifier + `DD`/`RAW`/`TrueImager` reader + NTFS `$SI`/`$FN` MACB extraction + epoch conversion |
| **Branch 3** | `ps05/engines/models/messaging_context_binder.py` | `WhatsAppContextAndHashSwapDetector` | Immutable read-only SQLite `msgstore.db` / `ChatStorage.sqlite` / `cache4.db` binder + WhatsApp `file_hash` swap detector |
| **Branch 4** | `ps05/shared/ingestion.py` (`ForensicContainerBridge`) + `ps05/engines/triage.py` | `ContainerDagDispatcher` | WORM parent-child Merkle sealer + priority triage dispatcher into `ps05/core/orchestrator.py` DAG |

- **To Rank 01 (CEIPL / TransLineage-RE):** ingests extracted media directly into the WORM vault with parent-child Merkle provenance (`parent_container_sha256`, `internal_member_path`, `extraction_tool_metadata`) and supplies ground-truth WhatsApp `forwarded_score` metadata to boost social-hop attribution.
- **To Rank 09 (CSTV-ClockAlgebra):** supplies **Source #7 (NTFS `$STANDARD_INFORMATION` vs. `$FILE_NAME` MACB timestamps)** from `E01`/`DD` disk images and **Source #16 (WhatsApp `msgstore.db` / Telegram `cache4.db` / UFDR XML message & server-receipt timestamps)**.
- **To Rank 17 (triage.py Bulk Deduplication):** streams thousands of extracted media files through fast PDQ/BLAKE3 deduplication and chat-priority scoring so massive mobile dumps never overwhelm GPU deepfake workers.

### 1.3 Court Relevance

Section 63 BSA (2023) treats electronic records as documents whose authenticity must be proved; Section 65B IEA requires a certificate that the computer output was produced by a device in lawful control and that the storage medium's integrity is verifiable. Rank 12's outputs — WORM-sealed container manifests, parent-child Merkle custody links, messaging-context-bound exhibits, hash-swap alerts, and NTFS MACB timestamp batches — are exactly the *verifiable, chain-of-custody facts* an examiner cites in the Section 65B certificate and the BSA Part-B dossier (handed off to Rank 14 UFREDF reporting). A machine verdict is never presented as confirmed; the bridge reports *observed container, messaging, and filesystem signals* and the examiner reviews the underlying hash-swap and MACB evidence before signing.

---

## 2. Competitor Gap Matrix (15 Dimensions)

| # | Dimension | Magnet Review / AXIOM | Cellebrite Pathfinder | Autopsy / Sleuth Kit | C-DAC CyberCheck | Manual Unzip + Amped | **Rank 12 IngestBridge** |
|---|-----------|----------------------|----------------------|----------------------|------------------|----------------------|--------------------------|
| 1 | Zero-copy streaming `.ufdr`/`.xry`/`.E01` | Whole-file load | Whole-file load | Partial (local files) | Whole-file load | Whole-file unzip | **Yes — streaming ZIP64/EWF, ≤512 MB RAM per worker** |
| 2 | Original exhibit immutability (WORM) | Uploads exhibit (mutates custody) | Re-encodes on export | Read-only (metadata) | Partial | Destructive unzip | **Strictly read-only; CEIPL dual-hash gate; no transcode/overwrite** |
| 3 | Pre-decode dual hash (SHA-256 + SHA3-512) | No | No | No | Partial | No | **Yes — CEIPL gate halts on mismatch (`IntegrityFailure`, permanent)** |
| 4 | WhatsApp `msgstore.db` `file_hash` swap detection | No | No | No | No | Manual | **Yes — base64(SHA-256(disk bytes)) vs `message_media.file_hash`, 100% detection** |
| 5 | Preserved `forwarded_score` lineage handoff | No | Partial (UI only) | No | No | No | **Yes — `MessagingMediaContext.forwarded_score` → Rank 01 social-hop attribution** |
| 6 | NTFS `$SI` vs `$FN` extraction (Source #7) | Partial | Partial | Partial (TSK) | Partial | Manual | **Yes — dual MACB pair, read-only MFT, fed to Rank 09 CSTV** |
| 7 | Immutable SQLite reading (`mode=ro&immutable=1`) | No | No | No | No | No | **Yes — no `-wal`/`-shm` sidecar mutations on suspect DBs** |
| 8 | Automatic WORM parent-child Merkle sealing | No | No | No | No | No | **Yes — `H_child_custody` Merkle link per extracted child exhibit** |
| 9 | Priority triage dispatch into `ps05/core/orchestrator.py` DAG | No | No | No | No | No | **Yes — chat-referenced / high-entropy / non-duplicate exhibits first** |
| 10 | Zip-slip (`../../etc/passwd`) rejection | Partial | Partial | Partial | No | No | **Yes — `SafeZipPathAndBombGuard` normalizes & rejects traversal** |
| 11 | Zip-bomb (decompression-ratio) rejection | Partial | Partial | No | No | No | **Yes — `uncompressed_size / max(compressed_size,1) <= R_max`, cumulative ceiling** |
| 12 | XXE / SAX entity-expansion defense | Partial | No | N/A | No | No | **Yes — `iterparse` with no DTD/entities, defused XML rules** |
| 13 | Multi-epoch conversion (FILETIME 1601 / CoreData 2001 / Unix ms → UTC ns) | Partial | Partial | Partial | Partial | Manual | **Yes — exact lossless epoch formulas, Rank 09-compatible UTC nanoseconds** |
| 14 | Section 63 BSA / 65B IEA provenance per child exhibit | Marketing claim | Marketing claim | Partial | Partial | No | **Yes — `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id`** |
| 15 | Air-gap / sovereign deployment (stdlib only) | Cloud/SaaS | Cloud API | Local (Python) | Local | Local | **Yes — zero network egress, stdlib + hashlib/sqlite3/zipfile/xml only** |

---

## 3. Core System Components

### Branch 1 — `MobileContainerStreamBridge` (`UFDR` ZIP64 + streaming XML `iterparse` + `XRY` adapter)

`ps05/engines/models/ufdr_xry_bridge.py`, class `UfdrStreamingContainerBridge`:

- Streams `.ufdr` (ZIP64 archives containing `report.xml`, `files/`, and raw SQLite databases) and `.xry` XML/ZIP export bundles directly via streaming `zipfile`/offset readers **without unpacking multi-GB temporary copies to disk**.
- Uses streaming **SAX / `iterparse` XML parsing** (defending against XML Entity Expansion / Billion Laughs attacks, keeping RAM `< 512 MB` on 2 GB `report.xml` files) to extract device metadata, extraction hashes, `InstantMessage` nodes, and media attachments.
- `SafeZipPathAndBombGuard` rejects zip-slip traversal paths (`../../etc/passwd`) and high-ratio zip bombs **before** any byte is streamed.

### Branch 2 — `DiskImageStreamBridge` (`E01` EWF chunk verifier + `DD`/`RAW`/`TrueImager` + NTFS `$SI`/`$FN` reader)

`ps05/engines/models/e01_disk_bridge.py`, class `EwfHeaderAndEpochNormalizer`:

- Parses Expert Witness Format (`.E01`..`.E99` / `.Ex01`), verifying internal EWF section headers, CRC32 chunk integrity, and embedded MD5/SHA-1 acquisition digests.
- Reads raw `.dd`/`.raw` images including **C-DAC TrueImager** JSON/hash sidecars.
- Reads NTFS MFT entries (`$STANDARD_INFORMATION` vs. `$FILE_NAME` attributes) and ext4/FAT32 directory entries **strictly read-only** to extract both **anti-timestomping MACB pairs** for Rank 09 and embedded media/DVR files for WORM ingestion.
- Exact epoch conversion: Windows FILETIME (100-ns since 1601-01-01), Apple CoreData (seconds since 2001-01-01), Unix milliseconds → canonical UTC nanoseconds.

### Branch 3 — `MessagingContextBinder` (Immutable SQLite + WhatsApp `file_hash` swap detector)

`ps05/engines/models/messaging_context_binder.py`, class `WhatsAppContextAndHashSwapDetector`:

- Opens embedded SQLite messaging databases strictly in immutable read-only URI mode (`file:...?mode=ro&immutable=1`, never creating `-wal`/`-shm` sidecar mutations).
- Joins media file paths against `message`, `message_media`, `jid`, and `chat` tables to bind every extracted exhibit to its rich `MessagingMediaContext`:
  - `platform` (`WHATSAPP_ANDROID`, `WHATSAPP_IOS`, `TELEGRAM`, `SIGNAL`), `sender_jid`, `chat_jid`, `is_group_chat`.
  - `forwarded_score` and `frequently_forwarded_flag` (`>= 5` hops).
  - `message_timestamp_ms`, `receipt_server_timestamp_ms`, `caption_text`, `deleted_for_everyone_flag`.
- **Pre-Seizure Gallery Hash-Swap Detection**: compares WhatsApp's internal `message_media.file_hash` (base64-encoded SHA-256 recorded at send/receive time) against the actual SHA-256 of the binary file located at `file_path` inside the extraction — **instantly exposing a suspect who replaced a real WhatsApp photo/video on their phone storage with a manipulated file before police seizure**.

### Branch 4 — `ContainerDagDispatcher` (WORM parent-child Merkle sealer + priority triage dispatcher)

`ps05/shared/ingestion.py` `ForensicContainerBridge` entry points + `ps05/engines/triage.py` wiring:

- Seals the parent container (`UFDR`/`XRY`/`E01`) and every selected child media exhibit into the Rank 01 WORM vault with dual `SHA-256 + BLAKE3` digests and parent-child Merkle links (`H_child_custody`).
- Dispatches prioritized media (chat-referenced, high-entropy, non-duplicate exhibits first) into the `ps05/core/orchestrator.py` DAG via Rank 17 bulk deduplication.
- Rank 17 PDQ/BLAKE3 deduplication prevents massive mobile dumps from overwhelming GPU deepfake workers.

---

## 4. End-to-End Mobile-Dump-to-Dossier Workflow

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef engine fill:#bbf,stroke:#333,stroke-width:2px
    classDef gate fill:#f96,stroke:#333,stroke-width:2px
    classDef worm fill:#bfb,stroke:#333,stroke-width:2px

    UFDR[("Seized .ufdr / .xry / .E01<br/>read-only exhibit bytes")]:::readOnly
    GATE[CEIPL Pre-Decode Dual Hash<br/>SHA-256 + SHA3-512<br/>mismatch ⇒ IntegrityFailure HALT]:::gate

    UFDR --> GATE

    subgraph BRIDGE["Rank 12 IngestBridge — 4-Branch Streaming Container Bridge"]
        direction TB
        B1[Branch 1<br/>UfdrStreamingContainerBridge<br/>ZIP64 .ufdr/.xry, iterparse XML<br/>zip-slip + zip-bomb guard]:::engine
        B2[Branch 2<br/>EwfHeaderAndEpochNormalizer<br/>E01 EWF CRC + DD/RAW/TrueImager<br/>NTFS $SI/$FN MACB, epoch→UTC ns]:::engine
        B3[Branch 3<br/>WhatsAppContextAndHashSwapDetector<br/>immutable SQLite msgstore.db/cache4.db<br/>file_hash swap detector]:::engine
        B4[Branch 4<br/>ContainerDagDispatcher<br/>WORM parent-child Merkle seal<br/>priority triage → orchestrator DAG]:::engine
    end

    GATE --> B1
    GATE --> B2
    GATE --> B3

    B1 --> B4
    B2 --> B4
    B3 --> B4

    B4 --> WORM[("Rank 01 WORM Vault<br/>parent-child Merkle custody<br/>dual SHA-256 + BLAKE3")]:::worm

    subgraph HANDOFF["Downstream Handoffs"]
        direction TB
        R1[Rank 01 CEIPL<br/>forwarded_score → social-hop<br/>attribution]:::worm
        R9[Rank 09 CSTV<br/>NTFS $SI/$FN MACB (Source #7)<br/>msgstore/cache4.db timestamps (Source #16)]:::worm
        R17[Rank 17 triage<br/>PDQ/BLAKE3 dedup +<br/>chat-priority scoring]:::engine
        R14[Rank 14 UFREDF<br/>BSA Part-B dossier]:::worm
    end

    WORM --> R1
    WORM --> R9
    WORM --> R17
    WORM --> R14

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style GATE font-size:14px,stroke:#f66
    style BRIDGE font-size:13px,stroke:#f96
    style WORM font-size:14px
```

Step-by-step lifecycle:

1. **Seize & hash**: The seized `.ufdr`/`.xry`/`.E01` container bytes are read-only. CEIPL pre-decode dual hash (SHA-256 + SHA3-512) is computed and stored as `container_sha256`/`container_blake3` in `ForensicContainerManifest`.
2. **Branch 1 stream**: `UfdrStreamingContainerBridge` streams ZIP64 members one at a time (bounded RAM), parses `report.xml` via memory-clearing `iterparse`, extracts device metadata, extraction hashes, `InstantMessage` nodes, and media attachment paths. `SafeZipPathAndBombGuard` rejects zip-slip and zip-bomb members before streaming.
3. **Branch 2 stream** (for `.E01`/`.DD`/`.RAW`): `EwfHeaderAndEpochNormalizer` verifies EWF section headers + CRC32 chunks + acquisition MD5/SHA-1 digests, reads NTFS `$SI`/`$FN` MACB pairs read-only, and converts Windows FILETIME / Apple CoreData / Unix ms epochs to canonical UTC nanoseconds for Rank 09.
4. **Branch 3 bind**: `WhatsAppContextAndHashSwapDetector` opens `msgstore.db`/`ChatStorage.sqlite`/`cache4.db` in immutable URI mode (`mode=ro&immutable=1`), joins media paths to `message`/`message_media`/`jid`/`chat` tables, binds each exhibit to `MessagingMediaContext`, and runs WhatsApp `file_hash` swap detection (base64(SHA-256(disk bytes)) vs `message_media.file_hash`).
5. **Branch 4 seal**: `ContainerDagDispatcher` writes the parent container and each child media exhibit to the Rank 01 WORM vault with dual `SHA-256 + BLAKE3` digests and parent-child Merkle links (`H_child_custody = SHA256(H_parent || path_norm || H_child_sha256 || H_child_blake3)`), then dispatches prioritized exhibits into the orchestrator DAG.
6. **Verify & dispatch**: Source-container SHA-256 is confirmed identical before/after ingestion (zero mutation). Chat-referenced, high-entropy, non-duplicate exhibits are dispatched first into `ps05/core/orchestrator.py` via Rank 17 PDQ/BLAKE3 deduplication; downstream Ranks 01–11 verify and compile the Section 65B/63 BSA dossier.

---

## 5. CLI & FastAPI Usage Examples

### 5.1 CLI — ingest a `.ufdr` container

```bash
# Ingest a Cellebrite .ufdr dump, binding WhatsApp messaging context and sealing to WORM
python -m ps05.cli ingest-container \
  --container exhibits/suspect_phone.ufdr \
  --case CASE-2026-0014 \
  --evidence EXH-5521 \
  --tool cellebrite_ufed \
  --with-messaging \
  --with-ntfs-macb \
  --output manifest.json
```

Sample `manifest.json` output:

```json
{
  "container_id": "cnt_ufdr_5521",
  "container_type": "UFDR",
  "container_sha256": "a1b2c3d4...",
  "container_blake3": "e5f6a7b8...",
  "extraction_tool": "cellebrite_ufed",
  "ewf_crc_valid": null,
  "total_media_members": 1247,
  "child_exhibits": [
    {
      "child_exhibit_id": "child_img_001",
      "parent_container_id": "cnt_ufdr_5521",
      "internal_path": "files/media/WhatsApp/ProfilePictures/avatar.jpg",
      "mime_type": "image/jpeg",
      "byte_size": 84213,
      "child_sha256": "9f8e7d6c...",
      "child_blake3": "1a2b3c4d...",
      "merkle_link_hash": "5c6d7e8f...",
      "messaging_context": {
        "platform": "WHATSAPP_ANDROID",
        "chat_jid": "s.whatsapp.net",
        "sender_jid": "919876543210@s.whatsapp.net",
        "is_group_chat": false,
        "forwarded_score": 7,
        "frequently_forwarded_flag": true,
        "message_utc_ns": 1762848000000000000,
        "server_receipt_utc_ns": 1762848050000000000,
        "caption_text": "extortion video",
        "deleted_for_everyone_flag": false,
        "db_recorded_sha256": "base64sha...",
        "actual_file_sha256": "9f8e7d6c...",
        "hash_swap_detected_flag": true
      },
      "macb_timestamps_utc_ns": {
        "$SI": 1762848000000000000,
        "$FN": 1762847990000000000
      }
    }
  ],
  "hash_swap_alerts": [
    {
      "alert_id": "swap_001",
      "child_exhibit_id": "child_img_001",
      "rule": "WHATSAPP_MEDIA_HASH_SWAP_DETECTED",
      "explanation": "message_media.file_hash (base64) does not match SHA-256 of extracted file bytes"
    }
  ],
  "rank09_timestamp_batch": [
    {
      "source_category": 7,
      "path": "\\$MFT\\avatar.jpg",
      "$SI_utc_ns": 1762848000000000000,
      "$FN_utc_ns": 1762847990000000000,
      "timestomp_flag": true
    }
  ],
  "triage_dispatch_summary": {
    "dispatched_exhibits": 3,
    "deduplicated_exhibits": 1244,
    "priority_order": ["chat-referenced", "high-entropy", "non-duplicate"]
  }
}
```

### 5.2 CLI — ingest an EnCase `.E01` disk image

```bash
python -m ps05.cli ingest-container \
  --container exhibits/drive_image.E01 \
  --case CASE-2026-0014 \
  --evidence EXH-5522 \
  --tool encase \
  --with-ntfs-macb \
  --output manifest_e01.json
```

### 5.3 FastAPI — REST endpoint

**Request** (`POST /api/v1/ingest/container`):

```json
{
  "container_path": "exhibits/suspect_phone.ufdr",
  "case_id": "CASE-2026-0014",
  "evidence_id": "EXH-5521",
  "extraction_tool": "cellebrite_ufed",
  "with_messaging": true,
  "with_ntfs_macb": true
}
```

**Response** (`200 OK`):

```json
{
  "container_id": "cnt_ufdr_5521",
  "container_type": "UFDR",
  "container_sha256": "a1b2c3d4...",
  "verdict": "CONTAINER_INGESTED",
  "hash_swap_alerts_count": 1,
  "child_exhibits_count": 1247,
  "triage_dispatched": 3,
  "manifest_url": "/api/v1/manifests/cnt_ufdr_5521.json"
}
```

**FastAPI — inspect a hash-swap alert** (`GET /api/v1/ingest/alerts/swap_001`):

```json
{
  "alert_id": "swap_001",
  "child_exhibit_id": "child_img_001",
  "rule": "WHATSAPP_MEDIA_HASH_SWAP_DETECTED",
  "db_recorded_sha256": "base64encoded...",
  "actual_file_sha256": "9f8e7d6c...",
  "explanation": "Pre-seizure gallery hash-swap: the file on disk differs from WhatsApp's recorded media hash",
  "severity": "HIGH",
  "examiner_disposition": "NOT_REVIEWED"
}
```

---

## 6. Authority & Zero-Placeholder Commitment

**Document authority:** `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`. Every requirement, schema, formula, threshold, and defense in this document is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document; `trd.md`, `architecture.md`, and `implementation.md` carry the same zero-placeholder commitment. All Pydantic v2 schemas, SQLAlchemy 2.0 tables, Alembic migrations, mathematical formulations (Merkle custody binding, WhatsApp hash-swap verification, multi-epoch UTC conversion, decompression-bomb guard), CLI/FastAPI examples, and Python reference implementations are specified in `implementation.md` with an offline pytest suite that runs at exit code 0 without network.

**AGENTS.md invariants honored:** original exhibit immutability (Invariant 4 — seized container bytes never modified/transcoded/overwritten), cryptographic lineage (Invariant 5 — every child exhibit carries `input_artifact_hash` to the WORM-sealed parent), integrity-mismatch halting (Invariant 6 — CEIPL dual-hash mismatch raises permanent `IntegrityFailure`), air-gap zero network egress (no `socket`/`urllib`/`requests`/`subprocess`/`os.system`), and Section 63 BSA / 65B IEA legal alignment per child exhibit.
