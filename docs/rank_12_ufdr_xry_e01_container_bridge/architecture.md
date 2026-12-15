# Rank 12 — UFDR/XRY/E01 Container Bridge: Architecture

**Rank:** 12 — Mobile/Disk Forensic Container Bridge  
**Canonical Package:** `ps05.shared.ingestion` (`ForensicContainerBridge`) + `ps05/engines/models/` (branch modules)  
**Engines:** `ufdr_xry_bridge` (Branch 1) / `e01_disk_bridge` (Branch 2) — `ps05/engines/registry.py`  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders  
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib-only parsing

---

## 1. End-to-End Forensic Container Ingestion Architecture Diagrams

### 1.1 Mermaid architecture diagram

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef engine fill:#bbf,stroke:#333,stroke-width:2px
    classDef gate fill:#f96,stroke:#333,stroke-width:2px
    classDef worm fill:#bfb,stroke:#333,stroke-width:2px
    classDef downstream fill:#d9d,stroke:#333,stroke-width:2px

    UFDR[("Seized .ufdr / .xry<br/>read-only ZIP64 bytes")]:::readOnly
    E01[("Seized .E01 / .DD / .RAW<br/>read-only disk image")]:::readOnly

    subgraph GATE["CEIPL Pre-Decode Dual-Hash Gate<br/>SHA-256 + SHA3-512 vs baseline<br/>mismatch ⇒ IntegrityFailure HALT (permanent)"]
        direction TB
        GH[Hash]:::gate
    end

    UFDR --> GH
    E01 --> GH

    subgraph BRIDGE["Rank 12 IngestBridge — 4-Branch Streaming Container Bridge"]
        direction TB
        B1[Branch 1<br/>UfdrStreamingContainerBridge<br/>ZIP64 .ufdr/.xry streaming<br/>iterparse XML + SafeZipPathAndBombGuard]:::engine
        B2[Branch 2<br/>EwfHeaderAndEpochNormalizer<br/>E01 EWF CRC + DD/RAW/TrueImager<br/>NTFS $SI/$FN MACB + epoch→UTC ns]:::engine
        B3[Branch 3<br/>WhatsAppContextAndHashSwapDetector<br/>immutable SQLite msgstore.db/cache4.db<br/>file_hash swap detector]:::engine
        B4[Branch 4<br/>ContainerDagDispatcher<br/>WORM parent-child Merkle seal<br/>priority triage → orchestrator DAG]:::engine
    end

    GH --> B1
    GH --> B2
    GH --> B3

    B1 --> B4
    B2 --> B4
    B3 --> B4

    B4 --> WORM[("Rank 01 WORM Vault<br/>parent-child Merkle custody<br/>dual SHA-256 + BLAKE3")]:::worm

    subgraph HANDOFF["Downstream Handoffs (read-only outputs)"]
        direction TB
        R1[Rank 01 CEIPL / TransLineage-RE<br/>forwarded_score → social-hop<br/>attribution]:::downstream
        R9[Rank 09 CSTV ClockAlgebra<br/>NTFS $SI/$FN MACB (Source #7)<br/>msgstore/cache4.db timestamps (Source #16)]:::downstream
        R17[Rank 17 triage.py<br/>PDQ/BLAKE3 dedup +<br/>chat-priority scoring]:::downstream
        R14[Rank 14 UFREDF<br/>BSA Part-B court dossier]:::downstream
    end

    WORM --> R1
    WORM --> R9
    WORM --> R17
    WORM --> R14

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style GATE font-size:13px,stroke:#f66
    style BRIDGE font-size:12px,stroke:#f96
    style WORM font-size:13px
```

### 1.2 ASCII architecture diagram

```
                           ┌─────────────────────────────────────┐
                           │  CEIPL PRE-DECODE DUAL-HASH GATE    │
                           │  SHA-256 + SHA3-512 vs exhibit baseline│
                           │  mismatch ⇒ IntegrityFailure HALT   │
                           └──────────────┬──────────────────────┘
                                          │
        ┌─────────────────────────────────┼─────────────────────────────────┐
        ▼                                 ▼                                 ▼
 ┌───────────────┐               ┌───────────────┐               ┌───────────────┐
 │ Branch 1      │               │ Branch 2      │               │ Branch 3      │
 │ UfdrStreaming │               │ EwfHeaderAnd  │               │ WhatsAppCtx   │
 │ ContainerBridge│              │ EpochNormalizer│              │ HashSwapDet. │
 │ .ufdr/.xry    │               │ .E01/.DD/.RAW │               │ msgstore.db   │
 │ ZIP64 stream  │               │ NTFS $SI/$FN  │               │ cache4.db     │
 │ iterparse XML │               │ MACB + epochs │               │ immutable ro  │
 └──────┬────────┘               └──────┬────────┘               └──────┬────────┘
         │                             │                             │
         └─────────────────────────────┴─────────────────────────────┘
                                           │
                                           ▼
                                 ┌─────────────────────┐
                                 │ Branch 4            │
                                 │ ContainerDagDispatcher│
                                 │ WORM Merkle seal +  │
                                 │ priority triage DAG │
                                 └─────────┬───────────┘
                                           │
                                           ▼
                                  ┌─────────────────────┐
                                  │ Rank 01 WORM Vault  │
                                  │ parent-child Merkle │
                                  │ dual SHA-256+BLAKE3 │
                                  └─────────┬───────────┘
                                            │
      ┌───────────────┬─────────────────────┼─────────────────────┐
      ▼               ▼                     ▼                     ▼
 Rank 01 CEIPL   Rank 09 CSTV        Rank 17 triage.py      Rank 14 UFREDF
 forwarded_score  NTFS $SI/$FN MACB   PDQ/BLAKE3 dedup      BSA Part-B dossier
 → social-hop     → Source #7         → chat-priority       → Section 65B/63 BSA
 attribution      Source #16          scoring               → examiner disposition
```

### 1.3 Data-flow invariants (TRD § 23.17 / REO-013 / REO-014 / AGENTS.md §1.3)

1. **Original exhibit immutability** — seized `.ufdr`/`.xry`/`.E01` bytes are strictly read-only; every branch streams via an independently re-opened reader (`EvidenceStreamHandle.open_reader()`), never shares a mutable cursor, and never transcodes or overwrites the source container (AGENTS.md Invariant 4).
2. **CEIPL pre-decode dual-hash gate** — SHA-256 + SHA3-512 are computed over the raw container bytes before any parse; a mismatch raises permanent `IntegrityFailure` (never retried) and hard-blocks all downstream dependents (AGENTS.md Invariant 6).
3. **Cryptographic lineage** — every `ExtractedContainerChildExhibit` and `MessagingMediaContext` carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id`, binding child exhibits to the WORM-sealed parent container (AGENTS.md Invariant 5).
4. **REO-013 / REO-014** — each engine owns exactly one raw-execution responsibility; no two engines own the same `(stage_id, queue_name)` routing row; each consumer re-opens its own reader over the immutable object.
5. **Immutable SQLite** — `msgstore.db`/`ChatStorage.sqlite`/`cache4.db` are opened in URI mode `mode=ro&immutable=1`; no `-wal`/`-shm` sidecar mutations are ever created on suspect phone databases.
6. **Zero network egress** — stdlib only (`zipfile`, `sqlite3`, `xml.etree.ElementTree`, `hashlib`, `base64`, `struct`); no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`.
7. **Rank 09 → Rank 12 → Rank 09 loop** — Branch 2 emits NTFS `$SI`/`$FN` MACB pairs (CSTV Source #7) and Branch 3 emits messaging timestamps (CSTV Source #16); Rank 12 never recomputes Rank 09 clock drift, it only supplies verified timestamp intervals.
8. **Rank 12 → Rank 14 handoff** — `ContainerBridgeIngestionResult` (container manifest, child exhibits, hash-swap alerts, Rank 09 timestamp batch, triage dispatch summary) is the input to the Section 65B/63 BSA Part-B dossier.

---

## 2. Zero-Copy Streaming Architecture for Multi-GB Containers

### 2.1 Memory-bounded ZIP64 streaming (`.ufdr` / `.xry`)

- `zipfile.ZipFile` is opened over a re-opened reader; members are streamed one at a time via `ZipFile.open(member)`, never extracted to disk.
- `SafeZipPathAndBombGuard` pre-screens every member: path normalization rejects `..` traversal / absolute paths (zip-slip), and `compress_size`/`file_size` are checked against `R_max` (decompression-bomb ratio) and a cumulative byte ceiling **before** any member bytes are read.
- Each member is hashed in 1 MiB chunks (`hashlib.sha256` + `hashlib.blake3`-compatible streaming) as it streams into the WORM object store; at most one chunk (1 MiB) plus one member header are live in RAM at a time → ≤ 512 MB overhead per worker even on a 50 GB `.ufdr` or `.E01`.
- XML `report.xml` (often 1–2 GB inside `.ufdr`) is parsed with `xml.etree.ElementTree.iterparse`; every processed element is cleared via `elem.clear()` and ancestor references are dropped, so the DOM never materializes. InstantMessage nodes and media attachments are emitted as they complete, never buffered.

### 2.2 EWF segment chaining (`.E01` .. `.E99` / `.Ex01`)

- The EWF signature `EVF\x09\x0d\x0a\xff\x00` is verified at offset 0; section headers are parsed and the segment chain (`.E01` → `.E02` → … → `.E99`) is followed by reading the `next_section` offset at the end of each section.
- Every EWF chunk carries a CRC32; each chunk's CRC32 is verified as it streams, and the embedded acquisition MD5/SHA-1 digests are recorded in `ForensicContainerManifest.ewf_crc_valid`. A CRC32 mismatch raises `IntegrityFailure` (permanent, never retried).
- Chunks are streamed in bounded 1 MiB buffers; the whole image is never loaded into RAM. The same bounded-reader pattern (`BoundedStreamReader` / `EvidenceStreamHandle.open_reader()`) is used so each consumer gets an independent cursor (REO-014).

### 2.3 Chunked streaming hash-while-copy into WORM

As each child media exhibit streams out of the container, it is simultaneously:
1. Dual-hashed (SHA-256 + BLAKE3) in 1 MiB chunks,
2. Written to the Rank 01 WORM object store (write-once, never overwritten),
3. Linked to the parent container via the parent-child Merkle hash `H_child_custody`.

RAM per worker stays bounded by one 1 MiB chunk plus the manifest state — independent of container size.

---

## 3. WhatsApp / Telegram Schema Normalization & Hash-Swap Forensics

### 3.1 Schema drift handling across platforms

| Platform | Database | Message table | Media table | JID/Chat table | Epoch |
|---|---|---|---|---|---|
| WhatsApp Android | `msgstore.db` | `message` | `message_media` | `jid`, `chat` | Unix ms |
| WhatsApp iOS | `ChatStorage.sqlite` | `ZWAMESSAGE` | `ZWAMEDIAITEM` | `ZWACHATSESSION` | Apple CoreData (2001-01-01 s) |
| Telegram | `cache4.db` | `messages` | `media` | `dialogs`, `users` | Unix ms |
| Signal | (app DB) | (platform-specific) | (platform-specific) | (platform-specific) | Unix ms |

`WhatsAppContextAndHashSwapDetector` normalizes every platform into the canonical `MessagingMediaContext` schema (all timestamps → UTC nanoseconds via `EwfHeaderAndEpochNormalizer` epoch converters). Missing tables or columns are recorded as a data gap (`DATA_GAP`), never fabricated.

### 3.2 WhatsApp pre-seizure hash-swap verification equation

For every media attachment referenced in `message_media`:

1. Read the recorded hash from the database: `db_recorded_sha256 = base64_decode(message_media.file_hash)` (and note presence of `media_enc_hash`).
2. Locate the extracted file at `file_path` inside the extraction and compute `actual_file_sha256 = SHA-256(file_bytes)` in bounded 1 MiB chunks.
3. **Swap rule**: `hash_swap_detected_flag = (actual_file_sha256 != db_recorded_sha256)` when the file is intact and non-truncated (byte size matches `message_media.file_size`); flag `WHATSAPP_MEDIA_HASH_SWAP_DETECTED` on divergence.

This instantly exposes a suspect who replaced a real WhatsApp photo/video on their phone storage with a manipulated file *before* police seizure — the database still records the original hash, but the on-disk file is the swapped (tampered) one.

### 3.3 Messaging context fields bound per exhibit

- `platform` ∈ {`WHATSAPP_ANDROID`, `WHATSAPP_IOS`, `TELEGRAM`, `SIGNAL`}
- `chat_jid`, `sender_jid` (JID normalized to `s.whatsapp.net` / `c.us` / Telegram peer form)
- `is_group_chat` (bool)
- `forwarded_score` (int, WhatsApp), `frequently_forwarded_flag = (forwarded_score >= 5)`
- `message_utc_ns`, `server_receipt_utc_ns` (canonical UTC nanoseconds)
- `caption_text` (truncated to first 4096 chars for the manifest; full text retained in WORM)
- `deleted_for_everyone_flag` (bool)
- `db_recorded_sha256`, `actual_file_sha256`, `hash_swap_detected_flag`

---

## 4. NTFS `$SI` vs. `$FN` & Container Timestamp Extraction Pipeline

### 4.1 Dual NTFS timestamp extraction

From the NTFS MFT (read-only, never writes to the image):

- `$STANDARD_INFORMATION` (`$SI`) — easily timestomped by user-mode tools; updated on copy/move/edit.
- `$FILE_NAME` (`$FN`) — harder to forge; retained in the index record and in $MFT duplicates.

Both are extracted as Windows FILETIME (100-ns ticks since 1601-01-01 UTC). `macb_timestamps_utc_ns` records both, plus `timestomp_flag = ($SI != $FN)`, which Rank 09 CSTV consumes as Source #7 evidence.

### 4.2 Epoch conversion formulas (exact, lossless)

**Windows FILETIME → UTC nanoseconds** (100-ns since 1601-01-01 00:00:00 UTC):
```
utc_ns = (filetime_100ns - 116444736000000000) * 100
```
(`116444736000000000` = 100-ns ticks from 1601-01-01 to 1970-01-01.)

**Apple CoreData / Mac Absolute Time → UTC nanoseconds** (seconds since 2001-01-01 00:00:00 UTC):
```
utc_ns = (coredata_seconds + 978307200) * 1_000_000_000
```
(`978307200` = Unix seconds from 1970-01-01 to 2001-01-01.)

**Unix milliseconds → UTC nanoseconds**:
```
utc_ns = unix_ms * 1_000_000
```

All conversions are pure integer arithmetic (no floating point), so they are deterministic and lossless — Rank 09 CSTV receives canonical UTC nanosecond uncertainty intervals.

### 4.3 Container acquisition metadata

For `.E01`: case number, examiner name, acquisition date, compression method, and embedded MD5/SHA-1 acquisition digests are recorded in `ForensicContainerManifest` (extraction_tool_metadata). For `.ufdr`/`.xry`: device model, IMEI/serial, extraction start/end time, and extraction hash from `report.xml`.

---

## 5. Security, Zip-Slip & XXE Isolation Architecture

### 5.1 Zip-slip defense (`SafeZipPathAndBombGuard`)

Before any member byte is streamed, each ZIP member name is normalized:
- `os.path.normpath(member.filename)` is computed; the result must not start with `..`, must not be absolute, and must not contain `..` segments after normalization.
- Any violating member is rejected with `ZipSlipRejected` (a permanent `InputInvalidError`, never retried) and the member is never read.

### 5.2 Decompression bomb guard

For every member:
```
ratio = uncompressed_size / max(compressed_size, 1)
reject if ratio > R_max        (R_max default 1000)
reject if cumulative_uncompressed > CUMULATIVE_CEILING  (default 50 GB per container)
```
This defeats zip-bombs where a few KB expand to terabytes. The check happens on the central directory metadata **before** streaming, so no bomb bytes are ever materialized.

### 5.3 XXE / XML Entity Expansion defense

`report.xml` inside `.ufdr` (and `.xry` XML bundles) is parsed with `iterparse` using a parser that:
- Disables external general/entity references (`no_network`, `resolve_entities=False`),
- Disables DTD processing (`load_dtd=False`),
- Strips entity declarations,
- Caps element depth and attribute count.

This defeats Billion Laughs / quadratic XML entity-expansion attacks and keeps RAM < 512 MB on 2 GB `report.xml` files.

### 5.4 SQLite trigger/extension isolation

Untrusted suspect phone databases are opened `mode=ro&immutable=1` with `PRAGMA trusted=OFF` equivalent (no `load_extension`, no user-defined functions, no triggers executed during read). Only `SELECT` joins over `message`, `message_media`, `jid`, `chat` are performed; no `INSERT`/`UPDATE`/`DELETE`/`ATTACH`/`PRAGMA` that mutates state is ever issued.

### 5.5 No execution of any kind

No `subprocess`, no `os.system`, no `eval`/`exec`, no macro decode, no external binary (TShark/Zeek/ffmpeg are off-engine external-tool steps documented in `EXTERNAL_TOOL_CONTRACT`, never invoked by Rank 12).

---

## 6. Zero-Placeholder Commitment

Every diagram, streaming policy, schema-normalization table, hash-swap equation, epoch conversion formula, security guard, and cross-subsystem handoff contract above is fully specified. There are no `TODO`, `TBD`, `...`, or placeholder markers. The Pydantic v2 schemas, SQLAlchemy 2.0 tables, Alembic migrations, mathematical formulations, CLI/FastAPI examples, runnable Python reference code, and pytest suite are concrete in `trd.md` and `implementation.md`.
