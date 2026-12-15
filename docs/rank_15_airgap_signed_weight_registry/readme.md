# Rank 15 — Air-Gapped Sovereign Signed Weight Registry

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** SovereignAirGap-WeightRegistry — Wave 3 infrastructure
**Rank:** 15 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/infra/resources.py`, `ps05/workers/celery_app.py`, `ps05/infra/bundle_packager.py`, `ps05/cli/main.py`, `ps05/core/admission.py`
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls to external hosts, no auto-downloads; Python stdlib + `cryptography` + `pydantic` + `rfc8785` + `blake3` + `SQLAlchemy` + `Celery`

---

## 1. Executive Overview & Why Sovereign Air-Gap Packaging Wins Government Tenders

PS-05 is built for Indian law enforcement and defense environments — Bihar Police FSLs, Central NCFLs, NIA, C-DAC Patna, CCSU — that enforce strict **zero-egress air-gap policies**. Cloud-first deepfake tools (`Reality Defender`, `Kroop AI`, SaaS APIs) and even typical on-premise AI stacks are legally and operationally barred from these rooms. They fail security audit for two fatal reasons:

### 1.1 The two fatal blockers of law-enforcement & defense AI deployment

**Blocker 1 — Unsafe model deserialization & silent weight drift.** Standard PyTorch `.pt`/`.pth` checkpoints are `pickle` archives: loading them executes arbitrary Python code (remote code execution) inside the forensic worker. Worse, nothing binds a deployed checkpoint to the version that produced a courtroom verdict six months earlier — a silent 1-bit weight swap or a swapped `.pt` file produces a different `AIF-IMLF` localization mask or `CDVF-HybridGNN` anomaly score with no detectable audit trail. Under Section 63 BSA (2023) and Section 65B IEA, the examiner must be able to prove the exact software and weights that generated each finding; silent drift destroys that proof.

**Blocker 2 — Accidental outbound telemetry & model auto-downloads.** HuggingFace `transformers`, PyTorch Hub, and OpenCV/OCR wrappers silently attempt DNS/HTTPS calls at import time to fetch weights, configs, or telemetry. Inside an air-gapped FSL room those calls either hang the worker, crash startup, or — worse — trigger a security-incident alert when a firewall logs an outbound connection from a classified machine.

### 1.2 How Rank 15 solves both

Rank 15 opens **Wave 3** (Air-Gapped Sovereign Scale, Document Forensics, Bulk Triage, Steganalysis, Watermarking & PSEA) with a 4-branch **Air-Gapped Sovereign Infrastructure & Signed Weight Registry**:

| Branch | Component | Solves |
|---|---|---|
| **Branch 1** | `SignedModelWeightRegistry` | Hard `pickle` ban; only `.onnx` / `.safetensors` / `.json_pack`; RFC 8785 `weights.manifest.json` signed by offline Ed25519 root key; optional 2-of-3 lab quorum |
| **Branch 2** | `AirGapRuntimeEnforcer` | Zero-egress socket/DNS guard; `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict`; blocks all hosts except `127.0.0.1`/`::1`/allowlist |
| **Branch 3** | `SovereignBundlePackager` | 3-tier offline `.tar.zst` bundle + Ed25519 signature + CycloneDX 1.5 SBOM; read-only `/models:ro` container mounts |
| **Branch 4** | `DeterministicRuntimeGuard` | Pinned seeds, deterministic ONNX Runtime, thread pinning; exports verified digests into Rank 14's `ReproducibilityManifest` |

The registry feeds **Rank 14** (`UFREDF`) `ReproducibilityManifest.model_weight_hashes`, `manifest_signature_sha256`, `sbom_sha256`, and `calibration_profile_hashes` — so every courtroom dossier cryptographically binds its verdicts to the exact model weights that produced them.

---

## 2. Competitor Gap Matrix (15 dimensions)

| # | Dimension | Sensity AI USB Dongle | Innefu Sarvagata AI | Reality Defender Cloud/VPC | Resemble On-Prem | C-DAC CyberCheck Installer | **PS-05 Rank 15** |
|---|---|---|---|---|---|---|---|
| 1 | Hard pickle ban (ONNX/safetensors only) | Partial | No | No | No | Partial | **Yes — UnsafeModelFormatError at boot** |
| 2 | Worker-boot Ed25519 + SHA-256/BLAKE3 attestation | No | No | No | No | No | **Yes — fail-closed, never retried** |
| 3 | Runtime socket/DNS egress guard | No | No | No | No | No | **Yes — AirGapRuntimeEnforcer** |
| 4 | 3-tier hardware scaling (Field → Rack) | No | No | Cloud-only | Partial | No | **Yes — Tier A/B/C** |
| 5 | CycloneDX 1.5 SBOM | No | No | No | No | No | **Yes — embedded in bundle** |
| 6 | Deterministic courtroom reproducibility (<= 1e-5) | No | No | No | No | No | **Yes — DeterministicRuntimeGuard** |
| 7 | Offline root signing key (HSM) | No | No | No | No | No | **Yes** |
| 8 | Fail-closed boot gate (never retries) | No | No | No | No | No | **Yes — ModelIntegrityBootError** |
| 9 | Read-only /models:ro container isolation | No | No | No | No | No | **Yes** |
| 10 | No auto-download / telemetry | Partial | No | No | No | Partial | **Yes — strict env locks** |
| 11 | HSM / RFC 3161 TSA support (Tier C) | No | No | No | No | No | **Yes** |
| 12 | Air-gap env locks (HF_HUB_OFFLINE etc.) | No | No | No | No | No | **Yes** |
| 13 | SBOM coverage (100% of artifacts) | No | No | No | No | No | **Yes** |
| 14 | Weight downgrade / rollback defense | No | No | No | No | No | **Yes — monotonic manifest_version** |
| 15 | Section 63 BSA / Section 65B IEA reproducibility proof | Partial | Partial | No | No | Partial | **Yes — Rank 14 ReproducibilityManifest feed** |

---

## 3. Core System Components

### Branch 1 — `SignedModelWeightRegistry` (safe-format enforcement + signed manifest + fail-closed boot gate)

- **Strict serialization whitelist**: only `.onnx`, `.safetensors`, `.json_pack` are permitted. `.pt`, `.pth`, `.pkl`, `.joblib` are rejected at registry load with `UnsafeModelFormatError`.
- **Symlink traversal prevention**: every `relative_path` is resolved under the `/models` root; any `..` component or escape outside the root raises `PathTraversalError`.
- **RFC 8785 canonical manifest**: `weights.manifest.json` serialized with JCS (canonical JSON), digest `H_manifest = SHA256(JCS(ManifestBody))`, signed by the offline Ed25519 root key.
- **Multi-signature**: root signature plus optional Release Signing Key and Lab Local Counter-Signature Key (2-of-3 quorum for Tier C).
- **Fail-closed boot gate**: `ps05/workers/celery_app.py` runs `verify_all_weights_strict()` in a `worker_init` signal before admitting any task. Any missing, unsigned, corrupted, tampered, or banned-format file raises `ModelIntegrityBootError` — permanent halt, never retried.
- **Streaming dual digest**: 4 MiB chunked zero-allocation verification of SHA-256 + BLAKE3 against the manifest, throughput >= 400 MiB/s.
- **WorkerBootAttestationRecord** emitted at every boot: `worker_node_id`, `tier`, `boot_utc_ns`, `airgap_enforced`, `verified_artifact_count`, `manifest_sha256`, `attestation_status`.

### Branch 2 — `AirGapRuntimeEnforcer` (zero-egress socket guard + read-only isolation)

- **Offline env locks**: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` set before any model library imports.
- **Socket/DNS egress guard**: intercepts `socket.create_connection` / `getaddrinfo`; permits only `127.0.0.1`, `::1`, and explicitly allowlisted internal lab broker IPs; raises `AirGapEgressViolationError` on any external host (e.g. `8.8.8.8`, `huggingface.co`).
- **Container topology**: Celery worker containers run `--network=none` with a read-only `/models:ro` mount; no writable model path, no outbound interface.
- **Reversible context manager**: guard can be scoped (e.g. local broker health checks) but defaults to enforced global blocking for worker processes.

### Branch 3 — `SovereignBundlePackager` (3-tier offline bundle + CycloneDX SBOM)

- **Bundle format**: `.tar.zst` containing the wheelhouse, signed ONNX/safetensors weights, offline Noto Indic fonts (for Rank 14 PDFs), `weights.manifest.json`, Ed25519 signature pack, CycloneDX 1.5 SBOM JSON, and revocation list.
- **Ed25519 signing**: bundle signed by the release key; verifiable offline with the root public key embedded in the bundle.
- **Three deployment tiers**:
  - **Tier A — Field Portable Rugged Workstation / USB Appliance**: CPU-only INT8 dynamic/static ONNX, 16 GB RAM, write-protected USB transfer media, local triage.
  - **Tier B — State Police Cyber Cell / SFSL Single-GPU Workstation**: FP16 ONNX / TensorRT, 1x 24 GB GPU, 64 GB RAM, local NVMe WORM vault.
  - **Tier C — Central FSL / NCFL Air-Gapped Rack Cluster**: multi-GPU Celery worker pool, HA PostgreSQL, MinIO Object-Lock WORM, local HSM + RFC 3161 TSA.

### Branch 4 — `DeterministicRuntimeGuard` (seed/kernel pinning + Rank 14 reproducibility feeder)

- **Deterministic math**: fixed seeds across `random`/`numpy`/`torch`, deterministic ONNX Runtime session options, pinned intra-op/inter-op thread counts.
- **Calibration drift bound**: INT8 vs FP32 expected calibration error shift `Delta ECE <= 0.008` so Tier A field workstations preserve Rank 02 `CDVF-HybridGNN` courtroom calibration guarantees.
- **Re-run parity**: identical exhibit re-run 6 months later reproduces identical verdicts with `<= 1e-5` max abs diff on identical hardware — directly admissible under Section 63 BSA / Section 65B IEA.
- **Rank 14 feeder**: exports verified `model_weight_hashes`, `manifest_signature_sha256`, `sbom_sha256`, `calibration_profile_hashes` into `ReproducibilityManifest` for every compiled dossier.

---

## 4. End-to-End Air-Gapped Installation & Update Workflow (SOP)

**Phase 1 — Build & sign (outside the air-gap, on the secure build machine):**

1. `ps05 weights sign --bundle dist/ps05-weights-v1.2.3.tar.zst --key ~/.ps05/root_key.pem` — produces `weights.manifest.json` and `bundle.sig`.
2. `ps05 weights verify --strict --bundle dist/ps05-weights-v1.2.3.tar.zst` — local dry-run of the full boot-time dual-digest verification.
3. `ps05 airgap selftest` — confirms zero outbound packets during a synthetic full 14-rank execution path.
4. Copy `ps05-weights-v1.2.3.tar.zst` + `bundle.sig` to **write-protected media** (write-once USB / CD-R).

**Phase 2 — Transfer (into the air-gapped FSL room):**

5. Physically carry write-protected media into the air-gapped room; no network cable, no Wi-Fi, no Bluetooth.
6. Mount media read-only; copy bundle to the local `/models` staging directory.

**Phase 3 — Verify & boot (inside the air-gapped room):**

7. `ps05 weights verify --strict --bundle /models/ps05-weights-v1.2.3.tar.zst --pubkey /models/root_pub.pem` — Ed25519 root signature + SHA-256/BLAKE3 per-file dual digest.
8. Extract into `/models` (read-only mount). Confirm `attestation_status == VERIFIED` in `worker_boot_attestations`.
9. Start Celery workers: `ps05 worker start --tier B` — `worker_init` hook runs `verify_all_weights_strict()` before any task is admitted.
10. Run Rank 01–14 forensic pipeline; Rank 14 `ReproducibilityManifest` now carries `model_weight_hashes`, `manifest_signature_sha256`, `sbom_sha256`.

**Phase 4 — Update / rollback:**

11. New bundle signed with incremented `manifest_version` (monotonic — downgrade/rollback rejected by the registry).
12. Revocation list in the bundle invalidates any compromised key or weight artifact.

---

## 5. CLI & Operational Commands

All commands run offline; none touch the network.

```
# Sign a model-weight bundle (build machine, offline)
ps05 weights sign \
    --bundle dist/ps05-weights-v1.2.3.tar.zst \
    --key ~/.ps05/root_key.pem \
    --release-key ~/.ps05/release_key.pem \
    --manifest-version 1.2.3

# Verify a bundle before transfer (dry-run of boot-time gate)
ps05 weights verify --strict \
    --bundle dist/ps05-weights-v1.2.3.tar.zst

# Verify inside an air-gapped room with the local root public key
ps05 weights verify --strict \
    --bundle /models/ps05-weights-v1.2.3.tar.zst \
    --pubkey /models/root_pub.pem

# Export CycloneDX 1.5 SBOM for an extracted weight set
ps05 weights sbom --models /models --out sbom.cdx.json

# Zero-egress self-test (synthetic full 14-rank execution path)
ps05 airgap selftest --tier B --duration 300s

# Start verified Celery workers (fail-closed boot gate)
ps05 worker start --tier B --concurrency 4

# List verified artifacts and attestation status
ps05 weights list --manifest /models/weights.manifest.json
```

Exit codes: `0` = verified; `1` = `ModelIntegrityBootError` / `UnsafeModelFormatError` / `AirGapEgressViolationError` (fail-closed); `2` = usage error.

*End of readme.md.*
