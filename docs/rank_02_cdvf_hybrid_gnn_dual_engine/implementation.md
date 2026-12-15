# Rank 02 executable reference and integration gates

## Integration blueprint

The complete source listings below are synchronized with the repository files. Models are reusable research components owned by the primary detector subsystem; the arbiter is a supervisory CDVF reference. The canonical engine registry is intentionally unchanged because TRD section 11.B forbids replacing the primary detectors with CDVF. Production registration needs an adapter that consumes already verified findings, resource descriptors, timeout/retry classes, checkpoint lifecycle and provenance-complete `Finding` outputs.

`DualTrueFalseVerificationSystem` accepts precomputed crops and boxes, not raw exhibits. VRE alone decodes video. The proposer is a separate untrained component; its proposals need original-coordinate transforms and global/background anchors before being passed to the crop extractor. Graph construction currently uses only spatial crop nodes and a complete directed edge list; temporal, audio and hop-context observations are not fabricated when absent. Both heads share embeddings; their Python calls do not imply parallel CUDA streams.

The arbiter consumes externally calibrated three-class probabilities, Rank 01 degradation context and upstream scope flags. Its fit operation estimates a split-conformal quantile from held-out scores. It does not train the neural model or fit Platt/temperature transforms, and its in-memory calibration map is not a signed durable registry. A production service must verify model hashes, enrolled calibration manifests and case authorization before setting `weights_verified=True`.

## Complete runnable source

### ps05/engines/models/dual_stream_extractor.py

```python
"""Differentiable residual and spectral reference backbone."""

import math

import torch
from torch import nn
from torch.nn import functional as F


class BayarConv2d(nn.Module):
    def __init__(self, channels=3, outputs=8):
        super().__init__()
        self.weight = nn.Parameter(torch.randn(outputs, channels, 5, 5) * 0.01)
        mask = torch.ones(5, 5)
        mask[2, 2] = 0
        self.register_buffer("mask", mask)

    def constrained_weight(self):
        w = self.weight * self.mask
        w = (w - w.sum((-1, -2), keepdim=True) / 24) * self.mask + self.mask / 24
        return w - (1 - self.mask)

    def forward(self, x):
        return F.conv2d(x, self.constrained_weight(), padding=2)


class SrmResidualFilterBank(nn.Module):
    """Fixed finite-difference bank; not the published canonical 30-filter SRM bank."""

    def __init__(self):
        super().__init__()
        kernels = torch.zeros(8, 1, 3, 3)
        for k, (r, c) in enumerate(
            ((0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2))
        ):
            kernels[k, 0, 1, 1] = -1
            kernels[k, 0, r, c] = 1
        self.register_buffer("kernels", kernels)

    def forward(self, x):
        return F.conv2d(x.mean(1, keepdim=True), self.kernels, padding=1)


class DctFftFrequencyStream(nn.Module):
    def __init__(self, dim=32):
        super().__init__()
        u = torch.arange(8).float()[:, None]
        v = torch.arange(8).float()[None, :]
        dct = torch.cos(math.pi * (2 * v + 1) * u / 16) * math.sqrt(2 / 8)
        dct[0] /= math.sqrt(2)
        self.register_buffer("dct", dct)
        self.project = nn.Linear(70, dim)

    def forward(self, x):
        gray = x.mean(1)
        blocks = gray.unfold(1, 8, 8).unfold(2, 8, 8)
        coeff = self.dct @ blocks @ self.dct.T
        d = coeff.abs().mean((1, 2)).flatten(1)
        spectrum = torch.fft.rfft2(gray, norm="ortho")
        amp = spectrum.abs()
        unit = spectrum / amp.clamp_min(1e-8)
        a, b, c, e = (
            gray[:, 0::2, 0::2],
            gray[:, 0::2, 1::2],
            gray[:, 1::2, 0::2],
            gray[:, 1::2, 1::2],
        )
        wave = torch.stack(((a - b + c - e) / 2, (a + b - c - e) / 2, (a - b - c + e) / 2), 1)
        stats = torch.cat(
            (
                torch.log1p(amp).mean((1, 2))[:, None],
                unit.real.mean((1, 2))[:, None],
                unit.imag.mean((1, 2))[:, None],
                wave.abs().mean((2, 3)),
            ),
            1,
        )
        return self.project(torch.cat((d, stats), 1))


class FreqSpatialCrossAttention(nn.Module):
    def __init__(self, dim=32):
        super().__init__()
        self.attention = nn.MultiheadAttention(dim, 4, batch_first=True)
        self.norm = nn.LayerNorm(dim)

    def forward(self, spatial, frequency):
        tokens = torch.stack((spatial, frequency), 1)
        mixed, _ = self.attention(tokens, tokens, tokens, need_weights=False)
        return self.norm(tokens + mixed).mean(1)


class DualStreamFreqSpatialExtractor(nn.Module):
    def __init__(self, dim=32):
        super().__init__()
        self.bayar = BayarConv2d()
        self.residual = SrmResidualFilterBank()
        self.spatial = nn.Sequential(
            nn.Conv2d(16, dim, 3, stride=2, padding=1),
            nn.GELU(),
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
        )
        self.frequency = DctFftFrequencyStream(dim)
        self.fusion = FreqSpatialCrossAttention(dim)

    def forward(self, x):
        if x.ndim != 4 or x.shape[1] != 3 or min(x.shape[-2:]) < 8:
            raise ValueError("expected N,3,H,W with H,W >= 8")
        if x.shape[-2] % 8 or x.shape[-1] % 8 or not torch.isfinite(x).all():
            raise ValueError("finite input with dimensions divisible by eight required")
        s = self.spatial(torch.cat((self.bayar(x), self.residual(x)), 1))
        f = self.frequency(x)
        return self.fusion(s, f), s, f
```

### ps05/engines/models/rcnn_roi_proposer.py

```python
"""Anchor-free proposal scaffold and explicit background coverage."""

import torch
from torch import nn
from torch.nn import functional as F


class ForensicRoiProposer(nn.Module):
    def __init__(self, maximum=16):
        super().__init__()
        self.maximum = maximum
        self.features = nn.Conv2d(3, 16, 3, stride=4, padding=1)
        self.objectness = nn.Conv2d(16, 1, 1)

    def forward(self, image):
        scores = self.objectness(F.gelu(self.features(image))).flatten(1)
        grid_width = (image.shape[-1] + 3) // 4
        result = []
        for row in scores:
            ids = row.topk(min(self.maximum, row.numel())).indices
            boxes = []
            for i in ids.tolist():
                y, x = (i // grid_width) * 4, (i % grid_width) * 4
                boxes.append((x, y, min(x + 16, image.shape[-1]), min(y + 16, image.shape[-2])))
            result.append(boxes)
        return result


class ForensicRoiGraphBuilder:
    def build(self, embeddings, boxes, *, max_nodes=128):
        if embeddings.ndim != 2 or len(boxes) != len(embeddings):
            raise ValueError("one box per node embedding required")
        n = len(boxes)
        if not 1 <= n <= max_nodes:
            raise ValueError("graph size outside configured budget")
        # Dense reference graph; production uses bounded typed sparse edges.
        edges = torch.cartesian_prod(torch.arange(n), torch.arange(n)).T.to(embeddings.device)
        return embeddings, edges
```

### ps05/engines/models/forensic_gat.py

```python
"""Edge-aware dynamic attention reference implementation."""

import torch
from torch import nn
from torch.nn import functional as F


class ForensicGATv2Layer(nn.Module):
    def __init__(self, dim=32, heads=4, edge_dim=1):
        super().__init__()
        if dim % heads:
            raise ValueError("dimension must be divisible by heads")
        self.heads, self.width = heads, dim // heads
        self.source = nn.Linear(dim, dim, bias=False)
        self.target = nn.Linear(dim, dim, bias=False)
        self.edge = nn.Linear(edge_dim, dim, bias=False)
        self.attention = nn.Parameter(torch.randn(heads, self.width) * 0.02)

    def forward(self, x, edges, edge_features):
        source, target = edges
        s = self.source(x).reshape(-1, self.heads, self.width)
        t = self.target(x).reshape(-1, self.heads, self.width)
        e = self.edge(edge_features).reshape(-1, self.heads, self.width)
        logits = (F.leaky_relu(s[source] + t[target] + e, 0.2) * self.attention).sum(-1)
        output = torch.zeros_like(s)
        weights = torch.zeros_like(logits)
        for node in range(len(x)):
            mask = target == node
            if mask.any():
                alpha = logits[mask].softmax(0)
                weights[mask] = alpha
                output[node] = (alpha[:, :, None] * s[source[mask]]).sum(0)
        rupture = 1 - F.cosine_similarity(x[source], x[target], dim=-1)
        return output.flatten(1), weights, rupture
```

### ps05/engines/models/dual_true_false_heads.py

```python
"""Independent evidence-support logits; no authenticity guarantee."""

from torch import nn


class TrueEngineHead(nn.Sequential):
    def __init__(self, dim=32):
        super().__init__(nn.Linear(dim, 16), nn.GELU(), nn.Linear(16, 1))


class FalseEngineHead(nn.Sequential):
    def __init__(self, dim=32):
        super().__init__(nn.Linear(dim, 16), nn.GELU(), nn.Linear(16, 1))


def orthogonality_loss(true_features, false_features):
    n = max(len(true_features), 1)
    a = true_features - true_features.mean(0, keepdim=True)
    b = false_features - false_features.mean(0, keepdim=True)
    return ((a.T @ b) / n).square().sum()
```

### ps05/engines/models/conformal_arbiter.py

```python
"""Split-conformal reference with explicit calibration and scope gates."""

import math
from typing import Literal

import numpy as np
from pydantic import BaseModel, Field

from ps05.engines.trans_lineage import CompressionDegradationProfile


class CdvfDualEngineVerdict(BaseModel):
    canonical_state: str
    diagnostic_state: Literal[
        "VERIFIED_AUTHENTIC",
        "VERIFIED_MANIPULATED_OR_SYNTHETIC",
        "CHIMERA_PARTIAL_SPLICE_CONFLICT",
        "ABSTAIN_OOD_OR_DEGRADED",
    ]
    probabilities: list[float] = Field(default_factory=list)
    prediction_set: list[int] = Field(default_factory=list)
    reason: str
    calibration_id: str | None = None


class HopConditionedConformalArbiter:
    """Three evidentiary classes: support, suspicion, conflict. Unknown scope abstains."""

    def __init__(self, alpha=0.05):
        if not 0 < alpha < 1:
            raise ValueError("alpha must lie strictly between zero and one")
        self.alpha = alpha
        self.profiles = {}

    def fit(self, probabilities, labels, *, corpus_id, observed_transforms):
        p = np.asarray(probabilities, dtype=float)
        y = np.asarray(labels, dtype=int)
        if p.ndim != 2 or p.shape[1] != 3 or len(y) != len(p) or not len(p):
            raise ValueError("expected nonempty N by 3 probabilities and N labels")
        if not np.isfinite(p).all() or (p < 0).any() or (p > 1).any():
            raise ValueError("invalid probabilities")
        if not np.allclose(p.sum(1), 1) or (y < 0).any() or (y > 2).any():
            raise ValueError("invalid class probabilities or labels")
        scores = np.sort(1 - p[np.arange(len(p)), y])
        rank = math.ceil((len(p) + 1) * (1 - self.alpha))
        q = float(scores[rank - 1]) if rank <= len(p) else math.inf
        self.profiles[(corpus_id, observed_transforms)] = q
        return q

    def decide(
        self,
        probabilities,
        profile: CompressionDegradationProfile,
        *,
        ood=False,
        quality_ok=True,
        distinct_subgraphs=False,
        weights_verified=False,
    ):
        key = (profile.calibration_corpus_id, profile.observed_transform_count)

        def abstain(state, reason):
            return CdvfDualEngineVerdict(
                canonical_state=state, diagnostic_state="ABSTAIN_OOD_OR_DEGRADED", reason=reason
            )

        if not weights_verified:
            return abstain(
                "OUTSIDE_VALIDATED_SCOPE", "Model weights have no verified registry binding"
            )
        if ood or key not in self.profiles or profile.uncertainty != "CALIBRATED":
            return abstain(
                "OUTSIDE_VALIDATED_SCOPE", "Unsupported degradation or calibration stratum"
            )
        if not quality_ok:
            return abstain("INSUFFICIENT_EVIDENCE", "Quality below validated floor")
        p = np.asarray(probabilities, dtype=float)
        if (
            p.shape != (3,)
            or not np.isfinite(p).all()
            or (p < 0).any()
            or not np.isclose(p.sum(), 1)
        ):
            raise ValueError("expected three finite normalized probabilities")
        selected = np.flatnonzero(1 - p <= self.profiles[key]).tolist()
        if len(selected) != 1:
            return abstain("INCONCLUSIVE", "Conformal prediction set is not a singleton")
        k = selected[0]
        if k == 2 and not distinct_subgraphs:
            return abstain("REQUIRES_EXAMINER_REVIEW", "Conflict lacks distinct localized support")
        states = [
            ("NO_SUSPICIOUS_INDICATOR_DETECTED", "VERIFIED_AUTHENTIC"),
            ("SUSPICIOUS_FINDING", "VERIFIED_MANIPULATED_OR_SYNTHETIC"),
            ("CONFLICTING_MODALITY_FINDINGS", "CHIMERA_PARTIAL_SPLICE_CONFLICT"),
        ]
        canonical, diagnostic = states[k]
        return CdvfDualEngineVerdict(
            canonical_state=canonical,
            diagnostic_state=diagnostic,
            probabilities=p.tolist(),
            prediction_set=selected,
            calibration_id=str(key),
            reason="Validated-scope statistical finding; examiner review required",
        )
```

### ps05/engines/cdvf_hybrid_gnn.py

```python
"""Research model composition. CDVF calibration remains separate from detection."""

import torch
from torch import nn

from ps05.engines.models.dual_stream_extractor import DualStreamFreqSpatialExtractor
from ps05.engines.models.dual_true_false_heads import FalseEngineHead, TrueEngineHead
from ps05.engines.models.forensic_gat import ForensicGATv2Layer
from ps05.engines.models.rcnn_roi_proposer import ForensicRoiGraphBuilder


class DualTrueFalseVerificationSystem(nn.Module):
    def __init__(self, dim=32):
        super().__init__()
        self.extractor = DualStreamFreqSpatialExtractor(dim)
        self.graph = ForensicGATv2Layer(dim)
        self.true_head = TrueEngineHead(dim)
        self.false_head = FalseEngineHead(dim)
        self.builder = ForensicRoiGraphBuilder()

    def forward(self, crops, boxes):
        embeddings, spatial, frequency = self.extractor(crops)
        nodes, edges = self.builder.build(embeddings, boxes)
        attrs = torch.zeros(edges.shape[1], 1, device=nodes.device, dtype=nodes.dtype)
        z, attention, rupture = self.graph(nodes, edges, attrs)
        return {
            "true_logits": self.true_head(z).squeeze(-1),
            "false_logits": self.false_head(z).squeeze(-1),
            "nodes": z,
            "edges": edges,
            "attention": attention,
            "rupture": rupture,
            "spatial": spatial,
            "frequency": frequency,
        }
```

### tests/unit/test_rank02_cdvf_hybrid_gnn.py

```python
"""Numerical and abstention contracts; no synthetic accuracy claims."""

import numpy as np
import pytest
import torch

from ps05.engines.cdvf_hybrid_gnn import DualTrueFalseVerificationSystem
from ps05.engines.models.conformal_arbiter import HopConditionedConformalArbiter
from ps05.engines.models.dual_stream_extractor import BayarConv2d
from ps05.engines.models.forensic_gat import ForensicGATv2Layer
from ps05.engines.trans_lineage import CompressionDegradationProfile


def profile():
    return CompressionDegradationProfile(
        schema_version="1.0",
        exhibit_sha256="a" * 64,
        observed_transform_count=3,
        candidate_hops=[],
        codec_history=[],
        spatial_scale=[],
        frame_rate_history=[],
        audio_bandwidth=[],
        uncertainty="CALIBRATED",
        calibration_corpus_id="test",
    )


def test_bayar_constraint_and_gradient():
    layer = BayarConv2d()
    w = layer.constrained_weight()
    assert torch.allclose(w.sum((-1, -2)), torch.zeros(8, 3), atol=1e-6)
    assert torch.equal(w[:, :, 2, 2], -torch.ones(8, 3))
    layer(torch.rand(2, 3, 16, 16)).square().mean().backward()
    assert torch.isfinite(layer.weight.grad).all()


def test_dual_stream_graph_shapes_and_reproducibility():
    torch.manual_seed(7)
    model = DualTrueFalseVerificationSystem().eval()
    x = torch.rand(3, 3, 16, 16)
    boxes = [(0, 0, 16, 16)] * 3
    a, b = model(x, boxes), model(x, boxes)
    assert a["nodes"].shape == (3, 32)
    assert torch.equal(a["true_logits"], b["true_logits"])
    assert model.true_head[0].weight.data_ptr() != model.false_head[0].weight.data_ptr()
    assert torch.isfinite(a["frequency"]).all()


def test_edge_dissonance():
    layer = ForensicGATv2Layer(dim=4, heads=1)
    x = torch.tensor([[1.0, 0, 0, 0], [-1.0, 0, 0, 0]])
    _, _, rupture = layer(x, torch.tensor([[0, 0], [0, 1]]), torch.zeros(2, 1))
    assert rupture.tolist() == [0, 2]


def test_arbiter_requires_calibration_and_verified_weights():
    a = HopConditionedConformalArbiter()
    assert a.decide([0.9, 0.05, 0.05], profile()).canonical_state == "OUTSIDE_VALIDATED_SCOPE"
    a.fit(
        np.tile([0.98, 0.01, 0.01], (100, 1)),
        np.zeros(100),
        corpus_id="test",
        observed_transforms=3,
    )
    assert (
        a.decide([0.99, 0.005, 0.005], profile(), weights_verified=True).canonical_state
        == "NO_SUSPICIOUS_INDICATOR_DETECTED"
    )
    assert (
        a.decide([0.99, 0.005, 0.005], profile(), weights_verified=True, ood=True).canonical_state
        == "OUTSIDE_VALIDATED_SCOPE"
    )


def test_conformal_small_sample_and_invalid_values():
    a = HopConditionedConformalArbiter(alpha=0.01)
    assert a.fit([[0.9, 0.05, 0.05]], [0], corpus_id="test", observed_transforms=3) == float("inf")
    assert (
        a.decide([0.9, 0.05, 0.05], profile(), weights_verified=True).canonical_state
        == "INCONCLUSIVE"
    )
    with pytest.raises(ValueError):
        a.fit([[float("nan"), 0, 0]], [0], corpus_id="test", observed_transforms=3)
```

## Verification and completion gates

Run `python -m pytest tests/unit/test_rank02_cdvf_hybrid_gnn.py -q` and `python -m ruff check ps05/engines/models ps05/engines/cdvf_hybrid_gnn.py tests/unit/test_rank02_cdvf_hybrid_gnn.py`. Tests cover the constrained kernel and gradient, finite spectral output, graph shapes, reproducibility, parameter separation, cosine dissonance, missing-calibration abstention, OOD abstention, finite-sample conformal correction and invalid input. Synthetic arithmetic fixtures are not labelled authentic/deepfake media and establish no detection rate.

The latency acceptance run needs a fixed 1080p retained corpus, named CPU/GPU, driver/runtime version, batch/crop/node budgets, warmup and synchronized p95 wall time. Do not put a universal 120 ms assertion in ordinary CPU unit tests. Accuracy acceptance requires source-group-isolated training/calibration/conformal/test partitions, three-hop authentic negatives and labelled partial-splice positives, all with cryptographic corpus manifests. Use confidence intervals and post-OOD selective coverage diagnostics.

Open gates are trained/licensed weights, full FPN and background coverage, canonical 30-filter SRM if selected, dense feature maps, typed sparse temporal/cross-modal graph, fitted temperature/Platt/OOD models, signed calibration persistence, SQLAlchemy/Alembic/RLS integration, API/CLI endpoints, GPU benchmarks and expert report review. These requirements prevent a production-complete claim from untrained model execution.

## Rank 03 handoff contract

`ForensicGnnSubgraphAttribution` requires schema_version, case_id, evidence_id, original_sha256, derivative_sha256, model_sha256, calibration_id, graph_version, node_ids, original_coordinate_rois, affine_transforms, integer_pts, edge_index, edge_types, attention_by_head, physical_dissonance, true_node_logits, false_node_logits, canonical_state, prediction_set, missing_observations and examiner_disposition. Rank 03 treats attention as a computational diagnostic, not a pixel tamper mask.

`DualStreamFeatureMaps` requires schema_version, parent_sha256, crop_sha256, preprocessing_hash, original_dimensions, crop_transform, spatial_map_uri/hash/shape/dtype, frequency_map_uri/hash/shape/dtype, fused_map_uri/hash/shape/dtype, valid_region_mask and coordinate convention. The current reference returns pooled embeddings; exporting dense maps and these full provenance envelopes is an explicit prerequisite for segmentation integration. Store maps as CEIPL-derived artifacts, never in the original exhibit object. Rank 03 returns a localized candidate mask with uncertainty and examiner disposition; no interpolation of pooled embeddings is represented as a validated forensic mask.
