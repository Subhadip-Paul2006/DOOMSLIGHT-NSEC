# Rank 17 — Two-Stage Perceptual Hash & PDQ Triage Admission: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Triage-PDQ-Admission — Wave 3 bulk-seizure intake
**Rank:** 17 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Canonical Package:** `ps05/engines/triage.py`, `ps05/core/admission.py`, `ps05/engines/models/pdq_dedup_mih.py`, `ps05/engines/models/stage1_risk_scorer.py`, `ps05/engines/registry.py`

---

## 1. Formal Technical Requirements & Invariants (REQ-R17-001 .. REQ-R17-030)

| ID | Requirement | Invariant / Threshold |
|---|---|---|
| REQ-R17-001 | Stage-1 per-exhibit latency ceiling on CPU-only worker | ≤ 50 ms p95 per exhibit (BLAKE3 + PDQ + MIH + risk scoring), measured on Tier A 8-core CPU |
| REQ-R17-002 | Exact content hash per exhibit | `BLAKE3` digest computed before any perceptual hashing; identical digests ⇒ exact duplicate, sibling inherits parent verdict |
| REQ-R17-003 | PDQ perceptual hash: 256-bit, DCT-based | luminance → 2× Jarosz downsample to 64×64 → 2D-DCT top-left 16×16 AC coefficients → median threshold → 256 bits |
| REQ-R17-004 | PDQ quality score `Q_PDQ` range | `Q_PDQ ∈ [0, 100]`, gradient quality from DCT energy retention × contrast |
| REQ-R17-005 | Dihedral symmetry enumeration | 8 orientations per image (identity, 90°/180°/270° rotations, horizontal/vertical flips, two composed flips) — near-duplicate match if any symmetry pair within `tau` |
| REQ-R17-006 | PDQ near-duplicate threshold `tau` | `tau = 31` Hamming distance (normalized `≤ 0.121` of 256 bits); configurable per deployment, frozen at build time |
| REQ-R17-007 | Multi-Index Hamming index bucketing | partition each 256-bit PDQ into 32 disjoint 8-bit chunks; 16 chunks of 16 bits also supported; pigeonhole bound |
| REQ-R17-008 | MIH exact recall guarantee | any two hashes within `d_H ≤ 31` share at least one identical 8-bit chunk ⇒ 100% exact recall within Hamming radius `r = 31` |
| REQ-R17-009 | MIH lookup latency | sub-2 ms p99 per exhibit at 100,000 exhibits (in-memory + mirrored SQLite) |
| REQ-R17-010 | Cluster master election | per cluster, master = argmax(resolution × bitrate − Rank 01 social-hop weight); Stage-2 GPU runs on master only |
| REQ-R17-011 | Zero-drop deduplication | every sibling keeps its own `input_artifact_hash` link to the Rank 01 WORM-sealed original; no exhibit is ever deleted or overwritten |
| REQ-R17-012 | Video keyframe PDQ sampling | keyframes at every PTS discontinuity + uniform 1 s intervals (capped 60/hour); `≥ 70%` of aligned keyframe pairs within `tau` ⇒ near-duplicate video |
| REQ-R17-013 | Audio energy-envelope fingerprint | 100 ms frames at 16 kHz mono Float32 → log-scale → 64-bin downsample → median threshold → 64-bit hash + `Q_audio` |
| REQ-R17-014 | Stage-1 risk scorer latency ceiling | `Stage1RiskPreScorer` ≤ 15 ms deterministic, zero GPU |
| REQ-R17-015 | Icon/tile noise prune condition | `width < 96 or height < 96 or Q_PDQ < 15` ⇒ `ASSET_NOISE_PRUNED`, GPU skipped, audited |
| REQ-R17-016 | Composite triage priority score | `Π(x) = w_swap·I[hash_swap] + w_chat·S_chat + w_meta·S_container + w_freq·S_DCT_anom − w_noise·I[icon_cache]` |
| REQ-R17-017 | Priority score default weights | `w_swap = 5.0`, `w_chat = 1.5`, `w_meta = 1.0`, `w_freq = 0.8`, `w_noise = 4.0` (frozen at build time, configurable) |
| REQ-R17-018 | Score range for each term | `I[·] ∈ {0, 1}`; `S_chat, S_container, S_DCT_anom ∈ [0, 1]` |
| REQ-R17-019 | Four admission tiers | `P0_CRITICAL`, `P1_HIGH_RISK`, `P2_STANDARD`, `P3_DEFERRED_LOW_VALUE` |
| REQ-R17-020 | Tier mapping from `Π(x)` | `Π ≥ 4.5` → P0; `2.0 ≤ Π < 4.5` → P1; `0.5 ≤ Π < 2.0` → P2; `Π < 0.5` → P3 |
| REQ-R17-021 | Hard P0 override | `hash_swap_detected_flag == True` forces `P0_CRITICAL` regardless of `Π(x)`; audited write-once override record |
| REQ-R17-022 | P0 dispatch SLA | `P0_CRITICAL` admitted to Stage-2 GPU within 5 s of triage completion, even under backpressure (`CRITICAL_P0_RESERVE`) |
| REQ-R17-023 | VRAM backpressure watermark | `HIGH_WATERMARK_PAUSE_P2_P3`: pause `P2`/`P3` pops when free GPU VRAM `M_free < tier_vram_threshold`; `P0`/`P1` continue |
| REQ-R17-024 | P0 reserve lane | `CRITICAL_P0_RESERVE`: ≥ 1 GPU slot reserved for `P0` even in `P2_P3_PAUSED` state |
| REQ-R17-025 | Examiner tier override | write-once audited record `{exhibit_id, from_tier, to_tier, reason, operator, audited_utc}`; overrides cannot be revoked, only superseded |
| REQ-R17-026 | Zero outbound network during triage | 100% offline Stage-1: stdlib + `numpy` + `scipy` + `pydantic` only; no `socket`/`urllib`/`requests`/`subprocess`/`os.system` |
| REQ-R17-027 | Seizure-dir path confinement | every `relative_path` resolved under seizure-dir root; `..` or escape ⇒ `PathTraversalError`, exhibit quarantined |
| REQ-R17-028 | Deterministic re-run parity | identical exhibit, same hardware, fixed seeds ⇒ identical tier/score; max abs diff ≤ 1e-5 across re-runs |
| REQ-R17-029 | BSA/IEA attribution narrative | every batch emits `bsa_attribution_narrative` citing exhibits reduced, cluster count, GPU hours saved, P0 SLA met, custody preserved |
| REQ-R17-030 | Offline pytest suite | `tests/unit/test_rank17_triage_pdq_admission.py` exits 0 with no network; covers PDQ invariance, MIH recall, master election, backpressure, prune, override |

---

## 2. Cryptographic & Reproducibility Formulations

### 2.1 PDQ DCT perceptual hash

For an image exhibit `I`:

```
Y = 0.299·R + 0.587·G + 0.114·B                      # luminance
Y_64 = JaroszDownsample2×(Y, target = 64×64)          # anti-aliased separable box filter
C = DCT2(Y_64)                                        # 2D DCT-II
A = C[1:17, 1:17]                                     # top-left 16×16 AC coefficients (drop DC)
m = median(A)                                         # scalar median over 255 AC values
PDQ_i = 1 if A_i ≥ m else 0,  i = 1..256             # 256-bit perceptual hash
Q_PDQ = Σ(|A_i|) / Σ(|C|) × contrast(I) × 100        # ∈ [0, 100]
```

Symmetry variants: for each of the 8 dihedral transforms `T_k`, `PDQ_k = PDQ(T_k(I))`. Two exhibits match iff `∃ (a, b) : d_H(PDQ_a, PDQ_b) ≤ tau`, where `d_H` is Hamming distance and default `tau = 31`.

For video: `PDQ_seq = [(pts_j, PDQ(keyframe_j))]` over sampled keyframes; match iff `≥ 70%` of temporally aligned pairs satisfy `d_H ≤ tau`.

For audio: 100 ms frames at 16 kHz → log energy → 64-bin downsample → median → 64-bit hash + `Q_audio ∈ [0, 100]`.

### 2.2 Multi-Index Hamming index pigeonhole bound

Partition 256-bit PDQ into `c = 32` chunks of 8 bits: `PDQ = (C_1, ..., C_32)`. For two hashes `p, q` with `d_H(p, q) ≤ 31`: at most 31 bit positions differ, spread across 32 chunks, so at least one chunk is bitwise identical: `∃ j : C_j(p) == C_j(q)`. Therefore lookup `candidates = ∪_{j=1..32} bucket(C_j(q))` followed by exact `d_H` verification has **100% recall** for `d_H ≤ 31`, and the candidate set is pruned to exhibits sharing a chunk — sub-2 ms at 100k exhibits.

### 2.3 Composite triage priority score

```
Π(x) = w_swap·I[hash_swap(x)]
     + w_chat·S_chat(x)
     + w_meta·S_container(x)
     + w_freq·S_DCT_anom(x)
     − w_noise·I[icon_cache(x)]
```

with defaults `w_swap = 5.0`, `w_chat = 1.5`, `w_meta = 1.0`, `w_freq = 0.8`, `w_noise = 4.0`, and:

- `S_chat(x) = min(forwarded_score / 10, 1.0)`
- `S_container(x) = 1.0` if `ShadowAttack` (`%%EOF` > 1) or editor muxer tag (`Lavf`/`CapCut`/`KineMaster`/`ILovePDF`) present; else `0.2` per recognized tag capped at 1.0
- `S_DCT_anom(x) = 1.0` if high-frequency DCT energy ratio > 0.35 or JPEG QF variance > 12 across 8×8 blocks; else scaled linearly
- `I[icon_cache(x)] = 1` iff `width < 96 or height < 96 or Q_PDQ < 15`

Tier mapping: `Π ≥ 4.5` → P0; `2.0 ≤ Π < 4.5` → P1; `0.5 ≤ Π < 2.0` → P2; `Π < 0.5` → P3. Hard override: `hash_swap_detected_flag` ⇒ P0 regardless.

### 2.4 Backpressure utility

Per worker node state is a function of free GPU VRAM `M_free` and queue depth `Q`:

```
U(M_free, Q) = NOMINAL                              if M_free ≥ HIGH_WATERMARK + hysteresis
             = P2_P3_PAUSED                         if M_free < HIGH_WATERMARK
```

`P0`/`P1` admissions are never gated by `U`; `CRITICAL_P0_RESERVE` guarantees ≥ 1 slot for `P0` in `P2_P3_PAUSED`. State transitions logged to `admission_priority_logs`.

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models inherit `pydantic.BaseModel` with `ConfigDict(frozen=True, str_strip_whitespace=True)`.

```python
class PdqSymmetryHash(BaseModel):
    model_config = ConfigDict(frozen=True)
    symmetry: Literal["id", "rot90", "rot180", "rot270", "hflip", "vflip", "hflip_rot90", "vflip_rot90"]
    pdq_hex_256: str  # pattern ^[0-9a-f]{64}$


class PdqFingerprint(BaseModel):
    model_config = ConfigDict(frozen=True)
    exhibit_id: str
    pdq_symmetries: list[PdqSymmetryHash]       # exactly 8 entries
    q_pdq: float                                 # ge 0, le 100
    blake3_hex: str                              # pattern ^[0-9a-f]{64}$
    width: int                                   # ge 0
    height: int                                  # ge 0
    mime_type: str
    pdq_sequence: list[dict] | None = None       # video: [{pts_ms, pdq_hex_256}]
    q_audio: float | None = None                 # audio only
    audio_hash_64: str | None = None


class DeduplicationClusterRecord(BaseModel):
    model_config = ConfigDict(frozen=True)
    cluster_id: str
    master_exhibit_id: str
    member_exhibit_ids: list[str]
    dedup_type: Literal["EXACT_BLAKE3", "NEAR_PDQ", "AUDIO_ENVELOPE"]
    max_hamming_distance: int                    # 0..256
    compute_saved_ratio: float                   # ge 0, le 1
    master_selection: Literal["highest_resolution_bitrate_lowest_hops"]
    members: list[PdqFingerprint]


class Stage1RiskScore(BaseModel):
    model_config = ConfigDict(frozen=True)
    exhibit_id: str
    s_container: float                           # ge 0, le 1
    s_hashswap: int                              # 0 or 1
    s_dct_anom: float                            # ge 0, le 1
    s_chat: float                                # ge 0, le 1
    icon_cache: int                              # 0 or 1
    pi_score: float
    priority_tier: Literal["P0_CRITICAL", "P1_HIGH_RISK", "P2_STANDARD", "P3_DEFERRED_LOW_VALUE"]
    risk_reasons: list[str]                      # e.g. ["WHATSAPP_MEDIA_HASH_SWAP_DETECTED", "editor_container_Lavf"]
    dedup_action: Literal["DISPATCH_STAGE2_GPU", "LINK_TO_CLUSTER_MASTER", "PRUNE_CACHE_ASSET"]
    inherits_verdict_from: str | None
    latency_ms: float                            # ge 0, le 15


class AdmissionRequest(BaseModel):
    model_config = ConfigDict(frozen=True)
    task_id: str
    case_id: str
    user_id: str
    engine_id: str                               # canonical engine id from registry
    workload_class: Literal["gpu_forensic", "cpu_forensic"]
    priority: int                                # 0 = highest
    required_vram_bytes: int                     # ge 0
    is_critical: bool = False
    hash_swap_detected: bool = False
    server_receipt_utc_ns: int                   # ge 0


class AdmissionDecision(BaseModel):
    model_config = ConfigDict(frozen=True)
    task_id: str
    tier: Literal["P0_CRITICAL", "P1_HIGH_RISK", "P2_STANDARD", "P3_DEFERRED_LOW_VALUE"]
    admitted: bool
    backpressure_state: Literal["NOMINAL", "P2_P3_PAUSED"]
    p0_reserved_slots_remaining: int             # ge 0
    dispatch_eta_s: float | None                 # None if admitted immediately


class TierOverrideRecord(BaseModel):
    model_config = ConfigDict(frozen=True)
    exhibit_id: str
    from_tier: Literal["P0_CRITICAL", "P1_HIGH_RISK", "P2_STANDARD", "P3_DEFERRED_LOW_VALUE"]
    to_tier: Literal["P0_CRITICAL", "P1_HIGH_RISK", "P2_STANDARD", "P3_DEFERRED_LOW_VALUE"]
    reason: str
    operator: str
    audited_utc: str                             # ISO 8601 UTC
    superseded_by: str | None = None             # later override record id


class AdmissionSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)
    active_gpu_vram_mb: int                      # ge 0
    queue_depth: int                             # ge 0
    p0_admitted: int                             # ge 0
    p1_admitted: int                             # ge 0
    p2_throttled: int                            # ge 0
    p3_deferred: int                             # ge 0
    backpressure_state: Literal["NOMINAL", "P2_P3_PAUSED"]
    p0_reserved_slots: int                       # ge 0


class BatchTriageResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    case_id: str
    evidence_id: str
    triage_engine_id: Literal["triage_pdq_admission_v1"]
    total_exhibits: int                          # ge 0
    unique_clusters: int                         # ge 0
    exact_duplicate_siblings: int                # ge 0
    near_duplicate_derivatives: int              # ge 0
    gpu_dispatch_count: int                      # ge 0
    gpu_hours_saved_estimate: float              # ge 0
    stage1_latency_p95_ms: float                 # ge 0
    p0_admitted_count: int                       # ge 0
    p2_throttled_count: int                      # ge 0
    clusters: list[DeduplicationClusterRecord]
    pruned_cache_assets: int                     # ge 0
    admission_snapshot: AdmissionSnapshot
    bsa_attribution_narrative: str
    custody_uri: str                             # worm://vault/cases/{case_id}/evidence/{evidence_id}#sha256:{hex} URI
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Appended to `ps05/db/models.py` (no existing columns modified). Migration: `alembic revision --autogenerate -m "rank_17_triage_pdq_admission"` then `alembic upgrade head`.

```python
from sqlalchemy.dialects import postgresql
from sqlalchemy import BigInteger, Column, ForeignKey, String, Text, Float, Integer, Boolean, Enum
import uuid


class DeduplicationCluster(Base):
    __tablename__ = "deduplication_clusters"
    cluster_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(String, nullable=False, index=True)
    evidence_id = Column(String, nullable=False, index=True)
    master_exhibit_id = Column(String, nullable=False, index=True)
    dedup_type = Column(String, nullable=False)   # "EXACT_BLAKE3" | "NEAR_PDQ" | "AUDIO_ENVELOPE"
    max_hamming_distance = Column(Integer, nullable=False)
    compute_saved_ratio = Column(Float, nullable=False)
    master_selection = Column(String, nullable=False)
    created_at_utc = Column(String, nullable=False)


class ClusterMember(Base):
    __tablename__ = "cluster_members"
    member_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cluster_id = Column(postgresql.UUID(as_uuid=True), ForeignKey("deduplication_clusters.cluster_id"), nullable=False, index=True)
    exhibit_id = Column(String, nullable=False, index=True)
    relative_path = Column(String, nullable=False)
    mime_type = Column(String, nullable=False)
    blake3_hex = Column(String(64), nullable=False)
    pdq_hex_256 = Column(String(64), nullable=False)
    pdq_quality = Column(Integer, nullable=False)   # 0..100
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    dedup_action = Column(String, nullable=False)   # "DISPATCH_STAGE2_GPU" | "LINK_TO_CLUSTER_MASTER" | "PRUNE_CACHE_ASSET"
    inherits_verdict_from = Column(String, nullable=True)
    priority_tier = Column(String, nullable=True)   # P0..P3 for dispatched members
    pi_score = Column(Float, nullable=True)
    custody_uri = Column(String, nullable=False)    # worm://vault/cases/{case_id}/evidence/{evidence_id}#sha256:{64-hex}
    created_at_utc = Column(String, nullable=False)


class AdmissionPriorityLog(Base):
    __tablename__ = "admission_priority_logs"
    log_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(String, nullable=False, index=True)
    exhibit_id = Column(String, nullable=False, index=True)
    tier = Column(String, nullable=False)           # P0_CRITICAL | P1_HIGH_RISK | P2_STANDARD | P3_DEFERRED_LOW_VALUE
    pi_score = Column(Float, nullable=False)
    hash_swap_detected = Column(Boolean, nullable=False, default=False)
    admitted = Column(Boolean, nullable=False)
    backpressure_state = Column(String, nullable=False)   # "NOMINAL" | "P2_P3_PAUSED"
    dispatch_eta_s = Column(Float, nullable=True)
    operator = Column(String, nullable=True)        # examiner if override, else "system"
    override_recorded = Column(Boolean, nullable=False, default=False)
    created_at_utc = Column(String, nullable=False)


class TierOverride(Base):
    __tablename__ = "tier_overrides"
    override_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(String, nullable=False, index=True)
    exhibit_id = Column(String, nullable=False, index=True)
    from_tier = Column(String, nullable=False)
    to_tier = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    operator = Column(String, nullable=False)
    audited_utc = Column(String, nullable=False)
    superseded_by = Column(String, nullable=True, index=True)


class BsaAttributionRecord(Base):
    __tablename__ = "bsa_attribution_records"
    record_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(String, nullable=False, index=True)
    evidence_id = Column(String, nullable=False, index=True)
    total_exhibits = Column(BigInteger, nullable=False)
    unique_clusters = Column(BigInteger, nullable=False)
    gpu_dispatch_count = Column(BigInteger, nullable=False)
    gpu_hours_saved_estimate = Column(Float, nullable=False)
    p0_admitted_count = Column(BigInteger, nullable=False)
    stage1_latency_p95_ms = Column(Float, nullable=False)
    bsa_attribution_narrative = Column(Text, nullable=False)
    custody_uri = Column(String, nullable=False)
    created_at_utc = Column(String, nullable=False)
```

All new tables carry `uuid` primary keys and `created_at`/`updated_at` per the platform convention in `ps05/db/models.py`.

---

## 5. Supply-Chain & Threat Model Defenses

| Threat | Defense | Requirement |
|---|---|---|
| Priority-queue flood starving GPU | Per-source rate fairness on `sender_jid`/`chat_jid`; `CRITICAL_P0_RESERVE` caps concurrent P0; excess P0 demoted to P1 with audit entry | REQ-R17-022, REQ-R17-024 |
| PDQ collision evasion (crafted near-duplicate) | 8 dihedral symmetries + BLAKE3 exact-hash tiebreak; isolated pixel-delta anomaly forces independent Stage-2 review regardless of PDQ match | REQ-R17-005, REQ-R17-006 |
| Hash-swap flag spoofing | `hash_swap_detected_flag` attested by Rank 12 (`db_recorded_sha256` vs `actual_file_sha256`); Rank 17 consumes, never recomputes | REQ-R17-021 |
| DLQ starvation under backpressure | Per-source weighted fair queuing; `StaleTaskReaper` reclaims expired leases | REQ-R17-023, REQ-R17-024 |
| Path traversal in seizure-dir walk | `relative_path` resolved under root; `..`/escape → `PathTraversalError`, quarantined | REQ-R17-027 |
| Nondeterministic scoring across workers | Fixed seeds; numpy/scipy only; no wall-clock in scoring; re-run parity ≤ 1e-5 | REQ-R17-028 |
| Silent exhibit drop by dedup | Zero-drop invariant: every sibling keeps `input_artifact_hash` + own custody URI | REQ-R17-011 |
| Network egress from triage worker | Zero socket/urllib/requests/subprocess; CPU-only numpy/scipy | REQ-R17-026 |

---

## 6. Traceability Matrix

| REQ-R17 | Implemented in | Verified by |
|---|---|---|
| 001–004 | `FastPerceptualDeduplicator` (`ps05/engines/models/pdq_dedup_mih.py`) | PDQ pipeline + Q_PDQ tests |
| 005–006 | Dihedral symmetry enumeration + `tau` | symmetry invariance + near-duplicate threshold tests |
| 007–009 | `MultiIndexHammingIndex` | 32×8-bit buckets, recall bound, sub-2 ms lookup tests |
| 010–011 | `ClusterMasterElector` + zero-drop custody | master election + sibling custody linkage tests |
| 012–013 | Video keyframe + audio envelope PDQ | video/audio fingerprint tests |
| 014–015 | `Stage1RiskPreScorer` (`ps05/engines/models/stage1_risk_scorer.py`) | ≤15 ms + icon prune threshold tests |
| 016–020 | `Π(x)` + tier mapping (`ps05/core/admission.py`) | score/tier boundary tests |
| 021–025 | `AdmissionPriorityRouter` + overrides | P0 SLA + backpressure + examiner override tests |
| 026 | Zero-network Stage-1 | import/offline execution tests |
| 027 | Seizure-dir walk confinement | path-traversal quarantine tests |
| 028 | Deterministic seeds | re-run parity ≤ 1e-5 tests |
| 029 | `bsa_attribution_narrative` emission | batch result narrative test |
| 030 | `tests/unit/test_rank17_triage_pdq_admission.py` | full suite exit 0, no network |

*End of trd.md.*
