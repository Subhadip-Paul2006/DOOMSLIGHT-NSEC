# Rank 01 implementation and release gates

## Repository integration map

| File | Concrete change and ownership |
|---|---|
| `ps05/shared/integrity.py` | Preserves existing SHA-256/SHA3-512 raw hasher; adds RFC 8785 canonical bytes, domain-separated Ed25519 sign/verify, RFC 6962 in-memory tree builder. |
| `ps05/shared/ingestion.py` | Existing `stage_then_commit` retains staged, bounded, manifest-verified commit; production vault adapter must enforce object-lock/retention and DB transaction coupling. |
| `ps05/engines/trans_lineage.py` | Adds bounded ISO-BMFF atom walker, source-labelled platform signals, conservative graph, verified-exhibit entry point and generation lower-bound estimator. It is cross-cutting, not a sixth VISTA engine. |
| `ps05/engines/cmms.py` | Existing metadata-snapshot owner remains; atom walker becomes a CMMS output only after a versioned `BitstreamReverseEngineeringReport` contract and parser-sandbox review. |
| `ps05/engines/vista/vre/decoder.py` | Sole decoder feeds GOP, SPS/PPS, PTS/DTS and VPF observations; TransLineage must not duplicate this decoder. |
| `ps05/reporting/certificates.py` | Adds validated Part A/Part B data and independent party, expert and node Ed25519 signatures over RFC 8785 data. Node signature is a technical attestation only. |
| `ps05/db/models.py` and Alembic | `trd.md` defines four target tables; migration, RLS and append-only grants are required before durable use. |
| `ps05/api/cases.py`, `ps05/cli/main.py` | Existing case/API and serve/worker/migrate/version commands remain the only published surfaces. Evidence and certificate routes are gated on durable storage, auth and legal review. |
| `tests/unit/test_rank01_custody_lineage.py` | Exercises hash halt, parser bounds, metadata spoof status, Merkle replay, generation lower bound and signature tamper rejection. |

The target `ps05/engines/ufredf.py` in the brief does not exist. Canonical ownership is `ps05.reporting`; the certificate compiler is placed there. The engine registry enumerates executable §23.15 adapters; adding a new descriptor without a TRD execution-matrix update would misrepresent operational readiness. The pure `trans_lineage` service is integrated after CMMS/VRE contracts and queue resources are approved.

## Executable usage of the shipped classes

These blocks run on Python 3.11/3.12 with `pip install -e .`; they demonstrate code paths but are not substitutes for a retained vault, HSM or court review.

```python
import hashlib
import io
import struct

from ps05.engines.trans_lineage import inspect_verified_exhibit
from ps05.shared.integrity import MerkleCustodyLedger

def box(tag: bytes, body: bytes = b"") -> bytes:
    return struct.pack(">I4s", len(body) + 8, tag) + body

raw = box(b"ftyp", b"isom") + box(b"moov") + box(b"mdat")
digest = hashlib.sha256(raw).hexdigest()
digest3 = hashlib.sha3_512(raw).hexdigest()
inspection, graph = inspect_verified_exhibit(
    io.BytesIO(raw), size=len(raw), expected_sha256=digest,
    expected_sha3_512=digest3,
    filename="VID-20260101-WA0001.mp4"
)
assert graph.exhibit_sha256 == digest
assert graph.hops[0].status == "INSUFFICIENT"
assert graph.hops[0].order is None

ledger = MerkleCustodyLedger()
events = [
    {"sequence": 1, "action": "ACQUIRED", "exhibit_sha256": digest},
    {"sequence": 2, "action": "SEALED", "exhibit_sha256": digest},
]
for event in events:
    ledger.append(event)
assert ledger.verify(events, ledger.root())
```

The `IsoBmffAtomTreeInspector` uses bounded box count, depth and scan bytes; its output is structural telemetry, not an MP4 semantic validation. It cannot extract codec SPS/PPS, GOP or frame-level VPF. Those require the canonical VRE decoder and validated media fixtures. The `SocialPlatformFingerprinter` deliberately has no confirmed attribution output. An exact multi-hop graph needs a chain of authenticated exports or intermediate byte-matched exhibits. `MultiGenerationVpfEstimator` records VPF and double-DCT inputs but reports only an authenticated lower bound until labelled calibration data exists.

```python
from ps05.engines.trans_lineage import MultiGenerationVpfEstimator

estimate = MultiGenerationVpfEstimator().estimate(
    authenticated_transforms=2, vpf_score=0.74, double_dct_ratio=11.0
)
assert estimate.minimum == 2 and estimate.maximum is None
assert estimate.status == "LOWER_BOUND_ONLY"
```

The certificate compiler accepts human signatures over the exact canonical payload, verifies them, and adds a node signature over the payload plus signatures and key IDs. A caller must validate signer enrollment, revocation, authorization, IST zone, legal regime and the hash report. The caller must never fill `lawful_control=True` from the filename, EXIF, or container metadata. Full construction and tamper verification is executable in `tests/unit/test_rank01_custody_lineage.py`.

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ps05.shared.integrity import canonical_json, sign_canonical, verify_canonical

party_key = Ed25519PrivateKey.generate()
declaration = {"person": "test party", "claim": "reviewed by signer"}
signature = sign_canonical(declaration, party_key)
verify_canonical(declaration, signature, party_key.public_key())
assert canonical_json({"b": 2, "a": 1}) == canonical_json({"a": 1, "b": 2})
```

## Verification commands and observed scope

```powershell
python -m pytest tests/unit/test_rank01_custody_lineage.py -q
python -m pytest tests/shared tests/integration -q
python -m ruff check ps05/shared/integrity.py ps05/engines/trans_lineage.py ps05/reporting/certificates.py tests/unit/test_rank01_custody_lineage.py
```

The first command currently covers nine focused tests. Additional required tests use retained storage, PostgreSQL and a curated media chain: WORM privileged-overwrite attempt; readback during crash recovery; signed tree-head inclusion and consistency; WhatsApp-to-Drive-to-Telegram intermediate exhibits; VRE GOP and VPF labelled generations; spoofed MP4 handler and EXIF; calibrated platform false-attribution rate; HSM/TSA validation; PDF/A rendering and legal form comparison. A single synthetic final MP4 cannot truthfully verify historical WhatsApp-to-Drive-to-Telegram transfer.

## Rank 02 handoff

The `CompressionDegradationProfile` schema in `trd.md` is the versioned handoff. Rank 02 receives `observed_transform_count`, `candidate_hops`, codec/resolution/frame-rate/audio history, uncertainty and calibration corpus ID, all bound to the exhibit SHA-256. Its Platt or conformal model selects a stratum only when calibration data supports the observed degradation. For unsupported or unknown multi-hop profiles it returns `ABSTAIN` and records the reason; it must not tighten or loosen thresholds from a guessed platform. The handoff is blocked until a stored, validated Pydantic schema and RLS-protected graph version exist.

## Completion gates

1. The four Rank 01 documents and 21 directory names exist; later ranks contain no fabricated content.
2. Original hash pair remains SHA-256/SHA3-512 and a pre-parser mismatch halts.
3. Parser bounds, metadata spoof labelling, Merkle root replay/inclusion and signature alteration tests pass.
4. Durable WORM and custody tables, migrations, RLS, signed tree heads, inclusion proofs, RFC 3161 validation, API/CLI workflow, PDF/A output and calibrated six-layer model remain **open release gates**. These gates prevent a “100% complete” or court-certified claim for this iteration.



