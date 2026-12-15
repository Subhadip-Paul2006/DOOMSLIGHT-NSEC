# Rank 21 — PSEA Physical Side-Channel & Emissions Analysis: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF) — Specialist PSEA Adapter (CCHDF-A8)  
**Rank:** 21 | **Status:** Complete specification — zero placeholders — FINAL RANK of the 21-rank sovereign stack  
**Canonical Package:** `ps05/engines/psea.py` (engine_id `psea`, stage_id `psea_side_channel`) + `ps05/engines/models/{rf_emsec_analyzer.py, acoustic_emanation_analyzer.py, thermal_cooling_analyzer.py}`  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > `AI_INSTRUCTIONS.md` > `PRODUCT_BRIEF.md` > `README.md` §4.34  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `numpy` + `scipy` + `pydantic` only; Rank 15 `SovereignAirGap-WeightRegistry` not required (PSEA is pure signal processing — no neural weights)

---

## 1. End-to-End Side-Channel Architecture Diagrams

### 1.1 Mermaid — WORM-sealed telemetry exhibit through 4 branches to CEIPL lineage + UFREDF dossier

```mermaid
flowchart TB
    classDef exhibit fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef gate fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef branch fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef verdict fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef worm fill:#eceff1,stroke:#455a64,stroke-width:2px
    classDef handoff fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef calib fill:#f1f8e9,stroke:#33691e,stroke-width:2px

    subgraph EXH["Original Telemetry Exhibit (read-only, seized capture)"]
        E1["SigMF / raw I/Q .bin / complex64"]
        E2["Wideband audio .wav (>= 44.1 kHz)"]
        E3["Radiometric thermal .csv / .npy series"]
    end

    subgraph DUAL["CEIPL Pre-Decode Dual-Hash Gate (halt on mismatch)"]
        D1["SHA-256 + SHA3-512 over exhibit bytes"]
        D2["IntegrityFailure? -> QUARANTINE, permanent halt"]
    end

    subgraph CAL["Calibration & SNR Abstention Gate"]
        C1["Accredited lab calibration report attached?"]
        C2["SNR above detection bounds?"]
        C3["Missing / insufficient -> PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED abstention"]
    end

    subgraph ORCH["PseaSideChannelEngine orchestrator<br/>(stage_id: psea_side_channel)"]
        O1["Route by telemetry modality to 4 branches<br/>bounded chunked reads, <= 1.5 GB RAM, no whole-file mmap"]
    end

    subgraph B1["Branch 1 — RfEmsecSpectralAnalyzer<br/>(RF / EMSEC / TEMPEST)"]
        B11["Welch PSD: Hann / Blackman-Harris window, complex FFT segments"]
        B12["CA-CFAR: guard cells + training cells, adaptive noise floor"]
        B13["Harmonic comb scoring: clock leakage vs thermal Gaussian"]
        B14["RfEmsecAnomalyReport: cfar_peaks, harmonic_combs, burst_events, snr_db"]
    end

    subgraph B2["Branch 2 — AcousticEmanationAnalyzer<br/>(Acoustic / Ultrasonic / Mechanical)"]
        B21["Nyquist gate: fs < 44.1 kHz -> ultrasonic_supported = False"]
        B22["18-24 kHz ultrasonic beacon: high-Q bandpass + STFT energy envelope"]
        B23["50-350 Hz fan / HDD / DVR motor RPM harmonic tracking"]
        B24["Keystroke acoustic transient + IKT impulse-pair isolation"]
        B25["AcousticEmanationReport"]
    end

    subgraph B3["Branch 3 — ThermalTimeSeriesAnalyzer<br/>(Radiometric Thermal)"]
        B31["Newton's Law of Cooling: T(t) = Tamb + (T0 - Tamb) e^(-t/tau)"]
        B32["Non-linear least-squares: curve_fit, tau +- sigma_tau, R^2"]
        B33["Thermodynamic step-splice: |dT/dt| > R_phys_max jump detection"]
        B34["ThermalCoolingAuditReport: estimated_tau_sec, time_since_poweroff_sec"]
    end

    subgraph FA["Branch 4 — PseaFusionArbiter<br/>(Multi-Domain Fusion)"]
        F1["RF bursts + ultrasonic chirps + spin-down + thermal anomalies"]
        F2["Align onto Rank 09 CSTV 17-source UTC timeline (Allen intervals)"]
        F3["Cross-correlate Rank 08 ONTF PCAP bursts: +/- 150 ms window"]
        F4["Calibration/SNR abstention enforcement; no extrapolated hardware claims"]
    end

    subgraph VER["Verdict Aggregation (7-state enum)"]
        V1["CLEAN / SUSPECT / CONFIRMED_PHYSICAL_LEAKAGE / INCONCLUSIVE"]
        V2["QUARANTINE / ABSTAINED_UNCALIBRATED / ABSTAINED_INSUFFICIENT_SNR"]
        V3["REQUIRES_HUMAN_REVIEW flag -> Rank 14 UFREDF"]
    end

    subgraph WORM["CEIPL WORM Vault + Merkle Child Lineage"]
        W1["Spectrograms & cooling-curve fits sealed as child exhibits"]
        W2["SHA-256 + SHA3-512 linkage to parent artifact"]
    end

    subgraph HAND["Rank 14 UFREDF Archify Dossier"]
        H1["ConcealmentFinding (20 fields) -> Section 63 BSA Part-B"]
        H2["zero_execution_policy_applied: no RF transmit, no payload execution"]
    end

    E1 & E2 & E3 --> DUAL
    DUAL -->|pass| CAL
    CAL -->|pass| ORCH
    ORCH --> B1 & B2 & B3
    B1 & B2 & B3 --> FA
    FA --> VER
    FA --> WORM
    VER --> HAND
    HAND --> H2

    linkStyle default stroke-width:2px,fill:none,stroke:#999
    class E1,E2,E3 exhibit;
    class D1,D2 gate;
    class C1,C2,C3 calib;
    class O1 branch;
    class B11,B12,B13,B14 branch;
    class B21,B22,B23,B24,B25 branch;
    class B31,B32,B33,B34 branch;
    class F1,F2,F3,F4 branch;
    class V1,V2,V3 verdict;
    class W1,W2 worm;
    class H1,H2 handoff;
```

### 1.2 ASCII — Branch 1: RF / EMSEC Spectral Analysis

```
WORM-SEALED SIGMF / RAW I/Q CAPTURE (bounded chunked reader, <= 1.5 GB RAM)
        |
        v
RF_EMSEC BRANCH
        |
        +-- [1] Center Frequency & Sample Rate validation
        |     center_freq_hz, sample_rate_hz from SigMF meta
        |
        +-- [2] Welch Power Spectral Density
        |     Hann / Blackman-Harris windowing, overlapping complex FFT
        |     segments -> PSD estimate Pxx(f)
        |
        +-- [3] Cell-Averaging CFAR (CA-CFAR)
        |     sliding cell under test k
        |     reference cells = training cells (N_train) on both sides
        |     guard cells exclude the cell under test
        |     T_CFAR(k) = alpha * (1/N_train) * sum_{m in training} P(m)
        |     alpha = N_train * (P_fa^(-1/N_train) - 1)
        |     peak flagged if P(k) > T_CFAR(k)
        |
        +-- [4] Harmonic Comb Scoring
        |     identify fundamental f0, harmonics k*f0
        |     comb_ratio = sum(P[k*f0]) / sum(P[noise floor bins])
        |     EMSEC clock leakage vs Gaussian thermal noise
        |
        +-- [5] Covert RF burst beacon detection
        |     temporal clustering of CFAR-peaks across FFT windows
        |     burst_events with start/end timestamps, duty cycle
        |
        v
RfEmsecAnomalyReport
    (center_freq_hz, sample_rate_hz, cfar_peaks[],
     harmonic_combs[], burst_events[], snr_db)
        |
        v
PseaFusionArbiter (Branch 4)
```

### 1.3 ASCII — Branch 2: Acoustic & Ultrasonic Emanation Analysis

```
WORM-SEALED WIDEBAND AUDIO (.wav, fs >= 44.1 kHz)
        |
        v
ACOUSTIC BRANCH
        |
        +-- [0] Nyquist Gate
        |     if sample_rate_hz < 44.1 kHz:
        |         ultrasonic_supported = False
        |         skip 18-24 kHz ultrasonic scan (abstain, no fabricated claim)
        |
        +-- [1] Ultrasonic Side-Channel Beacon Detector (18-24 kHz)
        |     high-Q bandpass filter on [18 kHz, 24 kHz]
        |     STFT energy envelope E(t, f) over ultrasonic band
        |     R_ultra = E_ultrasonic / E_total_bandpass
        |     bursts flagged when R_ultra > threshold
        |
        +-- [2] Mechanical RPM Harmonic Tracker (50-350 Hz)
        |     fundamental f_rpm in [50, 350] Hz + harmonics 2f..6f
        |     fan / HDD / DVR motor spin detection over time
        |     spin-up / spin-down edge localization
        |
        +-- [3] Keystroke Acoustic Transient Detector
        |     broadband impulse isolation (> 2 kHz burst)
        |     press + release impulse pair -> keystroke transient
        |     inter-keystroke timing (IKT) distribution
        |
        v
AcousticEmanationReport
    (sample_rate_hz, ultrasonic_supported,
     ultrasonic_bursts[], mechanical_rpm_tracks[],
     keystroke_transient_count, ikt_distribution[])
        |
        v
PseaFusionArbiter (Branch 4)
```

### 1.4 ASCII — Branch 3: Thermal Cooling Audit Analysis

```
WORM-SEALED RADIOMETRIC THERMAL SERIES (.csv / .npy)
        |
        v
THERMAL BRANCH
        |
        +-- [1] Newton's Law of Cooling Regression
        |     T(t) = T_amb + (T_0 - T_amb) * exp(-t / tau)
        |     non-linear least-squares (scipy.optimize.curve_fit)
        |     outputs: estimated_tau_sec, sigma_tau (covariance), cooling_fit_r2
        |
        +-- [2] Time-Since-Power-Off Estimate
        |     t_elapsed = -tau * ln((T_obs - T_amb) / (T_0 - T_amb))
        |     uncertainty bounds propagated from fit
        |
        +-- [3] Thermodynamic Step-Discontinuity Detector
        |     for each adjacent sample pair: |Delta T / Delta t|
        |     flag jump if |Delta T / Delta t| > R_phys_max
        |     (physically impossible instantaneous change => splice)
        |
        +-- [4] Thermal Loop Detector
        |     cross-correlate cooling-noise cycles
        |     identical repeating cycle => looped / duplicated segment
        |
        v
ThermalCoolingAuditReport
    (estimated_tau_sec, sigma_tau_sec, estimated_time_since_poweroff_sec,
     cooling_fit_r2, thermodynamic_splice_jumps[], thermal_loop_detected)
        |
        v
PseaFusionArbiter (Branch 4)
```

### 1.5 ASCII — Branch 4: PseaFusionArbiter (Multi-Domain Fusion)

```
BRANCH 1 RF burst events   timestamps t_rf[i]
BRANCH 2 ultrasonic chirps timestamps t_us[j]
BRANCH 2 motor spin-down   timestamps t_rpm[k]
BRANCH 3 thermal splice    timestamps t_th[l]

        |
        v
PSEA FUSION ARBITER
        |
        +-- [1] Rank 09 CSTV 17-source UTC Timeline Alignment
        |     map physical events onto normalized UTC timeline
        |     Allen-interval relations: before, meets, overlaps,
        |     during, starts, finishes, equals
        |
        +-- [2] Rank 08 ONTF PCAP Cross-Domain Coincidence
        |     for each RF/ultrasonic burst t_phys:
        |     exists PCAP burst t_pcap with |t_phys - t_pcap| <= 150 ms
        |     poisson coincidence test: p_coincidence
        |
        +-- [3] Calibration & SNR Abstention Gate (enforcement)
        |     calibration_report present & SNR >= detection bound?
        |     no -> ABSTAINED_UNCALIBRATED / ABSTAINED_INSUFFICIENT_SNR
        |     never extrapolates absolute dBm / hardware claims
        |
        +-- [4] WORM Child Exhibit Sealing
        |     spectrograms & cooling-curve fits -> Rank 01 CEIPL
        |     SHA-256 + SHA3-512 child-exhibit linkage
        |
        v
PseaSideChannelResult
    (verdict, confidence, cross_domain_correlations[],
     abstention_flags[], worm_child_exhibit_refs[],
     requires_human_review)
```

---

## 2. Branch Contracts & Output Schemas

| Branch | Module | Class | Domains | Primary output | Key findings |
|---|---|---|---|---|---|
| Branch 1 | `ps05/engines/models/rf_emsec_analyzer.py` | `RfEmsecSpectralAnalyzer` | RF / EMSEC / TEMPEST | `RfEmsecAnomalyReport[]` | `NarrowbandPeak`, `CovertRfBurst`, `EmsecClockLeakage` |
| Branch 2 | `ps05/engines/models/acoustic_emanation_analyzer.py` | `AcousticEmanationAnalyzer` | Acoustic / Ultrasonic / Mechanical | `AcousticEmanationReport[]` | `UltrasonicBeacon`, `MechanicalRpmTrack`, `KeystrokeTransient` |
| Branch 3 | `ps05/engines/models/thermal_cooling_analyzer.py` | `ThermalTimeSeriesAnalyzer` | Radiometric Thermal | `ThermalCoolingAuditReport[]` | `CoolingCurveFit`, `ThermodynamicSpliceJump`, `ThermalLoop` |
| Branch 4 | `ps05/engines/psea.py` | `PseaFusionArbiter` (inside `PseaSideChannelEngine`) | Multi-domain fusion | `PseaSideChannelResult` | `CrossDomainCoincidence`, `CalibrationAbstention` |

All findings carry the CEIPL trust surface: `finding_id`, `engine_id` (`psea`), `stage_id` (`psea_side_channel`), `case_id`, `evidence_id`, `analysis_run_id`, `input_artifact_hash`, `model_version`, `config_version`, `category`, `confidence`, `payload`, `status`, `verdict`, `carrier_number`, `carrier_domain`, `detected_at_utc`, `merkle_child_sha256`, `zero_execution_policy_applied`.

**Verdict semantics:** Each branch emits a calibrated confidence in `[0,1]` and a `verdict` in `{CLEAN, SUSPECT, CONFIRMED_PHYSICAL_LEAKAGE, INCONCLUSIVE, QUARANTINE, ABSTAINED_UNCALIBRATED, ABSTAINED_INSUFFICIENT_SNR}`. `REQUIRES_HUMAN_REVIEW` is set for `SUSPECT`, `CONFIRMED_PHYSICAL_LEAKAGE`, `QUARANTINE` and routed to Rank 14 `UFREDF` examiner workbench. Detection ≠ intent — the platform records physical anomalies only; intent is the court's province (§4.34.4 Invariant 1).

---

## 3. Calibration & False-Positive Control Architecture

| Failure mode | Defense | Threshold / gate |
|---|---|---|
| No calibration report attached | `PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED` abstention — never extrapolate absolute hardware claims | README §4.34.4 Invariant 9 |
| SNR below detection bounds | Abstain rather than claim weak detection; report measured SNR with bounds | `trd.md` §5 |
| Weak / narrowband thermal Gaussian noise mistaken for EMSEC clock leakage | Comb ratio must exceed adaptive threshold; single-bin CFAR peak rejected | `trd.md` §2 |
| Music / speech harmonics mistaken for 18-24 kHz ultrasonic beacon | High-Q bandpass + sustained STFT energy envelope; single-tap rejection | `trd.md` §2 |
| Natural mechanical vibration mistaken for motor RPM | Stable fundamental + harmonics over sustained window; RPM drift within physical bounds | `trd.md` §2 |
| Ambient impulsive noise mistaken for keystroke transient | Impulse-pair (press+release) isolation + IKT distribution coherence | `trd.md` §2 |
| Sensor noise / daily temperature swing mistaken for power-off cooling | Newton cooling fit R² gate + `tau ± sigma_tau` uncertainty bounds | `trd.md` §2 |
| Gradual environmental drift mistaken for splice jump | `|dT/dt| > R_phys_max` (physically impossible instantaneous change) only | `trd.md` §2 |
| Repeated cooling-noise cycle misread as splice | Cross-correlation cycle detection distinguishes natural repeat from loop | `trd.md` §2 |
| Random network burst coincident with physical event | Poisson coincidence test p-value must confirm; single-event rejection | `trd.md` §2 |
| Recovered payload / signal executed | Zero-execution policy: quarantined artifacts `0400` read-only, never executed | §4.34.4 Invariant 5 |
| Live wireless hardware interaction | Operational boundary forbids transmit / socket / hardware contact | §4.34.4 Invariant 4 |

**Explicit separation principle (§4.34.4 Invariant 3):** Detecting a physical side-channel anomaly establishes presence of the physical signature; it does not establish who created or transmitted it, and never constitutes a claim of decoded plaintext or executed payload.

---

## 4. Cross-Subsystem Integration Contracts

### 4.1 From Rank 01 (CEIPL WORM Vault)
- Consumes WORM-sealed telemetry exhibits: SigMF / raw I/Q `.bin`, wideband `.wav`, radiometric thermal `.csv` / `.npy`.
- Pre-decode dual-hash gate (SHA-256 + SHA3-512) on original exhibit bytes; mismatch → `IntegrityFailure`, permanent halt, QUARANTINE, never retried.
- Every finding registered with `input_artifact_hash`; `analysis_run_id` links to the custody run.
- Spectrograms and cooling-curve fits sealed back into CEIPL as cryptographically linked child exhibits (Merkle custody root per finding; `merkle_child_sha256` on every finding).

### 4.2 From Rank 08 (ONTF-StreamBridge)
- Consumes offline PCAP/PCAPNG flow timestamps and burst events for cross-domain coincidence.
- Coincidence window: `|t_physical - t_pcap| <= 150 ms`; Poisson coincidence test for p-value.
- Zero socket calls: all analysis is offline on captured traces only. No live network capture.

### 4.3 From Rank 09 (CSTV Cross-Source Timestamp Verification)
- Consumes the normalized 17-source UTC timeline and Allen-interval relations.
- Physical events (RF bursts, ultrasonic chirps, motor spin-down, thermal anomalies) mapped onto the CSTV timeline for temporal alignment and multi-source corroboration.

### 4.4 From Rank 15 (SovereignAirGap-WeightRegistry)
- Not required: PSEA is pure signal processing (stdlib + `numpy` + `scipy` + `pydantic`); no neural weights, no model fetch, no Rank 15 dependency.
- Rank 21 writes nothing to `/models`; any write attempt raises `AirGapViolationEvent`.

### 4.5 To Rank 01 (CEIPL WORM Vault)
- Child exhibits: WORM-hashed spectrograms, cooling-curve fits, per-finding Merkle linkage.
- `zero_execution_policy_applied = true` on every finding.

### 4.6 To Rank 14 (UFREDF Archify Workbench)
- Normalized `ConcealmentFinding` records (20 fields, `README.md` §4.34.3) feed Rank 14 `ReproducibilityManifest` and Section 63 BSA Part-B dossier.
- `REQUIRES_HUMAN_REVIEW` findings route to Rank 14 examiner workbench.
- Prompt-injection defense: untrusted extracted signal metadata never becomes LLM system instructions.

---

## 5. Data Flow & CEIPL Lineage

```
Exhibit bytes (SigMF I/Q / raw I/Q / .wav / thermal .csv/.npy)
       |
       v (bounded chunked read, SHA-256 + SHA3-512)
input_artifact_hash  -----------------------------------+
       |                                                |
       v                                                v
[CEIPL Dual-Hash Integrity Gate]                  Merkle custody root
       |  mismatch -> QUARANTINE, permanent halt         |
       v                                                |
       v                                                v
[Calibration & SNR Abstention Gate]              CEIPL DAG child linkage
       |  missing/insufficient -> ABSTAIN             |
       v                                                |
       v                                                v
[Branch 1 RF / Branch 2 Acoustic / Branch 3 Thermal]   |
      pure signal processing                            |
       |                                                |
       v                                                v
[Branch 4 PseaFusionArbiter: CSTV UTC + ONTF PCAP] ---> WORM vault (commit_immutable)
      cross-domain coincidence ±150 ms                 ^
       |                                                |
       v                                                |
PseaSideChannelResult (frozen Pydantic v2) ------------+
       |
       v
Per-branch reports + 7-state verdict
  - input_artifact_hash
  - analysis_run_id
  - model_version, config_version
  - case_id, evidence_id
  - merkle_child_sha256
  - zero_execution_policy_applied
       |
       v
[Section 63 BSA Part-B dossier via Rank 14 UFREDF Archify]
```

---

*End of architecture.md.*
