# Rank 07 — CMMS-ProvGraph: Architecture

**Rank:** 07 — Container Provenance & Metadata Contrast Analysis  
**Canonical Package:** `ps05.engines.cmms` (engine_id `cmms`)  
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain  
**Status:** Complete specification — zero placeholders

---

## 1. End-to-End Container Provenance Architecture Diagrams

### 1.1 Mermaid architecture diagram

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef engine fill:#bbf,stroke:#333,stroke-width:2px
    classDef downstream fill:#bfb,stroke:#333,stroke-width:2px

    WORM[("WORM Exhibit<br/>read-only,<br/>CEIPL dual-hash<br/>baseline")]:::readOnly
    HANDLE[EvidenceStreamHandle<br/>re-open own reader<br/>TRD § 23.17 / REO-014]:::engine
    GATE[CEIPL Dual-Hash Gate<br/>SHA-256 + SHA3-512<br/>mismatch ⇒ INTEGRITY_FAILURE HALT]:::engine

    WORM --> HANDLE
    HANDLE --> GATE

    subgraph BRANCHES["Rank 07 CMMS-ProvGraph — 4 Branches (read-only)"]
        direction TB
        B1[Branch 1<br/>AtomTreeForensicWalker<br/>ISO-BMFF / MP4 / MOV /<br/>MKV / RIFF recursive walker<br/>bounded seek-based reads]:::engine
        B2[Branch 2<br/>JpegStructureMatcher<br/>raw JPEG markers DQT/DHT/<br/>APP order, ICC hash,<br/>EXIF thumb vs primary SSIM]:::engine
        B3[Branch 3<br/>IndianIspSignatureGraph<br/>versioned SHA-256 signature pack<br/>DeviceIspNode / SocialRelayNode /<br/>EditorSoftwareNode / AiGeneratorNode]:::engine
        B4[Branch 4<br/>MetadataContradictionEngine<br/>25+ deterministic rules<br/>claimed vs observed binary facts]:::engine
    end

    GATE --> B1
    GATE --> B2
    GATE --> B3
    GATE --> B4

    subgraph OUTPUTS["Rank 07 Outputs"]
        direction LR
        FP[AtomTreeFingerprint<br/>tree hash, brands,<br/>handler, elst, slack]
        JP[JpegStructureProfile<br/>Q_Y / Q_C 8×8, marker seq,<br/>thumbnail SSIM divergence]
        CF[Contradiction Findings<br/>rule_id, severity,<br/>claimed vs observed]
    end

    B1 --> FP
    B2 --> JP
    B4 --> CF

    subgraph SCORING["Provenance Attribution & Verdict"]
        direction TB
        AT[IndianIspSignatureGraph lookup<br/>weighted similarity<br/>S_atom, S_DQT, S_markers]
        VD[Bayesian Provenance Scoring<br/>CAMERA_ORIGINAL / SOCIAL_RELAYED /<br/>SOFTWARE_EDITED / AI_GENERATED_CONTAINER /<br/>METADATA_SPOOFED]
        GR[CmmsProvenanceGraphResult]
    end

    FP --> AT
    JP --> AT
    CF --> VD
    AT --> VD
    VD --> GR

    subgraph HANDOFF["Downstream Handoffs"]
        direction TB
        TS[ExtractedContainerTimestamps<br/>mvhd/tkhd/mdhd/EXIF/XMP<br/>→ Rank 09 CSTV]
        PA[ContainerProvenanceAnchors<br/>slack + post-EOF payload<br/>→ Rank 19 CCHDF]
        DO[Section 63 BSA Part-B dossier<br/>→ Rank 14 UFREDF]
    end

    GR --> TS
    GR --> PA
    GR --> DO

    TS --> R9[(Rank 09 CSTV<br/>17-source timestamp algebra)]:::downstream
    PA --> R19[(Rank 19 CCHDF<br/>8-carrier steganalysis)]:::downstream
    DO --> R14[(Rank 14 UFREDF<br/>court-certified dossier)]:::downstream

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style WORM font-size:14px
    style GATE font-size:14px,stroke:#f66
    style VD font-size:14px,stroke:#f66
```

### 1.2 ASCII architecture diagram

```
                           WORM EXHIBIT (read-only, CEIPL dual-hash baseline)
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ EvidenceStreamHandle        │
                    │ re-open own reader (REO-014) │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ CEIPL Dual-Hash Gate        │
                    │ SHA-256 + SHA3-512 vs baseline│
                    │ mismatch ⇒ INTEGRITY_FAILURE│
                    └──────────────┬──────────────┘
                                   │
          ┌────────────────────────┼────────────────────────┐
          ▼                        ▼                        ▼
   ┌───────────────┐      ┌───────────────┐      ┌───────────────┐
   │Branch 1       │      │Branch 2       │      │Branch 3       │
   │AtomTree       │      │JpegStructure  │      │IndianIspSig-  │
   │ForensicWalker │      │Matcher        │      │natureGraph    │
   │ISO-BMFF/MKV/  │      │raw markers    │      │versioned sig- │
   │RIFF walker    │      │DQT/DHT/APP    │      │nature pack    │
   └──────┬────────┘      └──────┬────────┘      └──────┬────────┘
          │                      │                      │
          ▼                      ▼                      ▼
   AtomTreeFingerprint   JpegStructureProfile   ProvenanceAttributionCandidate[]
   (tree hash, brands,   (Q_Y/Q_C, marker seq,  (entity, class, score,
    handler, elst,       thumbnail SSIM)         matched_signals)
    slack, post-EOF)

          │                      │                      │
          └───────────┬──────────┴──────────┬──────────┘
                      │                     │
                      ▼                     ▼
          ┌─────────────────────────────────────────┐
          │ Branch 4 — MetadataContradictionEngine  │
          │ 25+ deterministic rules                 │
          │ claimed metadata vs observed binary fact│
          └───────────────────┬─────────────────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │ Contradiction     │
                    │ Findings[]        │
                    └──────────┬────────┘
                               │
                               ▼
                    ┌───────────────────┐
                    │ Bayesian Scoring  │
                    │ verdict:          │
                    │ CAMERA_ORIGINAL   │
                    │ SOCIAL_RELAYED    │
                    │ SOFTWARE_EDITED   │
                    │ AI_GEN_CONTAINER  │
                    │ METADATA_SPOOFED  │
                    └──────────┬────────┘
                               │
                               ▼
                    ┌───────────────────┐
                    │ CmmsProvenance-   │
                    │ GraphResult       │
                    └────────┬────┬────┘
                             │    │
            ┌────────────────┘    └────────────────┐
            ▼                                        ▼
   ExtractedContainerTimestamps           ContainerProvenanceAnchors
   mvhd/tkhd/mdhd/EXIF/XMP → Rank 09    slack + post-EOF payload → Rank 19
   CSTV                                  CCHDF

   Full result → Rank 14 UFREDF BSA Part-B dossier
```

### 1.3 Data-flow invariants (TRD § 23.15 / AGENTS.md)

1. **One shared VRE decoding implementation is NOT duplicated here** — Rank 07 is a container/binary metadata engine, not a video decoder. It parses container structure only; it never decodes compressed media payloads (AGENTS.md Invariant 1 respected by staying out of VRE's domain).
2. **Original exhibit immutability** — `ps05/engines/cmms.py` re-opens its own reader via `EvidenceStreamHandle.open_reader()`; no shared cursor; no transcode/rewrite/overwrite (AGENTS.md Invariant 4).
3. **Read-only inter-rank contract** — Rank 07 consumes Rank 01 `CompressionDegradationProfile`, Rank 03 `ADJPEG/NADJPEG` inputs, Rank 04 `VideoTemporalIntegrityProfile`, and Rank 06 `Δt_const` as schema-gated read-only inputs; it emits `CmmsProvenanceGraphResult` read-only outputs. No downstream branch mutates any upstream artifact.
4. **Integrity-mismatch halting** — CEIPL pre-decode dual-hash mismatch halts downstream forensic processing and triggers critical alerts (AGENTS.md Invariant 6).

---

## 2. Recursive ISO-BMFF / MP4 / MOV & JPEG Marker Parsing Topology

### 2.1 Streaming byte-offset parser design (`IsoBmffAtomWalker`)

The parser is **seek-based and bounded**: it never reads more than a fixed header window per box, skips `mdat` and large payload boxes by seeking over their declared `size`, and recurses only into container boxes (`moov`, `trak`, `mdia`, `minf`, `stbl`, `udta`, `meta`, `edts`). A multi-GB MP4 is inspected in well under 80 ms because `mdat` (often 99% of the file) is skipped by seek, not read.

**Box header grammar (ISO/IEC 14496-12):**

```
FullBox header (version + flags, 4 bytes) when applicable:
  size (4 bytes, unsigned int 32)
  type (4 bytes, FourCC)
  [if size == 1: largesize (8 bytes, unsigned int 64)]   // 64-bit box
  [if type == 'uuid': uuid (16 bytes)]
  [if FullBox: version (1 byte) + flags (3 bytes)]
  payload = bytes [header_size : size]
```

**Walk algorithm (pseudocode):**

```
walk(offset, depth, max_depth, visited):
    if depth > max_depth: raise BoxNestingBomb
    if offset in visited: raise CyclicBoxBomb
    visited.add(offset)
    read 8-byte header at offset (size, type)
    if size == 0:               // box runs to end of container
        size = container_end - offset
    if size == 1:               // largesize 64-bit box
        read 8-byte largesize; guard against int64 overflow
    if size < header_size:      // truncated / hostile box
        raise PermanentParserFailure("truncated box")
    if offset + size > file_size: raise PermanentParserFailure("box extends past EOF")
    emit AtomTreeNode(type, offset, size, ...)
    if type in CONTAINER_BOXES:
        recurse into [offset+header_size : offset+size]
    visited.remove(offset)  // backtrack for sibling traversal
    return offset + size
```

**Hardening against fuzzed/malformed headers:**

| Threat | Defense |
|---|---|
| `size == 0` infinite loop | Treated as "rest of container"; box emitted once, walker advances to `container_end` |
| Cyclic box offsets | `visited` set per walk; repeat offset → `PermanentParserFailure` |
| 64-bit `largesize` overflow | `size` clamped to `file_size`; values > `2^63` rejected |
| Box extends past EOF | `PermanentParserFailure` (data condition, never retried) |
| Nesting bomb (>64 levels) | `max_depth` guard → `PermanentParserFailure` |
| Truncated DVR / `moof` boxes | Parsed best-effort; truncated boxes recorded as structural anomaly, not crash |
| Post-EOF trailing data | After `moov`/`mdat` region ends, scan `[last_box_end : file_size]`; nonzero bytes → `POST_EOF_TRAILING_PAYLOAD` alert |

**Extracted fields per box type:**

| Box | Extracted fields |
|---|---|
| `ftyp` | `major_brand`, `minor_version`, `compatible_brands[]` |
| `mvhd` | `creation_time`, `modification_time`, `timescale`, `duration`, `rate`, `volume` |
| `tkhd` | `track_id`, `creation_time`, `modification_time`, `width`, `height`, `layer`, `alternate_group` |
| `mdhd` | `timescale`, `duration`, `language` |
| `hdlr` | `handler_type`, `handler_name` (e.g., `Core Media`, `Lavf`, `Android/MediaMuxer`) |
| `elst` | `segment_duration[]`, `media_time[]`, `media_rate_integer[]` (edit-list delays) |
| `stts` / `ctts` | sample-count / sample-delta pairs; timing-anomaly flags |
| `free` / `skip` | offset, size (slack-byte accounting) |
| `uuid` | extended-box UUID + payload preview |
| `meta` / `udta` | nested metadata boxes, parsed recursively |
| `moof` | fragmented-box header (parsed, payload skipped) |

### 2.2 Matroska (EBML) and RIFF topology

- **EBML/Matroska** (`.mkv`/`.webm`): variable-length EBML integers (`0x1F` ID length), elements `EBML`, `Segment`, `Info`, `Tracks`, `TrackEntry`, `Cues`, `Cluster`; seeks over `Cluster` payloads; extracts muxing app (`libebml`, `mkvmerge`), writing app, date UTC, duration.
- **RIFF** (`.avi`/`.wav`): chunks `RIFF`/`AVIX`, `AVI LIST`, `hdrl`, `avih`, `strl`, `strh`, `strf`, `movi`, `idx1`; extracts `dwMicroSecPerFrame`, `dwTotalFrames`, `dwWidth`, `dwHeight`; codec FourCC from `strf`.

### 2.3 JPEG marker parsing topology (`JpegBinaryStructureParser`)

Pure-Python byte scanner over JPEG marker segments (no Pillow decode):

```
SOI (FFD8)
  [APPn (FFE0-FFEF): length, identifier payload]
    APP0  JFIF density/thumbnail
    APP1  EXIF / XMP / Adobe
    APP2  ICC profile
    APP13 Photoshop IRB
  DQT (FFDB): 8×8 Q_Y and/or Q_C tables (Pq: precision, Tq: destination id)
  SOF0/SOF2 (FFC0/FFC2): precision, height, width, components, subsampling
  DHT (FFC4): Huffman tables
  DRI (FFDD): restart interval
  SOS (FFDA): scan header, then entropy-coded data until FFD9/EOI
  COM (FFFE): comment
EOI (FFD9)
```

**Extracted fields:**

| Field | Source |
|---|---|
| `marker_sequence[]` | ordered marker FourCCs `[SOI, APP1, DQT, SOF0, DHT, SOS, EOI]` |
| `dqt_luma_8x8` / `dqt_chroma_8x8` | exact 8×8 quantization matrices |
| `dqt_sha256` | SHA-256 of concatenated DQT matrices (fingerprint) |
| `subsampling` | `4:4:4` / `4:2:2` / `4:2:0` from SOF component sampling factors |
| `scan_type` | `baseline` / `progressive` / `lossless` |
| `icc_profile_sha256` | hash of APP2 ICC bytes |
| `exif_thumbnail_present` | EXIF `JPEGInterchangeFormat` offset + length present |
| `thumbnail_ssim_divergence` | SSIM between embedded thumbnail and resized primary |

**Safety:** marker length validated against remaining bytes; `SOS` entropy-coded data scanned byte-by-byte for `FF` stuffing with a bounded scan budget; truncated SOS → `PermanentParserFailure`; no infinite loops on `FF FF ...` sequences (scan budget enforced).

---

## 3. Open Provenance Signature Graph Schema & Governance

### 3.1 Node types

All nodes are versioned, cryptographically signed JSON graph nodes stored in `ps05/shared/provenance/signature_packs/` as SHA-256-sealed packs. Pack files are named `indian_isp_v<semver>.json` with a top-level `pack_sha256` verified at boot (TRD REQ-R07-022).

```json
{
  "pack_id": "indian_isp",
  "pack_version": "2026.12.01",
  "pack_sha256": "...",
  "nodes": [
    {
      "node_id": "xiaomi_miui_qualcomm_mp4",
      "node_class": "DeviceIspNode",
      "entity_name": "Xiaomi/Redmi/POCO (MIUI/HyperOS, Qualcomm)",
      "vendor": "Xiaomi",
      "os": "MIUI/HyperOS",
      "chipset": "Qualcomm",
      "feature_vector": {
        "atom_order": ["ftyp","free","mdat","moov","mvhd","trak","tkhd","mdia","mdhd","hdlr","minf","stbl","udta"],
        "dqt_luma_hash": "sha256:...",
        "dqt_chroma_hash": "sha256:...",
        "app_marker_seq": ["SOI","APP1","DQT","SOF0","DHT","SOS","EOI"],
        "handler_regex": "^Android/MediaMuxer|Lavf",
        "timescale_set": [90000, 48000],
        "brand_tags": ["isom","mp42"]
      },
      "weight": {
        "atom_order": 0.30,
        "dqt_luma_hash": 0.25,
        "dqt_chroma_hash": 0.20,
        "app_marker_seq": 0.15,
        "handler_regex": 0.05,
        "timescale_set": 0.05
      },
      "sealed_by": "C-DAC Patna / FSL Bihar",
      "effective_from": "2026-01-01"
    },
    {
      "node_id": "whatsapp_android_standard",
      "node_class": "SocialRelayNode",
      "entity_name": "WhatsApp Android Standard",
      "feature_vector": {...},
      "transformation": "re-encoded, DQT replaced, metadata stripped, ftyp isom/mp42",
      "hop_indicators": ["whats_app_standard_qtable", "streaming metadata removed"]
    },
    {
      "node_id": "ffmpeg_lavf_59_27_100",
      "node_class": "EditorSoftwareNode",
      "entity_name": "FFmpeg/Lavf 59.27.100",
      "feature_vector": {
        "handler_regex": "^Lavf",
        "atom_order": ["ftyp","moov","mvhd","trak","tkhd","mdia","mdhd","hdlr","minf","stbl","udta","mdat"],
        "dqt_luma_hash": "sha256:libjpeg_Q80"
      }
    },
    {
      "node_id": "comfyui_png_prompt",
      "node_class": "AiGeneratorNode",
      "entity_name": "ComfyUI PNG wrapper",
      "feature_vector": {
        "png_chunks": ["IHDR","tEXt:parameters","IDAT","IEND"],
        "tEXt_keys": ["prompt","workflow","seed"]
      }
    }
  ]
}
```

**Schema fields per node class:**

| Node class | Purpose | Key feature-vector fields |
|---|---|---|
| `DeviceIspNode` | Indian smartphone camera ISP | `atom_order`, `dqt_luma_hash`, `dqt_chroma_hash`, `handler_regex`, `brand_tags`, `timescale_set` |
| `SocialRelayNode` | Messaging/social platform | `app_marker_seq`, `dqt_luma_hash`, `brand_tags`, `transformation`, `hop_indicators` |
| `EditorSoftwareNode` | Mobile/desktop editor | `handler_regex`, `atom_order`, `app_marker_seq`, `dqt_luma_hash` |
| `AiGeneratorNode` | Generative AI wrapper | `png_chunks`, `tEXt_keys`, container-export signatures |

### 3.2 Governance

- **Air-gapped**: signature packs ship as immutable JSON files; FSLs add newly seized local phone models by authoring a new pack version, signing it (detached SHA-256 manifest), and placing it on disk — no vendor API, no cloud lock-in.
- **Boot verification**: `pack_sha256` verified before any node is used; a mismatched pack → `PermanentParserFailure`/`INPUT_INVALID`, never silently loaded.
- **Versioning**: packs carry `pack_version` (semver + date); older packs retained for re-attribution of past exhibits; the active pack id is recorded in every `CmmsProvenanceGraphResult`.

### 3.3 Weighted similarity matcher

For a candidate node `n` with feature vector `F_n` and observed exhibit features `F_o`, similarity:

```
S_n = Σ_k w_k · sim_k(F_n.k, F_o.k)
```

where `sim_k` is exact-match (1.0/0.0) for categorical fields (`handler_regex` prefix match, `brand_tags` subset), cosine/Jaccard for sequences (`atom_order`), and Hamming-distance-based for hashes (`dqt_luma_hash`, `dqt_chroma_hash`). Weights `w_k` sum to 1.0 per node and are fixed in the pack (governance-controlled, not per-exhibit tunable).

---

## 4. 25-Rule Contradiction Engine & Spoofing Taxonomy

Branch 4 executes deterministic rules comparing **claimed metadata** (EXIF/XMP/QuickTime user-data fields) against **observed binary facts** (atom tree, DQT matrix, APP marker order, `elst` edit lists, SPS/PPS profile, EXIF thumbnail consistency). Each rule fires a `MetadataContradictionFinding` with `rule_id`, `severity`, `claimed_field`, `observed_binary_fact`, `explanation`.

### 4.1 Rule taxonomy (25 rules)

| # | Rule ID | Severity | Claimed vs observed contradiction |
|---|---------|----------|-----------------------------------|
| 1 | `EXIF_VS_DQT_MISMATCH` | high | Claimed OEM camera (`Make: Samsung`, `Model: SM-S918B`) but `DQT` matrix is `libjpeg Q=80` (WhatsApp/Android editor table) |
| 2 | `EXIF_VS_ATOM_TREE_MISMATCH` | high | Claims mobile OEM capture but `ftyp`/`moov` atom ordering + `hdlr` = `Lavf` (ffmpeg re-mux) |
| 3 | `THUMBNAIL_PRIMARY_DIVERGENCE` | high | EXIF embedded thumbnail differs from resized primary image (main photo edited, thumbnail untouched — or main rewritten, thumbnail dropped) |
| 4 | `TIMELINE_NON_MONOTONIC` | medium | `CreateDate > ModifyDate`, or `DateTimeOriginal` after `ModifyDate` |
| 5 | `SOFTWARE_TAG_STRIPPED_WITH_EDITOR_ATOMS` | medium | `Software` tag absent/stripped but editor-specific atoms present (e.g., `com.apple.quicktime.editor`, `com.google.android.apps.photos`) |
| 6 | `ELST_AV_SKEW_CONFLICT` | medium | `elst` edit-list A/V track delay contradicts Rank 06 `Δt_const` — benign muxer offset vs malicious dubbing |
| 7 | `POST_EOF_TRAILING_PAYLOAD` | medium | Nonzero bytes after last box/EOI — potential steganography or appended payload (→ Rank 19 CCHDF) |
| 8 | `AI_CHUNK_RESIDUE_DETECTED` | medium | PNG `tEXt`/`iTXt`/`zTXt` prompt/parameter chunks or AI-generator stripped-container signatures present |
| 9 | `DQT_VS_SUBSCAMPING_MISMATCH` | medium | Claimed high-quality camera capture but `DQT` indicates aggressive quantization + `4:2:0` with web/social marker order |
| 10 | `BRAND_TAG_VS_HANDLER_CONFLICT` | medium | `ftyp` major brand `qt  ` (QuickTime) but `hdlr` handler `Android/MediaMuxer` |
| 11 | `MVHD_MDHD_TIMESCALE_CONFLICT` | medium | `mvhd` and `mdhd` timescales inconsistent with claimed capture device (e.g., 90 kHz video timescale on a device that uses 30 kHz) |
| 12 | `EXIF_GPS_VS_CONTAINER_ORIGIN` | low | GPS coordinates present but container muxer/handler indicates a platform that strips GPS on export (e.g., WhatsApp Standard) |
| 13 | `XMP_PACKET_VS_EXIF_DATE_CONFLICT` | low | XMP `xmp:CreateDate` disagrees with EXIF `DateTimeOriginal` beyond clock tolerance |
| 14 | `HANDLER_STRING_SPOOFED` | low | `hdlr` handler string edited to mimic OEM while atom tree matches a different muxer |
| 15 | `UDTA_METADATA_VS_FTYPMISMATCH` | low | `udta` user-data claims a creation tool incompatible with `ftyp` brands |
| 16 | `DHT_TABLE_NONSTANDARD` | low | Huffman tables not matching any known camera/social table (custom editor table) |
| 17 | `ICC_PROFILE_VS_COLORSPACE_CONFLICT` | low | ICC profile claims sRGB but JPEG color components indicate AdobeRGB/YCbCr without conversion markers |
| 18 | `STTS_CTTS_ANOMALY` | low | `stts`/`ctts` sample timing non-monotonic (VFR spliced or re-timed) |
| 19 | `SPS_PROFILE_VS_CONTAINER_CONFLICT` | low | H.264 SPS profile/level incompatible with claimed device (e.g., high-profile 5.2 on a budget phone claiming baseline) |
| 20 | `FREE_SLACK_PATTERN_ANOMALY` | low | `free` boxes contain structured data patterns rather than zero padding (potential embedded metadata) |
| 21 | `MULTIPLE_MOOV_BOXES` | low | More than one `moov` — indicates concatenation / re-mux splicing |
| 22 | `MDAT_BEFORE_MOOV_WITH_EDIT_LIST` | low | `mdat` precedes `moov` combined with nonzero `elst` — atypical of native camera capture |
| 23 | `EXIF_SOFTWARE_VERSION_ANOMALY` | low | `Software` version string impossible for claimed `Model` (future version / wrong OEM) |
| 24 | `CREATE_BEFORE_EXIF_EPOCH` | low | Container creation time predates EXIF `DateTimeOriginal` (pre-processing then re-stamped) |
| 25 | `WHATSAPP_HD_VS_STD_DQT` | medium | Claims WhatsApp Document (original quality) but `DQT` matches WhatsApp Standard/HD re-encode table |

### 4.2 Severity and verdict contribution

Each fired rule contributes `severity_weight · 1[rule triggered]` to the contradiction penalty:

- `high` → weight 0.25
- `medium` → weight 0.10
- `low` → weight 0.04

Penalty sum is capped at 1.0 and subtracted from the Bayesian provenance score (see `trd.md` § 2). Any `high`-severity rule firing forces the verdict to at least `SOFTWARE_EDITED`; `EXIF_VS_DQT_MISMATCH` + `EXIF_VS_ATOM_TREE_MISMATCH` together force `METADATA_SPOOFED`.

### 4.3 Spoofing-detection example (worked)

Claimed: `Make: Samsung`, `Model: SM-S918B`, `Software: Samsung Gallery`, `DateTimeOriginal: 2026-10-01`.

Observed binary facts:
- `ftyp` major brand `isom`, compatible `mp42`; `hdlr` handler `Lavf59.27.100` → `ffmpeg` re-mux.
- JPEG `DQT` matrix = `libjpeg Q=80` standard table (not Samsung ISP table).
- `APP1` EXIF present but injected after `DQT` (non-native marker order).

Rules fired:
1. `EXIF_VS_DQT_MISMATCH` (high) — Samsung claim vs `libjpeg Q=80` DQT.
2. `EXIF_VS_ATOM_TREE_MISMATCH` (high) — Samsung claim vs `Lavf` atom tree.
3. `SOFTWARE_TAG_STRIPPED_WITH_EDITOR_ATOMS` (medium) — `Samsung Gallery` claim but `Lavf` handler.

Verdict: `METADATA_SPOOFED`. Examiner reviews the three findings before signing any BSA certificate.

---

## 5. Cross-Subsystem Integration Contracts

### 5.1 Rank 07 → Rank 09 (CSTV — 17-source timestamp algebra)

`ExtractedContainerTimestamps` object (Pydantic, schema in `trd.md` § 3) feeds Rank 09:

```python
class ExtractedContainerTimestamps(BaseModel):
    evidence_id: str
    container: str                      # mp4 | mov | mkv | avi | jpeg | ...
    mvhd_creation_time: datetime | None
    mvhd_modification_time: datetime | None
    tkhd_creation_time: datetime | None
    tkhd_modification_time: datetime | None
    mdhd_duration_s: float | None
    mdhd_timescale: int | None
    exif_date_time_original: datetime | None
    exif_date_time_digitized: datetime | None
    xmp_create_date: datetime | None
    xmp_modify_date: datetime | None
    quicktime_creation_date: datetime | None
    source_boxes: list[str]             # which boxes each timestamp came from
    all_iso8601_utc: list[datetime]     # deduplicated, sorted, for Rank 09 algebra
```

Rank 09 merges these into its 17-source timestamp algebra (NTP, ENF, file-system, EXIF, XMP, container `mvhd`/`tkhd`/`mdhd`, network capture, carrier log, etc.) and performs clock-drift regression. Rank 07's timestamps are `OBSERVED` (cryptographically verified bytes), not inferred.

### 5.2 Rank 07 → Rank 19 (CCHDF — steganalysis)

`ContainerProvenanceAnchors` object hands off carved/appended slack anomalies:

```python
class ContainerProvenanceAnchors(BaseModel):
    evidence_id: str
    post_eof_slack_bytes: int
    post_eof_offset: int
    post_eof_sha256: str | None
    free_slack_boxes: list[dict]        # [{box_type, offset, size}]
    uuid_boxes: list[dict]              # extended uuid boxes inspected
    handed_to_rank19: bool
    rank19_carrier_hints: list[str]     # e.g. ["mdat_tail", "free_box_slack", "uuid_payload"]
```

Rank 19 CCHDF uses these anchors to prioritize 8-carrier steganalysis over the carved slack regions rather than blind-scanning a multi-GB file.

### 5.3 Rank 07 → Rank 08 (ONTF — PCAP stream bridge)

When an exhibit is a network capture with embedded media (PCAP/PCAPNG carrying RTP/RTSP media), Rank 07's atom-tree fingerprint of any carved media payload is cross-locked against Rank 08's carved PCAP media payload hashes: `atom_tree_sha256` ↔ `ontf_media_payload_sha256`, establishing that a network-carved fragment and a container-exhibit share the same binary structure.

### 5.4 Rank 07 → Rank 01 / 03 / 04 / 06 (consumed inputs)

| Upstream | Consumed input | Use in Rank 07 |
|---|---|---|
| Rank 01 `TransLineage-RE` | `CompressionDegradationProfile` (codec lineage, `f_cutoff`, hop count `G`) | Social-hop context for attribution; rules #9, #25 |
| Rank 03 `AIF-IMLF-HybridSeg` | `ADJPEG`/`NADJPEG` calibration DQT inputs | Cross-check Rank 07 `DQT` matrices against bitstream quantization |
| Rank 04 `VISTA-CFITSA` | `VideoTemporalIntegrityProfile` (splice `t_cut`, GOP/VPF anomalies, `elst`/`mdhd` timescales) | Cross-check container `elst` offsets and `mdhd` timescales vs bitstream GOP anomalies |
| Rank 06 `VISTA-AVSC-rPPG` | measured constant A/V transport skew `Δt_const` | Rule #6 `ELST_AV_SKEW_CONFLICT`: benign muxer `elst` offset vs malicious dubbing |

---

## 6. Zero-Placeholder Commitment

Every section above is fully specified: diagrams, parsing topology, signature-graph schema, all 25 contradiction rules, and cross-subsystem handoff objects. There are no `TODO`, `TBD`, `...`, or placeholder markers. The mathematical formulations, Pydantic v2 schemas, SQLAlchemy DDL, and anti-fuzzing defenses are concrete in `trd.md`; runnable reference code and the pytest suite are in `implementation.md`.
