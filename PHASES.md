# Implementation Roadmap & Phases (PHASES.md)

## Project: Digital Evidence Authenticity & Integrity Verification Platform (PS-05)
**Hackathon:** Bihar Government Cyber Hackathon 2026 (C-DAC Patna, CCSU, Bihar Police)
**Track:** Digital Forensics
**Problem Statement:** PS-05 — Digital Evidence Authenticity and Integrity Verification Platform
**Document Version:** 1.2.0
**Status:** Documentation ready · implementation not started

---

> **Backend and ML implementation:** [ML_PHASES.md](ML_PHASES.md) lists the prompt-by-prompt Python/Rust work, configuration, and test gates. It is a plan, not implementation evidence.

## Table of Contents

- [1. Roadmap Architecture & Phase Progression](#1-roadmap-architecture--phase-progression)
- [2. Master Implementation Status Inventory](#2-master-implementation-status-inventory)
- [3. Dedicated Audio Forensics Engineering Playbook (AURAS-A0 through AURAS-A10)](#3-dedicated-audio-forensics-engineering-playbook-auras-a0-through-auras-a10)
- [4. Dedicated Video Forensics Engineering Playbook (VISTA-A0 through VISTA-A13)](#4-dedicated-video-forensics-engineering-playbook-vista-a0-through-vista-a13)
- [4.B Dedicated CCTV Frame Integrity & Temporal Sequence Forensics Playbook (VISTA-CFI-00 through VISTA-CFI-09)](#4b-dedicated-cctv-frame-integrity--temporal-sequence-forensics-playbook-vista-cfi-00-through-vista-cfi-09)
- [5. Dedicated Image Forensics Engineering Playbook (AIF-A0 through AIF-A15)](#5-dedicated-image-forensics-engineering-playbook-aif-a0-through-aif-a15)
- [5.B Dedicated Image Manipulation Localisation Engineering Playbook (AIF-IML-00 through AIF-IML-10)](#5b-dedicated-image-manipulation-localisation-engineering-playbook-aif-iml-00-through-aif-iml-10)
- [6. Dedicated Geospatial Forensics Engineering Playbook (AIF-GEO-00 through AIF-GEO-10)](#6-dedicated-geospatial-forensics-engineering-playbook-aif-geo-00-through-aif-geo-10)
- [7. Dedicated Offline Network Traffic Forensics Engineering Playbook (ONTF-A0 through ONTF-A13)](#7-dedicated-offline-network-traffic-forensics-engineering-playbook-ontf-a0-through-ontf-a13)
- [8. Dedicated Cross-Modal Deepfake Validation Engineering Playbook (CDVF-A0 through CDVF-A11)](#8-dedicated-cross-modal-deepfake-validation-engineering-playbook-cdvf-a0-through-cdvf-a11)
- [8.B Dedicated Cross-Media Metadata Service Engineering Playbook (CMMS-A0 through CMMS-A9)](#8b-dedicated-cross-media-metadata-service-engineering-playbook-cmms-a0-through-cmms-a9)
- [9. Unified Platform Delivery & Security Milestones](#9-unified-platform-delivery--security-milestones)
- [10. Development Roadmap Timeline (Gantt Chart)](#10-development-roadmap-timeline-gantt-chart)
- [11. CDVF Master Requirement Traceability Matrix (CDVF-01 through CDVF-100)](#11-cdvf-master-requirement-traceability-matrix-cdvf-01-through-cdvf-100)
- [12. IMLF Master Requirement Traceability Matrix (IML-01 through IML-22)](#12-imlf-master-requirement-traceability-matrix-iml-01-through-iml-22)
- [13. CFITSA Master Requirement Traceability Matrix (CFI-01 through CFI-22)](#13-cfitsa-master-requirement-traceability-matrix-cfi-01-through-cfi-22)
- [14. CMMS Master Requirement Traceability Matrix (CMMS-01 through CMMS-78)](#14-cmms-master-requirement-traceability-matrix-cmms-01-through-cmms-78)
- [15. Dedicated Cross-Source Timestamp Verification Engineering Playbook (CSTV-A0 through CSTV-A10)](#15-dedicated-cross-source-timestamp-verification-engineering-playbook-cstv-a0-through-cstv-a10)
- [16. CSTV Master Requirement Traceability Matrix (CSTV-01 through CSTV-84)](#16-cstv-master-requirement-traceability-matrix-cstv-01-through-cstv-84)
- [17. Dedicated Audio Edit and Splice Localisation Engineering Playbook (AURAS-AESL-00 through AURAS-AESL-10)](#17-dedicated-audio-edit-and-splice-localisation-engineering-playbook-auras-aesl-00-through-auras-aesl-10)
- [18. AESL Master Requirement Traceability Matrix (AESL-01 through AESL-90)](#18-aesl-master-requirement-traceability-matrix-aesl-01-through-aesl-90)
- [19. Dedicated Evidence Integrity Verification Engineering Playbook (CEIPL-EIV-00 through CEIPL-EIV-10)](#19-dedicated-evidence-integrity-verification-engineering-playbook-ceipl-eiv-00-through-ceipl-eiv-10)
- [20. EIV Master Requirement Traceability Matrix (EIV-01 through EIV-100)](#20-eiv-master-requirement-traceability-matrix-eiv-01-through-eiv-100)
- [21. Dedicated Unified Forensic Evidence Dashboard Engineering Playbook (UFD-A0 through UFD-A11)](#21-dedicated-unified-forensic-evidence-dashboard-engineering-playbook-ufd-a0-through-ufd-a11)
- [22. UFD Master Requirement Traceability Matrix (UFD-01 through UFD-100)](#22-ufd-master-requirement-traceability-matrix-ufd-01-through-ufd-100)
- [23. Dedicated Unified Forensic Reporting & Evidence Dossier Framework Engineering Playbook (UFREDF-A0 through UFREDF-A10)](#23-dedicated-unified-forensic-reporting--evidence-dossier-framework-engineering-playbook-ufredf-a0-through-ufredf-a10)
- [24. UFREDF Master Requirement Traceability Matrix (REP-01 through REP-30)](#24-ufredf-master-requirement-traceability-matrix-rep-01-through-rep-30)
- [25. Dedicated Cross-Channel Concealment & Hidden-Data Forensics Engineering Playbook (CCHDF-A0 through CCHDF-A8)](#25-dedicated-cross-channel-concealment--hidden-data-forensics-engineering-playbook-cchdf-a0-through-cchdf-a8)
- [26. CCHDF Master Requirement Traceability Matrix (CCHDF-01 through CCHDF-35)](#26-cchdf-master-requirement-traceability-matrix-cchdf-01-through-cchdf-35)
- [27. Wave 4 / Documentation Phase Extension (Ranks 22–24 — PS-04 Multimodal Misinformation Integration)](#27-wave-4--documentation-phase-extension-ranks-2224--ps-04-multimodal-misinformation-integration)

## 1. Roadmap Architecture & Phase Progression

The PS-05 development lifecycle is structured into eleven platform-level phases (Phase 0 through Phase 10). Subsystems are decomposed into dedicated, sequential engineering tracks:
- **AURAS Audio Forensics Subsystem:** Eleven engineering phases (**AURAS-A0 through AURAS-A10**).
- **VISTA Video Forensics Subsystem:** Fourteen engineering phases (**VISTA-A0 through VISTA-A13**).
- **AIF Image Forensics Subsystem:** Retained as Phase 4 with its multi-branch visual examination modules (**AIF-A0 through AIF-A15**).
- **AIF-IML Image Manipulation Localisation Framework:** Eleven dedicated engineering phases (**AIF-IML-00 through AIF-IML-10**), providing unified copy-move, splicing, inpainting, AI-generated patch, and facial manipulation spatial localization and multi-detector mask fusion.
- **AIF-GEO Geospatial Forensics Subsystem:** Eleven engineering phases (**AIF-GEO-00 through AIF-GEO-10**).
- **ONTF Network Traffic Forensics Subsystem:** Fourteen engineering phases (**ONTF-A0 through ONTF-A13**).
- **Cross-Modal Deepfake Validation Framework (CDVF):** Twelve engineering phases (**CDVF-A0 through CDVF-A11**), providing a shared scientific benchmarking, empirical calibration, OOD gating, and model-governance backbone governing AIF, AURAS, and VISTA detection engines.
- **CCTV Frame Integrity & Temporal Sequence Analysis (CFITSA):** Ten dedicated engineering phases (**VISTA-CFI-00 through VISTA-CFI-09**), providing specialized temporal sequence, variable-frame-rate cadence, motion continuity, and CCTV clock integrity validation embedded within VRE and the CCTV Forensic Profile.
- **Audio Edit and Splice Localisation (AESL):** Eleven dedicated engineering phases (**AURAS-AESL-00 through AURAS-AESL-10**), providing sample-accurate boundary localisation, multi-resolution segmentation, time/spectral/noise/channel signal analysis, copy-move detection, change-point analysis, learned localisation (TCN/CRNN/ASLNet), and Section 65B/63 BSA certified reporting embedded within the Audio Reverse Engineering Engine (ARE).
- **Cross-Source Timestamp Verification (CSTV):** Eleven dedicated engineering phases (**CSTV-A0 through CSTV-A10**), providing platform-wide temporal evidence contracts, timezone/GPS leap-second normalization, relative clock offset & robust drift modeling, piecewise clock reset segmentation, cross-source event anchor matching, Allen's interval algebra, sequence conflict graph analysis, and case-wide timeline reconstruction.
- **Cross-Channel Concealment & Hidden-Data Forensics (CCHDF) & Specialist Physical Emissions Analysis (PSEA):** Nine dedicated engineering phases (**CCHDF-A0 through CCHDF-A8**), providing universal 10-step triage, shared multi-modal steganography & covert channel orchestration across image, audio, video, document, filesystem slack/ADS, network covert timing, semantic steganography, and calibrated physical side-channel emission analysis.
- **Shared Platform Layer:** Common pre-decode dual-hashing, WORM vault persistence, Celery worker orchestration, and Section 65B/63 BSA legal reporting infrastructure.

```mermaid
flowchart TD
    subgraph FOUNDATION["Phase 0 & 1: Core Foundation"]
        P0["Phase 0: Architecture Baseline & Repo Standards"] --> P1["Phase 1: Shared Core, CEIPL Crypto & WORM Foundation"]
    end

    subgraph AUDIO_WORKSTREAM["🎧 AURAS Audio Forensics Playbook"]
        direction TB
        A0["AURAS-A0: Audio Evidence Contracts & Preprocessing"] --> A1["AURAS-A1: ARE Baseline (Signal & Spectral Profiling)"]
        A1 --> A2["AURAS-A2: ARE Advanced (Splice, Noise, FAISS, ENF)"]

        A0 --> A3["AURAS-A3: MVSI Foundation (Silero VAD & Segmentation)"]
        A3 --> A4["AURAS-A4: MVSI Advanced (Overlap-Aware Diarization)"]
        A4 --> A5["AURAS-A5: MVSI Multilingual (Indian LID & Code-Switching)"]

        A0 --> A6["AURAS-A6: ADDE Foundation (RawNet2 & AASIST Framework)"]
        A6 --> A7["AURAS-A7: ADDE Advanced (WavLM SSL, Partial Splice, Robustness)"]
        A7 --> A8["AURAS-A8: ADDE Ensemble, Calibration & OOD Uncertainty"]

        A2 & A5 & A8 --> A9["AURAS-A9: Audio Orchestration & Reviewer Workflow"]
        A9 --> A10["AURAS-A10: End-to-End Audio Validation & Benchmark"]
    end

    subgraph VIDEO_WORKSTREAM["📹 VISTA Video Forensics Playbook"]
        direction TB
        VA0["VISTA-A0: Video Architecture & Standards Baseline"] --> VA1["VISTA-A1: Video Evidence Contracts & CEIPL Foundation"]
        VA1 --> VA2["VISTA-A2: Demuxing, Container & PTS Cadence (VRE)"]
        VA2 --> VA3["VISTA-A3: Advanced VRE (Macroblock QP, ExifTool, RIFE)"]

        VA1 --> VA4["VISTA-A4: AFB Stream-Copy & AURAS Subsystem Bridge"]
        VA3 & VA4 --> VA5["VISTA-A5: AVSC Lip-Sync & Sound-Visual Correspondence"]

        VA2 --> VA6["VISTA-A6: Video Content & Scene Intelligence Engine (VCI)"]
        VA2 & VA6 --> VA7["VISTA-A7: CCTV Automated Triage & Adaptive Questionnaire"]
        VA7 --> VA8["VISTA-A8: CCTV Clock Drift Regression & ONVIF Seals"]

        VA5 --> VA9["VISTA-A9: VDF Frame Deepfake & Spatial Manipulation Heads"]
        VA9 --> VA10["VISTA-A10: VDF Temporal Models, 3D FFT & OOD Calibration"]

        VA3 & VA5 & VA6 & VA8 & VA10 --> VA11["VISTA-A11: Cross-Engine Video Evidence Fusion"]
        VA11 --> VA12["VISTA-A12: Video Legal Reporting & Sec 65B/63 BSA Dossier"]
        VA12 --> VA13["VISTA-A13: End-to-End Video Validation & Benchmark Corpus"]
    end

    subgraph IMAGE_WORKSTREAM["🖼️ AIF Image Forensics Playbook"]
        direction TB
        IA0["AIF-A0: Repo Discovery & Architecture Baseline"] --> IA1["AIF-A1: Shared Contracts & CEIPL Hasher"]
        IA1 --> IA2["AIF-A2: Secure Image Intake & Safe Decoding"]
        IA2 --> IA3["AIF-A3: Hierarchical Taxonomy & Multi-label Classifier"]
        IA3 --> IA4["AIF-A4: Object Detection, Segmentation & People Count"]

        IA2 --> IA5["AIF-A5: FPA Face, Portrait & Biometric Landmarks"]
        IA2 --> IA6["AIF-A6: Document Layout, Quad Warp & OCR Engine"]
        IA2 --> IA7["AIF-A7: Metadata Audit & Signal Profiling (IRE)"]
        IA7 --> IA8["AIF-A8: Classical CV & Geometric Forensics"]
        IA8 --> IA9["AIF-A9: CMFD Splicing & PRNU Sensor Noise"]

        IA3 & IA7 --> IA10["AIF-A10: Multi-Branch AI-Gen & TruFor Inpainting"]
        IA5 --> IA11["AIF-A11: Face Swap, Morphing & Synthesis Forensics"]
        IA2 --> IA12["AIF-A12: Steganalysis & Malformed File Defense"]

        IA1 & IA9 & IA10 & IA11 & IA12 --> IA13["AIF-A13: CEIPL Provenance & Custody Hardening"]
        IA13 --> IA14["AIF-A14: Evidence Fusion & Examiner Reporting"]
        IA14 --> IA15["AIF-A15: End-to-End Image Validation & Release"]
    end

    subgraph GEOSPATIAL_WORKSTREAM["🗺️ AIF-GEO Geospatial Forensics Playbook"]
        direction TB
        GA0["AIF-GEO-00: Audit & Architecture Baseline"] --> GA1["AIF-GEO-01: GPS Extraction & Validation"]
        GA0 --> GA2["AIF-GEO-02: Geodesy & Uncertainty Models"]
        GA1 & GA2 --> GA3["AIF-GEO-03: Geographic Enrichment & Map Interface"]
        GA1 & GA2 --> GA4["AIF-GEO-04: Track Correlation & Timeline Reconstruction"]
        GA0 --> GA5["AIF-GEO-05: Visual Geolocation & Landmark Matching"]
        GA1 & GA2 --> GA6["AIF-GEO-06: Environmental & Terrain Consistency"]
        GA1 & GA5 --> GA7["AIF-GEO-07: Location Manipulation & Hardware Clues"]
        GA3 & GA4 & GA7 --> GA8["AIF-GEO-08: Cross-Evidence Spatio-Temporal Graph"]
        GA8 --> GA9["AIF-GEO-09: Investigator Workbench & Reports"]
        GA9 --> GA10["AIF-GEO-10: Benchmarking, Privacy & Release"]
    end

    subgraph NETWORK_WORKSTREAM["🌐 ONTF Network Traffic Forensics Playbook"]
        direction TB
        NA0["ONTF-A0: Network Architecture & Sandbox Baseline"] --> NA1["ONTF-A1: Intake, Dual Hashing & WORM Vault"]
        NA1 --> NA2["ONTF-A2: Defensive Packet Parsing (TShark & Scapy)"]
        NA1 --> NA3["ONTF-A3: Offline Zeek Batch Processing Engine"]
        NA2 & NA3 --> NA4["ONTF-A4: Common Network Telemetry Schema & Normalisation"]
        NA4 --> NA5["ONTF-A5: Statistical Flow & Inter-Arrival Feature Engineering"]
        NA4 --> NA6["ONTF-A6: Dual-Mode Scoping & Target-Device Attribution"]
        NA5 & NA6 --> NA7["ONTF-A7: Deterministic Threat & Port Scan Detection"]
        NA5 & NA6 --> NA8["ONTF-A8: Machine Learning Anomaly & Traffic Baselines"]
        NA5 & NA6 --> NA9["ONTF-A9: Optional Temporal Sequence & Graph Models"]
        NA7 & NA8 & NA9 --> NA10["ONTF-A10: Multi-Stage Attack Correlation & MITRE ATT&CK"]
        NA4 & NA6 & NA10 --> NA11["ONTF-A11: Forensic Investigation Workbench & Graph UI"]
        NA11 --> NA12["ONTF-A12: Section 65B/63 BSA Legal Dossier & Certification"]
        NA12 --> NA13["ONTF-A13: End-to-End Network Validation & Benchmark Corpus"]
    end

    subgraph CDVF_WORKSTREAM["🔬 CDVF Cross-Modal Validation Playbook"]
        direction TB
        CA0["CDVF-A0: Repo Audit & Cross-Modal Contracts"] --> CA1["CDVF-A1: Model Registry & Checkpoint Provenance"]
        CA0 --> CA2["CDVF-A2: Dataset Governance & Leakage Prevention"]
        CA1 & CA2 --> CA3["CDVF-A3: Unified 19-Parameter Benchmark Runner"]

        CA3 --> CA4["CDVF-A4: Image Detection & Localisation (AIF)"]
        CA3 --> CA5["CDVF-A5: Audio Detection & Localisation (AURAS)"]
        CA3 --> CA6["CDVF-A6: Video & CCTV Detection (VISTA)"]

        CA4 & CA5 & CA6 --> CA7["CDVF-A7: Cross-Dataset & Unseen-Generators (Modes A-G)"]
        CA7 --> CA8["CDVF-A8: Confidence Calibration (ECE <= 0.05) & OOD Gating"]
        CA8 --> CA9["CDVF-A9: Abstention Policy & Cross-Modal DAG Fusion"]
        CA9 --> CA10["CDVF-A10: Subgroup Fairness, Robustness & 6-Gate Scoped Model Approval"]
        CA10 --> CA11["CDVF-A11: Continuous Regression, 24-Item Bundle & Release Readiness"]
    end

    subgraph EIV_WORKSTREAM["🔒 CEIPL-EIV Evidence Integrity Verification Playbook"]
        direction TB
        EA0["CEIPL-EIV-00: Repo & Integrity Architecture Discovery"] --> EA1["CEIPL-EIV-01: Evidence Identity & Ingestion Contract"]
        EA1 --> EA2["CEIPL-EIV-02: Pre-Decode Dual-Hashing Pipeline"]
        EA2 --> EA3["CEIPL-EIV-03: Manifest & Cryptographic Attestation"]
        EA3 --> EA4["CEIPL-EIV-04: WORM Vault & Immutable Storage"]
        EA4 --> EA5["CEIPL-EIV-05: Integrity Verification Lifecycle"]
        EA5 --> EA6["CEIPL-EIV-06: Tamper-Evident Custody Ledger"]
        EA6 --> EA7["CEIPL-EIV-07: Derivative Lineage & Package Integrity"]
        EA7 --> EA8["CEIPL-EIV-08: Independent Verification & Recovery"]
        EA8 --> EA9["CEIPL-EIV-09: Cross-Subsystem & UFREDF Integration"]
        EA9 --> EA10["CEIPL-EIV-10: Security, Performance & Release Readiness"]
    end

    subgraph CCHDF_WORKSTREAM["🕵️ CCHDF Cross-Channel Concealment Playbook"]
        direction TB
        CCH0["CCHDF-A0: Architecture, Contracts & Triage Scanner"] --> CCH1["CCHDF-A1: Image Steganalysis Deepening (AIF/AIM)"]
        CCH0 --> CCH2["CCHDF-A2: Audio Steganalysis & Anomaly Engine (AURAS/ARE)"]
        CCH0 --> CCH3["CCHDF-A3: Video Temporal, Motion & GOP Steganalysis (VRE)"]
        CCH0 --> CCH4["CCHDF-A4: Document, Unicode & Polyglot Concealment Forensics"]
        CCH0 --> CCH5["CCHDF-A5: Forensic Disk Image, Slack Space & ADS Forensics"]
        CCH0 --> CCH6["CCHDF-A6: Network Covert Timing Channel Analysis (ONTF)"]
        CCH0 --> CCH7["CCHDF-A7: Semantic, Nomenclator & Linguistic Obfuscation Engine"]
        CCH0 --> CCH8["CCHDF-A8: Physical Emissions Analysis (PSEA Specialist Milestone)"]
    end

    subgraph PLATFORM_DELIVERY["🚀 Platform Delivery & Statutory Certificate Preparation"]
        A10 & VA13 & IA15 & NA13 & GA10 & CA11 & EA10 & CCH8 --> P7["Phase 7: Cross-Subsystem Aggregation & Sec 65B/63 BSA Dossier"]
        P7 --> P8["Phase 8: Web Dashboard & Examiner Workbench"]
        P8 --> P9["Phase 9: Security Hardening & Air-Gapped Packaging"]
        P9 --> P10["Phase 10: Final Hackathon Demonstration & Release"]
    end
```

---

## 2. Master Implementation Status Inventory

> [!IMPORTANT]
> **Project baseline:** The requirements, architecture, phase playbooks, and research references are the current documentation baseline. No application code has been written. No runtime tests, model training, benchmarks, deployment, or release validation have been run for this repository.
>
> | Area | Current status |
> | :--- | :--- |
> | Requirements, architecture, and roadmap documents | **Documentation ready** |
> | Application implementation, all platform phases and subsystem milestones | **Not started** |
> | Runtime validation, model training, benchmarks, and deployments | **Not run** |
>
> **How to read the playbooks below:** Each phase describes proposed work. Source paths, test names, checkpoint values, dependencies, and exit criteria are targets for future implementation, not files, test results, or capabilities that exist today. A prerequisite described as completed is a condition for starting that phase, not a report of current progress. Documentation readiness does not satisfy an implementation or verification gate.
>
> **Next step:** Start Phase 0 implementation scaffolding. Mark a later phase verified only after its code and reproducible test evidence are linked.

| Phase ID | Phase Name | Subsystem / Workstream | Status | Prerequisite Gates | Planned Deliverables |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 0** | Architecture Baseline & Repo Standards | All Subsystems / Docs | `PLANNED` | None | PRD, TRD, PHASES, and AI_INSTRUCTIONS are present; repository scaffold and tooling are planned |
| **Phase 1** | Shared Core, CEIPL Crypto & WORM Foundation | Shared Core / Platform | `PLANNED` | Phase 0 Gate | Dual-hasher (SHA-256/SHA3-512), WORM vault, Merkle tree root, append-only custody ledger, Celery base |
| **AURAS-A0**| Audio Evidence Contracts & Ingestion | Shared Core / AURAS | `PLANNED` | Phase 0 Gate | Dual-hasher, WORM vault, artifact manifests, decoder |
| **AURAS-A1**| ARE Baseline: Signal & Spectral Profiling | ARE Engine | `PLANNED` | AURAS-A0 Gate | RMS/clipping metrics, STFT, Welch PSD, spectral flux |
| **AURAS-A2**| ARE Advanced: Splicing, Noise & ENF | ARE Engine | `PLANNED` | AURAS-A1 Gate | PELT splice detector, noise floor tracker, FAISS, ENF |
| **AURAS-A3**| MVSI Foundation: VAD & Segmentation | MVSI Engine | `PLANNED` | AURAS-A0 Gate | Silero VAD, neural speech chunker, pause filtering |
| **AURAS-A4**| MVSI Advanced: Overlap-Aware Diarization | MVSI Engine | `PLANNED` | AURAS-A3 Gate | ECAPA-TDNN, PyAnnote OSD, concurrent speaker timeline |
| **AURAS-A5**| MVSI Multilingual & Speaker-Language | MVSI Engine | `PLANNED` | AURAS-A4 Gate | Whisper/MMS Indian LID, code-switching, language stats |
| **AURAS-A6**| ADDE Foundation: Independent Framework | ADDE Engine | `PLANNED` | AURAS-A0 Gate | RawNet2, AASIST, model registry, sliding windowing |
| **AURAS-A7**| ADDE Advanced: WavLM SSL & Robustness | ADDE Engine | `PLANNED` | AURAS-A6 Gate | WavLM Base+, partial splice localization, CodecFake |
| **AURAS-A8**| ADDE Ensemble, Calibration & OOD | ADDE Engine | `PLANNED` | AURAS-A7 Gate | Platt scaling, late-fusion ensemble, Mahalanobis OOD |
| **AURAS-A9**| Audio Orchestration & Reviewer Workflow | Reporting / AURAS | `PLANNED` | A2, A5, A8 Gates | Finding merger, timeline alignment, Archify JSON IR |
| **AURAS-A10**| End-to-End Audio Validation & Benchmark | Validation / Benchmarks | `PLANNED` | AURAS-A9 Gate | ASVspoof/synthetic benchmark report, test corpus |
| **VISTA-A0**| Video Architecture Baseline & Standards | VISTA Core / Shared | `PLANNED` | Phase 0 Gate | `ps05/engines/vista/common/` (exceptions, base engine, safe_demux, ring buffer) + 7 sub-package scaffolds |
| **VISTA-A1**| Video Contracts & CEIPL Provenance | CEIPL / VISTA Core | `PLANNED` | VISTA-A0 Gate | Pre-decode dual-hasher, WORM vault, RFC 8785 manifests, Ed25519 signer |
| **VISTA-A2**| Demuxing, Container & PTS Cadence | VRE Baseline | `PLANNED` | VISTA-A1 Gate | Container atom parser, PTS/DTS cadence analyzer, VFR detector |
| **VISTA-A3**| Advanced VRE: Macroblock QP & Splicing | VRE Advanced | `PLANNED` | VISTA-A2 Gate | Macroblock QP parser, PySceneDetect transitions, ExifTool, RIFE flow |
| **VISTA-A4**| AFB Stream-Copy & AURAS Subsystem Bridge | AFB Engine | `PLANNED` | VISTA-A1 Gate | FFmpeg stream-copy, 16kHz float32 factory, DAG lineage, AURAS client |
| **VISTA-A5**| AVSC Lip-Sync & Audio-Visual Sync | AVSC Engine | `PLANNED` | VISTA-A3, A4 Gates | Container AV alignment, RetinaFace/ByteTrack, SyncNet correlation |
| **VISTA-A6**| Video Content & Scene Intelligence (VCI)| VCI Engine | `PLANNED` | VISTA-A2 Gate | Source taxonomy, multi-label scene, object inventory, vehicle/ALPR, hazard triage, tracking |
| **VISTA-A7**| CCTV Discovery & Adaptive Questionnaire | CCTV Baseline | `PLANNED` | VISTA-A2, A6 Gates | Automated triage, pre-questioning extractor, adaptive questions A-E |
| **VISTA-A8**| CCTV Clock Drift & Native Export Seals | CCTV Advanced | `PLANNED` | VISTA-A7 Gate | OSD clock drift regression delta(t), freeze detector, ONVIF verifier |
| **VISTA-A9**| VDF Frame Deepfake & Spatial Heads | VDF Baseline | `PLANNED` | VISTA-A5 Gate | XceptionNet, EfficientNet-B4 dual-domain, face swap/inpainting heads |
| **VISTA-A10**| VDF Temporal Models, 3D FFT & OOD | VDF Advanced | `PLANNED` | VISTA-A9 Gate | FTCN temporal network, VideoMAE SSL, 3D FFT generative, Mahalanobis OOD |
| **VISTA-A11**| Cross-Engine Video Evidence Fusion | Fusion / VISTA | `PLANNED` | VISTA-A5, A8, A10 | Multi-track timeline alignment, conflict resolution matrix, finding merger |
| **VISTA-A12**| Video Legal Reporting & Sec 65B/63 BSA | Reporting / VISTA | `PLANNED` | VISTA-A11 Gate | Section 65B/63 BSA PDF certificate, Archify JSON IR, digital signature |
| **VISTA-A13**| End-to-End Video Validation & Benchmark | Validation / Release | `PLANNED` | VISTA-A12 Gate | FF++, Celeb-DF, DFDC, CCTV synthetic corpus, air-gap verification |
| **VISTA-CFI-00** | Temporal Architecture & Contract Baseline | VRE / CCTV Profile | `PLANNED` | Phase 0 Gate | 5 frame index dimensions, decode/presentation invariant, Pydantic v2 schemas |
| **VISTA-CFI-01** | Frame & Packet Timeline Extraction | VRE Baseline | `PLANNED` | VISTA-CFI-00 Gate | PyAV demuxer, PTS/DTS rational timebase, stream offsets, packet index map |
| **VISTA-CFI-02** | VFR Cadence & Robust Statistics | VRE Cadence | `PLANNED` | VISTA-CFI-01 Gate | Robust median, MAD, modified z-score, PELT piecewise cadence regimes |
| **VISTA-CFI-03** | Decoded Duplicates & Frozen Sequences | VRE / CCTV Baseline | `PLANNED` | VISTA-CFI-02 Gate | BLAKE3 raster digest, pHash, SSIM, PRNU noise invariant, freeze detector |
| **VISTA-CFI-04** | Missing & Inserted Frame Analysis | VRE Advanced | `PLANNED` | VISTA-CFI-03 Gate | Modes A-D missing frames, optical flow warping residual R_i, AI interpolation |
| **VISTA-CFI-05** | Reordering & Motion Continuity | VRE Advanced | `PLANNED` | VISTA-CFI-04 Gate | PTS monotonicity, Farneback/TV-L1, ByteTrack kinematic momentum, Kendall tau |
| **VISTA-CFI-06** | Codec GOP & CCTV OSD Clock Regression | CCTV Advanced | `PLANNED` | VISTA-CFI-05 Gate | GOP cadence, macroblock QP, PaddleOCR clock drift delta(t), companion DVR logs |
| **VISTA-CFI-07** | Cross-Camera & Audio-Video Alignment | CCTV / AVSC | `PLANNED` | VISTA-CFI-06 Gate | Multi-camera UTC alignment, relative clock offsets, AFB audio continuity |
| **VISTA-CFI-08** | Unified Findings & Examiner Workbench | UI / Reporting | `PLANNED` | VISTA-CFI-07 Gate | Dual timeline, cadence curves, similarity heatmaps, Section 65B/63 BSA dossier |
| **VISTA-CFI-09** | Test Corpus, Benchmarking & Release | Release / Gate | `PLANNED` | VISTA-CFI-08 Gate | 1,000-sample test corpus, event metrics, tIoU, hard-negative sweep <= 0.05/hr |
| **AIF-A0**  | AIF Architecture Baseline & Audit | AIF Core / Docs | `PLANNED` | Phase 0 Gate | Directory structure, module boundary contracts, threat model |
| **AIF-A1**  | Shared Contracts & CEIPL Foundation | CEIPL / AIF Core | `PLANNED` | AIF-A0 Gate | Pre-decode dual-hasher, WORM vault, RFC 8785 canonical manifests |
| **AIF-A2**  | Secure Image Intake & Safe Decoding | IVE Baseline | `PLANNED` | AIF-A1 Gate | Magic bytes, Pillow 128MP quota, isolated parser sandbox |
| **AIF-A3**  | Hierarchical Taxonomy & Scene Triage | IVE Taxonomy | `PLANNED` | AIF-A2 Gate | 150-category registry, SigLIP multi-label classifier, temperature calib |
| **AIF-A4**  | Object Detection & People Counting | IVE Vision | `PLANNED` | AIF-A2 Gate | YOLOv8/SAM 2, high-res tiling DAG, occlusion-aware people counter |
| **AIF-A5**  | FPA Face, Portrait & Biometric Landmarks| FPA Module | `PLANNED` | AIF-A2 Gate | RetinaFace, MediaPipe 468 mesh, pose/blur/occlusion, ArcFace 1:1 gate |
| **AIF-A6**  | Document Layout, Quad Rectification & OCR| IVE Docs | `PLANNED` | AIF-A2 Gate | Perspective transform, PaddleOCR Indian scripts, seal/signature detect |
| **AIF-A7**  | Metadata Audit & Signal Profiling | IRE Baseline | `PLANNED` | AIF-A2 Gate | ExifTool deep audit, 2D FFT log-spectrum, DCT quantization check |
| **AIF-A8**  | Classical CV & Geometric Forensics | IRE Geometric | `PLANNED` | AIF-A7 Gate | Canny, Sobel, Hough, SIFT/ORB + RANSAC homography alignment |
| **AIF-A9**  | CMFD Splicing & Camera Sensor PRNU | IRE Advanced | `PLANNED` | AIF-A8 Gate | DBSCAN SIFT keypoint CMFD, DCT block match, PRNU sensor noise |
| **AIF-A10** | Multi-Branch AI-Gen & TruFor Inpainting | AIM Detection | `PLANNED` | AIF-A2 Gate | Multi-branch ResNet/FFT/SigLIP, TruFor inpainting localization mask |
| **AIF-A11** | Face Swap, Morphing & Synthesis | AIM Facial | `PLANNED` | AIF-A5 Gate | Face X-Ray blend boundary, landmark asymmetry, corneal specularity |
| **AIF-A12** | Steganalysis & Malformed File Defense | AIM Security | `PLANNED` | AIF-A2 Gate | LSB randomness, RS analysis, trailing bytes quarantine, polyglot block |
| **AIF-A13** | CEIPL Provenance & Custody Hardening | CEIPL Hardening | `PLANNED` | AIF-A1, A10 Gates| Ed25519 signer, RFC 3161 TSA, hash-chained log, Merkle inclusion proofs |
| **AIF-A14** | Evidence Fusion & Legal Reporting | Reporting / AIF | `PLANNED` | AIF-A10..A13 Gates| Cross-engine finding merger, Archify JSON IR, Section 65B/63 BSA PDF |
| **AIF-A15** | End-to-End Image Validation & Release | Validation / Release | `PLANNED` | AIF-A14 Gate | Benchmark suite, CoMoFoD, TruFor eval, 5-run determinism, air-gap |
| **AIF-GEO-00** | Geospatial Architecture Baseline & Audit | AIF-GEO Core / Docs | `PLANNED` | Phase 0 Gate, AIF-A0 | Package scaffold, Pydantic contracts, PostGIS DDL, air-gap boundary |
| **AIF-GEO-01** | GPS Metadata & Coordinate Validation | AIF-GEO Baseline | `PLANNED` | AIF-GEO-00 Gate | ExifTool wrapper, DMS rational decoder, bounds & anomaly engine |
| **AIF-GEO-02** | Geodesy, Uncertainty & Time Semantics | AIF-GEO Geodesy | `PLANNED` | AIF-GEO-01 Gate | WGS84 Karney geodesic, error propagation, UTC clock drift regressor |
| **AIF-GEO-03** | Geographic Enrichment & Offline Map | AIF-GEO Cartography | `PLANNED` | AIF-GEO-01, 02 Gates| Local SQLite gazetteer, online adapter, GeoJSON map generator, air-gap audit |
| **AIF-GEO-04** | Track Correlation & Movement Consistency | AIF-GEO Telemetry | `PLANNED` | AIF-GEO-01, 02 Gates| GPX/KML parser, geodesic interpolator, velocity gating, Kalman smoother |
| **AIF-GEO-05** | Visual Geolocation & Landmark Matching | AIF-GEO Vision | `PLANNED` | AIF-GEO-00, AIF-A6, A8| PaddleOCR signboard pipeline, candidate ranker, SIFT/RANSAC homography |
| **AIF-GEO-06** | Environmental & Terrain Consistency | AIF-GEO Environment | `PLANNED` | AIF-GEO-01, 02 Gates| NOAA solar vector, cast shadow check, ERA5 weather, DEM geoid undulation |
| **AIF-GEO-07** | Location Manipulation & Hardware Clues | AIF-GEO Integrity | `PLANNED` | AIF-GEO-01, 05 Gates| Spoofing findings, semantic consistency, duplicate finder, PRNU profiler |
| **AIF-GEO-08** | Cross-Evidence Spatio-Temporal Graph | AIF-GEO Graph | `PLANNED` | AIF-GEO-03, 04, 07 | C2PA verifier, DBSCAN clusterer, conflict graph, PostGIS spatial search |
| **AIF-GEO-09** | Investigator Workbench & Legal Reports | AIF-GEO Reporting | `PLANNED` | AIF-GEO-08 Gate | FastAPI endpoints, Archify JSON IR adapter, Sec 65B/63 BSA PDF compiler |
| **AIF-GEO-10** | Benchmarking, Privacy Audit & Release | Validation / Release | `PLANNED` | AIF-GEO-09 Gate | Full regression suite, air-gap packet audit, 5-run determinism benchmark |
| **AIF-IML-00** | Repository Audit, Localisation Contracts & Baseline | Shared AIF IMLF | `PLANNED` | Phase 0 Gate | Capability audit, canonical taxonomy, Pydantic v2 contracts, coordinate rules |
| **AIF-IML-01** | Classical Copy-Move Forgery Localisation Engine | IRE / CMFD | `PLANNED` | AIF-IML-00 Gate | SIFT/RootSIFT, RANSAC homography H, block-DCT sort, texture false-alarm filter |
| **AIF-IML-02** | Image Splicing, Noise Residual & Sensor Inconsistency | IRE Splicing | `PLANNED` | AIF-IML-00 Gate | 2D wavelet noise residual R=I-D(I), block variance, boundary seams, PRNU PCE |
| **AIF-IML-03** | Deep-Learning Localisation Baselines (TruFor & CAT-Net) | AIM Deep Models | `PLANNED` | AIF-IML-00 Gate | TruFor RGB+noiseprint pipeline, CAT-Net v2 DCT stream, SHA-256 weight verifier |
| **AIF-IML-04** | Inpainting, Object Removal & AI-Modified Region Localisation| AIM Inpainting | `PLANNED` | AIF-IML-03 Gate | Noise annihilation detector, diffusion patch checkerboard, unlocalised fallback |
| **AIF-IML-05** | Face-Swap, Morphing & Facial Region Localisation | FPA Biometrics | `PLANNED` | AIF-IML-00 Gate | RetinaFace 68 landmarks, 16 px perimeter seam ribbon, CIEDE2000 color jump |
| **AIF-IML-06** | Multi-Scale Tiling & Invertible Coordinate Mapping | AIF Tiling Core | `PLANNED` | AIF-IML-03 Gate | 1024 px tiles, 25% overlap, inverse affine H^-1 mapping, 2D distance blend |
| **AIF-IML-07** | Unified Mask Architecture, Multi-Detector Fusion & Lineage | IMLF Core | `PLANNED` | AIF-IML-01..A06 | Evidence dependency DAG, pairwise IoU clustering, anti-averaging invariant |
| **AIF-IML-08** | Localisation Benchmarking, Ground-Truth & Metric Harness | AIF Benchmarks | `PLANNED` | AIF-IML-07 Gate | Zero-leakage parent-scene splitting, pixel IoU/Dice/MCC, boundary F1, NIST |
| **AIF-IML-09** | Forensic Examiner Review Workbench & Legal Dossier | UI / Reporting | `PLANNED` | AIF-IML-07, A08 | Multi-layer canvas, threshold sliders, reviewer disposition, Sec 65B/63 BSA |
| **AIF-IML-10** | Security Hardening, Resource Ceilings & Release Readiness | Security / Release | `PLANNED` | AIF-IML-09 Gate | 100 MP bomb defense, cgroup quotas (16 GB RAM, 8 GB VRAM), air-gap packet audit |
| **ONTF-A0** | Network Architecture & Sandbox Baseline | ONTF Core / Shared | `PLANNED` | Phase 0 Gate | Directory scaffold, defensive sandbox harness, typing contracts, exceptions |
| **ONTF-A1** | Intake, Dual Hashing & WORM Vault | CEIPL / ONTF Core | `PLANNED` | ONTF-A0 Gate | Pre-parse dual-hasher, WORM vault, metadata registry, RFC 8785 receipt |
| **ONTF-A2** | Defensive Packet Parsing (TShark & Scapy) | ONTF Ingestion | `PLANNED` | ONTF-A1 Gate | Magic bytes, snaplen validation, sandboxed TShark/Scapy deep packet dissection |
| **ONTF-A3** | Offline Zeek Batch Processing Engine | ONTF Extraction | `PLANNED` | ONTF-A1 Gate | Offline batch `zeek -r`, conn/dns/ssl log parsing, connection state mapping |
| **ONTF-A4** | Common Network Telemetry Schema | ONTF Schema | `PLANNED` | ONTF-A2, A3 Gates | Unified flow schema, 5-tuple hashing, IPv4/v6 dual-stack, privacy masking |
| **ONTF-A5** | Statistical Flow & Inter-Arrival Features | ONTF Features | `PLANNED` | ONTF-A4 Gate | 80+ bidirectional flow metrics, IAT jitter profiling, TCP flag cadence |
| **ONTF-A6** | Dual-Mode Scoping & Target-Device Attribution | ONTF Attribution | `PLANNED` | ONTF-A4 Gate | Mode A/B filtering, DHCP 12/55/60, OUI lookup, confidence tiers 1-4 |
| **ONTF-A7** | Deterministic Threat & Port Scan Detection | ONTF Threats | `PLANNED` | ONTF-A5, A6 Gates | Horizontal/vertical scan detection, DNS tunneling, DGA, C2 beaconing |
| **ONTF-A8** | ML Anomaly & Traffic Baselines | ONTF ML Models | `PLANNED` | ONTF-A5, A6 Gates | Isolation Forest, LightGBM classifier, zero-leakage splits, OOD gating |
| **ONTF-A9** | Optional Temporal Sequence & Graph Models | ONTF Advanced | `PLANNED` | ONTF-A5, A6 Gates | NetworkX communication graph, graph centrality, LSTM sequences, world-model |
| **ONTF-A10**| Multi-Stage Attack Correlation & ATT&CK | ONTF Correlation | `PLANNED` | ONTF-A7..A9 Gates| Attack scenario synthesizer, MITRE ATT&CK v14 mapping, evidence pointers |
| **ONTF-A11**| Forensic Investigation Workbench & Graph UI | UI / Presentation | `PLANNED` | ONTF-A4, A6, A10 | Timeline scrubber, force-directed graph UI, target card, flow inspection table |
| **ONTF-A12**| Section 63 BSA Forensic Dossier | Reporting / ONTF | `PLANNED` | ONTF-A10, A11 Gates| 11-part structured PDF dossier, Ed25519 signature, TSA timestamp |
| **ONTF-A13**| End-to-End Network Validation & Benchmark | Validation / Release | `PLANNED` | ONTF-A12 Gate | Regression suite, immutability check, 5-run determinism, air-gap audit |
| **CDVF-A0** | Repository Audit, Model Reconciliation & Validation Baseline | Shared CDVF | `PLANNED` | Phase 0 Gate | Complete gap audit, model reconciliation matrix, baseline specs |
| **CDVF-A1** | Model Registry, Cryptographic Provenance & Licensing | CDVF Registry | `PLANNED` | CDVF-A0 Gate | `ModelRegistryEntry`, SHA-256 verifier, 12 revalidation triggers, WORM |
| **CDVF-A2** | Dataset Governance, Quality Tiers & Leakage Prevention | CDVF Datasets | `PLANNED` | CDVF-A0 Gate | `DatasetCard`, 4 quality tiers, GroupKFold split engine, disjoint assertions |
| **CDVF-A3** | Unified 19-Parameter Benchmark Runner & Statistical Harness | CDVF Benchmarks | `PLANNED` | CDVF-A1, A2 Gates | 19-parameter runner, grouped bootstrap (1,000 iterations), 95% CIs |
| **CDVF-A4** | AIF Image Deepfake & Localisation Validation Suite | CDVF AIF Suite | `PLANNED` | CDVF-A3 Gate | Task IMG-1..4, spatial mask IoU, 10 perturbation stress-grids |
| **CDVF-A5** | AURAS Audio Deepfake & Speech Validation Suite | CDVF AURAS Suite | `PLANNED` | CDVF-A3 Gate | Task AUD-1..4, EER, minDCF, temporal tIoU, 8 transmission grids |
| **CDVF-A6** | VISTA Video & CCTV Deepfake Validation Suite | CDVF VISTA Suite | `PLANNED` | CDVF-A3 Gate | Task VID-1..5, temporal aggregation, CCTV low-quality surveillance suite |
| **CDVF-A7** | Cross-Dataset (Modes A-G) & Unseen-Generator Protocols | CDVF Protocols | `PLANNED` | CDVF-A4..A6 Gates | Transfer gap delta-AUC, unseen generator vulnerability (UG-Score) |
| **CDVF-A8** | Confidence Calibration Engine & OOD Domain Shift Gating | CDVF Calibration | `PLANNED` | CDVF-A7 Gate | Platt/Temp/Isotonic scaling, 15-bin ECE <= 0.05, Mahalanobis OOD gating |
| **CDVF-A9** | First-Class Abstention Policy & Cross-Modal Fusion DAG | CDVF Abstention | `PLANNED` | CDVF-A8 Gate | 8 canonical decision states, risk vs coverage, DAG anti-averaging fusion |
| **CDVF-A10** | Subgroup Fairness, Robustness & 6-Gate Scoped Model Approval | CDVF Governance | `PLANNED` | CDVF-A9 Gate | Subgroup disparity audit, 6-gate release review, Ed25519 approval record |
| **CDVF-A11** | Continuous Regression, 24-Item WORM Bundle & Release Readiness| CDVF Release | `PLANNED` | CDVF-A10 Gate | Automated regression test, 24-item WORM bundle, Sec 65B/63 BSA dossier |
| **CMMS-A0** | Repository Discovery, Architecture Baseline & Integration Map | Shared Core / CMMS | `PLANNED` | Phase 0 Gate | Existing metadata capabilities audit, integration boundary map, zero duplicate architecture |
| **CMMS-A1** | Metadata Contracts, Canonical Schema & Pydantic v2 Models | CMMS Contracts | `PLANNED` | CMMS-A0 Gate | `EvidenceMetadataSnapshot`, `MetadataField`, `FieldProvenance`, JSON Schema Draft 2020-12 |
| **CMMS-A2** | Image Metadata Adapters: EXIF, XMP, IPTC & GPS | CMMS Image | `PLANNED` | CMMS-A1 Gate | ExifTool & Pillow adapters, DQT hasher, C2PA manifest detector, WGS-84 coordinate model |
| **CMMS-A3** | Audio Metadata Adapters: Stream, BWF/iXML & Compressed Tags | CMMS Audio | `PLANNED` | CMMS-A1 Gate | FFprobe audio adapter, BWF bext/UMID parser, iXML extractor, ID3v2/Vorbis tag normalizer |
| **CMMS-A4** | Video & CCTV Metadata Adapters: Container, Stream, Recorder & Sidecar | CMMS Video/CCTV | `PLANNED` | CMMS-A1 Gate | FFprobe & MediaInfo adapters, rational timebase PTS/DTS, companion evidence group parser |
| **CMMS-A5** | Offline Network Capture Metadata: PCAP/PCAPNG Header & Summary | CMMS Network | `PLANNED` | CMMS-A1 Gate | PyShark/TShark & Scapy adapters, snaplen/DLT parser, packet index summaries, zero-socket sandbox |
| **CMMS-A6** | Canonical Normalization Framework & 14 Timestamp Semantics | CMMS Normalization | `PLANNED` | CMMS-A2..A5 Gates | Normalization pipeline, 14 timestamp semantics, naive timezone guard, DMS-to-DD engine |
| **CMMS-A7** | Rule-Based Consistency Analysis & Cross-Evidence Correlation | CMMS Consistency | `PLANNED` | CMMS-A6 Gate | 18-finding code engine, multi-source candidate timeline, CCTV recording window containment |
| **CMMS-A8** | CEIPL Provenance Lineage, UFREDF Reporting & Sandbox Security | CMMS Core/Sec | `PLANNED` | CMMS-A7 Gate | RFC 8785 snapshot hashing, CEIPL DAG registration, Linux cgroup sandbox, Sec 63 BSA annexure |
| **CMMS-A9** | Testing Suite, Adversarial Fixtures, Benchmarking & Release | Validation/Release | `PLANNED` | CMMS-A8 Gate | 500-fixture corpus, malformed file fuzzing suite, latency SLAs, air-gap packet audit |
| **CSTV-A0 … CSTV-A10** | Cross-Source Timestamp Verification Engineering Track | CSTV Subsystem | `PLANNED` | Phase 0 Gate | Clock drift regression, Allen algebra, timeline reconstruction (Section 15) |
| **AURAS-AESL-00 … AESL-10** | Audio Edit and Splice Localisation Engineering Track | AURAS Subsystem | `PLANNED` | AURAS-A0 Gate | Boundary localisation, multi-resolution segmentation, Sec 63 BSA dossier (Section 17) |
| **CEIPL-EIV-00** | Repo & Integrity Architecture Discovery | CEIPL / EIV | `PLANNED` | Phase 0 Gate | Architectural gap analysis, boundary specs |
| **CEIPL-EIV-01** | Evidence Identity & Acquisition Contract | CEIPL / EIV | `PLANNED` | EIV-00 Gate | Decoupled 10-entity UUIDs, Pydantic v2 contracts |
| **CEIPL-EIV-02** | Pre-Decode Dual-Hashing Pipeline | CEIPL / EIV | `PLANNED` | EIV-01 Gate | Streaming SHA-256 + SHA3-512, 4MB Merkle trees |
| **CEIPL-EIV-03** | Manifest & Cryptographic Attestation | CEIPL / EIV | `PLANNED` | EIV-02 Gate | RFC 8785 JCS, Ed25519 signer, RFC 3161 TSA |
| **CEIPL-EIV-04** | WORM Vault & Immutable Storage | CEIPL / EIV | `PLANNED` | EIV-03 Gate | POSIX 0400, S3 Object Lock Compliance Mode |
| **CEIPL-EIV-05** | Integrity Verification Lifecycle | CEIPL / EIV | `PLANNED` | EIV-04 Gate | Readback gate, Celery fixity, quarantine engine |
| **CEIPL-EIV-06** | Tamper-Evident Custody Ledger | CEIPL / EIV | `PLANNED` | EIV-05 Gate | Append-only hash chain, DB triggers, daily anchors |
| **CEIPL-EIV-07** | Derivative Lineage & Package Integrity | CEIPL / EIV | `PLANNED` | EIV-06 Gate | Merkle DAG, multi-file manifests, traversal defense |
| **CEIPL-EIV-08** | Independent Verification & Recovery | CEIPL / EIV | `PLANNED` | EIV-07 Gate | Standalone zero-PyPI CLI, 15 REST APIs, restore runbook |
| **CEIPL-EIV-09** | Cross-Subsystem & UFREDF Integration | CEIPL / EIV | `PLANNED` | EIV-08 Gate | Engine intake adapters, Section 63 BSA PDF dossier |
| **CEIPL-EIV-10** | Security, Performance & Release Readiness | CEIPL / EIV | `PLANNED` | EIV-09 Gate | 16-mutation test suite, 500 fixtures, air-gap Docker |
| **CCHDF-A0** | Architecture Baseline, Evidence Contracts, Quarantine Vault & Triage Scanner | CCHDF Shared | `PLANNED` | Phase 0 Gate | `ConcealmentFinding` Pydantic v2 schemas, universal 10-step triage, inert POSIX 0400 quarantine vault, examiner extraction gates |
| **CCHDF-A1** | Image Steganalysis Deepening & AIM-04 Calibration | AIF / AIM | `PLANNED` | CCHDF-A0 Gate | Bit-plane slicing, Sample Pair Analysis, RS analysis, SRM rich model features, JPEG DCT coefficient histograms, PNG chunk audit |
| **CCHDF-A2** | Audio Steganalysis & Acoustic Signal Anomaly Engine | AURAS / ARE | `PLANNED` | CCHDF-A0 Gate | PCM LSB variance, Welch spectral flux anomaly, echo hiding cepstrum detection, phase coding discontinuity analysis |
| **CCHDF-A3** | Video Temporal, Motion Vector & GOP Steganalysis | VISTA / VRE | `PLANNED` | CCHDF-A0 Gate | Frame-by-frame bit-plane slicing, P/B-frame motion vector angular perturbation, codec GOP prediction residual steganography |
| **CCHDF-A4** | Document, Unicode & Polyglot Concealment Forensics | Document Adapter | `PLANNED` | CCHDF-A0 Gate | Zero-width character parser (ZWSP/ZWNJ/ZWJ), homoglyph confusable matching, PDF incremental xref & hidden object extractor |
| **CCHDF-A5** | Forensic Disk Image, Slack Space & NTFS ADS Forensics | Filesystem Adapter | `PLANNED` | CCHDF-A0 Gate | Raw/dd, E01, VMDK, VHD forensic image parser, acquisition invariant validation, NTFS alternate data streams, sector slack scanner |
| **CCHDF-A6** | Network Covert Timing Channel & Inter-Arrival Analysis | ONTF | `PLANNED` | CCHDF-A0 Gate | Flow packet inter-arrival time (IAT) series, autocorrelation covert signal detection, Kolmogorov-Smirnov baseline variance scoring |
| **CCHDF-A7** | Semantic, Nomenclator & Linguistic Obfuscation Engine | Semantic Adapter | `PLANNED` | CCHDF-A0 Gate | Historical cipher & narcotics codebook matcher, Sentence-BERT contextual semantic dissonance, masked LM alternative perplexity scoring |
| **CCHDF-A8** | Physical Side-Channel & Emissions Analysis (PSEA Specialist) | PSEA Specialist | `PLANNED` | CCHDF-A0 Gate | Laboratory measurement provenance validator, SDR I/Q spectrogram demodulation, Van Eck phreaking / TEMPEST reconstruction, thermal profile analysis |
| **Phase 7** | Platform Cross-Engine Reporting | Core Reporting | `PLANNED` | A10, VA13, IA15, NA13, GA10, CDVF-A11, CEIPL-EIV-10, CCHDF-A8 Gates| Section 65B IEA / Section 63 BSA unified multi-modal certificate |
| **M-PS05-1 … M-PS05-7** | Platform Orchestration, Reliability & Observability Milestones | Platform Orchestration / Shared Core | `PLANNED` | Phase 1 Gate | Workflow DAG, state machines, outbox/inbox durability, worker leases, resource admission, cross-store consistency, streaming contracts, engine execution matrix, observability (Section 9.1) |
| **M-PS05-8 … M-PS05-11** | Failure-Isolation & Tiered Security Milestones | Platform Reliability / Security | `NOT_STARTED` | M-PS05-7 Gate | Failure-isolation matrix, P0/P1/P2 security controls (Section 9.1) |
| **UFREDF-A0** | Reporting Architecture & Legal Standards Discovery | UFREDF / Core | `PLANNED` | Phase 0 Gate | Section 65B/63 BSA legal checklist, Archify IR integration map |
| **UFREDF-A1** | Canonical JSON IR Schema & RFC 8785 Serializer | UFREDF / Core | `PLANNED` | UFREDF-A0 Gate | RFC 8785 JCS canonical serializer, Pydantic v2 schemas |
| **UFREDF-A2** | Evidence Inventory & CEIPL Fixity Attestation | UFREDF / Data | `PLANNED` | UFREDF-A1 Gate | Intake schedule compiler, dual-hash tables, Merkle custody parser |
| **UFREDF-A3** | Scientific Methodology, Provenance & Limitations | UFREDF / Data | `PLANNED` | UFREDF-A2 Gate | Tool/checkpoint provenance recorder, limitation statement builder |
| **UFREDF-A4** | Cross-Subsystem Findings & Multi-Modal Fusion | UFREDF / Data | `PLANNED` | UFREDF-A3 Gate | AIF, AURAS, VISTA, ONTF, GEO findings & CDVF DAG compiler |
| **UFREDF-A5** | Reviewer Workflow, Annotations & Digital Signatures | UFREDF / Review | `PLANNED` | UFREDF-A4 Gate | Two-tier review gate, detached Ed25519 & embedded PAdES signers |
| **UFREDF-A6** | ISO 19005-1 PDF/A-1b Archival Compilation Pipeline | UFREDF / Export | `PLANNED` | UFREDF-A5 Gate | Offline Typst/WeasyPrint sandbox, VeraPDF compliance gate |
| **UFREDF-A7** | Section 63 BSA Schedule & Redaction Engine | UFREDF / Legal | `PLANNED` | UFREDF-A6 Gate | Device custody affirmations, bilingual headers, PII redaction |
| **UFREDF-A8** | Standalone Evidence Package & Verification Bundle | UFREDF / Packaging | `PLANNED` | UFREDF-A7 Gate | Self-contained court zip bundle, CLI verifier script, TSA receipt |
| **UFREDF-A9** | Sandboxing, Security Hardening & Air-Gap Build | UFREDF / Security | `PLANNED` | UFREDF-A8 Gate | SSTI defense, zero network egress audit, memory quota gates |
| **UFREDF-A10** | End-to-End Validation & FSL Release Benchmark | UFREDF / Release | `PLANNED` | UFREDF-A9 Gate | 50-case benchmark suite, court usability sign-off, release seal |
| **UFD-A0** | Repository & UX Architecture Discovery | UFD / Core UI | `PLANNED` | Phase 0 Gate | Existing API/frontend discovery map, no backend service duplication |
| **UFD-A1** | Design System & Navigation Framework | UFD / Core UI | `PLANNED` | UFD-A0 Gate | Shared application shell, WCAG 2.2 AA tokens, navigation router |
| **UFD-A2** | Authentication, RBAC & Case Workspace | UFD / Case Mgmt | `PLANNED` | UFD-A1 Gate | 9-role authorization, dual-control engine, case management |
| **UFD-A3** | Evidence Inventory & Lineage Detail | UFD / Evidence | `PLANNED` | UFD-A2 Gate | Multi-modal registry, CEIPL fixity binding, Merkle DAG visualizer |
| **UFD-A4** | Modality-Specific Examiner Workspaces | UFD / Viewports | `PLANNED` | UFD-A3 Gate | AIF dual-canvas, AURAS WebAudio, VISTA scrubber, ONTF flow |
| **UFD-A5** | Findings & 10-State Examiner Review | UFD / Findings | `PLANNED` | UFD-A4 Gate | 10-state review lifecycle, examiner annotations, score integrity |
| **UFD-A6** | Unified Timeline & Geospatial Canvas | UFD / CSTV & GEO | `PLANNED` | UFD-A5 Gate | CSTV multi-source scrubber, clock drift delta(t), Leaflet map |
| **UFD-A7** | Integrity & Cross-Modal Workspaces | UFD / CEIPL & CDVF| `PLANNED` | UFD-A6 Gate | CEIPL fixity alarms, quarantine lockouts, CDVF disagreement matrix |
| **UFD-A8** | UFREDF Report Dossier & Review Lifecycle | UFD / UFREDF | `PLANNED` | UFD-A7 Gate | Section 63 BSA draft preview, dual-signature issuance workflow |
| **UFD-A9** | Search, Notifications & Task Queue | UFD / Operations | `PLANNED` | UFD-A8 Gate | Case-scoped full-text search, WebSocket alerts, task queue |
| **UFD-A10** | Security Hardening, WCAG 2.2 AA & Air-Gap | UFD / Security | `PLANNED` | UFD-A9 Gate | OWASP ASVS v4.0.3 L2 audit, keyboard operability, zero external calls |
| **UFD-A11** | End-to-End Validation & Release Readiness | UFD / Quality | `PLANNED` | UFD-A10 Gate | 7-scenario E2E test suite, latency benchmarks, examiner sign-off |
| **Phase 8** | Web Dashboard & Examiner Workbench | UI / Presentation | `PLANNED` | Phase 7 Gate | Next.js interactive UI, multi-modal waveform viewer |
| **Phase 9** | Security Hardening & Air-Gapped Packaging | DevOps / Security | `PLANNED` | Phase 8 Gate | Offline Docker containers, POSIX 0400 WORM scripts |
| **Phase 10** | Final Hackathon Demonstration & Release | Quality & Release | `PLANNED` | Phase 9 Gate | Verified demonstration scripts & curated case pack |

---

## 3. Dedicated Audio Forensics Engineering Playbook (AURAS-A0 through AURAS-A10)

### Phase AURAS-A0: Audio Foundation, Evidence Contracts & Preprocessing

**Status:** `PLANNED`

**Objective:**
Establish the secure, cryptographically verifiable evidentiary foundation for audio processing. Implement bitstream dual-hashing, immutable WORM storage access controls, channel-preserving audio decoding, standardized derived artifact generation, and schema-validated engine contracts without altering original exhibit bytes.

**Scope:**
- *Included:* File ingestion, SHA-256 and SHA3-512 dual hashing, POSIX 0400 WORM write-blocking, FFprobe container audit, Kaiser sinc-resampling (16 kHz), channel downmixing, 2.0s sliding window generation, and transformation lineage manifests.
- *Explicit Exclusions:* Signal anomaly detection (deferred to A1/A2), speech intelligence (deferred to A3/A4/A5), deepfake inference (deferred to A6/A7/A8).

**Prerequisites:**
Phase 0 architectural baseline completed; `pyproject.toml` and `.env.example` configured.

**Topics & Subtopics:**
1. **Audio Evidence Registration & Ingestion:** Ingest raw audio exhibits (`.wav`, `.mp3`, `.m4a`, `.aac`, `.flac`); assign UUIDv4 `evidence_id`; extract file size and MIME type.
2. **Dual-Hashing Engine:** Stream bytes through chunked SHA-256 and SHA3-512 accumulators (64KB chunks). Compare against optional police seizure hash memos (`trusted_sha256`).
3. **Immutable WORM Vault Management:** Store master raw bytes in `/data/vault_worm/`; enforce POSIX `0400` read-only permissions; verify S3 Object Lock compliance when S3 backend is active.
4. **FFmpeg/FFprobe Decoder Integration:** Safe invocation of FFprobe via `subprocess.run(shell=False)` with argument arrays; extract container streams, sample rate ($f_s$), channel count, bit depth, and duration.
5. **Channel-Preserving Raw Working Representation (Artifact A):** Decode bitstream to uncompressed multi-channel 32-bit float WAV preserving native sample rate.
6. **Normalized Speech Representation (Artifact B):** Downmix to mono ($M = 0.5(L + R)$); resample to 16 kHz using band-limited Kaiser sinc interpolation (`torchaudio.transforms.Resample`).
7. **Standardized Window Slices (Artifact C):** Segment into 2.0-second sliding windows with 0.5-second stride (75% overlap); pad short files with reflective padding.
8. **Transformation Manifest DAG:** For every derived artifact, compute SHA-256 and insert lineage record linking parent `evidence_id`, transformation operator, parameters, and child hash.
9. **Shared Engine Schemas:** Implement Pydantic v2 data models for `AudioEvidence`, `AudioArtifact`, `EngineRun`, and `ForensicFinding`.
10. **Resource Limits & Corrupt-Input Handling:** Enforce max file size quota (500 MB); safely catch truncated bitstreams, corrupted headers, or non-audio payloads without worker crash.

**Execution Workflow:**

```mermaid
flowchart TD
    IN["Audio File Uploaded"] --> HASH["Compute SHA-256 & SHA3-512"]
    HASH --> WORM["Write to Vault & Chmod 0400"]
    WORM --> FFPROBE["Run FFprobe Stream Audit"]
    FFPROBE --> DECODE_A["Generate Artifact A (Native Multi-Channel)"]
    DECODE_A --> RESAMPLE_B["Generate Artifact B (16 kHz Mono Sinc)"]
    RESAMPLE_B --> SLICE_C["Generate Artifact C (2.0s Sliding Slices)"]
    SLICE_C --> MANIFEST["Register Hashes & Lineage Manifests in DB"]
```

**Validation Strategy:**
Upload genuine and corrupt audio samples; verify bitstream checksums before and after processing; assert that attempting to modify Artifact files throws `PermissionError`; verify Pydantic schema validation.

**Definition of Done:**
All ingestion and transformation modules implemented in `src/ps05/core/` and `src/ps05/engines/audio/common/`; unit tests in `tests/unit/test_audio_ingest.py` pass with exit code 0.

**Dependencies & Risks:**
*Risk:* System FFmpeg version incompatibility. *Mitigation:* Pin FFmpeg $\ge 6.0$ and verify binary presence on application startup.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A0-CP-01** | Evidence Hashing | Execute dual-hashing on test WAV fixture | SHA-256 and SHA3-512 matching known fixture checksums | `NOT_STARTED` | Checksums match reference values exactly |
| **A0-CP-02** | WORM Immutability | Attempt to write to stored exhibit file | Caught `PermissionError` (POSIX 0400) | `NOT_STARTED` | File permissions strictly enforce read-only |
| **A0-CP-03** | Artifact Lineage | Query database for generated artifacts A, B, C | Database rows with parent FK and distinct hashes | `NOT_STARTED` | Complete DAG linking parent to derived artifacts |
| **A0-CP-04** | Decoder Robustness | Feed truncated and 0-byte corrupt files | Clean HTTP 422 / validation error response | `NOT_STARTED` | System fails safely without worker crash |

---

### Phase AURAS-A1: ARE Baseline — Integrity, Metadata & Signal Profiling

**Status:** `PLANNED`

**Objective:**
Implement baseline electroacoustic and physical signal analysis for audio exhibits. Quantify dynamic range, detect clipping and DC offset bias, compute Short-Time Fourier Transform (STFT) spectrograms, and extract container metadata tags.

**Scope:**
- *Included:* ARE-01 (Integrity), ARE-02 (Metadata & DAW audit), ARE-03 (Signal profiling), ARE-04 (Spectral analysis & Welch PSD), high-frequency cutoff detection.
- *Explicit Exclusions:* Splice localization (deferred to A2), diarization (deferred to A3–A5), deepfake inference (deferred to A6–A8).

**Prerequisites:**
Phase AURAS-A0 Gate passed; working Artifact A (native multi-channel) and Artifact B (16 kHz mono) available.

**Topics & Subtopics:**
1. **Metadata & DAW Signature Audit (ARE-02):** Scan RIFF chunks, ID3 tags, and BWF headers for software signatures (ProTools, Logic, Audacity, FL Studio, Adobe Audition); detect non-standard bitrates and truncated padding.
2. **Electroacoustic Signal Profiling (ARE-03):** Compute RMS energy, true peak, dynamic range (dB), DC offset bias ($\mu_x$), and zero-crossing rate (ZCR) across all audio channels.
3. **Clipping & Dynamic Compression Analysis:** Measure consecutive saturated samples ($|x[n]| \ge 0.9999$); calculate clipping percentage and estimate crest factor.
4. **SNR Estimation:** Implement WADA-SNR algorithm to estimate signal-to-noise ratio in decibels.
5. **Time-Frequency Spectral Analysis (ARE-04):** Compute STFT with Hann window (2048-point FFT, 512 hop size); generate 128-bin log-mel spectrogram; compute Welch Power Spectral Density (PSD).
6. **Spectral Rolloff & High-Frequency Cutoff Estimation:** Estimate upper cutoff frequency ($f_{\text{cutoff}}$) to identify lossy compression boundaries (e.g., 16 kHz cutoff indicative of 128 kbps MP3/AAC).
7. **Spectral Flux Computation:** Calculate first-order spectral difference series $SF[m] = \sum_k |X[k, m] - X[k, m-1]|^2$ for downstream change-point localization.
8. **Channel Phase & Balance Correlation:** For stereo recordings, evaluate inter-channel phase difference (IPD) and channel cross-correlation.
9. **Structured Signal Finding Serialization:** Wrap all electroacoustic metrics into `ARESegmentFindings` Pydantic models.
10. **Regression & Synthetic Testing:** Test against pure sine waves, synthetic clipped audio, and clean vs. lossy compressed files.

**Execution Workflow:**

```mermaid
flowchart TD
    ART_A["Artifact A (Native Audio)"] --> PARALLEL_ARE1
    subgraph PARALLEL_ARE1["Parallel ARE Baseline Execution"]
        TAGS["ARE-02: ExifTool / Mutagen DAW Tags"]
        SIG["ARE-03: RMS / Peak / Clipping / SNR"]
        SPEC["ARE-04: STFT / Mel-Spectrogram / PSD"]
    end
    TAGS & SIG & SPEC --> SERIALIZE["Serialize to Pydantic Finding Objects & Store in DB"]
```

**Validation Strategy:**
Execute unit tests on synthetic audio fixtures with injected DC offset ($+0.05$), 100 clipped samples, and a 1 kHz sine wave; verify that measured parameters match ground-truth values within 1% tolerance.

**Definition of Done:**
Modules `src/ps05/engines/audio/are/signal.py` and `spectral.py` implemented; `tests/unit/test_are_signal.py` passes 100%.

**Dependencies & Risks:**
*Risk:* Memory exhaustion on long 2-hour recordings during STFT. *Mitigation:* Chunk STFT computation in 5-minute blocks.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A1-CP-01** | Clipping Counting | Run signal profiler on fixture with 100 clipped peaks | `clip_count == 100` | `NOT_STARTED` | Exact sample count match |
| **A1-CP-02** | DAW Signature Tagging | Inspect WAV file exported from Audacity | `daw_tags_found == ["Audacity"]` | `NOT_STARTED` | Accurately identifies editing workstation |
| **A1-CP-03** | Spectral Cutoff | Compute PSD on 128 kbps MP3 file | High-frequency cutoff flagged at $\approx 16.0\text{ kHz}$ | `NOT_STARTED` | Cutoff localized within $\pm 200\text{ Hz}$ |
| **A1-CP-04** | Signal Schema Validity | Validate output dictionary against `SignalProfile` | Pydantic validation passes without error | `NOT_STARTED` | All numeric fields within defined ranges |

---

### Phase AURAS-A2: ARE Advanced — Edit, Splice, Noise, Repetition & ENF

**Status:** `PLANNED`

**Objective:**
Implement advanced signal-level tampering detection: localizing candidate edit/splice points via change-point algorithms, tracking ambient noise-floor stationarity, detecting duplicated/cloned phrases via FAISS acoustic self-similarity, and extracting 50 Hz Electric Network Frequency (ENF).

**Scope:**
- *Included:* ARE-05 (Splice detection via PELT), ARE-06 (Noise consistency), ARE-07 (FAISS repetition), ARE-08 (Codec re-encoding), ARE-09 (ENF forensics), ARE-10 (Acoustic manifests).
- *Explicit Exclusions:* Speaker identification (deferred to MVSI), deepfake neural classification (deferred to ADDE).

**Prerequisites:**
Phase AURAS-A1 Gate passed; spectral flux and STFT spectrograms operational.

**Topics & Subtopics:**
1. **Change-Point Splice Detection (ARE-05):** Apply Pruned Exact Linear Time (PELT) change-point search on spectral flux and short-time energy series using RBF kernel (`ruptures` library).
2. **Splice Candidate Boundary Localization:** Filter change-points by energy jump magnitude ($> 3\sigma$); pinpoint candidate edit timestamps ($\pm 50\text{ ms}$).
3. **Ambient Noise Floor Tracking (ARE-06):** Implement Martin's minimum statistics spectral subtraction to extract stationary background room tone; flag abrupt noise floor shifts ($> 4\text{ dB}$).
4. **Reverberation & Room Acoustic Discontinuity:** Track early-to-late reverberation energy ratio across speech pauses.
5. **MFCC Acoustic Feature Extraction:** Extract 13 MFCC coefficients over 25ms frames with 10ms hop length for acoustic fingerprinting.
6. **FAISS Self-Similarity Search (ARE-07):** Build FAISS index of normalized MFCC vectors; compute full pairwise cosine similarity matrix; search for off-diagonal matching trajectories ($> 1.0\text{ s}$, similarity $> 0.92$).
7. **Candidate Repeated Phrase Verification:** Verify candidate cloned segments using cross-correlation to distinguish natural speech repetition from copy-pasted audio clones.
8. **Codec Re-Encoding Analysis (ARE-08):** Analyze MDCT quantization error patterns and rolloff steepness to detect multi-pass lossy compression.
9. **50 Hz ENF Grid Extraction (ARE-09):** Bandpass filter audio between 49.8 Hz and 50.2 Hz (8th-order Butterworth); compute analytic signal via Hilbert transform; track instantaneous frequency.
10. **ENF Grid Log Correlation:** Compare extracted ENF curve against reference state electrical grid database (when reference logs are available); output Pearson correlation coefficient $r$.
11. **Signed Acoustic Manifest Generation (ARE-10):** Compile all signal findings into an immutable JSON manifest signed with examiner private key.
12. **Alternative Explanations & False-Positive Evaluation:** Distinguish benign microphone bumps from manual splices; flag low-SNR conditions where ENF is unextractable.
13. **Benchmark Corpus Testing:** Run on synthetic splice dataset (20 spliced audio tracks, 20 untampered controls).

**Execution Workflow:**

```mermaid
flowchart TD
    FLUX["Spectral Flux Series"] --> PELT["ARE-05: PELT Change-Point Detector"]
    AUDIO["Native Audio Stream"] --> NOISE["ARE-06: Noise Floor Minimum Statistics"]
    AUDIO --> MFCC["ARE-07: MFCC Extraction & FAISS Search"]
    AUDIO --> ENF["ARE-09: 50 Hz Bandpass & Hilbert Transform"]

    PELT --> CANDIDATES["Candidate Splice Timecodes"]
    NOISE --> NOISE_ANOMALIES["Noise Floor Shift Flags"]
    MFCC --> REPEAT_PAIRS["Cloned Acoustic Phrase Pairs"]
    ENF --> ENF_CURVE["Instantaneous ENF Frequency Curve"]

    CANDIDATES & NOISE_ANOMALIES & REPEAT_PAIRS & ENF_CURVE --> MANIFEST["ARE-10: Compile Signed Acoustic Manifest"]
```

**Validation Strategy:**
Inject a 500ms tone or spliced spoken phrase into 10 test audio tracks at known millisecond timestamps; verify that ARE-05 detects the splice boundary within $\pm 50\text{ ms}$; verify that untampered controls produce 0 false-positive splice alarms above threshold.

**Definition of Done:**
Modules `src/ps05/engines/audio/are/edit_detect.py`, `noise.py`, `repetition.py`, and `enf.py` implemented; unit tests in `tests/unit/test_are_splice.py` pass.

**Dependencies & Risks:**
*Risk:* Heavy lossy compression obscuring ENF signal. *Mitigation:* Explicitly mark ENF as `INCONCLUSIVE_NO_USABLE_ENF` when SNR $< 6\text{ dB}$.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A2-CP-01** | Splice Localization | Run PELT detector on audio with injected splice at $T=02.500\text{s}$ | Flagged splice interval covers $02.450\text{s} - 02.550\text{s}$ | `NOT_STARTED` | Localization error $\le \pm 50\text{ ms}$ |
| **A2-CP-02** | Noise Floor Tracking | Ingest audio with background room tone step jump ($+6\text{ dB}$) | Anomaly alert flagged with start/end timecode | `NOT_STARTED` | Detects jump $> 4\text{ dB}$ lasting $> 200\text{ ms}$ |
| **A2-CP-03** | Repeated Phrases | Test audio with identical duplicated sentence | Segment pair identified with similarity $> 0.92$ | `NOT_STARTED` | Accurately identifies cloned intervals |
| **A2-CP-04** | ENF Availability | Extract ENF from clean mains-connected studio recording | Frequency curve centered at $50.0 \pm 0.15\text{ Hz}$ | `NOT_STARTED` | Instantaneous frequency tracked cleanly |

---

### Phase AURAS-A3: MVSI Foundation — VAD & Speech Segmentation

**Status:** `PLANNED`

**Objective:**
Implement voice activity detection (VAD), acoustic quality gating, and neural speech segmentation to isolate genuine speech intervals from non-speech background, silence, and environmental static.

**Scope:**
- *Included:* MVSI-01 (Audio quality assessment), MVSI-02 (Silero VAD / WebRTC VAD), MVSI-03 (Neural speech segmentation), temporal smoothing hysteresis.
- *Explicit Exclusions:* Speaker clustering and diarization (deferred to A4), language ID (deferred to A5).

**Prerequisites:**
Phase AURAS-A0 Gate passed; working Artifact B (16 kHz mono normalized WAV) available.

**Topics & Subtopics:**
1. **Audio Quality Pre-Gating (MVSI-01):** Assess signal quality before speech processing. If SNR $< 5\text{ dB}$ or clipping $> 5\%$, issue an `AUDIO_QUALITY_DEGRADED` warning.
2. **Silero VAD v4 Integration (MVSI-02):** Load pre-packaged TorchScript model (`vad-silero-v4`); stream 16 kHz audio chunks (512 samples); calculate frame-level speech probabilities $P(\text{speech})$.
3. **WebRTC VAD Baseline Fallback:** Provide lightweight CPU-only WebRTC VAD baseline for low-power triage.
4. **Temporal Smoothing & Hysteresis:** Apply speech threshold ($P_{\text{start}} = 0.50$, $P_{\text{end}} = 0.35$); enforce minimum speech duration ($250\text{ ms}$) and minimum silence duration ($100\text{ ms}$) to avoid cutting words mid-phoneme.
5. **Speech Segmentation & Chunker (MVSI-03):** Slice continuous speech stream into discrete acoustic turns bounded by pauses.
6. **Speech Duty Cycle Metric:** Calculate total active speech time vs. total recording duration.
7. **Quiet Speech & Noisy Audio Robustness:** Evaluate VAD performance on low-amplitude whispers and noisy roadside audio.
8. **Speech Interval Schema Serialization:** Serialize output into `List[SpeechInterval(start_sec, end_sec, avg_prob, snr_db)]`.
9. **CPU/GPU Resource Optimization:** Run Silero VAD on CPU using INT8 quantization to preserve GPU VRAM for deepfake models.
10. **Unit Testing on Synthetic Speech/Silence Fixtures:** Validate boundary detection on synthetic alternating 2.0s speech and 1.0s silence audio.

**Execution Workflow:**

```mermaid
flowchart TD
    ART_B["Artifact B (16 kHz Mono)"] --> QUALITY["MVSI-01: Quality & SNR Gating"]
    QUALITY --> VAD["MVSI-02: Silero VAD (Frame Inference)"]
    VAD --> SMOOTH["Apply Hysteresis & Temporal Smoothing"]
    SMOOTH --> CHUNKER["MVSI-03: Speech Segmentation & Interval Packaging"]
    CHUNKER --> INTERVALS["Typed SpeechInterval Objects Stored in DB"]
```

**Validation Strategy:**
Run VAD test suite against 10 clean conversational clips and 5 noisy background controls; assert false alarm rate $< 5\%$ and speech boundary timing accuracy within $\pm 30\text{ ms}$.

**Definition of Done:**
Modules `src/ps05/engines/audio/mvsi/vad.py` and `segmentation.py` implemented; `tests/unit/test_mvsi_vad.py` passes 100%.

**Dependencies & Risks:**
*Risk:* High background noise causing speech fragmentation. *Mitigation:* Dynamic threshold adaptation based on estimated background noise floor.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A3-CP-01** | Speech Isolation | Ingest 10-second audio with 4.0s speech and 6.0s silence | Extracted intervals total $4.0 \pm 0.15\text{ s}$ | `NOT_STARTED` | Accurate speech duty cycle |
| **A3-CP-02** | Quiet Speech Sensitivity | Test whisper audio sample (peak $-25\text{ dBFS}$) | Speech interval detected without truncation | `NOT_STARTED` | Detects speech above $-30\text{ dBFS}$ |
| **A3-CP-03** | Low Quality Warning | Test audio with synthetic SNR $= 3\text{ dB}$ | Emits `AUDIO_QUALITY_DEGRADED` warning | `NOT_STARTED` | Low SNR flagged explicitly |
| **A3-CP-04** | Runtime Latency | Process 5-minute audio track on 4-core CPU | Execution completes in $< 2.0\text{ seconds}$ | `NOT_STARTED` | Faster than $150\times$ real-time on CPU |

---

### Phase AURAS-A4: MVSI Advanced — Overlap-Aware Speaker Diarization

**Status:** `PLANNED`

**Objective:**
Implement end-to-end speaker diarization supporting simultaneous overlapping speech. Extract high-dimensional speaker embeddings, cluster speaker turns, and produce multi-label "who spoke when" timelines allowing concurrent speaker activity.

**Scope:**
- *Included:* MVSI-04 (Overlapped Speech Detection), MVSI-05 (ECAPA-TDNN embeddings), MVSI-06 (Agglomerative clustering), MVSI-07/08 (Overlap-aware diarization timeline).
- *Explicit Exclusions:* Language identification (deferred to A5), speech-to-text transcription (optional in A5).

**Prerequisites:**
Phase AURAS-A3 Gate passed; speech segments and intervals operational.

**Topics & Subtopics:**
1. **Overlapped Speech Detection (OSD) (MVSI-04):** Apply PyAnnote OSD model on speech frames; output framewise multi-talker overlap probabilities $P(\text{overlap})$.
2. **Speaker Representation Extraction (MVSI-05):** Extract 192-dimensional speaker embeddings using SpeechBrain ECAPA-TDNN (`emb-ecapa-tdnn`) over segmented speech turns.
3. **Embedding Normalization & Centroid Tracking:** Apply length normalization ($L_2$) and compute running speaker centroids.
4. **Speaker Clustering (MVSI-06):** Cluster embeddings using Agglomerative Hierarchical Clustering (AHC) with cosine distance thresholding or Spectral Clustering.
5. **Conservative Speaker Count Estimation:** Handle unknown speaker counts using eigengap heuristic; avoid over-clustering uncertain background voices.
6. **Overlap-Aware Timeline Assembly (MVSI-07/08):** Combine single-speaker cluster tracks with OSD overlap intervals to produce multi-label timelines:
   - Example: Interval $T_1$ has `["SPEAKER_00"]`, Interval $T_2$ has `["SPEAKER_00", "SPEAKER_01"]`.
7. **Simultaneous Multi-Speaker Data Model:** Enforce database schema where `speaker_segments` table includes `is_overlapped` and `concurrent_speakers JSONB`.
8. **Ambiguous Assignment & Low-Confidence Gating:** Flag segments where distance to nearest centroid is close to cluster threshold as `UNCERTAIN_SPEAKER_ASSIGNMENT`.
9. **Diarization Error Rate (DER) Evaluation:** Evaluate on benchmark multi-talker audio; calculate DER, Jaccard Error Rate (JER), and missed overlap rate.
10. **Separation Model Boundary:** Source separation models (e.g., Conv-TasNet) are documented as optional listening aids only; they **never** alter the master evidence file.

**Execution Workflow:**

```mermaid
flowchart TD
    SPEECH["Speech Segments from MVSI-03"] --> PARALLEL_DIAR
    subgraph PARALLEL_DIAR["Parallel Diarization Modules"]
        OSD["MVSI-04: PyAnnote Overlapped Speech Detector"]
        EMBED["MVSI-05: ECAPA-TDNN 192-d Embeddings"]
    end
    EMBED --> CLUST["MVSI-06: Agglomerative Hierarchical Clustering"]
    CLUST & OSD --> MERGE["MVSI-07/08: Overlap-Aware Timeline Synthesis"]
    MERGE --> TIMELINE["Multi-Speaker Timeline Table in Database"]
```

**Validation Strategy:**
Run diarization on 5 multi-speaker conversations containing known overlapping turns; verify that overlapping intervals contain at least 2 active speaker labels; assert overall DER $< 18\%$.

**Definition of Done:**
Modules `src/ps05/engines/audio/mvsi/embeddings.py`, `osd.py`, and `diarization.py` implemented; `tests/unit/test_mvsi_diarization.py` passes 100%.

**Dependencies & Risks:**
*Risk:* Speaker clustering fragmentation when speakers whisper or shout. *Mitigation:* Use PLDA scoring and length-normalized ECAPA-TDNN embeddings.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A4-CP-01** | Overlap Preservation | Diarize audio with known simultaneous dialogue (Speaker A & B) | Timeline displays interval with both Speaker A and B active | `NOT_STARTED` | Multi-label overlap accurately logged |
| **A4-CP-02** | Diarization Accuracy | Run DER benchmark on 3-speaker meeting audio | `DER < 18.0%` | `NOT_STARTED` | Benchmark threshold achieved |
| **A4-CP-03** | Stable Speaker Labels | Run diarization 3 times on identical audio hash | Identical speaker cluster count and turn bounds | `NOT_STARTED` | Deterministic clustering reproducibility |
| **A4-CP-04** | Three-Way Overlap | Test synthetic multi-track mix of 3 concurrent talkers | Timeline supports 3 active concurrent speaker tags | `NOT_STARTED` | No single-speaker exclusivity forced |

---

### Phase AURAS-A5: MVSI Multilingual & Speaker-Language Analytics

**Status:** `PLANNED`

**Objective:**
Implement multilingual spoken language identification (LID), intra-utterance code-switching detection, and aggregated speaker-language analytics across Scheduled Indian Languages and regional Hindi dialects.

**Scope:**
- *Included:* MVSI-09 (Multilingual LID), MVSI-10 (Code-switch boundary detector), MVSI-11 (Optional forensic ASR), MVSI-12 (Speaker-language analytics matrix), Indian language database registry.
- *Explicit Exclusions:* Deepfake classification (deferred to A6–A8).

**Prerequisites:**
Phase AURAS-A4 Gate passed; speaker segments and diarization timeline available.

**Topics & Subtopics:**
1. **Extensible Indian Language Registry:** Populate `language_registry` table covering Scheduled Indian Languages (Hindi, Bengali, Tamil, Telugu, etc.) and regional Bihar dialects (Bhojpuri, Maithili, Magahi).
2. **Multilingual Spoken Language Identification (MVSI-09):** Pass segmented speech audio through OpenAI Whisper Medium LID head and Meta MMS-LID; output top-3 language hypotheses with confidence scores.
3. **Catalogue Coverage vs. Validated Model Support:** Maintain clear separation between catalogued languages, models with claimed support, and benchmark-validated languages.
4. **Sliding-Window Language Tracking:** Apply 1.0s sliding window with 0.25s stride across speech turns to detect language changes.
5. **Intra-Utterance Code-Switching Detection (MVSI-10):** Identify transition boundaries where language probability crosses threshold (e.g., Hindi $\to$ English); refine boundary timestamp.
6. **Speaker Identity $\neq$ Language Identity Invariant:** Guarantee that a speaker switching languages retains their singular `speaker_label`.
7. **Optional Forensic ASR Transcription (MVSI-11):** Generate text transcripts using Faster-Whisper / MMS ASR as an investigatory aid; embed legal disclaimer that transcripts are supplementary.
8. **Speaker-Language Analytics Matrix (MVSI-12):** Compute aggregate statistics: total speaking time per speaker, language percentage breakdown per speaker, and cross-speaker interaction metrics.
9. **Overlap-Aware Speaking Duration Calculation:** Ensure simultaneous overlapping speech correctly attributes talk time to both concurrent speakers without artificial truncation.
10. **Unsupported Language & Dialect Uncertainty:** If top language confidence $< 0.40$, label as `UNCLASSIFIED_REGIONAL_DIALECT` with uncertainty warning.

**Execution Workflow:**

```mermaid
flowchart TD
    TURNS["Speaker Segments from MVSI-08"] --> LID["MVSI-09: Whisper / MMS Language ID"]
    LID --> SLIDING["MVSI-10: Sliding Window Code-Switch Tracker"]
    SLIDING --> BOUNDARIES["Refine Code-Switch Timestamps"]

    TURNS & BOUNDARIES --> ANALYTICS["MVSI-12: Speaker-Language Analytics Merger"]
    ANALYTICS --> SUMMARY["Per-Speaker Language Breakdown (e.g., Hindi 70%, English 30%)"]
```

**Validation Strategy:**
Test against bilingual audio clips (Hinglish, Bhojpuri-Hindi); verify that code-switching boundaries are detected within $\pm 200\text{ ms}$; verify that speaker cluster count remains 1 for a single speaker code-switching.

**Definition of Done:**
Modules `src/ps05/engines/audio/mvsi/language_id.py`, `code_switch.py`, and `registry.py` implemented; `tests/unit/test_mvsi_multilingual.py` passes.

**Dependencies & Risks:**
*Risk:* Low-resource dialects (Magahi, Maithili) misclassified as standard Hindi. *Mitigation:* Explicitly record regional variant tags and output confidence ranges.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A5-CP-01** | Speaker Invariant | Process Hinglish recording of 1 speaker switching languages | Total speaker count $= 1$; language tags show both `hin` and `eng` | `NOT_STARTED` | Single speaker retained across languages |
| **A5-CP-02** | Language Classification | Run LID on clean Hindi, Bengali, and Tamil audio clips | Top-1 predicted language matches ground truth | `NOT_STARTED` | Accuracy $> 90\%$ on clean primary languages |
| **A5-CP-03** | Code-Switch Boundary | Test sentence switching from Hindi to English at $T=03.200\text{s}$ | Code-switch flagged at $03.200 \pm 0.250\text{ s}$ | `NOT_STARTED` | Transition boundary localized |
| **A5-CP-04** | Duration Aggregation | Verify duration summary for 2-minute conversation | Sum of per-speaker durations matches ground truth | `NOT_STARTED` | Duration calculation error $< 1.0\text{ s}$ |

---

### Phase AURAS-A6: ADDE Foundation — Independent Detector Framework

**Status:** `PLANNED`

**Objective:**
Establish the dedicated, decoupled package boundary and model execution framework for the Audio Deepfake Detection Engine (ADDE). Implement standardized sliding-window preprocessing, integrate baseline neural detectors (RawNet2 and AASIST), and enforce pinned model manifests.

**Scope:**
- *Included:* ADDE-01 (Preprocessing & sliding windows), ADDE-02 (RawNet2), ADDE-03 (AASIST), model registry, checkpoint verification, and failure isolation.
- *Explicit Exclusions:* Advanced foundation SSL models (deferred to A7), calibration and late-fusion ensemble (deferred to A8).

**Prerequisites:**
Phase AURAS-A0 Gate passed; working Artifact C (standardized 2.0s sliding slices at 16 kHz) available.

**Topics & Subtopics:**
1. **Independent ADDE Package Boundary:** Structure `src/ps05/engines/audio/adde/` as an autonomous package with its own configuration, exceptions, and execution contracts.
2. **Sliding-Window Preprocessing Contract (ADDE-01):** Slice audio into 2.0-second frames with 0.5-second stride ($32000$ samples at 16 kHz); zero-pad tail frames; apply energy-based silence masking.
3. **Model Registry & Cryptographic Checksum Verification:** Register `df-rawnet2-v1` and `df-aasist-v2`; verify checkpoint SHA-256 hashes upon model loading.
4. **RawNet2 Baseline Implementation (ADDE-02):** Implement time-domain raw waveform classifier with sinc-convolution front-end; output raw logit $z_{\text{raw}}$.
5. **AASIST Baseline Implementation (ADDE-03):** Implement Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention; construct spectral and temporal graphs; output raw logit $z_{\text{aasist}}$.
6. **Execution Isolation from ARE/MVSI:** Ensure ADDE runs independently without requiring ARE or MVSI outputs.
7. **Model Loading & Memory Management:** Implement lazy loading; support automatic device placement (CUDA with CPU fallback).
8. **Inference Exception Handling:** Safely catch GPU Out-Of-Memory (OOM) errors; automatically fallback to CPU sliding-window inference with warning log.
9. **ADDE Finding Schema:** Define typed Pydantic models for raw window scores and per-detector outputs.
10. **Test Fixtures & Synthetic Forward Passes:** Create unit tests verifying forward-pass execution on dummy $1 \times 32000$ audio tensors.

**Execution Workflow:**

```mermaid
flowchart TD
    ART_C["Artifact C (2.0s Audio Slices)"] --> PRE["ADDE-01: Standardized Normalization"]
    PRE --> PARALLEL_BASE
    subgraph PARALLEL_BASE["Baseline Detector Forward Passes"]
        RAW["ADDE-02: RawNet2 (Time-Domain Waveform)"]
        GRAPH["ADDE-03: AASIST (Spectro-Temporal Graph)"]
    end
    RAW --> OUT_RAW["Raw Logits Vector $z_{\text{raw}}$"]
    GRAPH --> OUT_AASIST["Raw Logits Vector $z_{\text{aasist}}$"]
    OUT_RAW & OUT_AASIST --> DB["Store Raw Detector Runs in Database"]
```

**Validation Strategy:**
Execute unit tests loading RawNet2 and AASIST architectures with mock weights; assert output logit tensor shapes match $(B, 2)$ where $B$ is batch size; verify that missing checkpoint raises explicit `ModelCheckpointNotFoundError`.

**Definition of Done:**
Modules `src/ps05/engines/audio/adde/preprocess.py`, `rawnet2.py`, and `aasist.py` implemented; `tests/unit/test_adde_foundation.py` passes 100%.

**Dependencies & Risks:**
*Risk:* PyTorch CUDA version mismatch on target police server. *Mitigation:* Pin PyTorch 2.2+ CPU/CUDA compatibility and test on both environments.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A6-CP-01** | Standalone Execution | Run ADDE on audio file without running ARE or MVSI | Returns structured deepfake findings | `NOT_STARTED` | Operates completely independently |
| **A6-CP-02** | Checkpoint Integrity | Verify model checkpoint loading against manifest hash | Checksum matches `df-rawnet2-v1` hash | `NOT_STARTED` | Pinned model weights verified |
| **A6-CP-03** | Forward Pass | Execute RawNet2 and AASIST on 2.0s audio tensor | Output logits of shape `(1, 2)` produced | `NOT_STARTED` | Clean forward-pass execution |
| **A6-CP-04** | GPU Fallback | Force CUDA OOM simulation during inference | System catches error, falls back to CPU, completes | `NOT_STARTED` | Graceful CPU degradation |

---

### Phase AURAS-A7: ADDE Advanced — Models, SSL & Multilingual Robustness

**Status:** `PLANNED`

**Objective:**
Integrate self-supervised speech foundation models (WavLM Base+), spectral vocoder classifiers (LFCC/CQCC + Light-CNN), sliding-window partial manipulation localization, and lossy codec robustness testing (CodecFake).

**Scope:**
- *Included:* ADDE-04 (WavLM foundation SSL), ADDE-05 (Spectral vocoder classifier), ADDE-06 (Codec robustness), ADDE-07 (Partial manipulation localization).
- *Explicit Exclusions:* Late-fusion ensembling and calibration (deferred to A8).

**Prerequisites:**
Phase AURAS-A6 Gate passed; baseline detector framework operational.

**Topics & Subtopics:**
1. **Self-Supervised Speech Foundation Model (ADDE-04):** Integrate WavLM Base+ pre-trained encoder; attach binary classification head; output foundation model logit $z_{\text{wavlm}}$.
2. **Spectral Vocoder Artifact Classifier (ADDE-05):** Extract 60 Linear Frequency Cepstral Coefficients (LFCC) and Constant Q Cepstral Coefficients (CQCC); classify via 9-layer Light-CNN to detect parametric vocoder synthesis.
3. **Sliding-Window Partial Manipulation Localization (ADDE-07):** Align sliding window scores ($0.5\text{s}$ stride) along time axis; apply median smoothing ($w = 3$ frames) to identify short spliced synthetic phrases.
4. **Short-Interval Preservation:** Prevent temporal smoothing from erasing brief synthetic word insertions ($> 500\text{ ms}$).
5. **Codec-Oriented Robustness Evaluation (ADDE-06):** Evaluate detection resilience against lossy VoIP and mobile codecs (AMR-WB, Opus 6kbps, AAC 64kbps, G.711).
6. **Re-Encoding Simulation Layer:** Simulate codec degradation on validation sets to evaluate false-alarm rates on compressed authentic speech.
7. **Multilingual Deepfake Generalization:** Evaluate foundation models across Indian language speech samples to quantify dialectal false positives.
8. **Speaker-Disjoint and Generator-Disjoint Splits:** Guarantee evaluation datasets avoid speaker identity leakage or seen-generator overfitting.
9. **Dataset Provenance & Licensing Audit:** Verify licensing compliance for evaluation datasets (ASVspoof 2019/2021, WaveFake, In-the-Wild).
10. **Benchmark Metric Calculation:** Compute Equal Error Rate (EER) and Area Under ROC Curve (ROC-AUC) per individual detector branch.

**Execution Workflow:**

```mermaid
flowchart TD
    SLICES["Sliding Window Slices (2.0s / 0.5s stride)"] --> WAVLM["ADDE-04: WavLM Base+ Foundation Model"]
    SLICES --> SPECTRAL["ADDE-05: LFCC / CQCC + Light-CNN"]

    WAVLM --> LOGITS_WAVLM["WavLM Logits per Window"]
    SPECTRAL --> LOGITS_SPEC["Spectral Logits per Window"]

    LOGITS_WAVLM & LOGITS_SPEC --> LOCALIZE["ADDE-07: Sliding-Window Alignment & Smoothing"]
    LOCALIZE --> SUSPICION_INTERVALS["Flagged Partial Synthetic Timecodes [(start, end)]"]
```

**Validation Strategy:**
Create test audio with a 1.5-second ElevenLabs synthetic voice clone inserted inside a 30-second genuine recording; verify that ADDE-07 localizes the synthetic interval within $\pm 250\text{ ms}$ boundary precision; assert individual detector EER $< 7.0\%$.

**Definition of Done:**
Modules `src/ps05/engines/audio/adde/ssl_wavlm.py`, `spectral.py`, and `codec_robust.py` implemented; unit tests in `tests/unit/test_adde_advanced.py` pass.

**Dependencies & Risks:**
*Risk:* WavLM VRAM usage on low-spec hardware. *Mitigation:* Apply dynamic batching ($B=1$) and half-precision (FP16) inference.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A7-CP-01** | Partial Splice Localization | Test audio with 2.0s synthetic insert at $T=05.000\text{s}$ | Flagged manipulated interval covers $04.800\text{s} - 07.200\text{s}$ | `NOT_STARTED` | Localizes partial synthetic insert |
| **A7-CP-02** | WavLM Foundation Inference | Run WavLM branch on speech audio slice | Produces classification logit and 768-d embedding | `NOT_STARTED` | Clean forward-pass execution |
| **A7-CP-03** | Codec Robustness | Evaluate detector on audio transcoded via Opus 12kbps | Emits codec warning if compression degrades score | `NOT_STARTED` | Accurately manages lossy compression |
| **A7-CP-04** | Disjoint Data Splits | Inspect evaluation split code | Asserts zero speaker overlap between train and test | `NOT_STARTED` | Zero data leakage in evaluation |

---

### Phase AURAS-A8: ADDE Ensemble, Calibration & Forensic Interpretation

**Status:** `PLANNED`

**Objective:**
Implement score calibration (Platt scaling / temperature scaling), quality-weighted late fusion ensembling, Mahalanobis distance out-of-distribution (OOD) uncertainty estimation, and standalone 1:1 speaker verification.

**Scope:**
- *Included:* ADDE-08 (1:1 speaker verification), ADDE-09 (Calibration), ADDE-10 (Late fusion ensemble), ADDE-11 (OOD uncertainty), ADDE-12 (Suspicion heatmaps & report visuals).
- *Explicit Exclusions:* Unified reporting integration (deferred to A9).

**Prerequisites:**
Phase AURAS-A7 Gate passed; all four detector branches (RawNet2, AASIST, WavLM, Spectral) operational.

**Topics & Subtopics:**
1. **Probability Calibration via Platt Scaling (ADDE-09):** Fit logistic sigmoid parameters $(A_i, B_i)$ on held-out validation data to convert raw logits into posterior probabilities $p_i \in [0, 1]$.
2. **Temperature Scaling Evaluation:** Compare Platt scaling against temperature scaling $p_i = \sigma(z_i / T)$; verify Expected Calibration Error (ECE $< 0.05$).
3. **Quality-Weighted Late Fusion Ensemble (ADDE-10):** Compute composite deepfake score $P(\text{fake}) = \sum w_i p_i$; adjust weights $w_i$ based on SNR and codec indicators.
4. **Detector Disagreement Reporting:** If discrepancy between detectors $\max(p_i) - \min(p_i) > 0.50$, generate `DETECTOR_DISAGREEMENT_WARNING` with breakdown.
5. **Mahalanobis Distance OOD Detection (ADDE-11):** Calculate embedding distance $D_M(x)$ against training distribution centroid in WavLM embedding space; emit `OOD_UNCERTAINTY: HIGH` when $D_M(x) > \text{Threshold}$.
6. **Synthetic Speech vs. Voice Conversion Separation:** Differentiate between fully synthesized text-to-speech (TTS) and voice conversion (VC).
7. **Standalone 1:1 Reference Speaker Verification (ADDE-08):** Compare questioned voice against authorized reference recording using ECAPA-TDNN cosine distance. Strictly maintain separation from deepfake score.
8. **Forensic Suspicion Curve Generation (ADDE-12):** Generate time-aligned millisecond suspicion curve and PNG heatmap artifact for examiner review.
9. **False-Positive & Conclusiveness Balancing:** Ensure low-quality, noisy, or out-of-distribution inputs output `INCONCLUSIVE` rather than false-positive alarms.
10. **Comprehensive Ensemble Benchmarking:** Benchmark ensemble on ASVspoof 2019/2021 and in-the-wild test sets; assert composite EER $< 5.5\%$, ROC-AUC $> 0.96$.

**Execution Workflow:**

```mermaid
flowchart TD
    RAW_LOGITS["Raw Logits from 4 Detectors (RawNet2, AASIST, WavLM, Spectral)"] --> CALIB["ADDE-09: Platt Scaling Calibration"]
    CALIB --> PROBS["Calibrated Probabilities $p_1, p_2, p_3, p_4$"]
    PROBS --> DISAGREE{"Discrepancy $> 0.50$?"}
    DISAGREE -->|Yes| FLAG_DIS["Record Detector Disagreement Alert"]
    DISAGREE -->|No| FUSION["ADDE-10: Quality-Weighted Late Fusion"]

    WAVLM_EMB["WavLM 768-d Embedding"] --> OOD["ADDE-11: Mahalanobis Distance Check"]
    OOD --> UNCERTAIN{"$D_M(x) > \text{Threshold}$?"}
    UNCERTAIN -->|Yes| OOD_FLAG["Emit High Uncertainty / Warning"]
    UNCERTAIN -->|No| FUSION

    FUSION & FLAG_DIS & OOD_FLAG --> REPORT["ADDE-12: Composite Suspicion Curve & Findings"]
```

**Validation Strategy:**
Evaluate calibrated ensemble on 100 genuine and 100 spoofed test samples; verify that Brier score $< 0.08$ and ECE $< 0.05$; assert that extreme white noise input triggers OOD uncertainty rather than a false deepfake detection.

**Definition of Done:**
Modules `src/ps05/engines/audio/adde/calibration.py`, `ensemble.py`, `ood.py`, and `verification.py` implemented; `tests/benchmarks/test_adde_metrics.py` passes.

**Dependencies & Risks:**
*Risk:* Overfitting calibration parameters to training vocoders. *Mitigation:* Fit calibration strictly on held-out validation sets featuring unseen vocoders.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A8-CP-01** | Calibration Quality | Calculate ECE on held-out validation set | `ECE < 0.05` | `NOT_STARTED` | Well-calibrated probabilities |
| **A8-CP-02** | Ensemble Superiority | Compare ensemble EER vs best single detector | Ensemble EER is lower than any single detector branch | `NOT_STARTED` | Late-fusion improves generalization |
| **A8-CP-03** | OOD Flagging | Ingest synthetic white noise and heavily distorted audio | `OOD_UNCERTAINTY == HIGH` emitted | `NOT_STARTED` | Rejects out-of-distribution inputs |
| **A8-CP-04** | Disagreement Handling | Test sample where WavLM flags fake but RawNet2 flags real | `DETECTOR_DISAGREEMENT_WARNING` included in findings | `NOT_STARTED` | Transparency on detector conflict |

---

### Phase AURAS-A9: Audio Orchestration, Reporting & Reviewer Workflow

**Status:** `PLANNED`

**Objective:**
Unify independent findings from ARE, MVSI, and ADDE into a consolidated forensic timeline; implement Celery task dispatching, partial-failure recovery, reviewer annotation capabilities, Archify JSON IR formatting, and structured electronic evidence reporting (Section 63 BSA / legacy Section 65B IEA).

**Scope:**
- *Included:* Audio job orchestrator, cross-engine timeline alignment, finding merger, reviewer verdict overrides, Archify JSON IR generation, WeasyPrint PDF compilation.
- *Explicit Exclusions:* Image and video findings (handled in Phase 7).

**Prerequisites:**
Phases AURAS-A2, AURAS-A5, and AURAS-A8 Gates passed; all three audio engines operational.

**Topics & Subtopics:**
1. **Asynchronous Audio Task Orchestration:** Dispatch parallel Celery tasks for ARE, MVSI, and ADDE; aggregate results upon completion with task timeout handling (max 10 mins).
2. **Partial-Failure Recovery:** If one engine fails (e.g., ADDE GPU OOM), record structured warning and allow ARE and MVSI findings to be exported with `PARTIAL_ANALYSIS` status.
3. **Cross-Engine Timeline Alignment:** Synchronize splice candidate timestamps (ARE) with speech turns (MVSI) and deepfake suspicion curves (ADDE) onto a unified millisecond time grid.
4. **Cross-Engine Corroboration Logic:**
   - Case A: High deepfake suspicion + spectral flux discontinuity at turn boundary $\to$ *High Confidence Spliced Voice Clone*.
   - Case B: Single detector spike + no signal discontinuity + low-SNR $\to$ *Acoustic Anomaly / Inconclusive*.
5. **Human Examiner Reviewer Workflow:** Provide review endpoints allowing certified examiners to inspect flagged intervals, annotate findings, and record formal conclusions.
6. **Archify JSON IR Serialization:** Export complete case graph into Archify-compatible intermediate representation (`archify.report.json`).
7. **Structured PDF Certificate Schedule Generation:** Compile Section 63 BSA certificate schedule PDF using Jinja2 and WeasyPrint, embedding exhibit hashes, environment details, and spectral visuals.
8. **Digital Signature Sealing:** Sign generated PDF and JSON manifest using PKCS#7 / X.509 digital certificates.
9. **Tamper-Evident Audit Logging:** Log all examiner reviews and report generations to append-only Merkle hash chain.
10. **REST API Endpoint Integration:** Implement `POST /api/v1/evidence/{id}/analyze` and `GET /api/v1/jobs/{id}/results`.

**Execution Workflow:**

```mermaid
flowchart TD
    DISPATCH["Dispatch Parallel Celery Tasks (ARE, MVSI, ADDE)"] --> WAIT["Await Task Completion or Timeout"]
    WAIT --> MERGE["Cross-Engine Timeline Alignment & Finding Merger"]
    MERGE --> REVIEW["Examiner Review Workbench (Annotations)"]
    REVIEW --> EXPORT_ARCHIFY["Generate Archify JSON IR Graph"]
    REVIEW --> EXPORT_PDF["Compile Section 65B/63 BSA Certified PDF"]
    EXPORT_PDF --> SEAL["Digital Signature & Merkle Audit Seal"]
```

**Validation Strategy:**
Execute end-to-end integration test dispatching a job on an audio file; verify that findings from all 3 engines merge cleanly into the result JSON; verify that generated PDF compiles with valid layout and correct hashes.

**Definition of Done:**
Modules `src/ps05/core/orchestrator.py` and `src/ps05/reporting/compiler.py` implemented; integration tests in `tests/integration/test_audio_orchestrator.py` pass.

**Dependencies & Risks:**
*Risk:* Long-running audio jobs timing out on CPU. *Mitigation:* Implement incremental progress heartbeats over Redis every 5 seconds.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A9-CP-01** | Multi-Engine Dispatch | Dispatch job enabling ARE, MVSI, and ADDE | All 3 engine runs recorded in database | `NOT_STARTED` | Clean parallel execution |
| **A9-CP-02** | Partial Failure Grace | Simulate artificial crash in ADDE engine | ARE and MVSI results exported with partial warning | `NOT_STARTED` | Graceful degradation preserved |
| **A9-CP-03** | Timeline Synchronization | Inspect unified timeline on spliced audio exhibit | Splice timecode aligns with deepfake spike | `NOT_STARTED` | Timecodes synchronized $\pm 50\text{ ms}$ |
| **A9-CP-04** | PDF Generation | Compile forensic report for test audio exhibit | Valid PDF generated containing Section 65B certificate | `NOT_STARTED` | PDF compiles cleanly with hash manifest |

---

### Phase AURAS-A10: End-to-End Audio Validation & Release Readiness

**Status:** `PLANNED`

**Objective:**
Execute comprehensive regression testing, benchmark the complete audio subsystem against curated test corpora, audit dependency licensing and air-gap integrity, and establish release readiness for the hackathon demonstration.

**Scope:**
- *Included:* Regression test suite, reproducibility audit, performance benchmarking, air-gap validation, documentation consistency audit.
- *Explicit Exclusions:* None (covers full audio subsystem).

**Prerequisites:**
Phase AURAS-A9 Gate passed; full audio pipeline operational end-to-end.

**Topics & Subtopics:**
1. **Curated Audio Test Corpus:** Assemble diverse evaluation set: clean voice, noisy calls, WhatsApp transcoded audio, ElevenLabs voice clones, spliced dialogues, bilingual Hinglish conversations, and authentic control audio.
2. **Reproducibility Audit:** Re-run complete forensic analysis on identical audio hashes 5 times; assert bit-for-bit identical findings, scores, and JSON manifests.
3. **End-to-End Evidence Workflow Testing:** Test complete journey from initial file intake to final signed PDF download.
4. **Latency & Throughput Benchmarking:** Profile execution speed across CPU and GPU configurations; document resource consumption.
5. **Memory Leak & Stress Testing:** Ingest 50 consecutive audio files without restarting worker processes; assert no memory accumulation in Celery workers.
6. **Air-Gap Integrity Verification:** Execute complete audio suite on network-isolated test runner with outbound connections blocked; assert zero HTTP requests.
7. **Model License & Checkpoint Audit:** Verify that all pre-trained models (Silero, PyAnnote, SpeechBrain, WavLM, RawNet2) comply with open-source licenses (MIT, Apache 2.0, BSD-3-Clause).
8. **Documentation Alignment:** Audit `README.md`, `PRD.md`, `TRD.md`, and `PHASES.md` for consistent terminology, requirement IDs, and status markers.
9. **Hackathon Demonstration Scenario Preparation:** Package representative demonstration exhibits with pre-computed forensic dossiers.
10. **Final Forensic Review:** Peer review of algorithmic explainability statements and courtroom certifiability.

**Execution Workflow:**

```mermaid
flowchart TD
    CORPUS["Curated Audio Test Corpus (200 Files)"] --> RUN_SUITE["Execute Complete Audio Test & Benchmark Suite"]
    RUN_SUITE --> REPRO["Audit Reproducibility (5 Runs per File)"]
    RUN_SUITE --> AIRGAP["Verify Air-Gap Network Isolation"]
    RUN_SUITE --> PERF["Profile Latency & VRAM Consumption"]

    REPRO & AIRGAP & PERF --> REPORT["Generate Forensic Benchmark Dossier & Sign-Off"]
```

**Validation Strategy:**
Execute `pytest tests/` covering all unit, integration, and benchmark tests; assert 100% green pass rate (exit code 0); verify zero outbound network packets via packet capture.

**Definition of Done:**
Full test suite passes with zero failures; benchmark dossier compiled; all phase checkpoints verified.

**Dependencies & Risks:**
*Risk:* Hardware differences between development and hackathon jury laptops. *Mitigation:* Pre-configure both CPU and GPU execution modes.

**Checkpoint Table:**

| Checkpoint ID | Topic / Subtopic | Verification action | Expected evidence | Status | Pass criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A10-CP-01** | Full Pipeline Pass | Run complete test suite on audio corpus | `pytest` exits with code 0 (100% passing) | `NOT_STARTED` | All tests pass |
| **A10-CP-02** | Reproducibility | Compare output hashes across 5 identical runs | 100% identical JSON outputs and scores | `NOT_STARTED` | Zero non-deterministic variance |
| **A10-CP-03** | Air-Gap Isolation | Run full suite with network adapters disabled | Suite runs completely offline without errors | `NOT_STARTED` | Zero external network calls |
| **A10-CP-04** | License Compliance | Audit all PyPI dependencies and model licenses | All licenses verified as commercial/hackathon permissive | `NOT_STARTED` | Zero GPL/proprietary license conflicts |

---

## 4. Dedicated Video Forensics Engineering Playbook (VISTA-A0 through VISTA-A13)

The Video Integrity, Synchronization & Tampering Analysis (VISTA) engineering roadmap defines fourteen sequential, research-oriented, and cryptographically grounded implementation phases. Each phase provides an exhaustive engineering specification with verifiable completion criteria and independent 5-column checkpoint tables conforming strictly to Indian evidentiary standards under Section 65B of the Indian Evidence Act (IEA) and Section 63 of the Bharatiya Sakshya Adhiniyam (BSA 2023):

---

### Phase VISTA-A0: Video Evidence Architecture Baseline & Standards Integration

**1. Phase ID & Title:** `VISTA-A0: Video Evidence Architecture Baseline & Standards Integration`
**2. Current Status:** `PLANNED`
**3. Purpose:** Establish the structural, algorithmic, defensive, and legal foundation for the VISTA subsystem. Initialize package hierarchies under `src/ps05/engines/vista/`, configure typing contracts, establish defensive PyAV/FFprobe execution harnesses, enforce memory allocation boundaries, trap malformed media bombs, and link VISTA into the shared platform discovery registry.
**4. Topics & Subtopics:**
- Directory & Module Scaffold: Sub-packages (`common`, `vre`, `afb`, `avsc`, `vdf`, `vci`, `cctv`).
- Defensive Demuxing Wrapper: `safe_demux.py` wrapping PyAV with strict 10-second I/O timeouts.
- Memory Allocation Ring Buffer: Strict cap of 64 uncompressed video frames in RAM (<= 400 MB).
- VISTA Domain Exception Hierarchy: Standardized typed error handling.
- Legal Evidentiary Invariants: Section 65B/63 BSA pre-flight rules.
**5. Exact Tasks:**
1. Create directory hierarchy under `src/ps05/engines/vista/` with `__init__.py` files and type exports.
2. Implement `BaseVideoForensicEngine` abstract base class defining `analyze()`, `health_check()`, and `model_manifest()`.
3. Build defensive media wrapper `safe_demux.py` trapping infinite atoms, corrupted headers, and recursion loops.
4. Implement ring buffer `timeline.py` constraining worker process RAM to <= 4 GB with automatic disk-backed memmap spilling.
5. Formulate VISTA error hierarchy (`VideoDemuxError`, `PTSContinuityError`, `AudioExtractionError`, `LipSyncConvergenceError`, `CCTVContextMismatchError`).
**6. Detailed Execution Workflow:**
Exhibit Path Received -> Subprocess Sandbox Initialized -> Magic Byte Magic Inspection -> Allocation Quota Checked -> Defensive Demuxer Invoked with 10s Timeout -> Memory Ring Buffer Bound -> Engine Registry Updated.
**7. Technologies, Tools & Models:**
Python 3.12, PyAV (FFmpeg 6.1.1 bindings), OpenCV Headless 4.9.0, Pydantic v2, pytest.
**8. Prerequisites & Dependencies:**
Phase 0 architectural baseline completed; system FFmpeg 6.x shared libraries available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/__init__.py`
- `src/ps05/engines/vista/common/base.py`
- `src/ps05/engines/vista/common/safe_demux.py`
- `src/ps05/engines/vista/common/timeline.py`
- `src/ps05/engines/vista/common/exceptions.py`
- `tests/unit/test_vista_scaffold.py`
**10. Failure Cases & Risks:**
- C-level segmentation faults inside Libavformat: Mitigated via isolated worker subprocesses and seccomp filtering.
- High memory pressure during frame decoding: Mitigated via hard ring-buffer cap of 64 frames.
**11. Security Considerations:**
Sandboxed worker execution with unprivileged Linux user (`uid 10001`); no root permissions; read-only mounts for source exhibits.
**12. Acceptance Criteria:**
- 100% clean package imports without circular dependency warnings.
- Defensive demuxer terminates hung or recursive container inputs within 10 seconds.
- Memory ring buffer never exceeds 500 MB resident memory under 1,000-frame sequential decode.
**13. Definition of Done (DoD):**
Scaffold committed, unit test suite passing with 100% exit code 0, typing verified via `mypy --strict`.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-00-01** | Package Architecture & Module Imports | Clean import of all 7 VISTA sub-packages in virtualenv | `PASS` | `tests/unit/test_vista_scaffold.py::test_all_seven_subpackages_import_cleanly` exit 0 (2026-11-10) |
| **VISTA-CP-00-02** | Defensive Demuxer & Resource Limits | Ingestion of malformed video bomb triggers `VideoDemuxError` within 10s | `PASS` | `safe_demux` quarantines unknown signatures & byte-cap breaches in <10s; `test_safe_demux_injects_fake_factory_malformed_open` asserts elapsed <10.0s, exit 0 |
| **VISTA-CP-00-03** | Memory Ring Buffer Cap | 1,000 decoded frames processed; max RAM <= 500 MB | `PASS` | `test_ring_buffer_bounds_ram_payloads_over_1000_frames`: resident payloads capped at 64, spill store byte-stable, exit 0 |
| **VISTA-CP-00-04** | Base Engine Contract & Strict Typing | `mypy --strict` passes across all common VISTA interfaces | `PASS` | `mypy --strict ps05/engines/vista/common/*.py`: 0 errors in the A0 module files (exceptions/base/safe_demux/timeline + __init__), exit 0 |

---

### Phase VISTA-A1: Video Evidence Contracts, Ingestion & Cryptographic Foundation (CEIPL)

**1. Phase ID & Title:** `VISTA-A1: Video Evidence Contracts, Ingestion & Cryptographic Foundation (CEIPL)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement pre-decode dual-hashing, immutable WORM storage ingestion, RFC 8785 canonical manifests, Ed25519 digital signatures, RFC 3161 TSA timestamps, and Merkle audit logging for video exhibits, guaranteeing uncompromised judicial chain of custody under Section 65B/63 BSA.
**4. Topics & Subtopics:**
- Pre-Decode Dual Hashing: Streaming SHA-256 and SHA3-512 calculation prior to parsing.
- WORM Vault Persistence: POSIX `0400` read-only filesystem permissions and S3 Object Lock.
- Ingestion Record Binding: 11-field metadata schema stored immutably.
- RFC 8785 Canonical JSON Serialization (JCS): Deterministic manifest representation.
- Merkle Custody Log: SHA-256 append-only transaction tree.
**5. Exact Tasks:**
1. Implement streaming dual hasher in `src/ps05/core/crypto/direct_hasher.py` handling chunked 64KB reads.
2. Build storage manager enforcing POSIX `0400` permissions and S3 Compliance Mode retention.
3. Define `VideoEvidenceRecord` Pydantic v2 schema capturing all 11 required custody parameters.
4. Implement RFC 8785 canonical manifest serializer and Ed25519 signature generator.
5. Create Merkle tree audit append handler logging ingestion events with cryptographic inclusion proofs.
**6. Detailed Execution Workflow:**
Seized File Streamed -> Parallel SHA-256/SHA3-512 Accumulation -> WORM Storage Write -> POSIX 0400 Permission Lock -> Canonical JSON Manifest Built -> Ed25519 Signed -> Merkle Audit Log Appended -> Evidence Record Committed to PostgreSQL.
**7. Technologies, Tools & Models:**
Python standard library `hashlib`, `cryptography` (Ed25519), `canonicaljson`, AWS S3 Object Lock API, PostgreSQL.
**8. Prerequisites & Dependencies:**
Phase VISTA-A0 Gate passed; CEIPL cryptographic core modules operational.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/api/v1/evidence.py` (video upload endpoints)
- `src/ps05/core/crypto/direct_hasher.py`
- `src/ps05/core/storage.py` (WORM POSIX 0400 manager)
- `src/ps05/core/crypto/canonical.py` (RFC 8785 serializer)
- `tests/integration/test_vista_ingestion.py`
**10. Failure Cases & Risks:**
- Hash mismatch against seizure memo: Halts ingestion immediately; logs `HASH_MISMATCH` failure code; generates quarantine alert.
- Unauthorized write attempt on vault file: OS traps write with `PermissionError` [Errno 13].
**11. Security Considerations:**
Private signing keys loaded strictly from KMS/HSM; zero plaintext key storage; original bytes immutable.
**12. Acceptance Criteria:**
- Computed raw hashes match OS `sha256sum` bit-for-bit on 5GB test video.
- Ingested files cannot be modified or deleted even by the platform worker process.
- Canonical JSON manifests produce identical SHA-256 digests regardless of key ordering.
**13. Definition of Done (DoD):**
Ingestion endpoints operational, dual hashing verified against test vectors, Merkle proof generator functional.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-01-01** | Original-File Hash & Retrieval Verification | Streamed dual hash matches bit-for-bit with reference seizure digest | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-01-02** | Derived-Artifact Hash & Parent Mapping | DAG records child artifact SHA-256 and parent UUID correctly | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-01-03** | Broken Signature & Hash Mismatch Detection | Bit-flipped exhibit raises `HASH_MISMATCH` and halts ingestion | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-01-04** | Custody-Chain Integrity & Merkle Proofs | Merkle tree audit log returns valid inclusion proof for intake event | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A2: Video Intake, Container Metadata & Safe Parsing (VRE Baseline)

**1. Phase ID & Title:** `VISTA-A2: Video Intake, Container Metadata & Safe Parsing (VRE Baseline)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Build the baseline Video Reverse Engineering (VRE) capabilities: container atom inspection (MP4/MKV/AVI/TS/DAV), `moov` atom placement audit, Presentation Timestamp (PTS/DTS) continuity regression, instantaneous FPS jitter calculation, and duplicate/frozen frame span detection.
**4. Topics & Subtopics:**
- Container & Codec Introspection: Stream descriptors, codecs (H.264, H.265, AV1, VP9), profiles, pixel formats.
- ISO Base Media Box Inspection: Relative position of `moov` vs `mdat` (`moov` at end vs `faststart`).
- PTS/DTS Cadence Regression: Packet timestamp extraction and non-monotonic reversal detection.
- VFR Jitter & FPS Modeling: Instantaneous frame rate variance and VFR vs CFR classification.
- Duplicate & Frozen Frame Localization: Consecutive identical frame spans during non-silent audio.
**5. Exact Tasks:**
1. Implement PyAV container parser in `src/ps05/engines/vista/vre/bitstream.py` extracting track timebases and codec parameters.
2. Build MP4 box inspector verifying `ftyp`, `moov`, `mvhd`, `tkhd`, and `stts` consistency.
3. Implement `cadence.py` computing inter-packet timestamp differences $\Delta PTS_k = PTS_k - PTS_{k-1}$.
4. Build variable frame rate detector calculating instantaneous FPS variance $\sigma^2_{\text{vfr}}$.
5. Develop frozen frame detector flagging identical raster spans ($SSIM > 0.998$) exceeding 1.0 second.
**6. Detailed Execution Workflow:**
Raw Exhibit Demuxed -> Box Offsets Scanned -> Stream Descriptors Extracted -> Packet Timestamps Logged -> PTS Continuity Regressed -> VFR Variance Computed -> Frozen Spans Segmented -> `VRERunResult` Emitted.
**7. Technologies, Tools & Models:**
PyAV 11.x, FFprobe 6.1.1, MediaInfo, NumPy, SciPy.
**8. Prerequisites & Dependencies:**
Phase VISTA-A1 Gate passed; video exhibit registered in WORM storage.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/bitstream.py`
- `src/ps05/engines/vista/vre/cadence.py`
- `src/ps05/engines/vista/vre/schemas.py`
- `tests/unit/test_vre_bitstream.py`
**10. Failure Cases & Risks:**
- Non-monotonic PTS cadences: Flagged as `PTSContinuityError` indicating excised frames or packet tampering.
- Container truncation: Trapped gracefully, reporting last valid PTS and unreadable trailing bytes.
**11. Security Considerations:**
Demuxing executes with isolated PyAV context; zero unsafe C-level buffer pointers exposed.
**12. Acceptance Criteria:**
- Correctly identifies `moov` placement (`AT_END_NATIVE` vs `BEGINNING_FASTSTART`) across 100 test clips.
- Traps non-monotonic PTS reversals with exact frame number localization.
- Accurately classifies CFR vs VFR streams with mathematical variance thresholding.
**13. Definition of Done (DoD):**
Bitstream and cadence modules implemented, test vectors passing, VRE baseline report schema validated.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-02-01** | FFprobe & Container Atom Analysis | Full extraction of codec profiles, timebases, and box offsets | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-02-02** | Malformed Media & Truncation Handling | Corrupted container header trapped cleanly without worker crash | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-02-03** | VFR Cadence & Time-Base Handling | Correct distinction between CFR broadcast and VFR mobile footage | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-02-04** | Frozen Frame Span Detection | 5-second synthetic freeze localized to exact millisecond bounds | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A3: Timestamp-Aware Video Reverse Engineering (VRE Advanced)

**1. Phase ID & Title:** `VISTA-A3: Timestamp-Aware Video Reverse Engineering (VRE Advanced)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement advanced VRE capabilities: content-aware adaptive scene transition detection, macroblock quantization parameter (QP) distribution auditing, double-compression ghost artifact detection, ExifTool metadata auditing, and optical-flow temporal continuity analysis.
**4. Topics & Subtopics:**
- Adaptive Scene Boundary Detection: PySceneDetect adaptive thresholding isolating cuts vs splices.
- Macroblock QP Distribution Parsing: Extracting macroblock-level quantization matrices from H.264/H.265 bitstreams.
- Double-Compression / Re-Encoding Clues: Periodic quantization error peaks indicating prior encoding passes.
- Deep Metadata Audit: ExifTool and MediaInfo tag verification (software strings, encoder signatures).
- AI Flow Interpolation Detection: Flagging non-linear optical flow vectors indicative of generative frame interpolation.
**5. Exact Tasks:**
1. Implement `scene_cuts.py` utilizing PySceneDetect adaptive content detector to catalog scene boundaries.
2. Build macroblock QP extractor in `reencode.py` analyzing spatial variance of compression across macroblocks.
3. Develop double-compression detector computing DCT coefficient histograms and periodicity metrics.
4. Implement ExifTool forensic parser extracting camera serials, firmware versions, and desktop editor signatures.
5. Build optical flow continuity checker comparing observed inter-frame motion vectors against natural physical dynamics.
**6. Detailed Execution Workflow:**
Demuxed Packets -> Scene Cuts Isolated -> Macroblock QPs Decoded -> Double Compression Evaluated -> ExifTool Audit Executed -> Optical Flow Field Computed -> Splicing/Re-encoding Findings Emitted.
**7. Technologies, Tools & Models:**
PySceneDetect 0.6.x, ExifTool 12.76, MediaInfo, PyAV bitstream parser, OpenCV Farneback Optical Flow.
**8. Prerequisites & Dependencies:**
Phase VISTA-A2 Gate passed; container bitstream parsed and PTS verified.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/scene_cuts.py`
- `src/ps05/engines/vista/vre/reencode.py`
- `src/ps05/engines/vista/vre/metadata.py`
- `tests/unit/test_vre_advanced.py`
**10. Failure Cases & Risks:**
- False-positive scene cuts caused by strobe lighting or flashlight sweeps: Mitigated via adaptive luminance thresholding.
- Stripped metadata on exported web videos: Mitigated by falling back to bitstream QP analysis without blocking.
**11. Security Considerations:**
ExifTool executed via isolated subprocess with strict argument validation preventing command injection.
**12. Acceptance Criteria:**
- Scene cut detection recall >= 95% on benchmark videos with exact PTS boundary logging.
- Detects re-encoded video clips with macroblock QP variance divergence (> 2.5 sigma).
- Identifies editing software signatures in container metadata tags.
**13. Definition of Done (DoD):**
Advanced VRE modules operational, unit tests passing with synthetic re-encoded fixtures, DAG artifacts registered.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-03-01** | Adaptive Scene Cut Localization | Cuts localized to exact PTS frame indices without false strobe alerts | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-03-02** | Macroblock QP Variance & Re-encoding | Re-encoded video splice exhibits measurable QP variance discontinuity | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-03-03** | ExifTool Deep Metadata Audit | Extraction of camera serial numbers and desktop editor tags | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-03-04** | Double Compression Artifact Detection | Periodic DCT histogram peaks detected on re-compressed MP4s | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A4: Audio Extraction, DAG Lineage & AURAS Subsystem Bridge (AFB)

**1. Phase ID & Title:** `VISTA-A4: Audio Extraction, DAG Lineage & AURAS Subsystem Bridge (AFB)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the Audio Forensic Bridge (AFB): extract audio streams losslessly using stream-copy (`-c:a copy`), normalize a standardized 16kHz mono Float32 analysis derivative, register cryptographic DAG parent-child lineage, dispatch asynchronous analysis to AURAS (ARE, MVSI, ADDE), and handle multi-speaker speech separation.
**4. Topics & Subtopics:**
- Lossless Audio Stream-Copy: Demuxing raw audio bitstreams without re-encoding.
- Standardized Audio Normalization: Resampling to 16 kHz Mono Float32 normalized to -23 LUFS.
- Cryptographic DAG Binding: Binding derived audio SHA-256 to parent video exhibit UUID.
- Asynchronous AURAS Dispatch: Celery task dispatch to AURAS worker queues.
- Overlapped Speech Separation: Invoking SpeechBrain SepFormer to disentangle concurrent speakers.
**5. Exact Tasks:**
1. Implement `extractor.py` using FFmpeg stream-copy (`-c:a copy`) to produce pristine audio bitstreams.
2. Build `resampler.py` generating standardized 16kHz mono WAV derivatives for acoustic model inference.
3. Implement `lineage.py` registering extracted audio artifacts in CEIPL DAG with complete transformation metadata.
4. Build `auras_client.py` dispatching jobs to Celery queue `video_audio_forensics` and polling for results.
5. Implement `separation.py` integrating SpeechBrain SepFormer for multi-talker separation on overlapped segments.
**6. Detailed Execution Workflow:**
Video Exhibit -> Lossless Audio Bitstream Extracted -> SHA-256 Computed -> 16kHz WAV Generated -> DAG Nodes Registered -> Celery Job Dispatched to AURAS -> AURAS Findings Awaited -> Audio Timeline Mapped to Video Timebase.
**7. Technologies, Tools & Models:**
FFmpeg 6.x (`libswresample`), SoX, SpeechBrain SepFormer, Celery, Redis, PyTorch.
**8. Prerequisites & Dependencies:**
Phase VISTA-A1 Gate passed; AURAS subsystem operational and reachable via Celery broker.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/afb/extractor.py`
- `src/ps05/engines/vista/afb/resampler.py`
- `src/ps05/engines/vista/afb/lineage.py`
- `src/ps05/engines/vista/afb/auras_client.py`
- `src/ps05/engines/vista/afb/separation.py`
- `tests/integration/test_afb_pipeline.py`
**10. Failure Cases & Risks:**
- Video without audio stream: Trapped gracefully, emitting `AUDIO_STREAM_ABSENT` without halting VISTA visual engines.
- AURAS worker timeout: Trapped with Celery retry policy; falls back to local baseline audio metadata extraction.
**11. Security Considerations:**
Audio derivatives stored in read-only WORM partition; isolated Celery worker execution.
**12. Acceptance Criteria:**
- Extracted audio bitstream matches container audio channel bit-for-bit (`cmp -l`).
- DAG manifest accurately links derived audio SHA-256 to parent video exhibit.
- Asynchronous dispatch returns complete AURAS findings (splicing, diarization, deepfakes).
**13. Definition of Done (DoD):**
AFB extraction pipeline complete, AURAS bridge operational, end-to-end integration test passing.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-04-01** | Audio Stream Extraction & Source Mapping | Stream-copy bitstream matches container audio track bit-for-bit | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-04-02** | Derived Audio DAG Lineage & Hashing | Derived WAV SHA-256 registered as child of video exhibit UUID | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-04-03** | Asynchronous AURAS Integration | Successful retrieval of ARE, MVSI, and ADDE findings via Celery | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-04-04** | Multi-Speaker Speech Separation | SepFormer separates overlapped speech into 2 isolated tracks | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A5: Audio-Visual Synchronization & Multi-Face Lip-Sync (AVSC)

**1. Phase ID & Title:** `VISTA-A5: Audio-Visual Synchronization & Multi-Face Lip-Sync (AVSC)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Build the Audio-Visual Synchronization & Correspondence Engine (AVSC): measure container AV global offset, perform surveillance-grade face detection (RetinaFace/SCRFD), maintain inter-frame face trajectories (ByteTrack), extract normalized mouth crops, execute SyncNet lip-sync cross-correlation, disambiguate multi-face speakers, and correlate acoustic events with visual phenomena.
**4. Topics & Subtopics:**
- Container AV Alignment: Extracting stream start offsets and duration differences.
- Surveillance Face Detection: RetinaFace / SCRFD high-recall face localization.
- Trajectory Association: ByteTrack multi-object tracking associating face tracklets across frames.
- Canonical Mouth ROI Normalization: Standardized 112x112 greyscale lip sequence extraction.
- SyncNet Lip-Sync Cross-Correlation: Computing embedding distance curve $D(\Delta)$ and sync score $S_{\text{sync}}$.
- Multi-Face Speaker Disambiguation: Attributing dialogue to the active talker while classifying bystanders as silent.
- Acoustic-to-Visual Event Matching: Correlating transient sounds (gunshots, explosions) with visible phenomena (flashes, falls).
**5. Exact Tasks:**
1. Implement container offset alignment in `src/ps05/engines/vista/avsc/alignment.py`.
2. Integrate RetinaFace and ByteTrack in `face_track.py` maintaining consistent face trajectory IDs.
3. Build mouth crop extractor `mouth_roi.py` producing normalized $112 \imes 112$ tensors aligned via landmark homography.
4. Implement SyncNet evaluation harness in `syncnet.py` computing offset distance curves and confidence scores.
5. Build multi-speaker disambiguation logic in `multi_face.py` separating active speakers from bystanders.
6. Implement cross-modal event matcher in `event_corr.py` verifying light-travel-time physics constraints.
**6. Detailed Execution Workflow:**
AV Offset Checked -> Faces Detected & Tracked -> Mouth ROIs Extracted -> Audio MFCCs Computed -> SyncNet Cross-Correlation Evaluated -> Speaker Disambiguated -> Cross-Modal Acoustic Events Matched -> `AVSCSyncResult` Emitted.
**7. Technologies, Tools & Models:**
RetinaFace / SCRFD (InsightFace), ByteTrack, SyncNet (PyTorch), OpenCV, Librosa, YAMNet / AST.
**8. Prerequisites & Dependencies:**
Phase VISTA-A3 and VISTA-A4 Gates passed; decoded frames and 16kHz audio available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/avsc/alignment.py`
- `src/ps05/engines/vista/avsc/face_track.py`
- `src/ps05/engines/vista/avsc/mouth_roi.py`
- `src/ps05/engines/vista/avsc/syncnet.py`
- `src/ps05/engines/vista/avsc/multi_face.py`
- `src/ps05/engines/vista/avsc/event_corr.py`
- `tests/benchmarks/test_avsc_syncnet.py`
**10. Failure Cases & Risks:**
- Distant or obscured faces: Classified as `FACE_RESOLUTION_TOO_LOW` without forcing a false desync alert.
- Legitimate movie dubbing: Classified as `EXPLAINABLE_POST_PRODUCTION_DUBBING` when face is unaltered.
**11. Security Considerations:**
Biometric face feature vectors are strictly ephemeral; zero 1:N biometric gallery searching; privacy-preserving crops.
**12. Acceptance Criteria:**
- Optimal offset identification accuracy >= 95% on LRS2/LRS3 benchmark clips (+/- 10 frame shifts).
- Accurately classifies passive bystanders as `BYSTANDER_SILENT` ($S_{\text{sync}} < 2.5$).
- Traps temporal physical violations where gunshot sound precedes visible muzzle flash by > 50 ms.
**13. Definition of Done (DoD):**
AVSC pipeline fully operational, SyncNet benchmarks passing, multi-face disambiguation unit tests passing.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-05-01** | Container AV Offset Calculation | Detection of global stream start time offset within 1 ms | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-05-02** | Lip-Sync Cross-Correlation & SyncNet | Artificially shifted audio (+5 frames) correctly localized | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-05-03** | Multi-Face Speaker Disambiguation | Correct speech attribution to active speaker vs silent bystander | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-05-04** | Sound-to-Visual Event Physics Alignment | Gunshot audio preceding muzzle flash flagged as splice anomaly | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A6: Video Content & Scene Intelligence Engine (VCI)

**1. Phase ID & Title:** `VISTA-A6: Video Content & Scene Intelligence Engine (VCI)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Build the comprehensive Video Content & Scene Intelligence Engine (VCI): classify video recordings into a hierarchical 15-category source taxonomy, perform time-segmented multi-label scene and environmental classification, execute generalised object detection and per-class physical evidence inventory, perform fine-grained vehicle classification and visible colour attribute extraction, implement a separately versioned ALPR/ANPR pipeline with perspective rectification, character-level OCR, and jurisdiction-specific format validation (Indian HSRP / MoRTH), detect mobile phones and electronic devices, execute potentially hazardous object candidate triage and examiner alerting with strict legal neutrality, maintain temporal object tracking with rigorous separation of four counting metrics, localize actions and anomalies (VideoMAE), extract burned-in OSD clock timestamps (PaddleOCR / Tesseract), generate structured chronological video summaries, and build evidence-indexed visual search and Case RAG integration contracts.
**4. Topics & Subtopics:**
- 15-Category Video Source Taxonomy: CCTV infrastructure, body-worn, dashcam, drone aerial, mobile handheld, screen recording, broadcast, etc.
- Multi-Label Scene & Environmental Context: Rural roads/village, urban streets/commercial, highways/junctions/parking, educational/laboratories/libraries, residential interiors, workplace/industrial, outdoor grounds/plazas, unknown/mixed environments; dynamic temporal segmentation without forcing a single global scene label.
- Generalised Object Detection & Per-Class Physical Inventory: YOLOv8x / YOLOv10 and RT-DETR across configurable forensic taxonomies (person, vehicle, bag, phone, laptop, document, furniture, tool, container); Grounding DINO / OWLv2 open-vocabulary candidate expansion; strict non-hallucination policy emitting `UNKNOWN_OBJECT_CANDIDATE`.
- Fine-Grained Vehicle Classification & Visible Colour Attribution: Motorcycles/scooters, bicycles, three-wheelers/auto-rickshaws, cars/SUVs, buses, trucks/vans, other supported vehicles; CIE $L^*a^*b^*$ and HSV colour palette extraction with Gray-World/White-Patch Retinex illumination normalization; strict make/model abstention (`MAKE_MODEL_UNVERIFIED`).
- Separately Versioned ALPR Pipeline & Format Validation: YOLO-Plate localisation, STN homography rectification, CLAHE enhancement, dual PP-OCRv4 / CRNN character recognition, per-character confidence vectors, Indian HSRP regex (`^[A-Z]{2}[0-9]{2}[A-Z]{1,3}[0-9]{4}$`), Bharat series (`^[0-9]{2}BH[0-9]{4}[A-Z]{1,2}$`), strict non-hallucination invariant (missing characters as `?` or `_`), unreadable/obscured plate classification (`UNREADABLE_PLATE_CANDIDATE`).
- Mobile Phone & Electronic Device Detection: Handheld smartphones, feature phones, tablets, laptops, two-way radios; hand/wrist keypoint proximity association; interaction states (`HELD_TO_EAR`, `HOLDING_HAND`, `TABLE_REST`, `TYPING_INTERACTION`).
- Potentially Hazardous Object Candidate Triage & Examiner Alerting: Firearms, knives/blades, sharp objects, suspicious containers; mandatory legal disclaimer; examiner review state workflow (`PENDING_EXAMINER_REVIEW`, `VERIFIED_AS_HAZARD`, `DISMISSED_FALSE_POSITIVE`).
- Distinct Entity Tracking & Invariant Metric Counting: ByteTrack / BoT-SORT; rigorous separation of four metrics: per-frame detections $N_{\text{frame}}(t)$, video tracklets $T_{\text{tracklet}}$, estimated unique entities $\hat{U}_{\text{video}} \pm \sigma$, and cross-camera candidate associations $C_{\text{cross-camera}}$.
- Spatio-Temporal Action Understanding: VideoMAE / SlowFast physical altercation, slip/fall, vehicle crash, loitering.
- OSD Clock & Channel OCR: PaddleOCR v4 and Tesseract 5; strictly decoupled from vehicle license plate OCR.
- Temporal Scene Description & Structured Video Summarisation: Deterministic chronological narrative synthesis, verifiable evidence anchors.
- Evidence-Indexed Visual Search & Case RAG Integration: 768-dim SigLIP vision-language embeddings, BM25 metadata inversion, read-only WORM query contract.
**5. Exact Tasks:**
1. Implement 15-category source taxonomy classifier in `src/ps05/engines/vista/vci/taxonomy.py`.
2. Implement time-segmented multi-label scene and environmental classifier in `scene_context.py`.
3. Build keyframe object detector in `detector.py` executing YOLOv8x/v10 and RT-DETR.
4. Integrate SAM 2 instance segmentation in `segmentor.py` for interactive evidence contour mask extraction.
5. Implement physical evidence inventory in `object_inventory.py` with bounded taxonomies and `UNKNOWN_OBJECT_CANDIDATE` abstention.
6. Build fine-grained vehicle attribute and visible colour extractor in `vehicle_attributes.py` with Retinex colour normalization.
7. Implement separately versioned ALPR pipeline in `alpr.py` with STN homography, Indian HSRP regex validation, and zero character hallucination.
8. Build mobile phone and electronic device detector in `device_detect.py` with hand-proximity association.
9. Implement hazardous object candidate detector and examiner alert dispatcher in `hazard_triage.py`.
10. Implement multi-object tracker in `tracker.py` and distinct unique person counting in `people_count.py` enforcing the 4-metric counting invariants.
11. Build action and anomaly localization module in `actions.py` utilizing VideoMAE.
12. Implement OSD OCR clock and channel extractor in `ocr_overlay.py` with datetime whitelist regex.
13. Build structured video summariser in `summariser.py` generating chronological evidence timelines.
14. Implement multimodal visual search indexer and Case RAG integration in `search_rag.py`.
**6. Detailed Execution Workflow:**
Raster Frames Ingested -> Source Taxonomy & Temporal Scene Segmentation -> Multi-Label Environment Classification -> Keyframe Object & Vehicle Detection -> Fine-Grained Vehicle Attributes & CIELAB Colour Normalization -> Independent ALPR Localisation, STN Rectification & HSRP Validation -> Electronic Device Proximity Analysis -> Hazard Candidate Triage & Examiner Alert Dispatch -> ByteTrack Trajectory Association & Unique Entity Estimation -> VideoMAE Action Localization -> OSD Clock Extraction -> Structured Chronological Summarisation -> SigLIP Embedding Generation & Case RAG Indexing -> Unified JSON Report & CEIPL Lineage DAG Binding.
**7. Technologies, Tools & Models:**
YOLOv8x / YOLOv10 (Ultralytics), SAM 2 (Meta AI), ByteTrack / BoT-SORT, SigLIP ViT-SO400M (HuggingFace), Places365 ViT, Grounding DINO / OWLv2, STN Homography Rectifier, PP-OCRv4 (PaddlePaddle), Tesseract 5, VideoMAE (HuggingFace), Qdrant / FAISS, Pydantic v2, Python 3.12.
**8. Prerequisites & Dependencies:**
Phase VISTA-A2 Gate passed; decoded raster frames available in memory buffer.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vci/taxonomy.py`
- `src/ps05/engines/vista/vci/scene_context.py`
- `src/ps05/engines/vista/vci/detector.py`
- `src/ps05/engines/vista/vci/segmentor.py`
- `src/ps05/engines/vista/vci/object_inventory.py`
- `src/ps05/engines/vista/vci/vehicle_attributes.py`
- `src/ps05/engines/vista/vci/alpr.py`
- `src/ps05/engines/vista/vci/device_detect.py`
- `src/ps05/engines/vista/vci/hazard_triage.py`
- `src/ps05/engines/vista/vci/tracker.py`
- `src/ps05/engines/vista/vci/people_count.py`
- `src/ps05/engines/vista/vci/actions.py`
- `src/ps05/engines/vista/vci/ocr_overlay.py`
- `src/ps05/engines/vista/vci/summariser.py`
- `src/ps05/engines/vista/vci/search_rag.py`
- `src/ps05/engines/vista/vci/schemas.py`
- `tests/unit/test_vci_pipeline.py`
- `tests/unit/test_vci_alpr.py`
- `tests/unit/test_vci_vehicle_attributes.py`
- `tests/unit/test_vci_scene_context.py`
- `tests/unit/test_vci_hazard_triage.py`
**10. Failure Cases & Risks:**
- Distant small objects ($< 16\text{ px}$): Mitigated by reporting resolution quality score and setting `LOW_RESOLUTION_SMALL_OBJECT` advisory.
- Prolonged occlusions: Mitigated by tracklet splitting and logging fragmentation metrics rather than false trajectory merges.
- Monochrome IR lighting: Mitigated by abstaining from colour guessing with `COLOR_INDETERMINATE_IR_LIGHTING`.
- Dirty/obscured license plates: Mitigated by classifying as `UNREADABLE_PLATE_CANDIDATE` and marking unreadable character positions as `?` without guessing.
- Ambiguous weapons / everyday tools: Mitigated by mandatory `CANDIDATE_HAZARDOUS_OBJECT_ALERT` labeling and examiner review workflow.
**11. Security & Forensic Neutrality Considerations:**
Zero face biometric indexing; read-only WORM integrity guaranteed; derived crops hashed via SHA-256 into CEIPL Merkle DAG; mandatory legal disclaimers on candidate hazard alerts prohibiting assertions of guilt or intent.
**12. Acceptance Criteria:**
- Correctly classifies surveillance footage into `CCTV_SURVEILLANCE` taxonomy category.
- Multi-label scene classifier baseline established on representative forensic dataset; abstains on ambiguous views with `UNKNOWN_ENVIRONMENT`.
- Object inventory detects physical items with baseline mAP; outputs `UNKNOWN_OBJECT_CANDIDATE` for ungrounded items.
- Vehicle attribute extractor classifies fine-grained vehicle types and visible colours under daylight, night, and IR; enforces `MAKE_MODEL_UNVERIFIED`.
- Separately versioned ALPR pipeline parses full/partial plates with 0% character hallucination on partial/obscured characters; validates Indian HSRP syntax; abstains on unreadable plates.
- Electronic device detector identifies phones and laptops with small-object recall baseline.
- Hazard candidate triage alerts emitted with SHA-256 crop hashes, model metadata, and `PENDING_EXAMINER_REVIEW` state without intent language.
- Multi-object tracker bounds ID switches; tracklet counts strictly distinguished from real-world unique headcounts.
- Video summariser compiles factual chronological timeline without speculative narrative.
- Visual search retrieves timestamped frame events in $< 1\text{ s}$ with 100% verified parent-frame cryptographic lineage.
**13. Definition of Done (DoD):**
All 16 VCI modules implemented, Pydantic schemas validated, unit test suite passing, and CEIPL lineage integration verified.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-06-01** | Hierarchical Source Taxonomy Classification | Footage correctly classified into 15-category taxonomy | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-02** | Unique Person Trajectory Counting & Distinct Occupancy | Distinguishes 5 unique persons crossing frame from 20 re-entries | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-03** | SAM 2 Object Segmentation Tracking | Precise mask propagation across 300-frame video sequence | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-04** | OSD Timestamp & Channel OCR Extraction | PaddleOCR extracts date/time overlay matching ground truth | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-05** | Hierarchical Multi-Label Scene Classification | Correct multi-label tagging across time-segmented environment intervals | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-06** | Generalised Object Detection & Evidence Inventory | Detection and cataloging of forensic objects; UNKNOWN abstention | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-07** | Fine-Grained Vehicle & Visible Colour Attribution | Accurate categorization of 7 vehicle classes; Retinex colour palette | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-08** | Separately Versioned ALPR & HSRP Syntax Validation | Plate OCR with 0% hallucination; Indian HSRP regex verification | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-09** | Mobile Phone & Electronic Device Detection | Phone/device localization with hand/wrist proximity association | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-10** | Hazardous Object Candidate Triage & Examiner Alerting | Candidate weapon alert with SHA-256 crop and review workflow | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-11** | Temporal Object Tracking & Re-Appearance Analysis | Trajectory persistence across occlusions; 4-metric separation | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-12** | Structured Video Summarisation & Event Chronology | Factual chronological narrative with clickable timestamp anchors | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-13** | Evidence-Indexed Visual Search & Case RAG Integration | Sub-second visual query retrieval with parent-frame SHA-256 DAG | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-06-14** | Unified Video Evidence Inventory Schema & CEIPL Sealing | `VCIUnifiedInventoryReport` validates against Pydantic schema | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A7: CCTV Source Discovery, Auto-Metadata & Adaptive Questionnaire (CCTV Baseline)

**1. Phase ID & Title:** `VISTA-A7: CCTV Source Discovery, Auto-Metadata & Adaptive Questionnaire (CCTV Baseline)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the Dedicated CCTV Forensic Profile baseline: execute multi-signal automated triage scoring, perform pre-questioning metadata extraction, populate the versioned `CCTVContext` record, formulate targeted adaptive questions (Questions A–E), enforce the non-blocking continuation invariant under missing context, and tag user claims strictly as `USER_REPORTED`.
**4. Topics & Subtopics:**
- Multi-Signal CCTV Triage Scoring: Evaluating OSD clock, fixed angle, IR transitions, low framerate, container tags.
- Pre-Questioning Metadata Extraction: Automatically discovering camera channels, DVR make/model, and timebase.
- Versioned `CCTVContext` Schema: Implementing `schema_version: "1.0.0"` with strict status-typed values.
- Adaptive Questionnaire Formulator: Presenting Questions A–E with pre-extracted clues to investigator.
- Missing-Context Continuation Invariant: Guaranteeing pipeline never halts if investigator skips questions.
- Evidentiary Provenance Tagging: Enforcing strict distinction between machine observations and user claims.
**5. Exact Tasks:**
1. Implement triage scoring matrix in `src/ps05/engines/vista/cctv/triage.py` outputting 5 provisional source classes.
2. Build pre-questioning extractor in `auto_meta.py` parsing container handler names and OSD OCR strings.
3. Implement `CCTVContext` data model in `context.py` conforming to the versioned schema specification.
4. Build adaptive questionnaire generator in `adaptive_q.py` formulating targeted Questions A–E.
5. Implement questionnaire response handler tagging user inputs strictly as `USER_REPORTED` and widening uncertainty on skips.
**6. Detailed Execution Workflow:**
Exhibit Ingested -> Pre-Questioning Extraction -> Triage Score Computed -> CCTVContext Populated -> Missing Context Evaluated -> Questions A-E Generated -> User Submits or Skips -> Non-Blocking Continuation Enforced -> Downstream Engines Dispatched.
**7. Technologies, Tools & Models:**
Pydantic v2, PyAV, PaddleOCR, ExifTool, FastAPI.
**8. Prerequisites & Dependencies:**
Phase VISTA-A2 and VISTA-A6 Gates passed; container metadata and OCR extraction available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/cctv/triage.py`
- `src/ps05/engines/vista/cctv/auto_meta.py`
- `src/ps05/engines/vista/cctv/context.py`
- `src/ps05/engines/vista/cctv/adaptive_q.py`
- `tests/unit/test_cctv_triage.py`
**10. Failure Cases & Risks:**
- User skips all questionnaire prompts: Pipeline continues smoothly under `user_context_status: NOT_PROVIDED`; downstream algorithms expand confidence intervals.
- Conflicting user claims: Tagged as `CONFLICTING` without overwriting machine-extracted bitstream observations.
**11. Security Considerations:**
Questionnaire responses stored immutably in Merkle audit log; never request DVR device administrative passwords.
**12. Acceptance Criteria:**
- Correctly assigns provisional source classification (`LIKELY_CCTV_FOOTAGE` vs `GENERAL_VIDEO`).
- Pre-extracts camera channel and DVR manufacturer before prompting examiner.
- Pipeline executes successfully to completion even when zero questions are answered by the user.
**13. Definition of Done (DoD):**
CCTV triage operational, context schema implemented, adaptive questionnaire tested with simulated user responses.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-07-01** | CCTV Automated Triage Scoring | Correct source classification score computed across 20 test clips | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-07-02** | Pre-Questioning Metadata Extraction | Camera channel and OSD clock discovered prior to user prompt | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-07-03** | User-Reported vs Verified Provenance | User answers tagged strictly as `USER_REPORTED`; machine data preserved | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-07-04** | Missing-Context Continuation Invariant | Pipeline completes full execution when questionnaire is 100% skipped | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A8: CCTV Timeline Integrity, Clock Drift & Native Export Verification (CCTV Advanced)

**1. Phase ID & Title:** `VISTA-A8: CCTV Timeline Integrity, Clock Drift & Native Export Verification (CCTV Advanced)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement advanced CCTV forensics: model OSD clock continuity and drift regression $\delta(t)$, detect temporal frame excisions and clock freezes, verify native DVR/NVR proprietary exports (`.dav`, `.sec`), validate ONVIF Export File Format and Media Signing digital seals, and corroborate multi-camera multi-channel timelines.
**4. Topics & Subtopics:**
- OSD Clock Continuity Regression: Regressing OCR timestamp against presentation timestamp $\delta(t) = t_{\text{ocr}} - t_{\text{pts}}$.
- Clock Jumps & Non-Monotonic Reversals: Trapping time jumps indicating deleted surveillance footage.
- Native DVR/NVR Bitstream Verification: Parsing proprietary Dahua DAV and Hikvision packet headers.
- ONVIF Media Signing Seal Verification: Validating X.509 certificate chains, XML signatures, and NAL unit hash chains.
- Multi-Camera Feed Corroboration: Aligning cross-camera UTC timelines and detecting duplicate/re-broadcast feeds.
**5. Exact Tasks:**
1. Implement clock drift regression in `src/ps05/engines/vista/cctv/clock_drift.py` computing slope and residual variance.
2. Build clock jump detector flagging excision intervals $\Delta t_{\text{gap}} \ge 1.0\text{ s}$.
3. Implement native export parsers in `native_export.py` extracting proprietary recorder header metadata.
4. Build ONVIF verifier in `onvif_seals.py` checking XML Media Signing atoms and continuous NAL hash chains.
5. Implement multi-camera correlator in `multi_cam.py` performing cross-camera SSIM and timeline synchronization.
**6. Detailed Execution Workflow:**
Decoded Frames -> OCR Timestamps Extracted -> Drift Regression $\delta(t)$ Computed -> Excision Jumps Flagged -> ONVIF XML Parsed -> X.509 Certificate Validated -> NAL Hash Chain Verified -> Multi-Camera Aligned -> CCTV Report Emitted.
**7. Technologies, Tools & Models:**
SciPy (Linear Regression), PaddleOCR, PyAV, `cryptography` (X.509 & RSA/ECDSA verification), LibONVIF.
**8. Prerequisites & Dependencies:**
Phase VISTA-A7 Gate passed; OCR timestamp intervals and container packets available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/cctv/clock_drift.py`
- `src/ps05/engines/vista/cctv/native_export.py`
- `src/ps05/engines/vista/cctv/onvif_seals.py`
- `src/ps05/engines/vista/cctv/multi_cam.py`
- `tests/integration/test_cctv_advanced.py`
**10. Failure Cases & Risks:**
- Tampered ONVIF NAL units: Mathematical hash mismatch raises `ONVIF_MEDIA_SEAL_VIOLATION` with exact packet offset.
- Camera hardware clock drift: Separated from intentional cuts by verifying continuous linear drift slope.
**11. Security Considerations:**
X.509 root certificate validation strictly against trusted root store; expired or untrusted roots flagged.
**12. Acceptance Criteria:**
- Localizes excised surveillance clips (time jumps > 1s) with exact millisecond boundary reporting.
- Verifies authentic ONVIF Media Signing exports and catches modified NAL units.
- Detects duplicate time-shifted camera feeds across multi-channel exports ($SSIM > 0.95$).
**13. Definition of Done (DoD):**
Clock drift regression verified on synthetic fixtures, ONVIF verifier passing, multi-camera corroborator operational.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-08-01** | ONVIF Media Signing Verification | Authentic ONVIF export verified with status `ONVIF_MEDIA_SEAL_VERIFIED` | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-08-02** | Tampered NAL Unit Seal Invalidation | Bit-flipped NAL unit raises `ONVIF_MEDIA_SEAL_VIOLATION` | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-08-03** | OSD Clock Drift Regression $\delta(t)$ | Linear clock drift slope accurately quantified within 10 ms/hr | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-08-04** | Multi-Camera Feed Corroboration | Identification of duplicate camera channel re-broadcast | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A9: Video Deepfake Baselines & Spatial Manipulation Heads (VDF Baseline)

**1. Phase ID & Title:** `VISTA-A9: Video Deepfake Baselines & Spatial Manipulation Heads (VDF Baseline)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement baseline capabilities of the Video Deepfake & AI-Generation Detection Engine (VDF): construct the frame-level deepfake detector registry, deploy dual-domain spatial classifiers (EfficientNet-B4 / Xception), implement specialized heads for face swapping, facial reenactment, and local inpainting, and evaluate baseline performance on FaceForensics++ (FF++).
**4. Topics & Subtopics:**
- Frame-Level Detector Registry: Standardized model loading and version tracking.
- Dual-Domain Spatial Detection: Analyzing spatial RGB blending seams and DCT frequency residuals.
- Specialized Manipulation Heads: Face swap (boundary seams), reenactment (landmark asymmetry), inpainting (fill artifacts).
- FaceForensics++ Evaluation: Benchmark validation across c23 (light compression) and c40 (heavy compression) splits.
- Platt Probability Calibration: Mapping raw neural logits to calibrated posterior probabilities.
**5. Exact Tasks:**
1. Implement detector registry in `src/ps05/engines/vista/vdf/registry.py` with hash-pinned model weights.
2. Build dual-domain spatial classifier in `frame_detect.py` combining EfficientNet-B4 with DCT frequency branch.
3. Implement specialized manipulation heads in `manipulation.py` targeting face swap and generative inpainting.
4. Develop frame score aggregator calculating windowed rolling maximum suspicion curves.
5. Implement Platt calibration module fitting sigmoid parameters on held-out validation sets.
**6. Detailed Execution Workflow:**
Decoded Face Crops -> Dual-Domain Spatial Network -> Specialized Heads Evaluated -> Raw Logits Calibrated via Platt Scaling -> Frame Suspicion Curve Aggregated -> Spatial Heatmaps Generated -> Findings Registered.
**7. Technologies, Tools & Models:**
EfficientNet-B4 (Timm), XceptionNet, PyTorch 2.2, Albumentations, Scikit-learn (Platt calibration).
**8. Prerequisites & Dependencies:**
Phase VISTA-A5 Gate passed; aligned face crops and tracking trajectories available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vdf/registry.py`
- `src/ps05/engines/vista/vdf/frame_detect.py`
- `src/ps05/engines/vista/vdf/manipulation.py`
- `src/ps05/engines/vista/vdf/calibration.py`
- `tests/benchmarks/test_vdf_spatial.py`
**10. Failure Cases & Risks:**
- Heavy compression (H.264 CRF > 35) destroying spatial seams: Trapped by calibration module, widening uncertainty intervals.
- Over-confidence on out-of-distribution faces: Mitigated via Platt calibration and temperature scaling.
**11. Security Considerations:**
Model weights verified against SHA-256 digests prior to loading into VRAM; zero unauthenticated weight deserialization (`torch.load` with `weights_only=True`).
**12. Acceptance Criteria:**
- AUC-ROC >= 0.96 on FaceForensics++ c23 (Deepfakes, FaceSwap, Face2Face).
- Generates pixel-level spatial heatmap localizing facial blending boundaries.
- Expected Calibration Error (ECE) < 0.05 on held-out test splits.
**13. Definition of Done (DoD):**
Spatial deepfake models integrated, calibration verified, benchmark test suite executing with documented metrics.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-09-01** | Spatial Deepfake Benchmark (FF++ c23) | AUC-ROC >= 0.96 across Deepfakes and FaceSwap splits | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-09-02** | Face Swap Blending Seam Localization | Heatmap accurately localizes synthetic boundary perimeter | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-09-03** | Platt Probability Calibration | Bounded calibrated probability with ECE < 0.05 | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-09-04** | Weight Hash Verification Security | `torch.load` rejects modified or corrupted model weights | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A10: Temporal Deepfake, 3D FFT Generative & Model Robustness (VDF Advanced)

**1. Phase ID & Title:** `VISTA-A10: Temporal Deepfake, 3D FFT Generative & Model Robustness (VDF Advanced)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement advanced VDF capabilities: deploy temporal sequence models (FTCN / VideoMAE), analyze inter-frame landmark trajectory jitter and facial flickering, develop 3D FFT spatio-temporal power spectrum detectors for text-to-video generative synthesis (Sora, Runway, Pika), implement Mahalanobis out-of-distribution (OOD) distance estimation, and evaluate cross-dataset generalization.
**4. Topics & Subtopics:**
- Temporal Coherence Modeling: Fully Temporal ConvNet (FTCN) isolating temporal flicker without spatial bias.
- Self-Supervised Spatio-Temporal Representations: VideoMAE ViT-B with forensic fine-tuned classification head.
- Generative Text-to-Video Detection: 3D FFT spatio-temporal power spectrum and diffusion residual analysis.
- Out-of-Distribution (OOD) Detection: Mahalanobis distance in latent feature space flagging unseen generators.
- Cross-Dataset Robustness Evaluation: Benchmarking on Celeb-DF v2, DFDC, and WildDeepfake.
**5. Exact Tasks:**
1. Implement FTCN temporal architecture in `src/ps05/engines/vista/vdf/temporal.py` processing $T$-frame sequences.
2. Build VideoMAE spatio-temporal tube classifier processing 16-frame video clips.
3. Develop generative video 3D FFT detector in `generative.py` computing inter-frame frequency phase coherence.
4. Implement Mahalanobis OOD distance estimator in `ood.py` computing covariance-normalized latent distances.
5. Build late-fusion model aggregator combining spatial, temporal, generative, and OOD scores into calibrated verdicts.
**6. Detailed Execution Workflow:**
Video Sequences -> FTCN Temporal Network -> VideoMAE Spatio-Temporal Head -> 3D FFT Spectrum Accumulator -> Mahalanobis OOD Computed -> Late Fusion Aggregation -> Cross-Model Disagreement Checked -> `VDFInferenceResult` Emitted.
**7. Technologies, Tools & Models:**
FTCN (ECCV 2022), VideoMAE ViT-B (NeurIPS 2022), PyTorch, SciPy (3D FFT), Scikit-learn.
**8. Prerequisites & Dependencies:**
Phase VISTA-A9 Gate passed; temporal face crop sequences and GPU acceleration available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vdf/temporal.py`
- `src/ps05/engines/vista/vdf/generative.py`
- `src/ps05/engines/vista/vdf/ood.py`
- `tests/benchmarks/test_vdf_advanced.py`
**10. Failure Cases & Risks:**
- Video re-encoded through WhatsApp or aggressive social media codecs: Trapped as `HIGH_OOD`, warning examiner.
- Model disagreement (spatial says fake, temporal says real): Flagged explicitly as `detector_disagreement: true`.
**11. Security Considerations:**
Inference operates strictly in memory with GPU cgroups; zero temporary frame raster leaks on shared storage.
**12. Acceptance Criteria:**
- Cross-dataset AUC-ROC >= 0.88 on Celeb-DF v2 without retraining.
- Generative 3D FFT detector classifies text-to-video clips (Runway, Pika) with accuracy >= 90%.
- Mahalanobis OOD flags synthetic diffusion video with distance $d_{\text{mah}} > 3.0$.
**13. Definition of Done (DoD):**
Temporal models and 3D FFT detector operational, OOD metric validated, cross-dataset benchmark passing.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-10-01** | Temporal Sequence Deepfake Model (FTCN) | Cross-dataset AUC-ROC >= 0.88 on Celeb-DF v2 benchmark | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-10-02** | Generative Video 3D FFT Detection | Accuracy >= 90% on Sora/Runway/Pika synthetic video clips | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-10-03** | Mahalanobis Out-of-Distribution Flag | Unseen generative technique correctly flagged as `HIGH_OOD` | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-10-04** | Multi-Model Disagreement Handling | Conflicting spatial/temporal outputs logged without silent overwrite | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A11: Cross-Engine Video Evidence Fusion & Conflict Resolution

**1. Phase ID & Title:** `VISTA-A11: Cross-Engine Video Evidence Fusion & Conflict Resolution`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the VISTA cross-engine evidence fusion layer: aggregate findings across VRE, AFB/AURAS, AVSC, VDF, VCI, and the CCTV Profile onto a unified multi-modal timeline, execute deterministic forensic conflict resolution rules (distinguishing dubbing from deepfakes, and hardware drops from splicing), preserve raw engine outputs without lossy averaging, and assign dimension-specific verdicts.
**4. Topics & Subtopics:**
- Multi-Modal Timeline Synchronization: Aligning video frames, audio samples, OSD timestamps, and findings on unified UTC axis.
- Forensic Conflict Resolution Matrix: Explicit rules resolving cross-modal discrepancies.
- Anti-Averaging Enforcement: Strict prohibition against collapsed "universal authenticity percentage".
- Dimension-Specific Verdict Assignment: Formal evaluation across all 5 standardized forensic statuses.
- Archify JSON IR Compilation: Compiling findings into canonical `archify.report.json` schema.
**5. Exact Tasks:**
1. Implement multi-modal timeline merger in `src/ps05/engines/vista/fusion/timeline_merge.py`.
2. Build conflict resolution engine in `conflict_resolver.py` implementing Rules 1 through 5.
3. Implement traceable finding aggregator binding evidence UUIDs, time intervals, bounding boxes, and artifact hashes.
4. Develop dimension-specific verdict evaluator outputting formal statuses for technical, visual, acoustic, and CCTV domains.
5. Build Archify JSON IR generator producing visual graphs of the multi-modal evidence tree.
**6. Detailed Execution Workflow:**
Engine Results Received -> Timelines Aligned -> Conflict Resolution Rules Evaluated -> Individual Engine Outputs Preserved -> Dimension Verdicts Computed -> Archify JSON IR Compiled -> Composite Finding Dossier Emitted.
**7. Technologies, Tools & Models:**
Python 3.12, Pydantic v2, NumPy, Archify JSON IR compiler.
**8. Prerequisites & Dependencies:**
Phases VISTA-A3, A5, A6, A8, and A10 Gates passed; all engine run results available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/fusion/timeline_merge.py`
- `src/ps05/engines/vista/fusion/conflict_resolver.py`
- `src/ps05/engines/vista/fusion/schemas.py`
- `tests/integration/test_vista_fusion.py`
**10. Failure Cases & Risks:**
- Conflicting indicators between engines: Formally documented in report Section 9 (`Conflicting Outputs`) with forensic justification.
- Missing engine run: Handled gracefully, marking that specific dimension as `UNSUPPORTED` or `INCONCLUSIVE`.
**11. Security Considerations:**
Fusion logic executes deterministically; zero stochastic sampling; 100% reproducible outcomes across identical inputs.
**12. Acceptance Criteria:**
- Correctly resolves lip-sync mismatch on authentic audio as `EXPLAINABLE_POST_PRODUCTION_DUBBING`.
- Zero universal authenticity percentages emitted; all verdicts dimension-specific.
- Archify JSON IR passes schema validation against `archify.config.json`.
**13. Definition of Done (DoD):**
Fusion engine operational, conflict matrix verified on synthetic multi-modal test cases, Archify IR validated.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-11-01** | Multi-Modal Timeline Alignment Grid | Millisecond-accurate alignment across video, audio, and OCR clock | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-11-02** | Conflict Resolution (Dubbing vs Deepfake) | Rule 1 correctly classifies desync audio as voice-over dubbing | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-11-03** | Conflict Resolution (Spliced Video Clip) | Rule 4 flags clock jump with smooth PTS as spliced footage | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-11-04** | Archify JSON IR Schema Validation | `archify.report.json` passes schema validation without errors | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A12: Video Legal Reporting, Examiner Review & Sec 65B/63 BSA Dossier

**1. Phase ID & Title:** `VISTA-A12: Video Legal Reporting, Examiner Review & Sec 65B/63 BSA Dossier`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the judicial reporting and examiner review architecture: generate the complete 11-part structured forensic dossier in machine-readable RFC 8785 canonical JSON and human-readable PDF formats, embed mandatory Section 63 BSA and Section 65B IEA legal schedule templates, provide an interactive examiner workbench review flow, seal reports with Ed25519 digital signatures, and attach RFC 3161 TSA tokens.
**4. Topics & Subtopics:**
- 11-Part Legal Dossier Structure: Compiling technical, visual, acoustic, sync, CCTV, and cryptographic sections.
- Section 65B IEA / Section 63 BSA Certification: Generating statutory legal certificate with hardware environment hashes.
- Examiner Review & Override Workflow: Capturing forensic examiner review notes, status overrides, and signatures.
- Dual Cryptographic Sealing: Sealing reports with Ed25519 private key and RFC 3161 TSA timestamp tokens.
- Interactive Archify Visualization: Embedding self-contained SVG/HTML evidence graphs.
**5. Exact Tasks:**
1. Implement report compiler in `src/ps05/reporting/video_report.py` assembling all 11 required report sections.
2. Build PDF generator in `pdf_generator.py` formatting Section 65B/63 BSA statutory certificates with embedded heatmaps.
3. Implement examiner review API endpoints capturing human investigator notes and signed approvals.
4. Build report signer sealing canonical JSON and PDF with Ed25519 digital signature and RFC 3161 TSA.
5. Create report verification endpoint verifying digital signatures, hash chains, and artifact integrity.
**6. Detailed Execution Workflow:**
Fused Findings -> 11-Part Report Compiled -> Examiner Audits on Workbench -> Examiner Enters Notes & Signs -> Ed25519 Signature Generated -> RFC 3161 TSA Bound -> Certified PDF & JSON Dossier Published.
**7. Technologies, Tools & Models:**
ReportLab / WeasyPrint, Pydantic v2, `canonicaljson`, `cryptography` (Ed25519), `pyRFC3161`.
**8. Prerequisites & Dependencies:**
Phase VISTA-A11 Gate passed; fused findings and Archify JSON IR available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/reporting/video_report.py`
- `src/ps05/reporting/pdf_generator.py`
- `src/ps05/reporting/sec65b_certificate.py`
- `src/ps05/reporting/signer.py`
- `tests/integration/test_vista_reporting.py`
**10. Failure Cases & Risks:**
- Incomplete engine execution: Report explicitly flags missing sections under Section 10 (`Unverified Assumptions`).
- Signature verification failure on report: Rejects certificate; logs audit incident.
**11. Security Considerations:**
Private signing keys never exposed to frontend; examiner authentication via mTLS / JWT; audit logs immutable.
**12. Acceptance Criteria:**
- Generates 11-part PDF report containing all required technical, visual, acoustic, and legal fields.
- Section 65B / Section 63 BSA certificate cites correct device serials, server MAC, and SHA-256 digests.
- Report verification tool mathematically verifies Ed25519 signature and RFC 3161 timestamp.
**13. Definition of Done (DoD):**
Reporting pipeline complete, PDF generation verified, digital signature and TSA verification passing.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-12-01** | Report & Manifest Integrity Verification | Report verification tool confirms 100% Ed25519 signature validity | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-12-02** | Statutory Section 65B / 63 BSA Dossier | PDF certificate generated containing all mandatory Indian legal fields | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-12-03** | Custody-Chain Integrity in Final Dossier | Full Merkle inclusion proof embedded in generated report JSON | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-12-04** | Examiner Review Note & Override Audit | Examiner notes and overrides immutably recorded in report metadata | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-A13: End-to-End Video Validation, Security Audit & Release Readiness

**1. Phase ID & Title:** `VISTA-A13: End-to-End Video Validation, Security Audit & Release Readiness`
**2. Current Status:** `PLANNED`
**3. Purpose:** Execute the final end-to-end forensic validation, security hardening, and release readiness audit for the VISTA subsystem: evaluate pipeline on a comprehensive evaluation corpus (FF++, Celeb-DF, DFDC, CCTV synthetic vectors, ONVIF exports), perform 5-run deterministic reproducibility audits, verify 100% air-gapped offline operation, audit dependency licenses, and enforce strict release criteria.
**4. Topics & Subtopics:**
- Standardized Forensic Evaluation Corpus: Ingesting 100+ multi-modal video exhibits across all supported formats.
- 5-Run Deterministic Reproducibility Audit: Verifying bit-identical findings across repeated runs on identical media.
- Air-Gap Offline Execution: Enforcing complete zero-network isolation without DNS or HTTP egress calls.
- Security Hardening & Penetration Testing: Testing container allocation limits, polyglots, and seccomp profiles.
- Dependency & License Compliance Audit: Verifying commercial and hackathon-permissive software licenses.
**5. Exact Tasks:**
1. Curate standardized evaluation corpus containing authentic CCTV, spliced videos, face-swaps, and text-to-video clips.
2. Build automated regression runner executing the entire 5-engine VISTA pipeline against the test corpus.
3. Implement reproducibility verifier computing SHA-256 hashes of canonical report JSON across 5 sequential runs.
4. Execute network isolation test disabling all virtual network adapters; assert zero network timeouts or crashes.
5. Run license compliance scanner verifying that zero GPL-incompatible or non-commercial licenses are bundled.
**6. Detailed Execution Workflow:**
Test Corpus Loaded -> Full Pipeline Executed Offline -> 5-Run Reproducibility Verified -> Security Penetration Suite Run -> License Audit Executed -> Forensic Benchmark Dossier Generated -> VISTA Subsystem Released.
**7. Technologies, Tools & Models:**
pytest, pytest-xdist, Docker (air-gapped container), `pip-licenses`, Python standard library.
**8. Prerequisites & Dependencies:**
Phases VISTA-A0 through VISTA-A12 completed and verified.
**9. Expected Files, Artifacts & Contracts:**
- `tests/benchmarks/test_vdf_benchmarks.py`
- `tests/integration/test_cctv_pipeline.py`
- `tests/integration/test_end_to_end_vista.py`
- `benchmarks/reports/vista_benchmark_dossier.json`
**10. Failure Cases & Risks:**
- Non-deterministic score variance across runs: Trapped by seeding all random generators (`torch.manual_seed(42)`, `numpy.random.seed(42)`).
- Dependency attempting external telemetry call: Trapped and failed by network firewall sandbox.
**11. Security Considerations:**
Full deployment container verified as read-only root filesystem with non-root user and seccomp isolation.
**12. Acceptance Criteria:**
- 100% of end-to-end integration test suite passes with exit code 0.
- Five consecutive runs on identical media produce bit-identical canonical JSON reports.
- Full pipeline executes successfully with zero external internet connectivity.
- Zero license conflicts identified across all direct and transitive dependencies.
**13. Definition of Done (DoD):**
Complete VISTA test suite passing, benchmark dossier committed, security audit signed, phase gate approved.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CP-13-01** | Full Video Suite Pass & CI/CD Gate | `pytest tests/` exits with code 0 across all VISTA test suites | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-13-02** | 5-Run Deterministic Reproducibility | 100% bit-identical canonical JSON report hashes across 5 runs | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-13-03** | Air-Gap Offline Operation Verification | Pipeline executes with network interface disabled; zero egress calls | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CP-13-04** | Dependency License Compliance Audit | Zero GPL or restrictive commercial license conflicts identified | `NOT_STARTED` | Awaits phase activation |

---

## 4.B Dedicated CCTV Frame Integrity & Temporal Sequence Forensics Playbook (VISTA-CFI-00 through VISTA-CFI-09)

The CCTV Frame Integrity & Temporal Sequence Analysis (CFITSA) engineering roadmap defines ten sequential, research-oriented, and cryptographically grounded implementation phases. CFITSA operates as a specialized temporal-integrity capability within the existing **Video Reverse Engineering Engine (VRE)** and the **CCTV Forensic Profile**, adhering strictly to Section 65B of the Indian Evidence Act (IEA) and Section 63 of the Bharatiya Sakshya Adhiniyam (BSA 2023):

```mermaid
flowchart TD
    subgraph CFI_STREAM["⏱️ VISTA-CFI Engineering Sequence"]
        direction TB
        CFI00["VISTA-CFI-00: Temporal Contracts & Pydantic Baseline"] --> CFI01["VISTA-CFI-01: Packet & Frame Demuxing (PTS/DTS)"]
        CFI01 --> CFI02["VISTA-CFI-02: VFR Cadence & Robust Statistics (Median/MAD)"]
        CFI02 --> CFI03["VISTA-CFI-03: Decoded Duplicates & Freeze Detection (SSIM/PRNU)"]
        CFI03 --> CFI04["VISTA-CFI-04: Missing & Inserted Frame Analysis (Optical Warping)"]
        CFI04 --> CFI05["VISTA-CFI-05: Reordering & Motion Continuity (ByteTrack/Kendall)"]
        CFI05 --> CFI06["VISTA-CFI-06: Codec/GOP Forensics & CCTV OSD Clock Regression"]
        CFI06 --> CFI07["VISTA-CFI-07: Cross-Camera Alignment & Audio-Visual Continuity"]
        CFI07 --> CFI08["VISTA-CFI-08: Unified Findings & Examiner Workbench"]
        CFI08 --> CFI09["VISTA-CFI-09: 1,000-Sample Test Corpus, Metrics & Release Validation"]
    end
```

---

### Phase VISTA-CFI-00: Repository Audit, Temporal Architecture & Contract Baseline

**1. Phase ID & Title:** `VISTA-CFI-00: Repository Audit, Temporal Architecture & Contract Baseline`
**2. Current Status:** `PLANNED`
**3. Purpose:** Establish structural, mathematical, and schema foundations for CCTV frame-integrity analysis. Define the five distinct frame coordinate dimensions, encode-vs-presentation order invariants, Pydantic v2 data models (`VideoFrameObservation`, `FrameSequenceObservation`, `FrameIntegrityFinding`), and CEIPL cryptographic DAG bindings.
**4. Topics & Subtopics:**
- Repository Gap Audit: Verifying demuxer and timeline components in `src/ps05/engines/vista/`.
- Coordinate Separation: `packet_index`, `decoder_output_index`, `presentation_order_index`, `source_reference_index`, `scene_relative_index`.
- B-Frame Legal Invariant: Establishing non-tampering semantics for decode vs presentation ordering.
- Pydantic v2 Models: Strict validation schemas with typed outcome classifications.
- Evidence Provenance: CEIPL RFC 8785 manifest structure for frame-level observations.
**5. Exact Tasks:**
1. Create module hierarchy under `src/ps05/engines/vista/vre/temporal/` and `src/ps05/engines/vista/cctv/temporal/`.
2. Define Pydantic v2 schemas for `VideoFrameObservation`, `FrameSequenceObservation`, and `FrameIntegrityFinding` in `src/ps05/engines/vista/temporal/contracts.py`.
3. Implement coordinate mapper resolving packet, decoder, and presentation order indices.
4. Draft defensive exception classes (`TemporalContinuityError`, `TimebaseInvalidError`, `CadenceAmbiguityError`).
5. Write initial contract unit tests verifying JSON serialization and deserialization.
**6. Detailed Execution Workflow:**
Audit Existing Modules -> Scaffold Directory Structure -> Implement Pydantic v2 Contracts -> Register Exception Hierarchy -> Validate JSON Schemas -> Run Test Harness.
**7. Technologies, Tools & Models:** Python 3.12, Pydantic v2, pytest, mypy (strict mode).
**8. Prerequisites & Dependencies:** Phase 0 architecture baseline; VISTA-A0 scaffold completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/__init__.py`
- `src/ps05/engines/vista/vre/temporal/contracts.py`
- `src/ps05/engines/vista/vre/temporal/coordinates.py`
- `tests/unit/test_cfi_contracts.py`
**10. Failure Cases & Risks:**
- Identifier conflation: Mitigated by enforcing distinct typing on all index fields.
**11. Security Considerations:** Immutable schemas; read-only data contracts; no external network calls.
**12. Acceptance Criteria:**
- 100% clean type check via `mypy --strict`.
- Round-trip JSON serialization matches Pydantic v2 specifications exactly.
**13. Definition of Done (DoD):** Contracts committed, test suite passing with 100% exit code 0.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-00-01** | Package Scaffold & Clean Imports | All temporal sub-modules import cleanly without circular dependencies | `PASS` | `tests/unit/test_cfi_contracts.py::test_temporal_submodules_import_without_cycle` + `test_mapper_reexport_matches_source_module` exit 0 |
| **VISTA-CFI-CP-00-02** | Coordinate Dimension Decoupling | Unit test proves distinct indexing across packet, decoder, and presentation spaces | `PASS` | `test_five_coordinate_spaces_are_distinct_fields` + `test_presentation_order_differs_from_decode_order_for_bframe_stream` exit 0 |
| **VISTA-CFI-CP-00-03** | Pydantic v2 Contract Validation | Serialization round-trip test passes across all 16 typed outcome states | `PASS` | `test_pydantic_v2_roundtrip_all_sixteen_states` — JSON round-trip over all 16 `FrameIntegrityState` values, exit 0 |
| **VISTA-CFI-CP-00-04** | CEIPL DAG Provenance Binding | Manifest builder binds observation IDs to parent exhibit SHA-256 | `PASS` | `test_finding_binds_frame_range_to_parent_sha256` + `test_observation_carries_ceipl_parent_anchor` exit 0 |

---

### Phase VISTA-CFI-01: Container Demuxing, Frame/Packet Extraction & Timeline Construction

**1. Phase ID & Title:** `VISTA-CFI-01: Container Demuxing, Frame/Packet Extraction & Timeline Construction`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement defensive container demuxing and packet parsing using PyAV. Extract raw integer PTS/DTS, exact rational timebases, packet sizes, keyframe flags, and build the monotonically sorted presentation display timeline without floating-point precision loss.
**4. Topics & Subtopics:**
- Defensive Container Demuxing: Sandboxed `av.open()` with 10s packet read timeouts.
- Rational Timebase Precision: $t_i = PTS_i \imes \frac{TB_{\text{num}}}{TB_{\text{den}}}$.
- B-Frame Resolution: Composition offset parsing via ISO/IEC 14496-12 `ctts` box.
- Stream Inventory: Video stream index, codec parameters, pixel format, interlacing.
- Bitstream Corruption Trapping: Recovery at next valid NAL keyframe.
**5. Exact Tasks:**
1. Implement `TimelineExtractor` in `src/ps05/engines/vista/vre/temporal/extractor.py`.
2. Extract demuxed packets, recording `packet_index`, byte offset, PTS, DTS, and size.
3. Decode frames into planar YUV420p format, maintaining decoder emission order.
4. Sort decoded frames into presentation order by PTS, computing exact presentation seconds.
5. Trap container truncation and malformed NAL units with typed `DECODE_CORRUPTION` logs.
**6. Detailed Execution Workflow:**
Ingest Bitstream -> Open via Defensive PyAV -> Demux Packets -> Extract PTS/DTS/TB -> Decode to Ring Buffer -> Sort by PTS -> Build Presentation Timeline -> Persist Observation Records.
**7. Technologies, Tools & Models:** PyAV (FFmpeg 6.1.1 C-bindings), Python 3.12, NumPy.
**8. Prerequisites & Dependencies:** `VISTA-CFI-00` completed; Libavformat shared libraries.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/extractor.py`
- `src/ps05/engines/vista/vre/temporal/timeline.py`
- `tests/unit/test_cfi_extractor.py`
**10. Failure Cases & Risks:**
- Infinite GOP loops or decompression bombs: Trapped via 10s packet timeout and 256MB parser cap.
**11. Security Considerations:** Sandboxed execution; unprivileged user; source files opened read-only.
**12. Acceptance Criteria:**
- Extracts 100% of packets and frames across MP4, MKV, AVI, TS, and DAV test fixtures.
- Preserves raw integer PTS and exact rational fractions without floating-point drift.
**13. Definition of Done (DoD):** Extractor module committed and passing unit test suite.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-01-01** | Defensive Demuxer & Timeout Guard | 10s timeout triggers safely on crafted malformed container bomb | `PASS` | `test_open_failure_returns_recovered_outcome_not_exception` + `test_no_video_stream_yields_recovered_outcome` (wall guard, no hang) exit 0 |
| **VISTA-CFI-CP-01-02** | Rational Timebase Math Verification | Zero floating-point rounding error across 100,000 sequential frames | `PASS` | `test_100k_frame_timebase_math_is_exact` + `test_real_clip_timebase_is_exact_rational` (exact `Fraction` equality, no drift) exit 0 |
| **VISTA-CFI-CP-01-03** | B-Frame PTS/DTS Resolution | Presentation order sorting correctly resolves B-frame display chronology | `PASS` | `test_presentation_order_is_sorted_chronology` + `test_bframe_stream_may_show_reorder_vs_decode_order` (PyAV H.264 B-frame clip) exit 0 |
| **VISTA-CFI-CP-01-04** | Bitstream Corruption Recovery | Demuxer recovers sync at next IDR keyframe after simulated byte corruption | `PASS` | `test_corrupt_midstream_recovers_partial_timeline` + `test_corrupt_full_clip_does_not_raise` (first-class recovered outcome, no exception) exit 0 |

---

### Phase VISTA-CFI-02: Variable-Frame-Rate Cadence Analysis & Robust Interval Statistics

**1. Phase ID & Title:** `VISTA-CFI-02: Variable-Frame-Rate Cadence Analysis & Robust Interval Statistics`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement variable-frame-rate (VFR) aware cadence analysis. Formulate robust non-parametric cadence statistics (median interval $m$, Median Absolute Deviation $MAD$, modified z-score $z_i$) and Pruned Exact Linear Time (PELT) change-point detection to model legitimate surveillance camera mode switches without false cadence alarms.
**4. Topics & Subtopics:**
- Inter-Frame Presentation Intervals: $\Delta t_i = t_i - t_{i-1}$.
- Non-Parametric Interval Statistics: Vectorized median and $MAD$ calculation.
- Modified Z-Score: Handling $MAD=0$ and low-variance surveillance streams.
- Piecewise Cadence Segmentation: PELT change-point detection with penalty $\beta = 2\ln(N)$.
- Stream Cadence Classification: Classifying streams as CFR, VFR-Stable, or VFR-Erratic.
**5. Exact Tasks:**
1. Implement `CadenceAnalyzer` in `src/ps05/engines/vista/vre/temporal/cadence.py`.
2. Compute presentation intervals $\mathbf{\Delta t}$ across the presentation timeline.
3. Calculate robust windowed median $m$ and $MAD$; evaluate modified z-scores $z_i$.
4. Implement PELT change-point segmentation partition into homogeneous cadence regimes.
5. Classify stream cadence type and emit `FrameSequenceObservation` summary records.
**6. Detailed Execution Workflow:**
Presentation Timeline -> Compute Delta(t) -> Evaluate Median and MAD -> Run PELT Segmentation -> Classify Regimes -> Flag Cadence Anomalies -> Emit Sequence Summaries.
**7. Technologies, Tools & Models:** NumPy, SciPy (stats and signal modules), Python 3.12.
**8. Prerequisites & Dependencies:** `VISTA-CFI-01` completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/cadence.py`
- `tests/unit/test_cfi_cadence.py`
**10. Failure Cases & Risks:**
- False alarms on legitimate VFR rate shifts: Mitigated via PELT change-point modeling.
**11. Security Considerations:** Memory allocation constrained to vector arrays ($\le 50\text{ MB}$).
**12. Acceptance Criteria:**
- Correctly identifies 100% of CFR and VFR test fixtures.
- Suppresses false alarms on authentic VFR streams with jitter within $3.5\imes MAD$.
**13. Definition of Done (DoD):** Cadence module committed, unit tests passing with 100% exit code 0.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-02-01** | Robust Median & MAD Implementation | Vectorized calculation matches analytical values on synthetic test arrays | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-02-02** | Zero-MAD Edge Case Handling | Mathematical guard prevents division-by-zero on perfect CFR streams | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-02-03** | PELT Change-Point Segmentation | Accurately identifies simulated 5 fps -> 25 fps camera mode transition | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-02-04** | VFR Cadence False Alarm Control | Zero false alarms triggered on authentic 1-hour VFR smartphone test clip | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-03: Decoded-Frame Duplicate Detection & Frozen-Sequence Analysis

**1. Phase ID & Title:** `VISTA-CFI-03: Decoded-Frame Duplicate Detection & Frozen-Sequence Analysis`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement multi-tier duplicate frame and frozen-sequence detection. Formulate 256-bit BLAKE3 exact raster hashing, 64-bit DCT perceptual hashing, multi-channel SSIM, and PRNU sensor noise verification to rigorously distinguish malicious video freeze attacks from authentic stationary surveillance scenes.
**4. Topics & Subtopics:**
- Decoded Raster Hashing: SIMD-accelerated BLAKE3 on planar YUV420p pixels.
- Perceptual Hashing: DCT pHash with Hamming distance calculation $d_H(h_i, h_j)$.
- Structural Similarity: Vectorized SSIM comparison ($SSIM \ge 0.985$).
- Stationary CCTV Scene Invariant: Photo-Response Non-Uniformity (PRNU) noise residue check.
- Multi-Modal Freeze Disambiguation: Cross-referencing audio continuity and OSD clock advance.
**5. Exact Tasks:**
1. Implement `DuplicateDetector` in `src/ps05/engines/vista/vre/temporal/duplicates.py`.
2. Implement `FreezeDetector` in `src/ps05/engines/vista/vre/temporal/freeze.py`.
3. Compute BLAKE3 digests and DCT pHash vectors for every decoded raster frame.
4. Extract run-length encoded duplicate spans and compute total duration padding.
5. Cross-reference candidate freezes with demuxed audio power and OSD clock readings.
**6. Detailed Execution Workflow:**
Decoded YUV Frames -> BLAKE3 Hash -> DCT pHash -> Hamming Distance Matrix -> SSIM Verification -> PRNU Noise Check -> Audio Continuity Audit -> Emit Duplicate/Freeze Findings.
**7. Technologies, Tools & Models:** blake3-py, imagehash, scikit-image, OpenCV Headless, NumPy.
**8. Prerequisites & Dependencies:** `VISTA-CFI-01`, `VISTA-CFI-02` completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/duplicates.py`
- `src/ps05/engines/vista/vre/temporal/freeze.py`
- `tests/unit/test_cfi_duplicates_freeze.py`
**10. Failure Cases & Risks:**
- Flagging static CCTV scenes as tampering: Mitigated via mandatory PRNU noise verification.
**11. Security Considerations:** Memory ring buffer constrained to 64 frames.
**12. Acceptance Criteria:**
- Detects 100% of exact duplicated frames and cloned video loops.
- Emits `STATIC_SCENE_OR_FREEZE_INCONCLUSIVE` on stationary cameras with active sensor noise.
**13. Definition of Done (DoD):** Duplicate and freeze detectors committed with passing test suite.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-03-01** | BLAKE3 Exact Duplicate Hashing | Identifies 100% of bit-identical decoded frames in test sequence | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-03-02** | pHash & SSIM Near-Duplicate Match | Detects re-encoded duplicate frames with Hamming distance <= 2 | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-03-03** | Stationary CCTV Scene Safeguard | PRNU noise check prevents false duplicate alarm on empty room camera | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-03-04** | Multi-Modal Freeze Disambiguation | Accurately flags freeze attack where OSD clock and audio advance | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-04: Missing-Frame Detection & Inserted-Frame Localization

**1. Phase ID & Title:** `VISTA-CFI-04: Missing-Frame Detection & Inserted-Frame Localization`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement algorithms for detecting missing (deleted) frames and candidate inserted frames. Formulate Mode A (timing gap), Mode B (reference sequence LCS/edit distance), Mode C (motion warping residual $R_i$), and Mode D (CCTV DVR log cross-referencing). Detect AI-interpolated and foreign spliced frames.
**4. Topics & Subtopics:**
- Missing-Frame Modes A–D: Distinguishing observed gaps from inferred deletions.
- Sequence Alignment: Longest Common Subsequence (LCS) against authentic master reference.
- Motion-Compensated Warping Residual: Forward-backward optical flow warping $R_i$.
- AI Frame Interpolation Detection: Halo edge blur and residual warping spikes (RIFE/DAIN).
- Foreign Frame Splice Detection: Isolated non-cadence I-frames and macroblock QP shifts.
**5. Exact Tasks:**
1. Implement `MissingFrameDetector` in `src/ps05/engines/vista/vre/temporal/missing.py`.
2. Implement `InsertedFrameDetector` in `src/ps05/engines/vista/vre/temporal/inserted.py`.
3. Compute forward-backward optical flow warping residuals $R_i$ across suspicious boundaries.
4. Execute LCS sequence matching when reference sequence hashes are supplied.
5. Classify findings into `FRAME_GAP_OBSERVED`, `POSSIBLE_FRAME_DELETION`, `INSERTED_FRAME_CANDIDATE`.
**6. Detailed Execution Workflow:**
Presentation Timeline -> Cadence Gap Check -> Optical Flow Warping -> Warping Residual Spike -> Macroblock QP Inspection -> Reference LCS Comparison -> Emit Findings.
**7. Technologies, Tools & Models:** OpenCV Farnebäck / TV-L1, NumPy, SciPy, Pydantic v2.
**8. Prerequisites & Dependencies:** `VISTA-CFI-02`, `VISTA-CFI-03` completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/missing.py`
- `src/ps05/engines/vista/vre/temporal/inserted.py`
- `tests/unit/test_cfi_missing_inserted.py`
**10. Failure Cases & Risks:**
- Fast camera motion triggering false warping spikes: Mitigated via RANSAC affine compensation.
**11. Security Considerations:** Bounded execution time ($\le 300\text{ ms}$ per frame pair).
**12. Acceptance Criteria:**
- Achieves $\ge 0.90$ Precision and Recall on controlled frame deletion test cases.
- Differentiates duplicated frame insertion from AI-interpolated and foreign spliced frames.
**13. Definition of Done (DoD):** Missing and inserted frame modules committed and verified.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-04-01** | Mode A PTS Gap Detection | Accurately identifies 1, 5, and 30-frame deletions from PTS cadence | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-04-02** | Mode B Reference LCS Alignment | Identifies exact deleted frame indices when comparing against reference | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-04-03** | Warping Residual Spike Detection | Forward-backward warping residual R_i spikes on synthetic frame splice | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-04-04** | AI-Interpolated Frame Localization | Detects RIFE-interpolated frames via boundary blur and residual error | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-05: Reordering Detection, Optical Flow & Motion Continuity Analysis

**1. Phase ID & Title:** `VISTA-CFI-05: Reordering Detection, Optical Flow & Motion Continuity Analysis`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement algorithms for detecting reordered, swapped, or reversed frame sequences. Validate presentation order PTS monotonicity, evaluate ByteTrack entity trajectory kinematics (velocity and acceleration continuity), and compute Kendall rank correlation ($\tau$) against authentic reference sequences.
**4. Topics & Subtopics:**
- Presentation Monotonicity: Enforcing $PTS_i > PTS_{i-1}$ in presentation display order.
- Kinematic Trajectory Consistency: Evaluating velocity $\mathbf{v}_k(t)$ and acceleration $\mathbf{a}_k(t)$ continuity.
- Sequence Reversal Detection: Reverse motion vector testing and momentum violations.
- Kendall Rank Correlation: Measuring pairwise ordering agreement $\tau$ on matched frames.
- Legitimate B-Frame Exemption: Ensuring decode order differences are never flagged as reordering.
**5. Exact Tasks:**
1. Implement `ReorderingDetector` in `src/ps05/engines/vista/vre/temporal/reordering.py`.
2. Implement kinematic momentum checks on ByteTrack object trajectories.
3. Formulate Kendall rank correlation $\tau$ against reference frame sequences.
4. Verify that H.264/H.265 B-frame decode order differences are exempted from reordering flags.
5. Emit `REORDERED_FRAME_CANDIDATE` records with exact shuffled frame boundaries.
**6. Detailed Execution Workflow:**
Presentation Frames -> PTS Monotonicity Audit -> Optical Flow Vector Testing -> ByteTrack Kinematic Acceleration Check -> Reference Kendall Tau Comparison -> Emit Reordering Findings.
**7. Technologies, Tools & Models:** OpenCV, ByteTrack (VCI integration), SciPy, Python 3.12.
**8. Prerequisites & Dependencies:** `VISTA-CFI-01`, `VISTA-CFI-04` completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/reordering.py`
- `tests/unit/test_cfi_reordering.py`
**10. Failure Cases & Risks:**
- Tracking ID switches triggering false motion jumps: Mitigated via multi-frame trajectory smoothing.
**11. Security Considerations:** Bounded memory tracking graph ($\le 1,000$ active tracks).
**12. Acceptance Criteria:**
- Accurately detects swapped adjacent frames and reversed 60-frame blocks.
- Yields $\tau = -1.0$ on fully reversed sequence; flags B-frames with zero false alarms.
**13. Definition of Done (DoD):** Reordering detector committed and verified against unit test suite.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-05-01** | Presentation PTS Monotonicity Test | Flags non-monotonic PTS reversals in presentation display order | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-05-02** | Kinematic Momentum Violation Check | Detects unphysical 180-degree velocity reversal on human trajectory | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-05-03** | Kendall Tau Sequence Score | Kendall tau correctly reflects order degradation on shuffled sequence | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-05-04** | B-Frame Invariant Compliance | Zero reordering alarms emitted on authentic high-profile B-frame stream | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-06: Codec/GOP Forensics, CCTV OSD Clock & DVR Log Corroboration

**1. Phase ID & Title:** `VISTA-CFI-06: Codec/GOP Forensics, CCTV OSD Clock & DVR Log Corroboration`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement codec-level bitstream forensics and correlate visual frames with burned-in CCTV OSD clocks. Track GOP keyframe cadence and macroblock QP variance. Fit linear drift model $\delta(t) = \alpha + \beta t + \epsilon(t)$ on PaddleOCR clock strings $T_{\text{ocr}}(t)$ against container $t_{\text{pts}}$, detecting step jumps and stalls. Ingest companion DVR event logs.
**4. Topics & Subtopics:**
- Bitstream GOP Forensics: IDR periodicity, SPS/PPS transitions, broken reference pictures.
- Macroblock QP Distribution: Variance $\sigma^2_{\text{QP}}(t)$ and double-compression GOP pulsing.
- OSD Clock OCR Extraction: PaddleOCR corner margin detection and datetime normalisation.
- Clock Drift Regression: Linear model $\delta(t)$ estimating offset $\alpha$ and drift slope $\beta$.
- Companion DVR Manifest Parsing: Ingesting JSON/XML export logs without proprietary credentials.
**5. Exact Tasks:**
1. Implement `BitstreamForensicAnalyzer` in `src/ps05/engines/vista/vre/temporal/bitstream_forensics.py`.
2. Implement `OSDClockCorrelator` in `src/ps05/engines/vista/cctv/temporal/osd_drift.py`.
3. Extract macroblock QP matrices and detect periodic re-encoding modulation.
4. Fit robust Theil-Sen or RANSAC linear regression on $T_{\text{ocr}}(t) - t_{\text{pts}}$.
5. Parse companion DVR export manifests, cross-referencing motion events with video timeline.
**6. Detailed Execution Workflow:**
Extract Slice Headers -> Compute GOP Length & QP Variance -> Run PaddleOCR on OSD -> Normalise to UTC Epoch -> Fit Drift Regression -> Cross-Reference DVR Logs -> Emit Corroborated Findings.
**7. Technologies, Tools & Models:** PyAV, PaddleOCR v2.7, SciPy, scikit-learn, Python 3.12.
**8. Prerequisites & Dependencies:** `VISTA-CFI-01`, `VISTA-CFI-04` completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/vre/temporal/bitstream_forensics.py`
- `src/ps05/engines/vista/cctv/temporal/osd_drift.py`
- `tests/unit/test_cfi_bitstream_osd.py`
**10. Failure Cases & Risks:**
- OCR misreads due to glare or low contrast: Mitigated via confidence filtering ($P_{\text{ocr}} \ge 0.85$).
**11. Security Considerations:** Read-only manifest parsing; strict XML entity expansion limits.
**12. Acceptance Criteria:**
- Accurately detects instantaneous OSD clock jumps $\ge 1.0\text{ s}$ while PTS continues monotonically.
- Identifies macroblock QP re-encoding pulsing on double-compressed H.264 streams.
**13. Definition of Done (DoD):** Bitstream forensics and OSD drift modules committed and verified.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-06-01** | GOP Cadence & QP Variance Audit | Flags mid-stream truncated GOP and non-cadence I-frame insertion | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-06-02** | PaddleOCR OSD Datetime Normalisation | Correctly parses diverse datetime formats (YYYY-MM-DD, DD/MM/YYYY) | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-06-03** | OSD Step-Jump Detection | Detects 45-second clock jump with monotonic container PTS | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-06-04** | Companion DVR Manifest Ingestion | Cross-references XML alarm log timestamps against video timeline | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-07: Cross-Camera Timeline Graph & Audio-Visual Alignment

**1. Phase ID & Title:** `VISTA-CFI-07: Cross-Camera Timeline Graph & Audio-Visual Alignment`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement multi-camera timeline synchronization and audio-visual cross-modal correlation. Align independent camera exhibits onto a unified UTC axis, estimate relative clock offsets, detect multi-camera coverage gaps, and leverage AFB/AVSC to verify acoustic continuity and SyncNet lip-sync during video freezes.
**4. Topics & Subtopics:**
- Multi-Camera Exhibit Preservation: Independent WORM vaulting and UUID assignment.
- UTC Normalization: Aligning multi-feed timelines using OSD clocks or visual anchor events.
- Relative Clock Offset Estimation: $\Delta t_{\text{cam1-cam2}} = t_{\text{cam1}} - t_{\text{cam2}}$.
- Trajectory Handoff Graph: Tracking subjects across adjacent camera fields of view.
- AFB / AVSC Audio Correlation: Acoustic power during video freezes and SyncNet lip-sync $S_{\text{sync}}$.
**5. Exact Tasks:**
1. Implement `MultiCameraCorrelator` in `src/ps05/engines/vista/cctv/temporal/multi_camera.py`.
2. Build timeline alignment graph connecting multiple video exhibits by case ID.
3. Compute relative clock offsets and detect spatial-temporal coverage discrepancies.
4. Integrate with AFB to extract audio RMS power and spectral flux during video freezes.
5. Integrate with AVSC SyncNet to evaluate lip synchronization on talking-head segments.
**6. Detailed Execution Workflow:**
Ingest Multi-Camera Exhibits -> Align to UTC via OSD Clocks -> Compute Relative Offsets -> Evaluate Trajectory Handoffs -> Correlate Demuxed Audio -> Check Lip-Sync -> Emit Cross-Evidence Graph.
**7. Technologies, Tools & Models:** NetworkX, ByteTrack, SyncNet, PyAV, Python 3.12.
**8. Prerequisites & Dependencies:** `VISTA-CFI-03`, `VISTA-CFI-06` completed; AVSC/AFB available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/cctv/temporal/multi_camera.py`
- `src/ps05/engines/vista/temporal/av_correlation.py`
- `tests/unit/test_cfi_cross_camera.py`
**10. Failure Cases & Risks:**
- False conflict when cameras cover non-overlapping areas: Mitigated via FOV topology checks.
**11. Security Considerations:** Multi-tenant case isolation; independent evidence preservation.
**12. Acceptance Criteria:**
- Correctly identifies 15-second coverage gap in secondary camera during verified incident.
- Flags audio continuation ($P_{\text{audio}} > -40\text{ dBFS}$) during video freeze interval.
**13. Definition of Done (DoD):** Multi-camera and AV correlation modules committed and passing tests.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-07-01** | Multi-Camera UTC Normalization | Synchronizes 3 independent camera timelines onto unified UTC axis | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-07-02** | Cross-Camera Coverage Gap Flagging | Accurately localizes missing 15s window in secondary camera feed | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-07-03** | Audio Continuity Across Freeze | Flags continuous ambient speech audio during 4-second video freeze | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-07-04** | AVSC SyncNet Lip-Sync Cross-Check | Lip-sync cross-correlation S_sync < 1.0 flags dubbed talking head | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-08: Unified Findings Synthesis & Examiner Review Workbench

**1. Phase ID & Title:** `VISTA-CFI-08: Unified Findings Synthesis & Examiner Review Workbench`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the cross-evidence finding synthesis engine, examiner interactive visualization workbench, and structured forensic reporting. Merge frame, packet, cadence, motion, bitstream, OSD clock, and cross-camera observations into Pydantic v2 `FrameIntegrityFinding` records; render interactive dual-timelines, cadence plots, and similarity heatmaps; export Section 65B/63 BSA certified dossiers.
**4. Topics & Subtopics:**
- Cross-Evidence Finding Synthesis: Multi-detector consensus and anti-averaging fusion.
- Interactive Dual-Timeline Canvas: Presentation order vs OSD clock visualization.
- Cadence & Duration Diagnostic Curves: Interactive plotting of $\Delta t_i$ and robust baselines.
- Multi-Scale Similarity Heatmaps: SSIM and pHash matrix visualization for duplicate loops.
- Adjacent Frame Side-by-Side Comparator: Non-destructive difference masks and overlays.
- Section 65B IEA / Section 63 BSA Legal Dossier: Cryptographic PDF report with SHA-256 bindings.
**5. Exact Tasks:**
1. Implement `TemporalFindingSynthesizer` in `src/ps05/engines/vista/temporal/fusion.py`.
2. Build FastAPI endpoints for timeline streaming, finding retrieval, and examiner adjudication.
3. Implement web visualization serializers for dual-timeline canvas, cadence plots, and heatmaps.
4. Implement Section 65B/63 BSA PDF report builder in `src/ps05/reporting/temporal_dossier.py`.
5. Connect examiner adjudication notes to the append-only CEIPL Merkle audit log.
**6. Detailed Execution Workflow:**
Aggregate Detector Findings -> Apply Fusion Logic -> Emit Pydantic v2 Findings -> Render Workbench UI -> Examiner Adjudicates -> Generate Signed Section 65B/63 BSA Certified PDF Dossier.
**7. Technologies, Tools & Models:** FastAPI, Pydantic v2, WeasyPrint, Jinja2, Matplotlib, React/TypeScript.
**8. Prerequisites & Dependencies:** `VISTA-CFI-00` through `VISTA-CFI-07` completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/vista/temporal/fusion.py`
- `src/ps05/reporting/temporal_dossier.py`
- `tests/unit/test_cfi_workbench_reporting.py`
**10. Failure Cases & Risks:**
- Over-averaging conflicting findings: Mitigated via strict anti-averaging rules preserving dissent.
**11. Security Considerations:** Examiner dispositions signed with Ed25519; immutable audit log.
**12. Acceptance Criteria:**
- Interactive dual-timeline renders $\ge 10,000$ frames with smooth $< 50\text{ ms}$ scrubbing latency.
- Certified PDF report compiles with bitstream checksums, frame numbers, and legal declarations.
**13. Definition of Done (DoD):** Synthesis engine, workbench API, and PDF dossier generator committed.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-08-01** | Multi-Detector Finding Fusion | Synthesizes 5 detector outputs into unified non-redundant findings | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-08-02** | Dual-Timeline & Cadence Plot API | FastAPI endpoint serves paginated timeline and cadence vectors | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-08-03** | Examiner Adjudication Logging | Examiner confirmation commits signed entry to append-only audit log | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-08-04** | Section 65B/63 BSA Dossier Generation | Generated PDF dossier validates against official Bihar Police template | `NOT_STARTED` | Awaits phase activation |

---

### Phase VISTA-CFI-09: Controlled Test Corpus, Benchmarking, Security & Release Validation

**1. Phase ID & Title:** `VISTA-CFI-09: Controlled Test Corpus, Benchmarking, Security & Release Validation`
**2. Current Status:** `PLANNED`
**3. Purpose:** Execute comprehensive release validation across a controlled 1,000-sample video test corpus. Evaluate event classification metrics (Precision, Recall, F1), temporal localisation ($tIoU$), sequence ordering (Kendall $\tau$), and hard-negative false-alarm rates ($\le 0.05$ false alarms/hour). Verify air-gap offline execution, memory ceilings, and release gate sign-off.
**4. Topics & Subtopics:**
- 1,000-Sample Test Corpus: 400 authentic controls, 600 controlled tampering derivatives.
- Event Classification Metrics: Precision, Recall, F1, confusion matrix per anomaly category.
- Temporal Localisation Evaluation: Interval $tIoU$ and boundary error $\Delta t_{\text{boundary}}$.
- Hard-Negative Robustness: VFR jitter, B-frames, PTZ camera panning, static scenes, natural cuts.
- Security & Air-Gap Audit: Verification of $\le 4\text{ GB}$ RAM cap, zero network egress, license compliance.
**5. Exact Tasks:**
1. Implement synthetic tampering generator in `tests/fixtures/temporal_corpus_generator.py`.
2. Generate 600 controlled derivatives (deletions, duplications, insertions, freezes, reorderings).
3. Execute automated benchmark evaluation suite across all 1,000 corpus samples.
4. Compute event-level metrics, $tIoU$, Kendall $\tau$, and false alarm rates per hour.
5. Execute air-gapped execution verification with network interfaces disabled.
**6. Detailed Execution Workflow:**
Generate Test Corpus -> Execute Full CFITSA Pipeline -> Evaluate Classification & tIoU -> Benchmark Hard Negatives -> Run Memory/Security Audit -> Sign Release Gate Manifest.
**7. Technologies, Tools & Models:** pytest, NumPy, SciPy, synthetic video generator, cgroups harness.
**8. Prerequisites & Dependencies:** `VISTA-CFI-00` through `VISTA-CFI-08` completed.
**9. Expected Files, Artifacts & Contracts:**
- `tests/fixtures/temporal_corpus_generator.py`
- `tests/integration/test_cfi_benchmark_suite.py`
- `reports/validation/cfitsa_release_benchmark_report.json`
**10. Failure Cases & Risks:**
- False-alarm burst on PTZ camera pans: Mitigated by tuning affine motion compensation thresholds.
**11. Security Considerations:** 100% offline air-gap validation; memory ceiling enforcement.
**12. Acceptance Criteria:**
- Event classification $F1 \ge 0.90$ across missing, duplicate, inserted, freeze, and reorder categories.
- Mean temporal localisation $tIoU \ge 0.85$ on continuous tampering intervals.
- False alarm rate $\le 0.05$ alarms per video-hour on authentic hard-negative controls.
- 100% test pass in air-gapped environment with network disabled.
**13. Definition of Done (DoD):** Benchmark report signed, test suite passing, release gate approved.
**14. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **VISTA-CFI-CP-09-01** | 1,000-Sample Test Corpus Generation | Complete corpus generated with bit-exact frame ground-truth maps | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-09-02** | Anomaly Classification & tIoU Benchmark | F1 >= 0.90 and tIoU >= 0.85 across all 5 primary anomaly categories | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-09-03** | Hard-Negative False Alarm Rate Audit | False alarms <= 0.05 / hour on VFR, PTZ, and static camera controls | `NOT_STARTED` | Awaits phase activation |
| **VISTA-CFI-CP-09-04** | Air-Gap & Memory Ceiling Sign-Off | Pipeline executes with zero network calls; RAM <= 4 GB under load | `NOT_STARTED` | Awaits phase activation |

---
## 5. Dedicated Image Forensics Engineering Playbook (AIF-A0 through AIF-A15)

The Advanced Image Forensics (AIF) engineering roadmap defines sixteen sequential, research-oriented, and cryptographically grounded implementation phases. Each phase provides an exhaustive engineering specification with verifiable completion criteria and independent checkpoint tables:

### Phase AIF-A0: AIF Architecture Baseline, Repository Audit & Standards Integration

**Status:** `PLANNED`

**1. Purpose:**
Establish an empirical, research-backed architecture baseline for the Advanced Image Forensics (AIF) subsystem, verify existing codebase assets, enforce legal evidentiary standards (Section 65B IEA / Section 63 BSA), and establish strict module boundaries.

**2. Topics & Subtopics:**
Repository inspection, Archify integration status audit, file validation threat model, legal compliance boundaries, AIF engine directory scaffold, dependency license review.

**3. Modules Covered:**
AIF Core, IVE, IRE, AIM, FPA, CEIPL Shared Cryptographic Layer.

**4. Exact Tasks:**
1. Perform comprehensive audit of repository tree, verifying that existing AURAS audio engines (ARE, MVSI, ADDE) and VISTA video engines remain completely untouched.
2. Audit Archify integration status; document that Archify CLI is not in system PATH and operates via static JSON IR schema in archify.config.json.
3. Establish module boundary contracts between IVE (Visual Evidence), IRE (Reverse Engineering), AIM (Manipulation & Steganography), and FPA (Biometric Face Module).
4. Formulate the AIF Threat Model addressing decompression bombs, malformed header exploits, adversarial generative perturbations, and privacy-violating biometric queries.
5. Design Python packaging structure under `src/ps05/engines/image/` and `src/ps05/core/crypto/` with clean interface abstractions.

**5. Execution Workflow:**
Execute automated file checks -> Audit Archify config -> Create directory package scaffold -> Draft interface contracts -> Validate threat model -> Formulate baseline checkpoints.

**6. Tools & Technologies:**
Python 3.12, git, archify.config.json, pytest, Pydantic v2.

**7. Prerequisites & Dependencies:**
Phase 0 Platform Architecture baseline completed; existing AURAS and VISTA documentation intact.

**8. Expected Artifacts:**
`src/ps05/engines/image/__init__.py`, `src/ps05/engines/image/common/schemas.py`, `tests/unit/test_aif_baseline.py`.

**9. Validation Plan:**
Verify directory trees, ensure clean imports without cyclic dependencies, and confirm that all existing test suites pass without regression.

**10. Failure Cases & Risks:**
Accidental coupling between image decoders and shared core; mitigated by strict Pydantic contract layer.

**11. Security Considerations:**
Enforce zero-trust parser execution; untrusted file bytes must never be ingested by system-level decoders without sandbox isolation.

**12. Acceptance Criteria:**
Clean package hierarchy established; interface schemas defined; Archify integration status truthfully documented.

**13. Definition of Done:**
Directory tree scaffolded, Pydantic schemas compiled, threat model reviewed, all 4 checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF0-CP-01** | Repository & Subsystem Isolation Audit | Automated scan confirms zero AURAS/VISTA code altered | `NOT_STARTED` | No audio/video files modified |
| **AIF0-CP-02** | Archify Integration Status Verification | Documentation truthfully reflects offline JSON IR status | `NOT_STARTED` | Zero claim of fictional CLI output |
| **AIF0-CP-03** | AIF Package Boundary Contract Review | Pydantic abstract base classes compile cleanly | `NOT_STARTED` | Zero cyclic import dependencies |
| **AIF0-CP-04** | AIF Forensic Threat Model Formulation | Documented STRIDE defenses for image ingestion | `NOT_STARTED` | Covers decompression bombs & polyglots |

---

### Phase AIF-A1: Shared Evidence Contracts & Cryptographic Foundation (CEIPL Core)

**Status:** `PLANNED`

**1. Purpose:**
Implement the shared Cryptographic Evidence Integrity & Provenance Layer (CEIPL) direct pre-decode dual-hasher, RFC 8785 canonical JSON serializer, WORM storage vault, and append-only custody event structure.

**2. Topics & Subtopics:**
Direct byte-stream hashing, FIPS 180-4 SHA-256, FIPS 202 SHA3-512, POSIX 0400 WORM write-blocking, RFC 8785 Canonical JSON Serialization (JCS), custody event schema.

**3. Modules Covered:**
`ps05.core.crypto.direct_hasher`, `ps05.core.crypto.canonical_json`, `ps05.core.storage`.

**4. Exact Tasks:**
1. Implement chunked (64KB block) streaming dual-hasher calculating SHA-256 and SHA3-512 directly from raw seized socket stream before disk write or decoding.
2. Implement POSIX 0400 read-only file permission locking and S3 Object Lock compliance layer to guarantee immutable WORM vault storage.
3. Implement deterministic RFC 8785 Canonical JSON Serialization (JCS) library for exhibit manifests.
4. Define relational schema and SQLAlchemy models for `custody_events` enforcing append-only hash-chained event links.
5. Build comprehensive test vector suite validating hash calculation against known NIST CAVP vectors.

**5. Execution Workflow:**
Stream bytes -> Accumulate SHA-256/SHA3-512 -> Write raw vault -> Lock POSIX 0400 -> Build RFC 8785 manifest -> Commit custody event -> Verify bitstream equality.

**6. Tools & Technologies:**
Python `hashlib`, `canonicaljson`, `cryptography`, PostgreSQL 15, S3 Object Lock.

**7. Prerequisites & Dependencies:**
AIF-A0 baseline approved; database migrations initialized.

**8. Expected Artifacts:**
`src/ps05/core/crypto/direct_hasher.py`, `src/ps05/core/crypto/canonical_json.py`, `tests/unit/test_ceipl_hasher.py`.

**9. Validation Plan:**
Feed 100 test vectors with known SHA-256 digests; assert zero discrepancy; verify POSIX 0400 file permissions prevent modification (`chmod -w`).

**10. Failure Cases & Risks:**
File system caching concealing modification; mitigated by explicit flush and direct sync I/O.

**11. Security Considerations:**
Enforce strict separation between raw seized exhibit bytes and all derived analysis representations.

**12. Acceptance Criteria:**
Dual-hasher computes matching digests; WORM vault write-blocks correctly; canonical JSON produces identical bytes across platforms.

**13. Definition of Done:**
All hasher and canonicalization tests pass with 100% code coverage; custody event table indexed; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF1-CP-01** | Pre-Decode Dual-Hashing Bitstream Parity | NIST test vectors match bit-for-bit with OpenSSL SHA-256 | `NOT_STARTED` | Evaluated on 1KB to 1GB files |
| **AIF1-CP-02** | WORM Storage Vault Permission Enforcement | Write attempts to locked exhibit return EACCES (Permission Denied) | `NOT_STARTED` | POSIX 0400 and S3 Compliance mode |
| **AIF1-CP-03** | RFC 8785 Canonical JSON Determinism | Randomized dictionary keys produce identical UTF-8 byte hashes | `NOT_STARTED` | Compliant with RFC 8785 test suite |
| **AIF1-CP-04** | Append-Only Custody Chain Integrity | Tampering with row $i$ breaks hash link $H_{i+1}$ | `NOT_STARTED` | Detects row deletion or modification |

---

### Phase AIF-A2: Secure Image Intake, File Validation & Universal Profiling (IVE-01)

**Status:** `PLANNED`

**1. Purpose:**
Provide safe, sandboxed ingestion and structural profiling of seized digital image exhibits, enforcing strict decompression bomb quotas and rejecting polyglot binaries.

**2. Topics & Subtopics:**
Magic byte detection (`python-magic`), Pillow safety limits (`Image.MAX_IMAGE_PIXELS = 128_000_000`), subprocess memory cgroups (2GB RAM, 30s timeout), universal container profiling, colour space detection.

**3. Modules Covered:**
`ps05.engines.image.common.safe_decode`, `ps05.engines.image.common.profiling`.

**4. Exact Tasks:**
1. Implement `python-magic` signature validator to identify real image formats (JPEG, PNG, TIFF, WebP, HEIC, BMP, camera RAW) regardless of filename extension.
2. Configure Pillow decompression bomb protection: enforce hard ceiling at 128 Megapixels; raise `DECOMPRESSION_BOMB_PREVENTED` on violations.
3. Build isolated decoding subprocess harness with POSIX cgroups capping memory to 2GB and execution time to 30 seconds.
4. Extract universal profile: dimensions, pixel count, aspect ratio, bit depth, colour mode, colour space, orientation tag, alpha channel, and frame count.
5. Build malformed image test suite containing corrupt markers, truncated streams, and extreme dimension headers.

**5. Execution Workflow:**
Receive seized bytes -> Check magic bytes -> Spawn isolated subprocess -> Enforce 128MP limit -> Parse metadata profile -> Write `image_exhibits` DB record.

**6. Tools & Technologies:**
`python-magic`, Pillow 10.3.0, OpenCV (headless), resource limits (`resource` module / cgroups).

**7. Prerequisites & Dependencies:**
AIF-A1 shared cryptographic foundation completed.

**8. Expected Artifacts:**
`src/ps05/engines/image/common/safe_decode.py`, `src/ps05/engines/image/common/profiling.py`, `tests/unit/test_ive_safe_decode.py`.

**9. Validation Plan:**
Ingest 50 malformed and bomb image fixtures; assert 100% catch rate without crashing host worker; assert memory stays under 2GB.

**10. Failure Cases & Risks:**
Zero-day vulnerabilities in underlying C libraries (libjpeg, libpng); mitigated by sandboxed worker processes.

**11. Security Considerations:**
Never execute embedded scripts or metadata payloads; isolate decoders in unprivileged sub-processes.

**12. Acceptance Criteria:**
Real format correctly extracted; decompression bombs prevented; comprehensive profile stored in PostgreSQL.

**13. Definition of Done:**
Safe decoding harness operational; malformed test suite passing; all 4 checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF2-CP-01** | Magic Byte Format Identification | Images with spoofed extensions correctly identified by real magic bytes | `NOT_STARTED` | Tested on renamed .exe and .zip |
| **AIF2-CP-02** | Decompression Bomb Quota Enforcement | 1-Gigapixel sparse PNG blocked with DECOMPRESSION_BOMB_PREVENTED | `NOT_STARTED` | Memory stays under 512MB |
| **AIF2-CP-03** | Decoder Subprocess Resource Isolation | Worker timeout (30s) and memory cap (2GB) enforced via cgroups | `NOT_STARTED` | Process killed safely on runaway CPU |
| **AIF2-CP-04** | Universal Ingestion Profile Schema Integrity | `image_exhibits` table populated with verified dimensions & colour space | `NOT_STARTED` | Validated on 10 image formats |

---

### Phase AIF-A3: Hierarchical Image Evidence Taxonomy & Visual Classification (IVE-02 & IVE-03)

**Status:** `PLANNED`

**1. Purpose:**
Implement a versioned, 150-category hierarchical taxonomy covering forensic and evidentiary domains, coupled with a multi-label classification pipeline for scene triage and priority flagging.

**2. Topics & Subtopics:**
15 parent forensic domains, 150 leaf classes, multi-label classification, SigLIP (ViT-SO400M) / CLIP embeddings, temperature calibration, triage alert indicators.

**3. Modules Covered:**
`ps05.engines.image.ive.taxonomy`, `ps05.engines.image.ive.classifier`.

**4. Exact Tasks:**
1. Implement relational database schema and registry for the 15-parent, 150-leaf category taxonomy (`image_taxonomy_categories`).
2. Establish formal inclusion/exclusion criteria, model compatibility flags, and validation states per taxonomy label.
3. Implement multi-label zero-shot and fine-tuned visual classification pipeline using SigLIP (ViT-SO400M) visual backbone.
4. Implement temperature scaling and Platt calibration to produce calibrated category probabilities $p_c \in [0, 1]$.
5. Build triage alert router identifying urgent investigative categories (e.g. violent incidents, weapons, forensic trauma) as prioritization flags.

**5. Execution Workflow:**
Load image exhibit -> Resample to $336\imes 336$ normalized tensor -> Forward pass SigLIP -> Calibrate logits -> Filter by threshold -> Store taxonomy annotations.

**6. Tools & Technologies:**
PyTorch 2.3, Hugging Face `transformers` (SigLIP / CLIP), scikit-learn (calibration).

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational; taxonomy relational tables created.

**8. Expected Artifacts:**
`src/ps05/engines/image/ive/taxonomy.py`, `src/ps05/engines/image/ive/classifier.py`, `tests/benchmarks/test_ive_taxonomy.py`.

**9. Validation Plan:**
Evaluate classifier across test splits for all 15 domains; assert Macro-F1 $\ge 0.82$; verify calibration curve linearity.

**10. Failure Cases & Risks:**
Conflating visual triage flags with automated legal conclusions; mitigated by mandatory disclaimer strings.

**11. Security Considerations:**
Sanitize taxonomy query inputs; prevent prompt injection in visual-language reasoning descriptions.

**12. Acceptance Criteria:**
150 categories indexed; multi-label probabilities calibrated; triage alerts flag urgent evidence categories.

**13. Definition of Done:**
Taxonomy loaded, classifier inference operational, calibration verified, checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF3-CP-01** | 150-Category Taxonomy Schema & Registry | All 15 domains and 150 leaf categories seeded in database | `NOT_STARTED` | Version 1.0.0 taxonomy locked |
| **AIF3-CP-02** | Multi-Label Classification Pipeline | SigLIP extracts multi-label predictions across test images | `NOT_STARTED` | Macro-F1 >= 0.82 on test split |
| **AIF3-CP-03** | Probability Temperature Calibration | Expected Calibration Error (ECE) < 0.06 on validation split | `NOT_STARTED` | Platt scaling parameters fitted |
| **AIF3-CP-04** | Forensic Triage Alerting Router | Weapons and trauma categories correctly raise triage alert flags | `NOT_STARTED` | Visual triage distinct from verdict |

---

### Phase AIF-A4: Object Detection, Instance Segmentation & People Counting (IVE-04 & IVE-05)

**Status:** `PLANNED`

**1. Purpose:**
Deploy high-resolution object detection, zero-shot instance segmentation (SAM 2), and occlusion-aware people counting with high-resolution tiling and coordinate transform tracking.

**2. Topics & Subtopics:**
YOLOv8x / YOLOv10x detectors, SAM 2 instance masks, $1024\imes 1024$ overlapping tiling, NMS boundary suppression, dual-head people counting, crowd density estimation.

**3. Modules Covered:**
`ps05.engines.image.ive.detector`, `ps05.engines.image.ive.segmentor`, `ps05.engines.image.ive.people_count`.

**4. Exact Tasks:**
1. Implement YOLOv8x/v10x object detection pipeline mapped to forensic taxonomy categories.
2. Implement SAM 2 (Segment Anything 2) promptable instance segmentation to generate precise polygon masks.
3. Implement high-resolution tiling dispatcher: partition images $> 2048\imes 2048$ into $1024\imes 1024$ tiles with 128px overlap; merge boxes via NMS.
4. Record linear affine coordinate mappings in Derived Artifact DAG to guarantee pixel-accurate projection back to original exhibit.
5. Implement occlusion-aware people counter combining head-box and full-body detectors; resolve overlaps via Hungarian matching.

**5. Execution Workflow:**
Tile high-res image -> Parallel YOLO & SAM 2 inference -> NMS cross-tile suppression -> Map coordinates to parent -> Execute people counter -> Store findings.

**6. Tools & Technologies:**
`ultralytics` (YOLOv8/v10), `segment-anything-2`, OpenCV, NumPy.

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational; GPU worker nodes configured.

**8. Expected Artifacts:**
`src/ps05/engines/image/ive/detector.py`, `src/ps05/engines/image/ive/segmentor.py`, `src/ps05/engines/image/ive/people_count.py`, `tests/benchmarks/test_ive_detection.py`.

**9. Validation Plan:**
Evaluate on COCO and CrowdHuman benchmark splits; assert mAP@50 $\ge 0.65$; assert people count MAE $\le 1.8$ on crowds under 30 persons.

**10. Failure Cases & Risks:**
False positive detections on mannequins and posters; mitigated by 2D frequency texture depth check.

**11. Security Considerations:**
Enforce worker memory quotas ($\le 8\text{GB}$ VRAM); prevent GPU Out-Of-Memory errors during high-res tiling.

**12. Acceptance Criteria:**
Bounding boxes and masks correctly mapped to parent image; people count separated from face count.

**13. Definition of Done:**
Detection, segmentation, and people counting operational with full test suite passing; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF4-CP-01** | Forensic Object Detection Engine | YOLOv8x identifies evidence objects with mAP@50 >= 0.65 | `NOT_STARTED` | Evaluated on standard splits |
| **AIF4-CP-02** | SAM 2 Polygon Instance Segmentation | Precise object boundary masks extracted and stored as SVG/polygons | `NOT_STARTED` | Zero loss of boundary fidelity |
| **AIF4-CP-03** | High-Resolution Tiling & DAG Mapping | Coordinate transform maps tile detections back to parent with zero drift | `NOT_STARTED` | Affine error < 0.001 pixels |
| **AIF4-CP-04** | Occlusion-Aware People Counting | People count accurately separated from face count; MAE <= 1.8 | `NOT_STARTED` | Evaluated on CrowdHuman split |

---

### Phase AIF-A5: FPA Face, Portrait & Biometric Evidence Analysis (IVE-06 & IVE-07)

**Status:** `PLANNED`

**1. Purpose:**
Implement the shared Face, Portrait & Biometric Evidence Analysis (FPA) module, supporting multi-scale face detection, 468 3D facial landmarks, face quality gating, and authorized 1:1 ArcFace reference comparison.

**2. Topics & Subtopics:**
RetinaFace / SCRFD face detection, MediaPipe 468-point 3D facial mesh, head pose estimation (solvePnP yaw/pitch/roll), blur and occlusion metrics, 1:1 ArcFace / MagFace feature extraction, judicial case token gating.

**3. Modules Covered:**
`ps05.engines.image.fpa.detector`, `ps05.engines.image.fpa.landmarks`, `ps05.engines.image.fpa.quality`, `ps05.engines.image.fpa.matcher`.

**4. Exact Tasks:**
1. Implement RetinaFace / SCRFD detector extracting face bounding boxes across micro-faces ($\ge 20\text{px}$) and high-res portraits.
2. Implement MediaPipe Face Landmarker extracting 468 3D landmark coordinates.
3. Implement face quality scoring evaluating Laplacian blur variance, illumination symmetry, and head pose angles.
4. Enforce strict biometric privacy gating: automated 1:N searching prohibited; 1:1 feature extraction enabled ONLY when authorized `case_token` is present.
5. Implement ArcFace (IResNet-100) / MagFace 512-dimensional embedding extraction and cosine similarity comparison with suspect reference mugshot.

**5. Execution Workflow:**
Detect faces -> Gate by quality -> Extract 468 landmarks -> Check case authorization token -> (If authorized) Extract 512-d embedding -> Compute cosine distance -> Store encrypted blob.

**6. Tools & Technologies:**
RetinaFace, `mediapipe`, `insightface` (ArcFace), OpenCV solvePnP, AES-256-GCM.

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational; biometric privacy access control layer configured.

**8. Expected Artifacts:**
`src/ps05/engines/image/fpa/detector.py`, `src/ps05/engines/image/fpa/landmarks.py`, `src/ps05/engines/image/fpa/matcher.py`, `tests/unit/test_fpa_biometrics.py`.

**9. Validation Plan:**
Evaluate face detection recall on WIDER FACE (Hard split $\ge 88\%$); verify 1:1 ArcFace cosine similarity on LFW dataset (Accuracy $\ge 99.2\%$).

**10. Failure Cases & Risks:**
Unconstitutional biometric mass surveillance; mitigated by cryptographic case authorization token requirement.

**11. Security Considerations:**
Raw biometric embeddings encrypted with AES-256-GCM; never exported in unencrypted reports.

**12. Acceptance Criteria:**
Faces detected, landmarks extracted, quality gated, and 1:1 comparison executed strictly under valid case token.

**13. Definition of Done:**
FPA module fully integrated; biometric privacy tests passing; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF5-CP-01** | RetinaFace Multi-Scale Face Detection | High recall on micro-faces and portraits (WIDER FACE Hard >= 88%) | `NOT_STARTED` | Bboxes normalized to [0, 1] |
| **AIF5-CP-02** | MediaPipe 468-Point 3D Facial Mesh | Complete facial topology extracted with yaw/pitch/roll pose angles | `NOT_STARTED` | Pose angles within +/- 2 deg error |
| **AIF5-CP-03** | Face Quality Gating & Degradation Tagging | Severely blurred or occluded faces flagged as unsuitable for biometrics | `NOT_STARTED` | Blur threshold < 0.85 enforced |
| **AIF5-CP-04** | Authorized 1:1 ArcFace Comparison Gate | Biometric comparison blocked without valid judicial CaseAuthorizationToken | `NOT_STARTED` | Zero unauthorized feature storage |

---

### Phase AIF-A6: Document Layout Analysis, Quadrilateral Rectification & OCR Engine (IVE-08)

**Status:** `PLANNED`

**1. Purpose:**
Provide specialized forensics for questioned documents, official seals, and signatures, including convex hull quadrilateral rectification and multilingual OCR across Indian scripts.

**2. Topics & Subtopics:**
Canny edge detection, convex hull polygon approximation, $3\imes 3$ perspective transformation matrix, PaddleOCR Indian script models (Hindi, Bhojpuri, Maithili, Bengali, English), seal and stamp region detection.

**3. Modules Covered:**
`ps05.engines.image.ive.ocr_engine`, `ps05.engines.image.common.transforms`.

**4. Exact Tasks:**
1. Implement document boundary localization using Canny edge filtering and convex hull 4-corner polygon approximation.
2. Compute perspective homography matrix $H_{\text{persp}} \in \mathbb{R}^{3\imes 3}$ and warp document to normalized rectangular plane.
3. Integrate PaddleOCR text recognition supporting Devanagari (Hindi, Maithili, Bhojpuri), Bengali, and English scripts.
4. Implement official seal, rubber stamp, and handwritten signature region localization.
5. Register rectified document as child artifact in Derived Artifact DAG with complete affine transform parameters.

**5. Execution Workflow:**
Detect document corners -> Compute perspective warp -> Rectify image -> Execute PaddleOCR -> Localize seals/signatures -> Store extracted text and coordinates.

**6. Tools & Technologies:**
OpenCV (`findContours`, `getPerspectiveTransform`), PaddleOCR 2.7.3, Tesseract 5.

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational; PaddleOCR language models downloaded.

**8. Expected Artifacts:**
`src/ps05/engines/image/ive/ocr_engine.py`, `tests/benchmarks/test_ive_ocr.py`.

**9. Validation Plan:**
Evaluate OCR accuracy on scanned legal contracts and FIRs; assert Character Error Rate (CER) $\le 4.5\%$ on clean scans.

**10. Failure Cases & Risks:**
Perspective rectification distortion on non-planar (folded/curved) documents; report distortion warning when non-linear.

**11. Security Considerations:**
Sanitize OCR recognized text strings to prevent SQL/XSS injection during report compilation.

**12. Acceptance Criteria:**
Document rectified to flat plane; Indian script text extracted; seals and signatures localized.

**13. Definition of Done:**
Document rectification and multilingual OCR operational; benchmarks verified; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF6-CP-01** | Document Quadrilateral Corner Detection | 4 corners of document boundary accurately localized via convex hull | `NOT_STARTED` | Corner error < 3 pixels |
| **AIF6-CP-02** | Planar Perspective Rectification Warp | Homography matrix transforms skewed document to rectangular plane | `NOT_STARTED` | DAG records transform matrix H |
| **AIF6-CP-03** | Multilingual Indian Script PaddleOCR | Recognizes Hindi, English, and regional Indian scripts with CER <= 4.5% | `NOT_STARTED` | Outputs text + bbox confidence |
| **AIF6-CP-04** | Official Seal & Signature Localization | Detects circular/oval rubber stamps and handwritten signature zones | `NOT_STARTED` | Tagged with bounding coordinates |

---

### Phase AIF-A7: Metadata Deep Extraction & Signal Reverse Engineering (IRE-01 & IRE-02)

**Status:** `PLANNED`

**1. Purpose:**
Perform deep container, EXIF, XMP, IPTC, and ICC metadata inspection, combined with 2D Fast Fourier Transform (FFT) and Discrete Cosine Transform (DCT) signal analysis to detect processing traces.

**2. Topics & Subtopics:**
ExifTool parser wrapper, DQT Quantization Tables, 2D FFT magnitude spectrum, periodic resampling peaks, DCT block coefficient variance, timestamp discrepancy checks.

**3. Modules Covered:**
`ps05.engines.image.ire.exif_deep`, `ps05.engines.image.ire.signal_2d`.

**4. Exact Tasks:**
1. Implement sandboxed ExifTool wrapper extracting full tag dictionary across EXIF, MakerNotes, IPTC, and XMP blocks.
2. Extract JPEG Quantization Tables (Luminance and Chrominance) and compare against catalog of 20,000 camera and editor profiles.
3. Implement 2D Fast Fourier Transform on grayscale luminance; compute centered log-magnitude spectrum to detect periodic resampling spikes.
4. Analyze $8\imes 8$ block DCT coefficient histograms for truncation and double-quantization periodicity.
5. Execute internal timestamp cross-validation: `DateTimeOriginal` vs `DateTimeDigitized` vs `FileModifyDate`.

**5. Execution Workflow:**
Run ExifTool -> Parse DQT markers -> Compute 2D FFT spectrum -> Analyze DCT histograms -> Check timestamp consistency -> Store findings.

**6. Tools & Technologies:**
ExifTool 12.84, NumPy, SciPy (2D FFT), Pillow.

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational; ExifTool binary vendored.

**8. Expected Artifacts:**
`src/ps05/engines/image/ire/exif_deep.py`, `src/ps05/engines/image/ire/signal_2d.py`, `tests/unit/test_ire_metadata.py`.

**9. Validation Plan:**
Verify extraction against 100 reference images from 20 camera models; assert 100% EXIF tag parity with official ExifTool CLI.

**10. Failure Cases & Risks:**
Over-interpreting editing software tags as proof of malicious manipulation; mitigated by strict evidentiary disclaimer.

**11. Security Considerations:**
Sanitize all ExifTool command-line arguments to prevent shell command injection (`-` flag escaping).

**12. Acceptance Criteria:**
EXIF/XMP tags parsed; DQT tables cataloged; 2D FFT spectrum generated; timestamp anomalies flagged.

**13. Definition of Done:**
Metadata and signal analysis modules operational; unit tests passing; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF7-CP-01** | ExifTool Deep Tag Extraction | Recursively extracts EXIF, MakerNotes, XMP, and IPTC blocks safely | `NOT_STARTED` | Zero shell injection risk |
| **AIF7-CP-02** | JPEG Quantization Table Profiling | Extracts DQT luminance/chrominance tables and matches camera profile | `NOT_STARTED` | Identifies non-standard matrices |
| **AIF7-CP-03** | 2D FFT Frequency Magnitude Spectrum | Computes log-magnitude FFT spectrum and flags periodic resampling peaks | `NOT_STARTED` | Detects affine interpolation grids |
| **AIF7-CP-04** | Timestamp Discrepancy Cross-Validation | Flags timeline contradictions between Original, Digitized, and Modify dates | `NOT_STARTED` | Deterministic consistency verdict |

---

### Phase AIF-A8: Classical Computer Vision & Geometric Forensics (IRE-03)

**Status:** `PLANNED`

**1. Purpose:**
Deploy classical computer vision algorithms for edge detection, structural contour analysis, Hough line/circle alignment, and SIFT/ORB keypoint matching with RANSAC homography estimation.

**2. Topics & Subtopics:**
Canny edge detection with Otsu thresholding, Sobel/Scharr gradients, Laplacian focus measures, Hough transforms, SIFT/ORB feature matching, RANSAC homography estimation, residual difference maps.

**3. Modules Covered:**
`ps05.engines.image.ire.geom_cv`.

**4. Exact Tasks:**
1. Implement Canny edge detection with automated Otsu dual-thresholding and Sobel/Scharr gradient directionality.
2. Implement Hough Line and Circle transforms for architectural structure, ballistic trajectory, and tire-track alignment.
3. Implement SIFT and ORB multi-scale feature detection with $k$-NN descriptor matching ($d_1 / d_2 < 0.70$).
4. Implement RANSAC homography estimation to align questioned exhibits with authorized physical reference photographs.
5. Compute pixel-level absolute residual maps $\Delta = |I_Q - \mathcal{W}(I_R, H)|$ and local SSIM correlation.

**5. Execution Workflow:**
Extract edges/gradients -> Detect SIFT/ORB features -> Estimate RANSAC homography -> Warp reference -> Compute residual map -> Store alignment artifact.

**6. Tools & Technologies:**
OpenCV (headless) 4.9.0, NumPy, SciPy.

**7. Prerequisites & Dependencies:**
AIF-A7 signal analysis operational.

**8. Expected Artifacts:**
`src/ps05/engines/image/ire/geom_cv.py`, `tests/unit/test_ire_geom_cv.py`.

**9. Validation Plan:**
Evaluate RANSAC homography on synthetic rotated/scaled image pairs; assert reprojection RMSE $\le 1.2\text{px}$.

**10. Failure Cases & Risks:**
Treating Canny edges or SIFT matches as proof of tampering; mitigated by framing outputs strictly as geometric properties.

**11. Security Considerations:**
Enforce bounded RANSAC iterations ($\le 5000$) to prevent thread hanging on degenerate point clouds.

**12. Acceptance Criteria:**
Edges localized; homography estimated; reference aligned; residual difference map generated.

**13. Definition of Done:**
Classical CV module operational; geometric alignment verified; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF8-CP-01** | Canny Edge & Gradient Directionality | Extracts sub-pixel edges and Sobel gradients with adaptive thresholding | `NOT_STARTED` | Noise filtered via Gaussian kernel |
| **AIF8-CP-02** | Hough Line & Circle Alignment | Detects rectilinear architectural boundaries and circular impact marks | `NOT_STARTED` | Stores vector line equations |
| **AIF8-CP-03** | SIFT / ORB Keypoint RANSAC Homography | Estimates 3x3 homography matrix aligning questioned and reference photos | `NOT_STARTED` | Reprojection RMSE <= 1.2 pixels |
| **AIF8-CP-04** | Residual Difference & SSIM Map | Computes absolute pixel residual map highlighting localized discrepancies | `NOT_STARTED` | Stored as normalized heatmap artifact |

---

### Phase AIF-A9: Copy-Move Forgery Localization & Camera Sensor Forensics (IRE-04 & IRE-05)

**Status:** `PLANNED`

**1. Purpose:**
Localize duplicated copy-move image regions via keypoint and block-based matching, and implement Photo-Response Non-Uniformity (PRNU) sensor noise extraction to associate images with camera sensors.

**2. Topics & Subtopics:**
SIFT keypoint DBSCAN clustering, DCT block matching, affine transformation consistency, Mihcak wavelet denoising, PRNU sensor noise fingerprinting, normalized cross-correlation (NCC).

**3. Modules Covered:**
`ps05.engines.image.ire.cmfd`, `ps05.engines.image.ire.prnu_sensor`.

**4. Exact Tasks:**
1. Implement dual-branch Copy-Move Forgery Detection (CMFD): keypoint-based SIFT matching with DBSCAN spatial clustering and block-based DCT matching.
2. Generate source and destination polygon bounding boxes enclosing cloned and pasted image regions.
3. Implement Mihcak wavelet denoising filter to extract sensor noise residual $W = I - F(I)$.
4. Implement Normalized Cross-Correlation (NCC) against camera reference fingerprint $K_{\text{ref}}$ from 25 flat-field images.
5. Explicitly document PRNU degradation under social media compression (WhatsApp, Facebook) and state verification limitations.

**5. Execution Workflow:**
Extract SIFT keypoints -> Match $k$-NN -> Cluster DBSCAN -> Verify affine consistency -> Extract wavelet noise -> Correlate PRNU -> Store polygon masks.

**6. Tools & Technologies:**
OpenCV, `PyWavelets` 1.6.0, scikit-learn (DBSCAN), FAISS.

**7. Prerequisites & Dependencies:**
AIF-A8 classical vision operational; reference flat photos available for PRNU.

**8. Expected Artifacts:**
`src/ps05/engines/image/ire/cmfd.py`, `src/ps05/engines/image/ire/prnu_sensor.py`, `tests/benchmarks/test_ire_cmfd.py`.

**9. Validation Plan:**
Evaluate CMFD on CoMoFoD benchmark; assert detection recall $\ge 90\%$; test PRNU correlation on native camera stills ($
ho > 0.15$).

**10. Failure Cases & Risks:**
PRNU false matches on images with shared ISP scene processing; mitigated by high significance threshold ($p < 0.001$).

**11. Security Considerations:**
Enforce spatial distance thresholds ($r > 30\text{px}$) to eliminate self-matching keypoint trivial loops.

**12. Acceptance Criteria:**
Cloned polygons localized; PRNU correlation calculated with legal limitations noted.

**13. Definition of Done:**
CMFD and PRNU modules operational; benchmark evaluations recorded; checkpoints completed.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF9-CP-01** | Keypoint-Based SIFT DBSCAN CMFD | Localizes cloned patches with spatial separation r > 30px (Recall >= 90%) | `NOT_STARTED` | Evaluated on CoMoFoD dataset |
| **AIF9-CP-02** | Block-Based DCT Texture CMFD | Detects smooth duplicated regions lacking high-contrast keypoints | `NOT_STARTED` | Blocks sorted via lexicographic index |
| **AIF9-CP-03** | Wavelet Noise Residual Extraction | Mihcak filter separates high-frequency PRNU sensor noise from scene | `NOT_STARTED` | Stores noise artifact in DAG |
| **AIF9-CP-04** | PRNU Sensor Fingerprint Correlation | Computes NCC correlation rho against suspect camera reference flats | `NOT_STARTED` | States degradation on compressed media |

---

### Phase AIF-A10: AI-Generated Image Detection & Generative Inpainting Localization (AIM-01 & AIM-02)

**Status:** `PLANNED`

**1. Purpose:**
Deploy an independent, multi-branch architecture to detect fully synthetic AI-generated images, and implement dense pixel-level inpainting localization using TruFor and CAT-Net.

**2. Topics & Subtopics:**
Multi-branch classifier (ResNet50 spatial head, 2D FFT Fourier head, SigLIP foundation head), Platt scaling calibration, detector disagreement warning, TruFor RGB+noise inpainting localization, CAT-Net DCT stream.

**3. Modules Covered:**
`ps05.engines.image.aim.ai_detect`, `ps05.engines.image.aim.inpaint_loc`.

**4. Exact Tasks:**
1. Implement multi-branch AI image classifier combining spatial convolutional features, 2D FFT spectral falloff, and SigLIP embeddings.
2. Calibrate model logits using Platt scaling fitted on diverse generative engines (Stable Diffusion, Midjourney, DALL-E 3, Flux, StyleGAN).
3. Implement detector disagreement metric: flag `DETECTOR_DISAGREEMENT_WARNING` if branch predictions diverge by $> 0.50$.
4. Integrate TruFor (Transformer-based RGB and noise residual fusion architecture) for dense inpainting anomaly localization.
5. Generate pixel-level floating-point anomaly heatmaps $M(x, y) \in [0, 1]$ and vector polygon contours enclosing edited regions.

**5. Execution Workflow:**
Input exhibit -> Parallel inference (Spatial + Fourier + SigLIP) -> Calibrate $P(\text{AI})$ -> Execute TruFor localization -> Binarize mask -> Store heatmap & polygons.

**6. Tools & Technologies:**
PyTorch 2.3, TruFor (`grip-unina/TruFor`), Hugging Face `transformers`, NumPy.

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational; GPU inference nodes allocated.

**8. Expected Artifacts:**
`src/ps05/engines/image/aim/ai_detect.py`, `src/ps05/engines/image/aim/inpaint_loc.py`, `tests/benchmarks/test_aim_trufor.py`.

**9. Validation Plan:**
Evaluate AI detector across 10,000 real and synthetic images; assert ROC-AUC $\ge 0.94$; evaluate TruFor pixel-level IoU $\ge 0.72$ on inpainting splits.

**10. Failure Cases & Risks:**
Domain shift on newly released diffusion/flow-matching generators; mitigated by Mahalanobis OOD uncertainty flag.

**11. Security Considerations:**
Enforce model checkpoint SHA-256 verification before loading weights into GPU memory.

**12. Acceptance Criteria:**
Calibrated $P(\text{AI})$ score produced; inpainting heatmaps generated; disagreement warnings logged.

**13. Definition of Done:**
AI detection and inpainting localization operational; benchmark metrics verified; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF10-CP-01** | Multi-Branch Synthetic AI-Image Classifier | Combines spatial, spectral, and foundation heads with ROC-AUC >= 0.94 | `NOT_STARTED` | Tested on 5 generative engines |
| **AIF10-CP-02** | Fourier Spectral Logit Head | Detects high-frequency circular falloff anomalies in 2D FFT domain | `NOT_STARTED` | Independent of image content |
| **AIF10-CP-03** | TruFor Generative Inpainting Localization | Dense pixel anomaly heatmap localizes generative fill with IoU >= 0.72 | `NOT_STARTED` | Outputs full-res floating point map |
| **AIF10-CP-04** | Detector Disagreement & OOD Uncertainty | Flags DETECTOR_DISAGREEMENT_WARNING when branch logits diverge > 0.50 | `NOT_STARTED` | Prevents false certainty on unseen models |

---

### Phase AIF-A11: Face Manipulation, Face Swap & Portrait Forensics (AIM-03)

**Status:** `PLANNED`

**1. Purpose:**
Deploy specialized face tampering forensics to detect face swaps (DeepFakes, SimSwap, Roop), face morphs, and generative portrait modifications, separating manipulation from biometric recognition.

**2. Topics & Subtopics:**
Face X-Ray boundary inconsistency, facial landmark geometric asymmetry, corneal specularity reflection consistency, deepfake face swap classifier, beauty filter discrimination.

**3. Modules Covered:**
`ps05.engines.image.aim.face_tamper`.

**4. Exact Tasks:**
1. Implement Face X-Ray blend boundary detection network to expose blending edges between inserted face patch and original head/neck.
2. Implement facial landmark geometric asymmetry analysis to detect unnatural morphing distortions.
3. Implement corneal specularity reflection consistency checker: verify lighting direction across left and right pupils.
4. Build beauty filter and retouching discriminator to prevent ordinary mobile skin-smoothing from triggering deepfake false positives.
5. Package findings into structured `FaceManipulationResult` with localization heatmaps.

**5. Execution Workflow:**
Receive FPA face crops -> Extract Face X-Ray boundary -> Analyze landmark asymmetry -> Check corneal specularity -> Score retouching -> Output face swap probability.

**6. Tools & Technologies:**
PyTorch 2.3, OpenCV (pupil corneal segmentation), MediaPipe Face Mesh.

**7. Prerequisites & Dependencies:**
AIF-A5 FPA face landmark module completed.

**8. Expected Artifacts:**
`src/ps05/engines/image/aim/face_tamper.py`, `tests/benchmarks/test_aim_face_tamper.py`.

**9. Validation Plan:**
Evaluate on FaceForensics++ (FaceSwap and DeepFakes c23 splits); assert AUC-ROC $\ge 0.92$; verify beauty filter false positive rate $\le 3\%$.

**10. Failure Cases & Risks:**
Low-light camera sensor noise mimicking blend boundary artifacts; mitigated by quality gating.

**11. Security Considerations:**
Enforce biometric privacy invariants: zero biometric vector comparison inside manipulation detector.

**12. Acceptance Criteria:**
Face swaps detected; blend boundaries localized; beauty filters correctly discriminated.

**13. Definition of Done:**
Face tampering module operational; benchmark evaluations passing; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF11-CP-01** | Face X-Ray Blend Boundary Localization | Exposes blending edges between donor face patch and recipient neck | `NOT_STARTED` | AUC-ROC >= 0.92 on FF++ splits |
| **AIF11-CP-02** | Corneal Specularity Reflection Consistency | Detects lighting discrepancies between left and right corneal highlights | `NOT_STARTED` | Verifies vector light source angle |
| **AIF11-CP-03** | Landmark Geometric Asymmetry Scoring | Flags unnatural warping distortions characteristic of face morphing | `NOT_STARTED` | Quantifies bilateral mesh variance |
| **AIF11-CP-04** | Portrait Retouching & Filter Discrimination | Mobile skin-smoothing filters do not trigger deepfake false alerts | `NOT_STARTED` | False positive rate <= 3% on selfies |

---

### Phase AIF-A12: Steganalysis, Concealed Data & File Security Defense (AIM-04 & AIM-05)

**Status:** `PLANNED`

**1. Purpose:**
Implement statistical and structural steganalysis to detect hidden payloads, trailing data, and malformed container structures, enforcing zero-payload execution.

**2. Topics & Subtopics:**
Least Significant Bit (LSB) plane randomness, Sample Pair Analysis (SPA), Chi-square ($\chi^2$) statistical tests, Regular-Singular (RS) steganalysis, trailing byte detection, polyglot binary quarantine.

**3. Modules Covered:**
`ps05.engines.image.aim.steganalysis`, `ps05.engines.image.aim.file_defense`.

**4. Exact Tasks:**
1. Implement LSB plane visual extraction and bit-distribution entropy calculation.
2. Implement Sample Pair Analysis (SPA) and Chi-square ($\chi^2$) statistical tests to estimate spatial embedding rates.
3. Implement Regular-Singular (RS) steganalysis calculating flipping group proportions across $2\imes 2$ pixel blocks.
4. Implement container structural inspection detecting unexpected trailing bytes past standard End-Of-Image markers (JPEG `FF D9`, PNG `IEND`).
5. Enforce zero-execution policy: quarantined trailing bytes and steganographic payloads are never executed.

**5. Execution Workflow:**
Scan bitstream -> Check trailing bytes -> Extract LSB planes -> Compute RS & Chi-square -> Flag stego anomalies -> Quarantine non-image payloads.

**6. Tools & Technologies:**
Python standard library, NumPy, SciPy (stats), Pillow.

**7. Prerequisites & Dependencies:**
AIF-A2 safe intake operational.

**8. Expected Artifacts:**
`src/ps05/engines/image/aim/steganalysis.py`, `src/ps05/engines/image/aim/file_defense.py`, `tests/unit/test_aim_steganography.py`.

**9. Validation Plan:**
Evaluate on BOSSbase test set with known Steghide and LSB injected payloads; assert detection rate $\ge 85\%$ for embedding rates $> 0.1\text{ bpp}$.

**10. Failure Cases & Risks:**
Statistical anomalies in high-noise raw photos misinterpreted as steganography; label findings as statistical indicators.

**11. Security Considerations:**
Quarantined payloads written to isolated vault partition with zero execution permissions (`0600`).

**12. Acceptance Criteria:**
LSB and RS steganalysis functional; trailing bytes quarantined; zero execution verified.

**13. Definition of Done:**
Steganalysis and defensive modules operational; unit tests passing; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF12-CP-01** | LSB Bit-Plane Randomness & Entropy | Extracts LSB planes and flags statistically anomalous entropy | `NOT_STARTED` | Detects sequential LSB injection |
| **AIF12-CP-02** | RS & Chi-Square Steganalysis Engine | Computes regular/singular groups and estimates embedding rate | `NOT_STARTED` | Detection rate >= 85% at > 0.1 bpp |
| **AIF12-CP-03** | Trailing Byte Detection & Quarantine | Flags and isolates appended payloads past JPEG FF D9 / PNG IEND | `NOT_STARTED` | Quarantined to read-only vault |
| **AIF12-CP-04** | Zero-Payload Execution Security Invariant | Quarantined payloads are never executed as system processes | `NOT_STARTED` | Verified by process monitor test |

---

### Phase AIF-A13: Cryptographic Provenance, Custody Hardening & Merkle Integrity (CEIPL Hardening)

**Status:** `PLANNED`

**1. Purpose:**
Harden CEIPL with RFC 8032 Ed25519 digital signatures, RFC 3161 Trusted Timestamp Authority (TSA) integration, RFC 6962 binary Merkle trees with inclusion proofs, and C2PA Content Credentials parsing.

**2. Topics & Subtopics:**
Ed25519 digital signatures, RFC 3161 TSA tokens, X.509 PKI certificate chain validation, append-only custody logs, RFC 6962 Merkle tree batch checkpoints, C2PA Content Credentials JUMBF parser.

**3. Modules Covered:**
`ps05.core.crypto.ed25519_signer`, `ps05.core.crypto.tsa_client`, `ps05.core.crypto.merkle_tree`, `ps05.core.crypto.c2pa_adapter`.

**4. Exact Tasks:**
1. Implement Ed25519 digital signature signing and verification for all canonical manifests and reports.
2. Integrate RFC 3161 Trusted Timestamp Authority (TSA) client, validating ASN.1 timestamp tokens and X.509 certificate chains.
3. Implement RFC 6962 binary Merkle trees aggregating batch exhibits and generating compact $O(\log N)$ inclusion proofs.
4. Integrate C2PA Content Credentials parser extracting JUMBF claim boxes and verifying claim signatures and content bindings.
5. Build cryptographic failure test suite verifying explicit typed error returns (`HASH_MISMATCH`, `SIGNATURE_INVALID`, `CUSTODY_CHAIN_BROKEN`).

**5. Execution Workflow:**
Build canonical manifest -> Sign with Ed25519 -> Request RFC 3161 TSA token -> Commit to Merkle tree -> Parse C2PA credentials -> Verify proof.

**6. Tools & Technologies:**
`cryptography` 42.0.7, `rfc3161ng`, `c2pa-python`, PostgreSQL 15.

**7. Prerequisites & Dependencies:**
AIF-A1 shared cryptographic core completed; PKI certificates configured.

**8. Expected Artifacts:**
`src/ps05/core/crypto/ed25519_signer.py`, `src/ps05/core/crypto/tsa_client.py`, `src/ps05/core/crypto/merkle_tree.py`, `src/ps05/core/crypto/c2pa_adapter.py`, `tests/integration/test_ceipl_cryptography.py`.

**9. Validation Plan:**
Execute 500 signature and Merkle verification cycles; assert 100% mathematical validity; assert tamper detection on single bit flip.

**10. Failure Cases & Risks:**
External TSA network timeout; handle gracefully by recording `TSA_UNREACHABLE` without invalidating local Ed25519 signature.

**11. Security Considerations:**
Private signing keys protected in HSM / KMS; never logged or exposed in client bundles.

**12. Acceptance Criteria:**
Ed25519 signatures verified; TSA tokens validated; Merkle inclusion proofs generate and verify; C2PA claims parsed.

**13. Definition of Done:**
Complete cryptographic hardening suite operational; integration tests passing; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF13-CP-01** | Ed25519 Manifest Signing & Verification | Digital signatures verified mathematically against judicial public keys | `NOT_STARTED` | RFC 8032 compliant implementation |
| **AIF13-CP-02** | RFC 3161 TSA Timestamp Token Client | Obtains and verifies ASN.1 timestamp tokens from trusted TSA authority | `NOT_STARTED` | Validates X.509 certificate chain |
| **AIF13-CP-03** | RFC 6962 Merkle Tree Inclusion Proofs | Generates compact O(log N) proofs verifying exhibit presence in batch | `NOT_STARTED` | Proof verifies against committed root |
| **AIF13-CP-04** | C2PA Content Credentials Claim Validator | Parses JUMBF metadata boxes and validates claim signature & content binding | `NOT_STARTED` | Flags broken bindings and untrusted roots |

---

### Phase AIF-A14: Cross-Engine Evidence Fusion, Legal Reporting & Investigator Review

**Status:** `PLANNED`

**1. Purpose:**
Implement the cross-engine finding aggregator, Archify JSON IR visual compiler, and Section 63 BSA structured PDF certificate generator with digital signature sealing.

**2. Topics & Subtopics:**
Cross-engine finding fusion (IVE + IRE + AIM + FPA + CEIPL), uncertainty calibration, detector conflict resolution, Archify JSON IR schema, Section 65B/63 BSA PDF compilation via WeasyPrint.

**3. Modules Covered:**
`ps05.reporting.compiler`, `ps05.reporting.cert_65b`, `ps05.reporting.archify_adapter`.

**4. Exact Tasks:**
1. Implement finding aggregation engine correlating visual taxonomy, metadata anomalies, CMFD cloned patches, and inpainting heatmaps.
2. Implement conflict resolution matrix: handle cases where metadata suggests camera capture but AIM detects generative inpainting.
3. Implement Archify JSON IR compiler formatting image provenance flow, localization heatmaps, and finding graphs into `archify.report.json`.
4. Implement structured PDF generator compiling Section 63 BSA electronic evidence certificate schedules with device custody declarations.
5. Apply cryptographic sealing: embed Ed25519 signature, SHA-256 exhibit checksums, and RFC 3161 timestamp token into the exported PDF.

**5. Execution Workflow:**
Aggregate findings -> Correlate anomalies -> Compile Archify JSON IR -> Render HTML template -> Generate WeasyPrint PDF -> Seal digital signature.

**6. Tools & Technologies:**
Jinja2, WeasyPrint 61.2, Archify JSON IR, `ps05.core.crypto`.

**7. Prerequisites & Dependencies:**
AIF-A3 through AIF-A13 engine milestones completed.

**8. Expected Artifacts:**
`src/ps05/reporting/compiler.py`, `src/ps05/reporting/cert_65b.py`, `src/ps05/reporting/archify_adapter.py`, `tests/integration/test_image_reporting.py`.

**9. Validation Plan:**
Generate 20 court certificates; assert presence of all mandatory Section 65B / 63 BSA custody clauses, valid SHA-256 hashes, and valid Ed25519 signatures.

**10. Failure Cases & Risks:**
Overstating statistical detection as judicial proof; mitigated by standardized legal disclaimer templates.

**11. Security Considerations:**
Enforce strict PDF generation sandboxing; block SSRF by disabling external network resource fetching in WeasyPrint.

**12. Acceptance Criteria:**
Findings aggregated; Archify IR generated; certified PDF produced with digital signature seal.

**13. Definition of Done:**
Reporting pipeline operational; sample certificates reviewed and verified; checkpoints recorded.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF14-CP-01** | Cross-Engine Finding Aggregation Matrix | Correlates IVE, IRE, and AIM findings into unified evidence summary | `NOT_STARTED` | Handles detector disagreement |
| **AIF14-CP-02** | Archify JSON IR Image Dossier Compiler | Compiles visual provenance and anomaly heatmaps into Archify schema | `NOT_STARTED` | Deterministic JSON output |
| **AIF14-CP-03** | Section 63 BSA Certificate Schedule Export | Generates structured certificate schedule with mandatory custody clauses | `NOT_STARTED` | Compliant with Bharatiya Sakshya Adhiniyam |
| **AIF14-CP-04** | Cryptographic PDF Sealing & Verification | Embeds Ed25519 signature and SHA-256 exhibit hashes into final PDF | `NOT_STARTED` | Verified by standalone verifier tool |

---

### Phase AIF-A15: End-to-End Image Forensics Validation, Benchmark Suite & Release Readiness

**Status:** `PLANNED`

**1. Purpose:**
Execute comprehensive end-to-end platform validation across curated forensic image benchmarks, verify 5-run deterministic reproducibility, enforce air-gap network isolation, and conduct open-source license audits.

**2. Topics & Subtopics:**
Curated image forensic corpus, CoMoFoD, TruFor benchmarks, 5-run deterministic reproducibility, air-gap network isolation test, license compliance audit, documentation parity check.

**3. Modules Covered:**
All AIF engines, tests/benchmarks, documentation.

**4. Exact Tasks:**
1. Assemble curated evaluation corpus: authentic camera photos, smartphone captures, CoMoFoD copy-move images, TruFor inpainting splits, AI-generated images, and C2PA signed exhibits.
2. Execute 5-run reproducibility audit: re-run full pipeline on identical exhibits 5 times; assert bit-for-bit identical JSON manifests and scores.
3. Verify air-gap network isolation: execute complete test suite on network-isolated runner; assert zero outbound HTTP requests.
4. Conduct open-source dependency license audit: verify all libraries (Pillow, OpenCV, PyTorch, SAM 2, PaddleOCR, WeasyPrint) comply with permissive/hackathon licenses.
5. Verify documentation parity across README.md, PRD.md, TRD.md, PHASES.md, and AI_INSTRUCTIONS.md.

**5. Execution Workflow:**
Run test corpus -> Verify 5-run determinism -> Disable network adapters -> Audit licenses -> Validate documentation -> Issue release tag.

**6. Tools & Technologies:**
`pytest`, `pip-licenses`, packet monitor, Python 3.12.

**7. Prerequisites & Dependencies:**
AIF-A0 through AIF-A14 completed and verified.

**8. Expected Artifacts:**
`tests/benchmarks/test_image_benchmarks.py`, `scripts/run_image_demo.py`, `RELEASE_NOTES_AIF.md`.

**9. Validation Plan:**
Execute full test suite; assert 100% green pass rate (exit code 0); assert zero non-deterministic score variance; assert zero network packets emitted.

**10. Failure Cases & Risks:**
Floating-point non-determinism across GPU architectures; mitigated by deterministic PyTorch CUDA flags (`torch.use_deterministic_algorithms(True)`).

**11. Security Considerations:**
Enforce complete air-gapped execution capability for classified forensic deployments.

**12. Acceptance Criteria:**
100% test pass; deterministic reproducibility verified; air-gap validated; documentation consistent.

**13. Definition of Done:**
All 16 AIF phases validated; benchmark report compiled; all 64 checkpoints initialized and accounted for.

**14. Explicit Status:** `PLANNED`

**15. Phase Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF15-CP-01** | Full Image Forensics Test Suite Pass | pytest tests/ executes covering all AIF engines with 100% pass rate | `NOT_STARTED` | Exit code 0 across all suites |
| **AIF15-CP-02** | 5-Run Deterministic Reproducibility Audit | Identical exhibits produce bit-for-bit identical JSON scores across 5 runs | `NOT_STARTED` | Zero floating-point variance |
| **AIF15-CP-03** | Air-Gap Network Isolation Verification | Suite executes completely offline with zero outbound network calls | `NOT_STARTED` | Verified via packet monitor |
| **AIF15-CP-04** | Open-Source License & Documentation Audit | All dependencies licensed permissively; 5 target docs 100% aligned | `NOT_STARTED` | Zero license or naming conflicts |
---

## 5.B Dedicated Image Manipulation Localisation Engineering Playbook (AIF-IML-00 through AIF-IML-10)

The **Image Manipulation Localisation Framework (IMLF)** establishes an empirical, multi-detector spatial reasoning capability embedded directly within the Advanced Image Forensics (AIF) subsystem. It orchestrates existing specialist engines (IRE, AIM, IVE, FPA) to detect, localize, segment, and corroborate suspicious pixel regions. The workstream defines eleven sequential engineering phases establishing copy-move keypoint/block matching, noise residual and PRNU inconsistency mapping, deep localization baselines (TruFor, CAT-Net v2), inpainting and diffusion patch detection, biometric facial seam profiling, multi-scale high-resolution tiling ($H^{-1}$ inverse mapping), multi-detector evidence fusion DAGs, ground-truth benchmarking (CASIA, NIST, COVERAGE), examiner review workbenches, and structured Section 63 BSA dossiers:

---

### Phase AIF-IML-00: Repository Audit, Localisation Contracts & Baseline Gap Matrix

**1. Phase ID & Title:** `AIF-IML-00: Repository Audit, Localisation Contracts & Baseline Gap Matrix`
**2. Current Status:** `PLANNED`
**3. Purpose:** Execute comprehensive audit across existing AIF engines (IRE, AIM, IVE, FPA) to map spatial localization capabilities and identify technical gaps. Define the canonical image manipulation taxonomy, the canonical top-left coordinate system, and standard Pydantic v2 data contracts (`IMLRegionCandidate`, `IMLMaskMetadata`, `IMLLocalizationResult`, `IMLCoordinateTransform`). Enforce the fundamental design invariant: image-level detection and pixel-level localization are separate, independently benchmarked tasks.
**4. Topics & Subtopics:**
- Repository State & Engine Capability Mapping: Auditing IRE (CMFD, ELA, noise), AIM (TruFor, inpainting), IVE (segmentation), and FPA (RetinaFace landmarks).
- Canonical 6-Family Taxonomy: Formalizing copy-move, splicing, inpainting, regional AI, face manipulation, and local retouching.
- Spatial Coordinate Invariants: Enforcing $(0, 0)$ top-left origin, half-open intervals $[y_{\min}, x_{\min}, y_{\max}, x_{\max})$, and normalized floats.
- Data Contract Specifications: Establishing Pydantic v2 schemas and JSON Schema v1.0 exports.
- Zero Mask Fabrication Invariant: Prohibiting synthetic mask generation from whole-image scalar classification scores.
**5. Exact Tasks:**
1. Inspect existing AIF modules and document which engines output genuine spatial masks versus image-level scalars.
2. Formalize the canonical manipulation taxonomy across PRD, TRD, PHASES, and README.
3. Formulate Pydantic v2 schemas under `src/ps05/engines/image/iml/schemas.py`.
4. Establish the coordinate normalisation rules and homogeneous matrix transformation contracts.
5. Create baseline architectural verification test suite asserting contract consistency.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    AuditStart["Audit IRE, AIM, IVE, FPA Capabilities"] --> GapAudit["Map Spatial Mask vs Image Scalar Capabilities"]
    GapAudit --> TaxDef["Formulate 6-Family Manipulation Taxonomy"]
    TaxDef --> CoordNorm["Establish Canonical Top-Left Coordinate System"]
    CoordNorm --> SchemaDraft["Draft Pydantic v2 Contracts (IMLRegionCandidate, etc.)"]
    SchemaDraft --> InvariantLock["Lock Anti-Averaging & Zero-Mask-Fabrication Invariants"]
    InvariantLock --> BaselineDone["AIF-IML-00 Baseline Locked & Verified"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, Pydantic v2, Git, Markdown, Mermaid.
**8. Prerequisites & Dependencies:**
Phase 0 platform architecture and CDVF validation baseline completed; AIF engine specifications accessible.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/__init__.py`
- `src/ps05/engines/image/iml/schemas.py`
- `tests/unit/aif/test_iml_schemas.py`
**10. Failure Cases & Risk Mitigations:**
- Risk of conflating whole-image AI scores with localized masks: Mitigated by mandatory `GLOBAL_MANIPULATION_CANDIDATE` fallback.
- Inconsistent coordinate conventions between OpenCV ($x, y$) and NumPy ($y, x$): Explicitly enforced as $[y_{\min}, x_{\min}, y_{\max}, x_{\max}]$ bounding boxes with $(x, y)$ polygon vertices.
**11. Security & Privacy Considerations:**
Pure architectural specification phase; zero sensitive biometric or case exhibits processed.
**12. Acceptance Criteria:**
- 100% agreement between PRD, TRD, and PHASES regarding IMLF boundaries and schemas.
- Pydantic v2 schemas pass bidirectional JSON round-trip validation with all required fields.
- Coordinate invariants documented and verified via test assertions.
**13. Definition of Done:**
All four canonical architecture documents updated, cross-referenced, verified, and locked.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-00-01** | Engine Spatial Capability Audit & Gap Matrix | Documented matrix separating genuine spatial mask outputs from scalar classification scores | `PLANNED` | Design documented; runtime validation pending |
| **AIF-IML-CP-00-02** | Pydantic v2 Data Contracts Validation | `IMLRegionCandidate` and `IMLLocalizationResult` pass bidirectional JSON serialization tests | `PLANNED` | Design documented; runtime validation pending |
| **AIF-IML-CP-00-03** | Canonical Spatial Coordinate Invariant | Half-open interval $[y_{\min}, x_{\min}, y_{\max}, x_{\max})$ and top-left $(0, 0)$ origin locked in TRD/PRD | `PLANNED` | Design documented; runtime validation pending |
| **AIF-IML-CP-00-04** | Zero-Mask-Fabrication Architectural Rule | Explicit invariant prohibiting synthetic heatmaps from scalar whole-image scores locked | `PLANNED` | Design documented; runtime validation pending |

---

### Phase AIF-IML-01: Classical Copy-Move Forgery Localisation Engine

**1. Phase ID & Title:** `AIF-IML-01: Classical Copy-Move Forgery Localisation Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the classical keypoint-based and block-based copy-move forgery detection (CMFD) engine under `src/ps05/engines/image/iml/cmfd/`. Extract SIFT and RootSIFT local descriptors, perform $k$-d tree nearest-neighbor distance ratio matching ($r < 0.75$), filter trivial neighbor pairs ($d > 50\text{ px}$), and estimate projective homography transformations $\mathbf{H}$ using robust RANSAC. Implement $8\times 8$ block Discrete Cosine Transform (DCT) matching with lexicographical sorting for dense duplication analysis. Build false-positive controls distinguishing genuine forgeries from authentic repeating textures (facades, foliage, fabrics).
**4. Topics & Subtopics:**
- SIFT & RootSIFT Extraction: Difference of Gaussians scale-space keypoint extraction and $L_1$-root normalization.
- Feature Matching & Ratio Tests: $k$-d tree 2-NN distance ratio checks and spatial distance filtering.
- Robust Homography Fitting: RANSAC fitting of $\mathbf{x}' \sim \mathbf{H}\mathbf{x}$ with symmetric transfer error ceiling $\epsilon \le 3.0\text{ px}$.
- Block-Based DCT Matching: Lexicographically sorted DCT quantization vectors for smooth/textureless duplication.
- Authentic Repeating Texture Controls: Spatial density and Poisson point process analysis to suppress false alarms on building facades.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/cmfd/` package and implement `KeypointCMFDEngine`.
2. Build `RootSIFTExtractor` applying $L_1$ normalization and square root transformation.
3. Implement `HomographyRANSACVerifier` calculating inlier counts, reprojection error, and scale/rotation parameters.
4. Implement `BlockDCTCMFDEngine` partitioning images into $8\times 8$ blocks and matching quantized DCT vectors.
5. Build `RepeatingTextureClassifier` measuring spatial match entropy to flag natural architectural patterns.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    ImgIn["Image Input (RGB uint8)"] --> KeypointExtract["Extract DoG Keypoints & RootSIFT Descriptors"]
    KeypointExtract --> NNDR["k-d Tree 2-NN Ratio Matching (r < 0.75)"]
    NNDR --> DistFilt["Filter Trivial Neighbors (d > 50 px)"]
    DistFilt --> RANSAC["RANSAC Homography Estimation (H in R^3x3)"]
    RANSAC --> InlierCheck{"Inliers >= 12 and Error < 3.0 px?"}
    InlierCheck -- No --> BlockDCT["Fallback: 8x8 Block-DCT Lexicographical Sort"]
    InlierCheck -- Yes --> TextureCheck{"Spatial Density Matches Periodic Texture?"}
    TextureCheck -- Yes --> BenignTexture["Flag: REPEATED_TEXTURE_BENIGN (Status: NO_CANDIDATE)"]
    TextureCheck -- No --> EmitCMFD["Emit Paired Candidate Regions [R_source, R_target]"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, OpenCV (`cv2.SIFT_create`), NumPy, SciPy, Scikit-learn.
**8. Prerequisites & Dependencies:**
Phase AIF-IML-00 completed; IRE baseline contracts accessible.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/cmfd/__init__.py`
- `src/ps05/engines/image/iml/cmfd/keypoint.py`
- `src/ps05/engines/image/iml/cmfd/block_dct.py`
- `src/ps05/engines/image/iml/cmfd/texture_filter.py`
- `tests/unit/aif/test_cmfd_engine.py`
**10. Failure Cases & Risk Mitigations:**
- Severe rotation ($> 90^\circ$) or scale change ($> 2\times$): Addressed via scale-invariant SIFT keypoint orientations.
- Degenerate homography (collinear points): RANSAC estimator rejects transformations with $\det(\mathbf{H}) \approx 0$.
**11. Security & Privacy Considerations:**
Keypoint matching is bounded to a maximum of 10,000 keypoints per image to prevent CPU exhaustion denial-of-service.
**12. Acceptance Criteria:**
- Accurately detects duplicated regions $\ge 32\times 32\text{ px}$ with rotation up to $180^\circ$ and scale $0.5\times$–$2.0\times$.
- Inlier match count $\ge 12$ with symmetric transfer RMSE $\le 3.0\text{ px}$.
- False-positive region count $\le 0.05$ on COVERAGE authentic repeating texture control set.
**13. Definition of Done:**
Keypoint and block CMFD engines implemented, verified on COVERAGE dataset, 100% unit test pass rate.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-01-01** | SIFT/RootSIFT Homography CMFD Engine | `KeypointCMFDEngine` identifies duplicated regions with $\ge 12$ inliers and homography $\mathbf{H}$ | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-01-02** | Repeating Texture False-Positive Filter | Engine achieves false-alarm rate $\le 0.05$ on building facades and foliage control test set | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-01-03** | Block-DCT Lexicographical Sort Matcher | `BlockDCTCMFDEngine` detects exact and near-identical textureless cloned regions | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-01-04** | Paired Region Polygon & Vector Export | Output serializes exact $[y_{\min}, x_{\min}, y_{\max}, x_{\max}]$ boxes and displacement vectors | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-02: Image Splicing, Noise Residual & Sensor Inconsistency Engine

**1. Phase ID & Title:** `AIF-IML-02: Image Splicing, Noise Residual & Sensor Inconsistency Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the physical and statistical splicing localization engine under `src/ps05/engines/image/iml/splicing/`. Extract noise residuals $R(x,y) = I(x,y) - D(I)(x,y)$ via 2D stationary wavelet shrinkage and adaptive Wiener filtering. Calculate localized noise variance across $16\times 16$ blocks to detect sensor/ISO mismatches. Implement boundary gradient seam profiling measuring orthogonal edge step-discontinuities and abnormal blending ribbons. Integrate camera PRNU sensor noise correlation to detect regions lacking correlation with reference camera fingerprints.
**4. Topics & Subtopics:**
- Wavelet & Median Noise Residual Extraction: Removing visual scene content to isolate high-frequency stochastic sensor noise.
- Spatial Residual Variance Mapping: $16\times 16$ block variance computation and outlier segmentation relative to robust background median.
- Boundary Gradient & Blending Analysis: Second-derivative edge profiling across candidate perimeter contours.
- Sensor PRNU Inconsistency Mapping: Sliding-window normalized cross-correlation (NCC) and PCE thresholding.
- CFA / Demosaicing Trace Verification: Periodic interpolation artifact analysis across color filter arrays.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/splicing/` package and implement `NoiseResidualEngine`.
2. Build `WaveletResidualExtractor` applying 2D stationary wavelet decomposition (Daubechies wavelets).
3. Build `BoundaryDiscontinuityProfiler` calculating directional orthogonal edge gradients along mask perimeters.
4. Implement `PRNULocalCorrelationEngine` computing spatial NCC against reference sensor fingerprints.
5. Create automated test verifying splicing detection on Columbia Image Splicing benchmark.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    ImgIn["Image Input (RGB)"] --> NoiseDenoise["Denoising Filter D(I) (Wavelet / Median)"]
    NoiseDenoise --> ResidualCalc["Calculate Noise Residual R = I - D(I)"]
    ResidualCalc --> BlockVar["Partition into 16x16 Blocks & Compute Variance sigma^2"]
    BlockVar --> AnomalyMap["Generate Spatial Noise Anomaly Map A(x,y)"]
    ImgIn --> BoundaryGrad["Calculate Orthogonal Boundary Gradients nabla I . n"]
    BoundaryGrad --> SeamScore["Compute Edge Step Discontinuity Score"]
    ImgIn --> PRNUMatch["PRNU Sliding-Window NCC (if Camera Fingerprint Available)"]
    AnomalyMap & SeamScore & PRNUMatch --> SpliceCluster["Cluster Anomalies into Candidate Splicing Regions"]
    SpliceCluster --> EmitSplice["Emit Splicing Regions & Boundary Ribbons"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, PyTorch, PyWavelets (`pywt`), OpenCV, NumPy, SciPy.
**8. Prerequisites & Dependencies:**
Phase AIF-IML-00 completed; IRE noise profiling modules accessible.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/splicing/__init__.py`
- `src/ps05/engines/image/iml/splicing/noise_residual.py`
- `src/ps05/engines/image/iml/splicing/boundary_profiler.py`
- `src/ps05/engines/image/iml/splicing/prnu_correlator.py`
- `tests/unit/aif/test_splicing_engine.py`
**10. Failure Cases & Risk Mitigations:**
- Image heavily recompressed (JPEG QF $< 50$): Quantization noise overwhelms sensor residuals; engine logs warning and reduces residual weight.
- Spliced region from same camera model and ISO: Relies on boundary gradient discontinuity and CFA demosaicing phase shifts.
**11. Security & Privacy Considerations:**
PRNU reference databases must be protected with SHA-256 integrity checks and access-controlled file permissions.
**12. Acceptance Criteria:**
- Achieves pixel-level $\operatorname{IoU} \ge 0.70$ on uncompressed splicing test fixtures (Columbia dataset).
- Detects boundary step-discontinuities across spliced insertion perimeters with $F_1^{\text{boundary}} \ge 0.65$.
- Correctly identifies absence of reference camera PRNU in spliced regions ($\text{PCE} < 15$).
**13. Definition of Done:**
Noise residual, boundary profiler, and PRNU localization engines implemented, unit tests passed.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-02-01** | Wavelet Noise Residual Variance Engine | `NoiseResidualEngine` generates continuous anomaly maps isolating foreign sensor insertions | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-02-02** | Boundary Gradient Seam Profiler | `BoundaryDiscontinuityProfiler` measures orthogonal step edges along insertion perimeters | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-02-03** | PRNU Sliding-Window Correlation Engine | System maps local PCE values and isolates regions lacking camera sensor correlation | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-02-04** | Columbia Benchmark Verification Suite | Test suite validates splicing localization accuracy exceeding 0.70 IoU on Columbia fixtures | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-03: Deep-Learning Manipulation Localisation Baselines (TruFor & CAT-Net)

**1. Phase ID & Title:** `AIF-IML-03: Deep-Learning Manipulation Localisation Baselines (TruFor & CAT-Net)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the deep-learning manipulation localization baseline harnesses under `src/ps05/engines/image/iml/deep/`. Integrate TruFor (learned RGB and Noiseprint++ dual-branch CNN with transformer fusion) to output dense pixel probability masks, global integrity scores, and local reliability maps. Integrate CAT-Net v2 (DCT compression-domain stream) for JPEG-specific splicing and inpainting analysis. Implement strict model checkpoint SHA-256 verification, licensing audits, and input tensor standardization.
**4. Topics & Subtopics:**
- TruFor Integration: Dual-stream RGB + noiseprint architecture, cross-modal transformer fusion, and reliability output $R(x,y)$.
- CAT-Net v2 Integration: Direct JPEG DCT coefficient parsing via `libjpeg` and double-quantization grid shift analysis.
- Model Weight Verification: Streaming SHA-256 verification before GPU allocation; licensing compatibility checks.
- Tensor Preprocessing Pipeline: Standardized resizing, normalization, and asymmetric padding maintaining coordinate tracking.
- Reliability Map Normalization: Mapping raw detector confidence matrices to standardized $[0.0, 1.0]$ reliability scores.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/deep/` package and implement `DeepLocalizationManager`.
2. Build `TruForInferencePipeline` wrapping the official PyTorch TruFor architecture and loading verified weights.
3. Build `CATNetInferencePipeline` extracting JPEG DCT coefficient arrays and feeding the compression stream.
4. Implement `CheckpointVerificationGuard` asserting exact SHA-256 bitstream match before model initialization.
5. Create automated test verifying that TruFor outputs valid probability masks and reliability maps on test fixtures.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    ImgIn["Image Input Exhibit"] --> CheckpointVerify["Verify Model Weights SHA-256 Hash"]
    CheckpointVerify -- Mismatch --> AbortLoad["Abort: CheckpointIntegrityError"]
    CheckpointVerify -- Match --> InputFormat{"Image Format"}
    InputFormat -- JPEG with DCT --> CATNet["CAT-Net v2 (DCT + RGB Streams)"]
    InputFormat -- RGB / Non-JPEG --> TruFor["TruFor (RGB + Noiseprint++ Streams)"]
    CATNet & TruFor --> RawTensors["Extract Probability Mask P(x,y) & Reliability R(x,y)"]
    RawTensors --> IntegrityScore["Extract Global Image-Level Score S_global"]
    IntegrityScore --> OutputPack["Package into IMLMaskMetadata & IMLRegionCandidate"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, PyTorch 2.6+, torchvision, timm, OpenCV, NumPy.
**8. Prerequisites & Dependencies:**
Phase AIF-IML-00 completed; GPU acceleration environment configured; model checkpoints catalogued.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/deep/__init__.py`
- `src/ps05/engines/image/iml/deep/trufor.py`
- `src/ps05/engines/image/iml/deep/catnet.py`
- `src/ps05/engines/image/iml/deep/verifier.py`
- `tests/unit/aif/test_deep_localization.py`
**10. Failure Cases & Risk Mitigations:**
- Model weight tampering: Prevented via mandatory pre-load SHA-256 verification.
- Non-JPEG images submitted to CAT-Net: Automatically diverted to TruFor with logged format note.
**11. Security & Privacy Considerations:**
Checkpoints must be loaded strictly from local read-only storage; zero runtime downloads from HuggingFace or GitHub.
**12. Acceptance Criteria:**
- 100% of candidate checkpoints validated for SHA-256 hash match prior to VRAM allocation.
- TruFor outputs continuous probability map $\hat{M}(x,y) \in [0, 1]$ and reliability map $R(x,y) \in [0, 1]$.
- CAT-Net v2 extracts DCT quantization tables and detects double-compression grid misalignments.
**13. Definition of Done:**
Deep localization pipelines implemented, verified on synthetic test tensors, 100% pytest pass rate.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-03-01** | TruFor Dual-Branch Localisation Pipeline | `TruForInferencePipeline` generates pixel probability masks and reliability maps | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-03-02** | CAT-Net v2 DCT Compression Stream Engine| `CATNetInferencePipeline` processes raw JPEG DCT coefficients and detects grid shifts | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-03-03** | Checkpoint SHA-256 Tamper Gating Guard | System raises `CheckpointIntegrityError` and aborts on single-bit weight mutation | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-03-04** | License Audit & Commercial Deployment Guard | Automated audit confirms open-source research license compliance for deep models | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-04: Inpainting, Object Removal & AI-Modified Region Localisation

**1. Phase ID & Title:** `AIF-IML-04: Inpainting, Object Removal & AI-Modified Region Localisation`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the inpainting and generative regional AI localization engine under `src/ps05/engines/image/iml/inpainting/`. Detect traditional content-aware fill, clone-stamp reconstruction, and modern latent diffusion inpainting (Stable Diffusion, FLUX). Identify frequency rolloff, high-frequency noise annihilation, and latent diffusion upsampling artifacts inside candidate bounding regions. Enforce the unlocalised manipulation fallback: if global tampering is detected but spatial boundaries cannot be resolved, emit `GLOBAL_MANIPULATION_CANDIDATE` without fabricating a pseudo-mask.
**4. Topics & Subtopics:**
- Traditional vs Generative Inpainting Traces: Distinguishing PatchMatch repetition from neural diffusion latent synthesis.
- High-Frequency Noise Annihilation: Detecting localized loss of sensor noise characteristic of content-aware fill.
- Diffusion Upsampling & Spectral Rolloff: Identifying circular averaging and Fourier power spectrum dips inside generated patches.
- Regional AI vs Whole-Image AI Separation: Flagging a local $512\times 512$ edit without classifying the entire photo as synthetic.
- Unlocalised Manipulation Fallback Guard: Enforcing zero-mask fabrication when spatial resolution fails.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/inpainting/` package and implement `InpaintingLocalisationEngine`.
2. Build `NoiseFloorAnnihilationDetector` measuring local high-pass residual energy relative to canvas background.
3. Build `DiffusionPatchDetector` identifying latent upsampling checkerboard patterns and spectral rolloff.
4. Implement `UnlocalisedFallbackHandler` assigning `GLOBAL_MANIPULATION_CANDIDATE` when pixel masks are diffuse.
5. Create automated test verifying inpainting detection on DEFACTO inpainting test fixtures.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    ImgIn["Image Input Exhibit"] --> NoiseResidual["Compute High-Pass Noise Energy"]
    NoiseResidual --> NoiseFloorDrop{"Localized Drop in Noise Energy?"}
    NoiseFloorDrop -- Yes --> PatchMatchCandidate["Flag Content-Aware Fill / Clone-Stamp Candidate"]
    ImgIn --> DiffusionHead["Forward Pass: Diffusion Patch Localisation Head"]
    DiffusionHead --> PatchMask["Extract Candidate Diffusion Mask"]
    PatchMatchCandidate & PatchMask --> AreaCheck{"Connected Component Area >= 64 px?"}
    AreaCheck -- No --> GlobalFallback["Check Global AI Score -> Emit GLOBAL_MANIPULATION_CANDIDATE"]
    AreaCheck -- Yes --> EmitInpaint["Emit IMLRegionCandidate (OBJECT_REMOVAL / AI_GENERATED)"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, PyTorch, OpenCV, SciPy (2D FFT spectral analysis), NumPy.
**8. Prerequisites & Dependencies:**
Phases AIF-IML-00 and AIF-IML-03 completed; AIM baseline contracts accessible.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/inpainting/__init__.py`
- `src/ps05/engines/image/iml/inpainting/detector.py`
- `src/ps05/engines/image/iml/inpainting/spectral.py`
- `src/ps05/engines/image/iml/inpainting/fallback.py`
- `tests/unit/aif/test_inpainting_localization.py`
**10. Failure Cases & Risk Mitigations:**
- Smooth sky or water naturally lacking high-frequency noise: Mitigated by cross-referencing visual segmentation from IVE (verifying region is not a natural homogeneous sky).
- Small inpainting ($< 16\text{ px}$): Handled via multi-scale tiled inference to preserve local pixel resolution.
**11. Security & Privacy Considerations:**
Inpainting analysis must execute locally without transmitting candidate crops to external generative AI APIs.
**12. Acceptance Criteria:**
- Detects content-aware fill and diffusion inpainting $> 64\times 64\text{ px}$ with $\operatorname{IoU} \ge 0.65$ on DEFACTO dataset.
- Accurately identifies noise-floor annihilation inside erased object boundaries.
- Emits `GLOBAL_MANIPULATION_CANDIDATE` without fabricating a mask when spatial boundaries are unresolvable.
**13. Definition of Done:**
Inpainting detector and unlocalised fallback engine implemented, unit and integration tests passed.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-04-01** | Content-Aware Fill & Inpainting Detector | `InpaintingLocalisationEngine` detects erased objects and achieves $\ge 0.65$ IoU on DEFACTO | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-04-02** | Localized Diffusion Patch Identifier | Engine isolates localized diffusion edits while reporting authentic background substrate | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-04-03** | Noise-Floor Annihilation Energy Profiler| System detects localized drop in sensor noise energy inside cloned/erased bounding perimeters | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-04-04** | Unlocalised Manipulation Fallback Guard | Pipeline safely returns `GLOBAL_MANIPULATION_CANDIDATE` when pixel masks are diffuse | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-05: Face-Swap, Morphing & Facial Region Localisation

**1. Phase ID & Title:** `AIF-IML-05: Face-Swap, Morphing & Facial Region Localisation`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the facial biometric manipulation localization engine under `src/ps05/engines/image/iml/face/`. Integrate FPA's RetinaFace detector and 68 MediaPipe facial landmarks to extract precise convex hull facial perimeter polygons. Analyze boundary blending seams along the $16\text{ px}$ morphological perimeter ribbon to detect color temperature shifts ($\Delta E_{00}$), edge blur inconsistencies, and Poisson blending artifacts. Generate biometric facial masks separating the manipulated inner facial oval from authentic hair, ears, and collar substrate.
**4. Topics & Subtopics:**
- RetinaFace & Landmark Integration: 68-point 2D facial landmark extraction and convex hull perimeter definition.
- Perimeter Blending Ribbon Analysis: Morphological dilation and erosion ($\mathcal{S}_{\text{seam}} = (\mathcal{P} \oplus K_8) \setminus (\mathcal{P} \ominus K_8)$).
- Color & Texture Transition Discontinuities: CIEDE2000 color distance and high-frequency gradient mismatch across the seam.
- Face-Swap vs Facial Retouching Classification: Distinguishing structural identity replacement from benign cosmetic retouching.
- Profile Pose & Multi-Face Handling: Graceful handling of extreme head poses ($> 45^\circ$) and crowded scenes.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/face/` package and implement `FacialManipulationLocaliser`.
2. Build `FacialSeamProfiler` calculating morphological ribbon boundaries and CIEDE2000 color transitions.
3. Build `FacialOvalMaskGenerator` generating pixel-level binary and probabilistic masks for the inner face.
4. Implement multi-face dispatcher evaluating each detected face independently and tagging specific imposter faces.
5. Create automated test verifying face-swap detection on FaceForensics++ image test set.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    ImgIn["Image Input Exhibit"] --> FaceDetect["FPA: RetinaFace Face Bounding Box"]
    FaceDetect -- No Face Found --> ExitNoFace["Emit NO_FACE_DETECTED (Status: NO_CANDIDATE)"]
    FaceDetect -- Face Detected --> Landmarks["Extract 68 Biometric Landmarks (MediaPipe)"]
    Landmarks --> ConvexHull["Compute Jawline & Forehead Convex Hull Polygon"]
    ConvexHull --> RibbonRibbon["Generate 16 px Morphological Seam Ribbon"]
    RibbonRibbon --> ColorSeam["Compute CIEDE2000 Color Jump & Blur Discontinuity"]
    ColorSeam --> SeamScore{"Boundary Seam Anomalies Detected?"}
    SeamScore -- Yes --> EmitFaceSwap["Emit IMLRegionCandidate (FACE_MANIPULATION, Oval Mask)"]
    SeamScore -- No --> RetouchCheck["Inspect Inner Landmarks for Local Retouching"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, PyTorch, MediaPipe, OpenCV, Scikit-image (`colormath`, `ciede2000`), NumPy.
**8. Prerequisites & Dependencies:**
Phase AIF-IML-00 completed; FPA facial analysis modules accessible.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/face/__init__.py`
- `src/ps05/engines/image/iml/face/localiser.py`
- `src/ps05/engines/image/iml/face/seam_profiler.py`
- `src/ps05/engines/image/iml/face/ribbon.py`
- `tests/unit/aif/test_facial_localization.py`
**10. Failure Cases & Risk Mitigations:**
- Occluded face (sunglasses, medical mask): Landmark extractor flags occlusion; engine isolates unoccluded regions or emits `LOCALISATION_UNCERTAIN`.
- Extreme profile pose ($> 60^\circ$ yaw): Trapped by landmark 3D pose estimator and flagged `PROFILE_POSE_UNSUPPORTED`.
**11. Security & Privacy Considerations:**
Facial feature vectors are used strictly for spatial boundary segmentation; zero biometric templates or identity embeddings are exported.
**12. Acceptance Criteria:**
- Segments swapped facial ovals with $\operatorname{IoU} \ge 0.75$ relative to ground-truth face-swap masks.
- Successfully separates inner manipulated face from outer authentic hair and collar substrate.
- Correctly isolates individual manipulated faces in multi-person group photographs.
**13. Definition of Done:**
Facial manipulation localizer and seam profiler implemented, verified on FaceForensics++ fixtures, 100% pytest pass rate.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-05-01** | Facial Convex Hull Seam Ribbon Generator | `FacialSeamProfiler` extracts 16 px perimeter ribbons around 68-point landmark contours | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-05-02** | Boundary Color & Gradient Discontinuity | System measures CIEDE2000 color jump and edge blur across facial perimeter seams | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-05-03** | Face-Swap Oval Mask Segmentation Engine | `FacialOvalMaskGenerator` outputs precise facial masks separating swapped face from hair | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-05-04** | Multi-Face Disaggregated Inspection Suite | Engine independently inspects multiple faces in one frame, isolating altered individuals | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-06: Multi-Scale Tiling & Invertible Coordinate Mapping Engine

**1. Phase ID & Title:** `AIF-IML-06: Multi-Scale Tiling & Invertible Coordinate Mapping Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the high-resolution multi-scale tiling and coordinate reconstruction engine under `src/ps05/engines/image/iml/tiling/`. Support high-resolution crime scene images up to 100 megapixels without downsampling loss or GPU Out-Of-Memory exceptions. Generate regular overlapping grids ($1024\times 1024\text{ px}$ tiles, $256\text{ px}$ / $25\%$ overlap). Track every tile transformation via $3\times 3$ homogeneous affine matrices $\mathbf{H}_k$. Reconstruct global canvas probability maps using 2D distance-weighted linear blending to eliminate border seam artifacts. Project all vector polygons back to original canvas coordinates using inverse matrices $\mathbf{H}_k^{-1}$.
**4. Topics & Subtopics:**
- Regular Overlapping Tile Grid Generation: Parametric tile sizing ($1024\text{ px}$) and stride ($768\text{ px}$).
- Invertible Affine Coordinate Tracking: Forward $\mathbf{H}_k$ and inverse $\mathbf{H}_k^{-1}$ homogeneous transformation matrices.
- Memory-Safe Sequential/Batch Tile Inference: Generator-based tile dispatching bounding peak VRAM to $\le 8\text{ GB}$.
- 2D Distance-Weighted Window Blending: Bartlett/Hann 2D window stitching eliminating tile edge discontinuities.
- Coordinate Inversion & Vector Polygon Projection: Transforming tile-relative contours back to native uncompressed canvas space.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/tiling/` package and implement `MultiScaleTileEngine`.
2. Build `AffineCoordinateTracker` computing forward $\mathbf{H}$ and inverse $\mathbf{H}^{-1}$ matrices for all geometric crops and tiles.
3. Build `TileCanvasStitcher` applying 2D distance-weighted blending across tile probability arrays.
4. Implement `VectorPolygonProjector` mapping tile-space contours $[[x_t, y_t], \dots]$ back to native coordinates $[[X, Y], \dots]$.
5. Create automated test verifying seamless reconstruction of a 50-megapixel synthetic image with known localized edits.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    HiResImg["High-Res Image (> 2048 px, up to 100 MP)"] --> GridGen["Generate Overlapping Grid (1024 px tile, 25% overlap)"]
    GridGen --> AffineGen["Compute Affine Matrices H_k & H_k^-1 for Each Tile"]
    AffineGen --> TileIterator["Sequential Memory-Safe Tile Dispatcher (<= 8 GB VRAM)"]
    TileIterator --> DeepInference["Forward Pass Tile Models (TruFor / CAT-Net)"]
    DeepInference --> TileMasks["Extract Per-Tile Probability Maps P_k(x, y)"]
    TileMasks --> DistanceStitch["2D Distance-Weighted Linear Blending onto Canvas C(X, Y)"]
    DistanceStitch --> PolygonInversion["Project Detected Contours to Native Canvas via H_k^-1"]
    PolygonInversion --> FullCanvas["Emit Seamless Full-Resolution Canvas Mask & Native Polygons"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, NumPy, OpenCV, PyTorch.
**8. Prerequisites & Dependencies:**
Phases AIF-IML-00 and AIF-IML-03 completed; image decoder pipeline available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/tiling/__init__.py`
- `src/ps05/engines/image/iml/tiling/grid.py`
- `src/ps05/engines/image/iml/tiling/stitcher.py`
- `src/ps05/engines/image/iml/tiling/affine.py`
- `tests/unit/aif/test_tiling_engine.py`
**10. Failure Cases & Risk Mitigations:**
- Edge artifacts along tile borders: Eliminated by 25% window overlap and distance-weighted linear tapering.
- Asymmetric border tiles: Handled via mirror padding in tile extractor and exact clipping in inverse coordinate projector.
**11. Security & Privacy Considerations:**
Tile dispatchers must enforce strict memory garbage collection after each tile pass to prevent worker process OOM termination.
**12. Acceptance Criteria:**
- Reconstructs full-resolution masks for images up to 100 MP with zero border seam artifacts.
- Projected polygon coordinates match native canvas ground truth to within $< 10^{-5}$ relative tolerance.
- Peak GPU memory consumption remains strictly $\le 8\text{ GB}$ VRAM throughout 50 MP execution.
**13. Definition of Done:**
Multi-scale tiling engine, coordinate inverter, and canvas stitcher implemented, verified on 50 MP test fixtures.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-06-01** | Overlapping Tile Grid & Invertible Affine Engine | `MultiScaleTileEngine` generates regular grids and maintains exact inverse matrices $\mathbf{H}_k^{-1}$ | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-06-02** | 2D Distance-Weighted Canvas Stitcher | `TileCanvasStitcher` blends overlapping tile masks with zero visible border seam artifacts | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-06-03** | Vector Polygon Coordinate Inversion Suite | System projects tile-space contours back to native coordinates matching ground truth | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-06-04** | 50 MP Memory Ceiling & VRAM Benchmark | Complete 50 MP multi-scale analysis completes within $\le 8\text{ GB}$ VRAM ceiling | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-07: Unified Mask Architecture, Multi-Detector Fusion & Lineage Graph

**1. Phase ID & Title:** `AIF-IML-07: Unified Mask Architecture, Multi-Detector Fusion & Lineage Graph`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the multi-detector evidence fusion engine and spatial lineage graph under `src/ps05/engines/image/iml/fusion/`. Integrate spatial outputs across IRE (CMFD, noise, ELA), AIM (TruFor, inpainting), and FPA (face seams). Enforce the anti-averaging invariant: prohibit naive arithmetic score averaging. Implement pairwise Jaccard overlap clustering ($\operatorname{IoU} \ge 0.50$) to merge corroborated candidate regions. Formulate the consensus scoring algorithm weighting independent evidence sources while accounting for shared backbone co-dependencies. Build the 7-state decision gate and explicit conflict logging engine.
**4. Topics & Subtopics:**
- Spatial Evidence Dependency DAG: Modeling causal dependencies and shared feature backbones among detectors.
- Pairwise Spatial IoU Clustering: Grouping overlapping regional detections into unified candidate clusters.
- Independent Evidence Consensus Scoring: Calculating Bayesian/noisy-OR consensus confidence $C_{\text{fused}}(\mathcal{R})$.
- Anti-Averaging Invariant Enforcement: Trapping and rejecting naive arithmetic mask averaging attempts.
- Explicit Conflict Logging: Documenting opposing detector findings (e.g. CMFD duplicate vs authentic sensor noise).
- 7-State Localisation Decision Gate: Emitting canonical outcome states with automated abstention on low quality.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/fusion/` package and implement `MultiDetectorFusionEngine`.
2. Build `EvidenceDependencyDAG` tracking upstream model architectures and feature backbones.
3. Build `SpatialIoUClusterer` grouping candidate regions across detectors using Jaccard threshold $\ge 0.50$.
4. Build `ConsensusScoringEngine` computing fused confidence and logging co-dependent feature relationships.
5. Implement `LocalisationDecisionGate` mapping fused findings to the 7 canonical outcome states.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    DetectorOutputs["Outputs from IRE, AIM, FPA (Masks, Boxes, Confidence)"] --> DAGLoad["Load Evidence Dependency DAG"]
    DAGLoad --> IoUCluster["Calculate Pairwise IoU Across Regions (IoU >= 0.50)"]
    IoUCluster --> ClusterEval{"Multiple Independent Detectors Corroborate?"}
    ClusterEval -- Yes --> ConsensusCalc["Compute Fused Consensus Score (Noisy-OR Formulation)"]
    ClusterEval -- Conflict --> LogConflict["Log Disagreement Entry (Status: LOCALISATION_UNCERTAIN)"]
    ClusterEval -- Single --> SingleDet["Record Single-Detector Anomaly"]
    ConsensusCalc & LogConflict & SingleDet --> DecisionGate["Execute 7-State Decision Gate"]
    DecisionGate --> FinalResult["Compile IMLLocalizationResult with Full Evidence Lineage"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, NetworkX (DAG modeling), Pydantic v2, NumPy, SciPy.
**8. Prerequisites & Dependencies:**
Phases AIF-IML-01 through AIF-IML-06 completed; specialist detector outputs available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/fusion/__init__.py`
- `src/ps05/engines/image/iml/fusion/dag.py`
- `src/ps05/engines/image/iml/fusion/clusterer.py`
- `src/ps05/engines/image/iml/fusion/consensus.py`
- `src/ps05/engines/image/iml/fusion/decision_gate.py`
- `tests/unit/aif/test_iml_fusion.py`
**10. Failure Cases & Risk Mitigations:**
- Co-dependent models inflating confidence: Prevented by DAG dependency check discounting shared backbones.
- Naive score averaging in UI: Prevented by schema validation requiring structured region records with individual scores.
**11. Security & Privacy Considerations:**
Lineage graphs are serialized into immutable JSON records stamped with examiner Ed25519 signatures.
**12. Acceptance Criteria:**
- Prohibits unweighted arithmetic mask averaging; raises `ArchitectureViolationError` on violation.
- Merges overlapping candidate regions ($\operatorname{IoU} \ge 0.50$) while preserving individual detector provenance.
- Emits all 7 canonical outcome states correctly based on deterministic quality and consensus triggers.
**13. Definition of Done:**
Multi-detector fusion engine, lineage DAG, and decision gate implemented, verified on conflict fixtures.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-07-01** | Evidence Dependency DAG & Co-Dependency Engine| `EvidenceDependencyDAG` tracks shared backbones and prevents artificial confidence inflation | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-07-02** | Spatial IoU Clustering & Region Merger | `SpatialIoUClusterer` groups overlapping regions ($\operatorname{IoU} \ge 0.50$) across disparate engines | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-07-03** | Anti-Averaging Invariant Enforcement Guard | System intercepts naive arithmetic mask averaging and asserts structured finding contracts | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-07-04** | 7-State Localisation Decision Gate | Decision gate correctly emits all 7 states, including `INCONCLUSIVE_LOW_QUALITY` | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-08: Localisation Benchmarking, Ground-Truth Datasets & Metric Harness

**1. Phase ID & Title:** `AIF-IML-08: Localisation Benchmarking, Ground-Truth Datasets & Metric Harness`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the standardized localization benchmarking and mathematical evaluation harness under `src/ps05/engines/image/iml/benchmark/`. Integrate public ground-truth corpora (CASIA v1/v2, Columbia, COVERAGE, NIST16, DEFACTO). Enforce the zero-leakage source-group splitting invariant: parent authentic scenes and all derived manipulations must reside strictly within the same split partition. Implement the complete pixel-level metric suite (Precision, Recall, F1, IoU, Dice, MCC, boundary F1 with $\tau = 2\text{ px}$) with division-by-zero protection. Enforce independent evaluation of image-level classification (ROC-AUC, CDR @ 0.01 FAR) versus pixel-level localization.
**4. Topics & Subtopics:**
- Ground-Truth Benchmark Corpora Integration: CASIA, Columbia, COVERAGE, NIST16, DEFACTO dataset cards.
- Zero-Leakage Grouped Partitioning: GroupKFold partitioning on parent scene hashes ($\mathcal{G} \cap \mathcal{G}' = \emptyset$).
- Pixel-Level Metric Suite: Mathematical implementations of IoU, Dice, MCC, and boundary F1 with safe division.
- Image-Level vs Pixel-Level Metric Separation: Independent reporting of whole-frame classification vs spatial segmentation.
- Cross-Dataset & Generalisation Testing: Measuring transfer performance drop $\Delta\operatorname{IoU}_{\text{cross}}$ across unseen corpora.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/benchmark/` package and implement `LocalisationBenchmarkRunner`.
2. Build `GroundTruthDatasetCard` loader parsing binary ground-truth masks and parent scene identifiers.
3. Build `SourceGroupLeakageChecker` asserting zero intersection of parent scene hashes across train/cal/val/test splits.
4. Implement `PixelMetricCalculator` computing IoU, Dice, MCC, and boundary F1 with zero-denominator safety.
5. Build `CrossDatasetTransferMatrix` executing zero-shot evaluation across independent benchmark corpora.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    CorpusLoad["Load Benchmark Corpora (CASIA, Columbia, COVERAGE, NIST16)"] --> GroupSplit["Source-Group Partitioning (Parent Scene Key)"]
    GroupSplit --> LeakCheck{"Assert Disjoint Group Sets (G cap G' == empty)?"}
    LeakCheck -- Failed --> LeakAbort["Abort: DataLeakageDetectedError"]
    LeakCheck -- Passed --> BenchRun["Execute Localisation Benchmark Runner"]
    BenchRun --> ImageMetrics["Compute Image-Level Metrics (ROC-AUC, CDR @ 0.01 FAR)"]
    BenchRun --> PixelMetrics["Compute Pixel-Level Metrics (IoU, Dice, MCC, Boundary F1)"]
    ImageMetrics & PixelMetrics --> CrossDataset["Execute Cross-Dataset Transfer Matrix"]
    CrossDataset --> BenchReport["Compile Standardized Localisation Evaluation Report"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, Scikit-learn, NumPy, Pandas, SciPy, Pydantic v2.
**8. Prerequisites & Dependencies:**
Phases AIF-IML-01 through AIF-IML-07 completed; benchmark corpora accessible.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/benchmark/__init__.py`
- `src/ps05/engines/image/iml/benchmark/runner.py`
- `src/ps05/engines/image/iml/benchmark/metrics.py`
- `src/ps05/engines/image/iml/benchmark/dataset_card.py`
- `tests/unit/aif/test_iml_benchmark.py`
**10. Failure Cases & Risk Mitigations:**
- Empty ground truth (authentic image) evaluated: Handled via zero-denominator logic ($\operatorname{IoU} = 1.0$ if predicted mask is empty, $0.0$ if false-alarm mask emitted).
- Benchmark optimum-MCC threshold applied to deployment: Trapped by configuration validator enforcing frozen deployment thresholds calibrated on $D_{\text{cal}}$.
**11. Security & Privacy Considerations:**
Benchmark manifests must be stored in RFC 8785 canonical JSON with SHA-256 bitstream checksums.
**12. Acceptance Criteria:**
- Pixel IoU, Dice, MCC, and boundary F1 calculate accurately and match theoretical Scikit-learn reference values.
- Source-group partitioning guarantees zero cross-split scene overlap ($\mathcal{G} \cap \mathcal{G}' = \emptyset$).
- Image-level detection and pixel-level localization reported on strictly independent evaluation axes.
**13. Definition of Done:**
Benchmark runner, metric calculator, and leakage checker implemented, verified on benchmark corpora.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-08-01** | Zero-Leakage Source-Scene Split Engine | Automated test asserts zero cross-split intersection of parent scene hashes | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-08-02** | Pixel-Level Metric Suite with Safe Division | Metrics engine calculates IoU, Dice, MCC, and boundary F1 with zero division crashes | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-08-03** | Independent Image vs Pixel Evaluation Protocol | Benchmark runner outputs separate image-level ROC-AUC and pixel-level mask IoU | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-08-04** | Cross-Dataset Transfer Matrix Runner | Runner measures zero-shot degradation $\Delta\operatorname{IoU}_{\text{cross}}$ across independent corpora | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-09: Forensic Examiner Review Workbench & Section 65B/63 BSA Dossier

**1. Phase ID & Title:** `AIF-IML-09: Forensic Examiner Review Workbench & Section 65B/63 BSA Dossier`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the examiner-facing interactive review workbench and structured legal dossier generator under `src/ps05/engines/image/iml/ui/` and `src/ps05/engines/image/iml/reporting/`. Build the multi-layer canvas allowing investigators to toggle and blend between original exhibits, probability maps, binary masks, anomaly heatmaps, and reliability masks with dynamic opacity and threshold sliders ($< 50\text{ ms}$ latency). Implement the examiner disposition workflow (`ACCEPTED`, `REJECTED`, `MODIFIED`) with mandatory audit logging. Generate Section 63 BSA certified PDF dossiers containing exhibit SHA-256 hashes, vector polygon overlays, calibrated ECE records, detector provenance, and examiner digital signatures.
**4. Topics & Subtopics:**
- Interactive Multi-Layer Canvas: Original exhibit, calibrated probability map, binary mask, anomaly map, and reliability map.
- Real-Time Opacity & Threshold Sliders: Interactive threshold filtering ($\tau \in [0.0, 1.0], R_{\min} \in [0.0, 1.0]$) rendering vector contours.
- Synchronized Split-View Panning: Panning and zooming across donor and recipient regions in copy-move examinations.
- Examiner Disposition Workflow: Marking candidate regions as `ACCEPTED`, `REJECTED`, or `MODIFIED` with mandatory audit rationale.
- Section 65B/63 BSA Legal Dossier: Compiling certified PDF reports with SHA-256 manifests and vector overlays.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/ui/` and `src/ps05/engines/image/iml/reporting/` packages.
2. Build `ExaminerCanvasAdapter` generating Archify JSON IR visual layers for multi-layer rendering.
3. Build `ExaminerDispositionManager` recording reviewer accept/reject decisions with examiner Ed25519 signatures.
4. Build `LegalDossierCompiler` generating Section 65B/63 BSA certified PDF reports via WeasyPrint / ReportLab.
5. Create automated test verifying dossier rendering and bitstream integrity against Indian legal standards.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    Result["IMLLocalizationResult & Stored WORM Masks"] --> CanvasAdapter["Generate Archify JSON IR Visual Layers"]
    CanvasAdapter --> WorkbenchUI["Examiner Workbench (Multi-Layer Canvas & Sliders)"]
    WorkbenchUI --> ExaminerReview["Examiner Reviews Regions & Adjusts Threshold Sliders"]
    ExaminerReview --> DispositionTag["Assign Disposition: ACCEPTED / REJECTED / MODIFIED"]
    DispositionTag --> AuditLog["Append Examiner Rationale to Tamper-Proof Audit Trail"]
    AuditLog --> DossierGen["Compile Section 65B / 63 BSA Legal Dossier"]
    DossierGen --> SignDossier["Sign PDF with Examiner Ed25519 Key & TSA Timestamp"]
    SignDossier --> CourtReady["Structured Evidentiary PDF Export"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, FastAPI, Archify JSON IR, WeasyPrint / ReportLab, Ed25519 cryptography, Jinja2.
**8. Prerequisites & Dependencies:**
Phases AIF-IML-01 through AIF-IML-08 completed; platform legal reporting templates available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/ui/__init__.py`
- `src/ps05/engines/image/iml/ui/adapter.py`
- `src/ps05/engines/image/iml/reporting/__init__.py`
- `src/ps05/engines/image/iml/reporting/dossier.py`
- `tests/unit/aif/test_iml_reporting.py`
**10. Failure Cases & Risk Mitigations:**
- Examiner attempts to modify raw mask bitstream: Prevented by POSIX 0400 WORM vault locking; modifications stored as separate derived annotation layers.
- Missing cryptographic signature: Dossier compiler aborts export if examiner private key is not unlocked.
**11. Security & Privacy Considerations:**
Exported dossiers must include explicit legal disclaimers detailing tested manipulation scope and known forensic limitations.
**12. Acceptance Criteria:**
- Multi-layer canvas renders in $< 50\text{ ms}$ upon slider threshold adjustment.
- Examiner dispositions recorded in tamper-proof audit log with cryptographic timestamps.
- Certified PDF dossier compiles cleanly conforming strictly to Section 63 BSA 2023 evidentiary rules.
**13. Definition of Done:**
Workbench adapter, disposition manager, and legal dossier compiler implemented, certified PDF verified.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-09-01** | Multi-Layer Examiner Canvas & Slider Engine | Workbench adapter generates Archify JSON IR layers supporting dynamic threshold sliders | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-09-02** | Examiner Disposition Audit Trail Manager | System records reviewer accept/reject decisions with Ed25519 examiner signatures | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-09-03** | Section 63 BSA Certified Legal Dossier | Dossier compiler generates structured PDF with vector overlays and SHA-256 manifests | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-09-04** | Synchronized Split-View Panning Engine | UI adapter supports synchronized panning/zooming across donor and recipient regions | `NOT_STARTED` | Awaits phase activation |

---

### Phase AIF-IML-10: Security Hardening, Resource Ceilings & Release Readiness

**1. Phase ID & Title:** `AIF-IML-10: Security Hardening, Resource Ceilings & Release Readiness`
**2. Current Status:** `PLANNED`
**3. Purpose:** Execute defensive security hardening, resource ceiling enforcement, and full regression release testing across the complete IMLF workstream under `src/ps05/engines/image/iml/security/`. Enforce defensive decompression bomb thresholds (PIL `MAX_IMAGE_PIXELS = 100_000_000`), Linux cgroup quotas ($\le 16\text{ GB}$ RAM, $\le 8\text{ GB}$ VRAM), and 300-second hard worker execution timeouts. Execute continuous regression suites ensuring no metric degradation across frozen golden manifests. Conduct 100% offline air-gap network packet audits. Perform comprehensive licensing compliance audits to verify zero restrictive proprietary dependencies.
**4. Topics & Subtopics:**
- Decompression Bomb Defense: Header inspection and 100 MP hard pixel ceilings trapping decompression bombs.
- Linux cgroups & Resource Quotas: Enforcing host RAM $\le 16\text{ GB}$, GPU VRAM $\le 8\text{ GB}$, and 300s timeouts.
- Air-Gap Network Isolation Audit: Verifying zero outbound sockets or telemetry during full pipeline execution.
- 5-Run Deterministic Reproducibility: Validating bit-for-bit identical metric outputs across repeated runs with fixed seeds.
- Open-Source License Audit: Verifying Apache 2.0, MIT, or permissible research licenses across all models and libraries.
**5. Exact Tasks:**
1. Create `src/ps05/engines/image/iml/security/` package and implement `SecuritySandboxManager`.
2. Build `DecompressionBombGuard` inspecting file headers and trapping recursive compression bombs.
3. Build `ResourceQuotaEnforcer` monitoring worker RAM/VRAM consumption and terminating runaway jobs.
4. Build `AirGapNetworkAuditor` capturing network sockets during end-to-end execution to assert offline isolation.
5. Execute end-to-end master regression test suite across all 11 IMLF phases.
**6. Detailed Execution Workflow:**
```mermaid
flowchart TD
    ImgIn["Incoming Exhibit Bitstream"] --> HeaderAudit["Inspect Headers & Compress Ratio (Limit <= 100 MP)"]
    HeaderAudit -- Bomb Detected --> TrapBomb["Raise DecompressionBombExceededError & Abort"]
    HeaderAudit -- Clean --> WorkerSandbox["Launch Sandboxed Worker (cgroups: RAM <= 16 GB, VRAM <= 8 GB)"]
    WorkerSandbox --> TimeoutTimer["Set 300s Hard SIGKILL Execution Timer"]
    TimeoutTimer --> RunPipeline["Execute Full End-to-End IMLF Localisation Pipeline"]
    RunPipeline --> SocketAudit["Network Packet Auditor Asserts Zero Outbound Sockets"]
    SocketAudit --> ReproduceCheck["5-Run Reproducibility Audit (Assert Bit-Identical Scores)"]
    ReproduceCheck --> ReleaseReady["Release Gate Passed: Ready for Production Deployment"]
```
**7. Technologies, Tools & Frameworks:**
Python 3.12, Linux cgroups, pytest, resource, psutil, tcpdump/tshark.
**8. Prerequisites & Dependencies:**
Phases AIF-IML-00 through AIF-IML-09 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/image/iml/security/__init__.py`
- `src/ps05/engines/image/iml/security/sandbox.py`
- `src/ps05/engines/image/iml/security/bomb_guard.py`
- `tests/integration/aif/test_iml_end_to_end.py`
**10. Failure Cases & Risk Mitigations:**
- Malformed header crash: Trapped by isolated worker process; failure cleanly reported as `ANALYSIS_FAILED` without taking down parent platform.
- Floating-point non-determinism: Pinned via `torch.use_deterministic_algorithms(True)` and fixed seeds.
**11. Security & Privacy Considerations:**
All temporary buffers and tile caches must be securely wiped using DoD 5220.22-M zeroing upon job completion.
**12. Acceptance Criteria:**
- 100% pass rate across all IMLF unit, integration, and security test suites.
- Traps and rejects images exceeding 100 MP or compression ratios $> 10:1$ before memory allocation.
- Zero outbound network packets detected during air-gap network isolation audit.
**13. Definition of Done:**
All 11 IMLF phases completed, all 44 checkpoints verified, end-to-end regression test suite passing with 100% exit code 0.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-IML-CP-10-01** | Decompression Bomb & Image Bomb Defense | `DecompressionBombGuard` traps and rejects files $> 100\text{ MP}$ before memory allocation | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-10-02** | Linux cgroup Resource Quotas & Timeout | Sandbox terminates runaway test jobs exceeding 16 GB RAM or 300s execution timeout | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-10-03** | Air-Gapped Network Isolation Audit | Automated packet auditor verifies zero outbound network calls during full execution | `NOT_STARTED` | Awaits phase activation |
| **AIF-IML-CP-10-04** | Master Regression Suite & Release Readiness | Complete integration suite passes with 100% exit code 0; zero license conflicts | `NOT_STARTED` | Awaits phase activation |

---

## 6. Dedicated Geospatial Forensics Engineering Playbook (AIF-GEO-00 through AIF-GEO-10)

The **AIF-GEO** workstream delivers end-to-end geospatial evidence extraction, geographic coordinate normalization, track-to-image correlation, visual location recovery, solar/shadow verification, environmental consistency auditing, multi-image clustering, and cross-evidence conflict graphing within the PS-05 platform. It integrates natively with CEIPL for cryptographic provenance and reuses core AIF visual processing infrastructure.

```mermaid
flowchart TD
    G0["AIF-GEO-00: Audit & Architecture"] --> G1["AIF-GEO-01: GPS Extraction & Validation (GEO-01, 02)"]
    G0 --> G2["AIF-GEO-02: Geodesy & Uncertainty (GEO-05, 06)"]
    G1 & G2 --> G3["AIF-GEO-03: Geographic Enrichment & Map (GEO-03, 04, 26)"]
    G1 & G2 --> G4["AIF-GEO-04: Track Correlation & Timeline (GEO-07, 08)"]
    G0 --> G5["AIF-GEO-05: Visual Geolocation & Landmarks (GEO-09, 10, 21, 22)"]
    G1 & G2 --> G6["AIF-GEO-06: Environmental & Terrain (GEO-11, 12, 13)"]
    G1 & G5 --> G7["AIF-GEO-07: Location Manipulation & Hardware (GEO-14, 15, 17, 18, 19)"]
    G3 & G4 & G7 --> G8["AIF-GEO-08: Cross-Evidence Conflict Graph (GEO-16, 20, 23, 24, 25)"]
    G8 --> G9["AIF-GEO-09: Investigator Workbench & Reports"]
    G9 --> G10["AIF-GEO-10: Benchmarks, Privacy & Release"]
```

---

### Phase AIF-GEO-00: Repository Audit, Schemas & Geospatial Architecture Baseline
- **Phase Objective:** Audit existing AIF image parsers, CEIPL cryptographic pipelines, and PostgreSQL database schemas; establish the module boundary for `ps05.engines.image.geo`; create canonical Pydantic v2 contracts and define the dependency graph.
- **Topics & Subtopics:**
  - Audit of ExifTool execution wrappers and safe sandboxing (`safe_decode.py`).
  - Spatial database evaluation (PostgreSQL + PostGIS vs relational float fallback).
  - Pydantic v2 contracts for geospatial observations, candidates, and conflict graphs.
  - Air-gap isolation boundary and local-first data store scoping.
- **Exact Engineering Tasks:**
  1. Audit `ps05.engines.image.common` to ensure safe decoding hooks prevent decompression bombs.
  2. Implement `ps05/engines/image/geo/__init__.py` and establish module package architecture.
  3. Define initial Pydantic contracts in `ps05/engines/image/geo/schemas.py`.
  4. Write architectural decision records (ADR) for PostGIS spatial indexing and local SQLite gazetteer caches.
- **Dependencies:** Phase 0 (Architecture Baseline & Standards), AIF-A0 (AIF Architecture Baseline).
- **Recommended Technologies:** Python 3.11/3.12, Pydantic v2, PostgreSQL 15+ / PostGIS 3.3+.
- **Expected Artifacts:** `ps05/engines/image/geo/schemas.py`, `tests/unit/test_geo_schemas.py`.
- **Validation & Testing:** Schema serialization/deserialization tests; PostGIS connection tests (`test_geo_schemas.py`).
- **Failure Modes:** Malformed schemas causing serialization errors; PostGIS extension unavailable on target system (triggers relational float fallback).
- **Security & Privacy:** Enforce extra-field forbidding on Pydantic models; ensure no telemetry or external DNS resolution occurs.
- **Acceptance Criteria:** 100% test pass on Pydantic v2 schema validation; zero cyclic dependencies across `ps05.engines.image`.
- **Definition of Done:** Module scaffold created, contracts validated, ADR documented, and unit test suite passing.
- **Current Status:** `PLANNED` (Architecture and contracts formally specified in TRD Section 10.10 & 12.6).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-00-C1** | Package Scaffold & Directory Tree | Creates `ps05.engines.image.geo` package structure. | Directory inspection & import test | `NOT_STARTED` |
| **AIF-GEO-00-C2** | Pydantic v2 Contract Suite | Implements `GeospatialObservationSchema`, `GeospatialCandidateSchema`. | `pytest tests/unit/test_geo_schemas.py` | `NOT_STARTED` |
| **AIF-GEO-00-C3** | PostGIS & Relational Fallback DDL | Validates DDL migration script with spatial and fallback columns. | Database migration dry-run test | `NOT_STARTED` |
| **AIF-GEO-00-C4** | Air-Gap Environment Audit | Confirms isolation boundary and local SQLite cache directories. | Filesystem & sandbox audit | `NOT_STARTED` |

---

### Phase AIF-GEO-01: Comprehensive GPS Metadata Extraction & Coordinate Validation
- **Phase Objective:** Implement deep metadata extraction across EXIF, XMP, IPTC, and MakerNotes; execute mathematical validation of coordinates, hemisphere signs, rational values, and anomaly detection.
- **Primary Requirements Covered:** GEO-01, GEO-02.
- **Topics & Subtopics:**
  - ExifTool CLI argument array execution under memory caps (`RLIMIT_AS=512MB`).
  - Sexagesimal DMS rational decoding with zero-denominator protection.
  - Coordinate boundary checks ($-90 \le \phi \le 90$, $-180 \le \lambda \le 180$).
  - Anomaly detection: Null Island $(0,0)$, integer truncation, contradictory EXIF vs XMP coordinates, cloned coordinates across exhibits.
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/metadata_parser.py` invoking ExifTool via safe subprocess pipes.
  2. Implement `ps05/engines/image/geo/validator.py` decoding rational triples and hemisphere references.
  3. Implement anomaly detection rules flagging out-of-bounds, default, truncated, and contradictory tags.
  4. Integrate CEIPL raw-byte observation preservation (exact tag names, raw bytes, normalized values).
- **Dependencies:** AIF-GEO-00, AIF-A1 (CEIPL Foundation), AIF-A7 (Metadata Audit Baseline).
- **Recommended Technologies:** ExifTool 12.70+, Python `subprocess`, Pydantic v2.
- **Expected Artifacts:** `ps05/engines/image/geo/metadata_parser.py`, `ps05/engines/image/geo/validator.py`, `tests/unit/test_geo_exif_deep.py`.
- **Validation & Testing:** 200 multi-device sample images with synthetic anomalies (`test_geo_exif_deep.py`, `test_geo_anomalies.py`).
- **Failure Modes:** Corrupt IFD headers; division-by-zero rationals; process timeouts on pathological image headers.
- **Security & Privacy:** Command array execution prevents shell injection; memory limits prevent decompression exploits; input files treated as read-only.
- **Acceptance Criteria:** 100% field extraction recall on standard EXIF 2.32 GPS tags; 100% detection of synthetic coordinate anomalies.
- **Definition of Done:** Metadata extraction and validation engine passing all unit tests with zero unhandled exceptions.
- **Current Status:** `PLANNED` (Technical specification detailed in TRD Section 10.10.1 GEO-01 & GEO-02).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-01-C1** | ExifTool Array Wrapper Harness | Implements sandboxed ExifTool execution with timeout & memory caps. | Process isolation & error test | `NOT_STARTED` |
| **AIF-GEO-01-C2** | DMS-to-Decimal Rational Decoder | Decodes sexagesimal rationals with zero-denominator guards. | Unit tests on rational triples | `NOT_STARTED` |
| **AIF-GEO-01-C3** | Boundary & Hemisphere Validation | Validates geodetic bounds and hemisphere sign inversion. | Edge case tests (Poles, Equator) | `NOT_STARTED` |
| **AIF-GEO-01-C4** | Anomaly & Contradiction Engine | Flags Null Island, integer truncation, and EXIF/XMP tag deltas. | Anomaly detection benchmark | `NOT_STARTED` |

---

### Phase AIF-GEO-02: Geodesy, Uncertainty Propagation & Temporal Semantics
- **Phase Objective:** Implement high-precision geodetic calculations on the WGS84 ellipsoid; establish spatial uncertainty models and propagate error bounds; execute temporal normalization and camera clock drift regression.
- **Primary Requirements Covered:** GEO-05, GEO-06 (and foundations for GEO-07, GEO-08).
- **Topics & Subtopics:**
  - Spherical Haversine screening vs WGS84 Karney ellipsoidal geodesic distance (`pyproj.Geod`).
  - Positional uncertainty propagation ($\sigma_{\text{diff}} = \sqrt{\sigma_1^2 + \sigma_2^2}$) and DOP semantic handling.
  - Multi-field timestamp alignment (`DateTimeOriginal`, `GPSTimeStamp`, `OffsetTimeOriginal`).
  - Linear clock drift regression ($\Delta t(t) = a \cdot t + b$) across multi-image device sequences.
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/geodesy.py` wrapping `pyproj.Geod(ellps='WGS84')` for inverse and direct geodesic problems.
  2. Implement uncertainty modeling extracting `GPSHPositioningError` and estimating HDOP user equivalent range error ($\text{UERE} = 3.5\text{m}$).
  3. Implement temporal normalization engine resolving timezones, UTC conversions, and clock drift.
- **Dependencies:** AIF-GEO-00, AIF-GEO-01.
- **Recommended Technologies:** `pyproj` 3.6+, NumPy, SciPy.
- **Expected Artifacts:** `ps05/engines/image/geo/geodesy.py`, `tests/unit/test_geo_geodesy.py`.
- **Validation & Testing:** National Geodetic Survey (NGS) reference baselines; synthetic clock drift regression fixtures (`test_geo_geodesy.py`, `test_geo_temporal.py`).
- **Failure Modes:** Numerical instability on near-antipodal coordinates; ambiguous local timezones without offset tags.
- **Security & Privacy:** Mathematical operations execute in deterministic memory; no external network calls.
- **Acceptance Criteria:** Geodesic distance calculation error $< 10^{-6}\text{ meters}$ relative to NGS benchmarks; linear clock drift regression recovers synthetic drift rates with $R^2 > 0.98$.
- **Definition of Done:** Geodesy, uncertainty, and temporal alignment algorithms implemented and benchmarked.
- **Current Status:** `PLANNED` (Mathematical formulations detailed in TRD Section 10.10.2).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-02-C1** | Karney WGS84 Geodesic Engine | Implements ellipsoidal geodesic distance & forward/reverse azimuths. | NGS benchmark comparison tests | `NOT_STARTED` |
| **AIF-GEO-02-C2** | Spatial Uncertainty Propagation | Models HPE and propagates standard errors ($\sigma_{\text{diff}}$). | Uncertainty propagation tests | `NOT_STARTED` |
| **AIF-GEO-02-C3** | Multi-Source Timestamp Parser | Normalizes UTC instants and resolves timezone offsets. | Timezone ambiguity test suite | `NOT_STARTED` |
| **AIF-GEO-02-C4** | Camera Clock Drift Regressor | Computes linear clock drift rate $a$ and baseline offset $b$. | Regression tests on multi-photo logs | `NOT_STARTED` |

---

### Phase AIF-GEO-03: Geographic Place Enrichment & Offline Map Interface
- **Phase Objective:** Build local gazetteer and administrative boundary resolution; provide controlled, rate-limited online reverse-geocoding adapters; generate interactive MapLibre GL JS / Leaflet vector layers and enforce air-gapped isolation.
- **Primary Requirements Covered:** GEO-03, GEO-04, GEO-26.
- **Topics & Subtopics:**
  - Local SQLite gazetteer resolution (GeoNames + Bihar Police administrative boundaries).
  - Controlled online enrichment adapter (Nominatim / Pelias) with strict query minimization.
  - GeoJSON FeatureCollection generation with distinct marker taxonomy.
  - Offline vector tile bundling (`.mbtiles`) and kernel-level network isolation verification.
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/geocoder.py` supporting SQLite local store and rate-limited HTTP adapter.
  2. Implement `ps05/engines/image/geo/map_interface.py` transforming findings into standardized GeoJSON layers.
  3. Pre-seed local database with Bihar administrative boundaries and police station jurisdictions.
  4. Write network isolation test suite verifying zero socket emissions in air-gap mode.
- **Dependencies:** AIF-GEO-01, AIF-GEO-02.
- **Recommended Technologies:** SQLite, `shapely`, `geopandas`, MapLibre GL JS, Leaflet.
- **Expected Artifacts:** `ps05/engines/image/geo/geocoder.py`, `ps05/engines/image/geo/map_interface.py`, `tests/integration/test_geo_airgap_isolation.py`.
- **Validation & Testing:** Offline reverse geocoding accuracy tests; packet capture network isolation verification (`test_geo_airgap_isolation.py`).
- **Failure Modes:** Local gazetteer missing rural village names; external API rate limit exhaustion (gracefully caught with offline fallback).
- **Security & Privacy:** Strictly prohibit transmission of image pixels; query coordinates truncated to 4 decimal places; append-only audit logging for external queries.
- **Acceptance Criteria:** Local reverse geocoding resolves $> 95\%$ of Bihar district/taluk headquarters in offline mode; zero outbound packets emitted during air-gap test.
- **Definition of Done:** Geocoding engine and map generation layer functioning offline with audited fallback paths.
- **Current Status:** `PLANNED` (Architecture specified in TRD Section 10.10.1 & 10.10.4).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-03-C1** | Local SQLite Gazetteer Engine | Resolves coordinates to Bihar administrative hierarchy offline. | Offline address resolution test | `NOT_STARTED` |
| **AIF-GEO-03-C2** | Controlled Online Provider Adapter | Rate-limited Nominatim adapter with query minimization & audit. | Mock HTTP provider & audit test | `NOT_STARTED` |
| **AIF-GEO-03-C3** | GeoJSON Map Layer Generator | Generates styled GeoJSON FeatureCollections for MapLibre/Leaflet. | GeoJSON schema validation test | `NOT_STARTED` |
| **AIF-GEO-03-C4** | Air-Gap Network Isolation Audit | Verifies zero outbound network packets emitted in offline mode. | Automated `tcpdump` socket auditor | `NOT_STARTED` |

---

### Phase AIF-GEO-04: GPS Track Correlation, Telemetry & Movement Plausibility
- **Phase Objective:** Ingest independently seized GPS tracks (GPX, KML, NMEA, FIT, CSV); perform temporal synchronization and geodesic linear interpolation; execute kinematic velocity gating and Kalman filter trajectory smoothing.
- **Primary Requirements Covered:** GEO-07, GEO-08.
- **Topics & Subtopics:**
  - Multi-format track parsing (GPX XML, KML, NMEA 0183 sentences, FIT binary, CSV).
  - Geodesic linear interpolation with strict non-extrapolation boundary enforcement.
  - Multi-tier velocity gating ($v_{\text{avg}} = d / \Delta t$) for pedestrian, vehicular, and flight speeds.
  - Linear Kalman filter trajectory smoothing for noisy multi-point tracks.
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/track_correlator.py` parsing GPX, KML, NMEA, FIT, and CSV telemetry logs.
  2. Implement temporal interpolation locating track bounding samples and computing intermediate coordinates.
  3. Implement kinematic gating flagging teleportation anomalies ($v > 260\text{ m/s}$).
  4. Implement discrete linear Kalman filter state estimation for track sequences.
- **Dependencies:** AIF-GEO-01, AIF-GEO-02.
- **Recommended Technologies:** `gpxpy`, `pyproj`, NumPy, SciPy.
- **Expected Artifacts:** `ps05/engines/image/geo/track_correlator.py`, `tests/unit/test_geo_tracks.py`.
- **Validation & Testing:** Track correlation test suite with known offsets, sparse points, and synthetic teleportations (`test_geo_tracks.py`).
- **Failure Modes:** Malformed XML in GPX; non-monotonic track timestamps; tracks with temporal gaps exceeding interpolation limits.
- **Security & Privacy:** Track files parsed in isolated memory; never extrapolate beyond track bounds.
- **Acceptance Criteria:** 100% detection of synthetic teleportation anomalies; non-extrapolation invariant verified when photo timestamp is outside track duration.
- **Definition of Done:** Track correlation engine tested and integrated with case exhibit management.
- **Current Status:** `PLANNED` (Mathematical derivations in TRD Section 10.10.2).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-04-C1** | Multi-Format Track Parser | Parses GPX, KML, NMEA 0183, FIT, and CSV track files safely. | Multi-format parser test suite | `NOT_STARTED` |
| **AIF-GEO-04-C2** | Geodesic Linear Interpolator | Interpolates image coordinates along track with boundary checks. | Interpolation accuracy tests | `NOT_STARTED` |
| **AIF-GEO-04-C3** | Kinematic Velocity Gating | Flags implausible velocities across chronologically ordered exhibits. | Teleportation detection suite | `NOT_STARTED` |
| **AIF-GEO-04-C4** | Kalman Filter Track Smoother | Applies discrete linear Kalman filter to filter GPS measurement noise. | Noise reduction evaluation | `NOT_STARTED` |

---

### Phase AIF-GEO-05: Visual Geolocation, Landmark Matching & Geometric Homography
- **Phase Objective:** Extract visual location clues (OCR road signs, town names, milestones) when GPS metadata is missing; compute visual embeddings and rank regional candidate locations; execute SIFT/ORB feature matching and RANSAC homography against reference orthophotos.
- **Primary Requirements Covered:** GEO-09, GEO-10, GEO-21, GEO-22.
- **Topics & Subtopics:**
  - Multilingual PaddleOCR extraction of signboards, highway markers, and milestone text (Hindi, English, Bengali, Urdu).
  - Scene classification and SigLIP feature embedding retrieval.
  - Multi-granularity candidate ranking (`COUNTRY`, `STATE`, `DISTRICT`, `CITY`, `LOCALITY`).
  - Projective homography ($\mathbf{x}' \sim H \mathbf{x}$) and RANSAC geometric verification against reference photos/satellite imagery.
  - Camera compass heading validation with World Magnetic Model (WMM) declination correction.
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/visual_locator.py` integrating OCR clues with local gazetteer retrieval.
  2. Implement candidate ranking cascade producing Top-5 candidate regions with explicit uncertainty bounds.
  3. Implement `ps05/engines/image/geo/orientation.py` computing circular angular differences and SIFT/RANSAC homographies.
  4. Benchmark GeoCLIP / regional models (classified as `CANDIDATE_NOT_YET_VALIDATED` pending Indian regional evaluation).
- **Dependencies:** AIF-GEO-00, AIF-A4 (Object Detection), AIF-A6 (PaddleOCR Baseline), AIF-A8 (SIFT/RANSAC Baseline).
- **Recommended Technologies:** OpenCV 4.9+, PaddleOCR, SigLIP / CLIP, `pyproj`.
- **Expected Artifacts:** `ps05/engines/image/geo/visual_locator.py`, `ps05/engines/image/geo/orientation.py`, `tests/benchmarks/test_geo_visual_loc.py`.
- **Validation & Testing:** 150-sample curated Bihar landmark benchmark; synthetic affine homography test set (`test_geo_visual_loc.py`, `test_geo_homography.py`).
- **Failure Modes:** Low-resolution unreadable signboards; visually repetitive architectural styles (e.g. generic retail storefronts); severe perspective distortion.
- **Security & Privacy:** Local offline inference; no raw images sent to cloud vision APIs; candidate scores reported as uncalibrated ranks unless benchmark-calibrated.
- **Acceptance Criteria:** True landmark contained in Top-5 candidates for $\ge 80\%$ of recognizable landmark test images; RANSAC homography detects valid planar alignment with $\ge 25$ inliers.
- **Definition of Done:** Visual clue extraction, candidate ranking, and geometric verification operational and benchmarked.
- **Current Status:** `PLANNED` (Methodology specified in TRD Section 10.10.1 & 10.10.2).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-05-C1** | Multilingual Signboard OCR Pipeline | Extracts text from road signs and milestones via PaddleOCR. | OCR text extraction benchmark | `NOT_STARTED` |
| **AIF-GEO-05-C2** | Hierarchical Candidate Ranker | Generates ranked candidate regions from OCR tokens and embeddings. | Top-$k$ candidate accuracy eval | `NOT_STARTED` |
| **AIF-GEO-05-C3** | SIFT/ORB + RANSAC Homography | Computes 2D projective homography against reference orthophotos. | Homography alignment test suite | `NOT_STARTED` |
| **AIF-GEO-05-C4** | Camera Heading & WMM Declination | Compares compass heading to landmark bearing with WMM correction. | Circular angular separation test | `NOT_STARTED` |

---

### Phase AIF-GEO-06: Environmental, Astrometric & Topographic Consistency
- **Phase Objective:** Validate physical consistency between candidate location/time and environmental evidence: compute astronomical solar position and cast shadow geometry; retrieve historical weather reanalysis; correlate GPS altitude with DEM terrain rasters.
- **Primary Requirements Covered:** GEO-11, GEO-12, GEO-13.
- **Topics & Subtopics:**
  - NOAA astronomical solar elevation ($\alpha$) and azimuth ($\gamma_s$) calculation.
  - Gnomon cast shadow geometry ($\tan\alpha \approx h / L$) and inconclusive condition taxonomy.
  - Historical weather reanalysis interface (Open-Meteo Historical API & local ERA5 NetCDF cache).
  - Digital Elevation Model (DEM) sampling via `rasterio` and EGM2008 geoid undulation ($h = H + N$).
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/environment.py` executing NOAA solar vector calculations and shadow checks.
  2. Implement weather reanalysis query adapter with local ERA5 cache and cloud-cover cross-checks.
  3. Implement DEM raster sampling extracting Copernicus GLO-30 ground elevations and computing geoid undulation offsets.
  4. Implement classification logic for inconclusive solar/weather conditions (night, diffuse lighting, elevated bridges).
- **Dependencies:** AIF-GEO-01, AIF-GEO-02, AIF-A3 (Scene Triage).
- **Recommended Technologies:** `pvlib-python`, `rasterio` (GDAL), `xarray` / `netcdf4`, `pyproj`.
- **Expected Artifacts:** `ps05/engines/image/geo/environment.py`, `tests/unit/test_geo_solar_shadow.py`, `tests/unit/test_geo_terrain_elevation.py`.
- **Validation & Testing:** USNO solar table comparison across 500 coordinates; SRTM/Copernicus elevation ground-truth tests (`test_geo_solar_shadow.py`, `test_geo_terrain_elevation.py`).
- **Failure Modes:** Night captures or diffuse overcast lighting (correctly tagged `SOLAR_ANALYSIS_INCONCLUSIVE`); photos taken inside high-rise buildings exceeding DEM terrain height.
- **Security & Privacy:** Solar and elevation calculations operate 100% offline; weather reanalysis uses local historical cache by default.
- **Acceptance Criteria:** Solar angle error $< 0.05^\circ$ relative to NOAA reference tables; elevation engine applies $h = H + N$ geoid correction with sub-meter accuracy.
- **Definition of Done:** Astrometric solar, historical weather, and topographic terrain modules validated against ground-truth datasets.
- **Current Status:** `PLANNED` (Formulas and parameters detailed in TRD Section 10.10.2).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-06-C1** | NOAA Solar Vector & Elevation Engine | Calculates astronomical solar elevation and azimuth for coordinates/time. | NOAA reference comparison test | `NOT_STARTED` |
| **AIF-GEO-06-C2** | Cast Shadow Consistency Verifier | Verifies $\tan\alpha \approx h/L$ and shadow azimuth with inconclusive handling. | Shadow geometry test suite | `NOT_STARTED` |
| **AIF-GEO-06-C3** | Historical Weather Reanalysis Adapter | Retrieves temperature, precipitation, and cloud cover from ERA5 cache. | Weather consistency unit tests | `NOT_STARTED` |
| **AIF-GEO-06-C4** | DEM Raster & Geoid Undulation Engine | Samples Copernicus 30m DEM and computes $h = H + N$ geoid corrections. | Topographic elevation test suite | `NOT_STARTED` |

---

### Phase AIF-GEO-07: Location Manipulation, Duplicate Discovery & Hardware Consistency
- **Phase Objective:** Synthesize metadata anomalies and physical contradictions into typed manipulation findings; detect near-duplicate scenes across transformations; audit camera hardware consistency and evaluate PRNU sensor noise.
- **Primary Requirements Covered:** GEO-14, GEO-15, GEO-17, GEO-18, GEO-19.
- **Topics & Subtopics:**
  - EXIF-to-visual semantic consistency (e.g. marine ocean image with inland GPS coordinates).
  - Screen recapture and poster detection (preventing photos of display monitors from being localized).
  - Multi-tier near-duplicate discovery (SHA-256 byte identity, pHash, SigLIP embeddings, RANSAC homography).
  - Camera hardware consistency (MakerNotes, lens model, serial number hashes, quantization matrix clustering).
  - PRNU sensor pattern noise correlation (classified as `RESEARCH_CANDIDATE`).
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/manipulation.py` synthesizing metadata, timing, and environmental contradictions into forensic findings.
  2. Implement semantic sanity checks cross-referencing extracted coordinates against global landcover maps.
  3. Implement `ps05/engines/image/geo/clustering.py` for near-duplicate scene retrieval across crops and recompression.
  4. Implement `ps05/engines/image/geo/provenance.py` auditing camera serials and executing PRNU wavelet denoising.
- **Dependencies:** AIF-GEO-01, AIF-GEO-02, AIF-GEO-05, AIF-A7 (Metadata Audit), AIF-A9 (CMFD & PRNU Baseline).
- **Recommended Technologies:** OpenCV 4.9+, `imagehash`, PyTorch, SciPy.
- **Expected Artifacts:** `ps05/engines/image/geo/manipulation.py`, `ps05/engines/image/geo/clustering.py`, `ps05/engines/image/geo/provenance.py`.
- **Validation & Testing:** Curated location-spoofed test corpus; duplicate discovery benchmark on transformed images (`test_geo_manipulation_flags.py`, `test_geo_duplicate_scenes.py`).
- **Failure Modes:** Legitimate photos of remote travel posters (detected via moiré analysis); social-media recompression destroying PRNU sensor noise.
- **Security & Privacy:** Typed findings clearly distinguish anomalous metadata from deliberate fraud; no uncalibrated claims of guilt.
- **Acceptance Criteria:** Detects 100% of injected coordinate contradictions; achieves $> 95\%$ recall on cropped and recompressed duplicate scenes.
- **Definition of Done:** Manipulation detection, duplicate retrieval, and camera consistency engines validated.
- **Current Status:** `PLANNED` (Functional requirements specified in TRD Section 10.10.1).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-07-C1** | Typed Location Manipulation Engine | Generates structured findings for coordinate spoofing and teleportation. | Manipulation flag test suite | `NOT_STARTED` |
| **AIF-GEO-07-C2** | EXIF-to-Visual Semantic Checker | Flags marine vs inland and left-hand vs right-hand drive mismatches. | Semantic sanity benchmark | `NOT_STARTED` |
| **AIF-GEO-07-C3** | Multi-Tier Near-Duplicate Finder | Discovers resized, cropped, and recompressed same-scene exhibits. | Duplicate image discovery test | `NOT_STARTED` |
| **AIF-GEO-07-C4** | Hardware & PRNU Sensor Profiler | Audits camera serials, quantization tables, and PRNU noise residuals. | Camera consistency test suite | `NOT_STARTED` |

---

### Phase AIF-GEO-08: Cross-Evidence Spatio-Temporal Graph & Provenance Verification
- **Phase Objective:** Construct formal directed location conflict graphs; validate C2PA Content Credentials provenance; execute multi-image DBSCAN spatio-temporal clustering; execute sub-second PostGIS spatial searches.
- **Primary Requirements Covered:** GEO-16, GEO-20, GEO-23, GEO-24, GEO-25.
- **Topics & Subtopics:**
  - C2PA Content Credentials JUMBF parser, COSE signature check, and location assertion validation.
  - Inter-subsystem bridges linking image coordinates to VISTA CCTV feeds and AURAS audio timestamps.
  - Spatio-temporal DBSCAN clustering with Karney geodesic metric ($\epsilon = 500\text{m}, \Delta t = 2\text{h}$).
  - Directed Evidence Graph construction (`EvidenceNode`, `ObservationNode`, `CoordinateNode`, `FindingNode`).
  - PostGIS spatial indexing (`ST_DWithin`, `ST_Within`, `ST_Intersects`) with case-isolated Row-Level Security.
- **Exact Engineering Tasks:**
  1. Implement `ps05/engines/image/geo/provenance.py` validating C2PA manifests via `c2pa-python`.
  2. Implement `ps05/engines/image/geo/conflict_graph.py` constructing NetworkX directed graphs and exporting Archify JSON IR.
  3. Implement DBSCAN spatio-temporal clustering grouping exhibits into geographic stops and isolating noise points.
  4. Implement spatial search query builder executing parameterized PostGIS queries with RLS case boundaries.
- **Dependencies:** AIF-GEO-01, AIF-GEO-03, AIF-GEO-04, AIF-GEO-07, CEIPL (AIF-A13).
- **Recommended Technologies:** `c2pa-python`, `networkx`, PostGIS, SQLAlchemy 2.0.
- **Expected Artifacts:** `ps05/engines/image/geo/conflict_graph.py`, `tests/integration/test_geo_conflict_graph.py`, `tests/integration/test_geo_spatial_search.py`.
- **Validation & Testing:** Multi-camera case clustering tests; C2PA signature validation suite; PostGIS query performance benchmark (`test_geo_c2pa_provenance.py`, `test_geo_conflict_graph.py`).
- **Failure Modes:** Untrusted C2PA certificate roots; complex graph cycles with circular contradictions; query timeouts on massive unindexed spatial tables.
- **Security & Privacy:** Enforce strict case-level authorization on all spatial queries; do not leak exhibits across unauthorized case boundaries.
- **Acceptance Criteria:** C2PA verifier validates authentic manifests and rejects tampered bitstreams; spatial queries return in $< 200\text{ ms}$ over 50,000 indexed records; conflict graph cleanly exposes contradictory claims.
- **Definition of Done:** Provenance verifier, conflict graph builder, spatial clusterer, and search engine fully tested.
- **Current Status:** `PLANNED` (Graph schema and spatial DDL specified in TRD Section 4.4 & 10.10.1).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-08-C1** | C2PA Content Credentials Verifier | Validates JUMBF manifest, COSE signatures, and signed location claims. | C2PA signature validation suite | `NOT_STARTED` |
| **AIF-GEO-08-C2** | Spatio-Temporal DBSCAN Clusterer | Groups exhibits within 500m and 2 hours; isolates unlocated items. | Multi-image clustering test | `NOT_STARTED` |
| **AIF-GEO-08-C3** | Location-Claim Conflict Graph | Builds typed directed evidence graph and exports Archify JSON IR. | Conflict graph traversal tests | `NOT_STARTED` |
| **AIF-GEO-08-C4** | PostGIS Evidence Search Engine | Executes case-isolated spatial queries with sub-second response times. | Spatial query performance test | `NOT_STARTED` |

---

### Phase AIF-GEO-09: Investigator Geospatial Workbench & Reporting Integration
- **Phase Objective:** Integrate the complete geospatial evidence workspace into the forensic dashboard; provide synchronized map-timeline views and evidence drill-down; compile structured Section 63 BSA certified PDF reports and Archify JSON IR manifests.
- **Primary Requirements Covered:** GEO-04 (UI Workbench), GEO-24 (Graph Viewer), Reporting Contracts.
- **Topics & Subtopics:**
  - Frontend geospatial workbench (original image viewer, metadata panel, interactive map, candidate ranking, conflict graph).
  - Synchronized temporal timeline and confidence-coded marker overlays.
  - Jinja2 HTML/CSS legal report template compilation with WeasyPrint.
  - Archify JSON IR serializer for geospatial observations, trajectories, and evidentiary findings.
- **Exact Engineering Tasks:**
  1. Implement FastAPI API endpoints in `ps05/api/v1/geo.py` serving observations, candidates, tracks, and map GeoJSON.
  2. Implement Jinja2 template `ps05/reporting/templates/geospatial_section.html` formatting geospatial findings for legal PDF output.
  3. Implement Archify JSON IR formatting in `ps05/reporting/archify_adapter.py`.
  4. Integrate reviewer disposition workflow allowing investigators to accept, reject, or mark findings as inconclusive.
- **Dependencies:** AIF-GEO-03, AIF-GEO-08, AIF-A14 (Reporting Baseline).
- **Recommended Technologies:** FastAPI, Jinja2, WeasyPrint, Archify IR, MapLibre GL JS.
- **Expected Artifacts:** `src/ps05/api/v1/geo.py`, `src/ps05/reporting/templates/geospatial_section.html`, `tests/integration/test_geo_reporting.py`.
- **Validation & Testing:** End-to-end report generation test; Section 65B legal compliance audit; Archify JSON IR validation (`test_geo_reporting.py`).
- **Failure Modes:** WeasyPrint PDF layout overflow on long coordinate lists; missing thumbnail derivatives during PDF compilation.
- **Security & Privacy:** Redact private coordinates from public-facing report summaries unless explicitly certified by investigator; verify digital signature sealing on output PDFs.
- **Acceptance Criteria:** Generates Section 65B IEA / Section 63 BSA certified PDF report containing full geospatial findings, hashes, and uncertainty statements in $< 5\text{ seconds}$; Archify JSON IR validates against schema.
- **Definition of Done:** Geospatial API endpoints and legal reporting pipeline operational, tested, and certified.
- **Current Status:** `PLANNED` (Reporting contracts specified in TRD Section 12.6 & 14).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-09-C1** | Geospatial REST API Endpoints | Serves observations, candidate locations, tracks, and GeoJSON layers. | FastAPI route integration tests | `NOT_STARTED` |
| **AIF-GEO-09-C2** | Archify Geospatial JSON IR Adapter | Serializes observations, candidates, and conflict graphs to Archify IR. | Archify schema validator test | `NOT_STARTED` |
| **AIF-GEO-09-C3** | Section 63 BSA PDF Compiler | Compiles structured PDF report with maps, hashes, and findings. | WeasyPrint compilation audit | `NOT_STARTED` |
| **AIF-GEO-09-C4** | Investigator Disposition Workflow | Supports review dispositions (`ACCEPTED`, `REJECTED`, `INCONCLUSIVE`). | Review state lifecycle test | `NOT_STARTED` |

---

### Phase AIF-GEO-10: Benchmarking, Privacy Audit, Security Hardening & Release
- **Phase Objective:** Execute full-system validation across curated multi-camera corpora; conduct strict air-gap and privacy audits; verify deterministic reproducible execution; compile technical documentation and release gate package.
- **Primary Requirements Covered:** All GEO-01 through GEO-26 capabilities, System Invariants.
- **Topics & Subtopics:**
  - Multi-camera benchmark corpus validation (200 diverse mobile/camera exhibits).
  - Kernel-level air-gap packet audit verifying zero unauthorized outbound socket connections.
  - Multi-tenant case data isolation audit (PostgreSQL Row-Level Security verification).
  - 5-run determinism verification (bit-identical outputs for non-ML algorithms; stable ranking for ML models).
- **Exact Engineering Tasks:**
  1. Execute comprehensive automated regression suite across all 10 preceding AIF-GEO phases.
  2. Conduct privacy audit verifying that uploaded image pixels and private coordinates are never leaked in application logs.
  3. Validate deterministic execution across repeated runs with identical random seeds.
  4. Perform documentation parity audit ensuring complete consistency across README, PRD, TRD, and PHASES.
- **Dependencies:** AIF-GEO-01 through AIF-GEO-09.
- **Recommended Technologies:** `pytest`, `pytest-cov`, `tcpdump`, Docker isolated network namespace.
- **Expected Artifacts:** `tests/benchmarks/benchmark_geo_full.py`, `docs/audits/aif_geo_release_audit.md`.
- **Validation & Testing:** Full test suite execution with code coverage $\ge 90\%$; packet capture log audit; determinism verification.
- **Failure Modes:** Memory leaks during batch processing of 1,000+ case exhibits; non-deterministic candidate ranking across runs.
- **Security & Privacy:** Complete verification of all 8 Geospatial Security Invariants defined in TRD Section 15.3.
- **Acceptance Criteria:** 100% of unit and integration tests pass; zero network leaks detected in air-gapped run; release gate signed off by Lead Forensics Architect.
- **Definition of Done:** All 26 capabilities verified, benchmarks documented, privacy audits signed off, and release tag applied.
- **Current Status:** `PLANNED` (Verification criteria defined in TRD Section 13.4).

| Checkpoint ID | Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AIF-GEO-10-C1** | Full-System Regression & Coverage | Executes complete test suite across all 26 geospatial capabilities. | `pytest tests/ --cov=ps05.engines.image.geo` | `NOT_STARTED` |
| **AIF-GEO-10-C2** | Air-Gap & Privacy Leak Audit | Verifies zero network emissions and zero coordinate leakage in logs. | Packet capture log & log audit | `NOT_STARTED` |
| **AIF-GEO-10-C3** | 5-Run Determinism Benchmark | Verifies identical output hashes across repeated analysis runs. | Hash comparison across 5 runs | `NOT_STARTED` |
| **AIF-GEO-10-C4** | Documentation & Release Gate Package | Validates parity across README, PRD, TRD, and PHASES. | Documentation consistency check | `NOT_STARTED` |

---

### Master Checkpoint Traceability Matrix (GEO-01 through GEO-26)

This table provides authoritative, bidirectional traceability linking every stable functional requirement (`GEO-01` through `GEO-26`) to its governing PRD product requirement, TRD technical specification, engineering phase, implementation checkpoint, required validation evidence, current status, and outstanding dependencies:

| Capability ID | Capability Name | PRD Section | TRD Section | Phase ID | Checkpoint ID | Required Validation Evidence | Current Status | Outstanding Dependency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **GEO-01** | Comprehensive GPS Metadata Extraction | PRD §6.6 GEO-01 | TRD §10.10.1 GEO-01 | AIF-GEO-01 | AIF-GEO-01-C1, C2 | ExifTool deep extraction test on 200 diverse device exhibits (`test_geo_exif_deep.py`). | `PLANNED` | Phase 0 Gate, AIF-A1 |
| **GEO-02** | Coordinate Validity & Anomaly Checks | PRD §6.6 GEO-02 | TRD §10.10.1 GEO-02 | AIF-GEO-01 | AIF-GEO-01-C3, C4 | Anomaly detection test on synthetic out-of-bounds, Null Island, and truncated coords. | `PLANNED` | AIF-GEO-01-C2 |
| **GEO-03** | Reverse Geocoding & Place Enrichment | PRD §6.6 GEO-03 | TRD §10.10.1 GEO-03 | AIF-GEO-03 | AIF-GEO-03-C1, C2 | Offline reverse geocoding test on Bihar administrative boundary dataset. | `PLANNED` | AIF-GEO-01 Gate |
| **GEO-04** | Interactive Geospatial Evidence Map | PRD §6.6 GEO-04 | TRD §10.10.1 GEO-04 | AIF-GEO-03 | AIF-GEO-03-C3 | GeoJSON FeatureCollection schema validation and MapLibre tile layer test. | `PLANNED` | AIF-GEO-03-C1 |
| **GEO-05** | Capture-Time & GPS-Time Consistency | PRD §6.6 GEO-05 | TRD §10.10.1 GEO-05 | AIF-GEO-02 | AIF-GEO-02-C3, C4 | Linear clock drift regression test on multi-photo camera sequences. | `PLANNED` | AIF-GEO-01 Gate |
| **GEO-06** | Accuracy & Uncertainty Representation | PRD §6.6 GEO-06 | TRD §10.10.1 GEO-06 | AIF-GEO-02 | AIF-GEO-02-C2 | Uncertainty propagation test ($\sigma_{\text{diff}}$) and DOP semantic handling test. | `PLANNED` | AIF-GEO-02-C1 |
| **GEO-07** | Cross-Image Timeline Reconstruction | PRD §6.6 GEO-07 | TRD §10.10.1 GEO-07 | AIF-GEO-04 | AIF-GEO-04-C3, C4 | Kinematic velocity gating and Kalman filter trajectory smoothing benchmark. | `PLANNED` | AIF-GEO-02 Gate |
| **GEO-08** | External Track & Telemetry Correlation | PRD §6.6 GEO-08 | TRD §10.10.1 GEO-08 | AIF-GEO-04 | AIF-GEO-04-C1, C2 | Multi-format track parser and geodesic interpolation non-extrapolation test. | `PLANNED` | AIF-GEO-02 Gate |
| **GEO-09** | Visual Location Recovery Without GPS | PRD §6.6 GEO-09 | TRD §10.10.1 GEO-09 | AIF-GEO-05 | AIF-GEO-05-C1, C2 | PaddleOCR signboard extraction and regional candidate ranking benchmark. | `PLANNED` | AIF-A6 Gate |
| **GEO-10** | Direction & Landmark Geometry | PRD §6.6 GEO-10 | TRD §10.10.1 GEO-10 | AIF-GEO-05 | AIF-GEO-05-C4 | Circular angular difference and World Magnetic Model declination correction test. | `PLANNED` | AIF-GEO-01 Gate |
| **GEO-11** | Solar Position & Shadow Consistency | PRD §6.6 GEO-11 | TRD §10.10.1 GEO-11 | AIF-GEO-06 | AIF-GEO-06-C1, C2 | NOAA solar azimuth/elevation calculation against USNO reference tables. | `PLANNED` | AIF-GEO-02 Gate |
| **GEO-12** | Historical Weather Context | PRD §6.6 GEO-12 | TRD §10.10.1 GEO-12 | AIF-GEO-06 | AIF-GEO-06-C3 | Historical weather retrieval test from local ERA5 cache and Open-Meteo adapter. | `PLANNED` | AIF-GEO-02 Gate |
| **GEO-13** | Elevation & Terrain Correlation | PRD §6.6 GEO-13 | TRD §10.10.1 GEO-13 | AIF-GEO-06 | AIF-GEO-06-C4 | Copernicus 30m DEM sampling and $h = H + N$ geoid undulation test. | `PLANNED` | AIF-GEO-01 Gate |
| **GEO-14** | GPS Manipulation Indicators | PRD §6.6 GEO-14 | TRD §10.10.1 GEO-14 | AIF-GEO-07 | AIF-GEO-07-C1 | Location manipulation test on curated spoofed metadata and teleportation set. | `PLANNED` | AIF-GEO-01, 04 |
| **GEO-15** | EXIF-to-Visual Content Consistency | PRD §6.6 GEO-15 | TRD §10.10.1 GEO-15 | AIF-GEO-07 | AIF-GEO-07-C2 | Semantic environmental consistency test (e.g. marine ocean image with inland GPS). | `PLANNED` | AIF-A3 Gate |
| **GEO-16** | Cross-Evidence Geospatial Correlation | PRD §6.6 GEO-16 | TRD §10.10.1 GEO-16 | AIF-GEO-08 | AIF-GEO-08-C3 | Inter-subsystem linking test connecting AIF photos to VISTA CCTV and AURAS audio. | `PLANNED` | AIF-GEO-04, VISTA-A8 |
| **GEO-17** | Near-Duplicate & Same-Scene Discovery | PRD §6.6 GEO-17 | TRD §10.10.1 GEO-17 | AIF-GEO-07 | AIF-GEO-07-C3 | Duplicate image discovery test on transformed (cropped/recompressed) corpus. | `PLANNED` | AIF-A8 Gate |
| **GEO-18** | Camera & Device Hardware Consistency | PRD §6.6 GEO-18 | TRD §10.10.1 GEO-18 | AIF-GEO-07 | AIF-GEO-07-C4 | Hardware signature and quantization table clustering audit test. | `PLANNED` | AIF-A7 Gate |
| **GEO-19** | Sensor PRNU Correlation (Research) | PRD §6.6 GEO-19 | TRD §10.10.1 GEO-19 | AIF-GEO-07 | AIF-GEO-07-C4 | PRNU sensor noise residual correlation test on reference camera flat-fields. | `PLANNED` | AIF-A9 Gate |
| **GEO-20** | Signed Provenance & C2PA Verification | PRD §6.6 GEO-20 | TRD §10.10.1 GEO-20 | AIF-GEO-08 | AIF-GEO-08-C1 | C2PA Content Credentials signature and location assertion validation test. | `PLANNED` | CEIPL (AIF-A13) |
| **GEO-21** | Map & Satellite-Image Comparison | PRD §6.6 GEO-21 | TRD §10.10.1 GEO-21 | AIF-GEO-05 | AIF-GEO-05-C3 | SIFT/RANSAC homography alignment test against satellite orthophoto tiles. | `PLANNED` | AIF-A8 Gate |
| **GEO-22** | Landmark & Point-of-Interest Ranking | PRD §6.6 GEO-22 | TRD §10.10.1 GEO-22 | AIF-GEO-05 | AIF-GEO-05-C2 | Landmark candidate retrieval benchmark on 150 curated Bihar heritage sites. | `PLANNED` | AIF-GEO-05-C1 |
| **GEO-23** | Multi-Image Geospatial Clustering | PRD §6.6 GEO-23 | TRD §10.10.1 GEO-23 | AIF-GEO-08 | AIF-GEO-08-C2 | Spatio-temporal DBSCAN clustering test on multi-camera case collections. | `PLANNED` | AIF-GEO-02 Gate |
| **GEO-24** | Location-Claim Conflict Graph | PRD §6.6 GEO-24 | TRD §10.10.1 GEO-24 | AIF-GEO-08 | AIF-GEO-08-C3 | Directed evidence conflict graph construction and Archify JSON export test. | `PLANNED` | AIF-GEO-07 Gate |
| **GEO-25** | Evidence-Aware Geospatial Search | PRD §6.6 GEO-25 | TRD §10.10.1 GEO-25 | AIF-GEO-08 | AIF-GEO-08-C4 | PostGIS spatial query performance test on 50,000 indexed evidence records. | `PLANNED` | AIF-GEO-03 Gate |
| **GEO-26** | Offline Geographic Intelligence | PRD §6.6 GEO-26 | TRD §10.10.1 GEO-26 | AIF-GEO-03 | AIF-GEO-03-C4 | Air-gap network isolation test using packet capture socket auditor. | `PLANNED` | AIF-GEO-00 Gate |

---

## 7. Dedicated Offline Network Traffic Forensics Engineering Playbook (ONTF-A0 through ONTF-A13)

The Offline Network Traffic Forensics (ONTF) engineering roadmap defines fourteen sequential, rigorous, and cryptographically grounded implementation phases for seized packet captures (`.pcap`, `.pcapng`). Each phase provides an exhaustive engineering specification with verifiable completion criteria and independent 5-column checkpoint tables conforming strictly to Indian evidentiary standards under Section 65B of the Indian Evidence Act (IEA) and Section 63 of the Bharatiya Sakshya Adhiniyam (BSA 2023):

---

### Phase ONTF-A0: Network Architecture Baseline & Sandbox Execution Harness

**1. Phase ID & Title:** `ONTF-A0: Network Architecture Baseline & Sandbox Execution Harness`
**2. Current Status:** `PLANNED`
**3. Purpose:** Establish the structural, algorithmic, defensive, and legal foundation for the ONTF subsystem. Initialize package hierarchies under `src/ps05/engines/ontf/`, configure typing contracts, establish defensive subprocess sandbox execution harnesses (`safe_exec.py`) for external CLI tools (TShark, Scapy, Zeek), enforce memory allocation ceilings ($\le 4\text{ GB}$ RAM) and execution timeouts (300s), trap malformed packet bombs, and link ONTF into the shared platform service locator.
**4. Topics & Subtopics:**
- Directory & Module Scaffold: Sub-packages (`common`, `ingest`, `parsers`, `schema`, `features`, `attribution`, `threats`, `ml`, `graph`, `correlation`, `ui`, `reporting`).
- Defensive Subprocess Sandbox: `safe_exec.py` wrapping external binaries with strict 300-second timeouts, resource quotas, and non-root user execution (`uid 10002`).
- Memory & CPU Quotas: Linux cgroups / process limits capping worker RAM to $\le 4\text{ GB}$ with disk-backed streaming iterators.
- ONTF Domain Exception Hierarchy: Standardized typed error handling (`PCAPFormatError`, `TruncatedCaptureError`, `ZeekExecutionError`, `AttributionAmbiguityError`).
- Legal Evidentiary Invariants: Section 65B/63 BSA pre-flight integrity rules.
**5. Exact Tasks:**
1. Create directory hierarchy under `src/ps05/engines/ontf/` with `__init__.py` files and type exports.
2. Implement `BaseNetworkForensicEngine` abstract base class defining `analyze()`, `health_check()`, and `model_manifest()`.
3. Build defensive execution wrapper `safe_exec.py` trapping hung CLI processes, infinite loop dissectors, and buffer overruns.
4. Formulate ONTF error hierarchy (`PCAPFormatError`, `CorruptedHeaderError`, `DissectionTimeoutError`, `AttributionAmbiguityError`).
5. Configure Pytest harness for network forensic engine testing.
**6. Detailed Execution Workflow:**
Capture Exhibit Path Received -> Subprocess Sandbox Initialized -> Magic Byte Inspection -> Resource Limits Bound -> Base Engine Registry Updated -> Ready for Ingestion.
**7. Technologies, Tools & Models:**
Python 3.12, Pydantic v2, pytest, subprocess, resource/cgroups.
**8. Prerequisites & Dependencies:**
Phase 0 architectural baseline completed; system Wireshark/TShark and Zeek binaries available in execution PATH.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/__init__.py`
- `src/ps05/engines/ontf/common/base.py`
- `src/ps05/engines/ontf/common/safe_exec.py`
- `src/ps05/engines/ontf/common/exceptions.py`
- `tests/unit/test_ontf_scaffold.py`
**10. Failure Cases & Risks:**
- C-level segmentation faults inside Libpcap/TShark: Mitigated via isolated subprocess sandboxing and process group SIGKILL on timeout.
- Unhandled packet dissector recursion bombs: Mitigated via hard 300s timeout per worker.
**11. Security Considerations:**
Sandboxed worker execution with unprivileged Linux user (`uid 10002`); zero network socket access during offline analysis; read-only mounts for source exhibits.
**12. Acceptance Criteria:**
- 100% clean package imports without circular dependency warnings.
- Defensive sandbox terminates hung processes within 300 seconds and traps memory exhaustion.
- Base engine interface exports type-safe `analyze()` signature.
**13. Definition of Done:**
Scaffold committed, unit test suite passing with 100% exit code 0, typing verified via `mypy --strict`.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-00-01** | Package Architecture & Module Imports | Clean import of all 12 ONTF sub-packages in virtualenv | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-00-02** | Defensive Sandbox & Resource Ceilings | Subprocess quota terminates runaway test process at 4 GB RAM | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-00-03** | Base Engine Contract & Strict Typing | `mypy --strict` passes across all common ONTF interfaces | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-00-04** | Domain Exception Hierarchy | Typed exceptions correctly trap and bubble malformed inputs | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A1: Capture Evidence Ingestion, Dual Hashing & WORM Vault Locking

**1. Phase ID & Title:** `ONTF-A1: Capture Evidence Ingestion, Dual Hashing & WORM Vault Locking`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement secure intake and tamper-evident preservation of seized `.pcap` and `.pcapng` network capture files. Compute streaming dual cryptographic hashes (SHA-256 and SHA3-512) prior to parsing, store untouched raw bitstreams in the WORM vault under POSIX `0400` read-only mode, record comprehensive intake metadata, strictly distinguish self-calculated hashes from reference hashes, and emit an RFC 8785 canonical JSON intake receipt signed with Ed25519.
**4. Topics & Subtopics:**
- Streaming Dual-Hasher: Chunked 64 KB read loop computing SHA-256 and SHA3-512 in a single streaming pass.
- WORM Vault Persistence: Storage in isolated vault with POSIX `0400` read-only flags and S3 Object Lock compliance.
- Ingestion Metadata Registration: Recording `evidence_id`, `original_filename`, `file_size_bytes`, `upload_timestamp`, `hash_sha256`, `hash_sha3_512`, `source_reference_hash`, and `hash_verification_status`.
- Evidentiary Hash Caveats: Enforcing the legal distinction between an intake baseline hash and proof of pre-seizure capture authenticity.
- RFC 8785 Receipt Generation: Cryptographically signed evidence intake certificate.
**5. Exact Tasks:**
1. Implement `NetworkCaptureIngestService` streaming hash processor (`hasher.py`).
2. Implement POSIX `0400` vault locking and immutable file retention handler (`vault.py`).
3. Build schema-validated `CaptureIntakeManifest` adhering to RFC 8785 Canonical JSON (`manifest.py`).
4. Implement Ed25519 signature generator binding ingestion metadata to CEIPL platform keys.
5. Write unit and integration tests verifying bitstream immutability and dual-hash accuracy.
**6. Detailed Execution Workflow:**
Capture File Uploaded -> Chunked Dual-Hash Stream Executed -> File Locked in WORM Vault -> Intake Metadata Schema Validated -> RFC 8785 Manifest Signed -> Registration Emitted to Audit Ledger.
**7. Technologies, Tools & Models:**
Python 3.12, hashlib, cryptography (Ed25519), canonicaljson (RFC 8785), Pydantic v2.
**8. Prerequisites & Dependencies:**
Phase ONTF-A0 completed; CEIPL platform key store available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/ingest/hasher.py`
- `src/ps05/engines/ontf/ingest/vault.py`
- `src/ps05/engines/ontf/ingest/manifest.py`
- `tests/unit/test_ontf_ingest.py`
**10. Failure Cases & Risks:**
- Out-of-memory on multi-gigabyte captures: Mitigated via chunked streaming buffer (64 KB).
- Premature file modification during hashing: Mitigated by locking file permissions before hashing begins.
**11. Security Considerations:**
Original capture bitstream is marked immutable immediately; no parser execution before cryptographic hashing completes.
**12. Acceptance Criteria:**
- Dual-hash computation completes in $< 3.0\text{ s}$ per GB of capture data.
- Vault files are strictly read-only (`0400`); overwrite attempts raise `PermissionError`.
- Intake manifest accurately records whether a reference hash was matched or newly established.
**13. Definition of Done:**
Ingestion service committed, verified by `test_ontf_ingest.py` with 100% pass rate.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-01-01** | Streaming Dual-Hash Accuracy | SHA-256 and SHA3-512 match sha256sum/sha3sum on 2GB capture | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-01-02** | WORM Vault Bitstream Locking | Vault files enforce POSIX `0400`; modification attempts rejected | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-01-03** | RFC 8785 Signed Intake Manifest | Canonical JSON manifest validates with valid Ed25519 signature | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-01-04** | Reference Hash Status Segregation | Distinguishes newly calculated hash from verified reference hash | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A2: Defensive Packet Parsing & Multi-Tool Dissection (TShark & Scapy)

**1. Phase ID & Title:** `ONTF-A2: Defensive Packet Parsing & Multi-Tool Dissection (TShark & Scapy)`
**2. Current Status:** `PLANNED`
**3. Purpose:** Validate container structure, detect capture anomalies, and dissect packet headers using isolated TShark and Scapy workers. Verify magic bytes for standard PCAP (`0xa1b2c3d4`), nanosecond PCAP (`0xa1b23c4d`), and PCAPNG Section Header Block (`0x0a0d0d0a`); validate link-layer header types (Ethernet, Linux Cooked SLL, Raw IP, 802.11); detect snaplen limits, truncated frames, and interface drop counters; export structured packet JSON and perform selective deep dissection.
**4. Topics & Subtopics:**
- Magic Byte & Container Header Inspection: Distinguishing PCAP (microsecond vs nanosecond) and PCAPNG.
- Link-Layer Type Parsing: Handling DLT_EN10MB (Ethernet), DLT_LINUX_SLL (Linux Cooked), and DLT_RAW.
- Packet Boundary & Snaplen Validation: Flagging truncated packets (`packet_len < wire_len`) and frame offset corruption.
- Sandboxed TShark JSON Extraction: Structured field extraction (`-T json -e frame.number -e frame.time_epoch ...`).
- Scapy Custom Dissection: Packet-level fallback for non-standard encapsulation and custom protocol layers.
**5. Exact Tasks:**
1. Implement `CaptureFormatValidator` inspecting magic bytes and container headers (`format_validator.py`).
2. Implement snaplen and frame integrity checker detecting truncated or dropped frames (`frame_checker.py`).
3. Build sandboxed TShark JSON stream parser extracting frame metadata and protocol headers (`tshark_parser.py`).
4. Build Scapy packet-level analyzer for custom layer dissection and edge-case protocols (`scapy_parser.py`).
5. Write unit tests evaluating parser resilience on corrupted, truncated, and malformed PCAP test files.
**6. Detailed Execution Workflow:**
Vault Capture Path Received -> Format & Magic Bytes Checked -> Snaplen & Truncation Evaluated -> Sandboxed TShark Export Executed -> Scapy Custom Analysis Run -> Dissected Packet Stream Yielded.
**7. Technologies, Tools & Models:**
Python 3.12, Wireshark/TShark (>= 4.0), Scapy (>= 2.5), Pydantic v2.
**8. Prerequisites & Dependencies:**
Phase ONTF-A1 completed; TShark installed in system execution PATH.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/parsers/format_validator.py`
- `src/ps05/engines/ontf/parsers/frame_checker.py`
- `src/ps05/engines/ontf/parsers/tshark_parser.py`
- `src/ps05/engines/ontf/parsers/scapy_parser.py`
- `tests/unit/test_ontf_parsers.py`
**10. Failure Cases & Risks:**
- Malicious PCAPs designed to trigger TShark buffer overflow: Trapped via isolated child subprocess execution.
- Giant captures exhausting memory during JSON parsing: Mitigated via streaming line-by-line JSON parsing (`ijson`).
**11. Security Considerations:**
TShark runs in read-only sandbox without network privileges; output parsed as untrusted text.
**12. Acceptance Criteria:**
- Accurate identification of PCAP (microsecond/nanosecond) and PCAPNG container formats.
- Correct flagging of truncated frames with explicit truncation length metadata.
- Streaming JSON extraction completes with $< 500\text{ MB}$ memory footprint on 100,000 packet captures.
**13. Definition of Done:**
Parsers implemented and passing test suite against crafted malformed and standard capture fixtures.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-02-01** | Magic Byte & Container Identification | Correctly identifies standard PCAP, nanosecond PCAP, and PCAPNG | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-02-02** | Truncated Frame & Snaplen Detection | Flags packets with `captured_len < wire_len` as truncated | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-02-03** | Sandboxed TShark JSON Extraction | Exports structured fields for 100,000 packets without error | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-02-04** | Malformed Packet Bomb Containment | Subprocess traps crafted packet crash without parent process failure | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A3: Offline Zeek Batch Processing Engine

**1. Phase ID & Title:** `ONTF-A3: Offline Zeek Batch Processing Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Execute Zeek in offline batch mode (`zeek -r capture.pcap local`) to generate structured forensic connection, protocol, and notice logs without running continuous live network daemons. Ingest and parse Zeek TSV/JSON logs (`conn.log`, `dns.log`, `ssl.log`, `http.log`, `ssh.log`, `notice.log`), decode connection state codes (`SF`, `S0`, `REJ`, `RSTO`, etc.), extract TLS handshake ciphersuites, SNI domain names, and certificate hashes, and handle missing protocol logs gracefully.
**4. Topics & Subtopics:**
- Offline Batch Invocation: Running `zeek -r <pcap_path>` in isolated temporary directories with local forensic scripts.
- Log Parsing & Model Mapping: Ingesting Zeek TSV/JSON logs into structured Pydantic record models.
- Connection State Semantics: Mapping Zeek connection state codes (`SF`, `S0`, `REJ`, `RSTO`, `RSTR`, `SH`, `SHR`) to forensic flags.
- Protocol Metadata Extraction: Parsing DNS query types/responses, TLS SNI/JA3/JA4 indicators, HTTP user-agents, and SSH kex algorithms.
- Graceful Absence Handling: Treating missing protocol logs as `TELEMETRY_UNAVAILABLE` rather than errors.
**5. Exact Tasks:**
1. Implement `ZeekBatchRunner` executing `zeek -r` inside isolated sandboxed working directories (`zeek_runner.py`).
2. Build parsers for Zeek log files (`conn.log`, `dns.log`, `ssl.log`, `http.log`, `notice.log`) (`zeek_parsers.py`).
3. Implement connection state code mapper translating Zeek codes to semantic connection lifecycle states (`conn_state.py`).
4. Implement TLS handshake metadata extractor recovering SNI, ciphersuite, and certificate subject (`ssl_extractor.py`).
5. Write integration tests validating Zeek batch execution on sample PCAP files.
**6. Detailed Execution Workflow:**
Capture File Provided -> Isolated Scratch Dir Initialized -> `zeek -r` Batch Executed -> Generated Logs Discovered -> Logs Ingested & Parsed -> Pydantic Protocol Records Emitted -> Scratch Dir Cleaned.
**7. Technologies, Tools & Models:**
Python 3.12, Zeek Network Security Monitor (>= 6.0), Pydantic v2.
**8. Prerequisites & Dependencies:**
Phase ONTF-A1 completed; Zeek installed in execution environment.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/parsers/zeek_runner.py`
- `src/ps05/engines/ontf/parsers/zeek_parsers.py`
- `src/ps05/engines/ontf/parsers/conn_state.py`
- `src/ps05/engines/ontf/parsers/ssl_extractor.py`
- `tests/unit/test_ontf_zeek.py`
**10. Failure Cases & Risks:**
- Zeek script execution error on malformed protocols: Trapped via stderr capture; engine continues with partial logs.
- High memory usage on massive captures: Handled by passing packet slice or stream chunking.
**11. Security Considerations:**
Zeek executes in unprivileged offline mode with no network socket bindings or live capture permissions.
**12. Acceptance Criteria:**
- Batch execution completes with exit code 0 on standard PCAP fixtures.
- Correct extraction and schema validation of `conn.log`, `dns.log`, and `ssl.log`.
- Missing logs for protocols not present in capture cleanly emit empty lists with `TELEMETRY_UNAVAILABLE` flag.
**13. Definition of Done:**
Zeek batch runner committed and passing all integration tests with verified log output models.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-03-01** | Offline Zeek Batch Execution | `zeek -r` completes in isolated dir with exit code 0 | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-03-02** | Structured Log Model Extraction | `conn.log`, `dns.log`, and `ssl.log` parsed into Pydantic models | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-03-03** | Connection State Semantic Mapping | Accurately translates all 13 Zeek connection state codes | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-03-04** | Missing Protocol Log Resilience | Empty or missing protocol logs yield clean empty lists without crash | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A4: Common Network Telemetry Schema & Normalisation Layer

**1. Phase ID & Title:** `ONTF-A4: Common Network Telemetry Schema & Normalisation Layer`
**2. Current Status:** `PLANNED`
**3. Purpose:** Build the normalisation layer mapping heterogeneous outputs from TShark, Scapy, and Zeek into a unified, extensible schema. Enforce microsecond UTC timestamp precision, compute deterministic 5-tuple flow keys (`flow_id`), provide full IPv4 and IPv6 dual-stack compatibility, safely handle missing fields with explicit `None` or typed sentinels without inventing zeros, deduplicate overlapping records, and implement privacy-preserving data minimisation (masking HTTP auth headers, cookies, and scrubbing packet payloads).
**4. Topics & Subtopics:**
- Unified Flow & Event Schemas: Pydantic models `NetworkFlowRecord` and `NetworkProtocolEvent`.
- Deterministic 5-Tuple Hashing: SHA-256 canonical hash of sorted IP/port pairs and protocol.
- Dual-Stack IPv4/IPv6 Support: Standardized IP string representations and subnet parsing (RFC 4291).
- Missing-Value Conventions: Explicit status markers (`FIELD_NOT_PRESENT`, `TELEMETRY_UNAVAILABLE`).
- Privacy Minimisation & Masking: Stripping plaintext passwords, session cookies, and masking payload bodies.
**5. Exact Tasks:**
1. Define Pydantic schema models `NetworkFlowRecord`, `DNSQueryEvent`, `TLSHandshakeEvent`, and `HTTPTransactionEvent` (`models.py`).
2. Implement 5-tuple flow key generator creating canonical bidirectional flow IDs (`flow_key.py`).
3. Build normalisation pipeline reconciling TShark and Zeek records into unified flow entities (`normalizer.py`).
4. Implement privacy scrubber masking sensitive HTTP headers, credentials, and payload contents (`privacy_scrubber.py`).
5. Write unit tests evaluating normalisation accuracy across IPv4, IPv6, and mixed-protocol test records.
**6. Detailed Execution Workflow:**
Raw Parsed Records Received -> Flow 5-Tuple Key Calculated -> Timestamp & IP Normalized -> TShark/Zeek Records Merged -> Privacy Scrubber Applied -> Schema-Validated `NetworkFlowRecord` Stream Produced.
**7. Technologies, Tools & Models:**
Python 3.12, Pydantic v2, ipaddress, hashlib.
**8. Prerequisites & Dependencies:**
Phases ONTF-A2 and ONTF-A3 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/schema/models.py`
- `src/ps05/engines/ontf/schema/flow_key.py`
- `src/ps05/engines/ontf/schema/normalizer.py`
- `src/ps05/engines/ontf/schema/privacy_scrubber.py`
- `tests/unit/test_ontf_schema.py`
**10. Failure Cases & Risks:**
- Inconsistent timestamps across parsers: Resolved by standardizing on epoch float seconds with microsecond resolution.
- Duplicate flow records from multiple parsers: Merged using canonical 5-tuple and time-window deduplication.
**11. Security Considerations:**
Sensitive packet payloads (passwords, tokens, cookies) are masked or scrubbed before persistence; raw payloads never stored in cleartext.
**12. Acceptance Criteria:**
- 100% of parsed flows map cleanly to `NetworkFlowRecord` with zero schema validation errors.
- Canonical 5-tuple flow keys produce identical hashes regardless of packet initiation direction.
- Plaintext HTTP authorization headers and cookies are replaced with `[MASKED]` or SHA-256 hashes.
**13. Definition of Done:**
Schema models and normalisation pipeline committed and validated by `test_ontf_schema.py`.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-04-01** | Unified Flow Schema Normalisation | 10,000 heterogeneous flow records map to `NetworkFlowRecord` | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-04-02** | Canonical 5-Tuple Flow Hashing | Bidirectional flow directions produce identical `flow_id` | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-04-03** | IPv4 & IPv6 Dual-Stack Support | RFC 4291 IPv6 addresses correctly parsed and represented | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-04-04** | Privacy Masking & Sensitive Scrubbing | Plaintext credentials and cookies replaced with `[MASKED]` | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A5: Statistical Flow & Inter-Arrival Feature Engineering

**1. Phase ID & Title:** `ONTF-A5: Statistical Flow & Inter-Arrival Feature Engineering`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement a reproducible, zero-data-leakage feature-engineering pipeline extracting 80+ bidirectional and unidirectional flow metrics. Calculate packet count forward/backward, byte volume forward/backward, packet size distribution statistics (min, max, mean, stddev, skewness), flow duration, active and idle duration, TCP flag distributions (SYN, ACK, FIN, RST, PSH, URG), inter-arrival time (IAT) distribution, and coefficient of variation ($CV_{\text{IAT}} = \sigma_{\text{IAT}} / \mu_{\text{IAT}}$) for beaconing/jitter analysis. Enforce strict numerical determinism across re-runs.
**4. Topics & Subtopics:**
- 80+ Bidirectional Flow Metrics: Standard flow statistics compatible with CICFlowMeter definitions.
- Inter-Arrival Time (IAT) Statistics: Forward and backward IAT mean, stddev, min, max, and jitter.
- Beaconing Metric Formulation: Coefficient of variation ($CV_{\text{IAT}}$) measuring periodicity ($< 0.15$ indicates regular heartbeat).
- TCP Flag Cadence: SYN-to-ACK ratios, FIN/RST termination patterns, and abnormal flag occurrences.
- Zero-Leakage Contract: Feature generation calculated strictly on causal packet arrival windows.
**5. Exact Tasks:**
1. Implement bidirectional flow packet aggregator tracking forward and backward packet streams (`flow_aggregator.py`).
2. Build statistical feature extractor calculating packet length and duration moments (`flow_stats.py`).
3. Build inter-arrival time and jitter analyzer computing $CV_{\text{IAT}}$ and periodicity metrics (`iat_analyzer.py`).
4. Implement TCP flag counter and cadence evaluator (`flag_analyzer.py`).
5. Write unit tests asserting numerical determinism against synthetic reference packet sequences.
**6. Detailed Execution Workflow:**
Normalized Flow Records Ingested -> Forward/Backward Streams Separated -> Duration & Volume Moments Calculated -> IAT Jitter & $CV_{\text{IAT}}$ Extracted -> Flag Cadence Formulated -> Feature Vector Output.
**7. Technologies, Tools & Models:**
Python 3.12, NumPy, SciPy, Pydantic v2.
**8. Prerequisites & Dependencies:**
Phase ONTF-A4 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/features/flow_aggregator.py`
- `src/ps05/engines/ontf/features/flow_stats.py`
- `src/ps05/engines/ontf/features/iat_analyzer.py`
- `src/ps05/engines/ontf/features/flag_analyzer.py`
- `tests/unit/test_ontf_features.py`
**10. Failure Cases & Risks:**
- Division by zero on single-packet flows: Handled with safe defaults ($CV_{\text{IAT}} = 0.0$, duration $= 0.0$).
- Floating-point discrepancies across OS platforms: Handled by rounding to 6 decimal places.
**11. Security Considerations:**
Features computed entirely in memory without writing intermediate unencrypted data to temporary files.
**12. Acceptance Criteria:**
- Exact numerical parity with verified mathematical reference formulas on test packet vectors.
- $CV_{\text{IAT}}$ calculation correctly identifies simulated periodic beacons with $CV < 0.10$.
- Feature extractor executes at $\ge 50,000\text{ packets/sec}$ on standard CPU.
**13. Definition of Done:**
Feature engineering modules implemented and passing all parity and performance tests.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-05-01** | 80+ Flow Feature Parity | Matches mathematical reference formulas on synthetic fixtures | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-05-02** | IAT Jitter & Periodicity ($CV_{\text{IAT}}$) | Detects periodic heartbeats with $CV_{\text{IAT}} < 0.15$ accurately | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-05-03** | TCP Flag Cadence Accuracy | Correct counts of SYN, ACK, FIN, RST, PSH, URG flags per flow | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-05-04** | Deterministic Reproducibility | 5 identical re-runs produce identical feature vectors to 6 decimals | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A6: Dual-Mode Scoping & Target-Device Attribution Engine

**1. Phase ID & Title:** `ONTF-A6: Dual-Mode Scoping & Target-Device Attribution Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the dual-mode operational architecture: Mode A (Whole-Capture Analysis) and Mode B (Target-Device-Centred Analysis). Build the device attribution engine correlating candidate IP addresses, MAC addresses (with IEEE OUI vendor resolution), DHCP lease transactions (Option 12 Hostname, Option 55 Parameter Request List, Option 60 Vendor Class Identifier), ARP/NDP tables, and connection frequencies. Assign Attribution Confidence Tiers (Tier 1: High, Tier 2: Medium, Tier 3: Low, Tier 4: Inconclusive) and enforce the 9 mandatory attribution caveats.
**4. Topics & Subtopics:**
- Mode A vs Mode B Filtering: Scoping analysis to the full capture or a candidate target device and its peers.
- Device Identifier Correlation: Resolving IP, MAC, DHCP, ARP, and DNS records into candidate device profiles.
- IEEE OUI Vendor Lookup: Mapping MAC prefixes to hardware manufacturers; detecting randomized MAC addresses (`b1=1`).
- DHCP Parameter Extraction: Parsing Option 12 (Client FQDN/Hostname), Option 55 (PRL fingerprint), Option 60 (Vendor Class).
- Attribution Confidence Tiers: Formulating calibrated attribution scoring with mandatory inconclusive thresholds.
- Mandatory Attribution Caveats: Prominently documenting NAT, DHCP reassignment, and MAC randomisation limits.
**5. Exact Tasks:**
1. Implement mode filtering router directing capture flows to Mode A or Mode B pipelines (`scoping_router.py`).
2. Build device profile extractor aggregating IP, MAC, DHCP, and ARP records (`device_profiler.py`).
3. Implement IEEE OUI vendor database resolver with local offline SQLite/JSON lookup (`oui_resolver.py`).
4. Build attribution scoring engine assigning Tier 1 through Tier 4 confidence ratings (`attribution_scorer.py`).
5. Write unit tests evaluating attribution accuracy across local Wi-Fi, routed gateway, and NAT capture fixtures.
**6. Detailed Execution Workflow:**
Scoping Mode Selected -> Ingested Flows Filtered -> Device Profile Extracted -> OUI & DHCP Fingerprints Resolved -> Attribution Confidence Tier Assigned -> Caveats Appended -> Candidate Profile Emitted.
**7. Technologies, Tools & Models:**
Python 3.12, IEEE OUI offline database, Pydantic v2.
**8. Prerequisites & Dependencies:**
Phase ONTF-A4 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/attribution/scoping_router.py`
- `src/ps05/engines/ontf/attribution/device_profiler.py`
- `src/ps05/engines/ontf/attribution/oui_resolver.py`
- `src/ps05/engines/ontf/attribution/attribution_scorer.py`
- `tests/unit/test_ontf_attribution.py`
**10. Failure Cases & Risks:**
- Capture lacks Layer-2 Ethernet headers (e.g. Linux SLL / Raw IP): Attribution automatically falls back to Tier 3 or Tier 4 with explicit `NO_LAYER2_EVIDENCE` flag.
- Investigating officer supplies invalid target IP: Router raises `TargetDeviceNotFoundError` with list of candidate active IPs.
**11. Security Considerations:**
Device attribution is treated as an investigative hypothesis, never judicial proof of physical possession or identity.
**12. Acceptance Criteria:**
- Mode B correctly filters traffic involving the target IP/MAC and its direct communication partners.
- DHCP Hostname (Option 12) and Vendor Class (Option 60) accurately extracted when present.
- Mandatory "Inconclusive Attribution" emitted whenever MAC is absent or multiple devices share a single NAT IP.
**13. Definition of Done:**
Attribution engine and mode routers implemented, passing all test cases with verified caveat attachments.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-06-01** | Mode A vs Mode B Scoping Filter | Mode B isolates target device traffic and direct peers | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-06-02** | DHCP Option 12/55/60 Extraction | Recovers client hostname, vendor class, and parameter list | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-06-03** | IEEE OUI Vendor & Randomisation Detection | Resolves manufacturer and flags randomized MAC addresses | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-06-04** | Attribution Confidence Tier Scoring | Assigns valid tiers (1-4) with mandatory caveats attached | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A7: Deterministic Threat & Port Scan Detection Engine

**1. Phase ID & Title:** `ONTF-A7: Deterministic Threat & Port Scan Detection Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement explainable, rule-based deterministic threat detection modules. Detect horizontal port scans (single destination port probed across $\ge 15$ destination IPs in 60s), vertical port scans ($\ge 25$ distinct destination ports on a single host in 60s), stealth scans (SYN-only, FIN, XMAS, NULL), suspicious DNS activity (Iodine/DNScat2 TXT tunneling, high Shannon entropy domain names $> 3.8$ bits/char indicating DGA, NXDOMAIN storms $> 50$ failures/min), periodic C2 beaconing ($CV_{\text{IAT}} < 0.15$ with $\ge 20$ recurring flows), and protocol port/flag anomalies.
**4. Topics & Subtopics:**
- Network Reconnaissance Detection: Horizontal, vertical, and stealth TCP/UDP port scans.
- DNS Anomaly Analysis: Shannon entropy calculation, TXT record size thresholding, and NXDOMAIN tracking.
- Periodic C2 Beaconing Detector: Clustering recurring flows by destination IP/port/SNI and evaluating $CV_{\text{IAT}}$.
- Protocol & Flag Anomalies: SYN+FIN combinations, NULL scans, and non-standard port communications (e.g. HTTP on port 4444).
- Rule Explainability: Emitting exact triggering criteria, threshold values, and source flow identifiers.
**5. Exact Tasks:**
1. Implement port scan detector identifying horizontal, vertical, and stealth scan patterns (`scan_detector.py`).
2. Implement DNS threat analyzer detecting DGA entropy, tunneling payloads, and NXDOMAIN bursts (`dns_threats.py`).
3. Implement C2 beaconing detector evaluating $CV_{\text{IAT}}$ and recurring flow periodicity (`beacon_detector.py`).
4. Implement protocol anomaly checker flagging abnormal TCP flag combinations and port mismatches (`protocol_anomalies.py`).
5. Write unit tests evaluating detection accuracy across curated attack PCAP captures.
**6. Detailed Execution Workflow:**
Flow & Event Records Received -> Port Scan Rules Evaluated -> DNS Queries Inspected -> Beaconing Periodicity Clustered -> Protocol Flags Audited -> Structured Threat Findings Emitted.
**7. Technologies, Tools & Models:**
Python 3.12, NumPy, math (Shannon entropy), Pydantic v2.
**8. Prerequisites & Dependencies:**
Phases ONTF-A5 and ONTF-A6 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/threats/scan_detector.py`
- `src/ps05/engines/ontf/threats/dns_threats.py`
- `src/ps05/engines/ontf/threats/beacon_detector.py`
- `src/ps05/engines/ontf/threats/protocol_anomalies.py`
- `tests/unit/test_ontf_threats.py`
**10. Failure Cases & Risks:**
- False positives from legitimate CDN or web crawlers: Mitigated by setting configurable threshold windows and whitelisting common public DNS providers.
- Ephemeral port confusion: Handled by checking source vs destination port ranges.
**11. Security Considerations:**
Deterministic rules produce explainable outputs without opaque black-box scoring; all thresholds documented.
**12. Acceptance Criteria:**
- Port scan detector achieves $\ge 98\%$ recall on curated Nmap scan PCAP fixtures.
- DNS tunnel detector identifies simulated Iodine/DNScat2 queries with $\ge 95\%$ precision.
- Beaconing detector identifies periodic C2 heartbeats with $CV_{\text{IAT}} < 0.15$.
**13. Definition of Done:**
Threat detection modules committed and validated against benchmark test captures.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-07-01** | Horizontal & Vertical Port Scan Recall | Detects Nmap SYN, Connect, and XMAS scans with $\ge 98\%$ recall | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-07-02** | DNS Tunneling & DGA Entropy Detection | Flags Iodine/DNScat2 TXT tunnels and DGA domains ($H > 3.8$) | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-07-03** | Periodic C2 Beaconing Identification | Detects periodic heartbeats across intervals from 1s to 3600s | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-07-04** | Protocol Flag & Port Anomaly Engine | Flags invalid TCP flag pairs (SYN+FIN, NULL) and non-standard ports | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A8: Machine Learning Anomaly & Traffic Baselines Engine

**1. Phase ID & Title:** `ONTF-A8: Machine Learning Anomaly & Traffic Baselines Engine`
**2. Current Status:** `PLANNED`
**3. Purpose:** Build, calibrate, and evaluate machine learning models for network traffic anomaly detection and classification. Implement unsupervised anomaly detection (Isolation Forest, Local Outlier Factor) to identify outliers deviating from benign traffic baselines; implement supervised flow classification (LightGBM, Random Forest) trained on standard open datasets (CIC-IDS2017, UNSW-NB15, CTU-13) with strict temporal and host-partitioned cross-validation (zero data leakage); apply TreeSHAP for explainable feature attribution; and enforce Mahalanobis out-of-distribution (OOD) gating.
**4. Topics & Subtopics:**
- Unsupervised Anomaly Detection: Isolation Forest trained on benign flow feature baselines.
- Supervised Flow Classification: LightGBM / Random Forest classifying attack categories (DoS, Probe, C2, Exfil).
- Zero-Leakage Validation Split: Strict train/test separation by recording date and IP subnet.
- Explainable AI Attribution: TreeSHAP computing per-prediction feature contributions.
- Platt Probability Calibration & OOD Gating: Calibrating probabilities and gating predictions exceeding $3.0\sigma$ OOD distance.
**5. Exact Tasks:**
1. Implement unsupervised anomaly detector using Isolation Forest (`isolation_forest.py`).
2. Implement supervised flow classifier using LightGBM (`lightgbm_classifier.py`).
3. Build evaluation pipeline with zero-leakage temporal and host-separated splits (`eval_splits.py`).
4. Implement TreeSHAP feature explainer extracting top influential features for positive alerts (`explainer.py`).
5. Write model inference tests verifying Platt calibration and OOD rejection on synthetic anomalous vectors.
**6. Detailed Execution Workflow:**
Engineered Flow Features Received -> Baselines Evaluated -> Isolation Forest Anomaly Scored -> Supervised Classifier Evaluated -> SHAP Explanations Computed -> Calibrated Predictions Emitted.
**7. Technologies, Tools & Models:**
Python 3.12, scikit-learn, LightGBM, SHAP, NumPy.
**8. Prerequisites & Dependencies:**
Phase ONTF-A5 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/ml/isolation_forest.py`
- `src/ps05/engines/ontf/ml/lightgbm_classifier.py`
- `src/ps05/engines/ontf/ml/eval_splits.py`
- `src/ps05/engines/ontf/ml/explainer.py`
- `tests/unit/test_ontf_ml.py`
**10. Failure Cases & Risks:**
- Overfitting to specific IP addresses: Mitigated by stripping all IP and port identifiers from ML feature vectors.
- Low confidence predictions: Gated by mandatory inconclusive threshold when probability is between 0.40 and 0.60.
**11. Security Considerations:**
Models run 100% locally offline; no external cloud model API calls or telemetry.
**12. Acceptance Criteria:**
- Supervised classifier achieves Macro-F1 $> 0.90$ on held-out CIC-IDS2017 test splits.
- TreeSHAP generates top-5 feature attributions for every alert.
- Out-of-distribution flows exceeding $3.0\sigma$ Mahalanobis distance emit `OOD_INCONCLUSIVE` status.
**13. Definition of Done:**
ML models implemented, calibrated, and passing zero-leakage evaluation benchmarks.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-08-01** | Unsupervised Isolation Forest Anomaly | Outlier score accurately flags high-dimensional feature anomalies | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-08-02** | Supervised Flow Classification Macro-F1 | Macro-F1 $> 0.90$ on held-out benchmark test sets | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-08-03** | Zero-Leakage Cross-Validation | Cross-validation strictly separated by capture date and subnet | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-08-04** | Platt Calibration & SHAP Attribution | Emits calibrated probabilities and top-5 SHAP feature contributions | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A9: Optional Temporal Sequence & Graph Models

**1. Phase ID & Title:** `ONTF-A9: Optional Temporal Sequence & Graph Models`
**2. Current Status:** `PLANNED`
**3. Purpose:** Evaluate and optionally implement temporal sequence models and communication graph architectures for advanced traffic forensics. Construct host-to-host directed graphs with packet/byte edge weights using NetworkX; calculate graph centrality metrics (PageRank, betweenness, in-degree/out-degree hubs); evaluate sequential flow order using LSTM/Transformer models on discretized flow token sequences; and integrate bounded 5-step world-model rollouts for hypothetical defensive threat forecasting, strictly segregating historical facts from simulated forecasts.
**4. Topics & Subtopics:**
- Host Communication Graph Construction: Directed multigraph with nodes as hosts and edges as aggregated flows.
- Graph Centrality Metrics: PageRank, betweenness centrality, and in/out degree ratios identifying pivots and hubs.
- Temporal Sequence Modeling: LSTM / Transformer evaluating sequential multi-packet flow transitions.
- Bounded World-Model Forecast Integration: 5-step horizon rollout simulating potential defensive threat progressions.
- Evidentiary Simulation Invariants: Strictly labeling forecasted states as hypothetical simulations.
**5. Exact Tasks:**
1. Implement host communication graph builder using NetworkX (`comm_graph.py`).
2. Build graph centrality and community detection analyzer (`graph_analytics.py`).
3. Implement optional temporal sequence LSTM model for sequential flow modeling (`sequence_lstm.py`).
4. Build bounded 5-step threat rollout simulator with strict simulation caveats (`world_model_sim.py`).
5. Write tests asserting graph structure validity and simulation caveat enforcement.
**6. Detailed Execution Workflow:**
Flow Stream Ingested -> Host Graph Constructed -> Centrality Metrics Computed -> Sequence Features Evaluated -> Optional 5-Step Simulation Executed -> Graph Telemetry Emitted.
**7. Technologies, Tools & Models:**
Python 3.12, NetworkX (>= 3.2), PyTorch (optional), Pydantic v2.
**8. Prerequisites & Dependencies:**
Phases ONTF-A5 and ONTF-A6 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/graph/comm_graph.py`
- `src/ps05/engines/ontf/graph/graph_analytics.py`
- `src/ps05/engines/ontf/graph/sequence_lstm.py`
- `src/ps05/engines/ontf/graph/world_model_sim.py`
- `tests/unit/test_ontf_graph.py`
**10. Failure Cases & Risks:**
- Graph explosion on massive multi-host enterprise captures: Mitigated by top-K node filtering and degree pruning.
- Confusion of forecasted states with actual events: Prevented by explicit schema field `is_simulation_forecast = True`.
**11. Security Considerations:**
Graph analysis operates strictly on in-memory representations; simulation outputs barred from legal certificates without disclaimers.
**12. Acceptance Criteria:**
- Accurate construction of directed host communication graph with correct edge weights.
- Graph centrality identifies high-degree C2 servers and scanning source nodes.
- Simulated future states carry mandatory `HYPOTHETICAL_SIMULATION` labels.
**13. Definition of Done:**
Graph modules implemented, tested, and integrated with caveat enforcement.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-09-01** | Communication Graph Construction | Builds directed host graph with accurate packet/byte edge weights | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-09-02** | Centrality & Hub Identification | Correctly ranks scanning hosts and C2 hub nodes via PageRank | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-09-03** | Temporal Sequence Modeling | LSTM evaluates sequential flow transitions on test fixtures | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-09-04** | World-Model Forecast Isolation | Simulated future states strictly tagged with `HYPOTHETICAL` caveat | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A10: Multi-Stage Attack Correlation & MITRE ATT&CK Mapping

**1. Phase ID & Title:** `ONTF-A10: Multi-Stage Attack Correlation & MITRE ATT&CK Mapping`
**2. Current Status:** `PLANNED`
**3. Purpose:** Correlate isolated deterministic findings, ML anomaly scores, and communication graph anomalies into coherent multi-stage attack scenarios across time (e.g., Reconnaissance -> Exploitation -> C2 Establishment -> Lateral Movement -> Data Exfiltration). Map validated findings to MITRE ATT&CK v14 Enterprise tactics and techniques (e.g., T1046 Network Service Discovery, T1071.004 DNS C2, T1048 Exfiltration Over Alternative Protocol, T1059 Command and Scripting Interpreter); attach source packet/flow evidence pointers; and formulate causation caveats.
**4. Topics & Subtopics:**
- Multi-Stage Attack Synthesis: Grouping temporal alerts into coherent incident timelines.
- MITRE ATT&CK v14 Taxonomy Mapping: Mapping findings to Enterprise tactics (TA0007, TA0011, TA0010) and techniques.
- Evidence Pointers & Traceability: Linking every correlation node to source flow IDs, packet numbers, and timestamps.
- Causal Uncertainty & Alternative Hypotheses: Documenting benign explanations for correlated patterns.
- Correlation Scoring: Formulating composite incident severity without uncalibrated scalar probabilities.
**5. Exact Tasks:**
1. Implement attack scenario correlation engine grouping alerts into multi-stage timelines (`scenario_engine.py`).
2. Build MITRE ATT&CK v14 mapper using local STIX 2.1 taxonomy database (`mitre_mapper.py`).
3. Implement evidence traceability resolver attaching packet indices and flow keys to findings (`traceability.py`).
4. Build alternative hypothesis generator formulating benign explanations (`alternative_hypotheses.py`).
5. Write unit tests evaluating multi-stage correlation on end-to-end attack capture fixtures.
**6. Detailed Execution Workflow:**
Alert Stream Received -> Temporal & Host Proximity Evaluated -> Multi-Stage Phases Clustered -> MITRE ATT&CK IDs Mapped -> Evidence Pointers Attached -> Alternative Hypotheses Formulated -> Incident Dossier Emitted.
**7. Technologies, Tools & Models:**
Python 3.12, MITRE ATT&CK v14 STIX JSON, Pydantic v2.
**8. Prerequisites & Dependencies:**
Phases ONTF-A7, ONTF-A8, and ONTF-A9 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/correlation/scenario_engine.py`
- `src/ps05/engines/ontf/correlation/mitre_mapper.py`
- `src/ps05/engines/ontf/correlation/traceability.py`
- `src/ps05/engines/ontf/correlation/alternative_hypotheses.py`
- `tests/unit/test_ontf_correlation.py`
**10. Failure Cases & Risks:**
- False correlation of unrelated background noise: Mitigated by requiring strict temporal proximity and shared host edges.
- Over-attribution to advanced threat groups: Mitigated by prohibiting threat actor attribution from network telemetry alone.
**11. Security Considerations:**
Correlations state observed patterns, never definitive criminal culpability or physical actor identity.
**12. Acceptance Criteria:**
- Correctly links Reconnaissance -> C2 -> Exfiltration timeline on multi-stage test capture.
- 100% of mapped ATT&CK technique IDs validate against official MITRE Enterprise STIX taxonomy.
- Every correlated finding includes exact source flow IDs and packet timestamp intervals.
**13. Definition of Done:**
Correlation engine and ATT&CK mapper committed and validated against multi-stage incident captures.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-10-01** | Multi-Stage Attack Correlation | Correlates Scan -> C2 -> Exfiltration into unified incident narrative | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-10-02** | MITRE ATT&CK v14 Mapping | Maps findings to valid ATT&CK tactic/technique IDs | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-10-03** | Evidence Traceability Binding | Findings link to exact flow IDs, packet timestamps, and byte offsets | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-10-04** | Alternative Hypotheses Formulation | Emits benign alternative explanations for ambiguous dual-use traffic | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A11: Forensic Investigation Workbench & Graph UI

**1. Phase ID & Title:** `ONTF-A11: Forensic Investigation Workbench & Graph UI`
**2. Current Status:** `PLANNED`
**3. Purpose:** Develop interactive web frontend components for forensic investigators to explore offline network captures. Build an interactive timeline scrubber with packet rate spikes, a force-directed communication graph visualizer (highlighting the candidate target device and external peers), protocol breakdown charts (sunburst and stacked bar), a Target Device Profile card with attribution confidence badge and limitation warnings, a flow inspection table with search, column filters, and deep packet header inspection, and an examiner finding annotation system.
**4. Topics & Subtopics:**
- Interactive Traffic Timeline: Scrubbing packet and byte volume time series with zoomable anomaly regions.
- Force-Directed Graph Visualizer: Interactive network topology rendering host relationships with node sizing by volume.
- Target-Device Profile Card: Displaying candidate IP, MAC, DHCP Hostname, attribution tier, and caveats.
- Flow Inspection Table: Searchable, sortable flow records with packet drill-down modal.
- Examiner Finding Annotation: Interface allowing investigators to record qualitative notes and legal findings.
**5. Exact Tasks:**
1. Build interactive timeline scrubber component with volume spike overlay (`NetworkTimeline.tsx`).
2. Build force-directed communication graph visualizer using D3 / Cytoscape (`NetworkGraph.tsx`).
3. Build target-device attribution card with confidence badge and caveat drawer (`DeviceProfileCard.tsx`).
4. Build flow table and packet drill-down modal (`FlowInspectionTable.tsx`).
5. Write frontend component tests validating responsiveness and event dispatch.
**6. Detailed Execution Workflow:**
Analysis Results Loaded -> Timeline Rendered -> Graph Topology Initialized -> Device Profile Displayed -> Examiner Interacts with Flows & Records Annotations.
**7. Technologies, Tools & Models:**
TypeScript, React, Next.js, D3.js / Cytoscape.js, TailwindCSS (if permitted) or Vanilla CSS.
**8. Prerequisites & Dependencies:**
Phases ONTF-A4, ONTF-A6, and ONTF-A10 completed.
**9. Expected Files, Artifacts & Contracts:**
- `src/frontend/components/network/NetworkTimeline.tsx`
- `src/frontend/components/network/NetworkGraph.tsx`
- `src/frontend/components/network/DeviceProfileCard.tsx`
- `src/frontend/components/network/FlowInspectionTable.tsx`
- `tests/frontend/test_network_components.test.tsx`
**10. Failure Cases & Risks:**
- Browser freezing on rendering $> 10,000$ graph nodes: Handled by server-side top-100 peer node filtering and WebGL graph rendering.
- UI latency during timeline scrubbing: Mitigated by downsampled client-side time-bucket histograms.
**11. Security Considerations:**
Frontend sanitizes all packet header strings to prevent XSS from maliciously crafted HTTP User-Agents or DNS queries.
**12. Acceptance Criteria:**
- Timeline smoothly scrubs across captures up to 24 hours in duration.
- Graph clearly highlights target device in distinct accent color and displays peer connections.
- Flow inspection table enables filtering by protocol, IP, port, and threat alert status.
**13. Definition of Done:**
Workbench components implemented, tested, and integrated into the platform examiner dashboard.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-11-01** | Interactive Traffic Timeline | Renders zoomable timeline with packet volume and anomaly flags | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-11-02** | Force-Directed Communication Graph | Displays interactive topology with target host highlighted | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-11-03** | Target Device Profile Card | Surfaces candidate device details, confidence tier, and caveats | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-11-04** | Flow Table & Packet Drill-Down | Allows filtering, sorting, and modal packet header inspection | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A12: Section 65B/63 BSA Legal Dossier & Forensic Certification

**1. Phase ID & Title:** `ONTF-A12: Section 65B/63 BSA Legal Dossier & Forensic Certification`
**2. Current Status:** `PLANNED`
**3. Purpose:** Implement the automated legal reporting engine compiling the structured electronic evidence forensic certificate and technical annexure in PDF (WeasyPrint) and JSON-LD formats. Generate the complete 11-part dossier: (1) Seizure metadata, (2) Dual SHA-256 and SHA3-512 hashes, (3) Capture environment and tool versions manifest, (4) Operational mode (Mode A / Mode B), (5) Target device profile with attribution tier, (6) 9 mandatory attribution caveats, (7) Protocol and volume statistics, (8) Suspicious flow findings with source packet references, (9) MITRE ATT&CK mapping matrix, (10) Evidence communication graph snapshot, and (11) Examiner declaration with Ed25519 digital signature and RFC 3161 TSA timestamp.
**4. Topics & Subtopics:**
- 11-Part Legal Dossier Structure: Standardized sections compliant with Indian courtroom standards.
- Section 65B IEA & Section 63 BSA Compliance: Formulating statutory examiner certificates.
- PDF Generation via WeasyPrint: Rendering clean, paginated, tamper-evident PDF dossiers.
- Machine-Readable JSON-LD Manifest: Structured forensic data export conforming to legal ontologies.
- Cryptographic Sealing: Ed25519 signature over canonical JSON manifest and RFC 3161 timestamp embedding.
**5. Exact Tasks:**
1. Implement 11-part forensic dossier template engine using Jinja2 and WeasyPrint (`dossier_builder.py`).
2. Build Section 65B / Section 63 BSA certificate generator with statutory examiner declaration (`statutory_cert.py`).
3. Build machine-readable JSON-LD evidence manifest exporter (`jsonld_exporter.py`).
4. Implement Ed25519 signature and RFC 3161 TSA binding module (`crypto_sealer.py`).
5. Write integration tests validating PDF rendering, field completeness, and signature verification.
**6. Detailed Execution Workflow:**
Analysis Telemetry Aggregated -> Dossier Context Assembled -> HTML Rendered -> WeasyPrint PDF Generated -> Ed25519 Signature & TSA Timestamp Applied -> Structured Dossier Saved.
**7. Technologies, Tools & Models:**
Python 3.12, WeasyPrint, Jinja2, cryptography (Ed25519), RFC 3161 client.
**8. Prerequisites & Dependencies:**
Phases ONTF-A10 and ONTF-A11 completed; platform signing keys available.
**9. Expected Files, Artifacts & Contracts:**
- `src/ps05/engines/ontf/reporting/dossier_builder.py`
- `src/ps05/engines/ontf/reporting/statutory_cert.py`
- `src/ps05/engines/ontf/reporting/jsonld_exporter.py`
- `src/ps05/engines/ontf/reporting/crypto_sealer.py`
- `tests/unit/test_ontf_reporting.py`
**10. Failure Cases & Risks:**
- Incomplete findings in report: Enforced by schema assertion requiring all 11 dossier sections.
- Missing signing keys: Raises `SigningKeyUnavailableError` and halts certificate sealing.
**11. Security Considerations:**
PDF dossiers are digitally signed; cryptographic hashes ensure any post-issuance alteration invalidates the certificate.
**12. Acceptance Criteria:**
- Generated PDF contains all 11 required sections with complete hash manifests.
- Ed25519 signature and RFC 3161 timestamp verify successfully with platform public key.
- All 9 evidentiary caveats are printed prominently in the certificate.
**13. Definition of Done:**
Reporting engine implemented and passing all dossier compilation and cryptographic sealing tests.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-12-01** | 11-Part Legal Dossier PDF Compilation | Compiles complete Section 65B/63 BSA PDF with all 11 sections | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-12-02** | Cryptographic Sealing & TSA Verification | Ed25519 signature and RFC 3161 timestamp verify successfully | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-12-03** | Mandatory Evidentiary Caveat Inclusion | All 9 attribution and evidence limitations explicitly rendered | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-12-04** | Machine-Readable JSON-LD Manifest | Structured JSON-LD evidence manifest validates against schema | `NOT_STARTED` | Awaits phase activation |

---

### Phase ONTF-A13: End-to-End Network Validation & Benchmark Corpus

**1. Phase ID & Title:** `ONTF-A13: End-to-End Network Validation & Benchmark Corpus`
**2. Current Status:** `PLANNED`
**3. Purpose:** Formulate a comprehensive end-to-end regression test harness and curated benchmark evaluation corpus for the ONTF subsystem. Assemble test PCAPs covering benign enterprise baselines, malformed/truncated captures, large captures (500 MB), IPv4 and IPv6 dual-stack traffic, Nmap port scans, DNS tunnels (Iodine/DNScat2), Cobalt Strike C2 beaconing, and ransomware data exfiltration; verify bit-for-bit bitstream immutability on original exhibits; assert 5-run deterministic score reproducibility; validate parser sandbox resource quotas; verify 100% offline air-gapped execution; and compile the Final ONTF Subsystem Verification Report.
**4. Topics & Subtopics:**
- Benchmark Capture Corpus: Curated dataset of genuine and synthetic attack PCAPs with ground truth.
- Bitstream Immutability Invariant: Verifying source PCAP bytes remain identical before and after analysis.
- 5-Run Deterministic Reproducibility: Asserting identical numerical scores and findings across 5 runs.
- Sandbox Quota Verification: Validating memory ceiling ($\le 4\text{ GB}$) and 300s timeout enforcement under load.
- Air-Gapped Network Isolation: Verifying zero outbound network sockets during analysis.
**5. Exact Tasks:**
1. Assemble curated benchmark capture corpus under `tests/fixtures/network/` (`corpus_manifest.json`).
2. Implement master regression test suite executing full ONTF pipeline (`test_ontf_e2e.py`).
3. Build immutability verifier checking SHA-256 before and after end-to-end execution (`test_immutability.py`).
4. Build 5-run reproducibility auditor evaluating metric variance (`test_reproducibility.py`).
5. Compile Final ONTF Subsystem Verification & Benchmark Report.
**6. Detailed Execution Workflow:**
Benchmark Corpus Loaded -> Full Pipeline Executed -> Bitstream Hashes Verified -> Reproducibility Checked -> Resource Quotas Validated -> Verification Report Generated.
**7. Technologies, Tools & Models:**
Python 3.12, pytest, pytest-benchmark, Pydantic v2.
**8. Prerequisites & Dependencies:**
All previous ONTF phases (ONTF-A0 through ONTF-A12) completed.
**9. Expected Files, Artifacts & Contracts:**
- `tests/fixtures/network/corpus_manifest.json`
- `tests/e2e/test_ontf_e2e.py`
- `tests/e2e/test_immutability.py`
- `tests/e2e/test_reproducibility.py`
- `docs/reports/ontf_verification_report.md`
**10. Failure Cases & Risks:**
- Floating-point variance across CPU microarchitectures: Controlled by fixed rounding thresholds.
- Test capture licensing conflicts: All PCAPs curated from public CC-BY or Apache 2.0 forensic datasets.
**11. Security Considerations:**
Corpus malware PCAPs are strictly passive network packet data, never executable binaries or payloads.
**12. Acceptance Criteria:**
- 100% pass rate across all ONTF unit, integration, and E2E test suites.
- Bitstream SHA-256 checksums verified identical before and after analysis.
- Zero outbound network packets detected during air-gap network isolation test.
**13. Definition of Done:**
All 14 ONTF phases completed and verified; benchmark report published; all 56 checkpoints accounted for.
**14. Explicit Status:** `PLANNED`
**15. Checkpoint Table:**

| Checkpoint ID | Verification item | Expected evidence | Status | Notes/blockers |
| :--- | :--- | :--- | :--- | :--- |
| **ONTF-CP-13-01** | Master Regression Test Suite Pass | `pytest tests/` covering all ONTF modules achieves 100% pass | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-13-02** | Bitstream Zero-Alteration Invariant | Original capture SHA-256 hash bit-for-bit identical post-run | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-13-03** | 5-Run Deterministic Reproducibility | Identical outputs and metric scores across 5 independent runs | `NOT_STARTED` | Awaits phase activation |
| **ONTF-CP-13-04** | Air-Gapped Offline Isolation Audit | Zero outbound sockets or external API calls during full execution | `NOT_STARTED` | Awaits phase activation |


---

## 8. Dedicated Cross-Modal Deepfake Validation Engineering Playbook (CDVF-A0 through CDVF-A11)

The Cross-Modal Deepfake Validation Framework (CDVF) executes across twelve sequential engineering phases (`CDVF-A0` through `CDVF-A11`). It provides shared validation, calibration, out-of-distribution (OOD) gating, and model-governance capabilities for the existing media forensic engines (AIF for images, AURAS for audio, VISTA for video/CCTV) without replacing their internal detection mechanisms.

```mermaid
flowchart TD
    subgraph CDVF_PHASES["CDVF Implementation Roadmap (CDVF-A0 through CDVF-A11)"]
        A0["Phase CDVF-A0: Repository Discovery & Validation Architecture\n(Detector inventory, capability reconciliation, boundary map)"]
        A1["Phase CDVF-A1: Unified Finding & Model Registry Contracts\n(Pydantic schemas, SHA-256 weight hasher, 9-state lifecycle)"]
        A2["Phase CDVF-A2: Dataset Registry & Leakage-Proof Splitting\n(Dataset cards, GroupKFold disjoint partitions, WORM manifests)"]

        subgraph BENCHMARK_SUITES["Per-Modality Evaluation Harnesses"]
            A3["Phase CDVF-A3: Multi-Modal 19-Parameter Benchmark Runner\n(Bootstrap CIs, automated metrics, execution logs)"]
            A4["Phase CDVF-A4: AIF Image Deepfake & Manipulation Suite\n(Pixel IoU, Dice, Boundary F1, image-level ROC-AUC)"]
            A5["Phase CDVF-A5: AURAS Audio Deepfake & Splice Suite\n(EER, minDCF, temporal tIoU, speech spoofing vs ARE)"]
            A6["Phase CDVF-A6: VISTA Video & CCTV Deepfake Suite\n(Video AUC, frame AUC, spatio-temporal localisation)"]
        end

        A7["Phase CDVF-A7: Cross-Dataset & Unseen-Generator Protocols\n(Modes A-G, transfer delta-AUC, UG-Score, perturbation grids)"]
        A8["Phase CDVF-A8: Confidence Calibration & OOD Domain-Shift Gating\n(Platt/Temp/Isotonic, ECE <= 0.05, Mahalanobis OOD AUROC >= 0.85)"]
        A9["Phase CDVF-A9: First-Class Abstention & Cross-Modal Fusion DAG\n(8 formal decision states, anti-averaging fusion, risk-coverage)"]
        A10["Phase CDVF-A10: Subgroup Fairness, Robustness & 6-Gate Model Approval\n(Disparity audit, 6 release gates, Ed25519 scoped approval)"]
        A11["Phase CDVF-A11: Continuous Regression, 24-Item WORM Bundle & Release\n(Deterministic regression suite, Section 65B/63 BSA dossier)"]
    end

    A0 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4 & A5 & A6
    A4 & A5 & A6 --> A7
    A7 --> A8
    A8 --> A9
    A9 --> A10
    A10 --> A11
```

---

### Phase CDVF-A0: Repository Discovery and Validation Architecture Baseline
- **Objective:** Audit existing detector implementations across AIF, AURAS, and VISTA; reconcile duplicate model definitions and establish shared service boundaries.
- **Prerequisites:** Phase 0 Gate (`PLANNED`).
- **Scope:** Complete inventory of image, audio, and video checkpoints; mapping of input/output contracts and dependencies with CEIPL, CMMS, CSTV, and UFREDF.
- **Detailed Tasks:**
  1. Inspect existing checkpoint files in `models/` across all subsystems; compute baseline SHA-256 digests.
  2. Map capability boundaries: verify that AIF retains image models, AURAS retains audio models, and VISTA retains video models.
  3. Formalize integration interfaces with CEIPL (custody & lineage), CMMS (metadata context), and CSTV (timeline correlation).
  4. Author `CDVF_ARCHITECTURE_BASELINE.md` documenting verified capabilities and deprecation roadmap for unverified heuristic thresholds.
- **Dependencies:** Phase 0 platform standards.
- **Deliverables:** Architectural baseline specification, subsystem boundary contracts, model inventory report.
- **Dataset Requirements:** None (code and architecture audit).
- **Tests:** Architectural boundary unit tests asserting zero duplicate detector implementations outside designated subsystems.
- **Checkpoints:** `CDVF-CP-00-01` (Baseline architecture and model inventory signed off).
- **Acceptance Criteria:** 100% of existing detection models inventoried with verified SHA-256 hashes and clear ownership boundaries.
- **Exit Criteria:** Zero unresolved architectural collisions; formal sign-off from subsystem leads.
- **Risks:** Unclear ownership of multimodal synchronization scripts (resolved by assigning lip-sync to VISTA and voice spoofing to AURAS).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A1: Unified Finding and Model Registry Contracts
- **Objective:** Implement standardized Pydantic v2 data models for detector outputs, model provenance, and registry governance.
- **Prerequisites:** `CDVF-CP-00-01`.
- **Scope:** Pydantic v2 schemas for `DetectorResultContract`, `ModelProvenance`, `SpatialLocalisation`, `TemporalLocalisation`, and `ModelRegistryEntry`.
- **Detailed Tasks:**
  1. Implement `src/cdvf/schemas/contracts.py` with strict Pydantic v2 validation enforcing `ScoreSemantics`, `CalibrationStatus`, and `OODStatus`.
  2. Implement Model Registry database schema and ORM models tracking checkpoint SHA-256, model cards, licenses, and tensor specifications.
  3. Implement 9-state model lifecycle state machine (`REGISTERED` to `REVOKED`) with Ed25519 digital signature validation.
  4. Implement streaming cryptographic checkpoint verifier checking weight integrity at load time.
- **Dependencies:** `CDVF-A0`, Pydantic v2.7+.
- **Deliverables:** Typed Pydantic v2 contract package, Model Registry database models, checkpoint SHA-256 verifier module.
- **Dataset Requirements:** Synthetic dummy model weights and inference payloads.
- **Tests:** Schema round-trip serialization tests, immutable property assertions, bit-flip rejection tests.
- **Checkpoints:** `CDVF-CP-01-01` (Unified contracts validated across 50 simulated multi-modal detector outputs).
- **Acceptance Criteria:** Strict rejection of un-attributed or uncalibrated detector outputs; bit-exact schema validation.
- **Exit Criteria:** Core contracts published and imported into AIF, AURAS, and VISTA mock pipelines.
- **Risks:** Schema overhead on high-frequency video frame prediction streams (mitigated via batch payload models).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A2: Dataset Registry, Quality Tiers and Leakage-Proof Splitting
- **Objective:** Implement dataset governance, cryptographic manifest hashing, and group-aware leakage-proof data partitioning.
- **Prerequisites:** `CDVF-CP-01-01`.
- **Scope:** Dataset Registry, 4 quality tiers, `GroupKFold` split engine, disjoint partition manifests.
- **Detailed Tasks:**
  1. Implement Dataset Registry tracking dataset versions, original vs manipulated sample counts, licenses, and quality tiers (Tier 1-4).
  2. Implement group-aware dataset splitting engine in `src/cdvf/datasets/splitter.py` enforcing speaker-, actor-, and video-disjoint partitions.
  3. Implement automated mathematical leakage audit asserting $\mathcal{G}_{\text{train}} \cap \mathcal{G}_{\text{cal}} \cap \mathcal{G}_{\text{val}} \cap \mathcal{G}_{\text{test}} = \emptyset$.
  4. Generate and commit cryptographically sealed WORM manifests for benchmark datasets (FaceForensics++, Celeb-DF, ASVspoof 2019/2021).
  5. Establish 10 standardized evaluation tracks covering in-domain, cross-dataset, cross-device, and cross-compression conditions.
- **Dependencies:** `CDVF-A1`, Scikit-learn, Pandas.
- **Deliverables:** Dataset Registry models, `GroupKFold` splitting pipeline, leakage audit engine, sealed split manifests.
- **Dataset Requirements:** FaceForensics++ (1,000 videos), Celeb-DF v2 (590 original / 5,639 deepfake), ASVspoof 2019 LA partition.
- **Tests:** Unit tests asserting zero group-key leakage across 10,000 generated splits; manifest hash verification tests.
- **Checkpoints:** `CDVF-CP-02-01` (Leakage-proof partitions verified with zero group-key intersection on test corpora).
- **Acceptance Criteria:** Automated leakage auditor terminates execution with `LEAKAGE_DETECTED` if any shared group key is found.
- **Exit Criteria:** Certified dataset partition manifests committed to CEIPL WORM vault.
- **Risks:** Incomplete actor annotations in web-scraped datasets (mitigated via automated face clustering and visual hashing).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A3: Unified 19-Parameter Benchmark Runner & Statistical Evaluation Harness
- **Objective:** Implement an automated, deterministic benchmark runner executing standardized evaluation runs across all 19 parameters.
- **Prerequisites:** `CDVF-CP-02-01`.
- **Scope:** Multi-modal benchmark runner, grouped stratified bootstrap confidence interval engine, deterministic PRNG manager.
- **Detailed Tasks:**
  1. Implement `BenchmarkRunner` in `src/cdvf/benchmarks/runner.py` capturing model checkpoint, dataset split, seed, and execution parameters.
  2. Implement grouped stratified bootstrap harness (1,000 iterations) computing 95% confidence intervals for all classification and localisation metrics.
  3. Implement deterministic PRNG seed manager locking Python, NumPy, PyTorch, and CUDA random seeds.
  4. Implement resource monitor enforcing worker memory ceilings ($\le 16\text{ GB}$ RAM, $\le 8\text{ GB}$ VRAM) and execution timeouts.
- **Dependencies:** `CDVF-A2`, PyTorch 2.2+, SciPy.
- **Deliverables:** 19-parameter benchmark execution engine, bootstrap statistical harness, deterministic seed lock.
- **Dataset Requirements:** Certified benchmark manifests from `CDVF-A2`.
- **Tests:** Determinism tests verifying identical metric outputs across repeated executions on frozen seeds.
- **Checkpoints:** `CDVF-CP-03-01` (Benchmark runner executes full evaluation run yielding bit-identical outputs across 5 runs).
- **Acceptance Criteria:** All 19 parameters captured in execution manifest; bootstrap confidence intervals reported for all metrics.
- **Exit Criteria:** Benchmark runner ready to execute per-modality test suites.
- **Risks:** Excessive execution time during 1,000-iteration bootstrap resampling (mitigated via vectorized NumPy operations).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A4: AIF Image Deepfake & Manipulation Detection Validation Suite
- **Objective:** Validate AIF image forensics models across classification, region localisation, and pixel-level segmentation.
- **Prerequisites:** `CDVF-CP-03-01`.
- **Scope:** TruFor, CAT-Net, CMFD, and splice localization models; synthetic image detection, face swaps, and inpainting.
- **Detailed Tasks:**
  1. Implement AIF benchmark adapter wrapping TruFor and CAT-Net inference APIs.
  2. Execute image-level classification benchmark evaluating Precision, Recall, F1, Specificity, Balanced Accuracy, and ROC-AUC.
  3. Execute spatial localisation benchmark evaluating pixel-level IoU, Dice coefficient, and Boundary F1 against ground-truth masks.
  4. Disaggregate evaluation across manipulation types (synthetic diffusion, face swaps, retouching, local inpainting).
  5. Assert decoupled reporting: image-level classification and spatial localisation must be evaluated and reported independently.
- **Dependencies:** `CDVF-A3`, AIF engine.
- **Deliverables:** AIF validation test suite, image localisation evaluation harness, benchmark performance report.
- **Dataset Requirements:** FaceForensics++ c23/c40 image crops, NIST MFC2018, CASIA v2 image manipulation datasets.
- **Tests:** Spatial IoU boundary edge-case tests (handling empty masks, full-image tampering, and zero-division safety).
- **Checkpoints:** `CDVF-CP-04-01` (AIF models benchmarked with independent classification and localisation metric bundles).
- **Acceptance Criteria:** Localisation IoU and classification ROC-AUC reported separately; zero unhandled division-by-zero errors.
- **Exit Criteria:** AIF validation report certified and committed to benchmark registry.
- **Risks:** High resolution images causing GPU VRAM exhaustion (mitigated via standardized tiling and overlap blending).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A5: AURAS Audio Deepfake & Speech Manipulation Validation Suite
- **Objective:** Validate AURAS audio forensic models, maintaining strict separation between speech spoofing and splice localization.
- **Prerequisites:** `CDVF-CP-03-01`.
- **Scope:** RawNet2, AASIST, WavLM Base+, and ARE splice localization models; AI-generated speech, voice cloning, and audio splicing.
- **Detailed Tasks:**
  1. Implement AURAS benchmark adapter wrapping ADDE voice cloning and ARE splice detection inference APIs.
  2. Execute audio spoofing benchmark evaluating Equal Error Rate (EER), minimum Detection Cost Function (minDCF), and ROC-AUC.
  3. Execute audio edit localisation benchmark evaluating temporal IoU (tIoU), start/end boundary errors (ms), and false alarms per hour.
  4. Evaluate acoustic robustness across telephone codecs (AMR, G.711) and background noise variations (0dB to 20dB SNR).
  5. Assert strict separation invariant: voice cloning scores and splice localization findings must never be combined into a single score.
- **Dependencies:** `CDVF-A3`, AURAS engine.
- **Deliverables:** AURAS validation test suite, temporal audio localisation harness, acoustic benchmark report.
- **Dataset Requirements:** ASVspoof 2019/2021 Logical Access (LA), In-the-Wild Audio Deepfake Dataset, controlled audio splice corpus.
- **Tests:** Temporal boundary metric unit tests (evaluating start/end offset precision against millisecond ground truth).
- **Checkpoints:** `CDVF-CP-05-01` (AURAS ADDE and ARE models benchmarked with decoupled spoofing and splicing metrics).
- **Acceptance Criteria:** EER and minDCF calculated strictly on spoofing sets; temporal tIoU calculated strictly on splice sets.
- **Exit Criteria:** AURAS validation report certified and committed to benchmark registry.
- **Risks:** Unseen audio codecs causing feature extractor failure (mitigated via robust multi-format audio decoder wrapper).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A6: VISTA Video & CCTV Deepfake Detection Validation Suite
- **Objective:** Validate VISTA video forensic models, evaluating video-level, frame-level, and spatio-temporal continuity metrics.
- **Prerequisites:** `CDVF-CP-03-01`.
- **Scope:** XceptionNet, EfficientNet-B4 spatial heads, FTCN temporal network, and CFITSA temporal cadence models.
- **Detailed Tasks:**
  1. Implement VISTA benchmark adapter wrapping spatial face manipulation and temporal deepfake inference APIs.
  2. Execute video-level deepfake benchmark evaluating video ROC-AUC, mean frame pooling, top-k pooling, and temporal attention.
  3. Execute frame-level benchmark reporting frame-level AUC and correcting for correlated-frame statistical bias.
  4. Evaluate spatial face mask IoU across face tracks and temporal interval IoU for manipulated video segments.
  5. Evaluate CCTV surveillance profile under heavy H.264/H.265 compression (CRF 35-40), low resolution (360p), and VFR jitter.
- **Dependencies:** `CDVF-A3`, VISTA engine.
- **Deliverables:** VISTA validation test suite, video spatio-temporal metric harness, CCTV benchmark evaluation report.
- **Dataset Requirements:** FaceForensics++ (Raw, c23, c40), Celeb-DF v2, DeeperForensics-1.0, controlled CCTV synthetic corpus.
- **Tests:** Frame correlation bias tests; video temporal interval overlap tests; CCTV degradation sweep tests.
- **Checkpoints:** `CDVF-CP-06-01` (VISTA video and CCTV profiles benchmarked with video-level, frame-level, and temporal metrics).
- **Acceptance Criteria:** Correlated frame bias corrected via cluster bootstrap; CCTV performance profile documented with quality floors.
- **Exit Criteria:** VISTA validation report certified and committed to benchmark registry.
- **Risks:** Huge disk space required for uncompressed video frames (mitigated via on-the-fly streaming decode).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A7: Cross-Dataset Generalisation & Unseen-Generator Protocols (Modes A through G)
- **Objective:** Quantify model transfer degradation across independent corpora and evaluate robustness against novel generative foundation models.
- **Prerequisites:** `CDVF-CP-04-01`, `CDVF-CP-05-01`, `CDVF-CP-06-01`.
- **Scope:** Modes A through G cross-dataset evaluation, transfer degradation metric ($\Delta\operatorname{AUC}_{\text{transfer}}$), $\operatorname{UG-Score}$.
- **Detailed Tasks:**
  1. Implement Mode B cross-dataset evaluation matrix: evaluate models trained on FF++ against Celeb-DF, DFDC, and In-the-Wild media.
  2. Quantify transfer performance drop $\Delta\operatorname{AUC}_{\text{transfer}}$; enforce scope restriction if drop exceeds 15%.
  3. Implement Mode C unseen-generator evaluation holding out novel synthesis foundations (Diffusion, StyleTTS2, Sora, Kling).
  4. Compute Unseen-Generator Robustness Score ($\operatorname{UG-Score}$); flag generator families with accuracy $< 50\%$ as unsupported.
  5. Execute Mode D perturbation grids: evaluate models under JPEG compression ($Q \in [20, 95]$), resizing, and video bit-rate throttling.
- **Dependencies:** `CDVF-A4`, `CDVF-A5`, `CDVF-A6`.
- **Deliverables:** Cross-dataset transfer matrix, unseen-generator evaluation report, robustness degradation curves.
- **Dataset Requirements:** Multi-generator evaluation corpora (Celeb-DF, DFDC, DiffusionFace, WaveFake).
- **Tests:** Automated assertion verifying transfer degradation calculations and unsupported generator tagging.
- **Checkpoints:** `CDVF-CP-07-01` (Cross-dataset degradation matrices and UG-Scores generated across all registered models).
- **Acceptance Criteria:** Transfer gap quantified for every model; zero models approved for unconstrained use without cross-dataset tests.
- **Exit Criteria:** Cross-dataset and unseen-generator evaluation reports signed off.
- **Risks:** Severe drop in performance on novel diffusion models (mitigated via explicit scope restriction and OOD gating).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A8: Confidence Calibration Engine & OOD Domain Shift Gating
- **Objective:** Calibrate raw model scores into empirical probabilities and implement Out-of-Distribution gating to intercept unfamiliar inputs.
- **Prerequisites:** `CDVF-CP-07-01`.
- **Scope:** Platt scaling, temperature scaling, isotonic regression, 15-bin ECE ($\le 0.05$), Mahalanobis OOD gating (AUROC $\ge 0.85$).
- **Detailed Tasks:**
  1. Implement calibration engine in `src/cdvf/calibration/scaler.py` fitting Platt, temperature, and isotonic scaling on isolated calibration splits.
  2. Implement ECE calculator evaluating Expected Calibration Error across 15 equal-width bins, Brier score, and negative log-likelihood.
  3. Generate visual reliability diagrams plotting confidence vs empirical accuracy across all bins.
  4. Implement OOD gating engine in `src/cdvf/ood/engine.py` calculating Mahalanobis distance, free energy, and predictive entropy on embeddings.
  5. Calibrate OOD threshold $\tau_{\text{OOD}}$ on in-distribution validation vs synthetic shift data; assert OOD AUROC $\ge 0.85$.
  6. Enforce OOD policy: high OOD score triggers mandatory abstention (`OUTSIDE_VALIDATED_SCOPE`); never cited as tampering evidence.
- **Dependencies:** `CDVF-A7`, Scikit-learn, SciPy.
- **Deliverables:** Calibration scaling pipeline, reliability diagram renderer, OOD gating engine, calibrated parameter records.
- **Dataset Requirements:** Isolated calibration and validation partitions from `CDVF-A2`.
- **Tests:** Zero test-set exposure assertions; 15-bin ECE calculation tests; OOD threshold trigger tests.
- **Checkpoints:** `CDVF-CP-08-01` (Calibrated models achieve $\operatorname{ECE} \le 0.05$ on calibration split; OOD achieves AUROC $\ge 0.85$).
- **Acceptance Criteria:** 100% of uncalibrated models emit warning watermark; OOD gate triggers abstention on 100% of shift fixtures.
- **Exit Criteria:** Calibration parameters and OOD profiles committed to registry.
- **Risks:** Miscalibration under severe domain shift (mitigated via cross-domain calibration testing and OOD intercept).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A9: First-Class Abstention Policy & Cross-Modal Fusion DAG
- **Objective:** Implement the formal 8-state decision taxonomy, selective prediction risk-coverage analysis, and evidence-aware fusion DAG.
- **Prerequisites:** `CDVF-CP-08-01`.
- **Scope:** 8 formal decision states, selective prediction risk-coverage trade-off, anti-averaging fusion DAG, 7 conflict taxonomy codes.
- **Detailed Tasks:**
  1. Implement formal 8-state decision taxonomy in `src/cdvf/decision/taxonomy.py` (`SUSPICIOUS_FINDING` to `PROCESSING_INCOMPLETE`).
  2. Implement selective prediction engine evaluating risk-coverage trade-off curves and optimizing task-specific acceptance thresholds.
  3. Implement evidence-aware fusion engine assembling multi-modal findings into an evidence DAG, tracing shared pixel/audio dependencies.
  4. Enforce Anti-Averaging Invariant: prohibit naive scalar averaging; preserve independent modality nodes and highlight disagreements.
  5. Implement inter-detector agreement analyzer evaluating Fleiss' kappa and classifying conflicts into 7 taxonomy codes.
  6. Implement missing modality handler recording `MODALITY_ABSENT` without altering remaining score semantics.
- **Dependencies:** `CDVF-A8`, NetworkX, Pydantic v2.
- **Deliverables:** Selective prediction engine, evidence DAG fusion module, conflict classification engine, 8-state decision router.
- **Dataset Requirements:** Multi-modal test exhibits with controlled manipulation combinations (Scenarios 1-10).
- **Tests:** Anti-averaging assertion tests; selective risk-coverage curve tests; 7 conflict code assignment tests.
- **Checkpoints:** `CDVF-CP-09-01` (Decision router abstains on 100% of corrupted/OOD fixtures; fusion DAG preserves independent nodes).
- **Acceptance Criteria:** Naive scalar score averaging rejected with `FUSION_AVERAGING_PROHIBITED`; all conflicts assigned standard codes.
- **Exit Criteria:** Decision and fusion engine operational and integrated with mock pipeline.
- **Risks:** Deadlock when two independent models strongly contradict each other (resolved via `CONFLICTING_MODALITY_FINDINGS` and human review).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A10: Subgroup Fairness, Robustness & 6-Gate Scoped Model Approval
- **Objective:** Disaggregate benchmark performance across demographic/device subgroups and implement the formal 6-gate model release process.
- **Prerequisites:** `CDVF-CP-09-01`.
- **Scope:** Subgroup disparity auditing, demographic/device fairness, 6 formal release gates, Ed25519-signed scoped model approval.
- **Detailed Tasks:**
  1. Implement subgroup evaluation engine auditing performance across language, audio quality, lighting, skin-tone, and device tiers.
  2. Enforce minimum subgroup sample size ($N \ge 50$); quantify maximum performance disparity ($\Delta_{\text{group}}$).
  3. Enforce disparity ceiling: restrict model approval if error rate disparity across evaluated subgroups exceeds $2.0\times$.
  4. Implement formal 6-gate model approval workflow (Gate 1 Registration, Gate 2 Functional, Gate 3 Performance, Gate 4 Calibration/OOD, Gate 5 Forensic Review, Gate 6 Scoped Release).
  5. Implement Ed25519 cryptographic approval records signing task scope, quality bounds, and thresholds into CEIPL WORM vault.
- **Dependencies:** `CDVF-A9`, Fairlearn concepts, Ed25519 signer.
- **Deliverables:** Subgroup disparity evaluation suite, 6-gate release governance pipeline, Ed25519 scoped approval records.
- **Dataset Requirements:** Subgroup-annotated benchmark partitions with demographic, device, and environmental labels.
- **Tests:** Subgroup disparity calculation tests; 6-gate release progression tests; cryptographic signature verification tests.
- **Checkpoints:** `CDVF-CP-10-01` (Model evaluated across all 6 gates; scoped approval record generated and cryptographically signed).
- **Acceptance Criteria:** Models failing any mandatory gate receive status `RESTRICTED` or `REJECTED`; zero blanket approvals.
- **Exit Criteria:** Model governance pipeline ready for continuous release integration.
- **Risks:** Unbalanced subgroup distributions in public datasets (mitigated via stratified reweighting and explicit scope bounds).
- **Current Status:** `PLANNED`

---

### Phase CDVF-A11: Continuous Regression, 24-Item WORM Bundle & Release Readiness
- **Objective:** Establish continuous automated regression testing, serialize complete 24-item WORM bundles, and compile Section 65B/63 BSA dossiers.
- **Prerequisites:** `CDVF-CP-10-01`.
- **Scope:** Continuous regression test runner, 24-item RFC 8785 canonical JSON bundle, Section 65B IEA / Section 63 BSA legal dossier export.
- **Detailed Tasks:**
  1. Implement automated continuous regression runner executing frozen 500-sample regression suite on every model revision or commit.
  2. Enforce regression gates: fail promotion if $\Delta\operatorname{AUC} < -0.01$ or $\Delta\operatorname{ECE} > +0.01$; assert bit-identical outputs on fixed seeds.
  3. Implement canonical evaluation artifact bundle serializer emitting all 24 mandatory artifacts in RFC 8785 canonical JSON.
  4. Seal artifact bundle in CEIPL WORM vault; generate root SHA-256 bundle manifest and RFC 3161 timestamp token.
  5. Implement UFREDF legal validation dossier generator rendering structured PDF with reliability curves, ROC plots, and examiner notes.
  6. Finalize engineering documentation and execute formal release sign-off for Phase CDVF-A11.
- **Dependencies:** `CDVF-A10`, CEIPL, UFREDF, WeasyPrint / Jinja2.
- **Deliverables:** Continuous regression harness, 24-item WORM bundle builder, Section 65B/63 BSA validation dossier generator.
- **Dataset Requirements:** Frozen 500-sample regression corpus with verified bit-exact metric expectations.
- **Tests:** Automated regression tests; RFC 8785 canonical JSON hashing tests; PDF dossier compilation and digital signature verification.
- **Checkpoints:** `CDVF-CP-11-01` (Complete CDVF framework validated; 24-item bundle sealed; structured validation dossier exported).
- **Acceptance Criteria:** 100% of regression assertions pass; legal dossier validated against Section 63 BSA evidentiary rules.
- **Exit Criteria:** CDVF certified for production deployment across PS-05 forensic platform.
- **Risks:** PDF rendering inconsistencies across platforms (mitigated via standardized WeasyPrint Docker environment).
- **Current Status:** `PLANNED`

---

## 8.B Dedicated Cross-Media Metadata Service Engineering Playbook (CMMS-A0 through CMMS-A9)

The Cross-Media Metadata Service (CMMS) is the shared, cross-cutting metadata extraction, normalization, consistency-analysis, and correlation engine of the PS-05 platform. It services all forensic modalities (AIF images, AURAS audio, VISTA video/CCTV, ONTF network captures, and AIF-GEO geospatial) without duplicating specialized detection logic.

```mermaid
flowchart TD
    subgraph CMMS_PHASES["CMMS Engineering Workstream Progression (CMMS-A0 through CMMS-A9)"]
        A0["Phase CMMS-A0: Repository Discovery & Architecture Baseline
(Audits existing parsers, maps AIF/AURAS/VISTA/ONTF boundaries)"]
        A1["Phase CMMS-A1: Metadata Contracts, Canonical Schema & Pydantic v2
(Implements FieldProvenance, MetadataField, EvidenceMetadataSnapshot)"]

        subgraph PARSER_STREAM["Modality Adapter Development (Parallel)"]
            A2["Phase CMMS-A2: Image Metadata Adapters
(EXIF, XMP, IPTC, GPS, DQT, C2PA)"]
            A3["Phase CMMS-A3: Audio Metadata Adapters
(Stream descriptors, BWF bext, iXML, ID3v2)"]
            A4["Phase CMMS-A4: Video & CCTV Adapters
(Container atoms, PTS/DTS, DVR logs, Sidecars)"]
            A5["Phase CMMS-A5: Offline Network Adapters
(PCAP/PCAPNG capture headers, packet summaries)"]
        end

        A6["Phase CMMS-A6: Normalization Framework & 14 Timestamp Semantics
(Dual-track raw/norm, explicit UTC offsets, rational timebases)"]
        A7["Phase CMMS-A7: Rule-Based Consistency Engine & Cross-Evidence Correlation
(18 finding codes, multi-source timeline, window containment)"]
        A8["Phase CMMS-A8: CEIPL Provenance Lineage, UFREDF Reporting & Sandboxing
(RFC 8785 canonical JSON, DAG node registration, cgroup limits)"]
        A9["Phase CMMS-A9: Testing Suite, Adversarial Fixtures & Release Readiness
(500-fixture corpus, malformed fuzzing, latency SLAs, sign-off)"]
    end

    A0 --> A1
    A1 --> A2 & A3 & A4 & A5
    A2 & A3 & A4 & A5 --> A6
    A6 --> A7
    A7 --> A8
    A8 --> A9
```

---

### Phase CMMS-A0: Repository Discovery, Architecture Baseline & Integration Map

- **Purpose:** Audit existing metadata parsing logic across AIF, AURAS, VISTA, and ONTF to eliminate redundant implementations; formalize service integration boundaries with CEIPL and UFREDF.
- **Prerequisites:** Phase 0 Gate (`PLANNED`).
- **Scope:** Complete codebase audit of image, audio, video, and network metadata handling; definition of shared service contracts.
- **Detailed Tasks:**
  1. Audit existing `exiftool`, `pyexiftool`, `ffprobe`, `scapy`, and `tshark` usages across repository source files.
  2. Map capability handoffs: define exact boundary where CMMS metadata handoff ends and specialized detection begins (e.g. CMMS extracts PTS; VISTA-CFI analyzes temporal cadence).
  3. Formalize CEIPL cryptographic interface: pre-extraction hashing, activity UUID generation, and derived artifact manifest registration.
  4. Author `CMMS_ARCHITECTURE_BASELINE.md` documenting verified existing capabilities and deprecation roadmap for standalone parser scripts.
- **Dependencies:** Phase 0 standards, CEIPL interface specifications.
- **Deliverables:** Architecture baseline report, interface boundary contracts, deprecation register.
- **Tests:** Architectural linting asserting no duplicate parser wrappers outside `src/cmms/`.
- **Checkpoints:** `CMMS-CP-00-01` (Complete repository audit and dependency graph signed off).
- **Acceptance Criteria:** 100% of planned metadata capabilities mapped to existing subsystems without circular dependencies.
- **Exit Criteria:** Formal sign-off on shared-service boundaries; zero unresolved architectural collisions.
- **Known Risks:** Latent coupling between existing prototype scripts and ad-hoc metadata dictionaries.
- **Deferred Work:** Actual refactoring of legacy prototype scripts deferred to respective engine integration phases.

---

### Phase CMMS-A1: Metadata Contracts, Canonical Schema & Pydantic v2 Models

- **Purpose:** Establish the strongly typed, versioned data contracts governing all CMMS operations.
- **Prerequisites:** `CMMS-CP-00-01`.
- **Scope:** Pydantic v2 schemas for raw metadata, canonical normalization, field-level provenance, consistency findings, snapshots, and API payloads.
- **Detailed Tasks:**
  1. Implement `FieldProvenance`, `MetadataField`, `MetadataConsistencyFinding`, and `EvidenceMetadataSnapshot` in `src/cmms/schemas/core.py`.
  2. Implement RFC 8785 canonical JSON serialization engine guaranteeing bit-exact deterministic snapshot hashing.
  3. Export interoperable JSON Schema Draft 2020-12 artifacts for TypeScript frontend and external consumers.
  4. Define `BaseParserAdapter` abstract base class enforcing standard lifecycle: `identify()`, `extract()`, `validate()`, `health_check()`.
- **Dependencies:** `CMMS-A0`.
- **Deliverables:** Typed Pydantic v2 schema package, JSON Schema bundles, adapter abstract base class.
- **Tests:** Schema round-trip serialization tests, immutable property tests, deterministic hashing assertions.
- **Checkpoints:** `CMMS-CP-01-01` (Pydantic v2 models validated against 50 synthetic test dictionaries).
- **Acceptance Criteria:** Zero validation errors on valid metadata payloads; strict rejection of un-attributed fields.
- **Exit Criteria:** Core schemas published and imported by mock consumers.
- **Known Risks:** Schema rigidity causing overhead on deeply nested vendor MakerNotes.
- **Deferred Work:** Database ORM mappings implemented in CMMS-A8.

---

### Phase CMMS-A2: Image Metadata Adapters: EXIF, XMP, IPTC & GPS

- **Purpose:** Implement safe, sandboxed extraction adapters for raster and RAW image formats.
- **Prerequisites:** `CMMS-CP-01-01`.
- **Scope:** JPEG, PNG, TIFF, WebP, HEIC/HEIF, RAW, DNG, AVIF image formats; EXIF, XMP, IPTC, GPS, DQT, and C2PA blocks.
- **Detailed Tasks:**
  1. Implement `ExifToolAdapter` wrapping `exiftool -json -G` with discrete vector arguments and process sandboxing.
  2. Implement `PillowAdapter` for rapid in-memory header validation and fallback EXIF parsing.
  3. Implement JPEG DQT (Quantization Table) extractor and SHA-256 table hasher for compression analysis support.
  4. Implement C2PA JUMBF metadata box detector logging manifest presence and raw payload pointers.
  5. Implement raw tag preservation logic ensuring vendor MakerNotes and unmapped integer tags are retained intact.
- **Dependencies:** `CMMS-A1`, ExifTool 12.80+ binary.
- **Deliverables:** `ImageMetadataAdapter` suite, DQT hasher module, C2PA box detector.
- **Tests:** Unit tests covering 100 image fixtures (DSLR RAW, smartphone JPEG, HEIC, edited Photoshop files).
- **Checkpoints:** `CMMS-CP-02-01` (100% field extraction pass on Nikon, Canon, Sony, iPhone, and Android test images).
- **Acceptance Criteria:** Raw tags preserved with 100% fidelity; zero process crashes on corrupt EXIF headers.
- **Exit Criteria:** Image adapter passes all unit tests and registers with `ParserRegistry`.
- **Known Risks:** ExifTool process overhead on high-throughput batch ingestion.
- **Deferred Work:** Visual pixel tampering analysis handled by AIF (not CMMS).

---

### Phase CMMS-A3: Audio Metadata Adapters: Stream, BWF/iXML & Compressed Tags

- **Purpose:** Implement technical and embedded metadata extraction from standalone audio files and demuxed streams.
- **Prerequisites:** `CMMS-CP-01-01`.
- **Scope:** WAV, RF64, BWF, MP3, FLAC, AAC, M4A, OGG, Opus, AIFF formats.
- **Detailed Tasks:**
  1. Implement `FFprobeAudioAdapter` extracting sample rate, channels, channel layout, bit depth, bitrate, and duration.
  2. Implement Broadcast Wave Format (BWF) RIFF parser extracting `bext` chunk (Originator, UMID, CodingHistory).
  3. Implement embedded iXML and ADM chunk parser for multi-track production recorder exhibits.
  4. Implement compressed tag parser extracting ID3v1, ID3v2.2-2.4, Vorbis comments, and FLAC STREAMINFO.
  5. Enforce forensic neutrality: tag encoder strings and software markers strictly as `OPERATOR_REPORTED` claims.
- **Dependencies:** `CMMS-A1`, FFprobe 6.1.1+ binary.
- **Deliverables:** `AudioMetadataAdapter` suite, BWF/iXML parser modules.
- **Tests:** Unit tests against professional recorder WAVs (Sound Devices, Zoom), consumer MP3s, and podcast M4As.
- **Checkpoints:** `CMMS-CP-03-01` (Successful extraction of bext, UMID, and stream parameters across 50 audio fixtures).
- **Acceptance Criteria:** Stream parameters and embedded chunks parsed accurately without modifying original audio.
- **Exit Criteria:** Audio adapter passes all unit tests and integrates with AURAS ingestion pipeline.
- **Known Risks:** Corrupted ID3v2 padding causing unbounded stream seeking.
- **Deferred Work:** Acoustic voice deepfake detection strictly handled by AURAS ADDE.

---

### Phase CMMS-A4: Video & CCTV Metadata Adapters: Container, Stream, Recorder & Sidecar

- **Purpose:** Implement container-level, elementary stream, and surveillance recorder metadata extraction.
- **Prerequisites:** `CMMS-CP-01-01`.
- **Scope:** MP4, MOV, MKV, AVI, WebM, MPEG-TS, 3GP, and proprietary DVR/NVR exports.
- **Detailed Tasks:**
  1. Implement `FFprobeVideoAdapter` extracting container creation time, duration, bitrate, and track dispositions.
  2. Extract video stream technical descriptors: codec, profile, level, dimensions, pixel format, and color primaries.
  3. Implement rational timebase handler storing raw integer PTS and exact fraction $\text{TB}_{\text{num}}/\text{TB}_{\text{den}}$ separately.
  4. Implement `MediaInfoAdapter` for secondary verification of container structures and proprietary CCTV headers.
  5. Implement `CCTVSidecarAdapter` parsing companion XML/JSON manifests, channel mappings, and export logs.
  6. Implement `CompanionEvidenceGroup` model linking video exhibits with sidecars under a unified cryptographic group ID.
- **Dependencies:** `CMMS-A1`, FFprobe, MediaInfo binaries.
- **Deliverables:** `VideoMetadataAdapter`, `CCTVSidecarAdapter`, companion grouping module.
- **Tests:** Unit tests on VFR mobile videos, broadcast MXF, Hikvision/Dahua surveillance exports, and multi-track MP4s.
- **Checkpoints:** `CMMS-CP-04-01` (Zero rounding errors on rational timebase assertions across 10,000 video packets).
- **Acceptance Criteria:** PTS/DTS streams decoupled cleanly; B-frame reordering explicitly preserved without false alarms.
- **Exit Criteria:** Video and CCTV adapters pass all unit tests and register with `ParserRegistry`.
- **Known Risks:** Infinite loops or buffer overflows on fuzzed video containers.
- **Deferred Work:** Temporal frame cadence and duplicate frame forensics handled by VISTA-CFI.

---

### Phase CMMS-A5: Offline Network Capture Metadata: PCAP/PCAPNG Header & Summary

- **Purpose:** Implement metadata extraction for offline network evidence (PCAP and PCAPNG captures).
- **Prerequisites:** `CMMS-CP-01-01`.
- **Scope:** PCAP and PCAPNG files; capture headers, interface statistics, packet counts, and transport headers.
- **Detailed Tasks:**
  1. Implement `TSharkCaptureAdapter` executing inside isolated, unprivileged sandboxes with strict memory ceilings.
  2. Extract capture-level properties: link-layer type (DLT), snap length, timestamp resolution (micro/nanosecond), interface names.
  3. Extract packet-level metadata summaries: packet index, timestamp, frame vs wire length, IP 5-tuple, and TCP flags.
  4. Enforce privacy and security filter: strip application payload bodies from general metadata records by default.
  5. Guarantee 100% offline air-gap invariant: verify zero network socket creation during capture parsing.
- **Dependencies:** `CMMS-A1`, TShark 4.2+, Scapy 2.5+.
- **Deliverables:** `NetworkMetadataAdapter` suite, payload sanitization filter.
- **Tests:** Unit tests on standard Ethernet PCAPs, wireless captures, nanosecond PCAPNGs, and truncated captures.
- **Checkpoints:** `CMMS-CP-05-01` (Successful capture-level and packet summary extraction across 30 capture fixtures).
- **Acceptance Criteria:** Zero external network traffic generated; snap length and timestamp precision correctly recorded.
- **Exit Criteria:** Network adapter passes all unit tests and integrates with ONTF ingestion pipeline.
- **Known Risks:** Enormous PCAP file sizes ($> 10\text{ GB}$) causing memory exhaustion during packet traversal.
- **Deferred Work:** Deep flow reconstruction, attack scenario synthesis, and MITRE mapping handled by ONTF.

---

### Phase CMMS-A6: Canonical Normalization Framework & 14 Timestamp Semantics

- **Purpose:** Implement standard canonical normalization rules across all extracted metadata fields.
- **Prerequisites:** `CMMS-CP-02-01`, `CMMS-CP-03-01`, `CMMS-CP-04-01`, `CMMS-CP-05-01`.
- **Scope:** Timestamp normalization across 14 semantic types, GPS coordinate conversion, unit standardization, and rational numbers.
- **Detailed Tasks:**
  1. Implement canonical timestamp normalization engine enforcing the 14 discrete timestamp semantic classifications.
  2. Implement strict timezone guard: naive timestamps without explicit UTC offsets are flagged `timezone: "UNKNOWN"` and never silently converted to host UTC.
  3. Implement geodetic coordinate normalizer converting DMS strings to WGS-84 decimal degrees while retaining original DMS and datum.
  4. Implement unit normalizer standardizing frequencies (Hz), bitrates (bps), dimensions (px), and file sizes (bytes).
  5. Implement `TransformationRuleRegistry` tracking exact rule IDs and assumptions for every normalized field.
- **Dependencies:** `CMMS-A2` through `CMMS-A5`.
- **Deliverables:** `CanonicalNormalizer` suite, timestamp classifier, geodetic conversion module.
- **Tests:** Unit tests verifying naive timestamp handling, leap seconds, subsecond precision, and DMS-to-DD conversions.
- **Checkpoints:** `CMMS-CP-06-01` (Zero timezone assumption leakage across 200 mixed-timezone metadata records).
- **Acceptance Criteria:** Every normalized field retains raw value, transformation rule ID, and qualification status (`EXACT`, `PARTIAL`, `INFERRED`).
- **Exit Criteria:** Normalizer produces validated `MetadataField` records across all media modalities.
- **Known Risks:** Inconsistent subsecond formatting across legacy camera models.
- **Deferred Work:** Visual scene shadow-to-time corroboration handled by AIF-GEO.

---

### Phase CMMS-A7: Rule-Based Consistency Analysis & Cross-Evidence Correlation

- **Purpose:** Implement rule-based anomaly detection across metadata fields and cross-evidence correlation across case exhibits.
- **Prerequisites:** `CMMS-CP-06-01`.
- **Scope:** 18 standard machine-readable finding codes; multi-source evidence timeline reconstruction.
- **Detailed Tasks:**
  1. Implement rule engine evaluating internal consistency: format vs magic bytes, chronological timestamp order, device tag contradictions, and truncated blocks.
  2. Implement cross-evidence consistency evaluator comparing timestamps and hardware identifiers across related case exhibits.
  3. Implement CCTV recording window containment checker verifying whether external photos/audio fall within surveillance coverage.
  4. Implement `EvidenceTimelineReconstructor` assembling multi-source candidate event timelines with uncertainty bounds.
  5. Enforce forensic reporting neutrality: finding codes must include benign alternative explanations and disclaimers of non-causality.
- **Dependencies:** `CMMS-A6`.
- **Deliverables:** `ConsistencyRuleEngine`, `CrossEvidenceCorrelator`, `TimelineReconstructor`.
- **Tests:** Unit and integration tests using controlled anomaly fixtures (inverted timestamps, mismatched camera tags, shifted clocks).
- **Checkpoints:** `CMMS-CP-07-01` (100% detection rate on 50 controlled metadata anomaly fixtures without false tamper accusations).
- **Acceptance Criteria:** Findings emitted with severity, explanation, limitations, and examiner review requirements.
- **Exit Criteria:** Consistency engine integrated into metadata extraction pipeline.
- **Known Risks:** Overly aggressive conflict thresholds triggering false alarms on legitimate camera clock drift.
- **Deferred Work:** Video pixel-level motion continuity handled by VISTA CFITSA.

---

### Phase CMMS-A8: CEIPL Provenance Lineage, UFREDF Reporting & Sandbox Security

- **Purpose:** Bind metadata records into the platform's cryptographic custody layer, configure process sandboxing, and integrate with courtroom reporting.
- **Prerequisites:** `CMMS-CP-07-01`.
- **Scope:** CEIPL WORM integration, RFC 8785 canonical JSON hashing, Linux cgroup sandboxing, FastAPI endpoints, PostgreSQL persistence, and UFREDF export.
- **Detailed Tasks:**
  1. Implement CEIPL lineage client registering `EvidenceMetadataSnapshot` artifacts as derived nodes in the evidence DAG.
  2. Implement PostgreSQL database schema (`cmms_metadata_snapshots`, `cmms_metadata_fields`, `cmms_consistency_findings`) with GIN indexes and RLS policies.
  3. Implement 10 standardized REST API endpoints in FastAPI with Celery asynchronous background task orchestration.
  4. Configure Linux cgroups enforcing strict memory ceilings ($\le 512\text{ MB}$ images, $\le 1\text{ GB}$ media, $\le 2\text{ GB}$ PCAP) and execution timeouts.
  5. Implement UFREDF metadata dossier export compiling Section 65B IEA / Section 63 BSA compliant PDF annexures with dual hashes.
- **Dependencies:** `CMMS-A7`, CEIPL subsystem, PostgreSQL 16+, Redis/Celery.
- **Deliverables:** CEIPL integration client, PostgreSQL migrations, FastAPI router, Celery worker tasks, UFREDF export builder.
- **Tests:** End-to-end API integration tests, database query latency tests, cgroup memory exhaustion tests.
- **Checkpoints:** `CMMS-CP-08-01` (End-to-end pipeline execution from REST upload to CEIPL DAG registration and PDF export).
- **Acceptance Criteria:** 100% of metadata snapshots cryptographically signed; worker processes terminated cleanly on resource ceiling breaches.
- **Exit Criteria:** Complete shared-service backend operational in local environment.
- **Known Risks:** High database storage footprint if millions of unparsed tags are stored in JSONB.
- **Deferred Work:** Frontend UI visualization components handled in Phase 8.

---

### Phase CMMS-A9: Testing Suite, Adversarial Fixtures, Benchmarking & Release Readiness

- **Purpose:** Execute exhaustive adversarial validation, stress benchmarking, and security audits across the completed metadata service.
- **Prerequisites:** `CMMS-CP-08-01`.
- **Scope:** 500-sample ground-truth fixture corpus, fuzzed malformed headers, decompression bombs, latency SLAs, and air-gap packet inspection.
- **Detailed Tasks:**
  1. Curate 500-file multi-modal ground-truth test corpus with verified bit-exact metadata expectations across all supported formats.
  2. Execute adversarial stress suite: fuzzed EXIF headers, invalid GPS coordinates, truncated RIFF chunks, and malicious XSS strings.
  3. Execute decompression bomb resilience tests verifying immediate termination of 100MP bomb files.
  4. Benchmark extraction latency asserting SLAs: median $\le 80\text{ ms}$ for images, $\le 120\text{ ms}$ for audio, $\le 250\text{ ms}$ for video headers.
  5. Conduct strict air-gap network audit using packet capture tools verifying zero outbound packets during batch extraction.
  6. Finalize engineering documentation and sign off on Phase CMMS-A9 release gate.
- **Dependencies:** `CMMS-A0` through `CMMS-A8`.
- **Deliverables:** Benchmark evaluation report, adversarial stress audit, validated test corpus, release sign-off certificate.
- **Tests:** Automated regression test suite covering unit, integration, adversarial, and performance tests.
- **Checkpoints:** `CMMS-CP-09-01` (All 78 CMMS requirements verified; 100% test pass rate across 500 fixtures; zero network leaks).
- **Acceptance Criteria:** Latency SLAs achieved; zero security vulnerabilities identified; Section 63 BSA compliance certified.
- **Exit Criteria:** CMMS formally certified for production platform deployment.
- **Known Risks:** Hardware performance discrepancies between development and evaluation environments.
- **Deferred Work:** Continuous post-release model drift monitoring handled in platform maintenance.

---

## 9. Unified Platform Delivery & Security Milestones

The platform delivery, dashboard, and hackathon packaging milestones synthesize findings across all forensic domains (AURAS Audio, VISTA Video, AIF Image, ONTF Offline Network Traffic, and CDVF Shared Validation):

### Phase 7: Unified Platform Cross-Engine Reporting
- **Status:** `PLANNED`
- **Scope:** Cross-engine finding aggregation across audio (AURAS), image (AIF), video/CCTV (VISTA), offline network traffic (ONTF), and cross-modal validation (CDVF); Section 65B Indian Evidence Act / Section 63 Bharatiya Sakshya Adhiniyam (BSA 2023) certified PDF compilation; Archify JSON IR visual dossier export.

### Phase 8: Web Dashboard & Forensic Examiner Workbench
- **Status:** `PLANNED`
- **Scope:** Next.js / React interactive web frontend; multi-modal evidence viewer with synchronized audio waveform, spectrogram, video frame player, image ELA/TruFor error-sliders, interactive network traffic flow / communication graph explorer, and CDVF model calibration / OOD uncertainty inspector.

### Phase 9: Security Hardening & Air-Gapped Deployment
- **Status:** `PLANNED`
- **Scope:** Offline containerization (Docker Compose), local model checkpoint verification scripts, POSIX 0400 WORM vault locking, parser sandboxing (FFmpeg, TShark, Zeek), and security compliance audit.

### Phase 10: Final Hackathon Demonstration & Release
- **Status:** `PLANNED`
- **Scope:** End-to-end platform validation, automated demonstration script (`scripts/run_demo.py`), curated multi-modal evidence showcase (audio, video, image, network capture, and CDVF validation reports), and technical presentation defense.

### 9.1 PS-05 Platform Orchestration & Reliability Milestones

Milestones **M-PS05-1 through M-PS05-11** define the platform-level orchestration, durability, resource management, data-consistency, streaming-contract, engine-execution, observability, failure-isolation, and tiered security-control work for PS-05. They attach to the existing platform delivery structure of Section 9 (Phases 7–10) and act as prerequisite gates for the workstream phases registered in the Section 2 inventory; **no existing phase is reordered or renumbered**.

- **Status convention:** all eleven milestones are `NOT_STARTED` (checkpoint-level marker used by every playbook in this document; `PLANNED` at the Section 2 inventory level denotes the parent delivery phases, not these milestones).
- **Requirements traceability:** milestones reference TRD requirement namespaces — `REO-*` (orchestration), `RES-*` (resources), `OBS-*` (observability), `STG-*` (storage). Exact requirement numbers are **pending TRD consolidation** and will be filled in when the TRD.md namespaces are finalized.
- **Dependency graph:** M-PS05-1 blocks M-PS05-2…M-PS05-4; M-PS05-2 and M-PS05-4 gate M-PS05-5; M-PS05-3 gates M-PS05-6; M-PS05-9 gates first real-evidence processing; M-PS05-10 and M-PS05-11 follow broader deployment.

```mermaid
flowchart TD
    M1["M-PS05-1 Orchestration Core"] --> M2["M-PS05-2 Durability"]
    M1 --> M3["M-PS05-3 Resources"]
    M1 --> M4["M-PS05-4 Consistency"]
    M2 & M4 --> M5["M-PS05-5 Streaming Contracts"]
    M3 --> M6["M-PS05-6 Engine Execution Matrix"]
    M1 --> M7["M-PS05-7 Observability"]
    M2 & M3 & M4 --> M8["M-PS05-8 Failure-Isolation Verification"]
    M6 --> M9["M-PS05-9 P0 Security Controls"]
    M9 --> M10["M-PS05-10 P1 Security Controls"]
    M10 --> M11["M-PS05-11 P2 Hardening"]
    M9 --> EV["First Real-Evidence Processing (all subsystems)"]
```

#### M-PS05-1: Orchestration Core
- **Status:** `PLANNED` — **Prerequisite:** Phase 1 shared core (dual-hashing, WORM vault, Celery worker base)
- **Scope:** Investigation-level workflow DAG model; investigation and task state machines (canonical state sets, legal transitions, and terminal states); task record schema (task identity, parent DAG node, engine, input/output evidence pointers, state, attempt count, timestamps, operator identity).
- **Acceptance criteria:** DAG model and both state machines are fully specified in the TRD with all legal transitions tabled; task record schema validated as a Pydantic v2 / JSON-Schema contract; a synthetic investigation DAG executes to a terminal state through the state machine without manual DB mutation.
- **Requirements reference:** TRD `REO-*` (exact requirement numbers pending TRD consolidation).
- **Gates:** M-PS05-2, M-PS05-3, M-PS05-4.

#### M-PS05-2: Durability
- **Status:** `PLANNED` — **Prerequisite:** M-PS05-1
- **Scope:** Transactional outbox/inbox between the orchestration core and worker queue; worker leases with expiry and a stale-task reaper; stage checkpoints (resumable in-engine stage boundaries); dead-letter-queue (DLQ) quarantine and operator-driven redrive workflow.
- **Acceptance criteria:** Every queued task transition is outbox-recorded before dispatch and recoverable after a simulated worker death; reaper reclaims expired leases without duplicate execution (inbox dedup proven by a test); resuming a failed stage restarts at the last checkpoint, not the task start; DLQ entries are quarantined read-only and redrive only via a two-person operator action that is audit-logged.
- **Requirements reference:** TRD `REO-*` (exact requirement numbers pending TRD consolidation).
- **Gates:** M-PS05-5 (with M-PS05-4), M-PS05-8.

#### M-PS05-3: Resources
- **Status:** `PLANNED` — **Prerequisite:** M-PS05-1
- **Scope:** Versioned workload profiles per engine class (CPU, RAM, VRAM, wall-clock, and artifact-size ceilings); worker-class pools mapped to profiles; admission control at task submission; backpressure signals from saturated pools to the DAG scheduler; GPU admission with automatic CPU fallback profiles.
- **Acceptance criteria:** Each engine class has a versioned, registry-stored profile; a task exceeding its pool's admission limits is rejected with a defined queue/poll state rather than running unbounded; sustained load above pool capacity produces backpressure (scheduling slowdown, not OOM); a GPU-admission failure falls back to the declared CPU profile and records the fallback in the task record.
- **Requirements reference:** TRD `RES-*` (exact requirement numbers pending TRD consolidation).
- **Gates:** M-PS05-6, M-PS05-8.

#### M-PS05-4: Consistency
- **Status:** `PLANNED` — **Prerequisite:** M-PS05-1
- **Scope:** PostgreSQL as the single authoritative store with schema expansion for investigations, tasks, and evidence lineage; staged object-storage workflow (staging area, verified promotion to WORM, and no in-place mutation); cross-store reconciliation job comparing database records against object-storage manifests.
- **Acceptance criteria:** All authoritative state is queryable from PostgreSQL with object storage holding only immutable blobs; the staging→WORM promotion path is the only write path to the vault; reconciliation reports zero unexplained divergence on a seeded test corpus and flags any divergence it does find as quarantined findings, not silent errors.
- **Requirements reference:** TRD `STG-*` (exact requirement numbers pending TRD consolidation).
- **Gates:** M-PS05-5 (with M-PS05-2), M-PS05-8.

#### M-PS05-5: Streaming Contracts
- **Status:** `PLANNED` — **Prerequisite:** M-PS05-2 and M-PS05-4
- **Scope:** Chunk manifests for video, audio, network capture, and disk-image streams (chunk index, offsets, per-chunk digest, producer/engine identity); re-openable CCHDF evidence stream contract (seekable, resumable, hash-attested byte streams consumable by concealment triage without re-acquisition).
- **Acceptance criteria:** Each of the four media types exposes a chunk manifest that an engine can consume without full-file copies; a CCHDF stream closed mid-read re-opens to the same logical offset with digests still validating; manifest schema is a shared, versioned contract referenced by the CCHDF-A0 triage scanner.
- **Requirements reference:** TRD `STG-*` / `REO-*` (exact requirement numbers pending TRD consolidation).

#### M-PS05-6: Engine Execution Matrix Completed
- **Status:** `PLANNED` — **Prerequisite:** M-PS05-3
- **Scope:** The engine execution matrix (engine × task-profile × resource-profile × failure-behavior) is completed for all engines: AURAS, AIF, VISTA (incl. AFB/VCI/VDF), ONTF, CMMS, CSTV, CDVF, CCHDF/PSEA, RAG/graph, UFD/UFW, and UFREDF.
- **Acceptance criteria:** Every engine row in the matrix is filled and verified against M-PS05-3 profiles (submission, admission, checkpoint, failure, and fallback behavior each specified); no engine ships to Phase 7 aggregation without a completed matrix row; matrix is a reviewed, versioned artifact in the repo docs.
- **Requirements reference:** TRD `REO-*` / `RES-*` (exact requirement numbers pending TRD consolidation).
- **Gates:** M-PS05-9.

#### M-PS05-7: Observability
- **Status:** `PLANNED` — **Prerequisite:** M-PS05-1 (traced entities: DAG nodes, tasks, state transitions)
- **Scope:** OpenTelemetry context propagation across API, DAG scheduler, outbox/inbox, and worker boundaries; defined metric groups per milestone area (queue depth, lease expiry, DLQ size, reconciliation divergence, pool utilization, fallback count); alert definitions and SLO candidates.
- **Acceptance criteria:** A single trace ID follows one task from submission through engine execution to result publication; all defined metric groups emit and are dashboard-visible; alerts fire on injected failures; SLO targets are explicitly labelled **candidates, benchmarked before any numbers are guaranteed** (no SLO is asserted as met by this milestone).
- **Requirements reference:** TRD `OBS-*` (exact requirement numbers pending TRD consolidation).

#### M-PS05-8: Failure-Isolation Verification
- **Status:** `NOT_STARTED` — **Prerequisite:** M-PS05-2, M-PS05-3, M-PS05-4
- **Scope:** A per-scenario containment matrix, each scenario exercised and recorded: (1) AURAS engine down; (2) VDF model inference failure; (3) corrupt CCTV clip input; (4) Redis outage; (5) PostgreSQL outage; (6) WORM storage outage; (7) GPU OOM during deepfake inference; (8) CCHDF evidence-stream adapter failure; (9) RAG indexer outage; (10) UFREDF report generation failure.
- **Acceptance criteria:** For each scenario, the defined containment behavior is observed (failing scope stays quarantined; unrelated DAG branches and investigations continue or halt only at their declared gates; failure lands in DLQ/quarantine with an operator-visible record; no partial or unattested artifacts are published); results recorded in the matrix as pass/fail evidence, not assumed.
- **Requirements reference:** TRD `OBS-*` / `REO-*` (exact requirement numbers pending TRD consolidation).

#### M-PS05-9: P0 Security Controls
- **Status:** `NOT_STARTED` — **Prerequisite:** M-PS05-6 — **Gate:** first real-evidence processing in any subsystem
- **Scope:** P0 baseline controls: authentication and case-level authorization; evidence immutability enforcement (WORM + read-only paths); secret handling (no secrets in task payloads, environment or vault-backed only); parser isolation for untrusted inputs; storage access control (stage vs. WORM); audit logging of state transitions and operator actions; RAG cross-case index isolation; model output validation before findings publication; resource-limit enforcement; backup/restore verification drill.
- **Acceptance criteria:** Each control has a testable check (authorization probe, mutation-failure probe, secret-scan of task payloads, cross-case RAG isolation test, output-validation rejection test, restore-from-backup drill) that passes; no real evidence is processed before M-PS05-9 passes.
- **Requirements reference:** TRD security requirements (namespace pending TRD consolidation).
- **Gates:** M-PS05-10; first real-evidence processing.

#### M-PS05-10: P1 Security Controls
- **Status:** `NOT_STARTED` — **Prerequisite:** M-PS05-9; scheduled after broader deployment (following Phase 9-style deployment states)
- **Scope:** Centralised security monitoring; key rotation and recovery procedures; incident response runbooks; model supply-chain verification; automated dependency and container scanning in CI; security regression test suite; retention and deletion workflows for case-scoped data.
- **Acceptance criteria:** Security events from all components reach a single monitored sink; key rotation executed in a drill without case-data loss and with a recovery path demonstrated; an incident response runbook executed against a tabletop scenario; dependencies and containers scanned on every CI run with blocking policy; retention/deletion workflow demonstrated end-to-end on a test case with audit records.
- **Requirements reference:** TRD security requirements (namespace pending TRD consolidation).
- **Gates:** M-PS05-11.

#### M-PS05-11: P2 Security Hardening
- **Status:** `NOT_STARTED` — **Prerequisite:** M-PS05-10; scheduled after broader deployment
- **Scope:** Stronger workload isolation where the failure-isolation matrix justifies it; anomaly detection on platform telemetry; supply-chain attestations for engine and model artifacts; adversarial AI testing (model-robustness red teaming); independent security assessment before release.
- **Acceptance criteria:** Isolation strengthened only where M-PS05-8 evidence justifies it (documented rationale per change); anomaly detection produces reviewable alerts without unactionable alert floods; attestations verifiable for every shipped engine/model artifact; adversarial test results recorded; independent assessment completed with findings dispositioned before Phase 10 release.
- **Requirements reference:** TRD security requirements (namespace pending TRD consolidation).

---

## 10. Development Roadmap Timeline (Gantt Chart)

```mermaid
gantt
    title PS-05 Multi-Modal Forensics Roadmap (AURAS, VISTA, AIF, ONTF & CDVF)
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d

    section Foundation
    Phase 0: Architecture Baseline          :done,    p0, 2026-10-20, 2026-10-20
    Phase 1: Shared Core, CEIPL & WORM      :done,    p1, 2026-10-21, 2026-10-23
    Milestones M-PS05-1 .. M-PS05-7         :done,    m1_7, 2026-10-23, 2026-10-31

    section AURAS Audio Workstream
    AURAS-A0: Audio Contracts & Preprocess  :         a0, 2026-10-21, 2026-10-23
    AURAS-A1: ARE Baseline (Signal & Spec)  :         a1, 2026-10-24, 2026-10-26
    AURAS-A2: ARE Advanced (Splice, ENF)    :         a2, 2026-10-27, 2026-10-29
    AURAS-A3: MVSI Foundation (VAD & Chunks):         a3, 2026-10-24, 2026-10-26
    AURAS-A4: MVSI Overlap Diarization      :         a4, 2026-10-27, 2026-10-29
    AURAS-A5: MVSI Multilingual Indian LID  :         a5, 2026-10-30, 2026-11-01
    AURAS-A6: ADDE Foundation (RawNet/AASIST):        a6, 2026-10-27, 2026-10-29
    AURAS-A7: ADDE Advanced (WavLM & Splicing):       a7, 2026-10-30, 2026-11-02
    AURAS-A8: ADDE Ensemble & Calibration   :         a8, 2026-11-02, 2026-11-04
    AURAS-A9: Audio Orchestrator & Review   :         a9, 2026-11-04, 2026-11-06
    AURAS-A10: End-to-End Audio Benchmark   :         a10, 2026-11-06, 2026-11-08

    section VISTA Video Workstream
    VISTA-A0: Video Architecture Baseline   :         va0, 2026-10-21, 2026-10-22
    VISTA-A1: Video Contracts & CEIPL Vault :         va1, 2026-10-22, 2026-10-24
    VISTA-A2: Demuxing & PTS Cadence (VRE)  :         va2, 2026-10-24, 2026-10-26
    VISTA-A3: Advanced VRE (QP, Scene, RIFE):         va3, 2026-10-26, 2026-10-28
    VISTA-A4: AFB Stream-Copy & AURAS Bridge:         va4, 2026-10-24, 2026-10-26
    VISTA-A5: AVSC Lip-Sync & Face Tracking :         va5, 2026-10-28, 2026-10-31
    VISTA-A6: Video Content & Scene Intelligence:      va6, 2026-10-26, 2026-10-29
    VISTA-A7: CCTV Triage & Questionnaire   :         va7, 2026-10-29, 2026-11-01
    VISTA-A8: CCTV Clock Drift & ONVIF Seals:         va8, 2026-11-01, 2026-11-03
    VISTA-A9: VDF Frame Deepfake & Spatial  :         va9, 2026-10-31, 2026-11-03
    VISTA-A10: VDF Temporal, 3D FFT & OOD   :         va10, 2026-11-03, 2026-11-05
    VISTA-A11: Cross-Engine Video Fusion    :         va11, 2026-11-05, 2026-11-07
    VISTA-A12: Video Sec 65B/63 BSA Report  :         va12, 2026-11-07, 2026-11-09
    VISTA-A13: End-to-End Video Benchmark   :         va13, 2026-11-09, 2026-11-10

    section Image Forensics Subsystem (AIF)
    Phase 4: AIF Image Forensics Subsystem (AIF-A0..A15):        p4, 2026-10-24, 2026-10-28

    section AIF-IML Image Localisation Workstream
    AIF-IML-00: Audit & Localisation Contracts:done,   ia0, 2026-10-21, 2026-10-22
    AIF-IML-01: Classical Copy-Move CMFD     :         ia1, 2026-10-22, 2026-10-25
    AIF-IML-02: Splicing, Noise & PRNU Maps  :         ia2, 2026-10-25, 2026-10-28
    AIF-IML-03: Deep Localisation Baselines  :         ia3, 2026-10-28, 2026-10-31
    AIF-IML-04: Inpainting & Regional AI     :         ia4, 2026-10-31, 2026-11-03
    AIF-IML-05: Face-Swap & Biometric Seams  :         ia5, 2026-11-03, 2026-11-06
    AIF-IML-06: Multi-Scale Tiling & Inversion:        ia6, 2026-11-06, 2026-11-08
    AIF-IML-07: Mask Fusion DAG & Disagreement:        ia7, 2026-11-08, 2026-11-10
    AIF-IML-08: Benchmark Datasets & Metrics :         ia8, 2026-11-10, 2026-11-12
    AIF-IML-09: Examiner Workbench & BSA PDF :         ia9, 2026-11-12, 2026-11-13
    AIF-IML-10: Security Ceilings & Release  :         ia10, 2026-11-13, 2026-11-14

    section AIF-GEO Geospatial Workstream
    AIF-GEO-00: Audit & Architecture Baseline:        ga0, 2026-10-21, 2026-10-23
    AIF-GEO-01: GPS Extraction & Validation :        ga1, 2026-10-23, 2026-10-25
    AIF-GEO-02: Geodesy & Uncertainty Models:        ga2, 2026-10-25, 2026-10-27
    AIF-GEO-03: Geographic Enrichment & Map  :        ga3, 2026-10-27, 2026-10-29
    AIF-GEO-04: Track Correlation & Timeline :        ga4, 2026-10-29, 2026-10-31
    AIF-GEO-05: Visual Geolocation & Landmark:        ga5, 2026-10-31, 2026-11-03
    AIF-GEO-06: Environmental & Terrain Check:        ga6, 2026-11-03, 2026-11-05
    AIF-GEO-07: Location Manipulation Clues  :        ga7, 2026-11-05, 2026-11-07
    AIF-GEO-08: Cross-Evidence Conflict Graph:        ga8, 2026-11-07, 2026-11-09
    AIF-GEO-09: Investigator Workbench & UI  :        ga9, 2026-11-09, 2026-11-11
    AIF-GEO-10: Benchmarking & Air-Gap Audit :        ga10, 2026-11-11, 2026-11-13

    section ONTF Network Forensics Workstream
    ONTF-A0: Network Architecture & Sandbox  :         na0, 2026-10-21, 2026-10-23
    ONTF-A1: Intake, Dual Hashing & WORM     :         na1, 2026-10-23, 2026-10-25
    ONTF-A2: Defensive Packet Parsing (TShark):        na2, 2026-10-25, 2026-10-27
    ONTF-A3: Offline Zeek Batch Processing   :         na3, 2026-10-25, 2026-10-27
    ONTF-A4: Common Telemetry & Normalisation:         na4, 2026-10-27, 2026-10-29
    ONTF-A5: Statistical Flow Feature Eng   :         na5, 2026-10-29, 2026-10-31
    ONTF-A6: Dual-Mode Scoping & Attribution :         na6, 2026-10-29, 2026-11-01
    ONTF-A7: Deterministic Threat & Scans    :         na7, 2026-11-01, 2026-11-03
    ONTF-A8: Machine Learning Anomaly & Traffic:       na8, 2026-11-03, 2026-11-05
    ONTF-A9: Temporal Sequence & Graph Models:         na9, 2026-11-05, 2026-11-07
    ONTF-A10: Multi-Stage Attack Correlation :         na10, 2026-11-07, 2026-11-09
    ONTF-A11: Investigation Workbench & UI   :         na11, 2026-11-09, 2026-11-11
    ONTF-A12: Sec 65B/63 BSA Legal Dossier   :         na12, 2026-11-11, 2026-11-13
    ONTF-A13: End-to-End Network Validation  :         na13, 2026-11-13, 2026-11-14

    section CDVF Cross-Modal Validation Workstream
    CDVF-A0: Repo Audit & Baseline Gap Matrix:done,    ca0, 2026-10-21, 2026-10-22
    CDVF-A1: Model Registry & Provenance     :         ca1, 2026-10-22, 2026-10-24
    CDVF-A2: Dataset Governance & Splitting  :         ca2, 2026-10-24, 2026-10-26
    CDVF-A3: 19-Param Benchmark Runner & CI  :         ca3, 2026-10-26, 2026-10-28
    CDVF-A4: Image Detection Validation (AIF):         ca4, 2026-10-28, 2026-10-31
    CDVF-A5: Audio Detection Validation (AURAS):       ca5, 2026-10-31, 2026-11-03
    CDVF-A6: Video & CCTV Validation (VISTA) :         ca6, 2026-11-03, 2026-11-06
    CDVF-A7: Cross-Dataset & Unseen (Modes A-G):       ca7, 2026-11-06, 2026-11-08
    CDVF-A8: Calibration (ECE<=0.05) & OOD   :         ca8, 2026-11-08, 2026-11-10
    CDVF-A9: Abstention Policy & Fusion DAG  :         ca9, 2026-11-10, 2026-11-12
    CDVF-A10: Subgroup Fairness & 6 Gates   :         ca10, 2026-11-12, 2026-11-13
    CDVF-A11: Regression & 24-Item WORM Bundle:        ca11, 2026-11-13, 2026-11-14

    section CCHDF Concealment & Hidden-Data Workstream
    CCHDF-A0: Architecture, Contracts & Triage :         cch0, 2026-10-21, 2026-10-24
    CCHDF-A1: Image Steganalysis Deepening (AIF):        cch1, 2026-10-24, 2026-10-27
    CCHDF-A2: Audio Steganalysis Engine (AURAS):        cch2, 2026-10-27, 2026-10-30
    CCHDF-A3: Video Motion & GOP Stego (VISTA) :         cch3, 2026-10-30, 2026-11-02
    CCHDF-A4: Document & Unicode Forensics     :         cch4, 2026-11-02, 2026-11-04
    CCHDF-A5: Disk Image, Slack Space & ADS    :         cch5, 2026-11-04, 2026-11-07
    CCHDF-A6: Network Covert Timing Analysis   :         cch6, 2026-11-07, 2026-11-09
    CCHDF-A7: Semantic & Nomenclator Analysis  :         cch7, 2026-11-09, 2026-11-11
    CCHDF-A8: Physical Emissions Analysis (PSEA):        cch8, 2026-11-11, 2026-11-13

    section Platform Delivery
    Phase 7: Cross-Engine Legal Reporting   :         p7, 2026-11-10, 2026-11-11
    Phase 8: Web Dashboard & Workbench     :         p8, 2026-11-11, 2026-11-13
    Phase 9: Security Hardening & Air-Gap   :         p9, 2026-11-13, 2026-11-14
    Phase 10: Final Hackathon Demonstration :         p10, 2026-11-14, 2026-11-15
```

---

## 11. CDVF Master Requirement Traceability Matrix (CDVF-01 through CDVF-100)

Every Cross-Modal Deepfake Validation Framework requirement (`CDVF-01` through `CDVF-100`) is mapped to its PRD specification, TRD technical architecture section, implementing engineering phase, verification checkpoint, expected validation evidence, execution status, and technical dependencies:

| Req ID | Requirement Title | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Validation Evidence | Status | Dependencies / Blockers |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CDVF-01** | Shared Validation Architecture | PRD §13.6 | TRD §11.B.1 | **CDVF-A0** | `CDVF-CP-00-01` | Architecture boundary linting confirms single shared validation framework across engines | `PLANNED` | Phase 0 Gate |
| **CDVF-02** | Preserve Detector Ownership | PRD §13.6 | TRD §11.B.1 | **CDVF-A0** | `CDVF-CP-00-01` | Subsystem routing interfaces enforce image in AIF, audio in AURAS, video in VISTA | `PLANNED` | `CDVF-A0` |
| **CDVF-03** | CEIPL Custody Integration | PRD §13.6 | TRD §11.B.1, §11.B.15| **CDVF-A0** | `CDVF-CP-00-01` | CEIPL DAG manifest pointers assert pre-execution exhibit SHA-256 and lineage | `PLANNED` | Phase 0 Gate |
| **CDVF-04** | CMMS Metadata Ingestion | PRD §13.6 | TRD §11.B.1 | **CDVF-A0** | `CDVF-CP-00-01` | Ingests `EvidenceMetadataSnapshot` for camera, codec, and structural context | `PLANNED` | `CMMS-A0` |
| **CDVF-05** | CSTV Temporal Ingestion | PRD §13.6 | TRD §11.B.1 | **CDVF-A0** | `CDVF-CP-00-01` | Ingests `CrossSourceTimeline` and clock drift $\delta(t)$ for multi-source alignment | `PLANNED` | `CSTV-A0` |
| **CDVF-06** | UFREDF Legal Reporting | PRD §13.6 | TRD §11.B.1, §11.B.16| **CDVF-A0** | `CDVF-CP-00-01` | Emits validated multi-modal findings into structured Section 63 BSA dossier | `PLANNED` | Phase 0 Gate |
| **CDVF-07** | Standard Pydantic Contract | PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | `DetectorResultContract` schema validates 100% of simulated multi-modal outputs | `PLANNED` | `CDVF-A0` |
| **CDVF-08** | Explicit Score Semantics | PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | Typed `ScoreSemantics` enum strictly distinguishes raw logits from calibrated probabilities | `PLANNED` | `CDVF-A0` |
| **CDVF-09** | Cryptographic Model Provenance| PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | `ModelProvenance` sub-record asserts checkpoint SHA-256 and preprocessing version | `PLANNED` | `CDVF-A0` |
| **CDVF-10** | Spatial Localisation Contract | PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | `SpatialLocalisation` preserves original image pixel coordinates without downsampling distortion | `PLANNED` | `CDVF-A0` |
| **CDVF-11** | Temporal Localisation Contract| PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | `TemporalLocalisation` preserves start/end seconds, sample indices, and video PTS | `PLANNED` | `CDVF-A0` |
| **CDVF-12** | OOD & Calibration Annotations | PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | Typed `OODStatus` and `CalibrationStatus` enums recorded on every generated finding | `PLANNED` | `CDVF-A0` |
| **CDVF-13** | Activity ID & Limitation Logs | PRD §13.6 | TRD §11.B.2 | **CDVF-A1** | `CDVF-CP-01-01` | Finding retains source exhibit UUID, activity UUID, and immutable limitation list | `PLANNED` | `CDVF-A0` |
| **CDVF-14** | Centralized Model Registry | PRD §13.6 | TRD §11.B.3 | **CDVF-A1** | `CDVF-CP-01-01` | `ModelRegistryEntry` database models persist model architectures and target tasks | `PLANNED` | `CDVF-A0` |
| **CDVF-15** | Checkpoint SHA-256 Assertion | PRD §13.6 | TRD §11.B.3 | **CDVF-A1** | `CDVF-CP-01-01` | Streaming weight verifier aborts execution on single-bit corrupted checkpoint | `PLANNED` | `CDVF-A0` |
| **CDVF-16** | Model Card Documentation | PRD §13.6 | TRD §11.B.3 | **CDVF-A1** | `CDVF-CP-01-01` | Model card schema stores training datasets, licenses, tensor shapes, and limitations | `PLANNED` | `CDVF-A0` |
| **CDVF-17** | Unique Validation Identity | PRD §13.6 | TRD §11.B.3 | **CDVF-A1** | `CDVF-CP-01-01` | Weight, architecture, or threshold modification generates new versioned UUID | `PLANNED` | `CDVF-A0` |
| **CDVF-18** | 9-State Model Lifecycle | PRD §13.6 | TRD §11.B.3.1 | **CDVF-A1** | `CDVF-CP-01-01` | State machine enforces valid transitions from `REGISTERED` to `REVOKED` | `PLANNED` | `CDVF-A0` |
| **CDVF-19** | Ed25519 Promotion Signatures | PRD §13.6 | TRD §11.B.3 | **CDVF-A1** | `CDVF-CP-01-01` | Model promotion requires valid Ed25519 signature from Forensic Governance Officer | `PLANNED` | `CDVF-A0` |
| **CDVF-20** | Scoped Operating Boundaries | PRD §13.6 | TRD §11.B.3 | **CDVF-A1** | `CDVF-CP-01-01` | Out-of-scope deployment triggers `UNVALIDATED_OPERATIONAL_DOMAIN` warning | `PLANNED` | `CDVF-A0` |
| **CDVF-21** | Structured Dataset Registry | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | `DatasetRecord` database models persist dataset versions, sources, and quality tiers | `PLANNED` | `CDVF-A1` |
| **CDVF-22** | Comprehensive Dataset Cards | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Dataset card documents sample counts, original vs manipulated splits, and label formats | `PLANNED` | `CDVF-A1` |
| **CDVF-23** | Dataset Manifest Cryptography | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Manifest SHA-256 verifier confirms dataset file integrity prior to benchmark run | `PLANNED` | `CDVF-A1` |
| **CDVF-24** | Image Benchmark Support | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Ingests FaceForensics++, Celeb-DF, DFDC, DeeperForensics-1.0, and ForgeryNet | `PLANNED` | `CDVF-A1` |
| **CDVF-25** | Audio Spoofing Benchmarks | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Ingests ASVspoof 2019/2021, MLAAD, WaveFake, and In-the-Wild audio deepfakes | `PLANNED` | `CDVF-A1` |
| **CDVF-26** | Decoupled Splice Benchmarks | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Ingests purpose-built audio splice and edit localization corpora separately from spoofing | `PLANNED` | `CDVF-A1` |
| **CDVF-27** | Audiovisual Benchmark Support | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Ingests multi-modal benchmarks containing verified aligned AV ground truth | `PLANNED` | `CDVF-A1` |
| **CDVF-28** | License Compatibility Gate | PRD §13.6 | TRD §11.B.4 | **CDVF-A2** | `CDVF-CP-02-01` | Automated license checker rejects corpora incompatible with forensic law enforcement | `PLANNED` | `CDVF-A1` |
| **CDVF-29** | Group-Aware Data Splitting | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | `GroupKFold` split engine partitions media at speaker, actor, and video group levels | `PLANNED` | `CDVF-A1` |
| **CDVF-30** | Speaker-Disjoint Audio Splits | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | Speaker key partitioner guarantees zero speaker overlap ($\mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{test}} = \emptyset$) | `PLANNED` | `CDVF-A1` |
| **CDVF-31** | Subject-Disjoint Face Splits | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | Actor key partitioner guarantees zero subject overlap ($\mathcal{I}_{\text{train}} \cap \mathcal{I}_{\text{test}} = \emptyset$) | `PLANNED` | `CDVF-A1` |
| **CDVF-32** | Video-Disjoint Splits | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | Root video ID partitioner guarantees zero video overlap ($\mathcal{V}_{\text{train}} \cap \mathcal{V}_{\text{test}} = \emptyset$) | `PLANNED` | `CDVF-A1` |
| **CDVF-33** | Mathematical Leakage Audit | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | Intersection auditor terminates execution with `LEAKAGE_DETECTED` on shared keys | `PLANNED` | `CDVF-A1` |
| **CDVF-34** | 4-Way Disjoint Partitions | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | Split manager establishes completely isolated Train, Calib, Val, and Test partitions | `PLANNED` | `CDVF-A1` |
| **CDVF-35** | Generator-Disjoint Splits | PRD §13.6 | TRD §11.B.5 | **CDVF-A2** | `CDVF-CP-02-01` | Generator partitioner holds out entire synthesis algorithms (e.g. Diffusion vs GAN) | `PLANNED` | `CDVF-A1` |
| **CDVF-36** | 10 Evaluation Tracks | PRD §13.6 | TRD §11.B.5.1 | **CDVF-A2** | `CDVF-CP-02-01` | Benchmark runner executes 10 tracks (In-Domain, Cross-Dataset, Cross-Codec, etc.) | `PLANNED` | `CDVF-A1` |
| **CDVF-37** | Independent Subsystem Testing | PRD §13.6 | TRD §11.B.6 | **CDVF-A3** | `CDVF-CP-03-01` | Multi-modal runner evaluates each subsystem independently prior to cross-modal fusion | `PLANNED` | `CDVF-A2` |
| **CDVF-38** | Decoupled Image Classification| PRD §13.6 | TRD §11.B.6 | **CDVF-A4** | `CDVF-CP-04-01` | Evaluates synthetic image and face-swap classification separately from localisation | `PLANNED` | `CDVF-A3` |
| **CDVF-39** | Image Localisation Metrics | PRD §13.6 | TRD §11.B.6.1 | **CDVF-A4** | `CDVF-CP-04-01` | Reports pixel-level IoU, Dice coefficient, and Boundary F1 against ground truth | `PLANNED` | `CDVF-A3` |
| **CDVF-40** | Comprehensive Image Metrics | PRD §13.6 | TRD §11.B.6.1 | **CDVF-A4** | `CDVF-CP-04-01` | Reports Precision, Recall, F1, Specificity, Balanced Accuracy, and ROC-AUC | `PLANNED` | `CDVF-A3` |
| **CDVF-41** | Decoupled Audio Spoof/Splice | PRD §13.6 | TRD §11.B.6 | **CDVF-A5** | `CDVF-CP-05-01` | Evaluates ADDE voice cloning and ARE splice localisation as distinct tasks | `PLANNED` | `CDVF-A3` |
| **CDVF-42** | Audio Spoofing Metrics | PRD §13.6 | TRD §11.B.6.1 | **CDVF-A5** | `CDVF-CP-05-01` | Reports Equal Error Rate (EER), minimum Detection Cost Function (minDCF), and AUC | `PLANNED` | `CDVF-A3` |
| **CDVF-43** | Audio Edit Localisation Metrics| PRD §13.6 | TRD §11.B.6.1 | **CDVF-A5** | `CDVF-CP-05-01` | Reports temporal IoU, boundary start/end error (ms), and false alarms per hour | `PLANNED` | `CDVF-A3` |
| **CDVF-44** | Decoupled Video/Frame Metrics | PRD §13.6 | TRD §11.B.6 | **CDVF-A6** | `CDVF-CP-06-01` | Reports video-level ROC-AUC and frame-level AUC as independent metrics | `PLANNED` | `CDVF-A3` |
| **CDVF-45** | Correct Correlated Frame Bias | PRD §13.6 | TRD §11.B.6 | **CDVF-A6** | `CDVF-CP-06-01` | Cluster bootstrap aggregates temporally adjacent frames to prevent statistical inflation | `PLANNED` | `CDVF-A3` |
| **CDVF-46** | Individual/Joint VISTA Heads | PRD §13.6 | TRD §11.B.6 | **CDVF-A6** | `CDVF-CP-06-01` | Evaluates spatial face manipulation and temporal continuity models individually & jointly | `PLANNED` | `CDVF-A3` |
| **CDVF-47** | Video Spatio-Temporal Metrics | PRD §13.6 | TRD §11.B.6.1 | **CDVF-A6** | `CDVF-CP-06-01` | Reports face track spatial mask IoU and temporal segment tIoU with frame indices | `PLANNED` | `CDVF-A3` |
| **CDVF-48** | Cross-Dataset Transfer Testing | PRD §13.6 | TRD §11.B.7 | **CDVF-A7** | `CDVF-CP-07-01` | Mode B runner evaluates model on $\ge 2$ independent corpora not seen during training | `PLANNED` | `CDVF-A4..A6` |
| **CDVF-49** | Quantify Transfer Degradation | PRD §13.6 | TRD §11.B.7 | **CDVF-A7** | `CDVF-CP-07-01` | Calculates transfer performance drop $\Delta\operatorname{AUC}_{\text{transfer}} = \operatorname{AUC}_{\text{in}} - \operatorname{AUC}_{\text{cross}}$ | `PLANNED` | `CDVF-A7` |
| **CDVF-50** | Scope Ceiling on Transfer Drop | PRD §13.6 | TRD §11.B.7 | **CDVF-A7** | `CDVF-CP-07-01` | Transfer drop $> 15\%$ automatically restricts model operational scope | `PLANNED` | `CDVF-A7` |
| **CDVF-51** | Held-Out Generator Testing | PRD §13.6 | TRD §11.B.7 | **CDVF-A7** | `CDVF-CP-07-01` | Mode C runner tests detection against held-out synthesis foundation models | `PLANNED` | `CDVF-A7` |
| **CDVF-52** | Composite UG-Score Metric | PRD §13.6 | TRD §11.B.7 | **CDVF-A7** | `CDVF-CP-07-01` | Calculates harmonic mean Unseen-Generator Robustness Score ($\operatorname{UG-Score}$) | `PLANNED` | `CDVF-A7` |
| **CDVF-53** | Unsupported Generator Tag | PRD §13.6 | TRD §11.B.7 | **CDVF-A7** | `CDVF-CP-07-01` | Novel generator with balanced accuracy $< 50\%$ tagged `UNSUPPORTED_GENERATOR_FAMILY` | `PLANNED` | `CDVF-A7` |
| **CDVF-54** | Image Perturbation Grids | PRD §13.6 | TRD §11.B.7, §11.B.12| **CDVF-A7** | `CDVF-CP-07-01` | Evaluates image models under JPEG compression, resizing, blur, and noise | `PLANNED` | `CDVF-A7` |
| **CDVF-55** | Audio Acoustic Degradation | PRD §13.6 | TRD §11.B.7, §11.B.12| **CDVF-A7** | `CDVF-CP-07-01` | Evaluates audio models under MP3/AAC/Opus lossy codecs, resampling, and noise | `PLANNED` | `CDVF-A7` |
| **CDVF-56** | Video Transcoding Grids | PRD §13.6 | TRD §11.B.7, §11.B.12| **CDVF-A7** | `CDVF-CP-07-01` | Evaluates video models under H.264/H.265 compression, VFR jitter, and downscaling | `PLANNED` | `CDVF-A7` |
| **CDVF-57** | Cross-Modal Evidence Correlator| PRD §13.6 | TRD §11.B.8 | **CDVF-A8** | `CDVF-CP-08-01` | `CrossModalCorrelationEngine` correlates multi-modal findings across case exhibits | `PLANNED` | `CDVF-A7` |
| **CDVF-58** | Correlation Prerequisites | PRD §13.6 | TRD §11.B.8 | **CDVF-A8** | `CDVF-CP-08-01` | Asserts same case, documented relationship, and valid temporal alignment before fusion | `PLANNED` | `CDVF-A7` |
| **CDVF-59** | Prerequisite Fallback Policy | PRD §13.6 | TRD §11.B.8 | **CDVF-A8** | `CDVF-CP-08-01` | Emits `CORRELATION_NOT_ESTABLISHED` when prerequisites fail; preserves independent findings | `PLANNED` | `CDVF-A7` |
| **CDVF-60** | Scenario A: Lip-Sync Correlation| PRD §13.6 | TRD §11.B.8.1 | **CDVF-A8** | `CDVF-CP-08-01` | Correlates VISTA lip-sync metrics with AURAS speech VAD without assuming which was altered | `PLANNED` | `CDVF-A7` |
| **CDVF-61** | Scenario B: Speaker Corroboration| PRD §13.6 | TRD §11.B.8.1 | **CDVF-A8** | `CDVF-CP-08-01` | Correlates speaking faces with audio diarization; face does not imply speaker identity | `PLANNED` | `CDVF-A7` |
| **CDVF-62** | Scenario C: Image-Video Matching| PRD §13.6 | TRD §11.B.8.1 | **CDVF-A8** | `CDVF-CP-08-01` | Correlates still photo exhibits with video surveillance frames based on facial similarity | `PLANNED` | `CDVF-A7` |
| **CDVF-63** | Scenario D: AV Event Matching | PRD §13.6 | TRD §11.B.8.1 | **CDVF-A8** | `CDVF-CP-08-01` | Correlates acoustic transients (gunshots, impacts) with video luminance changes via CSTV | `PLANNED` | `CDVF-A7` |
| **CDVF-64** | Scenario E: Compound Tampering | PRD §13.6 | TRD §11.B.8.1 | **CDVF-A8** | `CDVF-CP-08-01` | Detects compound manipulation (e.g. face swap + cloned voice) as distinct findings | `PLANNED` | `CDVF-A7` |
| **CDVF-65** | Anti-Averaging DAG Invariant | PRD §13.6 | TRD §11.B.8, §11.B.9 | **CDVF-A9** | `CDVF-CP-09-01` | Prohibits scalar averaging; preserves separate modality nodes in evidence DAG | `PLANNED` | `CDVF-A8` |
| **CDVF-66** | Missing Modality Neutrality | PRD §13.6 | TRD §11.B.9 | **CDVF-A9** | `CDVF-CP-09-01` | Flags missing media tracks as `MODALITY_ABSENT` without negative detection bias | `PLANNED` | `CDVF-A8` |
| **CDVF-67** | Mandatory Confidence Calibration| PRD §13.6 | TRD §11.B.10 | **CDVF-A8** | `CDVF-CP-08-01` | Calibrates detector raw scores before presenting as probabilities in court dossiers | `PLANNED` | `CDVF-A7` |
| **CDVF-68** | Isolated Calibration Fitting | PRD §13.6 | TRD §11.B.10 | **CDVF-A8** | `CDVF-CP-08-01` | Fits Platt, temperature, and isotonic scaling strictly on isolated calibration split | `PLANNED` | `CDVF-A7` |
| **CDVF-69** | Zero Test-Set Calibration Leak | PRD §13.6 | TRD §11.B.10 | **CDVF-A8** | `CDVF-CP-08-01` | Automated audit confirms calibration parameters never fitted on final test set | `PLANNED` | `CDVF-A7` |
| **CDVF-70** | Quantify ECE across 15 Bins | PRD §13.6 | TRD §11.B.10.1 | **CDVF-A8** | `CDVF-CP-08-01` | Computes Expected Calibration Error across 15 equal-width bins, Brier score, and NLL | `PLANNED` | `CDVF-A7` |
| **CDVF-71** | ECE <= 0.05 Calibration Ceiling | PRD §13.6 | TRD §11.B.10.1 | **CDVF-A8** | `CDVF-CP-08-01` | Model must achieve $\operatorname{ECE} \le 0.05$ on calibration split to pass Gate 4 | `PLANNED` | `CDVF-A7` |
| **CDVF-72** | Visual Reliability Diagrams | PRD §13.6 | TRD §11.B.10 | **CDVF-A8** | `CDVF-CP-08-01` | Renders reliability diagram SVG/PNG plotting confidence vs empirical accuracy | `PLANNED` | `CDVF-A7` |
| **CDVF-73** | Cross-Domain Calibration Drift | PRD §13.6 | TRD §11.B.10 | **CDVF-A8** | `CDVF-CP-08-01` | Evaluates calibration stability under dataset shift; documents cross-domain miscalibration | `PLANNED` | `CDVF-A7` |
| **CDVF-74** | Uncalibrated Score Watermark | PRD §13.6 | TRD §11.B.10 | **CDVF-A8** | `CDVF-CP-08-01` | Uncalibrated models trigger mandatory watermark: `CAUTION: UNCALIBRATED DETECTOR` | `PLANNED` | `CDVF-A7` |
| **CDVF-75** | Out-of-Distribution Gating | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | `OODGatingEngine` computes distance to certified training manifold on embeddings | `PLANNED` | `CDVF-A7` |
| **CDVF-76** | Multi-Method OOD Scoring | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | Implements Mahalanobis distance, free energy, and predictive Shannon entropy | `PLANNED` | `CDVF-A7` |
| **CDVF-77** | Calibrated OOD Thresholds | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | Calibrates $\tau_{\text{OOD}}$ threshold on in-distribution vs synthetic shift validation sets | `PLANNED` | `CDVF-A7` |
| **CDVF-78** | Standardized 6 OOD States | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | Emits `IN_DISTRIBUTION`, `OOD_SUSPECTED`, `OUTSIDE_VALIDATED_SCOPE`, etc. | `PLANNED` | `CDVF-A7` |
| **CDVF-79** | OOD Non-Tampering Invariant | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | Policy linter asserts OOD finding is never cited as affirmative tampering evidence | `PLANNED` | `CDVF-A7` |
| **CDVF-80** | Mandatory OOD Abstention | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | Input exceeding $\tau_{\text{OOD}}$ triggers mandatory abstention with `OUTSIDE_VALIDATED_SCOPE` | `PLANNED` | `CDVF-A7` |
| **CDVF-81** | OOD AUROC >= 0.85 Performance | PRD §13.6 | TRD §11.B.11 | **CDVF-A8** | `CDVF-CP-08-01` | OOD evaluation must achieve AUROC $\ge 0.85$ on distribution shift evaluation sets | `PLANNED` | `CDVF-A7` |
| **CDVF-82** | Breakdown Threshold Detection | PRD §13.6 | TRD §11.B.12 | **CDVF-A10** | `CDVF-CP-10-01` | Identifies critical quality thresholds where detector accuracy collapses $< 70\%$ | `PLANNED` | `CDVF-A9` |
| **CDVF-83** | Recompression Robustness Sweeps| PRD §13.6 | TRD §11.B.12 | **CDVF-A10** | `CDVF-CP-10-01` | Quantifies image detector degradation under multi-generational lossy recompression | `PLANNED` | `CDVF-A9` |
| **CDVF-84** | Telephony Codec Robustness | PRD §13.6 | TRD §11.B.12 | **CDVF-A10** | `CDVF-CP-10-01` | Quantifies audio detector degradation under AMR-WB, G.711, and cellular transcoding | `PLANNED` | `CDVF-A9` |
| **CDVF-85** | Video Transcoding Robustness | PRD §13.6 | TRD §11.B.12 | **CDVF-A10** | `CDVF-CP-10-01` | Quantifies video detector degradation under frame-rate jitter and bit-rate drops | `PLANNED` | `CDVF-A9` |
| **CDVF-86** | Adversarial Perturbation Tests | PRD §13.6 | TRD §11.B.12 | **CDVF-A10** | `CDVF-CP-10-01` | Evaluates model vulnerability against realistic manipulation-aware perturbations | `PLANNED` | `CDVF-A9` |
| **CDVF-87** | Quality Breakdown Abstention | PRD §13.6 | TRD §11.B.12 | **CDVF-A10** | `CDVF-CP-10-01` | Media falling below certified quality floors automatically receives `INSUFFICIENT_EVIDENCE` | `PLANNED` | `CDVF-A9` |
| **CDVF-88** | Selective Prediction Framework | PRD §13.6 | TRD §11.B.13 | **CDVF-A9** | `CDVF-CP-09-01` | `SelectivePredictionEngine` allows platform to abstain when evidence is ambiguous | `PLANNED` | `CDVF-A8` |
| **CDVF-89** | 8 Formal Decision States | PRD §13.6 | TRD §11.B.12 | **CDVF-A9** | `CDVF-CP-09-01` | Enforces 8 mutually exclusive states (`SUSPICIOUS_FINDING` to `PROCESSING_INCOMPLETE`) | `PLANNED` | `CDVF-A8` |
| **CDVF-90** | Coverage-Risk Trade-Off Curve | PRD §13.6 | TRD §11.B.13 | **CDVF-A9** | `CDVF-CP-09-01` | Evaluates coverage-risk curve; asserts selective risk decreases as coverage is restricted | `PLANNED` | `CDVF-A8` |
| **CDVF-91** | Task-Specific Decision Floors | PRD §13.6 | TRD §11.B.13 | **CDVF-A9** | `CDVF-CP-09-01` | Rejects arbitrary universal 0.5 threshold; enforces model- and task-specific thresholds | `PLANNED` | `CDVF-A8` |
| **CDVF-92** | Valid Inconclusive Outcomes | PRD §13.6 | TRD §11.B.12 | **CDVF-A9** | `CDVF-CP-09-01` | Inconclusive outcomes formatted as scientifically valid, neutral legal determinations | `PLANNED` | `CDVF-A8` |
| **CDVF-93** | 100% Corruption Abstention | PRD §13.6 | TRD §11.B.12 | **CDVF-A9** | `CDVF-CP-09-01` | Abstains on 100% of inputs with extreme corruption, missing modalities, or deadlock | `PLANNED` | `CDVF-A8` |
| **CDVF-94** | Spatial Localisation Metrics | PRD §13.6 | TRD §11.B.6.1, §11.B.14| **CDVF-A4** | `CDVF-CP-04-01` | Evaluates spatial masks using IoU, Dice coefficient, and mean boundary distance | `PLANNED` | `CDVF-A3` |
| **CDVF-95** | Temporal Localisation Metrics | PRD §13.6 | TRD §11.B.6.1, §11.B.14| **CDVF-A5** | `CDVF-CP-05-01` | Evaluates temporal intervals using temporal IoU (tIoU) and boundary start/end errors | `PLANNED` | `CDVF-A3` |
| **CDVF-96** | Inter-Detector Agreement Matrix| PRD §13.6 | TRD §11.B.13 | **CDVF-A9** | `CDVF-CP-09-01` | Computes Fleiss' kappa and Cohen's kappa across paired and multi-model predictions | `PLANNED` | `CDVF-A8` |
| **CDVF-97** | 7 Conflict Taxonomy Codes | PRD §13.6 | TRD §11.B.13 | **CDVF-A9** | `CDVF-CP-09-01` | Assigns conflicts to `MODALITY_RESULT_CONFLICT`, `DETECTOR_RESULT_CONFLICT`, etc. | `PLANNED` | `CDVF-A8` |
| **CDVF-98** | Automated Regression Runner | PRD §13.6 | TRD §11.B.14 | **CDVF-A11** | `CDVF-CP-11-01` | Continuous regression runner blocks promotion if $\Delta\operatorname{AUC} < -0.01$ or $\Delta\operatorname{ECE} > +0.01$ | `PLANNED` | `CDVF-A10` |
| **CDVF-99** | RFC 8785 24-Item WORM Bundle | PRD §13.6 | TRD §11.B.15 | **CDVF-A11** | `CDVF-CP-11-01` | Serializes complete benchmark execution into 24-item canonical JSON bundle in WORM vault | `PLANNED` | `CDVF-A10` |
| **CDVF-100**| Section 65B/63 BSA Dossier | PRD §13.6 | TRD §11.B.16 | **CDVF-A11** | `CDVF-CP-11-01` | Generates structured PDF dossier with reliability diagrams, ROC curves, and examiner sign-off | `PLANNED` | `CDVF-A10` |

---

## 12. IMLF Master Requirement Traceability Matrix (IML-01 through IML-22)

The following master traceability matrix maps every canonical Image Manipulation Localisation Framework requirement (`IML-01` through `IML-22`) to its authoritative specification in `PRD.md`, its technical contract in `TRD.md`, its designated implementation phase in `PHASES.md`, its primary verification checkpoint, and the mandatory empirical evidence required for approval:

| Requirement ID | Functional Requirement Summary | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Verification Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **IML-01** | Unified Localisation Architecture & Router | PRD §14.2, §13.13 | TRD §10.11.1, §10.11.15 | **AIF-IML-00** | `AIF-IML-CP-00-01` | Architecture baseline, engine routing contracts, zero memory leaks. |
| **IML-02** | Copy-Move Forgery Localisation | PRD §14.3, §13.13 | TRD §10.11.4 | **AIF-IML-01** | `AIF-IML-CP-01-01` | SIFT/RANSAC homography, inlier count $\ge 12$, COVERAGE benchmark. |
| **IML-03** | Image Splicing & Compositing Localisation | PRD §14.3, §13.13 | TRD §10.11.5 | **AIF-IML-02** | `AIF-IML-CP-02-01` | Noise residual variance map, boundary gradient seams, Columbia dataset. |
| **IML-04** | Object Removal & Inpainting Localisation | PRD §14.3, §13.13 | TRD §10.11.6 | **AIF-IML-04** | `AIF-IML-CP-04-01` | Deep inpainting heads, spectral rolloff, DEFACTO inpainting test set. |
| **IML-05** | AI-Generated Regional Manipulation Localisation | PRD §14.3, §13.13 | TRD §10.11.6 | **AIF-IML-04** | `AIF-IML-CP-04-02` | TruFor RGB+noiseprint, unlocalised manipulation fallback. |
| **IML-06** | Face & Portrait Manipulation Localisation | PRD §14.3, §13.13 | TRD §10.11.7 | **AIF-IML-05** | `AIF-IML-CP-05-01` | RetinaFace 68 landmarks, facial perimeter seam ribbon analysis. |
| **IML-07** | Compression & Resampling Inconsistency | PRD §14.3, §13.13 | TRD §10.11.5, §10.11.6 | **AIF-IML-02** | `AIF-IML-CP-02-02` | ELA error map, DCT $8\times 8$ grid shift, CAT-Net compression stream. |
| **IML-08** | Sensor Noise & PRNU Inconsistency | PRD §14.3, §13.13 | TRD §10.11.5 | **AIF-IML-02** | `AIF-IML-CP-02-03` | Camera PRNU correlation, Peak-to-Correlation Energy $\text{PCE} < 15$. |
| **IML-09** | Multi-Scale Tiling & Inverse Mapping | PRD §14.6, §13.13 | TRD §10.11.8 | **AIF-IML-06** | `AIF-IML-CP-06-01` | $1024\text{ px}$ tiles, 25% overlap, inverse affine matrix $H^{-1}$ mapping. |
| **IML-10** | Unified Mask, Polygon & Region Contract | PRD §14.5, §13.13 | TRD §10.11.10, §12.4 | **AIF-IML-00** | `AIF-IML-CP-00-02` | Pydantic v2 schemas pass bidirectional JSON round-trip validation. |
| **IML-11** | Canonical Coordinate Normalisation | PRD §14.6, §13.13 | TRD §10.11.9 | **AIF-IML-00** | `AIF-IML-CP-00-03` | Top-left $(0,0)$, half-open intervals, normalized floats $[0, 1]$. |
| **IML-12** | Confidence, Reliability & Uncertainty | PRD §14.7, §13.13 | TRD §10.11.1, §10.11.10 | **AIF-IML-07** | `AIF-IML-CP-07-01` | Distinct probability $P$, anomaly $A$, and reliability $R$ maps. |
| **IML-13** | Multi-Detector Evidence Fusion & Conflict Handling | PRD §14.8, §13.13 | TRD §10.11.11 | **AIF-IML-07** | `AIF-IML-CP-07-02` | Pairwise IoU clustering, anti-averaging invariant, conflict logs. |
| **IML-14** | Forensic Examiner Review Workbench | PRD §14.12, §13.13 | TRD §10.11.1 | **AIF-IML-09** | `AIF-IML-CP-09-01` | Multi-layer canvas, threshold sliders, examiner disposition tags. |
| **IML-15** | Ground-Truth Dataset Management & Provenance | PRD §14.10, §13.13 | TRD §10.11.13 | **AIF-IML-08** | `AIF-IML-CP-08-01` | Zero-leakage source-scene partitioning ($\mathcal{G} \cap \mathcal{G}' = \emptyset$). |
| **IML-16** | Pixel-Level Localisation Evaluation | PRD §14.13 | TRD §10.11.12 | **AIF-IML-08** | `AIF-IML-CP-08-02` | Pixel IoU, Dice, MCC, boundary F1 with zero-denominator safety. |
| **IML-17** | Independent Image-Level Detection Evaluation | PRD §14.2, §13.13 | TRD §10.11.13 | **AIF-IML-08** | `AIF-IML-CP-08-03` | Image ROC-AUC and CDR @ 0.01 FAR evaluated independently from IoU. |
| **IML-18** | Cross-Dataset & Unseen-Manipulation Benchmarking | PRD §14.10, §13.13 | TRD §10.11.13 | **AIF-IML-08** | `AIF-IML-CP-08-04` | Cross-corpus transfer $\Delta\operatorname{IoU}$, unseen tool degradation. |
| **IML-19** | Robustness Sweeps & Repeated-Texture Controls | PRD §14.11, §13.13 | TRD §10.11.4, §10.11.14 | **AIF-IML-01** | `AIF-IML-CP-01-02` | 14-condition degradation sweep; false alarms $\le 0.05$ on textures. |
| **IML-20** | First-Class Abstention & Inconclusive Outcomes | PRD §14.9, §13.13 | TRD §10.11.1 | **AIF-IML-07** | `AIF-IML-CP-07-03` | Emits `INCONCLUSIVE_LOW_QUALITY` on SNR $< 6\text{ dB}$, size $< 256\text{ px}$. |
| **IML-21** | Evidentiary Lineage & Section 65B/63 BSA Traceability | PRD §14.4, §13.13 | TRD §10.11.1, §10.11.10 | **AIF-IML-09** | `AIF-IML-CP-09-02` | Section 63 BSA certified PDF with SHA-256 and vector overlays. |
| **IML-22** | Security Safeguards, Resource Ceilings & Reproducibility | PRD §14.14, §13.13 | TRD §10.11.15 | **AIF-IML-10** | `AIF-IML-CP-10-01` | 100 MP decompression bomb defense, 16 GB RAM ceiling, 300s timeout. |

---

## 13. CFITSA Master Requirement Traceability Matrix (CFI-01 through CFI-22)

Every CCTV Frame Integrity and Temporal Sequence Forensics requirement (`CFI-01` through `CFI-22`) is mapped to its PRD specification, TRD technical section, implementing engineering phase, verification checkpoint, expected evidence, and execution status:

| Req ID | Requirement Title | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Validation Evidence | Status | Dependencies / Blockers |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CFI-01** | Frame & Packet Identity Tracking | PRD §15.3, §14.12 | TRD §11.12.2 | **VISTA-CFI-01** | `VISTA-CFI-CP-01-01` | Unit test verifies 5 independent coordinate indices across 1,000 frames | `PLANNED` | `VISTA-CFI-00` |
| **CFI-02** | Timestamp & Timebase Inspection | PRD §15.3, §14.12 | TRD §11.12.4 | **VISTA-CFI-01** | `VISTA-CFI-CP-01-02` | Zero rounding error in rational timebase math ($t_i = PTS_i \imes TB$) | `PLANNED` | `VISTA-CFI-00` |
| **CFI-03** | Variable-Frame-Rate Cadence Analysis | PRD §15.7, §14.12 | TRD §11.12.5 | **VISTA-CFI-02** | `VISTA-CFI-CP-02-04` | Suppresses false alarms on authentic VFR streams ($z_i \le 3.5\imes MAD$) | `PLANNED` | `VISTA-CFI-01` |
| **CFI-04** | Missing-Frame Candidate Detection | PRD §15.4.1, §14.12 | TRD §11.12.6 | **VISTA-CFI-04** | `VISTA-CFI-CP-04-01` | Detects 1, 5, 30-frame deletions; differentiates Mode A–D evidence | `PLANNED` | `VISTA-CFI-02` |
| **CFI-05** | Duplicate-Frame Detection | PRD §15.4.2, §14.12 | TRD §11.12.7 | **VISTA-CFI-03** | `VISTA-CFI-CP-03-01` | BLAKE3 exact hash and pHash Hamming distance detect cloned loops | `PLANNED` | `VISTA-CFI-02` |
| **CFI-06** | Inserted-Frame Candidate Detection | PRD §15.4.3, §14.12 | TRD §11.12.8 | **VISTA-CFI-04** | `VISTA-CFI-CP-04-04` | Optical warping residual $R_i$ flags AI-interpolated and spliced frames | `PLANNED` | `VISTA-CFI-03` |
| **CFI-07** | Frozen-Sequence Detection | PRD §15.4.4, §14.12 | TRD §11.12.9 | **VISTA-CFI-03** | `VISTA-CFI-CP-03-04` | Detects freeze $\ge 1.0\text{s}$; audits audio power and OSD clock advance | `PLANNED` | `VISTA-CFI-02` |
| **CFI-08** | Reordered-Frame Candidate Detection | PRD §15.4.5, §14.12 | TRD §11.12.10 | **VISTA-CFI-05** | `VISTA-CFI-CP-05-01` | Presentation order PTS monotonicity and ByteTrack trajectory kinematics | `PLANNED` | `VISTA-CFI-04` |
| **CFI-09** | Motion-Continuity Analysis | PRD §15.7, §14.12 | TRD §11.12.11 | **VISTA-CFI-05** | `VISTA-CFI-CP-05-02` | Dense optical flow warping residual and trajectory momentum continuity | `PLANNED` | `VISTA-CFI-04` |
| **CFI-10** | Codec, GOP & Bitstream Correlation | PRD §15.8, §14.12 | TRD §11.12.12 | **VISTA-CFI-06** | `VISTA-CFI-CP-06-01` | Flags truncated GOP, non-cadence I-frames, and macroblock QP pulsing | `PLANNED` | `VISTA-CFI-05` |
| **CFI-11** | CCTV Clock & OCR Timestamp Correlation | PRD §15.9, §14.12 | TRD §11.12.13 | **VISTA-CFI-06** | `VISTA-CFI-CP-06-03` | PaddleOCR drift regression $\delta(t)$ detects $\ge 1.0\text{s}$ OSD step jumps | `PLANNED` | `VISTA-CFI-05` |
| **CFI-12** | Recorder & Export Evidence Integration | PRD §15.9, §14.12 | TRD §11.12.12 | **VISTA-CFI-06** | `VISTA-CFI-CP-06-04` | Parses companion DVR export XML/JSON logs without DVR login | `PLANNED` | `VISTA-CFI-05` |
| **CFI-13** | Cross-Camera Timeline Comparison | PRD §15.9, §14.12 | TRD §11.12.14 | **VISTA-CFI-07** | `VISTA-CFI-CP-07-02` | Aligns multi-camera feeds onto UTC; flags 15s secondary coverage gap | `PLANNED` | `VISTA-CFI-06` |
| **CFI-14** | Audio-Video Timeline Correlation | PRD §15.10, §14.12 | TRD §11.12.15 | **VISTA-CFI-07** | `VISTA-CFI-CP-07-03` | AFB audio power and AVSC SyncNet lip-sync verify freeze continuity | `PLANNED` | `VISTA-CFI-06` |
| **CFI-15** | Frame-Range Localisation & Reporting | PRD §15.6, §14.12 | TRD §11.12.16 | **VISTA-CFI-08** | `VISTA-CFI-CP-08-01` | Serializes findings into Pydantic v2 `FrameIntegrityFinding` schemas | `PLANNED` | `VISTA-CFI-07` |
| **CFI-16** | Examiner Visualisation & Review | PRD §15.11, §14.12 | TRD §11.12.18 | **VISTA-CFI-08** | `VISTA-CFI-CP-08-02` | Interactive dual timeline, cadence plot, and similarity heatmap canvas | `PLANNED` | `VISTA-CFI-07` |
| **CFI-17** | Ground-Truth Corpus & Annotation | PRD §15.12 | TRD §11.12.19 | **VISTA-CFI-09** | `VISTA-CFI-CP-09-01` | Controlled 1,000-sample corpus with bit-exact manipulation maps | `PLANNED` | `VISTA-CFI-08` |
| **CFI-18** | Event & Temporal Localisation Metrics | PRD §15.12 | TRD §11.12.20 | **VISTA-CFI-09** | `VISTA-CFI-CP-09-02` | Precision, Recall, F1 $\ge 0.90$ and $tIoU \ge 0.85$ across all categories | `PLANNED` | `VISTA-CFI-08` |
| **CFI-19** | Robustness & False-Positive Evaluation | PRD §15.12 | TRD §11.12.20 | **VISTA-CFI-09** | `VISTA-CFI-CP-09-03` | False alarm rate $\le 0.05$/hour on VFR, PTZ, and static camera controls | `PLANNED` | `VISTA-CFI-08` |
| **CFI-20** | Evidence Lineage & CEIPL Integration | PRD §15.13 | TRD §11.12.1 | **VISTA-CFI-00** | `VISTA-CFI-CP-00-04` | Pre-decode dual hash and RFC 8785 JSON manifest DAG binding | `PLANNED` | Phase 1 Gate |
| **CFI-21** | Security Safeguards & Resource Ceilings | PRD §15.13 | TRD §11.12.17 | **VISTA-CFI-00** | `VISTA-CFI-CP-01-01` | Worker memory $\le 4\text{ GB}$, ring buffer $\le 64$ frames, 10s timeout | `PLANNED` | Phase 0 Gate |
| **CFI-22** | Reproducibility & Release Validation | PRD §15.12 | TRD §11.12.20 | **VISTA-CFI-09** | `VISTA-CFI-CP-09-04` | 100% deterministic report hashes across 5 runs; air-gap verified | `PLANNED` | `VISTA-CFI-08` |


---

## 14. CMMS Master Requirement Traceability Matrix (CMMS-01 through CMMS-78)

Every Cross-Media Metadata Service requirement (`CMMS-01` through `CMMS-78`) is formally mapped to its PRD specification, TRD technical architecture section, implementing engineering phase, verification checkpoint, expected validation evidence, execution status, and technical dependencies:

| Req ID | Requirement Title | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Validation Evidence | Status | Dependencies / Blockers |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CMMS-01** | Shared Service Architecture | PRD §16.6 | TRD §16.1 | **CMMS-A0** | `CMMS-CP-00-01` | Architectural linting confirms single shared metadata pipeline across all engines | `PLANNED` | Phase 0 Gate |
| **CMMS-02** | Pluggable Parser Adapters | PRD §16.6 | TRD §16.2 | **CMMS-A1** | `CMMS-CP-01-01` | Adapter registry unit test verifies dynamic parser registration and execution | `PLANNED` | `CMMS-A0` |
| **CMMS-03** | Format & Magic Identification | PRD §16.6 | TRD §16.1, §16.13 | **CMMS-A1** | `CMMS-CP-01-01` | Magic byte sniffer correctly identifies 50 test files with mismatched extensions | `PLANNED` | `CMMS-A0` |
| **CMMS-04** | Dual-Track Raw/Normalized Store | PRD §16.6 | TRD §16.4 | **CMMS-A1** | `CMMS-CP-01-01` | Serialization test asserts raw and normalized fields preserved simultaneously | `PLANNED` | `CMMS-A0` |
| **CMMS-05** | Shared Subsystem Handoff | PRD §16.6 | TRD §16.1, §16.10 | **CMMS-A0** | `CMMS-CP-00-01` | Interface contract assertions for AIF, AURAS, VISTA, ONTF, and UFREDF | `PLANNED` | Phase 0 Gate |
| **CMMS-06** | Broad Image Format Support | PRD §16.6 | TRD §16.2, §16.5.1 | **CMMS-A2** | `CMMS-CP-02-01` | Successful extraction across JPEG, PNG, TIFF, WebP, HEIC, RAW, DNG, AVIF | `PLANNED` | `CMMS-A1` |
| **CMMS-07** | Comprehensive EXIF Extraction | PRD §16.6 | TRD §16.5.1 | **CMMS-A2** | `CMMS-CP-02-01` | Complete IFD0, ExifIFD, SubIFD extraction across 100 test camera files | `PLANNED` | `CMMS-A1` |
| **CMMS-08** | EXIF GPS Telemetry | PRD §16.6 | TRD §16.5.1, §16.5.6| **CMMS-A2** | `CMMS-CP-02-01` | Extracts Lat/Long/Alt, DOP, positioning error, and satellite timestamps | `PLANNED` | `CMMS-A1` |
| **CMMS-09** | XMP Data & History Extraction | PRD §16.6 | TRD §16.5.1 | **CMMS-A2** | `CMMS-CP-02-01` | Extracts DocumentID, InstanceID, History events, and editing software agents | `PLANNED` | `CMMS-A1` |
| **CMMS-10** | IPTC Core & Extension Parsing | PRD §16.6 | TRD §16.5.1 | **CMMS-A2** | `CMMS-CP-02-01` | Parses IPTC Application Records, captions, copyrights, and location tags | `PLANNED` | `CMMS-A1` |
| **CMMS-11** | Image Structural Forensics | PRD §16.6 | TRD §16.5.1 | **CMMS-A2** | `CMMS-CP-02-01` | Extracts JPEG DQT quantization tables, Huffman tables, and ICC color profiles | `PLANNED` | `CMMS-A1` |
| **CMMS-12** | C2PA Manifest Discovery | PRD §16.6 | TRD §16.5.1 | **CMMS-A2** | `CMMS-CP-02-01` | Detects C2PA JUMBF boxes and validates cryptographic manifest presence | `PLANNED` | `CMMS-A1` |
| **CMMS-13** | Audio Format & Stream Support | PRD §16.6 | TRD §16.5.2 | **CMMS-A3** | `CMMS-CP-03-01` | Extracts stream metadata across WAV, RF64, MP3, FLAC, AAC, OGG, Opus, AIFF | `PLANNED` | `CMMS-A1` |
| **CMMS-14** | Technical Stream Descriptors | PRD §16.6 | TRD §16.5.2 | **CMMS-A3** | `CMMS-CP-03-01` | Extracts sample rate, channels, bit depth, bitrate, and duration in float seconds | `PLANNED` | `CMMS-A1` |
| **CMMS-15** | BWF `bext` & UMID Extraction | PRD §16.6 | TRD §16.5.2 | **CMMS-A3** | `CMMS-CP-03-01` | Parses Broadcast Wave `bext` chunk, Originator, TimeReference, and UMID | `PLANNED` | `CMMS-A1` |
| **CMMS-16** | Embedded iXML / ADM Parsing | PRD §16.6 | TRD §16.5.2 | **CMMS-A3** | `CMMS-CP-03-01` | Extracts multi-track production recorder XML metadata chunks | `PLANNED` | `CMMS-A1` |
| **CMMS-17** | Compressed Audio Tags | PRD §16.6 | TRD §16.5.2 | **CMMS-A3** | `CMMS-CP-03-01` | Parses ID3v1/v2, Vorbis comments, and FLAC STREAMINFO metadata tags | `PLANNED` | `CMMS-A1` |
| **CMMS-18** | Audio Provenance Neutrality | PRD §16.6 | TRD §16.5.2 | **CMMS-A3** | `CMMS-CP-03-01` | Asserts encoder strings tagged `OPERATOR_REPORTED`; no AI inferences made | `PLANNED` | `CMMS-A1` |
| **CMMS-19** | Video Container Parsing | PRD §16.6 | TRD §16.5.3 | **CMMS-A4** | `CMMS-CP-04-01` | Parses MP4, MOV, MKV, AVI, WebM, TS containers, brands, and track layouts | `PLANNED` | `CMMS-A1` |
| **CMMS-20** | Video Elementary Stream Metrics| PRD §16.6 | TRD §16.5.3 | **CMMS-A4** | `CMMS-CP-04-01` | Extracts codec, profile, level, dimensions, pixel format, and color primaries | `PLANNED` | `CMMS-A1` |
| **CMMS-21** | Rational Timebase Representation| PRD §16.6 | TRD §16.4.2, §16.5.3| **CMMS-A4** | `CMMS-CP-04-01` | Preserves exact integer PTS and rational timebase fractions without rounding | `PLANNED` | `CMMS-A1` |
| **CMMS-22** | Demuxed Audio Track Lineage | PRD §16.6 | TRD §16.5.3 | **CMMS-A4** | `CMMS-CP-04-01` | Registers demuxed audio track metadata linked via AFB bridge in CEIPL DAG | `PLANNED` | `CMMS-A1` |
| **CMMS-23** | Variable Frame Rate Detection | PRD §16.6 | TRD §16.5.3 | **CMMS-A4** | `CMMS-CP-04-01` | Measures packet cadence variance to classify stream as CFR or VFR | `PLANNED` | `CMMS-A1` |
| **CMMS-24** | B-Frame Preservation Invariant | PRD §16.6 | TRD §16.5.3 | **CMMS-A4** | `CMMS-CP-04-01` | Preserves PTS vs DTS separation; suppresses false alarms on decode reordering | `PLANNED` | `CMMS-A1` |
| **CMMS-25** | CCTV Recorder Profile Parsing | PRD §16.6 | TRD §16.5.4 | **CMMS-A4** | `CMMS-CP-04-01` | Extracts DVR manufacturer, model, serial, and channel labels from CCTV exports | `PLANNED` | `CMMS-A1` |
| **CMMS-26** | CCTV Export Sidecar Binding | PRD §16.6 | TRD §16.5.4 | **CMMS-A4** | `CMMS-CP-04-01` | Binds companion XML/JSON sidecar metadata to primary recording exhibit | `PLANNED` | `CMMS-A1` |
| **CMMS-27** | Multi-Channel CCTV Mapping | PRD §16.6 | TRD §16.5.4 | **CMMS-A4** | `CMMS-CP-04-01` | Maps multi-channel recorder streams to discrete camera exhibits | `PLANNED` | `CMMS-A1` |
| **CMMS-28** | CCTV Timezone Configuration | PRD §16.6 | TRD §16.5.4 | **CMMS-A4** | `CMMS-CP-04-01` | Extracts recorder timezone settings and evaluates against UTC stream time | `PLANNED` | `CMMS-A1` |
| **CMMS-29** | Recorder Log Parsing | PRD §16.6 | TRD §16.5.4 | **CMMS-A4** | `CMMS-CP-04-01` | Ingests companion DVR export logs and correlates system event timestamps | `PLANNED` | `CMMS-A1` |
| **CMMS-30** | Operator Claim Separation | PRD §16.6 | TRD §16.5.4 | **CMMS-A4** | `CMMS-CP-04-01` | Classifies operator notes and interview forms strictly as `OPERATOR_REPORTED` | `PLANNED` | `CMMS-A1` |
| **CMMS-31** | Offline PCAP/PCAPNG Parsing | PRD §16.6 | TRD §16.5.5 | **CMMS-A5** | `CMMS-CP-05-01` | Parses offline PCAP/PCAPNG captures without requiring live network access | `PLANNED` | `CMMS-A1` |
| **CMMS-32** | Capture-Level Metadata | PRD §16.6 | TRD §16.5.5 | **CMMS-A5** | `CMMS-CP-05-01` | Extracts link type, snap length, timestamp resolution, and interface records | `PLANNED` | `CMMS-A1` |
| **CMMS-33** | Packet-Level Header Telemetry | PRD §16.6 | TRD §16.5.5 | **CMMS-A5** | `CMMS-CP-05-01` | Summarizes packet index, capture timestamps, frame lengths, and IP 5-tuples | `PLANNED` | `CMMS-A1` |
| **CMMS-34** | Sensitive Payload Exclusion | PRD §16.6 | TRD §16.5.5 | **CMMS-A5** | `CMMS-CP-05-01` | Verifies application layer payload bytes are omitted from general metadata | `PLANNED` | `CMMS-A1` |
| **CMMS-35** | Air-Gapped Network Invariant | PRD §16.6 | TRD §16.5.5, §16.9 | **CMMS-A5** | `CMMS-CP-05-01` | Network packet audit confirms zero outbound network sockets during execution | `PLANNED` | `CMMS-A1` |
| **CMMS-36** | Geospatial Field Extraction | PRD §16.6 | TRD §16.5.6 | **CMMS-A2** | `CMMS-CP-02-01` | Extracts GPS coordinates, altitude, direction, speed, and DOP metrics | `PLANNED` | `CMMS-A1` |
| **CMMS-37** | Lossless Coordinate Normalizer | PRD §16.6 | TRD §16.4.1, §16.5.6| **CMMS-A6** | `CMMS-CP-06-01` | Converts DMS to decimal degrees while preserving original hemisphere and text | `PLANNED` | `CMMS-A2` |
| **CMMS-38** | Geodetic Datum Preservation | PRD §16.6 | TRD §16.5.6 | **CMMS-A6** | `CMMS-CP-06-01` | Preserves source map datum (WGS-84) and positioning error metrics | `PLANNED` | `CMMS-A2` |
| **CMMS-39** | Geospatial Handoff to AIF-GEO | PRD §16.6 | TRD §16.5.6 | **CMMS-A6** | `CMMS-CP-06-01` | Validates structured geospatial metadata payload handoff to AIF-GEO engine | `PLANNED` | `CMMS-A6` |
| **CMMS-40** | Common Versioned Metadata Model| PRD §16.6 | TRD §16.3 | **CMMS-A1** | `CMMS-CP-01-01` | Validates `EvidenceMetadataSnapshot` across all 5 evidence modalities | `PLANNED` | `CMMS-A0` |
| **CMMS-41** | Field-Level Provenance Tracking| PRD §16.6 | TRD §16.3.1 | **CMMS-A1** | `CMMS-CP-01-01` | Asserts 100% of extracted fields possess complete `FieldProvenance` records | `PLANNED` | `CMMS-A0` |
| **CMMS-42** | Strongly-Typed Value Contracts | PRD §16.6 | TRD §16.3.1 | **CMMS-A1** | `CMMS-CP-01-01` | Pydantic v2 type enforcement on numeric, rational, boolean, and string fields | `PLANNED` | `CMMS-A0` |
| **CMMS-43** | Canonical Normalization Pipeline| PRD §16.6 | TRD §16.4 | **CMMS-A6** | `CMMS-CP-06-01` | Transforms raw metadata into canonical units without mutating raw fields | `PLANNED` | `CMMS-A2..A5` |
| **CMMS-44** | Explicit Transformation Rules | PRD §16.6 | TRD §16.4.1 | **CMMS-A6** | `CMMS-CP-06-01` | Every normalized field links to a registered transformation function UUID | `PLANNED` | `CMMS-A6` |
| **CMMS-45** | Missing/Conflict Status Enum | PRD §16.6 | TRD §16.3.1 | **CMMS-A1** | `CMMS-CP-01-01` | Implements `MISSING`, `CONFLICTING`, `UNVERIFIED`, `PARTIAL` status enums | `PLANNED` | `CMMS-A0` |
| **CMMS-46** | RFC 8785 JSON Canonicalization | PRD §16.6 | TRD §16.8 | **CMMS-A1** | `CMMS-CP-01-01` | Deterministic SHA-256 snapshot hashing across independent runtime platforms | `PLANNED` | `CMMS-A0` |
| **CMMS-47** | 14 Timestamp Semantics Contract | PRD §16.6 | TRD §16.4.2 | **CMMS-A6** | `CMMS-CP-06-01` | Strict classification of timestamps into 14 explicit semantic classes | `PLANNED` | `CMMS-A2..A5` |
| **CMMS-48** | Zero Silent Timezone Conversion| PRD §16.6 | TRD §16.4.1 | **CMMS-A6** | `CMMS-CP-06-01` | Guard test verifies naive timestamps are preserved as `timezone: UNKNOWN` | `PLANNED` | `CMMS-A6` |
| **CMMS-49** | Timestamp Chronology Checker | PRD §16.6 | TRD §16.6 | **CMMS-A7** | `CMMS-CP-07-01` | Detects inverted creation vs modification timestamps across evidence files | `PLANNED` | `CMMS-A6` |
| **CMMS-50** | Device Consistency Checker | PRD §16.6 | TRD §16.6 | **CMMS-A7** | `CMMS-CP-07-01` | Flags contradictions between Make, Model, Lens, and MakerNote tags | `PLANNED` | `CMMS-A6` |
| **CMMS-51** | Software & Processing History | PRD §16.6 | TRD §16.6 | **CMMS-A7** | `CMMS-CP-07-01` | Identifies editing software markers (Photoshop, Premiere, Audacity) | `PLANNED` | `CMMS-A6` |
| **CMMS-52** | Structural Integrity Checker | PRD §16.6 | TRD §16.6 | **CMMS-A7** | `CMMS-CP-07-01` | Flags truncated IFDs, duplicate blocks, and container-stream mismatches | `PLANNED` | `CMMS-A6` |
| **CMMS-53** | Cross-Evidence Correlation | PRD §16.6 | TRD §16.7 | **CMMS-A7** | `CMMS-CP-07-01` | Correlates common metadata fields across multiple exhibits in a case | `PLANNED` | `CMMS-A6` |
| **CMMS-54** | Multi-Source Candidate Timeline| PRD §16.6 | TRD §16.7 | **CMMS-A7** | `CMMS-CP-07-01` | Reconstructs multi-source timelines without premature ground-truth selection | `PLANNED` | `CMMS-A6` |
| **CMMS-55** | Time Window Containment Checker| PRD §16.6 | TRD §16.7 | **CMMS-A7** | `CMMS-CP-07-01` | Evaluates photo/audio timestamps against CCTV recording start/end windows | `PLANNED` | `CMMS-A6` |
| **CMMS-56** | Cross-Evidence Conflict Finding| PRD §16.6 | TRD §16.6.1, §16.7 | **CMMS-A7** | `CMMS-CP-07-01` | Emits `META_CROSS_EVIDENCE_CONFLICT` on contradictory multi-exhibit claims | `PLANNED` | `CMMS-A6` |
| **CMMS-57** | Non-Causality Correlation Policy| PRD §16.6 | TRD §16.7.1 | **CMMS-A7** | `CMMS-CP-07-01` | Disclaimers of non-causality verified in all generated correlation reports | `PLANNED` | `CMMS-A7` |
| **CMMS-58** | CEIPL Exhibit Hash Binding | PRD §16.6 | TRD §16.8 | **CMMS-A8** | `CMMS-CP-08-01` | Pre-extraction exhibit SHA-256 bound to metadata snapshot manifest | `PLANNED` | `CMMS-A7` |
| **CMMS-59** | Non-Destructive Raw Immutability| PRD §16.6 | TRD §16.4, §16.8 | **CMMS-A8** | `CMMS-CP-08-01` | Asserts POSIX `0400` read-only permissions on master evidence exhibits | `PLANNED` | `CMMS-A7` |
| **CMMS-60** | Versioned Metadata Snapshots | PRD §16.6 | TRD §16.8.1 | **CMMS-A8** | `CMMS-CP-08-01` | Multiple snapshots for same exhibit stored without overwriting history | `PLANNED` | `CMMS-A7` |
| **CMMS-61** | CEIPL DAG Provenance Node | PRD §16.6 | TRD §16.8 | **CMMS-A8** | `CMMS-CP-08-01` | Registers extraction activity and snapshot hash as child node in DAG | `PLANNED` | `CMMS-A7` |
| **CMMS-62** | Merkle Audit Log Registration | PRD §16.6 | TRD §16.8 | **CMMS-A8** | `CMMS-CP-08-01` | Snapshot creation event recorded in append-only CEIPL Merkle tree | `PLANNED` | `CMMS-A7` |
| **CMMS-63** | Unprivileged Parser Sandbox | PRD §16.6 | TRD §16.9 | **CMMS-A8** | `CMMS-CP-08-01` | External parsers run in isolated process namespaces with `cap_drop: ALL` | `PLANNED` | `CMMS-A7` |
| **CMMS-64** | Cgroup RAM & CPU Ceilings | PRD §16.6 | TRD §16.9 | **CMMS-A8** | `CMMS-CP-08-01` | Enforces 512MB/1GB/2GB RAM limits and 15s/30s/60s CPU timeouts | `PLANNED` | `CMMS-A7` |
| **CMMS-65** | Decompression Bomb Defense | PRD §16.6 | TRD §16.9 | **CMMS-A8** | `CMMS-CP-08-01` | Traps and terminates files declaring $> 100\text{ MP}$ or expansion $> 50:1$ | `PLANNED` | `CMMS-A7` |
| **CMMS-66** | Shell Injection Immunity | PRD §16.6 | TRD §16.9 | **CMMS-A8** | `CMMS-CP-08-01` | Static code analysis verifies 100% discrete vector execution (`shell=False`) | `PLANNED` | `CMMS-A7` |
| **CMMS-67** | Privacy Redaction for Reports | PRD §16.6 | TRD §16.9 | **CMMS-A8** | `CMMS-CP-08-01` | Authorizes redaction on exported report views without mutating master exhibits | `PLANNED` | `CMMS-A7` |
| **CMMS-68** | Standard REST API Endpoints | PRD §16.6 | TRD §16.10 | **CMMS-A8** | `CMMS-CP-08-01` | 10 REST endpoints implemented conforming to OpenAPI specification | `PLANNED` | `CMMS-A7` |
| **CMMS-69** | Celery Asynchronous Pipeline | PRD §16.6 | TRD §16.2, §16.10 | **CMMS-A8** | `CMMS-CP-08-01` | Long-running extraction tasks dispatched cleanly to Celery worker queues | `PLANNED` | `CMMS-A7` |
| **CMMS-70** | Hybrid PostgreSQL/JSONB Storage| PRD §16.6 | TRD §16.11 | **CMMS-A8** | `CMMS-CP-08-01` | B-tree + GIN indexed schema with Row-Level Security policies active | `PLANNED` | `CMMS-A7` |
| **CMMS-71** | UFREDF Section 65B/63 Dossier | PRD §16.6 | TRD §16.12 | **CMMS-A8** | `CMMS-CP-08-01` | Generates Section 65B IEA / Section 63 BSA PDF certificate annexures | `PLANNED` | `CMMS-A7` |
| **CMMS-72** | Neutral Forensic Language Rule | PRD §16.6 | TRD §16.12 | **CMMS-A8** | `CMMS-CP-08-01` | Linter asserts reports contain zero absolute claims of "authenticity" | `PLANNED` | `CMMS-A7` |
| **CMMS-73** | Multi-Modal Unit Test Suite | PRD §16.6 | TRD §16.13 | **CMMS-A9** | `CMMS-CP-09-01` | 100% test pass rate across unit test suite in `tests/cmms/unit/` | `PLANNED` | `CMMS-A8` |
| **CMMS-74** | End-to-End Subsystem Pipelines | PRD §16.6 | TRD §16.13 | **CMMS-A9** | `CMMS-CP-09-01` | E2E integration tests passing for AIF, AURAS, VISTA, ONTF, and AIF-GEO | `PLANNED` | `CMMS-A8` |
| **CMMS-75** | Adversarial & Corrupted Fixtures| PRD §16.6 | TRD §16.13 | **CMMS-A9** | `CMMS-CP-09-01` | Zero unhandled exceptions on 50 fuzzed and truncated metadata files | `PLANNED` | `CMMS-A8` |
| **CMMS-76** | Performance Latency SLAs | PRD §16.6 | TRD §16.13.1 | **CMMS-A9** | `CMMS-CP-09-01` | Benchmarks confirm image $\le 80\text{ms}$, audio $\le 120\text{ms}$, video $\le 250\text{ms}$ | `PLANNED` | `CMMS-A8` |
| **CMMS-77** | Batch Ingestion Throughput | PRD §16.6 | TRD §16.13.1 | **CMMS-A9** | `CMMS-CP-09-01` | Load test achieves $\ge 50\text{ exhibits/minute}$ batch throughput | `PLANNED` | `CMMS-A8` |
| **CMMS-78** | Ground-Truth Fixture Corpus | PRD §16.6 | TRD §16.13 | **CMMS-A9** | `CMMS-CP-09-01` | 500-fixture multi-modal corpus verified with bit-exact metadata assertions | `PLANNED` | `CMMS-A8` |

---

## 15. Dedicated Cross-Source Timestamp Verification Engineering Playbook (CSTV-A0 through CSTV-A10)

The Cross-Source Timestamp Verification (CSTV) subsystem executes across eleven disciplined, sequential engineering phases:

```mermaid
flowchart TD
    CSTV_A0["CSTV-A0: Repo Discovery & Architecture Baseline\n(Audit CMMS, VISTA, AURAS, ONTF timing)"] --> CSTV_A1["CSTV-A1: Temporal Evidence Contracts & Registry\n(17 Sources, 27 Semantics, Pydantic v2)"]
    CSTV_A1 --> CSTV_A2["CSTV-A2: Time Normalization & Timezone Framework\n(UTC Offsets, DST Fall-Back, GPS Leap Seconds)"]
    CSTV_A1 & CSTV_A2 --> CSTV_A3["CSTV-A3: Canonical Timeline & Interval Model\n(Allen's 13 Relations, Tiered Visualization)"]

    CSTV_A2 --> CSTV_A4["CSTV-A4: Clock Offset Estimation Engine\n(Pairwise Offset O_ij, Reference Hierarchy)"]
    CSTV_A4 --> CSTV_A5["CSTV-A5: Clock Drift & Reset Segmentation\n(Huber, RANSAC, Theil-Sen, PELT Change-Point)"]

    CSTV_A1 & CSTV_A3 --> CSTV_A6["CSTV-A6: Cross-Source Event Anchor Engine\n(Audio Transient, Visual Flash, Disjoint Split)"]
    CSTV_A5 & CSTV_A6 --> CSTV_A7["CSTV-A7: Cross-Media Temporal Correlation\n(Image, Audio, Video, CCTV, PCAP, GPS)"]

    CSTV_A3 & CSTV_A7 --> CSTV_A8["CSTV-A8: Uncertainty & Sequence Conflict Graph\n(Tarjan Cycle Detection, Covariance CI_95%)"]
    CSTV_A8 --> CSTV_A9["CSTV-A9: CEIPL Provenance & Legal Reporting\n(WORM 0400 Vault, Section 65B/63 BSA Dossier)"]
    CSTV_A9 --> CSTV_A10["CSTV-A10: Benchmarking & Release Readiness\n(500 Fixtures, Offset MAE <= 0.05s, Drift <= 0.5ppm)"]
```

---

### Phase CSTV-A0: Repository Discovery and Temporal Architecture Baseline
- **1. Phase Overview & Goals:** Audit existing temporal analysis capabilities across CMMS, VISTA, AURAS, AIF-GEO, and ONTF. Establish architectural boundaries ensuring CSTV operates as a shared verification service without duplicating specialist signal or bitstream decoders.
- **2. Scope & Target Components:** `src/cstv/`, `src/cmms/`, `src/vista/cadence/`, `src/auras/signal/`, `src/ontf/parser/`.
- **3. Prerequisites & Invariants:** Phase 0 standards verified; CEIPL WORM vault accessible; zero duplication of audio diarization or video demuxing.
- **4. Detailed Engineering Tasks:**
  1. Map existing timestamp parsing functions in CMMS and VISTA.
  2. Audit third-party dependencies (`zoneinfo`, `scipy.signal`, `scikit-learn`, `ruptures`) for air-gapped compatibility.
  3. Define interface contracts between CSTV and consuming forensic engines.
  4. Author architectural gap analysis report and integration blueprint.
- **5. Unit & Integration Test Specifications:**
  - `test_cstv_dependency_airgap()`: Verifies zero runtime socket queries.
  - `test_specialist_engine_delegation()`: Verifies delegation of sample math to AURAS and PTS math to VISTA.
- **6. Performance & Benchmark Targets:** Architecture audit completed with zero duplicate timestamp parsers identified.
- **7. Expected Deliverables & Artifacts:** `docs/cstv/architecture_baseline.md`, interface stubs in `src/cstv/interfaces/`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-00-01`: Existing timing capabilities across all 5 specialist subsystems fully audited and cataloged.
  - `CSTV-CP-00-02`: Python dependencies validated for air-gapped offline execution.
  - `CSTV-CP-00-03`: CEIPL WORM vault write-protection and hash binding interfaces verified.
  - `CSTV-CP-00-04`: Architectural boundary test asserts zero duplicate demuxing or signal processing code.
- **9. Acceptance Criteria:** Subsystem responsibilities strictly decoupled per TRD §17.1.
- **10. Exit Criteria:** Approval of baseline architecture by lead forensic architect.
- **11. Forensic & Legal Safeguards:** Enforces original exhibit immutability; ensures non-destructive read-only access.
- **12. Risk Mitigation & Edge Cases:** Fallback stubs for optional dependencies (`ruptures`).
- **13. Deferred Work:** Real model fitting deferred to CSTV-A5.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A1: Temporal Evidence Contracts & Source Registry
- **1. Phase Overview & Goals:** Formulate typed data contracts and the 17-category temporal source registry. Implement the 27-state timestamp semantics enumeration and PostgreSQL relational persistence schemas.
- **2. Scope & Target Components:** `src/cstv/contracts/`, `src/cstv/registry/`, `src/db/models/temporal.py`.
- **3. Prerequisites & Invariants:** CSTV-A0 completed; Pydantic v2 installed; PostgreSQL 16 database running.
- **4. Detailed Engineering Tasks:**
  1. Implement `TemporalObservation`, `TimeUncertainty`, and `EventAnchor` Pydantic v2 schemas.
  2. Implement `TimestampSemanticsEnum` (27 types) and `TemporalSourceRegistry`.
  3. Author Alembic database migration for 11 temporal relational tables.
  4. Create B-tree and JSONB indexes for case-wide timestamp range queries.
- **5. Unit & Integration Test Specifications:**
  - `test_temporal_observation_serialization()`: Validates Pydantic serialization.
  - `test_timestamp_semantics_completeness()`: Validates all 27 semantic types.
  - `test_db_temporal_tables_ddl()`: Verifies DDL execution, primary keys, and foreign key cascades.
- **6. Performance & Benchmark Targets:** Pydantic validation latency $< 0.1\text{ ms}$ per observation record.
- **7. Expected Deliverables & Artifacts:** `src/cstv/contracts/schemas.py`, `alembic/versions/*_cstv_tables.py`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-01-01`: 17-category temporal source registry operational with typed categories.
  - `CSTV-CP-01-02`: 18-attribute `TemporalObservation` schema passes strict type validation.
  - `CSTV-CP-01-03`: All 27 timestamp semantics states implemented without un-typed strings.
  - `CSTV-CP-01-04`: PostgreSQL database migration executes cleanly with composite indexes on `(case_id, normalized_utc_timestamp)`.
- **9. Acceptance Criteria:** 100% test pass rate across schema serialization and database DDL tests.
- **10. Exit Criteria:** Database migration committed and verified in test harness.
- **11. Forensic & Legal Safeguards:** Raw string preservation invariant strictly enforced in database constraints.
- **12. Risk Mitigation & Edge Cases:** Support for nanosecond strings via custom integer tick wrappers.
- **13. Deferred Work:** Normalization logic implemented in CSTV-A2.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A2: Time Normalization and Timezone Framework
- **1. Phase Overview & Goals:** Build the air-gapped time normalization engine. Handle explicit UTC offsets, IANA timezone database resolution, daylight saving transitions, and GPS-to-UTC leap-second conversions.
- **2. Scope & Target Components:** `src/cstv/normalizer/`, `src/cstv/normalizer/leap_seconds.py`.
- **3. Prerequisites & Invariants:** CSTV-A1 completed; IERS leap-second table embedded locally.
- **4. Detailed Engineering Tasks:**
  1. Implement timezone offset parser supporting `+HH:MM`, `-HH:MM`, and `Z`.
  2. Implement zero-silent-conversion guard: flag missing timezone as `UNKNOWN`.
  3. Implement DST transition handler: detect ambiguous (fall-back) and nonexistent (spring-forward) hours.
  4. Implement GPS-to-UTC conversion: $t_{\text{UTC}} = t_{\text{GPS}} - \Delta t_{\text{LS}}$ with IERS Bulletin C lookup.
- **5. Unit & Integration Test Specifications:**
  - `test_utc_offset_calculation()`: Verifies $t_{\text{UTC}} = t_{\text{local}} - \Delta_{\text{UTC}}$.
  - `test_unknown_timezone_guard()`: Asserts exception or UNKNOWN flag when offset missing.
  - `test_dst_ambiguity_branching()`: Validates dual candidate intervals during fall-back.
  - `test_gps_leap_second_conversion()`: Validates 18-second offset on modern GPS fixes.
- **6. Performance & Benchmark Targets:** Normalization throughput $\ge 5,000$ timestamps/sec.
- **7. Expected Deliverables & Artifacts:** `src/cstv/normalizer/engine.py`, `src/cstv/normalizer/leap_seconds.json`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-02-01`: Explicit offset normalization correctly computes UTC across positive and negative timezones.
  - `CSTV-CP-02-02`: Zero-silent-conversion invariant passes: unannotated timestamps strictly retain `UNKNOWN` status.
  - `CSTV-CP-02-03`: DST fall-back ambiguity correctly yields dual candidate intervals with `TIME_TIMEZONE_AMBIGUOUS`.
  - `CSTV-CP-02-04`: GPS leap-second converter accurately transforms GPS time to UTC with IERS provenance logging.
- **9. Acceptance Criteria:** Zero silent timezone conversions across 100 test cases.
- **10. Exit Criteria:** Normalization engine integrated into ingestion pipeline.
- **11. Forensic & Legal Safeguards:** Explicit labeling of all timezone assumptions in forensic findings.
- **12. Risk Mitigation & Edge Cases:** Historical leap-second table covers all epochs from 1980 to 2026.
- **13. Deferred Work:** Interval algebra integration in CSTV-A3.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A3: Temporal Timeline and Interval Model
- **1. Phase Overview & Goals:** Implement the interval-based temporal representation ($I = [t_{\min}, t_{\max}]$) and Allen's 13 interval relations. Build the multi-tiered master evidence timeline serialization engine.
- **2. Scope & Target Components:** `src/cstv/timeline/`, `src/cstv/timeline/allen_algebra.py`.
- **3. Prerequisites & Invariants:** CSTV-A2 completed; normalized UTC timestamps available.
- **4. Detailed Engineering Tasks:**
  1. Implement `TemporalInterval` class with uncertainty bounds $[t - \sigma, t + \sigma]$.
  2. Implement Allen's 13 interval relations (BEFORE, MEETS, OVERLAPS, DURING, etc.).
  3. Author timeline aggregator synthesizing 11 evidence categories for a case.
  4. Implement visual tier tagging (Raw, Normalized, Corrected, Inferred, Unverified).
- **5. Unit & Integration Test Specifications:**
  - `test_allens_thirteen_relations()`: Exhaustive unit test of all 13 qualitative relations.
  - `test_timeline_aggregation_multimodal()`: Validates chronological sorting across 11 sources.
  - `test_timeline_tier_tagging()`: Asserts correct visual tier assignment.
- **6. Performance & Benchmark Targets:** Aggregates and sorts 10,000 timeline events in $< 1.0\text{ s}$.
- **7. Expected Deliverables & Artifacts:** `src/cstv/timeline/interval.py`, `src/cstv/timeline/builder.py`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-03-01`: Interval arithmetic handles subsecond uncertainty bounds correctly.
  - `CSTV-CP-03-02`: Allen's 13 interval relations pass formal mathematical logic suite.
  - `CSTV-CP-03-03`: Timeline serialization produces structured JSON payloads with source references and uncertainty bounds.
  - `CSTV-CP-03-04`: Visual discrimination contract correctly distinguishes raw from corrected and inferred times.
- **9. Acceptance Criteria:** Master timeline API returns fully populated multi-tiered JSON within latency target.
- **10. Exit Criteria:** Timeline endpoints ready for frontend canvas consumption.
- **11. Forensic & Legal Safeguards:** Original timestamps remain visible alongside normalized/derived times.
- **12. Risk Mitigation & Edge Cases:** Graceful rendering of open-ended intervals ($t_{\max} = \infty$).
- **13. Deferred Work:** Conflict graph integration in CSTV-A8.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A4: Clock Offset Estimation Engine
- **1. Phase Overview & Goals:** Build the pairwise relative clock offset estimation engine. Implement defensible reference clock hierarchy selection and single-anchor offset calculation with uncertainty propagation.
- **2. Scope & Target Components:** `src/cstv/clocks/`, `src/cstv/clocks/offset_engine.py`.
- **3. Prerequisites & Invariants:** CSTV-A1 completed; clock IDs disambiguated.
- **4. Detailed Engineering Tasks:**
  1. Implement pairwise offset calculator: $O_{ij}(t) = C_i(t) - C_j(t)$.
  2. Implement reference clock selection hierarchy (GPS > NTP-verified > Recorder > Unverified).
  3. Enforce single-anchor gating: calculate static offset $O_i(T_1)$ while strictly prohibiting drift extrapolation.
  4. Propagate measurement uncertainty $\sigma_{O} = \sqrt{\sigma_i^2 + \sigma_j^2}$.
- **5. Unit & Integration Test Specifications:**
  - `test_pairwise_offset_calculation()`: Validates offset and uncertainty math.
  - `test_reference_clock_hierarchy()`: Asserts selection of highest-trust reference.
  - `test_single_anchor_extrapolation_guard()`: Asserts exception if drift requested on 1 anchor.
- **6. Performance & Benchmark Targets:** Computes 1,000 pairwise clock offsets in $< 50\text{ ms}$.
- **7. Expected Deliverables & Artifacts:** `src/cstv/clocks/offset.py`, `src/cstv/clocks/hierarchy.py`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-04-01`: Pairwise clock difference correctly handles positive, negative, and zero offsets.
  - `CSTV-CP-04-02`: Reference clock hierarchy automatically selects GPS/NTP over free-running quartz clocks.
  - `CSTV-CP-04-03`: Single-anchor gating invariant successfully blocks premature drift estimation.
  - `CSTV-CP-04-04`: Analytical measurement variance correctly propagates into reported offset bounds.
- **9. Acceptance Criteria:** Offset estimation MAE $\le 0.05\text{ s}$ on controlled static offset fixtures.
- **10. Exit Criteria:** Clock offset engine integrated with temporal findings emitter.
- **11. Forensic & Legal Safeguards:** Output explicitly states whether reference clock is verified or unverified.
- **12. Risk Mitigation & Edge Cases:** Fallback to relative difference when no trusted reference exists.
- **13. Deferred Work:** Multi-anchor drift modeling in CSTV-A5.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A5: Clock Drift and Reset Analysis
- **1. Phase Overview & Goals:** Build the robust linear regression engine (Huber, RANSAC, Theil-Sen) to estimate clock drift rates in parts per million. Implement PELT change-point detection to identify clock resets and fit piecewise linear segments.
- **2. Scope & Target Components:** `src/cstv/clocks/drift_engine.py`, `src/cstv/clocks/segmentation.py`.
- **3. Prerequisites & Invariants:** CSTV-A4 completed; $N \ge 3$ event anchors available.
- **4. Detailed Engineering Tasks:**
  1. Implement linear drift regression: $t_i = a_i + b_i T + \epsilon_i$, $\text{Drift}_{\text{ppm}} = (b_i - 1) \times 10^6$.
  2. Implement robust estimators: Huber loss ($\delta = 1.345\sigma$), RANSAC, and Theil-Sen median slope.
  3. Implement change-point detection via PELT on residual series to flag step jumps ($|\Delta O| > \tau_{\text{jump}}$).
  4. Enforce piecewise model fitting: prohibit single global model spanning an identified reset.
  5. Enforce temporal convex hull bounds: clamp model validity to $[T_{\min}, T_{\max}]$.
- **5. Unit & Integration Test Specifications:**
  - `test_linear_drift_ppm_calculation()`: Validates drift rate recovery on synthetic data ($34.2\text{ ppm}$).
  - `test_huber_ransac_outlier_rejection()`: Verifies immunity to gross anchor mismatches.
  - `test_pelt_clock_reset_detection()`: Validates detection of 60s step jump and segmentation.
  - `test_anti_extrapolation_guard()`: Asserts warning/error when evaluating outside $[T_{\min}, T_{\max}]$.
- **6. Performance & Benchmark Targets:** Drift estimation error $\le 0.5\text{ ppm}$; PELT segmentation in $< 200\text{ ms}$.
- **7. Expected Deliverables & Artifacts:** `src/cstv/clocks/drift.py`, `src/cstv/clocks/pelt_detector.py`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-05-01`: Robust estimators downweight anchor outliers without skewing slope parameters.
  - `CSTV-CP-05-02`: Linear drift calculation accurately reports rate in ppm and derived time $\hat{T}$.
  - `CSTV-CP-05-03`: PELT change-point algorithm reliably flags sudden clock jumps and device reboots.
  - `CSTV-CP-05-04`: Piecewise segmentation enforces non-overlapping validity bounds across resets.
- **9. Acceptance Criteria:** Drift estimation error $\le 0.5\text{ ppm}$ on 100 synthetic benchmark fixtures.
- **10. Exit Criteria:** Calibration models serializable to `ClockCalibrationModel` schema.
- **11. Forensic & Legal Safeguards:** Prohibits global extrapolation; marks derived times as model estimates.
- **12. Risk Mitigation & Edge Cases:** Fallback to Theil-Sen when anchor count $N < 10$.
- **13. Deferred Work:** Cross-source correlation in CSTV-A7.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A6: Cross-Source Event Anchors
- **1. Phase Overview & Goals:** Implement the event anchor engine. Correlate multimodal event landmarks (audio impulses, visual flashes, network packet bursts) and enforce the anti-circular calibration invariant.
- **2. Scope & Target Components:** `src/cstv/anchors/`, `src/cstv/anchors/correlator.py`.
- **3. Prerequisites & Invariants:** CSTV-A1 and CSTV-A3 completed; access to AURAS and VISTA features.
- **4. Detailed Engineering Tasks:**
  1. Implement `EventAnchorManager` managing multi-evidence landmark pairings.
  2. Implement audio transient cross-correlation via `scipy.signal.correlate`.
  3. Implement visual flash alignment via luminance peak matching.
  4. Enforce anti-circular calibration: split anchors into disjoint calibration and validation partitions.
  5. Compute anchor reliability score based on signal SNR and temporal resolution.
- **5. Unit & Integration Test Specifications:**
  - `test_audio_visual_flash_bang_alignment()`: Aligns optical flash with acoustic onset.
  - `test_anti_circular_partitioning()`: Asserts zero overlap between calibration and validation anchors.
  - `test_anchor_reliability_scoring()`: Validates multi-factor confidence heuristic.
- **6. Performance & Benchmark Targets:** Event cross-correlation completes in $< 500\text{ ms}$ for 1-hour media files.
- **7. Expected Deliverables & Artifacts:** `src/cstv/anchors/manager.py`, `src/cstv/anchors/audio_visual.py`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-06-01`: Standardized `EventAnchor` records generated with complete observation linkage.
  - `CSTV-CP-06-02`: Audio impulse cross-correlation achieves sub-10ms alignment precision.
  - `CSTV-CP-06-03`: Optical flash luminance derivative aligns visual events across camera streams.
  - `CSTV-CP-06-04`: Anti-circular calibration invariant strictly enforces disjoint calibration/validation sets.
- **9. Acceptance Criteria:** 100% of calibration anchors remain strictly separated from validation sets.
- **10. Exit Criteria:** Event anchors available for clock model fitting and validation.
- **11. Forensic & Legal Safeguards:** Examiner can review, confirm, or reject candidate automated anchors.
- **12. Risk Mitigation & Edge Cases:** Rejection of low-confidence anchors ($R_{xy} < 0.6$).
- **13. Deferred Work:** Full multi-source timeline alignment in CSTV-A7.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A7: Cross-Media Temporal Correlation
- **1. Phase Overview & Goals:** Build the multi-source cross-media correlation engine. Align image EXIF, audio streams, video/CCTV feeds, offline PCAP packet flows, GPS tracks, and system event logs onto a unified coordinate space.
- **2. Scope & Target Components:** `src/cstv/correlator/`, `src/cstv/correlator/multi_source.py`.
- **3. Prerequisites & Invariants:** CSTV-A5 and CSTV-A6 completed; specialist subsystem adapters connected.
- **4. Detailed Engineering Tasks:**
  1. Implement Image-to-Audio correlation: compare EXIF capture instant with continuous audio timeline.
  2. Implement Audio-to-Video correlation: correlate sample index ($t = t_0 + n/f_s$) with video PTS ($t = \text{PTS} \times TB$).
  3. Implement CCTV multi-camera spatial-temporal alignment across independent DVR feeds.
  4. Implement PCAP-to-Media correlation: align packet burst intervals with visible on-screen events.
  5. Implement GPS track temporal interpolation via AIF-GEO geodesic time coordinates.
  6. Enforce non-causality safeguard: prevent automated claims of physical causation in emitted findings.
- **5. Unit & Integration Test Specifications:**
  - `test_image_audio_correlation()`: Aligns photo capture with ambient audio recording.
  - `test_cctv_multicamera_alignment()`: Synchronizes municipal camera with shop DVR.
  - `test_pcap_video_burst_correlation()`: Aligns data exfiltration packet window with terminal screen.
  - `test_non_causality_disclaimer()`: Asserts inclusion of non-causality disclaimer in findings.
- **6. Performance & Benchmark Targets:** Cross-correlates 10 multi-modal exhibits in $< 2.0\text{ s}$.
- **7. Expected Deliverables & Artifacts:** `src/cstv/correlator/engine.py`, `src/cstv/correlator/adapters/`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-07-01`: Image and audio timelines cross-correlated with explicit offset and uncertainty bounds.
  - `CSTV-CP-07-02`: Multi-camera CCTV alignment achieves sub-frame temporal synchronization.
  - `CSTV-CP-07-03`: Offline PCAP packet bursts temporally correlated with CCTV terminal display changes.
  - `CSTV-CP-07-04`: Non-causality evidentiary safeguard strictly included in all emitted findings.
- **9. Acceptance Criteria:** Zero false causation claims; successful multi-source alignment across test corpus.
- **10. Exit Criteria:** Multi-source correlation results feed into conflict graph engine.
- **11. Forensic & Legal Safeguards:** Prohibits conflation of correlation with causation in courtroom reports.
- **12. Risk Mitigation & Edge Cases:** Handling sparse evidence where only 1 or 2 modalities overlap.
- **13. Deferred Work:** Conflict graph and uncertainty evaluation in CSTV-A8.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A8: Uncertainty, Conflict Analysis & Findings
- **1. Phase Overview & Goals:** Construct the Sequence Conflict Graph and execute Tarjan's SCC cycle detection to flag impossible causal loops. Build the analytical uncertainty propagation engine and emit 22 machine-readable `TIME_*` findings across 14 canonical decision states.
- **2. Scope & Target Components:** `src/cstv/conflicts/`, `src/cstv/uncertainty/`, `src/cstv/findings/`.
- **3. Prerequisites & Invariants:** CSTV-A3 and CSTV-A7 completed; regression covariance matrices available.
- **4. Detailed Engineering Tasks:**
  1. Build directed Sequence Conflict Graph $G = (V, E)$ using NetworkX.
  2. Implement Tarjan's Strongly Connected Components algorithm to detect causal cycles.
  3. Implement analytical variance propagation: compute $CI_{95\%}(\hat{T})$ using parameter covariance $(X^T X)^{-1}$.
  4. Implement 14 canonical decision states and first-class inconclusive outcome policy.
  5. Implement 22 machine-readable `TIME_*` finding codes with severity, confidence, and explanation.
- **5. Unit & Integration Test Specifications:**
  - `test_conflict_graph_cycle_detection()`: Detects impossible temporal inversion loop ($A < B < C < A$).
  - `test_uncertainty_covariance_propagation()`: Validates $CI_{95\%}$ band expansion outside convex hull.
  - `test_inconclusive_decision_policy()`: Asserts INCONCLUSIVE outcome when uncertainty exceeds threshold.
  - `test_twenty_two_finding_codes()`: Validates serialization of all 22 finding codes.
- **6. Performance & Benchmark Targets:** Cycle detection executes in $< 100\text{ ms}$ for 1,000-node graph.
- **7. Expected Deliverables & Artifacts:** `src/cstv/conflicts/graph.py`, `src/cstv/uncertainty/propagator.py`, `src/cstv/findings/catalog.py`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-08-01`: Sequence conflict graph correctly constructs directed edges and detects causal cycles.
  - `CSTV-CP-08-02`: Uncertainty engine correctly propagates parameter covariance into 95% confidence bands.
  - `CSTV-CP-08-03`: 14 canonical decision states prevent forced binary verdicts on uncertain exhibits.
  - `CSTV-CP-08-04`: 22 machine-readable finding codes (`TIME_*`) serialize with complete evidence lineage.
- **9. Acceptance Criteria:** Zero unhandled cycles; 100% compliance with inconclusive outcome policy.
- **10. Exit Criteria:** Findings and conflict graphs ready for CEIPL and UFREDF packaging.
- **11. Forensic & Legal Safeguards:** Transparent presentation of conflicting evidence and residual uncertainty.
- **12. Risk Mitigation & Edge Cases:** Graceful degradation on disconnected graph components.
- **13. Deferred Work:** Legal reporting integration in CSTV-A9.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A9: CEIPL and UFREDF Integration
- **1. Phase Overview & Goals:** Integrate CSTV with the CEIPL cryptographic provenance layer and UFREDF legal reporting framework. Register derived clock models and corrected timeline snapshots in the WORM vault and generate Section 65B IEA / Section 63 BSA certified dossiers.
- **2. Scope & Target Components:** `src/cstv/ceipl_bridge.py`, `src/cstv/reporting/`, `src/ufredf/temporal/`.
- **3. Prerequisites & Invariants:** CSTV-A8 completed; CEIPL client and UFREDF report generator operational.
- **4. Detailed Engineering Tasks:**
  1. Author CEIPL adapter registering `ClockCalibrationModel` and `ReconstructedTimeline` in Merkle DAG.
  2. Implement POSIX `0400` read-only locking for exported timeline JSON snapshots.
  3. Author UFREDF Section 65B/63 BSA certified PDF report template for temporal authenticity.
  4. Implement tamper-evident audit logging for manual examiner anchor edits and model approvals.
- **5. Unit & Integration Test Specifications:**
  - `test_ceipl_merkle_dag_registration()`: Verifies parent-child hash linkage in DAG.
  - `test_worm_vault_snapshot_locking()`: Asserts POSIX 0400 permissions on exported timeline files.
  - `test_ufredf_section65b_pdf_generation()`: Validates structured PDF export containing hash manifests, clock models, and examiner sign-off.
  - `test_examiner_override_audit_trail()`: Asserts append-only audit record on examiner parameter modification.
- **6. Performance & Benchmark Targets:** PDF dossier compilation in $< 3.0\text{ s}$ for 50-page evidence annexure.
- **7. Expected Deliverables & Artifacts:** `src/cstv/ceipl_bridge.py`, `src/ufredf/templates/temporal_dossier.html`.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-09-01`: Derived clock models and timeline snapshots registered as immutable nodes in CEIPL DAG.
  - `CSTV-CP-09-02`: Exported timeline JSON artifacts locked with POSIX 0400 read-only permissions in WORM vault.
  - `CSTV-CP-09-03`: Automated Section 65B IEA / Section 63 BSA certified PDF dossier generated with Ed25519 signatures.
  - `CSTV-CP-09-04`: Tamper-evident audit logging records all manual examiner interventions with cryptographic hashes.
- **9. Acceptance Criteria:** Certified PDF report passes simulated courtroom evidentiary cross-examination audit.
- **10. Exit Criteria:** Complete legal reporting pipeline operational.
- **11. Forensic & Legal Safeguards:** Section 65B/63 BSA certificate binds to software commit hash and exhibit digests.
- **12. Risk Mitigation & Edge Cases:** Fallback text-only summary if PDF rendering engine encounters font errors.
- **13. Deferred Work:** Final benchmark and release gates in CSTV-A10.
- **14. Status:** `PLANNED`

---

### Phase CSTV-A10: Benchmarking and Release Readiness
- **1. Phase Overview & Goals:** Execute end-to-end benchmark validation across a 500-fixture synthetic and real-world ground-truth test corpus. Validate numerical precision, false-positive suppression, and release gates.
- **2. Scope & Target Components:** `tests/cstv/benchmarks/`, `scripts/benchmark_cstv.py`.
- **3. Prerequisites & Invariants:** CSTV-A0 through CSTV-A9 completed; benchmark corpus assembled.
- **4. Detailed Engineering Tasks:**
  1. Construct 500 controlled ground-truth fixtures covering offsets, linear drift, step jumps, and DST.
  2. Execute automated regression benchmark evaluating MAE, drift error (ppm), and false alarm rates.
  3. Validate negative controls: verify zero false tampering findings on authentic VFR/DST files.
  4. Perform 5-run bit-exact deterministic repeatability test.
  5. Compile final release evaluation dossier.
- **5. Unit & Integration Test Specifications:**
  - `test_benchmark_offset_accuracy()`: Asserts MAE $\le 0.05\text{ s}$ across benchmark corpus.
  - `test_benchmark_drift_accuracy()`: Asserts drift error $\le 0.5\text{ ppm}$ over $\ge 1\text{ hour}$ fixtures.
  - `test_negative_controls_false_alarms()`: Asserts 0 false tampering alerts on authentic controls.
  - `test_deterministic_reproducibility()`: Asserts 100% bit-exact parameter matching across 5 identical runs.
- **6. Performance & Benchmark Targets:** 100% release gate pass rate; offset MAE $\le 0.05\text{ s}$; drift error $\le 0.5\text{ ppm}$.
- **7. Expected Deliverables & Artifacts:** `reports/cstv_benchmark_release_dossier.pdf`, benchmark test suite.
- **8. Verifiable Checkpoints:**
  - `CSTV-CP-10-01`: 500-fixture synthetic and real-world ground-truth corpus fully validated.
  - `CSTV-CP-10-02`: Benchmark confirms offset MAE $\le 0.05\text{ s}$ and drift estimation error $\le 0.5\text{ ppm}$.
  - `CSTV-CP-10-03`: False-positive suppression verified: zero false tampering alerts on authentic VFR/DST controls.
  - `CSTV-CP-10-04`: 5-run repeatability test confirms 100% bit-exact parameter reproducibility under identical inputs.
- **9. Acceptance Criteria:** All 44 checkpoints across CSTV-A0 through CSTV-A10 fully satisfied.
- **10. Exit Criteria:** CSTV capability officially approved and signed off for PS-05 release.
- **11. Forensic & Legal Safeguards:** Complete benchmark reproducibility dossier archived in WORM vault.
- **12. Risk Mitigation & Edge Cases:** Continuous regression testing integrated into CI/CD pipeline.
- **13. Deferred Work:** Post-hackathon hardware GPS receiver calibration adapters.
- **14. Status:** `PLANNED`

---

## 16. CSTV Master Requirement Traceability Matrix (CSTV-01 through CSTV-84)

Every Cross-Source Timestamp Verification requirement (`CSTV-01` through `CSTV-84`) is mapped to its PRD specification, TRD technical section, implementing engineering phase, verification checkpoint, expected evidence, and execution status:

| Req ID | Requirement Title | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Validation Evidence | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CSTV-01** | Platform-Wide Shared Architecture Integration | PRD §17.5 | TRD §17.1 | **CSTV-A0** | `CSTV-CP-00-01` | Architecture audit confirms shared service design | `PLANNED` |
| **CSTV-02** | Non-Destructive Temporal Analysis Invariant | PRD §17.5, §16.11 | TRD §15.6, §17.1 | **CSTV-A0** | `CSTV-CP-00-03` | Bitstream hash invariance check passes | `PLANNED` |
| **CSTV-03** | Modality Specialist Timing Delegation | PRD §17.5 | TRD §17.1 | **CSTV-A0** | `CSTV-CP-00-04` | Zero duplicate signal/video decoder logic | `PLANNED` |
| **CSTV-04** | Cryptographic Lineage & DAG Provenance Binding | PRD §17.5, §16.11 | TRD §15.6, §17.1 | **CSTV-A0** | `CSTV-CP-00-03` | Merkle DAG node parent hash assertion test | `PLANNED` |
| **CSTV-05** | Air-Gapped Operation & External Time Safeguards | PRD §17.5, §16.9 | TRD §15.6, §17.7 | **CSTV-A0** | `CSTV-CP-00-02` | Zero external network calls in sandbox audit | `PLANNED` |
| **CSTV-06** | Seventeen-Category Temporal Source Registry | PRD §17.4.1, §16.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-01` | Registry contract validation across 17 sources | `PLANNED` |
| **CSTV-07** | Eighteen-Field Timestamp Observation Schema | PRD §17.4.1, §16.5 | TRD §12.8, §17.2 | **CSTV-A1** | `CSTV-CP-01-02` | Pydantic v2 `TemporalObservation` test suite | `PLANNED` |
| **CSTV-08** | Canonical Timestamp Data Representation | PRD §17.5 | TRD §12.8, §17.2 | **CSTV-A1** | `CSTV-CP-01-02` | JSON schema validation against canonical format | `PLANNED` |
| **CSTV-09** | Exact Integer & Rational Precision Preservation | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-02` | Numerical benchmark: zero float rounding drift | `PLANNED` |
| **CSTV-10** | Multi-Evidence Case Scoping & Exhibit Isolation | PRD §17.5 | TRD §17.10 | **CSTV-A1** | `CSTV-CP-01-04` | PostgreSQL multi-tenant isolation unit test | `PLANNED` |
| **CSTV-11** | Physical Clock Identity Disambiguation | PRD §17.5 | TRD §17.2, §17.10 | **CSTV-A1** | `CSTV-CP-01-01` | Disambiguates recorder RTC vs camera clock | `PLANNED` |
| **CSTV-12** | Source Trust & Provenance Classification | PRD §17.5 | TRD §17.2, §17.7 | **CSTV-A1** | `CSTV-CP-01-01` | Classifies HARDWARE vs EXIF vs USER trust | `PLANNED` |
| **CSTV-13** | 27-State Timestamp Semantics Taxonomy | PRD §17.4.2, §16.5 | TRD §12.8, §17.2 | **CSTV-A1** | `CSTV-CP-01-03` | `TimestampSemanticsEnum` completeness tests | `PLANNED` |
| **CSTV-14** | Semantic Contradiction & Anomaly Detection | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-03` | Flags modification date preceding creation | `PLANNED` |
| **CSTV-15** | Container vs Stream Presentation Time Disambiguation | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-03` | Differentiates MP4 `mvhd` date from PTS start | `PLANNED` |
| **CSTV-16** | CCTV OSD Overlay vs System Clock Disambiguation | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-03` | Differentiates OCR clock text from DVR log | `PLANNED` |
| **CSTV-17** | Audio Sample-Index Continuous Time Mapping | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-02` | Sample math verification ($t = t_0 + n/f_s$) | `PLANNED` |
| **CSTV-18** | Video Frame PTS Rational Timebase Conversion | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-02` | Rational tick conversion ($t = \text{PTS} \times TB$) | `PLANNED` |
| **CSTV-19** | Offline PCAP Packet Timestamp Ingestion | PRD §17.5 | TRD §17.2 | **CSTV-A1** | `CSTV-CP-01-02` | Nanosecond precision packet capture test | `PLANNED` |
| **CSTV-20** | Timezone Offset Normalization & IANA Tracking | PRD §17.5 | TRD §17.3 | **CSTV-A2** | `CSTV-CP-02-01` | Validates $t_{\text{UTC}} = t_{\text{local}} - \Delta_{\text{UTC}}$ | `PLANNED` |
| **CSTV-21** | Prohibition of Silent Local Machine Timezone Inference | PRD §17.5, §16.10 | TRD §15.6, §17.3 | **CSTV-A2** | `CSTV-CP-02-02` | Asserts UNKNOWN flag on naive timestamps | `PLANNED` |
| **CSTV-22** | Daylight Saving Time (DST) Transition Disambiguation | PRD §17.5 | TRD §17.3 | **CSTV-A2** | `CSTV-CP-02-03` | Dual candidate intervals on fall-back transition | `PLANNED` |
| **CSTV-23** | Multi-Hypothesis Timezone Ambiguity Representation | PRD §17.5 | TRD §17.3 | **CSTV-A2** | `CSTV-CP-02-03` | Serializes candidate UTC interval branches | `PLANNED` |
| **CSTV-24** | GPS Time to UTC Leap-Second Conversion | PRD §17.5 | TRD §17.3 | **CSTV-A2** | `CSTV-CP-02-04` | 18-second leap-second offset conversion test | `PLANNED` |
| **CSTV-25** | Leap-Second Lineage & Provenance Tracking | PRD §17.5 | TRD §17.3 | **CSTV-A2** | `CSTV-CP-02-04` | Logs IERS Bulletin C version in observation | `PLANNED` |
| **CSTV-26** | Pairwise Relative Clock Offset Estimation | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A4** | `CSTV-CP-04-01` | Calculates $O_{ij}(t) = C_i(t) - C_j(t)$ | `PLANNED` |
| **CSTV-27** | Reference Clock Selection & Hierarchy Governance | PRD §17.5 | TRD §17.4 | **CSTV-A4** | `CSTV-CP-04-02` | Enforces GPS > NTP > Recorder trust priority | `PLANNED` |
| **CSTV-28** | Linear Clock Drift Modeling ($t_i = a + b T + \epsilon$) | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-02` | Accurately recovers slope and drift in ppm | `PLANNED` |
| **CSTV-29** | Ordinary Least Squares (OLS) Linear Regression | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-01` | SciPy regression benchmark on clean anchors | `PLANNED` |
| **CSTV-30** | Weighted Least Squares (WLS) Anchor Variance Weighting | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-01` | Weights regression by inverse anchor variance | `PLANNED` |
| **CSTV-31** | Huber Loss Robust Regression Engine | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-01` | Downweights moderate anchor residual outliers | `PLANNED` |
| **CSTV-32** | RANSAC Outlier Rejection Regression | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-01` | Rejects gross anchor mismatches ($\ge 2\text{s}$) | `PLANNED` |
| **CSTV-33** | Theil-Sen Median-Based Non-Parametric Slope | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-01` | 29.3% breakdown point on noisy anchor sets | `PLANNED` |
| **CSTV-34** | Minimum Anchor Threshold Enforcement ($N \ge 3$) | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-02` | Blocks unvalidated drift estimation on $N < 3$ | `PLANNED` |
| **CSTV-35** | Anti-Extrapolation Boundary Gating | PRD §17.5, §16.6 | TRD §15.6, §17.4 | **CSTV-A5** | `CSTV-CP-05-04` | Restricts model validity to $[T_{\min}, T_{\max}]$ | `PLANNED` |
| **CSTV-36** | Clock Reset & Discontinuity Step Detection | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-03` | Flags sudden clock step jumps ($|\Delta O| > \tau$) | `PLANNED` |
| **CSTV-37** | Non-Linear & Thermal Clock Drift Modeling | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-03` | Evaluates non-linear residual trends | `PLANNED` |
| **CSTV-38** | Piecewise Linear Clock Segmentation Engine | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-04` | Fits separate pre-reset/post-reset models | `PLANNED` |
| **CSTV-39** | Change-Point Detection via PELT Algorithm | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-03` | Optimal change-point segmentation in $O(N)$ | `PLANNED` |
| **CSTV-40** | Segment-Specific Validity Bounds Enforcement | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-04` | Clamps segment evaluation to $[t_{\text{start}}, t_{\text{end}}]$ | `PLANNED` |
| **CSTV-41** | Prohibition of Global Model Spanning Resets | PRD §17.5, §16.6 | TRD §15.6, §17.4 | **CSTV-A5** | `CSTV-CP-05-04` | Invariant check blocks single continuous model | `PLANNED` |
| **CSTV-42** | Derived Segmented Time Mapping Engine | PRD §17.5, §16.6 | TRD §17.4 | **CSTV-A5** | `CSTV-CP-05-04` | Computes $\hat{T}$ across segmented timelines | `PLANNED` |
| **CSTV-43** | Multi-Source Case Timeline Aggregation | PRD §17.5 | TRD §17.9 | **CSTV-A3** | `CSTV-CP-03-03` | Aggregates 11 evidence categories into one view | `PLANNED` |
| **CSTV-44** | Image and Audio Cross-Modal Correlation | PRD §17.3.2, §16.5 | TRD §17.5 | **CSTV-A7** | `CSTV-CP-07-01` | Aligns EXIF capture instant with audio timeline | `PLANNED` |
| **CSTV-45** | Audio and Video Cross-Stream Synchronization | PRD §17.5 | TRD §17.5 | **CSTV-A7** | `CSTV-CP-07-01` | Aligns audio sample time with video PTS | `PLANNED` |
| **CSTV-46** | CCTV Multi-Camera Spatial-Temporal Alignment | PRD §17.3.2, §16.5 | TRD §17.5 | **CSTV-A7** | `CSTV-CP-07-02` | Synchronizes shop DVR with municipal camera | `PLANNED` |
| **CSTV-47** | Offline PCAP & CCTV Video Timeline Correlation | PRD §17.3.2, §16.5 | TRD §17.5 | **CSTV-A7** | `CSTV-CP-07-03` | Aligns network traffic burst with CCTV screen | `PLANNED` |
| **CSTV-48** | GPS Track & Media Capture Temporal Interpolation | PRD §17.5 | TRD §17.5 | **CSTV-A7** | `CSTV-CP-07-04` | Geodesic coordinate interpolation at photo time | `PLANNED` |
| **CSTV-49** | Device & Recorder Event Log Alignment | PRD §17.5 | TRD §17.5 | **CSTV-A7** | `CSTV-CP-07-01` | Aligns power-cycle syslog with video reboot | `PLANNED` |
| **CSTV-50** | Cross-Evidence Non-Causality Evidentiary Safeguard | PRD §17.5, §16.10 | TRD §15.6, §17.5 | **CSTV-A7** | `CSTV-CP-07-04` | Non-causality statement in all finding texts | `PLANNED` |
| **CSTV-51** | Standardized Event Anchor Data Contract | PRD §17.5, §16.7 | TRD §12.8, §17.5 | **CSTV-A6** | `CSTV-CP-06-01` | `EventAnchor` Pydantic v2 schema test suite | `PLANNED` |
| **CSTV-52** | Acoustic Impulse Cross-Correlation Alignment | PRD §17.5, §16.7 | TRD §17.5 | **CSTV-A6** | `CSTV-CP-06-02` | Cross-correlation aligns gunshot transients | `PLANNED` |
| **CSTV-53** | Audio-Visual Flash & Acoustic Onset Alignment | PRD §17.5, §16.7 | TRD §17.5 | **CSTV-A6** | `CSTV-CP-06-03` | Luminance derivative aligns with audio peak | `PLANNED` |
| **CSTV-54** | Visual Common-Event Tracking & Feature Matching | PRD §17.5, §16.7 | TRD §17.5 | **CSTV-A6** | `CSTV-CP-06-03` | Matches pedestrian step landmark across feeds | `PLANNED` |
| **CSTV-55** | Anti-Circular Calibration Invariant Enforcement | PRD §17.5, §16.7 | TRD §15.6, §17.5 | **CSTV-A6** | `CSTV-CP-06-04` | Disjoint sets: zero calibration/validation overlap | `PLANNED` |
| **CSTV-56** | Multi-Factor Anchor Reliability Scoring | PRD §17.5, §16.7 | TRD §17.5 | **CSTV-A6** | `CSTV-CP-06-04` | Computes confidence $\in [0.0, 1.0]$ with SNR | `PLANNED` |
| **CSTV-57** | Interval-Based Temporal Representation ($I = [t_{\min}, t_{\max}]$) | PRD §17.5, §16.8 | TRD §17.6 | **CSTV-A3** | `CSTV-CP-03-01` | Interval arithmetic accommodates measurement $\sigma$ | `PLANNED` |
| **CSTV-58** | Allen's Thirteen Interval Relations Implementation | PRD §17.5, §16.8 | TRD §17.6 | **CSTV-A3** | `CSTV-CP-03-02` | Logic suite tests all 13 qualitative relations | `PLANNED` |
| **CSTV-59** | Temporal Ordering & Monotonicity Verification | PRD §17.5, §16.8 | TRD §17.6 | **CSTV-A3** | `CSTV-CP-03-02` | Flags causal inversions and non-monotonic steps | `PLANNED` |
| **CSTV-60** | Sequence Conflict Graph Construction | PRD §17.5, §16.8 | TRD §17.6 | **CSTV-A8** | `CSTV-CP-08-01` | Builds directed evidence graph with typed edges | `PLANNED` |
| **CSTV-61** | Conflict Graph Cycle Detection (Tarjan's SCC) | PRD §17.5, §16.8 | TRD §17.6 | **CSTV-A8** | `CSTV-CP-08-01` | Tarjan's algorithm flags impossible causal loops | `PLANNED` |
| **CSTV-62** | Explainable Temporal Conflict Generation | PRD §17.5 | TRD §17.6 | **CSTV-A8** | `CSTV-CP-08-01` | Generates drift/timezone conflict hypotheses | `PLANNED` |
| **CSTV-63** | Measurement Uncertainty Propagation Engine | PRD §17.5, §16.10 | TRD §17.8 | **CSTV-A8** | `CSTV-CP-08-02` | Calculates $\sigma_{\text{diff}} = \sqrt{\sigma_1^2 + \sigma_2^2}$ | `PLANNED` |
| **CSTV-64** | Clock Model Parameter Covariance & Confidence Bands | PRD §17.5 | TRD §17.8 | **CSTV-A8** | `CSTV-CP-08-02` | Computes $CI_{95\%}(\hat{T})$ using $(X^T X)^{-1}$ | `PLANNED` |
| **CSTV-65** | Decoupled Multi-Dimensional Forensic Verdicts | PRD §17.5, §16.10 | TRD §17.8 | **CSTV-A8** | `CSTV-CP-08-03` | Separates consistency, trust, and authenticity | `PLANNED` |
| **CSTV-66** | Fourteen Canonical Decision States Taxonomy | PRD §17.5, §16.10 | TRD §12.8, §17.8 | **CSTV-A8** | `CSTV-CP-08-03` | Maps findings to 14 canonical states | `PLANNED` |
| **CSTV-67** | First-Class Inconclusive Outcome Policy | PRD §17.5, §16.10 | TRD §17.8 | **CSTV-A8** | `CSTV-CP-08-03` | Abstention permitted on high uncertainty | `PLANNED` |
| **CSTV-68** | Twenty-Two Machine-Readable Finding Codes (`TIME_*`) | PRD §17.5 | TRD §17.8 | **CSTV-A8** | `CSTV-CP-08-04` | Serializes 22 typed finding records with details | `PLANNED` |
| **CSTV-69** | Case-Wide Interactive Master Evidence Timeline | PRD §17.5 | TRD §17.9 | **CSTV-A3** | `CSTV-CP-03-03` | Serializes complete case chronological payload | `PLANNED` |
| **CSTV-70** | Multi-Tiered Timeline Visual Discrimination | PRD §17.5 | TRD §17.9 | **CSTV-A3** | `CSTV-CP-03-04` | Visually discriminates Raw vs Corrected vs Inferred | `PLANNED` |
| **CSTV-71** | Timeline Multi-Attribute Filtering & Faceting | PRD §17.5 | TRD §17.9 | **CSTV-A3** | `CSTV-CP-03-03` | Filters by evidence ID, clock, and modality | `PLANNED` |
| **CSTV-72** | Interactive Dual-Timeline Comparison Canvas | PRD §17.5 | TRD §17.9 | **CSTV-A3** | `CSTV-CP-03-04` | Parallel canvas rendering reference vs observed | `PLANNED` |
| **CSTV-73** | CEIPL Cryptographic Evidence Lineage Integration | PRD §17.5, §16.11 | TRD §15.6, §17.1 | **CSTV-A9** | `CSTV-CP-09-01` | Merkle DAG registers all models and findings | `PLANNED` |
| **CSTV-74** | Derived WORM Artifact Registration | PRD §17.5, §16.11 | TRD §15.6, §17.1 | **CSTV-A9** | `CSTV-CP-09-02` | Vault POSIX 0400 write-protection verified | `PLANNED` |
| **CSTV-75** | Immutable Original Timestamp Preservation | PRD §17.5, §16.11 | TRD §15.6, §17.1 | **CSTV-A9** | `CSTV-CP-09-01` | Asserts original metadata remains unaltered | `PLANNED` |
| **CSTV-76** | Section 63 BSA Legal Dossier Export | PRD §17.5, §17.11 | TRD §15.6, §17.9 | **CSTV-A9** | `CSTV-CP-09-03` | Generates structured PDF report with hashes | `PLANNED` |
| **CSTV-77** | Multi-Tenant Case Scoping & RBAC Access Control | PRD §17.5, §16.11 | TRD §17.10 | **CSTV-A9** | `CSTV-CP-09-04` | RBAC test verifies zero inter-case data leaks | `PLANNED` |
| **CSTV-78** | Tamper-Evident Audit Logging for Examiner Overrides | PRD §17.5, §16.11 | TRD §15.6, §17.10 | **CSTV-A9** | `CSTV-CP-09-04` | Immutable log records examiner manual edits | `PLANNED` |
| **CSTV-79** | High-Throughput Normalization & Latency Performance | PRD §17.5, §16.9 | TRD §17.3, §17.9 | **CSTV-A10** | `CSTV-CP-10-02` | $\ge 5,000$ timestamps/sec; timeline $< 1.5\text{s}$ | `PLANNED` |
| **CSTV-80** | Scalable Relational Database Persistence (PostgreSQL) | PRD §17.5 | TRD §17.10 | **CSTV-A1** | `CSTV-CP-01-04` | Index performance verified on 100k rows | `PLANNED` |
| **CSTV-81** | Asynchronous Celery Worker Task Orchestration | PRD §17.5 | TRD §17.11 | **CSTV-A1** | `CSTV-CP-01-04` | Async task execution and cgroup limits pass | `PLANNED` |
| **CSTV-82** | Controlled Synthetic & Ground-Truth Test Benchmarks | PRD §17.5 | TRD §17.13 | **CSTV-A10** | `CSTV-CP-10-01` | 500-fixture validation suite executes cleanly | `PLANNED` |
| **CSTV-83** | False-Positive Suppression on Legitimate Media | PRD §17.5, §16.10 | TRD §17.13 | **CSTV-A10** | `CSTV-CP-10-03` | Zero false tampering findings on authentic controls | `PLANNED` |
| **CSTV-84** | Deterministic Repeatability & Release Validation | PRD §17.5 | TRD §17.13 | **CSTV-A10** | `CSTV-CP-10-04` | 5-run bit-exact parameter hash consistency | `PLANNED` |

---

## 17. Dedicated Audio Edit and Splice Localisation Engineering Playbook (AURAS-AESL-00 through AURAS-AESL-10)

The Audio Edit and Splice Localisation (AESL) capability embedded within ARE executes across eleven disciplined, sequential engineering phases:

```mermaid
flowchart TD
    AESL_00["AURAS-AESL-00: Discovery & ARE Baseline\n(Audit ARE signal stack, define AESL boundaries)"] --> AESL_01["AURAS-AESL-01: Evidence & Sample-Index Contracts\n(Artifact A/B, exact n/fs mapping, Pydantic v2)"]
    AESL_01 --> AESL_02["AURAS-AESL-02: Multi-Resolution Signal Analysis\n(Waveform RMS, STFT Flux, Stereo Coherence)"]
    AESL_02 --> AESL_03["AURAS-AESL-03: Noise Floor & Acoustic Environment\n(Minimum Statistics, RIR, RT60, DRR Shifts)"]
    AESL_02 --> AESL_04["AURAS-AESL-04: Compression & Codec Forensics\n(MP3/AAC MDCT scalefactors, double-compression)"]
    AESL_02 --> AESL_05["AURAS-AESL-05: Copy-Move & Repeated-Segment Engine\n(Acoustic Fingerprints, DTW Syllable Matching)"]

    AESL_02 & AESL_03 & AESL_04 & AESL_05 --> AESL_06["AURAS-AESL-06: Statistical Boundary Detection\n(PELT Change-Point Search, Multi-Branch Stacking)"]
    AESL_01 & AESL_06 --> AESL_07["AURAS-AESL-07: Learned Temporal Localisation\n(TCN / CRNN Suspicion Curves, ASLNet Evaluation)"]

    AESL_06 & AESL_07 --> AESL_08["AURAS-AESL-08: Boundary Refinement & Branch Fusion\n(Zero-crossing sample snap, Hysteresis, 20 Findings)"]
    AESL_08 --> AESL_09["AURAS-AESL-09: CEIPL, MVSI & Legal Reporting\n(WORM 0400 Vault, Section 65B/63 BSA Dossier)"]
    AESL_09 --> AESL_10["AURAS-AESL-10: Benchmarking & Release Readiness\n(500 Fixtures, tIoU >= 0.75, Boundary MAE <= 15ms)"]
```

---

### Phase AURAS-AESL-00: Repository and Architecture Discovery
- **1. Phase Overview & Goals:** Audit existing ARE signal processing and spectral functions. Map dependencies (`soundfile`, `scipy.signal`, `librosa`, `ruptures`), confirm three-engine boundary invariant, and establish interface stubs without duplicating MVSI or ADDE.
- **2. Scope & Target Components:** `src/auras/are/`, `src/auras/contracts/`, `src/cmms/audio/`.
- **3. Prerequisites & Invariants:** Platform Phase 0 standards verified; CEIPL WORM vault accessible; zero duplicate diarization code.
- **4. Detailed Engineering Tasks:**
  1. Audit existing `ARE` signal modules in `src/auras/are/` for spectral and envelope capabilities.
  2. Validate Python third-party dependencies for offline air-gapped compatibility.
  3. Formalize interfaces between ARE/AESL and consuming services (MVSI, ADDE, CEIPL, UFREDF).
  4. Author architectural baseline document defining AESL as an ARE sub-engine.
- **5. Unit & Integration Test Specifications:**
  - `test_aesl_three_engine_boundary()`: Asserts AESL is housed inside ARE, not as a 4th engine.
  - `test_aesl_airgap_dependencies()`: Verifies zero runtime socket calls during initialization.
- **6. Performance & Benchmark Targets:** Architectural discovery completed; zero conflicting contracts identified.
- **7. Expected Deliverables & Artifacts:** `docs/auras/aesl_architecture_baseline.md`, interface stubs in `src/auras/are/aesl/`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-00-01`: ARE signal capabilities fully audited and cataloged.
  - `AESL-CP-00-02`: Offline dependency compatibility confirmed for `soundfile` and `scipy.signal`.
  - `AESL-CP-00-03`: Three-engine boundary invariant strictly verified across codebase.
  - `AESL-CP-00-04`: Contract stubs between ARE/AESL and MVSI/ADDE approved by lead architect.
- **9. Acceptance Criteria:** Subsystem boundaries strictly conform to TRD §18.1.
- **10. Exit Criteria:** Approval of baseline architecture by lead forensic audio architect.
- **11. Forensic & Legal Safeguards:** Enforces original audio exhibit bitstream immutability.
- **12. Risk Mitigation & Edge Cases:** Fallback stubs for optional GPU-accelerated modules.
- **13. Deferred Work:** Feature extraction logic implemented in AESL-02.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-01: Evidence and Sample-Index Contracts
- **1. Phase Overview & Goals:** Formulate typed data contracts and Pydantic v2 schemas for suspicious regions and boundaries. Build the non-destructive working copy factory (Artifact A and B) and exact sample-index tracking engine ($t = n/f_s$). Author PostgreSQL relational tables.
- **2. Scope & Target Components:** `src/auras/are/aesl/contracts/`, `src/db/models/audio_temporal.py`.
- **3. Prerequisites & Invariants:** AESL-00 completed; Pydantic v2 and PostgreSQL 16 operational.
- **4. Detailed Engineering Tasks:**
  1. Implement `SuspiciousRegionObservation`, `EditBoundaryCandidate`, and `AudioSpliceFinding` Pydantic v2 schemas.
  2. Implement `WorkingArtifactFactory` generating Artifact A (native) and Artifact B (16k mono).
  3. Author exact sample-coordinate mapping matrix between resampled and native domains.
  4. Author Alembic database migration for 4 relational tables (`audio_analysis_sessions`, `suspicious_audio_regions`, `audio_edit_boundaries`, `audio_splice_findings`).
- **5. Unit & Integration Test Specifications:**
  - `test_sample_index_coordinate_math()`: Asserts $t = n/f_s$ with $< 1\mu\text{s}$ float error.
  - `test_working_copy_factory_lineage()`: Verifies Artifact A/B parent SHA-256 binding.
  - `test_audio_temporal_tables_ddl()`: Verifies database migration execution and foreign keys.
- **6. Performance & Benchmark Targets:** Pydantic serialization latency $< 0.1\text{ ms}$; sample math $< 10\text{ ns}$/call.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/contracts/schemas.py`, `alembic/versions/*_aesl_tables.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-01-01`: Pydantic v2 contracts pass strict typing tests.
  - `AESL-CP-01-02`: Artifact A (native) and B (16k) generated non-destructively with CEIPL lineage.
  - `AESL-CP-01-03`: Sample-to-time conversion maintains exact unrounded integer indices.
  - `AESL-CP-01-04`: PostgreSQL DDL migration runs cleanly with indexes on `(session_id, start_time_seconds)`.
- **9. Acceptance Criteria:** 100% test pass rate across schema serialization and database DDL tests.
- **10. Exit Criteria:** Schema contracts committed and verified in test harness.
- **11. Forensic & Legal Safeguards:** Original audio exhibits mounted strictly with POSIX `0400` read-only mode.
- **12. Risk Mitigation & Edge Cases:** Support for 8-channel surround audio via explicit channel indexing.
- **13. Deferred Work:** Signal processing features implemented in AESL-02.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-02: Multi-Resolution Signal Analysis
- **1. Phase Overview & Goals:** Build the multi-resolution segmentation orchestrator (10ms, 20ms, 50ms, 200ms). Implement Branch A (time-domain envelope, RMS, zero-crossing, slope derivative), Branch B (STFT spectral flux, centroid, bandwidth, LFCC/MFCC), and Branch D (multi-channel cross-correlation $R_{xy}(\tau)$, ITD, phase continuity).
- **2. Scope & Target Components:** `src/auras/are/aesl/signal/`, `src/auras/are/aesl/spectral/`, `src/auras/are/aesl/channel/`.
- **3. Prerequisites & Invariants:** AESL-01 completed; native audio buffers accessible.
- **4. Detailed Engineering Tasks:**
  1. Implement multi-resolution windowing engine supporting Short, Medium, Long, and Macro scales.
  2. Implement Branch A: short-time energy, RMS, crest factor, ZCR, and first-order difference $d[n]$.
  3. Implement Branch B: Hann-windowed STFT ($N=1024, H=256$), spectral flux $SF[m]$, centroid $f_c[m]$.
  4. Implement Branch D: inter-channel cross-correlation $R_{xy}(\tau)$, normalized peak coherence $\rho_{\max}$.
- **5. Unit & Integration Test Specifications:**
  - `test_multiresolution_window_shapes()`: Verifies 4 concurrent analysis window grids.
  - `test_branch_a_step_jump()`: Flags hard cut with $\Delta E > 12\text{ dB}$.
  - `test_branch_b_spectral_flux()`: Flags spectral discontinuity at splice boundary.
  - `test_branch_d_stereo_coherence()`: Flags unilateral channel splice with $\rho_{\max} < 0.3$.
- **6. Performance & Benchmark Targets:** Signal analysis throughput $\ge 50\times$ realtime on single CPU core.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/signal/time_domain.py`, `src/auras/are/aesl/spectral/stft.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-02-01`: Multi-resolution segmentation extracts concurrent feature matrices across 4 scales.
  - `AESL-CP-02-02`: Branch A accurately detects waveform hard cuts and zero-crossing phase flips.
  - `AESL-CP-02-03`: Branch B STFT spectral flux accurately identifies sudden frequency transitions.
  - `AESL-CP-02-04`: Branch D inter-channel cross-correlation isolates unilateral channel edits.
- **9. Acceptance Criteria:** Detects hard cuts with zero false negatives on uncompressed test audio.
- **10. Exit Criteria:** Feature vectors ready for change-point engine consumption.
- **11. Forensic & Legal Safeguards:** Plosive consonants flagged to prevent natural speech false alarms.
- **12. Risk Mitigation & Edge Cases:** Fallback to mono analysis when audio has only 1 channel.
- **13. Deferred Work:** Noise floor modeling implemented in AESL-03.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-03: Noise and Acoustic Signature Analysis
- **1. Phase Overview & Goals:** Build Branch C (acoustic environment & noise analysis). Implement minimum statistics noise-floor tracking, Room Impulse Response (RIR) modeling, reverberation decay ($RT60$) step detection, Direct-to-Reverberant Ratio (DRR), and environment distance $D_{\text{env}}$.
- **2. Scope & Target Components:** `src/auras/are/aesl/acoustic/`, `src/auras/are/aesl/acoustic/noise_tracker.py`.
- **3. Prerequisites & Invariants:** AESL-02 completed; STFT spectrograms available.
- **4. Detailed Engineering Tasks:**
  1. Implement minimum statistics noise-floor estimator tracking $P_N(m,k)$.
  2. Implement spectral flatness (SFM) and spectral entropy (SE) to capture noise tonality shifts.
  3. Implement blind RIR parameter estimation and Schroeder energy decay integration for $RT60$.
  4. Compute symmetric Kullback-Leibler environment distance $D_{\text{env}}(A, B)$.
- **5. Unit & Integration Test Specifications:**
  - `test_noise_power_step_jump()`: Detects $6\text{ dB}$ noise floor shift across spliced segments.
  - `test_reverberation_rt60_drop()`: Flags $0.4\text{ s} \to 0.1\text{ s}$ room transition.
  - `test_environment_distance_threshold()`: Validates $D_{\text{env}} > 0.65$ on cross-room splices.
- **6. Performance & Benchmark Targets:** Noise-floor and $RT60$ tracking completes in $< 500\text{ ms}$ for 1-minute audio.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/acoustic/noise.py`, `src/auras/are/aesl/acoustic/reverb.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-03-01`: Minimum statistics noise tracker accurately bounds stationary background floor.
  - `AESL-CP-03-02`: Reverberation decay engine reliably estimates $RT60$ steps across boundaries.
  - `AESL-CP-03-03`: Acoustic environment distance $D_{\text{env}}$ flags cross-room splicing.
  - `AESL-CP-03-04`: Natural microphone handling shifts suppressed via low-frequency energy gating.
- **9. Acceptance Criteria:** Identifies acoustic environment mismatches with $F_1 \ge 0.85$ on cross-room corpus.
- **10. Exit Criteria:** Acoustic features integrated into composite feature matrix.
- **11. Forensic & Legal Safeguards:** Documented disclaimers regarding speaker movement effects on $RT60$.
- **12. Risk Mitigation & Edge Cases:** Robust noise estimation under non-stationary speech using VAD masks.
- **13. Deferred Work:** Codec analysis in AESL-04.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-04: Compression and Encoding Forensics
- **1. Phase Overview & Goals:** Build the compression and codec integrity inspection engine. Detect MP3/AAC scalefactor band irregularities, high-frequency cutoff shifts, double-compression ghost peaks, and resampling anti-aliasing traces.
- **2. Scope & Target Components:** `src/auras/are/aesl/codec/`, `src/auras/are/aesl/codec/mp3_parser.py`.
- **3. Prerequisites & Invariants:** AESL-01 completed; original container bitstream accessible.
- **4. Detailed Engineering Tasks:**
  1. Inspect MP3 frame header sequence, padding bits, and frame duration cadence.
  2. Analyze MDCT coefficient distribution across scalefactor bands to detect quantization anomalies.
  3. Detect sharp high-frequency cutoff transitions (e.g. $16.5\text{ kHz} \to 11.0\text{ kHz}$).
  4. Identify double-compression artifacts via periodicity in DCT/MDCT coefficient histogram peaks.
  5. Identify resampling filter roll-off traces inconsistent with reported native sample rate.
- **5. Unit & Integration Test Specifications:**
  - `test_mp3_scalefactor_band_transition()`: Detects spliced segment with different quantization.
  - `test_cutoff_frequency_drop()`: Flags $16\text{ kHz} \to 11\text{ kHz}$ cutoff drop.
  - `test_double_compression_detection()`: Flags recompressed MP3 with secondary quantization peaks.
- **6. Performance & Benchmark Targets:** Codec bitstream parsing executes in $< 200\text{ ms}$ for 5-minute file.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/codec/bitstream.py`, `src/auras/are/aesl/codec/transcoding.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-04-01`: Frame header allocation parser flags missing or non-cadence MP3 headers.
  - `AESL-CP-04-02`: High-frequency spectral cutoff detector flags localized re-encoding.
  - `AESL-CP-04-03`: Double-compression detector identifies multi-generation encoding traces.
  - `AESL-CP-04-04`: Resampling trace detector flags anti-aliasing ripples from rate conversion.
- **9. Acceptance Criteria:** Correctly identifies transcoded and spliced MP3/AAC segments on test corpus.
- **10. Exit Criteria:** Codec findings serializable to `AudioSpliceFinding` schema.
- **11. Forensic & Legal Safeguards:** Explicit disclaimers separating legitimate export from tampering.
- **12. Risk Mitigation & Edge Cases:** Graceful fallback to spectral-only analysis for uncompressed WAV.
- **13. Deferred Work:** Copy-move analysis in AESL-05.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-05: Repeated-Segment and Copy-Move Analysis
- **1. Phase Overview & Goals:** Build the copy-move and repeated audio sequence detection engine. Implement sliding-window acoustic fingerprinting, self-similarity matrix calculation, Dynamic Time Warping (DTW) verification, and natural speech repetition false-positive guards.
- **2. Scope & Target Components:** `src/auras/are/aesl/copymove/`, `src/auras/are/aesl/copymove/fingerprint.py`.
- **3. Prerequisites & Invariants:** AESL-02 completed; feature representations available.
- **4. Detailed Engineering Tasks:**
  1. Implement 64-bit sub-band energy acoustic fingerprint extractor across 50ms frames.
  2. Implement self-similarity distance matrix using Euclidean and cosine distances.
  3. Implement DTW syllable alignment to match time-stretched or slightly warped copied segments.
  4. Enforce minimum duration threshold ($\Delta t \ge 100\text{ ms}$) to reject brief transient sound matches.
  5. Author natural repetition filter: evaluate pitch micro-jitter to distinguish real speech repetition.
- **5. Unit & Integration Test Specifications:**
  - `test_exact_copymove_detection()`: Flags duplicated 3-second segment with $R_{xy} \ge 0.99$.
  - `test_natural_speech_repetition_suppression()`: Passes natural "no, no, no" without false alarm.
  - `test_dtw_time_warped_copymove()`: Matches slightly time-stretched duplicate segment.
- **6. Performance & Benchmark Targets:** Computes self-similarity matrix for 5-minute file in $< 2.0\text{ s}$.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/copymove/detector.py`, `src/auras/are/aesl/copymove/dtw.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-05-01`: Acoustic fingerprint extractor achieves zero collision rate on unique audio.
  - `AESL-CP-05-02`: Self-similarity matrix reliably isolates off-diagonal duplicate blocks.
  - `AESL-CP-05-03`: DTW alignment accurately tracks cloned segments despite minor pitch variations.
  - `AESL-CP-05-04`: Natural speech repetition filter suppresses false alarms on repeated words.
- **9. Acceptance Criteria:** $F_1 \ge 0.90$ on controlled copy-move benchmark dataset.
- **10. Exit Criteria:** Copy-move candidates feed into candidate region aggregator.
- **11. Forensic & Legal Safeguards:** Duplication findings report both source and target intervals.
- **12. Risk Mitigation & Edge Cases:** Memory-bounded tiling for audio files exceeding 30 minutes.
- **13. Deferred Work:** Boundary detection in AESL-06.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-06: Statistical Boundary Detection
- **1. Phase Overview & Goals:** Build the statistical change-point detection engine. Stack multi-branch feature vectors into a composite representation and apply Pruned Exact Linear Time (PELT) and CUSUM algorithms to detect candidate edit boundaries.
- **2. Scope & Target Components:** `src/auras/are/aesl/changepoint/`, `src/auras/are/aesl/changepoint/pelt.py`.
- **3. Prerequisites & Invariants:** AESL-02 through AESL-05 completed; feature vectors available.
- **4. Detailed Engineering Tasks:**
  1. Author composite feature matrix constructor stacking time, spectral, noise, and channel vectors.
  2. Implement PELT change-point detection with $L_2$ cost function and Bayesian Information Criterion (BIC) penalty.
  3. Implement CUSUM cumulative sum detector to identify gradual drift in noise characteristics.
  4. Implement kernel change-point detection using Maximum Mean Discrepancy (MMD) for non-linear shifts.
- **5. Unit & Integration Test Specifications:**
  - `test_pelt_splice_boundary_detection()`: Accurately locates synthetic splice boundary within 1 frame.
  - `test_cusum_noise_drift_detection()`: Identifies gradual change in environmental noise bed.
  - `test_feature_stack_normalization()`: Asserts zero-mean, unit-variance scaling across feature columns.
- **6. Performance & Benchmark Targets:** PELT change-point segmentation executes in $< 150\text{ ms}$ for 1-minute audio.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/changepoint/engine.py`, `src/auras/are/aesl/changepoint/stacker.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-06-01`: Multi-branch feature stacker normalizes diverse signal metrics into unified matrix.
  - `AESL-CP-06-02`: PELT segmentation accurately identifies discrete change-points in linear time $O(N)$.
  - `AESL-CP-06-03`: CUSUM detector reliably flags persistent shifts in background noise statistics.
  - `AESL-CP-06-04`: Kernel MMD detector handles non-linear acoustic boundary transitions.
- **9. Acceptance Criteria:** Boundary detection recall $\ge 0.90$ across controlled splicing test suite.
- **10. Exit Criteria:** Candidate change-points available for boundary refinement.
- **11. Forensic & Legal Safeguards:** Change-points labeled as statistical anomalies, not definitive cuts.
- **12. Risk Mitigation & Edge Cases:** Adaptive penalty tuning based on audio length and SNR.
- **13. Deferred Work:** Learned neural model in AESL-07.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-07: Learned Splice Localisation
- **1. Phase Overview & Goals:** Build Branch E (learned temporal localisation model). Evaluate multi-scale Temporal Convolutional Networks (TCN) or bi-directional CRNNs generating time-indexed suspicion curves $s[m] \in [0.0, 1.0]$. Establish an evaluation harness for research candidate ASLNet.
- **2. Scope & Target Components:** `src/auras/are/aesl/models/`, `src/auras/are/aesl/models/tcn_localiser.py`.
- **3. Prerequisites & Invariants:** AESL-01 completed; Artifact B (16 kHz mono) available.
- **4. Detailed Engineering Tasks:**
  1. Implement PyTorch TCN/CRNN temporal encoder-decoder network for frame-level suspicion inference.
  2. Implement time-indexed suspicion curve output generator ($s[m]$ at 10ms frame resolution).
  3. Build research evaluation harness for ASLNet encoder-decoder architecture.
  4. Implement Out-of-Distribution (OOD) gating to flag inputs outside the model's certified acoustic manifold.
- **5. Unit & Integration Test Specifications:**
  - `test_tcn_forward_pass()`: Validates tensor shape $(B, T, 1)$ and output range $[0.0, 1.0]$.
  - `test_suspicion_curve_time_indexing()`: Verifies frame-to-second coordinate alignment.
  - `test_ood_detection_on_extreme_noise()`: Asserts OOD flag when SNR $< -5\text{ dB}$.
- **6. Performance & Benchmark Targets:** Neural inference latency $< 100\text{ ms}$ for 10-second audio clip on GPU.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/models/tcn.py`, `src/auras/are/aesl/models/aslnet_eval.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-07-01`: Learned temporal model outputs calibrated frame-level suspicion curves.
  - `AESL-CP-07-02`: Receptive field covers $\ge 2.0\text{ s}$ of acoustic context.
  - `AESL-CP-07-03`: ASLNet research harness benchmarked on controlled splice corpus.
  - `AESL-CP-07-04`: OOD detector gates inference on severely degraded audio files.
- **9. Acceptance Criteria:** Model achieves frame-level AUC $\ge 0.88$ on unseen evaluation corpus.
- **10. Exit Criteria:** Neural suspicion curves ready for multi-branch fusion.
- **11. Forensic & Legal Safeguards:** Neural outputs strictly treated as heuristic suspicion curves, not facts.
- **12. Risk Mitigation & Edge Cases:** Fallback to classical signal branches when PyTorch is unavailable.
- **13. Deferred Work:** Multi-branch fusion in AESL-08.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-08: Multi-Branch Fusion and Boundary Refinement
- **1. Phase Overview & Goals:** Build the late-fusion engine and dual-threshold hysteresis region generator. Implement sample-accurate narrow-window boundary refinement, compute boundary uncertainty intervals ($\pm \sigma_{\text{ms}}$), and emit 20 machine-readable finding codes (`AUDIO_EDIT_*`).
- **2. Scope & Target Components:** `src/auras/are/aesl/fusion/`, `src/auras/are/aesl/fusion/refinement.py`.
- **3. Prerequisites & Invariants:** AESL-02 through AESL-07 completed; all branch vectors available.
- **4. Detailed Engineering Tasks:**
  1. Implement dual-threshold hysteresis bounding ($\tau_{\text{high}} = 0.70$, $\tau_{\text{low}} = 0.40$).
  2. Implement sample-level narrow-window boundary refinement ($\pm 500$ native samples around cut).
  3. Align refined boundaries with nearest zero-crossing and first-order slope peak $|d[n]|$.
  4. Calculate boundary uncertainty intervals ($\pm \sigma_{\text{ms}}$) based on local SNR and sample rate.
  5. Implement multi-branch late fusion preserving individual branch measurements and inter-branch disagreement.
  6. Serialize findings into 20 machine-readable `AUDIO_EDIT_*` codes.
- **5. Unit & Integration Test Specifications:**
  - `test_hysteresis_region_generation()`: Binds contiguous high-suspicion frames into single region.
  - `test_sample_level_zero_crossing_refinement()`: Pins boundary to exact zero-crossing index.
  - `test_boundary_uncertainty_bounds()`: Calculates valid millisecond confidence interval.
  - `test_twenty_finding_codes_serialization()`: Serializes all 20 finding types with complete schema.
- **6. Performance & Benchmark Targets:** Fusion and refinement execute in $< 100\text{ ms}$ for 1-minute audio.
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/fusion/engine.py`, `src/auras/are/aesl/fusion/refiner.py`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-08-01`: Dual-threshold hysteresis reliably bounds candidate regions without fragmentation.
  - `AESL-CP-08-02`: Sample-level refinement pins boundary to native sample index with $\le 5\text{ ms}$ error.
  - `AESL-CP-08-03`: Boundary uncertainty intervals rigorously calculated and reported.
  - `AESL-CP-08-04`: 20 machine-readable finding codes (`AUDIO_EDIT_*`) serialized with full provenance.
- **9. Acceptance Criteria:** Refined boundary MAE $\le 15\text{ ms}$ on controlled uncompressed splices.
- **10. Exit Criteria:** Refined candidate regions available for MVSI and CEIPL integration.
- **11. Forensic & Legal Safeguards:** Inter-branch disagreement preserved; blind probability averaging forbidden.
- **12. Risk Mitigation & Edge Cases:** Short-interval preservation safeguard prevents dropping $\ge 10\text{ ms}$ cuts.
- **13. Deferred Work:** Reporting and CEIPL integration in AESL-09.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-09: CEIPL, MVSI and Reporting Integration
- **1. Phase Overview & Goals:** Integrate AESL with MVSI (speaker diarization, VAD, language identification), CEIPL (WORM vault locking, Merkle DAG provenance), and UFREDF (Section 65B/63 BSA certified PDF reporting). Implement the examiner interactive review workbench.
- **2. Scope & Target Components:** `src/auras/are/aesl/integration/`, `src/auras/are/aesl/ui/`, `src/ufredf/audio/`.
- **3. Prerequisites & Invariants:** AESL-08 completed; MVSI and UFREDF client libraries operational.
- **4. Detailed Engineering Tasks:**
  1. Ingest MVSI speaker diarization intervals and bind speaker IDs to candidate edit regions.
  2. Cross-reference VAD speech/non-speech boundaries to distinguish speech cuts from ambient edits.
  3. Register analysis sessions, derived feature matrices, and findings in CEIPL Merkle DAG.
  4. Lock derived visual spectrograms and masks in CEIPL WORM vault with POSIX `0400` mode.
  5. Build interactive examiner review canvas with synchronized dual-waveform and sample-level scrub.
  6. Author UFREDF Section 65B/63 BSA certified PDF report template with audit trails and Ed25519 signatures.
- **5. Unit & Integration Test Specifications:**
  - `test_mvsi_speaker_binding()`: Binds Speaker 1 ID to candidate splice region without causal blame.
  - `test_ceipl_merkle_dag_lineage()`: Asserts parent exhibit SHA-256 link in finding DAG node.
  - `test_ufredf_section65b_pdf_generation()`: Exports structured PDF dossier with figures and sample-index tables.
  - `test_examiner_override_audit_trail()`: Asserts append-only audit record on examiner confirmation.
- **6. Performance & Benchmark Targets:** PDF dossier generation $< 2.5\text{ s}$; UI scrub latency $< 16\text{ ms}$ (60 fps).
- **7. Expected Deliverables & Artifacts:** `src/auras/are/aesl/integration/mvsi_bridge.py`, `src/ufredf/templates/aesl_dossier.html`.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-09-01`: MVSI speaker intervals and language context correctly bound to suspicious regions.
  - `AESL-CP-09-02`: Findings and derived masks cryptographically anchored in CEIPL Merkle DAG.
  - `AESL-CP-09-03`: Section 65B IEA / Section 63 BSA certified PDF dossier generated with Ed25519 signatures.
  - `AESL-CP-09-04`: Examiner interactive review workbench operational with audit-logged overrides.
- **9. Acceptance Criteria:** Complete courtroom-ready dossier compiled with 100% cryptographic traceability.
- **10. Exit Criteria:** Full integration pipeline operational and validated.
- **11. Forensic & Legal Safeguards:** Section 65B/63 BSA certificate binds to commit hash and exhibit digests.
- **12. Risk Mitigation & Edge Cases:** Fallback to text-only report if PDF rendering engine fails.
- **13. Deferred Work:** Final release benchmark in AESL-10.
- **14. Status:** `PLANNED`

---

### Phase AURAS-AESL-10: Benchmarking and Release Readiness
- **1. Phase Overview & Goals:** Execute comprehensive benchmark validation across a 500-fixture synthetic and real-world ground-truth test corpus. Evaluate region-level tIoU, boundary MAE, false alarm rates, and release gates.
- **2. Scope & Target Components:** `tests/auras/aesl/benchmarks/`, `scripts/benchmark_aesl.py`.
- **3. Prerequisites & Invariants:** AESL-00 through AESL-09 completed; benchmark corpus assembled.
- **4. Detailed Engineering Tasks:**
  1. Construct 500 controlled ground-truth fixtures covering splicing, deletion, insertion, copy-move, and WhatsApp recompression.
  2. Execute automated regression benchmark evaluating tIoU, boundary start/end MAE, and false alarm rates.
  3. Validate negative controls: verify zero false tampering alerts on authentic speech and nature recordings.
  4. Perform 5-run bit-exact deterministic repeatability test.
  5. Compile final release evaluation dossier.
- **5. Unit & Integration Test Specifications:**
  - `test_benchmark_tiou_accuracy()`: Asserts $\text{tIoU} \ge 0.75$ across uncompressed test corpus.
  - `test_benchmark_boundary_mae()`: Asserts boundary $\text{MAE} \le 15\text{ ms}$ on hard cuts.
  - `test_negative_controls_false_alarms()`: Asserts $\le 0.05$ false alarms per hour on authentic controls.
  - `test_deterministic_reproducibility()`: Asserts 100% bit-exact parameter reproduction across 5 runs.
- **6. Performance & Benchmark Targets:** 100% release gate pass rate; $\text{tIoU} \ge 0.75$; boundary $\text{MAE} \le 15\text{ ms}$.
- **7. Expected Deliverables & Artifacts:** `reports/aesl_benchmark_release_dossier.pdf`, benchmark test suite.
- **8. Verifiable Checkpoints:**
  - `AESL-CP-10-01`: 500-fixture synthetic and real-world ground-truth corpus fully evaluated.
  - `AESL-CP-10-02`: Benchmark confirms $\text{tIoU} \ge 0.75$ and boundary $\text{MAE} \le 15\text{ ms}$.
  - `AESL-CP-10-03`: False-positive suppression verified on authentic speech, music, and nature controls.
  - `AESL-CP-10-04`: 5-run repeatability test confirms 100% bit-exact parameter reproducibility under identical inputs.
- **9. Acceptance Criteria:** All 44 checkpoints across AURAS-AESL-00 through AURAS-AESL-10 fully satisfied.
- **10. Exit Criteria:** AESL capability officially approved and signed off for PS-05 release.
- **11. Forensic & Legal Safeguards:** Complete benchmark reproducibility dossier archived in WORM vault.
- **12. Risk Mitigation & Edge Cases:** Continuous regression testing integrated into CI/CD pipeline.
- **13. Deferred Work:** Post-hackathon real-time stream splicing inspection.
- **14. Status:** `PLANNED`

---

## 18. AESL Master Requirement Traceability Matrix (AESL-01 through AESL-90)

Every Audio Edit and Splice Localisation requirement (`AESL-01` through `AESL-90`) is mapped to its PRD specification, TRD technical section, implementing engineering phase, verification checkpoint, expected evidence, and execution status:

| Req ID | Requirement Title | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Validation Evidence | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **AESL-01** | ARE Embedded Architectural Boundary | PRD §18.1, §17.6 | TRD §18.1 | **AURAS-AESL-00** | `AESL-CP-00-01` | Architecture audit confirms ARE ownership | `PLANNED` |
| **AESL-02** | Three-Engine Subsystem Preservation | PRD §18.2.2, §17.6 | TRD §18.1 | **AURAS-AESL-00** | `AESL-CP-00-03` | Verifies AURAS retains exactly 3 engines | `PLANNED` |
| **AESL-03** | Modality Specialist Delegation (MVSI & ADDE) | PRD §18.2.2, §17.6 | TRD §18.1 | **AURAS-AESL-00** | `AESL-CP-00-04` | Reuses MVSI diarization and ADDE voice flags | `PLANNED` |
| **AESL-04** | Air-Gapped Offline Execution Safeguard | PRD §18.2.2, §17.6 | TRD §15.7, §18.1 | **AURAS-AESL-00** | `AESL-CP-00-02` | Zero external network calls in sandbox audit | `PLANNED` |
| **AESL-05** | Shared Infrastructure Reuse (CEIPL, CMMS, UFREDF)| PRD §18.6 | TRD §18.1 | **AURAS-AESL-00** | `AESL-CP-00-04` | Shared service interface client test | `PLANNED` |
| **AESL-06** | Original Evidence Bitstream Immutability | PRD §18.6, §17.12 | TRD §15.7, §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | Exhibit SHA-256 assert pre/post execution | `PLANNED` |
| **AESL-07** | Non-Destructive Working Copy Factory | PRD §18.5, §17.6 | TRD §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | Artifact A and B manifest validation | `PLANNED` |
| **AESL-08** | Multi-Format Defensive Decoding | PRD §18.5, §17.6 | TRD §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | 50-file corrupted audio format suite | `PLANNED` |
| **AESL-09** | Technical Audio Metadata Preservation | PRD §18.5, §17.6 | TRD §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | CMMS metadata schema validation | `PLANNED` |
| **AESL-10** | Native Channel Preservation Invariant | PRD §18.5, §17.6 | TRD §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | Preserves multi-channel layout in Artifact A | `PLANNED` |
| **AESL-11** | Derived 16 kHz Mono Normalization Contract | PRD §18.5, §17.6 | TRD §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | Sinc resampled Artifact B with mapping | `PLANNED` |
| **AESL-12** | Decompression Bomb & Resource Ceilings | PRD §18.6 | TRD §15.7, §18.2 | **AURAS-AESL-01** | `AESL-CP-01-02` | Cgroup memory kill test at 4 GB ceiling | `PLANNED` |
| **AESL-13** | Exact Integer Sample-Index Tracking ($t = n/f_s$) | PRD §18.6, §17.7 | TRD §15.7, §18.3 | **AURAS-AESL-01** | `AESL-CP-01-03` | Precision benchmark ($< 1\mu\text{s}$ float error)| `PLANNED` |
| **AESL-14** | Multi-Resolution Segmentation Engine | PRD §18.6, §17.7 | TRD §18.3 | **AURAS-AESL-02** | `AESL-CP-02-01` | 4-scale windowing grid unit test | `PLANNED` |
| **AESL-15** | Short-Window Boundary Analysis (10-20ms) | PRD §18.6, §17.7 | TRD §18.3 | **AURAS-AESL-02** | `AESL-CP-02-01` | Captures hard waveform cuts | `PLANNED` |
| **AESL-16** | Medium-Window Spectral Analysis (20-50ms) | PRD §18.6, §17.7 | TRD §18.3 | **AURAS-AESL-02** | `AESL-CP-02-01` | Analyzes STFT flux and LFCC/MFCC | `PLANNED` |
| **AESL-17** | Long-Window Acoustic Environment (50-200ms) | PRD §18.6, §17.7 | TRD §18.3 | **AURAS-AESL-02** | `AESL-CP-02-01` | Tracks noise floor stationarity | `PLANNED` |
| **AESL-18** | Macro-Window Contextual Analysis (200-1000ms+) | PRD §18.6, §17.7 | TRD §18.3 | **AURAS-AESL-02** | `AESL-CP-02-01` | Evaluates RT60 and room ambience | `PLANNED` |
| **AESL-19** | Dynamic Adaptive Windowing on Low SNR | PRD §18.6 | TRD §18.3 | **AURAS-AESL-02** | `AESL-CP-02-01` | Adaptive window expansion benchmark | `PLANNED` |
| **AESL-20** | Waveform Amplitude Discontinuity Inspection | PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Flags step jump with $\Delta E > 12\text{ dB}$ | `PLANNED` |
| **AESL-21** | Root Mean Square (RMS) & Energy Contours | PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Short-time energy calculation test | `PLANNED` |
| **AESL-22** | Crest Factor & Local Variance Analysis | PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Dynamic range peak-to-RMS variance test | `PLANNED` |
| **AESL-23** | Zero-Crossing Rate & Phase Discontinuity | PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Flags phase inversion zero-crossing | `PLANNED` |
| **AESL-24** | First-Order Waveform Derivative Analysis | PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Slope peak $|d[n]|$ discontinuity test | `PLANNED` |
| **AESL-25** | Local DC Offset Shift Detection | PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Flags localized DC bias step | `PLANNED` |
| **AESL-26** | Boundary-Specific Sample-Neighborhood Inspection| PRD §18.6, §17.8 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Narrow-window sample delta assert | `PLANNED` |
| **AESL-27** | Natural Speech Plosive False-Positive Guard | PRD §18.6, §17.10 | TRD §18.4 | **AURAS-AESL-02** | `AESL-CP-02-02` | Natural plosive rejection test suite | `PLANNED` |
| **AESL-28** | Multi-Band Noise-Floor Energy Tracking | PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-01` | Spectral noise-floor energy test | `PLANNED` |
| **AESL-29** | Minimum Statistics Noise Estimation | PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-01` | Minimum tracking noise benchmark | `PLANNED` |
| **AESL-30** | Spectral Flatness & Spectral Entropy Profiling | PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-01` | Tonality transition detection test | `PLANNED` |
| **AESL-31** | Room Impulse Response (RIR) Characteristic Modeling| PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-02` | Blind RIR parameter estimation test | `PLANNED` |
| **AESL-32** | Reverberation Decay Time (RT60) Discontinuity | PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-02` | Flags RT60 step jump $> 0.2\text{s}$ | `PLANNED` |
| **AESL-33** | Direct-to-Reverberant Ratio (DRR) Tracking | PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-02` | DRR distance transition test | `PLANNED` |
| **AESL-34** | Ambient Background Signature Distance ($D_{\text{env}}$)| PRD §18.6, §17.8 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-03` | Validates $D_{\text{env}} > 0.65$ on splices | `PLANNED` |
| **AESL-35** | Microphone Handling & Distance Shift Safeguard | PRD §18.6, §17.10 | TRD §18.5 | **AURAS-AESL-03** | `AESL-CP-03-04` | Suppresses handling noise false alarms | `PLANNED` |
| **AESL-36** | High-Resolution Short-Time Fourier Transform (STFT)| PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | Hann-windowed STFT unit test | `PLANNED` |
| **AESL-37** | Spectral Centroid & Bandwidth Tracking | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | Centroid step discontinuity test | `PLANNED` |
| **AESL-38** | Spectral Flux & Onset Strength Modeling | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | Half-wave rectified flux peak test | `PLANNED` |
| **AESL-39** | Spectral Rolloff Frequency Transition Detection | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | Low-pass filter rolloff drop test | `PLANNED` |
| **AESL-40** | Linear Frequency Cepstral Coefficients (LFCC) | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | LFCC feature extraction test | `PLANNED` |
| **AESL-41** | Mel-Frequency Cepstral Coefficients (MFCC) | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | MFCC distance matrix calculation test | `PLANNED` |
| **AESL-42** | Evidence-Linked Forensic Spectrogram Generation | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-03` | Exact coordinate visual render test | `PLANNED` |
| **AESL-43** | Multi-Channel Independent Signal Extraction | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-04` | Multi-channel array extraction test | `PLANNED` |
| **AESL-44** | Inter-Channel Cross-Correlation ($R_{xy}(\tau)$) | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-04` | Normalized peak coherence $\rho_{\max}$ | `PLANNED` |
| **AESL-45** | Inter-Channel Time Difference (ITD) Tracking | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-04` | ITD spatial angle consistency test | `PLANNED` |
| **AESL-46** | Stereo-Image & Phase Discontinuity Detection | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-04` | Flags stereo image collapse/inversion | `PLANNED` |
| **AESL-47** | Channel Energy Distribution Discrepancy | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-04` | Localized channel energy step test | `PLANNED` |
| **AESL-48** | Unilateral Channel Edit Localisation | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-02** | `AESL-CP-02-04` | Isolates splice on single channel | `PLANNED` |
| **AESL-49** | MP3/AAC Frame Allocation & Header Continuity | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-04** | `AESL-CP-04-01` | Frame header sequence audit test | `PLANNED` |
| **AESL-50** | MDCT Quantization Scalefactor Band Inconsistency| PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-04** | `AESL-CP-04-01` | Quantization step discrepancy test | `PLANNED` |
| **AESL-51** | Bitrate & High-Frequency Cutoff Transition | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-04** | `AESL-CP-04-02` | Flags $16\text{ kHz} \to 11\text{ kHz}$ cutoff drop | `PLANNED` |
| **AESL-52** | Double-Compression & Transcoding Trace Detection| PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-04** | `AESL-CP-04-03` | MDCT histogram ghost peak test | `PLANNED` |
| **AESL-53** | Resampling & Sample-Rate Conversion Traces | PRD §18.6, §17.8 | TRD §18.6 | **AURAS-AESL-04** | `AESL-CP-04-04` | Anti-aliasing filter ripple test | `PLANNED` |
| **AESL-54** | Codec Artifact Forensic Limitation Disclaimers | PRD §18.6, §17.11 | TRD §18.6 | **AURAS-AESL-04** | `AESL-CP-04-04` | Report disclaimer inclusion audit | `PLANNED` |
| **AESL-55** | Self-Similarity Matrix Acoustic Fingerprinting | PRD §18.6, §17.8 | TRD §18.7 | **AURAS-AESL-05** | `AESL-CP-05-01` | 64-bit sub-band energy hash test | `PLANNED` |
| **AESL-56** | Normalized Cross-Correlation Template Matching | PRD §18.6, §17.8 | TRD §18.7 | **AURAS-AESL-05** | `AESL-CP-05-02` | Identifies duplicate with $R_{xy} \ge 0.99$ | `PLANNED` |
| **AESL-57** | Dynamic Time Warping (DTW) Syllable Alignment | PRD §18.6, §17.8 | TRD §18.7 | **AURAS-AESL-05** | `AESL-CP-05-03` | Matches warped cloned segment | `PLANNED` |
| **AESL-58** | Minimum Duration Threshold for Duplication | PRD §18.6, §17.8 | TRD §18.7 | **AURAS-AESL-05** | `AESL-CP-05-04` | Gated on $\Delta t \ge 100\text{ ms}$ duration | `PLANNED` |
| **AESL-59** | Natural Speech Repetition False-Positive Guard | PRD §18.6, §17.10 | TRD §18.7 | **AURAS-AESL-05** | `AESL-CP-05-04` | Pitch micro-jitter check passes | `PLANNED` |
| **AESL-60** | Ambient Background Loop Duplication Detection | PRD §18.6, §17.8 | TRD §18.7 | **AURAS-AESL-05** | `AESL-CP-05-02` | Flags cloned ambient traffic loop | `PLANNED` |
| **AESL-61** | Statistical Change-Point Detection (CUSUM) | PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-06** | `AESL-CP-06-03` | Cumulative sum shift test | `PLANNED` |
| **AESL-62** | Pruned Exact Linear Time (PELT) Change Detection | PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-06** | `AESL-CP-06-02` | PELT $O(N)$ segmentation benchmark | `PLANNED` |
| **AESL-63** | Kernel-Based Non-Parametric Change-Point Detection| PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-06** | `AESL-CP-06-04` | Kernel MMD segmentation test | `PLANNED` |
| **AESL-64** | Multi-Branch Feature Stacking for Segmentation | PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-06** | `AESL-CP-06-01` | Normalized composite matrix test | `PLANNED` |
| **AESL-65** | Learned Temporal Localisation Model (TCN/CRNN) | PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-07** | `AESL-CP-07-01` | Frame-level suspicion inference test | `PLANNED` |
| **AESL-66** | ASLNet Research Architecture Evaluation | PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-07** | `AESL-CP-07-03` | ASLNet benchmark evaluation harness | `PLANNED` |
| **AESL-67** | Time-Indexed Suspicion Curve Output | PRD §18.6, §17.8 | TRD §18.8 | **AURAS-AESL-07** | `AESL-CP-07-01` | Frame-to-second score array test | `PLANNED` |
| **AESL-68** | Candidate Boundary Generation at Native Resolution| PRD §18.6, §17.9 | TRD §18.9 | **AURAS-AESL-08** | `AESL-CP-08-01` | Candidate interval constructor test | `PLANNED` |
| **AESL-69** | Dual-Threshold Hysteresis Region Aggregation | PRD §18.6, §17.9 | TRD §18.9 | **AURAS-AESL-08** | `AESL-CP-08-01` | $\tau_{\text{high}}=0.70, \tau_{\text{low}}=0.40$ | `PLANNED` |
| **AESL-70** | Micro-Interval Preservation Safeguard ($\ge 10\text{ms}$)| PRD §18.6, §17.9 | TRD §18.9 | **AURAS-AESL-08** | `AESL-CP-08-01` | Preserves brief word deletion intervals | `PLANNED` |
| **AESL-71** | Sample-Level Narrow-Window Boundary Refinement | PRD §18.6, §17.9 | TRD §18.9 | **AURAS-AESL-08** | `AESL-CP-08-02` | Refines boundary to exact zero-crossing | `PLANNED` |
| **AESL-72** | Boundary Uncertainty Interval Quantification | PRD §18.6, §17.9 | TRD §18.9 | **AURAS-AESL-08** | `AESL-CP-08-03` | Computes $\pm \sigma_{\text{ms}}$ confidence bands | `PLANNED` |
| **AESL-73** | Multi-Branch Late Fusion & Disagreement Retention| PRD §18.6, §17.9 | TRD §18.9 | **AURAS-AESL-08** | `AESL-CP-08-04` | Preserves inter-branch disagreement | `PLANNED` |
| **AESL-74** | MVSI Speaker Diarization Timeline Ingestion | PRD §18.6, §17.10 | TRD §18.1 | **AURAS-AESL-09** | `AESL-CP-09-01` | Binds speaker IDs to edit regions | `PLANNED` |
| **AESL-75** | Voice Activity Detection (VAD) Speech Alignment | PRD §18.6, §17.10 | TRD §18.1 | **AURAS-AESL-09** | `AESL-CP-09-01` | Differentiates speech vs pause edits | `PLANNED` |
| **AESL-76** | Multilingual & Code-Switching Invariant Guard | PRD §18.6, §17.10 | TRD §18.1 | **AURAS-AESL-09** | `AESL-CP-09-01` | Rejects language change false alarm | `PLANNED` |
| **AESL-77** | Speaker Turn-Taking Discontinuity Disambiguation | PRD §18.6, §17.10 | TRD §18.1 | **AURAS-AESL-09** | `AESL-CP-09-01` | Natural turn-taking check passes | `PLANNED` |
| **AESL-78** | Non-Speech Environmental Recording Analysis | PRD §18.6 | TRD §18.1 | **AURAS-AESL-09** | `AESL-CP-09-01` | Non-speech audio benchmark passes | `PLANNED` |
| **AESL-79** | Twenty Machine-Readable Finding Taxonomy (`AUDIO_EDIT_*`)| PRD §18.6 | TRD §12.9, §18.12| **AURAS-AESL-08** | `AESL-CP-08-04` | Serializes 20 typed finding records | `PLANNED` |
| **AESL-80** | Fourteen Canonical Temporal Decision States | PRD §18.6 | TRD §12.9, §18.12| **AURAS-AESL-08** | `AESL-CP-08-04` | Maps findings to 14 canonical states | `PLANNED` |
| **AESL-81** | First-Class Inconclusive Outcome Policy | PRD §18.6 | TRD §15.7, §18.12| **AURAS-AESL-08** | `AESL-CP-08-04` | Abstains on severe low-quality audio | `PLANNED` |
| **AESL-82** | Synchronized Dual-Waveform Examiner Review UI | PRD §18.6 | TRD §18.11 | **AURAS-AESL-09** | `AESL-CP-09-04` | Interactive sample-accurate review UI | `PLANNED` |
| **AESL-83** | Quality Control & 18 Benign Alternative Explanations| PRD §18.6, §17.10 | TRD §15.7, §18.11| **AURAS-AESL-09** | `AESL-CP-09-04` | Checklist audit in all findings | `PLANNED` |
| **AESL-84** | CEIPL Cryptographic Evidence Lineage Integration | PRD §18.6, §17.12 | TRD §15.7, §18.10| **AURAS-AESL-09** | `AESL-CP-09-02` | Merkle DAG registers all findings | `PLANNED` |
| **AESL-85** | Derived Analysis Representation WORM Vault Locking| PRD §18.6, §17.12 | TRD §15.7, §18.10| **AURAS-AESL-09** | `AESL-CP-09-02` | POSIX 0400 read-only mode verified | `PLANNED` |
| **AESL-86** | Tamper-Evident Examiner Override Audit Logging | PRD §18.6, §17.12 | TRD §15.7, §18.11| **AURAS-AESL-09** | `AESL-CP-09-04` | Immutable log records examiner edits | `PLANNED` |
| **AESL-87** | Worker Timeout & Memory Cgroup Limits (4 GB) | PRD §18.6 | TRD §15.7, §18.13| **AURAS-AESL-01** | `AESL-CP-01-02` | Cgroup memory kill test at 4 GB | `PLANNED` |
| **AESL-88** | Section 63 BSA Certified PDF Dossier| PRD §18.6, §18.12 | TRD §15.7, §18.11| **AURAS-AESL-09** | `AESL-CP-09-03` | Generates structured PDF report | `PLANNED` |
| **AESL-89** | Controlled 500-Fixture Evaluation Dataset | PRD §18.6 | TRD §18.15 | **AURAS-AESL-10** | `AESL-CP-10-01` | 500 ground-truth fixtures evaluated | `PLANNED` |
| **AESL-90** | Region-Level IoU & Boundary MAE Metrics | PRD §18.6 | TRD §18.15 | **AURAS-AESL-10** | `AESL-CP-10-02` | $\text{tIoU} \ge 0.75$, $\text{MAE} \le 15\text{ms}$ | `PLANNED` |

---

## 19. Dedicated Evidence Integrity Verification Engineering Playbook (CEIPL-EIV-00 through CEIPL-EIV-10)

```mermaid id="eivroadmap"
flowchart TD
    E0["CEIPL-EIV-00: Repo & Integrity Architecture Discovery"] --> E1["CEIPL-EIV-01: Evidence Identity & Ingestion Contract"]
    E1 --> E2["CEIPL-EIV-02: Pre-Decode Dual-Hashing Pipeline"]
    E2 --> E3["CEIPL-EIV-03: Manifest & Cryptographic Attestation"]
    E3 --> E4["CEIPL-EIV-04: WORM Vault & Immutable Storage"]
    E4 --> E5["CEIPL-EIV-05: Integrity Verification Lifecycle"]
    E5 --> E6["CEIPL-EIV-06: Tamper-Evident Custody Ledger"]
    E6 --> E7["CEIPL-EIV-07: Derivative Lineage & Package Integrity"]
    E7 --> E8["CEIPL-EIV-08: Independent Verification & Recovery"]
    E8 --> E9["CEIPL-EIV-09: Cross-Subsystem & UFREDF Integration"]
    E9 --> E10["CEIPL-EIV-10: Security, Performance & Release Readiness"]
```

---

### Phase CEIPL-EIV-00: Repository and Integrity Architecture Discovery
- **Objective:** Audit existing CEIPL hashing, custody, and storage implementations across the repository; map architectural boundaries and prevent redundant hashing service duplication in engine layers.
- **Prerequisites:** Completion of Phase 0 platform architecture baseline; access to all current ingestion code and database migrations.
- **Scope:** Repository-wide audit of hash functions, storage drivers, database tables, and Celery tasks related to evidence intake.
- **Detailed Tasks:**
  1. Inspect existing `src/core/crypto/` and `src/core/storage/` modules for current SHA-256 and SHA3-512 implementations.
  2. Map intake paths across AIF, AURAS, VISTA, and ONTF to verify whether any engine decodes media before initial hashing.
  3. Validate database models (`evidence_items`, `hash_records`, `custody_events`) against decoupled 10-entity identity architecture.
  4. Formulate gap analysis report between current implementation and EIV requirements register (`EIV-01` to `EIV-100`).
- **Dependencies:** Platform core repository structure.
- **Deliverables:** Architectural gap analysis document; component boundary specification; technical discovery report.
- **Unit Tests:** `tests/test_eiv_discovery.py` asserting all ingestion entry points use CEIPL.
- **Integration Tests:** Repository-wide import linter asserting zero standalone hashlib usage in engine routers.
- **Security & Invariant Tests:** Verify no hardcoded cryptographic keys exist in source tree.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-00-01` | CEIPL Service Mapping | 100% of engine ingestion paths trace to CEIPL | Re-route non-compliant intake routes | `PLANNED` |
  | `EIV-CP-00-02` | Pre-Decode Verification | 0 media decoders invoked prior to intake hashing | Block engine intake until refactored | `PLANNED` |
  | `EIV-CP-00-03` | Identity Decoupling Audit | Identification independent of physical storage URN | Refactor database schemas | `PLANNED` |
  | `EIV-CP-00-04` | Secret Scan Audit | 0 plaintext private keys or API tokens in codebase | Immediate key revocation and purge | `PLANNED` |
- **Acceptance Criteria:** Architectural gap analysis signed off; zero duplicate hashing logic in AIF, AURAS, or VISTA.
- **Exit Criteria:** Clear development path established for Phase `CEIPL-EIV-01`.
- **Risks & Mitigations:** Hidden direct disk writes in external libraries (e.g. OpenCV / FFmpeg). *Mitigation:* Sandbox file access with read-only file descriptors.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-01: Evidence Identity and Acquisition Contract
- **Objective:** Implement the decoupled 10-entity evidence identity model, Pydantic v2 registration contracts, and duplicate evidence handling logic.
- **Prerequisites:** Phase `CEIPL-EIV-00` sign-off.
- **Scope:** Ingestion request handling, UUIDv7 assignment, case scoping, and database registration schemas.
- **Detailed Tasks:**
  1. Implement `EvidenceRegistrationRequest` and `EvidenceRegistrationResponse` in Pydantic v2 with strict validation.
  2. Implement decoupled UUIDv7 generators for `evidence_id`, `acquisition_id`, `file_id`, and `manifest_id`.
  3. Implement case scoping validation ensuring all registered evidence binds strictly to an active `case_id`.
  4. Implement duplicate evidence handling preserving independent acquisition IDs and custody contexts for identical files.
- **Dependencies:** PostgreSQL database, Pydantic v2.
- **Deliverables:** `src/core/eiv/identity.py`, `src/core/eiv/contracts.py`, PostgreSQL registration migrations.
- **Unit Tests:** `test_evidence_identity_decoupling.py`, `test_uuidv7_generation.py`.
- **Integration Tests:** `test_duplicate_intake_preserves_distinct_provenance.py`.
- **Security & Invariant Tests:** Enforce cross-case tenant isolation; assert cross-case queries return 403 Forbidden.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-01-01` | UUIDv7 Uniqueness | 1,000,000 generated IDs exhibit 0 collisions | Halt intake registration engine | `PLANNED` |
  | `EIV-CP-01-02` | Storage Key Decoupling | Renaming/relocating storage object leaves ID intact | Database schema refactoring | `PLANNED` |
  | `EIV-CP-01-03` | Duplicate Ingestion Isolation| Identical files receive distinct `evidence_id` | Fix deduplication logic | `PLANNED` |
  | `EIV-CP-01-04` | Case Scoping Enforcement | Rejects registration requests lacking valid `case_id` | HTTP 422 Unprocessable Entity | `PLANNED` |
- **Acceptance Criteria:** Full 10-entity identity model validated; duplicate files preserve separate provenance.
- **Exit Criteria:** Ingestion contracts ready for streaming hashing integration.
- **Risks & Mitigations:** High UUID generation load during bulk seizures. *Mitigation:* High-performance C-accelerated UUIDv7 library.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-02: Pre-Decode Dual-Hashing Pipeline
- **Objective:** Construct the streaming dual-hashing pipeline (SHA-256 + SHA3-512) with bounded memory buffers and chunk Merkle tree construction.
- **Prerequisites:** Phase `CEIPL-EIV-01` contracts.
- **Scope:** Core cryptographic hashing, bounded memory streaming buffer ($\le 64 \text{ MB}$), chunk partitioning (4 MB), and binary Merkle tree generator.
- **Detailed Tasks:**
  1. Implement `StreamingDualHasher` consuming chunked byte streams via 64 KB buffers with NIST FIPS 180-4 algorithms.
  2. Implement secondary algorithm supporting NIST FIPS 202 SHA3-512 Keccak sponge.
  3. Implement stream interruption handling with clean temporary file purge and failure logging.
  4. Implement `ChunkMerkleTreeBuilder` generating RFC 6962 compliant Merkle trees and $O(\log N)$ inclusion proofs.
- **Dependencies:** OpenSSL, Python `hashlib` / `cryptography`.
- **Deliverables:** `src/core/eiv/hasher.py`, `src/core/eiv/merkle.py`, streaming hash benchmark suite.
- **Unit Tests:** `test_known_answer_vectors_fips180_4.py`, `test_merkle_tree_construction.py`.
- **Integration Tests:** `test_streaming_throughput_large_file.py` (50 GB test file).
- **Security & Invariant Tests:** Memory profiling asserting RAM stays $\le 64 \text{ MB}$ across 50 GB stream.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-02-01` | NIST FIPS KAT Vectors | 100% pass rate on NIST CAVP known-answer vectors | Invalidate and rebuild hasher | `PLANNED` |
  | `EIV-CP-02-02` | Bounded Memory Footprint | Peak RAM $\le 64 \text{ MB}$ during 50 GB hashing | Profile and eliminate memory leaks | `PLANNED` |
  | `EIV-CP-02-03` | Streaming Throughput SLA | Sustained throughput $\ge 150 \text{ MB/s}$ on NVMe | Optimize chunk buffer size | `PLANNED` |
  | `EIV-CP-02-04` | Merkle Proof Verification | 100% valid proofs on randomized chunk slices | Fix leaf/parent prefix hashing | `PLANNED` |
- **Acceptance Criteria:** Dual hashes computed strictly before decoding; throughput $\ge 150 \text{ MB/s}$; memory bounded $\le 64 \text{ MB}$.
- **Exit Criteria:** Hasher outputs ready for manifest binding and cryptographic signing.
- **Risks & Mitigations:** CPU throttling during simultaneous multi-file intake. *Mitigation:* Multi-process worker pool for hashing.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-03: Manifest and Cryptographic Attestation
- **Objective:** Implement RFC 8785 JSON Canonicalization, detached Ed25519 digital signing, and RFC 3161 trusted timestamp attestation.
- **Prerequisites:** Phase `CEIPL-EIV-02` hashing outputs.
- **Scope:** Canonical serialization, detached manifest signatures, KMS lifecycle management, and online/offline TSA client.
- **Detailed Tasks:**
  1. Implement RFC 8785 JSON Canonicalization Scheme (JCS) serializer with deterministic key sorting and UTF-8 encoding.
  2. Implement detached Ed25519 signer integration backed by OS credential store / PKCS#11 hardware keystore.
  3. Implement RFC 3161 TSA client building ASN.1 `TimeStampReq` and validating `TimeStampResp` tokens.
  4. Implement air-gapped field mode with local hardware clock attestation and deferred TSA stamping.
- **Dependencies:** `cryptography`, ASN.1 parser (`pyasn1`), RFC 8785 library.
- **Deliverables:** `src/core/eiv/manifest.py`, `src/core/eiv/signer.py`, `src/core/eiv/tsa.py`.
- **Unit Tests:** `test_rfc8785_canonicalization.py`, `test_ed25519_detached_signing.py`.
- **Integration Tests:** `test_tsa_token_verification_end_to_end.py`.
- **Security & Invariant Tests:** Secret leakage scanner verifying 0 private keys present in manifests or logs.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-03-01` | RFC 8785 Test Vectors | Deterministic canonical bytes match RFC 8785 test suite | Fix key sorting / number formatting | `PLANNED` |
  | `EIV-CP-03-02` | Ed25519 Detached Signature | OpenSSL CLI independently verifies detached signature | Debug signature algorithm / padding | `PLANNED` |
  | `EIV-CP-03-03` | RFC 3161 Imprint Match | TSA message imprint matches exact manifest SHA-256 | Reject invalid timestamp response | `PLANNED` |
  | `EIV-CP-03-04` | Air-Gap Clock Fallback | Successful offline intake marked `LOCAL_UNTRUSTED_CLOCK`| Prevent unflagged local time use | `PLANNED` |
- **Acceptance Criteria:** Manifests canonicalized deterministically; detached signatures verifiable; TSA tokens validated.
- **Exit Criteria:** Manifests ready for WORM storage commitment.
- **Risks & Mitigations:** TSA server unreachable in field operations. *Mitigation:* Graceful offline mode with deferred queuing.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-04: WORM Vault and Immutable Storage
- **Objective:** Deploy and enforce storage-level Write-Once Read-Many (WORM) preservation across local filesystems and S3-compatible object storage.
- **Prerequisites:** Phase `CEIPL-EIV-03` sealed manifests.
- **Scope:** POSIX `0400` read-only locking, Linux `chattr +i` immutability, S3 Object Lock (Compliance/Governance mode), and 7-zone storage layout.
- **Detailed Tasks:**
  1. Implement storage zone directory manager enforcing strict segregation across 7 logical zones.
  2. Implement local POSIX WORM adapter applying read-only attributes (`0400`) and immutable flags.
  3. Implement MinIO / S3 Object Lock adapter configuring Compliance Mode retention periods.
  4. Implement legal hold management API applying indefinite retention locks to active litigation exhibits.
  5. Build automated penetration test harness attempting unauthorized file overwrites and deletions.
- **Dependencies:** Linux filesystem utilities, MinIO / AWS S3 SDK (`boto3`).
- **Deliverables:** `src/core/storage/worm_vault.py`, `src/core/storage/zones.py`, WORM security harness.
- **Unit Tests:** `test_worm_storage_permissions.py`, `test_storage_zone_isolation.py`.
- **Integration Tests:** `test_s3_object_lock_compliance_mode.py`.
- **Security & Invariant Tests:** Execute penetration suite attempting `rm`, `unlink`, and `open(..., 'w')` on vault exhibits; assert 100% rejection.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-04-01` | Overwrite Rejection | 100% of write attempts on stored exhibits raise error | Halt storage service deployment | `PLANNED` |
  | `EIV-CP-04-02` | Deletion Rejection | 100% of delete attempts during retention period fail | Fix POSIX / S3 Object Lock config | `PLANNED` |
  | `EIV-CP-04-03` | Storage Zone Isolation | Zero cross-zone file leakage between raw and derived | Enforce strict folder permissions | `PLANNED` |
  | `EIV-CP-04-04` | Legal Hold Enforcement | Retention lock non-expiring while legal hold active | Debug retention timer logic | `PLANNED` |
- **Acceptance Criteria:** Storage-enforced immutability proven via automated penetration testing; legal hold verified.
- **Exit Criteria:** Vault ready for post-write readback and lifecycle verification.
- **Risks & Mitigations:** Storage admin root credentials used maliciously. *Mitigation:* Dual-custody administrative approval and remote audit logging.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-05: Integrity Verification Lifecycle
- **Objective:** Implement the 12 mandatory lifecycle verification gates, automated post-write readback, continuous fixity scheduling, and quarantine workflows.
- **Prerequisites:** Phase `CEIPL-EIV-04` WORM storage vault.
- **Scope:** Readback verification gate, retrieval verification, Celery beat fixity scheduler, quarantine state machine, and incident logging.
- **Detailed Tasks:**
  1. Implement synchronous post-write readback worker verifying raw vault bytes against intake `HashRecord`.
  2. Implement Celery beat periodic fixity task auditing archived evidence on a 30-day rolling cycle.
  3. Implement `VerificationRunResult` structured logger emitting 10-dimension evaluation outcomes.
  4. Implement fail-closed quarantine state machine locking corrupted objects and returning HTTP 423 Locked.
  5. Implement `IntegrityIncident` logger capturing expected vs observed digests and byte discrepancy offsets.
- **Dependencies:** Celery, Redis, PostgreSQL.
- **Deliverables:** `src/core/eiv/verifier.py`, `src/core/eiv/fixity_tasks.py`, `src/core/eiv/quarantine.py`.
- **Unit Tests:** `test_post_write_readback_gate.py`, `test_quarantine_state_transition.py`.
- **Integration Tests:** `test_scheduled_fixity_audit_batch.py`, `test_incident_logging.py`.
- **Security & Invariant Tests:** Verify database constraint prohibits updating reference hash with corrupted value.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-05-01` | Readback Gate Gating | 100% of mismatched uploads quarantined before analysis | Block downstream engine pipeline | `PLANNED` |
  | `EIV-CP-05-02` | Fixity Throughput SLA | Fixity worker audits $\ge 200 \text{ MB/s}$ on NVMe | Parallelize worker threads | `PLANNED` |
  | `EIV-CP-05-03` | Quarantine Lockout | Quarantined exhibits return HTTP 423 on all read APIs | Fix API authorization middleware | `PLANNED` |
  | `EIV-CP-05-04` | In-Place Preservation | Corrupted bytes retained with `.corrupt` extension | Fix deletion bug in error handler | `PLANNED` |
  | `EIV-CP-05-05` | Zero Silent Repair | 0 instances of automatic digest overwriting | Assert hard database constraint | `PLANNED` |
- **Acceptance Criteria:** All 12 lifecycle verification gates operational; fixity audit sustained $\ge 200 \text{ MB/s}$; quarantine isolation proven.
- **Exit Criteria:** System ready for custody ledger integration.
- **Risks & Mitigations:** Fixity job saturating disk I/O during business hours. *Mitigation:* Nice-level disk I/O scheduling and off-peak execution.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-06: Tamper-Evident Custody Ledger
- **Objective:** Implement the append-only, hash-chained chain-of-custody ledger with monotonic sequence numbers and daily Merkle root anchoring.
- **Prerequisites:** Phase `CEIPL-EIV-05` lifecycle events.
- **Scope:** Custody event dispatcher, hash chaining algorithm ($E_i = H(\text{Event}_i \parallel E_{i-1})$), database immutability triggers, and chain auditor.
- **Detailed Tasks:**
  1. Implement `CustodyLedgerService` tracking 21 defined evidence lifecycle events.
  2. Implement cryptographic event chaining binding canonical RFC 8785 event representations to predecessor digests.
  3. Implement PostgreSQL trigger `trg_custody_immutable` blocking `UPDATE` and `DELETE` on `eiv_custody_events`.
  4. Implement `CustodyChainAuditor` rapidly validating complete chain continuity and detecting gaps or modifications.
  5. Implement periodic Merkle root anchoring job creating signed daily custody blocks.
- **Dependencies:** PostgreSQL triggers, RFC 8785 serializer, Ed25519 signer.
- **Deliverables:** `src/core/eiv/custody_ledger.py`, `src/core/eiv/custody_auditor.py`, database triggers.
- **Unit Tests:** `test_custody_event_chaining.py`, `test_custody_sequence_monotonicity.py`.
- **Integration Tests:** `test_custody_chain_tamper_detection.py`, `test_daily_anchor_signing.py`.
- **Security & Invariant Tests:** Attempt direct SQL `UPDATE` and `DELETE` on custody table; assert database exception raised.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-06-01` | Chained Hash Accuracy | Recalculated event hashes match 100% across chain | Fix canonical event serialization | `PLANNED` |
  | `EIV-CP-06-02` | Monotonic Sequence | Zero sequence number gaps under 200 concurrent writes | Refactor atomic sequence counter | `PLANNED` |
  | `EIV-CP-06-03` | Tamper Detection Rate | 100% detection rate when any historical event is edited | Invalidate custody audit status | `PLANNED` |
  | `EIV-CP-06-04` | DB Immutability Trigger| SQL UPDATE and DELETE operations raise hard error | Re-apply database trigger | `PLANNED` |
- **Acceptance Criteria:** Custody ledger completely append-only; tampering detected with 100% accuracy; sequence gaps impossible.
- **Exit Criteria:** Ledger ready for derivative artifact lineage binding.
- **Risks & Mitigations:** Database sequence contention under high concurrent writes. *Mitigation:* Advisory locks and batch sequence reservation.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-07: Derivative Lineage and Package Integrity
- **Objective:** Construct the Merkle Directed Acyclic Graph (DAG) for derivative artifact provenance and implement multi-file evidence package verification.
- **Prerequisites:** Phase `CEIPL-EIV-06` custody ledger.
- **Scope:** Derivative registration API, parent-child cryptographic binding, multi-file package manifests, and path traversal defense.
- **Detailed Tasks:**
  1. Implement `DerivativeRegistry` binding output artifacts to parent exhibit IDs and pre-transformation parent hashes.
  2. Implement execution command and tool version tracking (FFmpeg, OpenCV, PyAV commit hashes).
  3. Implement `PackageManifestBuilder` calculating top-level Merkle roots over multi-file export collections.
  4. Implement strict path normalization blocking directory traversal (`../`) and unsafe symbolic links.
- **Dependencies:** `src/core/eiv/merkle.py`, PostgreSQL lineage tables.
- **Deliverables:** `src/core/eiv/lineage.py`, `src/core/eiv/package.py`, path sanitization middleware.
- **Unit Tests:** `test_derivative_parent_hash_binding.py`, `test_package_path_traversal_defense.py`.
- **Integration Tests:** `test_multi_generational_lineage_traversal.py`.
- **Security & Invariant Tests:** Penetration tests injecting malicious symlinks and traversal payloads into ZIP/TAR packages.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-07-01` | Parent Hash Binding | 100% of derivative rows verify against parent exhibit | Halt derivative registration | `PLANNED` |
  | `EIV-CP-07-02` | Traversal Defense | 100% of path traversal payloads rejected with error | Block archive extraction | `PLANNED` |
  | `EIV-CP-07-03` | Package Merkle Root | Standalone calculation matches package manifest root | Invalidate package manifest | `PLANNED` |
  | `EIV-CP-07-04` | Lineage Graph Integrity | Recursive graph traversal back to original exhibit passes | Reject orphaned derivative | `PLANNED` |
- **Acceptance Criteria:** Multi-generational Merkle DAG operational; multi-file package manifests verified; path traversal eliminated.
- **Exit Criteria:** Evidence packages ready for standalone offline verification.
- **Risks & Mitigations:** Complex deep lineage graphs causing slow report queries. *Mitigation:* Indexed recursive CTEs in PostgreSQL.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-08: Independent Verification and Recovery
- **Objective:** Build the standalone portable offline verifier CLI, disaster recovery workflow, and core REST API endpoints.
- **Prerequisites:** Phase `CEIPL-EIV-07` packages and manifests.
- **Scope:** Standalone zero-dependency Python verifier, 14 sequential audit checks, backup restoration validation, and 15 FastAPI routes.
- **Detailed Tasks:**
  1. Build self-contained standalone CLI script `verify_evidence.py` requiring zero external PyPI packages.
  2. Implement 14 sequential integrity checks in the verifier (hashes, Merkle, Ed25519, TSA, custody, lineage).
  3. Implement disaster recovery workflow restoring validated backup replicas following storage incidents.
  4. Expose complete EIV capabilities via 15 versioned FastAPI endpoints with OpenAPI 3.1 documentation.
- **Dependencies:** FastAPI, Python standard library (CLI).
- **Deliverables:** `tools/verify_evidence.py`, `src/api/routes/eiv.py`, disaster recovery runbook.
- **Unit Tests:** `test_standalone_verifier_checks.py`, `test_eiv_rest_api_endpoints.py`.
- **Integration Tests:** `test_air_gapped_verification_execution.py`, `test_backup_restoration_workflow.py`.
- **Security & Invariant Tests:** Run standalone verifier on air-gapped machine with network interfaces disabled (`ip link set down`).
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-08-01` | Standalone Zero-PyPI | CLI executes successfully on clean Python 3.10+ install | Remove non-standard dependencies | `PLANNED` |
  | `EIV-CP-08-02` | 14-Check Coverage | CLI catches all 16 mutation test cases with precision | Debug audit check logic | `PLANNED` |
  | `EIV-CP-08-03` | Backup Restore Gate | Restoring unverified backup raises hard validation error | Abort restoration job | `PLANNED` |
  | `EIV-CP-08-04` | REST API Conformance | All 15 endpoints return typed Pydantic v2 schemas | Fix OpenAPI / Pydantic mismatches | `PLANNED` |
- **Acceptance Criteria:** Standalone verifier runs air-gapped; backup restoration verified; all 15 REST endpoints operational.
- **Exit Criteria:** Subsystem ready for cross-engine forensic integration.
- **Risks & Mitigations:** OpenSSL version drift across Linux distributions affecting CLI. *Mitigation:* Use pure Python Ed25519/SHA implementations as fallback.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-09: Cross-Subsystem and UFREDF Integration
- **Objective:** Integrate EIV across all forensic engines (AIF, AURAS, VISTA, ONTF, CMMS, CSTV) and bind verification records into structured UFREDF reports.
- **Prerequisites:** Phase `CEIPL-EIV-08` APIs and verifier.
- **Scope:** Engine intake wrappers, metadata binding, and automated assembly of Section 63 BSA / 65B IEA certified technical dossiers.
- **Detailed Tasks:**
  1. Refactor AIF, AURAS, VISTA, and ONTF intake pipelines to consume CEIPL evidence references.
  2. Integrate CMMS metadata snapshot hashing and CSTV timeline conflict graph provenance into CEIPL.
  3. Implement UFREDF evidence schedule generator rendering Section 63 BSA compliance certificates.
  4. Implement visual evidence annexures embedding QR codes linking to standalone offline verifier packages.
- **Dependencies:** UFREDF reporting subsystem, WeasyPrint, Jinja2.
- **Deliverables:** `src/reporting/eiv_schedule.py`, engine integration adapters, sample Section 63 BSA PDF dossier.
- **Unit Tests:** `test_engine_ceipl_integration.py`, `test_ufredf_evidence_schedule_generation.py`.
- **Integration Tests:** `test_end_to_end_multimodal_case_report.py`.
- **Security & Invariant Tests:** Assert report compilation fails if any linked derivative hash fails validation.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-09-01` | Cross-Engine Adoption | 100% of forensic engines register derived artifacts in EIV | Reject unregistered outputs | `PLANNED` |
  | `EIV-CP-09-02` | Section 63 BSA Schedule| PDF evidence schedule contains full hash tables and keys | Legal dossier rejected | `PLANNED` |
  | `EIV-CP-09-03` | Report Gate Validation | Mismatched derivative halts report compilation | Flag integrity exception in UI | `PLANNED` |
  | `EIV-CP-09-04` | QR Code Offline Linkage| Scanning QR code launches verification of export package| Regenerate QR code payload | `PLANNED` |
- **Acceptance Criteria:** All forensic engines integrated; structured Section 63 BSA dossiers generated with cryptographic audit annexures.
- **Exit Criteria:** System ready for release security hardening and performance benchmarking.
- **Risks & Mitigations:** Large PDF dossier size due to extensive hash tables. *Mitigation:* Compact tabular formatting and vector annexures.
- **Current Status:** `PLANNED`

---

### Phase CEIPL-EIV-10: Security, Performance and Release Readiness
- **Objective:** Execute full 16-case mutation test harness, 500-fixture evaluation benchmark, 7-tier RBAC security audit, and air-gapped container packaging.
- **Prerequisites:** Phase `CEIPL-EIV-09` complete integration.
- **Scope:** Adversarial testing, hardware throughput benchmarking, RBAC privilege matrix enforcement, and final release packaging.
- **Detailed Tasks:**
  1. Execute automated 16-case mutation test suite; verify 100% detection rate across all mutation topologies.
  2. Execute 500-fixture evaluation benchmark with diverse media files, CCTV exports, and corrupted streams.
  3. Conduct penetration test on 7-tier RBAC system ensuring Operators cannot alter WORM retention or custody records.
  4. Build air-gapped Docker Compose release bundle verified with zero outbound network traffic.
- **Dependencies:** Docker, Docker Compose, benchmark fixtures.
- **Deliverables:** Comprehensive EIV security audit report; benchmark validation dossier; air-gapped release image.
- **Unit Tests:** `tests/benchmarks/test_eiv_500_fixtures.py`.
- **Integration Tests:** `tests/security/test_rbac_privilege_escalation.py`.
- **Security & Invariant Tests:** Run air-gapped sandbox deployment with network egress blocked via iptables; verify 100% functionality.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :--- |
  | `EIV-CP-10-01` | 16-Mutation Suite Pass | 100% detection rate on 16 mutation test cases | Release gate blocked | `PLANNED` |
  | `EIV-CP-10-02` | 500-Fixture Benchmark | 0 false passes on corrupted files across 500 fixtures | Debug verification sensitivity | `PLANNED` |
  | `EIV-CP-10-03` | RBAC Isolation Gate | 0 unauthorized state changes across 7 defined roles | Fix role permission matrix | `PLANNED` |
  | `EIV-CP-10-04` | Air-Gap Deployment | Complete platform operates with 0 outbound network bytes | Release packaging rejected | `PLANNED` |
- **Acceptance Criteria:** 100% pass on mutation and benchmark suites; RBAC security validated; air-gapped container verified.
- **Exit Criteria:** Production-ready EIV capability integrated into PS-05 platform release.
- **Risks & Mitigations:** Hardware differences in field workstations affecting throughput. *Mitigation:* Auto-tuning chunk buffers based on system RAM.
- **Current Status:** `PLANNED`

---

## 20. EIV Master Requirement Traceability Matrix (EIV-01 through EIV-100)

| Req ID | Requirement Summary | PRD Reference | TRD Reference | Implementation Phase | Checkpoint ID | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **EIV-01** | CEIPL Platform Ownership: Primary ownership in CEIPL shared platform layer | PRD §19.7 | TRD §19.1 | **CEIPL-EIV-00** | `EIV-CP-00-01` | Automated Test / Audit | `PLANNED` |
| **EIV-02** | Non-Destructive Raw Bitstream Preservation: Zero alteration upon intake | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-02` | Automated Test / Audit | `PLANNED` |
| **EIV-03** | Engine-Independent Execution: Runs without media decoder dependencies | PRD §19.7 | TRD §19.1 | **CEIPL-EIV-01** | `EIV-CP-01-02` | Automated Test / Audit | `PLANNED` |
| **EIV-04** | Separation of Integrity from Authenticity: Distinct semantic output states | PRD §19.7 | TRD §18.9, §19.8 | **CEIPL-EIV-00** | `EIV-CP-00-03` | Automated Test / Audit | `PLANNED` |
| **EIV-05** | Zero Silent Repair: Rejection of automatic rehashing or silent overwriting | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-04** | `EIV-CP-05-05` | Automated Test / Audit | `PLANNED` |
| **EIV-06** | Universal Modality Support: Uniform intake of image, video, audio, PCAP | PRD §19.7 | TRD §19.1 | **CEIPL-EIV-01** | `EIV-CP-01-01` | Automated Test / Audit | `PLANNED` |
| **EIV-07** | Permanent UUIDv7 Evidence Identification: Time-sortable unique Evidence ID | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-01` | Automated Test / Audit | `PLANNED` |
| **EIV-08** | Name & Path Independence: Identity invariant to filename or folder changes | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-02` | Automated Test / Audit | `PLANNED` |
| **EIV-09** | Storage Key Decoupling: Identity decoupled from physical storage URN | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-02` | Automated Test / Audit | `PLANNED` |
| **EIV-10** | Algorithm-Independent Identity: Identity unaffected by algorithm upgrades | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-02` | Automated Test / Audit | `PLANNED` |
| **EIV-11** | Ten-Entity Entity Separation: Distinct IDs across Case, Evidence, File, etc. | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-03` | Automated Test / Audit | `PLANNED` |
| **EIV-12** | Duplicate Evidence Provenance Preservation: Separate custody for duplicate files | PRD §19.7 | TRD §18.5, §19.2 | **CEIPL-EIV-01** | `EIV-CP-01-03` | Automated Test / Audit | `PLANNED` |
| **EIV-13** | Storage-Level Deduplication Isolation: Shared blocks without merging metadata | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-04** | `EIV-CP-04-03` | Automated Test / Audit | `PLANNED` |
| **EIV-14** | Case Scoping & Tenant Isolation: Evidence strictly scoped to authorized Case ID | PRD §19.7 | TRD §19.14 | **CEIPL-EIV-01** | `EIV-CP-01-04` | Automated Test / Audit | `PLANNED` |
| **EIV-15** | Pre-Decode Streaming Hashing: Stream bytes to hasher before decoding | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-01` | Automated Test / Audit | `PLANNED` |
| **EIV-16** | Mandatory Dual-Hashing Pipeline: Concurrent SHA-256 and SHA3-512 calculation | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-01` | Automated Test / Audit | `PLANNED` |
| **EIV-17** | Secondary Algorithm Independence (SHA3-512): NIST FIPS 202 Keccak sponge digest | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-01` | Automated Test / Audit | `PLANNED` |
| **EIV-18** | Legacy Hash Segregation: MD5/SHA-1 barred as primary integrity references | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-01` | Automated Test / Audit | `PLANNED` |
| **EIV-19** | Bounded Memory Streaming Buffer: Memory consumption bounded to <= 64 MB | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-02` | Automated Test / Audit | `PLANNED` |
| **EIV-20** | Byte-Count Verification: Exact byte length verified against content-length | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-02` | Automated Test / Audit | `PLANNED` |
| **EIV-21** | Stream Interruption & Abort Cleanup: Safe cleanup on aborted network streams | PRD §19.7 | TRD §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-02` | Automated Test / Audit | `PLANNED` |
| **EIV-22** | Hash Computation Performance SLA: Sustained throughput >= 150 MB/s | PRD §19.7 | TRD §19.17 | **CEIPL-EIV-02** | `EIV-CP-02-03` | Automated Test / Audit | `PLANNED` |
| **EIV-23** | Strongly Typed Hash Result Contract: Pydantic v2 HashRecord serialization | PRD §19.7 | TRD §12.10, §19.2 | **CEIPL-EIV-02** | `EIV-CP-02-03` | Automated Test / Audit | `PLANNED` |
| **EIV-24** | Configurable Chunking Engine: Fixed-size 4MB or 16MB chunk slicing | PRD §19.7 | TRD §19.3 | **CEIPL-EIV-02** | `EIV-CP-02-04` | Automated Test / Audit | `PLANNED` |
| **EIV-25** | Deterministic Chunk Hashing: SHA-256 computed for each indexed chunk | PRD §19.7 | TRD §19.3 | **CEIPL-EIV-02** | `EIV-CP-02-04` | Automated Test / Audit | `PLANNED` |
| **EIV-26** | Merkle Tree Construction: Balanced binary tree with RFC 6962 prefixes | PRD §19.7 | TRD §19.3 | **CEIPL-EIV-02** | `EIV-CP-02-04` | Automated Test / Audit | `PLANNED` |
| **EIV-27** | Merkle Inclusion Proof Generation: Verifiable O(log N) inclusion proofs | PRD §19.7 | TRD §19.3 | **CEIPL-EIV-02** | `EIV-CP-02-04` | Automated Test / Audit | `PLANNED` |
| **EIV-28** | Partial File & Segment Verification: Verify specific byte ranges of CCTV/PCAP | PRD §19.7 | TRD §19.3 | **CEIPL-EIV-02** | `EIV-CP-02-04` | Automated Test / Audit | `PLANNED` |
| **EIV-29** | Whole-File Primacy Rule: Merkle trees supplement, never replace whole-file digest | PRD §19.7 | TRD §19.3 | **CEIPL-EIV-02** | `EIV-CP-02-04` | Automated Test / Audit | `PLANNED` |
| **EIV-30** | Versioned Evidence Manifest Schema: Comprehensive JSON manifest model | PRD §19.7 | TRD §12.10, §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-31** | RFC 8785 Canonical JSON Representation: JCS deterministic serialization | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-32** | Deterministic Key Ordering & UTF-8 Encoding: Standardized code-point sorting | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-33** | IEEE 754 Number Representation: Cross-platform floating point consistency | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-34** | Sensitive Data Exclusion Invariant: Zero private keys or passwords in manifests | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-35** | Manifest Versioning & Evolution: Backward-compatible schema evolution | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-36** | Manifest Immutability Post-Sealing: Sealed manifests permanently locked | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-37** | Manifest Fingerprint Computation: SHA-256 over canonical JCS bytes | PRD §19.7 | TRD §19.4 | **CEIPL-EIV-03** | `EIV-CP-03-01` | Automated Test / Audit | `PLANNED` |
| **EIV-38** | Detached Manifest Digital Signing: 64-byte Ed25519 signature over manifest | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-39** | Standards-Compliant Signature Algorithms: RFC 8032 Ed25519 support | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-40** | Secure Private Key Storage: OS Keystore (DPAPI/Keyring) or HSM integration | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-41** | Cryptographic Key Lifecycle Records: Immutable key registry and rotation logs | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-42** | Historical Signature Verification: Verification preserved across rotated keys | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-43** | Signer Authorization Verification: Key mapping to authorized officer roles | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-44** | Public Key & Certificate Embedding: Inclusion of public keys in export packages | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-08** | `EIV-CP-08-01` | Automated Test / Audit | `PLANNED` |
| **EIV-45** | Separation of Document vs Manifest Signatures: PAdES PDF vs Ed25519 distinct | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-46** | Key Revocation Enforcement: Immediate CRL check and signature invalidation | PRD §19.7 | TRD §19.5 | **CEIPL-EIV-03** | `EIV-CP-03-02` | Automated Test / Audit | `PLANNED` |
| **EIV-47** | RFC 3161 Timestamp Protocol Support: TSA client requesting TimeStampResp | PRD §19.7 | TRD §19.6 | **CEIPL-EIV-03** | `EIV-CP-03-03` | Automated Test / Audit | `PLANNED` |
| **EIV-48** | Message Imprint Verification: Assertion that token matches manifest digest | PRD §19.7 | TRD §19.6 | **CEIPL-EIV-03** | `EIV-CP-03-03` | Automated Test / Audit | `PLANNED` |
| **EIV-49** | TSA Certificate Chain & Policy Validation: Trust anchor and OID validation | PRD §19.7 | TRD §19.6 | **CEIPL-EIV-03** | `EIV-CP-03-03` | Automated Test / Audit | `PLANNED` |
| **EIV-50** | Seven-Tier Timestamp Disambiguation: Strict semantic separation of timestamps | PRD §19.7 | TRD §18.6, §19.6 | **CEIPL-EIV-03** | `EIV-CP-03-03` | Automated Test / Audit | `PLANNED` |
| **EIV-51** | Air-Gapped Offline Timestamp Mode: Local hardware clock labeled untrusted | PRD §19.7 | TRD §19.6 | **CEIPL-EIV-03** | `EIV-CP-03-04` | Automated Test / Audit | `PLANNED` |
| **EIV-52** | Deferred Timestamp Attestation: Queued TSA stamping upon station docking | PRD §19.7 | TRD §19.6 | **CEIPL-EIV-03** | `EIV-CP-03-04` | Automated Test / Audit | `PLANNED` |
| **EIV-53** | True WORM Storage Enforcement: Storage-enforced Write-Once vaults | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-01` | Automated Test / Audit | `PLANNED` |
| **EIV-54** | POSIX Local Filesystem WORM: 0400 read-only mode and chattr +i attribute | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-01` | Automated Test / Audit | `PLANNED` |
| **EIV-55** | S3 Object Lock Compliance Mode: Retention locked against deletion | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-02` | Automated Test / Audit | `PLANNED` |
| **EIV-56** | S3 Object Lock Governance Mode: Privileged bypass with audit logging | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-02` | Automated Test / Audit | `PLANNED` |
| **EIV-57** | Legal Hold Support: Indefinite retention locking for active litigation | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-04` | Automated Test / Audit | `PLANNED` |
| **EIV-58** | Seven Logical Storage Zones: Rigorous folder/bucket tier segregation | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-03` | Automated Test / Audit | `PLANNED` |
| **EIV-59** | Storage Administrator Misuse Mitigation: Audited storage command execution | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-03` | Automated Test / Audit | `PLANNED` |
| **EIV-60** | At-Rest Storage Encryption: AES-256-GCM encryption for stored exhibits | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-01` | Automated Test / Audit | `PLANNED` |
| **EIV-61** | Storage Immutability Verification Suite: Automated penetration test suite | PRD §19.7 | TRD §19.7 | **CEIPL-EIV-04** | `EIV-CP-04-01` | Automated Test / Audit | `PLANNED` |
| **EIV-62** | Twelve Lifecycle Verification Checkpoints: Mandatory hash checks across stages | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-05** | `EIV-CP-05-01` | Automated Test / Audit | `PLANNED` |
| **EIV-63** | Post-Write Readback Gate: Mandatory readback before unblocking downstream | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-05** | `EIV-CP-05-01` | Automated Test / Audit | `PLANNED` |
| **EIV-64** | Retrieval Verification Gate: In-memory hash check before passing to engines | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-05** | `EIV-CP-05-01` | Automated Test / Audit | `PLANNED` |
| **EIV-65** | Continuous Fixity Scheduling: Automated Celery rolling 30-day fixity audit | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-05** | `EIV-CP-05-02` | Automated Test / Audit | `PLANNED` |
| **EIV-66** | Fixity Job Throughput SLA: Background fixity auditing >= 200 MB/s | PRD §19.7 | TRD §19.17 | **CEIPL-EIV-05** | `EIV-CP-05-02` | Automated Test / Audit | `PLANNED` |
| **EIV-67** | Typed Verification Result Record: Pydantic v2 VerificationRunResult logging | PRD §19.7 | TRD §12.10, §19.8 | **CEIPL-EIV-05** | `EIV-CP-05-01` | Automated Test / Audit | `PLANNED` |
| **EIV-68** | Export Manifest Verification: Full package hash recalculation prior to export | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-08** | `EIV-CP-08-01` | Automated Test / Audit | `PLANNED` |
| **EIV-69** | Final Report Linkage Verification: Validate hashes in UFREDF certificates | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-09** | `EIV-CP-09-03` | Automated Test / Audit | `PLANNED` |
| **EIV-70** | Asynchronous Non-Blocking Fixity: Audits execute without UI degradation | PRD §19.7 | TRD §19.8 | **CEIPL-EIV-05** | `EIV-CP-05-02` | Automated Test / Audit | `PLANNED` |
| **EIV-71** | Automated Quarantine State Transition: Instant quarantine on hash mismatch | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-05** | `EIV-CP-05-03` | Automated Test / Audit | `PLANNED` |
| **EIV-72** | Fail-Closed Downstream Blocking: HTTP 423 Locked for quarantined items | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-05** | `EIV-CP-05-03` | Automated Test / Audit | `PLANNED` |
| **EIV-73** | Conflicting Version In-Place Preservation: Corrupted file kept as .corrupt | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-05** | `EIV-CP-05-04` | Automated Test / Audit | `PLANNED` |
| **EIV-74** | Automated Integrity Incident Logging: Structured IntegrityIncident records | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-05** | `EIV-CP-05-03` | Automated Test / Audit | `PLANNED` |
| **EIV-75** | Independent Backup Replica Verification: Validate replica against baseline | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-08** | `EIV-CP-08-03` | Automated Test / Audit | `PLANNED` |
| **EIV-76** | Verified Recovery Copy Deployment: Restored replica committed with audit log | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-08** | `EIV-CP-08-03` | Automated Test / Audit | `PLANNED` |
| **EIV-77** | Unrecoverable Corruption Escalation: Formal loss declaration if backups fail | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-08** | `EIV-CP-08-03` | Automated Test / Audit | `PLANNED` |
| **EIV-78** | Prohibition of Digest Inversion: Database constraints forbid overwriting hash | PRD §19.7 | TRD §19.9 | **CEIPL-EIV-04** | `EIV-CP-05-05` | Automated Test / Audit | `PLANNED` |
| **EIV-79** | Twenty-One Mandatory Custody Events: Full lifecycle event tracking | PRD §19.7 | TRD §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-01` | Automated Test / Audit | `PLANNED` |
| **EIV-80** | Strongly Typed Custody Event Schema: Pydantic v2 CustodyEventRecord | PRD §19.7 | TRD §12.10, §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-01` | Automated Test / Audit | `PLANNED` |
| **EIV-81** | Hash-Chained Event History: Cryptographic link E_i = H(Ev_i || E_i-1) | PRD §19.7 | TRD §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-01` | Automated Test / Audit | `PLANNED` |
| **EIV-82** | Strictly Monotonic Sequence Numbers: Gaps prohibited under concurrency | PRD §19.7 | TRD §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-02` | Automated Test / Audit | `PLANNED` |
| **EIV-83** | Tamper-Evident Ledger Auditing: Instant detection of edited historical rows | PRD §19.7 | TRD §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-03` | Automated Test / Audit | `PLANNED` |
| **EIV-84** | User Description vs Machine Data Separation: Examiner notes isolated from telemetry | PRD §19.7 | TRD §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-01` | Automated Test / Audit | `PLANNED` |
| **EIV-85** | Periodic Merkle Root Anchoring: Signed daily custody anchor blocks | PRD §19.7 | TRD §19.10 | **CEIPL-EIV-06** | `EIV-CP-06-04` | Automated Test / Audit | `PLANNED` |
| **EIV-86** | Distinct Derivative Artifact Identity: Unique UUIDv7 and hash per output | PRD §19.7 | TRD §19.11 | **CEIPL-EIV-07** | `EIV-CP-07-01` | Automated Test / Audit | `PLANNED` |
| **EIV-87** | Cryptographic Parent Binding: Strict parent exhibit ID and SHA-256 link | PRD §19.7 | TRD §19.11 | **CEIPL-EIV-07** | `EIV-CP-07-01` | Automated Test / Audit | `PLANNED` |
| **EIV-88** | Complete Transformation Audit Metadata: Tool name, version, CLI args logged | PRD §19.7 | TRD §19.11 | **CEIPL-EIV-07** | `EIV-CP-07-01` | Automated Test / Audit | `PLANNED` |
| **EIV-89** | Multi-Generational Lineage DAG: Recursive traversal back to original exhibit | PRD §19.7 | TRD §19.11 | **CEIPL-EIV-07** | `EIV-CP-07-04` | Automated Test / Audit | `PLANNED` |
| **EIV-90** | Package-Level Integrity Verification: Merkle root computed over multi-file export | PRD §19.7 | TRD §19.11 | **CEIPL-EIV-07** | `EIV-CP-07-03` | Automated Test / Audit | `PLANNED` |
| **EIV-91** | Path Traversal & Symlink Defense: Canonical relative paths, safe unzipping | PRD §19.7 | TRD §19.11 | **CEIPL-EIV-07** | `EIV-CP-07-02` | Automated Test / Audit | `PLANNED` |
| **EIV-92** | Standalone Portable Offline Verifier: Zero-PyPI Python verification script | PRD §19.7 | TRD §19.12 | **CEIPL-EIV-08** | `EIV-CP-08-01` | Automated Test / Audit | `PLANNED` |
| **EIV-93** | Fourteen Offline Verification Checks: Comprehensive 14-point audit in CLI | PRD §19.7 | TRD §19.12 | **CEIPL-EIV-08** | `EIV-CP-08-02` | Automated Test / Audit | `PLANNED` |
| **EIV-94** | Fifteen Dedicated REST API Endpoints: Versioned FastAPI routes with RBAC | PRD §19.7 | TRD §19.15 | **CEIPL-EIV-08** | `EIV-CP-08-04` | Automated Test / Audit | `PLANNED` |
| **EIV-95** | Asynchronous Celery Worker Integration: Dedicated background worker queue | PRD §19.7 | TRD §19.15 | **CEIPL-EIV-05** | `EIV-CP-05-02` | Automated Test / Audit | `PLANNED` |
| **EIV-96** | OpenAPI 3.1 & TypeScript Contract Sync: Synchronized Pydantic models & TS types | PRD §19.7 | TRD §12.10, §19.15 | **CEIPL-EIV-08** | `EIV-CP-08-04` | Automated Test / Audit | `PLANNED` |
| **EIV-97** | Seven-Tier Role-Based Access Control: Strict separation of Operator, Custodian | PRD §19.7 | TRD §19.14 | **CEIPL-EIV-10** | `EIV-CP-10-03` | Automated Test / Audit | `PLANNED` |
| **EIV-98** | Section 63 BSA / 65B IEA Dossier Assembly: Statutory evidence schedule PDF | PRD §19.7 | TRD §19.13 | **CEIPL-EIV-09** | `EIV-CP-09-02` | Automated Test / Audit | `PLANNED` |
| **EIV-99** | Five-Hundred-Fixture Verification Benchmark: 100% detection on 500 test fixtures | PRD §19.7 | TRD §19.17 | **CEIPL-EIV-10** | `EIV-CP-10-02` | Automated Test / Audit | `PLANNED` |
| **EIV-100** | Air-Gapped Packaging & Security Hardening: Docker deployment with zero egress | PRD §19.7 | TRD §19.17 | **CEIPL-EIV-10** | `EIV-CP-10-04` | Automated Test / Audit | `PLANNED` |
---

## 21. Dedicated Unified Forensic Evidence Dashboard Engineering Playbook (UFD-A0 through UFD-A11)

> **Document Status:** `CANONICAL ENGINEERING PLAYBOOK` — Dedicated engineering tasks, deliverables, verification gates, and checkpoints established for the Unified Forensic Evidence Dashboard & Examiner Workbench. Directly operationalizes requirements `UFD-01` through `UFD-100` and deepens Platform Phase 8.

```mermaid
flowchart LR
    UFD_A0["UFD-A0\nUX Discovery"] --> UFD_A1["UFD-A1\nDesign System"]
    UFD_A1 --> UFD_A2["UFD-A2\nAuth & RBAC"]
    UFD_A2 --> UFD_A3["UFD-A3\nEvidence Inventory"]
    UFD_A3 --> UFD_A4["UFD-A4\nModality Workspaces"]
    UFD_A4 --> UFD_A5["UFD-A5\nFindings Review"]
    UFD_A5 --> UFD_A6["UFD-A6\nTimeline & Geo"]
    UFD_A6 --> UFD_A7["UFD-A7\nIntegrity & CDVF"]
    UFD_A7 --> UFD_A8["UFD-A8\nUFREDF Reports"]
    UFD_A8 --> UFD_A9["UFD-A9\nSearch & Queue"]
    UFD_A9 --> UFD_A10["UFD-A10\nSecurity & WCAG"]
    UFD_A10 --> UFD_A11["UFD-A11\nE2E Validation"]
```

---

### Phase UFD-A0: Repository and UX Architecture Discovery

- **Objective:** Audit the complete PS-05 backend and frontend repository to map existing FastAPI endpoints, Celery workers, and React/TypeScript components, establishing strict boundaries to guarantee that UFD acts purely as an aggregation and presentation tier without duplicating backend detection logic or storage vaults.
- **Prerequisites:** Platform Phase 0 baseline completed; CEIPL, CMMS, CSTV, AIF, AURAS, VISTA, ONTF, CDVF, and UFREDF API contracts documented.
- **Scope:** Complete API inventory, data flow mapping, and architectural boundary definition across all 10 integrated forensic subsystems.
- **Detailed Tasks:**
  1. Map all existing FastAPI routes across CEIPL, CMMS, CSTV, AIF, AURAS, VISTA, ONTF, CDVF, and UFREDF into an OpenAPI 3.1 aggregator schema.
  2. Document database boundaries confirming that UFD creates zero duplicate tables for master evidence, metadata, or model checkpoints.
  3. Formulate the Backend-for-Frontend (BFF) aggregation pattern with isolated circuit breakers and strict fallback timeouts.
  4. Establish zero-cloud offline constraints, verifying that all client dependencies, fonts, and map assets can be bundled locally.
- **Dependencies:** Platform Phase 0, CEIPL-EIV-00, CDVF-A0.
- **Deliverables:** UFD Architectural Discovery Manifest, Subsystem Integration Map, Zero-Duplication Boundary Contract.
- **Unit Tests:** `test_subsystem_api_coverage()`, `test_zero_duplicate_table_declarations()`.
- **Integration Tests:** `test_bff_subsystem_reachability()`, `test_circuit_breaker_isolation()`.
- **Security Tests:** `test_airgap_dependency_check()`, `test_no_external_cdns()`.
- **Accessibility Tests:** Initial WCAG 2.2 AA token & semantic HTML baseline specification.
- **Performance Tests:** Baseline discovery query benchmark ($\le 50\text{ms}$).
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-00-01` | All 10 backend subsystems mapped with zero duplicated domain algorithms | `PLANNED` |
  | `UFD-CP-00-02` | Air-gapped dependency tree verified with zero outbound network calls | `PLANNED` |
- **Acceptance Criteria:** Architectural boundary signed off; 100% of subsystem integration contracts validated.
- **Exit Criteria:** Zero duplicate service implementations; discovery manifest committed.
- **Risks & Mitigations:** Risk of API contract drift mitigated by generating Pydantic v2 schemas directly from backend source models.
- **Current Status:** `PLANNED`

---

### Phase UFD-A1: Design System and Navigation Framework

- **Objective:** Develop a high-density, forensic-grade UI component system and navigation framework complying with WCAG 2.2 Level AA standards, featuring non-colour dependent status indicators, semantic dark mode, and case-scoped routing.
- **Prerequisites:** Phase UFD-A0 discovery completed.
- **Scope:** Application shell, navigation router, breadcrumbs, geometric status indicators, typography, and layout tokens.
- **Detailed Tasks:**
  1. Implement the UFD application shell with collapsible sidebar navigation, persistent active-case header, and breadcrumbs.
  2. Implement semantic status tokens pairing distinct colors with text and geometric iconography (Green Circle for `VERIFIED`, Amber Triangle for `WARNING`, Red Octagon for `FAILED`, Purple Rhombus for `INCONCLUSIVE`).
  3. Build high-density data table components supporting server-side pagination, sorting, column toggling, and keyboard navigation.
  4. Implement an accessible focus indicator ring ($\ge 3:1$ contrast) and skip-to-content navigation links.
- **Dependencies:** Phase UFD-A0.
- **Deliverables:** UFD UI Design System Library, React Router Navigation Shell, Geometric Status Token Engine.
- **Unit Tests:** `test_status_badge_icon_rendering()`, `test_table_pagination_logic()`.
- **Integration Tests:** `test_route_preservation_on_page_refresh()`, `test_breadcrumb_navigation_flow()`.
- **Security Tests:** `test_xss_sanitization_in_labels()`, `test_dompurify_token_sanitization()`.
- **Accessibility Tests:** Automated Axe-core audit (0 violations); keyboard tab order validation.
- **Performance Tests:** Application shell initial render $\le 1.2\text{s}$ First Contentful Paint.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-01-01` | Semantic design tokens pair color with geometric shapes and text labels | `PLANNED` |
  | `UFD-CP-01-02` | Zero Axe-core accessibility violations on all core shell components | `PLANNED` |
- **Acceptance Criteria:** Shell operable via keyboard alone; contrast ratio $\ge 4.5:1$ across all text elements.
- **Exit Criteria:** Design system storybook rendered locally; navigation framework verified.
- **Risks & Mitigations:** Visual clutter mitigated by establishing strict component spacing and typography tokens.
- **Current Status:** `PLANNED`

---

### Phase UFD-A2: Authentication, RBAC and Case Workspace

- **Objective:** Implement role-aware case management supporting nine forensic practitioner roles, PostgreSQL Row-Level Security (RLS), and a multi-signature dual-control engine for sensitive operational overrides.
- **Prerequisites:** Phase UFD-A1 navigation framework.
- **Scope:** User authentication, JWT claims validation, case creation wizard, case overview dashboard, and dual-control workflow.
- **Detailed Tasks:**
  1. Implement FastAPI JWT authentication guard validating user role, session expiry, and air-gap token signatures.
  2. Implement PostgreSQL Row-Level Security (RLS) policies scoping all case queries to authorized case members.
  3. Build the case creation wizard capturing legal reference numbers, jurisdiction, priority, and assigned examiners.
  4. Build the Case Overview dashboard displaying backend-calculated statistics (evidence counts, fixity status, pending jobs).
  5. Implement the dual-control authorization engine for quarantine release and report issuance (`ufd_dual_control_requests`).
- **Dependencies:** Phase UFD-A1, CEIPL-EIV-10.
- **Deliverables:** RBAC Gatekeeper Middleware, Case Management Workspace, Dual-Control Multi-Sig Engine.
- **Unit Tests:** `test_case_create_validation()`, `test_dual_control_token_generation()`.
- **Integration Tests:** `test_case_isolation_across_different_users()`, `test_dual_control_two_actor_workflow()`.
- **Security Tests:** `test_unauthorized_case_access_returns_403()`, `test_jwt_tampering_rejection()`.
- **Accessibility Tests:** Form input label association (`htmlFor`), accessible error announcements via `aria-describedby`.
- **Performance Tests:** Case overview load time $\le 500\text{ms}$ on 10,000-case database.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-02-01` | PostgreSQL RLS strictly prevents cross-case data leakage | `PLANNED` |
  | `UFD-CP-02-02` | Dual-control actions require valid cryptographic sign-offs from two distinct roles | `PLANNED` |
- **Acceptance Criteria:** Zero IDOR vulnerabilities; case creation and dual-control workflows fully operational.
- **Exit Criteria:** RBAC test matrix passes 100%; dual-control challenge-response verified.
- **Risks & Mitigations:** Session hijacking mitigated by HTTP-only cookies, SameSite=Strict, and 30-minute idle timeouts.
- **Current Status:** `PLANNED`

---

### Phase UFD-A3: Evidence Inventory and Evidence Detail

- **Objective:** Build a unified multi-modal evidence inventory and detail workspace integrating CEIPL fixity statuses, WORM vault paths, CMMS metadata, and derivative artefact Merkle DAG lineages.
- **Prerequisites:** Phase UFD-A2 case management.
- **Scope:** Evidence intake registry, multi-modal inventory table, evidence detail workspace, fixity history, and lineage DAG.
- **Detailed Tasks:**
  1. Build the multi-modal evidence inventory table supporting Image, Audio, Video, CCTV, PCAP, Sidecar, and Geotrack filters.
  2. Implement real-time CEIPL fixity status indicators (Pre-write SHA-256, Post-write readback SHA-256, WORM compliance).
  3. Build the Evidence Detail workspace displaying container metadata, acquisition details, and file size metrics.
  4. Integrate an interactive SVG/Canvas Merkle DAG visualizer displaying derivative artefact lineage originating from parent exhibits.
  5. Enforce read-only evidence access with controlled backend file delivery, preventing direct filesystem path disclosure.
- **Dependencies:** Phase UFD-A2, CEIPL-EIV-07, CMMS-A9.
- **Deliverables:** Evidence Inventory Component, Evidence Detail Viewport, Merkle DAG Lineage Renderer.
- **Unit Tests:** `test_evidence_category_filtering()`, `test_merkle_dag_node_generation()`.
- **Integration Tests:** `test_evidence_intake_to_inventory_pipeline()`, `test_fixity_status_display()`.
- **Security Tests:** `test_path_traversal_prevention_in_file_viewer()`, `test_no_internal_storage_path_leakage()`.
- **Accessibility Tests:** Accessible table row headers (`scope="row"`), keyboard selection of lineage DAG nodes.
- **Performance Tests:** Inventory pagination $\le 300\text{ms}$ across 5,000 exhibit records.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-03-01` | Evidence acquisition timestamp strictly distinguished from filesystem mtime | `PLANNED` |
  | `UFD-CP-03-02` | Derivative artefacts visibly link to parent exhibit SHA-256 in Merkle DAG | `PLANNED` |
- **Acceptance Criteria:** Inventory accurately reflects CEIPL fixity; Merkle DAG correctly illustrates exhibit derivation.
- **Exit Criteria:** Evidence detail queries pass latency budgets; zero direct storage path exposure.
- **Risks & Mitigations:** Large inventory rendering slowdowns mitigated by virtualized windowing (React Virtual).
- **Current Status:** `PLANNED`

---

### Phase UFD-A4: Modality-Specific Examiner Workspaces

- **Objective:** Implement specialized examiner viewports tailored to the physical characteristics of each evidentiary medium: AIF (Image), AURAS (Audio), VISTA (Video/CCTV), and ONTF (Offline Network PCAP).
- **Prerequisites:** Phase UFD-A3 evidence detail.
- **Scope:** Image dual-canvas viewer, WebAudio spectrogram, frame-accurate video scrubber, and PCAP flow table.
- **Detailed Tasks:**
  1. Build the AIF dual-canvas synchronized viewer supporting locked zoom ($10\%\text{--}3200\%$), ELA overlays, and manipulation masks.
  2. Build the AURAS audio workspace with interactive Mel-spectrogram, Silero VAD segments, speaker diarization, and splice markers.
  3. Build the VISTA video workspace with frame-accurate scrubber, PTS/DTS timeline, B-frame decode order flags, and CCTV sidecars.
  4. Build the ONTF offline network inspector displaying IP 5-tuple flow hierarchies, packet timelines, and PII payload redaction.
  5. Implement strict playback safeguards: zero autoplay, clamped audio decibel limits, and derived media watermarking.
- **Dependencies:** Phase UFD-A3, AIF-IML-10, AURAS-AESL-10, VISTA-CFI-09, ONTF-A13.
- **Deliverables:** AIF Dual-Canvas Viewport, AURAS WebAudio Viewport, VISTA Scrubber Viewport, ONTF Flow Table.
- **Unit Tests:** `test_dual_canvas_zoom_sync()`, `test_pts_dts_scrubber_calculation()`, `test_pcap_flow_aggregation()`.
- **Integration Tests:** `test_image_overlay_rendering()`, `test_spectrogram_stream_fetch()`, `test_video_frame_stepping()`.
- **Security Tests:** `test_zero_autoplay_enforcement()`, `test_pcap_pii_redaction_rules()`.
- **Accessibility Tests:** Keyboard scrubber shortcuts (`Left/Right Arrow`, `Space`), tabular alternatives for spectrogram data (`Alt+T`).
- **Performance Tests:** Video frame step latency $\le 50\text{ms}$; spectrogram STFT generation $\le 200\text{ms}$ for 10-minute file.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-04-01` | Master exhibit pixels/samples are never mutated by viewport annotations | `PLANNED` |
  | `UFD-CP-04-02` | Normal video B-frame decode reordering is explicitly handled without false alarms | `PLANNED` |
- **Acceptance Criteria:** All four modality viewports execute smoothly without memory leaks or audio autoplay.
- **Exit Criteria:** Modality viewports validated against standardized forensic sample exhibits.
- **Risks & Mitigations:** Browser memory pressure with 4K video mitigated by progressive Range request streaming.
- **Current Status:** `PLANNED`

---

### Phase UFD-A5: Findings and Examiner Review

- **Objective:** Aggregate multi-engine forensic findings into a unified, traceable inventory supporting a 10-state review lifecycle, uncalibrated score watermarks, and cryptographically signed examiner annotations.
- **Prerequisites:** Phase UFD-A4 modality viewports.
- **Scope:** Findings inventory, finding detail workspace, 10-state lifecycle engine, examiner annotation editor, and score calibration tags.
- **Detailed Tasks:**
  1. Build the unified findings inventory aggregating outputs from AIF, AURAS, VISTA, ONTF, and CDVF with severity badges.
  2. Implement strict score semantics: raw logits, calibrated probabilities, and OOD triggers are clearly differentiated.
  3. Build the finding detail workspace displaying detector identity, model checkpoint hash, input parameters, and limitations.
  4. Implement the 10-state finding review state machine (`NEW` through `REVIEW_COMPLETED` and `SUPERSEDED`).
  5. Build the examiner annotation editor recording methodology notes, alternative hypotheses, and signed adjudications.
- **Dependencies:** Phase UFD-A4, CDVF-A11.
- **Deliverables:** Unified Findings Inventory, Finding Detail Workspace, 10-State Review Engine, Examiner Annotation Ledger.
- **Unit Tests:** `test_score_semantic_formatting()`, `test_finding_state_machine_transitions()`.
- **Integration Tests:** `test_subsystem_finding_ingestion()`, `test_annotation_cryptographic_signing()`.
- **Security Tests:** `test_annotation_immutability_no_silent_edits()`, `test_xss_in_examiner_notes()`.
- **Accessibility Tests:** Aria announcements on state changes; high contrast for severity badges.
- **Performance Tests:** Findings list rendering $\le 250\text{ms}$ across 2,000 finding items.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-05-01` | Uncalibrated model scores are watermarked and never labeled as probabilities | `PLANNED` |
  | `UFD-CP-05-02` | Examiner annotations are append-only with immutable historical revision logs | `PLANNED` |
- **Acceptance Criteria:** 10-state lifecycle fully enforced; zero silent mutation of inconclusive results.
- **Exit Criteria:** Review workflow verified with certified examiner test accounts.
- **Risks & Mitigations:** Examiner annotation collisions prevented via optimistic locking with revision sequence numbers.
- **Current Status:** `PLANNED`

---

### Phase UFD-A6: Unified Timeline and Geospatial View

- **Objective:** Integrate CSTV multi-source temporal verification into an interactive cross-source timeline scrubber and embed AIF-GEO offline geospatial mapping with uncertainty bounding ellipses.
- **Prerequisites:** Phase UFD-A5 findings review.
- **Scope:** Multi-track timeline scrubber, clock drift regression visualizer, offline Leaflet/MapLibre map, and spatial conflict alerts.
- **Detailed Tasks:**
  1. Build the multi-track CSTV timeline scrubber displaying synchronized event intervals from Image, Audio, Video, CCTV, and PCAP.
  2. Implement dual-timestamp display: raw container timestamps are shown alongside CSTV-corrected estimates with drift curves $\delta_i(t)$.
  3. Implement temporal anomaly markers flagging out-of-order frames, NTP desynchronization, and recorder clock resets.
  4. Build the offline geospatial workspace rendering EXIF/sidecar coordinates with HDOP/VDOP uncertainty bounding ellipses.
  5. Enforce non-causality disclaimers: proximity of events on the timeline is explicitly disclaimed from implying causation.
- **Dependencies:** Phase UFD-A5, CSTV-A10, AIF-GEO-10.
- **Deliverables:** CSTV Unified Timeline Scrubber, Clock Drift Visualizer, AIF-GEO Map Canvas.
- **Unit Tests:** `test_clock_drift_delta_t_rendering()`, `test_uncertainty_ellipse_geometry()`.
- **Integration Tests:** `test_timeline_sync_across_multiple_exhibits()`, `test_map_marker_binding_to_image()`.
- **Security Tests:** `test_offline_map_zero_external_tile_requests()`, `test_coordinate_precision_sanitization()`.
- **Accessibility Tests:** Accessible table view of timeline events (`Alt+T`); keyboard scrubbing across event nodes.
- **Performance Tests:** Timeline query and layout $\le 350\text{ms}$ for 1,000 multi-source events.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-06-01` | Corrected timestamps are never displayed without their raw reference values | `PLANNED` |
  | `UFD-CP-06-02` | Map markers indicate recorded metadata claims, not verified ground truth | `PLANNED` |
- **Acceptance Criteria:** Multi-track timeline accurately reflects CSTV models; offline map renders with zero network egress.
- **Exit Criteria:** Clock drift regression and geospatial uncertainty validated across multi-camera test fixtures.
- **Risks & Mitigations:** Large timeline performance degradation prevented via event clustering and timeline windowing.
- **Current Status:** `PLANNED`

---

### Phase UFD-A7: Integrity and Cross-Modal Workspaces

- **Objective:** Implement the CEIPL integrity audit workspace with instant quarantine lockouts and the CDVF cross-modal correlation workspace enforcing the anti-averaging invariant and 7-code conflict taxonomy.
- **Prerequisites:** Phase UFD-A6 timeline and geospatial.
- **Scope:** CEIPL fixity log, quarantine lockout banner, CDVF cross-modal matrix, lip-sync mismatch inspector, and OOD cards.
- **Detailed Tasks:**
  1. Build the CEIPL integrity workspace displaying pre/post-write SHA-256 hashes, WORM vault status, and Merkle custody chains.
  2. Implement the full quarantine lockout banner: any exhibit failing fixity disables analysis tools and triggers audit alerts.
  3. Build the CDVF cross-modal correlation matrix visualizing audio-visual correspondence without composite score averaging.
  4. Implement the 7-code conflict taxonomy display (`CORROBORATED` through `CONFLICTING` and `INCONCLUSIVE`).
  5. Build the Inconclusive Reason breakdown card highlighting OOD boundaries, signal degradation, and compression artefacts.
- **Dependencies:** Phase UFD-A6, CEIPL-EIV-05, CDVF-A11.
- **Deliverables:** CEIPL Fixity Audit Viewport, Quarantine Lockout Engine, CDVF Cross-Modal Matrix Viewport.
- **Unit Tests:** `test_quarantine_lockout_triggers()`, `test_conflict_taxonomy_code_mapping()`.
- **Integration Tests:** `test_hash_failure_to_lockout_propagation()`, `test_cdvf_correlation_matrix_load()`.
- **Security Tests:** `test_quarantine_bypass_prevention_at_api_level()`, `test_merkle_chain_tamper_detection()`.
- **Accessibility Tests:** High-contrast quarantine alerts (`aria-live="assertive"`); non-colour conflict taxonomy badges.
- **Performance Tests:** Fixity audit verification response $\le 100\text{ms}$.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-07-01` | Integrity failures trigger an un-dismissible quarantine lockout across all tools | `PLANNED` |
  | `UFD-CP-07-02` | Cross-modal agreement is never displayed as affirmative proof of authenticity | `PLANNED` |
- **Acceptance Criteria:** Quarantine locks out compromised exhibits immediately; CDVF matrix preserves separate modality findings.
- **Exit Criteria:** Hash failure injection tests trigger quarantine; cross-modal conflicts render clearly.
- **Risks & Mitigations:** False positive fixity alarms prevented via pre-readback hash verification double-checks.
- **Current Status:** `PLANNED`

---

### Phase UFD-A8: UFREDF Report and Review Workflow

- **Objective:** Integrate UFREDF statutory report generation into an examiner review workspace supporting Section 65B IEA and Section 63 BSA dossier previews, technical review gates, and dual-signature courtroom issuance.
- **Prerequisites:** Phase UFD-A7 integrity and cross-modal.
- **Scope:** Report workspace, dossier PDF/A-1b preview, technical review sign-off, and dual-control issuance workflow.
- **Detailed Tasks:**
  1. Build the Report workspace displaying report lifecycle states (`DRAFT` through `APPROVED`, `SIGNED`, and `ISSUED`).
  2. Implement an in-browser PDF/A-1b preview engine (PDF.js) rendering official UFREDF dossier snapshots.
  3. Build the Technical Review approval panel allowing `ROLE-TECHREV` to verify methodology, bounds, and limitations.
  4. Implement the dual-control statutory issuance workflow requiring independent Ed25519 signatures from `ROLE-EXAMINER` and `ROLE-REPREV`.
  5. Guarantee zero client-side report assembly: PDF rendering, hashing, and digital signing remain strictly executed by UFREDF.
- **Dependencies:** Phase UFD-A7, UFREDF-A5, CEIPL-EIV-09.
- **Deliverables:** Report Workspace Viewport, Dossier Preview Engine, Dual-Signoff Issuance Modal.
- **Unit Tests:** `test_report_lifecycle_state_transitions()`, `test_dual_control_issuance_validation()`.
- **Integration Tests:** `test_report_draft_to_issued_pipeline()`, `test_pdf_preview_snapshot_fetch()`.
- **Security Tests:** `test_unauthorized_issuance_prevention()`, `test_ed25519_signature_verification()`.
- **Accessibility Tests:** Accessible PDF preview controls; accessible approval confirmation dialogs.
- **Performance Tests:** 50-page PDF/A-1b dossier preview render $\le 1.5\text{s}$.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-08-01` | Statutory dossier issuance strictly requires dual sign-off from Examiner and Reviewer | `PLANNED` |
  | `UFD-CP-08-02` | Dossier PDFs are compiled exclusively by the UFREDF backend service | `PLANNED` |
- **Acceptance Criteria:** Reports cannot be issued unilaterally; PDF preview matches formal archival standards.
- **Exit Criteria:** End-to-end report issuance lifecycle executed successfully with two distinct test keys.
- **Risks & Mitigations:** Dossier compilation timeouts mitigated by asynchronous Celery generation with progress polling.
- **Current Status:** `PLANNED`

---

### Phase UFD-A9: Search, Notifications and Task Queue

- **Objective:** Deploy case-scoped full-text search, WebSocket/polling notifications, and an examiner task management queue with zero cross-case data leakage.
- **Prerequisites:** Phase UFD-A8 report workflow.
- **Scope:** Case-scoped search engine, notification dispatch, review task queue, and task reassignment modal.
- **Detailed Tasks:**
  1. Implement case-scoped full-text search indexing Case IDs, Evidence IDs, filenames, and finding IDs via PostgreSQL full-text search.
  2. Enforce zero search leakage: search queries and autocomplete results are strictly filtered by the user's active case permissions.
  3. Implement the notification dispatch system alerting examiners to job completions, fixity failures, and review assignments.
  4. Build the Prioritized Review Queue displaying unassigned evidence, pending reviews, and urgent integrity incidents.
  5. Build task assignment and reassignment modals with audit trail logging.
- **Dependencies:** Phase UFD-A8.
- **Deliverables:** Case-Scoped Search Component, Notification Center, Prioritized Review Queue Viewport.
- **Unit Tests:** `test_case_scoped_search_filter()`, `test_review_task_priority_sorting()`.
- **Integration Tests:** `test_notification_event_delivery()`, `test_task_assignment_to_examiner()`.
- **Security Tests:** `test_zero_cross_case_leakage_in_search_autocomplete()`, `test_search_sanitization_no_sql_injection()`.
- **Accessibility Tests:** `aria-live="polite"` for non-urgent notifications; accessible task tables.
- **Performance Tests:** Search query response $\le 150\text{ms}$ across 50,000 indexed case entities.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-09-01` | Search autocomplete never discloses the existence of cases outside caller's scope | `PLANNED` |
  | `UFD-CP-09-02` | Notifications strictly deliver verified backend event records with zero client fabrication | `PLANNED` |
- **Acceptance Criteria:** Search fully isolated per case; review queue correctly dispatches tasks by role.
- **Exit Criteria:** Search security audit passes; notification engine operates reliably under air-gap conditions.
- **Risks & Mitigations:** WebSocket connection drops mitigated by automatic fallback to exponential backoff polling.
- **Current Status:** `PLANNED`

---

### Phase UFD-A10: Security, Accessibility and Performance Hardening

- **Objective:** Execute comprehensive security audits (OWASP ASVS v4.0.3 Level 2), WCAG 2.2 AA accessibility verification, and air-gapped performance optimization across the entire workbench.
- **Prerequisites:** Phase UFD-A9 search and notifications.
- **Scope:** Penetration testing, Content Security Policy (CSP), manual screen-reader testing, keyboard operability, and latency audits.
- **Detailed Tasks:**
  1. Audit and enforce OWASP ASVS v4.0.3 Level 2 controls: strict CSP headers, anti-CSRF tokens, and DOMPurify sanitization.
  2. Conduct comprehensive manual keyboard navigation testing across all viewports, ensuring zero mouse dependency.
  3. Conduct screen-reader testing (NVDA / JAWS) verifying semantic table headers, live regions, and alternative media tables.
  4. Execute benchmark latency audits verifying that all operations satisfy the hardware profile SLAs defined in TRD §20.17.
  5. Verify 100% offline air-gap execution: confirm zero failed DNS lookups, blocked external resources, or hardcoded cloud URLs.
- **Dependencies:** Phase UFD-A9.
- **Deliverables:** OWASP ASVS Level 2 Verification Report, WCAG 2.2 AA Compliance Audit, Air-Gap Validation Seal.
- **Unit Tests:** `test_csp_header_enforcement()`, `test_xss_payload_vectors_in_all_inputs()`.
- **Integration Tests:** `test_session_timeout_and_invalidation()`, `test_complete_keyboard_navigation_flow()`.
- **Security Tests:** Full OWASP ASVS automated and manual penetration test suite (0 High/Critical findings).
- **Accessibility Tests:** Manual NVDA screen-reader audit; 100% WCAG 2.2 AA success criteria satisfaction.
- **Performance Tests:** System-wide benchmark suite execution verifying all latency budgets in TRD §20.17.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-10-01` | Zero OWASP ASVS Level 2 High or Critical vulnerabilities verified | `PLANNED` |
  | `UFD-CP-10-02` | 100% of interactive controls operable via keyboard alone with visible focus rings | `PLANNED` |
- **Acceptance Criteria:** Security, accessibility, and performance gates completely satisfied on air-gapped test rigs.
- **Exit Criteria:** Official compliance audit certificates compiled into release dossier.
- **Risks & Mitigations:** Browser engine discrepancies mitigated by testing across Chromium, Firefox, and WebKit runtimes.
- **Current Status:** `PLANNED`

---

### Phase UFD-A11: End-to-End Validation and Release Readiness

- **Objective:** Validate the integrated workbench across seven end-to-end investigation scenarios, verifying evidence integrity, modality-specific analysis, cross-modal correlation, and courtroom dossier issuance.
- **Prerequisites:** Phase UFD-A10 security and accessibility hardening.
- **Scope:** 7 E2E acceptance scenarios, multi-examiner load testing, air-gapped container packaging, and release sign-off.
- **Detailed Tasks:**
  1. Execute Scenario 1 (Image Investigation): Case creation $\to$ image registration $\to$ AIF dual-canvas $\to$ IMLF mask annotation.
  2. Execute Scenario 2 (Audio Investigation): Audio intake $\to$ AURAS spectrogram $\to$ speech diarization $\to$ AESL splice review.
  3. Execute Scenario 3 (CCTV Investigation): Video intake $\to$ VISTA frame scrubber $\to$ PTS cadence $\to$ timestamp overlay audit.
  4. Execute Scenario 4 (Cross-Modal Investigation): Multi-source case $\to$ CDVF correlation matrix $\to$ conflict review $\to$ DAG inspection.
  5. Execute Scenario 5 (Integrity Incident): Corrupted file injection $\to$ CEIPL fixity failure $\to$ immediate quarantine lockout verification.
  6. Execute Scenario 6 (Report Preparation): Validated findings $\to$ UFREDF dossier compilation $\to$ dual-control issuance sign-off.
  7. Execute Scenario 7 (Permission Denial): Manually crafted unauthorized API request $\to$ 403 Forbidden $\to$ audit log entry.
- **Dependencies:** Phase UFD-A10, Platform Phase 9.
- **Deliverables:** Integrated UFD Release Bundle, 7-Scenario E2E Verification Report, Release Sign-Off Dossier.
- **Unit Tests:** `test_e2e_scenario_runner()`.
- **Integration Tests:** Full automated multi-user investigation lifecycle test suite.
- **Security Tests:** Re-validation of audit trail immutability and dual-control sign-offs across all 7 scenarios.
- **Accessibility Tests:** Final end-to-end user journey accessibility sign-off.
- **Performance Tests:** Multi-examiner concurrent load test (20 concurrent examiners, zero SLA violations).
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFD-CP-11-01` | All seven end-to-end forensic acceptance scenarios execute with 100% success rate | `PLANNED` |
  | `UFD-CP-11-02` | Release bundle packages 100% locally with zero external network dependencies | `PLANNED` |
- **Acceptance Criteria:** All acceptance criteria satisfied; certified forensic examiner team sign-off obtained.
- **Exit Criteria:** Production release bundle verified; canonical documentation finalized.
- **Risks & Mitigations:** Production deployment regressions prevented via automated Docker container smoke tests.
- **Current Status:** `PLANNED`

---

## 22. UFD Master Requirement Traceability Matrix (UFD-01 through UFD-100)

| Req ID | Requirement Focus | PRD Ref | TRD Ref | Planned Phase | Checkpoint ID | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **UFD-01** | Shared Presentation & Workflow Layer Boundary | PRD §20.6 | TRD §20.1 | `UFD-A0` | `UFD-CP-00-01` | Architecture Audit | `PLANNED` |
| **UFD-02** | Zero Duplicate Forensic Detection Algorithms | PRD §20.6 | TRD §20.1 | `UFD-A0` | `UFD-CP-00-01` | Code Inspection | `PLANNED` |
| **UFD-03** | CEIPL Authoritative Master Evidence Storage | PRD §20.6 | TRD §20.1 | `UFD-A0` | `UFD-CP-00-01` | Storage Contract Test | `PLANNED` |
| **UFD-04** | Subsystem Sovereignty for Technical Findings | PRD §20.6 | TRD §20.1 | `UFD-A0` | `UFD-CP-00-01` | Schema Validation | `PLANNED` |
| **UFD-05** | Finding Traceability to Exhibit & Activity UUID| PRD §20.6 | TRD §20.1 | `UFD-A0` | `UFD-CP-00-01` | Lineage Graph Audit | `PLANNED` |
| **UFD-06** | Honest Representation of Data Freshness & Gaps | PRD §20.6 | TRD §20.11 | `UFD-A1` | `UFD-CP-01-01` | UI State Test | `PLANNED` |
| **UFD-07** | Nine Formal Forensic Practitioner Roles | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-01` | RBAC Matrix Test | `PLANNED` |
| **UFD-08** | Case-Level Security & PostgreSQL RLS Scoping | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-01` | Database Security Test | `PLANNED` |
| **UFD-09** | Separation of Evidence and Admin Access | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-01` | Privilege Escalation Test | `PLANNED` |
| **UFD-10** | Dual-Control Custody & Quarantine Overrides | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-02` | Multi-Sig Workflow Test | `PLANNED` |
| **UFD-11** | Dual-Control Courtroom Report Issuance | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-02` | Cryptographic Sign Test | `PLANNED` |
| **UFD-12** | Backend Enforcement of All Role Permissions | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-01` | REST API Penetration Test | `PLANNED` |
| **UFD-13** | Immutable Audit Trail of Privileged Actions | PRD §20.6 | TRD §20.3 | `UFD-A2` | `UFD-CP-02-02` | Audit Log Integrity Test | `PLANNED` |
| **UFD-14** | Live Backend-Calculated Dashboard Metrics | PRD §20.6 | TRD §20.11 | `UFD-A1` | `UFD-CP-01-01` | Database Query Audit | `PLANNED` |
| **UFD-15** | Zero Hardcoded Metrics or Mock Numbers | PRD §20.6 | TRD §20.11 | `UFD-A1` | `UFD-CP-01-01` | Static Code Analysis | `PLANNED` |
| **UFD-16** | Filtered Navigation from Dashboard Metric Cards| PRD §20.6 | TRD §20.2 | `UFD-A1` | `UFD-CP-01-01` | UI Navigation Test | `PLANNED` |
| **UFD-17** | Real-Time Platform Workload & Job Monitoring | PRD §20.6 | TRD §20.11 | `UFD-A1` | `UFD-CP-01-01` | Celery Queue Monitor | `PLANNED` |
| **UFD-18** | Distinct Processing, Integrity & Review States| PRD §20.6 | TRD §20.11 | `UFD-A1` | `UFD-CP-01-01` | UI State Mapping Test | `PLANNED` |
| **UFD-19** | Case-Scoped Recent Activity Chronology | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Activity Feed Audit | `PLANNED` |
| **UFD-20** | Redaction of Sensitive Preview Data in Feed | PRD §20.6 | TRD §20.16 | `UFD-A2` | `UFD-CP-02-01` | Privacy Leakage Audit | `PLANNED` |
| **UFD-21** | Case Creation Workflow & Reference Validation | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Input Validation Test | `PLANNED` |
| **UFD-22** | Prevention of Duplicate Legal Case Identifiers| PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Database Constraint Test | `PLANNED` |
| **UFD-23** | Minimal Collection of PII in Case Metadata | PRD §20.6 | TRD §20.16 | `UFD-A2` | `UFD-CP-02-01` | Data Minimization Audit | `PLANNED` |
| **UFD-24** | Case Overview Identity & Jurisdictional Scope | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Contract Verification | `PLANNED` |
| **UFD-25** | Comprehensive Case Evidence Inventory Summary | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Aggregation Query Test | `PLANNED` |
| **UFD-26** | Multi-Engine Investigation Status Summary | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Subsystem Status Test | `PLANNED` |
| **UFD-27** | Section 63 BSA Report Dossier Status Summary | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Report Status Query | `PLANNED` |
| **UFD-28** | Read-Only View of CEIPL Chain-of-Custody | PRD §20.6 | TRD §20.4 | `UFD-A2` | `UFD-CP-02-01` | Custody Ledger Audit | `PLANNED` |
| **UFD-29** | Support for 10 Multi-Modal Evidence Categories | PRD §20.6 | TRD §20.5 | `UFD-A3` | `UFD-CP-03-01` | Multi-Format Ingest Test | `PLANNED` |
| **UFD-30** | Configurable Evidence Inventory Column Table | PRD §20.6 | TRD §20.4 | `UFD-A3` | `UFD-CP-03-01` | UI Component Test | `PLANNED` |
| **UFD-31** | Separation of Acquisition and File System Time| PRD §20.6 | TRD §20.4 | `UFD-A3` | `UFD-CP-03-01` | Timestamp Semantic Test | `PLANNED` |
| **UFD-32** | Multi-Dimensional Evidence Filter & Search | PRD §20.6 | TRD §20.14 | `UFD-A3` | `UFD-CP-03-01` | Query Filter Benchmark | `PLANNED` |
| **UFD-33** | Server-Side Pagination for Evidence Records | PRD §20.6 | TRD §20.14 | `UFD-A3` | `UFD-CP-03-01` | Scalability Benchmark | `PLANNED` |
| **UFD-34** | Evidence Detail Dedicated Investigation Page | PRD §20.6 | TRD §20.4 | `UFD-A3` | `UFD-CP-03-01` | Page Layout Test | `PLANNED` |
| **UFD-35** | Visual Differentiation of Originals vs Derived | PRD §20.6 | TRD §20.4 | `UFD-A3` | `UFD-CP-03-02` | Lineage Rendering Test | `PLANNED` |
| **UFD-36** | Permission-Controlled Evidence Export Actions | PRD §20.6 | TRD §20.16 | `UFD-A3` | `UFD-CP-03-01` | Export Permission Test | `PLANNED` |
| **UFD-37** | AIF Synchronized Dual-Canvas Image Viewer | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Canvas Synchronization | `PLANNED` |
| **UFD-38** | Image Metadata, EXIF, XMP & DQT Inspection | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Header Extraction Test | `PLANNED` |
| **UFD-39** | IMLF Manipulation Heatmaps & Bounding Masks | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | IoU Overlay Test | `PLANNED` |
| **UFD-40** | Original Pixel Coordinate Space Invariant | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Geometric Integrity Test | `PLANNED` |
| **UFD-41** | AURAS Interactive Mel-Spectrogram & Waveform | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | WebAudio Rendering Test | `PLANNED` |
| **UFD-42** | Silero VAD Speech & ECAPA Diarization Tracks | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Interval Alignment Test | `PLANNED` |
| **UFD-43** | AESL Splice Markers with Sample-Index Bounds | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Splice Index Precision | `PLANNED` |
| **UFD-44** | Strict Audio Autoplay Prevention & Decibel Clamp| PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Acoustic Safety Test | `PLANNED` |
| **UFD-45** | VISTA Frame-Accurate Scrubber & PTS Timeline | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-02` | Frame Stepping Latency | `PLANNED` |
| **UFD-46** | Handling B-Frame Reordering & Compression | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-02` | Codec Invariant Test | `PLANNED` |
| **UFD-47** | CCTV Burned-In Overlay vs Sidecar Verification| PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-02` | Optical Header Audit | `PLANNED` |
| **UFD-48** | ONTF Offline PCAP Flow Table & Redaction | PRD §20.6 | TRD §20.5 | `UFD-A4` | `UFD-CP-04-01` | Offline Zeek Flow Test | `PLANNED` |
| **UFD-49** | Unified Multi-Subsystem Findings Inventory | PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-01` | Aggregation Test | `PLANNED` |
| **UFD-50** | Strict Separation of Score, Calib & Conclusion| PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-01` | Score Contract Test | `PLANNED` |
| **UFD-51** | Finding Detail View with Model Checkpoint Hash | PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-01` | Checkpoint Traceability | `PLANNED` |
| **UFD-52** | Ten-State Finding Review Lifecycle Machine | PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-02` | State Machine Unit Test | `PLANNED` |
| **UFD-53** | Examiner Annotations with Cryptographic Signing | PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-02` | Digital Signature Test | `PLANNED` |
| **UFD-54** | Zero Silent Overwriting of Examiner Notes | PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-02` | Immutability Verification| `PLANNED` |
| **UFD-55** | Watermarking of Uncalibrated Model Outputs | PRD §20.6 | TRD §20.6 | `UFD-A5` | `UFD-CP-05-01` | UI Watermark Audit | `PLANNED` |
| **UFD-56** | CSTV Multi-Source Timeline Integration | PRD §20.6 | TRD §20.7 | `UFD-A6` | `UFD-CP-06-01` | CSTV Scrubber Test | `PLANNED` |
| **UFD-57** | Dual Timestamp Display (Raw vs CSTV Corrected) | PRD §20.6 | TRD §20.7 | `UFD-A6` | `UFD-CP-06-01` | Dual Display Audit | `PLANNED` |
| **UFD-58** | Visual Highlighting of Temporal Anomalies | PRD §20.6 | TRD §20.7 | `UFD-A6` | `UFD-CP-06-01` | Anomaly Highlighting | `PLANNED` |
| **UFD-59** | Interactive Event Scrubbing to Media Playback | PRD §20.6 | TRD §20.7 | `UFD-A6` | `UFD-CP-06-01` | Playhead Sync Test | `PLANNED` |
| **UFD-60** | Non-Causality Safeguard Disclaimer on Timeline| PRD §20.6 | TRD §20.7 | `UFD-A6` | `UFD-CP-06-01` | Legal Guardrail Audit | `PLANNED` |
| **UFD-61** | AIF-GEO Offline Leaflet Map Canvas | PRD §20.6 | TRD §20.5 | `UFD-A6` | `UFD-CP-06-02` | Offline Tile Render | `PLANNED` |
| **UFD-62** | GPS Dilution of Precision Bounding Ellipses | PRD §20.6 | TRD §20.5 | `UFD-A6` | `UFD-CP-06-02` | Geometry Bounding Test | `PLANNED` |
| **UFD-63** | CDVF Cross-Modal Multi-Modal Workspace | PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | Cross-Modal Matrix Test | `PLANNED` |
| **UFD-64** | Anti-Averaging Invariant (Zero Score Averaging)| PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | DAG Integrity Test | `PLANNED` |
| **UFD-65** | Seven-Code Conflict Taxonomy Presentation | PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | Taxonomy Mapping Test | `PLANNED` |
| **UFD-66** | Prominent Audio vs Video Disagreement Banners | PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | Conflict Banner Test | `PLANNED` |
| **UFD-67** | Non-Suppression of Minority Detector Alarms | PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | Detector Coverage Test | `PLANNED` |
| **UFD-68** | First-Class Inconclusive & OOD Explanation Card| PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | OOD Breakdown Audit | `PLANNED` |
| **UFD-69** | Independent Cross-Modal Signal Corroboration | PRD §20.6 | TRD §20.8 | `UFD-A7` | `UFD-CP-07-02` | Corroboration Matrix | `PLANNED` |
| **UFD-70** | CEIPL Pre/Post-Write SHA-256 Fixity Audit | PRD §20.6 | TRD §20.9 | `UFD-A7` | `UFD-CP-07-01` | Fixity Ledger Audit | `PLANNED` |
| **UFD-71** | Real-Time Fixity Status Indicators & Digests | PRD §20.6 | TRD §20.9 | `UFD-A7` | `UFD-CP-07-01` | Digest Match Test | `PLANNED` |
| **UFD-72** | Un-Dismissible Quarantine Lockout on Failure | PRD §20.6 | TRD §20.9 | `UFD-A7` | `UFD-CP-07-01` | Quarantine Injection | `PLANNED` |
| **UFD-73** | Dual-Control Quarantine Exception Workflow | PRD §20.6 | TRD §20.3 | `UFD-A7` | `UFD-CP-07-01` | Dual-Sig Override Test | `PLANNED` |
| **UFD-74** | Read-Only Presentation of CEIPL Custody Ledger | PRD §20.6 | TRD §20.9 | `UFD-A7` | `UFD-CP-07-01` | Immutable History Audit| `PLANNED` |
| **UFD-75** | Merkle DAG Audit Proof Visualizer | PRD §20.6 | TRD §20.9 | `UFD-A7` | `UFD-CP-07-01` | Merkle Path Validation | `PLANNED` |
| **UFD-76** | Zero Direct UI Mutation of Custody Chains | PRD §20.6 | TRD §20.9 | `UFD-A7` | `UFD-CP-07-01` | Security Policy Audit | `PLANNED` |
| **UFD-77** | UFREDF Section 65B/63 BSA Report Workspace | PRD §20.6 | TRD §20.10 | `UFD-A8` | `UFD-CP-08-01` | Report Workspace Test | `PLANNED` |
| **UFD-78** | In-Browser PDF/A-1b Dossier Snapshot Preview | PRD §20.6 | TRD §20.10 | `UFD-A8` | `UFD-CP-08-02` | PDF.js Preview Test | `PLANNED` |
| **UFD-79** | Zero Client-Side PDF Compilation (BFF Only) | PRD §20.6 | TRD §20.10 | `UFD-A8` | `UFD-CP-08-02` | Architecture Audit | `PLANNED` |
| **UFD-80** | Independent Technical Review Approval Gate | PRD §20.6 | TRD §20.10 | `UFD-A8` | `UFD-CP-08-01` | Peer Review Test | `PLANNED` |
| **UFD-81** | Dual-Signature Courtroom Dossier Issuance | PRD §20.6 | TRD §20.10 | `UFD-A8` | `UFD-CP-08-01` | Multi-Sig PDF Sign Test| `PLANNED` |
| **UFD-82** | Prevention of Unilateral Report Status Changes| PRD §20.6 | TRD §20.10 | `UFD-A8` | `UFD-CP-08-01` | RBAC Enforcement Test | `PLANNED` |
| **UFD-83** | Case-Scoped Full-Text Search Engine | PRD §20.6 | TRD §20.13 | `UFD-A9` | `UFD-CP-09-01` | Full-Text Search Query | `PLANNED` |
| **UFD-84** | Zero Cross-Case Data Leakage in Autocomplete | PRD §20.6 | TRD §20.13 | `UFD-A9` | `UFD-CP-09-01` | Autocomplete Leak Audit| `PLANNED` |
| **UFD-85** | Verification Event Notifications & WebSocket | PRD §20.6 | TRD §20.13 | `UFD-A9` | `UFD-CP-09-02` | WebSocket Alert Test | `PLANNED` |
| **UFD-86** | Prioritized Examiner Review & Task Queue | PRD §20.6 | TRD §20.13 | `UFD-A9` | `UFD-CP-09-02` | Task Queue Dispatch | `PLANNED` |
| **UFD-87** | Task Assignment & Reassignment Audit Trails | PRD §20.6 | TRD §20.13 | `UFD-A9` | `UFD-CP-09-02` | Reassignment Log Test | `PLANNED` |
| **UFD-88** | Complete Keyboard Operability (Zero Mouse) | PRD §20.7 | TRD §20.15 | `UFD-A10` | `UFD-CP-10-02` | Manual Keyboard Audit | `PLANNED` |
| **UFD-89** | High-Contrast Visible Focus Rings (>= 3:1) | PRD §20.7 | TRD §20.15 | `UFD-A10` | `UFD-CP-10-02` | CSS Focus Style Audit | `PLANNED` |
| **UFD-90** | Screen-Reader Semantic Headings & ARIA Live | PRD §20.7 | TRD §20.15 | `UFD-A10` | `UFD-CP-10-02` | NVDA Screen Reader Test| `PLANNED` |
| **UFD-91** | Non-Colour Status Encoding (Shapes + Text) | PRD §20.7 | TRD §20.15 | `UFD-A10` | `UFD-CP-10-02` | Visual Accessibility | `PLANNED` |
| **UFD-92** | Tabular HTML Alternatives for Media Visuals | PRD §20.7 | TRD §20.15 | `UFD-A10` | `UFD-CP-10-02` | Table Alternative Test | `PLANNED` |
| **UFD-93** | Text Scaling up to 200% Without Layout Loss | PRD §20.7 | TRD §20.15 | `UFD-A10` | `UFD-CP-10-02` | 200% Zoom Reflow Audit | `PLANNED` |
| **UFD-94** | OWASP ASVS v4.0.3 Level 2 Security Compliance | PRD §20.7 | TRD §20.16 | `UFD-A10` | `UFD-CP-10-01` | ASVS L2 Penetration Test|`PLANNED` |
| **UFD-95** | Strict Content Security Policy (Zero Unsafe) | PRD §20.7 | TRD §20.16 | `UFD-A10` | `UFD-CP-10-01` | CSP Header Validation | `PLANNED` |
| **UFD-96** | DOMPurify Sanitization of Metadata & Notes | PRD §20.7 | TRD §20.16 | `UFD-A10` | `UFD-CP-10-01` | XSS Attack Suite | `PLANNED` |
| **UFD-97** | 100% Offline Air-Gapped Zero-Egress Guarantee | PRD §20.7 | TRD §20.16 | `UFD-A10` | `UFD-CP-10-01` | Network Sniffer Audit | `PLANNED` |
| **UFD-98** | System Latency Budgets & SLA Compliance | PRD §20.7 | TRD §20.17 | `UFD-A11` | `UFD-CP-11-01` | Benchmark Test Suite | `PLANNED` |
| **UFD-99** | Seven End-to-End Investigation Scenarios | PRD §20.8 | TRD §20.11 | `UFD-A11` | `UFD-CP-11-01` | 7 E2E Scenario Suite | `PLANNED` |
| **UFD-100**| Release Readiness & Examiner Acceptance Sign-Off| PRD §20.8| TRD §20.18 | `UFD-A11` | `UFD-CP-11-02` | Acceptance Dossier Review|`PLANNED` |
---

## 23. Dedicated Unified Forensic Reporting & Evidence Dossier Framework Engineering Playbook (UFREDF-A0 through UFREDF-A10)

> **Document Status:** `CANONICAL ENGINEERING PLAYBOOK` — Dedicated engineering tasks, deliverables, verification gates, and checkpoints established for the Unified Forensic Reporting & Evidence Dossier Framework. Directly operationalizes requirements `REP-01` through `REP-30` and deepens Platform Phase 7.

```mermaid
flowchart LR
    UF_A0["UFREDF-A0\nLegal Standards"] --> UF_A1["UFREDF-A1\nRFC 8785 JSON IR"]
    UF_A1 --> UF_A2["UFREDF-A2\nInventory & Hashes"]
    UF_A2 --> UF_A3["UFREDF-A3\nMethodology & Prov"]
    UF_A3 --> UF_A4["UFREDF-A4\nMulti-Modal Fusion"]
    UF_A4 --> UF_A5["UFREDF-A5\nDual Signatures"]
    UF_A5 --> UF_A6["UFREDF-A6\nPDF/A-1b Compiler"]
    UF_A6 --> UF_A7["UFREDF-A7\nSec 63 BSA Schedule"]
    UF_A7 --> UF_A8["UFREDF-A8\nEvidence Package"]
    UF_A8 --> UF_A9["UFREDF-A9\nSandbox & Air-Gap"]
    UF_A9 --> UF_A10["UFREDF-A10\nRelease Benchmark"]
```

---

### Phase UFREDF-A0: Reporting Architecture & Legal Standards Discovery

- **Objective:** Establish the statutory evidence reporting requirements under Section 65B of the Indian Evidence Act, 1872 and Section 63 of the Bharatiya Sakshya Adhiniyam, 2023, mapping required schedule fields against all 10 upstream forensic subsystems and the Archify visualization engine.
- **Prerequisites:** Platform Phase 0 completed; CEIPL, CMMS, CSTV, AIF, AURAS, VISTA, ONTF, CDVF, and UFD contracts documented.
- **Scope:** Legal requirement mapping, Archify JSON IR interface specification, and reporting boundary definitions.
- **Detailed Tasks:**
  1. Compile a comprehensive statutory checklist covering Section 63 BSA electronic record certification requirements.
  2. Map all metadata, fixity, and finding outputs from CEIPL, CMMS, CSTV, AIF, AURAS, VISTA, ONTF, and CDVF into reporting fields.
  3. Formulate the boundary contract between UFREDF compilation and Archify visualization post-processing.
  4. Specify the offline air-gap constraint: zero external font downloads, cloud PDF APIs, or remote signature validation services.
- **Dependencies:** Platform Phase 0, CEIPL-EIV-00, CDVF-A0.
- **Deliverables:** Statutory Reporting Specification, Archify Integration Blueprint, Reporting Boundary Contract.
- **Unit Tests:** `test_statutory_field_mapping()`, `test_subsystem_reporting_contract_coverage()`.
- **Integration Tests:** `test_archify_ir_compatibility()`, `test_reporting_pipeline_reachability()`.
- **Security Tests:** `test_offline_reporting_dependencies()`, `test_no_external_font_calls()`.
- **Accessibility Tests:** Initial PDF/UA-1 accessibility checklist formulation.
- **Performance Tests:** Architecture discovery query benchmark ($\le 50\text{ms}$).
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-00-01` | Section 63 BSA statutory fields mapped 100% to upstream forensic subsystem data models | `PLANNED` |
  | `UFREDF-CP-00-02` | Archify JSON IR post-processing interface cleanly isolated from raw evidence storage | `PLANNED` |
- **Acceptance Criteria:** Statutory and technical boundaries approved; zero duplicate detection logic in reporting tier.
- **Exit Criteria:** Reporting architecture specification signed off; discovery manifest committed.
- **Risks & Mitigations:** Evolving state court practice directions mitigated by modular statutory template engine.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A1: Canonical JSON IR Schema & RFC 8785 Serializer

- **Objective:** Develop the canonical JSON Intermediate Representation (IR) schema and RFC 8785 deterministic serializer, providing a tamper-evident, machine-readable snapshot for every generated report.
- **Prerequisites:** Phase UFREDF-A0 completed.
- **Scope:** JSON IR schema definition (Pydantic v2), RFC 8785 canonical serializer, and validation harness.
- **Detailed Tasks:**
  1. Implement Pydantic v2 schemas for `ReportSnapshot`, `EvidenceScheduleItem`, and `StatutorySection63Schedule`.
  2. Implement an RFC 8785 compliant canonical serializer ensuring bit-identical serialization across different operating systems.
  3. Build automated schema validation pipelines rejecting malformed, truncated, or uncalibrated finding inputs.
  4. Implement canonical dossier URN generation (`urn:ps05:dossier:{case_id}:{uuid}`).
- **Dependencies:** Phase UFREDF-A0.
- **Deliverables:** JSON IR Pydantic v2 Schemas, RFC 8785 Canonical Serializer, Dossier URN Generator.
- **Unit Tests:** `test_rfc8785_canonical_serialization()`, `test_dossier_urn_format()`.
- **Integration Tests:** `test_json_ir_export_and_parse()`, `test_pydantic_schema_strictness()`.
- **Security Tests:** `test_json_injection_prevention()`, `test_schema_poisoning_defense()`.
- **Accessibility Tests:** Screen-reader friendly JSON property naming conventions.
- **Performance Tests:** Canonical serialization benchmark ($\le 50\text{ms}$ for 10,000-line JSON IR).
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-01-01` | RFC 8785 serialization produces identical SHA-256 digests across Linux and Windows | `PLANNED` |
  | `UFREDF-CP-01-02` | 100% of dossier snapshots validate against canonical JSON schema with zero warnings | `PLANNED` |
- **Acceptance Criteria:** Deterministic serialization verified; schema enforces strict typing.
- **Exit Criteria:** Serialization test suite passes 100%; canonical IR generator committed.
- **Risks & Mitigations:** Floating-point serialization differences mitigated by strict integer/decimal string encoding.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A2: Evidence Inventory & CEIPL Fixity Attestation

- **Objective:** Build the automated evidence inventory and fixity attestation compiler, pulling pre-decode dual-hashes (`SHA-256` and `SHA3-512`), WORM vault paths, and chain-of-custody ledgers directly from CEIPL.
- **Prerequisites:** Phase UFREDF-A1, CEIPL-EIV-06.
- **Scope:** Evidence schedule compilation, hash integrity schedules, and Merkle custody ledger summarization.
- **Detailed Tasks:**
  1. Build the evidence schedule compiler collecting all seized exhibits, filenames, file sizes, and MIME types.
  2. Embed pre-decode dual-hashes (`SHA-256` + `SHA3-512`) for every referenced exhibit.
  3. Extract CEIPL immutable custody events, rendering a tamper-evident audit timeline with Merkle root hashes.
  4. Implement quarantine checks: prevent compilation of official reports referencing exhibits with active fixity failures.
- **Dependencies:** Phase UFREDF-A1, CEIPL-EIV-06, CMMS-A9.
- **Deliverables:** Evidence Schedule Compiler, Dual-Hash Fixity Table Generator, Custody Ledger Formatter.
- **Unit Tests:** `test_evidence_schedule_hash_formatting()`, `test_custody_timeline_chronology()`.
- **Integration Tests:** `test_ceipl_to_ufredf_inventory_pipeline()`, `test_quarantined_exhibit_reporting_block()`.
- **Security Tests:** `test_hash_tampering_detection_in_report()`, `test_storage_path_sanitization()`.
- **Accessibility Tests:** Accessible table markup (`scope="col"`, `scope="row"`) for evidence schedules.
- **Performance Tests:** Inventory compilation latency $\le 100\text{ms}$ across 1,000 exhibits.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-02-01` | Every referenced exhibit includes verified pre-decode dual-hashes from CEIPL | `PLANNED` |
  | `UFREDF-CP-02-02` | Quarantined exhibits automatically halt official courtroom dossier compilation | `PLANNED` |
- **Acceptance Criteria:** Evidence inventory matches physical exhibits; fixity records verified against CEIPL ledger.
- **Exit Criteria:** Fixity and custody compilation passes all integrity assertion tests.
- **Risks & Mitigations:** Custody ledger sequence breaks prevented via Merkle inclusion proof verification.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A3: Scientific Methodology, Provenance & Limitations

- **Objective:** Implement the scientific reproducibility and forensic limitation modules, documenting all tool versions, model checkpoint SHA-256 digests, mathematical algorithms, and competing physical hypotheses.
- **Prerequisites:** Phase UFREDF-A2, CDVF-A11.
- **Scope:** Methodology documentation, checkpoint provenance schedules, and alternative technical hypothesis builders.
- **Detailed Tasks:**
  1. Build the tool and dependency provenance recorder documenting exact software versions, git commits, and OS environments.
  2. Embed verified model checkpoint SHA-256 checksums from the CDVF model registry.
  3. Generate mathematical methodology summaries describing algorithms (e.g. PELT, Farneback, SyncNet, XceptionNet).
  4. Implement the mandatory Forensic Limitations section, detailing environmental bounds, compression artifacts, and acoustic reverberation.
- **Dependencies:** Phase UFREDF-A2, CDVF-A11.
- **Deliverables:** Methodology Formatter, Provenance Registry Annexure, Limitation Statement Generator.
- **Unit Tests:** `test_checkpoint_hash_recording()`, `test_limitation_statement_presence()`.
- **Integration Tests:** `test_cdvf_to_ufredf_provenance_pipeline()`, `test_methodology_reproducibility()`.
- **Security Tests:** `test_unverified_model_checkpoint_flagging()`, `test_dependency_tamper_alert()`.
- **Accessibility Tests:** Clear semantic heading hierarchy for complex scientific explanations.
- **Performance Tests:** Methodology formatting latency $\le 50\text{ms}$.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-03-01` | All pre-trained model checkpoints in report have verified SHA-256 checksums | `PLANNED` |
  | `UFREDF-CP-03-02` | Mandatory forensic limitations and competing hypotheses are present in every report | `PLANNED` |
- **Acceptance Criteria:** Independent examiners can reproduce analysis from documented parameters.
- **Exit Criteria:** Methodology and limitation modules validated by certified forensic reviewers.
- **Risks & Mitigations:** Incomplete limitation disclosures prevented via mandatory schema validation gates.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A4: Cross-Subsystem Findings & Multi-Modal Fusion

- **Objective:** Aggregate multi-modal technical findings from AIF, AURAS, VISTA, ONTF, and AIF-GEO, rendering the CDVF cross-modal correlation matrix without scalar probability averaging.
- **Prerequisites:** Phase UFREDF-A3.
- **Scope:** Findings ingestion, modality annexures, CDVF correlation matrix rendering, and OOD/inconclusive disclosures.
- **Detailed Tasks:**
  1. Ingest modality findings: AIF tampering heatmaps/masks, AURAS spectrograms/splices, VISTA PTS cadences, ONTF flows, and GEO coordinates.
  2. Render the CDVF cross-modal correlation matrix with the 7-code conflict taxonomy (`CORROBORATED` to `CONFLICTING`).
  3. Enforce the Anti-Averaging Invariant: multi-modal probabilities are presented as separate DAG nodes, never as a composite average.
  4. Render first-class disclosures for out-of-distribution (OOD) alerts, degraded signals, and inconclusive outcomes.
  5. Embed the CSTV aligned timeline and clock drift regression table $\delta(t)$ as a structured technical annexure.
- **Dependencies:** Phase UFREDF-A3, CSTV-A10, CDVF-A11.
- **Deliverables:** Multi-Modal Findings Aggregator, Cross-Modal Matrix Formatter, CSTV Timeline Annexure.
- **Unit Tests:** `test_multi_modal_findings_formatting()`, `test_anti_averaging_enforcement()`.
- **Integration Tests:** `test_subsystem_findings_to_report_pipeline()`, `test_cstv_timeline_annexure_binding()`.
- **Security Tests:** `test_finding_score_tampering_detection()`, `test_no_uncalibrated_scores_labeled_probabilities()`.
- **Accessibility Tests:** Textual summaries and tabular data alternatives for all embedded heatmaps and spectrograms.
- **Performance Tests:** Multi-modal findings aggregation $\le 200\text{ms}$ for 500 findings.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-04-01` | Multi-modal findings are preserved in an evidence DAG without scalar score averaging | `PLANNED` |
  | `UFREDF-CP-04-02` | CSTV clock drift regression curves and uncertainty intervals are fully documented | `PLANNED` |
- **Acceptance Criteria:** Cross-modal corroborations and conflicts accurately represented; OOD states fully disclosed.
- **Exit Criteria:** Findings aggregation verified against multi-modal test case pack.
- **Risks & Mitigations:** Visual overcrowding mitigated by high-density, structured appendix layouts.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A5: Reviewer Workflow, Annotations & Digital Signatures

- **Objective:** Implement the formal report review lifecycle, examiner annotation binding, detached Ed25519 digital signatures, and dual-control courtroom issuance workflow.
- **Prerequisites:** Phase UFREDF-A4.
- **Scope:** Review state transitions, technical reviewer approval gate, dual-control sign-off, and Ed25519/PAdES signers.
- **Detailed Tasks:**
  1. Implement the ten-state report lifecycle machine (`DRAFT` through `APPROVED`, `SIGNED`, and `ISSUED`).
  2. Implement the independent technical review gate requiring formal sign-off from `ROLE-TECHREV`.
  3. Build the examiner annotation editor recording free-text observations bound cryptographically to the report snapshot.
  4. Implement detached RFC 8032 Ed25519 digital signing of the compiled report SHA-256 digest.
  5. Implement the dual-control courtroom issuance challenge requiring two distinct authorized signatures (`ROLE-EXAMINER` + `ROLE-REPREV`).
- **Dependencies:** Phase UFREDF-A4, UFD-A2 (RBAC contracts).
- **Deliverables:** Report Review Workflow Engine, Examiner Annotation Ledger, Dual-Signer Cryptographic Module.
- **Unit Tests:** `test_report_lifecycle_transitions()`, `test_ed25519_detached_signature_verification()`.
- **Integration Tests:** `test_dual_control_issuance_two_actor_workflow()`, `test_technical_review_gate_enforcement()`.
- **Security Tests:** `test_unauthorized_issuance_rejection()`, `test_signature_tampering_detection()`.
- **Accessibility Tests:** Accessible confirmation dialogs and visible status indicators on report review screens.
- **Performance Tests:** Ed25519 signature generation and verification $\le 10\text{ms}$.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-05-01` | Report issuance strictly requires dual cryptographic sign-off from Examiner and Reviewer | `PLANNED` |
  | `UFREDF-CP-05-02` | Detached Ed25519 signatures validate cleanly against examiner public keys | `PLANNED` |
- **Acceptance Criteria:** Zero unilateral report issuances; reviewer workflow fully auditable.
- **Exit Criteria:** Dual-control workflow passes multi-actor simulation tests with 100% success.
- **Risks & Mitigations:** Key compromise mitigated by local hardware token / KMS Ed25519 private key isolation.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A6: ISO 19005-1 PDF/A-1b Archival Compilation Pipeline

- **Objective:** Deploy the offline long-term archival PDF/A-1b compilation engine, embedding local fonts, ICC color profiles, and VeraPDF validation gates.
- **Prerequisites:** Phase UFREDF-A5.
- **Scope:** PDF/A-1b compiler (Typst / WeasyPrint), font embedding, ICC profile tagging, and VeraPDF validation.
- **Detailed Tasks:**
  1. Build the offline compilation pipeline using Typst / WeasyPrint with local Inter, Roboto, and Devanagari fonts.
  2. Embed DeviceRGB / sRGB ICC color profiles (IEC 61966-2.1) in all rasterized images and heatmaps.
  3. Enforce strict PDF/A-1b compliance: forbid dynamic JavaScript, audio embeds, and external font links.
  4. Integrate the automated VeraPDF validator into the build pipeline, rejecting non-compliant documents.
  5. Implement immutable snapshot storage: write compiled PDF/A-1b files to POSIX 0400 WORM vaults.
- **Dependencies:** Phase UFREDF-A5.
- **Deliverables:** PDF/A-1b Compilation Engine, Offline Asset Bundle, VeraPDF Validation Gatekeeper.
- **Unit Tests:** `test_pdfa1b_metadata_conformance()`, `test_icc_profile_embedding()`.
- **Integration Tests:** `test_verapdf_compliance_audit()`, `test_worm_vault_snapshot_storage()`.
- **Security Tests:** `test_no_javascript_in_compiled_pdf()`, `test_no_external_resource_fetches()`.
- **Accessibility Tests:** Screen-reader tagging (`Tagged PDF`) and bookmarks navigation structure.
- **Performance Tests:** 50-page PDF/A-1b dossier compilation latency $\le 2.5\text{s}$.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-06-01` | 100% of compiled dossiers achieve zero errors on official VeraPDF validation audit | `PLANNED` |
  | `UFREDF-CP-06-02` | Compiled PDF/A-1b files are stored in POSIX 0400 read-only WORM partitions | `PLANNED` |
- **Acceptance Criteria:** Dossiers strictly conform to ISO 19005-1; archival longevity guaranteed.
- **Exit Criteria:** VeraPDF compliance test suite passes 100%; WORM write-lock verified.
- **Risks & Mitigations:** Large PDF rendering slowdowns mitigated by streaming asset compilation.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A7: Section 63 BSA Schedule & Redaction Engine

- **Objective:** Implement the Section 63 BSA statutory schedule generator, bilingual Hindi/English certification headers, and privacy-preserving PII redaction engine.
- **Prerequisites:** Phase UFREDF-A6.
- **Scope:** Section 63 BSA schedule generator, bilingual headers, and role-authorized PII redaction module.
- **Detailed Tasks:**
  1. Build the Section 63 BSA statutory schedule generator with lawful control affirmations and device operating conditions.
  2. Implement certified bilingual certificate headers (English and Hindi) conforming to state court practice rules.
  3. Build the role-authorized PII redaction engine allowing masking of sensitive victim details or classified intelligence.
  4. Enforce redaction lineage: redacted reports link directly to unredacted parent hashes and record authorizing officer credentials.
- **Dependencies:** Phase UFREDF-A6.
- **Deliverables:** Statutory Section 63 BSA Schedule Builder, Bilingual Template Engine, Redaction Lineage Module.
- **Unit Tests:** `test_section_63_bsa_schedule_formatting()`, `test_redaction_lineage_hash_link()`.
- **Integration Tests:** `test_bilingual_hindi_english_rendering()`, `test_redacted_export_pipeline()`.
- **Security Tests:** `test_unauthorized_redaction_rejection()`, `test_redacted_data_zero_leakage()`.
- **Accessibility Tests:** Screen-reader accessible alternative text for redacted content blocks.
- **Performance Tests:** Redaction transform latency $\le 100\text{ms}$.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-07-01` | Section 63 BSA legal schedule fully complies with statutory operating condition affirmations | `PLANNED` |
  | `UFREDF-CP-07-02` | Redacted dossiers maintain cryptographic lineage linking to unredacted parent hash | `PLANNED` |
- **Acceptance Criteria:** Statutory certificates accepted by judicial standards; redactions legally auditable.
- **Exit Criteria:** Legal review signed off; bilingual rendering verified on high-resolution print tests.
- **Risks & Mitigations:** Unicode font rendering anomalies in Hindi prevented via pre-tested Devanagari font glyph sets.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A8: Standalone Evidence Package & Verification Bundle

- **Objective:** Build the standalone export packaging engine that compiles the PDF/A-1b dossier, JSON IR, detached signatures, and offline verification scripts into a self-contained court bundle.
- **Prerequisites:** Phase UFREDF-A7.
- **Scope:** Packaging engine, standalone Python/CLI verification script, and RFC 3161 TSA verification receipts.
- **Detailed Tasks:**
  1. Implement the standalone packaging engine generating a structured zip archive (`Dossier-{case_id}.zip`).
  2. Embed a standalone, zero-PyPI Python verification script (`verify_dossier.py`) allowing judges/advocates to verify hashes locally.
  3. Include the compiled PDF/A-1b file, canonical JSON IR file, detached `.sig` Ed25519 signature file, and public keys.
  4. Embed RFC 3161 timestamp authority (TSA) tokens providing independent proof of existence.
  5. Compute and append package-level SHA-256 and SHA3-512 manifest digests.
- **Dependencies:** Phase UFREDF-A7.
- **Deliverables:** Standalone Packaging Engine, Zero-Dependency Verification Script, Evidence Bundle Manifest.
- **Unit Tests:** `test_standalone_verification_script()`, `test_package_manifest_integrity()`.
- **Integration Tests:** `test_export_package_assembly()`, `test_offline_verifier_execution_on_clean_machine()`.
- **Security Tests:** `test_zip_slip_and_path_traversal_defense()`, `test_package_tampering_detection()`.
- **Accessibility Tests:** Plain-text `README.txt` included in package detailing verification steps for screen-reader users.
- **Performance Tests:** Package compilation latency $\le 1.0\text{s}$ for 100MB dossier package.
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-08-01` | Standalone CLI script verifies hashes and Ed25519 signatures on clean Python without PyPI | `PLANNED` |
  | `UFREDF-CP-08-02` | Export zip package enforces canonical relative paths with zero path traversal vectors | `PLANNED` |
- **Acceptance Criteria:** Third parties can independently verify dossier integrity without platform connectivity.
- **Exit Criteria:** Standalone verifier passes automated testing across Windows, macOS, and Linux test VMs.
- **Risks & Mitigations:** Python version incompatibilities in courts mitigated by standard library-only code (`hashlib`, `urllib`).
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A9: Sandboxing, Security Hardening & Air-Gap Build

- **Objective:** Execute strict security hardening across the report compilation pipeline, preventing Server-Side Template Injection (SSTI), enforcing memory quotas, and validating 100% air-gap execution.
- **Prerequisites:** Phase UFREDF-A8.
- **Scope:** Template engine sandboxing, resource cgroups, memory limits, and network isolation audits.
- **Detailed Tasks:**
  1. Audit template compilation engines, implementing strict sandboxing against SSTI, local file inclusion, and SSRF.
  2. Implement worker resource limits (max $2\text{ GB}$ RAM, max $30\text{ s}$ CPU time) to defend against algorithmic complexity attacks.
  3. Conduct packet capture audits to guarantee zero outbound network calls during report compilation.
  4. Implement strict output encoding preventing XSS when report previews are rendered in the UFD web interface.
- **Dependencies:** Phase UFREDF-A8.
- **Deliverables:** Sandboxed Report Worker Environment, Resource Quota Enforcement Guard, Security Audit Report.
- **Unit Tests:** `test_ssti_injection_payload_rejection()`, `test_memory_quota_enforcement()`.
- **Integration Tests:** `test_worker_timeout_on_malformed_input()`, `test_report_preview_sanitization()`.
- **Security Tests:** Full penetration testing suite against report generation API (0 High/Critical findings).
- **Accessibility Tests:** Security alert accessibility announcements via `aria-live`.
- **Performance Tests:** Compilation stress test under concurrent load (10 simultaneous report jobs).
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-09-01` | Zero SSTI, path traversal, or file escape vulnerabilities verified in template engine | `PLANNED` |
  | `UFREDF-CP-09-02` | Zero external network packets emitted during 100 consecutive report compilation runs | `PLANNED` |
- **Acceptance Criteria:** Report compilation environment hardened against adversarial exhibit injection.
- **Exit Criteria:** Security penetration audit passes with zero critical findings.
- **Risks & Mitigations:** Complex document memory exhaustion mitigated by aggressive sub-process isolation.
- **Current Status:** `PLANNED`

---

### Phase UFREDF-A10: End-to-End Validation & FSL Release Benchmark

- **Objective:** Validate the complete UFREDF dossier compilation, review, signing, and verification pipeline across a 50-case benchmark suite, obtaining certified FSL forensic examiner acceptance.
- **Prerequisites:** Phase UFREDF-A9, Platform Phase 9.
- **Scope:** 50-case benchmark evaluation, courtroom admissibility audit, examiner usability evaluation, and release seal.
- **Detailed Tasks:**
  1. Execute automated compilation across 50 multi-modal test cases (audio, image, video, CCTV, network).
  2. Verify that 100% of compiled PDF/A-1b dossiers achieve VeraPDF compliance and bit-identical determinism.
  3. Conduct mock courtroom review sessions with certified FSL examiners evaluating clarity, methodology, and legal schedules.
  4. Verify that issued report hashes anchor cleanly into the CEIPL immutable Merkle ledger.
  5. Package production release assets and finalize canonical documentation.
- **Dependencies:** Phase UFREDF-A9, Platform Phase 10.
- **Deliverables:** 50-Case Validation Benchmark Report, FSL Examiner Acceptance Certificate, Production Release Bundle.
- **Unit Tests:** `test_50_case_benchmark_runner()`.
- **Integration Tests:** Full end-to-end investigation-to-dossier lifecycle test suite.
- **Security Tests:** Re-validation of Merkle audit trail anchoring and dual-control sign-offs across all 50 cases.
- **Accessibility Tests:** Final PDF/UA accessibility evaluation across sample dossiers.
- **Performance Tests:** Batch compilation latency test ($\le 60\text{ s}$ for 50 dossiers).
- **Checkpoints:**
  | Checkpoint ID | Verification Criteria | Gate Status |
  | :--- | :--- | :---: |
  | `UFREDF-CP-10-01` | 50 out of 50 test case dossiers compile successfully with 100% cryptographic integrity | `PLANNED` |
  | `UFREDF-CP-10-02` | Formal acceptance sign-off obtained from certified state forensic examiners | `PLANNED` |
- **Acceptance Criteria:** Full compliance with legal, scientific, and architectural specifications.
- **Exit Criteria:** Production release bundle verified; canonical documentation finalized.
- **Risks & Mitigations:** Production deployment regressions prevented via automated container smoke tests.
- **Current Status:** `PLANNED`

---

## 24. UFREDF Master Requirement Traceability Matrix (REP-01 through REP-30)

| Req ID | Requirement Focus | PRD Ref | TRD Ref | Planned Phase | Checkpoint ID | Verification Method | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **REP-01** | Canonical Dossier Identity & URN Generation | PRD §21.3 | TRD §21.2 | `UFREDF-A1` | `UFREDF-CP-01-01` | Schema Validation | `PLANNED` |
| **REP-02** | Multi-Modal Case Evidence Inventory | PRD §21.3 | TRD §21.2 | `UFREDF-A2` | `UFREDF-CP-02-01` | Inventory Cross-Check | `PLANNED` |
| **REP-03** | CEIPL Immutable Chain-of-Custody Schedule | PRD §21.3 | TRD §21.2 | `UFREDF-A2` | `UFREDF-CP-02-01` | Merkle Proof Audit | `PLANNED` |
| **REP-04** | Pre-Decode Dual-Digest Integrity Attestation | PRD §21.3 | TRD §21.2 | `UFREDF-A2` | `UFREDF-CP-02-01` | Dual-Hash Audit Test | `PLANNED` |
| **REP-05** | Tool, Checkpoint & Dependency Provenance | PRD §21.3 | TRD §21.2 | `UFREDF-A3` | `UFREDF-CP-03-01` | Provenance Header Test | `PLANNED` |
| **REP-06** | Mathematical Methodology Reproducibility | PRD §21.3 | TRD §21.2 | `UFREDF-A3` | `UFREDF-CP-03-01` | Re-Execution Audit | `PLANNED` |
| **REP-07** | Modality-Specific Findings Integration | PRD §21.3 | TRD §21.1 | `UFREDF-A4` | `UFREDF-CP-04-01` | Ingestion Test | `PLANNED` |
| **REP-08** | CDVF Cross-Modal Correlation Matrix Render | PRD §21.3 | TRD §21.2 | `UFREDF-A4` | `UFREDF-CP-04-01` | Matrix Mapping Test | `PLANNED` |
| **REP-09** | Anti-Averaging Probability Presentation | PRD §21.3 | TRD §21.10 | `UFREDF-A4` | `UFREDF-CP-04-01` | DAG Representation Test| `PLANNED` |
| **REP-10** | First-Class Inconclusive & OOD Disclosure | PRD §21.3 | TRD §21.2 | `UFREDF-A4` | `UFREDF-CP-04-01` | OOD Reporting Audit | `PLANNED` |
| **REP-11** | Forensic Limitations & Competing Hypotheses | PRD §21.3 | TRD §21.2 | `UFREDF-A3` | `UFREDF-CP-03-02` | Limitation Header Audit| `PLANNED` |
| **REP-12** | Examiner Annotations & Signed Adjudication | PRD §21.3 | TRD §21.2 | `UFREDF-A5` | `UFREDF-CP-05-01` | Signature Assertion Test| `PLANNED` |
| **REP-13** | Two-Tier Independent Technical Review Gate | PRD §21.3 | TRD §21.4 | `UFREDF-A5` | `UFREDF-CP-05-01` | Review Workflow Test | `PLANNED` |
| **REP-14** | Dual-Control Courtroom Dossier Issuance | PRD §21.3 | TRD §21.4 | `UFREDF-A5` | `UFREDF-CP-05-01` | Multi-Sig Challenge Test| `PLANNED` |
| **REP-15** | Immutable Snapshots (Zero In-Place Overwrite)| PRD §21.3 | TRD §21.10 | `UFREDF-A6` | `UFREDF-CP-06-02` | Write-Once Audit Test | `PLANNED` |
| **REP-16** | Formal Addenda & Supersession Lineage | PRD §21.3 | TRD §21.4 | `UFREDF-A6` | `UFREDF-CP-06-02` | Version Lineage Audit | `PLANNED` |
| **REP-17** | Role-Authorized PII & Operational Redaction | PRD §21.3 | TRD §21.10 | `UFREDF-A7` | `UFREDF-CP-07-02` | Redaction Lineage Test | `PLANNED` |
| **REP-18** | Archify RFC 8785 Canonical JSON IR Export | PRD §21.3 | TRD §21.2 | `UFREDF-A1` | `UFREDF-CP-01-01` | RFC 8785 JCS Compliance | `PLANNED` |
| **REP-19** | Long-Term Archival ISO 19005-1 PDF/A-1b | PRD §21.3 | TRD §21.6 | `UFREDF-A6` | `UFREDF-CP-06-01` | VeraPDF Archival Audit | `PLANNED` |
| **REP-20** | Detached Ed25519 vs Embedded PAdES Signatures| PRD §21.3 | TRD §21.5 | `UFREDF-A5` | `UFREDF-CP-05-02` | Signature Verification | `PLANNED` |
| **REP-21** | Section 63 BSA Statutory Certificate Schedule| PRD §21.3 | TRD §21.3 | `UFREDF-A7` | `UFREDF-CP-07-01` | Legal Schedule Audit | `PLANNED` |
| **REP-22** | Standalone Evidence Export Package Bundle | PRD §21.3 | TRD §21.8 | `UFREDF-A8` | `UFREDF-CP-08-01` | Export Package Integrity| `PLANNED` |
| **REP-23** | Deterministic Compilation & Digest Guarantee | PRD §21.3 | TRD §21.10 | `UFREDF-A8` | `UFREDF-CP-08-01` | Determinism Test Suite | `PLANNED` |
| **REP-24** | Sandboxed Template Engine Defense (Anti-SSTI)| PRD §21.3 | TRD §21.6 | `UFREDF-A9` | `UFREDF-CP-09-01` | Sandboxing Penetration | `PLANNED` |
| **REP-25** | Offline Air-Gapped Zero-Egress Compilation | PRD §21.3 | TRD §21.6 | `UFREDF-A9` | `UFREDF-CP-09-02` | Zero-Egress Audit | `PLANNED` |
| **REP-26** | CSTV Aligned Timebase & Clock Drift Annexure | PRD §21.3 | TRD §21.2 | `UFREDF-A4` | `UFREDF-CP-04-02` | Timeline Annexure Test | `PLANNED` |
| **REP-27** | CMMS Normalized Metadata Annexure Binding | PRD §21.3 | TRD §21.2 | `UFREDF-A4` | `UFREDF-CP-04-01` | Metadata Annexure Test | `PLANNED` |
| **REP-28** | Cryptographic Verification Receipt Generation| PRD §21.3 | TRD §21.2 | `UFREDF-A8` | `UFREDF-CP-08-01` | Receipt Validation Test | `PLANNED` |
| **REP-29** | Bilingual Statutory Certificate Headers | PRD §21.3 | TRD §21.3 | `UFREDF-A7` | `UFREDF-CP-07-01` | Linguistic & Form Audit | `PLANNED` |
| **REP-30** | CEIPL Immutable Merkle Ledger Anchoring | PRD §21.3 | TRD §21.10 | `UFREDF-A10` | `UFREDF-CP-10-01` | Merkle Inclusion Test | `PLANNED` |

---

## 25. Dedicated Cross-Channel Concealment & Hidden-Data Forensics Engineering Playbook (CCHDF-A0 through CCHDF-A8)

```mermaid
flowchart TD
    C0["CCHDF-A0: Architecture Baseline, Contracts & Triage Scanner"] --> C1["CCHDF-A1: Image Steganalysis Deepening (AIF/AIM)"]
    C0 --> C2["CCHDF-A2: Audio Steganalysis & Acoustic Anomaly (AURAS/ARE)"]
    C0 --> C3["CCHDF-A3: Video Temporal, Motion Vector & GOP Steganalysis (VRE)"]
    C0 --> C4["CCHDF-A4: Document, Unicode & Polyglot Concealment Forensics"]
    C0 --> C5["CCHDF-A5: Forensic Disk Image, Slack Space & ADS Forensics"]
    C0 --> C6["CCHDF-A6: Network Covert Timing Channel Analysis (ONTF)"]
    C0 --> C7["CCHDF-A7: Semantic, Nomenclator & Linguistic Obfuscation Engine"]
    C0 --> C8["CCHDF-A8: Physical Emissions Analysis (PSEA Specialist Milestone)"]
    C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 --> CREP["Section 63 BSA & Examiner Reporting Integration"]
```

---

### Phase CCHDF-A0: Architecture Baseline, Evidence Contracts, Quarantine Vault & Universal Triage Scanner

- **Objective:** Establish the foundational architecture, standard data contracts, inert quarantined payload storage, zero-execution security posture, and universal 10-step first-stage carrier triage scanner for cross-channel concealment analysis across all 8 forensic carrier domains.
- **Prerequisites:** Completion of Phase 0 platform architecture baseline; CEIPL pre-decode dual-hashing foundation; access to `src/ps05/shared/`.
- **Scope:**
  - *Included:* Pydantic v2 schemas for `ConcealmentFinding`, `CarrierType`, `AnalysisDomain`, `FindingReviewStatus`, `OODStatus`, and 7 modality-specific `SourceLocation` coordinate models; universal 10-step triage engine (`cchdf/triage.py`); inert quarantine vault (`cchdf/quarantine.py`) enforcing POSIX `0400` permissions and MIME neutralization; prompt-injection defensive sanitization (`<untrusted_evidence_data>` tags); Celery triage task dispatching.
  - *Explicit Exclusions:* Modality-specific deep detection algorithms (deferred to `CCHDF-A1` through `CCHDF-A8`); autonomous unvetted payload execution (permanently forbidden under platform safety policy).
- **Detailed Tasks:**
  1. Author `src/ps05/shared/cchdf/schemas.py` containing syntactically valid Pydantic v2 schemas implementing the 20 mandatory fields of `ConcealmentFinding` and the 7 coordinate types (`ByteRangeLocation`, `SpatialPixelLocation`, `AudioTimeFrequencyLocation`, `VideoTemporalLocation`, `DocumentStructureLocation`, `FilesystemLocation`, `NetworkFlowLocation`).
  2. Implement `UniversalTriageEngine` in `src/ps05/shared/cchdf/triage.py` executing the 10-step pipeline: magic bytes identification, container stream inventory via FFprobe/PyAV/TShark, extension mismatch audit, logical EOF trailing byte detector, embedded archive scanner, metadata structural audit, Shannon entropy calculation ($H = -\sum p_i \log_2 p_i$), byte-value distribution histogram, polyglot signature check, and adapter routing decision.
  3. Implement `InertQuarantineVault` in `src/ps05/shared/cchdf/quarantine.py`: store extracted payloads under `/data/quarantine_vault/` with randomized non-executable filenames (`.bin`), enforce POSIX `0400` read-only permissions, record SHA-256 and SHA3-512 hashes in CEIPL Merkle custody ledger, and block direct filesystem execution (`chmod -x`).
  4. Implement `ExaminerExtractionGate`: require dual-credential authorization before any extracted payload can be decrypted or exported for dynamic sandboxing.
  5. Implement prompt-injection defense wrapper for LLM/RAG engines: enclose all extracted strings, metadata, and candidate plaintexts within `<untrusted_evidence_data>` boundary tags with strict instruction-escape filtering.
  6. Author Section 63 BSA legal reporting generator for triage findings: compile formal statutory annexures disclosing tool provenance, hardware specifications, calibration status, and scientific error bounds.
- **Dependencies:** `python-magic`, `numpy`, `pydantic>=2.5.0`, `celery`, CEIPL cryptographic dual-hasher.
- **Deliverables:** `src/ps05/shared/cchdf/schemas.py`, `src/ps05/shared/cchdf/triage.py`, `src/ps05/shared/cchdf/quarantine.py`, `src/ps05/shared/cchdf/orchestrator.py`, test suite `tests/cchdf/test_triage.py`.
- **Unit Tests:** `test_cchdf_magic_bytes()`, `test_cchdf_entropy_calculation()`, `test_cchdf_trailing_bytes()`, `test_cchdf_polyglot_detection()`, `test_cchdf_finding_schema_serialization()`.
- **Integration Tests:** `test_triage_to_quarantine_pipeline()`, asserting extracted trailing bytes are deposited into WORM vault with POSIX `0400` and registered in CEIPL ledger without process crashes.
- **Security & Invariant Tests:** Verify zero file descriptor execution (`os.access(W_OK | X_OK) == False`); verify prompt-injection payloads inside evidence cannot escape `<untrusted_evidence_data>` tags.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-00-01` | Universal Triage Pipeline Verification | 100% of 10 triage steps pass on synthetic 50-file test corpus | Halt ingestion pipeline | `PLANNED` |
  | `CCHDF-CP-00-02` | `ConcealmentFinding` Schema Integrity | 100% Pydantic v2 round-trip validation with 20 mandatory fields | Reject non-compliant finding models | `PLANNED` |
  | `CCHDF-CP-00-03` | Quarantined Storage Invariance | POSIX `0400` verified on all extracted artifacts; 0 executable bits | Rollback vault write operations | `PLANNED` |
  | `CCHDF-CP-00-04` | Prompt-Injection Isolation | Zero prompt leak on 100 adversarial stego-text inputs | Re-sanitize LLM context boundary | `PLANNED` |
- **Acceptance Criteria:** Triage executes within $\le 500\text{ ms}$ for files $\le 100\text{ MB}$; 100% of non-standard trailing bytes flagged; quarantined artifacts immutably sealed.
- **Risks & Mitigations:** High-entropy compressed files (e.g., encrypted zip) misclassified as stego: mitigated by container-aware entropy thresholding and structural parsing.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A1: Image Steganalysis Deepening & AIM-04 Calibration (AIF/AIM)

- **Objective:** Deepen existing `AIM-FR-004` image steganalysis within the AIF/AIM subsystem without duplicating algorithms in CCHDF; calibrate spatial and frequency detectors, rich model feature extractors, and bit-plane visualizers to provide court-admissible concealment findings.
- **Prerequisites:** Completion of `CCHDF-A0`; AIF baseline (`AIF-A0` through `AIF-A2`); access to `src/ps05/image/aim/`.
- **Scope:**
  - *Included:* Bit-plane decomposition ($2^0$ through $2^7$ across RGB/YCbCr channels); Sample Pair Analysis (SPA); RS (Regular/Singular) Steganalysis for spatial domain LSB; Spatial Rich Models (SRM) 34,671-dimensional submodel features; JPEG DCT coefficient histogram anomaly analysis (Chi-square test); PNG ancillary chunk audit (`eXIf`, `tEXt`, `zTXt`, `iTXt`); generation of `ConcealmentFinding` records with `SpatialPixelLocation` coordinates.
  - *Explicit Exclusions:* Standalone file routing (handled by `CCHDF-A0`); deepfake generation detection (handled by `AIF-A10`/`AIM`).
- **Detailed Tasks:**
  1. Deepen `src/ps05/image/aim/steganalysis.py`: implement optimized NumPy bit-plane slicing across 8 planes for R, G, B, and luminance $Y$ channels.
  2. Implement Sample Pair Analysis (SPA) and RS Steganalysis: calculate $R_M, S_M, R_{-M}, S_{-M}$ curves under standard dual masks $M = [0, 1, 1, 0]$; estimate hidden bit length $p \in [0, 1]$ with standard error $\sigma_p$.
  3. Implement JPEG DCT coefficient audit via `libjpeg` / `pillow`: extract quantized DCT coefficients, calculate generalized Cauchy distribution fit parameters, and execute Chi-square goodness-of-fit test against pristine calibration tables.
  4. Implement PNG ancillary chunk parser: detect non-standard chunk headers, check CRC-32 validity, and flag hidden payloads embedded between `IEND` and physical EOF.
  5. Standardize output into `ConcealmentFinding` with `SpatialPixelLocation(x, y, width, height, color_channel, bit_plane)`.
  6. Integrate with CDVF calibration gate: apply temperature scaling to output confidence scores ensuring empirical Expected Calibration Error $\text{ECE} \le 0.05$.
- **Dependencies:** `scipy`, `numpy`, `pillow`, `libjpeg-turbo`, AIF/AIM framework.
- **Deliverables:** `src/ps05/image/aim/steganalysis.py`, `src/ps05/image/aim/srm_features.py`, test suite `tests/image/test_steganalysis_deepening.py`.
- **Unit Tests:** `test_rs_steganalysis_synthetic_lsb()`, `test_sample_pair_analysis_clean_vs_stego()`, `test_jpeg_dct_histogram_chisquare()`, `test_png_ancillary_chunk_quarantine()`.
- **Integration Tests:** End-to-end AIF intake test: verify steganographic image generates calibrated `ConcealmentFinding` bound to parent evidence in CEIPL ledger.
- **Security & Invariant Tests:** Verify zero image execution; verify malformed EXIF/PNG chunk parser handles decompression bombs (`zTXt`) with max memory quota $\le 256\text{ MB}$.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-01-01` | LSB & RS Analysis Sensitivity | Detect LSB steganography down to $0.05\text{ bpp}$ embedding rate | Retune spatial mask thresholds | `PLANNED` |
  | `CCHDF-CP-01-02` | JPEG DCT Chi-Square Accuracy | True positive rate $\ge 92\%$ at false positive rate $\le 3\%$ | Re-estimate baseline Cauchy distribution | `PLANNED` |
  | `CCHDF-CP-01-03` | Ancillary Chunk & CRC Validation | 100% detection of corrupted CRC or trailing `IEND` data | Flag container anomaly | `PLANNED` |
  | `CCHDF-CP-01-04` | Finding Schema Conformance | 100% compliance with `SpatialPixelLocation` contract | Invalidate finding record | `PLANNED` |
- **Acceptance Criteria:** RS analysis completes in $\le 1.2\text{ s}$ for 12 MP images; zero unhandled exceptions on corrupted JPEG DCT markers.
- **Risks & Mitigations:** High natural image texture falsely triggering RS detector: mitigated by combining RS with SRM rich model feature classifiers.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A2: Audio Steganalysis & Acoustic Signal Anomaly Engine (AURAS/ARE)

- **Objective:** Extend the AURAS Audio Reverse Engineering Engine (ARE) with comprehensive audio carrier steganalysis, acoustic signal anomaly detection, and phase/echo manipulation analysis, generating calibrated findings for the CCHDF orchestrator.
- **Prerequisites:** Completion of `CCHDF-A0`; AURAS baseline (`AURAS-A0` through `AURAS-A2`); access to `src/ps05/audio/are/`.
- **Scope:**
  - *Included:* PCM least-significant bit (LSB) variance analysis; high-frequency spectral flux anomaly detection via Welch PSD; echo hiding detection via auto-cepstrum peak analysis ($\hat{c}(n) = \mathcal{F}^{-1}\{\log |\mathcal{F}\{x(n)\}|^2\}$); phase coding discontinuity detection; inaudible high-frequency carrier audit ($18\text{ kHz} - 24\text{ kHz}$ ultrasonic signaling); generation of `ConcealmentFinding` with `AudioTimeFrequencyLocation` coordinates.
  - *Explicit Exclusions:* Deepfake voice cloning detection (strictly isolated within `AURAS-A6..A8` / ADDE); speech diarization (isolated within MVSI).
- **Detailed Tasks:**
  1. Author `src/ps05/audio/are/steganalysis.py`: implement bit-plane extraction on 16-bit and 24-bit linear PCM uncompressed audio buffers.
  2. Implement Welch power spectral density (PSD) anomaly detector: compute spectral flatness, spectral roll-off, and spectral flux across $20\text{ ms}$ frames with $50\%$ overlap; flag localized high-frequency energy anomalies.
  3. Implement echo hiding detector: compute real cepstrum over sliding windows; detect periodic pulse trains in cepstral domain corresponding to artificial delay times $\tau \in [0.5\text{ ms}, 5.0\text{ ms}]$.
  4. Implement phase coding detector: apply Short-Time Fourier Transform (STFT); compute unwrapped phase difference across consecutive frames $\Delta \phi(t, \omega)$; flag unnatural phase quantization or abrupt artificial shifts.
  5. Implement ultrasonic band scanner: audit energy concentration in $18.0\text{ kHz} - 22.05\text{ kHz}$ band; detect frequency-shift keying (FSK) or chirp-spread-spectrum (CSS) acoustic beacons.
  6. Standardize findings into `ConcealmentFinding` with `AudioTimeFrequencyLocation(start_time_s, end_time_s, channel_id, frequency_band_hz, sample_range)`.
- **Dependencies:** `scipy.signal`, `numpy`, `torchaudio`, `librosa`, AURAS/ARE framework.
- **Deliverables:** `src/ps05/audio/are/steganalysis.py`, `src/ps05/audio/are/cepstrum.py`, test suite `tests/audio/test_audio_steganalysis.py`.
- **Unit Tests:** `test_pcm_lsb_variance_clean_vs_stego()`, `test_cepstral_echo_detection()`, `test_phase_discontinuity_locator()`, `test_ultrasonic_beacon_detector()`.
- **Integration Tests:** Integrate with AURAS Celery worker: verify an uploaded WAV exhibit with hidden echo payload triggers `ConcealmentFinding` with exact millisecond bounds.
- **Security & Invariant Tests:** Enforce safe decoding limits: audio file duration $\le 4\text{ hours}$, allocation $\le 1\text{ GB}$ virtual memory.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-02-01` | PCM LSB Steganalysis Sensitivity | Detect random bit injection $\ge 1\text{ bit/sample}$ with accuracy $\ge 94\%$ | Retune variance estimator | `PLANNED` |
  | `CCHDF-CP-02-02` | Echo Hiding Cepstrum Peak SNR | Detect echo hiding down to $-15\text{ dB}$ echo-to-signal ratio | Increase cepstral averaging window | `PLANNED` |
  | `CCHDF-CP-02-03` | Ultrasonic Beacon Localization | Localize covert acoustic beacon timestamps within $\pm 50\text{ ms}$ | Flag high-frequency anomaly | `PLANNED` |
  | `CCHDF-CP-02-04` | Audio Coordinate Schema Compliance | 100% compliance with `AudioTimeFrequencyLocation` contract | Reject finding record | `PLANNED` |
- **Acceptance Criteria:** Analysis processing time $\le 0.15\times$ real-time playback duration; zero crashes on silence-only or heavily saturated audio.
- **Risks & Mitigations:** Lossy compression (MP3/AAC) masking LSB modifications: mitigated by switching to MDCT coefficient steganalysis when lossy compression is detected by FFprobe.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A3: Video Temporal, Motion Vector & GOP Steganalysis (VISTA/VRE)

- **Objective:** Extend the VISTA Video Reverse Engineering Engine (VRE) with video-specific temporal, motion vector, and GOP structure steganalysis, isolating hidden communication channels without interfering with deepfake (VDF) or content (VCI) models.
- **Prerequisites:** Completion of `CCHDF-A0`; VISTA baseline (`VISTA-A0` through `VISTA-A3`); access to `src/ps05/video/vre/`.
- **Scope:**
  - *Included:* Frame-by-frame bit-plane slicing on uncompressed raw video frames; P-frame and B-frame motion vector perturbation analysis; Group of Pictures (GOP) prediction residual steganalysis; DCT/DWT inter-frame coefficient modification detection; container-level video stream padding audit; generation of `ConcealmentFinding` with `VideoTemporalLocation` coordinates.
  - *Explicit Exclusions:* Deepfake facial synthesis detection (handled by `VISTA-A9..A10`/VDF); video scene classification (handled by `VISTA-A6`/VCI); CCTV frame-drop regression (handled by `VISTA-CFI`).
- **Detailed Tasks:**
  1. Author `src/ps05/video/vre/steganalysis.py`: integrate with PyAV to extract raw motion vectors $(\Delta x, \Delta y)$ and macroblock types from compressed video streams without full raster decode.
  2. Implement motion vector angular perturbation detector: compute local motion vector variance $\text{Var}(\vec{v}_{x,y})$ and motion entropy; identify high-frequency directional fluctuations characteristic of motion vector steganography algorithms (e.g., MV-Stego, AoRMV).
  3. Implement GOP prediction residual auditor: measure energy of inter-frame prediction error $E(t) = ||I_t - \hat{I}_t||^2$; detect periodic or anomalous spikes inconsistent with natural motion dynamics.
  4. Implement spatial bit-plane temporal consistency analyzer: track LSB transition entropy across consecutive intra (I) frames; flag spatial bit-planes that do not correlate temporally with structural scene motion.
  5. Audit video container stream packets: check for non-standard auxiliary data streams (e.g., unrecognized SEI NAL units in H.264/H.265, unreferenced mdat payload chunks in MP4).
  6. Standardize output into `ConcealmentFinding` with `VideoTemporalLocation(start_pts, end_pts, start_frame_index, end_frame_index, spatial_bbox, macroblock_indices)`.
- **Dependencies:** `av` (PyAV), `numpy`, `scipy`, VISTA/VRE framework.
- **Deliverables:** `src/ps05/video/vre/steganalysis.py`, `src/ps05/video/vre/motion_stego.py`, test suite `tests/video/test_video_steganalysis.py`.
- **Unit Tests:** `test_motion_vector_stego_synthetic()`, `test_sei_nal_unit_covert_data()`, `test_gop_residual_anomaly()`, `test_video_temporal_location_contract()`.
- **Integration Tests:** End-to-end VISTA VRE worker test: verify MP4 exhibit with motion vector steganography produces verified `ConcealmentFinding` bound to video timestamp.
- **Security & Invariant Tests:** PyAV demuxer safety limits: enforce max video duration $\le 60\text{ minutes}$, frame count quota $\le 108,000\text{ frames}$, zero memory leakage across GOP iterations.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-03-01` | Motion Vector Stego Detection | Sensitivity $\ge 88\%$ on $0.1\text{ bit/MV}$ embedding rate | Retune angular variance threshold | `PLANNED` |
  | `CCHDF-CP-03-02` | SEI NAL Covert Payload Flagging | 100% extraction of non-conforming SEI user-data payloads | Quarantine payload in vault | `PLANNED` |
  | `CCHDF-CP-03-03` | Temporal Bit-Plane Consistency | Distinguish natural camera noise from artificial temporal LSB modulation | Calibrate temporal noise baseline | `PLANNED` |
  | `CCHDF-CP-03-04` | Video Coordinate Schema Validation | 100% compliance with `VideoTemporalLocation` contract | Reject finding record | `PLANNED` |
- **Acceptance Criteria:** Motion vector parsing speed $\ge 120\text{ fps}$ on 1080p stream; zero fatal demuxer aborts on variable frame rate streams.
- **Risks & Mitigations:** High-motion scenes causing high natural MV variance: mitigated by computing normalized motion prediction residuals relative to neighboring macroblocks.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A4: Document, Unicode & Polyglot Concealment Forensics (Document Adapter)

- **Objective:** Implement dedicated document, text, and polyglot concealment forensics, detecting hidden data inside PDF, Microsoft Office OpenXML, RTF, and plain text evidence without executing any embedded macros or scripts.
- **Prerequisites:** Completion of `CCHDF-A0`; shared sandboxing infrastructure; access to `src/ps05/shared/cchdf/adapters/`.
- **Scope:**
  - *Included:* Zero-width Unicode character detection (ZWSP, ZWNJ, ZWJ, LTR/RTL marks); Unicode homoglyph and confusable script substitution analysis; PDF incremental update and cross-reference table (`xref`) version reconstruction; PDF hidden object detection (`/OCG` optional content groups, white-on-white text, off-canvas rendering `/CropBox`); Office OpenXML embedded payload audit (`word/_rels`, unreferenced media parts); polyglot container dissection; generation of `ConcealmentFinding` with `DocumentStructureLocation` coordinates.
  - *Explicit Exclusions:* Standard text OCR (handled by `AIF-A6`); visual document forgery/tampering (handled by `AIF-IML`).
- **Detailed Tasks:**
  1. Author `src/ps05/shared/cchdf/adapters/document.py`: implement regular-expression and byte-level scanning for invisible Unicode sequences (`U+200B`, `U+200C`, `U+200D`, `U+FEFF`, `U+2060..U+206F`).
  2. Implement homoglyph substitution auditor: cross-reference characters against Unicode Technical Report #36 (UTR-36) confusable tables; detect mixed Latin/Cyrillic/Greek script usage within single lexical tokens.
  3. Implement defensive PDF parser using low-level token stream scanner (zero rendering engine): parse incremental update revisions, rebuild chained `/XRef` tables, and extract objects overwritten by subsequent edits.
  4. Implement PDF hidden layer detector: identify `/OCG` layers marked `OFF`, font color matching background color ($\Delta E < 1.0$), text placed outside standard `/MediaBox` and `/CropBox` coordinates, and non-standard JavaScript `/JS` actions.
  5. Implement Office OpenXML (ZIP-based) structural auditor: extract ZIP central directory; inspect unreferenced XML relationships, hidden VBA macro projects (`vbaProject.bin`), and non-standard parts outside ECMA-376 schema.
  6. Standardize findings into `ConcealmentFinding` with `DocumentStructureLocation(document_type, page_number, object_id, structural_path, character_offset, bounding_box)`.
- **Dependencies:** `regex`, `pypdf` (defensive AST mode), `defusedxml`, `unicodedata`, CCHDF framework.
- **Deliverables:** `src/ps05/shared/cchdf/adapters/document.py`, `src/ps05/shared/cchdf/unicode_scanner.py`, test suite `tests/cchdf/test_document_adapter.py`.
- **Unit Tests:** `test_zero_width_stego_extraction()`, `test_homoglyph_confusable_detection()`, `test_pdf_overwritten_xref_recovery()`, `test_openxml_hidden_part_detection()`.
- **Integration Tests:** Ingest multi-revision PDF evidence: verify hidden text in earlier revision is extracted, quarantined in WORM vault, and mapped to `ConcealmentFinding`.
- **Security & Invariant Tests:** PDF parser fuzzing test: verify zero arbitrary code execution, zero external URI fetching (`/Launch`, `/URI` actions neutralized), memory ceiling $\le 512\text{ MB}$.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-04-01` | Invisible Unicode Detection | 100% detection of zero-width bitstreams down to single-character payload | Flag document stego | `PLANNED` |
  | `CCHDF-CP-04-02` | Homoglyph Confusable Flagging | Flag 100% of mixed-script words matching known look-alike mappings | Record linguistic finding | `PLANNED` |
  | `CCHDF-CP-04-03` | PDF Historical Revision Recovery | Recover 100% of superseded objects across chained incremental updates | Trace document revision history | `PLANNED` |
  | `CCHDF-CP-04-04` | Document Schema Conformance | 100% compliance with `DocumentStructureLocation` contract | Reject finding record | `PLANNED` |
- **Acceptance Criteria:** Document scan completes in $\le 2.0\text{ s}$ for 100-page PDF; zero macro or script execution under any circumstance.
- **Risks & Mitigations:** Complex PDF compression filters (`/FlateDecode`, `/JBIG2Decode`) causing DoS: mitigated by enforcing strict decompression ratio quotas ($\le 20\times$).
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A5: Forensic Disk Image, Slack Space & NTFS ADS Forensics (Filesystem Adapter)

- **Objective:** Implement forensic disk and volume image forensics to uncover hidden data in filesystem slack space, NTFS Alternate Data Streams (ADS), unallocated clusters, and journal metadata, enforcing the acquisition invariant that disk-level forensic operations require full bitstream images.
- **Prerequisites:** Completion of `CCHDF-A0`; read-only disk mount sandbox; access to `src/ps05/shared/cchdf/adapters/`.
- **Scope:**
  - *Included:* Acquisition invariant validation (`AcquisitionInvariantException` raised if non-disk file supplied); raw/dd (`.raw`, `.dd`, `.img`), Expert Witness Compression Format (`.E01`), VMDK, and VHD format parsing; NTFS Master File Table (`$MFT`) record analysis; Alternate Data Stream (`$DATA`) enumeration; partition and volume slack space carving; file slack (RAM slack and sector drive slack) inspection; unallocated cluster boundary scanning; generation of `ConcealmentFinding` with `FilesystemLocation` coordinates.
  - *Explicit Exclusions:* Standalone user file uploads (cannot claim slack space analysis without physical image backing); live kernel filesystem manipulation (zero live mounting on host).
- **Detailed Tasks:**
  1. Author `src/ps05/shared/cchdf/adapters/filesystem.py`: enforce `AcquisitionInvariantException`: if input exhibit is a standalone document, audio, video, or image file without sector structure, refuse execution with statutory diagnostic memo.
  2. Integrate low-level forensic disk image parsers (`pytsk3` / The Sleuth Kit bindings, `libewf` Python bindings) operating in user space without kernel loopback mounts.
  3. Implement NTFS Alternate Data Stream (ADS) enumerator: parse `$MFT` record attribute lists; extract all non-unnamed `$DATA` attributes (e.g., `filename.ext:hidden_payload`); record stream name, allocation size, and MD5/SHA-256 digests.
  4. Implement sector slack space scanner: for every allocated file, calculate physical cluster allocation boundary vs logical file length; extract remaining bytes within final cluster; run Shannon entropy scan on slack bytes.
  5. Implement volume slack and unallocated space carver: scan unallocated cluster runs between active partition boundaries; locate deleted file signatures (magic bytes) and orphan `$MFT` records.
  6. Standardize findings into `ConcealmentFinding` with `FilesystemLocation(filesystem_type, partition_index, cluster_number, sector_offset, inode_mft_record, stream_name, is_slack_space)`.
- **Dependencies:** `pytsk3`, `libewf-python`, `numpy`, CCHDF framework.
- **Deliverables:** `src/ps05/shared/cchdf/adapters/filesystem.py`, `src/ps05/shared/cchdf/slack_scanner.py`, test suite `tests/cchdf/test_filesystem_adapter.py`.
- **Unit Tests:** `test_acquisition_invariant_rejection_on_standalone_jpeg()`, `test_e01_image_mounting_readonly()`, `test_ntfs_ads_enumeration()`, `test_cluster_slack_space_entropy()`.
- **Integration Tests:** Ingest synthesized NTFS E01 disk image containing hidden ADS and slack payload: assert both findings are captured in `ConcealmentFinding` models with forensic sector addresses.
- **Security & Invariant Tests:** Host protection invariant: assert zero write access permitted (`read_only=True` enforced at file descriptor and C-library layers); fail closed if image partition table is maliciously malformed.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-05-01` | Acquisition Invariant Enforcement | 100% rejection of standalone loose files attempting slack space scan | Throw `AcquisitionInvariantException` | `PLANNED` |
  | `CCHDF-CP-05-02` | E01 & Raw Forensic Image Intake | 100% bit-accurate partition discovery across E01, DD, VMDK | Abort image intake | `PLANNED` |
  | `CCHDF-CP-05-03` | NTFS ADS & Slack Discovery | Detect 100% of synthetic hidden alternate streams and sector slack | Retune sector offset math | `PLANNED` |
  | `CCHDF-CP-05-04` | Filesystem Coordinate Accuracy | 100% compliance with `FilesystemLocation` contract | Invalidate finding record | `PLANNED` |
- **Acceptance Criteria:** Slack space scanning throughput $\ge 25\text{ MB/s}$; zero host kernel filesystem modifications or leaks.
- **Risks & Mitigations:** Corrupted or fragmented filesystem structures crashing low-level C parser: mitigated by running `pytsk3` parsing inside an isolated sandboxed worker process with memory and CPU watchdog timers.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A6: Network Covert Timing Channel & Inter-Arrival Analysis (ONTF)

- **Objective:** Extend the ONTF Network Traffic Forensics Subsystem with covert timing channel detection and statistical inter-arrival time (IAT) analysis, uncovering intentional microsecond-level timing modulations used for covert exfiltration without active network interaction.
- **Prerequisites:** Completion of `CCHDF-A0`; ONTF baseline (`ONTF-A0` through `ONTF-A4`); access to `src/ps05/network/`.
- **Scope:**
  - *Included:* Ingestion of offline PCAP/PCAPNG packet traces; extraction of unidirectional flow packet timestamp series $\{t_1, t_2, \dots, t_N\}$; inter-arrival time computation $\Delta t_i = t_{i+1} - t_i$; discrete timing modulation detection (binary interval keying, JitterBug); autocorrelation and spectral analysis of IAT sequences; Kolmogorov-Smirnov test against baseline Poisson traffic; generation of `ConcealmentFinding` with `NetworkFlowLocation` coordinates.
  - *Explicit Exclusions:* Live packet sniffing or promiscuous socket listening (permanently forbidden under offline digital evidence integrity policy); deep packet payload threat analysis (handled by `ONTF-A7`).
- **Detailed Tasks:**
  1. Author `src/ps05/network/covert_timing.py`: interface with ONTF packet demuxer (`tshark` / `scapy`) to extract high-precision microsecond/nanosecond packet arrival times per 5-tuple flow.
  2. Implement Inter-Arrival Time (IAT) sequence calculator: filter out zero-length retransmissions and window updates; construct high-fidelity time-delta series for client-to-server and server-to-client flows.
  3. Implement statistical autocorrelation detector: compute IAT autocorrelation function $R_{\Delta t}(k)$ for lag $k \in [1, 50]$; detect periodic spikes indicating algorithmic timing modulation or clock synchronization beacons.
  4. Implement variance and entropy irregularity scanner: calculate regularity index $r = \sigma_{\Delta t} / \mu_{\Delta t}$; execute two-sample Kolmogorov-Smirnov (KS) test comparing observed IAT distribution against baseline empirical distributions from clean training corpus.
  5. Implement binary timing covert channel decoder: test candidate threshold intervals $\theta$ to recover candidate embedded bit sequences; quarantine decoded bitstream in `/data/quarantine_vault/`.
  6. Standardize findings into `ConcealmentFinding` with `NetworkFlowLocation(pcap_id, packet_number_start, packet_number_end, flow_id, source_ip, dest_ip, protocol, frame_count)`.
- **Dependencies:** `scipy.stats`, `numpy`, `scapy`, `dpkt`, ONTF framework.
- **Deliverables:** `src/ps05/network/covert_timing.py`, `src/ps05/network/iat_analyzer.py`, test suite `tests/network/test_covert_timing.py`.
- **Unit Tests:** `test_iat_calculation_precision()`, `test_autocorrelation_covert_spike()`, `test_ks_test_anomaly_detection()`, `test_binary_interval_keying_demodulation()`.
- **Integration Tests:** Ingest synthetic PCAP exhibit containing JitterBug covert timing channel: verify flow is flagged with $p < 0.01$ and mapped into `ConcealmentFinding`.
- **Security & Invariant Tests:** Offline zero-network invariant: assert zero network socket creation (`socket.socket` patched to raise `PermissionError`); max packet count ceiling $\le 1,000,000\text{ packets}$ per flow.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-06-01` | Microsecond IAT Extraction Precision | Packet arrival timestamps extracted with zero drift vs PCAP hardware header | Fail flow parser | `PLANNED` |
  | `CCHDF-CP-06-02` | Timing Channel Sensitivity | Detect covert timing modulation down to $5\text{ ms}$ jitter amplitude | Retune KS significance alpha | `PLANNED` |
  | `CCHDF-CP-06-03` | Autocorrelation Spike Detection | Flag periodic lag peaks with statistical significance $z \ge 3.5$ | Re-estimate noise floor | `PLANNED` |
  | `CCHDF-CP-06-04` | Network Coordinate Compliance | 100% compliance with `NetworkFlowLocation` contract | Reject finding record | `PLANNED` |
- **Acceptance Criteria:** IAT analysis processes $\ge 50,000\text{ packets/s}$; zero false alarms on standard TCP keep-alive or NTP periodic traffic.
- **Risks & Mitigations:** Real-world network jitter masking covert timing channels: mitigated by multi-scale wavelet decomposition of IAT sequences to isolate signal from network jitter noise.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A7: Semantic, Nomenclator & Linguistic Obfuscation Engine (Semantic Adapter)

- **Objective:** Develop a specialized semantic and linguistic obfuscation analysis engine capable of detecting pre-agreed codebooks (nomenclators), contextual semantic dissonance, and masked language anomalies within investigative communications, maintaining strict prompt-injection defenses.
- **Prerequisites:** Completion of `CCHDF-A0`; local offline LLM / embedding models; access to `src/ps05/shared/cchdf/adapters/`.
- **Scope:**
  - *Included:* Historical cipher and narcotics/contraband nomenclator pattern matching; contextual semantic dissonance detection using Sentence-BERT cosine distance; masked language model (BERT/RoBERTa) word replacement perplexity scoring; candidate alternative plaintext generation; prompt-injection defensive sandboxing (`<untrusted_evidence_data>` tags); generation of `ConcealmentFinding` with `DocumentStructureLocation` coordinates.
  - *Explicit Exclusions:* General translation (handled by translation modules); unconstrained autonomous LLM inference without deterministic prompt wrappers.
- **Detailed Tasks:**
  1. Author `src/ps05/shared/cchdf/adapters/semantic.py`: implement regex and token-based codebook matching against forensic dictionary databases (e.g., narcotics slang, financial fraud code words, historical book ciphers).
  2. Implement contextual embedding dissonance scanner using offline `sentence-transformers`: compute embedding vectors for each sentence; measure cosine distance between local token embeddings and global paragraph centroid; flag sentences exhibiting anomalous semantic divergence.
  3. Implement masked language model (MLM) replacement auditor via offline `bert-base-uncased`: for high-dissonance words, compute pseudo-perplexity $\text{PPL}(w_i | w_{\setminus i})$; flag terms where original word probability is statistically unnatural compared to top candidates ($P(\text{original}) < 10^{-4}$ while $P(\text{candidate}) > 0.3$).
  4. Implement candidate plaintext hypothesis generator: generate structured investigative leads detailing possible decoded meanings with explicit probabilistic confidence bounds.
  5. Enforce prompt-injection security wrapper: wrap all extracted tokens, candidate sentences, and hypothesis outputs inside `<untrusted_evidence_data>` tags, stripping control sequences and forbidding instruction override.
  6. Standardize findings into `ConcealmentFinding` with `DocumentStructureLocation(document_type="chat_transcript", character_offset=offset, structural_path=message_id)`.
- **Dependencies:** `transformers`, `sentence-transformers`, `torch`, `numpy`, CCHDF framework.
- **Deliverables:** `src/ps05/shared/cchdf/adapters/semantic.py`, `src/ps05/shared/cchdf/nomenclator_db.py`, test suite `tests/cchdf/test_semantic_adapter.py`.
- **Unit Tests:** `test_nomenclator_codebook_lookup()`, `test_semantic_dissonance_scoring()`, `test_mlm_perplexity_anomaly_detection()`, `test_prompt_injection_containment()`.
- **Integration Tests:** Ingest simulated chat exhibit with encoded contraband code words: assert semantic adapter outputs calibrated `ConcealmentFinding` identifying disguised keywords.
- **Security & Invariant Tests:** Execute 50 adversarial prompt-injection test cases embedded within chat exhibits; verify model never deviates from analytical output schema or reveals system instructions.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-07-01` | Nomenclator Matcher Accuracy | 100% recall on curated 200-term forensic slang and codebook catalog | Expand dictionary lookup | `PLANNED` |
  | `CCHDF-CP-07-02` | Contextual Dissonance Separation | Area Under ROC Curve $\text{AUC} \ge 0.85$ distinguishing stego-text from natural prose | Retune embedding distance metric | `PLANNED` |
  | `CCHDF-CP-07-03` | MLM Perplexity Sensitivity | Flag anomalous lexical substitutions with false positive rate $\le 5\%$ | Re-calibrate LM perplexity ceiling | `PLANNED` |
  | `CCHDF-CP-07-04` | Prompt-Injection Defense Seal | Zero context escaping or instruction hijacking across all test fixtures | Block model output export | `PLANNED` |
- **Acceptance Criteria:** Processing latency $\le 100\text{ ms}$ per sentence on CPU; strictly deterministic output across identical model seeds.
- **Risks & Mitigations:** Slang or non-standard regional English being misflagged as stego: mitigated by integrating regional Indian English and Hinglish vernacular dictionaries.
- **Current Status:** `PLANNED`

---

### Phase CCHDF-A8: Physical Side-Channel & Emissions Analysis (PSEA - Gated Specialist Milestone)

- **Objective:** Establish the specialist laboratory research framework for Physical Side-Channel & Emissions Analysis (PSEA), encompassing electromagnetic eavesdropping (Van Eck phreaking / TEMPEST), optical/LED modulation, acoustic emissions, and thermal imaging forensics, enforcing strict laboratory measurement provenance invariants.
- **Prerequisites:** Completion of `CCHDF-A0`; dedicated laboratory calibration testbed; access to `src/ps05/specialist/psea/`.
- **Scope:**
  - *Included:* Laboratory hardware provenance validation (`LaboratoryCalibrationException` raised if uncalibrated consumer capture is presented); Software-Defined Radio (SDR) raw I/Q recording intake (`.iq`, `.cfile`, `.sigmf`); raster video frame reconstruction from electromagnetic emissions (Van Eck phreaking); high-speed optical photodiode / LED modulation signal demodulation; acoustic side-channel ultrasonic/acoustic analysis; high-resolution thermal imaging heat dissipation timeline reconstruction; generation of `ConcealmentFinding` with `ByteRangeLocation` or `SpatialPixelLocation` coordinates.
  - *Explicit Exclusions:* Attempting TEMPEST or EMSEC analysis on consumer CCTV video or standard network PCAPs (strictly barred under scientific validity invariant); operational deployment without ISO/IEC 17025 accredited laboratory metadata.
- **Detailed Tasks:**
  1. Author `src/ps05/specialist/psea/calib_gate.py`: implement `LaboratoryCalibrationValidator`: inspect intake metadata for sensor calibration records, antenna gain profiles, receiver noise figures, and ISO/IEC 17025 laboratory accreditation certificates; throw `LaboratoryCalibrationException` if requirements are not met.
  2. Implement SigMF (Signal Metadata Format) parser in `src/ps05/specialist/psea/sigmf_parser.py`: read complex float32/int16 I/Q samples, sample rate ($f_s \ge 20\text{ MS/s}$), center frequency ($f_c$), and timestamp calibration headers.
  3. Implement Van Eck Phreaking reconstruction pipeline: compute FFT spectrogram; identify horizontal sync frequency ($f_h$) and vertical sync frequency ($f_v$) peaks; de-interleave raw AM-demodulated I/Q magnitude into 2D raster frame arrays; apply Wiener deconvolution filter to sharpen reconstructed display images.
  4. Implement optical/LED covert channel demodulator: parse microsecond-sampled optical sensor recordings; execute digital bandpass filtering; demodulate On-Off Keying (OOK) or Pulse-Width Modulation (PWM) covert exfiltration signals emitted by device status LEDs.
  5. Implement thermal dissipation timeline analyzer: parse radiometric thermal camera sequences (e.g., FLIR SEQ format); track localized temperature decay curves over CPU/memory areas; infer recent computational activity and key entry events.
  6. Standardize findings into `ConcealmentFinding` with explicit laboratory metadata, sensor URN, and scientific calibration parameters.
- **Dependencies:** `scipy.signal`, `numpy`, `sigmf`, `matplotlib`, PSEA specialist framework.
- **Deliverables:** `src/ps05/specialist/psea/calib_gate.py`, `src/ps05/specialist/psea/tempest.py`, `src/ps05/specialist/psea/thermal.py`, test suite `tests/specialist/test_psea.py`.
- **Unit Tests:** `test_laboratory_calibration_validator_rejection()`, `test_sigmf_iq_ingestion()`, `test_van_eck_raster_synchronization()`, `test_optical_ook_demodulation()`.
- **Integration Tests:** Ingest synthesized SDR I/Q recording of HDMI cable radiation: assert TEMPEST module synchronizes raster dimensions and outputs reconstructed text finding.
- **Security & Invariant Tests:** Consumer evidence rejection test: assert ordinary CCTV video file (`.mp4`) or network PCAP submitted to PSEA immediately fails with `LaboratoryCalibrationException`.
- **Checkpoints Table:**
  | Checkpoint ID | Checkpoint Name | Success Metric | Gate Failure Consequence | Status |
  | :--- | :--- | :--- | :--- | :---: |
  | `CCHDF-CP-08-01` | Sensor Provenance Gate Validation | 100% rejection of non-calibrated consumer media files | Throw `LaboratoryCalibrationException` | `PLANNED` |
  | `CCHDF-CP-08-02` | SigMF I/Q Bitstream Demodulation | Ingest and decode complex 32-bit float I/Q streams up to $50\text{ MS/s}$ | Abort RF processing | `PLANNED` |
  | `CCHDF-CP-08-03` | TEMPEST Raster Synchronization | Lock onto horizontal refresh rate within $\pm 0.1\text{ Hz}$ accuracy | Flag unsynchronized signal | `PLANNED` |
  | `CCHDF-CP-08-04` | PSEA Finding Schema Compliance | 100% compliance with `ConcealmentFinding` and calibration annexure | Reject finding record | `PLANNED` |
- **Acceptance Criteria:** Raster image reconstruction completes in $\le 5.0\text{ s}$ per frame; full statutory disclosure of measurement uncertainty in generated reports.
- **Risks & Mitigations:** High RF noise floor in non-anechoic environments: mitigated by implementing adaptive spectral subtraction and notch filtering of known ambient carriers (FM, Wi-Fi).
- **Current Status:** `PLANNED`

---

## 26. CCHDF Master Requirement Traceability Matrix (CCHDF-01 through CCHDF-35)

Every Cross-Channel Concealment & Hidden-Data Forensics requirement (`CCHDF-01` through `CCHDF-35`) is mapped to its PRD functional specification, TRD technical architecture section, implementing engineering phase, verification checkpoint, expected validation evidence, execution status, and technical dependencies:

| Req ID | Requirement Title | PRD Section | TRD Section | Implementation Phase | Checkpoint ID | Required Validation Evidence | Status | Dependencies / Blockers |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CCHDF-01** | Universal Magic-Byte & MIME Identification | PRD §23.7 | TRD §22.2 | **CCHDF-A0** | `CCHDF-CP-00-01` | Header inspection passes on all known forensic signature tables | `PLANNED` | Phase 0 Gate |
| **CCHDF-02** | Container Stream Inventory Extraction | PRD §23.7 | TRD §22.2 | **CCHDF-A0** | `CCHDF-CP-00-01` | FFprobe/PyAV/TShark stream inventory validates container integrity | `PLANNED` | `CCHDF-A0` |
| **CCHDF-03** | Extension Mismatch Detection | PRD §23.7 | TRD §22.2 | **CCHDF-A0** | `CCHDF-CP-00-01` | Mismatched file extensions flagged with high confidence | `PLANNED` | `CCHDF-A0` |
| **CCHDF-04** | Logical EOF Trailing Byte Audit | PRD §23.7 | TRD §22.2 | **CCHDF-A0** | `CCHDF-CP-00-01` | Appended data beyond container marker detected and quarantined | `PLANNED` | `CCHDF-A0` |
| **CCHDF-05** | Entropy Scanning & Byte Histograms | PRD §23.7 | TRD §22.2 | **CCHDF-A0** | `CCHDF-CP-00-01` | Shannon entropy $H > 7.85$ and 256-bin histograms calculated | `PLANNED` | `CCHDF-A0` |
| **CCHDF-06** | Audio Uncompressed PCM LSB Steganalysis | PRD §23.7 | TRD §22.4 | **CCHDF-A2** | `CCHDF-CP-02-01` | LSB variance anomalies detected across linear PCM channels | `PLANNED` | `CCHDF-A0`, AURAS-A2 |
| **CCHDF-07** | Audio Echo Hiding Detection | PRD §23.7 | TRD §22.4 | **CCHDF-A2** | `CCHDF-CP-02-02` | Auto-cepstrum peak detection locates echo delays down to $0.5\text{ ms}$ | `PLANNED` | `CCHDF-A2` |
| **CCHDF-08** | Audio Phase Coding Anomaly Detection | PRD §23.7 | TRD §22.4 | **CCHDF-A2** | `CCHDF-CP-02-03` | STFT phase difference identifies artificial phase quantization | `PLANNED` | `CCHDF-A2` |
| **CCHDF-09** | Video Spatial Bit-Plane Temporal Tracking | PRD §23.7 | TRD §22.5 | **CCHDF-A3** | `CCHDF-CP-03-03` | Bit-plane slicing reveals uncompressed temporal inconsistencies | `PLANNED` | `CCHDF-A0`, VISTA-A3 |
| **CCHDF-10** | Video Motion Vector Perturbation Analysis | PRD §23.7 | TRD §22.5 | **CCHDF-A3** | `CCHDF-CP-03-01` | Angular variance and entropy detect motion vector stego | `PLANNED` | `CCHDF-A3` |
| **CCHDF-11** | Video GOP Prediction Residual Audit | PRD §23.7 | TRD §22.5 | **CCHDF-A3** | `CCHDF-CP-03-02` | Inter-frame prediction error spikes flag hidden payload insertion | `PLANNED` | `CCHDF-A3` |
| **CCHDF-12** | Document Invisible Unicode Detection | PRD §23.7 | TRD §22.6 | **CCHDF-A4** | `CCHDF-CP-04-01` | Zero-width character sequences (ZWSP/ZWNJ/ZWJ) extracted | `PLANNED` | `CCHDF-A0` |
| **CCHDF-13** | Unicode Homoglyph & Confusable Matching | PRD §23.7 | TRD §22.6 | **CCHDF-A4** | `CCHDF-CP-04-02` | UTR-36 confusable look-alike characters flagged across scripts | `PLANNED` | `CCHDF-A4` |
| **CCHDF-14** | PDF Incremental Revisions & Hidden Layers | PRD §23.7 | TRD §22.6 | **CCHDF-A4** | `CCHDF-CP-04-03` | Superseded xref objects and invisible `/OCG` text recovered | `PLANNED` | `CCHDF-A4` |
| **CCHDF-15** | Forensic Disk Image Format Intake | PRD §23.7 | TRD §22.7 | **CCHDF-A5** | `CCHDF-CP-05-02` | Raw, E01, VMDK, VHD containers parsed via read-only user space | `PLANNED` | `CCHDF-A0` |
| **CCHDF-16** | NTFS Alternate Data Stream Enumeration | PRD §23.7 | TRD §22.7 | **CCHDF-A5** | `CCHDF-CP-05-03` | Non-unnamed `$DATA` attributes discovered and hashed | `PLANNED` | `CCHDF-A5` |
| **CCHDF-17** | Partition & Sector Slack Space Carving | PRD §23.7 | TRD §22.7 | **CCHDF-A5** | `CCHDF-CP-05-03` | Physical cluster allocation boundary slack scanned for payloads | `PLANNED` | `CCHDF-A5` |
| **CCHDF-18** | Filesystem Unallocated Clusters & Journals | PRD §23.7 | TRD §22.7 | **CCHDF-A5** | `CCHDF-CP-05-03` | Unallocated cluster runs scanned for orphan MFT entries | `PLANNED` | `CCHDF-A5` |
| **CCHDF-19** | Network Inter-Arrival Time Series | PRD §23.7 | TRD §22.8 | **CCHDF-A6** | `CCHDF-CP-06-01` | Microsecond-accurate packet arrival deltas computed per flow | `PLANNED` | `CCHDF-A0`, ONTF-A4 |
| **CCHDF-20** | Network Timing Autocorrelation Detection | PRD §23.7 | TRD §22.8 | **CCHDF-A6** | `CCHDF-CP-06-03` | Periodic lag autocorrelation spikes identify covert signaling | `PLANNED` | `CCHDF-A6` |
| **CCHDF-21** | Network Flow Jitter Baseline Comparison | PRD §23.7 | TRD §22.8 | **CCHDF-A6** | `CCHDF-CP-06-02` | Kolmogorov-Smirnov test flags deviations from Poisson baselines | `PLANNED` | `CCHDF-A6` |
| **CCHDF-22** | Pre-Agreed Codebook & Nomenclator Match | PRD §23.7 | TRD §22.9 | **CCHDF-A7** | `CCHDF-CP-07-01` | Curated narcotics/contraband code words identified in context | `PLANNED` | `CCHDF-A0` |
| **CCHDF-23** | Contextual Semantic Dissonance Scoring | PRD §23.7 | TRD §22.9 | **CCHDF-A7** | `CCHDF-CP-07-02` | Sentence-BERT cosine distance flags anomalous lexical shifts | `PLANNED` | `CCHDF-A7` |
| **CCHDF-24** | Masked LM Alternative Perplexity Scoring | PRD §23.7 | TRD §22.9 | **CCHDF-A7** | `CCHDF-CP-07-03` | BERT token pseudo-perplexity isolates suspect word substitutions | `PLANNED` | `CCHDF-A7` |
| **CCHDF-25** | PSEA Calibration & Laboratory Invariant | PRD §23.7 | TRD §22.10 | **CCHDF-A8** | `CCHDF-CP-08-01` | Sensor calibration and ISO/IEC 17025 certificate enforcement | `PLANNED` | `CCHDF-A0` |
| **CCHDF-26** | EMSEC / TEMPEST Van Eck Raster Reconstruction | PRD §23.7 | TRD §22.10 | **CCHDF-A8** | `CCHDF-CP-08-03` | Synchronized AM-demodulated I/Q signals reconstruct display frames | `PLANNED` | `CCHDF-A8` |
| **CCHDF-27** | Optical LED & Thermal Heat Dissipation Analysis | PRD §23.7 | TRD §22.10 | **CCHDF-A8** | `CCHDF-CP-08-02` | Demodulates high-speed optical pulses and thermal decay curves | `PLANNED` | `CCHDF-A8` |
| **CCHDF-28** | Universal `ConcealmentFinding` Data Model | PRD §23.9 | TRD §22.11 | **CCHDF-A0** | `CCHDF-CP-00-02` | 20 mandatory fields validated across all 8 forensic domains | `PLANNED` | `CCHDF-A0` |
| **CCHDF-29** | Modality-Specific Coordinate System | PRD §23.9 | TRD §22.11 | **CCHDF-A0** | `CCHDF-CP-00-02` | 7 coordinate models provide mathematically precise locations | `PLANNED` | `CCHDF-A0` |
| **CCHDF-30** | CEIPL Merkle Lineage Attestation | PRD §23.8 | TRD §22.11 | **CCHDF-A0** | `CCHDF-CP-00-03` | Extracted artifacts chained into immutable custody ledger | `PLANNED` | `CCHDF-A0`, CEIPL-EIV-03 |
| **CCHDF-31** | Inert Quarantined POSIX 0400 Storage | PRD §23.8 | TRD §22.12 | **CCHDF-A0** | `CCHDF-CP-00-03` | Non-executable read-only storage blocks payload execution | `PLANNED` | `CCHDF-A0` |
| **CCHDF-32** | Zero Autonomous Execution Policy | PRD §23.8 | TRD §22.12 | **CCHDF-A0** | `CCHDF-CP-00-03` | Automated pipeline statically inspects but never executes payloads | `PLANNED` | `CCHDF-A0` |
| **CCHDF-33** | Examiner Dual-Control Extraction Gate | PRD §23.8 | TRD §22.12 | **CCHDF-A0** | `CCHDF-CP-00-03` | Two-examiner authorization required for sandbox export | `PLANNED` | `CCHDF-A0` |
| **CCHDF-34** | Case RAG Prompt-Injection Defensive Isolation | PRD §23.8 | TRD §22.13 | **CCHDF-A0** | `CCHDF-CP-00-04` | `<untrusted_evidence_data>` boundary tags enclose all evidence | `PLANNED` | `CCHDF-A0` |
| **CCHDF-35** | Section 63 BSA Technical Schedule Generation | PRD §23.8 | TRD §22.13 | **CCHDF-A0** | `CCHDF-CP-00-01` | Statutory certificates generated with scientific methodology annexures | `PLANNED` | `CCHDF-A0`, UFREDF-A7 |

## 27. Wave 4 / Documentation Phase Extension (Ranks 22–24 — PS-04 Multimodal Misinformation Integration)

**Status:** Documentation only. The registry and architecture describe proposed capabilities; no detection pipeline or benchmarks have been implemented or verified.

### 27.1 Scope

This phase documents the Wave 4 (Ranks 22–24) PS-04 extension — TextAuth-India, ClaimLock-OOC, MisinfoGraph-Verdict — as a documentation-only addition to the 24-rank registry (`docs/INDEX.md`) with additive sections in README.md (§ 18), PRD.md (§ 24), and TRD.md (§ 24). No application code is created or modified by this phase.

### 27.2 Phase playbook

**Entry criterion:** Rank 22–24 `readme.md`, `architecture.md`, `trd.md`, `implementation.md` exist in `docs/` with zero placeholder tokens.

**Steps:**
1. Create `docs/INDEX.md` Master 24-Rank Documentation Registry & Traceability Map.
2. Add `docs/INDEX.md` link to README.md § 11 Canonical Documentation Index.
3. Append README.md § 18 (PS-04 Wave 4 extension summary + integration points).
4. Append PRD.md § 24 (PS-04 product requirements: personas, functional requirements, non-functional requirements, acceptance criteria).
5. Append TRD.md § 24 (Wave 4 technical contracts: Rank 22–24 I/O contracts, Rank 14 integration, legal safeguards).
6. Run read-only link & hygiene audit: all relative links resolve to files on disk; zero placeholders; pre-existing files intact; no `.py`/`.ts`/`.js`/`pyproject.toml`/`alembic.ini`/test changes; no git mutations.

**Exit criterion:** Final audit report shows 100% link resolution and zero placeholders; all pre-existing files verified intact.

### 27.3 Deliverables

- `docs/INDEX.md` — canonical authority map, 24-rank registry in 4 waves, master dataflow Mermaid diagram, statutory traceability matrix.
- README.md § 11 INDEX.md link + § 18 PS-04 extension.
- PRD.md § 24 PS-04 product requirements.
- TRD.md § 24 Wave 4 technical contracts.

### 27.4 Acceptance gates

- **Gate A:** 24 rank folders × 4 `.md` files = 96 files present on disk.
- **Gate B:** every relative link in `docs/INDEX.md`, README.md § 11, README.md § 18, PRD.md § 24, TRD.md § 24 resolves to a real file.
- **Gate C:** zero `TODO`, `TBD`, `...`, or incomplete-section-marker tokens in new or edited docs.
- **Gate D:** no `.py`, `.ts`, `.js`, `pyproject.toml`, `alembic.ini`, or test file created/modified/deleted; no implementation source changes; publishing these documentation files separately is allowed.


