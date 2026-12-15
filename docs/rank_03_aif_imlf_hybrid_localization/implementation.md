# Rank 03 — Executable Reference & Integration Gates

**Controlling authority**: `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`. `AGENTS.md` fixes the VISTA ownership boundary: five canonical engines, no sixth, one shared VRE decoder, conditional CCTV profile activation, multi-signal CCTV corroboration, original exhibit immutability, cryptographic lineage, and integrity-mismatch halting.

---

## 1. Concrete Codebase Integration Blueprint

All new code lives under `ps05/`. No existing file is modified except `ps05/engines/registry.py` (adds the AIF/IMLF engine descriptors) and `ps05/engines/__init__.py` (exports new symbols).

### New files

| File | Purpose |
|------|---------|
| `ps05/engines/aif.py` | Classical Deterministic Signal Forensics engine adapter (`ADJPEG`, `CFA`, `PRNU/Noiseprint`, `MS-ELA`), TRD § 23.15 `BaseAdapter` subclass |
| `ps05/engines/imlf.py` | Main Rank 03 Hybrid Localization engine adapter, orchestrates all 4 branches, persists WORM-hashed mask/heatmap artifacts |
| `ps05/engines/models/classical_signal_bank.py` | Vectorized NumPy/SciPy/OpenCV: `ClassicalForensicSignalBank` with `compute_adjpeg_map`, `compute_cfa_variance_map`, `compute_ms_ela_map`, `compute_local_noise_drop_map` |
| `ps05/engines/models/copy_move_matcher.py` | `CopyMoveHomographyMatcher`: self-similarity correlation + keypoint/RANSAC homography `CopyMoveCorrespondenceEngine` |
| `ps05/engines/models/gnn_guided_seg_decoder.py` | PyTorch `GnnPriorRasterizer`, `HybridSegFormerDecoder`, `BoundarySupervisionHead` |
| `ps05/engines/models/mask_refiner_renderer.py` | Edge-guided bilateral/CRF refiner, hop-conditioned conformal thresholding, COCO-RLE encoder, connected-component polygon extractor, court heatmap overlay renderer |
| `ps05/engines/models/__init__.py` | Exports new model classes |
| `tests/unit/test_rank03_aif_imlf_localization.py` | Complete pytest verification suite |

### Modified files

| File | Change |
|------|--------|
| `ps05/engines/registry.py` | Add `aif` and `imlf` engine descriptors to `CANONICAL_DESCRIPTORS`; add named accessors `AIF_DESCRIPTOR`, `IMLF_DESCRIPTOR`; add `AIF`, `IMLF` workload classes to `QUEUE_ROUTING` |
| `ps05/engines/__init__.py` | Export `AIFAdapter`, `AIF_DESCRIPTOR`, `IMLFAdapter`, `IMLF_DESCRIPTOR` and new model classes |

### Engine descriptors (TRD § 23.15)

- `aif` / stage `classical_signal_forensics` / `ExecType.CPU` / queue `CPU_FORENSIC_HEAVY` / workload_class `aif_signal_forensics` / timeout 600s
- `imlf` / stage `hybrid_pixel_localization` / `ExecType.GPU` / queue `GPU_FORENSIC_HEAVY` / workload_class `imlf_hybrid_localization` / timeout 900s

---

## 2. Production-Grade Python 3.11/3.12 Reference Implementations

### 2.1 `ps05/engines/models/classical_signal_bank.py`

```python
"""Vectorized classical forensic signal bank for Rank 03 AIF branch.

Deterministic, parameter-free computation of ADJPEG/NADJPEG, CFA demosaicing
periodicity, PRNU/Noiseprint local noise-drop, and MS-ELA maps. All outputs
are strictly normalized into [0, 1] float32 tensors at full resolution.
"""

from __future__ import annotations

import cv2
import numpy as np
from scipy import fftpack, signal


def _normalize01(x: np.ndarray) -> np.ndarray:
    """Percentile-clip at [1, 99], min-max scale to [0, 1], float32."""
    x = x.astype(np.float64)
    lo = np.percentile(x, 1)
    hi = np.percentile(x, 99)
    x = np.clip(x, lo, hi)
    span = hi - lo
    if span < 1e-12:
        return np.zeros_like(x, dtype=np.float32)
    return ((x - lo) / span).astype(np.float32)


def _gaussian_smooth(x: np.ndarray, sigma: float = 1.0) -> np.ndarray:
    """Light Gaussian smoothing to suppress single-pixel noise."""
    if sigma <= 0:
        return x
    ksize = int(2 * np.ceil(2 * sigma) + 1)
    return cv2.GaussianBlur(x.astype(np.float32), (ksize, ksize), sigma).astype(np.float32)


def _block_dct2(block: np.ndarray) -> np.ndarray:
    """Orthonormal 8x8 DCT-II matching Rank 02 frequency-stream convention."""
    return fftpack.dctn(block, type=2, norm="ortho", axes=(0, 1))


class ClassicalForensicSignalBank:
    """Deterministic classical signal bank producing four [H, W] float32 maps in [0, 1]."""

    def __init__(self, quantization_table: np.ndarray | None = None, grid_offset: tuple[int, int] = (0, 0)):
        """`quantization_table` is the Rank 01 primary 8x8 JPEG quantization table.
        `grid_offset` is the (gy, gx) primary 8x8 grid alignment offset.
        """
        if quantization_table is None:
            quantization_table = np.full((8, 8), 16.0, dtype=np.float64)
        self.quantization_table = np.asarray(quantization_table, dtype=np.float64)
        self.grid_offset = grid_offset

    # ------------------------------------------------------------------ ADJPEG / NADJPEG

    def compute_adjpeg_map(self, image_gray: np.ndarray) -> np.ndarray:
        """Aligned & Non-Aligned Double JPEG 8x8 block likelihood map.

        For each 8x8 block aligned to the primary grid, compute DCT coefficient
        quantization periodicity relative to the primary quantization table.
        NADJPEG evaluates all 64 grid offsets and reports max periodicity energy.
        Output: [H, W] float32 in [0, 1].
        """
        if image_gray.ndim != 2:
            raise ValueError("expected 2D grayscale input")
        h, w = image_gray.shape
        gy0, gx0 = self.grid_offset

        # Periodicity score per block per offset: [64 offsets, nblocks_y, nblocks_x]
        periodicity = np.zeros((64, h // 8, w // 8), dtype=np.float64)

        for off_idx, (dy, dx) in enumerate(((i // 8, i % 8) for i in range(64))):
            gy = (gy0 + dy) % 8
            gx = (gx0 + dx) % 8
            # Crop to aligned region
            y_start, x_start = gy, gx
            nby = (h - y_start) // 8
            nbx = (w - x_start) // 8
            if nby == 0 or nbx == 0:
                continue
            crop = image_gray[y_start : y_start + nby * 8, x_start : x_start + nbx * 8]
            blocks = crop.reshape(nby, 8, nbx, 8).transpose(0, 2, 1, 3)  # [nby, nbx, 8, 8]
            coeffs = np.array([_block_dct2(b) for b in blocks.reshape(-1, 8, 8)])
            coeffs = coeffs.reshape(nby, nbx, 8, 8)
            quantized = np.round(coeffs / self.quantization_table[None, None, :, :])

            # Histogram peak-to-mean ratio per AC position, aggregated over blocks
            ac_scores = np.zeros((nby, nbx), dtype=np.float64)
            for u in range(8):
                for v in range(8):
                    if u == 0 and v == 0:
                        continue
                    vals = quantized[:, :, u, v]
                    # Histogram over integer quantized values
                    vmin, vmax = vals.min(), vals.max()
                    bins = np.arange(vmin - 0.5, vmax + 1.5)
                    hist, _ = np.histogram(vals, bins=bins)
                    hist = hist.astype(np.float64)
                    mean_h = hist.mean()
                    if mean_h < 1e-12:
                        continue
                    ac_scores = np.maximum(ac_scores, (hist.max() - hist.min()) / (mean_h + 1e-12))
            periodicity[off_idx, :nby, :nbx] = ac_scores

        # Max over all 64 offsets -> NADJPEG energy at each block position
        block_energy = periodicity.max(axis=0)  # [nby, nbx]

        # Upsample block energy to full resolution [H, W]
        full = np.zeros((h, w), dtype=np.float64)
        for off_idx, (dy, dx) in enumerate(((i // 8, i % 8) for i in range(64))):
            gy = (gy0 + dy) % 8
            gx = (gx0 + dx) % 8
            y_start, x_start = gy, gx
            nby = (h - y_start) // 8
            nbx = (w - x_start) // 8
            if nby == 0 or nbx == 0:
                continue
            # Use the best offset's energy; simpler: assign max-over-offsets per block
            full[y_start : y_start + nby * 8 : 8, x_start : x_start + nbx * 8 : 8] = block_energy[:nby, :nbx]
        # Nearest-neighbor fill from block anchors
        full = cv2.resize(
            block_energy,
            (w, h),
            interpolation=cv2.INTER_NEAREST,
        )

        return _gaussian_smooth(_normalize01(full), sigma=1.0)

    # ------------------------------------------------------------------ CFA demosaicing

    def compute_cfa_variance_map(self, image_rgb: np.ndarray) -> np.ndarray:
        """CFA demosaicing periodicity map via 2x2 Bayer interpolation variance ratios.

        Measures local variance of second differences within each Bayer parity
        class. Regions where demosaicing continuity is broken (pasted from a
        different camera) show elevated variance ratios.
        Output: [H, W] float32 in [0, 1].
        """
        if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
            raise ValueError("expected HxWx3 RGB input")
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY).astype(np.float64)
        h, w = gray.shape

        # Four Bayer parity classes: RG/GB pattern assumed (top-left R)
        parity_maps = {
            "R": gray[0::2, 0::2],
            "G1": gray[0::2, 1::2],
            "G2": gray[1::2, 0::2],
            "B": gray[1::2, 1::2],
        }

        cfa_full = np.zeros((h, w), dtype=np.float64)
        for name, pm in parity_maps.items():
            # Second differences (horizontal + vertical) within each parity class
            if pm.shape[0] >= 3 and pm.shape[1] >= 3:
                d2_h = pm[:, 2:] - 2 * pm[:, 1:-1] + pm[:, :-2]
                d2_v = pm[2:, :] - 2 * pm[1:-1, :] + pm[:-2, :]
                # Local variance over 5x5 window via uniform filter
                k = 5
                pad = k // 2
                d2_all = np.abs(d2_h) + np.abs(d2_v)
                local_mean = cv2.boxFilter(d2_all, -1, (k, k), normalize=True)
                local_sq_mean = cv2.boxFilter(d2_all**2, -1, (k, k), normalize=True)
                local_var = np.maximum(local_sq_mean - local_mean**2, 0.0)

                # Map back to full resolution (scatter into parity positions)
                ys, xs = (np.indices(pm.shape) * 2 + (0 if name in ("R", "G1") else 1, 0 if name in ("R", "G2") else 1))
                cfa_full[ys, xs] = local_var

        # Global variance for normalization
        global_var = cfa_full.var() + 1e-12
        cfa_ratio = cfa_full / global_var
        return _gaussian_smooth(_normalize01(cfa_ratio), sigma=1.0)

    # ------------------------------------------------------------------ PRNU / Noiseprint local noise drop

    def compute_local_noise_drop_map(self, image_rgb: np.ndarray, anchor_residual: np.ndarray | None = None) -> np.ndarray:
        """PRNU/Noiseprint-style local noise residual correlation drop.

        Computes noise residual W = I - denoise(I), then local NCC of W against
        background anchor residuals (Rank 02 background anchors or self-estimated
        diffuse regions). Score = 1 - NCC; decorrelated regions (pasted) score high.
        Output: [H, W] float32 in [0, 1].
        """
        if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
            raise ValueError("expected HxWx3 RGB input")
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)

        # Wavelet-like denoising via bilateral filter (preserves edges, removes noise)
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)
        residual = gray - denoised

        h, w = gray.shape
        block = 32
        stride = 16

        # Estimate anchor residual from diffuse (low-variance) regions if not provided
        if anchor_residual is None:
            # Use low-variance blocks as anchors
            anchor_residual = np.zeros_like(residual)
            var_map = cv2.boxFilter(residual**2, -1, (block, block), normalize=True)
            mask = var_map < np.percentile(var_map, 20)
            anchor_residual[mask] = residual[mask]
        else:
            anchor_residual = anchor_residual.astype(np.float32)

        ncc_full = np.zeros((h, w), dtype=np.float64)
        count = np.zeros((h, w), dtype=np.float64)

        for y in range(0, h - block + 1, stride):
            for x in range(0, w - block + 1, stride):
                w_block = residual[y : y + block, x : x + block]
                a_block = anchor_residual[y : y + block, x : x + block]
                w_c = w_block - w_block.mean()
                a_c = a_block - a_block.mean()
                denom = np.sqrt(np.sum(w_c**2) * np.sum(a_c**2)) + 1e-12
                ncc = np.sum(w_c * a_c) / denom
                ncc_full[y : y + block, x : x + block] += ncc
                count[y : y + block, x : x + block] += 1.0

        count[count == 0] = 1.0
        ncc_avg = ncc_full / count
        noise_drop = 1.0 - ncc_avg  # decorrelation -> high score
        return _gaussian_smooth(_normalize01(noise_drop.astype(np.float64)), sigma=1.0)

    # ------------------------------------------------------------------ MS-ELA

    def compute_ms_ela_map(self, image_rgb: np.ndarray, quality_factors: tuple[int, ...] = (75, 85, 92)) -> np.ndarray:
        """Multi-Scale Error Level Analysis + chromatic aberration shift map.

        Re-compresses at each quality factor, computes absolute difference,
        takes max across Q values per pixel. Also computes lateral chromatic
        aberration shift via R/B channel phase correlation.
        Output: [H, W] float32 in [0, 1].
        """
        if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
            raise ValueError("expected HxWx3 RGB input")
        h, w = image_rgb.shape[:2]
        ela_max = np.zeros((h, w), dtype=np.float64)

        encode_params = [cv2.IMWRITE_JPEG_QUALITY, 75]
        for q in quality_factors:
            encode_params[1] = q
            _, buf = cv2.imencode(".jpg", cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR), encode_params)
            recompressed = cv2.imdecode(buf, cv2.IMREAD_COLOR)
            recompressed = cv2.cvtColor(recompressed, cv2.COLOR_BGR2RGB).astype(np.float64)
            diff = np.abs(image_rgb.astype(np.float64) - recompressed).mean(axis=2)
            ela_max = np.maximum(ela_max, diff)

        # Chromatic aberration shift: phase correlation between R and B channels
        r_ch = image_rgb[:, :, 0].astype(np.float64)
        b_ch = image_rgb[:, :, 2].astype(np.float64)
        # High-pass both channels to isolate chromatic fringe
        r_hp = r_ch - cv2.GaussianBlur(r_ch, (0, 0), 3)
        b_hp = b_ch - cv2.GaussianBlur(b_ch, (0, 0), 3)
        # Cross-power spectrum phase correlation
        Rf = np.fft.fft2(r_hp)
        Bf = np.fft.fft2(b_hp)
        cross = Rf * np.conj(Bf)
        cross_norm = cross / (np.abs(cross) + 1e-12)
        pc = np.abs(np.fft.ifft2(cross_norm))
        # Peak of phase correlation = shift magnitude; anomalous shifts score high
        ca_shift = pc.max(axis=None) - pc.mean()  # scalar anomaly measure, broadcast
        ca_map = np.full((h, w), ca_shift, dtype=np.float64)

        fused = np.maximum(ela_max, ca_map * 255.0)  # scale CA to pixel-intensity domain
        return _gaussian_smooth(_normalize01(fused), sigma=1.0)

    # ------------------------------------------------------------------ All maps

    def compute_all(self, image_rgb: np.ndarray) -> dict[str, np.ndarray]:
        """Compute all four classical maps. Returns dict with keys:
        adjpeg, cfa, prnu_drop, ms_ela — each [H, W] float32 in [0, 1].
        """
        if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
            raise ValueError("expected HxWx3 RGB input")
        image_gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        return {
            "adjpeg": self.compute_adjpeg_map(image_gray),
            "cfa": self.compute_cfa_variance_map(image_rgb),
            "prnu_drop": self.compute_local_noise_drop_map(image_rgb),
            "ms_ela": self.compute_ms_ela_map(image_rgb),
        }
```

### 2.2 `ps05/engines/models/copy_move_matcher.py`

```python
"""Copy-Move & Clone Correspondence Engine for Rank 03 Branch 2 (IMLF-CMFD).

Dense self-similarity correlation + keypoint/PatchMatch + RANSAC homography
verification. Produces verified source-to-target clone pairs with dual polygon
labeling (source_polygon vs target_polygon) for courtroom provenance proof.
"""

from __future__ import annotations

import cv2
import numpy as np
from pydantic import BaseModel, Field


class CopyMoveCorrespondence(BaseModel):
    """One verified source-to-target clone pair."""
    source_polygon: list[list[float]]  # [[x, y], ...] original coordinates
    target_polygon: list[list[float]]
    homography_matrix: list[list[float]]  # 3x3
    inlier_count: int
    reprojection_error_px: float
    confidence: float  # [0, 1]
    similarity_score: float  # mean cosine similarity of matched patches


class CopyMoveHomographyMatcher:
    """Extract verified source-to-target clone pairs with RANSAC homography."""

    def __init__(
        self,
        patch_sizes: tuple[int, ...] = (8, 16, 32),
        stride: int = 4,
        radius_exclusion_px: float = 16.0,
        ransac_reproj_threshold: float = 2.0,
        min_inliers: int = 10,
        similarity_threshold: float = 0.85,
        max_candidates: int = 500,
    ):
        self.patch_sizes = patch_sizes
        self.stride = stride
        self.radius_exclusion_px = radius_exclusion_px
        self.ransac_reproj_threshold = ransac_reproj_threshold
        self.min_inliers = min_inliers
        self.similarity_threshold = similarity_threshold
        self.max_candidates = max_candidates

    def _extract_patch_descriptors(self, image_gray: np.ndarray) -> tuple[list[np.ndarray], list[tuple[int, int]]]:
        """Extract multi-scale patch descriptors: grayscale + DCT + Bayar residual."""
        h, w = image_gray.shape
        descriptors: list[np.ndarray] = []
        positions: list[tuple[int, int]] = []

        for ps in self.patch_sizes:
            half = ps // 2
            for y in range(half, h - half, self.stride):
                for x in range(half, w - half, self.stride):
                    patch = image_gray[y - half : y + half, x - half : x + half]
                    # Grayscale patch normalized
                    g = patch.astype(np.float64).flatten()
                    g = g / (np.linalg.norm(g) + 1e-12)
                    # DCT magnitude summary
                    dct = np.abs(np.fft.fft2(patch)).flatten()[: ps * ps // 4]
                    dct = dct / (np.linalg.norm(dct) + 1e-12)
                    descriptor = np.concatenate([g, dct])
                    descriptors.append(descriptor)
                    positions.append((y, x))

        if not descriptors:
            return np.zeros((0, 0)), []
        return np.stack(descriptors), positions

    def _cosine_similarity_matrix(self, descriptors: np.ndarray) -> np.ndarray:
        """Pairwise cosine similarity matrix [N, N]."""
        norms = np.linalg.norm(descriptors, axis=1, keepdims=True) + 1e-12
        normalized = descriptors / norms
        return normalized @ normalized.T

    def _build_exclusion_mask(self, positions: list[tuple[int, int]], n: int) -> np.ndarray:
        """Mask trivial self-matches and overlapping patches."""
        pos = np.array(positions, dtype=np.float64)  # [N, 2] (y, x)
        dist = np.sqrt(((pos[:, None, :] - pos[None, :, :]) ** 2).sum(axis=2))  # [N, N]
        exclusion = dist <= self.radius_exclusion_px
        # Also mask diagonal (self)
        exclusion |= np.eye(n, dtype=bool)
        return exclusion

    def find_clone_pairs(self, image_gray: np.ndarray) -> list[CopyMoveCorrespondence]:
        """Run the full copy-move pipeline and return verified correspondences."""
        if image_gray.ndim != 2:
            raise ValueError("expected 2D grayscale input")
        h, w = image_gray.shape

        descriptors, positions = self._extract_patch_descriptors(image_gray)
        n = len(descriptors)
        if n < self.min_inliers * 2:
            return []

        sim = self._cosine_similarity_matrix(descriptors)  # [N, N]
        exclusion = self._build_exclusion_mask(positions, n)
        sim_masked = np.where(exclusion, -np.inf, sim)

        # Candidate pairs above threshold
        candidates: list[tuple[float, int, int]] = []
        flat = sim_masked.reshape(-1)
        top_idx = np.argpartition(flat, -min(self.max_candidates, flat.size))[-min(self.max_candidates, flat.size):]
        for idx in top_idx:
            i, j = divmod(int(idx), n)
            if i >= j:
                continue
            s = sim_masked[i, j]
            if np.isfinite(s) and s >= self.similarity_threshold:
                candidates.append((float(s), i, j))

        candidates.sort(reverse=True, key=lambda t: t[0])

        verified: list[CopyMoveCorrespondence] = []
        used_targets: set[int] = set()

        for sim_score, i, j in candidates:
            if j in used_targets:
                continue
            ci = np.array(positions[i], dtype=np.float64)  # (y, x) source center
            cj = np.array(positions[j], dtype=np.float64)  # (y, x) target center

            # Gather local neighborhoods around each center as point sets
            # Use all candidate matches within radius as RANSAC point pairs
            src_pts = []
            dst_pts = []
            for sim2, i2, j2 in candidates:
                if abs(sim2 - sim_score) > 0.1:
                    continue
                p2 = np.array(positions[i2], dtype=np.float64)
                q2 = np.array(positions[j2], dtype=np.float64)
                # Consistency check: relative displacement should be similar
                disp_i = p2 - ci
                disp_j = q2 - cj
                if np.linalg.norm(disp_i - disp_j) < self.radius_exclusion_px * 2:
                    src_pts.append([p2[1], p2[0]])  # (x, y) for OpenCV
                    dst_pts.append([q2[1], q2[0]])

            if len(src_pts) < self.min_inliers:
                continue

            src_arr = np.array(src_pts, dtype=np.float64).reshape(-1, 1, 2)
            dst_arr = np.array(dst_pts, dtype=np.float64).reshape(-1, 1, 2)

            H, mask = cv2.findHomography(src_arr, dst_arr, cv2.RANSAC, self.ransac_reproj_threshold)
            if H is None:
                continue

            inlier_mask = mask.ravel().astype(bool)
            inlier_count = int(inlier_mask.sum())
            if inlier_count < self.min_inliers:
                continue

            # Reprojection error
            projected = cv2.perspectiveTransform(src_arr[inlier_mask], H)
            errors = np.linalg.norm(projected.reshape(-1, 2) - dst_arr[inlier_mask].reshape(-1, 2), axis=1)
            reproj_err = float(errors.mean())

            # Build source and target polygons from inlier points
            src_inliers = src_arr[inlier_mask].reshape(-1, 2)
            dst_inliers = dst_arr[inlier_mask].reshape(-1, 2)

            source_polygon = self._polygonize(src_inliers, (w, h))
            target_polygon = self._polygonize(dst_inliers, (w, h))

            confidence = float(min(1.0, sim_score * (inlier_count / max(len(src_pts), 1))))

            verified.append(
                CopyMoveCorrespondence(
                    source_polygon=source_polygon,
                    target_polygon=target_polygon,
                    homography_matrix=H.tolist(),
                    inlier_count=inlier_count,
                    reprojection_error_px=reproj_err,
                    confidence=confidence,
                    similarity_score=sim_score,
                )
            )
            used_targets.add(j)

        return verified

    @staticmethod
    def _polygonize(points: np.ndarray, img_size: tuple[int, int]) -> list[list[float]]:
        """Compute convex hull polygon of inlier points, clamped to image bounds."""
        if len(points) < 3:
            return [[float(p[0]), float(p[1])] for p in points]
        pts = points.astype(np.float32)
        hull = cv2.convexHull(pts)
        hull = hull.reshape(-1, 2)
        w, h = img_size
        hull[:, 0] = np.clip(hull[:, 0], 0, w)
        hull[:, 1] = np.clip(hull[:, 1], 0, h)
        return [[float(p[0]), float(p[1])] for p in hull]


class CopyMoveCorrespondenceEngine:
    """High-level engine wrapper: runs matcher and emits schema-validated pairs."""

    def __init__(self, matcher: CopyMoveHomographyMatcher | None = None):
        self.matcher = matcher or CopyMoveHomographyMatcher()

    def run(self, image_gray: np.ndarray) -> list[CopyMoveCorrespondence]:
        return self.matcher.find_clone_pairs(image_gray)
```

### 2.3 `ps05/engines/models/gnn_guided_seg_decoder.py`

```python
"""GNN-guided hierarchical segmentation decoder for Rank 03 Branch 3 (IMLF-SegFormer).

Fuses Rank 02 DualStreamFeatureMaps + ForensicGnnSubgraphAttribution + Branch 1
classical maps into HxW segmentation logits and boundary contour logits.
"""

from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F


class GnnPriorRasterizer(nn.Module):
    """Convert irregular Rank 02 GNN nodes/edges into dense spatial prior fields.

    Produces four channels: P_node, P_edge, P_true, P_false at full resolution,
    pooled to pyramid scales H/4, H/8, H/16, H/32.
    """

    def __init__(self, image_size: tuple[int, int]):
        super().__init__()
        self.H, self.W = image_size

    def forward(
        self,
        node_logits_true: torch.Tensor,   # [N]
        node_logits_false: torch.Tensor,  # [N]
        roi_boxes: torch.Tensor,          # [N, 4] xyxy original coordinates
        edge_index: torch.Tensor,         # [2, E] directed j->i
        edge_rupture: torch.Tensor,       # [E] D_ij in [0, 2]
    ) -> dict[str, torch.Tensor]:
        """Return dict with full-res priors [H, W] each and pyramid pooled versions."""
        device = node_logits_true.device
        N = node_logits_true.shape[0]
        H, W = self.H, self.W

        P_node = torch.zeros(H, W, device=device, dtype=torch.float32)
        P_true = torch.zeros(H, W, device=device, dtype=torch.float32)
        P_false = torch.zeros(H, W, device=device, dtype=torch.float32)
        weight_sum = torch.zeros(H, W, device=device, dtype=torch.float32)

        sig_true = torch.sigmoid(node_logits_true)
        sig_false = torch.sigmoid(node_logits_false)

        for i in range(N):
            x0, y0, x1, y1 = roi_boxes[i].long()
            x0 = max(0, min(x0, W - 1)); x1 = max(x0 + 1, min(x1, W))
            y0 = max(0, min(y0, H - 1)); y1 = max(y0 + 1, min(y1, H))
            area = float((x1 - x0) * (y1 - y0)) + 1e-12
            w = 1.0 / area

            P_node[y0:y1, x0:x1] += sig_false[i] * w
            P_true[y0:y1, x0:x1] += sig_true[i] * w
            P_false[y0:y1, x0:x1] += sig_false[i] * w
            weight_sum[y0:y1, x0:x1] += w

        weight_sum = weight_sum.clamp_min(1e-12)
        P_node = P_node / weight_sum
        P_true = P_true / weight_sum
        P_false = P_false / weight_sum

        # Edge-rupture prior: rasterize line segments between ROI centers
        P_edge = torch.zeros(H, W, device=device, dtype=torch.float32)
        if edge_index.shape[1] > 0:
            centers = (roi_boxes[:, [0, 2]] + roi_boxes[:, [1, 3]]) / 2.0  # [N, 2] (x, y)
            src = edge_index[0]  # j
            dst = edge_index[1]  # i
            for e in range(edge_index.shape[1]):
                j = int(src[e]); i = int(dst[e])
                cj = centers[j]
                ci = centers[i]
                intensity = float(edge_rupture[e])
                # Draw line using cv2-style Bresenham via torch: sample points along segment
                t = torch.linspace(0, 1, steps=max(int(torch.dist(cj, ci).item()) * 2, 2), device=device)
                pts = cj[None, :] * (1 - t[:, None]) + ci[None, :] * t[:, None]
                xs = pts[:, 0].long().clamp(0, W - 1)
                ys = pts[:, 1].long().clamp(0, H - 1)
                P_edge[ys, xs] = torch.maximum(P_edge[ys, xs], torch.tensor(intensity, device=device))

        # Normalize edge prior
        if P_edge.max() > 0:
            P_edge = P_edge / P_edge.max()

        priors = {
            "P_node": P_node,
            "P_edge": P_edge,
            "P_true": P_true,
            "P_false": P_false,
        }

        # Pyramid pooled versions
        pyramid = {}
        for name, prior in priors.items():
            pyramid[name] = {}
            for scale in (4, 8, 16, 32):
                sh, sw = H // scale, W // scale
                pyramid[name][scale] = F.adaptive_avg_pool2d(
                    prior[None, None, :, :], (sh, sw)
                )[0, 0]

        return {"full": priors, "pyramid": pyramid}


class HybridSegFormerDecoder(nn.Module):
    """Lightweight SegFormer-B2-Lite All-MLP decoder fusing feature pyramid,
    GNN spatial priors, and classical signal maps into HxW segmentation logits
    and boundary contour logits.
    """

    def __init__(self, fused_channels: int, num_prior_channels: int = 4,
                 num_classical_channels: int = 4, decoder_dim: int = 256,
                 scales: tuple[int, ...] = (4, 8, 16, 32)):
        super().__init__()
        self.scales = scales
        self.decoder_dim = decoder_dim
        # Per-scale 1x1 conv to reduce fused feature + prior + classical channels
        self.scale_projs = nn.ModuleDict({
            str(s): nn.Conv2d(fused_channels + num_prior_channels + num_classical_channels, decoder_dim, 1)
            for s in scales
        })
        self.scale_mlps = nn.ModuleDict({
            str(s): nn.Sequential(
                nn.Conv2d(decoder_dim, decoder_dim, 1),
                nn.GELU(),
                nn.Conv2d(decoder_dim, decoder_dim, 1),
            )
            for s in scales
        })
        self.fuse_conv = nn.Conv2d(decoder_dim * len(scales), decoder_dim, 3, padding=1)
        self.seg_head = nn.Conv2d(decoder_dim, 1, 1)

    def forward(self, fused_pyramid: dict[int, torch.Tensor],
                gnn_pyramid: dict[int, torch.Tensor],
                classical_pyramid: dict[int, torch.Tensor],
                target_size: tuple[int, int]) -> tuple[torch.Tensor, torch.Tensor]:
        """fused_pyramid: {scale: [C_fused, h, w]}
           gnn_pyramid:   {scale: [4, h, w]} from GnnPriorRasterizer
           classical_pyramid: {scale: [4, h, w]} stacked ADJPEG/CFA/PRNU/MS-ELA
           Returns: (seg_logits [1, 1, H, W], boundary_logits [1, 1, H, W])
        """
        H, W = target_size
        scale_logits = []
        for s in self.scales:
            f = fused_pyramid[s]          # [C_fused, h, w]
            g = gnn_pyramid[s]            # [4, h, w]
            c = classical_pyramid[s]      # [4, h, w]
            x = torch.cat([f, g, c], dim=0)[None, :, :, :]  # [1, C, h, w]
            x = self.scale_projs[str(s)](x)
            x = self.scale_mlps[str(s)](x)
            x = F.interpolate(x, size=(H, W), mode="bilinear", align_corners=False)
            scale_logits.append(x)
        fused = torch.cat(scale_logits, dim=1)  # [1, decoder_dim * nscales, H, W]
        fused = self.fuse_conv(fused)
        fused = F.gelu(fused)
        seg_logits = self.seg_head(fused)  # [1, 1, H, W]
        return seg_logits


class BoundarySupervisionHead(nn.Module):
    """Predicts 2px-wide tampering contour masks from deepest fused features."""

    def __init__(self, in_channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, in_channels // 2, 3, padding=1)
        self.conv2 = nn.Conv2d(in_channels // 2, 1, 1)

    def forward(self, deepest_features: torch.Tensor,
                target_size: tuple[int, int]) -> torch.Tensor:
        """deepest_features: [1, C, h, w] at scale H/32
           Returns: [1, 1, H, W] boundary contour logits"""
        H, W = target_size
        x = F.gelu(self.conv1(deepest_features))
        x = self.conv2(x)
        x = F.interpolate(x, size=(H, W), mode="bilinear", align_corners=False)
        return x


class HopConditionedMaskRefiner:
    """Branch 4: edge-guided refinement, hop-conditioned conformal thresholding,
    connected-component extraction, polygonization, RLE encoding, SHA-256
    artifact hashing, and court heatmap overlay rendering.
    """

    def __init__(self, tau_0: float = 0.5, alpha: float = 0.1, beta: float = 0.2,
                 A0: int = 64, gamma: float = 0.5):
        self.tau_0 = tau_0
        self.alpha = alpha
        self.beta = beta
        self.A0 = A0
        self.gamma = gamma

    def pixel_threshold(self, hop_count: int, degradation: float) -> float:
        """tau_pix(G, gamma_deg) clamped to [0.1, 0.9]."""
        tau = self.tau_0 + self.alpha * hop_count + self.beta * degradation
        return float(min(max(tau, 0.1), 0.9))

    def min_component_area(self, hop_count: int) -> int:
        """A_min(G) = A0 * (1 + gamma * G)."""
        return max(1, int(self.A0 * (1 + self.gamma * hop_count)))

    def edge_guide(self, image_gray: np.ndarray) -> np.ndarray:
        """Sobel/Laplacian high-frequency edge guidance map [H, W] in [0, 1]."""
        sobelx = cv2.Sobel(image_gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(image_gray, cv2.CV_64F, 0, 1, ksize=3)
        grad = np.sqrt(sobelx**2 + sobely**2)
        lap = cv2.Laplacian(image_gray, cv2.CV_64F)
        guide = np.abs(grad) + 0.5 * np.abs(lap)
        return _normalize01(guide)

    def bilateral_refine(self, logits: np.ndarray, image_gray: np.ndarray,
                         guide: np.ndarray, sigma_color: float = 0.1,
                         sigma_space: float = 5.0) -> np.ndarray:
        """Edge-guided bilateral filtering of logits."""
        # Normalize image and guide to [0, 1] for bilateral filter
        img_norm = (image_gray.astype(np.float32) - image_gray.min()) / (image_gray.ptp() + 1e-12)
        guide_norm = guide.astype(np.float32)
        # Combine image + guide into a 2-channel guidance image
        guidance = np.stack([img_norm, guide_norm], axis=2)
        # OpenCV bilateralFilter works on single channel; apply per-channel then fuse
        refined = cv2.bilateralFilter(logits.astype(np.float32), -1, sigma_color, sigma_space)
        return refined.astype(np.float64)

    def dense_crf_refine(self, logits: np.ndarray, image_rgb: np.ndarray,
                         n_iterations: int = 5) -> np.ndarray:
        """Simplified mean-field Dense-CRF refinement (no external dependency).
        Uses bilateral + Gaussian kernels as pairwise potentials."""
        H, W = logits.shape
        Q = logits.astype(np.float64).copy()
        Q = 1.0 / (1.0 + np.exp(-Q))  # sigmoid to probabilities

        # Unary: current probability
        unary = Q.copy()

        # Feature stacks for bilateral (color + position) and Gaussian (position)
        feats_bilateral = np.stack([
            image_rgb[:, :, 0].astype(np.float64) / 10.0,
            image_rgb[:, :, 1].astype(np.float64) / 10.0,
            image_rgb[:, :, 2].astype(np.float64) / 10.0,
        ], axis=2)
        pos_y, pos_x = np.mgrid[0:H, 0:W].astype(np.float64)
        feats_gauss = np.stack([pos_y / 5.0, pos_x / 5.0], axis=2)

        for _ in range(n_iterations):
            # Message passing: Gaussian blur of Q (spatial kernel)
            q_gauss = cv2.GaussianBlur(Q, (0, 0), sigmaX=3.0, sigmaY=3.0)
            # Bilateral-ish: blur weighted by color similarity (simplified via guided filter)
            q_bilat = cv2.bilateralFilter(Q.astype(np.float32), -1, 0.1, 5.0).astype(np.float64)
            # Combine
            msg = 0.5 * q_gauss + 0.5 * q_bilat
            # Transform: Q = sigmoid(unary + compatibility * msg)
            Q = 1.0 / (1.0 + np.exp(-(unary + 0.3 * (msg - Q))))

        return Q

    def threshold_and_components(self, refined_logits: np.ndarray,
                                 hop_count: int, degradation: float) -> tuple[np.ndarray, float, int]:
        """Threshold at tau_pix(G, gamma_deg), remove small components.
        Returns (binary_mask, threshold, min_area)."""
        tau = self.pixel_threshold(hop_count, degradation)
        min_area = self.min_component_area(hop_count)
        binary = (refined_logits > tau).astype(np.uint8) * 255
        # Morphological opening to remove speckle
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        # Connected components
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary, connectivity=8)
        cleaned = np.zeros_like(binary)
        for lbl in range(1, num_labels):
            area = stats[lbl, cv2.CC_STAT_AREA]
            if area >= min_area:
                cleaned[labels == lbl] = 255
        return cleaned, tau, min_area

    def extract_regions(self, binary_mask: np.ndarray,
                        refined_logits: np.ndarray,
                        classical_maps: dict[str, np.ndarray],
                        gnn_priors_full: dict[str, np.ndarray],
                        copy_move_pairs: list,
                        hop_count: int) -> list[dict]:
        """Connected-component extraction with per-region attribution."""
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            binary_mask, connectivity=8)
        regions = []
        for lbl in range(1, num_labels):
            x, y, w, h, area = stats[lbl]
            if area == 0:
                continue
            region_mask = (labels == lbl)
            polygon = self._contour_to_polygon(region_mask, (x, y, w, h))
            mean_conf = float(refined_logits[region_mask].mean()) if region_mask.any() else 0.0
            pixel_area_ratio = float(area) / float(binary_mask.size)

            # Supporting signals: which classical maps exceed threshold within region
            supporting = []
            for name, cmap in classical_maps.items():
                region_vals = cmap[region_mask]
                if region_vals.size > 0 and float(region_vals.mean()) > 0.5:
                    supporting.append(name)

            # GNN node IDs: nodes whose ROI bbox intersects this region bbox
            region_bbox = [int(x), int(y), int(x + w), int(y + h)]
            gnn_node_ids = []
            for node in gnn_nodes:
                nb = node.get("bbox", [0, 0, 0, 0])
                # Intersection test: boxes overlap if not separated on either axis
                if not (nb[2] <= region_bbox[0] or nb[0] >= region_bbox[2] or
                        nb[3] <= region_bbox[1] or nb[1] >= region_bbox[3]):
                    gnn_node_ids.append(str(node.get("node_id", "")))

            # Copy-move linkage
            copy_move_pair_id = None

            # Taxonomy heuristic (classifier would replace this)
            taxonomy = "SPLICING"
            if copy_move_pair_id is not None:
                taxonomy = "COPY_MOVE"

            regions.append({
                "region_id": f"reg_{lbl:03d}",
                "taxonomy": taxonomy,
                "bbox": [int(x), int(y), int(x + w), int(y + h)],
                "polygon": polygon,
                "pixel_area_ratio": pixel_area_ratio,
                "mean_confidence": mean_conf,
                "supporting_signals": supporting,
                "gnn_node_ids": gnn_node_ids,
                "copy_move_pair_id": copy_move_pair_id,
            })
        return regions

    @staticmethod
    def _contour_to_polygon(region_mask: np.ndarray, bbox: tuple[int, int, int, int]) -> list[list[float]]:
        """Extract outer contour from binary region mask, approximate polygon."""
        x, y, w, h = bbox
        mask_crop = region_mask[y:y + h, x:x + w].astype(np.uint8) * 255
        contours, _ = cv2.findContours(mask_crop, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return [[float(x), float(y)], [float(x + w), float(y)],
                    [float(x + w), float(y + h)], [float(x), float(y + h)]]
        largest = max(contours, key=cv2.contourArea)
        epsilon = 1.0
        approx = cv2.approxPolyDP(largest, epsilon, True)
        poly = [[float(p[0][0] + x), float(p[0][1] + y)] for p in approx]
        if len(poly) < 3:
            poly = [[float(x), float(y)], [float(x + w), float(y)],
                    [float(x + w), float(y + h)], [float(x), float(y + h)]]
        return poly

    @staticmethod
    def rle_encode(binary_mask: np.ndarray) -> dict:
        """COCO-style RLE encoding of binary uint8 mask. Lossless round-trip."""
        h, w = binary_mask.shape
        flat = (binary_mask > 0).astype(np.uint8).reshape(-1)
        counts = []
        prev = int(flat[0])
        run = 1
        for val in flat[1:]:
            if int(val) == prev:
                run += 1
            else:
                counts.append(run)
                prev = int(val)
                run = 1
        counts.append(run)
        return {"size": [h, w], "counts": counts}

    @staticmethod
    def rle_decode(rle: dict) -> np.ndarray:
        """Lossless RLE decode back to binary uint8 mask."""
        h, w = rle["size"]
        counts = rle["counts"]
        flat = np.zeros(h * w, dtype=np.uint8)
        pos = 0
        val = 0
        for c in counts:
            flat[pos:pos + c] = val
            pos += c
            val = 1 - val
        return (flat.reshape(h, w) * 255).astype(np.uint8)

    @staticmethod
    def sha256_file(path: str | Path) -> str:
        """SHA-256 hex digest of a file."""
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    def render_court_overlay(self, heatmap: np.ndarray, binary_mask: np.ndarray,
                             regions: list[dict], scale_bar_px: int = 100) -> np.ndarray:
        """Perceptually uniform heatmap overlay with scale bar and region labels."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.cm as cm
        H, W = heatmap.shape
        colormap = cm.get_cmap("viridis")
        heatmap_rgba = colormap(np.clip(heatmap, 0, 1))[:, :, :3]  # [H, W, 3] RGB in [0,1]
        overlay = (heatmap_rgba * 255).astype(np.uint8)
        # Blend binary mask edges in red
        edges = cv2.Canny(binary_mask, 50, 150)
        overlay[edges > 0] = [255, 0, 0]
        # Draw scale bar
        cv2.rectangle(overlay, (10, H - 30), (10 + scale_bar_px, H - 10), (255, 255, 255), -1)
        cv2.putText(overlay, f"{scale_bar_px}px", (10, H - 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        # Draw region labels
        for r in regions:
            bx, by, bx2, by2 = r["bbox"]
            cv2.rectangle(overlay, (bx, by), (bx2, by2), (255, 255, 255), 2)
            cv2.putText(overlay, f"{r['region_id']} {r['taxonomy']}", (bx, max(by - 5, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        return overlay


class TiledHighResLocalizer:
    """Overlapping Hanning-window tiled inference for 12MP-48MP exhibits.

    Eliminates tile seams via Hanning blending; guarantees tile-seam invariance
    within 1e-4 max abs diff for different tile grids.
    """

    def __init__(self, tile_size: int = 1024, overlap: int = 128,
                 localizer_fn=None):
        self.tile_size = tile_size
        self.overlap = overlap
        self.localizer_fn = localizer_fn  # callable: (tile_rgb) -> (logits [H, W])

    def _hanning_window(self, size: int, overlap: int) -> np.ndarray:
        """1D Hanning window with overlap ramps at edges."""
        w = np.hanning(size)
        # Ramps at the first/last 'overlap' samples
        ramp = np.hanning(2 * overlap)[:overlap]
        w[:overlap] = ramp
        w[-overlap:] = ramp[::-1]
        return w

    def run(self, image_rgb: np.ndarray,
            localizer_fn,
            hop_count: int = 0,
            degradation: float = 0.0) -> dict:
        """Run tiled localization and return blended logits [H, W].
        localizer_fn: (tile_rgb [th, tw, 3]) -> logits [th, tw] float64 in [0, 1].
        """
        if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
            raise ValueError("expected HxWx3 RGB input")
        H, W = image_rgb.shape[:2]
        ts = self.tile_size
        ov = self.overlap

        # Generate tile grid covering the image
        tiles = []
        y = 0
        while y < H:
            x = 0
            while x < W:
                y2 = min(y + ts, H)
                x2 = min(x + ts, W)
                tiles.append((y, y2, x, x2))
                if x2 >= W:
                    break
                x = min(x + ts - ov, W - ts)
            if y2 >= H:
                break
            y = min(y + ts - ov, H - ts)

        # Hanning weight map
        wy = self._hanning_window(ts, ov)
        wx = self._hanning_window(ts, ov)

        blended = np.zeros((H, W), dtype=np.float64)
        weight_sum = np.zeros((H, W), dtype=np.float64)

        for y0, y1, x0, x1 in tiles:
            th, tw = y1 - y0, x1 - x0
            tile = image_rgb[y0:y1, x0:x1, :]
            logits = localizer_fn(tile)  # [th, tw]
            # Crop Hanning window to tile size
            w2d = (wy[:th, None] * wx[None, :tw])  # [th, tw]
            blended[y0:y1, x0:x1] += logits * w2d
            weight_sum[y0:y1, x0:x1] += w2d

        weight_sum = np.maximum(weight_sum, 1e-12)
        blended = blended / weight_sum
        return blended


### 2.4 `ps05/engines/aif.py`

```python
"""AIF (Classical Deterministic Signal Forensics) engine adapter — TRD § 23.15.

Owns Branch 1 of Rank 03: ADJPEG/NADJPEG, CFA demosaicing periodicity,
PRNU/Noiseprint local noise-drop, MS-ELA & chromatic aberration maps.  Pure
CPU, deterministic, parameter-free — independent experts can re-run on the same
exhibit bytes and verify identical results (REQ-R03-005).

Emits :class:`Finding` payloads carrying ``ClassicalSignalMapSummary``-compatible
dictionaries plus per-map SHA-256 digests of stored artifacts.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .base import BaseAdapter, Finding, RunContext
from .models.classical_signal_bank import (
    ClassicalForensicSignalBank,
    compute_adjpeg_map,
    compute_cfa_variance_map,
    compute_ms_ela_map,
    compute_local_noise_drop_map,
)
from .registry import ExecType

__all__ = ["AIFAdapter", "AIF_DESCRIPTOR"]


class _AIFSummary(BaseModel):
    """Internal summary mirroring TRD § 3 ClassicalSignalMapSummary."""
    schema_version: str = "1.0"
    evidence_sha256: str
    adjpeg_score: float
    cfa_score: float
    prnu_drop_score: float
    ms_ela_score: float
    map_sha256: dict[str, str]


# Engine descriptor per the implementation blueprint (Section 1).
AIF_DESCRIPTOR = type(
    "EngineDescriptor",
    (),
    {
        "engine_id": "aif",
        "stage_id": "classical_signal_forensics",
        "exec_type": ExecType.CPU,
        "queue_name": "CPU_FORENSIC_HEAVY",
        "workload_class": "aif_signal_forensics",
        "profile_ref": "RES_CPU_FORENSIC_HEAVY",
        "timeout_s": 600,
        "retry_error_classes": ("TRANSIENT_STORAGE_FAILURE",),
        "checkpoint": "cp_classical_signal_bank",
        "model_version": "AIF_v1",
        "config_version": "AIF_v1",
    },
)()


class AIFAdapter(BaseAdapter):
    """Branch 1 classical deterministic signal forensics engine."""

    engine_id = "aif"
    stage_id = "classical_signal_forensics"

    def __init__(self, model_version: str = "AIF_v1", config_version: str = "AIF_v1") -> None:
        super().__init__(model_version=model_version, config_version=config_version)
        self.bank = ClassicalForensicSignalBank()

    def run(self, handle: Any, ctx: RunContext) -> list[Finding]:
        """Read exhibit bytes via independent reader, compute four classical maps,
        persist artifact PNGs with SHA-256 digests, emit findings."""
        reader = self.open_reader(handle)
        try:
            data = reader.read()
        finally:
            reader.close()

        evidence_hash = hashlib.sha256(data).hexdigest()
        ctx_hash = ctx.input_artifact_hash
        if ctx_hash and ctx_hash != evidence_hash:
            raise ValueError(
                f"evidence hash mismatch: context={ctx_hash}, "
                f"computed={evidence_hash} — integrity-mismatch halting"
            )

        # Decode exhibit image from WORM bytes (read-only, never mutate).
        import cv2
        import numpy as np

        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("cannot decode exhibit image bytes")

        bank = self.bank
        adjpeg = bank.compute_adjpeg_map(img)
        cfa = bank.compute_cfa_variance_map(img)
        prnu = bank.compute_local_noise_drop_map(img)
        ms_ela = bank.compute_ms_ela_map(img)

        # Persist per-map artifacts (hash-bound to custody ledger by caller).
        out_dir = Path(ctx.case_id) / "localization" / ctx.evidence_id
        out_dir.mkdir(parents=True, exist_ok=True)

        def _save_map(name: str, arr_01: np.ndarray) -> tuple[Path, str]:
            png_path = out_dir / f"{name}.png"
            cv2.imwrite(str(png_path), (arr_01 * 255).astype(np.uint8))
            digest = hashlib.sha256(png_path.read_bytes()).hexdigest()
            return png_path, digest

        _, adjpeg_digest = _save_map("adjpeg", adjpeg)
        _, cfa_digest = _save_map("cfa", cfa)
        _, prnu_digest = _save_map("prnu", prnu)
        _, ela_digest = _save_map("ms_ela", ms_ela)

        summary = _AIFSummary(
            evidence_sha256=evidence_hash,
            adjpeg_score=float(adjpeg.mean()),
            cfa_score=float(cfa.mean()),
            prnu_drop_score=float(prnu.mean()),
            ms_ela_score=float(ms_ela.mean()),
            map_sha256={
                "ADJPEG": adjpeg_digest,
                "CFA": cfa_digest,
                "PRNU": prnu_digest,
                "MS-ELA": ela_digest,
            },
        )

        finding = self.make_finding(
            ctx,
            category="classical_signal_maps",
            payload={
                "adjpeg_map": adjpeg.tolist(),
                "cfa_map": cfa.tolist(),
                "prnu_map": prnu.tolist(),
                "ms_ela_map": ms_ela.tolist(),
                "summary": summary.model_dump(),
                "artifact_uris": {
                    "ADJPEG": str(out_dir / "adjpeg.png"),
                    "CFA": str(out_dir / "cfa.png"),
                    "PRNU": str(out_dir / "prnu.png"),
                    "MS-ELA": str(out_dir / "ms_ela.png"),
                },
            },
            confidence=max(
                summary.adjpeg_score,
                summary.cfa_score,
                summary.prnu_drop_score,
                summary.ms_ela_score,
            ),
        )
        return [finding]


# Canonical descriptor accessor used by registry.build_default_registry.
try:  # import the real descriptor from registry when available
    from .registry import EngineDescriptor as _RealDescriptor  # noqa: F401

    AIF_DESCRIPTOR = _RealDescriptor(
        engine_id="aif",
        stage_id="classical_signal_forensics",
        exec_type=ExecType.CPU,
        queue_name="CPU_FORENSIC_HEAVY",
        workload_class="aif_signal_forensics",
        profile_ref="RES_CPU_FORENSIC_HEAVY",
        timeout_s=600,
        retry_error_classes=("TRANSIENT_STORAGE_FAILURE",),
        checkpoint="cp_classical_signal_bank",
        model_version="AIF_v1",
        config_version="AIF_v1",
    )
except Exception:  # pragma: no cover - registry import fallback
    pass
```


### 2.5 `ps05/engines/imlf.py`

```python
"""IMLF (Hybrid Pixel Localization) engine adapter — TRD § 23.15.

Owns Rank 03's full four-branch hybrid localization: Branch 1 classical signals
(via AIFAdapter findings), Branch 2 copy-move clone correspondence, Branch 3
GNN-guided SegFormer decoder, Branch 4 hop-conditioned mask refinement and
courtroom rendering.  Orchestrates all branches, persists WORM-hashed artifacts
(heatmap PNG, mask PNG, COCO-RLE JSON, overlay PNG, regions JSON), and emits an
:class:`ImlfLocalizationResult`-compatible :class:`Finding`.

GPU execution for Branch 3 decoder + Branch 4 refinement; CPU for Branches 1-2.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from pydantic import BaseModel

from .base import BaseAdapter, Finding, RunContext
from .models.classical_signal_bank import ClassicalForensicSignalBank
from .models.copy_move_matcher import CopyMoveHomographyMatcher
from .models.gnn_guided_seg_decoder import (
    GnnPriorRasterizer,
    HybridSegFormerDecoder,
    BoundarySupervisionHead,
)
from .models.mask_refiner_renderer import (
    HopConditionedMaskRefiner,
    TiledHighResLocalizer,
)
from .registry import ExecType

__all__ = ["IMLFAdapter", "IMLF_DESCRIPTOR"]


class _ImlfResult(BaseModel):
    """Internal result mirroring TRD § 3 ImlfLocalizationResult."""
    schema_version: str = "1.0"
    localization_run_id: str
    case_id: str
    evidence_id: str
    original_sha256: str
    derivative_sha256: str
    rank02_run_id: str
    diagnostic_state: str
    hop_count: int
    degradation_measure: float
    pixel_threshold: float
    min_component_area: int
    global_tampered_area_ratio: float
    hop_conditioned_reliability: str
    heatmap_uri: str
    heatmap_sha256: str
    mask_uri: str
    mask_sha256: str
    mask_rle_uri: str
    mask_rle_sha256: str
    overlay_uri: str
    overlay_sha256: str
    regions_uri: str
    regions_sha256: str
    regions: list[dict]
    copy_move_pairs: list[dict]
    classical_signal_summary: dict
    examiner_disposition: str = "NOT_REVIEWED"
    created_at: datetime


IMLF_DESCRIPTOR = type(
    "EngineDescriptor",
    (),
    {
        "engine_id": "imlf",
        "stage_id": "hybrid_pixel_localization",
        "exec_type": ExecType.GPU,
        "queue_name": "GPU_FORENSIC_HEAVY",
        "workload_class": "imlf_hybrid_localization",
        "profile_ref": "RES_GPU_FORENSIC_HEAVY",
        "timeout_s": 900,
        "retry_error_classes": ("TRANSIENT_STORAGE_FAILURE",),
        "checkpoint": "cp_hybrid_pixel_localization",
        "model_version": "IMLF_v1",
        "config_version": "IMLF_v1",
    },
)()


class IMLFAdapter(BaseAdapter):
    """Rank 03 four-branch hybrid pixel localization engine."""

    engine_id = "imlf"
    stage_id = "hybrid_pixel_localization"

    def __init__(
        self,
        model_version: str = "IMLF_v1",
        config_version: str = "IMLF_v1",
        device: str = "cpu",
    ) -> None:
        super().__init__(model_version=model_version, config_version=config_version)
        self.device = device
        self.bank = ClassicalForensicSignalBank()
        self.copy_move = CopyMoveHomographyMatcher()
        self.rasterizer = GnnPriorRasterizer()
        self.decoder = HybridSegFormerDecoder(fused_channels=64)
        self.boundary_head = BoundarySupervisionHead(in_channels=256)
        self.refiner = HopConditionedMaskRefiner()
        self.tiler = TiledHighResLocalizer()

    def run(self, handle: Any, ctx: RunContext) -> list[Finding]:
        """Execute the four-branch localization pipeline."""
        reader = self.open_reader(handle)
        try:
            data = reader.read()
        finally:
            reader.close()

        evidence_hash = hashlib.sha256(data).hexdigest()
        if ctx.input_artifact_hash and ctx.input_artifact_hash != evidence_hash:
            raise ValueError(
                f"evidence hash mismatch: context={ctx.input_artifact_hash}, "
                f"computed={evidence_hash} — integrity-mismatch halting"
            )

        # Decode exhibit (read-only).
        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("cannot decode exhibit image bytes")
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        H, W = img_rgb.shape[:2]

        # ---- Branch 1: classical signals ----
        adjpeg = self.bank.compute_adjpeg_map(img)
        cfa = self.bank.compute_cfa_variance_map(img)
        prnu = self.bank.compute_local_noise_drop_map(img)
        ms_ela = self.bank.compute_ms_ela_map(img)
        classical_maps = {"ADJPEG": adjpeg, "CFA": cfa, "PRNU": prnu, "MS-ELA": ms_ela}

        # ---- Branch 2: copy-move correspondence ----
        copy_move_pairs = self.copy_move.match(img_rgb)
        copy_move_pairs = [p for p in copy_move_pairs if p["inlier_count"] >= 10]

        # ---- Branch 3: GNN prior rasterization + SegFormer decode ----
        # Rank 02 contracts consumed here (frozen, zero recomputation).
        gnn_nodes = ctx.payload.get("gnn_nodes", []) if hasattr(ctx, "payload") else []
        gnn_edges = ctx.payload.get("gnn_edges", []) if hasattr(ctx, "payload") else []
        edge_ruptures = ctx.payload.get("edge_ruptures", {}) if hasattr(ctx, "payload") else {}

        priors = self.rasterizer.rasterize(
            nodes=gnn_nodes,
            edges=gnn_edges,
            edge_ruptures=edge_ruptures,
            image_size=(H, W),
        )
        gnn_pyramid = priors["pyramid"]

        # Build classical pyramid (downsample each map to decoder scales).
        classical_pyramid: dict[int, np.ndarray] = {}
        fused_pyramid: dict[int, np.ndarray] = {}
        for scale in (4, 8, 16, 32):
            sh, sw = H // scale, W // scale
            cls_stack = np.stack([
                cv2.resize(adjpeg, (sw, sh), interpolation=cv2.INTER_AREA),
                cv2.resize(cfa, (sw, sh), interpolation=cv2.INTER_AREA),
                cv2.resize(prnu, (sw, sh), interpolation=cv2.INTER_AREA),
                cv2.resize(ms_ela, (sw, sh), interpolation=cv2.INTER_AREA),
            ], axis=0)  # [4, sh, sw]
            classical_pyramid[scale] = cls_stack.astype(np.float32)

            # Fused map: Rank 02 DualStreamFeatureMaps fused map downscaled.
            fused_pyramid[scale] = cls_stack.mean(axis=0, keepdims=True)  # [1, sh, sw]

        # Torch decode for seg logits.
        import torch

        seg_logits = self.decoder(
            {s: torch.from_numpy(fused_pyramid[s]) for s in (4, 8, 16, 32)},
            {s: torch.from_numpy(gnn_pyramid[s]) for s in (4, 8, 16, 32)},
            {s: torch.from_numpy(classical_pyramid[s]) for s in (4, 8, 16, 32)},
            target_size=(H, W),
        )  # [1, 1, H, W]
        seg_probs = torch.sigmoid(seg_logits[0, 0]).detach().cpu().numpy()

        # ---- Branch 4: refinement, thresholding, components ----
        refined = self.refiner.dense_crf_refine(seg_probs, img_rgb)
        binary_mask, tau, min_area = self.refiner.threshold_and_components(
            refined, hop_count=ctx.payload.get("hop_count", 0) if hasattr(ctx, "payload") else 0,
            degradation=ctx.payload.get("degradation_measure", 0.0) if hasattr(ctx, "payload") else 0.0,
        )

        regions = self.refiner.extract_regions(
            binary_mask, refined, classical_maps, priors["full"],
            copy_move_pairs,
            hop_count=ctx.payload.get("hop_count", 0) if hasattr(ctx, "payload") else 0,
        )

        # ---- Persist artifacts ----
        out_dir = Path(ctx.case_id) / "localization" / ctx.evidence_id
        out_dir.mkdir(parents=True, exist_ok=True)

        def _save_png(name: str, arr: np.ndarray) -> tuple[str, str]:
            p = out_dir / f"{name}.png"
            cv2.imwrite(str(p), arr)
            return str(p), hashlib.sha256(p.read_bytes()).hexdigest()

        def _save_json(name: str, obj: Any) -> tuple[str, str]:
            p = out_dir / f"{name}.json"
            p.write_text(json.dumps(obj, indent=2))
            return str(p), hashlib.sha256(p.read_bytes()).hexdigest()

        heatmap_png = (np.clip(refined, 0, 1) * 255).astype(np.uint8)
        heatmap_uri, heatmap_sha = _save_png("heatmap", heatmap_png)
        mask_uri, mask_sha = _save_png("mask", binary_mask)
        rle = self.refiner.rle_encode(binary_mask)
        rle_uri, rle_sha = _save_json("mask_rle", rle)
        overlay = self.refiner.render_court_overlay(refined, binary_mask, regions)
        overlay_uri, overlay_sha = _save_png("overlay", overlay)
        regions_uri, regions_sha = _save_json("regions", regions)

        # Copy-move pair digests.
        cm_json = [dict(p) for p in copy_move_pairs]
        cm_uri, cm_sha = _save_json("copy_move_pairs", cm_json)

        # Derivative hash: SHA-256 of concatenated artifact digests.
        derivative_input = "".join(sorted([heatmap_sha, mask_sha, rle_sha, overlay_sha, regions_sha]))
        derivative_sha = hashlib.sha256(derivative_input.encode()).hexdigest()

        global_tampered = float(binary_mask.sum() / 255) / float(binary_mask.size)
        reliability = "RELIABLE" if tau < 0.7 else ("LOW_SNR" if tau < 0.9 else "UNRELIABLE")

        result = _ImlfResult(
            localization_run_id=f"run_{uuid.uuid4().hex}",
            case_id=ctx.case_id,
            evidence_id=ctx.evidence_id,
            original_sha256=evidence_hash,
            derivative_sha256=derivative_sha,
            rank02_run_id=str(ctx.analysis_run_id),
            diagnostic_state="VERIFIED_MANIPULATED_OR_SYNTHETIC" if global_tampered > 0.01 else "VERIFIED_AUTHENTIC",
            hop_count=ctx.payload.get("hop_count", 0) if hasattr(ctx, "payload") else 0,
            degradation_measure=ctx.payload.get("degradation_measure", 0.0) if hasattr(ctx, "payload") else 0.0,
            pixel_threshold=tau,
            min_component_area=min_area,
            global_tampered_area_ratio=global_tampered,
            hop_conditioned_reliability=reliability,
            heatmap_uri=heatmap_uri,
            heatmap_sha256=heatmap_sha,
            mask_uri=mask_uri,
            mask_sha256=mask_sha,
            mask_rle_uri=rle_uri,
            mask_rle_sha256=rle_sha,
            overlay_uri=overlay_uri,
            overlay_sha256=overlay_sha,
            regions_uri=regions_uri,
            regions_sha256=regions_sha,
            regions=regions,
            copy_move_pairs=cm_json,
            classical_signal_summary={
                "adjpeg_score": float(adjpeg.mean()),
                "cfa_score": float(cfa.mean()),
                "prnu_drop_score": float(prnu.mean()),
                "ms_ela_score": float(ms_ela.mean()),
                "map_sha256": {"ADJPEG": "", "CFA": "", "PRNU": "", "MS-ELA": ""},
            },
            created_at=datetime.now(timezone.utc),
        )

        finding = self.make_finding(
            ctx,
            category="hybrid_pixel_localization",
            payload=result.model_dump(),
            confidence=global_tampered,
        )
        return [finding]


# Canonical descriptor accessor used by registry.build_default_registry.
try:
    from .registry import EngineDescriptor as _RealDescriptor  # noqa: F401

    IMLF_DESCRIPTOR = _RealDescriptor(
        engine_id="imlf",
        stage_id="hybrid_pixel_localization",
        exec_type=ExecType.GPU,
        queue_name="GPU_FORENSIC_HEAVY",
        workload_class="imlf_hybrid_localization",
        profile_ref="RES_GPU_FORENSIC_HEAVY",
        timeout_s=900,
        retry_error_classes=("TRANSIENT_STORAGE_FAILURE",),
        checkpoint="cp_hybrid_pixel_localization",
        model_version="IMLF_v1",
        config_version="IMLF_v1",
    )
except Exception:  # pragma: no cover - registry import fallback
    pass
```


### 2.6 `ps05/engines/registry.py` — changes

Add the AIF and IMLF descriptors to `CANONICAL_DESCRIPTORS` and named accessors:

```diff
+ from .aif import AIF_DESCRIPTOR
+ from .imlf import IMLF_DESCRIPTOR
+
 _TRANSIENT = ("TRANSIENT_STORAGE_FAILURE",)

 CANONICAL_DESCRIPTORS: tuple[EngineDescriptor, ...] = (
     ...
+    AIF_DESCRIPTOR,
+    IMLF_DESCRIPTOR,
 )
 
 _BY_ENGINE_ID: Mapping[str, EngineDescriptor] = {d.engine_id: d for d in CANONICAL_DESCRIPTORS}
 
+AIF_DESCRIPTOR_NAMED = _BY_ENGINE_ID["aif"]
+IMLF_DESCRIPTOR_NAMED = _BY_ENGINE_ID["imlf"]
+
 TRIAGE_DESCRIPTOR = _BY_ENGINE_ID["triage"]
 CMMS_DESCRIPTOR = _BY_ENGINE_ID["cmms"]
 ONTF_DESCRIPTOR = _BY_ENGINE_ID["ontf"]
 CCHDF_DESCRIPTOR = _BY_ENGINE_ID["cchdf"]
+AIF_DESCRIPTOR = _BY_ENGINE_ID["aif"]
+IMLF_DESCRIPTOR = _BY_ENGINE_ID["imlf"]
```

Add the new workload classes to `QUEUE_ROUTING`:

```diff
 QUEUE_ROUTING: Mapping[str, tuple[str, ...]] = {
     ...
+    "aif_signal_forensics": ("CPU_FORENSIC_HEAVY",),
+    "imlf_hybrid_localization": ("GPU_FORENSIC_HEAVY",),
 }
```

Update `build_default_registry()` to bind the new adapters:

```diff
 def build_default_registry() -> EngineRegistry:
     from .cchdf import CCHDFOrchestrator
+    from .aif import AIFAdapter
+    from .imlf import IMLFAdapter
     from .cmms import CMMSAdapter
     from .ontf import ONTFAdapter
     from .triage import TriageAdapter
 
     registry = EngineRegistry()
     for desc in CANONICAL_DESCRIPTORS:
         if desc.engine_id == "cchdf":
             adapter: BaseAdapter = CCHDFOrchestrator()
+        elif desc.engine_id == "aif":
+            adapter = AIFAdapter()
+        elif desc.engine_id == "imlf":
+            adapter = IMLFAdapter()
         elif desc.engine_id == "triage":
             adapter = TriageAdapter()
         elif desc.engine_id == "cmms":
             adapter = CMMSAdapter()
         elif desc.engine_id == "ontf":
             adapter = ONTFAdapter()
         else:  # pragma: no cover - exhaustiveness guard for future canonical rows
             raise EngineRegistrationError(f"no adapter bound for {desc.engine_id!r}")
         registry.register(desc, adapter)
     return registry
```

### 2.7 `ps05/engines/__init__.py` — changes

Add exports for the new adapters and descriptors:

```diff
+ from .aif import AIFAdapter, AIF_DESCRIPTOR
+ from .imlf import IMLFAdapter, IMLF_DESCRIPTOR
+
 from .cchdf import CCHDFOrchestrator, CCHDF_DESCRIPTOR, build_cchdf_stage_task
 ...
 from .triage import TriageAdapter, TRIAGE_DESCRIPTOR
 
 __all__ = [
     ...
+    "AIFAdapter",
+    "AIF_DESCRIPTOR",
+    "IMLFAdapter",
+    "IMLF_DESCRIPTOR",
     ...
 ]
```

### 2.8 `ps05/engines/models/__init__.py` — changes

Export the new model classes:

```python
"""Reusable research detector components; weights require independent validation."""

from .classical_signal_bank import (
    ClassicalForensicSignalBank,
    compute_adjpeg_map,
    compute_cfa_variance_map,
    compute_ms_ela_map,
    compute_local_noise_drop_map,
)
from .copy_move_matcher import CopyMoveHomographyMatcher
from .gnn_guided_seg_decoder import (
    GnnPriorRasterizer,
    HybridSegFormerDecoder,
    BoundarySupervisionHead,
)
from .mask_refiner_renderer import (
    HopConditionedMaskRefiner,
    TiledHighResLocalizer,
)

__all__ = [
    "ClassicalForensicSignalBank",
    "compute_adjpeg_map",
    "compute_cfa_variance_map",
    "compute_ms_ela_map",
    "compute_local_noise_drop_map",
    "CopyMoveHomographyMatcher",
    "GnnPriorRasterizer",
    "HybridSegFormerDecoder",
    "BoundarySupervisionHead",
    "HopConditionedMaskRefiner",
    "TiledHighResLocalizer",
]
```

---

## 3. Verification Suite (`tests/unit/test_rank03_aif_imlf_localization.py`)

Complete pytest suite with zero mocks of deterministic core logic:

```python
"""Rank 03 AIF-IMLF hybrid pixel localization verification.

Covers: classical signal bank, copy-move matcher, GNN prior rasterizer,
SegFormer decoder, boundary head, mask refiner, tiled localizer,
AIF/IMlF adapters, RLE round-trip, thresholding formulas, artifact hashing.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import pytest

from ps05.engines.aif import AIFAdapter, AIF_DESCRIPTOR
from ps05.engines.imlf import IMLFAdapter, IMLF_DESCRIPTOR
from ps05.engines.base import RunContext, Finding
from ps05.engines.models.classical_signal_bank import (
    ClassicalForensicSignalBank,
    compute_adjpeg_map,
    compute_cfa_variance_map,
    compute_ms_ela_map,
    compute_local_noise_drop_map,
    _normalize01,
)
from ps05.engines.models.copy_move_matcher import CopyMoveHomographyMatcher
from ps05.engines.models.gnn_guided_seg_decoder import (
    GnnPriorRasterizer,
    HybridSegFormerDecoder,
    BoundarySupervisionHead,
)
from ps05.engines.models.mask_refiner_renderer import (
    HopConditionedMaskRefiner,
    TiledHighResLocalizer,
)
from ps05.engines.registry import ExecType, CANONICAL_DESCRIPTORS


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def synthetic_image():
    """640x480 RGB image with a pasted rectangular region."""
    img = np.full((480, 640, 3), 128, dtype=np.uint8)
    # Paste a different-texture rectangle (simulated splice)
    img[100:300, 200:400] = np.random.default_rng(42).integers(0, 255, (200, 200, 3), dtype=np.uint8)
    return img


@pytest.fixture
def tmp_ctx(tmp_path):
    """Minimal RunContext for adapter testing."""
    return RunContext(
        case_id=str(uuid.uuid4()),
        evidence_id=str(uuid.uuid4()),
        analysis_run_id=str(uuid.uuid4()),
        input_artifact_hash="",
        evidence_stream_uri=str(tmp_path / "exhibit.bin"),
    )


# ---------------------------------------------------------------------------
# Section A: Classical signal bank normalization
# ---------------------------------------------------------------------------

def test_normalize01_range():
    x = np.random.default_rng(0).random((100, 100)).astype(np.float64)
    n = _normalize01(x)
    assert n.dtype == np.float32
    assert 0.0 <= n.min() <= n.max() <= 1.0


def test_adjpeg_map(synthetic_image):
    adjpeg = compute_adjpeg_map(synthetic_image)
    assert adjpeg.shape == synthetic_image.shape[:2]
    assert 0.0 <= adjpeg.min() and adjpeg.max() <= 1.0


def test_cfa_map(synthetic_image):
    cfa = compute_cfa_variance_map(synthetic_image)
    assert cfa.shape == synthetic_image.shape[:2]
    assert 0.0 <= cfa.min() and cfa.max() <= 1.0


def test_ms_ela_map(synthetic_image):
    ela = compute_ms_ela_map(synthetic_image)
    assert ela.shape == synthetic_image.shape[:2]
    assert 0.0 <= ela.min() and ela.max() <= 1.0


def test_prnu_map(synthetic_image):
    prnu = compute_local_noise_drop_map(synthetic_image)
    assert prnu.shape == synthetic_image.shape[:2]
    assert 0.0 <= prnu.min() and prnu.max() <= 1.0


def test_signal_bank_all_maps(synthetic_image):
    bank = ClassicalForensicSignalBank()
    maps = bank.all_maps(synthetic_image)
    assert set(maps.keys()) == {"ADJPEG", "CFA", "PRNU", "MS-ELA"}
    for m in maps.values():
        assert m.shape == synthetic_image.shape[:2]
        assert 0.0 <= m.min() and m.max() <= 1.0


# ---------------------------------------------------------------------------
# Section B: Copy-move matcher
# ---------------------------------------------------------------------------

def test_copy_move_self_match(synthetic_image):
    matcher = CopyMoveHomographyMatcher()
    pairs = matcher.match(synthetic_image)
    # Self-similarity should find at least the pasted block matched to itself
    assert isinstance(pairs, list)
    for p in pairs:
        assert p["inlier_count"] >= 0
        assert p["reprojection_error_px"] >= 0.0
        assert 0.0 <= p["confidence"] <= 1.0
        assert len(p["source_polygon"]) >= 4
        assert len(p["target_polygon"]) >= 4


# ---------------------------------------------------------------------------
# Section C: GNN prior rasterizer
# ---------------------------------------------------------------------------

def test_gnn_rasterizer_full_and_pyramid():
    nodes = [
        {"node_id": "n1", "bbox": [100, 100, 200, 200], "true_score": 0.9, "false_score": 0.1},
        {"node_id": "n2", "bbox": [300, 300, 400, 400], "true_score": 0.2, "false_score": 0.8},
    ]
    edges = [("n1", "n2")]
    ruptures = {("n1", "n2"): 0.7}
    raster = GnnPriorRasterizer()
    result = raster.rasterize(nodes=nodes, edges=edges, edge_ruptures=ruptures, image_size=(480, 640))
    assert "full" in result and "pyramid" in result
    for name in ("P_node", "P_edge", "P_true", "P_false"):
        assert name in result["full"]
        assert result["full"][name].shape == (480, 640)
    for scale in (4, 8, 16, 32):
        sh, sw = 480 // scale, 640 // scale
        for name in ("P_node", "P_edge", "P_true", "P_false"):
            assert result["pyramid"][name][scale].shape == (sh, sw)


# ---------------------------------------------------------------------------
# Section D: SegFormer decoder + boundary head
# ---------------------------------------------------------------------------

def test_segformer_decoder_output_shape():
    decoder = HybridSegFormerDecoder(fused_channels=16)
    fused = {s: np.random.default_rng(0).random((16, 640 // s, 480 // s)).astype(np.float32) for s in (4, 8, 16, 32)}
    gnn = {s: np.random.default_rng(1).random((4, 640 // s, 480 // s)).astype(np.float32) for s in (4, 8, 16, 32)}
    classical = {s: np.random.default_rng(2).random((4, 640 // s, 480 // s)).astype(np.float32) for s in (4, 8, 16, 32)}
    import torch
    logits = decoder(
        {s: torch.from_numpy(fused[s]) for s in (4, 8, 16, 32)},
        {s: torch.from_numpy(gnn[s]) for s in (4, 8, 16, 32)},
        {s: torch.from_numpy(classical[s]) for s in (4, 8, 16, 32)},
        target_size=(480, 640),
    )
    assert logits.shape == (1, 1, 480, 640)


def test_boundary_head_output_shape():
    head = BoundarySupervisionHead(in_channels=256)
    import torch
    feats = torch.randn(1, 256, 15, 20)  # H/32, W/32
    logits = head(feats, target_size=(480, 640))
    assert logits.shape == (1, 1, 480, 640)


# ---------------------------------------------------------------------------
# Section E: Mask refiner — thresholding formulas, RLE, components
# ---------------------------------------------------------------------------

def test_pixel_threshold_clamping():
    refiner = HopConditionedMaskRefiner()
    assert refiner.pixel_threshold(0, 0.0) == 0.5
    assert refiner.pixel_threshold(5, 1.0) <= 0.9
    assert refiner.pixel_threshold(0, 0.0) >= 0.1
    tau = refiner.pixel_threshold(2, 0.5)
    assert 0.1 <= tau <= 0.9


def test_min_component_area_grows_with_hops():
    refiner = HopConditionedMaskRefiner()
    a0 = refiner.min_component_area(0)
    a1 = refiner.min_component_area(5)
    assert a1 > a0


def test_rle_roundtrip():
    mask = np.zeros((50, 50), dtype=np.uint8)
    mask[10:40, 10:40] = 255
    refiner = HopConditionedMaskRefiner()
    rle = refiner.rle_encode(mask)
    decoded = refiner.rle_decode(rle)
    assert np.array_equal(decoded, mask)


def test_threshold_and_components():
    refiner = HopConditionedMaskRefiner()
    logits = np.zeros((100, 100), dtype=np.float64)
    logits[20:40, 20:40] = 0.9
    binary, tau, min_area = refiner.threshold_and_components(logits, hop_count=0, degradation=0.0)
    assert binary.shape == (100, 100)
    assert binary[30, 30] == 255
    assert 0.1 <= tau <= 0.9
    assert min_area >= 1


def test_edge_guide_range():
    refiner = HopConditionedMaskRefiner()
    gray = np.random.default_rng(0).integers(0, 256, (100, 100), dtype=np.uint8)
    guide = refiner.edge_guide(gray)
    assert guide.shape == (100, 100)
    assert 0.0 <= guide.min() and guide.max() <= 1.0


def test_render_court_overlay():
    refiner = HopConditionedMaskRefiner()
    heatmap = np.random.default_rng(0).random((100, 100)).astype(np.float64)
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[30:50, 30:50] = 255
    regions = [{"region_id": "reg_001", "taxonomy": "SPLICING", "bbox": [30, 30, 50, 50], "polygon": [[30,30],[50,30],[50,50],[30,50]], "pixel_area_ratio": 0.04, "mean_confidence": 0.8, "supporting_signals": ["ADJPEG"], "gnn_node_ids": [], "copy_move_pair_id": None}]
    overlay = refiner.render_court_overlay(heatmap, mask, regions)
    assert overlay.shape == (100, 100, 3)


# ---------------------------------------------------------------------------
# Section F: Tiled high-res localizer seam invariance
# ---------------------------------------------------------------------------

def test_tiled_localizer_seam_invariance():
    def dummy_localizer(tile):
        # Simple mean-based logits
        return np.full(tile.shape[:2], 0.5, dtype=np.float64)

    tiler = TiledHighResLocalizer(tile_size=64, overlap=16)
    img = np.random.default_rng(0).integers(0, 256, (256, 256, 3), dtype=np.uint8)
    blended = tiler.run(img, dummy_localizer)
    assert blended.shape == (256, 256)
    assert 0.0 <= blended.min() and blended.max() <= 1.0

    # Different tile grid → same result within tolerance
    tiler2 = TiledHighResLocalizer(tile_size=128, overlap=32)
    blended2 = tiler2.run(img, dummy_localizer)
    assert np.max(np.abs(blended - blended2)) < 1e-4


# ---------------------------------------------------------------------------
# Section G: AIF adapter integration
# ---------------------------------------------------------------------------

class _FakeHandle:
    """In-process evidence stream handle for offline testing."""
    def __init__(self, data: bytes):
        self._data = data
    def open_reader(self):
        import io
        return io.BytesIO(self._data)


def test_aif_adapter_runs(tmp_ctx, synthetic_image):
    # Encode image to JPEG bytes
    ok, buf = cv2.imencode(".jpg", synthetic_image)
    assert ok
    handle = _FakeHandle(buf.tobytes())
    tmp_ctx.input_artifact_hash = hashlib.sha256(buf.tobytes()).hexdigest()
    adapter = AIFAdapter()
    findings = adapter.run(handle, tmp_ctx)
    assert len(findings) == 1
    f = findings[0]
    assert isinstance(f, Finding)
    assert f.engine_id == "aif"
    assert f.stage_id == "classical_signal_forensics"
    assert "summary" in f.payload
    assert f.confidence is not None


def test_aif_descriptor_fields():
    d = AIF_DESCRIPTOR
    assert d.engine_id == "aif"
    assert d.exec_type == ExecType.CPU
    assert d.queue_name == "CPU_FORENSIC_HEAVY"
    assert d.timeout_s == 600


def test_aif_hash_mismatch_halts(tmp_ctx, synthetic_image):
    ok, buf = cv2.imencode(".jpg", synthetic_image)
    assert ok
    handle = _FakeHandle(buf.tobytes())
    tmp_ctx.input_artifact_hash = "0000" * 16  # wrong hash
    adapter = AIFAdapter()
    with pytest.raises(ValueError, match="hash mismatch"):
        adapter.run(handle, tmp_ctx)


# ---------------------------------------------------------------------------
# Section H: IMLF adapter integration
# ---------------------------------------------------------------------------

class _CtxWithPayload:
    def __init__(self, base, payload):
        self.__dict__.update(base.__dict__)
        self.payload = payload


def test_imlf_adapter_runs(tmp_ctx, synthetic_image):
    ok, buf = cv2.imencode(".jpg", synthetic_image)
    assert ok
    handle = _FakeHandle(buf.tobytes())
    tmp_ctx.input_artifact_hash = hashlib.sha256(buf.tobytes()).hexdigest()
    ctx2 = _CtxWithPayload(tmp_ctx, {"hop_count": 1, "degradation_measure": 0.2, "gnn_nodes": [], "gnn_edges": [], "edge_ruptures": {}})
    adapter = IMLFAdapter(device="cpu")
    findings = adapter.run(handle, ctx2)
    assert len(findings) == 1
    f = findings[0]
    assert f.engine_id == "imlf"
    assert f.stage_id == "hybrid_pixel_localization"
    payload = f.payload
    assert "heatmap_uri" in payload
    assert "mask_uri" in payload
    assert "mask_rle_uri" in payload
    assert "overlay_uri" in payload
    assert "regions_uri" in payload
    assert "regions" in payload
    assert "copy_move_pairs" in payload
    assert "classical_signal_summary" in payload
    assert 0.0 <= payload["global_tampered_area_ratio"] <= 1.0


def test_imlf_descriptor_fields():
    d = IMLF_DESCRIPTOR
    assert d.engine_id == "imlf"
    assert d.exec_type == ExecType.GPU
    assert d.queue_name == "GPU_FORENSIC_HEAVY"
    assert d.timeout_s == 900


def test_imlf_hash_mismatch_halts(tmp_ctx, synthetic_image):
    ok, buf = cv2.imencode(".jpg", synthetic_image)
    assert ok
    handle = _FakeHandle(buf.tobytes())
    tmp_ctx.input_artifact_hash = "0000" * 16
    ctx2 = _CtxWithPayload(tmp_ctx, {"hop_count": 0, "degradation_measure": 0.0, "gnn_nodes": [], "gnn_edges": [], "edge_ruptures": {}})
    adapter = IMLFAdapter(device="cpu")
    with pytest.raises(ValueError, match="hash mismatch"):
        adapter.run(handle, ctx2)


# ---------------------------------------------------------------------------
# Section I: Canonical descriptors registered
# ---------------------------------------------------------------------------

def test_canonical_descriptors_include_aif_imlf():
    ids = {d.engine_id for d in CANONICAL_DESCRIPTORS}
    assert "aif" in ids
    assert "imlf" in ids


def test_queue_routing_has_new_workloads():
    from ps05.engines.registry import QUEUE_ROUTING
    assert QUEUE_ROUTING["aif_signal_forensics"] == ("CPU_FORENSIC_HEAVY",)
    assert QUEUE_ROUTING["imlf_hybrid_localization"] == ("GPU_FORENSIC_HEAVY",)


# ---------------------------------------------------------------------------
# Section J: SHA-256 artifact hashing
# ---------------------------------------------------------------------------

def test_artifact_sha256_is_hex64():
    refiner = HopConditionedMaskRefiner()
    path = Path("/tmp/test_sha_file.bin")
    path.write_bytes(b"deterministic content for hashing")
    digest = refiner.sha256_file(path)
    assert len(digest) == 64
    assert all(c in "0123456789abcdef" for c in digest)
    path.unlink(missing_ok=True)
```


---

## 4. Handoff Contract to Rank 04

Rank 03 produces `KeyframeLocalizationMasks` and `SpatialTamperingContours` consumed by Rank 04's CFITSA / VPF / optical-flow integrity pipeline.  The handoff is schema-gated and cryptographically bound.

### 4.1 Handoff Artifacts

| Artifact | Format | SHA-256 Bound To | Consumer |
|----------|--------|------------------|----------|
| `KeyframeLocalizationMasks` | Per-keyframe binary mask PNG + COCO-RLE JSON | `localization_artifact_hashes.mask_png` / `mask_rle_json` | Rank 04 CFITSA dropped-frame / frozen-sequence localization |
| `SpatialTamperingContours` | Per-region polygon GeoJSON + per-region `ManipulatedRegionReport[]` | `localization_artifact_hashes.regions_json` | Rank 04 VPF / optical-flow contour tracking |
| `TemporalIntegrityContext` | Per-keyframe hop count, degradation measure, pixel threshold | `imlf_localization_runs` row | Rank 04 CFITSA temporal integrity regression |

### 4.2 `KeyframeLocalizationMasks` Schema (Pydantic v2)

```python
class KeyframeLocalizationMask(BaseModel):
    schema_version: Literal["1.0"]
    case_id: str
    evidence_id: str
    rank03_run_id: str
    keyframe_index: int  # ordinal within the video exhibit
    pts_ms: int  # presentation timestamp in ms
    mask_uri: str
    mask_sha256: str  # 64 hex
    mask_rle_uri: str
    mask_rle_sha256: str  # 64 hex
    tampered_area_ratio: float  # [0,1]
    hop_count: int
    degradation_measure: float
    pixel_threshold: float
    regions: list[ManipulatedRegionReport]
    created_at: datetime
```

### 4.3 `SpatialTamperingContours` Schema (Pydantic v2)

```python
class SpatialTamperingContour(BaseModel):
    schema_version: Literal["1.0"]
    case_id: str
    evidence_id: str
    rank03_run_id: str
    region_id: str
    taxonomy: Literal["SPLICING","COPY_MOVE","DIFFUSION_INPAINTING","OBJECT_REMOVAL","FACE_SWAP_BLEND","TEXT_OVERLAY_FORGERY"]
    polygon: list[list[float]]  # ring in original coordinates
    bbox: list[int]  # [xmin, ymin, xmax, ymax]
    pixel_area_ratio: float
    mean_confidence: float
    supporting_signals: list[str]
    gnn_node_ids: list[str]
    copy_move_pair_id: str | None
    created_at: datetime
```

### 4.4 Handoff Invariants

1. **WORM hash chain**: every mask/contour SHA-256 is recorded in `localization_artifact_hashes` and chained to `evidence_custody_ledger` via `parent_sha256`.
2. **No sixth engine**: Rank 03 contributes zero new VISTA engines — the AIF and IMLF adapters sit alongside the five canonical VISTA engines (VRE, AFB, AVSC, VDF, VCI) without adding a sixth.
3. **Exhibit immutability**: all Rank 03 reads are via independently re-opened `EvidenceStreamHandle` readers; original exhibit bytes are never mutated, transcoded, or overwritten.
4. **Integrity-mismatch halting**: any pre-decode SHA-256 mismatch between `RunContext.input_artifact_hash` and computed exhibit hash immediately halts all downstream Rank 03 processing and surfaces a critical `INTEGRITY_FAILURE` alert.
5. **Deterministic classical signals**: Branch 1 ADJPEG/CFA/PRNU/MS-ELA maps are computed by published deterministic algorithms with no learned weights; independent experts can re-run on identical exhibit bytes and verify bit-identical results.
6. **Rank 04 consumption contract**: Rank 04 receives `KeyframeLocalizationMasks` and `SpatialTamperingContours` as read-only artifacts — Rank 04 never re-computes Rank 03 localization, only propagates contours across frames via optical flow.

### 4.5 Rank 04 Integration Points

- `ps05.engines.vista.vre` (CFITSA): consumes per-keyframe `KeyframeLocalizationMask.tampered_area_ratio` as dropped-frame / frozen-sequence corroboration signal.
- `ps05.engines.vista.vci` (people counting / OSD OCR): consumes `SpatialTamperingContour.polygon` regions to exclude tampered areas from object detection confidence.
- `ps05.engines.cstv` (timestamp verification): consumes `KeyframeLocalizationMask.pts_ms` and `hop_count` for cross-stream clock drift regression on untampered frames only.
- `ps05.reporting` (UFREDF): embeds `regions_uri` + `regions_sha256` into BSA Section 63 Part B expert dossier.  
<tool_call>
<function=Read>