# Rank 20 — Active Exhibit Watermarking: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** ActiveWatermark-ForensicGuard — Wave 3 sovereign forensics
**Rank:** 20 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/watermark_guard.py` (engine_id `watermark_guard`), `ps05/engines/models/external_ai_watermark_detector.py`, `ps05/engines/models/spread_spectrum_watermarker.py`, `ps05/engines/models/disclosure_ledger.py`, `ps05/api/watermark.py`, `ps05/cli/main.py`
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain (SHA-256 + SHA3-512); RFC 8785 canonical JSON manifests; Ed25519 signatures domain `PS05-JCS-v1\x00`
**Air-gap:** 100% offline — zero network egress, stdlib + `numpy` + `scipy` + `pydantic` + `cryptography` only

---

## 1. End-to-End Two-Way Watermarking Architecture Diagrams

### 1.1 Mermaid — Read-Only Intake Scanner & Derivative Export Pipeline

```mermaid
flowchart TB
    classDef master fill:#eceff1,stroke:#455a64,stroke-width:2px
    classDef derivative fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef branch1 fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef branch2 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef branch3 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef branch4 fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef halt fill:#ffcdd2,stroke:#b71c1c,stroke-width:3px
    classDef consumer fill:#fce4ec,stroke:#880e4f,stroke-width:2px

    MASTER[("WORM Master Exhibit<br/>POSIX 0400 / S3 Object Lock<br/>SHA-256 + SHA3-512 sealed<br/>READ-ONLY — never mutated")]:::master

    subgraph INTAKE["Branch 1 — ExternalAiWatermarkDetector<br/>read-only AI-watermark scan"]
        direction TB
        A1[AudioSeal 16/24 kHz ONNX + WavMark phase-pin]:::branch1
        A2[DwtDctSvd mid-band bit extraction]:::branch1
        A3[RivaGAN spatial-temporal video]:::branch1
        A4[Tree-Ring 2D-FFT radial ring correlation]:::branch1
    end

    REPORT[ExternalAiWatermarkReport<br/>watermark_detected, confidence,<br/>decoded_bits_hex, p_FA]:::branch1

    subgraph EXPORT["Branch 2 — ForensicExportWatermarker<br/>derivative copy only"]
        direction TB
        E1[k_spread = HMAC-SHA256(K_lab_wm,<br/>exhibit_id || recipient_id || export_seq)]:::branch2
        E2[Payload: recipient_tag_32b || export_seq_16b || crc16<br/>Repetition + BCH/Hamming ECC]:::branch2
        E3[JND-masked spread-spectrum embed:<br/>2D-DWT LH/HL + 8x8 block-DCT mid-band<br/>psychoacoustic DWT/MDCT (audio)]:::branch2
        E4[PSNR >= 42 dB / SSIM >= 0.99 /<br/>audio SNR >= 35 dB verified]:::branch2
    end

    DERIV[("Derivative Court-Disclosure Copy<br/>watermarked, recipient-unique<br/>master bytes untouched")]:::derivative

    subgraph LEDGER["Branch 4 — DisclosureWatermarkLedger<br/>Tardos anti-collusion + Merkle log"]
        direction TB
        L1[Tardos codewords across recipients<br/>collusion-resistant accusation]:::branch4
        L2[Record: master_sha256, derivative_sha256,<br/>recipient_id, purpose, export_utc_ns, key_id]:::branch4
        L3[Ed25519 sign PS05-JCS-v1 -> Rank 01 Merkle + Rank 14 UFREDF]:::branch4
    end

    subgraph TRACE["Branch 3 — WatermarkLeakTracer<br/>leak investigation"]
        direction TB
        T1[Rank 17 PDQ lookup -> candidate masters]:::branch3
        T2[Blind: sync pilots OR Informed:<br/>homography align vs WORM master]:::branch3
        T3[Decode ECC payload + CRC16 validate<br/>Neyman-Pearson p_FA < 1e-9]:::branch3
        T4[Map to recipient_id + export_id]:::branch3
    end

    CON02[Rank 02 CDVF FalseEngine —<br/>AI watermark → manipulation signal]:::consumer
    CON14[Rank 14 UFREDF disclosure manifest<br/>+ Section 63 BSA Part-B record]:::consumer
    CON01[Rank 01 Merkle Custody Ledger<br/>append-only disclosure events]:::consumer

    MASTER -->|CEIPL dual-hash pre-decode| INTAKE
    INTAKE --> REPORT
    REPORT -->|positive detection| CON02
    REPORT -->|recorded| CON14
    MASTER -->|read-only input| EXPORT
    EXPORT --> DERIV
    DERIV --> LEDGER
    LEDGER --> CON14
    LEDGER --> CON01
    DERIV -->|leaked copy recovered| TRACE
    TRACE -->|traced recipient| CON14

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style MASTER font-size:13px
    style DERIV font-size:13px
    style INTAKE font-size:13px
    style EXPORT font-size:13px
    style LEDGER font-size:13px
    style TRACE font-size:13px
```

### 1.2 ASCII — Two-way separation (master never mutated)

```
WORM MASTER (POSIX 0400, SHA-256+SHA3-512 sealed)
        │
        ├─► [INTAKE] ExternalAiWatermarkDetector  (read-only scan)
        │       AudioSeal / WavMark / DwtDctSvd / RivaGAN / Tree-Ring
        │       │
        │       ▼
        │  ExternalAiWatermarkReport
        │       ├─► Rank 02 CDVF FalseEngine (manipulation signal)
        │       └─► Rank 14 UFREDF disclosure manifest
        │
        └─► [EXPORT] ForensicExportWatermarker  (derivative copy only)
                k_spread = HMAC-SHA256(K_lab_wm, exhibit_id || recipient_id || export_seq)
                payload = recipient_tag_32b || export_seq_16b || crc16 (ECC)
                JND-masked spread-spectrum embed → DERIVATIVE COPY
                PSNR ≥ 42 dB / SSIM ≥ 0.99 / audio SNR ≥ 35 dB
                │
                ▼
        DERIVATIVE COPY (watermarked, recipient-unique; MASTER bytes untouched)
                │
                ├─► Rank 01 Merkle Custody Ledger (append-only)
                ├─► Rank 14 UFREDF disclosure manifest (Ed25519-signed)
                │
                └─► [LEAK] WatermarkLeakTracer  (when a copy leaks)
                        Blind: sync pilots  OR  Informed: PDQ + homography vs master
                        Decode ECC + CRC16 → p_FA < 1e-9 → traced recipient_id
```

---

## 2. Third-Party AI Watermark Detection Architecture

### 2.1 Detector families & signal domains

Branch 1 runs four detector families in parallel, all read-only against the WORM master, each emitting an `ExternalAiWatermarkReport`:

| Detector | Domain | Target AI generator | Detection principle | Output |
|---|---|---|---|---|
| `AudioSeal` | 16 kHz / 24 kHz time-frequency | Meta AudioSeal speech synthesis | Localized sample-level inference via Rank 15 signed ONNX weights; temporal localization of watermarked segments | `watermark_detected`, `confidence`, `decoded_bits_hex` |
| `WavMark` | Audio spectral phase | Neural audio codecs | Spectral phase-pinning correlation across STFT frames | bit sequence + confidence |
| `DwtDctSvd` | Image mid-band DWT/DCT | Stable Diffusion open releases | Mid-band bit extraction from DWT `LH`/`HL` + `SVD` on DCT blocks | embedded message bits |
| `RivaGAN` | Spatial-temporal video | GAN video generation | Frame-to-frame spatial-temporal correlation extractor | presence/confidence |
| `Tree-Ring` | 2D-FFT radial spectrum | Diffusion latent ring signatures | Concentric ring-wise Fourier variance consistency in whitened noise residuals | ring anomaly score |

### 2.2 Tree-Ring radial spectral correlation

For a whitened noise residual image `R`, compute the 2D-FFT `F = FFT2(R)`. For concentric radii `r ∈ [r_min, r_max]`, accumulate the radial power `P(r) = mean(|F|² over ring r)`. A synthetic diffusion watermark produces a non-uniform radial variance profile; the detector flags `ring_variance_consistency < τ_ring` as a positive detection.

### 2.3 Intake contract

- All detectors run read-only; no bytes of the WORM master are written.
- Each detector family emits one `ExternalAiWatermarkReport` with `detector_family`, `watermark_detected`, `confidence`, `decoded_bits_hex`, `false_alarm_p_value`.
- Any positive detection → Rank 02 `CDVF` `FalseEngine` manipulation signal + Rank 14 `UFREDF` disclosure manifest entry.
- Intake `AudioSeal`/`DwtDctSvd` recall ≥ 95% (REQ-R20-010/011); `Tree-Ring` ≥ 90% (REQ-R20-012); `RivaGAN` ≥ 90% (REQ-R20-013).

---

## 3. Spread-Spectrum JND-Masked Embedding & Synchronization Pilot Architecture

### 3.1 Keyed spread-spectrum embedding

Given a mid-band coefficient vector `c ∈ R^M`, a JND gain vector `α`, payload bits `b_j ∈ {-1, +1}`, and HMAC-derived orthogonal bipolar spreading sequences `s_j ∈ {-1, +1}^M`:

```
c' = c + Σ_{j=1}^{L} α ⊙ (b_j · s_j)
```

Detection (normalized correlation) on a possibly degraded received coefficient vector `c_rec`:

```
b̂_j = sgn( ⟨c_rec, s_j⟩ / (||c_rec||₂ · ||s_j||₂) )
```

The spreading key `k_spread = HMAC-SHA256(K_lab_wm, exhibit_id || recipient_id || export_seq)` deterministically derives each `s_j`, so only a lab holding `K_lab_wm` can generate or verify the watermark — unauthorized parties cannot forge or remove it reliably.

### 3.2 JND perceptual masking

The JND gain `α(x, y)` is derived from local spatial variance `σ²(x, y)` of the cover block:

```
α(x, y) = α_base · min(1, σ²(x, y) / σ²_ref)      clipped to [α_min, α_max]
```

Flat regions (sky, walls) receive low gain → artifact-free; textured regions receive higher gain → robust spread-spectrum energy. Verified fidelity floor: `PSNR ≥ 42 dB`, `SSIM ≥ 0.99` (image/video), audio `SNR ≥ 35 dB` (REQ-R20-003/004/005).

### 3.3 Transform domains

- **Images / video I/P frames**: 2-level Haar/Daubechies DWT → sub-bands `LL2`, `LH2`, `HL2`, `HH2`; embed into mid-band `LH2`/`HL2` coefficients plus `8×8` block-DCT mid-band AC coefficients.
- **Audio**: psychoacoustic-masked DWT/MDCT sub-bands, shaped by the auditory masking threshold so inaudible yet robust.

### 3.4 Synchronization pilots (blind mode)

Deterministic FFT synchronization pilots are embedded in low-frequency coefficients before correlation decoding. They enable recovery of rotation/scale/crop and translation offsets prior to spread-spectrum correlation, so `WatermarkLeakTracer` Blind Mode can extract the payload without the original.

---

## 4. Informed WORM-Master vs. Blind Leak Tracing Architecture

### 4.1 Blind Mode

No original required. Uses the shift-invariant sync pilots embedded by Branch 2 to estimate geometric/temporal distortion, then correlates against the HMAC-derived spreading sequences to recover the payload and CRC16-validate it.

### 4.2 Informed WORM-Master Mode (preferred for court)

When the WORM master is available (Rank 01 vault):

1. **Candidate lookup**: Rank 17 `PDQ` (`MultiIndexHammingIndex`, tau=31) identifies WORM masters near the leaked file `L` (`d_PDQ ≤ 31`).
2. **Alignment**: Homography (image) / temporal resampling (video/audio) aligns `L` against the matched master `M`, compensating for WhatsApp/Telegram transcoding, cropping, and screen-capture re-encoding.
3. **Subtraction/master-referencing**: The aligned master's coefficients are used as the reference `c` so the spread-spectrum term `Σ α ⊙ (b_j s_j)` is isolated even under JPEG `Q=55` / WhatsApp `WA-STD`/`WA-HD` / 10% crop.
4. **Decode & validate**: Extract `b̂_j`, reassemble payload, validate CRC16.
5. **Court proof**: Compute Neyman-Pearson false-alarm `p_FA = Q(τ_corr · √M)` over correlation length `M` chips per bit, reinforced by CRC-16 + ECC syndrome verification; `p_FA ≤ 10^-9` (REQ-R20-009).
6. **Trace**: Map recovered `recipient_tag`/`export_seq` to `recipient_id` + `export_id` via `DisclosureWatermarkLedger`.

Survival targets: WhatsApp `WA-STD`/`WA-HD` and JPEG `Q=55` payload recovery ≥ 96% bit-exact with ECC (REQ-R20-006/007); 10% crop + screen-capture ≥ 90% (REQ-R20-008).

---

## 5. Cross-Subsystem Integration Contracts

| From/to subsystem | Contract | Direction |
|---|---|---|
| **Rank 01** (`CEIPL`, `MerkleCustodyLedger`, WORM vault POSIX 0400) | Master exhibit sealed read-only; every disclosure event appended as Merkle custody event | Inbound (read master) / Outbound (append ledger) |
| **Rank 02** (`CDVF`, `FalseEngine`) | Positive AI-watermark intake detection → `FalseEngine` manipulation signal | Outbound |
| **Rank 14** (`UFREDF`, disclosure manifest) | `ExternalAiWatermarkReport` + `DerivativeWatermarkExportRecord` embedded in disclosure manifest; Section 63 BSA Part-B record | Outbound |
| **Rank 15** (signed ONNX weights) | `AudioSeal` intake detector weights loaded from Rank 15 air-gapped signed registry | Inbound |
| **Rank 17** (`MultiIndexHammingIndex`, PDQ) | Leaked-file → candidate master lookup via `d_PDQ ≤ 31` | Inbound |
| **Rank 19** (`CCHDF`, 8-carrier steganalysis) | Signed derivative records & watermark metadata available for PSEA/handoff | Outbound |

Zero-mutation guarantee: `watermark_guard` engine never opens the WORM master for write; `IntegrityFailure` (pre-decode hash mismatch) halts before any watermark operation (Invariant 6). No sixth VISTA engine is created — Rank 20 is a cross-cutting watermarking guard, not a VISTA engine (Invariant 1).
