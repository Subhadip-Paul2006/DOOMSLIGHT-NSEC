# Rank 05 — AURAS Indian Audio Enforcement: Technical Requirements Document

**Rank:** 05 — Indian Audio Enforcement Layer  
**Canonical Package:** `ps05.engines.auras` (engine_id `auras`, registered in `ps05/engines/registry.py`)  
**Normative Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM hash chain; RFC 8785 canonical JSON manifests  
**Status:** Complete specification — zero placeholders

---

## 1. Normative Authority and Claim Types

`TRD.md` controls this rank's requirements. `OBSERVED` means derived from verified bytes or authenticated third-party records; `DECLARED` means a person's unverified statement; `INFERRED` is a calibrated hypothesis; `UNKNOWN` is a meaningful output. A valid signature on a declaration never changes its claim type to `OBSERVED`.

All Rank 05 findings are `INFERRED` unless cryptographically verified (CEIPL dual-hash match → `OBSERVED` for the integrity fact itself; the interpretation remains `INFERRED`).

---

## 2. Testable Requirements (REQ-R05-001 .. REQ-R05-030)

### Ingest & CEIPL gate

| ID | Requirement and pass criterion |
|---|---|
| REQ-R05-001 | The AURAS adapter shall execute the CEIPL pre-demux dual-hash gate (SHA-256 + SHA3-512) against the registered exhibit baseline before any audio read; a mismatch raises `IntegrityFailure` and dispatch count remains zero. |
| REQ-R05-002 | All reads shall be through independently re-opened `EvidenceStreamHandle.open_reader()` cursors; no shared file-pointer state across branches (TRD § 23.17 / REO-014). |
| REQ-R05-003 | Original exhibit bytes are strictly read-only; no transcode, rewrite, or overwrite (AGENTS.md Invariant 4). Peak application read buffer per active stream ≤ 1 MiB (REQ-R01-004 analogue). |
| REQ-R05-004 | The adapter consumes Rank 01 `CompressionDegradationProfile` (codec lineage, `f_cutoff`, hop count `G`) and Rank 04 `VideoTemporalIntegrityProfile` (splice timestamps `t_cut`) + `DemuxedAudioStreamRef` (losslessly demuxed PCM, WORM SHA-256 digest, container PTS sync offset) as schema-gated read-only inputs. |

### Branch 1 — ADDE multilingual partial-spoof detection

| ID | Requirement and pass criterion |
|---|---|
| REQ-R05-005 | `ADDE` shall use a frozen/LoRA-adapted `Wav2Vec2-XLS-R-300M` multilingual frontend fine-tuned for Indian accents and code-switching across Hindi, Indian English, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu. |
| REQ-R05-006 | `ADDE` shall fuse `RawNet3` + `AASIST` heterogeneous spectro-temporal graph attention and output both clip-level calibrated probability and 20 ms frame-level partial-spoof localization logits. |
| REQ-R05-007 | Partial-spoof localization boundary tolerance ≤ 80 ms (detected interval start/end within ±80 ms of ground-truth splice on a held-out synthetic corpus). |
| REQ-R05-008 | EER ≤ 2.0% on clean studio audio; EER ≤ 4.5% on WhatsApp `.opus` (16–48 kHz); EER ≤ 7.5% on 8 kHz Indian telephony (AMR-NB/GSM/PSTN). |
| REQ-R05-009 | When `f_cutoff <= 4 kHz` (8 kHz AMR/GSM), `ADDE` shall switch to narrowband-calibrated heads with clip threshold `τ_narrowband = 0.65` (vs `τ_wideband = 0.50` wideband). |
| REQ-R05-010 | When audio SNR < 8 dB, `ADDE` shall emit `ABSTAIN_OOD_OR_DEGRADED` per Rank 02 CDVF hop-conditioned conformal abstention — never a forced authentic/manipulated verdict. |

### Branch 2 — AURAS-ENF50 multi-harmonic 50 Hz tracking

| ID | Requirement and pass criterion |
|---|---|
| REQ-R05-011 | `AURAS-ENF50` shall extract harmonics `k · 50 Hz` for `k ∈ {1, 2, 3, 4}` (50, 100, 150, 200 Hz) with `± 0.5 Hz` passband bandpass filters. |
| REQ-R05-012 | Instantaneous frequency shall be computed via Hilbert analytic signal `z_k(t) = x_k(t) + jℋ{x_k(t)}` and SNR-weighted combined `f̂_ENF(t) = (Σ_k w_k · f_k(t)/k) / (Σ_k w_k)`. |
| REQ-R05-013 | Phase-jump splice recall ≥ 95% when ENF SNR ≥ 6 dB, with injected phase splices localized within ±150 ms on synthetic test signals. |
| REQ-R05-014 | Wrapped phase discontinuity `Δφ_k(t)` shall use Neyman-Pearson changepoint threshold `τ_Δφ = σ_φ · Φ⁻¹(1 − α/2)`, `α = 0.01`. |
| REQ-R05-015 | When no harmonic exceeds SNR ≥ 6 dB across the full recording, `enf_present_flag = False` with status `ENF_ABSENT_BATTERY_OR_OUTDOOR` — graceful abstention, zero false splice alarms on battery/outdoor recordings. |
| REQ-R05-016 | ENF phase-jump timestamps `t_aud` shall cross-lock against Rank 04 `VideoTemporalIntegrityProfile` cut timestamps `t_cut`: `|t_aud − t_cut| <= 120 ms` ⇒ `aligned_video_cut_flag = True`. |

### Branch 3 — ARE/AESL blind T60/DRR & noise-floor splice

| ID | Requirement and pass criterion |
|---|---|
| REQ-R05-017 | `ARE/AESL` shall estimate blind RIR reverberation decay time `T60` via maximum-likelihood slope on speech-offset frames and `DRR` as direct-path/reverberant energy ratio. |
| REQ-R05-018 | Background noise-floor shall be modeled as sliding-window log-mel covariance `Σ(t)` over VAD-masked non-speech frames; splice divergence `D_env(t1, t2) = 0.5·(KL(Σ(t1)‖Σ(t2)) + KL(Σ(t2)‖Σ(t1)))`. |
| REQ-R05-019 | Abrupt `T60`/`DRR` shifts between consecutive speech segments shall flag an `AcousticSpliceEvent` — catching authentic-voice manual cut-and-paste splices that neural deepfake models score as 100% real. |

### Branch 4 — MVSI multi-voice speaker integrity

| ID | Requirement and pass criterion |
|---|---|
| REQ-R05-020 | `MVSI` shall run VAD + speaker diarization + `ECAPA-TDNN`/`WavLM` embedding trajectory analysis across every speaker turn. |
| REQ-R05-021 | Per-turn embedding drift score (cosine distance vs speaker running centroid) above threshold shall flag `voice_conversion_drift`; formant/pitch micro-jitter anomalies shall flag synthetic insertion. |
| REQ-R05-022 | Each speaker turn shall carry independent `ADDE` spoof probability, `ARE` room cluster ID, and `ENF` phase continuity status. |

### Fusion, output & legal

| ID | Requirement and pass criterion |
|---|---|
| REQ-R05-023 | The four branches shall fuse into the Rank 02 CDVF 4-state arbiter emitting exactly one of: `VERIFIED_AUTHENTIC`, `VERIFIED_MANIPULATED_OR_SYNTHETIC`, `CHIMERA_PARTIAL_SPLICE_CONFLICT`, `ABSTAIN_OOD_OR_DEGRADED`. |
| REQ-R05-024 | `AurasAudioForensicsResult` shall carry the unified 4-branch verdict, WORM-hashed ENF spectrogram and splice-timeline artifacts, and the downstream Rank 06 `AudioPhonemePlosiveTimeline` + `SpeakerTurnAnchors` payload. |
| REQ-R05-025 | Every artifact shall carry `parent_sha256 → evidence_custody_ledger` binding; any post-hoc alteration breaks the hash chain and fails downstream verification. |
| REQ-R05-026 | Sliding-window chunked processing: 30 s windows with 5 s overlap for multi-hour streams; GPU inference `< 0.15x` real-time (ONNX/FP16), CPU `< 0.6x` real-time. |
| REQ-R05-027 | Air-gap execution: bundled ONNX checkpoints, no network required; checkpointed recovery via `ps05/core/checkpoints.py` resumes from last completed window. |
| REQ-R05-028 | SQLAlchemy 2.0 / Alembic tables `auras_audio_runs`, `audio_enf_anomalies`, `audio_acoustic_splices`, `audio_partial_spoofs`, `audio_speaker_turns` linked to `vista_cfitsa_runs` and `evidence_custody_ledger`; append-only to the application role. |
| REQ-R05-029 | All `Finding` outputs are Pydantic-validated; validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`, never silently emitted (TRD § 22 / base.py output gate). |
| REQ-R05-030 | AURAS is a dedicated audio engine (`engine_id="auras"`), distinct from the five VISTA engines (no sixth VISTA engine — AGENTS.md Invariant 1); AURAS owns the audio raw-execution modality exclusively (REO-013). |

---

## 3. Mathematical Formulations

### 3.1 Multi-harmonic 50 Hz ENF instantaneous frequency & phase jump

For harmonic `k ∈ {1,2,3,4}`, the analytic signal:

```
z_k(t) = x_k(t) + jℋ{x_k(t)}
```

Instantaneous frequency (central difference on unwrapped phase):

```
f_k(t) = (1 / 2π) · d/dt arg(z_k(t))
```

SNR-weighted combined instantaneous frequency:

```
f̂_ENF(t) = (Σ_k w_k · f_k(t) / k) / (Σ_k w_k)
```

where `w_k` is the per-harmonic SNR weight (harmonics with SNR < 1 dB excluded).

Wrapped phase discontinuity statistic:

```
Δφ_k(t) = wrap(φ_k(t) − φ_k(t − Δt))
```

Neyman-Pearson changepoint threshold:

```
τ_Δφ = σ_φ · Φ⁻¹(1 − α/2),   α = 0.01
```

A splice is flagged when `|Δφ_k(t)| > τ_Δφ` for ≥2 harmonics within a 200 ms window.

### 3.2 Blind Room Impulse (T60/DRR) & noise-floor KL/cosine splice divergence

Reverberation decay slope from Schroeder integration of speech-offset frames:

```
slope = d/dt (10 · log10 E_decay(t))    [dB/s]
T60   = −60 / slope
DRR   = E_direct / E_reverberant        (direct: first 50 ms; reverberant: tail)
```

Abrupt `T60`/`DRR` shift between consecutive speech segments ⇒ splice candidate.

Noise-floor log-mel covariance over non-speech frames `Σ(t)`. Symmetric KL divergence:

```
D_env(t1, t2) = 0.5 · (KL(Σ(t1) ‖ Σ(t2)) + KL(Σ(t2) ‖ Σ(t1)))
D_env > τ_env ⇒ AcousticSpliceEvent
```

### 3.3 AASIST heterogeneous spectro-temporal graph attention & partial-spoof loss

Spectral nodes `S` and temporal nodes `T` with heterogeneous attention message passing. For directed edge j→i in head `k`:

```
l_ji = a_kᵀ · LeakyReLU(W_s h_j + W_t h_i + W_e e_ji)
α_ji = exp(l_ji) / Σ_m exp(l_mi)
h'_i = concat_k Σ_j α_ji · W_s h_j
```

`D_ij = 1 − cos(z_i, z_j)` reported separately from attention (attention is diagnostic, not causal).

Partial-spoof loss (20 ms frame-level):

```
L_ADDE = L_clip + λ_frame · L_partial_20ms,   λ_frame = 0.3
```

`L_clip` = focal loss over clip authenticity; `L_partial_20ms` = per-frame binary cross-entropy with focal weighting on the 20 ms grid.

### 3.4 Cross-modal video-cut to audio-splice temporal alignment statistic

Coincidence likelihood linking Rank 04 video cut timestamps `t_cut` with Rank 05 audio anomaly timestamps `t_aud` (ENF phase jump, RIR/DRR shift, ADDE partial-spoof boundary):

```
aligned(t_aud, t_cut) = |t_aud − t_cut| ≤ Δt,   Δt = 120 ms
```

### 3.5 Codec-conditioned conformal abstention for narrowband audio

For degradation stratum `c`, Rank 02 CDVF temperature `T_c = exp(t_c)` and bivariate multinomial Platt transform:

```
p(y|x,c) = softmax(A_c · [l_true/T_c, l_false/T_c] + b_c)
```

When `f_cutoff <= 4 kHz` or audio SNR < 8 dB, clip threshold shifts to `τ_narrowband = 0.65` and non-singleton conformal sets ⇒ `ABSTAIN_OOD_OR_DEGRADED`.

---

## 4. Canonical JSON Schemas & Pydantic v2 Contracts

All Rank 05 models live in `ps05/engines/auras/models.py` and are frozen Pydantic v2 (`ConfigDict(frozen=True)`), carrying full CEIPL lineage (`parent_sha256` → exhibit, `source_hash_sha256`/`source_hash_sha3_512`) and schema-gated (validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`).

### 4.1 EnfHarmonicTrack

```python
class EnfHarmonic(BaseModel):
    model_config = ConfigDict(frozen=True)
    harmonic_hz: float = Field(gt=0.0)           # 50/100/150/200
    snr_db: float                                 # per-harmonic SNR
    weight: float = Field(ge=0.0, le=1.0)         # SNR weight w_k
    present: bool                                 # SNR >= threshold


class EnfHarmonicTrack(BaseModel):
    """Branch 2 output — 50 Hz + multi-harmonic ENF track with phase jumps."""
    model_config = ConfigDict(frozen=True)
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    harmonics: list[EnfHarmonic]
    timestamps_sec: list[float]                   # uniform time base
    inst_freq_hz: list[float]                     # f̂_ENF(t) per timestamp
    phase_jump_events: list[dict]                 # [{t_sec, delta_phi_rad, harmonic_k}]
    enf_present_flag: bool                        # False → ENF_ABSENT_BATTERY_OR_OUTDOOR
    enf_absent_reason: str | None                 # "battery_or_outdoor" when not present
    source_hash_sha256: str
    source_hash_sha3_512: str
    parent_sha256: str                            # exhibit SHA-256
    created_at: datetime
```

### 4.2 AcousticSpliceEvent

```python
class AcousticSpliceEvent(BaseModel):
    """Branch 3 output — blind T60/DRR + noise-floor splice localization."""
    model_config = ConfigDict(frozen=True)
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    start_ms: int
    end_ms: int
    t60_before_sec: float
    t60_after_sec: float
    drr_before_db: float
    drr_after_db: float
    noise_floor_divergence: float                 # D_env(t1, t2)
    confidence: float = Field(ge=0.0, le=1.0)
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime
```

### 4.3 PartialSpoofSegment

```python
class PartialSpoofSegment(BaseModel):
    """Branch 1 output — 20 ms frame-level partial-spoof interval."""
    model_config = ConfigDict(frozen=True)
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    start_ms: int
    end_ms: int
    spoof_type: Literal["NEURAL_INPAINTING", "WORD_SUBSTITUTION", "VOICE_CONVERSION", "SEGMENT_REORDER"]
    calibrated_prob: float = Field(ge=0.0, le=1.0)
    codec_profile: Literal["WIDEBAND", "OPUS_16_48K", "NARROWBAND_8K"]
    aligned_video_cut_flag: bool                  # locked to Rank 04 t_cut within 120 ms
    frame_level_probs_uri: str                    # WORM URI to 20 ms prob curve
    frame_level_probs_sha256: str
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime
```

### 4.4 SpeakerTurnIntegrity

```python
class SpeakerTurnIntegrity(BaseModel):
    """Branch 4 output — per-turn speaker integrity."""
    model_config = ConfigDict(frozen=True)
    schema_version: Literal["1.0"]
    evidence_id: str
    analysis_run_id: str
    speaker_id: str                               # diarization cluster id
    start_ms: int
    end_ms: int
    embedding_drift_score: float                  # cosine distance vs speaker centroid
    voice_conversion_drift: bool
    adde_spoof_prob: float = Field(ge=0.0, le=1.0)
    room_cluster_id: str                          # ARE acoustic room cluster
    enf_phase_continuous: bool                    # ENF phase continuous across turn
    source_hash_sha256: str
    parent_sha256: str
    created_at: datetime
```

### 4.5 AurasAudioForensicsResult

```python
class AurasAudioForensicsResult(BaseModel):
    """Unified Rank 05 output — fused 4-branch verdict + WORM artifacts + Rank 06 payload."""
    model_config = ConfigDict(frozen=True)
    schema_version: Literal["1.0"]
    evidence_id: str
    case_id: str
    analysis_run_id: str
    cctv_profile_active: bool                     # Rank 04 CCTV profile flag
    adde_score: float = Field(ge=0.0, le=1.0)     # Branch 1 clip probability
    enf_track: EnfHarmonicTrack
    acoustic_splices: list[AcousticSpliceEvent] = Field(default_factory=list)
    partial_spoofs: list[PartialSpoofSegment] = Field(default_factory=list)
    speaker_turns: list[SpeakerTurnIntegrity] = Field(default_factory=list)
    cdvf_state: Literal[
        "VERIFIED_AUTHENTIC",
        "VERIFIED_MANIPULATED_OR_SYNTHETIC",
        "CHIMERA_PARTIAL_SPLICE_CONFLICT",
        "ABSTAIN_OOD_OR_DEGRADED",
    ]
    integrity_opinion: Literal["AUTHENTIC", "TAMPERED_SUSPECTED", "INCONCLUSIVE"] = "INCONCLUSIVE"
    rank10_gate_satisfied: bool = False
    audio_phoneme_anchor_payload: dict            # Rank 06 handoff payload
    speaker_turn_anchors: dict                    # Rank 06 handoff payload
    source_hash_sha256: str
    source_hash_sha3_512: str
    parent_sha256: str                            # exhibit SHA-256
    created_at: datetime


__all__ = [
    "EnfHarmonic",
    "EnfHarmonicTrack",
    "AcousticSpliceEvent",
    "PartialSpoofSegment",
    "SpeakerTurnIntegrity",
    "AurasAudioForensicsResult",
]
```

### 4.6 Finding categories emitted by Rank 05

| Category | Meaning |
|---|---|
| `AURAS_AUDIO_INGEST_OK` | CEIPL gate passed, PCM demuxed |
| `AURAS_INTEGRITY_HALT` | CEIPL hash mismatch, processing halted |
| `AURAS_ADDE_PARTIAL_SPOOF` | Partial-spoof segment detected (20 ms interval) |
| `AURAS_ENF_PHASE_JUMP` | ENF phase discontinuity at splice timestamp |
| `AURAS_ENF_ABSENT_BATTERY_OUTDOOR` | No mains hum — graceful abstention |
| `AURAS_ACOUSTIC_SPLICE` | T60/DRR or noise-floor divergence splice |
| `AURAS_MVSI_VOICE_CONVERSION_DRIFT` | Speaker embedding drift / VC detected |
| `AURAS_CDVF_4STATE_VERDICT` | Fused Rank 02 CDVF 4-state verdict |
| `AURAS_ABSTAIN_OOD_DEGRADED` | Mandatory abstention (low SNR / unsupported stratum) |

---

## 5. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Migration `0005_rank05` adds the following tables alongside existing `case_investigations`, `evidence_objects`, `cdvf_dual_engine_runs`, `evidence_custody_ledger`, `imlf_localization_runs`, `manipulated_regions`, `copy_move_pairs`, `localization_artifact_hashes`, `cfitsa_demux_runs`, `cfitsa_vpf_reports`, `cfitsa_tampering_tubes`, `cfitsa_osd_drift_reports`, `cfitsa_integrity_ledgers`, `cfitsa_ledger_entries`, `cfitsa_bitstream_analyses`. All tables append-only to the application role; a separate migration role owns DDL. `JSONB` records are mirrored by JCS byte digests; PostgreSQL JSONB serialization is not used for signing.

```sql
-- Rank 05 AURAS audio forensics tables

CREATE TABLE auras_audio_runs (
    id uuid PRIMARY KEY,
    case_id uuid NOT NULL REFERENCES case_investigations(case_id),
    evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
    analysis_run_id uuid NOT NULL,
    cctv_profile_active boolean NOT NULL,
    cdvf_state varchar(64) NOT NULL CHECK(cdvf_state IN (
        'VERIFIED_AUTHENTIC',
        'VERIFIED_MANIPULATED_OR_SYNTHETIC',
        'CHIMERA_PARTIAL_SPLICE_CONFLICT',
        'ABSTAIN_OOD_OR_DEGRADED'
    )),
    integrity_opinion varchar(32) NOT NULL CHECK(integrity_opinion IN ('AUTHENTIC','TAMPERED_SUSPECTED','INCONCLUSIVE')),
    rank10_gate_satisfied boolean NOT NULL DEFAULT false,
    source_hash_sha256 char(64) NOT NULL,
    source_hash_sha3_512 char(128) NOT NULL,
    parent_sha256 char(64) NOT NULL REFERENCES evidence_objects(sha256),
    created_at timestamptz NOT NULL,
    payload_jcs_sha256 char(64) NOT NULL,
    UNIQUE(evidence_id, id)
);
CREATE INDEX ix_auras_case_evidence ON auras_audio_runs(case_id, evidence_id);

CREATE TABLE audio_enf_anomalies (
    id uuid PRIMARY KEY,
    auras_run_id uuid NOT NULL REFERENCES auras_audio_runs(id),
    harmonic_hz double precision NOT NULL CHECK(harmonic_hz IN (50, 100, 150, 200)),
    timestamp_sec double precision NOT NULL,
    delta_phi_rad double precision NOT NULL,
    inst_freq_hz double precision NOT NULL,
    snr_db double precision NOT NULL,
    enf_present_flag boolean NOT NULL,
    enf_absent_reason varchar(64),
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_audio_enf_anomalies_run ON audio_enf_anomalies(auras_run_id);

CREATE TABLE audio_acoustic_splices (
    id uuid PRIMARY KEY,
    auras_run_id uuid NOT NULL REFERENCES auras_audio_runs(id),
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    t60_before_sec double precision NOT NULL,
    t60_after_sec double precision NOT NULL,
    drr_before_db double precision NOT NULL,
    drr_after_db double precision NOT NULL,
    noise_floor_divergence double precision NOT NULL,
    confidence double precision NOT NULL CHECK(confidence BETWEEN 0 AND 1),
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_audio_acoustic_splices_run ON audio_acoustic_splices(auras_run_id);

CREATE TABLE audio_partial_spoofs (
    id uuid PRIMARY KEY,
    auras_run_id uuid NOT NULL REFERENCES auras_audio_runs(id),
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    spoof_type varchar(64) NOT NULL CHECK(spoof_type IN (
        'NEURAL_INPAINTING', 'WORD_SUBSTITUTION', 'VOICE_CONVERSION', 'SEGMENT_REORDER'
    )),
    calibrated_prob double precision NOT NULL CHECK(calibrated_prob BETWEEN 0 AND 1),
    codec_profile varchar(32) NOT NULL CHECK(codec_profile IN ('WIDEBAND','OPUS_16_48K','NARROWBAND_8K')),
    aligned_video_cut_flag boolean NOT NULL,
    frame_level_probs_uri text NOT NULL,
    frame_level_probs_sha256 char(64) NOT NULL,
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_audio_partial_spoofs_run ON audio_partial_spoofs(auras_run_id);

CREATE TABLE audio_speaker_turns (
    id uuid PRIMARY KEY,
    auras_run_id uuid NOT NULL REFERENCES auras_audio_runs(id),
    speaker_id varchar(64) NOT NULL,
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    embedding_drift_score double precision NOT NULL,
    voice_conversion_drift boolean NOT NULL,
    adde_spoof_prob double precision NOT NULL CHECK(adde_spoof_prob BETWEEN 0 AND 1),
    room_cluster_id varchar(64) NOT NULL,
    enf_phase_continuous boolean NOT NULL,
    source_hash_sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_audio_speaker_turns_run ON audio_speaker_turns(auras_run_id);
CREATE INDEX ix_audio_speaker_turns_speaker ON audio_speaker_turns(speaker_id);
```

Application roles have insert/select only; corrections create superseding runs. Case RLS derives from the parent evidence case and rejects mismatched case/evidence combinations. Alembic upgrade preserves existing evidence rows; downgrade refuses deleting retained forensic records without retention-policy authorization.

---

## 6. Adversarial & Operational Edge-Case Defense

| Attack / Edge Case | Defense |
|---|---|
| **Battery-powered outdoor recording (zero mains hum)** | `enf_present_flag = False` with `ENF_ABSENT_BATTERY_OR_OUTDOOR`; ENF branch abstains gracefully — no false splice alarm (REQ-R05-015). |
| **Additive background music / cafe noise laundering** | Noise-floor covariance divergence `D_env` computed over VAD-masked non-speech frames only; music/speech frames excluded from splice scoring. ADDE frame-level partial-spoof isolates word-substitution within music. |
| **Frequency-shifting anti-forensic attack** | ENF harmonic set tracked at 50/100/150/200 Hz; a global frequency shift moves all harmonics together, detected as `Δf(t)` step discontinuity across harmonics simultaneously. ADDE vocoder-artifact layers detect residual spectral smearing from resampling. |
| **8 kHz AMR/GSM telephony false positives** | Narrowband-calibrated ADDE heads with `τ_narrowband = 0.65`; ENF reduced to 100/150/200 Hz; conformal abstention when `f_cutoff <= 4 kHz` (REQ-R05-009, R05-010). |
| **Authentic-voice manual splice (neural models score 100% real)** | ARE/AESL `T60`/`DRR` room-shift detection + MVSI speaker-embedding drift catch cut-and-paste splices independent of voice identity (REQ-R05-019, R05-021). |
| **Partial-word neural inpainting** | ADDE 20 ms frame-level partial-spoof localization catches single-word substitution ("no"→"yes", "₹5,000"→"₹5,00,000") (REQ-R05-007). |
| **Ledger / artifact tampering** | Every artifact `parent_sha256 → evidence_custody_ledger`; WORM SHA-256 on all stored artifacts; any modification breaks the chain (REQ-R05-025). |
| **Rank 04 video-cut misalignment** | Cross-modal alignment `Δt <= 120 ms`; unaligned audio anomalies are still reported but `aligned_video_cut_flag = False` (REQ-R05-016). |
| **Silent schema-invalid findings** | Every `Finding` Pydantic-validated; validation failure ⇒ permanent `SCHEMA_VALIDATION_FAILURE`, never silently emitted (REQ-R05-029). |
| **No sixth VISTA engine / audio modality ownership** | AURAS is engine_id `auras`, distinct from VRE/AFB/AVSC/VDF/VCI; owns audio raw-execution exclusively (REQ-R05-030, AGENTS.md Invariant 1, REO-013). |

---

## 7. Document Authority & Zero-Placeholder Commitment

Per the platform hierarchy (TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md), this `trd.md` is the normative source for Rank 05. `architecture.md` and `implementation.md` are derived from and must conform to it. Every requirement above is testable; every schema, DDL, formula, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.