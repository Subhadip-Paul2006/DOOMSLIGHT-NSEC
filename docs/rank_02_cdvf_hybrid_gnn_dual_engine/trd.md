# Rank 02 technical requirements

## Release requirements

Each row is a pass/fail release gate. Structural unit tests do not demonstrate accuracy or latency.

| ID | Acceptance criterion |
|---|---|
| REQ-R02-001 | CEIPL raw dual hashes verify before decoder dispatch; mismatch dispatch count is zero. |
| REQ-R02-002 | All model inputs retain original SHA-256 and derivative SHA-256; unbound inputs fail admission. |
| REQ-R02-003 | One VRE decoder handles video and CCTV; no sixth VISTA engine is registered. |
| REQ-R02-004 | CDVF remains supervisory and uses the eight TRD states. |
| REQ-R02-005 | Independent head parameters and raw logit semantics are preserved in stored results. |
| REQ-R02-006 | Bayar center is -1 and off-center sum is +1 within 1e-6 after forward and optimizer updates. |
| REQ-R02-007 | Invalid dimensions, NaN and infinity fail input validation. |
| REQ-R02-008 | Fixed filters have recorded coefficients/version; no unsupported canonical SRM claim. |
| REQ-R02-009 | DCT/FFT/Haar tensors remain finite for constant and zero-valued crops. |
| REQ-R02-010 | ROI transforms invert to original pixel coordinates within 0.5 pixel. |
| REQ-R02-011 | Global/background sampling retains diffuse edits at the approved recall floor. |
| REQ-R02-012 | Graph nodes <=128 in the reference; production degree and memory caps are enforced. |
| REQ-R02-013 | Missing audio/PRNU/rPPG becomes a data gap; no synthetic observation is inserted. |
| REQ-R02-014 | Attention coefficients sum to one per target/head within 1e-6. |
| REQ-R02-015 | Physical dissonance remains a distance; statistical calibration is required before classification. |
| REQ-R02-016 | Training, calibration, conformal and test groups share no identity, source video or derivative chain. |
| REQ-R02-017 | Held-out 15-bin ECE <=0.025, a stricter rank target than TRD's 0.05; report bootstrap intervals. |
| REQ-R02-018 | At the selected >=95% TPR operating point, upper 95% FPR confidence bound <=1% on held-out three-hop WhatsApp authentic media. |
| REQ-R02-019 | Split-conformal rank uses ceil((n+1)(1-alpha)); rank>n produces the full set. |
| REQ-R02-020 | Unsupported degradation stratum or missing registry binding yields mandatory abstention. |
| REQ-R02-021 | Unknown hop count never becomes an exact integer platform history. |
| REQ-R02-022 | Conflict requires spatial/temporal localization and expert review; scores alone cannot prove a splice. |
| REQ-R02-023 | p95 proposal stage <15 ms on declared hardware and workload. |
| REQ-R02-024 | p95 image inference <120 ms including preprocessing, transfers, graph and calibration. |
| REQ-R02-025 | Batched p95 video frame <45 ms and end-to-end ratio <1.8 on specified 1080p corpus. |
| REQ-R02-026 | Fixed checkpoint, seed, device and deterministic kernels reproduce outputs within declared tolerance. |
| REQ-R02-027 | Every precision/export variant passes fresh accuracy, calibration and OOD validation. |
| REQ-R02-028 | PGD/FGSM and compression stress results include adaptive attacks and quality constraints. |
| REQ-R02-029 | UFREDF records all hashes, uncertainty, calibration set ID, scope and examiner disposition. |
| REQ-R02-030 | Air-gap execution, case RLS, append-only audit and key verification pass integration tests. |

## Model equations

For a 5x5 kernel let M exclude the center. The implementation uses `Woff=(W*M - sum(W*M)/24)*M + M/24`, and `Weff=Woff-(1-M)`. Consequently each input/output kernel has total sum zero and center -1 without division by a possibly zero learned sum.

The orthonormal block transform is `C[u,v]=a[u]a[v] sum_i sum_j x[i,j] cos(pi(2i+1)u/16) cos(pi(2j+1)v/16)`, with `a[0]=1/sqrt(8)` and `a[k>0]=sqrt(2/8)`. Fourier features use `log(1+|FFT(x)|)` and unit complex phase `FFT(x)/max(|FFT(x)|,epsilon)`. Haar detail bands are half-scaled signed sums of each 2x2 block. A magnitude near zero has undefined physical phase; its normalization is numerical handling, not a measured coherence signal.

For tokens S,F in R^(N x D), `Attention(Q,K,V)=softmax(QK^T/sqrt(d))V`; projections over the stacked two-token sequence implement bidirectional fusion followed by residual LayerNorm and mean pooling. The full proposed spatial-map cross-attention is an extension requiring a bounded token grid.

For directed j->i edges and head k, the reference uses `l_ji=a_k^T LeakyReLU(Ws h_j + Wt h_i + We e_ji)` and `alpha_ji=exp(l_ji)/sum_m exp(l_mi)`. Then `h'_i=concat_k sum_j alpha_ji Ws h_j`. This is dynamic edge-aware attention consistent with the GATv2 principle; the [GATv2 paper](https://arxiv.org/abs/2105.14491) does not establish forensic performance for this model. `D_ij=1-cos(z_i,z_j)` is reported separately from attention. A distance of two between opposite synthetic test vectors verifies arithmetic only.

Training objectives are `Ltrue=Lcontrastive+lambda_phys Lphysical`, `Lfalse=Lfocal+lambda_mask Llocalization+lambda_generator Lgenerator`, and `Ltotal=Ltrue+Lfalse+lambda_ortho ||center(Ztrue)^T center(Zfalse)/N||_F^2`. Physical loss requires measured invariants and matched references. Shared preprocessing and backbone induce dependence; orthogonality regularization alone cannot establish independence.

For degradation stratum c, fit positive temperature `T_c=exp(t_c)` and a bivariate multinomial Platt transform `p(y|x,c)=softmax(A_c [l_true/T_c,l_false/T_c]+b_c)`. Separate temperature-fitting and conformal sets; fitting both T and A on identical unconstrained data has redundant scale parameters, so fix one scale or regularize and document the identification choice. Hop dependence uses a validated stratum, not an arbitrary threshold offset per guessed hop. Unknown history needs an independently calibrated unknown-history stratum or abstention.

For frozen calibrated probabilities, scores are `s_i=1-p(y_i|x_i,c)`; `k=ceil((n_c+1)(1-alpha))`, `q_c=s_(k)` if k<=n_c and infinity otherwise. `C(x,c)={y:1-p(y|x,c)<=q_c}`. Only singleton sets can proceed. [Split-conformal coverage](https://arxiv.org/abs/2107.07511) assumes exchangeability within the stated scope; it provides marginal coverage and does not guarantee coverage after an arbitrary OOD filter or under shifted platform processing. Evaluate selective coverage after all filters explicitly.

Mahalanobis uses `M(h)=min_c (h-mu_c)^T(Sigma+lambda I)^-1(h-mu_c)`; energy is `E=-T logsumexp(class_logits/T)`. Estimate cutoffs on a held-out scope set and report each component and logical gate. Independent binary support logits are not mutually exclusive class logits and cannot be inserted into an energy detector as though they were. The executable arbiter accepts an upstream OOD flag; fitting temperature/Platt/Mahalanobis/energy remains a release gate.

## Persistent contracts and schema

All envelopes require schema version, case/evidence/run UUID, original SHA-256, derivative SHA-256, checkpoint hash, preprocessing/calibration versions and claim semantics. `RcnnForensicRoiProposal` contains original-coordinate XYXY, frame PTS, objectness logit, proposal method and affine matrix. `FreqSpatialNodeEmbedding` contains node ID, ROI ID, spatial/frequency/fused tensors with shape/dtype and storage hash. `ForensicGraphTopology` contains node types, directed typed edges, edge attributes, graph version and missing observations. `TrueEngineAssessment` and `FalseEngineAssessment` contain node logits, score semantics, calibration IDs and localization. The executable `CdvfDualEngineVerdict` retains canonical and diagnostic state, probabilities, set, reason and calibration ID; it is a reference contract pending the full provenance envelope.

Relational schema uses existing `evidence_objects.id`, `case_investigations.case_id`, `analysis_runs.id` FKs. Proposed SQLAlchemy 2.0/Alembic migration creates:

| Table | Columns and constraints | Indexes |
|---|---|---|
| cdvf_dual_engine_runs | UUID PK; case/evidence/run FKs; input_sha256 char(64); model_sha256 char(64); calibration_profile_id UUID FK; state varchar(64); diagnostic varchar(64); payload JSONB; payload_jcs_sha256 char(64); created_at timestamptz; idempotency_key unique | case_id,evidence_id; model_sha256 |
| forensic_gnn_subgraphs | UUID PK; dual_run_id FK; node_count integer check 1..128; topology JSONB; attribution_uri text; attribution_sha256 char(64); coordinate_system varchar(32); missing_observations JSONB | dual_run_id |
| calibration_profiles | UUID PK; model_sha256 char(64); corpus_sha256 char(64); stratum JSONB; temperature positive float; platt_parameters JSONB; conformal_alpha float check 0<alpha<1; quantile nullable float plus full_set boolean; diagnostics JSONB; signed_manifest_sha256 char(64) | model_sha256,corpus_sha256 |
| ood_abstention_audits | UUID PK; dual_run_id FK; profile_id FK; mahalanobis float nullable; energy float nullable; quality float nullable; gate_reason text; canonical_state varchar(64); event_sha256 char(64); created_at timestamptz | dual_run_id,created_at |

These tables are design contracts, not applied migrations. Application roles have insert/select only; corrections create superseding runs. Case RLS derives from the parent evidence case, rejects mismatched case/evidence combinations, and is tested with two tenants. Alembic upgrade must preserve existing evidence rows; downgrade must refuse deleting retained forensic records without retention-policy authorization.

## Adversarial and evidentiary validation

Attack all differentiable branches with bounded PGD/FGSM and white-box gradients through preprocessing; random resize/JPEG and codec wrappers require expectation-over-transformation or adaptive attacks. Evaluate re-muxing, repeated encode, sharpening, denoising, spectral smoothing and unknown generators. Report attack budget, perceptual distortion and attack success with clean-data degradation. Never equate graph attention with causal attribution; compare occlusion, counterfactual region replacement and repeated compression controls. For courtroom replay retain exact derivatives, seeds, checkpoint registry manifests and calibration partitions. The expert must explain the validated scope and uncertainty before signing the BSA Part B report; legacy IEA applicability follows Rank 01's legal-regime review.
