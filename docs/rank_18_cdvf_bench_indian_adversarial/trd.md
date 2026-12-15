# Rank 18 — CDVF-Bench-India: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Calibration & Adversarial Benchmarking — Wave 3 sovereign release gating
**Rank:** 18 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Canonical Package:** `tests/benchmarks/degradation_sim.py`, `tests/benchmarks/calibration_auditor.py`, `tests/benchmarks/split_guard.py`, `tests/benchmarks/release_gate.py`

---

## 1. Formal Technical Requirements & Invariants (REQ-R18-001 .. REQ-R18-030)

| ID | Requirement | Invariant / Threshold |
|---|---|---|
| REQ-R18-001 | Zero train/cal/test data leakage — PDQ cluster split isolation | `∀ (x_i ∈ D_train, x_j ∈ D_test) : d_PDQ(x_i, x_j) > 31` (Rank 17 `MultiIndexHammingIndex` reused) |
| REQ-R18-002 | Disjoint calibration split per hop tier | `D_cal(G)` strictly disjoint from `D_test(G)` for each `G ∈ {0, 1, 2, 3}`; enforced before fitting |
| REQ-R18-003 | Deterministic degradation reproducibility | Identical clean exhibit + recipe + seed ⇒ bit-identical degraded output; max abs diff 0.0 across re-runs |
| REQ-R18-004 | Degradation recipe coverage | `WA-STD`, `WA-HD`, `TG-720p`, `IG-REELS`, `AMR-NB-8KHZ`, `CCTV-DVR-IR`; multi-hop `G=2`, `G=3` chains |
| REQ-R18-005 | Expected Calibration Error bound — low hop | `ECE ≤ 0.025` for `G ≤ 1` (15-bin adaptive/uniform) |
| REQ-R18-006 | Expected Calibration Error bound — high hop | `ECE ≤ 0.040` for `G = 2` |
| REQ-R18-007 | Maximum Calibration Error bound | `MCE ≤ 2 × ECE bound` for the applicable hop tier |
| REQ-R18-008 | FPR@95TPR bound — low hop | `≤ 1.0%` for `G ≤ 1` |
| REQ-R18-009 | FPR@95TPR bound — high hop | `≤ 2.5%` for `G = 2` WhatsApp |
| REQ-R18-010 | Conformal empirical coverage | `≥ 1 − α ± 0.015`; target `≥ 94%` at `α = 0.05`, finite-sample guarantee |
| REQ-R18-011 | Demographic/linguistic fairness gap | `Δ_FPR = max_{c_1,c_2} \|FPR(c_1) − FPR(c_2)\| ≤ 1.5%` across skin-tone and language strata |
| REQ-R18-012 | Risk-Coverage / AURC selective abstention | Activating `ABSTAIN_OOD_OR_DEGRADED` on degraded `G=3` strictly reduces classification risk (AURC improves) |
| REQ-R18-013 | Hop-conditioned temperature scaling | `T_G` fitted via NLL minimization on `D_cal(G)` only, per `G ∈ {0, 1, 2, 3}` |
| REQ-R18-014 | Hop-conditioned Platt parameters | `(a_G, b_G)` fitted on `D_cal(G)` only, per hop tier |
| REQ-R18-015 | Split-conformal quantile | `q̂_{1−α}(G) = Quantile_{ceil((n_G+1)(1−α))/n_G}({s_i})` on `D_cal(G)` non-conformity scores |
| REQ-R18-016 | OOD thresholding | Mahalanobis / energy `τ_OOD(G)` at `(1−α)` quantile of `D_cal(G)` OOD scores; `ABSTAIN_OOD_OR_DEGRADED` gate |
| REQ-R18-017 | Calibration profile artifact | `calibration_profile_vX.json` emitted per model bundle + hop tier, Ed25519-signed |
| REQ-R18-018 | Fail-closed release gate | Branch 4 blocks Rank 15 manifest signing on any SLA violation; never retried silently |
| REQ-R18-019 | Rank 14 UFREDF embedding | ECE, MCE, Brier, FPR@95TPR, AURC, coverage, `Δ_FPR` embedded in `ReproducibilityManifest` |
| REQ-R18-020 | CEIPL dual-hash lineage | Every calibration artifact carries SHA-256 + SHA3-512 lineage to the original clean cohort |
| REQ-R18-021 | Original exhibit immutability | Clean cohort read-only; degraded copies never overwrite or transcode originals |
| REQ-R18-022 | Air-gap execution | Zero network egress; stdlib + `numpy` + `scipy` + `pydantic` + local `ffmpeg` only |
| REQ-R18-023 | No PII in production weights | Stratum tags (`skin_tone_bin`, `language_code`, etc.) are analytical metadata only; no biometric templates or identity data |
| REQ-R18-024 | Anti-gaming — threshold overfitting | `D_test(G)` never used in fitting; re-fit requires new benchmark run ID + re-approval |
| REQ-R18-025 | Anti-gaming — PDQ identity leakage | Near-duplicate social copies (`d_PDQ ≤ 31`) never share train/cal/test split |
| REQ-R18-026 | Deterministic seeds | Fixed master seed `20261208` derived per recipe; no wall-clock dependence |
| REQ-R18-027 | Deterministic re-run parity | Identical benchmark run ⇒ identical metrics; max abs diff ≤ 1e-5 on identical hardware |
| REQ-R18-028 | CLI release-gate commands | `ps05 bench calibrate`, `ps05 bench release-gate`, `ps05 bench split-guard`, `ps05 bench scorecard` — all offline |
| REQ-R18-029 | Offline pytest suite | `tests/benchmarks/test_rank18_cdvf_bench.py` exits 0 with no network; covers calibration, split isolation, release gate |
| REQ-R18-030 | Rank 19 handoff | Signed `calibration_profile_vX.json` and `CalibrationCertificate` ready for Rank 19 `CCHDF` 8-carrier steganalysis consumption |

---

## 2. Cryptographic & Reproducibility Formulations

### 2.1 Expected Calibration Error (ECE) & Maximum Calibration Error (MCE)

Partition predictions into `M = 15` bins `B_1, ..., B_M` by confidence. For bin `B_m` with `|B_m|` samples:

```
acc(B_m) = (1 / |B_m|) * Σ_{i ∈ B_m} 1[ŷ_i == y_i]
conf(B_m) = (1 / |B_m|) * Σ_{i ∈ B_m} p̂_i
ECE = Σ_{m=1}^{M} (|B_m| / N) * |acc(B_m) − conf(B_m)|
MCE = max_{m ∈ {1..M}} |acc(B_m) − conf(B_m)|
```

Computed per hop tier `G` and per stratum. `ECE` and `MCE` are computed on `D_test(G)` only, never on `D_cal(G)`.

### 2.2 Brier Score & AUROC

```
Brier = (1 / N) * Σ_{i=1}^{N} ||p̂_i − y_i_onehot||²
```

AUROC computed via rank statistics on calibrated probabilities vs. ground truth per stratum.

### 2.3 FPR@95TPR

Threshold `τ` chosen so `TPR(τ) = 0.95` on `D_test(G)`; `FPR@95TPR = FPR(τ)`. Bounded per REQ-R18-008 / REQ-R18-009.

### 2.4 Risk-Coverage Curve & Area Under Risk-Coverage (AURC)

For coverage `c ∈ (0, 1]`, let `R(c)` be the classification risk when the model abstains on the `1 − c` lowest-confidence (or highest-OOD-energy) examples:

```
AURC = ∫_{0}^{1} R(c) dc        (approximated by trapezoidal rule over coverage grid)
AURC_optimal = risk when abstaining on highest-risk examples first
AURC_random  = risk under random abstention
AURC_gap   = AURC − AURC_optimal
```

Activating `ABSTAIN_OOD_OR_DEGRADED` on `G=3` must strictly reduce `AURC_gap` vs. no abstention (REQ-R18-012).

### 2.5 Hop-Conditioned Split Conformal Calibration Quantile

Non-conformity scores `s_i = 1 − p̂_{y_i}(x_i; T_G)` on `D_cal(G)` of size `n_G`:

```
q̂_{1−α}(G) = Quantile_{ ceil((n_G + 1)(1 − α)) / n_G }({s_i})
```

Prediction set `C_{1−α}(x, G) = { y : 1 − p̂_y(x; T_G) ≤ q̂_{1−α}(G) }`. Finite-sample marginal coverage:

```
P(Y ∈ C_{1−α}(X, G)) ≥ 1 − α
```

Empirical coverage on `D_test(G)` must satisfy `≥ 1 − α ± 0.015` (REQ-R18-010).

### 2.6 PDQ Cluster-Aware Split Isolation Invariant

Using Rank 17's `MultiIndexHammingIndex` (32 × 8-bit buckets, exact recall for `d_H ≤ 31`):

```
∀ (x_i ∈ D_train ∪ D_cal, x_j ∈ D_test) : d_PDQ(x_i, x_j) > 31
∀ (x_i ∈ D_train, x_j ∈ D_cal)         : d_PDQ(x_i, x_j) > 31
```

Violation raises `BenchmarkSplitLeakageError` and halts the run (REQ-R18-001, REQ-R18-002, REQ-R18-025).

### 2.7 Cohort Fairness Disparity Metric

For strata `c` across skin-tone bins and language codes:

```
FPR(c) = FP(c) / (FP(c) + TN(c))
Δ_FPR = max_{c_1, c_2} |FPR(c_1) − FPR(c_2)|
```

Bounded `≤ 1.5%` per REQ-R18-011, computed per hop tier `G` and attack family.

### 2.8 Temperature Scaling (Platt / Temperature)

Calibrated probability `p̂_y(x; T_G) = softmax(logits(x) / T_G)_y`. `T_G` fitted by minimizing NLL on `D_cal(G)`:

```
T_G = argmin_T −(1 / n_G) * Σ_{i ∈ D_cal(G)} log softmax(logits(x_i) / T)_{y_i}
```

solved via `scipy.optimize.minimize` (L-BFGS-B), `T_G > 0` constraint.

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models inherit `pydantic.BaseModel` with `ConfigDict(frozen=True, str_strip_whitespace=True)`.

```python
class DegradationRecipeConfig(BaseModel):
    model_config = ConfigDict(frozen=True)
    recipe_id: Literal["WA-STD", "WA-HD", "TG-720p", "IG-REELS", "AMR-NB-8KHZ", "CCTV-DVR-IR"]
    platform_hop_chain: list[str]        # e.g. ["whatsapp", "instagram", "whatsapp"] for G=3
    max_edge_px: int | None              # 848 for WA-STD, 720 for WA-HD/TG, 1080 for IG
    crf: int | None                      # H.264 CRF range, e.g. 28-32
    audio_codec: str | None              # "aac", "opus", "amr-nb"
    sample_rate_hz: int | None           # 16000, 24000, 44100, 48000
    fps: float | None                    # 10-15 for CCTV-DVR-IR
    seed: int                            # deterministic master seed, derived from 20261208


class StratumEvaluationMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)
    stratum_name: str                    # e.g. "MST-6_hi_G1_clean"
    hop_count: int                       # 0..3
    language_code: str | None
    skin_tone_bin: str | None            # MST-4 .. MST-9
    camera_tier: str | None
    attack_family: str                   # clean, fgsm, pgd, blur, unsharp, noise, crop, border_pad
    sample_count: int                    # ge 1
    auroc: float                         # ge 0, le 1
    ece: float                           # ge 0
    mce: float                           # ge 0
    brier_score: float                   # ge 0
    fpr_at_95_tpr: float                 # ge 0, le 1
    aurc: float                          # ge 0
    abstention_rate: float               # ge 0, le 1
    empirical_conformal_coverage: float  # ge 0, le 1


class HopCalibrationParameters(BaseModel):
    model_config = ConfigDict(frozen=True)
    hop_count: int                       # 0..3
    temperature_T: float                 # gt 0
    platt_a: float
    platt_b: float
    conformal_quantile_q: float          # ge 0, le 1
    ood_energy_threshold: float          # tau_OOD(G)
    ood_mahalanobis_threshold: float
    tau_true: float                      # abstention lower threshold
    tau_false: float                     # abstention upper threshold
    fitted_on_split: Literal["D_cal"]    # always "D_cal", never D_test
    n_cal: int                           # ge 1
    alpha: float                         # ge 0, le 1, e.g. 0.05


class CalibrationProfile(BaseModel):
    model_config = ConfigDict(frozen=True)
    profile_id: str                      # e.g. "calibration_profile_v1"
    model_manifest_sha256: str           # pattern ^[0-9a-f]{64}$
    rank_02_cdvf_consumes: bool = True
    rank_03_imlf_consumes: bool = True
    rank_05_auras_consumes: bool = True
    hop_parameters: dict[int, HopCalibrationParameters]   # keyed by G
    stratum_metrics: list[StratumEvaluationMetrics]
    fairness_disparity: dict[str, float]   # delta_FPR per G and attack_family
    aurc_gap_reduction: float              # REQ-R18-012
    bsa_attribution_narrative: str
    custody_uri: str                       # worm://vault/...#sha256:...
    ed25519_signature: str | None        # signed by Branch 4 on PASS


class CdvfBenchValidationReport(BaseModel):
    model_config = ConfigDict(frozen=True)
    benchmark_run_id: str
    model_manifest_sha256: str
    overall_gate_passed: bool
    stratum_metrics: list[StratumEvaluationMetrics]
    fitted_hop_profiles: list[HopCalibrationParameters]
    fairness_disparity_report: dict[str, float]
    release_gate_assertions: dict[str, bool]   # REQ-R18-005 .. 011 results
    ed25519_signature: str | None
    bsa_attribution_narrative: str
    custody_uri: str
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Appended to `ps05/db/models.py` (no existing columns modified). Migration: `alembic revision --autogenerate -m "rank_18_cdvf_bench_india"` then `alembic upgrade head`.

```python
from sqlalchemy.dialects import postgresql
from sqlalchemy import BigInteger, Column, ForeignKey, String, Text, Float, Integer, Boolean, JSON, Enum
import uuid


class CdvfBenchRun(Base):
    __tablename__ = "cdvf_bench_runs"
    run_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    benchmark_run_id = Column(String, nullable=False, unique=True, index=True)
    model_manifest_sha256 = Column(String(64), nullable=False, index=True)
    overall_gate_passed = Column(Boolean, nullable=False, default=False)
    ed25519_signature = Column(String, nullable=True)
    bsa_attribution_narrative = Column(Text, nullable=True)
    custody_uri = Column(String, nullable=True)
    created_at_utc = Column(String, nullable=False)


class BenchStratumMetric(Base):
    __tablename__ = "bench_stratum_metrics"
    metric_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(postgresql.UUID(as_uuid=True), ForeignKey("cdvf_bench_runs.run_id"), nullable=False, index=True)
    stratum_name = Column(String, nullable=False, index=True)
    hop_count = Column(Integer, nullable=False)
    language_code = Column(String, nullable=True)
    skin_tone_bin = Column(String, nullable=True)
    camera_tier = Column(String, nullable=True)
    attack_family = Column(String, nullable=False)
    sample_count = Column(BigInteger, nullable=False)
    auroc = Column(Float, nullable=False)
    ece = Column(Float, nullable=False)
    mce = Column(Float, nullable=False)
    brier_score = Column(Float, nullable=False)
    fpr_at_95_tpr = Column(Float, nullable=False)
    aurc = Column(Float, nullable=False)
    abstention_rate = Column(Float, nullable=False)
    empirical_conformal_coverage = Column(Float, nullable=False)
    created_at_utc = Column(String, nullable=False)


class FittedCalibrationProfile(Base):
    __tablename__ = "fitted_calibration_profiles"
    profile_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(postgresql.UUID(as_uuid=True), ForeignKey("cdvf_bench_runs.run_id"), nullable=False, index=True)
    hop_count = Column(Integer, nullable=False, index=True)
    temperature_T = Column(Float, nullable=False)
    platt_a = Column(Float, nullable=False)
    platt_b = Column(Float, nullable=False)
    conformal_quantile_q = Column(Float, nullable=False)
    ood_energy_threshold = Column(Float, nullable=False)
    ood_mahalanobis_threshold = Column(Float, nullable=False)
    n_cal = Column(BigInteger, nullable=False)
    alpha = Column(Float, nullable=False)
    profile_json_sha256 = Column(String(64), nullable=False)
    created_at_utc = Column(String, nullable=False)


class BenchRegressionGate(Base):
    __tablename__ = "bench_regression_gates"
    gate_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(postgresql.UUID(as_uuid=True), ForeignKey("cdvf_bench_runs.run_id"), nullable=False, index=True)
    gate_name = Column(String, nullable=False)   # "ece", "fpr_95_tpr", "coverage", "fairness", "pdq_isolation"
    gate_passed = Column(Boolean, nullable=False)
    threshold_value = Column(Float, nullable=False)
    measured_value = Column(Float, nullable=False)
    created_at_utc = Column(String, nullable=False)
```

All new tables carry `uuid` primary keys and `created_at`/`updated_at` per the platform convention in `ps05/db/models.py`. `bench_regression_gates` links to `signed_weight_manifests` via `cdvf_bench_runs.model_manifest_sha256`.

---

## 5. Benchmark Integrity & Anti-Gaming Defenses

| Threat | Defense | Requirement |
|---|---|---|
| Threshold overfitting on test split | `D_test(G)` strictly held out; re-fit requires new run ID + Branch 4 re-approval | REQ-R18-002, REQ-R18-024 |
| Near-duplicate / identity leakage across splits | `PdqClusterSplitGuard` enforces `d_PDQ > 31`; `BenchmarkSplitLeakageError` on violation | REQ-R18-001, REQ-R18-025 |
| Calibration fitted then test-tuned iteratively | `D_cal(G)` frozen in `calibration_profile_vX.json`; no test feedback loop | REQ-R18-013, REQ-R18-015 |
| Fabricated abstention (never abstain) | `ABSTAIN_OOD_OR_DEGRADED` gate + AURC gap reduction required on `G=3` | REQ-R18-012 |
| Synthetic adversarial perturbation auditing | All `attack_family` variants logged; FGSM/PGD `ε` pinned to `{2/255, 4/255}` | REQ-R18-004, REQ-R18-026 |
| Non-deterministic benchmark drift | Fixed seeds, pinned ffmpeg/DSP, max abs diff ≤ 1e-5 re-run parity | REQ-R18-003, REQ-R18-027 |
| Unsigned calibration profile | Ed25519 signature mandatory on Branch 4 PASS; unsigned profiles rejected by Rank 02/03/05 | REQ-R18-017, REQ-R18-018 |

---

## 6. Traceability Matrix

| REQ-R18 | Implemented in | Verified by |
|---|---|---|
| 001–002 | `PdqClusterSplitGuard` (`tests/benchmarks/split_guard.py`) | split-isolation + leakage-error tests |
| 003–004 | `IndianDegradationSimulator` (`tests/benchmarks/degradation_sim.py`) | recipe determinism + multi-hop chain tests |
| 005–007 | `CalibrationAndOodAuditor` ECE/MCE (`tests/benchmarks/calibration_auditor.py`) | calibration-error threshold tests |
| 008–009 | `CalibrationAndOodAuditor` FPR@95TPR | FPR bound tests |
| 010–015 | Split-conformal fitter (`calibration_auditor.py`) | coverage + quantile tests |
| 016 | OOD threshold + abstention gate | AURC gap-reduction test |
| 017–018 | `BenchRegressionGate` (`tests/benchmarks/release_gate.py`) | pass/fail + signature tests |
| 019 | Rank 14 `ReproducibilityManifest` embedding | report narrative test |
| 020–021 | CEIPL dual-hash + immutability | custody_uri + read-only cohort tests |
| 022–023 | Air-gap + no-PII | offline execution + tag-schema tests |
| 024–025 | Anti-gaming defenses | overfitting + PDQ isolation tests |
| 026–027 | Deterministic seeds + parity | re-run determinism tests |
| 028 | CLI commands | command invocation tests |
| 029 | `tests/benchmarks/test_rank18_cdvf_bench.py` | full suite exit 0, no network |
| 030 | Rank 19 handoff contract | `calibration_profile_vX.json` schema consumable by Rank 19 |

*End of trd.md.*
