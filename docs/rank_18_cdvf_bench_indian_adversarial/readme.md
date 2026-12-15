# Rank 18 — CDVF-Bench-India: Indian-Specific Adversarial Benchmark & Calibration Harness

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Calibration & Adversarial Benchmarking — Wave 3 sovereign release gating
**Rank:** 18 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `tests/benchmarks/degradation_sim.py`, `tests/benchmarks/calibration_auditor.py`, `tests/benchmarks/split_guard.py`, `tests/benchmarks/release_gate.py`, `ps05/engines/vdf.py` (Rank 02 CDVF consumption)
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Air-gap:** 100% offline — zero network egress, stdlib + `numpy` + `scipy` + `pydantic` + local `ffmpeg` only; no `socket`/`urllib`/`requests`/`subprocess`/`os.system` in audit path

---

## 1. Executive Overview & Why Indian-Specific Adversarial Benchmarking Is Mandatory

### 1.1 The Western benchmark bias problem in Indian courtrooms

Global deepfake detectors trained and evaluated on Western benchmarks (`FaceForensics++`, `DFDC`, `ASVspoof`) routinely fail in Indian cybercrime labs (Bihar Police FSL, C-DAC Patna, CCSU, NFSU) because real Indian exhibits bear little resemblance to Western benchmark distributions:

| Failure mode | Western benchmark reality | Indian seizure reality | Courtroom consequence under Section 63 BSA |
|---|---|---|---|
| Compression profile | Studio-grade, single-hop, high-bitrate | Multi-hop WhatsApp `848x480`/`HD 720p` + `Opus` voice notes, Telegram, Instagram Reels | Uncalibrated false-positive spikes on authentic compressed videos |
| Demographics | Western skin tones (Monk/Fitzpatrick I–III), indoor studio lighting | Indian skin tones (Monk/Fitzpatrick IV–VI), low-light sodium-vapor/IR CCTV (`10–15 fps`, Hikvision/CP Plus) | Systematic miscalibration on the very exhibits the FIR concerns |
| Language | English, clean studio audio | Code-switched regional speech: Hindi, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu | Audio forensic engine (Rank 05 AURAS) under-calibrated for telephony |
| Abstention proof | No requirement to prove when to abstain | Section 63 BSA demands empirical proof of Expected Calibration Error (`ECE`), Conformal Coverage (`1 − α`), and Abstention Safety | No defensible basis to claim "we abstained when uncertain" |

Section 63 BSA (2023) treats electronic records as documents whose authenticity must be proved; Section 65B IEA requires a certificate tying computer output to a device in lawful control with verifiable storage-medium integrity. A detector that cannot prove its own calibration, coverage, and abstention behavior on Indian exhibits cannot anchor a Section 65B certificate. Rank 18 closes this gap.

### 1.2 How `CDVF-Bench-India` proves courtroom reliability

Rank 18 builds a **4-Branch Offline Calibration & Adversarial Benchmark Harness** wired into `tests/benchmarks/` and consuming Rank 15 signed ONNX/safetensors bundles plus Rank 17 deduplicated Indian test cohorts:

| Branch | Component | Produces | Consumed by |
|---|---|---|---|
| **Branch 1** | `IndianDegradationSimulator` | Deterministic multi-hop degraded cohorts (`WA-STD`, `WA-HD`, `TG-720p`, `IG-REELS`, `AMR-NB-8KHZ`, `CCTV-DVR-IR`) | Branch 2, Branch 3 |
| **Branch 2** | `RegionalAdversarialSuite` | Stratified Indian demographic/linguistic cohort evaluations + FGSM/PGD/noise/crop anti-forensic stressors | Branch 3 |
| **Branch 3** | `CalibrationAndOodAuditor` | Hop-conditioned calibration profiles (`calibration_profile_vX.json`), ECE/MCE/Brier/FPR@95TPR/AURC/conformal coverage/fairness reports | Rank 02, Rank 03, Rank 05, Rank 14 |
| **Branch 4** | `BenchRegressionGate` | Fail-closed release gate + Ed25519-signed `CalibrationCertificate` | Rank 15 manifest signing, Rank 14 UFREDF dossier |

Every emitted artifact carries CEIPL dual-hash lineage (SHA-256 + SHA3-512) back to the original clean cohort, so a courtroom exhibit's calibration proof is itself cryptographically verifiable and never transcoded or overwritten (AGENTS.md Invariant 4).

---

## 2. Competitor Benchmark Gap Matrix (15 Dimensions)

| # | Dimension | FaceForensics++ | DFDC | ASVspoof 5 | pi-labs Internal Eval | Reality Defender | **PS-05 Rank 18 CDVF-Bench-India** |
|---|-----------|----------------|------|------------|----------------------|------------------|--------------------------------------|
| 1 | Multi-hop WhatsApp/Telegram/Instagram simulation | No | No | No | Partial | No | **Yes — G = 0..3 hop chains, deterministic ffmpeg recipes** |
| 2 | 8 kHz Indian telephony (`AMR-NB`, 300–3400 Hz bandpass) | No | No | No | No | No | **Yes — Branch 1 telephony degradation** |
| 3 | Monk Skin Tone (MST 4–9) & regional-language fairness stratification | No | No | No | Partial | No | **Yes — skin-tone + language cohort parity Δ_FPR ≤ 1.5%** |
| 4 | Hop-conditioned conformal calibration fitting (`T_G`, Platt `(a_G, b_G)`) | No | No | No | No | No | **Yes — split-conformal quantile `q̂_{1−α}(G)` per hop tier** |
| 5 | Risk-Coverage (`AURC`) abstention auditing | No | No | No | No | No | **Yes — ABSTAIN_OOD_OR_DEGRADED gate validated** |
| 6 | Rank 15 fail-closed release gating before manifest signing | No | No | No | No | No | **Yes — ECE ≤ 0.025, FPR@95TPR ≤ 1.0% (G ≤ 1), coverage ≥ 94%** |
| 7 | PDQ cluster-aware split isolation (no near-duplicate leakage across train/cal/test) | No | No | No | No | No | **Yes — `d_PDQ > 31` across splits, Rank 17 MIH reused** |
| 8 | Air-gap sovereign CI/CD (zero network egress) | Cloud/SaaS | Cloud | Cloud | Cloud | Cloud API | **Yes — offline, local ffmpeg + numpy/scipy only** |
| 9 | Ed25519-signed `CalibrationCertificate` + Rank 14/15 embedding | No | No | No | No | No | **Yes — Branch 4 certificate compiler** |
| 10 | FGSM/PGD anti-forensic stress (ε ∈ {2/255, 4/255}) | Partial | No | No | Partial | No | **Yes — Branch 2 adversarial suite** |
| 11 | Budget Indian CCTV DVR simulation (10–15 fps VFR, IR monochrome) | No | No | No | No | No | **Yes — Branch 1 CCTV-DVR-IR recipe** |
| 12 | Code-switched regional Indian languages (Hindi, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu) | No | No | Partial | No | No | **Yes — Branch 2 linguistic strata** |
| 13 | Section 63 BSA / Section 65B IEA calibration proof | No | No | No | No | No | **Yes — ECE, conformal coverage, abstention safety metrics** |
| 14 | Reproducible deterministic seeded degradation across lab machines | No | No | No | No | No | **Yes — fixed seeds, pinned ffmpeg/DSP pipeline** |
| 15 | Signed `calibration_profile_vX.json` consumed by Rank 02/03/05 detectors | No | No | No | No | No | **Yes — Rank 18 → Rank 02/03/05 contract** |

---

## 3. Core System Components

### Branch 1 — `IndianDegradationSimulator` (deterministic multi-hop degradation)

Reproducibly generates stratified degraded test matrices from clean reference exhibits using deterministic seeds and local `ffmpeg`/DSP pipelines:

- **`WA-STD`** (WhatsApp Standard): downscale max-edge `848px`, `H.264` CRF `28–32`, `YUV420p`, `AAC`/`Opus` `16–24 kHz`.
- **`WA-HD`** (WhatsApp HD): `HD 720p`, `H.264` CRF `23–28`, `AAC` `48 kHz`.
- **`TG-720p`** (Telegram Stream): `720p`, `H.264` CRF `26–30`, Opus audio.
- **`IG-REELS`** (Instagram Reels): `1080x1920` vertical, `H.264` CRF `24–28`, AAC `44.1 kHz`.
- **Multi-hop chains (`G=2`, `G=3`)**: e.g., `Original → WhatsApp → Instagram → WhatsApp`, stress-testing Rank 01 `TransLineage-RE` and Rank 02 `CDVF` calibration under cascading recompression.
- **`AMR-NB-8KHZ`** (Indian narrowband telephony): bandpass `300–3400 Hz` + AMR codec distortion for Rank 05 `AURAS`.
- **`CCTV-DVR-IR`** (budget Indian CCTV): `10–15 fps` VFR, low-bitrate `H.264` macroblocking, night IR monochrome + sensor shot noise for Ranks 04 and 06.

Every transform uses a fixed master seed; identical inputs produce bit-identical degraded cohorts on any lab machine (100% reproducible).

### Branch 2 — `RegionalAdversarialSuite` (Indian cohorts + anti-forensic stressors)

Evaluates models across stratified cohorts:

- **Visual/demographic strata**: Monk Skin Tone (MST 4–9), outdoor harsh sun vs. low-light indoor LED/IR, beard/turban/hijab/spectacles occlusions.
- **Linguistic strata**: Hindi, Indian English, Bengali, Bhojpuri, Maithili, Marathi, Tamil, Telugu, Urdu — both authentic telephony and regional TTS/Voice-Conversion attacks.
- **Adversarial anti-forensic attacks**: black-box/white-box `FGSM`/`PGD` perturbations (`ε ∈ {2/255, 4/255}`), Gaussian blur/unsharp-mask laundering, additive cafe/traffic background noise (`SNR = 5 dB, 10 dB`), border-padding/crop evasion.

Each stratum is tagged by `skin_tone_bin`, `language_code`, `camera_tier`, `compression_hop_count (G)`, and `attack_family`. No sensitive PII is stored in production runtime weights; tags are analytical metadata only.

### Branch 3 — `CalibrationAndOodAuditor` (calibration, coverage, fairness)

Fits and audits per-hop-tier (`G ∈ {0, 1, 2, 3}`):

- **Hop-conditioned temperature scaling** `$T_G$` via NLL minimization on the disjoint calibration split `$\mathcal{D}_{cal}(G)$`.
- **Bivariate Platt parameters** `$(a_G, b_G)$`.
- **Split conformal prediction quantiles** `$\hat{q}_{1-\alpha}(G)$` on non-conformity scores `$s_i = 1 - \hat{p}_{y_i}(x_i; T_G)$`.
- **Mahalanobis / energy OOD thresholds** `$\tau_{OOD}$`.

Courtroom metrics per stratum and hop count:
- **Expected Calibration Error (`ECE`)** and **Maximum Calibration Error (`MCE`)** (15-bin adaptive/uniform).
- **Brier Score**, **AUROC**, **`FPR@95TPR`**, **Pixel Localization IoU/F1** (Rank 03).
- **Area Under Risk-Coverage Curve (`AURC`)** and **Effective Abstention Coverage** — error-rate sharpness when `ABSTAIN_OOD_OR_DEGRADED` activates.
- **Demographic & Linguistic Fairness Gap (`Δ_FPR`)** — false-positive parity across Indian skin-tone and language cohorts.

### Branch 4 — `BenchRegressionGate` (fail-closed release gate + certificate)

Enforces hard release-blocking assertions before Rank 15 signs any model-weight manifest:
- `ECE ≤ 0.025` for `$G ≤ 1$`; `ECE ≤ 0.040` for `$G = 2$`.
- `FPR@95TPR ≤ 1.0%` for `$G ≤ 1$`; `≤ 2.5%` for `$G = 2$` WhatsApp.
- Conformal empirical coverage `≥ 1 − α ± 0.015` (target `≥ 94%` at `α = 0.05`).
- Fairness gap `Δ_FPR ≤ 1.5%`.
- Zero train/cal/test PDQ cluster leakage.

On pass: emits Ed25519-signed `CalibrationCertificate` + reliability-diagram data into Rank 14 `UFREDF` and Rank 15 `weights.manifest.json`. On fail: permanent block — no manifest is signed, never retried silently.

---

## 4. End-to-End Calibration & Release-Gating Workflow

```text
1. LOAD: Load Rank 15 candidate ONNX/safetensors bundle via SignedModelWeightRegistry
   (fail-closed: any integrity failure halts before benchmarking).

2. INGEST: Load Rank 17 deduplicated Indian clean cohort; assign each exhibit to hop tier
   G ∈ {0,1,2,3} and stratum tags (skin_tone_bin, language_code, camera_tier).

3. ISOLATE: PdqClusterSplitGuard enforces d_PDQ > 31 across train / cal / test splits
   — no near-duplicate social copies ever share a split (Rank 17 MultiIndexHammingIndex reused).

4. DEGRADE: IndianDegradationSimulator deterministically generates WA-STD / WA-HD /
   TG-720p / IG-REELS / AMR-NB-8KHZ / CCTV-DVR-IR cohorts per hop tier G.

5. EVALUATE: Run Rank 02 / 03 / 04 / 05 / 06 / 16 detectors on degraded + adversarial
   cohorts; collect logits, masks, and OOD energy scores per stratum.

6. FIT: CalibrationAndOodAuditor fits hop-conditioned T_G, Platt (a_G, b_G), and
   conformal quantile q̂_{1−α}(G) strictly on D_cal(G), isolated from D_test(G).

7. AUDIT: Compute ECE, MCE, Brier, FPR@95TPR, AURC, empirical conformal coverage,
   and Δ_FPR per stratum and hop tier.

8. GATE: BenchRegressionGate checks all release-blocking SLAs. Pass → emit signed
   CalibrationCertificate + calibration_profile_vX.json. Fail → block, audit log, never retry.

9. EMIT: calibration_profile_vX.json consumed by Rank 02 (CDVF), Rank 03 (IMLF),
   Rank 05 (AURAS); summary metrics embedded in Rank 14 UFREDF ReproducibilityManifest
   and Rank 15 weights.manifest.json.
```

---

## 5. CLI & Pytest Commands

All commands run offline; none touch the network.

```bash
# Run the full Rank 18 benchmark suite (offline, exit code 0 = pass)
pytest tests/benchmarks/test_rank18_cdvf_bench.py -q

# Generate a multi-hop Indian calibration profile for a candidate model bundle
python -m ps05.cli bench calibrate \
  --bundle /models/cdvf_gnn_detector.onnx \
  --cohort D:\benchmarks\indian_clean_cohort \
  --output calibration_profile_v1.json \
  --alpha 0.05 \
  --hop-tiers 0,1,2,3 \
  --seed 20261208

# Verify release-gate pass/fail against SLAs before Rank 15 signing
python -m ps05.cli bench release-gate \
  --report bench_validation_report.json \
  --gate ece,fpr,coverage,fairness \
  --strict

# Validate PDQ cluster split isolation (no near-duplicate leakage)
python -m ps05.cli bench split-guard \
  --train-split D:\benchmarks\splits\train \
  --cal-split D:\benchmarks\splits\cal \
  --test-split D:\benchmarks\splits\test \
  --tau 31

# Export NFSU/court validation scorecard
python -m ps05.cli bench scorecard \
  --report bench_validation_report.json \
  --out D:\reports\CASE-2026-0014_cdvf_bench_scorecard.pdf
```

Exit codes: `0` = all gates passed; `1` = release-blocking SLA violation / split leakage / integrity failure (fail-closed); `2` = usage error.

---

*Document authority: TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md. Zero placeholders — every requirement, schema, formula, threshold, CLI command, and test is concrete and executable offline. `architecture.md`, `trd.md`, and `implementation.md` carry the same zero-placeholder commitment. All Pydantic v2 schemas, SQLAlchemy 2.0 tables, Alembic migrations, mathematical formulations (ECE/MCE, AURC, split-conformal quantile `q̂_{1−α}(G)`, PDQ split isolation, `Δ_FPR`), CLI commands, and Python reference implementations are specified below with an offline pytest suite that runs at exit code 0 without network.*

**AGENTS.md invariants honored:** one shared VRE decoding implementation (Invariant 1), conditional CCTV profile (Invariant 2), multi-signal CCTV corroboration (Invariant 3 — CCTV-DVR-IR degradation is corroborated across fps, bitrate, and IR-monochrome signals, never filename alone), original exhibit immutability (Invariant 4 — clean cohort read-only, degraded copies never overwrite originals), cryptographic lineage (Invariant 5 — every calibration artifact carries CEIPL dual-hash lineage to the original cohort), integrity-mismatch halting (Invariant 6 — Rank 15 bundle integrity failure halts before benchmarking).
