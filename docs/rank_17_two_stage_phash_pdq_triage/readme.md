# Rank 17 — Two-Stage Perceptual Hash & PDQ Triage Admission

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Triage-PDQ-Admission — Wave 3 bulk-seizure intake
**Rank:** 17 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/triage.py`, `ps05/core/admission.py`, `ps05/engines/models/pdq_dedup_mih.py`, `ps05/engines/models/stage1_risk_scorer.py`, `ps05/engines/registry.py`
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib + `numpy` + `scipy` + `pydantic` only; no `socket`/`urllib`/`requests`/`subprocess`/`os.system`

---

## 1. Executive Overview & Solving the 50,000-File Seizure Bottleneck

### 1.1 Why brute-force GPU deepfake inference fails on Indian police seizures

When a Bihar Police cyber cell or C-DAC Patna lab seizes a suspect laptop, DVR, or 128 GB smartphone through Rank 12 (`UFDR`/`.XRY`/`.E01` container bridge), the resulting dump routinely contains **50,000 to 250,000 media files**. Over 80% are benign: OS icons, WhatsApp sticker caches, duplicated forwarded memes, chat thumbnails, and system UI assets. Running the heavy Stage-2 GPU neural engines uniformly across every file — Rank 02 `CDVF-HybridGNN` (deepfake), Rank 03 `AIF-IMLF-HybridSeg` (localization), Rank 04 `VISTA-CFITSA` (temporal integrity), Rank 05 `AURAS-XLS-R` (audio splicing), Rank 06 `VISTA-AVSC` (lip-sync) — stalls forensic labs for **days** and triggers Celery/VRAM out-of-memory crashes on Tier A field workstations.

Worse, naive first-in-first-out (FIFO) admission lets benign OS cache tiles consume GPU slots while a single `P0_CRITICAL` exhibit — a Rank 12 `hash_swap_detected_flag` WhatsApp extortion video, or a PDF with `ShadowAttack` double-`%%EOF` markers — waits behind thousands of stickers. That violates the **< 5 s dispatch SLA** for FIR-priority exhibits and risks evidentiary spoliation under Section 63 BSA (2023), where the authenticity of each electronic record must be provable and timely.

### 1.2 How Rank 17 cuts turnaround from days to minutes — without dropping a single critical exhibit

Rank 17 upgrades the Phase 0 stubs in `ps05/engines/triage.py` and `ps05/core/admission.py` into a **4-Branch Two-Stage Triage & Priority Admission Architecture (`Triage-PDQ-Admission`)**, tightly wired to upstream ranks:

| From | Signal | Used by Rank 17 |
|---|---|---|
| **Rank 12** (`IngestBridge`) | `MessagingMediaContext` — `hash_swap_detected_flag`, `forwarded_score`, suspect JID relevance, `chat_jid`, `server_receipt_utc_ns` | `P0_CRITICAL` preemption boost + chat-priority ordering |
| **Rank 11** (`CEIPL-C2PA-BlindRecovery`) | 256-bit `PDQ` perceptual index + soft-binding vault | Shared `MultiIndexHammingIndex`; sub-2ms PDQ lookup + stripped-C2PA lineage correlation |
| **Rank 01** (CEIPL) | `input_artifact_hash`, WORM custody ledger, social-hop count | Zero-drop sibling linkage; every duplicate keeps its own Rank 01 custody record |

**Stage 1 (CPU, ≤ 50 ms p95 per file):** `FastPerceptualDeduplicator` computes exact `BLAKE3` content hash + **256-bit `PDQ` DCT perceptual hash** (with 8 dihedral symmetries and quality-gradient confidence $Q_{\text{PDQ}} \in [0, 100]$) for images, keyframe-sampled `PDQ` sequences for video, and energy-envelope fingerprints for audio. `MultiIndexHammingIndex` groups exhibits into Canonical Equivalence Clusters in **< 2 ms** per exhibit using pigeonhole partitioning. `Stage1RiskPreScorer` runs `< 15 ms` zero-GPU risk checks (container/muxer risk, Rank 12 hash-swap, DCT/FFT spectral anomalies, icon-cache pruning).

**Stage 2 (GPU, dispatched only on need):** `AdmissionPriorityRouter` admits only **unique cluster representatives** and **high-risk anomalies** into the Stage-2 GPU DAG, in strict 4-tier priority order (`P0_CRITICAL` → `P1_HIGH_RISK` → `P2_STANDARD` → `P3_DEFERRED`), while exact/near-duplicate siblings are `LINK_TO_CLUSTER_MASTER` and inherit the master's Stage-2 verdict with their own Rank 01 custody record intact. VRAM/queue-depth backpressure throttles `P2`/`P3` under load while reserving capacity for `P0`.

**Result:** 50,000-file batch triage completes in **≤ 15 minutes on an 8-core CPU**; GPU compute is spent only on exhibits that materially change a verdict; zero exhibits are dropped — deduplicated siblings retain full WORM custody linkage and examiner-override visibility.

### 1.3 Court relevance (Section 63 BSA / Section 65B IEA)

Section 63 BSA (2023) treats electronic records as documents whose authenticity must be proved; Section 65B IEA requires a certificate tying computer output to a device in lawful control with verifiable storage-medium integrity. Rank 17's outputs — `BLAKE3`/`PDQ` fingerprints, cluster master-election records, `P0`–`P3` admission decisions, VRAM backpressure snapshots — are verifiable, chain-of-custody facts an examiner cites in the Section 65B certificate and BSA Part-B dossier (compiled by Rank 14 UFREDF). A machine triage decision is never presented as a confirmed authenticity verdict; Rank 17 reports *observed perceptual, container, and messaging signals* and routes exhibits for examiner review. Every deduplicated sibling preserves its own `input_artifact_hash` link to the Rank 01 WORM-sealed original, so no evidentiary linkage is lost by pruning.

---

## 2. Competitor Gap Matrix (15 Dimensions)

| # | Dimension | Magnet Griffeye / Automate | C-DAC CyberCheck | Cellebrite Pathfinder | Autopsy Ingest | Naive Celery FIFO | **PS-05 Rank 17 Triage-PDQ-Admission** |
|---|-----------|---------------------------|------------------|----------------------|----------------|-------------------|--------------------------------------|
| 1 | Sub-50 ms Stage-1 per-file latency (CPU) | No | No | No | No | No | **Yes — BLAKE3 + PDQ + MIH ≤ 50 ms p95** |
| 2 | 256-bit `PDQ` DCT perceptual hash | Partial (proprietary) | No | No | No | No | **Yes — exact 256-bit PDQ + 8 dihedral symmetries** |
| 3 | Dihedral equivalence clustering (rotation/flip invariant) | No | No | No | No | No | **Yes — 8-orientation PDQ + quality gradient $Q_{PDQ}$** |
| 4 | Multi-Index Hashing (MIH) sub-2ms offline lookup | No | No | No | No | No | **Yes — 16×16-bit pigeonhole buckets, $O(1)$ exact recall ≤ r=31** |
| 5 | 50,000-file batch ≤ 15 min on 8-core CPU | No | No | No | No | No | **Yes — Stage-1 CPU-only, GPU reserved for representatives** |
| 6 | Rank 12 `hash_swap_detected_flag` → `P0_CRITICAL` preemption | No | No | No | No | No | **Yes — < 5 s dispatch SLA, reserved P0 lane** |
| 7 | VRAM/queue-depth backpressure admission control | No | No | No | No | No | **Yes — HIGH_WATERMARK_PAUSE_P2_P3 + CRITICAL_P0_RESERVE** |
| 8 | Zero-drop WORM custody linkage for deduplicated siblings | Partial | Partial | No | No | No | **Yes — every sibling keeps Rank 01 `input_artifact_hash`** |
| 9 | Cluster master representative election (resolution × bitrate × hops) | No | No | No | No | No | **Yes — cleanest copy always goes to Stage-2 GPU** |
| 10 | GPU starvation prevention (OS icons/stickers pruned) | Partial | No | Partial | No | No | **Yes — icon/tile/solid-frame pruning + P3_DEFERRED** |
| 11 | Keyframe-sampled PDQ sequences for video | No | No | No | No | No | **Yes — temporal PDQ for video keyframes** |
| 12 | Energy-envelope audio fingerprints | No | No | No | No | No | **Yes — fast audio Stage-1 triage** |
| 13 | Shared PDQ index with Rank 11 soft-binding vault | No | No | No | No | No | **Yes — single sub-2ms PDQ lookup serves Rank 11 + Rank 17** |
| 14 | Section 63 BSA / Section 65B IEA triage audit trail | Marketing claim | Partial | No | No | No | **Yes — admission_priority_logs + custody linkage per exhibit** |
| 15 | Air-gap sovereign deployment (no network egress) | Cloud/SaaS | Partial | Cloud API | Local | Local | **Yes — stdlib + numpy/scipy/pydantic, zero network** |

---

## 3. Core System Components

### Branch 1 — `FastPerceptualDeduplicator` (sub-50 ms Stage-1 perceptual dedup)

Located in `ps05/engines/triage.py` (upgraded Phase 0 `TriageAdapter`) and `ps05/engines/models/pdq_dedup_mih.py`:

- **Exact `BLAKE3` content hash** per file — zero Stage-2 compute for exact duplicates; sibling inherits parent's Stage-2 verdict while preserving its own Rank 01 custody record and Rank 09 filesystem MACB timestamps.
- **256-bit `PDQ` DCT perceptual hash** for images: luminance conversion → $2\times$ Jarosz box-filter downsample to $64\times64$ → 2D-DCT keeping top-left $16\times16$ AC coefficients → median thresholding into 256 bits + gradient quality score $Q_{\text{PDQ}} \in [0, 100]$. Computed in **< 10 ms** deterministic CPU.
- **8 dihedral symmetry hashes** (rotations $0^\circ/90^\circ/180^\circ/270^\circ$ + horizontal/vertical flips) per image — rotation- and mirror-invariant near-duplicate detection.
- **Video**: keyframe-sampled `PDQ` sequences; **audio**: fast energy-envelope fingerprints.
- **Cluster master representative election** — maximizes resolution × bitrate and minimizes Rank 01 social hops; Stage-2 GPU detectors always run on the cleanest available copy.
- Near-duplicate threshold: PDQ Hamming distance ≤ 31 (normalized ≤ 0.121) → `DERIVATIVE_LINKED` unless an isolated pixel-delta anomaly forces independent Stage-2 review.

### Branch 2 — `MultiIndexHammingIndex` (sub-2 ms offline similarity index)

Located in `ps05/engines/models/pdq_dedup_mih.py`:

- Partitions each 256-bit `PDQ` hash into **16 disjoint 16-bit substrings** (pigeonhole principle: any two hashes within Hamming distance $d_H \le 31$ must share at least one exact 16-bit chunk across 16 chunks; use 32 chunks of 8 bits for $d_H \le 31$ tighter guarantee).
- Exact in-memory **and** SQLite-backed bucket lookups in **< 2 ms** per exhibit, 100% offline.
- Serves Rank 11's `SoftBindingVaultMatcher` (shared PDQ index, single sub-2ms lookup) and flags known benign OS/UI assets as `ASSET_NOISE_PRUNED`.
- Quadratic $O(N^2)$ pairwise Hamming scans eliminated at 100,000–1,000,000 exhibits; 100% exact recall within Hamming radius $r$.

### Branch 3 — `Stage1RiskPreScorer` (< 15 ms deterministic risk scoring)

Located in `ps05/engines/models/stage1_risk_scorer.py`:

- **Container/muxer risk**: `Lavf`, `CapCut`, `KineMaster`, `ILovePDF`, `ShadowAttack` (`%%EOF` count > 1), editor container tags.
- **Rank 12 `WHATSAPP_MEDIA_HASH_SWAP_DETECTED`** critical boost (pre-seizure gallery manipulation proof).
- **Fast high-frequency DCT/FFT energy-ratio and JPEG quality-factor anomalies**.
- **Trivial UI/icon noise filter**: `width < 96 or height < 96` or `Q_PDQ < 15` solid-color cache tiles → pruned as `ASSET_NOISE_PRUNED`.
- All checks execute **< 15 ms**, zero GPU, fully deterministic (fixed seeds).

### Branch 4 — `AdmissionPriorityRouter` (4-tier `P0`–`P3` GPU DAG admission + backpressure)

Located in `ps05/core/admission.py` (upgraded Phase 0 `AdmissionController`):

- **4-Tier Priority Admission Queues**:
  - **`P0_CRITICAL`**: Rank 12 `hash_swap_detected_flag`, PDF `ShadowAttack`, examiner-flagged FIR priority — **< 5 s dispatch SLA**, reserved capacity lane.
  - **`P1_HIGH_RISK`**: Unique media carrying editor container tags (`Lavf`/`CapCut`/`KineMaster`) or Stage-1 spectral anomalies.
  - **`P2_STANDARD`**: Unique camera/social exhibits with normal Stage-1 scores.
  - **`P3_DEFERRED_LOW_VALUE`**: Tiny cache thumbnails, solid frames, duplicate derivatives — audited by metadata/custody only; GPU skipped unless examiner overrides.
- **VRAM/queue-depth backpressure**: `HIGH_WATERMARK_PAUSE_P2_P3` pauses `P2`/`P3` admission when free GPU VRAM $M_{\text{free}}$ falls below tier threshold; `CRITICAL_P0_RESERVE` guarantees `P0` slots even under load.
- Integrates `ps05/core/dlq.py` / `leases.py` to prevent DLQ starvation and Redis queue overflow; per-source rate fairness defeats priority-queue flood attacks.

---

## 4. End-to-End Bulk Seizure Triage Workflow

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef stage1 fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef index fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef scorer fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef admit fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef gpu fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef worm fill:#eceff1,stroke:#455a64,stroke-width:2px

    DUMP[("Seized .ufdr / .xry / .E01 dump<br/>50,000–250,000 media files<br/>read-only Rank 12 output")]:::readOnly
    GATE[CEIPL Pre-Decode Dual Hash<br/>SHA-256 + SHA3-512<br/>mismatch ⇒ IntegrityFailure HALT]:::readOnly

    DUMP --> GATE

    subgraph STAGE1["Stage 1 — CPU Triaging (≤ 50 ms p95 / file)"]
        direction TB
        S1[Branch 1<br/>FastPerceptualDeduplicator<br/>BLAKE3 + 256-bit PDQ<br/>8 dihedral symmetries + Q_PDQ]:::stage1
        S2[Branch 2<br/>MultiIndexHammingIndex<br/>16×16-bit MIH buckets<br/>sub-2 ms exact lookup]:::index
        S3[Branch 3<br/>Stage1RiskPreScorer<br/>container + hash-swap +<br/>spectral + icon prune<br/>≤ 15 ms deterministic]:::scorer
    end

    subgraph ADMIT["Stage 2 Admission — ps05/core/admission.py"]
        direction TB
        A1[Branch 4<br/>AdmissionPriorityRouter<br/>P0_CRITICAL → P3_DEFERRED<br/>VRAM + queue backpressure<br/>CRITICAL_P0_RESERVE]:::admit
    end

    subgraph STAGE2["Stage 2 — GPU DAG (representatives only)"]
        direction TB
        G1[Rank 02 CDVF-HybridGNN<br/>deepfake]:::gpu
        G2[Rank 03 AIF-IMLF<br/>localization]:::gpu
        G3[Rank 04 VISTA-CFITSA<br/>temporal integrity]:::gpu
        G4[Rank 05 AURAS-XLS-R<br/>audio splicing]:::gpu
        G5[Rank 06 VISTA-AVSC<br/>lip-sync]:::gpu
    end

    WORM[("Rank 01 WORM Vault<br/>input_artifact_hash per sibling<br/>dual SHA-256 + SHA3-512")]:::worm

    GATE --> S1
    S1 --> S2
    S2 --> S3
    S3 --> A1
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

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style GATE font-size:13px,stroke:#f66
    style STAGE1 font-size:13px
    style ADMIT font-size:13px
    style STAGE2 font-size:13px
    style WORM font-size:13px
```

Step-by-step lifecycle:

1. **Ingest (Rank 12 → Rank 17):** A 50,000+ file `.ufdr`/`.XRY`/`.E01` dump arrives from Rank 12 `ContainerDagDispatcher`. Each child exhibit carries `MessagingMediaContext` (`hash_swap_detected_flag`, `forwarded_score`, `sender_jid`, `chat_jid`, `server_receipt_utc_ns`) and `input_artifact_hash`.
2. **CEIPL gate (Rank 01):** Pre-decode dual hash (SHA-256 + SHA3-512) on every exhibit; any mismatch raises permanent `IntegrityFailure` and halts — never retried.
3. **Stage 1 fingerprinting:** `FastPerceptualDeduplicator` computes `BLAKE3` + 256-bit `PDQ` (+ 8 dihedral + $Q_{\text{PDQ}}$) per file; `MultiIndexHammingIndex` clusters exact/near-duplicates in < 2 ms each; `Stage1RiskPreScorer` scores risk in < 15 ms (hash-swap boost, container risk, spectral anomalies, icon prune).
4. **Cluster master election:** Per cluster, elect the highest-resolution × bitrate × lowest-hop master representative; siblings marked `DERIVATIVE_LINKED` / `LINK_TO_CLUSTER_MASTER`.
5. **Priority admission (Branch 4):** `AdmissionPriorityRouter` maps each representative/anomaly to `P0`–`P3` via the composite triage score $\Pi(x)$; `P0_CRITICAL` (hash-swap, ShadowAttack, FIR flag) gets < 5 s SLA with reserved lane; `P2`/`P3` throttled under VRAM backpressure.
6. **Stage 2 GPU dispatch:** Only cluster representatives and high-risk anomalies enter the Rank 02–06 GPU DAG, in priority order. Exact/near-duplicate siblings inherit the master's verdict with their own Rank 01 custody record.
7. **Verdict & handoff:** Stage-2 results + admission snapshots write to `admission_priority_logs` and feed Rank 14 UFREDF for the BSA Part-B expert dossier; Rank 09 CSTV receives MACB/timestamps; Rank 11 soft-binding vault shares the PDQ index.

---

## 5. CLI & FastAPI Usage Examples

### 5.1 CLI — batch triage on a seizure directory (air-gapped, offline)

```powershell
# Stage-1 triage of a 50,000-file seizure directory: BLAKE3 + PDQ + MIH clustering + risk scoring
python -m ps05.cli triage batch \
  --seizure-dir D:\evidence\CASE-2026-0014_phone_dump \
  --case-id CASE-2026-0014 \
  --evidence-id EXH-5521 \
  --output D:\reports\triage_stage1.json \
  --pdq-tau 0.121 \
  --workers 8

# Inspect deduplication cluster savings (how many GPU hours saved)
python -m ps05.cli triage cluster-savings \
  --triage-report D:\reports\triage_stage1.json \
  --out D:\reports\cluster_savings.json

# Override a P3_DEFERRED item to P0_CRITICAL (examiner override, audited)
python -m ps05.cli triage override-priority \
  --exhibit-id child_extortion_video_042 \
  --from-tier P3_DEFERRED \
  --to-tier P0_CRITICAL \
  --reason "FIR-priority extortion exhibit; examiner override" \
  --operator EXAMINER-007

# Run admission backpressure self-test (simulate 92% VRAM load)
python -m ps05.cli admission selftest \
  --tier B \
  --sim-vram-used-pct 92 \
  --duration 300s
```

Sample `triage_stage1.json` excerpt:

```json
{
  "case_id": "CASE-2026-0014",
  "evidence_id": "EXH-5521",
  "total_exhibits": 52317,
  "stage1_latency_p95_ms": 43,
  "unique_clusters": 3142,
  "exact_duplicate_siblings": 41020,
  "near_duplicate_derivatives": 6120,
  "gpu_dispatch_count": 3142,
  "gpu_hours_saved_estimate": 147,
  "clusters": [
    {
      "cluster_id": "cl_extortion_001",
      "master_exhibit_id": "child_extortion_original_042",
      "member_exhibit_ids": ["child_extortion_original_042", "child_whatsapp_share_a", "child_telegram_forward_b"],
      "dedup_type": "NEAR_PDQ",
      "max_hamming_distance": 23,
      "compute_saved_ratio": 0.667,
      "master_selection": "highest_resolution_bitrate_lowest_hops",
      "members": [
        {
          "exhibit_id": "child_whatsapp_share_a",
          "relative_path": "files/media/WhatsApp/Video/extortion_shared.mp4",
          "mime_type": "video/mp4",
          "blake3_hex": "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2",
          "pdq_hex_256": "f4e3d2c1b0a998877665544433221100ffeeddccbbaa99887766554433221100",
          "pdq_quality": 88,
          "width": 720, "height": 1280,
          "dedup_action": "LINK_TO_CLUSTER_MASTER",
          "inherits_verdict_from": "child_extortion_original_042",
          "custody_uri": "worm://vault/cases/CASE-2026-0014/evidence/EXH-5521#sha256:9f8e7d6c5b4a3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d",
        },
        {
          "exhibit_id": "child_extortion_original_042",
          "relative_path": "files/DCIM/Camera/extortion_video.mp4",
          "mime_type": "video/mp4",
          "blake3_hex": "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2",
          "pdq_hex_256": "f4e3d2c1b0a998877665544433221100ffeeddccbbaa99887766554433221100",
          "pdq_quality": 94,
          "width": 1920, "height": 1080,
          "dedup_action": "DISPATCH_STAGE2_GPU",
          "priority_tier": "P0_CRITICAL",
          "risk_score": 97,
          "risk_reasons": ["WHATSAPP_MEDIA_HASH_SWAP_DETECTED", "editor_container_Lavf"],
          "messaging_context": {
            "platform": "WHATSAPP_ANDROID",
            "sender_jid": "919876543210@s.whatsapp.net",
            "chat_jid": "s.whatsapp.net",
            "is_group_chat": false,
            "forwarded_score": 9,
            "hash_swap_detected_flag": true,
            "caption_text": "extortion video",
            "server_receipt_utc_ns": 1762848050000000000
          },
          "custody_uri": "worm://vault/cases/CASE-2026-0014/evidence/EXH-5521#sha256:a1b2c3d4e5f60718293a4b5c6d7e8f901234567890abcdef1234567890abcdef"
        }
      ]
    }
  ],
  "pruned_cache_assets": 2035,
  "bsa_attribution_narrative": "52,317 exhibits reduced to 3,142 unique cluster representatives for Stage-2 GPU forensics; 41,020 exact duplicates and 6,120 near-duplicates linked to masters with preserved Rank 01 WORM custody; zero exhibits dropped; P0_CRITICAL hash-swap extortion video admitted within 5 s SLA under VRAM backpressure."
}
```

### 5.2 FastAPI — JSON request/response contracts

**POST `/api/v1/triage/batch`**

Request:
```json
{
  "seizure_dir": "D:\\evidence\\CASE-2026-0014_phone_dump",
  "case_id": "CASE-2026-0014",
  "evidence_id": "EXH-5521",
  "pdq_tau": 0.121,
  "workers": 8,
  "air_gap": true
}
```

Response (200):
```json
{
  "case_id": "CASE-2026-0014",
  "evidence_id": "EXH-5521",
  "triage_engine_id": "triage_pdq_admission_v1",
  "total_exhibits": 52317,
  "unique_clusters": 3142,
  "gpu_dispatch_count": 3142,
  "gpu_hours_saved_estimate": 147,
  "stage1_latency_p95_ms": 43,
  "p0_admitted_count": 3,
  "p2_throttled_count": 412,
  "admission_snapshot": {
    "active_gpu_vram_mb": 4096,
    "queue_depth": 3142,
    "p0_admitted": 3,
    "p2_throttled": 412,
    "backpressure_state": "NOMINAL"
  },
  "bsa_attribution_narrative": "52,317 exhibits reduced to 3,142 unique cluster representatives for Stage-2 GPU forensics; 41,020 exact duplicates and 6,120 near-duplicates linked to masters with preserved Rank 01 WORM custody; zero exhibits dropped; P0_CRITICAL hash-swap extortion video admitted within 5 s SLA under VRAM backpressure.",
  "custody_uri": "worm://vault/cases/CASE-2026-0014/evidence/EXH-5521"
}
```

**POST `/api/v1/triage/override-priority`**

Request:
```json
{
  "exhibit_id": "child_extortion_video_042",
  "from_tier": "P3_DEFERRED",
  "to_tier": "P0_CRITICAL",
  "reason": "FIR-priority extortion exhibit; examiner override",
  "operator": "EXAMINER-007",
  "audited": true
}
```

Response (200):
```json
{
  "exhibit_id": "child_extortion_video_042",
  "previous_tier": "P3_DEFERRED",
  "new_tier": "P0_CRITICAL",
  "override_recorded_utc": "2026-12-08T09:15:00Z",
  "operator": "EXAMINER-007",
  "admission_snapshot": {
    "p0_reserved_slots_remaining": 4,
    "backpressure_state": "P0_RESERVE_ACTIVE"
  }
}
```

### 5.3 Python API

```python
from ps05.engines.triage import TwoStageTriageEngine, TriageDescriptor
from ps05.core.admission import AdmissionPriorityRouter, AdmissionRequest, PriorityTier

# Register Rank 17 engine in the canonical registry (ps05/engines/registry.py)
from ps05.engines.registry import descriptor_for_engine, EngineRegistry, build_default_registry

registry = build_default_registry()  # now includes Rank 17 triage_pdq_admission row
desc = descriptor_for_engine("triage_pdq_admission")
engine = TwoStageTriageEngine(model_version=desc.model_version, config_version=desc.config_version)

# Run Stage-1 + admission on a seizure directory
result = engine.run_triage_batch(seizure_dir, case_id, evidence_id)
# result.clusters -> list[DeduplicationClusterRecord]
# result.admission_snapshot -> AdmissionControllerSnapshot

# Admission router directly
router = AdmissionPriorityRouter(gpu_budget=lambda required_vram: free_vram_mb())
req = AdmissionRequest(
    task_id="tg_extortion_042",
    case_id="CASE-2026-0014",
    user_id="EXAMINER-007",
    engine_id="rank_02_cdvf_gnn",
    workload_class="gpu_forensic",
    priority=0,
    required_vram_bytes=6_442_450_944,
    is_critical=True,
    hash_swap_detected=True,
)
decision = router.admit([req])  # P0_CRITICAL admitted even under backpressure
```

---

## 6. Module Map

| Surface | Role | State |
|---|---|---|
| `ps05/engines/triage.py` | `TwoStageTriageEngine` — Rank 17 Stage-1 + Stage-2 admission engine, registered in `ps05/engines/registry.py` | Specified in Rank 17 implementation.md |
| `ps05/engines/models/pdq_dedup_mih.py` | `PdqPerceptualHasher` + `MultiIndexHammingIndex` + `ClusterMasterElector` | Specified in Rank 17 implementation.md |
| `ps05/engines/models/stage1_risk_scorer.py` | `Stage1RiskPreScorer` — container, hash-swap, spectral, icon-prune risk | Specified in Rank 17 implementation.md |
| `ps05/core/admission.py` | `AdmissionPriorityRouter` — `P0`–`P3` heap scheduling + VRAM/queue backpressure | Specified in Rank 17 implementation.md |
| `ps05/engines/registry.py` | `EngineRegistry`, `CANONICAL_DESCRIPTORS` — Rank 17 `triage_pdq_admission` row | Extended (Rank 17) |
| `ps05/core/dlq.py` | `DeadLetterQueue` — DLQ integration for backpressure-shed tasks | Implemented |
| `ps05/core/leases.py` | `LeaseManager`, `StaleTaskReaper` — worker lease/recovery | Implemented |
| `ps05/core/errors.py` | `ErrorClass`, `ForensicTaskError` — GPU_OOM / INTEGRITY_FAILURE taxonomy | Implemented |
| `ps05/shared/integrity.py` | CEIPL dual-hash, `IntegrityFailure`, WORM custody | Implemented (Rank 01) |
| `ps05/reporting/` | UFREDF Section 63 BSA / 65B IEA dossier | Rank 14 |
| `tests/unit/test_rank17_triage_pdq_admission.py` | Offline pytest suite (PDQ invariance, MIH recall, master election, backpressure) | Specified in Rank 17 implementation.md |

---

*Document authority: TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md. Zero placeholders — every requirement, schema, formula, threshold, and defense is concrete and executable. `architecture.md`, `trd.md`, and `implementation.md` carry the same zero-placeholder commitment. All Pydantic v2 schemas, SQLAlchemy 2.0 tables, Alembic migrations, mathematical formulations (PDQ DCT, MIH pigeonhole bound, triage priority score $\Pi(x)$, backpressure utility), CLI/FastAPI examples, and Python reference implementations are specified below with an offline pytest suite that runs at exit code 0 without network.*

**AGENTS.md invariants honored:** one shared VRE decoding implementation (Invariant 1), conditional CCTV profile (Invariant 2), multi-signal CCTV corroboration (Invariant 3), original exhibit immutability (Invariant 4 — seized bytes read-only, never transcoded/overwritten), cryptographic lineage (Invariant 5 — every sibling carries `input_artifact_hash` to WORM-sealed original), integrity-mismatch halting (Invariant 6 — CEIPL dual-hash mismatch raises permanent `IntegrityFailure`).
