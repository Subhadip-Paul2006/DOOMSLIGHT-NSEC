# Rank 05 — AURAS Indian Audio Enforcement: Architecture

**Rank:** 05 — Indian Audio Enforcement Layer  
**Canonical Package:** `ps05.engines.auras` (engine_id `auras`, registered in `ps05/engines/registry.py`)  
**Normative Authority:** TRD.md (`trd.md`) > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act  
**Status:** Complete architecture specification — zero placeholders

---

## 1. End-to-End Audio Forensics Architecture Diagrams

### 1.1 Mermaid architecture diagram

```mermaid
flowchart TB
    subgraph Ingest ["INGEST (read-only WORM)"]
        A[Audio Exhibit<br/>.opus/.ogg/.amr/.m4a/.wav<br/>or Rank 04 DemuxedAudioStreamRef PCM]
        B[CEIPL Dual-Hash Gate<br/>SHA-256 + SHA3-512<br/>vs registered baseline]
    end
    subgraph Preproc ["CODEC-ADAPTIVE PREPROCESSING"]
        C[PCM Normalization<br/>preserve native sample rate<br/>no destructive upsampling]
        D[Codec Routing<br/>Wideband >=16 kHz<br/>Opus 16-48 kHz<br/>8 kHz Indian telephony]
    end
    subgraph Branches ["PARALLEL FORENSIC BRANCHES (engine_id=aura s)"]
        E[Branch 1 ADDE<br/>Wav2Vec2-XLS-R +<br/>RawNet3/AASIST<br/>20 ms partial-spoof]
        F[Branch 2 AURAS-ENF50<br/>50/100/150/200 Hz<br/>Hilbert phase +<br/>Neyman-Pearson changepoint]
        G[Branch 3 ARE/AESL<br/>Blind T60/DRR +<br/>noise-floor KL/cosine<br/>splice localization]
        H[Branch 4 MVSI<br/>VAD + diarization +<br/>ECAPA-TDNN/WavLM<br/>per-turn drift]
    end
    subgraph Fusion ["FUSION & ALIGNMENT"]
        I[Cross-Modal Aligner<br/>ENF/RIR/ADDE anomalies ↔<br/>Rank 04 t_cut (Δt <= 120 ms)]
        J[Rank 02 CDVF 4-State Arbiter<br/>VERIFIED_AUTHENTIC /<br/>VERIFIED_MANIPULATED /<br/>CHIMERA_PARTIAL_SPLICE /<br/>ABSTAIN_OOD_OR_DEGRADED]
    end
    subgraph Output ["OUTPUT (WORM-sealed)"]
        K[AurasAudioForensicsResult<br/>4-branch verdict +<br/>WORM-hashed artifacts]
        L[Rank 06 Handoff<br/>AudioPhonemePlosiveTimeline +<br/>SpeakerTurnAnchors]
    end

    A --> B --> C --> D
    D --> E & F & G & H
    E & F & G & H --> I
    I --> J --> K --> L

    style A fill:#e1f5e1
    style B fill:#fff3e0
    style K fill:#e3f2fd
    style L fill:#e8f5e9
```

### 1.2 ASCII pipeline diagram

```
  [Audio Exhibit] (.opus/.ogg/.amr/.m4a/.wav or Rank 04 PCM)
            │
            ▼
   ┌──────────────────┐  CEIPL dual-hash gate
   │ Rank 01 CEIPL    │  SHA-256 + SHA3-512 vs baseline
   │ gate (read-only) │  mismatch ⇒ INTEGRITY_FAILURE HALT
   └────────┬─────────┘
            │ CompressionDegradationProfile
            ▼
   ┌──────────────────┐  PCM normalization (native SR preserved)
   │ Codec-adaptive   │  Routing: Wideband / Opus / 8 kHz telephony
   │ preprocessing    │  no destructive upsampling artifacts
   └────────┬─────────┘
            │
   ┌────────┼────────┬────────┬────────┐
   ▼        ▼        ▼        ▼        ▼
[ADDE]   [ENF50]  [ARE]    [MVSI]   [VAD/diarize]
Branch 1 Branch 2 Branch 3 Branch 4  (feeds Branch 4)
Wav2Vec2- 50/100/   Blind T60/    ECAPA-TDNN/
XLS-R +   150/200   DRR + noise-  WavLM per-turn
RawNet3/  Hz ENF    floor KL/     embedding drift
AASIST    phase     cosine        + spoof agg
          tracker   divergence
   │        │        │        │
   └────────┴────────┴────────┘
            │
            ▼
   ┌──────────────────┐  Cross-modal alignment
   │ AurasCrossModal  │  ENF/RIR/ADDE anomalies ↔ Rank 04 t_cut
   │ Aligner          │  within Δt <= 120 ms
   └────────┬─────────┘
            │
            ▼
   ┌──────────────────┐  Rank 02 CDVF 4-state fused verdict
   │ CDVF Arbiter     │  VERIFIED_AUTHENTIC / MANIPULATED /
   │                  │  CHIMERA_PARTIAL_SPLICE / ABSTAIN_OOD
   └────────┬─────────┘
            │
            ▼
   ┌──────────────────┐  WORM-sealed result + Rank 06 payload
   │ AurasAudio       │  AudioPhonemePlosiveTimeline +
   │ ForensicsResult  │  SpeakerTurnAnchors
   └──────────────────┘
```

---

## 2. Codec-Adaptive Preprocessing & Indian Telephony Routing

Dynamic routing based on Rank 01's `CompressionDegradationProfile`:

- **Wideband (`>= 16 kHz` WAV/FLAC/AAC):** Native PCM passed through unaltered. Full-band ADDE (Wav2Vec2-XLS-R layers 4–12) and full ENF harmonic set (50/100/150/200 Hz) active. Peak read buffer bounded at 1 MiB per active stream (TRD § 19 / REO-004).
- **WhatsApp/Telegram (`Opus` 16–48 kHz):** Opus decoded to PCM at the Opus-native sample rate (48 kHz internal, output at source rate). No upsampling to avoid introducing spectral images that mimic vocoder artifacts. `f_cutoff` read from `CompressionDegradationProfile.audio_bandwidth`.
- **Narrowband Indian Telephony (`8 kHz` AMR-NB/GSM/PSTN):** PCM at 8 kHz native. ADDE switches to narrowband-calibrated heads (RawNet3/AASIST retrained on 8 kHz Indian regional speech). ENF harmonic set reduced to 100/150/200 Hz (50 Hz fundamental below the 8 kHz brickwall and typically attenuated by the handset); 50 Hz tracked only if SNR >= 6 dB, else `ENF_ABSENT_BATTERY_OR_OUTDOOR`. `f_cutoff <= 4 kHz` triggers narrowband conformal abstention thresholds in Rank 02 CDVF.

Routing decision is deterministic from `CompressionDegradationProfile` — no heuristic on filename or extension (AGENTS.md Invariant 3 analogue for audio: no single signal suffices).

---

## 3. Multilingual `Wav2Vec2-XLS-R` + `AASIST` Spectro-Temporal Graph Architecture

### 3.1 Frontend

`Wav2Vec2-XLS-R-300M` (300M parameters, 560k hours multilingual speech) frozen encoder, LoRA-adapted (rank 8, alpha 16) on Indian-accented and code-switched speech across Hindi, Indian English, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu. Multi-layer weighted feature aggregation from transformer layers 4–12 — these layers capture acoustic/vocoder artifacts best for deepfake detection per empirical ablation.

### 3.2 Backend

Raw-waveform `RawNet3` processes the same PCM in parallel, producing a complementary time-frequency representation. `AASIST` (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention) consumes heterogeneous graph nodes:
- **Spectral nodes (S):** log-mel spectrogram patches at 20 ms resolution.
- **Temporal nodes (T):** RawNet3 frame-level embeddings at 20 ms resolution.

Heterogeneous attention message passing:
- Spectral→temporal attention: `α^S→T_ij = softmax_k(LeakyReWL(W_s h_j + W_t h_i + W_e e_ji))`
- Temporal→spectral attention: symmetric, with edge attributes `e_ji` encoding temporal distance and spectral proximity.

Output: clip-level calibrated logit + 20 ms frame-level partial-spoof localization logits. Partial-spoof loss:
`L_ADDE = L_clip + λ_frame · L_partial_20ms`

where `L_clip` is focal loss over clip authenticity, `L_partial_20ms` is per-frame binary cross-entropy with focal weighting on the 20 ms grid, and `λ_frame = 0.3`.

### 3.3 Codec-adaptive threshold

When `f_cutoff <= 4 kHz` (8 kHz AMR/GSM), the clip-level threshold shifts from `τ_wideband = 0.50` to `τ_narrowband = 0.65` to suppress codec-brickwall false positives. When audio SNR < 8 dB, mandatory abstention `ABSTAIN_OOD_OR_DEGRADED` per Rank 02 CDVF.

---

## 4. Multi-Harmonic 50 Hz ENF Extraction & Phase Continuity Architecture

### 4.1 Filter bank

Narrowband IIR/FIR bandpass filter banks centered at `k · 50 Hz` for `k ∈ {1, 2, 3, 4}` (50 Hz, 100 Hz, 150 Hz, 200 Hz), each with `± 0.5 Hz` passband. Order-8 Butterworth IIR (zero-phase via `filtfilt`) or linear-phase FIR (641 taps, Hamming window) selected by recording duration: IIR for real-time streaming, FIR for batch forensic analysis where phase linearity matters.

### 4.2 Decimation & SNR weighting

After filtering, decimate to 400–1000 Hz (integer decimation factor `D = floor(fs / 1000)`). Compute per-harmonic SNR `w_k` from the ratio of harmonic-band energy to adjacent-band noise floor energy. SNR-weighted harmonic selection: harmonics with `SNR < 3 dB` are down-weighted; harmonics with `SNR < 1 dB` are excluded.

### 4.3 Instantaneous frequency & phase

Analytic signal for harmonic `k`:
`z_k(t) = x_k(t) + jℋ{x_k(t)}` where `ℋ` is the Hilbert transform.

Instantaneous frequency:
`f_k(t) = (1/2π) · d/dt arg(z_k(t))` estimated via central difference on unwrapped phase.

SNR-weighted combined instantaneous frequency:
`f̂_ENF(t) = (Σ_k w_k · f_k(t) / k) / (Σ_k w_k)`

Wrapped phase discontinuity statistic per harmonic:
`Δφ_k(t) = wrap(φ_k(t) − φ_k(t − Δt))`

Neyman-Pearson changepoint threshold:
`τ_Δφ = σ_φ · Φ⁻¹(1 − α/2)` where `σ_φ` is the phase noise std from silent segments, `α = 0.01` (99% confidence). A splice is flagged when `|Δφ_k(t)| > τ_Δφ` for ≥2 harmonics within a 200 ms window.

### 4.4 Cross-modal alignment

ENF phase-jump timestamps `t_aud` are cross-locked against Rank 04 `VideoTemporalIntegrityProfile` cut timestamps `t_cut`. Coincidence: `|t_aud − t_cut| <= 120 ms` ⇒ `aligned_video_cut_flag = True`, feeding the `PartialSpoofSegment` and `AcousticSpliceEvent` schemas.

### 4.5 ENF absent handling

If no harmonic exceeds `SNR >= 6 dB` across the full recording, `enf_present_flag = False` with status `ENF_ABSENT_BATTERY_OR_OUTDOOR`. This is a graceful abstention, not a splice alarm — battery-powered outdoor recordings legitimately lack mains hum.

---

## 5. Blind Room Impulse (T60/DRR), Noise-Floor & MVSI Architecture

### 5.1 VAD-guided segmentation

Energy-based VAD on 20 ms frames with hysteresis (speech onset +6 dB above noise floor, offset −6 dB). Pause/speech segmentation feeds both the noise-floor estimator and the reverberation estimator.

### 5.2 Blind T60 / DRR

Maximum-likelihood reverberation decay slope estimation from speech-offset frames (Schroeder integration reversed). `T60` estimated from the slope of the energy decay curve: `T60 = −60 / slope` where slope is in dB/s. DRR computed as the ratio of direct-path energy (first 50 ms) to reverberant energy (tail).

Abrupt `T60`/`DRR` shifts between consecutive speech segments indicate a room change — a manual splice signature.

### 5.3 Noise-floor divergence

Sliding-window background noise-floor log-mel covariance matrices `Σ(t1)`, `Σ(t2)` over non-speech frames. Splice divergence:
`D_env(t1, t2) = 0.5 · (KL(Σ(t1) ‖ Σ(t2)) + KL(Σ(t2) ‖ Σ(t1)))`

Divergence spike above threshold `τ_env` (calibrated per codec stratum) flags an `AcousticSpliceEvent` with `start_ms`, `end_ms`, `t60_before_sec`, `t60_after_sec`, `noise_floor_divergence`, `confidence`.

### 5.4 MVSI speaker integrity

VAD + speaker diarization (ECAPA-TDNN embeddings + spectral clustering). Per-speaker-turn:
- Embedding drift score: cosine distance between turn embedding and speaker's running centroid; drift > threshold ⇒ `voice_conversion_drift`.
- Formant/pitch micro-jitter: F0 contour and formant trajectory jitter within a turn; anomalies flag synthetic insertion.
- Per-turn aggregation: independent `ADDE` spoof probability, `ARE` room cluster ID, `ENF` phase continuity status.

Output: `SpeakerTurnIntegrity[]` — one record per diarized speaker turn.

---

## 6. Latency, Air-Gap & Long-Recording Streaming Architecture

### 6.1 Sliding-window chunked processing

Multi-hour wiretap/CCTV audio streams processed in `30 s` windows with `5 s` overlap. Overlap ensures splice events at window boundaries are captured by both adjacent windows and de-duplicated by timestamp. Each window runs all four branches in parallel (GPU for ADDE/MVSI, CPU for ENF50/ARE).

### 6.2 Inference budget

- **GPU (ONNX/FP16):** `< 0.15x` real-time — a 1-hour recording processes in `< 9 minutes`.
- **CPU:** `< 0.6x` real-time — a 1-hour recording processes in `< 36 minutes`.

### 6.3 Memory bounds

Bounded read surface: each adapter re-opens its own reader via `BaseAdapter.open_reader(handle)` (TRD § 23.17 / REO-014). Peak application read buffer per active stream at most 1 MiB (excluding storage driver buffers). ONNX model weights memory-mapped; activations bounded by window size.

### 6.4 Air-gap execution

All inference runs offline with bundled ONNX checkpoints (`ps05/engines/models/checkpoints/`). No network access required. TSA absence is explicit in offline mode (Rank 01 pattern). Checkpointed recovery via `ps05/core/checkpoints.py` — each window's intermediate artifacts are checkpointed so a worker loss resumes from the last completed window, not the recording start.

---

## 7. Document Authority & Zero-Placeholder Commitment

Per the platform hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), this `architecture.md` is derived from and must conform to `trd.md`. Every diagram, routing rule, mathematical formulation, and memory bound is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.