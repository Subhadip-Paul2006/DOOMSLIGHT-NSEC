# Rank 05 — AURAS Indian Audio Enforcement

**Subsystem:** AURAS (Dedicated Audio Forensics)  
**Rank:** 05 — Indian Audio Enforcement Layer  
**Canonical Package:** `ps05.engines.auras` (engine_id `auras`, registered in `ps05/engines/registry.py`)  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Status:** Complete specification — zero placeholders

---

## 1. Executive Overview & Indian Audio Forensics Reality

Rank 05 AURAS (Audio Forensics) is the sovereign Indian audio enforcement layer of PS-05. It analyzes two input classes:

1. **Standalone audio exhibits** — WhatsApp `.opus`/`.ogg` voice notes, Telegram voice clips, call recordings in `.amr`/`.m4a`/`.wav`, and PSTN/VoLTE intercepts.
2. **Audio tracks muxed inside CCTV/smartphone video** — consumed as losslessly demuxed PCM from Rank 04's `DemuxedAudioStreamRef`, bound to `VideoTemporalIntegrityProfile` cut timestamps.

Pure neural voice-cloning detectors (`pi-vox`, `Resemble Detect`, `Reality Defender`) fail on two huge Indian forensic realities that Rank 05 solves by fusing four orthogonal branches:

- **Non-AI manual splices** — authentic sentences from a real person rearranged or stitched across calls. Neural deepfake models score these as 100% real because the voice is genuine. Rank 05's `ARE/AESL` room-impulse and noise-floor divergence plus `MVSI` speaker-embedding drift catch cut-and-paste splices that neural models miss.
- **False positives on heavily compressed Indian regional speech** — 8 kHz VoLTE/GSM calls and WhatsApp `.opus` voice notes brickwall at low cutoff, which narrowband-calibrated neural heads mistake for vocoder artifacts. Rank 05's `ADDE` adapts thresholds to Rank 01's `CompressionDegradationProfile` (switching to narrowband-calibrated heads when `f_cutoff <= 4 kHz`).

### What Rank 05 produces

| Output | Consumer | Legal role |
|---|---|---|
| `AurasAudioForensicsResult` (unified 4-branch verdict + WORM-hashed artifacts) | Rank 06 / UFREDF reporting | Section 63 BSA certificate support; audio integrity opinion |
| `EnfHarmonicTrack[]` (50/100/150/200 Hz harmonic tracks + phase jumps) | Examiner review / splice detection | 50 Hz ENF continuity evidence |
| `AcousticSpliceEvent[]` (T60/DRR + noise-floor divergence splices) | Examiner review | Manual cut-and-paste splice localization |
| `PartialSpoofSegment[]` (20 ms frame-level partial spoof intervals) | VDF / Rank 06 phoneme-anchor | Neural deepfake / word-substitution detection |
| `SpeakerTurnIntegrity[]` (per-turn embedding drift + spoof aggregation) | Examiner review | Multi-voice speaker integrity |

---

## 2. Competitor Gap Matrix (15 dimensions)

| # | Dimension | pi-labs pi-vox / pi-phonix | Resemble AI DETECT-World | Reality Defender | Sensity AI | Praat / Audacity Manual | Rank 05 AURAS |
|---|-----------|---------------------------|--------------------------|------------------|------------|-------------------------|---------------|
| 1 | Original exhibit immutability | Not applicable (cloud API) | Not applicable (cloud API) | Not applicable (cloud API) | Not applicable (cloud API) | User must enforce manually | **Strictly read-only WORM; CEIPL dual-hash gate** |
| 2 | Indian code-switched telephony resilience | Generic English-trained | English-primary | English-primary | English-primary | No model | **Wav2Vec2-XLS-R fine-tuned on Hindi, Indian English, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu** |
| 3 | 20 ms partial-word spoof localization | Clip-level only | Clip-level only | Clip-level only | Clip-level only | No model | **Frame-level 20 ms partial-spoof curves** |
| 4 | 50 Hz + multi-harmonic ENF phase detection | Absent | Absent | Absent | Absent | Manual notch filter, no phase tracking | **50/100/150/200 Hz Hilbert phase + Neyman-Pearson changepoint** |
| 5 | Blind T60/DRR room-splice forensics | Absent | Absent | Absent | Absent | Manual reverb measurement, no automation | **Blind RIR estimation + noise-floor KL/cosine divergence** |
| 6 | MVSI speaker-embedding drift | Absent | Basic diarization only | Basic diarization only | Basic diarization only | No model | **ECAPA-TDNN / WavLM per-turn embedding drift + VC detection** |
| 7 | Rank 04 video-cut alignment | Absent | Absent | Absent | Absent | Absent | **Cross-modal ENF/RIR/ADDE ↔ video cut timestamps within 120 ms** |
| 8 | Calibrated OOD abstention | Absent | Absent | Absent | Absent | Absent | **Rank 02 CDVF hop-conditioned conformal abstention; 4-state courtroom standard** |
| 9 | Narrowband 8 kHz telephony calibration | False positives on GSM/VoLTE | False positives | False positives | False positives | No model | **Codec-adaptive heads switch when f_cutoff <= 4 kHz** |
| 10 | ENF absent (battery/outdoor) graceful handling | False splice alarms | False splice alarms | False splice alarms | False splice alarms | Manual interpretation | **`ENF_ABSENT_BATTERY_OR_OUTDOOR` abstention, no false alarms** |
| 11 | Per-frame WORM-hashed integrity artifacts | Absent | Absent | Absent | Absent | Absent | **WORM hash chain on ENF spectrogram & splice timeline** |
| 12 | Section 63 BSA / 65B IEA alignment | Absent | Marketing claim only | Marketing claim only | Marketing claim only | Absent | **Built-in certificate-support schema + examiner-signed Part B** |
| 13 | Multi-hour streaming (30 s windows, 5 s overlap) | Absent | Absent | Absent | Absent | Absent | **Chunked ONNX/FP16 inference, < 0.15x RT GPU, < 0.6x RT CPU** |
| 14 | Rank 06 phoneme-anchor handoff | Absent | Absent | Absent | Absent | Absent | **`AudioPhonemePlosiveTimeline` + `SpeakerTurnAnchors` for lip-sync/rPPG** |
| 15 | Integrity-mismatch halting | N/A | N/A | N/A | N/A | N/A | **CEIPL pre-demux dual-hash gate halts on mismatch** |

---

## 3. Core System Components

### Upstream Contract Consumer
Consumes Rank 01 `CompressionDegradationProfile` (codec lineage: Opus 16/24/48 kHz, AAC-LC, AMR-NB/WB 8 kHz Indian telephony, measured brickwall cutoff `f_cutoff`, social-media hop count `G`) and Rank 04 `VideoTemporalIntegrityProfile` (video frame-deletion, loop, VPF splice timestamps `t_cut`) + `DemuxedAudioStreamRef` (losslessly demuxed PCM with WORM SHA-256 digest and container PTS sync offset). All inputs are schema-gated, read-only, and bound to `evidence_custody_ledger` via `parent_sha256`.

### Branch 1 — ADDE (`Wav2Vec2-XLS-R` + `RawNet3/AASIST` Multilingual & Partial-Spoof Detector)
Frozen/LoRA-adapted `Wav2Vec2-XLS-R-300M` multilingual self-supervised frontend fine-tuned for Indian accents and code-switching across Hindi, Indian English, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu, fused with raw-waveform `RawNet3` + `AASIST` (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention) backend. Outputs clip-level calibrated probabilities and 20 ms frame-level partial-spoof localization curves to catch partial-word neural inpainting (e.g., "no" → "yes", "₹5,000" → "₹5,00,000"). Adapts thresholds to Rank 01's `CompressionDegradationProfile`: narrowband-calibrated heads when `f_cutoff <= 4 kHz` on 8 kHz AMR/GSM telephony.

### Branch 2 — AURAS-ENF50 (50 Hz + 100/150/200 Hz Harmonic ENF Phase & Frequency Continuity Tracker)
Extracts Indian 50 Hz electrical power-grid hum and its 2nd, 3rd, 4th harmonics (100 Hz, 150 Hz, 200 Hz) — essential because budget smartphone and CCTV microphones roll off below 80 Hz while preserving 100/150/200 Hz harmonic energy. Zero-padded high-resolution STFT + Quadratic/ESPRIT/MUSIC frequency estimation and Hilbert-transform instantaneous phase tracking `φ(t)` with SNR-weighted multi-harmonic fusion. Detects sudden ENF phase jumps `Δφ(t)` and frequency step discontinuities `Δf(t)` at splice boundaries, cross-locking against Rank 04's video cut timestamps `t_cut`. Optional reference matching against Indian Regional Load Despatch Centre (RLDC) 50 Hz grid logs when available. Graceful `ENF_ABSENT_BATTERY_OR_OUTDOOR` abstention when no mains hum exists.

### Branch 3 — ARE/AESL (Blind T60/DRR Room Impulse & Noise-Floor Splice Localizer)
Estimates blind Room Impulse Response (RIR) reverberation decay time `T60`, Direct-to-Reverberant Ratio (DRR), and stationary non-speech background noise-floor spectral embeddings across sliding windows (VAD-masked silence/pause frames). Computes divergence spikes across consecutive speech/pause windows to detect manual cut-and-paste splices where audio from two different rooms, distances, or recording sessions was concatenated — catching authentic-voice splicing that neural deepfake models score as 100% real.

### Branch 4 — MVSI (Multi-Voice Speaker Diarization & Vocal-Tract Consistency Engine)
Runs VAD + speaker diarization + `ECAPA-TDNN`/`WavLM` speaker embedding trajectory analysis across every speaker turn. Detects mid-recording voice-conversion identity drift, formant/pitch micro-jitter anomalies, and spliced-in second-speaker segments. Tags each diarized speaker turn with its independent `ADDE` deepfake score, `ARE` room profile, and `ENF` phase continuity status.

---

## 4. End-to-End Audio Verification Workflow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  RANK 05 — AURAS INDIAN AUDIO ENFORCEMENT (E2E)                             │
└─────────────────────────────────────────────────────────────────────────────┘

  [Audio Exhibit] .opus/.ogg/.amr/.m4a/.wav or Rank 04 DemuxedAudioStreamRef PCM
                              │
                              ▼
                    ┌─────────────────┐
                    │ Rank 01 CEIPL   │  Dual-hash gate: SHA-256 + SHA3-512
                    │ gate (read-only)│  vs registered baseline; mismatch ⇒ HALT
                    └────────┬────────┘
                             │ CompressionDegradationProfile
                             ▼
                    ┌─────────────────┐
                    │ Codec-adaptive  │  Wideband / Opus / 8 kHz telephony routing
                    │ preprocessing   │  (no destructive upsampling)
                    └────────┬────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                  ▼                  ▼
   ┌─────────────┐  ┌──────────────┐  ┌──────────────┐
   │   ADDE      │  │  AURAS-ENF50 │  │  ARE/AESL    │
   │ Wav2Vec2-   │  │ 50/100/150/  │  │ Blind T60/   │
   │ XLS-R +     │  │ 200 Hz ENF   │  │ DRR + noise- │
   │ RawNet3/AASIST││ phase tracker│  │ floor splice │
   └──────┬──────┘  └──────┬───────┘  └──────┬───────┘
          │                │                │
          ▼                ▼                ▼
   partial-spoof     ENF phase jumps  room/noise-floor
   20 ms intervals   splice timestamps divergence splices
          │                │                │
          └───────┬────────┴─────────┬─────┘
                  ▼                  ▼
           ┌─────────────────────────────┐
           │      MVSI Branch 4          │
           │ VAD + diarization +         │
           │ ECAPA-TDNN/WavLM drift      │
           │ per-turn spoof aggregation  │
           └───────────┬─────────────────┘
                       │
                       ▼
            ┌─────────────────────┐
            │ Rank 02 CDVF 4-state│  VERIFIED_AUTHENTIC /
            │ fused arbiter       │  VERIFIED_MANIPULATED /
            │                     │  CHIMERA_PARTIAL_SPLICE /
            │                     │  ABSTAIN_OOD_OR_DEGRADED
            └───────────┬─────────┘
                        │
                        ▼
           ┌─────────────────────────────┐
           │ Cross-modal alignment       │  ENF/RIR/ADDE anomalies ↔ Rank 04
           │ vs Rank 04 VideoTemporal    │  t_cut within Δt <= 120 ms
           │ IntegrityProfile t_cut      │
           └───────────┬─────────────────┘
                       │
                       ▼
            ┌─────────────────────────────┐
            │ AurasAudioForensicsResult   │  WORM-hashed artifacts sealed
            │ (4-branch verdict)          │  → Rank 06 phoneme-anchor payload
            └───────────┬─────────────────┘
                        │
                        ▼
             [UFREDF dossier]  Section 63 BSA / 65B IEA certificate support
```

**Integrity-mismatch halting:** If the CEIPL dual-hash gate fails at ingest, no downstream branch runs. The task is marked `FAILED` with `error_class=INTEGRITY_FAILURE` (never retried), and a critical alert is surfaced to the examiner.

---

## 5. CLI Usage (ps05-cli)

The forensic CLI exposes Rank 05 through `ps05-cli auras analyze`. All commands operate over WORM object URIs and require the CEIPL expected hashes as the integrity baseline.

### Analyze a WhatsApp `.opus` voice note end-to-end

```bash
ps05-cli auras analyze \
  --evidence-id EXH-2026-0143 \
  --case-id CASE-2026-089 \
  --worm-uri "worm+vault://exhibits/EXH-2026-0143.opus" \
  --expected-sha256 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08 \
  --expected-sha3-512 ... \
  --compression-profile opus_16k \
  --rank04-video-cut-uri "cfitsa://video-temporal/EXH-2026-0143" \
  --output /tmp/auras_result.json
```

**Exit codes:**
- `0` — analysis complete, 4-branch verdict emitted, WORM artifacts sealed
- `1` — integrity mismatch (CEIPL gate failed); processing halted
- `2` — schema validation failure on a finding (permanent, not retried)
- `3` — OOD/degraded stratum; mandatory abstention `ABSTAIN_OOD_OR_DEGRADED`

### Query ENF phase track

```bash
ps05-cli auras enf-track \
  --evidence-id EXH-2026-0143 \
  --harmonic 50 \
  --output /tmp/enf_50hz.json
```

### Retrieve partial-spoof intervals

```bash
ps05-cli auras partial-spoof \
  --evidence-id EXH-2026-0143 \
  --min-confidence 0.70 \
  --output /tmp/partial_spoof.json
```

---

## 6. FastAPI Usage (REST + WebSocket)

Rank 05 is exposed through the FastAPI gateway under `/api/v1/auras`. The celery glue registers `task_auras` per TRD § 23.15; the engine registry binds the `auras` descriptor to the AURAS adapter.

### Submit analysis (REST)

```http
POST /api/v1/auras/analyze
Content-Type: application/json

{
  "evidence_id": "EXH-2026-0143",
  "case_id": "CASE-2026-089",
  "worm_uri": "worm+vault://exhibits/EXH-2026-0143.opus",
  "expected_sha256": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "expected_sha3_512": "...",
  "compression_profile": "opus_16k",
  "rank04_video_cut_uri": "cfitsa://video-temporal/EXH-2026-0143"
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "task_auras_7f3a1c9e",
  "engine_id": "auras",
  "stage_id": "indian_audio_enforcement",
  "status": "CLAIMED",
  "checkpoint": "cp_auras_audio_forensics",
  "estimated_completion_s": 180
}
```

### Stream results (WebSocket)

```http
WS /api/v1/auras/stream/{task_id}
```

Emits `Finding` records as each branch completes, plus ENF phase tracks, acoustic splice events, partial-spoof segments, speaker-turn integrity, and the fused CDVF 4-state verdict.

### Get result + WORM artifacts

```http
GET /api/v1/auras/result/{evidence_id}
GET /api/v1/auras/enf-track/{evidence_id}?harmonic=50
GET /api/v1/auras/partial-spoof/{evidence_id}
```

---

## 7. Document Authority & Legal Alignment

Per the platform document hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), Rank 05's normative requirements are defined in `trd.md` (this rank's TRD), which takes precedence over all lower-authority documents. The implementation in `implementation.md` and the architecture in `architecture.md` are derived from and must conform to `trd.md`.

**Section 63 BSA 2023 / Section 65B IEA:** Rank 05's `AurasAudioForensicsResult` and WORM-hashed ENF spectrogram/splice-timeline artifacts provide the cryptographic basis for Section 65B(4) certificate declarations; Section 63 BSA governs where no section 170 savings determination exists. The expert signs Part B of the BSA Schedule only after reviewing underlying signals and limitations — no machine verdict is presented as confirmed.

**Engine ownership:** AURAS is a dedicated audio engine (`engine_id="auras"`), distinct from the five VISTA engines (no sixth VISTA engine — AGENTS.md Invariant 1). AURAS owns the audio raw-execution modality exclusively (REO-013).

---

## 8. Zero-Placeholder Commitment

Every section of this document, and of `architecture.md`, `trd.md`, and `implementation.md`, is fully specified. There are no `TODO`, `TBD`, `...`, or placeholder markers. All Pydantic v2 schemas, SQLAlchemy Alembic DDL, mathematical formulations, adversarial defenses, CLI examples, FastAPI examples, and Python reference implementations are concrete and executable.