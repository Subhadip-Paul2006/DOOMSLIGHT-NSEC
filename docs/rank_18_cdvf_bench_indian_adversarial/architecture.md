# Rank 18 — CDVF-Bench-India: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Calibration & Adversarial Benchmarking — Wave 3 sovereign release gating
**Rank:** 18 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `tests/benchmarks/degradation_sim.py`, `tests/benchmarks/calibration_auditor.py`, `tests/benchmarks/split_guard.py`, `tests/benchmarks/release_gate.py`, `ps05/engines/vdf.py` (Rank 02 CDVF consumption)
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Air-gap:** 100% offline — zero network egress, stdlib + `numpy` + `scipy` + `pydantic` + local `ffmpeg` only

---

## 1. End-to-End Benchmark & Calibration Architecture Diagrams

### 1.1 Mermaid flow — clean cohort to signed CalibrationCertificate

```mermaid
flowchart TB
    classDef readOnly fill:#f9f,stroke:#333,stroke-width:2px
    classDef branch1 fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef branch2 fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef branch3 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef branch4 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef consumer fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef worm fill:#eceff1,stroke:#455a64,stroke-width:2px
    classDef halt fill:#ffcdd2,stroke:#b71c1c,stroke-width:3px

    COHORT[("Rank 17 deduplicated Indian clean cohort<br/>read-only, WORM-sealed input_artifact_hash")]:::readOnly
    REG[Rank 15 SignedModelWeightRegistry<br/>fail-closed bundle integrity gate<br/>SHA-256 + SHA3-512 pre-load]:::halt

    subgraph B1["Branch 1 — IndianDegradationSimulator<br/>deterministic multi-hop degradation"]
        direction TB
        D1[WA-STD: 848px, H.264 CRF 28-32, Opus 16-24kHz]:::branch1
        D2[WA-HD: 720p, CRF 23-28, AAC 48kHz]:::branch1
        D3[TG-720p / IG-REELS]:::branch1
        D4[AMR-NB-8KHZ telephony, 300-3400 Hz]:::branch1
        D5[CCTV-DVR-IR: 10-15 fps VFR, IR monochrome]:::branch1
        D6[Multi-hop G=2, G=3 chains]:::branch1
    end

    subgraph B2["Branch 2 — RegionalAdversarialSuite<br/>Indian cohorts + anti-forensic stressors"]
        direction TB
        S1[Skin-tone MST 4-9, occlusions]:::branch2
        S2[Languages: Hindi, Bengali, Bhojpuri, Maithili,<br/>Marathi, Tamil, Telugu, Urdu]:::branch2
        S3[FGSM/PGD eps {2/255, 4/255}]:::branch2
        S4[Blur/unsharp-mask laundering, noise SNR 5-10 dB]:::branch2
        S5[Border-padding / crop evasion]:::branch2
    end

    subgraph B3["Branch 3 — CalibrationAndOodAuditor<br/>ECE, MCE, Brier, FPR@95TPR, AURC, conformal"]
        direction TB
        C1[Split-conformal fit per hop tier G: T_G, Platt (a_G,b_G), q̂_{1-alpha}(G)]:::branch3
        C2[ECE / MCE 15-bin, Brier, AUROC, FPR@95TPR]:::branch3
        C3[AURC risk-coverage, abstention gate, Δ_FPR fairness]:::branch3
    end

    subgraph B4["Branch 4 — BenchRegressionGate<br/>fail-closed release gate + Ed25519 certificate"]
        direction TB
        G1[SLA checks: ECE ≤ 0.025 (G≤1), FPR@95TPR ≤ 1.0%,<br/>coverage ≥ 94% (α=0.05), Δ_FPR ≤ 1.5%, PDQ split isolation]:::branch4
        G2[PASS → sign calibration_profile_vX.json + CalibrationCertificate]:::branch4
        G3[FAIL → permanent block, audit log, never retry]:::branch4
    end

    CON02[Rank 02 CDVF — HopConditionedConformalArbiter<br/>consumes calibration_profile_vX.json]:::consumer
    CON03[Rank 03 IMLF — HopConditionedMaskRefiner]:::consumer
    CON05[Rank 05 AURAS — audio calibration profile]:::consumer
    CON15[Rank 15 weights.manifest.json — signed only after gate pass]:::consumer
    CON14[Rank 14 UFREDF — ReproducibilityManifest embeds metrics]:::consumer

    WORM[("CEIPL WORM Vault — dual-hash lineage<br/>SHA-256 + SHA3-512 to original cohort")]:::worm

    COHORT --> REG
    REG -->|bundle OK| B1
    REG -->|integrity failure → HALT| HALT[("IntegrityFailure — permanent halt")]:::halt
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 -->|PASS| CON02
    B4 -->|PASS| CON03
    B4 -->|PASS| CON05
    B4 -->|PASS| CON15
    B4 -->|PASS| CON14
    B4 -->|FAIL| BLOCK[("Release blocked — no manifest signed")]:::halt
    C1 --> WORM
    G2 --> WORM

    linkStyle default stroke-width:2px,fill:none,stroke:#666
    style REG font-size:13px,stroke:#b71c1c
    style B1 font-size:13px
    style B2 font-size:13px
    style B3 font-size:13px
    style B4 font-size:13px
```

### 1.2 ASCII diagram — hop-conditioned split-conformal protocol

```
CLEAN COHORT (Rank 17, read-only)
        │
        ▼
┌─────────────────────────────────────────────┐
│ PdqClusterSplitGuard                        │
│ d_PDQ(x_i, x_j) > 31 across splits          │
│ Zero near-duplicate leakage train↔cal↔test  │
└─────────────────────────────────────────────┘
        │
        ├─► D_train(G)  (detector fitting only — not used for calibration)
        ├─► D_cal(G)    │  disjoint per hop tier G ∈ {0,1,2,3}
        └─► D_test(G)   │  strictly held out, never touched during fitting
                        │
                        ▼
            IndianDegradationSimulator
            WA-STD / WA-HD / TG-720p / IG-REELS /
            AMR-NB-8KHZ / CCTV-DVR-IR (seeded)
                        │
                        ▼
            RegionalAdversarialSuite
            MST strata × language strata × FGSM/PGD/noise/crop
                        │
                        ▼
            Evaluate Ranks 02/03/04/05/06/16 → logits, masks, OOD energy
                        │
                        ▼
            ┌─────────────────────────────────────────┐
            │ CalibrationAndOodAuditor                │
            │ per hop tier G:                         │
            │   T_G = argmin NLL on D_cal(G)          │
            │   Platt (a_G, b_G) on D_cal(G)          │
            │   q̂_{1-alpha}(G) = Quantile(            │
            │       ceil((n_G+1)(1-alpha))/n_G        │
            │       of non-conformity scores s_i)     │
            │   tau_OOD = Mahalanobis/energy threshold│
            └─────────────────────────────────────────┘
                        │
                        ▼
            Audit: ECE, MCE, Brier, FPR@95TPR, AURC,
                   empirical coverage, Δ_FPR per stratum/G
                        │
                        ▼
            ┌─────────────────────────────────────────┐
            │ BenchRegressionGate                     │
            │   ECE ≤ 0.025 (G≤1) / ≤ 0.040 (G=2)     │
            │   FPR@95TPR ≤ 1.0% (G≤1) / ≤ 2.5% (G=2) │
            │   coverage ≥ 94% (α=0.05)               │
            │   Δ_FPR ≤ 1.5%                          │
            │   PDQ split isolation — PASS            │
            └─────────────────────────────────────────┘
                        │
          ┌─────────────┴─────────────┐
          ▼                           ▼
    PASS                              FAIL
    sign calibration_profile_vX.json  permanent block
    Ed25519 CalibrationCertificate  audit log, never retry
    → Rank 02 / 03 / 05             no manifest signed
    → Rank 15 weights.manifest.json
    → Rank 14 UFREDF ReproducibilityManifest
```

---

## 2. Deterministic Multi-Hop Indian Degradation Pipeline Architecture

### 2.1 Seeded ffmpeg / DSP transform recipes

Every degradation recipe is pinned to a fixed master seed and exact ffmpeg parameters so identical inputs produce bit-identical degraded cohorts on any lab machine:

| Recipe ID | Platform | Video transform | Audio transform | Hop count G | Seed |
|---|---|---|---|---|---|
| `WA-STD` | WhatsApp Standard | scale `min(iw,848):-2`, `libx264` CRF 28–32, `yuv420p` | `aac`/`opus` 16–24 kHz | 1 | 20261208 |
| `WA-HD` | WhatsApp HD | `HD 720p`, `libx264` CRF 23–28, `yuv420p` | `aac` 48 kHz | 1 | 20261209 |
| `TG-720p` | Telegram Stream | `720p`, `libx264` CRF 26–30 | `opus` 48 kHz | 1 | 20261210 |
| `IG-REELS` | Instagram Reels | `1080x1920` vertical, `libx264` CRF 24–28 | `aac` 44.1 kHz | 1 | 20261211 |
| `AMR-NB-8KHZ` | Indian narrowband telephony | n/a | bandpass 300–3400 Hz + AMR-NB 8 kHz | 1 | 20261212 |
| `CCTV-DVR-IR` | Budget Indian CCTV DVR | `10–15 fps` VFR, low-bitrate `H.264`, IR monochrome + shot noise | n/a | 0 (native) | 20261213 |

Multi-hop chains compose recipes sequentially: `G=2` = `WA-STD → IG-REELS`, `G=3` = `Original → WhatsApp → Instagram → WhatsApp`. Each hop applies its recipe to the previous hop's output, preserving deterministic PTS/DTS and container metadata for Rank 09 CSTV correlation.

### 2.2 Reproducibility guarantee

- Fixed NumPy/SciPy seeds (`20261208` base, derived per recipe).
- No wall-clock dependence in degradation or scoring.
- Identical clean exhibit + identical recipe + identical seed ⇒ bit-identical degraded output (max abs diff 0.0 across re-runs on identical hardware).

---

## 3. Stratified Cohort & Fairness Auditing Architecture

### 3.1 Cohort tagging schema (analytical metadata, no PII)

Every exhibit in the Indian clean cohort is tagged (read-only, never written to production weights):

| Tag | Values | Purpose |
|---|---|---|
| `skin_tone_bin` | MST-4, MST-5, MST-6, MST-7, MST-8, MST-9 | Demographic fairness stratification |
| `language_code` | `hi`, `en-IN`, `bn`, `bho`, `mai`, `mr`, `ta`, `te`, `ur` | Linguistic fairness stratification |
| `camera_tier` | `mobile_whatsApp`, `telegram`, `instagram_reels`, `cctv_ir`, `dvr_night` | Device-tier stratification |
| `compression_hop_count` | `G ∈ {0, 1, 2, 3}` | Hop-conditioned calibration tier |
| `attack_family` | `clean`, `fgsm`, `pgd`, `blur`, `unsharp`, `noise`, `crop`, `border_pad` | Adversarial stratum |
| `input_artifact_hash` | SHA-256 hex (CEIPL) | Cryptographic lineage to original exhibit |

### 3.2 Fairness disparity computation

For each stratum pair `(c_1, c_2)` across skin-tone and language dimensions:

```
Δ_FPR = max_{c_1, c_2} | FPR(c_1) − FPR(c_2) |
```

Release gate requires `Δ_FPR ≤ 1.5%`. Fairness reports are emitted per hop tier `G` and per attack family, archived in Rank 14 `UFREDF` for the Section 63 BSA expert dossier. No raw biometric templates or identity data leave the benchmark harness — only aggregate stratum metrics.

---

## 4. Hop-Conditioned Calibration Fitting & OOD Thresholding Architecture

### 4.1 Split-conformal protocol (strict isolation)

For each hop tier `G ∈ {0, 1, 2, 3}`:

1. **Disjoint splits**: `D_train(G)`, `D_cal(G)`, `D_test(G)` are strictly disjoint, enforced by `PdqClusterSplitGuard` (PDQ `d_H > 31` across all split boundaries).
2. **Temperature scaling**: `T_G = argmin_T NLL(softmax(logits / T), y)` fitted on `D_cal(G)` only via `scipy.optimize.minimize` (L-BFGS-B).
3. **Platt scaling**: bivariate `(a_G, b_G)` fitted on `D_cal(G)` calibrated probabilities.
4. **Conformal quantile**: non-conformity scores `s_i = 1 − p̂_{y_i}(x_i; T_G)` on `D_cal(G)` of size `n_G`:

```
q̂_{1−α}(G) = Quantile_{ ceil((n_G + 1)(1 − α)) / n_G }({s_i})
```

5. **Prediction set**: `C_{1−α}(x, G) = { y : 1 − p̂_y(x; T_G) ≤ q̂_{1−α}(G) }`, guaranteeing finite-sample marginal coverage `P(Y ∈ C_{1−α}(X, G)) ≥ 1 − α`.

### 4.2 OOD thresholding

Mahalanobis distance and energy score computed on penultimate-layer features from `D_cal(G)`. `τ_OOD(G)` set at the `(1 − α)` quantile of calibration OOD scores. Exhibits with energy below `τ_OOD` or Mahalanobis distance above threshold trigger `ABSTAIN_OOD_OR_DEGRADED` — Rank 02 abstains rather than fabricating an accusation.

### 4.3 Isolation enforcement

`D_cal(G)` is never exposed to detector training, hyperparameter search, or test evaluation. The conformal quantile and temperature are fit once per hop tier and frozen in `calibration_profile_vX.json`. Re-fitting requires a new benchmark run ID and re-approval through Branch 4.

---

## 5. Cross-Subsystem Integration Contracts

| From/to subsystem | Contract | Direction |
|---|---|---|
| **Rank 15** (`SignedModelWeightRegistry`) | Candidate ONNX/safetensors bundle consumed only after fail-closed integrity gate | Inbound |
| **Rank 17** (`MultiIndexHammingIndex`, deduplicated cohort) | Clean Indian cohort + PDQ cluster split isolation (`d_H > 31`) | Inbound |
| **Rank 02** (`CDVF`, `HopConditionedConformalArbiter`) | Consumes `calibration_profile_vX.json`: `T_G`, Platt `(a_G, b_G)`, `q̂_{1−α}(G)`, `τ_OOD(G)` | Outbound |
| **Rank 03** (`IMLF`, `HopConditionedMaskRefiner`) | Consumes hop-conditioned calibration parameters for mask refinement | Outbound |
| **Rank 05** (`AURAS`) | Consumes `AMR-NB-8KHZ` audio calibration profile | Outbound |
| **Rank 14** (`UFREDF`, `ReproducibilityManifest`) | Embeds ECE, MCE, Brier, FPR@95TPR, AURC, coverage, `Δ_FPR` per stratum | Outbound |
| **Rank 15** (`weights.manifest.json`) | `calibration_profile_vX.json` hash embedded; manifest signed only after Branch 4 PASS | Outbound |

No sixth VISTA engine is created — Rank 18 feeds the five canonical engines only (AGENTS.md Invariant 1). Original clean cohort remains read-only (Invariant 4); every calibration artifact carries CEIPL dual-hash lineage (Invariant 5); Rank 15 bundle integrity mismatch halts before benchmarking (Invariant 6).

*End of architecture.md.*
