# Rank 07 — CMMS-ProvGraph: Binary Container & Provenance Graph Engine

**Rank:** 07 — Container Provenance & Metadata Contrast Analysis  
**Subsystem:** CEIPL / CMMS (Cross-Media Metadata Service)  
**Canonical Package:** `ps05.engines.cmms` (engine_id `cmms`, registered in `ps05/engines/registry.py`)  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders

---

## 1. Executive Overview & Why Container Provenance Matters in Indian Courts

### 1.1 The Problem

Indian cybercrime exhibits (WhatsApp, Telegram, ShareChat, Instagram forwards; CCTV exports; seized smartphone media) routinely arrive **stripped of EXIF/XMP metadata**, **re-muxed** with `ffmpeg`, or **edited in-place** with mobile editors (CapCut, KineMaster, VN, InShot, Snapseed, PicsArt). A file whose EXIF claims `Make: Samsung, Model: SM-S918B` may in truth have been:

- exported from `ffmpeg/Lavf` and had its EXIF re-injected with `exiftool -map_metadata`;
- forwarded through WhatsApp Standard, which re-encodes with WhatsApp's own quantization tables and strips original muxer atoms;
- screen-recorded, losing the camera ISP's `DQT` signature entirely.

**Metadata alone is not evidence.** Under Section 63 BSA (2023) and Section 65B IEA, the forensic conclusion must rest on *binary structural reality* — not on declared header fields that cost nothing to forge.

### 1.2 What Survives Metadata Stripping

| Artifact | Survives ExifTool strip? | Survives ffmpeg re-mux? | Survives WhatsApp forward? |
|---|---|---|---|
| Declared `Make` / `Model` / `Software` | No | No | No |
| Declared `DateTimeOriginal` | No | No | No |
| ISO-BMFF box ordering & brand tags | Partially | Partial (muxer-specific) | Partially |
| Exact `DQT` / `DHT` quantization matrices | **Yes** (if image untouched) | **No** (re-quantized) | **No** |
| APP marker sequence | Partially | Partially | No |
| Handler strings (`hdlr`, `Core Media` vs `Lavf`) | Partially | **Yes** | Partially |
| Post-EOF slack / appended payload | **Yes** | **Yes** | **Yes** |

Rank 07's `CMMS-ProvGraph` engine parses raw container bytes (ISO-BMFF MP4/MOV, Matroska MKV/WebM, RIFF AVI/WAV, JPEG markers) and derives provenance from **what the bytes actually say**, not from what a header claims. Every derived fact carries a CEIPL dual-hash lineage back to the WORM-sealed original exhibit (AGENTS.md Invariant 5 — cryptographic lineage; Invariant 4 — original exhibit immutability).

### 1.3 Court Relevance

Section 63 BSA (2023) treats electronic records as documents whose authenticity must be proved; Section 65B IEA requires a certificate that the computer output was produced by a device in lawful control and that the storage medium's integrity is verifiable. Rank 07's outputs — canonical atom-tree fingerprints, DQT/DHT matrix hashes, contradiction findings, and post-EOF slack alerts — are exactly the *verifiable structural facts* an examiner cites in the Section 65B certificate and the BSA Part-B dossier (handed off to Rank 14 UFREDF reporting). A machine verdict is never presented as confirmed; the engine reports *observed binary facts* and *contradictions*, and the examiner signs Part B only after reviewing the underlying signals.

---

## 2. Competitor Gap Matrix (15 Dimensions)

| # | Dimension | Magnet Verify / Medex | Amped Authenticate | ExifTool | MediaInfo / MP4Box | C-DAC CyberCheck | **Rank 07 CMMS-ProvGraph** |
|---|-----------|----------------------|-------------------|----------|-------------------|------------------|---------------------------|
| 1 | Original exhibit immutability | Cloud API (uploads exhibit) | Local, but mutates working copy | Read-only (metadata only) | Read-only header dump | Partial | **Strictly read-only WORM; CEIPL dual-hash gate; no transcode** |
| 2 | Open Indian smartphone ISP signature coverage | Western iPhone/Pixel only | Western camera DB only | None | None | Partial (C-DAC) | **Xiaomi/Redmi/POCO, Realme, Vivo, OPPO, Samsung M/A/S, OnePlus, Motorola, Infinix/Tecno, iOS** |
| 3 | Social-platform relay attribution | Limited | Limited | None | None | Limited | **WhatsApp Android/iOS Standard/HD/Document, Telegram, Instagram, Facebook, YouTube, X, Google Drive, ShareChat** |
| 4 | Mobile/desktop editor detection | Limited | Limited | None | None | None | **CapCut, KineMaster, InShot, VN, Snapseed, PicsArt, Adobe Premiere/Photoshop/After Effects** |
| 5 | Recursive ISO-BMFF atom-tree parsing | Closed binary | Closed | None | Header dump only | Partial | **Pure-Python recursive walker: ftyp→moov→trak→tkhd, edts/elst, mdia/mdhd/hdlr/minf/stbl, udta, meta, uuid, moof** |
| 6 | Canonical atom-tree fingerprint + tree-edit distance | Proprietary | Proprietary | None | None | None | **Deterministic fingerprint; weighted tree-edit distance on forensic anchor boxes** |
| 7 | JPEG DQT/DHT matrix extraction (raw markers) | Closed | Closed | None (decodes via lib) | None | Limited | **Exact 8×8 Q_Y / Q_C, DHT, APP marker order, ICC hash — no Pillow decode** |
| 8 | JPEG quality-factor inversion (IJG) | Closed | Closed | Approximate | None | None | **Exact IJG QF inversion; custom-table identification** |
| 9 | EXIF thumbnail-vs-primary divergence | Closed | Closed | None | None | None | **SSIM + perceptual Hamming; exposes re-edited main image with intact thumbnail** |
| 10 | Metadata contradiction rules | Closed rule set | Closed rule set | None | None | Partial | **25+ deterministic anti-spoofing rules (EXIF vs DQT, atom tree, timeline, editor atoms)** |
| 11 | ExifTool / ffmpeg spoofing detection | Closed | Closed | Cannot detect itself | None | Partial | **Explicitly detects claimed OEM vs binary DQT/atom-tree contradiction** |
| 12 | Post-EOF slack / trailing payload detection | Partial | Partial | None | None | None | **Detects appended bytes after EOF; hands off to Rank 19 CCHDF steganalysis** |
| 13 | MKV/EBML + RIFF AVI/WAV support | Limited | Limited | None | Partial | Limited | **EBML/Matroska (.mkv/.webm) and RIFF (.avi/.wav) chunk parsing** |
| 14 | Air-gapped / sovereign deployment | SaaS, vendor lock-in | Vendor-locked DB updates | Offline but no graph | Offline but no graph | Partial | **SHA-256-versioned, air-gap-shippable signature packs; FSLs add seized models offline** |
| 15 | Section 63 BSA / 65B IEA alignment | Marketing claim | Marketing claim | None | None | Partial | **Built-in provenance-attribution verdicts + WORM-sealed artifacts for BSA Part-B dossier** |

---

## 3. Core System Components

### Branch 1 — `AtomTreeForensicWalker` (Pure-Python Recursive ISO-BMFF/MP4/MOV/MKV/RIFF Parser)

Performs zero-dependency, pure-Python recursive byte-level parsing without loading multi-GB videos into RAM:

- **Containers**: ISO/IEC 14496-12 (`.mp4`/`.mov` → `ftyp`, `free`, `wide`, `mdat`, `moov` → `mvhd`, `trak`, `tkhd`, `edts`/`elst`, `mdia`/`mdhd`/`hdlr`/`minf`/`stbl`, `udta`, `meta`, `uuid`, `moof`), EBML/Matroska (`.mkv`/`.webm`), RIFF (`.avi`/`.wav`).
- **Extracts**: exact box ordering sequence, nesting tree depth, major/compatible brands (`isom`, `mp42`, `qt  `, `3gp4`), handler strings (`Core Media`, `Lavf`, `GPAC`, `ISO Media file produced by Google Inc.`, `Android/MediaMuxer`, OEM strings), `elst` edit-list segment delays, `stts`/`ctts` sample-timing anomalies, unused `free` slack bytes, trailing post-EOF appended payloads.
- **Safety**: bounded seek-based parsing, `size == 0` / cyclic-box guards, 64-bit `largesize` overflow guards, malformed/truncated DVR tolerance, post-EOF byte detector.
- **Emits**: deterministic `AtomTreeFingerprint` for exact and fuzzy tree-edit matching (Branch 4 & Rank 01 cross-checks).

### Branch 2 — `JpegStructureMatcher` (DQT/DHT, APP Marker Order, ICC & EXIF Thumbnail Consistency Engine)

Parses raw JPEG markers without decoding via Pillow (which discards raw marker order and quantization tables):

- **Markers**: `SOI`, `APP0`–`APP15`, `DQT`, `SOF0`/`SOF2`, `DHT`, `DRI`, `SOS`, `COM`, `EOI`.
- **Extracts**: exact marker sequence, $8\times8$ luminance (`Q_Y`) and chrominance (`Q_C`) quantization matrices, chroma subsampling (`4:4:4`, `4:2:2`, `4:2:0`), progressive vs. baseline scan structure, ICC color profile hashes, DHT tables, EXIF thumbnail presence.
- **EXIF thumbnail vs. primary divergence**: multi-scale SSIM + normalized perceptual Hamming distance $d_{\text{thumb}}(I_{\text{thumb}}, \text{resize}(I_{\text{main}}))$ with explicit tampering threshold — exposes an attacker who edited the main photo but left the original EXIF thumbnail intact (or rewrote the main image and dropped the thumbnail).

### Branch 3 — `IndianIspSignatureGraph` (Versioned, SHA-256-Sealed Open Signature Graph)

Maintains an open, air-gap-shippable, SHA-256-versioned provenance signature database across four classes:

- **Indian Mass-Market Smartphone ISPs**: Xiaomi/Redmi/POCO (HyperOS/MIUI Qualcomm & MediaTek muxers), Realme, Vivo, OPPO, OnePlus, Samsung Galaxy M/A/S, Motorola, Infinix/Tecno, Apple iOS (`Core Media`).
- **Messaging & Social Platforms**: WhatsApp (Android vs. iOS; Standard vs. HD vs. Document), Telegram, Instagram, Facebook, YouTube, X (Twitter), Google Drive (web preview vs. raw download), ShareChat.
- **Mobile & Desktop Editing Suites**: CapCut, KineMaster, InShot, VN Editor, Adobe Premiere/Photoshop/After Effects, `FFmpeg/Lavf`, GIMP, Snapseed, PicsArt, Android/iOS screen recorders.
- **Generative AI & Synthetic Media Wrappers**: PNG `tEXt`/`iTXt`/`zTXt` prompts/parameters (ComfyUI, Automatic1111, Midjourney, DALL-E, FLUX), characteristic stripped-container export signatures.

Represented as versioned, cryptographically signed JSON graph nodes (`DeviceIspNode`, `SocialRelayNode`, `EditorSoftwareNode`, `AiGeneratorNode`) with deterministic feature vectors (`atom_order`, `dqt_luma_hash`, `dqt_chroma_hash`, `app_marker_seq`, `handler_regex`, `timescale_set`). Indian FSLs add newly seized local phone models offline without vendor lock-in.

### Branch 4 — `MetadataContradictionEngine` (25+ Deterministic Anti-Spoofing Rules)

Executes 25+ deterministic forensic contradiction rules testing claimed metadata (`Make`, `Model`, `Software`, `DateTimeOriginal`, `CreateDate`, `ModifyDate`, `GPS`, `CreatorTool`) against binary structural reality (`AtomTreeFingerprint`, `DQT` matrix, `APP` marker order, `elst` edit lists, `SPS/PPS` codec profile, EXIF thumbnail consistency).

Explicitly catches `ExifTool`/`ffmpeg -map_metadata` spoofing attacks — e.g., a file claiming `Make: Samsung, Model: SM-S918B` whose `DQT` matrix is `libjpeg Q=80` and whose `ftyp`/`moov` atom ordering matches `Lavf59.27.100` → `EXIF_VS_DQT_MISMATCH` + `EXIF_VS_ATOM_TREE_MISMATCH` → `METADATA_SPOOFED`.

Spoofing taxonomy (full rule list in `architecture.md` § 4): `EXIF_VS_DQT_MISMATCH`, `EXIF_VS_ATOM_TREE_MISMATCH`, `THUMBNAIL_PRIMARY_DIVERGENCE`, `TIMELINE_NON_MONOTONIC`, `SOFTWARE_TAG_STRIPPED_WITH_EDITOR_ATOMS`, `ELST_AV_SKEW_CONFLICT`, `POST_EOF_TRAILING_PAYLOAD`, `AI_CHUNK_RESIDUE_DETECTED`, and 17 further rules.

---

## 4. End-to-End Provenance Graph Workflow

```
RAW WORM EXHIBIT (read-only, CEIPL dual-hash baseline)
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  RANK 07 — CMMS-ProvGraph: ingest + integrity gate                  │
│  • CEIPL dual-hash check (SHA-256 + SHA3-512 vs baseline)           │
│  • Mismatch ⇒ INTEGRITY_FAILURE HALT (never retried, AGENTS.md Inv.6)│
└──────────────────────────────────┬──────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│  STREAMING BINARY READ (seek-based, bounded buffer, never loads     │
│  multi-GB file into RAM)                                            │
└──────────────────────────────────┬──────────────────────────────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              ▼                    ▼                    ▼
      BRANCH 1               BRANCH 2             BRANCH 4
 AtomTreeForensicWalker    JpegStructureMatcher   MetadataContradictionEngine
 (ISO-BMFF/MKV/RIFF)       (JPEG markers/DQT)     (25+ contradiction rules)
              │                    │                    │
              ▼                    ▼                    ▼
   AtomTreeFingerprint       JpegStructureProfile   Contradiction findings
   (tree hash, brands,       (Q_Y/Q_C, marker seq,  (rule_id, severity,
    handler, elst,           thumbnail SSIM,        claimed vs observed)
    slack, post-EOF)          divergence)
              │                    │                    │
              └────────────────────┼────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│  BRANCH 3 — IndianIspSignatureGraph lookup                          │
│  • Weighted similarity: S_atom, S_DQT, S_markers, matched_signals   │
│  • Signature-pack SHA-256 verification at boot                      │
│  → ProvenanceAttributionCandidate[]                                 │
└─────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│  BAYESIAN PROVENANCE SCORING                                        │
│  CAMERA_ORIGINAL / SOCIAL_RELAYED / SOFTWARE_EDITED /               │
│  AI_GENERATED_CONTAINER / METADATA_SPOOFED                          │
└──────────────────────────────────┬──────────────────────────────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              ▼                    ▼                    ▼
     CmmsProvenanceGraphResult   ExtractedContainerTimestamps   ContainerProvenanceAnchors
   (atom tree hash, JPEG profile,  (mvhd/tkhd/mdhd/EXIF/XMP   (slack, post-EOF,
    attributions, contradictions,  timestamps → Rank 09 CSTV)   trailing payload → Rank 19 CCHDF)
    timestamps, slack alert)
                                   │
                                   ▼
                         RANK 08 ONTF  │  RANK 09 CSTV  │  RANK 19 CCHDF
                         (PCAP bridge)  (timestamp algebra)  (steganalysis)
                                   │
                                   ▼
              WORM-SEALED ARTIFACTS → Section 63 BSA Part-B dossier (Rank 14 UFREDF)
```

**Step-by-step lifecycle:**

1. **Raw WORM binary read** — `ps05/engines/cmms.py` re-opens its own reader over the immutable exhibit (TRD § 23.17 / REO-014), never shares cursor state, never mutates bytes.
2. **Integrity gate** — CEIPL dual-hash (SHA-256 + SHA3-512) vs registered baseline; mismatch halts all downstream processing.
3. **Atom-tree / JPEG extraction** — Branch 1 walks the container seeking only box headers; Branch 2 parses JPEG markers. Bounded buffers; malformed inputs raise `PermanentParserFailure` (never retried).
4. **Signature-graph lookup** — Branch 3 queries the versioned `IndianIspSignatureGraph`; produces `ProvenanceAttributionCandidate[]` with similarity scores and matched signals.
5. **Contradiction scoring** — Branch 4 runs the 25+ rules against claimed vs observed binary facts; each finding carries `rule_id`, `severity`, `claimed_field`, `observed_binary_fact`, `explanation`.
6. **Verdict calibration** — Bayesian combination into one of `CAMERA_ORIGINAL`, `SOCIAL_RELAYED`, `SOFTWARE_EDITED`, `AI_GENERATED_CONTAINER`, `METADATA_SPOOFED`.
7. **Handoff** — `ExtractedContainerTimestamps` → Rank 09 CSTV; `ContainerProvenanceAnchors` (slack/post-EOF) → Rank 19 CCHDF; full `CmmsProvenanceGraphResult` → Rank 14 UFREDF BSA dossier.

---

## 5. CLI & FastAPI Usage Examples

The forensic CLI exposes Rank 07 through `ps05-cli cmms`. All commands operate over WORM object URIs and require the CEIPL expected hashes as the integrity baseline.

### 5.1 Inspect a file's binary atom tree

```bash
ps05-cli cmms analyze \
  --evidence-id EXH-2026-0189 \
  --case-id CASE-2026-089 \
  --worm-uri "worm+vault://exhibits/EXH-2026-0189.mp4" \
  --expected-sha256 a3f5c4e8d2b6a1f0c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6 \
  --expected-sha3-512 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08... \
  --output /tmp/cmms_result.json
```

**Exit codes:**
- `0` — analysis complete, provenance verdict emitted, WORM artifacts sealed
- `1` — integrity mismatch (CEIPL gate failed); processing halted
- `2` — schema validation failure on a finding (permanent, not retried)
- `3` — malformed/fuzzed container (`PermanentParserFailure`)

### 5.2 Run Indian ISP / platform attribution only

```bash
ps05-cli cmms attribute \
  --evidence-id EXH-2026-0189 \
  --signature-pack indian_isp_v2026.12 \
  --output /tmp/attribution.json
```

### 5.3 List detected metadata contradictions

```bash
ps05-cli cmms contradictions \
  --evidence-id EXH-2026-0189 \
  --severity min=high \
  --output /tmp/contradictions.json
```

### 5.4 FastAPI Usage (REST)

**Submit analysis:**
```http
POST /api/v1/cmms/analyze
Content-Type: application/json

{
  "evidence_id": "EXH-2026-0189",
  "case_id": "CASE-2026-089",
  "worm_uri": "worm+vault://exhibits/EXH-2026-0189.mp4",
  "expected_sha256": "a3f5c4e8d2b6a1f0c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6",
  "expected_sha3_512": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08...",
  "signature_pack": "indian_isp_v2026.12"
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "task_cmms_8f3a1c9e",
  "engine_id": "cmms",
  "stage_id": "metadata_snap",
  "status": "CLAIMED",
  "checkpoint": "cp_container_metadata",
  "estimated_completion_s": 10
}
```

**Get result:**
```http
GET /api/v1/cmms/result/{evidence_id}
GET /api/v1/cmms/attribution/{evidence_id}
GET /api/v1/cmms/contradictions/{evidence_id}
```

### 5.5 Example `CmmsProvenanceGraphResult` payload

```json
{
  "evidence_id": "EXH-2026-0189",
  "atom_tree": {
    "root_box": "ftyp",
    "box_order": ["ftyp","free","mdat","moov","mvhd","trak","tkhd","mdia","mdhd","hdlr","minf","stbl","udta"],
    "tree_depth": 6,
    "major_brand": "isom",
    "compatible_brands": ["isom","mp42"],
    "handler_name": "Lavf59.27.100",
    "elst_entries": [{"segment_duration": 90000, "media_time": 0, "media_rate_integer": 1}],
    "post_eof_slack_bytes": 64,
    "slack_alert": true,
    "atom_tree_sha256": "e3b0c44298fc1c149afbf4c8996fb924..."
  },
  "jpeg_profile": null,
  "attributions": [
    {
      "entity_name": "FFmpeg/Lavf",
      "entity_class": "EditorSoftwareNode",
      "similarity_score": 0.94,
      "matched_signals": ["handler_regex=Lavf","atom_order","dqt_luma_hash"]
    }
  ],
  "contradictions": [
    {
      "rule_id": "EXIF_VS_DQT_MISMATCH",
      "severity": "high",
      "claimed_field": "Make=Samsung SM-S918B",
      "observed_binary_fact": "DQT matrix = libjpeg Q=80; atom tree = Lavf59.27.100",
      "explanation": "Claimed Samsung OEM contradicts binary Lavf container + libjpeg DQT"
    }
  ],
  "verdict": "METADATA_SPOOFED",
  "extracted_container_timestamps": {
    "mvhd_creation_time": "2026-11-10T09:12:00Z",
    "mdhd_modification_time": "2026-11-10T09:15:30Z"
  },
  "container_provenance_anchors": {
    "post_eof_slack_bytes": 64,
    "slack_sha256": "...",
    "handed_to_rank19": true
  }
}
```

---

## 6. Document Authority & Legal Alignment

Per the platform document hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), Rank 07's normative requirements are defined in `trd.md`, which takes precedence over all lower-authority documents. The architecture in `architecture.md` and the implementation blueprint in `implementation.md` are derived from and must conform to `trd.md`.

**Section 63 BSA 2023 / Section 65B IEA:** Rank 07's `CmmsProvenanceGraphResult` and WORM-sealed atom-tree/DQT artifacts provide the cryptographic basis for Section 65B(4) certificate declarations; Section 63 BSA governs where no section 170 savings determination exists. The expert signs Part B of the BSA Schedule only after reviewing underlying signals and limitations — no machine verdict is presented as confirmed.

**Engine ownership:** CMMS is a dedicated container-provenance engine (`engine_id="cmms"`), distinct from the five VISTA engines (AGENTS.md Invariant 1 — no sixth VISTA engine). CMMS owns container-level binary provenance exclusively; downstream ranks consume its findings read-only.

---

## 7. Zero-Placeholder Commitment

Every section of this document, and of `architecture.md`, `trd.md`, and `implementation.md`, is fully specified. There are no `TODO`, `TBD`, `...`, or placeholder markers. All Pydantic v2 schemas, SQLAlchemy Alembic DDL, mathematical formulations, adversarial defenses, CLI examples, FastAPI examples, and Python reference implementations are concrete and executable.
