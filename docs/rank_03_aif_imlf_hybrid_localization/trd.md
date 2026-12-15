# Rank 03 Technical Requirements & Invariants

**Controlling authority**: `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`. `AGENTS.md` fixes the VISTA ownership boundary: five canonical engines, no sixth, one shared VRE decoder, conditional CCTV profile activation, multi-signal CCTV corroboration, original exhibit immutability, cryptographic lineage, and integrity-mismatch halting.

---

## 1. Formal Technical Requirements & Invariants (REQ-R03-001 through REQ-R03-030)

| ID | Acceptance criterion |
|----|----------------------|
| REQ-R03-001 | CEIPL raw dual-hash (SHA-256 + SHA3-512) verification precedes any localization dispatch; mismatch dispatch count is zero. |
| REQ-R03-002 | Every localization input retains original SHA-256 and derivative SHA-256; unbound inputs fail admission. |
| REQ-R03-003 | Rank 03 consumes Rank 02 `DualStreamFeatureMaps` and `ForensicGnnSubgraphAttribution` with zero recomputation of the Rank 02 encoder; no duplicate encoder weights are loaded. |
| REQ-R03-004 | `CdvfDualEngineVerdict` states `VERIFIED_MANIPULATED_OR_SYNTHETIC` and `CHIMERA_PARTIAL_SPLICE_CONFLICT` trigger full pixel-level mask localization; `VERIFIED_AUTHENTIC` triggers verification-only heatmap; `ABSTAIN_OOD_OR_DEGRADED` flags outputs with an explicit low-SNR reliability watermark. |
| REQ-R03-005 | Classical signal maps (ADJPEG, CFA, PRNU, MS-ELA) are strictly deterministic: identical input bytes and identical Rank 01 profile produce identical maps, bit-for-bit. |
| REQ-R03-006 | Every classical map is normalized strictly into $[0, 1]$; out-of-range values fail validation. |
| REQ-R03-007 | Copy-Move source-target linkage requires RANSAC-verified homography with $\ge 10$ inliers and reprojection error $\le 2.0$ pixels; unverified pairs are not emitted. |
| REQ-R03-008 | Every `ManipulatedRegionReport` carries a taxonomy from $\{SPLICING, COPY_MOVE, DIFFUSION_INPAINTING, OBJECT_REMOVAL, FACE_SWAP_BLEND, TEXT_OVERLAY_FORGERY\}$. |
| REQ-R03-009 | Every `ManipulatedRegionReport` lists `supporting_signals` (subset of $\{ADJPEG, CFA, PRNU, MS-ELA\}$) and `gnn_node_ids` (subset of the attribution node IDs). |
| REQ-R03-010 | Hop-conditioned conformal pixel threshold $\tau_{\text{pix}}(G, \gamma_{\text{deg}})$ is computed from Rank 01 `CompressionDegradationProfile` observed transform count $G$ and degradation $\gamma_{\text{deg}}$. |
| REQ-R03-011 | Minimum connected-component area floor $A_{\min}(G)$ scales with hop count $G$; components below $A_{\min}(G)$ are removed. |
| REQ-R03-012 | On authentic 2-hop WhatsApp-compressed images, false-positive mask area $\le 0.5\%$ of total pixels. |
| REQ-R03-013 | On genuine localized splices, mask IoU $\ge 0.70$ against ground truth on clean and 2-hop datasets (CASIA v2, NIST16, Columbia, IMD2020, AutoSplice/Diffusion Inpainting). |
| REQ-R03-014 | Pixel-level localization F1 $\ge 0.80$ and MCC $\ge 0.75$ on held-out clean and 2-hop test sets. |
| REQ-R03-015 | Copy-Move source-to-target polygon recovery: IoU $\ge 0.80$ for both source and target polygons on synthetic clone benchmarks. |
| REQ-R03-016 | Homography matrix accuracy: Frobenius norm error $\le 0.05$ against ground truth on synthetic translation/rotation/scale clones. |
| REQ-R03-017 | Tile-seam invariance: identical input processed with different overlapping Hanning-window tile grids produces blended logits differing by $\le 10^{-4}$ max abs diff. |
| REQ-R03-018 | Every generated artifact (heatmap PNG, mask PNG, overlay PNG, RLE JSON, regions JSON) carries a SHA-256 hash recorded in `localization_artifact_hashes` linked to `evidence_custody_ledger`. |
| REQ-R03-019 | RLE encoding is lossless: decode(RLE(encode(mask))) == mask exactly, bit-for-bit. |
| REQ-R03-020 | Original exhibit bytes are strictly read-only; Rank 03 never transcodes, modifies, or overwrites the original exhibit (AGENTS.md invariant 4). |
| REQ-R03-021 | All derived artifacts store parent SHA-256 (exhibit digest) and derivative SHA-256; missing parent blocks publication (REQ-R01-009). |
| REQ-R03-022 | `ABSTAIN_OOD_OR_DEGRADED` outputs are never presented as confirmed manipulation; they carry a low-SNR reliability watermark and require examiner review. |
| REQ-R03-023 | No diagnostic label or localization mask is a judicial verdict; examiner disposition (`CONFIRMED`, `REJECTED`, `INCONCLUSIVE`, `NOT_REVIEWED`) is recorded in UFREDF. |
| REQ-R03-024 | Localization outputs embed into BSA Section 63 Part B dossier via UFREDF with examiner signature; machine output cannot sign Part B for the expert. |
| REQ-R03-025 | Legacy IEA 65B output requires a documented Section 170 savings determination; otherwise legal basis is BSA 63 (REQ-R01-027). |
| REQ-R03-026 | Latency: p95 < 180 ms per 1080p frame and < 450 ms per 12MP photo on declared hardware (ONNX FP16, GPU); CPU fallback p95 < 1.2 s per 1080p frame. |
| REQ-R03-027 | Memory: tiled inference with tile size 1024 and overlap 128; peak GPU tensor allocation bounded for 48MP exhibits. |
| REQ-R03-028 | Determinism: fixed checkpoint, seed, device, and deterministic kernels reproduce outputs within declared tolerance (mirrors REQ-R02-026). |
| REQ-R03-029 | Anti-forensic robustness: heavy Gaussian blur, social-media downscaling, and adversarial mask suppression are evaluated; degraded-scope outputs are flagged with reliability watermark, not silently passed. |
| REQ-R03-030 | Courtroom cross-examination defense: every heatmap, mask, and region report is explainable as classical signal breakdown + GNN node attribution, with SHA-256 hash chains and calibration-set provenance available for expert testimony under Section 63 BSA. |

Release-gated rows (not completion claims): REQ-R03-012 through REQ-R03-016 require labelled corpora with cryptographic manifests; REQ-R03-026 requires a fixed retained benchmark corpus with named hardware/driver/runtime.

---

## 2. Complete Mathematical Formulations

### 2.1 Aligned & Non-Aligned Double JPEG (ADJPEG / NADJPEG) Block Likelihood Ratio

Let $I$ be the grayscale exhibit raster, partitioned into $8\times8$ blocks $B_{i,j}$ aligned to the primary grid offset $(g_x, g_y)$ from Rank 01's `CompressionDegradationProfile` quantization table $Q \in \mathbb{R}^{8\times8}$.

The orthonormal DCT-II of block $B$ is:
$$C[u,v] = a[u]a[v] \sum_{i=0}^{7}\sum_{j=0}^{7} B[i,j] \cos\left(\frac{\pi(2i+1)u}{16}\right) \cos\left(\frac{\pi(2j+1)v}{16}\right)$$
with $a[0] = 1/\sqrt{8}$ and $a[k>0] = \sqrt{2/8}$.

Quantized coefficients: $\hat{C}[u,v] = \text{round}(C[u,v] / Q[u,v])$.

For each AC coefficient position $(u,v) \neq (0,0)$, build the histogram $H_{u,v}(k) = \#\{B : \hat{C}_B[u,v] = k\}$ over all blocks. The aligned double-JPEG likelihood for block $B$ is:
$$\text{ADJPEG}(B) = \max_{(u,v)\neq(0,0)} \frac{\max_k H_{u,v}(k) - \min_k H_{u,v}(k)}{\text{mean}_k H_{u,v}(k) + \epsilon}$$

For NADJPEG, evaluate all 64 possible $8\times8$ grid offsets $(\delta_x, \delta_y) \in \{0,\dots,7\}^2$ and report:
$$\text{NADJPEG}(x,y) = \max_{(\delta_x,\delta_y)} \text{ADJPEG}_{\delta_x,\delta_y}(B_{x,y})$$

The final ADJPEG/NADJPEG map is normalized to $[0,1]$ by percentile clipping at [1, 99] and min-max scaling.

### 2.2 Local CFA Demosaicing Periodicity & PRNU Noise-Floor Drop

**CFA periodicity**: For Bayer parity class $c \in \{R, G_1, G_2, B\}$, the second-difference response at pixel $(x,y)$ is:
$$D^2_c[x,y] = I[x+2,y] - 2I[x,y] + I[x-2,y] \quad \text{(horizontal)} \quad \text{or} \quad I[x,y+2] - 2I[x,y] + I[x,y-2] \quad \text{(vertical)}$$

The local variance ratio over a $5\times5$ window $\Omega_{x,y}$:
$$\text{CFA}(x,y) = \frac{\operatorname{var}_{(i,j)\in\Omega_{x,y}} D^2[i,j]}{\operatorname{var}_{\text{global}}(D^2) + \epsilon}$$

**PRNU noise-drop**: Noise residual $W = I - \mathcal{D}(I)$ where $\mathcal{D}$ is wavelet denoising. Rank 02 background anchor residuals $A$ are computed from diffuse background regions. The normalized cross-correlation over block $\mathcal{B}_{x,y}$:
$$\text{NCC}(x,y) = \frac{\sum_{(i,j)\in\mathcal{B}_{x,y}} (W[i,j] - \bar{W})(A[i,j] - \bar{A})}{\sqrt{\sum (W[i,j] - \bar{W})^2 \sum (A[i,j] - \bar{A})^2} + \epsilon}$$

The PRNU noise-drop score:
$$\text{PRNU}(x,y) = 1 - \text{NCC}(x,y)$$
regions where local noise decorrelates from the global background anchor (pasted regions) score near 1.

### 2.3 Dense Self-Similarity Copy-Move Correlation & RANSAC Homography Verification

Patch descriptors $d_p \in \mathbb{R}^d$ at all patch locations $p$. Cosine similarity matrix:
$$C(p, q) = \frac{d_p \cdot d_q}{\|d_p\|_2 \|d_q\|_2 + \epsilon}$$

Spatial exclusion mask: pairs with $\|p - q\|_2 \le r_{\min}$ (trivial self-matches, $r_{\min} = 16$ px) or overlapping patches are masked to $-\infty$.

Top candidate pairs sorted by $C(p,q)$. For each pair, collect source centers $\{c^s_k\}$ and target centers $\{c^t_k\}$. Fit homography $H_{s \to t}$ via RANSAC:

1. Sample 4 point pairs, compute homography via DLT.
2. Reprojection error for inlier $k$: $e_k = \|c^t_k - H_{s \to t} c^s_k\|_2$.
3. Inlier count: $\#\{k : e_k \le \tau_{\text{reproj}}\}$, $\tau_{\text{reproj}} = 2.0$ pixels.
4. Require $\ge 10$ inliers; accept the homography maximizing inlier count.

Homography refinement via least squares on all inliers.

### 2.4 GNN-Prior Spatial Attention Injection

Given Rank 02 `ForensicGnnSubgraphAttribution`:
- $N$ nodes with true/false logits $s^{\text{true}}_i, s^{\text{false}}_i$
- ROI boxes $b_i = (x^i_{\min}, y^i_{\min}, x^i_{\max}, y^i_{\max})$ in original coordinates
- Directed edges $j \to i$ with physical dissonance $D_{ij} = 1 - \cos(z_i, z_j)$

**Node anomaly prior field**:
$$\Phi_{\text{node}}(x,y) = \frac{\sum_{i: (x,y)\in b_i} \sigma(s^{\text{false}}_i) / \operatorname{area}(b_i)}{\sum_{i: (x,y)\in b_i} 1 / \operatorname{area}(b_i) + \epsilon}$$

**Edge-rupture prior field**: rasterize line segments between ROI centers $c_j \to c_i$ with intensity $D_{ij}$:
$$\Phi_{\text{edge}}(x,y) = \max_{(j,i): (x,y)\in\overline{c_jc_i}} D_{ij}$$

**True/False score fields**:
$$\Phi_{\text{true}}(x,y) = \frac{\sum_{i: (x,y)\in b_i} \sigma(s^{\text{true}}_i) / \operatorname{area}(b_i)}{\sum_{i: (x,y)\in b_i} 1 / \operatorname{area}(b_i) + \epsilon}$$
$$\Phi_{\text{false}}(x,y) = \frac{\sum_{i: (x,y)\in b_i} \sigma(s^{\text{false}}_i) / \operatorname{area}(b_i)}{\sum_{i: (x,y)\in b_i} 1 / \operatorname{area}(b_i) + \epsilon}$$

Concatenated prior: $\Phi_{\text{GNN}}(x,y) = [\Phi_{\text{node}}, \Phi_{\text{edge}}, \Phi_{\text{true}}, \Phi_{\text{false}}] \in \mathbb{R}^{4\times H\times W}$.

At pyramid scale $i$, cross-attention between feature tokens $T_i$ and prior tokens $K_i$:
$$\text{CrossAttn}_i = \operatorname{softmax}\left(\frac{(T_i W^Q)(K_i W^K)^T}{\sqrt{d}}\right) (K_i W^V)$$

### 2.5 Composite Boundary-Aware Segmentation Loss

$$\mathcal{L}_{\text{loc}} = \lambda_{\text{bce}}\mathcal{L}_{\text{FocalBCE}} + \lambda_{\text{dice}}\mathcal{L}_{\text{Dice}} + \lambda_{\text{lovasz}}\mathcal{L}_{\text{Lovasz}} + \lambda_{\text{bnd}}\mathcal{L}_{\text{BoundaryEdge}} + \lambda_{\text{cm}}\mathcal{L}_{\text{CopyMovePair}}$$

- $\mathcal{L}_{\text{FocalBCE}} = -\alpha (1-p)^\gamma \log(p) - (1-\alpha) p^\gamma \log(1-p)$ with $\alpha=0.25, \gamma=2.0$.
- $\mathcal{L}_{\text{Dice}} = 1 - \frac{2\sum p g + \epsilon}{\sum p + \sum g + \epsilon}$.
- $\mathcal{L}_{\text{Lovasz}}$: Lovász-Softmax surrogate for IoU, computed per image over the sorted error terms.
- $\mathcal{L}_{\text{BoundaryEdge}}$: BCE between predicted 2px boundary contour logits and morphological-gradient ground-truth boundary masks, weighted at boundary pixels.
- $\mathcal{L}_{\text{CopyMovePair}}$: contrastive loss pulling source/target polygon embeddings together and pushing non-pairs apart, weighted by homography inlier count.

Default weights: $\lambda_{\text{bce}}=1.0, \lambda_{\text{dice}}=1.0, \lambda_{\text{lovasz}}=1.0, \lambda_{\text{bnd}}=0.5, \lambda_{\text{cm}}=0.5$.

### 2.6 Hop-Conditioned Conformal Pixel Thresholding

From Rank 01 `CompressionDegradationProfile`: observed transform count $G$ (lower bound on hop count) and degradation measure $\gamma_{\text{deg}}$ derived from quantization table mismatch and global noise floor $\Delta_{\text{global}}$.

**Pixel threshold**:
$$\tau_{\text{pix}}(G, \gamma_{\text{deg}}) = \tau_0 + \alpha \cdot G + \beta \cdot \gamma_{\text{deg}}, \quad \tau_0 = 0.5, \alpha = 0.1, \beta = 0.2$$
clamped to $[0.1, 0.9]$.

**Minimum component area floor**:
$$A_{\min}(G) = A_0 \cdot (1 + \gamma \cdot G), \quad A_0 = 64 \text{ pixels}, \gamma = 0.5$$

Connected components with area $< A_{\min}(G)$ are removed as compression speckle. For $G=0$ (no observed transforms), $\tau_{\text{pix}} = 0.5$ and $A_{\min} = 64$. For $G=2$ (2-hop WhatsApp), $\tau_{\text{pix}} \approx 0.7 + 0.2\gamma_{\text{deg}}$ and $A_{\min} = 128$, strongly suppressing scattered compression artifacts while preserving genuine localized edits.

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

### ClassicalSignalMapSummary

```python
class ClassicalSignalMapSummary(BaseModel):
    schema_version: Literal["1.0"]
    evidence_sha256: str  # 64 lowercase hex
    adjpeg_score: float   # mean ADJPEG map value, [0,1]
    cfa_score: float      # mean CFA map value, [0,1]
    prnu_drop_score: float  # mean PRNU drop map value, [0,1]
    ms_ela_score: float   # mean MS-ELA map value, [0,1]
    map_sha256: dict[str, str]  # per-map SHA-256 of stored PNG artifacts
```

### CopyMoveCorrespondences

```python
class CopyMoveCorrespondences(BaseModel):
    schema_version: Literal["1.0"]
    evidence_sha256: str
    source_polygon: list[list[float]]  # [[x, y], ...] original coordinates
    target_polygon: list[list[float]]
    homography_matrix: list[list[float]]  # 3x3
    inlier_count: int  # >= 10 required
    reprojection_error_px: float  # <= 2.0 required
    confidence: float  # [0,1]
    similarity_score: float  # cosine similarity of matched patches
```

### ManipulatedRegionReport

```python
class ManipulatedRegionReport(BaseModel):
    schema_version: Literal["1.0"]
    region_id: str  # e.g. "reg_001"
    taxonomy: Literal["SPLICING", "COPY_MOVE", "DIFFUSION_INPAINTING", "OBJECT_REMOVAL", "FACE_SWAP_BLEND", "TEXT_OVERLAY_FORGERY"]
    bbox: list[int]  # [xmin, ymin, xmax, ymax] original coordinates
    polygon: list[list[float]]  # [[x, y], ...] ring, original coordinates
    pixel_area_ratio: float  # region pixels / total pixels, [0,1]
    mean_confidence: float  # mean refined logit within region, [0,1]
    supporting_signals: list[Literal["ADJPEG", "CFA", "PRNU", "MS-ELA"]]
    gnn_node_ids: list[str]  # subset of ForensicGnnSubgraphAttribution node_ids
    copy_move_pair_id: str | None  # links to CopyMoveCorrespondences if taxonomy == COPY_MOVE
```

### ImlfLocalizationResult

```python
class ImlfLocalizationResult(BaseModel):
    schema_version: Literal["1.0"]
    localization_run_id: str  # UUID
    case_id: str  # UUID
    evidence_id: str  # UUID
    original_sha256: str  # 64 hex
    derivative_sha256: str  # 64 hex
    rank02_run_id: str  # UUID
    diagnostic_state: Literal["VERIFIED_AUTHENTIC", "VERIFIED_MANIPULATED_OR_SYNTHETIC", "CHIMERA_PARTIAL_SPLICE_CONFLICT", "ABSTAIN_OOD_OR_DEGRADED"]
    hop_count: int  # observed transform count G from Rank 01
    degradation_measure: float  # gamma_deg, [0,1]
    pixel_threshold: float  # tau_pix(G, gamma_deg), [0,1]
    min_component_area: int  # A_min(G)
    global_tampered_area_ratio: float  # [0,1]
    hop_conditioned_reliability: Literal["RELIABLE", "LOW_SNR", "UNRELIABLE"]
    heatmap_uri: str
    heatmap_sha256: str  # 64 hex
    mask_uri: str
    mask_sha256: str  # 64 hex
    mask_rle_uri: str
    mask_rle_sha256: str  # 64 hex
    overlay_uri: str
    overlay_sha256: str  # 64 hex
    regions_uri: str
    regions_sha256: str  # 64 hex
    regions: list[ManipulatedRegionReport]
    copy_move_pairs: list[CopyMoveCorrespondences]
    classical_signal_summary: ClassicalSignalMapSummary
    examiner_disposition: Literal["CONFIRMED", "REJECTED", "INCONCLUSIVE", "NOT_REVIEWED"] = "NOT_REVIEWED"
    created_at: datetime
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Migration `0003_rank03` adds the following tables alongside existing `case_investigations(case_id)`, `evidence_objects(id, case_id, sha256, sha3_512)`, `cdvf_dual_engine_runs`, and `evidence_custody_ledger`. All tables are append-only to the application role; a separate migration role owns DDL.

```sql
CREATE TABLE imlf_localization_runs (
    id uuid PRIMARY KEY,
    case_id uuid NOT NULL REFERENCES case_investigations(case_id),
    evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
    rank02_run_id uuid NOT NULL REFERENCES cdvf_dual_engine_runs(id),
    original_sha256 char(64) NOT NULL,
    derivative_sha256 char(64) NOT NULL,
    diagnostic_state varchar(64) NOT NULL,
    hop_count integer NOT NULL CHECK(hop_count >= 0),
    degradation_measure double precision NOT NULL CHECK(degradation_measure BETWEEN 0 AND 1),
    pixel_threshold double precision NOT NULL CHECK(pixel_threshold BETWEEN 0 AND 1),
    min_component_area integer NOT NULL CHECK(min_component_area > 0),
    global_tampered_area_ratio double precision NOT NULL CHECK(global_tampered_area_ratio BETWEEN 0 AND 1),
    hop_conditioned_reliability varchar(32) NOT NULL,
    heatmap_uri text NOT NULL,
    heatmap_sha256 char(64) NOT NULL,
    mask_uri text NOT NULL,
    mask_sha256 char(64) NOT NULL,
    mask_rle_uri text NOT NULL,
    mask_rle_sha256 char(64) NOT NULL,
    overlay_uri text NOT NULL,
    overlay_sha256 char(64) NOT NULL,
    regions_uri text NOT NULL,
    regions_sha256 char(64) NOT NULL,
    examiner_disposition varchar(32) NOT NULL DEFAULT 'NOT_REVIEWED',
    created_at timestamptz NOT NULL,
    payload_jcs_sha256 char(64) NOT NULL,
    UNIQUE(evidence_id, id)
);
CREATE INDEX ix_imlf_case_evidence ON imlf_localization_runs(case_id, evidence_id);
CREATE INDEX ix_imlf_rank02_run ON imlf_localization_runs(rank02_run_id);

CREATE TABLE manipulated_regions (
    id uuid PRIMARY KEY,
    localization_run_id uuid NOT NULL REFERENCES imlf_localization_runs(id),
    region_id varchar(64) NOT NULL,
    taxonomy varchar(64) NOT NULL CHECK(taxonomy IN ('SPLICING','COPY_MOVE','DIFFUSION_INPAINTING','OBJECT_REMOVAL','FACE_SWAP_BLEND','TEXT_OVERLAY_FORGERY')),
    bbox jsonb NOT NULL,
    polygon jsonb NOT NULL,
    pixel_area_ratio double precision NOT NULL CHECK(pixel_area_ratio BETWEEN 0 AND 1),
    mean_confidence double precision NOT NULL CHECK(mean_confidence BETWEEN 0 AND 1),
    supporting_signals jsonb NOT NULL,
    gnn_node_ids jsonb NOT NULL,
    copy_move_pair_id uuid,
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_manipulated_regions_run ON manipulated_regions(localization_run_id);

CREATE TABLE copy_move_pairs (
    id uuid PRIMARY KEY,
    localization_run_id uuid NOT NULL REFERENCES imlf_localization_runs(id),
    source_polygon jsonb NOT NULL,
    target_polygon jsonb NOT NULL,
    homography_matrix jsonb NOT NULL,
    inlier_count integer NOT NULL CHECK(inlier_count >= 10),
    reprojection_error_px double precision NOT NULL CHECK(reprojection_error_px <= 2.0),
    confidence double precision NOT NULL CHECK(confidence BETWEEN 0 AND 1),
    similarity_score double precision NOT NULL CHECK(similarity_score BETWEEN 0 AND 1),
    created_at timestamptz NOT NULL
);
CREATE INDEX ix_copy_move_pairs_run ON copy_move_pairs(localization_run_id);

CREATE TABLE localization_artifact_hashes (
    id uuid PRIMARY KEY,
    localization_run_id uuid NOT NULL REFERENCES imlf_localization_runs(id),
    artifact_kind varchar(32) NOT NULL CHECK(artifact_kind IN ('heatmap_png','mask_png','mask_rle_json','overlay_png','regions_json')),
    artifact_uri text NOT NULL,
    sha256 char(64) NOT NULL,
    parent_sha256 char(64) NOT NULL REFERENCES evidence_objects(sha256),
    derivative_sha256 char(64) NOT NULL,
    created_at timestamptz NOT NULL,
    UNIQUE(localization_run_id, artifact_kind)
);
CREATE INDEX ix_artifact_hashes_run ON localization_artifact_hashes(localization_run_id);
```

All `JSONB` records are mirrored by JCS byte digests; PostgreSQL JSONB serialization is not used for signing. Application roles have insert/select only; corrections create superseding runs. Case RLS derives from the parent evidence case and rejects mismatched case/evidence combinations. Alembic upgrade preserves existing evidence rows; downgrade refuses deleting retained forensic records without retention-policy authorization.

---

## 5. Anti-Forensic Laundering & Courtroom Cross-Examination Defense

### Handling heavy Gaussian blur and social-media downscaling

Heavy Gaussian blur destroys high-frequency DCT/CFA/PRNU signals, and downscaling aliases noise patterns. Rank 03 responds by:

1. **Raising the hop-conditioned threshold** $\tau_{\text{pix}}(G, \gamma_{\text{deg}})$ as degradation increases, reducing false positives from residual compression artifacts.
2. **Increasing $A_{\min}(G)$** so small spurious components from blur/scale are removed.
3. **Flagging `ABSTAIN_OOD_OR_DEGRADED`** when degradation exceeds the validated stratum; outputs carry a low-SNR reliability watermark and are not presented as confirmed manipulation.
4. **Relying on Branch 3 spectral features** (DWT phase, low-frequency DCT ruptures) which survive moderate blur better than high-frequency classical signals.

### Adversarial mask suppression

An adversary may attempt to suppress detection by blending tampered regions with surrounding pixels or applying Poisson blending. Rank 03 counters with:

1. **Boundary supervision**: the 2px contour head detects subtle illumination/seam discontinuities at blend boundaries.
2. **Multi-signal fusion**: no single classical map can be suppressed without affecting others; ADJPEG compression history, CFA demosaicing, and PRNU noise-floor are independent physical signals.
3. **GNN spatial priors**: node/edge anomaly scores from Rank 02 provide graph-level evidence independent of pixel-domain masking.
4. **Examiner override**: UFREDF records manual overrides with cryptographic signatures and legal justification.

### Courtroom cross-examination defense under Section 63 BSA

Every localization output is explainable deterministically:

1. **Classical signals**: ADJPEG/CFA/PRNU/MS-ELA maps are computed by published, deterministic algorithms with no learned weights; an independent expert can re-run them on the same exhibit bytes and verify identical results (REQ-R03-005).
2. **GNN attribution**: `ForensicGnnSubgraphAttribution` node IDs, true/false scores, and edge-rupture weights $D_{ij}$ are recorded per region; attention is treated as a computational diagnostic, not causal proof.
3. **Hash binding**: SHA-256 of every artifact is recorded in `localization_artifact_hashes` and chained to `evidence_custody_ledger`; any post-hoc alteration breaks the hash chain.
4. **No machine verdict**: diagnostic states and localization masks are examiner-facing evidence; Part B of the BSA Schedule is signed only by the human expert after reviewing the underlying signals and limitations.
5. **Limitations disclosed**: unknown hop counts, unsupported degradation strata, and OOD inputs yield abstention with explicit uncertainty — never fabricated precision.

The expert must explain the validated scope, uncertainty, and calibration stratum before signing the BSA Part B report; legacy IEA 65B applicability follows Rank 01's legal-regime review.