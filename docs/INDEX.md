# docs/INDEX.md — Master 24-Rank Documentation Registry & Traceability Map

**Project:** Digital Evidence Authenticity & Integrity Verification Platform (PS-05) + PS-04 Multimodal Misinformation & Deepfake Detection System
**Registry status:** Complete — 96 Markdown specification files across 24 rank folders (`docs/rank_01_*` through `docs/rank_24_*`), plus this registry
**Document authority:** `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`
**Scope:** Documentation-only consolidation. No `.py`, `.ts`, `.js`, `pyproject.toml`, `alembic.ini`, or test source files are created, modified, or deleted by this registry. Every relative link below resolves to a file present on disk.

---

## 1. Canonical Authority & Root Document Map

| Document | Relative Link (from this file) | Authority Role |
|---|---|---|
| `README.md` | `../README.md` | Platform overview, subsystem navigation, implementation status summary |
| `PRD.md` | `../PRD.md` | Product requirements: personas, user journeys, functional & non-functional requirements, acceptance criteria |
| `TRD.md` | `../TRD.md` | Highest normative technical authority: architecture, data contracts, schemas, threat model, legal invariants |
| `PHASES.md` | `../PHASES.md` | Implementation roadmap, phase playbooks, milestone acceptance gates, traceability matrices |
| `AI_INSTRUCTIONS.md` | `../AI_INSTRUCTIONS.md` | Highest-authority behavioral specification for AI coding agents working in this repository |
| `PRODUCT_BRIEF.md` | `../PRODUCT_BRIEF.md` | Product vision and scope brief |
| `CCTV_VISUAL_INTELLIGENCE.md` | `../CCTV_VISUAL_INTELLIGENCE.md` | CCTV visual intelligence specification |
| `AGENTS.md` | `../AGENTS.md` | Subsystem & module ownership specification; canonical engine boundaries |
| `docs/VISTA_ARCHITECTURE_SPECIFICATION.md` | `./VISTA_ARCHITECTURE_SPECIFICATION.md` | VISTA five-engine subsystem architecture (VRE, AFB, AVSC, VDF, VCI) |
| `docs/cctv_draft/01_intro_matrix_arch.md` | `./cctv_draft/01_intro_matrix_arch.md` | CCTV draft: introduction & matrix architecture |
| `docs/cctv_draft/02_specs_contracts.md` | `./cctv_draft/02_specs_contracts.md` | CCTV draft: specifications & contracts |
| `docs/cctv_draft/03_report_security_perf_eval.md` | `./cctv_draft/03_report_security_perf_eval.md` | CCTV draft: reporting, security & performance evaluation |
| `docs/cctv_draft/04_acceptance_roadmap_governance.md` | `./cctv_draft/04_acceptance_roadmap_governance.md` | CCTV draft: acceptance criteria, roadmap & governance |

---

## 2. Complete 24-Rank Architecture Registry (96 Markdown Files, 4 Waves)

Every rank folder below contains exactly four specification files — `readme.md`, `architecture.md`, `trd.md`, `implementation.md` — with no incomplete-section markers or truncated content. Links are relative to this file (`docs/INDEX.md`).

### Wave 1 — P0 Core Forensic Engines (Ranks 01–07)

| Rank | Engine / Module Codename | Modality / Scope | Specifications |
|---|---|---|---|
| 01 | WORM Custody & Social-Hop Lineage | Cryptographic evidence custody, WORM dual-hashing (SHA-256 + SHA3-512), Merkle custody trees, TransLineage-RE social-hop lineage | [readme](./rank_01_worm_custody_social_lineage/readme.md) \| [architecture](./rank_01_worm_custody_social_lineage/architecture.md) \| [trd](./rank_01_worm_custody_social_lineage/trd.md) \| [implementation](./rank_01_worm_custody_social_lineage/implementation.md) |
| 02 | CDVF Hybrid GNN Dual Engine | Cross-modal deepfake validation, graph-neural dual-engine detection, model governance | [readme](./rank_02_cdvf_hybrid_gnn_dual_engine/readme.md) \| [architecture](./rank_02_cdvf_hybrid_gnn_dual_engine/architecture.md) \| [trd](./rank_02_cdvf_hybrid_gnn_dual_engine/trd.md) \| [implementation](./rank_02_cdvf_hybrid_gnn_dual_engine/implementation.md) |
| 03 | AIF-IMLF Hybrid Localization | Image manipulation localization, hybrid classical and deep-learning localization pipelines | [readme](./rank_03_aif_imlf_hybrid_localization/readme.md) \| [architecture](./rank_03_aif_imlf_hybrid_localization/architecture.md) \| [trd](./rank_03_aif_imlf_hybrid_localization/trd.md) \| [implementation](./rank_03_aif_imlf_hybrid_localization/implementation.md) |
| 04 | VISTA CFITSA CCTV Bitstream | CCTV frame integrity and temporal sequence analysis at the container bitstream level | [readme](./rank_04_vista_cfitsa_cctv_bitstream/readme.md) \| [architecture](./rank_04_vista_cfitsa_cctv_bitstream/architecture.md) \| [trd](./rank_04_vista_cfitsa_cctv_bitstream/trd.md) \| [implementation](./rank_04_vista_cfitsa_cctv_bitstream/implementation.md) |
| 05 | AURAS Indian Audio Forensics | Dedicated audio forensics: ARE signal integrity, MVSI diarization and Indian LID, ADDE audio deepfake detection | [readme](./rank_05_auras_indian_audio_enf/readme.md) \| [architecture](./rank_05_auras_indian_audio_enf/architecture.md) \| [trd](./rank_05_auras_indian_audio_enf/trd.md) \| [implementation](./rank_05_auras_indian_audio_enf/implementation.md) |
| 06 | VISTA AVSC rPPG Coherence | Audio-visual synchronization, face landmark tracking, lip-sync correspondence, rPPG coherence | [readme](./rank_06_vista_avsc_rppg_coherence/readme.md) \| [architecture](./rank_06_vista_avsc_rppg_coherence/architecture.md) \| [trd](./rank_06_vista_avsc_rppg_coherence/trd.md) \| [implementation](./rank_06_vista_avsc_rppg_coherence/implementation.md) |
| 07 | CMMS Container Provenance Graph | Container, EXIF, XMP, IPTC and vendor technical metadata; strict separation of user-submitted from verified technical metadata | [readme](./rank_07_cmms_container_provenance_graph/readme.md) \| [architecture](./rank_07_cmms_container_provenance_graph/architecture.md) \| [trd](./rank_07_cmms_container_provenance_graph/trd.md) \| [implementation](./rank_07_cmms_container_provenance_graph/implementation.md) |

### Wave 2 — P1 Network, Clock, Geospatial & Governance (Ranks 08–14)

| Rank | Engine / Module Codename | Modality / Scope | Specifications |
|---|---|---|---|
| 08 | ONTF PCAP Stream Bridge | Offline network packet-capture stream ingestion and bridge to forensic telemetry | [readme](./rank_08_ontf_pcap_stream_bridge/readme.md) \| [architecture](./rank_08_ontf_pcap_stream_bridge/architecture.md) \| [trd](./rank_08_ontf_pcap_stream_bridge/trd.md) \| [implementation](./rank_08_ontf_pcap_stream_bridge/implementation.md) |
| 09 | CSTV Clock Drift (Allen Algebra) | Cross-source timestamp verification, PTS/DTS timeline reconstruction, Allen interval algebra clock-drift regression | [readme](./rank_09_cstv_clock_drift_allen_algebra/readme.md) \| [architecture](./rank_09_cstv_clock_drift_allen_algebra/architecture.md) \| [trd](./rank_09_cstv_clock_drift_allen_algebra/trd.md) \| [implementation](./rank_09_cstv_clock_drift_allen_algebra/implementation.md) |
| 10 | VISTA CVI Integrity Gated Vision | Video Content Integrity gated vision pipeline for video/CCTV frame trust decisions | [readme](./rank_10_vista_cvi_integrity_gated_vision/readme.md) \| [architecture](./rank_10_vista_cvi_integrity_gated_vision/architecture.md) \| [trd](./rank_10_vista_cvi_integrity_gated_vision/trd.md) \| [implementation](./rank_10_vista_cvi_integrity_gated_vision/implementation.md) |
| 11 | C2PA Blind Provenance Recovery | Blind recovery and validation of C2PA provenance manifests on unmarked or stripped media | [readme](./rank_11_c2pa_blind_provenance_recovery/readme.md) \| [architecture](./rank_11_c2pa_blind_provenance_recovery/architecture.md) \| [trd](./rank_11_c2pa_blind_provenance_recovery/trd.md) \| [implementation](./rank_11_c2pa_blind_provenance_recovery/implementation.md) |
| 12 | UFDR / XRY / E01 Container Bridge | Mobile and messaging container extraction (UFDR, XRY, E01); MessagingMediaContext normalization; hash-swap detection | [readme](./rank_12_ufdr_xry_e01_container_bridge/readme.md) \| [architecture](./rank_12_ufdr_xry_e01_container_bridge/architecture.md) \| [trd](./rank_12_ufdr_xry_e01_container_bridge/trd.md) \| [implementation](./rank_12_ufdr_xry_e01_container_bridge/implementation.md) |
| 13 | AIF Geo Solar Shadow Ephemeris | Geospatial evidence correlation, solar-shadow and ephemeris-based geolocation verification | [readme](./rank_13_aif_geo_solar_shadow_ephemeris/readme.md) \| [architecture](./rank_13_aif_geo_solar_shadow_ephemeris/architecture.md) \| [trd](./rank_13_aif_geo_solar_shadow_ephemeris/trd.md) \| [implementation](./rank_13_aif_geo_solar_shadow_ephemeris/implementation.md) |
| 14 | UFREDF Archify IR Workbench | Unified forensic reporting: Archify JSON IR, Ed25519 signatures, Merkle custody ledger, Section 63 BSA / Section 65B IEA dossier compilation | [readme](./rank_14_ufredf_archify_ir_workbench/readme.md) \| [architecture](./rank_14_ufredf_archify_ir_workbench/architecture.md) \| [trd](./rank_14_ufredf_archify_ir_workbench/trd.md) \| [implementation](./rank_14_ufredf_archify_ir_workbench/implementation.md) |

### Wave 3 — P2 Air-Gap, Scale, Adversarial & Specialist (Ranks 15–21)

| Rank | Engine / Module Codename | Modality / Scope | Specifications |
|---|---|---|---|
| 15 | Air-Gap Signed Weight Registry | Air-gapped signed model weight registry; ONNX/safetensors only; zero network egress | [readme](./rank_15_airgap_signed_weight_registry/readme.md) \| [architecture](./rank_15_airgap_signed_weight_registry/architecture.md) \| [trd](./rank_15_airgap_signed_weight_registry/trd.md) \| [implementation](./rank_15_airgap_signed_weight_registry/implementation.md) |
| 16 | Document & Medical Forgery Engine | Document and medical-report forgery detection; no automated medical diagnosis claims | [readme](./rank_16_doc_medical_forgery_engine/readme.md) \| [architecture](./rank_16_doc_medical_forgery_engine/architecture.md) \| [trd](./rank_16_doc_medical_forgery_engine/trd.md) \| [implementation](./rank_16_doc_medical_forgery_engine/implementation.md) |
| 17 | Two-Stage PHash PDQ Triage | PDQ perceptual-hash two-stage triage, Hamming distance tiers, near-duplicate detection | [readme](./rank_17_two_stage_phash_pdq_triage/readme.md) \| [architecture](./rank_17_two_stage_phash_pdq_triage/architecture.md) \| [trd](./rank_17_two_stage_phash_pdq_triage/trd.md) \| [implementation](./rank_17_two_stage_phash_pdq_triage/implementation.md) |
| 18 | CDVF Bench Indian Adversarial | Cross-modal deepfake validation benchmark suite with Indian adversarial test corpus | [readme](./rank_18_cdvf_bench_indian_adversarial/readme.md) \| [architecture](./rank_18_cdvf_bench_indian_adversarial/architecture.md) \| [trd](./rank_18_cdvf_bench_indian_adversarial/trd.md) \| [implementation](./rank_18_cdvf_bench_indian_adversarial/implementation.md) |
| 19 | CCHDF 8-Carrier Steganalysis | Cross-channel concealment and hidden-data forensics across 8 forensic carrier domains; inert quarantine | [readme](./rank_19_cchdf_8carrier_steganalysis/readme.md) \| [architecture](./rank_19_cchdf_8carrier_steganalysis/architecture.md) \| [trd](./rank_19_cchdf_8carrier_steganalysis/trd.md) \| [implementation](./rank_19_cchdf_8carrier_steganalysis/implementation.md) |
| 20 | Active Exhibit Watermarking | Active watermark embedding and verification on seized exhibits for integrity re-verification | [readme](./rank_20_active_exhibit_watermarking/readme.md) \| [architecture](./rank_20_active_exhibit_watermarking/architecture.md) \| [trd](./rank_20_active_exhibit_watermarking/trd.md) \| [implementation](./rank_20_active_exhibit_watermarking/implementation.md) |
| 21 | PSEA Physical Side-Channel Analysis | Physical side-channel and emissions analysis (TEMPEST, thermal, acoustic) under accredited laboratory oversight | [readme](./rank_21_psea_physical_side_channel/readme.md) \| [architecture](./rank_21_psea_physical_side_channel/architecture.md) \| [trd](./rank_21_psea_physical_side_channel/trd.md) \| [implementation](./rank_21_psea_physical_side_channel/implementation.md) |

### Wave 4 — PS-04 Multimodal Misinformation & Dual-Axis Verdict Extension (Ranks 22–24)

| Rank | Engine / Module Codename | Modality / Scope | Specifications |
|---|---|---|---|
| 22 | TextAuth-India | Multilingual AI-text and LLM forensics; Indian-English ESL fairness; conformal abstention | [readme](./rank_22_text_llm_forensics/readme.md) \| [architecture](./rank_22_text_llm_forensics/architecture.md) \| [trd](./rank_22_text_llm_forensics/trd.md) \| [implementation](./rank_22_text_llm_forensics/implementation.md) |
| 23 | ClaimLock-OOC | Out-of-context multimodal claim verification; chronology, geospatial, and semantic/subtitle fabrication locks | [readme](./rank_23_ooc_multimodal_claim_verifier/readme.md) \| [architecture](./rank_23_ooc_multimodal_claim_verifier/architecture.md) \| [trd](./rank_23_ooc_multimodal_claim_verifier/trd.md) \| [implementation](./rank_23_ooc_multimodal_claim_verifier/implementation.md) |
| 24 | MisinfoGraph-Verdict | Dual-axis orthogonal verdict (Media Authenticity × Contextual Veracity); mutation lineage DAG; privacy-preserving CIB burst analysis | [readme](./rank_24_misinfo_campaign_verdict_graph/readme.md) \| [architecture](./rank_24_misinfo_campaign_verdict_graph/architecture.md) \| [trd](./rank_24_misinfo_campaign_verdict_graph/trd.md) \| [implementation](./rank_24_misinfo_campaign_verdict_graph/implementation.md) |

**Registry totals:** 24 rank folders × 4 specification files = 96 Markdown files, plus this registry (`docs/INDEX.md`).

---

## 3. End-to-End 24-Rank Master Dataflow Diagram (Mermaid)

The flowchart below shows Wave 1–3 forensic engines feeding Wave 4 (TextAuth-India → ClaimLock-OOC → MisinfoGraph-Verdict), converging into Rank 14 (UFREDF Archify JSON IR) and the Section 63 BSA (2023) / Section 65B IEA courtroom dossier.

```mermaid
flowchart TD
    subgraph W1["Wave 1 — P0 Core Forensic Engines (Ranks 01–07)"]
        R01["01 WORM Custody & Social-Hop Lineage"]
        R02["02 CDVF Hybrid GNN Dual Engine"]
        R03["03 AIF-IMLF Hybrid Localization"]
        R04["04 VISTA CFITSA CCTV Bitstream"]
        R05["05 AURAS Indian Audio Forensics"]
        R06["06 VISTA AVSC rPPG Coherence"]
        R07["07 CMMS Container Provenance Graph"]
    end
    subgraph W2["Wave 2 — P1 Network, Clock, Geospatial & Governance (Ranks 08–14)"]
        R08["08 ONTF PCAP Stream Bridge"]
        R09["09 CSTV Clock Drift (Allen Algebra)"]
        R10["10 VISTA CVI Integrity Gated Vision"]
        R11["11 C2PA Blind Provenance Recovery"]
        R12["12 UFDR / XRY / E01 Container Bridge"]
        R13["13 AIF Geo Solar Shadow Ephemeris"]
        R14["14 UFREDF Archify IR Workbench"]
    end
    subgraph W3["Wave 3 — P2 Air-Gap, Scale, Adversarial & Specialist (Ranks 15–21)"]
        R15["15 Air-Gap Signed Weight Registry"]
        R16["16 Document & Medical Forgery Engine"]
        R17["17 Two-Stage PHash PDQ Triage"]
        R18["18 CDVF Bench Indian Adversarial"]
        R19["19 CCHDF 8-Carrier Steganalysis"]
        R20["20 Active Exhibit Watermarking"]
        R21["21 PSEA Physical Side-Channel Analysis"]
    end
    subgraph W4["Wave 4 — PS-04 Multimodal Misinformation (Ranks 22–24)"]
        R22["22 TextAuth-India — Text LLM Forensics"]
        R23["23 ClaimLock-OOC — OOC Claim Verification"]
        R24["24 MisinfoGraph-Verdict — Dual-Axis Verdict + CIB"]
    end

    W1 & W2 & W3 --> R22
    R22 --> R23 --> R24
    R24 --> R14
    R14 --> DOSSIER[("Rank 14 UFREDF Archify JSON IR<br/>Section 63 BSA (2023) /<br/>Section 65B IEA<br/>Courtroom Dossier")]
```

---

## 4. Statutory & Dual-Problem-Statement Traceability Matrix

Maps the PS-05 (Digital Evidence Authenticity & Integrity Verification) and PS-04 (Multimodal Misinformation & Deepfake Detection) problem statements to the exact rank folders and their Section 63 BSA (2023) / Section 65B (Indian Evidence Act) courtroom safeguards.

| Problem Statement | Requirement Focus | Rank Folder | Rank Codename | Section 63 BSA (2023) / Section 65B IEA Safeguard |
|---|---|---|---|---|
| PS-05 | Evidence integrity & chain-of-custody | `docs/rank_01_worm_custody_social_lineage` | WORM Custody & Social-Hop Lineage | Dual SHA-256 + SHA3-512 hashing, Merkle custody ledger, WORM immutability, tamper halting |
| PS-05 | Cross-modal deepfake validation | `docs/rank_02_cdvf_hybrid_gnn_dual_engine` | CDVF Hybrid GNN Dual Engine | OOD gating, selective-prediction abstention, no unverified verdicts |
| PS-05 | Image manipulation localization | `docs/rank_03_aif_imlf_hybrid_localization` | AIF-IMLF Hybrid Localization | Localization uncertainty bounds, competing-hypothesis disclosure |
| PS-05 | CCTV frame & temporal integrity | `docs/rank_04_vista_cfitsa_cctv_bitstream` | VISTA CFITSA CCTV Bitstream | Dropped/frozen-frame detection, OSD clock continuity regression |
| PS-05 | Audio integrity & deepfake detection | `docs/rank_05_auras_indian_audio_enf` | AURAS Indian Audio Forensics | PELT splice detection, ADDE deepfake scoring, Indian LID |
| PS-05 | Audio-visual synchronization | `docs/rank_06_vista_avsc_rppg_coherence` | VISTA AVSC rPPG Coherence | Lip-sync correspondence drift curves, authorized 1:1 biometric comparison |
| PS-05 | Container & metadata provenance | `docs/rank_07_cmms_container_provenance_graph` | CMMS Container Provenance Graph | Strict separation of user-submitted vs verified technical metadata |
| PS-05 | Offline network traffic forensics | `docs/rank_08_ontf_pcap_stream_bridge` | ONTF PCAP Stream Bridge | Offline-only PCAP analysis, device attribution limits |
| PS-05 | Cross-source timestamp verification | `docs/rank_09_cstv_clock_drift_allen_algebra` | CSTV Clock Drift (Allen Algebra) | UTC interval reconstruction, multi-camera clock-drift regression |
| PS-05 | Video content integrity gating | `docs/rank_10_vista_cvi_integrity_gated_vision` | VISTA CVI Integrity Gated Vision | Frame-trust gating, integrity verdict scoping |
| PS-05 | Blind provenance recovery | `docs/rank_11_c2pa_blind_provenance_recovery` | C2PA Blind Provenance Recovery | Provenance manifest validation, restoration limits |
| PS-05 | Mobile & messaging container extraction | `docs/rank_12_ufdr_xry_e01_container_bridge` | UFDR / XRY / E01 Container Bridge | Hash-swap detection, read-only container intake |
| PS-05 | Geospatial solar-shadow verification | `docs/rank_13_aif_geo_solar_shadow_ephemeris` | AIF Geo Solar Shadow Ephemeris | Ephemeris-based geolocation, uncertainty disclosure |
| PS-05 | Court-certified dossier compilation | `docs/rank_14_ufredf_archify_ir_workbench` | UFREDF Archify IR Workbench | Section 63 BSA schedule, Section 65B IEA certificate, Ed25519 signatures, Merkle anchoring |
| PS-05 | Air-gap model weight security | `docs/rank_15_airgap_signed_weight_registry` | Air-Gap Signed Weight Registry | Zero network egress, signed ONNX/safetensors only |
| PS-05 | Document & medical forgery detection | `docs/rank_16_doc_medical_forgery_engine` | Document & Medical Forgery Engine | No automated medical diagnosis, alteration indicators only |
| PS-05 | Perceptual-hash triage | `docs/rank_17_two_stage_phash_pdq_triage` | Two-Stage PHash PDQ Triage | Hamming-tier triage, P0–P3 admission bounds |
| PS-05 | Adversarial robustness benchmarking | `docs/rank_18_cdvf_bench_indian_adversarial` | CDVF Bench Indian Adversarial | Unseen-generator protocols, calibration gates |
| PS-05 | Cross-channel steganalysis | `docs/rank_19_cchdf_8carrier_steganalysis` | CCHDF 8-Carrier Steganalysis | Inert quarantined vaulting, zero-execution policy |
| PS-05 | Active exhibit watermarking | `docs/rank_20_active_exhibit_watermarking` | Active Exhibit Watermarking | Re-verification binding to original exhibit hash |
| PS-05 | Physical side-channel analysis | `docs/rank_21_psea_physical_side_channel` | PSEA Physical Side-Channel Analysis | Accredited-laboratory gating, consumer-evidence rejection |
| PS-04 | Multilingual AI-text & LLM forensics | `docs/rank_22_text_llm_forensics` | TextAuth-India | Conformal abstention; no unverified authenticity verdicts |
| PS-04 | Out-of-context & subtitle fabrication | `docs/rank_23_ooc_multimodal_claim_verifier` | ClaimLock-OOC | Chronology and geospatial locks, tier-1 refutation limits |
| PS-04 | Dual-axis misinformation verdict & campaign graph | `docs/rank_24_misinfo_campaign_verdict_graph` | MisinfoGraph-Verdict | Mandatory Section 63 BSA interpretive caveat, non-attribution guardrails, CIB minimum-evidence gate |

---

## Verification Statement

- Rank folder count verified on disk: **24** (`docs/rank_01_*` through `docs/rank_24_*`)
- Rank Markdown file count verified on disk: **96** (4 files per rank folder)
- `docs/INDEX.md` present: **yes**
- All relative links in this registry verified against files on disk: **yes**
- Incomplete-section markers (`TODO`, `TBD`, `...`, stubs) in this registry: **zero**
- Non-docs files created or modified by this registry: **none**
- Git mutating commands run by this registry: **none**

*End of docs/INDEX.md.*
