# Rank 15 — Air-Gapped Sovereign Signed Weight Registry: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** SovereignAirGap-WeightRegistry — Wave 3 infrastructure
**Rank:** 15 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA)

---

## 1. Formal Technical Requirements & Invariants (REQ-R15-001 .. REQ-R15-030)

| ID | Requirement | Invariant / Threshold |
|---|---|---|
| REQ-R15-001 | Hard pickle ban: `.pt`, `.pth`, `.pkl`, `.joblib` rejected at registry load | `UnsafeModelFormatError` raised; boot never proceeds |
| REQ-R15-002 | Allowed weight formats only: `.onnx`, `.safetensors`, `.json_pack` | Any other extension -> rejection |
| REQ-R15-003 | Symlink / path-traversal prevention: `relative_path` confined under `/models` root | `..` or escape -> `PathTraversalError` |
| REQ-R15-004 | Manifest digest: `H_manifest = SHA256( JCS( ManifestBody ) )` | Canonical JSON (RFC 8785); key-order independent |
| REQ-R15-005 | Root-key Ed25519 signature mandatory: `Verify_root( pk_root, sigma_root, H_manifest ) == True` | Invalid/missing signature -> `ModelIntegrityBootError` |
| REQ-R15-006 | Release-key signature mandatory | Invalid -> `ModelIntegrityBootError` |
| REQ-R15-007 | Optional 2-of-3 lab quorum countersignature (Tier C) | `pk_lab` from local HSM; invalid quorum -> rejection |
| REQ-R15-008 | Revocation list enforced: revoked keys / `model_id`s / calibration profiles rejected | Revocation list signed, embedded in bundle |
| REQ-R15-009 | Fail-closed worker boot: `verify_all_weights_strict()` in `worker_init` before any task admitted | Any failure -> worker exits code 1, never retried |
| REQ-R15-010 | Boot-time dual-digest verification: SHA-256 + BLAKE3 over every weight file | 4 MiB chunked streaming, zero-allocation |
| REQ-R15-011 | Verification throughput >= 400 MiB/s | Measured on Tier B reference hardware |
| REQ-R15-012 | Any missing, unsigned, corrupted, tampered, or banned-format file -> `ModelIntegrityBootError` | Permanent halt; never retried silently |
| REQ-R15-013 | `WorkerBootAttestationRecord` emitted at every boot | Fields: worker_node_id, tier, boot_utc_ns, airgap_enforced, verified_artifact_count, manifest_sha256, attestation_status |
| REQ-R15-014 | Attestation status must be `VERIFIED` before worker admits tasks | `admission.admit_worker` refuses unverified nodes |
| REQ-R15-015 | Zero outbound network packets during full offline test execution | `AirGapRuntimeEnforcer` blocks all non-allowlisted hosts |
| REQ-R15-016 | Air-gap env locks enforced: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` | All set before model library imports |
| REQ-R15-017 | Socket egress guard allows only `127.0.0.1`/`::1` and allowlisted internal lab broker IPs | `8.8.8.8`, `huggingface.co`, etc. -> `AirGapEgressViolationError` |
| REQ-R15-018 | Celery worker containers run `--network=none` with read-only rootfs and `/models:ro` | No writable model path, no outbound interface |
| REQ-R15-019 | Deterministic math: fixed seeds across `random`/`numpy`/`torch`; deterministic ONNX Runtime; pinned thread counts | Re-run reproduces identical verdicts |
| REQ-R15-020 | Deterministic re-run parity: <= 1e-5 max abs diff on identical hardware | Same exhibit, 6 months apart |
| REQ-R15-021 | Quantization calibration drift: `Delta ECE <= 0.008` (INT8 vs FP32) | Preserves Rank 02 courtroom calibration |
| REQ-R15-022 | Rank 14 `ReproducibilityManifest` feed: `model_weight_hashes`, `manifest_signature_sha256`, `sbom_sha256`, `calibration_profile_hashes` | Populated from verified boot |
| REQ-R15-023 | Read-only model loading for Ranks 02, 03, 05, 06, 10, 16 | No rank writes to `/models`; write attempt -> `AirGapViolationEvent` |
| REQ-R15-024 | Full CycloneDX 1.5 SBOM coverage (100% of artifacts) | `sbom_sha256` in manifest; SBOM in bundle |
| REQ-R15-025 | Monotonic `manifest_version` pinning — downgrade / rollback rejected | Registry rejects lower or equal version on update |
| REQ-R15-026 | Bundle format `.tar.zst` + Ed25519 signature pack + revocation list | Offline-verifiable with root public key |
| REQ-R15-027 | Three deployment tiers supported: A (Field CPU), B (SFSL GPU), C (NCFL rack) | Exact quantization/memory/queue profiles per §architecture.md §3 |
| REQ-R15-028 | Tier C HSM / RFC 3161 TSA support | Local HSM for `pk_lab`; TSA timestamps for attestation |
| REQ-R15-029 | CLI commands: `ps05 weights sign`, `ps05 weights verify --strict`, `ps05 airgap selftest`, `ps05 weights sbom`, `ps05 weights list` | All offline, exit codes 0/1/2 |
| REQ-R15-030 | Audit logging: every boot attestation and every egress violation written to SQL tables | `worker_boot_attestations`, `airgap_egress_audit_logs` |

---

## 2. Cryptographic & Reproducibility Formulations

### 2.1 Canonical manifest digest & multi-signature verification

All manifest bodies serialized with **RFC 8785 Canonical JSON (JCS)** via `ps05.shared.integrity.canonical_json`.

```
H_manifest = SHA256( JCS( ManifestBody ) )
```

where `ManifestBody = { manifest_version, ps05_release_tag, created_utc, artifacts, sbom_sha256 }`.

Multi-signature verification:

```
Verify_root( pk_root, sigma_root, H_manifest )    == True   // mandatory
Verify_release( pk_release, sigma_release, H_manifest ) == True   // mandatory
Verify_lab( pk_lab, sigma_lab, H_manifest )       == True   // optional 2-of-3 quorum, Tier C
```

### 2.2 Streaming dual-digest weight verification

For each artifact file at `relative_path`, chunked 4 MiB streaming:

```
sha256_stream = SHA256()
blake3_stream = BLAKE3()
for chunk in read_file(4 MiB):
    sha256_stream.update(chunk)
    blake3_stream.update(chunk)

assert sha256_stream.hexdigest() == artifact.sha256
assert blake3_stream.hexdigest() == artifact.blake3
```

Any 1-bit mismatch -> `ModelIntegrityBootError`. Zero-allocation streaming (no full-file read into memory).

### 2.3 Quantization calibration drift bound

```
Delta ECE = ECE_INT8 - ECE_FP32
```

measured on the Rank 02 `CDVF-HybridGNN` calibration set; requirement `Delta ECE <= 0.008`.

### 2.4 Deterministic re-run parity bound

```
max_abs_diff( verdict_run_1, verdict_run_2 ) <= 1e-5
```

on identical hardware, same exhibit, fixed seeds across `random`/`numpy`/`torch`, deterministic ONNX Runtime session options, pinned thread counts.

### 2.5 Rank 14 `ReproducibilityManifest` feed digest

```
manifest_signature_sha256 = SHA256( JCS( ed25519_signatures ) )
sbom_sha256 = SHA256( CycloneDX_SBOM_bytes )
model_weight_hashes = { filename: SHA256(weight_bytes) }
calibration_profile_hashes = { profile_id: SHA256(calibration_bytes) }
```

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

All models inherit `pydantic.BaseModel` with `ConfigDict(frozen=True, str_strip_whitespace=True)`.

```python
class SignedModelArtifactEntry(BaseModel):
    model_config = ConfigDict(frozen=True)
    model_id: str                              # e.g. "cdvf_gnn_detector"
    subsystem_rank: str                        # e.g. "rank_02"
    format: Literal["onnx", "safetensors", "json_pack"]
    precision: Literal["fp32", "fp16", "int8"]
    relative_path: str                         # confined under /models root
    byte_size: int                             # ge 0
    sha256: str                                # pattern ^[0-9a-f]{64}$
    blake3: str                                # pattern ^[0-9a-f]{64}$
    calibration_profile_id: str


class SignedWeightsManifest(BaseModel):
    model_config = ConfigDict(frozen=True)
    manifest_version: Literal["1.0.0"]
    ps05_release_tag: str
    created_utc: str                           # ISO 8601 UTC
    artifacts: list[SignedModelArtifactEntry]
    sbom_sha256: str                           # pattern ^[0-9a-f]{64}$
    ed25519_signatures: list[dict[str, str]]   # {key_id, signature_b64, signed_at_utc}


class WorkerBootAttestationRecord(BaseModel):
    model_config = ConfigDict(frozen=True)
    worker_node_id: str
    tier: Literal["A", "B", "C"]
    boot_utc_ns: int                           # ge 0
    airgap_enforced: bool
    verified_artifact_count: int               # ge 0
    manifest_sha256: str                       # pattern ^[0-9a-f]{64}$
    attestation_status: Literal["VERIFIED", "FAILED"]


class AirGapViolationEvent(BaseModel):
    model_config = ConfigDict(frozen=True)
    timestamp_ns: int                          # ge 0
    blocked_host: str
    blocked_port: int
    caller_module: str
    action_taken: Literal["BLOCKED", "LOGGED"]
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Appended to `ps05/db/models.py` (no existing columns modified). Migration: `alembic revision --autogenerate -m "rank_15_weight_registry"` then `alembic upgrade head`.

```python
from sqlalchemy.dialects import postgresql
from sqlalchemy import BigInteger, Column, ForeignKey, String, Text, Boolean, Enum
import uuid


class WorkerBootAttestation(Base):
    __tablename__ = "worker_boot_attestations"
    attestation_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    worker_node_id = Column(String, nullable=False, index=True)
    tier = Column(String(1), nullable=False)              # "A" | "B" | "C"
    boot_utc_ns = Column(BigInteger, nullable=False)
    airgap_enforced = Column(Boolean, nullable=False, default=True)
    verified_artifact_count = Column(BigInteger, nullable=False, default=0)
    manifest_sha256 = Column(String(64), nullable=False)
    attestation_status = Column(String, nullable=False)   # "VERIFIED" | "FAILED"
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=True, index=True)


class SignedWeightManifest(Base):
    __tablename__ = "signed_weight_manifests"
    manifest_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    manifest_version = Column(String, nullable=False)
    ps05_release_tag = Column(String, nullable=False)
    h_manifest = Column(String(64), nullable=False, index=True)
    sbom_sha256 = Column(String(64), nullable=False)
    created_utc = Column(String, nullable=False)
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=True, index=True)


class AirGapEgressAuditLog(Base):
    __tablename__ = "airgap_egress_audit_logs"
    log_id = Column(postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp_utc_ns = Column(BigInteger, nullable=False)
    blocked_host = Column(String, nullable=False)
    blocked_port = Column(BigInteger, nullable=False)
    caller_module = Column(String, nullable=False)
    action_taken = Column(String, nullable=False)         # "BLOCKED" | "LOGGED"
    dossier_id = Column(String, ForeignKey("ufredf_dossiers.dossier_id"), nullable=True, index=True)
```

All new tables carry `uuid` primary keys and `created_at`/`updated_at` per the platform convention in `ps05/db/models.py`.

---

## 5. Supply-Chain & Threat Model Defenses

| Threat | Defense | Requirement |
|---|---|---|
| Pickle RCE trojan (`.pt`/`.pth`/`.pkl`) | Hard format whitelist; `UnsafeModelFormatError` at load | REQ-R15-001, REQ-R15-002 |
| Silent weight downgrade / rollback | Monotonic `manifest_version` pinning; registry rejects lower/equal version | REQ-R15-025 |
| Symlink traversal outside `/models` | `relative_path` resolved under root; `..`/escape -> `PathTraversalError` | REQ-R15-003 |
| Covert DNS-tunneling exfiltration | Socket guard blocks all external DNS resolution; no external host reachable | REQ-R15-015, REQ-R15-017 |
| Accidental model auto-download / telemetry | `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` | REQ-R15-016 |
| Tampered weight file (1-bit flip) | SHA-256 + BLAKE3 dual digest; `ModelIntegrityBootError` | REQ-R15-010, REQ-R15-012 |
| Tampered manifest / signature | `H_manifest` Ed25519 root + release verification | REQ-R15-004, REQ-R15-005, REQ-R15-006 |
| Compromised signing key | Revocation list embedded in bundle; optional 2-of-3 lab quorum | REQ-R15-007, REQ-R15-008 |
| Silent drift between courtroom runs | Deterministic seeds + `ReproducibilityManifest` feed | REQ-R15-019, REQ-R15-020, REQ-R15-022 |

---

## 6. Traceability Matrix

| REQ-R15 | Implemented in | Verified by |
|---|---|---|
| 001–004 | `SignedModelWeightRegistry` (`ps05/infra/resources.py`) | format/pickle + path-traversal tests |
| 005–008 | Ed25519 multi-sig + revocation (`ps05/infra/resources.py`, `bundle_packager.py`) | signature verification tests |
| 009–013 | Fail-closed boot + attestation (`ps05/workers/celery_app.py`, `admission.py`) | `worker_init` hook + attestation record tests |
| 014–018 | `AirGapRuntimeEnforcer` (`ps05/infra/resources.py`) | socket egress + env lock tests |
| 019–022 | `DeterministicRuntimeGuard` + Rank 14 feeder | deterministic parity + manifest feed tests |
| 023–024 | Read-only loading + CycloneDX SBOM (`bundle_packager.py`) | SBOM coverage + write-attempt tests |
| 025–030 | Monotonic version + tiers + CLI + audit (`resources.py`, `cli/main.py`, DB) | version-pin + tier + CLI exit-code + DB tests |

*End of trd.md.*
