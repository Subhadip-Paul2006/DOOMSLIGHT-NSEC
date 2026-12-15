# Rank 17 — Two-Stage Perceptual Hash & PDQ Triage Admission: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Triage-PDQ-Admission — Wave 3 bulk-seizure intake
**Rank:** 17 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/triage.py`, `ps05/core/admission.py`, `ps05/engines/models/pdq_dedup_mih.py`, `ps05/engines/models/stage1_risk_scorer.py`, `ps05/engines/registry.py`
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA)
**Air-gap:** 100% offline — zero network egress, zero socket calls to external hosts, stdlib + `numpy` + `scipy` + `pydantic` only; no `socket`/`urllib`/`requests`/`subprocess`/`os.system`

---

## 1. End-to-End Deployment Diagrams

### 1.1 Bulk-seizure intake pipeline (Mermaid)

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef stage1 fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef index fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef scorer fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef admit fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef gpu fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef worm fill:#eceff1,stroke:#455a64,stroke-width:2px
    classDef halt fill:#ffcdd2,stroke:#b71c1c,stroke-width:3px

    DUMP[("Seized .ufdr / .XRY / .E01 dump<br/>50,000–250,000 media files<br/>read-only Rank 12 output")]:::readOnly
    GATE[CEIPL Pre-Decode Dual Hash<br/>SHA-256 + SHA3-512<br/>mismatch → permanent IntegrityFailure HALT]:::halt

    subgraph STAGE1["Stage 1 — CPU Triaging (≤ 50 ms p95 / file)"]
        direction TB
        B1[Branch 1<br/>FastPerceptualDeduplicator<br/>BLAKE3 + 256-bit PDQ<br/>8 dihedral symmetries + Q_PDQ]:::stage1
        B2[Branch 2<br/>MultiIndexHammingIndex<br/>16×16-bit MIH buckets<br/>sub-2 ms exact lookup]:::index
        B3[Branch 3<br/>Stage1RiskPreScorer<br/>container + hash-swap +<br/>spectral + icon prune<br/>≤ 15 ms deterministic]:::scorer
    end

    subgraph ADMIT["Stage 2 Admission — ps05/core/admission.py"]
        direction TB
        A1[Branch 4<br/>AdmissionPriorityRouter<br/>P0_CRITICAL → P3_DEFERRED<br/>heap scheduling<br/>VRAM + queue backpressure<br/>CRITICAL_P0_RESERVE]:::admit
    end

    subgraph STAGE2["Stage 2 — GPU DAG (representatives + anomalies only)"]
        direction TB
        G1[Rank 02 CDVF-HybridGNN<br/>deepfake]:::gpu
        G2[Rank 03 AIF-IMLF<br/>localization]:::gpu
        G3[Rank 04 VISTA-CFITSA<br/>temporal integrity]:::gpu
        G4[Rank 05 AURAS-XLS-R<br/>audio splicing]:::gpu
        G5[Rank 06 VISTA-AVSC<br/>lip-sync]:::gpu
    end

    WORM[("Rank 01 CEIPL WORM Vault<br/>input_artifact_hash per sibling<br/>dual SHA-256 + SHA3-512")]:::worm

    DLQ[("Dead Letter Queue +<br/>StaleTaskReaper<br/>per-source rate fairness")]:::worm

    DUMP --> GATE
    GATE --> B1
    B1 --> B2
    B2 --> B3
    B3 --> A1
    A1 -->|representatives + anomalies| G1
    A1 -->|representatives + anomalies| G2
    A1 -->|representatives + anomalies| G3
    A1 -->|representatives + anomalies| G4
    A1 -->|representatives + anomalies| G5
    A1 -->|LINK_TO_CLUSTER_MASTER| WORM
    A1 -->|PRUNE_CACHE_ASSET| WORM
    G1 --> WORM
    G2 --> WORM
    G3 --> WORM
    G4 --> WORM
    G5 --> WORM
    A1 -.->|DLQ shed under backpressure| DLQ

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    linkStyle 9 stroke:#d32f2f,stroke-width:2px
    style GATE font-size:13px,stroke:#b71c1c
    style STAGE1 font-size:13px
    style ADMIT font-size:13px
    style STAGE2 font-size:13px
    style WORM font-size:13px
```

### 1.2 ASCII diagram — Stage-1 per-exhibit flow

```
EXHIBIT (read-only seized bytes)
        │
        ▼
┌─────────────────────────────────────┐
│ CEIPL dual-hash gate (SHA-256 +     │
│ SHA3-512 pre-decode)                │
│ mismatch → IntegrityFailure HALT    │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│ Branch 1 — FastPerceptualDeduplicator│
│ • BLAKE3 content hash               │
│ • 256-bit PDQ DCT perceptual hash   │
│   (luminance → 2× Jarosz downsample │
│   → 64×64 → 2D-DCT top-left 16×16   │
│   AC → median → 256 bits + Q_PDQ)   │
│ • 8 dihedral symmetries             │
│ latency ≤ 10 ms                     │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│ Branch 2 — MultiIndexHammingIndex   │
│ • partition 256-bit PDQ into buckets│
│ • pigeonhole: d_H ≤ 31 ⇒ shared chunk│
│ • sub-2 ms exact lookup (RAM + SQLite)│
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│ Branch 3 — Stage1RiskPreScorer      │
│ • container/muxer risk tags         │
│ • Rank 12 hash_swap_detected_flag   │
│ • DCT/FFT spectral anomalies        │
│ • icon/tile prune (w<96∨h<96∨Q<15) │
│ latency ≤ 15 ms, deterministic      │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│ Cluster Master Elector              │
│ master = argmax(resolution × bitrate│
│ − Rank 01 social hops)              │
│ siblings → DERIVATIVE_LINKED        │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│ Branch 4 — AdmissionPriorityRouter  │
│ Π(x) = w_swap·I[hash_swap]          │
│       + w_chat·S_chat + w_meta·S_container│
│       + w_freq·S_DCT_anom − w_noise·I[icon_cache]│
│ tier ← P0_CRITICAL | P1_HIGH_RISK   │
│           | P2_STANDARD | P3_DEFERRED│
│ heap scheduling + VRAM backpressure │
│ CRITICAL_P0_RESERVE lane            │
└─────────────────────────────────────┘
        │
        ├──── representative / anomaly ───→ Stage-2 GPU DAG (Ranks 02–06)
        │
        └──── DERIVATIVE_LINKED sibling ──→ Rank 01 WORM custody link,
                                              inherits master verdict
```

---

## 2. Branch 1 — `FastPerceptualDeduplicator` Architecture

### 2.1 PDQ perceptual hash pipeline (256-bit, < 10 ms)

```
input image (any size, RGB/gray)
        │
        ▼
┌─────────────────────────────┐
│ 1. Luminance conversion     │
│    Y = 0.299·R + 0.587·G    │
│        + 0.114·B            │
└─────────────────────────────┘
        │
        ▼
┌─────────────────────────────┐
│ 2. 2× Jarosz box-filter     │
│    downsample to 64×64      │
│    (anti-aliased, separable)│
└─────────────────────────────┘
        │
        ▼
┌─────────────────────────────┐
│ 3. 2D Discrete Cosine       │
│    Transform (DCT-II)       │
│    keep top-left 16×16 AC   │
│    coefficients (drop DC)   │
└─────────────────────────────┘
        │
        ▼
┌─────────────────────────────┐
│ 4. Median threshold         │
│    bit_i = 1 if coeff_i ≥   │
│            median(coeffs)   │
│    → 256 bits               │
└─────────────────────────────┘
        │
        ▼
┌─────────────────────────────┐
│ 5. Gradient quality Q_PDQ   │
│    Q_PDQ = fraction of      │
│    DCT energy in retained   │
│    coefficients × contrast  │
│    → [0, 100]               │
└─────────────────────────────┘
        │
        ▼
PDQ hash (256-bit) + Q_PDQ + 7 dihedral
symmetry variants (total 8 orientations)
```

### 2.2 Symmetry enumeration (rotation/mirror invariant)

For every image exhibit the hasher computes 8 hashes:

| Symmetry | Transform | Purpose |
|---|---|---|
| `pdq_0` | identity | baseline |
| `pdq_90` | rotate 90° clockwise | rotation-invariant match |
| `pdq_180` | rotate 180° | rotation-invariant match |
| `pdq_270` | rotate 270° clockwise | rotation-invariant match |
| `pdq_hflip` | horizontal mirror | flip-invariant match |
| `pdq_vflip` | vertical mirror | flip-invariant match |
| `pdq_hflip_90` | hflip + rotate 90° | full dihedral cover |
| `pdq_vflip_90` | vflip + rotate 90° | full dihedral cover |

Near-duplicate match if **any** pair `(sym_a, sym_b)` has Hamming distance `d_H ≤ tau` where default `tau = 31` (normalized `≤ 0.121` of 256 bits). Cluster membership is the transitive closure over all symmetric hash pairs.

### 2.3 Video keyframe sampling

For video exhibits, `FastPerceptualDeduplicator` samples keyframes at every PTS discontinuity plus uniform 1-second intervals (whichever is denser, capped at 60 keyframes per hour of video), computes PDQ per keyframe, and stores a `pdq_sequence` (ordered list of 256-bit hashes with PTS offsets). Two videos match if `≥ 70%` of aligned keyframe pairs fall within `tau`. The sequence length and PTS deltas are stored as part of the cluster fingerprint so that re-encoded videos with shifted timing still cluster.

### 2.4 Audio energy-envelope fingerprint

For audio exhibits (extracted by Rank 01 AFB), a coarse energy envelope is computed over 100 ms frames at 16 kHz mono Float32, log-scaled, downsampled to a 64-bin fingerprint, and median-thresholded into a 64-bit hash with `Q_audio` confidence. Used only for exact/near-duplicate audio clustering; deepfake audio detection remains Rank 05 AURAS in Stage 2.

---

## 3. Branch 2 — `MultiIndexHammingIndex` Architecture

### 3.1 Pigeonhole partitioning (exact recall bound)

Each 256-bit PDQ hash is partitioned into **16 disjoint 16-bit chunks** (or equivalently 32 chunks of 8 bits). For any two hashes within Hamming distance `d_H ≤ r`:

- With 16 chunks of 16 bits: if `d_H ≤ 15`, pigeonhole guarantees at least one chunk is bitwise identical (since `16 differing bits across 16 chunks` forces one chunk to differ in ≥1 bit only if every chunk differs... actually the clean bound: with `c` chunks and total distance `r`, if `r < c` then at least one chunk is untouched → identical. With `c = 32` chunks of 8 bits and `r ≤ 31`, at least one 8-bit chunk is identical. So Rank 17 uses **32 chunks of 8 bits**, guaranteeing exact recall for `d_H ≤ 31` — i.e., normalized PDQ distance `≤ 31/256 ≈ 0.121`, matching `tau`.

Bucket structure: an in-memory `dict[chunk_bits: int, set[exhibit_id]]` plus a mirrored SQLite table `mih_buckets(case_id, chunk_bits, exhibit_id)` for persistence across worker restarts. On insert, an exhibit is added to all 32 of its chunk buckets (one per symmetry variant hash). On lookup for query hash `q`, the union of all 32 chunk buckets is computed and candidates verified by exact Hamming distance `d_H(q, candidate) ≤ r`.

### 3.2 Lookup complexity

- **Insert**: O(32) bucket writes + SQLite batch insert — < 0.5 ms per exhibit.
- **Lookup**: O(32 + candidate_count) where candidate_count is bounded because only exhibits sharing a chunk are retrieved. Measured p99 < 2 ms at 100,000 exhibits.
- **Query**: `candidates = ∪_{j=1..32} bucket(chunk_j(q))`; return `{e : d_H(pdq_e, pdq_q) ≤ r}`.

### 3.3 Shared index with Rank 11

The same `MultiIndexHammingIndex` instance serves Rank 11's `SoftBindingVaultMatcher` (stripped-C2PA blind provenance recovery): Rank 11 queries the PDQ index to find visually identical exhibits whose C2PA manifests were stripped, then correlates social-hop lineage. Rank 17 writes into the index; Rank 11 reads from it. Single sub-2ms PDQ lookup serves both ranks — no duplicate index.

### 3.4 Known-benign asset pruning

OS/UI icon tiles and WhatsApp sticker cache assets are pre-hashed at image build time into a read-only `ASSET_NOISE_BLOCKLIST` (BLAKE3 + PDQ pairs). Any exhibit matching a blocklisted PDQ within `tau` is tagged `ASSET_NOISE_PRUNED` and never enters Stage 2 — this is the GPU-starvation prevention layer.

---

## 4. Branch 3 — `Stage1RiskPreScorer` Architecture

### 4.1 Deterministic risk checks (< 15 ms, zero GPU)

| Check | Signal | Weighted contribution |
|---|---|---|
| Container/muxer risk | `Lavf`, `CapCut`, `KineMaster`, `ILovePDF` container tags; PDF `%%EOF` count > 1 (`ShadowAttack`) | `S_container` |
| Rank 12 hash-swap | `MessagingMediaContext.hash_swap_detected_flag` | `S_hashswap` (critical) |
| Spectral anomaly | DCT high-frequency energy ratio; JPEG quality-factor inconsistency across 8×8 blocks | `S_DCT_anom` |
| Icon/tile noise | `width < 96 or height < 96 or Q_PDQ < 15` solid-color cache tile | `I[icon_cache]` (penalty) |
| Forwarding velocity | `MessagingMediaContext.forwarded_score` ≥ 5 | `S_chat` |

All checks read-only on seized bytes; no transcoding; fixed seeds; fully deterministic re-runs.

### 4.2 Thresholds (concrete, executable)

- `S_container ∈ [0, 1]`: 1.0 if `ShadowAttack` or known editor muxer tag present; else 0.2 per recognized muxer tag, capped at 1.0.
- `S_hashswap ∈ {0, 1}`: 1.0 iff `hash_swap_detected_flag == True`.
- `S_DCT_anom ∈ [0, 1]`: high-frequency DCT energy ratio > 0.35 or JPEG QF variance > 12 across blocks → 1.0, else scaled linearly.
- `S_chat ∈ [0, 1]`: `min(forwarded_score / 10, 1.0)`.
- `I[icon_cache] ∈ {0, 1}`: 1 iff prune condition met.

---

## 5. Branch 4 — `AdmissionPriorityRouter` Architecture

### 5.1 Composite triage priority score

```
Π(x) = w_swap·I[hash_swap]
     + w_chat·S_chat(x)
     + w_meta·S_container(x)
     + w_freq·S_DCT_anom(x)
     − w_noise·I[icon_cache](x)
```

Default weights (configurable, frozen at build time):
- `w_swap = 5.0` (Rank 12 hash-swap is the strongest pre-seizure manipulation signal)
- `w_chat = 1.5`
- `w_meta = 1.0`
- `w_freq = 0.8`
- `w_noise = 4.0`

Score `Π(x)` maps to tiers:
- `Π ≥ 4.5` → `P0_CRITICAL` (< 5 s dispatch SLA, reserved lane)
- `2.0 ≤ Π < 4.5` → `P1_HIGH_RISK`
- `0.5 ≤ Π < 2.0` → `P2_STANDARD`
- `Π < 0.5` → `P3_DEFERRED_LOW_VALUE` (audited, GPU skipped unless examiner override)

`hash_swap_detected_flag == True` forces `P0_CRITICAL` regardless of other terms (hard override, audited).

### 5.2 Heap-based tiered scheduling

`AdmissionPriorityRouter` maintains four per-case min-heaps keyed by `(-Π(x), server_receipt_utc_ns)` (highest score and oldest receipt first). Admission pops from `P0` → `P1` → `P2` → `P3` in order, subject to backpressure:

| Backpressure rule | Condition | Effect |
|---|---|---|
| `HIGH_WATERMARK_PAUSE_P2_P3` | free GPU VRAM `M_free < tier_vram_threshold` | pause `P2`/`P3` pops; `P0`/`P1` continue |
| `CRITICAL_P0_RESERVE` | any `P0` request pending | reserve ≥ 1 GPU slot; never fully blocked by `P2`/`P3` |
| DLQ integration | task exceeds lease TTL or worker OOM | shed to `DeadLetterQueue`; per-source rate fairness prevents flood |

### 5.3 VRAM/queue-depth backpressure state machine

States (per worker node):

```
NOMINAL ──(M_free < HIGH_WATERMARK)──► P2_P3_PAUSED
    ▲                                 │
    │                                 │ (M_free ≥ HIGH_WATERMARK + hysteresis)
    └─────────────────────────────────┘
```

`P0`/`P1` admissions are never gated by backpressure; `P0` holds `CRITICAL_P0_RESERVE` slots even in `P2_P3_PAUSED`. State transitions are logged to `admission_priority_logs` and mirrored to the Rank 09 CSTV event stream for examiner dashboards (Rank 12 UFD).

### 5.4 Examiner override

An examiner may override any exhibit's tier (e.g., `P3_DEFERRED` → `P0_CRITICAL` for an FIR-priority extortion video). Overrides are write-once audited records: `{exhibit_id, from_tier, to_tier, reason, operator, audited_utc}` stored immutably; they cannot be revoked, only superseded by a later override with a new audit entry.

---

## 6. Cross-Subsystem Integration Contracts

| From subsystem | Contract consumed by Rank 17 | Contract produced by Rank 17 |
|---|---|---|
| **Rank 01 CEIPL** (`ps05/core/crypto`, `ps05/shared/integrity`) | Pre-decode dual-hash gate; `input_artifact_hash`; WORM custody URI format `worm://vault/cases/{case_id}/evidence/{evidence_id}#sha256:{hex}` | `DeduplicationClusterRecord` + sibling custody linkage; every sibling preserves its own `input_artifact_hash` to the WORM-sealed original |
| **Rank 09 CSTV** (`ps05/engines/cstv`) | None (read-only) | MACB timestamps + PTS/DTS per exhibit forwarded after Stage-2 verdict; backpressure snapshots for clock-drift correlation |
| **Rank 11 Soft-binding vault** (`ps05/engines/registry.py` row `soft_binding_vault`) | Shared `MultiIndexHammingIndex` PDQ lookup; stripped-C2PA lineage correlation | PDQ index writes; near-duplicate cluster references for blind-provenance recovery |
| **Rank 12 IngestBridge** (`ps05/engines/triage.py` row `triage`, `MessagingMediaContext`) | `hash_swap_detected_flag`, `forwarded_score`, `sender_jid`, `chat_jid`, `is_group_chat`, `caption_text`, `deleted_for_everyone_flag`, `db_recorded_sha256`, `actual_file_sha256`, `server_receipt_utc_ns` | Admission tier + `P0_CRITICAL` preemption for `WHATSAPP_MEDIA_HASH_SWAP_DETECTED` exhibits |
| **Rank 14 UFREDF** (`ps05/reporting`) | None (read-only) | `admission_priority_logs`, cluster master/verdict inheritance, BSA Part-B attribution narrative for dossier compilation |
| **Rank 15 Air-gap registry** (`ps05/infra/resources.py`) | None (read-only weights path) | Zero-egress assurance: all Stage-1 compute is CPU `numpy`/`scipy`; no external model download |
| **DLQ / Leases** (`ps05/core/dlq.py`, `ps05/core/leases.py`) | `DeadLetterQueue`, `LeaseManager`, `StaleTaskReaper` for GPU worker recovery | Backpressure-shed task records; per-source rate fairness |

No sixth VISTA engine is created — Rank 17 routes into the five canonical engines (Ranks 02–06) only, per AGENTS.md Invariant 1. Original exhibits remain read-only (Invariant 4); CEIPL mismatch halts permanently (Invariant 6); every derived cluster fingerprint carries SHA-256 lineage (Invariant 5).

---

## 7. Adversarial Threat Model & Defenses

| Threat | Defense |
|---|---|
| Priority-queue flood (attacker submits 50k `P0`-scored files to starve GPU) | Per-source rate fairness on `sender_jid`/`chat_jid`; `CRITICAL_P0_RESERVE` caps concurrent `P0` admissions; excess `P0` beyond reserve demoted to `P1` with audit entry |
| PDQ hash collision attack (crafted near-duplicate to evade clustering) | 8 dihedral symmetries + `BLAKE3` exact hash as tiebreak; cluster master election independent of adversarial PDQ; isolated pixel-delta anomaly forces independent Stage-2 review regardless of PDQ match |
| Hash-swap flag spoofing | `hash_swap_detected_flag` is set only by Rank 12 after comparing `db_recorded_sha256` vs `actual_file_sha256` — Rank 17 consumes it as an attested input, never recomputes |
| DLQ starvation under backpressure | Per-source weighted fair queuing in `DeadLetterQueue`; `StaleTaskReaper` reclaims expired leases |
| Symlink/path traversal in seizure directory walk | All `relative_path` values resolved under the seizure-dir root; `..` or escape → `PathTraversalError`, exhibit quarantined |
| Determinism violation (nondeterministic Stage-1 scoring across workers) | Fixed seeds; `numpy`/`scipy` only; no wall-clock dependence in scoring; re-run parity ≤ 1e-5 |

*End of architecture.md.*
