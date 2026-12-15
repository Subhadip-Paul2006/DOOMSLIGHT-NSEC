# Rank 02 — hybrid forensic features and calibrated dual assessment

## Authority and scientific status

The controlling hierarchy is `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`. TRD §11.B.1 explicitly makes CDVF a supervisory validation service, with primary detection owned by AIF, AURAS and VISTA. This rank supplies reusable research detector components and a CDVF calibration reference. It introduces no sixth VISTA engine and does not register an untrained detector as a production adapter. VRE remains the only video decoder. CEIPL supplies verified original hashes and every derived crop retains parent SHA-256 and its spatial transform.

Two heads ask different questions: whether measured observations support physical consistency, and whether observations support manipulation. Their outputs are independent logits, not complementary probabilities. Neither a high physical-consistency score nor a low manipulation score proves capture authenticity. Noise, motion and platform processing can create contradictions. Graph attention is a learned computational weighting, not a causal explanation or proof of a splice.

The proposed model has not been trained or benchmarked. Its advantage over a single backbone is a testable hypothesis. Frequency traces may also be destroyed by compression. PRNU, rPPG, CFA and audio synchrony require separate validated subsystem observations; the reference network does not measure these merely by naming a node type.

## Architecture comparison: evidence required

No vendor evaluation was performed in this iteration. `Undisclosed` records that architecture and performance have not been established here; it does not assert absence. A procurement comparison requires versioned vendor documentation and a matched evaluation set.

| Dimension | Reality Defender | Sensity AI | Resemble DETECT-World | Amped Authenticate GAN Filter | pi-labs pi-authentify | PS-05 proposed/reference |
|---|---|---|---|---|---|---|
| Relational GNN | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Reference dynamic attention |
| Spatial residual | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Bayar plus difference filters |
| Frequency features | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | DCT, FFT, Haar |
| Cross-attention | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Two-token reference |
| ROI proposals | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Untrained anchor-free head |
| Background coverage | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Required deployment gate |
| Separate support heads | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Independent parameters |
| Partial splice evidence | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Local conflict hypothesis |
| Multi-hop conditioning | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Rank 01 stratum key |
| OOD handling | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Mandatory abstention gate |
| Conformal sets | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Split-conformal reference |
| Measured ECE | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Unmeasured |
| Three-hop FPR | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Unmeasured |
| Image/video latency | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Targets pending benchmark |
| Section 63 dossier | Undisclosed | Undisclosed | Undisclosed | Undisclosed | Undisclosed | UFREDF human review |

## Processing lifecycle

1. CEIPL verifies original SHA-256 and SHA3-512 before canonical decoding; lineage-bound derivatives enter the model.
2. Rank 01 supplies `CompressionDegradationProfile`. Its observed transform count is a lower bound, not total historical hop count. Unknown or unsupported history triggers abstention.
3. A trained anchor-free proposal head selects candidate patches; a global context sampler and background anchors must remain active to avoid missing diffuse/background edits.
4. Spatial residual and spectral streams produce embeddings; cross-attention fuses their evidence. A bounded graph connects patches and, when supported by observations, temporal and cross-modal nodes.
5. Separate heads emit support and manipulation logits. CDVF applies fitted calibration and scope checks. A nonsingleton conformal set remains inconclusive.
6. UFREDF exports canonical states, scope, model/calibration hashes, node locations and limitations for examiner review. Section 63 Part B remains an expert declaration; machine output cannot sign it for the expert. The legacy IEA 65B branch requires the proceeding-specific savings determination already documented in Rank 01.

## Running the reference

```powershell
python -m pytest tests/unit/test_rank02_cdvf_hybrid_gnn.py -q
```

The existing CLI supports `ps05 serve`, `ps05 worker`, `ps05 migrate`, `ps05 version`. No inference REST route is shipped for random weights. Proposed `POST /cases/{case_id}/cdvf/dual-runs` accepts `{ "evidence_id": "case-scoped UUID", "model_sha256": "64 hex", "calibration_profile_id": "UUID" }`; `GET /cases/{case_id}/cdvf/dual-runs/{run_id}` returns subgraph assessments; `GET /cases/{case_id}/cdvf/calibration/{profile_id}` exports reliability bins. These routes require RBAC/RLS, signed model registration, calibrated weights, durable results and API integration tests before publication.
