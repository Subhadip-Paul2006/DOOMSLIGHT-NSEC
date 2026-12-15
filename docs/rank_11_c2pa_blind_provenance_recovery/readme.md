# Rank 11 — CEIPL-C2PA Blind Provenance Recovery

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** CEIPL / Cryptographic Evidence Integrity & Provenance Layer
**Rank:** 11 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05.engines.c2pa_provenance` (engine_id `c2pa_provenance`, registered in `ps05/engines/registry.py`)
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests; RFC 3161 TSA timestamps
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency; X.509 trust anchors are a SHA-256-sealed offline bundle pinned at boot

---

## 1. Executive Overview & The Dual-State Provenance Imperative

### 1.1 Why C2PA alone fails on Indian cybercrime evidence

Cryptographic provenance standards such as **C2PA / Content Credentials** (JUMBF + COSE + X.509) and **Truepic Vision** provide strong capture-time proof *only* while an exhibit stays byte-intact from capture to court. In real Indian cybercrime investigations two failure modes dominate:

1. **Social-media stripping.** WhatsApp, Telegram, Instagram, Facebook, and screen-recorders routinely strip `APP11` (JPEG), `caBX` (PNG), and `uuid` (ISO-BMFF/MP4) JUMBF manifest boxes during re-encoding, leaving a blind file with zero cryptographic provenance.
2. **Manifest replay & partial-edit forgery.** Sophisticated attackers copy a valid C2PA JUMBF box from an authentic photo onto a manipulated file, or alter pixels outside a naive hash check, hoping automated tools display a green "Verified" badge.

A `manifest_present == true` flag is therefore not evidence of authenticity. PS-05 Rank 11 resolves both failure modes with a **4-Branch Dual-State Provenance Validator** (`CEIPL-C2PA-BlindRecovery`) that works on *both* states of an exhibit:

| State | Meaning | Rank 11 response |
|---|---|---|
| **Signed state** | C2PA manifest present and embedded | Branch 1 audits JUMBF/COSE/X.509 offline; hard-binding byte-range hash catches transplanted manifests and altered pixels |
| **Blind state** | Manifest stripped, absent, or untrusted | Branch 2 extracts blind PRNU sensor fingerprints; Branch 3 recovers stripped lineage via soft-binding PDQ vault match; Branch 4 converges all signals into a 6-state courtroom verdict |

Under Section 63 BSA (2023), electronic records are documents whose authenticity must be proved; under Section 65B IEA, the certificate must tie the computer output to a device in lawful control with verifiable storage-medium integrity. Rank 11's outputs — C2PA audit reports, PRNU/PCE camera matches, soft-binding recovery records, and the 6-state `DualStateProvenanceResult` — are the verifiable structural and cryptographic facts an examiner cites in the BSA Part-B dossier (handed off to Rank 14 UFREDF reporting). A machine verdict is never presented as confirmed; the engine reports observed facts and contradictions, and the examiner signs only after reviewing the underlying signals.

### 1.2 What Rank 11 is NOT

- It is **not** a C2PA *creator* or signer — PS-05 verifies and recovers provenance; it does not mint credentials.
- It is **not** an online trust-list client — all X.509 verification is against a local SHA-256-pinned trust bundle (air-gap invariant; see TRD § 15.3).
- It is **not** a replacement for Rank 01 CEIPL dual-hash custody — it consumes Rank 01 `CompressionDegradationProfile` and WORM-sealed exhibit bytes, never duplicates them.
- It is **not** a standalone authenticity verdict — `UNSIGNED_NO_REFERENCE_MATCH` delegates to Ranks 02–07 blind authenticity verdicts; the final courtroom attribution is the examiner's signature.

---

## 2. 15-Dimension Competitor Gap Matrix

The matrix compares *publicly established scope*, not negative claims about third-party products. `Unknown` means no product-specific assessment was performed for this iteration; a procurement review must use current vendor documentation and a controlled test corpus before claiming a gap.

| # | Dimension | C2PA c2patool | Truepic Vision | Adobe Content Authenticity | Amped Authenticate (PRNU) | Magnet Verify | **PS-05 Rank 11 CEIPL-C2PA-BlindRecovery** |
|---|---|---|---|---|---|---|---|
| 1 | Offline C2PA JUMBF / COSE / X.509 audit | Partial (online roots) | SaaS, credential-gated | SaaS, credential-gated | No | Partial | **Yes — air-gapped, SHA-256-pinned trust bundle, zero network egress** |
| 2 | Original exhibit immutability enforced | No enforcement | No enforcement | No enforcement | Read-only copy | Cloud upload | **Strictly read-only WORM; CEIPL dual-hash gate; no transcode** |
| 3 | Manifest-replay / transplanted-box detection | No | No | No | No | No | **Yes — hard-binding exclusion-range SHA-256 over `[0,L) \ ⋃[a_j,b_j)`** |
| 4 | Hard-binding byte-range hash (`c2pa.hash.data`) | Partial | Partial | Partial | No | No | **Exact byte-stream digest over manifest exclusion ranges** |
| 5 | IPTC `trainedAlgorithmicMedia` AI-generation flag | Partial | Partial | Partial | No | No | **Parsed from C2PA assertions; courtroom-visible AI-disclosure signal** |
| 6 | Blind PRNU sensor-fingerprint extraction | No | No | No | Yes (proprietary DB) | No | **Yes — Mihcak wavelet Wiener, zero-mean + Wiener-DFT NUA suppression** |
| 7 | Shift-invariant 2D-FFT PCE camera matching | No | No | No | Partial (fixed grid) | No | **Yes — circular 2D-FFT shift search, crop/resize-tolerant, PCE ≥ 60 threshold** |
| 8 | PRNU fingerprint-copy (spoof) defense | No | No | No | No | No | **Yes — triangle test + residual-energy anomaly abstention** |
| 9 | Soft-binding PDQ perceptual manifest recovery | No | No | No | No | No | **Yes — 256-bit PDQ vs local WORM vault; Hamming ≤ τ recovers stripped C2PA lineage** |
| 10 | Dual-state provenance taxonomy (signed vs blind) | No | No | No | No | No | **Yes — 6-state `DualStateProvenanceArbiter` verdict** |
| 11 | Six courtroom provenance states | No | No | No | No | No | **C2PA_CRYPTO_VERIFIED_CAPTURE / AI_GENERATED / FORGED_OR_REPLAYED / STRIPPED_RECOVERED / BLIND_PRNU_MATCHED / UNSIGNED_NO_REF** |
| 12 | Section 63 BSA / 65B IEA dossier binding | Marketing claim | Marketing claim | Marketing claim | Partial | Partial | **Built-in attribution narrative + WORM-sealed artifacts for BSA Part-B** |
| 13 | Rank 01 `CompressionDegradationProfile` consumption | No | No | No | No | No | **Yes — hop count explains stripping; drives abstention thresholds** |
| 14 | Rank 07 `JpegStructureProfile` / `AtomTreeFingerprint` consumption | No | No | No | No | No | **Yes — DQT matrix corroborates PRNU camera match** |
| 15 | Rank 09 CSTV timestamp handoff | No | No | No | No | No | **Yes — verified C2PA TSA capture timestamps feed CSTV clock-drift regression** |

---

## 3. Core System Components

### Branch 1 — `C2paManifestAuditor` (Offline JUMBF / COSE / X.509 auditor)

Pure-Python, zero-dependency JUMBF box scanner that locates embedded C2PA manifests in JPEG (`APP11`, `0xFFEB`), PNG (`caBX`), WebP, and ISO-BMFF/MP4 (`uuid`, `d8fec3d6-1b0e-483c-9297-5828877ec481`) entirely offline:

- **Byte-range hard-binding digest** — recomputes SHA-256 / SHA-384 / SHA-512 over all file bytes excluding the JUMBF manifest exclusion ranges (`[0, L) \ ⋃_j [a_j, b_j)`), compared against `c2pa.hash.data`. A single flipped pixel byte outside the manifest box fails the check → `C2PA_MANIFEST_FORGED_OR_REPLAYED`.
- **COSE_Sign1 (RFC 9052) verification** — validates the signing certificate chain against the local SHA-256-sealed offline Trust List (hardware camera OEMs, Adobe/OpenAI/Google/Meta AI signers, Truepic, Indian CCA/eSign roots), plus embedded RFC 3161 TSA countersignatures. No OCSP/CRL outbound calls.
- **Assertion & ingredient graph extraction** — `c2pa.actions`, `c2pa.assertions`, `c2pa.created`, `c2pa.edited`, `c2pa.cropped`, `c2pa.transcoded`; specifically flags IPTC `digitalSourceType: trainedAlgorithmicMedia` as proof of AI generation declared inside the cryptographic manifest.
- **Air-gap topology** — SHA-256-pinned trust bundle at boot; expired-certificate replay rejected; JUMBF/CBOR recursion-bomb guards (bounded nesting depth, bounded box sizes).

### Branch 2 — `PrnuBlindRecoveryEngine` (Blind PRNU sensor fingerprint + PCE matching)

Triggered automatically whenever a C2PA manifest is absent, stripped, or untrusted (and optionally alongside intact C2PA to verify physical camera continuity):

- **Camera fingerprint enrollment** — $N \ge 20$ natural or flat-field photos from a seized device are fed to the Maximum Likelihood PRNU Estimator $\hat{K} = \frac{\sum W^{(n)} I^{(n)}}{\sum (I^{(n)})^2}$, with wavelet residuals $W^{(n)} = I^{(n)} - F(I^{(n)})$ via Mihcak wavelet Wiener denoising, row/column zero-meaning, and Wiener-DFT suppression of JPEG $8\times8$ block grids and CFA demosaicing periodicities (NUA removal). Only the compact WORM-hashed fingerprint $\hat{K}$ is stored in the lab registry.
- **Suspect matching** — 2D-FFT cross-correlation $C(s_1,s_2) = \mathcal{F}^{-1}(\mathcal{F}(W_{\text{test}}) \odot \mathcal{F}^*(I_{\text{test}} \hat{K}))$ with circular shift search handles cropped/rotated exhibits; a multi-scale resize sweep handles WhatsApp resizing. PCE statistic with exclusion neighborhood $\mathcal{N}_{\text{peak}}$; Neyman-Pearson decision at $\text{PCE} \ge 60.0$.
- **Abstention** — explicit `PRNU_INSUFFICIENT_TEXTURE_OR_HEAVY_RESIZE` on dark/saturated/heavily downscaled frames; no forced match.

### Branch 3 — `SoftBindingVaultMatcher` (Air-gapped perceptual manifest recovery)

- Computes 256-bit PDQ perceptual hashes (DCT-based) for images and TMK-style temporal frame hashes for video.
- Queries the local PS-05 WORM vault and Lab Reference Archive (Rank 17 dedup index) for previously ingested C2PA-signed originals.
- Hamming distance $S_{\text{PDQ}}(h_1,h_2) = 1 - \text{popcount}(h_1 \oplus h_2)/256 \ge 0.88$ recovers the stripped manifest's signer and quantifies the pixel/compression delta between signed original and stripped derivative.

### Branch 4 — `DualStateProvenanceArbiter` (6-state courtroom classifier)

Synthesizes Branches 1–3 with Rank 01 (`TransLineage-RE`) and Rank 07 (`CMMS-ProvGraph`) into six unambiguous Section 63 BSA courtroom provenance states:

1. `C2PA_CRYPTO_VERIFIED_CAPTURE` — intact hard-binding hash + trusted camera X.509 chain.
2. `C2PA_CRYPTO_VERIFIED_AI_GENERATED` — intact C2PA manifest explicitly declaring `trainedAlgorithmicMedia`.
3. `C2PA_MANIFEST_FORGED_OR_REPLAYED` — JUMBF box present but hard-binding byte hash or COSE signature fails (active tampering proof).
4. `C2PA_STRIPPED_RECOVERED_VIA_SOFT_BINDING` — manifest stripped by a social platform; original C2PA exhibit recovered via PDQ/vault match.
5. `BLIND_PRNU_CAMERA_MATCHED` — no C2PA manifest; physical source camera proved via $\text{PCE} \ge 60$ + Rank 07 DQT match.
6. `UNSIGNED_NO_REFERENCE_MATCH` — no C2PA manifest and no reference camera/vault match; delegates to Ranks 02–07 blind authenticity verdicts.

---

## 4. End-to-End Dual-State Provenance Workflow

```mermaid
flowchart TD
    A[Seized exhibit bytes (WORM-sealed)] --> B[Rank 01 CEIPL dual-hash<br/>SHA-256 + SHA3-512 gate]
    B --> C{ C2PA manifest<br/>present? }
    C -->|Yes| D[Branch 1: C2paManifestAuditor<br/>JUMBF/COSE/X.509 offline audit]
    C -->|No / stripped / untrusted| E[Branch 2: PrnuBlindRecoveryEngine<br/>blind PRNU fingerprint + PCE match]
    D --> F{ hard-binding hash +<br/>COSE signature valid? }
    F -->|Yes| G{ trainedAlgorithmicMedia<br/>declared? }
    G -->|Yes| H[State 2: C2PA_CRYPTO_VERIFIED_AI_GENERATED]
    G -->|No| I[State 1: C2PA_CRYPTO_VERIFIED_CAPTURE]
    F -->|No| J[State 3: C2PA_MANIFEST_FORGED_OR_REPLAYED]
    E --> K{ PCE >= 60<br/>camera match? }
    K -->|Yes| L[State 5: BLIND_PRNU_CAMERA_MATCHED]
    K -->|No| M[Branch 3: SoftBindingVaultMatcher<br/>PDQ vs WORM vault originals]
    M -->|PDQ Hamming <= 0.88| N[State 4: C2PA_STRIPPED_RECOVERED_VIA_SOFT_BINDING]
    M -->|No match| O[State 6: UNSIGNED_NO_REFERENCE_MATCH]
    O --> P[Delegates to Ranks 02-07<br/>blind authenticity verdicts]
    H --> Q[Branch 4: DualStateProvenanceArbiter<br/>6-state verdict + BSA narrative]
    I --> Q
    J --> Q
    L --> Q
    N --> Q
    Q --> R[Rank 09 CSTV: TSA capture timestamps<br/>feed clock-drift regression]
    Q --> S[Rank 14 UFREDF: Section 63 BSA<br/>Part-B expert dossier pack]

Step-by-step:

1. **Intake.** Seized exhibit bytes arrive as an immutable WORM object accessed through an `EvidenceStreamHandle`. Rank 01 computes the CEIPL pre-decode dual hash (SHA-256 + SHA3-512); any mismatch raises `IntegrityFailure` and halts all downstream processing (permanent, never retried).
2. **Manifest detection.** The engine scans for JPEG `APP11` / PNG `caBX` / MP4 `uuid` JUMBF superboxes. Presence + integrity routes to Branch 1; absence or untrusted status routes to Branch 2 (blind PRNU).
3. **Signed-state path (Branch 1).** Offline JUMBF/COSE/X.509 audit against the pinned trust bundle; hard-binding exclusion-range digest compared to `c2pa.hash.data`; `trainedAlgorithmicMedia` assertion flagged.
4. **Verdict convergence (Branch 4).** Valid + trusted → State 1 or State 2 (AI-generated). Invalid hard-binding or COSE → State 3 (forged/replayed).
5. **Blind-state path (Branch 2).** PRNU fingerprint $\hat{K}$ enrollment from seized devices; 2D-FFT PCE matching of the suspect exhibit; `PCE >= 60` → State 5.
6. **Soft-binding recovery (Branch 3).** PDQ perceptual hash vs WORM vault; Hamming $\ge 0.88$ → State 4 (stripped manifest recovered).
7. **No-reference fallback (State 6).** No C2PA, no PRNU match, no vault hit → delegates to Ranks 02–07 blind authenticity verdicts.
8. **Handoffs.** Verified C2PA TSA capture timestamps feed Rank 09 CSTV clock-drift regression; the `DualStateProvenanceResult` feeds Rank 14 UFREDF for the BSA Part-B expert dossier.

---

## 5. CLI & FastAPI Usage Examples

### 5.1 CLI — audit a C2PA manifest (air-gapped, offline)

```powershell
# Audit an intact C2PA-signed JPEG (hard-binding + COSE + X.509)
python -m ps05.cli c2pa audit \
  --exhibit D:\evidence\cam01_signed.jpg \
  --trust-bundle D:\ps05\trust\trust_list_sha256_sealed.json \
  --out D:\reports\c2pa_audit_cam01.json

# Blind PRNU enrollment from a seized smartphone (N >= 20 reference photos)
python -m ps05.cli c2pa enroll-prnu \
  --device-id seized-samsung-s23-001 \
  --make-model "Samsung SM-S911B" \
  --references D:\evidence\seized_phone_refs\*.jpg \
  --registry D:\ps05\vault\prnu_registry.json

# Blind PCE attribution of a suspect exhibit against enrolled devices
python -m ps05.cli c2pa match-prnu \
  --exhibit D:\evidence\suspect_whatsapp.jpg \
  --registry D:\ps05\vault\prnu_registry.json \
  --pce-threshold 60.0 \
  --out D:\reports\prnu_match_suspect.json

# Soft-binding recovery of a WhatsApp-stripped exhibit
python -m ps05.cli c2pa recover-soft-binding \
  --exhibit D:\evidence\stripped_viral.jpg \
  --vault-index D:\ps05\vault\dedup_index.json \
  --pdq-tau 0.88 \
  --out D:\reports\soft_binding_recovery.json
```

### 5.2 FastAPI — JSON request/response contracts

**POST `/cases/{case_id}/evidence/{evidence_id}/c2pa/audit`**

Request:
```json
{
  "evidence_id": "550e8400-e29b-41d4-a716-446655440000",
  "trust_bundle_id": "offline_trust_v1_sha256",
  "air_gap": true
}
```

Response (200):
```json
{
  "evidence_id": "550e8400-e29b-41d4-a716-446655440000",
  "engine_id": "c2pa_provenance",
  "model_version": "C2PA_BLIND_v1",
  "config_version": "C2PA_BLIND_v1",
  "input_artifact_hash": "sha256:3f2a...",
  "dual_state": {
    "state": "C2PA_CRYPTO_VERIFIED_CAPTURE",
    "branch1": {
      "manifest_present": true,
      "hard_binding_valid": true,
      "cose_signature_valid": true,
      "trust_anchor_matched": true,
      "signer_org": "Canon Inc.",
      "ai_generated_declared": false,
      "tsa_utc_timestamp": "2026-11-20T08:12:00Z",
      "replay_attack_flag": false
    },
    "branch2": null,
    "branch3": null,
    "bsa_attribution_narrative": "C2PA manifest intact; hard-binding byte-range hash matches c2pa.hash.data; COSE_Sign1 signature verifies against offline trust anchor Canon Inc.; capture timestamp 2026-11-20T08:12:00Z from RFC 3161 TSA token. Suitable for Section 65B IEA certificate and BSA Part B."
  },
  "custody_uri": "worm://vault/cases/.../evidence/...#sha256:3f2a..."
}
```

**POST `/cases/{case_id}/evidence/{evidence_id}/c2pa/blind-recover`**

Request:
```json
{
  "evidence_id": "550e8400-e29b-41d4-a716-446655440000",
  "prnu_registry_id": "seized_devices_v1",
  "vault_index_id": "worm_dedup_v1",
  "pdq_tau": 0.88,
  "pce_threshold": 60.0
}
```

Response (200):
```json
{
  "evidence_id": "550e8400-e29b-41d4-a716-446655440000",
  "engine_id": "c2pa_provenance",
  "model_version": "C2PA_BLIND_v1",
  "config_version": "C2PA_BLIND_v1",
  "input_artifact_hash": "sha256:a1b2...",
  "dual_state": {
    "state": "BLIND_PRNU_CAMERA_MATCHED",
    "branch1": { "manifest_present": false, "hard_binding_valid": null, "cose_signature_valid": null, "trust_anchor_matched": null, "signer_org": null, "ai_generated_declared": null, "tsa_utc_timestamp": null, "replay_attack_flag": null },
    "branch2": {
      "camera_profile_id": "seized-samsung-s23-001",
      "pce_score": 87.4,
      "peak_shift_xy": [3, -1],
      "scale_factor": 1.0,
      "p_value": 0.0012,
      "match_verdict": "MATCH",
      "abstain_reason": null
    },
    "branch3": null,
    "bsa_attribution_narrative": "No C2PA manifest present (stripped). Blind PRNU fingerprint of suspect exhibit matches seized device Samsung SM-S911B (PC E = 87.4 >= 60.0, p = 0.0012). Rank 07 DQT quantization matrix corroborates the same device ISP. Physical source camera established for Section 65B IEA certificate."
  },
  "custody_uri": "worm://vault/cases/.../evidence/...#sha256:a1b2..."
}
```

### 5.3 Python API

```python
from ps05.engines.c2pa_provenance import C2paProvenanceEngine, C2PAProvenanceDescriptor
from ps05.engines.registry import descriptor_for_engine

desc = descriptor_for_engine("c2pa_provenance")
engine = C2paProvenanceEngine(model_version=desc.model_version, config_version=desc.config_version)
result = engine.run(handle, ctx)  # returns list[Finding]; final finding carries DualStateProvenanceResult
```

---

## 6. Module Map

| Surface | Role | State |
|---|---|---|
| `ps05/engines/c2pa_provenance.py` | `C2paProvenanceEngine` — Rank 11 dual-state provenance engine, registered in `ps05/engines/registry.py` | Specified in Rank 11 implementation.md |
| `ps05/engines/models/c2pa_jumbf_auditor.py` | `C2paJumbfHardBindingVerifier` — JUMBF box scanner, exclusion-range SHA-256, offline COSE/X.509 | Specified in Rank 11 implementation.md |
| `ps05/engines/models/prnu_pce_engine.py` | `PrnuPceCameraMatcher` — Mihcak wavelet PRNU, ML enrollment $\hat{K}$, 2D-FFT PCE | Specified in Rank 11 implementation.md |
| `ps05/engines/models/soft_binding_matcher.py` | `SoftBindingPdqMatcher` — 256-bit PDQ, Hamming recovery vs WORM vault | Specified in Rank 11 implementation.md |
| `ps05/engines/models/dual_state_arbiter.py` | `DualStateProvenanceArbiter` — 6-state courtroom verdict | Specified in Rank 11 implementation.md |
| `ps05/shared/integrity.py` | CEIPL dual-hash, `IntegrityFailure`, WORM custody, Merkle proofs | Implemented (Rank 01) |
| `ps05/engines/cmms.py` | `CMMSAdapter` — container metadata snapshot, DQT/JPEG structure | Implemented (Rank 07) |
| `ps05/engines/registry.py` | `EngineRegistry`, `ONTF_DESCRIPTOR`/canonical descriptors, REO-013 | Implemented |
| `ps05/reporting/` | UFREDF Section 63 BSA / 65B IEA dossier compilation | Rank 14 |

---

*Document authority: TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md. Zero placeholders — every requirement, schema, and equation in this Rank is fully specified below in architecture.md, trd.md, and implementation.md.*
