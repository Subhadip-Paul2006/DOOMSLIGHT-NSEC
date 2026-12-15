# Rank 11 — TRD: CEIPL-C2PA Blind Provenance Recovery

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Rank:** 11 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Normative references:** Section 63 BSA (2023), Section 65B IEA, RFC 8785 (canonical JSON), RFC 9052 (COSE), RFC 3161 (TSA), ISO/IEC 19566-5 (JUMBF), NIST IR 8202 (PDQ perceptual hashing)

---

## 1. Formal Technical Requirements (REQ-R11-001 … REQ-R11-030)

### 1.1 Dual-state provenance & courtroom states

**REQ-R11-001.** Rank 11 shall classify every exhibit into exactly one of six mutually exclusive courtroom provenance states: `C2PA_CRYPTO_VERIFIED_CAPTURE`, `C2PA_CRYPTO_VERIFIED_AI_GENERATED`, `C2PA_MANIFEST_FORGED_OR_REPLAYED`, `C2PA_STRIPPED_RECOVERED_VIA_SOFT_BINDING`, `BLIND_PRNU_CAMERA_MATCHED`, `UNSIGNED_NO_REFERENCE_MATCH`.

**REQ-R11-002.** No machine state shall be emitted as `CONFIRMED`; Rank 11 reports observed facts and contradictions, and the BSA Part-B signature remains the human examiner's act (Rank 14 UFREDF).

**REQ-R11-003.** The absence of a C2PA manifest (stripped or never present) shall never, by itself, be cited as proof of malicious tampering; it routes to the blind-state path (Branches 2–3).

### 1.2 C2PA hard-binding audit (Branch 1)

**REQ-R11-004.** The engine shall detect C2PA JUMBF superboxes in JPEG (`APP11`, `0xFFEB`), PNG (`caBX`), WebP, and ISO-BMFF/MP4 (`uuid`, `d8fec3d6-1b0e-483c-9297-5828877ec481`) entirely offline, zero network egress.

**REQ-R11-005.** 100% detection of hard-binding hash mismatches on replayed or altered C2PA manifests: for file length $L$ and exclusion ranges $[a_j,b_j)$, the verifier shall compute $\text{SHA-256}([0,L) \setminus \bigcup_j [a_j,b_j))$ and compare to `c2pa.hash.data`; any mismatch fails `hard_binding_valid`.

**REQ-R11-006.** A single flipped pixel byte outside the JUMBF manifest box shall cause `hard_binding_valid == false` and route to `C2PA_MANIFEST_FORGED_OR_REPLAYED`.

**REQ-R11-007.** COSE_Sign1 (RFC 9052) signatures shall be verified against the signer certificate chain; `cose_signature_valid == true` only when the signature validates.

**REQ-R11-008.** X.509 trust-anchor verification shall use a SHA-256-pinned offline trust bundle loaded at engine boot; zero outbound network calls (no OCSP, no CRL) during verification.

**REQ-R11-009.** A trust-bundle SHA-256 mismatch at engine boot shall halt initialization (`INTEGRITY_FAILURE`, permanent).

**REQ-R11-010.** IPTC `digitalSourceType: trainedAlgorithmicMedia` present in a valid C2PA manifest shall set `ai_generated_declared == true` and route to `C2PA_CRYPTO_VERIFIED_AI_GENERATED`.

**REQ-R11-011.** Embedded RFC 3161 TSA countersignatures shall be parsed for `tsa_utc_timestamp`; TSA parsing failures shall not fail the whole audit (recorded as a data gap).

**REQ-R11-012.** Multiple conflicting C2PA boxes in one file shall yield `MANIFEST_AMBIGUOUS`; treated as untrusted (blind-state fallback).

**REQ-R11-013.** JUMBF/CBOR recursion bombs shall be rejected: nesting depth capped at 16, total JUMBF byte budget capped at 16 MiB, malformed boxes yield `MANIFEST_MALFORMED`.

### 1.3 Blind PRNU sensor recovery (Branch 2)

**REQ-R11-014.** The engine shall extract camera PRNU fingerprints via the Maximum Likelihood estimator $\hat{K} = \frac{\sum_{n=1}^{N} W^{(n)} I^{(n)}}{\sum_{n=1}^{N} (I^{(n)})^2}$ with $N \ge 20$ reference images per enrolled device.

**REQ-R11-015.** PRNU source-camera attribution recall shall be $\ge 95\%$ on uncompressed exhibits and $\ge 82\%$ on 1-hop WhatsApp HD at $\text{FAR} \le 10^{-4}$, using the $\text{PCE} \ge 60.0$ Neyman-Pearson threshold.

**REQ-R11-016.** The PCE statistic shall use exclusion neighborhood $\mathcal{N}_{\text{peak}}$ around the correlation peak and a circular 2D-FFT shift search to tolerate cropped/rotated exhibits.

**REQ-R11-017.** A multi-scale resize sweep ($0.5\times$ … $2.0\times$) shall be applied to tolerate WhatsApp/Instagram resizing.

**REQ-R11-018.** Dark, saturated, or heavily downscaled frames shall yield explicit abstention `PRNU_INSUFFICIENT_TEXTURE_OR_HEAVY_RESIZE`; no forced match.

**REQ-R11-019.** Enrolled camera fingerprints shall be stored only as WORM-hashed compact fingerprints (`fingerprint_sha256` over canonical JSON of $\hat{K}$); raw reference pixels are never newly persisted by Rank 11.

**REQ-R11-020.** PRNU fingerprint-copy attacks shall be defended via the triangle test and residual-energy anomaly; an attacker copying a victim camera's PRNU onto a fake image shall trigger `PRNU_SPOOF_SUSPECTED` abstention.

### 1.4 Soft-binding vault recovery (Branch 3)

**REQ-R11-021.** The engine shall compute 256-bit PDQ perceptual hashes (DCT-based) for images and TMK-style temporal frame hashes for video.

**REQ-R11-022.** PDQ similarity $S_{\text{PDQ}}(h_1,h_2) = 1 - \text{popcount}(h_1 \oplus h_2)/256 \ge 0.88$ against the local WORM vault dedup index shall recover the stripped manifest's signer and pixel/compression delta.

**REQ-R11-023.** Soft-binding lookup shall be purely local (WORM vault + Rank 17 dedup index); no cloud reverse-image search, no external perceptual-hash service.

### 1.5 Arbiter & legal alignment (Branch 4)

**REQ-R11-024.** The `DualStateProvenanceArbiter` shall deterministically resolve all six states from Branch 1–3 evidence plus Rank 01 `CompressionDegradationProfile` and Rank 07 `JpegStructureProfile`/`AtomTreeFingerprint`.

**REQ-R11-025.** Every finding shall carry the CEIPL provenance record: `evidence_id`, `input_artifact_hash` (SHA-256 + SHA3-512 pre-decode), `model_version`, `config_version`, `analysis_run_id`, `custody_uri`.

**REQ-R11-026.** Verified C2PA TSA capture timestamps shall be handed to Rank 09 CSTV as clock anchors; PRNU residuals shall be shared with Rank 03 `AIF` with zero redundant computation.

**REQ-R11-027.** The final `DualStateProvenanceResult` shall be the Rank 11 → Rank 14 (UFREDF) contract for the BSA Section 63 Part-B dossier.

### 1.6 Operational invariants (air-gap, immutability, REO-013/014)

**REQ-R11-028.** Zero network egress, zero socket calls, zero subprocess/external binary execution; all parsing in-process, bounded memory.

**REQ-R11-029.** Original exhibit immutability (AGENTS.md Invariant 4): Rank 11 never modifies, transcodes, or overwrites original exhibits; all work on derived, digest-verified artifacts.

**REQ-R11-030.** One owner per raw-execution responsibility (REO-013): `c2pa_provenance` engine (`engine_id="c2pa_provenance"`) is the sole raw-executor for C2PA/blind-provenance analysis; independent re-opened readers per consumer (REO-014) via `get_read_surface`.

---

## 2. Complete Mathematical Formulations

### 2.1 Maximum-Likelihood Camera PRNU Fingerprint Estimator

Given $N$ reference images $I^{(n)}$ from the same camera and wavelet denoiser $F$:

$$W^{(n)} = I^{(n)} - F(I^{(n)})$$

$$\hat{K} = \frac{\sum_{n=1}^{N} W^{(n)} \odot I^{(n)}}{\sum_{n=1}^{N} (I^{(n)})^2}$$

where $\odot$ is element-wise multiplication and the division is element-wise. Post-estimation: row/column zero-meaning, then Wiener-DFT suppression of JPEG $8\times8$ block grids and $2\times2$ CFA demosaicing periodicities (non-unique artifacts, NUA). Fingerprint sealed: $\text{fingerprint\_sha256} = \text{SHA-256}(\text{canonical\_JSON}(\hat{K}))$.

### 2.2 2D-FFT Cross-Correlation & Peak-to-Correlation Energy (PCE)

For test image $I_{\text{test}}$ with residual $W_{\text{test}}$ and enrolled fingerprint $\hat{K}$:

$$C(s_1,s_2) = \mathcal{F}^{-1}\Bigl(\mathcal{F}(W_{\text{test}}) \odot \mathcal{F}^{*}(I_{\text{test}} \odot \hat{K})\Bigr)$$

$$\text{PCE} = \frac{\operatorname{sgn}(C_{\text{peak}}) \cdot C_{\text{peak}}^{2}}{\frac{1}{|\mathcal{N}^{c}|} \sum_{(u,v) \notin \mathcal{N}_{\text{peak}}} C(u,v)^{2}}$$

where $\mathcal{N}_{\text{peak}}$ is the exclusion neighborhood around the peak $(s_1^*, s_2^*) = \operatorname{argmax} C$ and $\mathcal{N}^{c}$ its complement. Decision: $\text{PCE} \ge 60.0 \Rightarrow \text{MATCH}$. p-value derived from the null distribution of PCE under camera-mismatch (empirical, per sensor class, stored with the registry).

### 2.3 C2PA Hard-Binding Exclusion-Range Digest Verification

For file bytes $B[0,L)$ and JUMBF manifest exclusion ranges $\{[a_j, b_j)\}_{j=1}^{n}$:

$$\text{digest} = \text{SHA-256}\Bigl(\text{concat}_{i \in [0,L) \setminus \bigcup_j [a_j,b_j)} B[i]\Bigr)$$

Valid iff $\text{digest} == \text{decode\_hex}(\text{c2pa.hash.data})$. Computed via bounded 1 MiB streaming reads (never whole-file in RAM).

### 2.4 Soft-Binding PDQ Normalized Hamming Similarity

$$S_{\text{PDQ}}(h_1,h_2) = 1 - \frac{\text{popcount}(h_1 \oplus h_2)}{256}$$

Recovery threshold: $S_{\text{PDQ}} \ge 0.88$ (equivalently Hamming distance $\le 31$ of 256 bits).

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models live in `ps05/engines/models/` as frozen Pydantic v2 `BaseModel` subclasses with `model_config = ConfigDict(frozen=True)`, following TRD § 3 field-type conventions (`str`, `int`, `float`, `bool`, `list`, `dict`, `tuple`, `Optional`; digests as hex strings).

### 3.1 `C2paManifestAuditReport`

```python
class C2paManifestAuditReport(BaseModel):
    model_config = ConfigDict(frozen=True)
    manifest_present: bool
    container: str                      # "jpeg" | "png" | "webp" | "mp4" | None
    jumbf_box_offset: int | None
    jumbf_box_size: int | None
    hard_binding_valid: bool | None
    hard_binding_digest_computed: str | None   # hex sha256
    hard_binding_digest_declared: str | None   # from c2pa.hash.data
    cose_signature_valid: bool | None
    trust_anchor_matched: bool | None
    signer_org: str | None
    signer_cert_subject: str | None
    trust_bundle_sha256: str
    ai_generated_declared: bool | None
    trained_algorithmic_media: bool | None
    tsa_utc_timestamp: str | None       # ISO-8601 from RFC 3161 token
    tsa_present: bool
    actions_chain: list[dict]           # c2pa.actions entries
    assertions: dict                    # c2pa.assertions raw
    replay_attack_flag: bool
    manifest_ambiguous: bool
    manifest_malformed: bool
    error_code: str | None              # "MANIFEST_MALFORMED" | "MANIFEST_AMBIGUOUS" | "TRUST_BUNDLE_MISMATCH" | None
```

### 3.2 `PrnuCameraFingerprintRecord`

```python
class PrnuCameraFingerprintRecord(BaseModel):
    model_config = ConfigDict(frozen=True)
    camera_profile_id: str
    device_make: str
    device_model: str
    reference_image_count: int = Field(ge=20)
    resolution_hw: tuple[int, int]
    fingerprint_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    fingerprint_canonical_json_sha256: str
    worm_storage_uri: str
    enrolled_at_utc: str
    enrolling_examiner: str
    nua_suppressed: bool = True         # zero-mean + Wiener-DFT applied
```

### 3.3 `PrnuPceMatchResult`

```python
class PrnuPceMatchResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    camera_profile_id: str
    pce_score: float = Field(ge=0.0)
    peak_shift_xy: tuple[int, int]
    scale_factor: float = Field(gt=0.0)
    p_value: float | None
    match_verdict: str                  # "MATCH" | "REJECT" | "ABSTAIN"
    abstain_reason: str | None          # "PRNU_INSUFFICIENT_TEXTURE_OR_HEAVY_RESIZE" | "PRNU_SPOOF_SUSPECTED" | None
    pce_threshold: float = 60.0
    resize_scales_tested: list[float]
    dqt_corroboration: bool | None      # Rank 07 DQT match consistency
```

### 3.4 `SoftBindingRecoveryMatch`

```python
class SoftBindingRecoveryMatch(BaseModel):
    model_config = ConfigDict(frozen=True)
    recovered_exhibit_id: str | None
    pdq_hamming_distance: float | None  # 0.0 .. 1.0
    pdq_similarity: float | None        # 1 - hamming
    recovered_c2pa_signer: str | None
    recovered_c2pa_signer_org: str | None
    pixel_delta_summary: dict | None    # {mean_abs_delta, ssim, qf_delta}
    vault_index_id: str
    pdq_tau: float = 0.88
    match_verdict: str                  # "RECOVERED" | "NO_MATCH"
```

### 3.5 `DualStateProvenanceResult`

```python
class DualStateProvenanceResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    evidence_id: str
    state: str                          # one of the six REQ-R11-001 states
    confidence: str                     # "high" | "medium" | "low" | "abstained"
    branch1: C2paManifestAuditReport | None
    branch2: PrnuPceMatchResult | None
    branch3: SoftBindingRecoveryMatch | None
    compression_degradation_profile: dict | None   # Rank 01, pass-through
    jpeg_structure_profile: dict | None            # Rank 07, pass-through
    dqt_corroboration: bool | None
    bsa_attribution_narrative: str
    section_63_bsa_applicable: bool = True
    section_65b_iea_certificate_ready: bool = False   # set by examiner, not engine
    custody_uri: str
    analysis_run_id: str
    model_version: str
    config_version: str
    input_artifact_hash: str            # "sha256:..." pre-decode dual hash reference
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

New tables (migration `0003_rank11_c2pa_blind_provenance`), linked to `evidence_custody_ledger` (Rank 01) and `cmms_provenance_runs` (Rank 07):

```python
class C2paAuditRun(Base):
    __tablename__ = "c2pa_audit_runs"
    id: UUID = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    evidence_id: UUID = Column(UUID(as_uuid=True), ForeignKey("evidence_custody_ledger.id"), nullable=False, index=True)
    analysis_run_id: str = Column(String, nullable=False, index=True)
    model_version: str = Column(String, nullable=False)
    config_version: str = Column(String, nullable=False)
    input_artifact_hash: str = Column(String(130), nullable=False)  # "sha256:..." + "sha3-512:..."
    manifest_present: bool = Column(Boolean, nullable=False)
    hard_binding_valid: bool = Column(Boolean, nullable=True)
    cose_signature_valid: bool = Column(Boolean, nullable=True)
    trust_anchor_matched: bool = Column(Boolean, nullable=True)
    signer_org: str = Column(String, nullable=True)
    ai_generated_declared: bool = Column(Boolean, nullable=True)
    tsa_utc_timestamp: str = Column(String, nullable=True)
    replay_attack_flag: bool = Column(Boolean, nullable=False, server_default=text("false"))
    state: str = Column(String(64), nullable=False, index=True)
    report_json: str = Column(Text, nullable=False)  # RFC 8785 canonical JSON of C2paManifestAuditReport
    created_at_utc: DateTime = Column(DateTime(timezone=True), server_default=text("now()"))


class PrnuCameraProfile(Base):
    __tablename__ = "prnu_camera_profiles"
    camera_profile_id: str = Column(String, primary_key=True)
    device_make: str = Column(String, nullable=False)
    device_model: str = Column(String, nullable=False)
    reference_image_count: int = Column(Integer, nullable=False)
    resolution_hw: str = Column(String, nullable=False)  # "WxH"
    fingerprint_sha256: str = Column(String(64), nullable=False, unique=True, index=True)
    worm_storage_uri: str = Column(String, nullable=False)
    enrolled_at_utc: DateTime = Column(DateTime(timezone=True), server_default=text("now()"))
    enrolling_examiner: str = Column(String, nullable=False)


class PrnuPceMatch(Base):
    __tablename__ = "prnu_pce_matches"
    id: UUID = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    evidence_id: UUID = Column(UUID(as_uuid=True), ForeignKey("evidence_custody_ledger.id"), nullable=False, index=True)
    camera_profile_id: str = Column(String, ForeignKey("prnu_camera_profiles.camera_profile_id"), nullable=False, index=True)
    pce_score: Float = Column(Float, nullable=False)
    peak_shift_xy: str = Column(String, nullable=False)  # "dx,dy"
    scale_factor: Float = Column(Float, nullable=False)
    p_value: Float = Column(Float, nullable=True)
    match_verdict: str = Column(String(16), nullable=False)
    abstain_reason: str = Column(String, nullable=True)
    dqt_corroboration: bool = Column(Boolean, nullable=True)
    analysis_run_id: str = Column(String, nullable=False, index=True)
    created_at_utc: DateTime = Column(DateTime(timezone=True), server_default=text("now()"))


class SoftBindingRecovery(Base):
    __tablename__ = "soft_binding_recoveries"
    id: UUID = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    evidence_id: UUID = Column(UUID(as_uuid=True), ForeignKey("evidence_custody_ledger.id"), nullable=False, index=True)
    recovered_exhibit_id: UUID = Column(UUID(as_uuid=True), ForeignKey("evidence_custody_ledger.id"), nullable=True, index=True)
    pdq_hamming_distance: Float = Column(Float, nullable=True)
    pdq_similarity: Float = Column(Float, nullable=True)
    recovered_c2pa_signer: str = Column(String, nullable=True)
    match_verdict: str = Column(String(16), nullable=False)
    vault_index_id: str = Column(String, nullable=False)
    analysis_run_id: str = Column(String, nullable=False, index=True)
    created_at_utc: DateTime = Column(DateTime(timezone=True), server_default=text("now()"))
```

Alembic migration `0003_rank11_c2pa_blind_provenance.py` creates the four tables with the foreign keys above and indexes on `(evidence_id, analysis_run_id)` for each; downgrade drops them in reverse order. No existing table is altered (additive-only migration, safe for air-gap replay).

---

## 5. Security & Anti-Spoofing Hardening

**Manifest-replay / transplanted-box defense (Branch 1).** The hard-binding exclusion-range digest (REQ-R11-005/006) guarantees that copying a valid JUMBF box onto altered pixels fails verification, since the pixel bytes outside the manifest box no longer hash to `c2pa.hash.data`. Multiple conflicting boxes → `MANIFEST_AMBIGUOUS` → untrusted.

**JUMBF/CBOR recursion bombs (Branch 1).** Nesting depth capped at 16, total JUMBF byte budget 16 MiB, box size bounds enforced, cyclic box references rejected → `MANIFEST_MALFORMED`, never a denial-of-service vector.

**Expired-certificate replay (Branch 1).** Signer certificate validity windows are checked against the local clock at analysis time; expired / not-yet-valid certificates route to `UNTRUSTED_ROOT` / `SIGNATURE_INVALID`, never to a verified state. No online revocation (air-gap); trust is pinned at boot via SHA-256 bundle digest (REQ-R11-008/009).

**PRNU fingerprint-copy attack (Branch 2).** An attacker who copies a victim camera's PRNU $\hat{K}_{\text{victim}}$ onto a forged image produces a residual with anomalous structure: the triangle test (comparing $W_{\text{test}}$ against both $\hat{K}_{\text{victim}}$ and an independent camera fingerprint) and residual-energy anomaly detection flag `PRNU_SPOOF_SUSPECTED`, causing abstention rather than a false MATCH.

**Soft-binding collision resistance (Branch 3).** PDQ Hamming threshold 0.88 is set well above accidental collision rates on the lab corpus; a PDQ match recovers provenance claims but does not by itself set any verified state — Branch 4 requires the recovered signer to be consistent with other evidence, and the recovery is always labelled `C2PA_STRIPPED_RECOVERED_VIA_SOFT_BINDING` (a recovery, not a cryptographic verification).

**Abstention over fabrication (all branches).** `PRNU_INSUFFICIENT_TEXTURE_OR_HEAVY_RESIZE`, `MANIFEST_MALFORMED`, `MANIFEST_AMBIGUOUS`, and missing-trust-anchor outcomes are recorded as data gaps or untrusted states; Rank 11 never fabricates a provenance verdict. `UNSIGNED_NO_REFERENCE_MATCH` is a legitimate, reported outcome that delegates to Ranks 02–07.

---

## 6. Conformance Summary

| Requirement group | Coverage |
|---|---|
| Six courtroom states (REQ-R11-001/002/003) | Branch 4 `DualStateProvenanceArbiter` |
| C2PA hard-binding 100% mismatch detection (REQ-R11-004…013) | Branch 1 `C2paManifestAuditor` |
| PRNU recall $\ge 95\%$ / $\ge 82\%$, FAR $\le 10^{-4}$ (REQ-R11-014…020) | Branch 2 `PrnuBlindRecoveryEngine` |
| PDQ $\ge 0.88$ local vault recovery (REQ-R11-021…023) | Branch 3 `SoftBindingVaultMatcher` |
| Arbiter determinism + CEIPL record (REQ-R11-024…027) | Branch 4 + all findings |
| Air-gap / immutability / REO-013/014 (REQ-R11-028…030) | Engine contract + `ps05/shared/integrity.py` |

*End of trd.md. The Pydantic v2 schemas above are normative and implemented verbatim in implementation.md § 2.*
