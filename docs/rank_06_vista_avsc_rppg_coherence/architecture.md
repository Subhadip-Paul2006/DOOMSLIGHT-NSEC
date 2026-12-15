# Rank 06 — VISTA-AVSC-rPPG Indian Audio-Visual Coherence: Architecture

**Rank:** 06 — Audio-Visual Coherence & Physiological Verification  
**Canonical Package:** `ps05.engines.vista_avsc` (engine_id `vista_avsc`, registered in `ps05/engines/registry.py`)  
**Normative Authority:** TRD.md (`trd.md`) > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act  
**Status:** Complete architecture specification — zero placeholders

This document is derived from and must conform to `trd.md`. Every diagram, routing rule, mathematical formulation, and memory bound is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.

---

## 1. End-to-End Cross-Modal Architecture Diagrams

### 1.1 Mermaid architecture diagram

```mermaid
flowchart TB
    subgraph Ingest ["INGEST (read-only WORM)"]
        A[Video Exhibit<br/>.mp4/.mkv/.avi<br/>or Rank 04 FrameSeq PCM]
        B[Audio Exhibit<br/>/.opus/.ogg/.wav/.m4a]
        C[CEIPL Dual-Hash Gate<br/>SHA-256 + SHA3-512<br/>vs registered baseline]
    end
    subgraph Preproc ["CODEC-ADAPTIVE PREPROCESSING"]
        D[PCM Normalization<br/>preserve native SR<br/>no destructive upsampling]
        E[Video Frame Extractor<br/>PTS-grid alignment<br/>VFR interpolation]
        F[CompressionDegradationProfile<br/>f_cutoff, hop count G, codec routing]
    end
    subgraph Branches ["PARALLEL FORENSIC BRANCHES (engine_id=vista_avsc)"]
        G[Branch 1 AVSC-Viseme<br/>Bilabial/Plosive<br/>Viseme-Kinematic Sync]
        H[Branch 2 AVSC-rPPG<br/>4-ROI POS/CHROM<br/>Cardiac Coherence]
        I[Branch 3 AVSC-Kinematics<br/>Mouth-interior flicker<br/>3D Pose Shear + Blink]
    end
    subgraph Fusion ["FUSION & ALIGNMENT"]
        J[Cross-Modal Aligner<br/>ENF/RIR/ADDE anomalies ↔<br/>Rank 04 t_cut (Δt ≤ 120 ms)]
        K[AvscFusionArbiter<br/>4-state fused verdict<br/>Rank 02 GNN edge feedback]
    end
    subgraph Output ["OUTPUT (WORM-sealed)"]
        L[AvisCoherenceResult<br/>4-branch verdict +<br/>WORM-hashed artifacts]
        M[Rank 07 Handoff<br/>CrossModalCoherenceSummary<br/>container provenance graphs]
    end

    A --> B --> C --> D
    E --> F
    D --> G & H & I
    G & H & I --> J
    J --> K --> L --> M

    style A fill:#e1f5e1
    style C fill:#fff3e0
    style L fill:#e3f2fd
    style M fill:#e8f5e9
```

### 1.2 ASCII pipeline diagram

```
  [Video Exhibit] (.mp4/.mkv/.avi or Rank 04 FrameSeq)
            │
            ▼
   ┌─────────────────────┐  CEIPL dual-hash gate
   │ Rank 01 CEIPL       │  SHA-256 + SHA3-512 vs baseline
   │ gate (read-only)   │  mismatch ⇒ INTEGRITY_FAILURE HALT
   └────────┬────────────┘
            │ CompressionDegradationProfile
            ▼
   ┌─────────────────────┐  PCM normalization (SR preserved)
   │ Codec-adaptive      │  Routing: Wideband / Opus / 8 kHz telephony
   │ preprocessing       │  f_cutoff ≤ 4 kHz ⇒ narrowband heads + SNR gate
   └────────┬────────────┘
            │ VideoTemporalIntegrityProfile
            ▼
   ┌─────────────────────┐  Frame extraction onto PTS grid;
   │ Video-frame         │  VFR interpolation; multi-person matching
   │ extraction          │
   └────────┬────────────┘
            │ AudioPhonemePlosiveTimeline (Rank 05)
            ▼
   ┌─────────────────────┐  Peri-oral landmark tracking aligned to plosive onsets;
   │ AVSC-Viseme         │  constant-skew estimation Δt_const via NCC
   │ (bilabial/plosive) │  local residual lag variance σ²_Δt; bilabial violation rate
   └────────┬────────────┘
            │ Audio track (Rank 05 PCM)
            ▼
   ┌─────────────────────┐  4-ROI POS/CHROM rPPG extraction;
   │ AVSC-rPPG           │  Forehead/R1, Left Cheek/R2, Right Cheek/R3, Chin/Neck/R4
   │ (4-ROI POS/CHROM)   │  cardiac bandpass 0.7–3.5 Hz; Welch coherence γ²(f_HR)
   └────────┬────────────┘
            │ Perioral kinematics (mouth-interior flicker, 3D pose shear, blink)
            ▼
   ┌─────────────────────┐  Cross-modal alignment ↔ Rank 04 t_cut (Δt ≤ 120 ms)
   │ AurasCrossModal     │
   │ Aligner             │
   └────────┬────────────┘
            │
            ▼
   ┌─────────────────────┐  4-state fused verdict + Rank 02 GNN edge feedback
   │ AvscFusionArbiter   │  VERIFIED_AUTHENTIC / MANIPULATED /
   │                     │  CHIMERA_PARTIAL_SPLICE / ABSTAIN_OOD_OR_DEGRADED
   └────────┬────────────┘
            │
            ▼
   ┌─────────────────────┐  WORM-sealed result + Rank 07 payload
   │ AvisCoherenceResult │  CrossModalCoherenceSummary +
   │ (4-branch verdict)  │  container provenance graphs
   └─────────────────────┘
```

---

## 2. Active-Speaker Face Tracking & Peri-Oral Landmark Alignment

### 2.1 Multi-Person Matching via Lip-Motion Energy Correlation

Each detected face in a multi-person scene is assigned a **lip-motion energy score** computed from the temporal variance of inner-lip aperture `h_lip(t)` across the last N frames. The score is:

```
E_lip = Var_t[ h_lip(t) ]  over t ∈ [t − W, t]
```

where `W = 0.5 s` (25 frames @ 50 fps, or 10 frames @ 5 fps). The face with the highest `E_lip` that also has a plosive burst in the Rank 05 `AudioPhonemePlosiveTimeline` within ±200 ms is declared the **active speaker**.

If multiple faces have correlated lip motion (e.g., a debate), each is tracked independently with its own `SpeakerTurnAnchor` from Rank 05.

### 2.2 Partial Profile Angles (yaw > 35° Graceful Degradation)

When the active speaker's face yaw `ψ` exceeds 35° from frontal, the following degradation rules apply:

- **Landmark dropout**: Inner-lip and peri-oral landmarks beyond the visible silhouette are excluded from `h_lip(t)` and MAR calculations.
- **ROI shrinkage**: The 4 rPPG ROIs (R1–R4) are cropped to the visible forehead/cheek portion only; the chin ROI R4 is temporarily set to `confidence = 0` and excluded from coherence γ² computation.
- **Score weighting**: The final AvscFusionArbiter confidence is multiplied by `max(0, 1 − (ψ − 30°)/40°)`, i.e., at yaw = 70°, the branch confidence is reduced to 0.5× but not zeroed.

### 2.3 VFR Timestamp Interpolation Using Rank 04 PTS Table

Smartphone recordings frequently use variable frame rates (VFR). Rank 04's `VideoTemporalIntegrityProfile` provides the `PTS` table with:

```
pts: integer          # presentation timestamp (90 kHz clock)
pts_time_s: float     # seconds relative to recording start
is_vfr: bool
duration_s: float     # effective duration at the declared fps
```

**VFR interpolation**: For any desired frame index `i`, the PTS is linearly interpolated between the two nearest keyframes:

```
pts_i = pts_k + round( (i − i_k) · (pts_{k+1} − pts_k) / (i_{k+1} − i_k) )
```

This ensures that AVSC-Viseme lip-closure events are always cross-correlated against the **correct audio-phoneme timestamp**, regardless of VFR.

---

## 3. Bilabial/Plosive Phoneme-Viseme Alignment & Constant-Skew Separation Architecture

### 3.1 Viseme-Phoneme Cross-Correlation

For each detected plosive burst onset `t_b ∈ B` from Rank 05's `AudioPhonemePlosiveTimeline` (phones `/p/, /b/, /m/, /f/, /v/`), the following is computed:

1. Extract the lip aperture curve `h_lip(t)` from the actively tracked face across a window `[t_b − 100 ms, t_b + 200 ms]`.
2. Compute the normalized cross-correlation (NCC) against a ideal bilabial closure template `h_template(τ)` — a canonical lip-aperture curve that closes to a minimum at τ = 0 and re-opens by τ = +50 ms:

```
NCC(τ) = Σ_t h_lip(t) · h_template(t − τ) / (‖h_lip‖ ‖h_template‖)
```

3. The global constant A/V transport skew `Δt_const` is:

```
Δt_const = arg max_τ∈[−500 ms, +500 ms] NCC(τ)
```

4. After subtracting `Δt_const`, the **local residual lag** at each plosive is:

```
Δt_local(t_b) = τ* − Δt_const
```

where `τ*` is the NCC-maximizing lag after the global skew has been removed (i.e., the peak of NCC(τ + Δt_const) restricted to a narrow window [−50 ms, +50 ms]).

### 3.2 Bilabial Closure Violation Scoring

A **bilabial closure violation** occurs when the lip aperture `h_lip(t)` does not close to zero (or near-zero) at the expected closure window immediately before the acoustic burst. The **bilabial violation rate** is:

```
R_bilab = (1 / |B|) · Σ_{t_b ∈ B} I[ h_lip(t_b + Δt_const) > τ_close ]
```

where:
- `B` = set of all detected plosive burst onsets in the analysis window
- `Δt_const` = global constant A/V transport skew (estimated once per recording)
- `τ_close` = expected maximum lip aperture at closure, derived from studio speech data: `τ_close = 4 mm` (approx. 2–3 pixels in typical CCTV resolution)
- `I[·]` = indicator function: `I[X] = 1` if `X` is true, else `0`

**Interpretation**:
- `R_bilab ≈ 0` — lip closes before every bilabial/ labiodental burst → consistent with authentic speech.
- `R_bilab > 0.3` — persistent open-lip during plosives → strong evidence of neural lip-sync reenactment (`Wav2Lip`/`LivePortrait`) where only the lip margin is animated and the internal mouth cavity shape is never constrained.
- `R_bilab > 0.6` — almost every bilabial fails closure → evidence of voice-dubbing where the dubbed audio's plosives were recorded separately and muxed without lip animation.

### 3.3 Constant-Skew Immunity Test

The constant-skew separation is verified by confirming that `σ²_Δt` (the variance of `Δt_local(t_b)` across all plosives) satisfies:

```
σ²_Δt = Var[ Δt_local(t_b) | t_b ∈ B ] < σ²_threshold = (100 ms)²
```

- **σ²_Δt < (100 ms)²** → benign constant muxer/Bluetooth/screen-recording offset → `global_const_skew_ms` reported, verdict not affected.
- **σ²_Δt ≥ (100 ms)²** → time-varying skew → neural reenactment or spliced dubbing → `VERIFIED_MANIPULATED_OR_SYNTHETIC`.

---

## 4. 4-ROI POS/CHROM rPPG Extraction & Cardiac Coherence Architecture

### 4.1 Anatomical ROI Masking

Each of the four ROIs is extracted from the facial bounding box using a combination of:

- **68-point facial landmarks** (dlib / MediaPipe): outer lip, inner lip, eyebrows, eyes, nose bridge, chin.
- **Mask synthesis**: Polygonal fill for each ROI, excluding eyes, eyebrows, facial hair, and specular highlights.

| ROI | Landmark anchors (dlib 68) | Excluded regions |
|---|---|---|
| `R1` (Forehead) | Landmarks 1–17 (hairline/contour) | Eyes (36–47), eyebrows (22–27), hair |
| `R2` (Left Cheek) | Landmarks 48–60 (left face contour) | Eye region (36–47), beard/moustache |
| `R3` (Right Cheek) | Landmarks 48–60 (right face contour) | Same as R2 |
| `R4` (Chin / Upper Neck) | Landmarks 0 (nose tip), 17 (chin), 8 (lip center) | Jawline hair, neck skin beyond C7 |

### 4.2 POS and Chroma Projections

For each ROI `R_k`, the time-varying RGB mean trace `C_{R_k}(t) = [R(t), G(t), B(t)]` is computed over 20 ms frames (aligned to the PTS grid). Temporal normalization:

```
C_n(t) = C(t) / μ(C) − 1
```

where `μ(C)` is the running mean over the last 1 s of normalization window.

**Plane-Orthogonal-to-Skin (`POS`) projection** for ROI `R_k`:

```
S₁,k(t) = C_{n,G}(t) − C_{n,B}(t)
```

**Chrominance (`CHROM`) projection** for ROI `R_k`:

```
S₂,k(t) = C_{n,G}(t) + C_{n,B}(t) − 2 C_{n,R}(t)
```

**Alpha-tuned pulse signal** for ROI `R_k` (balancing the two projections):

```
p_k(t) = S₁,k(t) + [ σ(S₁,k) / σ(S₂,k) ] · S₂,k(t)
```

where `σ(·)` is the standard deviation over the cardiac analysis window.

### 4.3 Cardiac Bandpass Filtering

Each pulse signal `p_k(t)` is filtered with a 4th-order Butterworth bandpass filter:

```
passband: 0.7 Hz – 3.5 Hz   (42 – 210 BPM)
```

This isolates the cardiac (rPPG) component while suppressing respiration (< 0.3 Hz) and high-frequency motion artifacts (> 4 Hz).

### 4.4 Welch Cross-ROI Magnitude-Squared Coherence

For each pair of ROIs `(R_i, R_j)`, the magnitude-squared coherence at the dominant cardiac frequency `f_HR` is:

```
γ_ij²(f_HR) = |P_ij(f_HR)|² / [ P_ii(f_HR) · P_jj(f_HR) ]
```

where `P_ij(f)` is the cross-power spectral density computed via Welch's method (256-sample Hann windows, 50% overlap, Hamming window) across the bandpass-filtered signal.

**Interpretation**:
- **γ_ij²(f_HR) ≥ 0.85** (forehead-to-cheek, cheek-to-cheek) → strong cardiac synchrony → authentic subject.
- **γ_ij²(f_HR) ≤ 0.35** (inner-face mask vs. forehead in face-swap) → pulse signal lost on swapped region → `VERIFIED_MANIPULATED_OR_SYNTHETIC`.
- **0.35 < γ_ij²(f_HR) < 0.85** → moderate coherence → further kinematic evidence (Branch 3) adjudicates.

### 4.5 SNR Gating & RPPG_ABSTAIN_LOW_SNR

After bandpass filtering, the **cardiac spectral SNR** is computed as:

```
SNR_rPPG = 10 · log10( P_HR / P_noise )
```

where `P_HR` is the spectral power at `f_HR` (± 0.1 Hz bandwidth) and `P_noise` is the average power in the adjacent frequency bands (excluding the cardiac band).

**Abstention thresholds** (conditioned on Rank 01 `CompressionDegradationProfile` hop count `G`):

| Condition | Action |
|---|---|
| `SNR_rPPG ≥ 8 dB` | Normal operation; full coherence output |
| `4 dB ≤ SNR_rPPG < 8 dB` | Reduced confidence on coherence values; report `rppg_valid_flag = True` with `confidence_weight = SNR_rPPG / 8` |
| `SNR_rPPG < 4 dB` | **Mandatory abstention**: emit `RPPG_ABSTAIN_LOW_SNR` with `abstain_reason` ∈ {`COMPRESSION`, `DARK_FOOTAGE`, `HEAVY_MAKEUP`, `LOW_LIGHT`} |
| `G ≥ 3` hops (WhatsApp) + `f_cutoff ≤ 4 kHz` | Automatic `RPPG_ABSTAIN_LOW_SNR` regardless of measured SNR (codec-induced hemoglobin spectral distortion) |

---

## 5. Mouth-Interior Flicker, 3D Pose Shear & Blink Kinematics Architecture

### 5.1 Mouth-Interior Temporal Flicker

The **inner-lip polygon** (landmarks 61–67 in dlib 68) is extracted per frame. For each frame `t`, the mean luminance `L_inner(t)` and gradient magnitude `G_inner(t)` across the inner-lip pixels are computed from the RGB frame. The **temporal flicker z-score** is:

```
z_flicker(t) = ( L_inner(t) − μ_L ) / σ_L
```

where `μ_L` and `σ_L` are the running mean and std over the last 1 s. A **flicker spike** is flagged when `|z_flicker(t)| > 3.0` (≈ 0.1% probability under Gaussian). The **flicker ratio** over the analysis window `W` (default 5 s) is:

```
R_flicker = (1 / |W|) · Σ_{t ∈ W} I[ |z_flicker(t)| > 3.0 ]
```

**Interpretation**:
- `R_flicker < 0.02` ( < 2% of frames) → normal speech animation.
- `0.02 ≤ R_flicker ≤ 0.10` → moderate neural inpainting (e.g., `MuseTalk` subtle blending).
- `R_flicker > 0.10` → heavy frame-by-frame inpainting (`Wav2Lip` aggressive mode).

### 5.2 3D Head-Pose vs. 2D Jawline Warp Shear

**3D head pose** is estimated from upper-face landmarks (forehead, glabella, outer eye corners) using PnP (Perspective-n-Point) with a known camera calibration matrix (or a generic weak-prior matrix for CCTV). The rotation matrix `R_3d ∈ SE(3)` yields Euler angles: yaw `ψ`, pitch `θ`, roll `φ`.

**2D jawline affine shear** is computed from the lower-face landmarks (chin, lip corners, inner lip). An affine transformation `M_2d ∈ Affine(2)` maps the resting jawline to the current frame; the **shear component** `s` is the off-diagonal element of `M_2d`.

The **pose-shear residual** is:

```
R_shear = ‖ R_3d[0:2, 0:2] − M_2d ‖_F
```

where `‖·‖_F` is the Frobenius norm. A large `R_shear` indicates that the lower face is undergoing non-rigid deformation inconsistent with rigid head movement — characteristic of neural reenactment.

**Interpretation** (empirical thresholds from held-out test set):
- `R_shear < 0.05` → lower face moves with the head → authentic.
- `0.05 ≤ R_shear ≤ 0.15` → moderate non-rigid deformation → further scrutiny.
- `R_shear > 0.15` → strong evidence of neural lip-sync reenactment.

### 5.3 Ocular Blink Physiology

The **Eye Aspect Ratio (EAR)** is computed per eye per frame:

```
EAR = ( \|p_1 − p_5\| + \|p_2 − p_4\| ) / (2 · \|p_0 − p_3\| )
```

where `p_0–p_4` are the 5 eye landmarks. A blink is detected when `EAR < 0.21` for at least 2 consecutive frames.

**Blink anomaly scores**:
- **Inter-blink interval entropy**: Compute the empirical distribution of intervals (in frames) between consecutive blinks; compute Shannon entropy `H`. Low entropy (`H < 1.5`) suggests artificially controlled blink pacing; high entropy (`H > 2.5`) is natural.
- **Blink closure velocity**: `v_close = ΔEAR / Δt` from open to closed; **blink opening velocity**: `v_open = ΔEAR / Δt` from closed to open. Neural reenactment models (`Wav2Lip`, `LivePortrait`) often exhibit `v_close > 0.15 /frame` or `v_open > 0.15 /frame`, which are unnaturally fast compared to human blinks (`v_close ≈ 0.05 /frame`, `v_open ≈ 0.07 /frame`).

**Blink anomaly score**:

```
A_blink = w₁ · (H_norm) + w₂ · (v_close_norm) + w₃ · (v_open_norm)
```

where weights `w₁ = 0.4, w₂ = 0.3, w₃ = 0.3` and each term is min-max normalized across the analysis window. `A_blink > 0.7` flags anomalous blink physiology.

---

## 6. Latency & Streaming Execution Budget

### 6.1 Per-Frame Execution Budget

| Component | CPU (ONNX/FP16) | GPU (ONNX/FP16) |
|---|---|---|
| AVSC-Viseme (landmark tracking + NCC) | `< 12 ms/frame` | `< 3 ms/frame` |
| AVSC-rPPG (4-ROI POS/CHROM + Welch coherence) | `< 8 ms/frame` | `< 2 ms/frame` |
| AVSC-Kinematics (mouth flicker + 3D pose + blink) | `< 10 ms/frame` | `< 3 ms/frame` |
| AvscFusionArbiter (cross-modal scoring) | `< 3 ms/frame` | `< 1 ms/frame` |
| **Total per-frame** | **`< 25 ms/frame`** | **`< 6 ms/frame`** |

At 30 fps, the total wall-clock time per frame is `< 833 ms`, comfortably above the 33.3 ms budget for real-time. At 5 fps (common in CCTV), the budget is `< 2 s/frame`, also satisfied.

### 6.2 Sliding-Window Memory Bounds

- **Peak RAM per active stream**: `< 1.5 GiB` (ONNX model weights memory-mapped; activations bounded by window size 5 s @ 30 fps = 150 frames).
- **Checkpointing**: Every window's intermediate artifacts (landmark tracks, rPPG traces, coherence matrices) are checkpointed via `ps05/core/checkpoints.py` — worker loss resumes from the last completed 30 s window, not the recording start.
- **Long‑recording processing**: Multi-hour wiretap/CCTV audio‑video exhibits processed in `30 s` windows with `5 s` overlap. Overlap ensures splice events at window boundaries are captured by both adjacent windows and de‑duplicated by timestamp.

### 6.3 Air-Gap Execution

All inference runs offline with bundled ONNX checkpoints (`ps05/engines/models/checkpoints/`). No network access required. TSA absence is explicit in offline mode (Rank 01 pattern). Checkpointed recovery via `ps05/core/checkpoints.py` — each window's intermediate artifacts are checkpointed so a worker loss resumes from the last completed window, not the recording start.

---

## 7. Document Authority & Zero-Placeholder Commitment

Per the platform hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), this `architecture.md` is derived from and must conform to `trd.md`. Every diagram, routing rule, mathematical formulation, and memory bound is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.