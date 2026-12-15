# Rank 04 — VISTA-CFITSA CCTV Bitstream Forensics Architecture

**Subsystem:** VISTA  
**Rank:** 04 — CCTV Bitstream Forensics Layer  
**Canonical Package:** `ps05.engines.vista` (CFITSA lives inside VRE; never a sixth engine)  
**Status:** Complete specification — zero placeholders

---

## 1. System Architecture Diagram

```mermaid
flowchart TD
    %% Rank 04 VISTA-CFITSA CCTV bitstream forensics topology
    subgraph EXHIBIT["📼 Seized CCTV Exhibit (WORM Vault, read-only)"]
        E1[.dav / H.264 / H.265 bitstream]
        E2[CEIPL SHA-256 + SHA3-512 baseline]
    end

    subgraph VSCR["VSCR — Video Source Classification & Routing"]
        V1[Multi-signal corroboration ≥2 categories]
        V2[cctv_profile_eligible flag]
    end

    subgraph VRE["VRE — Shared Canonical Decoder (Invariant 1)"]
        D1[DvrBitstreamParser — zero-re-encode demux]
        D2[CEIPL pre-decode dual-hash gate]
        D3[FrameSequence + ContainerTelemetry]
    end

    subgraph R04["Rank 04 — Five CFITSA Layers"]
        L1[Layer 1 — DvrBitstreamParser<br/>DVR demux, PTS/DTS timeline]
        L2[Layer 2 — GopVpfAnalyzer<br/>VPF double-encoding + GOP cadence FFT]
        L3[Layer 3 — OpticalFlowTubeTracker<br/>Rank 03 mask → TamperingTube3D]
        L4[Layer 4 — OsdPtsDriftChecker<br/>OSD clock vs PTS RANSAC regression]
        L5[Layer 5 — CfitsaIntegrityLedger<br/>WORM-hashed per-frame ledger]
    end

    subgraph R03["Rank 03 — IMLF Handoff (read-only)"]
        M1[KeyframeLocalizationMasks<br/>mask PNG + COCO-RLE]
        M2[SpatialTamperingContours<br/>per-region polygon + ManipulatedRegionReport]
        M3[TemporalIntegrityContext<br/>hop count, degradation, pixel threshold]
    end

    subgraph R10["Rank 10 — Gating"]
        G1[Ledger root hash precondition<br/>CFITSA integrity opinion gate]
    end

    subgraph UFREDF["UFREDF — Court-Certified Dossier"]
        U1[Section 63 BSA / Section 65B IEA<br/>certificate support]
    end

    EXHIBIT --> D2
    D2 -->|integrity OK| D1
    D2 -->|mismatch| HALT[⛔ INTEGRITY_FAILURE — HALT]
    VSCR -->|cctv_profile_eligible| VRE
    D1 --> L1
    L1 --> L2
    M1 --> L3
    M2 --> L3
    M3 --> L3
    L3 --> L4
    L4 --> L5
    L5 -->|ledger root hash| G1
    L5 --> U1
    G1 -->|satisfied| U1

    style HALT fill:#ff4444,color:#fff
    style E1 fill:#2d3748,color:#fff
    style D2 fill:#713f12,color:#fff
```

### Architectural invariants (enforced structurally)

| Invariant | Where enforced |
|---|---|
| One shared VRE decoder; no CCTV-specific duplicate decoder | `ps05.engines.vista.vre.SharedVREPipeline` is the single decode path; general and CCTV exhibits flow through identical code |
| Conditional CCTV profile activation | `VRE.process_video` gates CFITSA on `classification.cctv_profile_eligible && config.enabled` |
| Multi-signal CCTV corroboration | VSCR requires ≥2 indicator categories before setting `cctv_profile_eligible == True` |
| Original exhibit immutability | All reads via independently re-opened `EvidenceStreamHandle.open_reader()`; no transcode, no overwrite |
| Cryptographic lineage | Every derived artifact SHA-256 bound to exhibit via `localization_artifact_hashes` / `evidence_custody_ledger` |
| Integrity-mismatch halting | CEIPL dual-hash gate raises `IntegrityFailure`; task marked `FAILED`, never retried |
| Rank 03 read-only consumption | Rank 04 masks/contours are schema-gated inputs; Rank 04 never re-localizes |

---

## 2. DVR Demuxing Topology (Layer 1 — DvrBitstreamParser)

CCTV exhibits arrive as DVR/NVR/export container formats (`.dav`, H.264, H.265 elementary streams wrapped in proprietary DVR containers). The `DvrBitstreamParser` performs a **zero-re-encode demux**: it parses container structure and extracts packet boundaries, PTS/DTS timestamps, and codec metadata without decoding or transcoding any pixel data.

### Demux topology

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  DvrBitstreamParser — zero-re-encode DVR demux                               │
└──────────────────────────────────────────────────────────────────────────────┘

  WORM object (read-only)
        │
        ▼
  ┌─────────────┐  CEIPL dual-hash gate (SHA-256 + SHA3-512)
  │   Gate      │── mismatch ⇒ IntegrityFailure ⇒ HALT (no downstream pass)
  └──────┬──────┘
         │ match
         ▼
  ┌─────────────┐  Magic-byte inspection (safe_demux, 10 s guard, 256 MB cap)
  │ inspect_magic│
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  Container format identification (.dav / H.264 / H.265)
  │  demuxer    │──► packet boundaries, stream count, codec
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  PTS/DTS timeline extraction (no decode)
  │  timeline   │──► DvrBitstreamDemux (PTS/DTS per packet)
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  OSD clock candidate region hinting
  │  osd hint   │──► feeds OsdPtsDriftChecker (Layer 4)
  └─────────────┘
```

### Contract

- **Input:** `EvidenceStreamHandle` + `SafeProbeResult` + CEIPL expected hashes
- **Output:** `DvrBitstreamDemux` (Pydantic v2) — container format, video codec, audio codec, stream count, packet boundary list, PTS/DTS timeline, OSD ROI hint, `source_hash_sha256`, `source_hash_sha3_512`
- **Invariant:** never transcodes; any pre-decode hash mismatch raises `IntegrityFailure` and halts all downstream layers

---

## 3. GOP / VPF Pipeline (Layer 2 — GopVpfAnalyzer)

### Purpose

Detect double-encoding (Video Proxy Format / VPF) and GOP cadence anomalies in CCTV bitstreams. Double-encoding leaves characteristic macroblock quantization patterns; GOP cadence breaks indicate re-export, frame insertion, or dropped segments — both are strong tampering indicators for CCTV exhibits.

### Pipeline

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  GopVpfAnalyzer — VPF double-encoding + GOP cadence via FFT                  │
└──────────────────────────────────────────────────────────────────────────────┘

  DvrBitstreamDemux (packet boundaries, PTS/DTS)
        │
        ▼
  ┌─────────────┐  VPF double-encoding score
  │  vpf_score  │── macroblock quantization pattern analysis
  │  [0,1]      │── high score ⇒ likely re-encoded / proxy format
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  GOP frame-type sequence (I/P/B per packet)
  │  gop_seq    │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  FFT over frame-type sequence
  │  cadence    │──► periodicity spectrum
  │  spectrum   │── breaks ⇒ frame insertion / dropped segments
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  GopVpfReport
  │  report     │── vpf_score, cadence anomaly flags, confidence
  └─────────────┘
```

### Mathematical formulation

Let the GOP frame-type sequence be encoded as a numeric signal `s[n]` where `I=2`, `P=1`, `B=0` over `N` frames. The cadence spectrum is:

```
S[k] = | FFT(s[n])[k] |²,   k = 0 … N-1
```

The dominant cadence period is `P_dom = N / argmax_{k∈[1, N/2]} S[k]`. A cadence anomaly is flagged when the energy in the dominant bin falls below a threshold relative to total spectral energy, or when secondary peaks exceed the dominant peak — indicating irregular GOP structure consistent with frame insertion or deletion.

The VPF double-encoding score `v ∈ [0,1]` is computed from macroblock quantization-step histogram divergence (double-encoded macroblocks show bimodal quantization distributions). Thresholds:
- `v < 0.30`: single-generation encode (authentic candidate)
- `0.30 ≤ v < 0.60`: indeterminate
- `v ≥ 0.60`: likely double-encoded / re-exported

### Contract

- **Input:** `DvrBitstreamDemux` + `ContainerTelemetry`
- **Output:** `GopVpfReport` — `vpf_score`, `cadence_period_frames`, `cadence_anomaly` (bool), `anomaly_flags` (list), `confidence`
- **Invariant:** read-only over demuxed packet data; no bitstream modification

---

## 4. Optical Flow + Tube Tracking (Layer 3 — OpticalFlowTubeTracker)

### Purpose

Propagates Rank 03 `KeyframeLocalizationMasks` and `SpatialTamperingContours` across intervening frames via dense optical flow, building 3D tampering tubes (space-time contours). Computes kinematic jerk per tube to flag physically implausible contour motion — a signature of splice or inpainting boundaries.

Rank 03 artifacts are consumed **read-only**; Rank 04 never re-computes localization (Rank 03 handoff invariant 6). Rank 04 only propagates contours across frames.

### Pipeline

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  OpticalFlowTubeTracker — Rank 03 mask → TamperingTube3D                     │
└──────────────────────────────────────────────────────────────────────────────┘

  KeyframeLocalizationMask[] (Rank 03, read-only)
  SpatialTamperingContour[]  (Rank 03, read-only)
  FrameSequence              (VRE decoded frames)
        │
        ▼
  ┌─────────────┐  Dense optical flow between consecutive frames
  │ flow field  │── Farneback / pyramidal LK, per-frame displacement
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  Warp Rank 03 mask from keyframe k to keyframe k+1
  │ mask warp   │──► per-frame binary mask via flow back-projection
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  Build TamperingTube3D (x, y, t contour volume)
  │ tube build  │── connected components across frames
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  Kinematic jerk per tube
  │ jerk score  │──► |d²position/dt²| outliers ⇒ splice/inpaint boundary
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  TamperingTube3D[] + per-tube jerk scores
  │  output     │── feeds CfitsaIntegrityLedger (Layer 5)
  └─────────────┘
```

### Mathematical formulation

For tube `T` with centroid trajectory `p(t) = (x(t), y(t))` over frames `t₀ … tₙ`, kinematic jerk is:

```
jerk(t) = | d²p/dt² | = | (p(t+1) − 2·p(t) + p(t−1)) / Δt² |
```

A tube is flagged as kinematically implausible when `max(jerk) > J_thresh` (configurable, default 50 px/s²) sustained over ≥2 consecutive frames — indicative of a non-physical contour jump typical of splice/inpaint boundaries.

The mask-to-tube propagation uses COCO-RLE decoding of Rank 03 `KeyframeLocalizationMask.mask_rle`, then flow warping via `cv2.remap`-equivalent back-projection, then re-encoding to COCO-RLE for the per-frame mask artifacts bound in `localization_artifact_hashes`.

### Contract

- **Input:** `KeyframeLocalizationMask[]`, `SpatialTamperingContour[]`, `FrameSequence`, `TemporalIntegrityContext`
- **Output:** `TamperingTube3D[]` — each with tube ID, region ID, frame span, per-frame mask URIs + SHA-256, centroid trajectory, jerk score, `kinematically_implausible` flag
- **Invariant:** Rank 03 masks read-only; no re-localization; every propagated mask SHA-256 chained to exhibit via `localization_artifact_hashes`

---

## 5. OSD-to-PTS Regression (Layer 4 — OsdPtsDriftChecker)

### Purpose

Extracts OSD clock text candidates from frame regions, parses displayed date/time, and regresses OSD clock readings against PTS/DTS presentation timestamps using RANSAC to robustly fit the clock drift line and flag outlier frames (clock jumps, splices, overlay forgery).

OSD OCR is corroborating evidence only — never the sole basis for CCTV classification (AGENTS.md Invariant 3: multi-signal corroboration across ≥2 categories).

### Pipeline

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  OsdPtsDriftChecker — OSD clock vs PTS RANSAC regression                     │
└──────────────────────────────────────────────────────────────────────────────┘

  FrameSequence + CCTVProfileConfig (osd_roi_hint)
        │
        ▼
  ┌─────────────┐  OSD region extraction per frame (ROI hint)
  │  osd crop   │──► candidate clock text region
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  OCR parse → OSD clock reading c(t) per frame
  │  ocr parse  │── (YYYY-MM-DD HH:MM:SS) → epoch seconds
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  RANSAC fit: c(t) ≈ a·pts(t) + b
  │  RANSAC     │── robust line fit; outliers = clock jumps/splices
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐  OsdPtsDriftReport
  │  report     │── drift rate a, intercept b, residuals, outlier frames
  └─────────────┘
```

### Mathematical formulation

Given `N` frames with PTS times `tᵢ` and parsed OSD clock readings `cᵢ` (epoch seconds), fit the robust line:

```
cᵢ = a · tᵢ + b + εᵢ
```

via RANSAC: repeatedly sample minimal subsets, fit `(a, b)`, count inliers where `|εᵢ| < τ_osd` (default τ_osd = 2.0 s), keep the model with the largest inlier set. Frames with `|εᵢ| ≥ τ_osd` after convergence are **outlier frames** — candidate OSD clock jumps, splices, or overlay forgery.

The drift rate `a` should be ≈ 1.0 (OSD clock advances 1 second per second of PTS). `a ≪ 1` or `a ≫ 1` indicates clock manipulation; a sudden residual spike at frame `i` indicates a splice point.

### Contract

- **Input:** `FrameSequence`, `ContainerTelemetry`, `CCTVProfileConfig` (OSD ROI hint)
- **Output:** `OsdPtsDriftReport` — `drift_rate`, `intercept`, `tau_osd_s`, `inlier_count`, `outlier_frame_indices[]`, `residuals[]`, `confidence`
- **Invariant:** OSD OCR corroborating only; not sole CCTV classification basis

---

## 6. Integrity Ledger + Rank 10 Gating (Layer 5 — CfitsaIntegrityLedger)

### Purpose

Seals every per-frame integrity judgment into a WORM-hashed append-only ledger. Each ledger entry chains to the previous entry's SHA-256 and to `evidence_custody_ledger` via `parent_sha256`, forming a tamper-evident hash chain. The ledger is sealed for Rank 10 gating: Rank 10 consumes the ledger root hash as an integrity precondition before emitting any CFITSA integrity opinion.

### Ledger chain

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  CfitsaIntegrityLedger — per-frame WORM-hashed ledger                        │
└──────────────────────────────────────────────────────────────────────────────┘

  Entry 0:  d₀ = H(0x00 || JCF(entry₀)), previous = genesis
  Entry 1:  d₁ = H(0x00 || JCF(entry₁)), previous = d₀
  Entry 2:  d₂ = H(0x00 || JCF(entry₂)), previous = d₁
         ...
  Entry n:  dₙ = H(0x00 || JCF(entryₙ)), previous = dₙ₋₁

  Root hash: R = dₙ  (sealed, published to Rank 10 gate)

  Each entry also records parent_sha256 → evidence_custody_ledger,
  binding the CFITSA chain to the exhibit's custody chain.
```

### Rank 10 gating

Rank 10 consumes `R` (the ledger root hash) as an integrity precondition. Before Rank 10 emits any CFITSA integrity opinion, it verifies:
1. The ledger chain verifies: recomputing each `dᵢ` from `JCF(entryᵢ)` reproduces `R`.
2. Every `parent_sha256` in the ledger matches `evidence_custody_ledger`.
3. No entry has been modified (any modification breaks the chain).

If the gate fails, Rank 10 emits no integrity opinion and surfaces a critical alert.

### Contract

- **Input:** `CFITSAFinding[]`, `GopVpfReport`, `OsdPtsDriftReport`, `TamperingTube3D[]`, `CfitsaBitstreamAnalysis`
- **Output:** `CfitsaIntegrityLedger` — ledger entries, root hash, seal status, `rank10_gate_satisfied` (bool)
- **Invariant:** append-only; any entry modification breaks the chain and fails Rank 10 gating

---

## 7. Streaming Memory Bounds

Rank 04 processes potentially long CCTV exhibits under strict memory bounds, consistent with TRD § 1 / Rank 01 `REQ-R01-004` (peak application read buffer ≤ 1 MiB per active stream).

| Budget | Value | Rationale |
|---|---|---|
| `MAX_FRAMES_IN_RAM` | 64 frames | Decode ring buffer cap (ps05.engines.vista.common.timeline) |
| `BYTES_PER_FRAME_BUDGET` | per-frame byte cap | Prevents unbounded frame retention in RAM |
| Demux read limit | bounded per `read_prefix` | Never reads past `limit` bytes; bounded head read |
| Optical flow window | 2-frame sliding window | Only consecutive frames held for flow computation |
| Ledger entry | O(1) per frame | Ledger entries are fixed-size records; no frame pixels stored |

The `FrameRingBuffer` (64-frame decode ring with disk-backed spill) ensures that long CCTV exhibits do not exhaust memory. Optical flow is computed over a sliding 2-frame window, so only two frames are resident at any time. Ledger entries contain hashes and URIs, never pixel data, so ledger growth is O(entries) with fixed-size records.

---

## 8. Module Boundaries & Data Flow Summary

| Module | Responsibility | Input | Output |
|---|---|---|---|
| `ps05.engines.vista.vre.SharedVREPipeline` | Canonical decode + CEIPL gate + conditional CFITSA | Exhibit bytes + classification + probe | `FrameSequence`, `ContainerTelemetry`, `CFITSAFinding[]` |
| `ps05.engines.vista.vre.DvrBitstreamParser` | Zero-re-encode .dav/H.264/H.265 demux | `EvidenceStreamHandle` + probe + CEIPL hashes | `DvrBitstreamDemux` |
| `ps05.engines.vista.vre.GopVpfAnalyzer` | VPF double-encoding + GOP cadence FFT | `DvrBitstreamDemux` + `ContainerTelemetry` | `GopVpfReport` |
| `ps05.engines.vista.vre.OpticalFlowTubeTracker` | Rank 03 mask → TamperingTube3D + jerk | `KeyframeLocalizationMask[]` + `FrameSequence` | `TamperingTube3D[]` |
| `ps05.engines.vista.vre.OsdPtsDriftChecker` | OSD clock vs PTS RANSAC regression | `FrameSequence` + `CCTVProfileConfig` | `OsdPtsDriftReport` |
| `ps05.engines.vista.vre.CfitsaIntegrityLedger` | WORM-hashed per-frame ledger + Rank 10 gate | All layer outputs + findings | `CfitsaIntegrityLedger` (sealed) |

All layers follow the `BaseAdapter` pattern (`Finding`, `RunContext`, `make_finding`, `open_reader` invariant) and emit schema-gated `Finding` records carrying full provenance.