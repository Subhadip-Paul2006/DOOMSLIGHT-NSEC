# Rank 19 — CCHDF 8-Carrier Steganalysis & Covert-Channel Engine

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF)  
**Rank:** 19 | **Status:** Complete specification — zero placeholders  
**Canonical Package:** `ps05/engines/cchdf.py` (engine_id `cchdf`, stage_id `cchdf_triage`) + `ps05/engines/models/{spatial_dct_steg.py, audio_video_steg.py, network_covert_channel.py}`  
**Engines:** `cchdf` — Unified 8-Carrier `Cchdf8CarrierEngine` spanning 4 branches  
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA) 2023; Section 65B Indian Evidence Act (IEA) 1872; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md > `README.md` §4.34  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `numpy` + `scipy` + `pydantic` only; Rank 15 signed ONNX weights loaded read-only  

---

## 1. Executive Overview & Why 8-Carrier Steganalysis Completes Sovereign Forensics

### 1.1 The Problem

Deepfake detectors (VDF/ADDE) and authenticity scanners answer one question: *is the visible media itself synthetic or manipulated?* They answer nothing about a second, orthogonal threat: **covert payload smuggling inside innocent-looking carriers**. An adversary in counter-terrorism, financial-fraud, and insider-leak investigations routinely hides encrypted instructions, C2 keys, or exfiltrated documents inside:

- **Spatial image pixels** via LSB replacement or content-adaptive embedding (WOW / S-UNIWARD / HILL) — undetectable by pixel-level manipulation checks because the image looks natural.
- **JPEG DCT coefficients** via `JSteg` / `F5` / `J-UNIWARD` / `UED` — invisible to chi-square tests that only inspect pixel histograms.
- **Audio PCM LSBs, phase, and echo delays** — invisible to voice deepfake detectors because the speech is authentic human speech carrying a payload.
- **H.264/H.265 motion vectors** — invisible to frame-level bit-plane checks because the video decodes and plays normally.
- **Polyglot byte boundaries** — a valid JPEG that is also a valid ZIP, carrying an exfiltrated archive appended after `FF D9`.
- **Zero-width Unicode characters** (`U+200B`, `U+200C`, `U+200D`, `U+FEFF`) in document/chat text — invisible to the naked eye.
- **PCAP covert storage** (DNS tunneling, ICMP payload tunneling, unused IPv4/TCP header bits) and **covert timing** (inter-packet-delay modulation) — invisible to signature-based IDS that looks for C2 beacons, not timing modulation.

Every one of these carriers passes naive authenticity checks: the visible pixels, speech, file headers, and packet headers all look clean. Rank 19 closes this blind spot with the **Unified 8-Carrier `CCHDF-8Carrier` engine** — a sovereign, 100% offline steganalysis pipeline that detects *concealment*, not just *manipulation*.

### 1.2 What Rank 19 Adds

Rank 19 upgrades the Phase 0 stub `ps05/engines/cchdf.py` into the full `Cchdf8CarrierEngine`, organized into **4 branches across 8 carrier domains**:

| Branch | Module | Class | Carriers | Responsibility |
|---|---|---|---|---|
| **Branch 1** | `ps05/engines/models/spatial_dct_steg.py` | `SpatialAndSlackStegAnalyzer` | 1 Spatial LSB / sequential-random, 2 Adaptive spatial (WOW/S-UNIWARD/HILL), 3 Structural slack / polyglot / ZWC text | RS/SPA/Chi-Square LSB estimation, SRM/SRNet adaptive scoring, trailing-byte & zero-width Unicode carving |
| **Branch 2** | `ps05/engines/models/audio_video_steg.py` | `DctAndAudioStegAnalyzer` | 4 JPEG DCT (JSteg/F5/J-UNIWARD/UED), 5 Audio LSB/phase/echo | DCT shrinkage asymmetry, power-cepstrum echo peaks, STFT phase-discontinuity |
| **Branch 3** | `ps05/engines/models/video_mv_steg.py` | `VideoMvStegAnalyzer` | 6 H.264/H.265 motion-vector LSB/QIM (AoSO), 7 Polyglot multi-carrier split concealment | MV neighborhood smoothness residual, magic-signature polyglot carving into WORM |
| **Branch 4** | `ps05/engines/models/network_covert_channel.py` | `NetworkCovertChannelAnalyzer` | 8 PCAP storage (DNS/ICMP/IP-header) & timing (IPD CCE) covert channels | DNS label entropy, ICMP payload baseline, header unused bits, IPD bimodality KS-test |

**Consumes upstream artifacts without redundant decoding:**
- **From Rank 04 (`VISTA-CFITSA`)**: parsed H.264/H.265 per-frame motion vectors (`MV_x, MV_y`) and prediction residuals.
- **From Rank 07 (`CMMS-ProvGraph`)**: `POST_EOF_TRAILING_PAYLOAD`, unused MP4 `free`/`skip` slack bytes, raw JPEG DCT coefficient arrays.
- **From Rank 08 (`ONTF-StreamBridge`)**: offline PCAP/PCAPNG DNS query labels, ICMP echo payloads, IPv4/TCP header reserved fields, nanosecond Inter-Packet Delay (`IPD`) series.
- **From Rank 15 (`SovereignAirGap-WeightRegistry`)**: signed `SRNet`/adaptive-stego ONNX weights loaded read-only.
- **To Rank 01 (`CEIPL` WORM Vault)**: every carved polyglot archive, post-EOF payload, or extractable cleartext/archive stego stream is ingested back as a cryptographically linked child exhibit.

**Court relevance:** Under **Section 63 BSA 2023**, electronic records are admissible when authenticity is proved by verifiable structural facts. Rank 19 satisfies this by emitting CEIPL-lineaged `ConcealmentFinding` records (finding_id, engine_id, stage_id, case_id, evidence_id, analysis_run_id, input_artifact_hash, model_version, config_version) that feed Rank 14 `UFREDF` Section 63 BSA Part-B dossiers — without ever executing recovered payloads (zero-execution policy, §4.34.4).

---

## 2. 15-Dimension Competitor Gap Matrix

| # | Dimension | C-DAC NetForce | Amped Authenticate | StegExpose / Aletheia | Zeek DNS Tunneling | Wireshark | **Rank 19 CCHDF-8Carrier** |
|---|------|---|---|---|---|---|---|
| 1 | Spatial LSB RS/SPA payload estimation ($\hat{p}$) | No | Partial (visual) | Yes (RS only) | No | No | **Yes — RS quadratic solver + SPA + Chi-Square, $\hat{p} \in [0,1]$** |
| 2 | Adaptive spatial stego (WOW/S-UNIWARD/HILL) | No | No | Partial (Aletheia) | No | No | **Yes — SRM residuals + Rank 15 SRNet-lite ONNX logits** |
| 3 | JPEG DCT `F5` $\pm1$ shrinkage & Chi-Square PoV | No | Partial | Partial | No | No | **Yes — non-zero AC coefficient distribution + shrinkage ratio** |
| 4 | JPEG `J-UNIWARD` / `UED` detection | No | No | No | No | No | **Yes — Gabor/DCTR residual statistics** |
| 5 | Audio PCM LSB parity anomaly | No | No | No | No | No | **Yes — bit-plane variance + Wald-Wolfowitz runs test** |
| 6 | Audio phase-coding discontinuity | No | No | No | No | No | **Yes — STFT unwrapped phase jump score** |
| 7 | Audio echo-hiding cepstral peak | No | No | No | No | No | **Yes — power cepstrum $C_p(\tau)$ peak z-score in $[0.5,5.0]$ ms** |
| 8 | H.264/H.265 motion-vector `AoSO` stego | No | No | No | No | No | **Yes — MV neighborhood smoothness residual ratio** |
| 9 | Polyglot magic carving (JPEG+ZIP, etc.) | No | No | No | No | No | **Yes — post-EOI / container-end signature scan → WORM child exhibit** |
| 10 | Zero-width Unicode text stego | No | No | No | No | No | **Yes — U+200B/U+200C/U+200D/U+FEFF bit-count decoding** |
| 11 | PCAP DNS tunneling (entropy + label length) | Partial | No | No | Yes (signature) | Partial | **Yes — Shannon entropy $\ge 3.6$ bits/char + NXDOMAIN ratio** |
| 12 | PCAP ICMP payload tunneling | No | No | No | No | Partial | **Yes — baseline diff vs Windows/Linux ping patterns** |
| 13 | IP/TCP unused-header-bit channels | No | No | No | No | No | **Yes — Reserved/Urgent Pointer/IP-ID anomaly scoring** |
| 14 | Covert timing IPD bimodality + CCE | No | No | No | No | No | **Yes — Corrected Conditional Entropy + KS-test vs jitter** |
| 15 | CEIPL WORM lineage + Section 63 BSA | No | No | No | No | No | **Yes — full 20-field `ConcealmentFinding` + Merkle child linkage** |

---

## 3. Core System Components (8 Carriers Mapped to 4 Branches)

### Branch 1 — `SpatialAndSlackStegAnalyzer` (`ps05/engines/models/spatial_dct_steg.py`)

Carrier 1 (**Spatial LSB & sequential/random embedding**): Runs Chi-Square Pair-of-Values (PoV) histogram testing, Sample Pairs Analysis (SPA), and RS (Regular-Singular) steganalysis across RGB/LSB planes. Solves the RS quadratic to estimate embedded payload ratio $\hat{p} \in [0,1]$.

Carrier 2 (**Content-adaptive spatial stego — WOW / S-UNIWARD / HILL**): Extracts SRM high-pass spatial residuals and runs Rank 15 signed `SRNet`-lite ONNX classification logits to expose adaptive embedding along high-texture edges that defeats classic RS/Chi-square tests.

Carrier 3 (**Structural slack, polyglot & zero-width Unicode text stego**): Inspects Rank 07 post-EOF bytes, PNG ancillary chunks, MP4 `free`/`skip` slack, and scans document/chat text for Unicode Zero-Width Character (`ZWC`: `U+200B`, `U+200C`, `U+200D`, `U+FEFF`) binary encoding.

Emits: `SpatialDctStegReport` (carrier_domain, chi_square_p_value, rs_estimated_payload_ratio, spa_payload_ratio, adaptive_nn_score, verdict).

### Branch 2 — `DctAndAudioStegAnalyzer` (`ps05/engines/models/audio_video_steg.py`)

Carrier 4 (**JPEG DCT domain — JSteg / F5 / J-UNIWARD / UED**): Analyzes non-zero AC DCT coefficient distributions, Chi-Square PoV on quantized DCT pairs, **F5 $\pm1$ shrinkage asymmetry** (excess zeros vs. $\pm1$ bins), and Gabor/DCTR residual statistics.

Carrier 5 (**Audio LSB, phase coding & echo hiding**): Inspects PCM WAV LSB parity anomalies, **STFT inter-frame phase-discontinuity spikes** (phase-coding embeds), and **Power Cepstrum autocorrelation peaks** at characteristic echo delays ($\delta_0, \delta_1$) to expose audio echo-hiding.

Emits: `AudioVideoStegReport` (audio_cepstrum_peak_zscore, audio_phase_jump_score, video_mv_aoso_ratio, detected_echo_delay_ms).

### Branch 3 — `VideoMvStegAnalyzer` (`ps05/engines/models/video_mv_steg.py`)

Carrier 6 (**Video motion-vector LSB / QIM stego**): Analyzes H.264/H.265 `(MV_x, MV_y)` fields from Rank 04, computing **Adding-or-Subtracting-One (`AoSO`)** motion-vector LSB perturbation ratios and spatial/temporal neighborhood prediction residuals (`MVRB`) to catch hidden data inside compressed video motion fields.

Carrier 7 (**Polyglot & multi-carrier split concealment**): Scans exhibit byte boundaries for embedded magic signatures (`PK\x03\x04` ZIP, `7z\xbc\xaf`, `Rar!`, PGP headers) hidden inside valid JPEG/MP4/PNG/PDF carriers, carving intact polyglot payloads into the Rank 01 WORM vault as cryptographically linked child exhibits.

### Branch 4 — `NetworkCovertChannelAnalyzer` (`ps05/engines/models/network_covert_channel.py`)

Carrier 8 (**PCAP storage & timing covert channels from Rank 08 ONTF**):
- **Covert Storage Channels**: DNS tunneling (high Shannon entropy $\ge 3.6$ bits/char, long subdomain labels, `TXT`/`NULL` record bursts), ICMP Echo payload tunneling (non-standard OS ping patterns + elevated byte entropy), non-zero IPv4/TCP header unused bits (`Reserved` bits, `Urgent Pointer` when `URG=0`, anomalous `IP ID` sequences).
- **Covert Timing Channels**: Computes **Corrected Conditional Entropy (`CCE`)** and **Inter-Packet Delay (`IPD`) bimodality / Kolmogorov-Smirnov test** across TCP/UDP flows to detect covert binary timing modulation (`0` = short delay, `1` = long delay).

Emits: `NetworkCovertChannelFinding` (flow_id, channel_type, shannon_entropy, cce_score, ks_p_value, confidence).

---

## 4. End-to-End Hidden-Data Investigation Workflow

```
EXHIBIT (image / audio / video / document / PCAP / polyglot)
        |
        v
[CEIPL pre-decode dual-hash gate: SHA-256 + SHA3-512]
        |  mismatch -> IntegrityFailure (permanent halt, QUARANTINE)
        v
[CCHDF Universal 10-Step Triage (README §4.34.2)]
  1 magic-byte type  2 container/stream inventory  3 extension mismatch
  4 trailing data  5 embedded-archive discovery  6 metadata field audit
  7 entropy/byte-distribution  8 polyglot indicators  9 adapter routing
  10 safe quarantine + lineage
        |
        v
[Cchdf8CarrierEngine routes by carrier -> 4 branches in parallel]
  +-- Branch 1: SpatialAndSlackStegAnalyzer  --> SpatialDctStegReport[]
  +-- Branch 2: DctAndAudioStegAnalyzer      --> AudioVideoStegReport[]
  +-- Branch 3: VideoMvStegAnalyzer          --> MV AoSO + polyglot carve records
  +-- Branch 4: NetworkCovertChannelAnalyzer --> NetworkCovertChannelFinding[]
        |
        v
[Polyglot / trailing payload carved -> Rank 01 CEIPL WORM as child exhibit]
        |
        v
[Finding normalization -> versioned ConcealmentFinding (20 fields, §4.34.3)]
        |
        v
[Section 63 BSA Part-B dossier via Rank 14 UFREDF]
        |
        +---> Rank 20: active exhibit watermarking (third-party AI watermark detection)
```

**Verdict semantics:** Each branch emits a calibrated confidence in $[0,1]$ and a `verdict` (`CLEAN` / `SUSPECT` / `CONFIRMED_CONCEALMENT` / `INCONCLUSIVE` / `QUARANTINE`). `REQUIRES_HUMAN_REVIEW` is set for `SUSPECT` / `CONFIRMED_CONCEALMENT` / `QUARANTINE` and routed to Rank 14 `UFREDF` examiner workbench. Detection $\neq$ intent — the platform records statistical/structural anomalies only; intent is the court's province (README §4.34.4 Invariant 1).

---

## 5. CLI & FastAPI Usage Examples

### CLI (offline, zero network)

```bash
# Analyze a single image carrier for spatial LSB + adaptive stego
ps05 cchdf analyze \
  --exhibit /mnt/vault/exhibits/photo_2026_0412.jpg \
  --case-id CASE-2026-BH-0082 \
  --evidence-id EVID-IMG-20261101-0044 \
  --analysis-run-id RUN-2026-12-08-001 \
  --carriers spatial_lsb,adaptive_spatial,slack_polyglot_zwc \
  --output /mnt/vault/findings/photo_2026_0412.cchdf.json

# Analyze an audio WAV carrier for echo-hiding & phase coding
ps05 cchdf analyze \
  --exhibit /mnt/vault/exhibits/intercept_2026_1101.wav \
  --case-id CASE-2026-BH-0083 \
  --evidence-id EVID-AUD-20261101-0091 \
  --analysis-run-id RUN-2026-12-08-002 \
  --carriers audio_lsb,phase_coding,echo_hiding \
  --verdict-threshold suspect

# Analyze an MP4 video carrier for motion-vector AoSO stego
ps05 cchdf analyze \
  --exhibit /mnt/vault/exhibits/cctv_2026_1101.mp4 \
  --case-id CASE-2026-BH-0084 \
  --evidence-id EVID-VID-20261101-0112 \
  --analysis-run-id RUN-2026-12-08-003 \
  --carriers motion_vector_aoso,polyglot_carve

# Analyze a PCAPNG capture for DNS tunneling & IPD timing channels
ps05 cchdf analyze \
  --exhibit /mnt/vault/exhibits/capture_2026_1101.pcapng \
  --case-id CASE-2026-BH-0085 \
  --evidence-id EVID-PCAP-20261101-0203 \
  --analysis-run-id RUN-2026-12-08-004 \
  --carriers dns_tunnel,icmp_storage,header_bits,ipd_timing

# Batch directory of mixed carriers
ps05 cchdf batch \
  --input-dir /mnt/vault/exhibits/mixed_carriers/ \
  --case-id CASE-2026-BH-0086 \
  --verdict-threshold suspect

# Air-gap self-test (validates offline-only, no egress)
ps05 airgap selftest --scope cchdf_8carrier
```

### FastAPI endpoint (`ps05/api/cchdf.py`)

```http
POST /api/v1/cchdf/analyze
Authorization: Bearer <case-scoped token>
Content-Type: application/json

{
  "exhibit_hash": "sha256:...",
  "case_id": "CASE-2026-BH-0082",
  "evidence_id": "EVID-IMG-20261101-0044",
  "analysis_run_id": "RUN-2026-12-08-001",
  "carriers": ["spatial_lsb", "adaptive_spatial", "slack_polyglot_zwc"],
  "verdict_threshold": "suspect"
}
```

Response returns a `Cchdf8CarrierResult` (Pydantic v2, frozen) with per-carrier reports, carved polyglot WORM child-exhibit references, and the unified 8-carrier verdict — ready for Rank 14 `UFREDF` Section 63 BSA dossier inclusion.

---

## 6. Traceability

| Concern | Where specified |
|---|---|
| Requirements REQ-R19-001..030 | `trd.md` §1 |
| Math formulations (RS quadratic, Chi-Square/F5, cepstrum echo, MV AoSO, DNS entropy, CCE timing) | `trd.md` §2 |
| Pydantic v2 schemas (5 schemas) | `trd.md` §3 |
| SQLAlchemy 2.0 DDL + Alembic migration | `trd.md` §4 |
| Architecture diagrams & branch contracts | `architecture.md` |
| Concrete Python code + pytest suite | `implementation.md` |
| Rank 20 handoff (active exhibit watermarking) | `implementation.md` §Rank-20-handoff |

---

*End of readme.md.*
