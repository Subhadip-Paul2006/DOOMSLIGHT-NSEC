# Rank 11 — Architecture: CEIPL-C2PA Blind Provenance Recovery

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Rank:** 11 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. End-to-End Dual-State Provenance Architecture

### 1.1 Branching decision flow (Mermaid)

```mermaid
flowchart TD
    classDef signed fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef blind fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef verdict fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef halt fill:#ffebee,stroke:#c62828,stroke-width:2px

    A[["Seized exhibit bytes<br/>WORM-sealed original"]] --> B[["Rank 01 CEIPL<br/>pre-decode dual hash<br/>SHA-256 + SHA3-512"]]
    B --> C{{"C2PA JUMBF manifest<br/>present?"}}
    C -->|Yes / intact| D[["Branch 1: C2paManifestAuditor<br/>JUMBF box scan + COSE_Sign1<br/>+ offline X.509 trust bundle<br/>hard-binding exclusion-range digest"]]:::signed
    C -->|No / stripped /<br/>untrusted| E[["Branch 2: PrnuBlindRecoveryEngine<br/>Mihcak wavelet PRNU +<br/>ML fingerprint enrollment<br/>2D-FFT PCE matching"]]:::blind

    D --> F{{"hard-binding hash<br/>+ COSE signature<br/>valid?"}}
    F -->|Yes| G{{"trainedAlgorithmicMedia<br/>declared?"}}:::signed
    F -->|No| H[["State 3:<br/>C2PA_MANIFEST_FORGED_OR_REPLAYED"]]:::halt
    G -->|Yes| I[["State 2:<br/>C2PA_CRYPTO_VERIFIED_AI_GENERATED"]]:::verdict
    G -->|No| J[["State 1:<br/>C2PA_CRYPTO_VERIFIED_CAPTURE"]]:::verdict

    E --> K{{"PCE >= 60.0<br/>camera match?"}}:::blind
    K -->|Yes| L[["State 5:<br/>BLIND_PRNU_CAMERA_MATCHED"]]:::verdict
    K -->|No| M[["Branch 3: SoftBindingVaultMatcher<br/>256-bit PDQ perceptual hash<br/>vs WORM vault originals<br/>Hamming <= 0.88"]]:::blind
    M -->|PDQ match| N[["State 4:<br/>C2PA_STRIPPED_RECOVERED_VIA_SOFT_BINDING"]]:::verdict
    M -->|No vault hit| O[["State 6:<br/>UNSIGNED_NO_REFERENCE_MATCH"]]:::verdict

    O --> P[["Delegates to Ranks 02-07<br/>blind authenticity verdicts"]]
    I --> Q[["Branch 4: DualStateProvenanceArbiter<br/>6-state verdict +<br/>BSA attribution narrative"]]:::verdict
    J --> Q
    H --> Q
    L --> Q
    N --> Q
    Q --> R[["Rank 09 CSTV:<br/>TSA capture timestamps<br/>feed clock-drift regression"]]
    Q --> S[["Rank 14 UFREDF:<br/>Section 63 BSA Part-B<br/>expert dossier pack"]]

    linkStyle default stroke-width:2px,fill:none,stroke:#999
```

### 1.2 ASCII decision table

```
                            +----------------------------+
                            |  Exhibit bytes (WORM seal) |
                            +------------+---------------+
                                         |
                                         v
                            +----------------------------+
                            |  Rank 01 CEIPL dual hash   |
                            |  SHA-256 + SHA3-512 gate   |
                            +------------+---------------+
                                         |
                                         v
                      +------------------+------------------+
                      |      C2PA JUMBF manifest?        |
                      +------------------+------------------+
                                         |
        +--------------------------------+--------------------------------+
        |                                                            |
        v                                                            v
+---------------------------+                                +---------------------------+
|   SIGNED STATE            |                                |   BLIND STATE           |
|   Branch 1: C2PA Auditor|                                |   Branch 2: PRNU/PCE    |
|   - JUMBF box scan      |                                |   - ML fingerprint K-hat|
|   - COSE_Sign1 verify   |                                |   - 2D-FFT PCE match    |
|   - offline X.509 trust |                                |   - PCE >= 60.0?        |
|   - hard-binding digest |                                +-----------+-------------+
+-------------+-------------+                                        |
              |                                                    yes |
              v                                                        v
+---------------------------+                                +---------------------------+
|   hard-binding + COSE     |                                |   Branch 3: Soft-Bind   |
|   valid?                  |                                |   PDQ vs WORM vault     |
+-------+-----------+-------+                                |   Hamming <= 0.88?      |
        |                                                    +-----------+-------------+
   yes  /   \  no                                               |               |
      v     v                                                  yes v             v no
+----------------+ +---------------------------+     +---------------------------+ +------------------+
| trainedAlgoMedia?| | State 3: FORGED/REPLAYED|     | State 4: STRIPPED_RECOV.  | | State 6: NO_REF  |
+-------+--------+ +---------------------------+     +---------------------------+ +--------+--------+
      |                                                    |                         |
   yes/  \no                                               v                         v
    v    v                                      +---------------------------+   +------------------+
+----------+ +---------------------------+     | State 5: BLIND_PRNU_MATCHED|   | Delegates Ranks  |
| State 2: AI_GENERATED | | State 1: CRYPTO_VERIFIED_CAPTURE |     +---------------------------+   | 02-07 verdicts   |
+----------------------+ +---------------------------+     +------------------+
                                      \                /
                                       \              /
                                        v            v
                                +-----------------------+
                                | Branch 4: Arbiter   |
                                | 6-state verdict     |
                                | + BSA narrative     |
                                +-----------+-----------+
                                            |
                                            v
                                +-----------------------+
                                | Rank 09 CSTV handoff  |
                                | Rank 14 UFREDF dossier|
                                +-----------------------+
```

### 1.3 Data flow invariant

Every artifact emitted by Rank 11 carries the CEIPL provenance record: `evidence_id`, `input_artifact_hash` (SHA-256 + SHA3-512 pre-decode digest), `model_version`, `config_version`, `analysis_run_id`, and `custody_uri` (WORM storage URN). The original exhibit bytes are never modified — Branch 1 reads exclusion ranges through a bounded reader; Branch 2 works on derived noise residuals; Branch 3 hashes perceptual fingerprints, never the exhibit pixels.

---

## 2. Offline C2PA JUMBF & COSE Verification Topology

### 2.1 JUMBF box extraction (byte-level)

| Container | Anchor | JUMBF superbox location | Notes |
|---|---|---|---|
| JPEG | `APP11` marker `0xFF 0xEB` | JUMBF `xml` / `jimg` / `jumbf` box inside `APP11` segment | Scan all `APP11` segments; reject multiple conflicting C2PA boxes |
| PNG | `caBX` ancillary chunk | `caBX` chunk contains JUMBF superbox bytes | Must appear before `IDAT`; chunk-length bounds enforced |
| WebP | `RIFF`/`WEBP` container | C2PA metadata in `XML ` or `C2PA` chunk | RIFF chunk size bounds enforced |
| ISO-BMFF / MP4 | `uuid` box `d8fec3d6-1b0e-483c-9297-5828877ec481` | Top-level or within `moov`/`udta` | Full-box version/flags parsed; box size bounds enforced |

Parsing rules:
- Box headers are read with a bounded reader (`uint32` size + `uint32`/`uint64` type); `size == 1` uses the 64-bit `largesize` field with overflow guards.
- Nesting depth capped at 16; total JUMBF byte budget capped at 16 MiB; recursion bombs (nested `xml` boxes referencing themselves) are rejected as `MANIFEST_MALFORMED`.
- Multiple C2PA boxes in one file → `MANIFEST_AMBIGUOUS` (Branch 4 cannot converge; treated as untrusted).

### 2.2 Hard-binding byte-range digest (`c2pa.hash.data`)

For a file of length $L$ with $n$ manifest exclusion ranges $[a_j, b_j)$:

$$H_{\text{hard-binding}} = \text{SHA-256}\Bigl([0,L) \setminus \bigcup_{j=1}^{n} [a_j,b_j)\Bigr)$$

The verifier streams the file in 1 MiB chunks (never whole-file into RAM), skipping exclusion ranges, and compares the resulting hex digest to the `c2pa.hash.data` assertion. Any mismatch — including a single flipped pixel byte outside the JUMBF box — fails the check and routes to `C2PA_MANIFEST_FORGED_OR_REPLAYED`. This is the manifest-replay / transplanted-box detector: copying a valid JUMBF box onto altered pixels leaves the hard-binding hash mismatched.

### 2.3 COSE_Sign1 (RFC 9052) + offline X.509

- COSE_Sign1 structure decoded from the JUMBF `cose` assertion; protected/unprotected headers validated (`alg`, `kid`, `x5chain`).
- Signature verified over the C2PA claim CBOR using the signer's public key from the certificate chain.
- Trust anchor verification is **purely offline**: the trust bundle (hardware camera OEMs, Adobe/OpenAI/Google/Meta AI signers, Truepic, Indian CCA/eSign roots) is SHA-256-pinned at engine boot; any bundle digest mismatch halts initialization. No OCSP, no CRL, no network fetches.
- Certificate validity window checked against the local system clock at analysis time; expired or not-yet-valid signer certificates route to `UNTRUSTED_ROOT` / `SIGNATURE_INVALID`, never to a verified state.
- Embedded RFC 3161 TSA countersignatures are parsed for the capture timestamp (handed to Rank 09 CSTV); TSA validity is recorded but never asserted as independently verified without a local TSA trust anchor.

### 2.4 Assertion extraction

| Assertion | Field | Forensic use |
|---|---|---|
| `c2pa.actions` | `action`, `software`, `instance`, `when` | Edit/transform history chain |
| `c2pa.assertions` | `c2pa.created`, `c2pa.edited`, `c2pa.cropped`, `c2pa.transcoded` | Lifecycle state |
| IPTC `digitalSourceType` | `trainedAlgorithmicMedia` | AI-generation declared inside the signed manifest → State 2 |
| `c2pa.hash.data` | hex digest | Hard-binding byte-range check (Branch 1 core) |
| `c2pa.thumbnail` | embedded preview | Not used as authenticity evidence (trivially forgeable) |

---

## 3. PRNU Reference Enrollment & Shift-Invariant 2D-FFT PCE Architecture

### 3.1 Enrollment pipeline (seized device → lab registry)

An Indian FSL examiner enrolls a seized smartphone by feeding $N \ge 20$ natural or flat-field photos captured by that device:

```
for each reference image I^(n):
    W^(n) = MihcakWaveletWienerDenoise(I^(n))          # noise residual
    W^(n) = ZeroMeanRowsCols(W^(n))                      # remove illumination
    W^(n) = WienerDFTSuppress(W^(n))                     # remove JPEG 8x8 + CFA NUA
K_hat = sum_n W^(n) * I^(n) / sum_n (I^(n))^2           # Maximum Likelihood estimator
K_hat = ZeroMeanRowsCols(K_hat)
K_hat = WienerDFTSuppress(K_hat)
store WORM-hashed fingerprint: fingerprint_sha256 = SHA-256(canonical_json(K_hat))
```

Only the compact fingerprint $\hat{K}$ (plus `camera_profile_id`, `device_make_model`, `reference_image_count`, `resolution_hw`, `worm_storage_uri`) is persisted — never the raw reference photos' pixel data beyond what the WORM vault already holds.

**NUA suppression rationale:** Zero-meaning removes row/column illumination bias; Wiener-DFT suppresses the $8\times8$ JPEG block grid and $2\times2$ CFA demosaicing periodicities that cause false matches between different phones of the same model.

### 3.2 Suspect matching pipeline (exhibit → enrolled devices)

```
W_test = MihcakWaveletWienerDenoise(I_test)
W_test = ZeroMeanRowsCols(W_test)
W_test = WienerDFTSuppress(W_test)

# 2D-FFT cross-correlation with circular shift search
C = IFFT2( FFT2(W_test) * conj(FFT2(I_test * K_hat)) )
(peak_u, peak_v) = argmax over C excluding small exclusion neighborhood N_peak
PCE = sign(C_peak) * C_peak^2 / mean(C[u,v]^2 for (u,v) notin N_peak)

# Multi-scale resize sweep for WhatsApp/Instagram resizing
for scale in [0.5, 0.67, 0.8, 1.0, 1.25, 1.5, 2.0]:
    PCE_scale = match(I_test resized to scale)
    PCE = max(PCE, PCE_scale)
```

Decision: `PCE >= 60.0` → `MATCH` (State 5 candidate, corroborated by Rank 07 DQT match); `PCE < 15.0` → clean rejection; intermediate → `ABSTAIN` with `PRNU_INSUFFICIENT_TEXTURE_OR_HEAVY_RESIZE` when the exhibit lacks usable texture or is heavily downscaled. The peak shift `(dx, dy)` reports the spatial offset between exhibit and fingerprint — crop-tolerant via the circular 2D-FFT shift search.

### 3.3 ASCII enrollment/match diagram

```
ENROLLMENT (seized device, N >= 20 photos)              MATCH (suspect exhibit)
---------------------------                             ---------------------
  I^(1) ... I^(N)                                         I_test
     |                                                       |
     v                                                       v
  [W = I - F(I)] wavelet denoise                      [W = I - F(I)] wavelet denoise
     |                                                       |
     v                                                       v
  [zero-mean rows/cols]                                  [zero-mean rows/cols]
     |                                                       |
     v                                                       v
  [Wiener-DFT NUA suppression]                            [Wiener-DFT NUA suppression]
     |                                                       |
     v                                                       v
  K_hat = sum(W*I)/sum(I^2)   --->  WORM registry       C = IFFT2(FFT2(W) * conj(FFT2(I*K_hat)))
     |                                                              |
     v                                                              v
  fingerprint_sha256 stored                                    PCE >= 60.0?  ->  State 5 MATCH
                                                                  PCE < 15.0? ->  reject
                                                                else abstain
```

---

## 4. Soft-Binding Vault Recovery Architecture

### 4.1 PDQ perceptual hash computation

For an image exhibit $I$:
1. Convert to grayscale, downsample to a fixed small grid (e.g., 64×64) with Lanczos resampling.
2. Apply 2D DCT; retain the lowest-frequency AC coefficients (excluding DC).
3. Quantize each coefficient by comparing to the median of the coefficient across the local batch → 256-bit binary fingerprint $h$.

For video, compute TMK-style temporal frame hashes over uniformly sampled keyframes and aggregate by majority bit per position.

### 4.2 Vault lookup

```
query_h = PDQ(I_exhibit)
for each archived signed exhibit E in WORM vault dedup index:
    d = popcount(query_h XOR h_E) / 256
    if d <= tau_PDQ (0.88 similarity):
        return SoftBindingRecoveryMatch(
            recovered_exhibit_id = E.id,
            pdq_hamming_distance = d,
            recovered_c2pa_signer = E.c2pa_signer,
            pixel_delta_summary = delta(E.pixels, I_exhibit)
        )
return NO_MATCH
```

The lookup is purely local against the PS-05 WORM vault and Rank 17 deduplication index — no cloud reverse-image search, no external perceptual-hash service. On a match, Branch 4 records State 4 (`C2PA_STRIPPED_RECOVERED_VIA_SOFT_BINDING`) with the recovered signer and the quantified pixel/compression delta between the signed original and the stripped derivative.

---

## 5. Cross-Subsystem Integration Contracts

### 5.1 Consuming Rank 01 — `CompressionDegradationProfile` / `TransLineage-RE`

Rank 11 reads (never recomputes):
- Observed transform count / lower bound on hop count $G$ — drives PRNU abstention thresholds (more hops → higher texture requirement) and soft-binding tau interpretation.
- Platform transcode profile (WhatsApp Standard / HD / Document, Telegram, Instagram) — explains manifest stripping; informs the narrative that a missing manifest is a data condition, not tampering evidence.
- JPEG quantization tables, global noise floor $\Delta_{\text{global}}$ — used to weight PRNU match confidence.

Contract field: `ps05.engines.trans_lineage.CompressionDegradationProfile` (schema version, exhibit SHA-256, transform count, candidate hops, codec history, spatial scale history, frame rate history, audio bandwidth, uncertainty flag, calibration corpus ID).

### 5.2 Consuming Rank 07 — `JpegStructureProfile` / `AtomTreeFingerprint`

Rank 11 reads (never recomputes):
- Exact DQT quantization matrices $Q_Y$, $Q_C$ — corroborates the PRNU camera match: the enrolled device's ISP signature graph must be consistent with the exhibit's DQT/DHT matrices; a contradiction downgrades `BLIND_PRNU_CAMERA_MATCHED` confidence and is recorded in the BSA narrative.
- `AtomTreeFingerprint` (box ordering, handler strings, brands) — detects ffmpeg re-mux or editor atoms that would undermine a claimed camera-origin.

Contract field: `ps05.engines.cmms.JpegStructureProfile` / `AtomTreeFingerprint` (Rank 07 CMMS-ProvGraph output).

### 5.3 Sharing with Rank 03 — `AIF` / `IMLF`

PRNU noise residuals $W = I - F(I)$ computed by Branch 2 are shared with Rank 03's classical signal bank (PRNU / Noiseprint local residual map) with zero redundant computation — Rank 03 reuses Rank 11's wavelet-denoised residuals rather than re-running its own denoiser. Sharing is via the finding payload's `supporting_signals` block, keyed by `input_artifact_hash`.

### 5.4 Handing off to Rank 09 — `CSTV`

Verified C2PA RFC 3161 TSA capture timestamps (Branch 1) are handed to Rank 09 CSTV as clock anchors for multi-camera clock-drift regression. A `NetworkClockSampleSeries` is not fabricated from C2PA data; the TSA timestamp is recorded as a verified capture anchor with its SHA-256 seal, and CSTV consumes it per its own contract.

### 5.5 Handing off to Rank 14 — `UFREDF`

The final `DualStateProvenanceResult` (6-state verdict, branch evidence, BSA attribution narrative) is the Rank 11 → Rank 14 contract. UFREDF compiles it into the BSA Section 63 Part B expert dossier and Section 65B IEA certificate package. Rank 11 never signs Part B — the human examiner does, after reviewing the underlying signals.

### 5.6 Integration contract summary

| Direction | Contract | Carried by |
|---|---|---|
| Rank 01 → Rank 11 | `CompressionDegradationProfile`, WORM-sealed exhibit bytes, dual-hash digest | `input_artifact_hash`, finding context |
| Rank 07 → Rank 11 | `JpegStructureProfile`, `AtomTreeFingerprint`, DQT matrices | finding `supporting_signals` |
| Rank 11 → Rank 03 | PRNU noise residuals $W$ | `supporting_signals.prnu_residual_hash` |
| Rank 11 → Rank 09 | Verified TSA capture timestamp | `tsa_utc_timestamp` |
| Rank 11 → Rank 14 | `DualStateProvenanceResult` | finding payload → UFREDF dossier |
| Rank 11 → WORM vault | Enrolled PRNU fingerprints, soft-binding recovery records | `worm_storage_uri`, `fingerprint_sha256` |

---

*End of architecture.md. All diagrams are normative: the Mermaid flowcharts and ASCII tables above define the exact branching and data-flow contract implemented in trd.md and implementation.md.*
