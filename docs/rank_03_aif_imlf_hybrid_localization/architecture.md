# Rank 03 — Hybrid Pixel Localization Architecture

**Controlling authority**: `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`. `AGENTS.md` fixes the VISTA ownership boundary: five canonical engines, no sixth, one shared VRE decoder, conditional CCTV profile, multi-signal corroboration.

---

## 1. End-to-End Hybrid Localization Architecture Diagrams

### Mermaid dataflow diagram

```mermaid
flowchart TB
    subgraph CEIPL["CEIPL WORM Vault (original exhibit)"]
        E[Original exhibit bytes<br/>SHA-256 + SHA3-512]
    end

    subgraph R01["Rank 01 — TransLineage-RE"]
        P[CompressionDegradationProfile<br/>hop count G, quantization tables,<br/>global noise floor Δ_global]
    end

    subgraph R02["Rank 02 — CDVF Hybrid GNN"]
        FM[DualStreamFeatureMaps<br/>spatial H/4,H/8,H/16,H/32<br/>frequency DCT/FFT/DWT<br/>fused map + SHA-256]
        GN[ForensicGnnSubgraphAttribution<br/>node true/false scores,<br/>edge-rupture D_ij,<br/>ROI boxes, canonical state]
    end

    subgraph B1["Branch 1 — AIF Classical Signal Bank"]
        ADJ[ADJPEG / NADJPEG<br/>8×8 block DCT posteriors]
        CF[A CFA Demosaicing<br/>2×2 Bayer variance]
        PN[PRNU / Noiseprint<br/>local noise-drop map]
        EL[MS-ELA + chromatic<br/>aberration shift map]
    end

    subgraph B2["Branch 2 — IMLF-CMFD<br/>Copy-Move Clone Correspondence"]
        SS[Dense self-similarity<br/>correlation volume]
        KM[Keypoint + PatchMatch<br/>+ RANSAC homography]
        SP[Source / target polygons<br/>homography matrix]
    end

    subgraph B3["Branch 3 — IMLF-SegFormer<br/>GNN-Guided Hierarchical Decoder"]
        GP[GnnPriorRasterizer<br/>P_node, P_edge,<br/>P_true, P_false]
        HD[HybridSegFormerDecoder<br/>multi-scale fusion head]
        BH[BoundarySupervisionHead<br/>2px contour logits]
    end

    subgraph B4["Branch 4 — MaskRefiner<br/>Boundary + Hop Threshold + Render"]
        RF[Edge-guided bilateral /<br/>Fast Dense-CRF refinement]
        HT[Hop-conditioned conformal<br/>threshold τ_pix(G, γ_deg)]
        CC[Connected-component<br/>extraction + polygonize]
        RL[COCO-RLE encoder +<br/>SHA-256 artifact hashing]
        OV[Courtroom overlay renderer<br/>color map + scale bar]
    end

    subgraph OUT["Court-bound Artifacts"]
        HM[Heatmap PNG + SHA-256<br/>float32 H×W calibrated]
        BM[Binary mask PNG + SHA-256<br/>uint8 H×W]
        RLE[Mask RLE JSON + SHA-256]
        RG[ManipulatedRegionReport[]<br/>per-region attribution]
        OVL[Court overlay PNG + SHA-256]
    end

    E --> P
    E --> FM
    E --> GN
    P --> HT
    FM --> GP
    FM --> HD
    GN --> GP
    B1 --> HD
    B2 --> HD
    GP --> HD
    HD --> BH
    B2 --> SP
    BH --> RF
    RF --> HT
    HT --> CC
    CC --> RL
    CC --> RG
    RL --> BM
    RL --> RLE
    HM --> OV
    OV --> OVL
    RL --> OUT
    CC --> OUT
    OV --> OUT
```

### ASCII tensor-dimension diagram

For an input exhibit raster of size $H \times W \times 3$ (RGB), tensors flow as follows:

```
Input exhibit raster:          [H, W, 3] uint8

Rank 02 DualStreamFeatureMaps (frozen, zero recomputation):
  spatial_map:                 [H/4, H/8, H/16, H/32] → [C_s, h_i, w_i] float32
  frequency_map:               [H/4, H/8, H/16, H/32] → [C_f, h_i, w_i] float32
  fused_map:                   [H/4, H/8, H/16, H/32] → [C_fused, h_i, w_i] float32
  valid_region_mask:           [H, W] bool
  parent_sha256, crop_sha256, preprocessing_hash: provenance strings

Rank 02 ForensicGnnSubgraphAttribution:
  node_ids:                    [N]
  original_coordinate_rois:    [N, 4] (xyxy, original pixels)
  true_node_logits:            [N] float32
  false_node_logits:           [N] float32
  physical_dissonance D_ij:    [E] float32 (directed edges j→i)
  attention_by_head:           [heads, E] float32
  canonical_state:             {VERIFIED_AUTHENTIC, VERIFIED_MANIPULATED_OR_SYNTHETIC,
                                CHIMERA_PARTIAL_SPLICE_CONFLICT, ABSTAIN_OOD_OR_DEGRADED}

Branch 1 — Classical Signal Bank (all [H, W] float32 in [0,1]):
  adjpeg_map:                  [H, W] float32       (8×8 block DCT posterior)
  cfa_map:                     [H, W] float32       (2×2 Bayer variance ratio)
  prnu_drop_map:               [H, W] float32       (local NCC drop vs anchors)
  ms_ela_map:                  [H, W] float32       (multi-Q ELA max response)

Branch 2 — Copy-Move Correspondence:
  self_similarity_volume:      [P, P] float32       (P = patch count, cosine sim)
  inlier_matches:              [M, 2] int64        (source ↔ target patch pairs)
  homography_matrix:           [3, 3] float32       (verified RANSAC homography)
  source_polygon:              [K_s, 2] float32     (original-coordinate ring)
  target_polygon:              [K_t, 2] float32     (original-coordinate ring)

Branch 3 — GNN Prior Rasterization:
  P_node:                      [H, W] float32       (node anomaly prior field)
  P_edge:                      [H, W] float32       (edge-rupture prior field)
  P_true:                      [H, W] float32       (TrueEngine score field)
  P_false:                     [H, W] float32       (FalseEngine score field)
  gnn_prior_concat:            [4, H, W] float32    (concatenated prior channels)

Branch 3 — HybridSegFormerDecoder fusion:
  fusion_input:                [C_fused + 4 + 4, H/32, W/32] (feature + GNN priors + classical)
  segmentation_logits:         [H, W] float32       (tampering probability logits)
  boundary_logits:             [H, W] float32       (2px contour logits)

Branch 4 — MaskRefiner:
  refined_logits:              [H, W] float32       (after bilateral/CRF refinement)
  binary_mask:                 [H, W] uint8         (after hop-conditioned threshold)
  connected_components:        [R]                  (R regions, each with polygon)
  heatmap_overlay:             [H, W, 3] uint8      (perceptually uniform colormap)
  court_overlay_png:           [H, W, 3] uint8      (scale bar + region labels)

Output artifacts (all SHA-256 hashed, bound to custody ledger):
  heatmap.png:                 [H, W] float32 raw + colormap overlay PNG
  mask.png:                    [H, W] uint8 binary PNG
  mask.rle.json:               COCO-style RLE (counts + size)
  regions.json:                ManipulatedRegionReport[] 
  overlay.png:                 courtroom overlay with scale bar
```

---

## 2. Zero-Recomputation Feature Pyramid & GNN Spatial Prior Injection

### GnnPriorRasterizer architecture

The `GnnPriorRasterizer` consumes Rank 02's irregular graph output and converts it into dense multi-scale spatial prior channels. Given:

- Node embeddings $z_i \in \mathbb{R}^{d}$ for $i = 1,\dots,N$ (from `ForensicGATv2`)
- True/False node logits $s^{\text{true}}_i, s^{\text{false}}_i \in \mathbb{R}$
- Physical edge-rupture weights $D_{ij} = 1 - \cos(z_i, z_j) \in [0, 2]$ for directed edges $j \to i$
- ROI bounding boxes $b_i = (x_{\min}, y_{\min}, x_{\max}, y_{\max})$ in original coordinates
- Affine transforms $A_i$ mapping crop coordinates to original coordinates
- Image dimensions $H \times W$

The rasterizer produces four prior channels at full resolution $[H, W]$, then pools them to each pyramid scale:

1. **Node anomaly prior** $P_{\text{node}}(x, y)$: For each pixel $(x,y)$, gather all nodes whose ROI contains $(x,y)$. Compute the sigmoid-weighted false-score average:
   $$P_{\text{node}}(x,y) = \frac{\sum_{i: (x,y) \in b_i} \sigma(s^{\text{false}}_i) \cdot w_i}{\sum_{i: (x,y) \in b_i} w_i + \epsilon}, \quad w_i = \frac{1}{\text{area}(b_i)}$$
   Smaller ROIs receive higher weight (more localized evidence).

2. **Edge-rupture prior** $P_{\text{edge}}(x, y)$: For each directed edge $j \to i$ with rupture $D_{ij}$, rasterize the line segment between ROI centers $c_j, c_i$ with intensity $D_{ij}$, then accumulate with max-pooling over overlapping segments:
   $$P_{\text{edge}}(x,y) = \max_{(j,i): (x,y) \in \text{segment}(c_j, c_i)} D_{ij}$$

3. **TrueEngine score field** $P_{\text{true}}(x, y)$: Same spatial gathering as $P_{\text{node}}$ but with $\sigma(s^{\text{true}}_i)$.

4. **FalseEngine score field** $P_{\text{false}}(x, y)$: Same spatial gathering as $P_{\text{node}}$ but with $\sigma(s^{\text{false}}_i)$.

Each channel is then average-pooled to pyramid scales $H/4, H/8, H/16, H/32$ using a box filter that preserves the valid-region mask (pixels outside `valid_region_mask` are set to 0).

The four channels are concatenated into `gnn_prior_concat: [4, H, W]` and cross-attended with the fused feature map inside `HybridSegFormerDecoder` via a multi-head cross-attention layer where queries come from the feature pyramid and keys/values come from the GNN prior channels.

### Cross-attention formulation

At each pyramid scale $i \in \{4, 8, 16, 32\}$, let $F_i \in \mathbb{R}^{C_i \times h_i \times w_i}$ be the fused feature map flattened to tokens $T_i \in \mathbb{R}^{h_i w_i \times C_i}$, and $G_i \in \mathbb{R}^{4 \times h_i \times w_i}$ the pooled GNN priors flattened to $K_i \in \mathbb{R}^{h_i w_i \times 4}$. Project queries from features and keys/values from priors:

$$Q_i = T_i W^Q, \quad K_i' = K_i W^K, \quad V_i = K_i W^V$$

$$\text{CrossAttn}_i = \text{softmax}\left(\frac{Q_i K_i'^T}{\sqrt{d}}\right) V_i$$

The attended prior output is residual-added to the feature map and passed through the SegFormer MLP decoder block.

---

## 3. Classical Signal Bank (`AIF`) Architecture

All four classical maps are computed as deterministic vectorized NumPy/SciPy/OpenCV pipelines, strictly normalized to $[0, 1]$, and produced at full resolution $[H, W]$ float32.

### ADJPEG / NADJPEG $8\times8$ Block Likelihood Map

For each $8\times8$ block aligned to the primary grid (from Rank 01 `CompressionDegradationProfile` quantization table $Q$), compute the 2D DCT, then measure quantization periodicity:

1. Extract $8\times8$ blocks at the primary grid offset $(g_x, g_y)$.
2. Compute orthonormal DCT-II coefficients $C[u,v]$ for $u,v \in \{0,\dots,7\}$.
3. For each AC coefficient $(u,v) \neq (0,0)$, compute the histogram of quantized values $\text{round}(C[u,v] / Q[u,v])$ across all blocks.
4. The periodicity score for the block is the peak-to-mean ratio of the histogram modulo the quantization step:
   $$\text{ADJPEG}(B) = \frac{\max_k \text{hist}_B(k) - \text{mean}_k \text{hist}_B(k)}{\text{mean}_k \text{hist}_B(k) + \epsilon}$$
5. NADJPEG evaluates $64$ possible $8\times8$ grid offsets and reports the maximum periodicity energy over offsets, detecting misaligned double compression.

The final map is normalized: $\text{adjpeg\_map} = \text{clip}((\text{ADJPEG} - \mu) / (\sigma + \epsilon), 0, 1)$.

### CFA Demosaicing Periodicity Map

For each $2\times2$ Bayer block (RG/GB pattern), measure local demosaicing continuity:

1. Split the image into the four Bayer parity classes: $R$ at $(2i, 2j)$, $G$ at $(2i, 2j+1)$ and $(2i+1, 2j)$, $B$ at $(2i+1, 2j+1)$.
2. For each parity class, compute the local variance of second differences within a $5\times5$ window.
3. The CFA periodicity ratio at pixel $(x,y)$ is:
   $$\text{CFA}(x,y) = \frac{\text{var}_{\text{local}}(D^2_{x,y})}{\text{var}_{\text{global}}(D^2) + \epsilon}$$
   where $D^2$ denotes second-difference responses. Regions with broken demosaicing continuity (pasted regions from a different camera) show elevated variance ratios.
4. Normalize to $[0,1]$ via percentile clipping at 1st/99th percentiles.

### PRNU / Noiseprint Local Noise-Drop Map

1. Compute the noise residual $W = I - \text{denoise}(I)$ using a wavelet-based denoiser (BM3D or wavelet shrinkage).
2. Compute the local normalized cross-correlation (NCC) of $W$ against Rank 02 background anchor residuals $W_{\text{anchor}}$ over $32\times32$ blocks:
   $$\text{NCC}(x,y) = \frac{\sum_{i,j} (W_{ij} - \bar{W})(A_{ij} - \bar{A})}{\sqrt{\sum (W_{ij} - \bar{W})^2 \sum (A_{ij} - \bar{A})^2} + \epsilon}$$
3. The noise-drop score is $\text{PRNU}(x,y) = 1 - \text{NCC}(x,y)$ — regions where the local noise pattern decorrelates from the global background anchor are candidate pasted regions.
4. Normalize to $[0,1]$.

### MS-ELA & Chromatic Aberration Shift Map

For quality factors $Q \in \{75, 85, 92\}$:

1. Re-compress the image at each $Q$, compute absolute difference $|I - I_Q|$.
2. The MS-ELA response at pixel $(x,y)$ is $\max_Q |I(x,y) - I_Q(x,y)|$ normalized per channel.
3. Chromatic aberration shift: compute lateral chromatic displacement between R and B channels via phase correlation; regions with anomalous fringe shifts score high.
4. Fuse: $\text{MS-ELA}(x,y) = \max(\text{ELA}_{75}, \text{ELA}_{85}, \text{ELA}_{92}, \text{CA\_shift})$ normalized to $[0,1]$.

### Deterministic normalization

Every classical map passes through the same normalization pipeline: percentile clipping at $[1, 99]$, min-max scaling to $[0,1]$, then Gaussian smoothing with $\sigma=1$ to suppress single-pixel noise while preserving region-scale signals. The output is a deterministic prior tensor in $[0,1]$ — no learned parameters, no random initialization.

---

## 4. Copy-Move Source-Target Linking (`IMLF-CMFD`) Architecture

### Multi-scale self-similarity correlation volume

1. Extract dense patch descriptors at multiple scales (patch sizes $8\times8, 16\times16, 32\times32$, stride 4) from the grayscale + residual streams.
2. Each patch descriptor is the concatenation of normalized grayscale patch, DCT coefficient magnitudes, and Bayar residual response: $d_p \in \mathbb{R}^{d}$.
3. Compute the cosine similarity matrix $C(p, q) = \frac{d_p \cdot d_q}{\|d_p\| \|d_q\| + \epsilon}$ for all patch pairs.

### Non-maximum suppression of trivial self-matches

Apply spatial exclusion: mask out all pairs where $\|p - q\|_2 < r_{\min}$ (radius exclusion, $r_{\min} = 16$ pixels at full resolution). Also mask pairs where patches overlap by more than 50%. The remaining off-diagonal high-similarity entries are candidate clone pairs.

### RANSAC affine/homography verification

For the top $K$ candidate pairs by similarity:

1. Collect source patch centers $\{c^s_k\}$ and target patch centers $\{c^t_k\}$.
2. Fit an affine transform (translation + rotation + scale) via least squares; optionally upgrade to homography.
3. Run RANSAC with reprojection error threshold $\tau_{\text{reproj}} = 2.0$ pixels; require $\ge 10$ inliers.
4. The verified homography $H_{s \to t}$ maps source polygon to target polygon.

### Dual-mask labeling

For each verified clone pair:
- `source_polygon`: connected component around source patch cluster, polygonized in original coordinates.
- `target_polygon`: connected component around target patch cluster, polygonized in original coordinates.
- The pair is stored as `CopyMoveCorrespondences` with `homography_matrix`, `inlier_count`, and `confidence`.

---

## 5. Hierarchical Decoder, Boundary Supervision & Hop-Conditioned Refinement

### HybridSegFormerDecoder

A lightweight SegFormer-B2-Lite style All-MLP decoder:

1. **Encoder**: Rank 02 `DualStreamFeatureMaps` fused map at 4 scales $[H/4, H/8, H/16, H/32]$ with channels $[C_4, C_8, C_{16}, C_{32}]$.
2. **GNN prior injection**: `gnn_prior_concat` pooled to each scale, cross-attended via `CrossAttn_i` at each scale.
3. **Classical map injection**: ADJPEG, CFA, PRNU, MS-ELA maps pooled to each scale and concatenated as extra channels.
4. **MLP decoder**: At each scale, apply a $1\times1$ convolution to reduce channels, then an MLP (feed-forward with GELU) to produce per-scale logits.
5. **Multi-scale fusion**: Upsample all scale logits to full resolution $[H, W]$ via bilinear interpolation, sum them, and apply a final $3\times3$ convolution to produce `segmentation_logits: [H, W]`.

### Boundary Supervision Branch

A dedicated head predicts 2px-wide tampering contour masks:

1. Take the deepest fused features at scale $H/32$.
2. Apply two $3\times3$ conv layers with GELU, then a $1\times1$ conv to produce `boundary_logits: [H, W]`.
3. Ground truth boundary masks are morphological gradients of the ground-truth tampering masks (2px dilation).
4. Boundary loss $\mathcal{L}_{\text{BoundaryEdge}}$ is BCE between predicted boundary logits and gradient ground truth, weighted at boundary pixels.

The boundary logits are added to the segmentation logits before refinement to sharpen edges.

### Hop-Conditioned Conformal Thresholding

From Rank 01 `CompressionDegradationProfile`: hop count $G$ (observed transform count, lower bound) and degradation measure $\gamma_{\text{deg}}$ (derived from quantization table mismatch and noise floor $\Delta_{\text{global}}$).

The pixel threshold is:
$$\tau_{\text{pix}}(G, \gamma_{\text{deg}}) = \tau_0 + \alpha \cdot G + \beta \cdot \gamma_{\text{deg}}$$
where $\tau_0 = 0.5$ is the base threshold, $\alpha = 0.1$ per hop, $\beta = 0.2$ per unit degradation. Higher hop counts raise the threshold to suppress compression speckle.

The minimum connected-component area floor:
$$A_{\min}(G) = A_0 \cdot (1 + \gamma \cdot G), \quad A_0 = 64 \text{ pixels}, \gamma = 0.5$$
Components smaller than $A_{\min}(G)$ are removed as likely compression artifacts.

### Fast Bilateral / Dense-CRF Refinement

1. Compute Sobel/Laplacian edge guidance map $E(x,y)$ from the grayscale input.
2. Apply edge-guided bilateral filtering: smooth logits within homogeneous regions, preserve edges where $E$ is high.
3. Optionally run 5 iterations of mean-field Dense-CRF with pairwise potentials based on color similarity and spatial proximity.
4. Output `refined_logits: [H, W]`.

### Connected-Component Extraction & Polygonization

1. Threshold `refined_logits` at $\tau_{\text{pix}}(G, \gamma_{\text{deg}})$ to produce `binary_mask: [H, W] uint8`.
2. Apply morphological opening with a $3\times3$ kernel, then remove components with area $< A_{\min}(G)$.
3. For each remaining component, extract the outer contour via `cv2.findContours` (RETR_EXTERNAL, CHAIN_APPROX_SIMPLE).
4. Approximate polygons with Douglas-Peucker ($\epsilon = 1.0$ pixel).
5. Compute per-region: bbox, polygon, pixel area ratio, mean confidence (mean of refined logits within the region), supporting signals (which classical maps exceeded threshold within the region), GNN node IDs (nodes whose ROI intersects the region).

### COCO-RLE Encoding

The binary mask is encoded as COCO-style RLE: for each row, store runs of consecutive 0s and 1s as a flat list of counts. The RLE JSON includes `size: [H, W]` and `counts: [int...]`. Round-trip decoding is lossless by construction.

### SHA-256 Artifact Hashing

Every output artifact is SHA-256 hashed before storage:
- `heatmap.png` → `heatmap_sha256`
- `mask.png` → `mask_sha256`
- `mask.rle.json` → `mask_rle_sha256`
- `overlay.png` → `overlay_sha256`
- `regions.json` → `regions_sha256`

All hashes are recorded in `localization_artifact_hashes` linked to the exhibit's `evidence_custody_ledger` entry.

---

## 6. Latency, Memory & Video Keyframe Localization Strategy

### Tiled high-resolution inference

For 12MP–48MP smartphone photos ($4000\times3000$ and above), full-resolution inference exceeds GPU memory. Rank 03 uses overlapping tiled inference:

1. Tile size $T = 1024$ pixels, overlap $O = 128$ pixels (12.5% overlap).
2. Each tile is processed independently through the full pipeline (classical maps computed per-tile, decoder forward pass per-tile).
3. Overlapping regions are blended with a Hanning window $w(x,y) = w_x(x) \cdot w_y(y)$ where $w_x$ is a 1D Hanning window of width $O$ at each tile edge and 1 in the center.
4. Blended logits eliminate tile seams; the final mask is thresholded on the blended full-resolution logits.

Tile-seam invariance: the same input processed with different tile grids produces identical output within $10^{-4}$ (verified by test).

### Execution budget

| Target | Budget |
|--------|--------|
| 1080p frame ($1920\times1080$) | < 180 ms (ONNX FP16, GPU) |
| 12MP photo ($4000\times3000$) | < 450 ms (tiled, ONNX FP16, GPU) |
| 48MP photo ($8000\times6000$) | < 2 s (tiled, ONNX FP16, GPU) |
| CPU fallback (1080p) | < 1.2 s |

### Video keyframe localization & Rank 04 handoff

For video exhibits, Rank 03 localizes selective keyframes (interval configurable, default every 25 frames at 25 fps = 1 keyframe per second) and propagates masks across intervening frames:

1. Keyframe $k$ produces `binary_mask_k` and `heatmap_k`.
2. Optical flow between consecutive frames (Farneback or sparse LK) warps mask contours forward.
3. Regions where the warped mask diverges from the next keyframe's mask trigger re-localization at that frame.
4. Output objects:
   - **`KeyframeLocalizationMasks`**: $\{ (frame\_idx, mask\_rle, heatmap\_uri, sha256) \}$ for each localized keyframe.
   - **`SpatialTamperingContours`**: $\{ (frame\_idx, contour\_polygons, taxonomy, confidence) \}$ per frame.

These objects are passed to Rank 04 (`docs/rank_04_vista_cfitsa_cctv_bitstream/`) so CCTV/video temporal GOP, VPF double-encoding, and optical-flow integrity checks can track manipulated regions across entire video sequences. Rank 04 verifies whether a region flagged as manipulated in a keyframe remains temporally consistent or is a compression artifact (e.g., GOP boundary effects).