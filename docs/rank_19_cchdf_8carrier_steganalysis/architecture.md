# Rank 19 — CCHDF 8-Carrier Steganalysis: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF)  
**Rank:** 19 | **Status:** Complete specification — zero placeholders  
**Canonical Package:** `ps05/engines/cchdf.py` (engine_id `cchdf`, stage_id `cchdf_triage`) + `ps05/engines/models/{spatial_dct_steg.py, audio_video_steg.py, video_mv_steg.py, network_covert_channel.py}`  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md > `README.md` §4.34  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `numpy` + `scipy` + `pydantic` only; Rank 15 signed ONNX weights loaded read-only  

---

## 1. End-to-End 8-Carrier Steganalysis Architecture Diagrams

### 1.1 Mermaid — exhibit intake through 4 branches to WORM + UFREDF

```mermaid
flowchart TB
    classDef exhibit fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef gate fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef branch fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef verdict fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef worm fill:#eceff1,stroke:#455a64,stroke-width:2px
    classDef handoff fill:#ffebee,stroke:#c62828,stroke-width:2px

    subgraph EX["Original Exhibit (read-only, seized bytes)"]
        E1["Exhibit bytes: image / audio / video / document / PCAP / polyglot"]
        E2["CEIPL pre-decode dual-hash<br/>SHA-256 + SHA3-512 WORM lock"]
    end

    subgraph GATE["CEIPL Integrity Gate (halt on mismatch)"]
        G1["IntegrityFailure? -> QUARANTINE, permanent halt"]
    end

    subgraph TRIAGE["CCHDF Universal 10-Step Triage<br/>(README §4.34.2)"]
        T1["Magic-byte & actual type"]
        T2["Container & stream inventory"]
        T3["Extension/content mismatch"]
        T4["Trailing & appended data"]
        T5["Embedded-file & archive discovery"]
        T6["Metadata & structural-field audit"]
        T7["Shannon entropy & byte-distribution"]
        T8["Polyglot & malformed-container indicators"]
        T9["File-specific static steganalysis adapter routing"]
        T10["Safe quarantine & evidence lineage"]
    end

    subgraph ORCH["Cchdf8CarrierEngine orchestrator<br/>(stage_id: cchdf_triage)"]
        O1["Route by carrier to 4 branches<br/>bounded reads, no full-file mmap"]
    end

    subgraph B1["Branch 1 — SpatialAndSlackStegAnalyzer<br/>(Carriers 1,2,3)"]
        B11["Carrier 1: Spatial LSB — RS/SPA/Chi-Square PoV, payload ratio p-hat"]
        B12["Carrier 2: Adaptive spatial — SRM residuals + SRNet-lite ONNX logits"]
        B13["Carrier 3: Slack/polyglot/ZWC text — post-EOF, free/skip, U+200B..U+200D"]
    end

    subgraph B2["Branch 2 — DctAndAudioStegAnalyzer<br/>(Carriers 4,5)"]
        B21["Carrier 4: JPEG DCT — F5 +/-1 shrinkage, Chi-Square PoV, Gabor/DCTR"]
        B22["Carrier 5: Audio — PCM LSB parity, STFT phase jump, power cepstrum echo"]
    end

    subgraph B3["Branch 3 — VideoMvStegAnalyzer<br/>(Carriers 6,7)"]
        B31["Carrier 6: H.264/H.265 MV AoSO + MVRB smoothness residual"]
        B32["Carrier 7: Polyglot magic carving — PK/7z/Rar/PGP after container end"]
    end

    subgraph B4["Branch 4 — NetworkCovertChannelAnalyzer<br/>(Carrier 8)"]
        B41["Carrier 8a: DNS tunneling — label entropy >= 3.6 bits/char, NXDOMAIN ratio"]
        B42["Carrier 8b: ICMP payload tunneling — baseline diff vs OS ping patterns"]
        B43["Carrier 8c: IP/TCP unused header bits — Reserved/Urgent/IP-ID anomalies"]
        B44["Carrier 8d: Covert timing — IPD bimodality + CCE + KS-test"]
    end

    subgraph VER["Verdict Aggregation (5-state enum)"]
        V1["CLEAN / SUSPECT / CONFIRMED_CONCEALMENT<br/>INCONCLUSIVE / QUARANTINE"]
        V2["REQUIRES_HUMAN_REVIEW flag -> Rank 14 UFREDF"]
    end

    subgraph WORM["CEIPL WORM Vault + Merkle Lineage"]
        W1["Carved polyglot / trailing payload as child exhibit<br/>SHA-256 linkage to parent"]
    end

    subgraph HAND["Rank 20 Handoff + UFREDF Dossier"]
        H1["Active exhibit watermarking (Rank 20)"]
        H2["Section 63 BSA Part-B dossier via Rank 14"]
    end

    E1 --> E2 --> GATE
    GATE -->|pass| TRIAGE
    TRIAGE --> ORCH
    ORCH --> B1 & B2 & B3 & B4
    B1 --> VER
    B2 --> VER
    B3 --> VER
    B4 --> VER
    B3 -->|carved polyglot child| WORM
    B1 -->|trailing payload child| WORM
    VER --> HAND
    HAND --> H2
    HAND --> H1

    linkStyle default stroke-width:2px,fill:none,stroke:#999
    class E1,E2 exhibit;
    class G1 gate;
    class O1 branch;
    class B11,B12,B13 branch;
    class B21,B22 branch;
    class B31,B32 branch;
    class B41,B42,B43,B44 branch;
    class V1,V2 verdict;
    class W1 worm;
    class H1,H2 handoff;
```

### 1.2 ASCII — Branch 1: Spatial RS/SPA & Adaptive SRM/SRNet Architecture

```
PAGE / IMAGE RASTER (bounded read, fixed DPI, never whole-file mmap)
        |
        v
CARRIER 1 — SPATIAL LSB / SEQUENTIAL-RANDOM EMBEDDING
        |
        +-- CHI-SQUARE PAIR-OF-VALUES (PoV)
        |     chi^2 = sum_k (h_{2k} - hbar_k)^2 / hbar_k   on paired pixel bins
        |     p-value -> LSB replacement indicator
        |
        +-- SAMPLE PAIRS ANALYSIS (SPA)
        |     P_m, P_{-m} regular/singular group fractions -> p-hat_spa
        |
        +-- RS (REGULAR-SINGULAR) STEGANALYSIS
        |     Mask M = [0,1,1,0], flipped mask -M
        |     R_M, R_{-M} regular fractions; S_M, S_{-M} singular fractions
        |     Solve quadratic: 2(d1+d0)x^2 + (d_{-0}-d_{-1}-d1-3d0)x + (d0-d_{-0}) = 0
        |     Payload ratio p-hat = z / (z - 0.5)
        |
        v
CARRIER 2 — CONTENT-ADAPTIVE SPATIAL (WOW / S-UNIWARD / HILL)
        |
        +-- SRM HIGH-PASS SPATIAL RESIDUALS (sub-scale co-occurrence matrices)
        |
        +-- Rank 15 SIGNED SRNet-LITE ONNX (read-only via SignedModelWeightRegistry)
        |     adaptive_nn_score in [0,1]  (offline; no model download)
        |
        v
CARRIER 3 — STRUCTURAL SLACK / POLYGLOT / ZWC TEXT
        |
        +-- Rank 07 POST_EOF_TRAILING_PAYLOAD, MP4 free/skip slack, PNG ancillary chunks
        +-- Unicode ZWC scan: U+200B, U+200C, U+200D, U+FEFF -> hidden bit count
        |
        v
SpatialDctStegReport[] (one per carrier domain)
        |
        v
Verdict aggregation + CEIPL lineage
```

### 1.3 ASCII — Branch 2: JPEG DCT, Audio Cepstral Echo & Video Motion-Vector

```
CARRIER 4 — JPEG DCT DOMAIN (JSteg / F5 / J-UNIWARD / UED)
        |
        +-- Raw quantized AC DCT coefficients (Rank 07, no re-decode)
        +-- Chi-Square PoV on quantized DCT pairs
        +-- F5 +/-1 shrinkage asymmetry: S_shrink = h(0) / (h(-1) + h(1) + epsilon)
        |     excess zeros vs +/-1 bins -> F5 embed indicator
        +-- Gabor / DCTR residual statistics -> J-UNIWARD / UED indicator
        |
CARRIER 5 — AUDIO LSB / PHASE / ECHO HIDING
        |
        +-- PCM LSB parity anomaly + bit-plane variance
        +-- Wald-Wolfowitz runs test on bit-planes b_0..b_{n-1}
        +-- STFT unwrapped phase phi(m,k) = arg(X(m,k))
        |     phase jump: |Delta phi| > pi/2 in low-frequency carrier bins
        +-- Power cepstrum C_p(tau) = |F^{-1}{ log(|F{x}|^2 + epsilon) }|^2
        |     anomalous z-score peaks in tau in [0.5 ms, 5.0 ms] -> echo-hiding
        |
        v
AudioVideoStegReport (audio_cepstrum_peak_zscore, audio_phase_jump_score,
                      detected_echo_delay_ms, ...)
```

### 1.4 ASCII — Branch 3: Video Motion-Vector AoSO & Polyglot Carving

```
CARRIER 6 — H.264/H.265 MOTION-VECTOR LSB / QIM STEGO
        |
        (MV_x, MV_y) fields from Rank 04 DvrBitstreamParser
        |
        +-- MV neighborhood smoothness residual (MVRB) across P/B-frames
        +-- Adding-or-Subtracting-One (AoSO): flip LSBs of (MV_x, MV_y),
        |     measure Delta_AoSO = smoothness_change(perturbed) - smoothness(clean)
        |     sharp Delta_AoSO separation -> motion-vector stego
        |
CARRIER 7 — POLYGLOT & MULTI-CARRIER SPLIT CONCEALMENT
        |
        +-- Scan byte boundaries for magic signatures:
        |     PK\x03\x04 (ZIP), 7z\xbc\xaf (7z), Rar! (RAR), PGP headers
        |     hidden inside valid JPEG/MP4/PNG/PDF carriers
        +-- Carve intact polyglot payload after container end (EOI / IEND / %%EOF)
        +-- Ingest carved payload into Rank 01 CEIPL WORM as child exhibit
        |     SHA-256 linkage to parent artifact
        |
        v
VideoMvStegReport + PolyglotAndSlackCarveRecord[]
        |
        v
Verdict aggregation + CEIPL lineage
```

### 1.5 ASCII — Branch 4: Offline PCAP Covert Storage & Timing Channels

```
PCAP / PCAPNG (Rank 08 ONTF flow summaries, offline, zero socket)
        |
        +-- CARRIER 8a: DNS TUNNELING (covert storage)
        |     Shannon entropy H(X) = -sum p(c) log2 p(c) on subdomain labels
        |     flag: H >= 3.6 bits/char, long labels, TXT/NULL record bursts,
        |     elevated NXDOMAIN ratio
        |
        +-- CARRIER 8b: ICMP ECHO PAYLOAD TUNNELING
        |     baseline diff vs standard Windows (0x61..0x77) / Linux (0x08..0x37)
        |     ping patterns + elevated byte entropy
        |
        +-- CARRIER 8c: IP / TCP UNUSED HEADER BITS
        |     Reserved bits set, Urgent Pointer when URG=0, anomalous IP ID sequences
        |
        +-- CARRIER 8d: COVERT TIMING (IPD)
        |     Inter-Packet Delay series per TCP/UDP flow
        |     Corrected Conditional Entropy: CCE(X_k | X_1..X_{k-1})
        |         = H(X_k | X_1..X_{k-1}) + perc(X_1..X_k) * H(X_1)
        |     IPD bimodality + KS-test vs normal jittery traffic
        |     0 = short delay, 1 = long delay -> covert binary timing modulation
        |
        v
NetworkCovertChannelFinding[] (flow_id, channel_type, shannon_entropy,
                                  cce_score, ks_p_value, confidence)
        |
        v
Verdict aggregation + CEIPL lineage
```

---

## 2. Branch Contracts & Output Schemas

| Branch | Module | Class | Carriers | Primary output | Finding type(s) |
|---|---|---|---|---|---|
| Branch 1 | `ps05/engines/models/spatial_dct_steg.py` | `SpatialAndSlackStegAnalyzer` | 1 Spatial LSB, 2 Adaptive spatial, 3 Slack/polyglot/ZWC | `SpatialDctStegReport[]` | `LsbRsAnomaly`, `AdaptiveStegoScore`, `SlackTrailingPayload`, `ZwcTextAnomaly` |
| Branch 2 | `ps05/engines/models/audio_video_steg.py` | `DctAndAudioStegAnalyzer` | 4 JPEG DCT, 5 Audio | `AudioVideoStegReport[]` | `DctF5Shrinkage`, `AudioEchoHiding`, `AudioPhaseCoding`, `AudioLsbParity` |
| Branch 3 | `ps05/engines/models/video_mv_steg.py` | `VideoMvStegAnalyzer` | 6 MV AoSO, 7 Polyglot | `VideoMvStegReport[]`, `PolyglotAndSlackCarveRecord[]` | `MvAosoAnomaly`, `PolyglotMagicCarve`, `PostEofTrailingPayload` |
| Branch 4 | `ps05/engines/models/network_covert_channel.py` | `NetworkCovertChannelAnalyzer` | 8 DNS/ICMP/Header/IPD | `NetworkCovertChannelFinding[]` | `DnsTunnel`, `IcmpStorage`, `TcpIpHeaderBits`, `IpdTiming` |

All findings carry the CEIPL trust surface: `finding_id`, `engine_id`, `stage_id`, `case_id`, `evidence_id`, `analysis_run_id`, `model_version`, `config_version`, `input_artifact_hash`, `category`, `confidence`, `payload`, `status`.

---

## 3. Calibration & False-Positive Control Architecture

| Failure mode | Defense | Threshold / gate |
|---|---|---|
| Tiny / flat image tiles (RS/DCT unstable) | Minimum SNR / texture gate — abstain on `< 64x64` tiles or flat synthetic graphics | `REQ-R19-023` |
| Low-light smartphone sensor noise | Texture-complexity gating; elevated baseline RS slope tolerated | `REQ-R19-024` |
| Legitimate CDN DoH / random CDN hashes | Whitelist/pattern separation from exfiltration bursts (NXDOMAIN ratio + entropy sustained) | `REQ-R19-025` |
| Natural audio reverberation mistaken for echo | Cepstral peak z-score must exceed threshold in `[0.5, 5.0]` ms window; single-tap rejection | `REQ-R19-026` |
| Smooth synthetic video MV fields | MVRB neighborhood consistency baseline; AoSO Delta must exceed smoothness noise floor | `REQ-R19-027` |
| Normal jittery TCP traffic mistaken for timing channel | KS-test p-value + CCE bimodality must both confirm; single-flow rejection | `REQ-R19-028` |
| Encrypted container mislabeled as decoded plaintext | Strict separation: *detected statistical embedding anomaly* vs *extracted cleartext payload* — never claim unverified decoded text if encrypted | `REQ-R19-029` |
| Recovered payload execution | Zero-execution policy: quarantined payloads stored `0400` read-only, never executed | `REQ-R19-030` |

**Explicit separation principle (README §4.34.4 Invariant 3):** Recovering an embedded file or byte stream establishes presence within the carrier; it does not establish who created or transmitted the payload, and never constitutes a claim of readable decrypted plaintext.

---

## 4. Cross-Subsystem Integration Contracts

### 4.1 From Rank 04 (VISTA-CFITSA)
- Consumes parsed H.264/H.265 per-frame motion vectors (`MV_x, MV_y`) and prediction residuals for Carrier 6 `AoSO` analysis.
- No duplicate video decoder: Rank 19 reuses Rank 04's defensive decoding output (AGENTS.md Invariant 1 — one shared VRE decoding implementation).

### 4.2 From Rank 07 (CMMS-ProvGraph)
- Consumes `POST_EOF_TRAILING_PAYLOAD`, unused MP4 `free`/`skip` slack bytes, raw JPEG DCT coefficient arrays.
- Carves trailing payloads back into Rank 01 CEIPL WORM as child exhibits.

### 4.3 From Rank 08 (ONTF-StreamBridge)
- Consumes offline PCAP/PCAPNG DNS query labels, ICMP echo payloads, IPv4/TCP header reserved fields, nanosecond `IPD` series.
- Zero socket calls: all analysis is offline on captured traces only.

### 4.4 From Rank 15 (SovereignAirGap-WeightRegistry)
- `SRNet`/adaptive-stego ONNX weights load **read-only** via `SignedModelWeightRegistry` (`.onnx` / `.safetensors` / `.json_pack`).
- Rank 19 writes nothing to `/models`; any write attempt raises `AirGapViolationEvent`.

### 4.5 To Rank 01 (CEIPL WORM Vault)
- Pre-decode dual-hash gate (SHA-256 + SHA3-512) on original exhibit bytes.
- Every finding registered with `input_artifact_hash`; `analysis_run_id` links to the custody run.
- Carved polyglot / trailing payloads ingested as cryptographically linked child exhibits (Merkle custody root per finding).

### 4.6 To Rank 14 (UFREDF Archify Workbench)
- Normalized `ConcealmentFinding` records (20 fields, README §4.34.3) feed Rank 14 `ReproducibilityManifest` and Section 63 BSA Part-B dossier.
- `REQUIRES_HUMAN_REVIEW` findings route to Rank 14 examiner workbench.
- Prompt-injection defense: untrusted extracted text never becomes LLM system instructions.

### 4.7 To Rank 20 (Active Exhibit Watermarking)
- `Cchdf8CarrierResult` carries per-carrier detection outcomes and confidence scores.
- Rank 20 builds third-party AI watermark detection and active forensic exhibit watermarking on top of Rank 19's concealment findings.

---

## 5. Data Flow & CEIPL Lineage

```
Exhibit bytes
   |
   v (SHA-256 + SHA3-512, bounded stream)
input_artifact_hash  --------------------------+
   |                                           |
   v                                           v
[Universal 10-Step Triage]                   Merkle custody root
   |                                           |
   v                                           v
[Branch 1..4 pure statistical analyses]      CEIPL DAG child linkage
   |                                           |
   v                                           v
Cchdf8CarrierResult (frozen Pydantic v2) ---> WORM vault (commit_immutable)
   |                                           ^
   v                                           |
Per-carrier reports + 5-state verdict         CEIPL trust surface on every finding:
  - input_artifact_hash                       finding_id, engine_id, stage_id,
  - analysis_run_id                           case_id, evidence_id,
  - model_version, config_version           input_artifact_hash, model_version,
  - case_id, evidence_id                    config_version
```

---

*End of architecture.md.*
