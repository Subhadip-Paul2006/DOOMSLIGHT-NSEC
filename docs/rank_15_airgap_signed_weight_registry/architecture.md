# Rank 15 — Air-Gapped Sovereign Signed Weight Registry: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** SovereignAirGap-WeightRegistry — Wave 3 infrastructure
**Rank:** 15 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/infra/resources.py`, `ps05/workers/celery_app.py`, `ps05/infra/bundle_packager.py`, `ps05/cli/main.py`, `ps05/core/admission.py`
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls to external hosts, no auto-downloads

---

## 1. End-to-End Air-Gapped Sovereign Deployment Diagrams

### 1.1 Build/sign pipeline (outside the air-gap) — Mermaid

```mermaid
flowchart TB
    classDef build fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef media fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef airgap fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef worker fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef worm fill:#ffebee,stroke:#c62828,stroke-width:2px

    subgraph BM["Secure Build Machine (outside air-gap)"]
        B1["SignedModelWeightRegistry<br/>weights.manifest.json (RFC 8785 JCS)"]
        B2["Ed25519 root + release keys<br/>(HSM-stored root, release key)"]
        B3["SovereignBundlePackager<br/>.tar.zst bundle + bundle.sig + SBOM"]
    end

    subgraph WM["Write-Protected Transfer Media<br/>(USB write-once / CD-R)"]
        M1["ps05-weights-vX.Y.Z.tar.zst<br/>+ bundle.sig + root_pub.pem"]
    end

    subgraph AFR["Air-Gapped FSL Room (Tier A/B/C)"]
        A1["ps05 weights verify --strict<br/>Ed25519 root sig + SHA-256/BLAKE3"]
        A2["Extract to /models (read-only mount<br/>/models:ro)"]
        A3["Celery worker_init hook<br/>verify_all_weights_strict()"]
        A4["AirGapRuntimeEnforcer<br/>socket egress guard enforced"]
        A5["DeterministicRuntimeGuard<br/>seeds pinned, deterministic ONNX"]
    end

    subgraph WORM["WORM Storage (MinIO Object-Lock / NVMe)"]
        W1["ufredf_dossiers + worker_boot_attestations<br/>signed_weight_manifests + airgap_egress_audit_logs"]
    end

    B1 --> B2 --> B3 --> M1
    M1 -->|physically carried| A1
    A1 --> A2 --> A3 --> A4 --> A5
    A3 --> W1
    A4 --> W1

    linkStyle default stroke-width:2px,fill:none,stroke:#999
```

### 1.2 ASCII diagram — fail-closed worker boot gate

```
SECURE BUILD MACHINE                          WRITE-PROTECTED MEDIA              AIR-GAPPED FSL ROOM
------------------                            --------------------             -----------------
SignedModelWeightRegistry  --->  .tar.zst  --->  ps05-weights-vX.Y.Z.tar.zst  --->  ps05 weights verify --strict
weights.manifest.json       bundle.sig   + bundle.sig                          (Ed25519 root sig +
Ed25519 root/release keys                                           SHA-256+BLAKE3 per file)
                                                             --->  extract /models (read-only)
                                                                   /models:ro mount
                                                                         |
                                                                         v
                                                               Celery worker_init hook
                                                               verify_all_weights_strict()
                                                               [FAIL-CLOSED: any mismatch ->
                                                                 ModelIntegrityBootError,
                                                                 permanent halt, never retried]
                                                                         |
                                                                         v
                                                           AirGapRuntimeEnforcer
                                                           socket guard (localhost only)
                                                           DeterministicRuntimeGuard
                                                           seeds pinned / deterministic
                                                                         |
                                                                         v
                                                          Rank 14 ReproducibilityManifest
                                                          model_weight_hashes + sbom_sha256
                                                                         |
                                                                         v
                                                          WORM: ufredf_dossiers +
                                                          worker_boot_attestations
```

---

## 2. Cryptographic Key Hierarchy & `weights.manifest.json` Architecture

### 2.1 Key hierarchy

| Key | Storage | Purpose | Lifecycle |
|---|---|---|---|
| **Offline Root Signing Key** (`pk_root`) | HSM, never touches a networked machine | Signs `H_manifest`; anchors the trust chain | Generated once per PS-05 release; revocation list embedded in each bundle |
| **Release Signing Key** (`pk_release`) | Secure build machine (offline build lane) | Signs bundle artifacts + SBOM | Rotated per release; public key embedded in bundle |
| **Lab Local Counter-Signature Key** (`pk_lab`) | Tier C FSM HSM (optional) | 2-of-3 lab quorum countersignature for Tier C deployments | Per-lab; stored in local HSM |

### 2.2 Signature chain

```
H_manifest = SHA256( JCS( ManifestBody ) )
sigma_release = Ed25519_Sign( sk_release, H_manifest )
sigma_root    = Ed25519_Sign( sk_root,    H_manifest )
sigma_lab     = Ed25519_Sign( sk_lab,     H_manifest )   // optional 2-of-3 quorum

Verify_root( pk_root, sigma_root, H_manifest ) == True   // mandatory
Verify_release( pk_release, sigma_release, H_manifest ) == True   // mandatory
Verify_lab( pk_lab, sigma_lab, H_manifest ) == True   // optional, Tier C quorum
```

### 2.3 `weights.manifest.json` structure (RFC 8785 JCS canonical)

```json
{
  "manifest_version": "1.0.0",
  "ps05_release_tag": "v1.2.3",
  "created_utc": "2026-12-08T09:00:00Z",
  "artifacts": [
    {
      "model_id": "cdvf_gnn_detector",
      "subsystem_rank": "rank_02",
      "format": "onnx",
      "precision": "fp16",
      "relative_path": "models/cdvf_gnn_detector.onnx",
      "byte_size": 45230592,
      "sha256": "<64 hex>",
      "blake3": "<64 hex>",
      "calibration_profile_id": "cdvf_gnn_v1"
    },
    {
      "model_id": "aif_imlf_segformer",
      "subsystem_rank": "rank_03",
      "format": "safetensors",
      "precision": "fp32",
      "relative_path": "models/aif_imlf_segformer.safetensors",
      "byte_size": 330451968,
      "sha256": "<64 hex>",
      "blake3": "<64 hex>",
      "calibration_profile_id": "aif_imlf_v1"
    }
  ],
  "sbom_sha256": "<64 hex>",
  "ed25519_signatures": [
    { "key_id": "root", "signature_b64": "<base64>", "signed_at_utc": "..." },
    { "key_id": "release", "signature_b64": "<base64>", "signed_at_utc": "..." }
  ]
}
```

`H_manifest = SHA256( JCS( {manifest_version, ps05_release_tag, created_utc, artifacts, sbom_sha256} ) )` — signatures cover only this canonical digest, so signature validity is independent of key ordering or whitespace.

### 2.4 Revocation list

Each bundle carries `revocation_list.json` (canonical JSON, signed): revoked key IDs, revoked artifact `model_id`s, and revoked calibration profile IDs. The registry rejects any artifact or key on the list at boot.

---

## 3. 3-Tier Hardware & Quantization Architecture

| Tier | Deployment | Quantization | Memory | Storage | Celery profile |
|---|---|---|---|---|---|
| **Tier A** | Field Portable Rugged Workstation / USB Appliance | INT8 dynamic/static ONNX (CPU-only) | 16 GB RAM | Local NVMe + write-protected USB | Single worker, concurrency 1–2, CPU queue only |
| **Tier B** | State Police Cyber Cell / SFSL Single-GPU Workstation | FP16 ONNX / TensorRT (1x 24 GB GPU) | 64 GB RAM | Local NVMe WORM vault | 1–2 workers, concurrency 4, GPU queue |
| **Tier C** | Central FSL / NCFL Air-Gapped Rack Cluster | FP16 ONNX / TensorRT (multi-GPU) | 256+ GB RAM | MinIO Object-Lock WORM + HA PostgreSQL | Multi-worker pool, concurrency 8+, GPU + CPU queues |

### 3.1 Quantization mapping per subsystem rank

| Subsystem Rank | Model | Tier A (Field) | Tier B (SFSL) | Tier C (NCFL) |
|---|---|---|---|---|
| Rank 02 | CDVF-HybridGNN | INT8 static ONNX | FP16 TensorRT | FP16 TensorRT (multi-GPU) |
| Rank 03 | AIF-IMLF-SegFormer | INT8 ONNX | FP16 ONNX | FP16 ONNX |
| Rank 05 | AURAS-XLS-R / AASIST | INT8 ONNX | FP16 ONNX | FP16 ONNX |
| Rank 06 | VISTA-AVSC | INT8 ONNX | FP16 ONNX | FP16 ONNX |
| Rank 10 | VISTA-CVI detector / ANPR | INT8 ONNX | FP16 TensorRT | FP16 TensorRT |

### 3.2 Celery queue concurrency (`ps05/workers/celery_app.py`)

- `CELERY_WORKER_CONCURRENCY`: Tier A = 2, Tier B = 4, Tier C = 8 per worker node.
- `CELERY_TASK_QUEUES`: `cpu_forensic` (all tiers), `gpu_forensic` (Tiers B/C), `archive_worm` (Tier C).
- `worker_init` signal: `verify_all_weights_strict()` runs before the worker accepts its first task; on `ModelIntegrityBootError` the worker exits with code 1 and never admits tasks.

### 3.3 Quantization calibration drift bound

`Delta ECE = ECE_INT8 - ECE_FP32` measured on the Rank 02 `CDVF-HybridGNN` validation set; requirement `Delta ECE <= 0.008` ensures Tier A field workstations preserve courtroom calibration guarantees.

---

## 4. Zero-Egress Network Isolation & Pickle-Ban Security Architecture

### 4.1 Defense-in-depth layers

| Layer | Mechanism | Enforcement point |
|---|---|---|
| L1 — Env locks | `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` | `ps05/infra/resources.py` at import |
| L2 — Socket guard | `socket.create_connection` / `getaddrinfo` interceptor; allow `127.0.0.1`/`::1`/allowlist only | `AirGapRuntimeEnforcer` (context-managed, global for workers) |
| L3 — Container | `--network=none`, read-only rootfs, `/models:ro` mount | Celery worker container spec |
| L4 — Loader whitelist | `.onnx` / `.safetensors` / `.json_pack` only; `.pt`/`.pth`/`.pkl`/`.joblib` -> `UnsafeModelFormatError` | `SignedModelWeightRegistry` |
| L5 — Path traversal | `relative_path` resolved under `/models` root; `..` or escape -> `PathTraversalError` | `SignedModelWeightRegistry` |
| L6 — Covert channel | DNS tunneling blocked at socket guard (no external DNS resolution) | `AirGapRuntimeEnforcer` |

### 4.2 Socket guard behavior

- Localhost connections (`127.0.0.1`, `::1`) and allowlisted internal lab broker IPs: **allowed**.
- Any external host (`8.8.8.8`, `1.1.1.1`, `huggingface.co`, `pypi.org`, etc.): `AirGapEgressViolationError` raised, connection never established, event written to `airgap_egress_audit_logs`.
- Never retried, never silently bypassed.

---

## 5. Cross-Subsystem Integration Contracts

### 5.1 Feed into Rank 14 `UFREDF` `ReproducibilityManifest`

`DeterministicRuntimeGuard` exports at every verified boot:

| Rank 14 `ReproducibilityManifest` field | Source |
|---|---|
| `model_weight_hashes` | `{filename: sha256 hex}` from `weights.manifest.json` artifacts |
| `manifest_signature_sha256` | `SHA256( JCS( ed25519_signatures ) )` |
| `sbom_sha256` | `SHA256( CycloneDX SBOM bytes )` |
| `calibration_profile_hashes` | `{profile_id: sha256 hex}` from artifact calibration profiles |

### 5.2 Read-only model loading for Ranks 02, 03, 05, 06, 10, and 16

Ranks 02 (`CDVF-HybridGNN`), 03 (`AIF-IMLF`), 05 (`AURAS-XLS-R/AASIST`), 06 (`VISTA-AVSC`), 10 (`VISTA-CVI`), and future Rank 16 (`Document/Medical Forgery Engine`) load weights **read-only** from `/models:ro` via `SignedModelWeightRegistry`. No rank writes to the model directory; any write attempt is an `AirGapViolationEvent`.

### 5.3 Deterministic worker admission (`ps05/core/admission.py`)

`admission.admit_worker(tier, node_id)` checks `WorkerBootAttestationRecord.attestation_status == VERIFIED` and `airgap_enforced == True` before registering the node in `ps05/workers/celery_app.py`. Unverified nodes are refused admission and logged to `airgap_egress_audit_logs`.

### 5.4 Rank 16 handoff

Rank 15's verified `.onnx` / `.safetensors` OCR/vision weights (document forgery, medical certificate analysis) load cleanly for **Rank 16** (`docs/rank_16_doc_medical_forgery_engine/`) through the same `SignedModelWeightRegistry` interface — no Rank 15 code change required; the manifest schema is forward-compatible.

*End of architecture.md.*
