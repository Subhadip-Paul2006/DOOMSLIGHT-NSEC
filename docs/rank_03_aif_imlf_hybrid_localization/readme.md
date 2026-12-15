# Rank 03 — AIF-IMLF Hybrid Pixel Localization

**Controlling authority**: `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`. `AGENTS.md` additionally fixes the VISTA ownership boundary: five canonical VISTA engines, no sixth, one shared VRE decoding implementation, conditional CCTV profile activation, and multi-signal CCTV corroboration. This Rank is owned by the AIF/IMLF localization subsystem and hands off `KeyframeLocalizationMasks` and `SpatialTamperingContours` to Rank 04.

---

## Executive Overview & Courtroom Problem Statement

Frame-level deepfake scores are insufficient for Indian criminal trials. A classifier output such as `VERIFIED_MANIPULATED_OR_SYNTHETIC` tells a court *that* an exhibit is suspect, but not *where* the manipulation occurred. Under Section 63 of the Bharatiya Sakshya Adhiniyam (BSA), 2023 and Section 65B of the Indian Evidence Act (IEA), electronic evidence must be accompanied by a certificate and a hash report tying each artifact to its source bytes. A naked model score carries no spatial attribution, no physical linkage, and no cryptographically bound pixel mask that can be independently re-examined by a defence expert.

Manual filter suites (Amped Authenticate, Sherloq, Forensically) force examiners to run 40+ disconnected filters one by one and visually guess where an edit occurred — error-prone, non-deterministic, and impossible to reproduce at scale. Pure black-box neural detectors hallucinate false-positive masks on WhatsApp-forwarded evidence because they ignore social-media compression history and hop-count degradation.

PS-05 Rank 03 closes this gap by:

1. **Consuming upstream Rank 01 and Rank 02 contracts with zero recomputation**: the `CompressionDegradationProfile` (hop count $G$, platform transcode profile, JPEG quantization tables, global noise floor $\Delta_{\text{global}}$) and the frozen `DualStreamFeatureMaps` plus `ForensicGnnSubgraphAttribution` from Rank 02's CDVF dual engine.
2. **Fusing four deterministic-plus-neural branches** (classical signal bank, copy-move clone correspondence, GNN-guided hierarchical segmentation decoder, and edge-guided boundary refinement) into a single $H \times W$ calibrated tampering heatmap and binary manipulation mask.
3. **Binding every output artifact to the WORM custody record** via SHA-256: heatmap PNG, binary mask PNG, COCO-RLE JSON encoding, per-region `ManipulatedRegionReport`, and a courtroom overlay PNG with scale bar — all hash-chained to the exhibit's `evidence_custody_ledger` entry.
4. **Hop-conditioned conformal pixel thresholding** that suppresses compression speckle on 2–3 hop WhatsApp images while preserving genuine localized splices, with an explicit low-SNR reliability watermark on `ABSTAIN_OOD_OR_DEGRADED` outputs.

The result is pixel-accurate forensic attribution with deterministic physical proof — source-to-target clone linkage, ADJPEG/CFA/PRNU/MS-ELA signal breakdown per region, and GNN node attribution — suitable for embedding in a BSA Section 63 Part B expert dossier.

---

## Competitor Gap Matrix

| # | Dimension | Amped Authenticate | Sherloq | Forensically | TruFor / Noiseprint++ | Sensity AI | Magnet Verify | PS-05 Rank 03 AIF-IMLF-HybridSeg |
|---|-----------|--------------------|---------|--------------|----------------------|------------|---------------|----------------------------------|
| 1 | Pixel-accurate binary mask output | Partial (visual overlays) | No | No | Yes | Yes | Partial | **Yes** (COCO-RLE + PNG) |
| 2 | GNN-guided spatial priors | No | No | No | No | No | No | **Yes** (Rank 02 `ForensicGnnSubgraphAttribution`) |
| 3 | Diffusion / FLUX / Generative Fill inpainting recall | Low | Low | Low | Low | Moderate | Low | **High** (Branch 3 spectral + noise rupture) |
| 4 | Copy-Move source-to-target linking | Limited | No | No | No | No | No | **Yes** (RANSAC homography + dual polygons) |
| 5 | ADJPEG / NADJPEG block likelihood | Yes | Partial | No | No | No | No | **Yes** (Branch 1, quantization-table-anchored) |
| 6 | CFA demosaicing periodicity | Yes | Partial | No | No | No | No | **Yes** (Branch 1, $2\times2$ Bayer variance) |
| 7 | PRNU / Noiseprint local residual | Yes (Noiseprint++) | No | No | Yes | No | No | **Yes** (Branch 1, Rank 02 background anchors) |
| 8 | MS-ELA multi-quality analysis | Yes | Yes | Yes | No | No | Partial | **Yes** (Branch 1, $Q\in\{75,85,92\}$) |
| 9 | WhatsApp multi-hop speckle suppression | No | No | No | No | No | No | **Yes** (Branch 4, $\tau_{\text{pix}}(G,\gamma_{\text{deg}})$) |
| 10 | Tile-seam invariant high-res inference | No | No | No | No | No | No | **Yes** (overlapping Hanning-window tiling) |
| 11 | Courtroom overlay PNG with scale bar | Partial | No | No | No | No | Partial | **Yes** (Branch 4 renderer) |
| 12 | SHA-256 WORM-bound artifacts | Partial | No | No | No | No | Partial | **Yes** (all artifacts hash-bound to custody ledger) |
| 13 | Classical + neural per-region attribution | Partial | No | No | No | No | No | **Yes** (`supporting_signals` + `gnn_node_ids`) |
| 14 | Section 63 BSA Part B dossier embedding | Partial | No | No | No | No | Partial | **Yes** (direct UFREDF integration) |
| 15 | Latency (1080p frame / 12MP photo) | Seconds | Seconds | Seconds | ~500 ms | Seconds | Seconds | **<180 ms / <450 ms** (ONNX FP16) |

---

## Core System Components

### Upstream Contract Consumer

Rank 03 consumes three upstream contracts directly:

1. **Rank 01 `CompressionDegradationProfile`** (`ps05.engines.trans_lineage`): schema version, exhibit SHA-256, observed transform count (lower bound on hop count $G$), candidate hops, codec history, spatial scale history, frame rate history, audio bandwidth, uncertainty flag, and calibration corpus ID. Drives hop-conditioned conformal pixel thresholding $\tau_{\text{pix}}(G,\gamma_{\text{deg}})$ and minimum connected-component area floor $A_{\min}(G)$.

2. **Rank 02 `DualStreamFeatureMaps`**: frozen multi-scale spatial (SRM/BayarConv residual tensors) and frequency (block-DCT / 2D-FFT / DWT spectral tensors) feature pyramids at scales $H/4, H/8, H/16, H/32$, plus a fused map, each with SHA-256 hash, shape, dtype, valid region mask, and coordinate convention. Rank 03 reuses these maps with near-zero redundant encoder cost — no re-running of the Rank 02 backbone.

3. **Rank 02 `ForensicGnnSubgraphAttribution`**: per-node `TrueEngine` vs. `FalseEngine` scores, physical edge-rupture weights $D_{ij}$, ROI bounding boxes in original coordinates, affine transforms, integer PTS timestamps, attention-by-head weights, canonical state (`VERIFIED_AUTHENTIC`, `VERIFIED_MANIPULATED_OR_SYNTHETIC`, `CHIMERA_PARTIAL_SPLICE_CONFLICT`, `ABSTAIN_OOD_OR_DEGRADED`), and examiner disposition. GNN scores are rasterized into dense spatial prior fields $\Phi_{\text{GNN}}(x,y)$ and cross-attended with the feature pyramid. Attention is treated as a computational diagnostic, never as a standalone pixel tamper mask.

### Branch 1 — Classical Deterministic Signal Forensics Bank (`AIF`)

Four deterministic signal maps, each normalized strictly into $[0,1]$ prior tensors:

- **ADJPEG / NADJPEG $8\times8$ block likelihood map**: DCT coefficient histogram periodicity posteriors computed relative to the Rank 01 primary quantization table, detecting pasted regions with different compression history or misaligned $8\times8$ grid offset.
- **CFA demosaicing periodicity map**: Local $2\times2$ Bayer interpolation variance ratios exposing regions where camera sensor demosaicing continuity is broken.
- **PRNU / Noiseprint local noise-drop map**: Block-wise noise residual correlation drops against Rank 02 background anchor residuals, surviving moderate social-media re-compression.
- **MS-ELA & chromatic aberration shift map**: Multi-scale re-compression at quality factors $Q\in\{75,85,92\}$ plus lateral RGB chromatic fringe shift detection to isolate foreign pasted objects.

### Branch 2 — Copy-Move & Clone Correspondence Engine (`IMLF-CMFD`)

- Dense self-similarity correlation volume across multi-scale spatial-frequency patch descriptors (cosine similarity matrix $C(p,q)$).
- Non-maximum suppression of trivial self-matches with radius exclusion $\|p-q\|_2 > r_{\min}$.
- Rotation/scale-invariant keypoint detection + PatchMatch + RANSAC homography verification with inlier reprojection error threshold.
- Dual-mask labeling: `source_polygon` $\leftrightarrow$ `target_polygon` with geometric transformation matrix (translation, rotation angle, scale factor) for courtroom proof of clone provenance.

### Branch 3 — GNN-Guided Hierarchical Segmentation Decoder (`IMLF-SegFormer`)

- `GnnPriorRasterizer` converts irregular R-CNN ROI nodes and edge-rupture weights $D_{ij}$ into dense multi-scale spatial prior channels $(P_{\text{node}}, P_{\text{edge}}, P_{\text{true}}, P_{\text{false}})$.
- Hierarchical All-MLP / SegFormer-B2-Lite decoder fuses Rank 02 `DualStreamFeatureMaps`, Branch 1 classical maps, Branch 2 self-similarity map, and GNN spatial priors.
- Dedicated boundary supervision head predicts 2px-wide tampering contour masks.
- Specifically engineered to catch Diffusion / FLUX / Generative Fill inpainting where no copy-move source exists but spectral phase and noise-floor ruptures remain.

### Branch 4 — Boundary Refinement, Hop-Conditioned Thresholding & Courtroom Renderer (`MaskRefiner`)

- Edge-guided bilateral / Fast Dense-CRF boundary refinement using Sobel/Laplacian high-frequency contour guidance; masks snap to true 1-pixel manipulation boundaries.
- Hop-conditioned conformal pixel thresholding $\tau_{\text{pix}}(G,\gamma_{\text{deg}})$ suppresses compression speckle on 2–3 hop WhatsApp images.
- Connected-component morphological filtering with area floor $A_{\min}(G)$ scaled by Rank 01 hop count $G$.
- COCO-RLE encoder for compact binary mask storage; connected-component polygon extractor; court-ready heatmap overlay renderer with perceptually uniform color map and scale bar.
- SHA-256 artifact hashing for all three outputs (heatmap PNG, mask PNG, overlay PNG) bound to the exhibit's WORM custody record.

---

## End-to-End Localization Workflow

1. **Admission & integrity gate**: CEIPL verifies original SHA-256 + SHA3-512 before any parser reads the exhibit. Hash mismatch halts all downstream processing (Rank 01 invariant).
2. **Rank 01 profile intake**: `CompressionDegradationProfile` supplies hop count $G$, quantization tables, and global noise floor $\Delta_{\text{global}}$.
3. **Rank 02 CDVF dual-engine inference**: `DualStreamFeatureMaps` and `ForensicGnnSubgraphAttribution` are produced (frozen, zero recomputation in Rank 03).
4. **Verdict-triggered localization dispatch**:
   - `VERIFIED_MANIPULATED_OR_SYNTHETIC` or `CHIMERA_PARTIAL_SPLICE_CONFLICT` → full pixel-level mask localization.
   - `VERIFIED_AUTHENTIC` → fast verification-only heatmap.
   - `ABSTAIN_OOD_OR_DEGRADED` → localization outputs flagged with an explicit low-SNR reliability watermark.
5. **Branch 1 classical signal computation**: ADJPEG/NADJPEG, CFA, PRNU/noise-drop, MS-ELA maps computed deterministically.
6. **Branch 2 copy-move correspondence**: self-similarity volume, keypoint matching, RANSAC homography verification, source/target polygon extraction.
7. **Branch 3 GNN prior rasterization + SegFormer fusion**: GNN node/edge scores rasterized to spatial priors, fused with feature pyramid and classical maps into $H\times W$ logits and boundary contour logits.
8. **Branch 4 refinement**: edge-guided bilateral/CRF refinement, hop-conditioned conformal thresholding, connected-component extraction, polygonization, RLE encoding.
9. **Artifact binding**: SHA-256 hash of heatmap PNG, binary mask PNG, overlay PNG, and RLE JSON recorded in `localization_artifact_hashes` table linked to `evidence_custody_ledger`.
10. **Regional attribution**: per-region `ManipulatedRegionReport` with taxonomy (`SPLICING`, `COPY_MOVE`, `DIFFUSION_INPAINTING`, `OBJECT_REMOVAL`, `FACE_SWAP_BLEND`, `TEXT_OVERLAY_FORGERY`), polygon, pixel area ratio, mean confidence, supporting classical signals, and GNN node IDs.
11. **BSA Section 63 Part B dossier embedding**: localization artifacts embedded into the UFREDF court-certified dossier with examiner disposition.

---

## CLI & FastAPI Usage Examples

### CLI: localize a single image exhibit

```powershell
ps05 localize \
  --case-id 11111111-1111-1111-1111-111111111111 \
  --evidence-id 22222222-2222-2222-2222-222222222222 \
  --exhibit-path D:\evidence\case11\img_001.jpg \
  --rank02-run-id 33333333-3333-3333-3333-333333333333 \
  --output-dir D:\outputs\case11\localization \
  --hop-count 2 \
  --device cpu
```

Produces:
- `heatmap.png` — calibrated float32 heatmap with perceptually uniform color map and scale bar
- `mask.png` — binary uint8 manipulation mask
- `mask.rle.json` — COCO-style RLE JSON encoding of the mask
- `regions.json` — per-region `ManipulatedRegionReport[]`
- `artifact_hashes.json` — SHA-256 of each artifact bound to the custody ledger

### FastAPI: POST localization request

```http
POST /cases/{case_id}/evidence/{evidence_id}/localization
Content-Type: application/json

{
  "evidence_id": "22222222-2222-2222-2222-222222222222",
  "rank02_run_id": "33333333-3333-3333-3333-333333333333",
  "hop_count": 2,
  "device": "cpu",
  "tile_size": 1024,
  "tile_overlap": 128
}
```

Response:

```json
{
  "localization_run_id": "44444444-4444-4444-4444-444444444444",
  "case_id": "11111111-1111-1111-1111-111111111111",
  "evidence_id": "22222222-2222-2222-2222-222222222222",
  "global_tampered_area_ratio": 0.083,
  "hop_conditioned_reliability": "RELIABLE",
  "diagnostic_state": "VERIFIED_MANIPULATED_OR_SYNTHETIC",
  "artifacts": {
    "heatmap_uri": "file:///outputs/case11/localization/heatmap.png",
    "heatmap_sha256": "a1b2c3...",
    "mask_uri": "file:///outputs/case11/localization/mask.png",
    "mask_sha256": "d4e5f6...",
    "mask_rle_uri": "file:///outputs/case11/localization/mask.rle.json",
    "mask_rle_sha256": "7890ab...",
    "overlay_uri": "file:///outputs/case11/localization/overlay.png",
    "overlay_sha256": "cdef01...",
    "regions_uri": "file:///outputs/case11/localization/regions.json",
    "regions_sha256": "234567..."
  },
  "regions": [
    {
      "region_id": "reg_001",
      "taxonomy": "SPLICING",
      "bbox": [320, 240, 480, 400],
      "polygon": [[320,240],[480,240],[480,400],[320,400]],
      "pixel_area_ratio": 0.052,
      "mean_confidence": 0.87,
      "supporting_signals": ["ADJPEG", "PRNU", "MS-ELA"],
      "gnn_node_ids": ["node_17", "node_23"]
    }
  ]
}
```

### FastAPI: retrieve RLE mask and heatmap

```http
GET /cases/{case_id}/evidence/{evidence_id}/localization/{run_id}/artifacts/mask
Accept: application/json
```

Returns the COCO-RLE JSON with SHA-256 integrity field, decodable losslessly to the binary mask.

### Video keyframe localization (handed to Rank 04)

```powershell
ps05 localize-video \
  --case-id 11111111-1111-1111-1111-111111111111 \
  --evidence-id 22222222-2222-2222-2222-222222222222 \
  --exhibit-path D:\evidence\case11\cctv_001.mp4 \
  --keyframe-interval 25 \
  --output-dir D:\outputs\case11\video_localization
```

Selective keyframes are localized; masks propagate across intervening frames via optical-flow contour tracking, producing `KeyframeLocalizationMasks` and `SpatialTamperingContours` consumed by Rank 04's CFITSA / VPF / optical-flow integrity pipeline.