# Hybrid model and supervisory CDVF architecture

## Dataflow and tensor contracts

```mermaid
flowchart LR
 CEIPL[CEIPL verified derivatives] --> ROI[ROI proposals plus global context]
 ROI --> S[Spatial residual stream]
 ROI --> F[DCT FFT Haar stream]
 S --> X[Cross attention]
 F --> X
 X --> G[Bounded graph attention]
 G --> T[Physical support logits]
 G --> M[Manipulation logits]
 T --> C[CDVF calibration and OOD gate]
 M --> C
 R[Rank 01 degradation profile] --> C
 C --> U[Canonical finding and examiner review]
```

```text
N crops [N,3,32,32] -> Bayar [N,8,32,32] + difference filters [N,8,32,32]
 -> spatial stride-2 CNN -> [N,32]
 -> 8x8 DCT mean absolute coefficients [N,64]
 -> FFT magnitude/phase summaries [N,3] + Haar bands [N,3] -> linear [N,32]
 -> two-token four-head attention [N,2,32] -> pooled [N,32]
 -> edge list [2,E], edge attributes [E,1] -> GAT [N,32]
 -> separate MLP heads [N,1] each -> calibrated evidence classes -> abstain/review
```

The executable model uses pooled DCT coefficients rather than coefficient histograms; three FFT statistics rather than phase-coherence maps; fixed first-difference kernels rather than the canonical 30 SRM kernels; and Haar rather than Daubechies filters. These distinctions are intentional and test-visible. A full multiscale FPN/R-CNN, learned box regression, NMS, semantic face/lip/hand detection, video correspondence and physiological features require trained components and datasets. `ForensicRoiProposer` currently supplies objectness-ranked fixed windows; it must not be advertised as a trained R-CNN.

## ROI versus global coverage

Dense feature extraction has cost proportional to pixel count. Proposal selection can reduce downstream patch count but also introduces miss risk. A deployment must include a low-resolution global context branch, deterministic tiled background anchors, and random audit tiles. Retain proposals intersecting residual anomalies even if semantic objectness is low. Compare full-frame and hybrid recall by edit size, background location and compression group; reject the hybrid if its miss rate exceeds the validation gate. Never prune to an “authentic” early exit using only low entropy or detector silence.

## Streams and graph construction

Bayar weights are projected every forward call to center -1 and off-center sum +1 per input/output channel. Difference-filter responses are concatenated before the strided spatial encoder. The frequency stream uses orthonormal block DCT, log Fourier magnitude, normalized complex phase and Haar LH/HL/HH summaries. The fusion layer performs attention over spatial and frequency tokens followed by residual normalization. Pooling trades spatial detail for a small reference model; Rank 03 therefore needs crop transforms and dense feature maps before production segmentation.

The executable graph builder accepts one embedding and box per node and caps graphs at 128 nodes. Its complete directed graph includes self loops. Production graph construction instead uses typed sparse neighborhoods: spatial adjacency, background-to-ROI comparison, track-linked temporal edges, CSTV-aligned audio-visual edges, and uncertain transmission context. Missing observations yield missing edges and explicit data gaps. Hypothesized Rank 01 hops must never become observed sequential nodes. Restrict degree and maintain original coordinates, integer PTS and artifact parent hashes. Graph attention uses learned source, target and edge projections; cosine dissonance is a descriptive distance, not a calibrated manipulation probability.

## Dual assessment and decision plane

Separate MLP parameter sets produce independent node logits. Joint training uses physical contrastive supervision for support and supervised focal/localization losses for manipulation; shared embeddings alone do not ensure independent errors. Centered cross-covariance regularization discourages redundancy but does not prove orthogonality or causal separation. Training must include authentic artifacts that resemble synthesis, localized edits, whole-frame synthesis and hard negative compression chains.

The requested four labels are diagnostic compatibility labels. They map to the authoritative states: `VERIFIED_AUTHENTIC` -> `NO_SUSPICIOUS_INDICATOR_DETECTED`; `VERIFIED_MANIPULATED_OR_SYNTHETIC` -> `SUSPICIOUS_FINDING`; `CHIMERA_PARTIAL_SPLICE_CONFLICT` -> `CONFLICTING_MODALITY_FINDINGS`; abstention maps to `OUTSIDE_VALIDATED_SCOPE`, `INSUFFICIENT_EVIDENCE` or `INCONCLUSIVE`. Conflict requires distinct localized support; overlapping contradictory scores require examiner review. No diagnostic label is a judicial verdict.

## Scheduling, memory and deployment

`ps05.core.admission` grants resource tokens before GPU execution; Celery workers batch compatible model/precision/crop shapes. Both heads share graph embeddings on one device; sequential PyTorch calls do not establish concurrent GPU streams. Host mmap of immutable derivatives avoids loading the whole exhibit, but resize, FFT and GPU transfer allocate tensors and are not end-to-end zero-copy. Pinning and asynchronous transfer require measured device support. Cache keys include original SHA-256, derivative digest, model hash, preprocessing version, crop transform and PTS. No cache is shared across cases without explicit policy.

FP16/INT8, TensorRT and ONNX are deployment candidates. Quantized models need fresh calibration, OOD envelopes and parity testing. Sparse graph kernels and dynamic ROI sizes need explicit export tests; the Python target-node loop is a correctness reference, not an optimized runtime. Measure p50/p95/p99 wall time with synchronization, warmup, cold start, batch size, image size, hardware and power mode recorded. Targets are <15 ms proposals, <120 ms/image, <45 ms/frame and <1.8 times video duration for the full job. None is currently measured or guaranteed.
