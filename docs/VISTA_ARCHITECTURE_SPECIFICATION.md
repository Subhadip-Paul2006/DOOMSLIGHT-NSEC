# VISTA Architecture Specification & Unified Video Forensics Pipeline

**Subsystem:** VISTA — Video Integrity, Synchronization & Tampering Analysis  
**Intake Layer:** VSCR — Video Source Classification & Routing  
**Standard:** Section 65B Indian Evidence Act (IEA) / Section 63 Bharatiya Sakshya Adhiniyam (BSA 2023)  
**Visualization Engine:** Archify (offline-static JSON IR)

---

## 1. Executive Architecture Summary

The **VISTA** subsystem provides judicial forensic integrity analysis, temporal sequence verification, and multi-modal correspondence for seized digital video evidence. 

The core architectural paradigm is:
```
One Evidence Intake System
  └─► One Intelligent VSCR Classification & Routing Layer
        └─► One Validated Shared VRE Processing Pipeline
              ├─► Conditional CCTV Forensic Profile (CFITSA)
              └─► Parallel Specialized Forensic Engines (VRE, AFB, AVSC, VDF, VCI)
                    └─► Cross-Source Temporal Alignment (CSTV)
                          └─► Unified Findings Consolidation
                                └─► Examiner Review (UFD / UFW)
                                      └─► Certified Forensic Dossier (UFREDF)
```

---

## 2. Canonical Engine Boundaries

VISTA comprises exactly five canonical detection engines and one cross-cutting intake classification service:

| Component | Responsibility Boundary | Canonical Module |
|---|---|---|
| **VSCR** | Media kind validation & source profile classification (General vs CCTV) | `ps05.engines.vista.vscr` |
| **VRE** | Defensive decoding, GOP cadence, PTS/DTS extraction, variable frame rate analysis, and CFITSA temporal frame integrity | `ps05.engines.vista.vre` |
| **AFB** | Lossless audio track copy extraction & direct routing to AURAS | `ps05.engines.vista.afb` |
| **AVSC** | Face tracking, audio-visual sync, lip-sync, authorized 1:1 reference comparison | `ps05.engines.vista.avsc` |
| **VDF** | AI-generated video detection, face swaps, GAN/diffusion temporal artifacts | `ps05.engines.vista.vdf` |
| **VCI** | Person/vehicle detection, ByteTrack tracking, people counting, ALPR, OSD OCR | `ps05.engines.vista.vci` |

---

## 3. The 12-Step Unified Processing Sequence

### Step 1 — Evidence Intake & Preservation (CEIPL)
- Direct pre-decode dual hashing: SHA-256 and SHA3-512 calculated simultaneously.
- WORM vault registration (POSIX 0400 / Object Lock).
- Initial custody event logged to append-only Merkle ledger.
- Original exhibit bytes are strictly immutable.

### Step 2 — Cross-Media Metadata Extraction (CMMS)
- Deep container parsing via FFprobe / ExifTool sandbox.
- User-submitted metadata is strictly segregated from technical metadata.

### Step 3 — Safe Video Preflight
- Sandboxed probe establishing stream validity, dimensions, codecs, frame rate, and quarantine status.

### Step 4 — VSCR Source Classification
- Independent evaluation of `MediaKind` and `SourceProfile`.
- Multi-signal corroboration across container metadata, hardware signatures, and visual indicators.
- Emits versioned `VideoSourceClassification` with calibrated confidence intervals.

### Step 5 — Video Validation Gate
- Defensive parsing ensuring bitstream readability before full processing.

### Step 6 — Shared Canonical VRE Decoding
- The unified PyAV / FFprobe defensive decoder processes both general video and CCTV footage.
- Emits standardized `FrameSequence` (with 5-coordinate dimension telemetry) and `ContainerTelemetry`.

### Step 7 — Conditional CCTV Profile Activation
- If `cctv_profile_eligible == True`, activates CCTV Forensic Profile extensions:
  - CFITSA dropped/frozen/duplicate/inserted frame detection.
  - OSD clock continuity regression.
  - DVR/NVR multi-channel alignment.

### Step 8 — Unified Parallel Forensic Execution
- Parallel execution of decoupled branches:
  - **Branch A (VRE / CFITSA):** Bitstream integrity, cadence anomalies, optical flow.
  - **Branch B (VCI):** YOLOv8 person/vehicle detection, ByteTrack tracking, ALPR candidates.
  - **Branch C (AVSC / AIF):** Facial landmarking, lip-sync correspondence.
  - **Branch D (VDF):** AI generation & face-swap detection with OOD handling.
  - **Branch E (AFB / AURAS):** Lossless audio extraction routed to AURAS Celery queues.

### Step 9 — Temporal & Cross-Source Correlation (CSTV)
- Multi-camera timeline alignment, OSD clock drift regression, PTS cross-correlation.

### Step 10 — Findings Consolidation
- Aggregation of all engine findings into `VCIUnifiedInventoryReport`.
- CEIPL cryptographic lineage bound to every finding.

### Step 11 — Examiner Review (UFD / UFW)
- Findings presented to certified forensic examiner.
- Examiner records formal dispositions (`CONFIRMED`, `REJECTED`, `INCONCLUSIVE`).

### Step 12 — Final Forensic Report (UFREDF)
- Generation of court-admissible Section 65B IEA / Section 63 BSA certified PDF dossiers.

---

## 4. The 10 Canonical Mermaid Architecture Diagrams

### Diagram 1: Complete Evidence-Intake Architecture
```mermaid
flowchart TB
    subgraph INTAKE["1️⃣ Evidence Intake & Custody Layer (CEIPL)"]
        EXHIBIT["Seized Digital Exhibit<br/>(MP4 / MKV / AVI / DAV / SEC)"] --> HASHER["Direct Raw Hasher<br/>(SHA-256 & SHA3-512 in Single Pass)"]
        HASHER --> WORM["WORM Storage Vault<br/>(POSIX 0400 / Object Lock)"]
        WORM --> REG["Evidence Registry<br/>(Assigns case_id, evidence_id, intake_run_id)"]
        REG --> MERKLE["Append-Only Merkle Custody Log<br/>(RFC 6962 Leaf Insert)"]
        REG --> MANIFEST["RFC 8785 Canonical Intake Manifest<br/>(Ed25519 Signed)"]
    end

    subgraph TRIAGE["2️⃣ Intake Triage & Sandboxed Preflight"]
        MANIFEST --> PROBE["Safe Bounded Probe<br/>(PyAV / FFprobe Sandbox)"]
        PROBE --> SANITIZE{"Container Valid & Safe?"}
        SANITIZE -->|No / Corrupt / Bomb| QUARANTINE["Security Quarantine<br/>(Record Integrity Alert & Halt)"]
        SANITIZE -->|Yes: Streams Probed| VSCR_GATE["VSCR Classification Service"]
    end
```

### Diagram 2: VSCR Classification & Routing Architecture
```mermaid
flowchart TD
    PROBE_DATA["SafeProbeResult & Technical Metadata"] --> VSCR_CORE["VSCR Multi-Signal Classifier"]

    subgraph SIGNALS["Multi-Signal Forensic Evaluation"]
        VSCR_CORE --> S_CONT["Container & Technical Metadata<br/>• Surveillance formats (.dav, .sec)<br/>• Surveillance fps (5, 6.25, 8, 10, 12.5)<br/>• Absent audio stream"]
        VSCR_CORE --> S_HW["Surveillance Hardware Signatures<br/>• Magic bytes (DAFH, DHAV, SEC4, HIK1)<br/>• Vendor tags (Dahua, Hikvision, Uniview)<br/>• Companion manifests (.idx, export.xml)"]
        VSCR_CORE --> S_VIS["Visual Overlays & Patterns<br/>• OSD timestamp pattern (YYYY-MM-DD HH:MM:SS)<br/>• Camera/channel labels (CH01, CAM 02)<br/>• Fixed surveillance perspective"]
        VSCR_CORE --> S_TEMP["Temporal Cadence<br/>• Variable frame rate jitter<br/>• Frame-skip load shedding"]
    end

    S_CONT & S_HW & S_VIS & S_TEMP --> CORROB{"Corroboration Logic:<br/>≥2 Distinct Categories OR<br/>Hardware Magic Bytes?"}

    CORROB -->|Yes| CCTV_MATCH["SourceProfile: CCTV_SURVEILLANCE<br/>Subtype: DVR_EXPORT / NVR_EXPORT / IP_CAM<br/>Status: CLASSIFIED<br/>cctv_profile_eligible = True"]
    CORROB -->|No Indicators| GEN_MATCH["SourceProfile: GENERAL_VIDEO<br/>Subtype: ORDINARY_RECORDING<br/>Status: CLASSIFIED<br/>cctv_profile_eligible = False"]
    CORROB -->|Isolated Overlay Only| AMBIG_MATCH["SourceProfile: UNKNOWN_OR_AMBIGUOUS<br/>Status: AMBIGUOUS (Uncertainty Interval)<br/>cctv_profile_eligible = False"]

    CCTV_MATCH & GEN_MATCH & AMBIG_MATCH --> CONTRACT["VideoSourceClassification Record<br/>(Version 1.0.0, CEIPL Lineage Linked)"]
```

### Diagram 3: General Video Workflow
```mermaid
flowchart LR
    EXHIBIT["General Video Exhibit"] --> VSCR["VSCR: Classified GENERAL_VIDEO"]
    VSCR --> VRE_GATE["Shared VRE Pipeline"]
    VRE_GATE --> DECODE["VRE Defensive Bitstream Decoding"]
    DECODE --> FRAMES["FrameSequence & ContainerTelemetry"]
    FRAMES --> PARALLEL["Parallel Specialized Engines<br/>(VRE, AFB, AVSC, VDF, VCI)"]
    PARALLEL --> FUSION["Findings Consolidation"]
    FUSION --> DOSSIER["UFREDF Legal Dossier"]
```

### Diagram 4: CCTV Forensic Workflow
```mermaid
flowchart TD
    EXHIBIT["CCTV Surveillance Exhibit"] --> VSCR["VSCR: Classified CCTV_SURVEILLANCE"]
    VSCR --> PROFILE["Enable CCTV Forensic Profile"]
    PROFILE --> VRE_GATE["Shared VRE Pipeline"]
    VRE_GATE --> DECODE["VRE Defensive Bitstream Decoding"]
    DECODE --> COMMON["Standard FrameSequence & Telemetry"]

    COMMON --> CFITSA["CFITSA Temporal Analysis<br/>• Dropped / missing frame localization<br/>• Frozen sequence detection<br/>• Duplicate frame run analysis<br/>• Reordered frame detection"]
    COMMON --> CLOCK["CCTV-04: OSD Clock OCR & Drift Regression"]
    COMMON --> PARALLEL["Parallel Specialized Engines (VCI, AVSC, VDF, AFB)"]

    CFITSA & CLOCK & PARALLEL --> FUSION["Unified Findings Consolidation"]
    FUSION --> EXAMINER["Examiner Review (UFD / UFW)"]
    EXAMINER --> DOSSIER["Section 65B / 63 BSA Certified Dossier"]
```

### Diagram 5: Shared Canonical VRE Decoding Pipeline
```mermaid
flowchart TB
    RAW["Raw Exhibit Bytes (WORM Vault)"] --> HASH_GATE{"Pre-Decode CEIPL Verification<br/>(SHA-256 == Registered?)"}
    HASH_GATE -->|Mismatch| HALT["IntegrityMismatchError<br/>HALT FORENSIC PIPELINE"]
    HASH_GATE -->|Match: Valid| DEMUX["Defensive Bitstream Demuxer<br/>(Memory-Bounded PyAV Sandbox)"]

    DEMUX --> ATOMS["Container Atom & Codec Analysis"]
    DEMUX --> PTS_DTS["PTS / DTS Cadence Extraction"]
    DEMUX --> DECODER["Defensive Frame Decoder"]

    DECODER --> 5DIM["5-Coordinate Frame Indexing:<br/>(evidence_id, camera_id, pts, decode_idx, sha256)"]
    5DIM --> SEQ["FrameSequence Contract"]
    PTS_DTS & ATOMS --> TELEM["ContainerTelemetry Contract"]
```

### Diagram 6: Parallel Specialized Forensic Engine Execution
```mermaid
flowchart TD
    SEQ["FrameSequence & ContainerTelemetry (from VRE)"] --> DISPATCH["WorkflowEngine Parallel Dispatch"]

    subgraph BRANCH_A["Branch A: VRE / CFITSA"]
        DISPATCH --> ENG_VRE["Frame Integrity, GOP Analysis & Optical Flow"]
    end

    subgraph BRANCH_B["Branch B: VCI"]
        DISPATCH --> ENG_VCI["YOLOv8 Detection, ByteTrack, ALPR & OSD OCR"]
    end

    subgraph BRANCH_C["Branch C: AVSC / AIF"]
        DISPATCH --> ENG_AVSC["Face Tracking, Landmarks & AV Sync"]
    end

    subgraph BRANCH_D["Branch D: VDF"]
        DISPATCH --> ENG_VDF["AI-Generation & Deepfake Detection"]
    end

    subgraph BRANCH_E["Branch E: AFB / AURAS"]
        DISPATCH --> ENG_AFB["Lossless Audio Extraction -> AURAS Queue"]
    end

    ENG_VRE & ENG_VCI & ENG_AVSC & ENG_VDF & ENG_AFB --> REJOIN["AGG: Fan-In Rejoin Node"]
```

### Diagram 7: Audio Forensic Bridge (AFB) to AURAS Routing
```mermaid
flowchart LR
    VRE_CONTAINER["Video Exhibit Container"] --> AUDIO_PROBE{"Audio Stream Present?"}
    AUDIO_PROBE -->|No| SILENT["Emit SILENT_VIDEO Finding<br/>No Audio Pipeline Dispatched"]
    AUDIO_PROBE -->|Yes| EXTRACT["AFB Lossless Stream Copy<br/>(ffmpeg -c:a copy, No Transcoding)"]
    EXTRACT --> REG_AUDIO["Register Derived Audio Artifact with CEIPL<br/>(Source SHA-256 Lineage Linked)"]
    EXTRACT --> RESAMPLE["Standardize 16 kHz Mono Float32"]
    RESAMPLE --> QUEUE["Dispatch to AURAS Celery Queue"]
    QUEUE --> AURAS["AURAS Subsystem<br/>• ARE: Splicing & ENF<br/>• MVSI: Diarization & LID<br/>• ADDE: Audio Deepfake"]
    AURAS --> SYNC["Return Audio Timeline to AVSC for Lip-Sync"]
```

### Diagram 8: Findings Consolidation & Legal Provenance
```mermaid
flowchart TD
    VRE_RES["VRE / CFITSA Findings"] --> AGG["AGG: Findings Aggregator"]
    VCI_RES["VCI Detection & Tracks"] --> AGG
    AVSC_RES["AVSC Sync Findings"] --> AGG
    VDF_RES["VDF Deepfake Findings"] --> AGG
    AURAS_RES["AURAS Audio Findings"] --> AGG

    AGG --> BIND["Cryptographic Provenance Binding<br/>• Engine ID & Run ID<br/>• Model Checkpoint SHA-256<br/>• Source Frame ID & PTS<br/>• Calibrated Confidence Interval"]
    BIND --> INVENTORY["VCIUnifiedInventoryReport"]
    INVENTORY --> UFW["UFD / UFW Examiner Workbench"]
    UFW --> REVIEW{"Examiner Review"}
    REVIEW -->|CONFIRMED| C_OK["Examiner Confirmed"]
    REVIEW -->|REJECTED| R_NO["Examiner Rejected (Retained in Audit)"]
    REVIEW -->|INCONCLUSIVE| I_VAL["Inconclusive Verdict"]
    C_OK & R_NO & I_VAL --> UFREDF["UFREDF Certified Legal Dossier"]
```

### Diagram 9: Error Handling, Isolation & Partial Success
```mermaid
flowchart TD
    TASK["Workflow Task Execution"] --> OUTCOME{"Execution Outcome"}
    OUTCOME -->|Success| S_STATE["TaskState: SUCCEEDED"]
    OUTCOME -->|Transient Failure| RETRY{"Retry Attempts < Max?"}
    OUTCOME -->|Permanent Failure| DLQ["Move to Dead Letter Queue (DLQ)"]

    RETRY -->|Yes| BACKOFF["Exponential Backoff Retry"]
    RETRY -->|No| DLQ

    DLQ --> ISOLATE{"Is Node on Critical Spine?<br/>(UPLOAD, PREHASH, WORMC, EVIDREG)"}
    ISOLATE -->|Yes: Spine Node| ABORT["InvestigationState: FAILED<br/>Halt All Progressions"]
    ISOLATE -->|No: Optional Branch| PARTIAL["Record Branch Data Gap<br/>InvestigationState: PARTIAL_SUCCESS"]

    S_STATE --> AGG_FANIN["AGG Fan-In Node"]
    PARTIAL --> AGG_FANIN
    AGG_FANIN --> EVAL{"All Required Succeeded?"}
    EVAL -->|Yes| COMPLETED["InvestigationState: ANALYSIS_COMPLETED"]
    EVAL -->|Required Missing or Optional Failed| PS_VERDICT["InvestigationState: PARTIAL_SUCCESS<br/>(Full Dossier with Recorded Gaps)"]
```

### Diagram 10: Complete End-to-End System Architecture
```mermaid
flowchart TB
    subgraph S1["1️⃣ Evidence Intake & Custody (CEIPL)"]
        EXHIBIT["Seized Multimedia Exhibit"] --> DUAL_HASH["Dual Hasher (SHA-256 / SHA3-512)"]
        DUAL_HASH --> WORM["WORM Storage Vault"]
        WORM --> CUSTODY["Merkle Chain-of-Custody"]
    end

    subgraph S2["2️⃣ Intake Triage & Source Routing (VSCR)"]
        WORM --> PROBE["Safe Bounded Preflight"]
        PROBE --> VSCR["VSCR Multi-Signal Classifier"]
        VSCR --> ROUTE{"Source Profile Decision"}
    end

    subgraph S3["3️⃣ Shared Video Engine (VRE)"]
        ROUTE -->|All Valid Videos| VRE["Shared VRE Defensive Decoder"]
        VRE --> FRAMES["Standard FrameSequence & Telemetry"]
        ROUTE -->|CCTV Profile Eligible| CCTV_PROF["CCTV Forensic Profile (CFITSA)"]
        CCTV_PROF --> FRAMES
    end

    subgraph S4["4️⃣ Parallel Specialized Forensic Engines"]
        FRAMES --> VCI["VCI: Object Detection, Tracking & ALPR"]
        FRAMES --> AVSC["AVSC: Lip-Sync & Face Mesh Tracking"]
        FRAMES --> VDF["VDF: Deepfake & Synthetic Detection"]
        FRAMES --> AFB["AFB: Lossless Audio Extraction"]
        AFB --> AURAS["AURAS: Audio Forensics"]
    end

    subgraph S5["5️⃣ Temporal Alignment & Findings Synthesis"]
        FRAMES & AURAS --> CSTV["CSTV: Cross-Source Timestamp Alignment"]
        VCI & AVSC & VDF & AURAS & CSTV --> AGG["AGG: Multi-Modal Findings Aggregator"]
    end

    subgraph S6["6️⃣ Examiner Adjudication & Dossier Generation"]
        AGG --> UFW["Unified Forensic Workbench (UFW)"]
        UFW --> EXAMINER["Examiner Review (Section 65B/63 Certified)"]
        EXAMINER --> UFREDF["UFREDF: Certified Forensic Dossier"]
    end
```
