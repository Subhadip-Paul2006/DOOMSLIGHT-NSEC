# Rank 21 — PSEA Physical Side-Channel & Emissions Analysis

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF) — Specialist PSEA Adapter (CCHDF-A8)  
**Rank:** 21 | **Status:** Complete specification — zero placeholders — FINAL RANK of the 21-rank sovereign stack  
**Canonical Package:** `ps05/engines/psea.py` (engine_id `psea`, stage_id `psea_side_channel`) + `ps05/engines/models/{rf_emsec_analyzer.py, acoustic_emanation_analyzer.py, thermal_cooling_analyzer.py}`  
**Engines:** `psea` — Unified `PseaSideChannelEngine` spanning 4 branches  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA) 2023; Section 65B Indian Evidence Act (IEA) 1872; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > `AI_INSTRUCTIONS.md` > `PRODUCT_BRIEF.md` > `README.md` §4.34  
**Operational Boundary:** 100% passive, offline, read-only analyzer over already-captured Rank 01 WORM-sealed telemetry files (SigMF / raw I/Q, wideband `.wav`, radiometric `.csv`/`.npy` thermal series). Never transmits RF signals, never interacts with live wireless hardware, never executes recovered payloads.  
**Calibration Gate:** Requires accredited laboratory measurement reports, calibrated sensor hardware metadata, and environmental baseline controls (README §4.34.4 Invariant 9). Uncalibrated or sub-SNR input → `PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED` abstention, never an extrapolated hardware claim.

---

## 1. Executive Overview & Specialist Side-Channel Forensics in National-Security & Hardware Cases

### 1.1 The Problem

Commercial digital forensics suites (`Amped`, `Magnet`, `Cellebrite`, `Sensity`) operate exclusively on **logical files and software bitstreams**. In high-security national-security, counter-espionage, corporate IP-theft, and tampered-hardware investigations, adversaries leave physical signatures that software-level tools cannot see — and cannot forge:

- **Electromagnetic (RF/EMSEC / TEMPEST) emanations**: unintentional display/clock harmonic leakage and covert RF burst beacons emitted by compromised hardware.
- **Acoustic & ultrasonic hardware emanations**: cooling-fan/HDD motor RPM fundamentals, keystroke acoustic transients, and 18–24 kHz ultrasonic covert chirps.
- **Radiometric thermal decay curves**: Newtonian cooling/heating time-series that betray whether a seized server was recently powered on, swapped, or whether a thermal video clip has been spliced.

These physical signatures are governed by Maxwellian physics and thermodynamics — they cannot be injected by `ExifTool` or `ffmpeg`, and they survive any software-level sanitization of the seized file. Rank 21 closes this physical-layer blind spot with **PSEA-SideChannel**: a gated-lab, 100% passive, offline, read-only analyzer over WORM-sealed telemetry captures.

### 1.2 What Rank 21 Adds

Rank 21 is the **final rank (CCHDF-A8)** completing the 21-rank sovereign stack (`docs/rank_01` … `docs/rank_21`). It upgrades the CCHDF orchestrator's `ADAPT_PSEA` branch (`README.md` §4.34) into the full `PseaSideChannelEngine`, organized into **4 branches across the physical side-channel domains**:

| Branch | Module | Class | Domains | Responsibility |
|---|---|---|---|---|
| **Branch 1** | `ps05/engines/models/rf_emsec_analyzer.py` | `RfEmsecSpectralAnalyzer` | RF / EMSEC / TEMPEST | SigMF & raw I/Q ingest; Welch PSD; Cell-Averaging CFAR narrowband/burst detection; harmonic comb scoring for clock leakage |
| **Branch 2** | `ps05/engines/models/acoustic_emanation_analyzer.py` | `AcousticEmanationAnalyzer` | Acoustic / Ultrasonic / Mechanical | 18–24 kHz ultrasonic beacon detection; 50–350 Hz fan/HDD/DVR RPM harmonic tracking; keystroke acoustic transient + IKT extraction |
| **Branch 3** | `ps05/engines/models/thermal_cooling_analyzer.py` | `ThermalTimeSeriesAnalyzer` | Radiometric Thermal | Newton's Law of Cooling regression → time-since-power-off; thermodynamic step-discontinuity & loop splice detection |
| **Branch 4** | `ps05/engines/psea.py` | `PseaFusionArbiter` (within `PseaSideChannelEngine`) | Multi-domain fusion | Rank 08 (ONTF PCAP bursts) + Rank 09 (CSTV 17-source UTC timeline) cross-correlation; calibration/SNR abstention gate; Rank 14 (UFREDF) dossier export |

**Consumes upstream WORM-sealed telemetry without any live hardware interaction:**
- **From Rank 01 (CEIPL)**: WORM-sealed SigMF / raw I/Q, `.wav`, thermal `.csv`/`.npy` exhibits; pre-decode dual-hash (SHA-256 + SHA3-512) gate.
- **From Rank 08 (ONTF-StreamBridge)**: offline PCAP/PCAPNG flow timestamps & burst events for cross-domain coincidence (±150 ms window).
- **From Rank 09 (CSTV)**: normalized 17-source UTC timeline & Allen-interval relations for temporal alignment of physical events.
- **From Rank 15 (SovereignAirGap-WeightRegistry)**: no model weights required — PSEA is pure signal processing (stdlib + `numpy` + `scipy` only).
- **To Rank 14 (UFREDF Archify)**: WORM-hashed spectrograms, cooling-curve fits, and `ConcealmentFinding` records for Section 63 BSA Part-B dossier inclusion.

**Court relevance:** Under **Section 63 BSA 2023**, electronic records are admissible when authenticity is proved by verifiable structural facts. Rank 21 satisfies this by emitting calibration-gated, CEIPL-lineaged `ConcealmentFinding` records (finding_id, engine_id, stage_id, case_id, evidence_id, analysis_run_id, input_artifact_hash, model_version, config_version, category, confidence, payload, status, verdict, carrier_number, carrier_domain, detected_at_utc, merkle_child_sha256, zero_execution_policy_applied) that feed Rank 14 `UFREDF` dossiers — without ever transmitting RF or executing recovered payloads (zero-execution policy, §4.34.4 Invariant 5).

---

## 2. 15-Dimension Competitor Gap Matrix

| # | Dimension | DRDO / Defense SIGINT | GNU Radio / Inspectrum (manual) | FLIR Tools | Amped / Magnet / Cellebrite | **Rank 21 PSEA-SideChannel** |
|---|-----------|----------------------|----------------------------------|------------|-----------------------------|------------------------------|
| 1 | Passive WORM-sealed SigMF / I/Q processing | Partial (classified) | Yes (manual) | No | No | **Yes — bounded-stream, read-only, CEIPL dual-hash gate** |
| 2 | Automated CFAR narrowband/burst detection | Partial | Manual only | No | No | **Yes — Cell-Averaging CFAR with guard/training cells** |
| 3 | Harmonic comb scoring (EMSEC clock leakage) | Partial | Manual | No | No | **Yes — comb ratio on Welch PSD peaks** |
| 4 | 18–24 kHz ultrasonic beacon detection | Partial | Manual | No | No | **Yes — high-Q bandpass + STFT energy envelope** |
| 5 | Nyquist sample-rate gate (≥ 44.1 kHz) | No | No | No | No | **Yes — graceful `ultrasonic_supported == False` abstention on 16 kHz** |
| 6 | DVR / fan / HDD motor RPM harmonic tracking | No | No | No | No | **Yes — 50–350 Hz fundamental + harmonics** |
| 7 | Keystroke acoustic transient + IKT extraction | No | No | No | No | **Yes — broadband impulse-pair isolation** |
| 8 | Newton's Law of Cooling time-since-power-off | No | No | Partial (qualitative) | No | **Yes — non-linear least-squares, `τ ± σ_τ`, R² gate** |
| 9 | Thermodynamic step-splice / loop detection | No | No | No | No | **Yes — `|ΔT/Δt| > R_phys_max` jump detection** |
| 10 | Rank 08 (ONTF PCAP) cross-domain coincidence | No | No | No | No | **Yes — ±150 ms RF/ultrasonic-to-PCAP burst alignment** |
| 11 | Rank 09 (CSTV 17-source UTC) timeline alignment | No | No | No | No | **Yes — Allen-interval temporal correlation** |
| 12 | Calibration & SNR abstention gate | No | No | No | No | **Yes — `PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED`, never extrapolates** |
| 13 | Bounded streaming memory (≤ 1.5 GB) | Partial | No | No | No | **Yes — chunked FFT windows, no whole-file mmap** |
| 14 | CEIPL WORM lineage + Merkle child linkage | Partial | No | No | No | **Yes — full 20-field `ConcealmentFinding` + WORM child SHA-256** |
| 15 | Section 63 BSA / 65B IEA dossier export | Partial | No | No | No | **Yes — Rank 14 UFREDF Archify JSON IR** |

---

## 3. Core System Components (4 Branches)

### Branch 1 — `RfEmsecSpectralAnalyzer` (`ps05/engines/models/rf_emsec_analyzer.py`)

Ingests **SigMF** (`.sigmf-meta` + `.sigmf-data`) and raw `complex64`/`uint8` SDR I/Q captures over a bounded, chunked reader (never whole-file mmap; ≤ 1.5 GB RAM). Computes:
- **Welch Power Spectral Density (PSD)** with Hann / Blackman-Harris windowing on overlapping complex FFT segments.
- **Cell-Averaging CFAR (CA-CFAR)** adaptive noise-floor thresholding with guard cells and training cells to isolate narrowband peaks and covert RF burst beacons above the local ambient baseline.
- **Harmonic Comb Scoring** to detect periodic EMSEC clock leakage (e.g., 60 Hz / 75 Hz raster refresh combs, CPU / SMPS switching harmonics) vs. thermal Gaussian noise.
- Reports SNR in **relative dB** unless an external lab calibration certificate is attached (absolute dBm claims require calibration — README §4.34.4 Invariant 9).

Emits `RfEmsecAnomalyReport` (`center_freq_hz`, `sample_rate_hz`, `cfar_peaks`, `harmonic_combs`, `burst_events`, `snr_db`).

### Branch 2 — `AcousticEmanationAnalyzer` (`ps05/engines/models/acoustic_emanation_analyzer.py`)

Complements Rank 05 (AURAS speech / ENF) by analyzing **non-speech physical hardware emanations** in wideband (`≥ 44.1 kHz`) WORM audio exhibits:
- **Ultrasonic Side-Channel Beacon Detector (18–24 kHz)**: high-Q bandpass + short-time spectral energy envelope tracking above human hearing to catch ultrasonic cross-device tracking chirps or covert acoustic data exfiltration.
- **HDD / Cooling-Fan / DVR Motor RPM Harmonic Tracker**: tracks stable mechanical rotation fundamentals (50–350 Hz + harmonics) to verify whether a DVR or server was physically powered on, spun down, or swapped during a contested time window.
- **Keystroke Acoustic Transient Detector**: isolates sharp broadband mechanical switch impulse pairs (press + release) and inter-keystroke timing (IKT) distributions to corroborate or refute live typing claims.
- **Nyquist gate**: sample rate < 44.1 kHz → `ultrasonic_supported == False`, graceful abstention (no fabricated ultrasonic claim on 16 kHz Rank 05 speech files).

Emits `AcousticEmanationReport` (`sample_rate_hz`, `ultrasonic_supported`, `ultrasonic_bursts`, `mechanical_rpm_tracks`, `keystroke_transient_count`).

### Branch 3 — `ThermalTimeSeriesAnalyzer` (`ps05/engines/models/thermal_cooling_analyzer.py`)

Analyzes radiometric temperature sequences $T(t)$ from seized thermal cameras, server chassis sensors, or industrial IoT logs:
- **Newton's Law of Cooling Regression**: fits $T(t) = T_{\text{amb}} + (T_0 - T_{\text{amb}}) e^{-t/\tau}$ via non-linear least-squares (`scipy.optimize.curve_fit`) to estimate **Time-Since-Power-Off** of a seized server/device or verify natural thermodynamic cooling of a thermal video clip.
- **Thermodynamic Step-Discontinuity & Loop Detector**: flags physically impossible instantaneous temperature jumps ($|\Delta T / \Delta t| > R_{\text{phys\_max}}$) or identical repeating cooling-noise cycles caused by splicing or looping thermal footage.
- Propagates uncertainty bounds ($\tau \pm \sigma_\tau$) from the fit covariance; reports cooling-fit $R^2$.

Emits `ThermalCoolingAuditReport` (`estimated_tau_sec`, `estimated_time_since_poweroff_sec`, `cooling_fit_r2`, `thermodynamic_splice_jumps`).

### Branch 4 — `PseaFusionArbiter` (within `PseaSideChannelEngine`, `ps05/engines/psea.py`)

Aligns detected RF burst timestamps, ultrasonic chirps, motor spin-down events, and thermal anomalies onto the **Rank 09 (CSTV 17-source UTC timeline)** and **Rank 08 (ONTF PCAP traffic bursts)** — e.g., proving an ultrasonic/RF exfiltration burst aligns within **±150 ms** of an outbound PCAP packet. Enforces:
- **Calibration & SNR Abstention Gate** (`PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED`): never extrapolates a physical hardware claim when sensor gain/calibration metadata is missing or SNR falls below detection bounds.
- Exports WORM-hashed spectrograms and cooling-curve fits as Rank 01 CEIPL child exhibits; emits normalized `ConcealmentFinding` records to Rank 14 `UFREDF`.

---

## 4. End-to-End Specialist Investigation Workflow

```
WORM-SEALED TELEMETRY EXHIBIT (SigMF I/Q / raw I/Q / wideband .wav / thermal .csv/.npy)
        |
        v
[CEIPL pre-decode dual-hash gate: SHA-256 + SHA3-512]
        |  mismatch -> IntegrityFailure (permanent halt, QUARANTINE, never retried)
        v
[Calibration & SNR abstention gate]
  calibration_report present?  SNR above detection bounds?
        |  missing/insufficient -> PSEA_INSUFFICIENT_SNR_OR_UNCALIBRATED abstention
        v
[PseaSideChannelEngine routes by telemetry modality -> 4 branches in parallel]
  +-- Branch 1: RfEmsecSpectralAnalyzer  --> RfEmsecAnomalyReport[]
       (Welch PSD -> CA-CFAR peaks -> harmonic combs -> burst events)
  +-- Branch 2: AcousticEmanationAnalyzer --> AcousticEmanationReport[]
       (Nyquist gate -> 18-24 kHz ultrasonic -> 50-350 Hz RPM -> keystroke IKT)
  +-- Branch 3: ThermalTimeSeriesAnalyzer --> ThermalCoolingAuditReport[]
       (Newton cooling fit -> tau + time-since-power-off -> splice-jump scan)
        |
        v
[PseaFusionArbiter: cross-domain alignment]
  RF bursts + ultrasonic chirps + spin-down + thermal anomalies
        |  aligned onto Rank 09 CSTV UTC timeline (Allen intervals)
        |  cross-correlated with Rank 08 ONTF PCAP bursts (±150 ms)
        |
        v
[Spectrograms & cooling-curve fits sealed as Rank 01 CEIPL child exhibits]
        |
        v
[Finding normalization -> versioned ConcealmentFinding (20 fields, §4.34.3)]
        |
        v
[Section 63 BSA Part-B dossier via Rank 14 UFREDF Archify JSON IR]
```

**Verdict semantics:** Each branch emits a calibrated confidence in $[0,1]$ and a `verdict` (`CLEAN` / `SUSPECT` / `CONFIRMED_PHYSICAL_LEAKAGE` / `INCONCLUSIVE` / `QUARANTINE` / `ABSTAINED_UNCALIBRATED` / `ABSTAINED_INSUFFICIENT_SNR`). `REQUIRES_HUMAN_REVIEW` is set for `SUSPECT` / `CONFIRMED_PHYSICAL_LEAKAGE` / `QUARANTINE` and routed to Rank 14 `UFREDF` examiner workbench. Detection $\neq$ intent — the platform records physical anomalies only; intent is the court's province (§4.34.4 Invariant 1).

---

## 5. CLI & FastAPI Usage Examples

### CLI (offline, zero network, zero socket)

```bash
# Analyze a WORM-sealed SigMF RF/IQ capture for EMSEC clock leakage + covert RF bursts
ps05 psea analyze \
  --exhibit /mnt/vault/telemetry/rf_capture_2026_1101.sigmf \
  --calibration-report /mnt/vault/calibration/sdr_2026_10_cal.json \
  --case-id CASE-2026-BH-0090 \
  --evidence-id EVID-RF-20261101-0044 \
  --analysis-run-id RUN-2026-12-08-001 \
  --branches rf_emsec \
  --output /mnt/vault/findings/rf_capture_2026_1101.psea.json

# Scan a wideband 48 kHz audio exhibit for 18-24 kHz ultrasonic beacons + fan RPM
ps05 psea analyze \
  --exhibit /mnt/vault/telemetry/room_audio_2026_1101.wav \
  --calibration-report /mnt/vault/calibration/mic_2026_10_cal.json \
  --case-id CASE-2026-BH-0091 \
  --evidence-id EVID-AUD-20261101-0091 \
  --analysis-run-id RUN-2026-12-08-002 \
  --branches acoustic_ultrasonic,acoustic_rpm,acoustic_keystroke

# Fit a Newton cooling curve to a radiometric thermal series (time-since-power-off)
ps05 psea analyze \
  --exhibit /mnt/vault/telemetry/server_chassis_thermal_2026_1101.csv \
  --calibration-report /mnt/vault/calibration/thermal_cam_2026_10_cal.json \
  --case-id CASE-2026-BH-0092 \
  --evidence-id EVID-THR-20261101-0112 \
  --analysis-run-id RUN-2026-12-08-003 \
  --branches thermal_cooling

# Full 4-branch side-channel analysis with cross-domain PCAP/CSTV correlation
ps05 psea analyze \
  --exhibit /mnt/vault/telemetry/multi_modal_2026_1101.sigmf \
  --calibration-report /mnt/vault/calibration/full_lab_cal_2026_10.json \
  --case-id CASE-2026-BH-0093 \
  --evidence-id EVID-MULTI-20261101-0203 \
  --analysis-run-id RUN-2026-12-08-004 \
  --branches rf_emsec,acoustic_ultrasonic,thermal_cooling \
  --ontf-pcap /mnt/vault/pcap/exfil_2026_1101.pcapng \
  --cstv-timeline /mnt/vault/cstv/utc_timeline_2026_1101.json \
  --verdict-threshold suspect

# Air-gap self-test (validates offline-only, no egress)
ps05 airgap selftest --scope psea_side_channel
```

### FastAPI endpoint (`ps05/api/psea.py`)

```http
POST /api/v1/psea/analyze
Authorization: Bearer <case-scoped token>
Content-Type: application/json

{
  "exhibit_hash": "sha256:...",
  "calibration_report_id": "CAL-SDR-202610-001",
  "case_id": "CASE-2026-BH-0090",
  "evidence_id": "EVID-RF-20261101-0044",
  "analysis_run_id": "RUN-2026-12-08-001",
  "branches": ["rf_emsec"],
  "verdict_threshold": "suspect"
}
```

Response returns a `PseaSideChannelResult` (Pydantic v2, frozen) with per-branch reports, cross-domain Rank 08/09 timeline correlations, abstention flags, WORM-hashed spectrogram / cooling-curve child-exhibit references, and the unified side-channel verdict — ready for Rank 14 `UFREDF` Section 63 BSA dossier inclusion.

---

## 6. Traceability

| Concern | Where specified |
|---|---|
| Requirements REQ-R21-001..030 | `trd.md` §1 |
| Math formulations (CA-CFAR, ultrasonic ratio, Newton cooling & step-jump, Poisson coincidence) | `trd.md` §2 |
| Pydantic v2 schemas (4 schemas + unified result) | `trd.md` §3 |
| SQLAlchemy 2.0 DDL + Alembic migration | `trd.md` §4 |
| Calibration & courtroom admissibility defenses | `trd.md` §5 |
| Architecture diagrams & branch contracts | `architecture.md` |
| Concrete Python code + pytest suite | `implementation.md` |
| 21-rank master completion gate | `implementation.md` §21-rank gate |

---

*End of readme.md.*
