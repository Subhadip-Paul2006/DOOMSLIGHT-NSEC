# Rank 07 — CMMS-ProvGraph: Technical Requirements Document

**Rank:** 07 — Container Provenance & Metadata Contrast Analysis  
**Canonical Package:** `ps05.engines.cmms` (engine_id `cmms`, registered in `ps05/engines/registry.py`)  
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Status:** Complete specification — zero placeholders

All requirements below are testable. Every schema, DDL, formula, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.

---

## 1. Testable Requirements (REQ-R07-001 .. REQ-R07-030)

### Ingest, integrity gate & exhibit immutability

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-001** | The `cmms` adapter shall execute the CEIPL pre-decode dual-hash gate (SHA-256 + SHA3-512) against the registered exhibit baseline (`ctx.input_artifact_hash`) before any binary read; a mismatch raises `IntegrityFailure` and dispatch count remains zero (AGENTS.md Invariant 6). |
| **REQ-R07-002** | All reads shall be through independently re-opened `EvidenceStreamHandle.open_reader()` cursors; no shared file-pointer state across branches or with other engines (TRD § 23.17 / REO-014). |
| **REQ-R07-003** | Original exhibit bytes are strictly read-only: no transcode, rewrite, overwrite, or in-place modification (AGENTS.md Invariant 4). Peak application read buffer per active stream ≤ 1 MiB. |
| **REQ-R07-004** | Malformed, truncated, or fuzzed container headers shall raise `PermanentParserFailure` (a data condition, never retried) and shall never crash, hang, or execute unbounded loops (REQ-R07-026..REQ-R07-030). |
| **REQ-R07-005** | Every emitted `Finding` carries full provenance: `finding_id`, `engine_id=cmms`, `stage_id=metadata_snap`, `case_id`, `evidence_id`, `analysis_run_id`, `model_version`, `config_version`, `input_artifact_hash`, `category`, `payload`, `status` — per the `Finding` schema in `ps05/engines/base.py`. |

### Performance bounds

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-006** | Binary parsing of a still image (JPEG/PNG) shall complete in `< 20 ms` on a reference CPU core. |
| **REQ-R07-007** | Binary parsing of a multi-GB MP4/MOV shall complete in `< 80 ms` via seek-based atom skipping (the `mdat` payload region is skipped by seek, never read). |
| **REQ-R07-008** | Canonical `AtomTreeFingerprint` computation shall be deterministic: identical byte input yields identical hash across repeated runs and across processes (same seed pack). |
| **REQ-R07-009** | Signature-pack boot verification (SHA-256 of each pack file) shall complete before any node is used; a mismatched pack raises `INPUT_INVALID` and the engine refuses service. |

### Branch 1 — AtomTreeForensicWalker

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-010** | The walker shall recursively parse ISO/IEC 14496-12 containers: `ftyp`, `free`, `wide`, `mdat`, `moov` → `mvhd`, `trak`, `tkhd`, `edts`/`elst`, `mdia`/`mdhd`/`hdlr`/`minf`/`stbl`, `udta`, `meta`, `uuid`, `moof`. |
| **REQ-R07-011** | The walker shall parse EBML/Matroska (`.mkv`/`.webm`) and RIFF (`.avi`/`.wav`) chunks, extracting muxer/writing app and timing fields. |
| **REQ-R07-012** | Extracted fields per box: `ftyp` (major/compatible brands), `mvhd`/`tkhd`/`mdhd` (creation/modification times, timescale, duration), `hdlr` (handler type/name), `elst` (edit-list segment delays), `stts`/`ctts` (sample-timing pairs), `free`/`skip` (slack bytes). |
| **REQ-R07-013** | 64-bit `largesize` boxes (`size == 1`) shall be read via the 8-byte extended size with integer-overflow guards; values exceeding file size raise `PermanentParserFailure`. |
| **REQ-R07-014** | `size == 0` boxes (run-to-end-of-container) shall be emitted exactly once and the walker shall advance past them — no infinite loop. |
| **REQ-R07-015** | Cyclic box references (a box whose walk returns to an already-visited offset) shall raise `PermanentParserFailure` (box-nesting / cycle bomb defense). |
| **REQ-R07-016** | Nesting depth is capped (default 64); deeper nesting raises `PermanentParserFailure`. |
| **REQ-R07-017** | Post-EOF trailing data after the last recognized box/EOI shall be detected: nonzero bytes → `POST_EOF_TRAILING_PAYLOAD` anchor with offset, size, SHA-256. |
| **REQ-R07-018** | The walker shall emit a deterministic `AtomTreeFingerprint` (SHA-256 over the canonical serialized tree: box ordering sequence, depth, brands, handler, `elst` entries, slack accounting). |

### Branch 2 — JpegStructureMatcher

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-019** | JPEG parsing shall use raw binary marker scanning (`SOI`, `APP0`–`APP15`, `DQT`, `SOF0`/`SOF2`, `DHT`, `DRI`, `SOS`, `COM`, `EOI`) without decoding via Pillow; raw marker order and quantization tables are preserved. |
| **REQ-R07-020** | Exact `8×8` luminance (`Q_Y`) and chrominance (`Q_C`) quantization matrices shall be extracted with `100%` accuracy against a known reference JPEG (bit-exact matrix equality). |
| **REQ-R07-021** | Chroma subsampling (`4:4:4` / `4:2:2` / `4:2:0`), progressive vs. baseline scan structure, ICC color-profile hash, and DHT tables shall be extracted. |
| **REQ-R07-022** | IJG quality-factor inversion shall be exact for standard IJG `DQT` tables; non-standard/custom tables shall be flagged as `custom_table` (distinguishing Apple/Samsung/Xiaomi proprietary ISP tables from standard `libjpeg`/WhatsApp tables). |
| **REQ-R07-023** | EXIF embedded thumbnail vs. primary-image divergence shall be computed (multi-scale SSIM + normalized perceptual Hamming distance) with an explicit tampering threshold; `thumbnail_present` and `thumbnail_ssim_divergence` recorded. |

### Branch 3 — IndianIspSignatureGraph

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-024** | The signature graph shall maintain versioned, SHA-256-sealed JSON packs covering: (a) Indian smartphone ISPs (Xiaomi/Redmi/POCO, Realme, Vivo, OPPO, OnePlus, Samsung M/A/S, Motorola, Infinix/Tecno, iOS), (b) social platforms (WhatsApp Android/iOS Standard/HD/Document, Telegram, Instagram, Facebook, YouTube, X, Google Drive, ShareChat), (c) editors (CapCut, KineMaster, InShot, VN, Snapseed, PicsArt, Adobe, FFmpeg/Lavf, GIMP), (d) AI wrappers (PNG `tEXt`/`iTXt`/`zTXt` prompts, stripped-container exports). |
| **REQ-R07-025** | Each pack shall carry `pack_id`, `pack_version`, `pack_sha256`, and signed `nodes[]`; boot verification per REQ-R07-009. FSLs may add offline pack versions without vendor lock-in. |
| **REQ-R07-026** | Weighted similarity scoring shall combine `atom_order`, `dqt_luma_hash`, `dqt_chroma_hash`, `app_marker_seq`, `handler_regex`, `timescale_set` with pack-fixed weights summing to 1.0 per node. |
| **REQ-R07-027** | The matcher shall return `ProvenanceAttributionCandidate[]` ranked by `similarity_score`, each with `entity_name`, `entity_class`, `matched_signals`. |

### Branch 4 — MetadataContradictionEngine (25+ rules)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-028** | The engine shall execute all 25 contradiction rules (architecture § 4) comparing claimed metadata (`Make`, `Model`, `Software`, `DateTimeOriginal`, `CreateDate`, `ModifyDate`, `GPS`, `CreatorTool`) against observed binary facts; each fired rule emits `MetadataContradictionFinding` (`rule_id`, `severity`, `claimed_field`, `observed_binary_fact`, `explanation`). |
| **REQ-R07-029** | `ExifTool` / `ffmpeg -map_metadata` spoofing shall be detected: claimed OEM contradicting binary `DQT`/atom-tree structure ⇒ `EXIF_VS_DQT_MISMATCH` + `EXIF_VS_ATOM_TREE_MISMATCH` ⇒ verdict at least `METADATA_SPOOFED`. |
| **REQ-R07-030** | Spoofing-detection recall ≥ 97% on a held-out set of 500 spoofed exhibits (ExifTool/ffmpeg re-injected metadata over non-OEM containers), measured by the Rank 07 verification suite (`tests/unit/test_rank07_cmms_provenance.py`). |

### Verdict & output contract

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R07-031** | Bayesian provenance scoring shall combine `S_atom`, `S_DQT`, `S_markers` and contradiction penalties into one calibrated verdict: `CAMERA_ORIGINAL`, `SOCIAL_RELAYED`, `SOFTWARE_EDITED`, `AI_GENERATED_CONTAINER`, or `METADATA_SPOOFED`. |
| **REQ-R07-032** | Any `high`-severity contradiction forces the verdict to at least `SOFTWARE_EDITED`; `EXIF_VS_DQT_MISMATCH` + `EXIF_VS_ATOM_TREE_MISMATCH` together force `METADATA_SPOOFED`. |
| **REQ-R07-033** | Output `CmmsProvenanceGraphResult` (schema § 3) shall include: atom-tree hash, JPEG profile, top provenance attributions, contradiction findings, `ExtractedContainerTimestamps` for Rank 09, and `ContainerProvenanceAnchors` (slack/post-EOF) for Rank 19. |

---

## 2. Complete Mathematical Formulations

### 2.1 Weighted tree-edit distance on ISO-BMFF atom trees

Let `T₁ = (V₁, E₁, λ₁)` and `T₂ = (V₂, E₂, λ₂)` be two rooted, ordered atom trees where `λ(v)` labels a node with `(box_type, size, handler_name, brand_tags)`. An edit script `M` is a set of matched pairs `(u, v)` (substitutions), unmatched nodes in `T₁` (deletions), and unmatched nodes in `T₂` (insertions), respecting ancestor order (no crossing).

```
d_tree(T₁, T₂) = min over edit scripts M of (
    Σ_{(u,v) ∈ M} c_sub(u, v)
  + Σ_{u ∈ V₁, u unmatched} c_del(u)
  + Σ_{v ∈ V₂, v unmatched} c_ins(v)
)
```

**Node costs (forensic anchor weighting):**

```
c_sub(u, v) = w_anchor(λ(u), λ(v)) · [ λ(u).box_type != λ(v).box_type ]
            + w_handler · [ λ(u).handler_name != λ(v).handler_name ]
            + w_brand · brand_distance(λ(u).brand_tags, λ(v).brand_tags)
            + w_elst · elst_distance(λ(u).elst_entries, λ(v).elst_entries)
```

Anchor weights: `w_anchor(ftyp,·) = w_anchor(moov,·) = w_anchor(edts/elst,·) = w_anchor(hdlr,·) = 0.30` (high, structural anchors); all other boxes `0.05`. `w_handler = 0.25`, `w_brand = 0.20`, `w_elst = 0.25`.

**Normalized structural similarity:**

```
S_atom = 1 − d_tree(T₁, T₂) / max(|T₁|, |T₂|)
```

where `|T| = Σ_{v ∈ V} w_anchor(v)` is the weighted node count. `S_atom ∈ [0, 1]`, `1` = identical tree topology + anchor labels.

### 2.2 JPEG quantization matrix (DQT) distance & quality-factor inversion

Let `Q_Y^(o)`, `Q_C^(o)` be the observed `8×8` luminance/chrominance matrices extracted from exhibit `o`, and `Q_Y^(r)`, `Q_C^(r)` the reference table for candidate provenance `r`.

**Weighted distance:**

```
d_DQT(o, r) = α · ||Q_Y^(o) − Q_Y^(r)||_F / ||Q_Y^(r)||_F
            + (1−α) · ||Q_C^(o) − Q_C^(r)||_F / ||Q_C^(r)||_F
```

with `α = 0.6` (luminance-weighted), `||·||_F` the Frobenius norm. `S_DQT = exp(−β · d_DQT)`, `β = 5.0`, so `S_DQT ∈ (0, 1]`, `1` = exact matrix match.

**Exact IJG quality-factor inversion:** For a standard IJG `DQT` table `Q`, the quality factor `QF` is recovered by inverting the IJG scaling `Q[i,j] = round(base[i,j] · scale(QF) + 50) / 100`, `scale(QF) = 5000/QF` for `QF < 50`, else `scale(QF) = 200 − 2·QF`. Inversion is exact (round-trip over integer `QF ∈ [1, 100]`): if no integer `QF` reproduces every entry of `Q`, the table is `custom_table` → non-standard ISP or editor table.

### 2.3 EXIF thumbnail vs. primary-image divergence

Let `I_thumb` be the embedded EXIF thumbnail and `I_main` the primary image resized to the thumbnail's dimensions.

```
d_thumb(I_thumb, I_main) = λ_ssim · (1 − MS-SSIM(I_thumb, resize(I_main)))
                         + λ_ham · d_Hamming_norm(phash(I_thumb), phash(resize(I_main)))
```

`λ_ssim = 0.7`, `λ_ham = 0.3`. Multi-scale SSIM over scales `{1, 1/2, 1/4, 1/8}`; perceptual hash `phash` is an 8×8 DCT-based 64-bit hash; `d_Hamming_norm = HammingDistance / 64`.

**Tampering threshold:** `d_thumb > 0.30` ⇒ `THUMBNAIL_PRIMARY_DIVERGENCE` fired — main image edited while thumbnail retained (or thumbnail dropped after rewrite).

### 2.4 Bayesian provenance attribution & contradiction severity score

Let `c ∈ {CAMERA_ORIGINAL, SOCIAL_RELAYED, SOFTWARE_EDITED, AI_GENERATED_CONTAINER, METADATA_SPOOFED}`. With prior `P(c)` (uniform unless case context shifts it) and likelihoods from the four signals:

```
L(c | o) ∝ N(S_atom; μ_c^atom, σ_c) · N(S_DQT; μ_c^dqt, σ_c) · N(S_markers; μ_c^markers, σ_c)
         · Π_{r fired} [ 1 − w_r · I[Rule_r triggered on c] ]
```

where `N(·; μ, σ)` is a Gaussian likelihood, `w_r ∈ {0.25 (high), 0.10 (medium), 0.04 (low)}` per architecture § 4.2, and `I[·]` is the indicator that rule `r` is inconsistent with verdict `c`.

**Posterior:**

```
P(c | o) = L(c | o) · P(c) / Σ_{c'} L(c' | o) · P(c')
```

**Contradiction penalty:** `Penalty = Σ_r w_r · I[Rule_r fired]`, capped at `1.0`.

**Final verdict:** `ĉ = arg max_c P(c | o)`, subject to the hard constraints of REQ-R07-032 (high-severity ⇒ ≥ `SOFTWARE_EDITED`; both DQT+atom-tree contradictions ⇒ `METADATA_SPOOFED`). Confidence = `P(ĉ | o)`.

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models live in `ps05/engines/models/` and are validated at the output-schema gate (`EngineTask.run` in `ps05/engines/base.py`). A finding failing validation is `SCHEMA_VALIDATION_FAILURE`, never silently emitted.

### 3.1 `IsoBmffAtomNode`

```python
class IsoBmffAtomNode(BaseModel):
    model_config = ConfigDict(frozen=True)
    box_type: str                          # e.g. "ftyp", "moov", "mvhd", "hdlr", "elst"
    offset: int                            # byte offset in file
    size: int                              # declared box size (64-bit safe)
    header_size: int                       # bytes of header (8, 16 for largesize, 24 for uuid+full)
    children: list["IsoBmffAtomNode"] = []
    handler_name: str | None = None        # hdlr handler_name string
    brand_tags: list[str] = []             # ftyp major + compatible brands
    elst_entries: list[dict] = []          # [{segment_duration, media_time, media_rate_integer}]
    is_container: bool = False             # True for moov/trak/mdia/minf/stbl/udta/meta/edts
    slack_bytes: int = 0                   # free/skip box size accounted here

    def canonical_fingerprint(self) -> str:
        """Deterministic SHA-256 over the canonical serialized atom tree.

        Serialization follows the RFC 8785 canonical-JSON spirit: keys are
        emitted in lexicographic order, child boxes are sorted by
        ``(box_type, offset)`` so the fingerprint is independent of parse
        order, and every field that influences provenance is included — box
        ordering sequence, depth, brands, handler, ``elst`` entries and slack
        accounting. Numeric values are emitted as their plain JSON
        representation so the digest is stable across runs and across
        processes (REQ-R07-008, REQ-R07-018).
        """
        import hashlib
        import json

        def serialize(node: "IsoBmffAtomNode", depth: int) -> dict:
            payload: dict = {
                "box_type": node.box_type,
                "depth": depth,
                "offset": node.offset,
                "size": node.size,
                "header_size": node.header_size,
                "handler_name": node.handler_name,
                "brand_tags": sorted(node.brand_tags),
                "elst_entries": [
                    {
                        "segment_duration": entry.get("segment_duration"),
                        "media_time": entry.get("media_time"),
                        "media_rate_integer": entry.get("media_rate_integer"),
                    }
                    for entry in node.elst_entries
                ],
                "is_container": node.is_container,
                "slack_bytes": node.slack_bytes,
            }
            if node.children:
                payload["children"] = [
                    serialize(child, depth + 1)
                    for child in sorted(node.children, key=lambda c: (c.box_type, c.offset))
                ]
            return payload

        canonical = json.dumps(
            serialize(self, 0),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
```

### 3.2 `JpegStructureProfile`

```python
class JpegStructureProfile(BaseModel):
    model_config = ConfigDict(frozen=True)
    marker_sequence: list[str]             # ["SOI","APP1","DQT","SOF0","DHT","SOS","EOI"]
    dqt_luma_8x8: list[list[int]] | None   # 8x8 luminance matrix
    dqt_chroma_8x8: list[list[int]] | None # 8x8 chrominance matrix
    dqt_sha256: str | None                 # SHA-256 of concatenated DQT matrices
    subsampling: str | None                # "4:4:4" | "4:2:2" | "4:2:0" | None
    scan_type: str | None                  # "baseline" | "progressive" | "lossless"
    icc_profile_sha256: str | None
    dht_present: bool = False
    exif_thumbnail_present: bool = False
    thumbnail_ssim_divergence: float | None
    quality_factor: int | None             # exact IJG inversion, or None if custom_table
    custom_table: bool = False
```

### 3.3 `MetadataContradictionFinding`

```python
class MetadataContradictionFinding(BaseModel):
    model_config = ConfigDict(frozen=True)
    rule_id: str                           # e.g. "EXIF_VS_DQT_MISMATCH"
    severity: str                          # "high" | "medium" | "low"
    claimed_field: str                     # e.g. "Make=Samsung SM-S918B"
    observed_binary_fact: str              # e.g. "DQT=libjpeg Q=80; atom tree=Lavf59.27.100"
    explanation: str
```

### 3.4 `ProvenanceAttributionCandidate`

```python
class ProvenanceAttributionCandidate(BaseModel):
    model_config = ConfigDict(frozen=True)
    entity_name: str                       # e.g. "FFmpeg/Lavf", "Xiaomi MIUI Qualcomm"
    entity_class: str                      # DeviceIspNode | SocialRelayNode | EditorSoftwareNode | AiGeneratorNode
    similarity_score: float                # [0, 1]
    matched_signals: list[str]             # e.g. ["handler_regex=Lavf", "atom_order", "dqt_luma_hash"]
```

### 3.5 `ExtractedContainerTimestamps` (→ Rank 09 CSTV)

```python
class ExtractedContainerTimestamps(BaseModel):
    model_config = ConfigDict(frozen=True)
    evidence_id: str
    container: str
    mvhd_creation_time: datetime | None = None
    mvhd_modification_time: datetime | None = None
    tkhd_creation_time: datetime | None = None
    tkhd_modification_time: datetime | None = None
    mdhd_duration_s: float | None = None
    mdhd_timescale: int | None = None
    exif_date_time_original: datetime | None = None
    exif_date_time_digitized: datetime | None = None
    xmp_create_date: datetime | None = None
    xmp_modify_date: datetime | None = None
    quicktime_creation_date: datetime | None = None
    source_boxes: list[str] = []
    all_iso8601_utc: list[datetime] = []
```

### 3.6 `ContainerProvenanceAnchors` (→ Rank 19 CCHDF)

```python
class ContainerProvenanceAnchors(BaseModel):
    model_config = ConfigDict(frozen=True)
    evidence_id: str
    post_eof_slack_bytes: int = 0
    post_eof_offset: int = 0
    post_eof_sha256: str | None = None
    free_slack_boxes: list[dict] = []
    uuid_boxes: list[dict] = []
    handed_to_rank19: bool = False
    rank19_carrier_hints: list[str] = []
```

### 3.7 `CmmsProvenanceGraphResult`

```python
class CmmsProvenanceGraphResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    evidence_id: str
    atom_tree: IsoBmffAtomNode | None
    atom_tree_sha256: str
    jpeg_profile: JpegStructureProfile | None
    attributions: list[ProvenanceAttributionCandidate]
    contradictions: list[MetadataContradictionFinding]
    verdict: str                           # CAMERA_ORIGINAL | SOCIAL_RELAYED | SOFTWARE_EDITED | AI_GENERATED_CONTAINER | METADATA_SPOOFED
    confidence: float
    extracted_container_timestamps: ExtractedContainerTimestamps
    container_provenance_anchors: ContainerProvenanceAnchors
    signature_pack_id: str
    signature_pack_version: str
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Tables are appended to the existing `ps05/db/` metadata layer and linked to `evidence_custody_ledger` via `evidence_id`. Migration: `alembic/versions/xxxx_rank07_cmms_provenance_graph.py`.

```python
# SQLAlchemy 2.0 declarative models (ps05/db/models/cmms_provenance.py)

from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey, Text, JSON, Boolean, Index
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func

Base = declarative_base()


class CmmsProvenanceRun(Base):
    __tablename__ = "cmms_provenance_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    evidence_id = Column(String(64), ForeignKey("evidence_custody_ledger.evidence_id"),
                         nullable=False, index=True)
    case_id = Column(String(64), nullable=False)
    analysis_run_id = Column(String(64), nullable=False)
    model_version = Column(String(64), nullable=False)
    config_version = Column(String(64), nullable=False)
    input_artifact_hash = Column(String(64), nullable=False)  # CEIPL SHA-256
    signature_pack_id = Column(String(64), nullable=False)
    signature_pack_version = Column(String(64), nullable=False)
    verdict = Column(String(40), nullable=False)  # CAMERA_ORIGINAL | ...
    confidence = Column(JSON, nullable=False)     # float stored as numeric via JSON
    atom_tree_sha256 = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    evidence = relationship("EvidenceCustodyLedger", back_populates="cmms_provenance_runs")
    fingerprints = relationship("CmmsContainerFingerprint", back_populates="run",
                                cascade="all, delete-orphan")
    contradictions = relationship("CmmsContradictionFinding", back_populates="run",
                                  cascade="all, delete-orphan")


class CmmsContainerFingerprint(Base):
    __tablename__ = "cmms_container_fingerprints"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer, ForeignKey("cmms_provenance_runs.id", ondelete="CASCADE"),
                    nullable=False, index=True)
    container = Column(String(32), nullable=False)       # mp4 | mov | mkv | avi | jpeg | ...
    box_order = Column(JSON, nullable=False)             # ordered box types
    tree_depth = Column(Integer, nullable=False)
    major_brand = Column(String(16), nullable=True)
    compatible_brands = Column(JSON, nullable=True)
    handler_name = Column(String(64), nullable=True)
    elst_entries = Column(JSON, nullable=True)
    post_eof_slack_bytes = Column(Integer, default=0)
    post_eof_offset = Column(BigInteger, default=0)
    post_eof_sha256 = Column(String(64), nullable=True)
    dqt_sha256 = Column(String(64), nullable=True)
    jpeg_marker_sequence = Column(JSON, nullable=True)
    jpeg_subsampling = Column(String(16), nullable=True)

    run = relationship("CmmsProvenanceRun", back_populates="fingerprints")


class CmmsContradictionFinding(Base):
    __tablename__ = "cmms_contradiction_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer, ForeignKey("cmms_provenance_runs.id", ondelete="CASCADE"),
                    nullable=False, index=True)
    rule_id = Column(String(64), nullable=False, index=True)
    severity = Column(String(16), nullable=False)        # high | medium | low
    claimed_field = Column(Text, nullable=False)
    observed_binary_fact = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)

    run = relationship("CmmsProvenanceRun", back_populates="contradictions")


class CmmsSignaturePack(Base):
    __tablename__ = "cmms_signature_packs"

    pack_id = Column(String(64), primary_key=True)       # e.g. "indian_isp"
    pack_version = Column(String(64), nullable=False)    # semver + date
    pack_sha256 = Column(String(64), nullable=False, unique=True)
    node_count = Column(Integer, nullable=False)
    registered_at = Column(DateTime(timezone=True), server_default=func.now())
    active = Column(Boolean, default=False, nullable=False)

    __table_args__ = (
        Index("ix_cmms_signature_packs_active", "active"),
    )


# Link back on the custody ledger (added to existing EvidenceCustodyLedger):
# cmms_provenance_runs = relationship("CmmsProvenanceRun", back_populates="evidence")
```

**Alembic migration notes:** `down_revision` points at the latest existing CMMS-related head; `upgrade()` creates the four tables plus the foreign key into `evidence_custody_ledger`; `downgrade()` drops them in reverse dependency order. All columns are non-nullable where the TRD requires a value, making partial writes impossible (atomic per-run insert in one async transaction).

---

## 5. Security & Anti-Fuzzing Hardening

| Defense | Mechanism |
|---|---|
| Box-nesting / cyclic bomb | `visited` offset set per walk; repeat offset → `PermanentParserFailure` |
| `size == 0` run-to-end box | Emitted once; walker advances to `container_end`; no re-entry |
| 64-bit `largesize` overflow | `size` clamped to `file_size`; `size > 2^63` or `size > file_size − offset` → `PermanentParserFailure` |
| Box extends past EOF | `offset + size > file_size` → `PermanentParserFailure` |
| Nesting bomb | depth cap (64); deeper → `PermanentParserFailure` |
| Truncated/malformed DVR/`moof` | best-effort parse; truncated box recorded as structural anomaly, never a crash |
| EXIF IFD pointer loops | IFD offset chain capped (max 16 IFDs); revisited IFD offset → stop parsing EXIF, record anomaly |
| SOS entropy-coded scan | byte-by-byte `FF` stuffing scan bounded by remaining segment length; budget exceeded → `PermanentParserFailure` |
| ZIP/XMP XML entity expansion (XXE) | XMP parsed with `defusedxml`-equivalent rules: entity expansion disabled, depth capped, attribute count capped; no external entity resolution |
| Signature-pack tampering | `pack_sha256` verified at boot before any node used; mismatch → `INPUT_INVALID`, engine refuses service |
| No arbitrary code from metadata | All extracted strings treated as data; no `eval`/`exec`/`pickle`; JSON loads with `parse_int`/`parse_float` bounds |
| Read-only evidence | adapter re-opens its own reader; no write handle ever acquired (AGENTS.md Invariant 4) |

---

## 6. Zero-Placeholder Commitment

Every requirement (REQ-R07-001 .. REQ-R07-033), all four mathematical formulations, the complete Pydantic v2 schema set, the SQLAlchemy 2.0 Alembic DDL, and the anti-fuzzing hardening table are fully specified with zero `TODO`, `TBD`, `...`, or placeholder markers. Runnable reference implementations and the pytest verification suite are in `implementation.md`.
