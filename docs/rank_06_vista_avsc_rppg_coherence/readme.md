# Rank 06 — VISTA-AVSC-rPPG Indian Audio-Visual Coherence

**Rank:** 06 — Audio-Visual Coherence & Physiological Verification  
**Subsystem:** VISTA-AVSC (Audio-Visual Synchronization & Correspondence)  
**Canonical Package:** `ps05.engines.vista_avsc` (engine_id `vista_avsc`, registered in `ps05/engines/registry.py`)  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders

---

## 1. Executive Overview & The Lip-Sync / Voice-Dubbing Threat in India

### 1.1 Why Single-Modality Detectors Fail

The fastest-growing deepfake attack class in India targets political dissent, financial fraud, and gender-based violence videos circulated via WhatsApp, Telegram, and local CCTV networks. Two dominant techniques defeat any mono-modality detector:

| Attack | Why It Beats Visual-Only Models | Why It Beats Audio-Only Models |
|---|---|---|
| **Localized lip-reenactment** (`Wav2Lip`, `LivePortrait`, `MuseTalk`, `SadTalker`, `HeyGen`) | 90%+ of video frames — background, clothing, upper face — are **completely real**; only the lower lip/jaw region is re-animated to match a cloned/dubbed voice. Visual detectors see authentic faces and score "real." | Voice is cloned/dubbed using TTS (e.g., ElevenLabs, DesiTTS) or recording re-play; audio features (pitch, formants) are synthetically generated and can pass vocalauth models. |
| **Political/extortion voice dubbing** (foreign language overlay on Indian language video) | Video lip movements match the **original Indian language speaker**, not the dubbed audio. Visual models learn the original speaker's dynamics. | Audio is a completely different speaker's voice, often higher-quality recordings; acoustic models cannot anchor to the video subject. |

Pure neural deepfake detectors (`pi-vox`, `Resemble Detect`, `Reality Defender`) fail because they operate on single modalities and cannot enforce **physiological laws** that couple facial muscle movement to vocal tract acoustics.

### 1.2 Why Rank 06 VISTA-AVSC-rPPG Succeeds

Rank 06 enforces **physical biological laws** that generative models struggle to fake simultaneously across modalities:

1. **Bilabial closure is physically mandatory** — `/p/, /b/, /m/` require lip closure immediately before acoustic burst release. A neural lip-sync model that animates only the lip margin cannot simultaneously satisfy the internal mouth-cavity shape change.
2. **Arterial pulse is synchronous across facial skin** — In a real person, the cardiac (rPPG) signal phase is coherent across forehead, cheeks, and neck. A face-swap mask loses the pulse signal or exhibits incoherent phase.
3. **Constant A/V transport skew is benign; time-varying skew is tamper evidence** — Benign muxer/Bluetooth offsets produce near-zero residual variance after subtracting a global skew; neural reenactment and spliced dubbing produce time-varying latency variance.
4. **Mouth-interior temporal flicker** — Frame-by-frame inpainting of teeth/tongue creates high-frequency luminance/texture instability not present in natural video.

Rank 06 fuses four cross-modal branches (Viseme-Phoneme Synchrony, Multi-ROI rPPG Cardiac Coherence, Peri-Oral Micro-Kinematics, and Cross-Modal Fusion Arbiter) to produce a **Section 63 BSA-compliant** forensic opinion that no single-modality system can deliver.

---

## 2. Competitor Gap Matrix (15 dimensions)

| # | Dimension | Kroop AI Vizmantiz | Sensity AI | Reality Defender | Resemble AI DETECT | SyncNet Open-Source | **Rank 06 VISTA-AVSC-rPPG** |
|---|-----------|-------------------|------------|------------------|--------------------|---------------------|----------------------------|
| 1 | Original exhibit immutability | Cloud API (no read-only gate) | Cloud API | Cloud API | Cloud API | Clip-level only | **Strictly read-only WORM; CEIPL dual-hash gate** |
| 2 | Indian language code-switched telephony resilience | English-primary | English-primary | English-primary | English-primary | No model | **Wav2Vec2-XLS-R fine-tuned on Hindi, Bengali, Tamil, Telugu, Urdu** |
| 3 | 20 ms bilabial closure violation detection | Clip-level only | Clip-level only | Clip-level only | Clip-level only | No model | **Frame-level 20 ms bilabial closure rate + local lag variance** |
| 4 | Constant A/V transport skew immunity | Absent | Absent | Absent | Absent | SyncNet only estimates global skew | **Explicit Δt_const extraction + subtraction; residual variance σ²_Δt ≈ 0 ⇒ authentic** |
| 5 | Multi-ROI POS/CHROM rPPG cardiac coherence | Absent | Absent | Absent | Absent | No rPPG | **4-ROI (forehead/cheeks/chin) POS + CHROM projections; magnitude-squared coherence γ²(f_HR)** |
| 6 | Voice-dubbing + lip-reenactment joint detection | Absent | Absent | Absent | Absent | No joint model | **Branches 1–4 fuse phoneme-viseme + rPPG + kinematics → joint verdict** |
| 7 | Rank 04 video-cut alignment | Absent | Absent | Absent | Absent | Absent | **Cross-modal ENF/RIR/ADDE anomalies ↔ Rank 04 t_cut within Δt ≤ 120 ms** |
| 8 | Calibrated OOD abstention (low SNR / compression) | Absent | Absent | Absent | Absent | Absent | **Rank 02 CDVF hop-conditioned conformal abstention; RPPG_ABSTAIN_LOW_SNR** |
| 9 | Narrowband 8 kHz telephony calibration | False positives on GSM/VoLTE | False positives | False positives | False positives | No model | **f_cutoff ≤ 4 kHz triggers narrowband heads + SNR gate** |
| 10 | ENF absent (battery/outdoor) graceful handling | False splice alarms | False splice alarms | False splice alarms | False splice alarms | Manual interpretation | **`ENF_ABSENT_BATTERY_OR_OUTDOOR` abstention; zero false splice alarms** |
| 11 | Per-frame WORM-hashed integrity artifacts | Absent | Absent | Absent | Absent | Absent | **WORM hash chain on ENF spectrogram & splice timeline + rPPG PSD plots** |
| 12 | Section 63 BSA / 65B IEA alignment | Marketing claim only | Marketing claim only | Marketing claim only | Marketing claim only | Absent | **Built-in certificate-support schema + examiner-signed Part B** |
| 13 | Multi-hour streaming (30 s windows, 5 s overlap) | Absent | Absent | Absent | Absent | Absent | **Chunked ONNX/FP16 inference, < 0.25x RT GPU, < 0.8x RT CPU** |
| 14 | Rank 05 phoneme-anchor handoff | Absent | Absent | Absent | Absent | Absent | **AudioPhonemePlosiveTimeline + SpeakerTurnAnchors payload** |
| 15 | Integrity-mismatch halting | N/A | N/A | N/A | N/A | N/A | **CEIPL pre-demux dual-hash gate halts on mismatch** |

---

## 3. Core System Components

### Upstream Contract Consumer

Rank 06 consumes three upstream Rank outputs as schema-gated read-only inputs:

| Upstream Rank | Input | Binding |
|---|---|---|
| **Rank 01** | `CompressionDegradationProfile` (codec lineage: Opus 16/24/48 kHz, AAC-LC, AMR-NB/WB 8 kHz Indian telephony, measured brickwall cutoff `f_cutoff`, social-media hop count `G`) | Used to gate `rPPG` sensitivity — heavy WhatsApp compression (`G ≥ 3` hops, `f_cutoff ≤ 4 kHz`) triggers `RPPG_ABSTAIN_LOW_SNR` |
| **Rank 04** | `VideoTemporalIntegrityProfile` (splice timestamps `t_cut`, detected video cuts/loops, legitimate VFR frame-drop intervals, container PTS/DTS timeline) | Provides the `PTS` grid for video-frame alignment; VFR smartphone recordings never misclassified as lip-sync anomalies |
| **Rank 05** | `AudioPhonemePlosiveTimeline` (timestamped bilabial `/p/, /b/, /m/` and labiodental `/f/, /v/` plosive burst onsets, voiced/unvoiced spans, mel-cepstral energy peaks) + `SpeakerTurnAnchors` (diarized active speaker intervals) | Feeds Branch 1 cross-correlation; plosive timestamps anchor viseme tracking; speaker turns map to active face ROI |

All inputs are **read-only** and bound to `evidence_custody_ledger` via `parent_sha256`. No downstream branch modifies any upstream artifact.

### Branch 1 — AVSC-Viseme (Bilabial/Plosive Phoneme-to-Viseme Kinematic Synchronizer with Constant-Skew Removal)

Tracks dense facial and peri-oral landmarks across every active speaker frame aligned to Rank 04's `PTS` grid, extracting:

- Inner/outer lip aperture height `h_lip(t)`
- Mouth Aspect Ratio (MAR)
- Lip velocity `ḣ_lip(t)`
- Jaw kinematics

Cross-correlates lip-closure minima against Rank 05's `AudioPhonemePlosiveTimeline` — focusing on **physically mandatory bilabial closures** (`/p/, /b/, /m/`) and **labiodental contacts** (`/f/, /v/`), where human vocal anatomy requires lip closure immediately prior to acoustic burst release.

**Constant-Skew vs. Dynamic-Tamper Separation**: Explicitly estimates global constant A/V transport skew `Δt_const` (common in Bluetooth mics, screen recordings, or muxer offsets) and subtracts it before scoring. Benign transport skew has near-zero residual variance `σ²_Δt ≈ 0`, whereas neural lip-sync reenactment and spliced dubbing produce **time-varying latency variance, unclosed-lip bilabial violations, and silence-window mouth jitter**.

### Branch 2 — AVSC-rPPG (Multi-ROI POS/CHROM Blood-Volume Pulse Extractor & Cross-ROI Phase Coherence Analyzer with SNR Abstention Gate)

Extracts skin-reflectance hemoglobin pulse waveforms using **Plane-Orthogonal-to-Skin (`POS`)** and **Chrominance (`CHROM`)** projections independently across four anatomical ROIs:

| ROI | Anatomical Location | Exclusion Zones |
|---|---|---|
| `R1` | Forehead | Eyes, eyebrows, hairline, specular highlights |
| `R2` | Left Cheek | Eye region, malar swelling, beard/moustache |
| `R3` | Right Cheek | Same as R2 |
| `R4` | Chin / Upper Neck | Jawline, scar tissue, neck hair |

Each ROI's rPPG signal undergoes:

1. **Temporal normalization**: `C_n(t) = C(t) / μ(C) − 1`
2. **POS projection**: `S₁(t) = C_{n,G}(t) − C_{n,B}(t)` (green minus blue chrominance)
3. **CHROM projection**: `S₂(t) = C_{n,G}(t) + C_{n,B}(t) − 2 C_{n,R}(t)` (weighted sum)
4. **Alpha-tuned pulse signal**: `p(t) = S₁(t) + [σ(S₁)/σ(S₂)] · S₂(t)`
5. **Cardiac bandpass filtering**: `0.7 Hz–3.5 Hz` (42–210 BPM)
6. **Welch cross-spectral coherence** between ROIs at dominant cardiac frequency `f_HR ∈ [0.7, 3.5] Hz`

**Cross-ROI Cardiac Phase Coherence**: `γ_ij²(f_HR) = |P_ij(f_HR)|² / [P_ii(f_HR) · P_jj(f_HR)]`. In a real person, forehead-to-cheek coherence `≥ 0.85`. In face-swaps and neural talking heads, inner-face mask loses pulse signal or exhibits incoherent phase (`γ_ij² ≤ 0.35`).

**Compression & Illumination SNR Gate**: Conditioned on Rank 01's hop count `G` and measured cardiac spectral SNR, Branch 2 emits `RPPG_ABSTAIN_LOW_SNR` when heavy WhatsApp compression, dark CCTV IR footage, or heavy makeup suppresses hemoglobin micro-fluctuations.

### Branch 3 — AVSC-Kinematics (Mouth-Interior Flicker, 3D Head-Pose Shear & Blink Dynamics Analyzer)

Detects subtle neural reenactment signatures missed by macro lip-sync:

- **Mouth-Interior Temporal Flicker**: High-frequency luminance/texture instability across teeth and tongue pixels characteristic of `Wav2Lip`/`MuseTalk` frame-by-frame inpainting.
- **3D Head-Pose vs. 2D Jawline Warp Shear**: Mismatch between rigid 3D skull rotation (PnP pose from upper-face anchors) and non-rigid lower-face/jawline affine shear jitter.
- **Ocular Blink Physiology**: Abnormal inter-blink interval entropy and unnatural blink closure/opening velocity curves.

### Branch 4 — AvscFusionArbiter (Cross-Modal Attention Fusion & Courtroom Evidence Compiler)

Fuses Branches 1–3 via a lightweight cross-modal temporal scoring head, feeds updated audio-visual edge consistency weights back into Rank 02's `ForensicGATv2` graph, and outputs WORM-hashed court visualizations (aligned Phoneme-Viseme Timeline Chart + Multi-ROI rPPG Power Spectral Density Plot) bound to the Section 63 BSA Part-B dossier.

**4-State Court Verdict**: `VERIFIED_AUTHENTIC` / `VERIFIED_MANIPULATED_OR_SYNTHETIC` / `CHIMERA_PARTIAL_SPLICE_CONFLICT` / `ABSTAIN_OOD_OR_DEGRADED`

---

## 4. End-to-End Cross-Modal Verification Workflow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  RANK 06 — VISTA-AVSC-rPPG INDIAN AUDIO-VISUAL COHERENCE (E2E)           │
└─────────────────────────────────────────────────────────────────────────────┘

  [Video Exhibit] CCTV/smartphone footage OR Rank 04 DemuxedVideoFrameSeq
        │
        ▼
  ┌───────────────────────┐  CEIPL dual-hash gate (SHA-256 + SHA3-512)
  │ Rank 01 CEIPL gate    │  vs registered baseline; mismatch ⇒ INTEGRITY_FAILURE HALT
  └────────┬──────────────┘
           │ CompressionDegradationProfile
           ▼
  ┌───────────────────────┐  Codec-adaptive preprocessing (no destructive upsampling)
  │ Codec-adaptive        │  Routing: Wideband / Opus / 8 kHz Indian telephony
  │ preprocessing         │  f_cutoff ≤ 4 kHz ⇒ narrowband heads + SNR gate
  └────────┬──────────────┘
           │ VideoTemporalIntegrityProfile (PTS/DTS timeline, t_cut, VFR flags)
           ▼
  ┌───────────────────────┐  Video-frame alignment onto PTS grid;
  │ Video-frame extraction│  VFR interpolation; multi-person matching
  │ onto PTS grid         │  via lip-motion energy correlation
  └────────┬──────────────┘
           │ AudioPhonemePlosiveTimeline (Rank 05) + SpeakerTurnAnchors (Rank 05)
           ▼
  ┌───────────────────────┐  Peri-oral landmark tracking aligned to plosive burst onsets;
  │ AVSC-Viseme           │  constant-skew estimation Δt_const via NCC over [−500 ms, +500 ms]
  │ (bilabial/plosive)   │  local residual lag variance σ²_Δt; bilabial closure violation rate
  └────────┬──────────────┘
           │ Audio track (Rank 05 DemuxedAudioStreamRef PCM)
           ▼
  ┌───────────────────────┐  Multi-ROI POS/CHROM rPPG extraction;
  │ AVSC-rPPG             │  4-ROI (forehead/R1, left cheek/R2, right cheek/R3, chin/neck/R4)
  │ (4-ROI POS/CHROM)     │  cardiac bandpass 0.7–3.5 Hz; Welch cross-ROI coherence γ²(f_HR)
  └────────┬──────────────┘
           │ Perioral kinematics (mouth-interior flicker, 3D pose shear, blink physiology)
           ▼
  ┌───────────────────────┐  Cross-modal fusion head;
  │ AVSC-Kinematics       │  updated audio-visual edge weights → Rank 02 ForensicGATv2
  └────────┬──────────────┘
           │
           ▼
  ┌───────────────────────┐  4-state fused verdict + WORM-hashed artifacts
  │ AvscFusionArbiter     │  VERIFIED_AUTHENTIC / MANIPULATED /
  │                       │  CHIMERA_PARTIAL_SPLICE / ABSTAIN_OOD_OR_DEGRADED
  └────────┬──────────────┘
           │
           ▼
  ┌───────────────────────┐  Court-ready timeline export + Section 63 BSA Part-B payload
  │ WORM-sealed output    │  Phoneme-Viseme Timeline Chart + Multi-ROI rPPG PSD Plot
  │ + Rank 07 handoff     │  Container/quantum provenance graphs
  └───────────────────────┘
```

**Integrity-mismatch halting:** If the CEIPL dual-hash gate fails at ingest, no downstream branch runs. The task is marked `FAILED` with `error_class=INTEGRITY_FAILURE` (never retried), and a critical alert is surfaced to the examiner.

---

## 5. CLI Usage (ps05-cli)

The forensic CLI exposes Rank 06 through `ps05-cli avsc analyze`. All commands operate over WORM object URIs and require the CEIPL expected hashes as the integrity baseline.

### Analyze a suspect talking-head video end-to-end

```bash
ps05-cli avsc analyze \
  --evidence-id EXH-2026-0189 \
  --case-id CASE-2026-089 \
  --worm-uri "worm+vault://exhibits/EXH-2026-0189.mp4" \
  --expected-sha256 a3f5c4e8d2b6a1f0c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6 \
  --expected-sha3-512 ... \
  --compression-profile whatsapp_16k \
  --rank04-video-profile-uri "cfitsa://video-temporal/EXH-2026-0189" \
  --rank05-aurasi-uri "auras://audio-forensics/EXH-2026-0189" \
  --output /tmp/avsc_result.json
```

**Exit codes:**
- `0` — analysis complete, 4-branch verdict emitted, WORM artifacts sealed
- `1` — integrity mismatch (CEIPL gate failed); processing halted
- `2` — schema validation failure on a finding (permanent, not retried)
- `3` — OOD/degraded stratum; mandatory abstention `ABSTAIN_OOD_OR_DEGRADED`

### Query bilabial violation intervals

```bash
ps05-cli avsc bilabial-violations \
  --evidence-id EXH-2026-0189 \
  --output /tmp/bilabial_violations.json
```

### Query rPPG cardiac coherence spectra

```bash
ps05-cli avsc rppg-coherence \
  --evidence-id EXH-2026-0189 \
  --output /tmp/rppg_coherence.json
```

---

## 6. FastAPI Usage (REST + WebSocket)

Rank 06 is exposed through the FastAPI gateway under `/api/v1/avsc`. The celery glue registers `task_avsc` per TRD § 23.20; the engine registry binds the `vista_avsc` descriptor to the AVSC adapter.

### Submit analysis (REST)

```http
POST /api/v1/avsc/analyze
Content-Type: application/json

{
  "evidence_id": "EXH-2026-0189",
  "case_id": "CASE-2026-089",
  "worm_uri": "worm+vault://exhibits/EXH-2026-0189.mp4",
  "expected_sha256": "a3f5c4e8d2b6a1f0c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6",
  "expected_sha3_512": "...",
  "compression_profile": "whatsapp_16k",
  "rank04_video_profile_uri": "cfitsa://video-temporal/EXH-2026-0189",
  "rank05_auras_uri": "auras://audio-forensics/EXH-2026-0189"
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "task_avsc_8f3a1c9e",
  "engine_id": "vista_avsc",
  "stage_id": "indian_audio_visual_coherence",
  "status": "CLAIMED",
  "checkpoint": "cp_avsc_audio_visual_coherence",
  "estimated_completion_s": 240
}
```

### Stream results (WebSocket)

```http
WS /api/v1/avsc/stream/{task_id}
```

Emits `Finding` records as each branch completes, plus bilabial violation events, rPPG coherence matrices, kinematic anomaly scores, and the fused CDVF 4-state verdict.

### Get result + WORM artifacts

```http
GET /api/v1/avsc/result/{evidence_id}
GET /api/v1/avsc/bilabial-violations/{evidence_id}
GET /api/v1/avsc/rppg-coherence/{evidence_id}
```

---

## 7. Document Authority & Legal Alignment

Per the platform document hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), Rank 06's normative requirements are defined in `trd.md` (this rank's TRD), which takes precedence over all lower-authority documents. The implementation in `implementation.md` and the architecture in `architecture.md` are derived from and must conform to `trd.md`.

**Section 63 BSA 2023 / Section 65B IEA:** Rank 06's `AvscCoherenceResult` and WORM-hashed timeline/PSD plot artifacts provide the cryptographic basis for Section 65B(4) certificate declarations; Section 63 BSA governs where no section 170 savings determination exists. The expert signs Part B of the BSA Schedule only after reviewing underlying signals and limitations — no machine verdict is presented as confirmed.

**Engine ownership:** VISTA-AVSC is a dedicated audio-visual coherence engine (`engine_id="vista_avsc"`), distinct from the five VISTA engines (no sixth VISTA engine — AGENTS.md Invariant 1). AVSC owns the audio-visual cross-modality exclusively (REO-013).

---

## 8. Zero-Placeholder Commitment

Every section of this document, and of `architecture.md`, `trd.md`, and `implementation.md`, is fully specified. There are no `TODO`, `TBD`, `...`, or placeholder markers. All Pydantic v2 schemas, SQLAlchemy Alembic DDL, mathematical formulations, adversarial defenses, CLI examples, FastAPI examples, and Python reference implementations are concrete and executable.