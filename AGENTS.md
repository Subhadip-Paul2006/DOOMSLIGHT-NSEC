# DOOMSLIGHT-NSEC: Codex project instructions

## Hard boundaries

1. **Ask before every GitHub push or write.** Prepare and test locally. Before publishing, show the repository, ref, exact commit SHA(s), changed files, and test results. Wait for explicit approval for that operation, then verify the remote result. Earlier approvals, retries, new commits, and changed refs are not authorization. This also covers connector/API/browser writes, PR creation, releases, and workflow dispatch. Never bypass a hook, rule, approval, or branch protection. Use the separate owner-controlled publishing path described in [Codex setup](docs/engineering/CODEX-SETUP.md); Codex coding sessions do not hold GitHub write credentials.
2. **Do not access real environment files.** Never read, print, search, source, copy, modify, stage, or transmit any real dotenv file, any variant or backup, or the owner's environment/credential store. This applies across tools and delegated agents. Modify only the tracked sample file, using safe placeholders. Do not load secrets into tests, logs, prompts, or subprocesses. Do not grant the coding workspace secret access to unblock a task.
3. **Backend only for this stage.** Python and Rust are the backend stacks; no frontend implementation, model training, real evidence ingest, deployment, or connector setup is implied by this scaffold. Do not implement a phase or engine until its scope is explicitly authorized.
4. **One rank, one owning entry point.** Follow [engine ownership](docs/engineering/ENGINE-LAYOUT.md) and the rank registry. A rank's entry point must contain only its own engine logic. Complex private helpers may live under that rank, not another rank. Exchange typed inputs/outputs through shared contracts and orchestration; no direct cross-rank imports, UI imports, or duplicate Python/Rust engines. Any Rust acceleration must have a documented narrow interface and one canonical owner.
5. **Prove work with tests.** Start with synthetic fixtures and a failing regression where practical. Run focused tests and relevant wider checks. Record the exact commands, results and limits; never report an unrun test, model-quality improvement, evidentiary conclusion or completed phase as verified. Training/fine-tuning requires separate approval, authorized datasets, contamination controls, and a frozen holdout.

Read the existing design constraints below as requirements, not current implementation. If any legacy document conflicts with the rules above, stop and ask rather than widening scope.

---

## Existing subsystem design and ownership notes

## 1. Subsystem Architecture & Engine Ownership

This document codifies canonical module boundaries, agent responsibilities, and operational contracts for the Digital Evidence Authenticity & Integrity Verification Platform.

---

### 1.1 VISTA Subsystem Ownership (Five Canonical Engines)

The VISTA (Video Integrity, Synchronization & Tampering Analysis) subsystem maintains five canonical forensic detection engines. No sixth VISTA engine is permitted.

| Engine | Canonical Package | Primary Responsibility | Input Contract | Output Contract |
|---|---|---|---|---|
| **VRE** | `ps05.engines.vista.vre` | Video Reverse Engineering: defensive container decoding, GOP analysis, PTS/DTS timing extraction, VFR cadence jitter, macroblock telemetry, and CFITSA temporal integrity analysis under CCTV profile. | Pre-validated video exhibit bytes & CEIPL hash baseline | `FrameSequence`, `ContainerTelemetry`, `CFITSAFinding[]` |
| **AFB** | `ps05.engines.vista.afb` | Audio Forensic Bridge: lossless stream extraction, 16 kHz Mono Float32 standardization, CEIPL derived artifact registration, and asynchronous routing to the AURAS subsystem. | Decoded container bitstream & audio track metadata | Derived audio artifact manifest with CEIPL lineage |
| **AVSC** | `ps05.engines.vista.avsc` | Audio-Visual Synchronization & Correspondence: face landmark tracking, lip-sync correspondence, audiovisual cross-modal synchronization, and authorized 1:1 facial biometric comparisons via AIF-FPA. | `FrameSequence` & standardized audio stream | Synchronization drift curves, lip-sync correlation scores |
| **VDF** | `ps05.engines.vista.vdf` | Video Deepfake & AI-Generation Detection: spatial face-swap detection, temporal GAN/diffusion artifact analysis, video generative model attribution, out-of-distribution (OOD) uncertainty calibration. | Decoded face crops and temporal frame sequences | Calibrated deepfake likelihood, spatio-temporal heatmap |
| **VCI** | `ps05.engines.vista.vci` | Video Content Intelligence: object classification, YOLO person/vehicle detection, ByteTrack tracking, people counting, ALPR candidate extraction, and OSD text candidate OCR. | Decoded `FrameSequence` | `VCIUnifiedInventoryReport`, tracklet telemetry |

---

### 1.2 Cross-Cutting & Supporting Subsystems

| Subsystem | Namespace | Core Responsibility |
|---|---|---|
| **VSCR** | `ps05.engines.vista.vscr` | **Video Source Classification & Routing**: Independent cross-cutting intake triage component. Evaluates media stream validity and discriminates between General Video and CCTV Surveillance footage via multi-signal corroboration. |
| **CEIPL** | `ps05.core.crypto` / `ps05.shared.integrity` | **Cryptographic Evidence Integrity & Provenance Layer**: Direct raw dual-hashing (SHA-256 + SHA3-512), WORM vault enforcement, RFC 8785 canonical JSON manifests, Merkle custody trees, and tamper halting. |
| **CMMS** | `ps05.engines.cmms` | **Cross-Media Metadata Service**: Extraction of container, EXIF, XMP, IPTC, and vendor technical metadata; strict separation of user-submitted metadata from verified technical metadata. |
| **CSTV** | `ps05.engines.cstv` | **Cross-Source Timestamp Verification**: PTS/DTS timeline reconstruction, multi-camera clock drift regression, cross-stream corroboration. |
| **CFITSA** | `ps05.engines.vista.vre` (CCTV Profile) | **CCTV Frame Integrity & Temporal Sequence Analysis**: Dropped frame detection, frozen sequence localization, duplicate frame runs, and OSD clock continuity regression. |
| **AURAS** | `ps05.engines.audio` | **Dedicated Audio Forensics**: ARE (signal integrity, PELT splicing), MVSI (diarization, Indian LID), and ADDE (audio deepfake detection). |
| **UFD / UFW** | `ps05.ui` / `ps05.workbench` | **Examiner Dashboard & Workbench**: Interactive verification, examiner disposition management (`CONFIRMED`, `REJECTED`, `INCONCLUSIVE`, `NOT_REVIEWED`), manual overrides. |
| **UFREDF** | `ps05.reporting` | **Unified Forensic Reporting & Evidence Dossier**: Compilation of court-certified dossiers adhering to Section 65B Indian Evidence Act and Section 63 Bharatiya Sakshya Adhiniyam 2023. |

---

### 1.3 Non-Negotiable Operational Invariants

1. **One Shared VRE Decoding Implementation**: General video and CCTV surveillance footage must enter the exact same canonical VRE defensive decoding implementation. No duplicate CCTV decoders are permitted.
2. **Conditional CCTV Profile Activation**: CCTV-specific capabilities (CFITSA, OSD clock OCR, multi-channel correlation) are dynamically enabled via the CCTV Forensic Profile when `cctv_profile_eligible == True`.
3. **Multi-Signal CCTV Corroboration**: A video is never classified as CCTV based solely on filename, extension, or isolated visual text overlays. Multi-signal corroboration across at least two distinct categories is mandatory.
4. **Original Exhibit Immutability**: Seized original evidence bytes are strictly read-only. The system never modifies, transcodes, or overwrites original exhibits.
5. **Cryptographic Lineage**: Every derived artifact (frame, extracted audio track, bounding box, finding) must carry cryptographically verifiable SHA-256 lineage back to the original exhibit.
6. **Integrity Mismatch Halting**: Any pre-decode hash mismatch immediately halts downstream forensic processing and triggers critical alerts.
