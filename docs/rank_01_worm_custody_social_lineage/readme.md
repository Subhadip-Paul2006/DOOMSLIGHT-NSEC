# Rank 01 — custody seal and transmission lineage

## Authority and release status

This iteration implements a bounded custody and lineage foundation. The authoritative order is `TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md`; `AGENTS.md` additionally fixes the VISTA ownership boundary. In particular, the original-exhibit digest pair is **SHA-256 plus SHA3-512**, not the SHA-256 plus BLAKE3 pair proposed in the intake brief. BLAKE3 may be used for derived raster duplicate telemetry after CEIPL registration; it is not a replacement original digest. No new VISTA engine is introduced. `TransLineage-RE` is a cross-cutting CMMS consumer of VRE telemetry.

The BSA Schedule has Part A “to be filled by the Party” and Part B “to be filled by the Expert”. Software can populate recorded facts, produce a hash report, and verify signatures, but cannot attest lawful control, proper operation, or identity on their behalf. Section 65B of the repealed Indian Evidence Act is selected only for proceedings covered by the BSA repeal-and-savings provision; jurisdiction and proceeding date require legal review. See [India Code, BSA section 63, Schedule, and section 170](https://www.indiacode.nic.in/indiacode/bitstream/123456789/20063/1/aa202347.pdf).

## Why first

Every later forensic assertion depends on knowing which bytes were examined and whether a later artifact can be traced to them. The custody seal is therefore a precondition for VRE, AURAS, AIF, ONTF, CDVF and the dossier. A forwarded file may have an unknown capture device and unknown number of previous encodes. The report must keep those unknowns explicit. A hash proves byte identity from the time of acquisition, not authenticity at capture, platform history, or authorship.

## Capability comparison and evidence discipline

The table compares *publicly established scope*, not negative claims about third-party products. `Unknown` means no product-specific assessment was performed for this iteration. A procurement review must use current vendor documentation and a controlled test corpus before claiming a gap.

| Dimension | NIC eSakshya | C-DAC TrueImager | C-DAC CyberCheck | Magnet Verify | Amped Authenticate | C2PA / Truepic | PS-05 Rank 01 target |
|---|---|---|---|---|---|---|---|
| 1. Existing-file intake | Unknown | Unknown | Unknown | Unknown | Unknown | Depends on credentials | Both intake paths |
| 2. Live capture | Public capture workflow | Unknown | Unknown | Unknown | Unknown | Credential creation varies | Cooperative intake |
| 3. Raw SHA-256 | Unknown | Unknown | Unknown | Unknown | Unknown | Manifest dependent | Required |
| 4. Raw SHA3-512 | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Required |
| 5. Pre-parser halt | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Required |
| 6. WORM lock | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Deployment gate |
| 7. Custody append log | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Required |
| 8. Merkle inclusion proof | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Planned durable log |
| 9. Canonical signed manifest | Unknown | Unknown | Unknown | Unknown | Unknown | C2PA defined format | RFC 8785 target |
| 10. Historical file hop inference | Unknown | Unknown | Unknown | Unknown | Unknown | Credential dependent | Candidate only |
| 11. Spoof-aware metadata | Unknown | Unknown | Unknown | Unknown | Unknown | Credential verification | Source-labelled fields |
| 12. Part A BSA schedule | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Human signed |
| 13. Part B BSA schedule | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Human signed |
| 14. Reproducible verification | Unknown | Unknown | Unknown | Unknown | Unknown | Credential dependent | Hash/signature replay |

## Processing contract

1. Register case, exhibit label, acquisition method, source, party, collector, clock and declared file size. Keep user statements separate from parsed technical observations.
2. Stream raw bytes through SHA-256 and SHA3-512 before parser access. Reject a short read or an expected-digest mismatch. Stage by deterministic chunk IDs, commit only after readback verification, then set a storage lock. Never edit the source.
3. Persist the original manifest and custody event in the same database transaction as the outbox event; a retried delivery has the same idempotency key. Record the SHA-256 parent of every derivative.
4. CMMS inspects bounded container structure; VRE alone owns video decoding/GOP extraction. TransLineage consumes CMMS, VRE and AURAS observations. An untrusted filename or `hdlr` string alone cannot identify a platform.
5. Reconstruct only **observed** transfers from authenticated sidecars, receipts, platform exports, or byte-matched intermediate files. Put inferred transfers in separately labelled candidate nodes with posterior, calibration version and alternatives. Unknown order remains unknown.
6. Examiner reviews anomalies and limitations. The party and expert verify their respective declarations and sign. The node countersigns canonical data. Lock a PDF/A dossier only after required human signatures, legal regime review, and fixity replay.

## Module map

| Surface | Role | Current state |
|---|---|---|
| `ps05.shared.integrity` | Raw dual hash, RFC 8785 canonical signing, RFC 6962 proof-builder | Implemented in process; durable tree-head publication pending |
| `ps05.shared.ingestion` | Existing staged chunk commit and manifest verification | Implemented port; deployment WORM controls pending |
| `ps05.engines.cmms` | Existing bounded metadata snapshot | Implemented coarse pass; atom walker currently in `trans_lineage` |
| `ps05.engines.trans_lineage` | Verified-byte atom inspection, source-labelled candidates | Implemented bounded foundation; no validated multi-hop classifier |
| `ps05.engines.vista.vre` | Sole video decode owner | Existing canonical engine |
| `ps05.reporting.certificates` | Human declarations and three-signature verification | Implemented signed JSON data; PDF/A renderer pending |
| `ps05.core.orchestrator` | Durable analysis DAG | Existing platform orchestration |

## Developer quickstart

The shipped CLI supports `ps05 serve`, `ps05 worker`, `ps05 migrate` and `ps05 version`. The API currently exposes `/cases` and health endpoints; no evidence-upload or certificate-export endpoint is asserted as available. The core functions can be exercised without implying a court-ready workflow:

```powershell
python -m pip install -e .
python -m pytest tests/unit/test_rank01_custody_lineage.py -q
ps05 serve --host 127.0.0.1 --port 8000
```

Release-gated API design: `POST /cases/{case_id}/evidence`, `POST /cases/{case_id}/evidence/{evidence_id}/lineage`, `GET /cases/{case_id}/evidence/{evidence_id}/fixity`, and `POST /cases/{case_id}/certificates/section-63` require RBAC/RLS, durable WORM, signer enrollment and transactional custody persistence before exposure. A route name here is a contract, not a claim of shipped behavior.
