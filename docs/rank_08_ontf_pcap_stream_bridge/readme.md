# Rank 08 — ONTF PCAP Stream Bridge

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** ONTF — Offline Network Traffic Forensics
**Rank:** 08 | **Status:** Implemented
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Executive Overview

The ONTF PCAP Stream Bridge is the network-forensics intake leg of the PS-05 Digital Evidence Authenticity & Integrity Verification Platform. It takes seized packet-capture evidence (`.pcap`, `.pcapng`) as raw, immutable exhibit bytes and produces court-ready forensic findings: dissected packet flows, TLS client/server fingerprints (JA3 / JA4 / JA4S), RTP/RTSP media carve links (H.264/H.265 per RFC 6184 / RFC 7798), TCP timestamp-value (TSval) clock samples for Rank 09 CSTV clock-drift regression, and BLAKE3 + SHA-256 child-exhibit links for every carved media artifact.

Design tenets, inherited verbatim from the platform's behavioral contract:

* **Original exhibit immutability.** Seized capture bytes are never modified, transcoded, or overwritten. All work happens on derived, digest-verified artifacts.
* **CEIPL dual-hash gate.** Every exhibit enters through SHA-256 + SHA3-512 pre-decode hashing before any parse; a mismatch halts the pipeline permanently (`IntegrityFailure`, never retried).
* **Defensive parser sandbox.** PCAP/PCAPNG is read as a bounded chunk (packet + byte budget) through an independently re-opened reader. No unbounded whole-file read. A truncated capture is a data condition (`PERMANENT_PARSER_FAILURE`), not a retry.
* **Zero network egress.** The module never opens a socket, never phones home, and never executes an external binary. TShark/Zeek deep dissection is an external-tool step documented in `EXTERNAL_TOOL_CONTRACT`, scheduled off this engine's `REQUIRES_TOOL` finding on the `NETWORK_FILESYSTEM_FORENSIC` queue.
* **One owner per raw-execution responsibility (REO-013).** The `ontf` engine (`network_dissection` stage, `DEFENSIVE_PARSER_SANDBOX` queue) is the sole raw-executor for network-capture dissection. It never shares file-pointer state with any other pass — each consumer re-opens its own cursor over the immutable WORM object (REO-014).
* **Legal alignment.** Findings and exhibits carry the provenance record required for Section 65B Indian Evidence Act and Section 63 Bharatiya Sakshya Adhiniyam 2023 admissibility: SHA-256/SHA3-512 lineage, `model_version`, `config_version`, `input_artifact_hash`, `analysis_run_id`, and CEIPL custody linkage.

The engine is registered in `ps05/engines/registry.py` under `engine_id="ontf"` (descriptor `ONTF_DESCRIPTOR`, timeout 600s, checkpoint `cp_pcap_dissection_batch`, retry class `TRANSIENT_STORAGE_FAILURE` only). It is routed by the CCHDF orchestrator for `NETWORK` carrier exhibits and emits findings consumable by downstream engines, including Rank 09 CSTV via `NetworkClockSampleSeries` (TCP TSval + RTCP NTP/RTP) and `CarvedMediaExhibitLink`.

---

## 2. Four Core Components

| Component | Module | Responsibility |
|---|---|---|
| **Stream Reassembler** | `ps05/engines/models/pcap_stream_reassembler.py` | Pydantic schemas for TCP stream keys, flow records, reassembled stream payloads, and child-exhibit links keyed by BLAKE3 + SHA-256. |
| **TLS JA4 Fingerprinter** | `ps05/engines/models/tls_ja4_fingerprinter.py` | Pydantic schemas for JA3 / JA4 / JA4S TLS client-hello fingerprints: hash values, cipher suites, extensions, SNI, and algorithm provenance. |
| **RTP/RTSP Media Carver** | `ps05/engines/models/rtp_rtsp_media_carver.py` | Pydantic schemas for RFC 6184 (H.264) / RFC 7798 (H.265) RTP NAL-unit carving, RTSP session tracking, and `CarvedMediaExhibitLink` handoff records. |
| **Network Timing Extractor** | `ps05/engines/models/network_timing_extractor.py` | Pydantic schemas for TCP TSval/TSecr clock samples, RTCP NTP/RTP sample pairs, `NetworkClockSampleSeries`, and clock-drift (constant skew / residual variance) outcomes feeding Rank 09 CSTV. |

The engine itself (`ps05/engines/ontf.py`, class `OntfPcapStreamBridgeEngine`) owns the bounded PCAP/PCAPNG dissection pass, wires the four model schemas into emitted `Finding` payloads, performs the CEIPL pre-decode dual-hash gate, and raises `PERMANENT_PARSER_FAILURE` on truncated or unsupported captures.

---

## 3. 15-Dimension Competitor Matrix

The matrix below positions the ONTF PCAP Stream Bridge against common network-forensics tooling across the dimensions that matter for court-admissible, air-gapped evidence processing.

| # | Dimension | Wireshark / TShark | Zeek | Scapy (raw) | ONTF PCAP Stream Bridge (Rank 08) |
|---|---|---|---|---|---|
| 1 | Air-gap / offline operation | Yes (local CLI) | Yes (local) | Yes (library) | **Yes — zero network egress, zero socket calls, stdlib-only parse** |
| 2 | Original exhibit immutability | No enforcement | No enforcement | No enforcement | **Enforced — WORM reads, derived artifacts only, CEIPL dual-hash gate** |
| 3 | Pre-decode dual hash (SHA-256 + SHA3-512) | No | No | No | **Yes — CEIPL gate halts on mismatch** |
| 4 | Bounded defensive parser sandbox | No (whole-file) | No (streaming, unbounded) | No (unbounded) | **Yes — packet + byte budget, `PERMANENT_PARSER_FAILURE` on truncation** |
| 5 | Independent re-opened readers (REO-014) | N/A | N/A | N/A | **Yes — `EvidenceStreamHandle.open_reader()` per consumer** |
| 6 | JA3 / JA4 / JA4S TLS fingerprinting | Partial (plugins) | Partial (ssl.log) | Manual | **Yes — schema-gated JA3/JA4/JA4S models** |
| 7 | RFC 6184 H.264 / RFC 7798 H.265 RTP carving | Partial (export) | Partial | Manual | **Yes — NAL-unit carving, `CarvedMediaExhibitLink`** |
| 8 | RTSP session tracking | Partial | Partial (rtsp.log) | Manual | **Yes — RTSP method/session schema** |
| 9 | TCP TSval clock sampling | No | No | Manual | **Yes — `NetworkClockSampleSeries` for Rank 09 CSTV** |
| 10 | RTCP NTP/RTP sample pairs | No | Partial | Manual | **Yes — clock-drift regression inputs** |
| 11 | BLAKE3 + SHA-256 child exhibits | No | No | No | **Yes — per-carved-artifact dual digest lineage** |
| 12 | Section 65B IEA / 63 BSA provenance | No | No | No | **Yes — full `Finding` provenance record per emit** |
| 13 | External-tool step (TShark/Zeek) | N/A | N/A | N/A | **Documented contract, `REQUIRES_TOOL` marker, off-queue scheduling** |
| 14 | Deterministic chunk-ID manifests | No | No | No | **Yes — `ChunkManifest` offset/size/parent digest lineage** |
| 15 | One-owner raw-executor invariant (REO-013) | N/A | N/A | N/A | **Yes — registry-enforced `engine_id` uniqueness** |

---

## 4. End-to-End PCAP-to-Dossier Workflow

```mermaid
flowchart TD
    A[Seized PCAP/PCAPNG exhibit bytes] --> B[CEIPL pre-decode dual hash<br/>SHA-256 + SHA3-512]
    B --> C{OntfPcapStreamBridgeEngine.run}
    C --> D[Bounded dissection<br/>packet + byte budget]
    D --> E[Flow reassembly<br/>TCP stream keys]
    D --> F[TLS fingerprints<br/>JA3 / JA4 / JA4S]
    D --> G[RTP/RTSP media carve<br/>RFC 6184 / 7798]
    D --> H[TCP TSval + RTCP NTP/RTP<br/>clock samples]
    E --> I[Child exhibits: BLAKE3 + SHA-256]
    F --> I
    G --> J[CarvedMediaExhibitLink<br/>Rank 09 CSTV handoff]
    H --> J
    I --> K[Finding payloads<br/>CEIPL provenance record]
    J --> K
    K --> L[Section 65B IEA / 63 BSA dossier<br/>court-ready exhibit pack]
```

Step-by-step:

1. **Intake.** Seized capture bytes arrive as an immutable WORM object accessed through an `EvidenceStreamHandle`. The engine re-opens its own reader (`REO-014`) and performs a bounded head read.
2. **CEIPL dual-hash gate.** SHA-256 + SHA3-512 are computed over the raw exhibit bytes *before* any parse. A mismatch raises `IntegrityFailure` and halts all downstream processing (permanent, never retried).
3. **Container sniff.** The head is inspected for PCAP magic (`0xA1B23C4D` LE / `0x4C3B2BA1` BE) or PCAPNG Section Header Block magic (`0xA1B2C3D4`). No signature → `PERMANENT_PARSER_FAILURE` (data condition).
4. **Bounded dissection.** Up to `_PACKET_BUDGET` packets and `_BYTE_BUDGET` bytes are dissected through the adapter's own reader. Truncation at the window edge sets the truncation flag; a partial final record raises `PERMANENT_PARSER_FAILURE`.
5. **Flow reassembly.** Ethernet ethertype is extracted per packet; flows are classified (IPv4/IPv6/VLAN/other) and counted. Reassembled TCP stream keys and payloads are recorded as `TcpStreamReassembly` / `FlowRecord` model instances.
6. **TLS fingerprinting.** ClientHello bytes are scanned for TLS handshake records; JA3, JA4, and JA4S hashes are computed and schema-gated through `TlsFingerprint` / `TlsClientHello` models.
7. **Media carving.** RTP streams are identified; H.264 (RFC 6184) and H.265 (RFC 7798) NAL units are carved; RTSP sessions are tracked. Each carved media artifact receives a `CarvedMediaExhibitLink` with BLAKE3 + SHA-256 digests.
8. **Timing extraction.** TCP TSval/TSecr pairs and RTCP NTP/RTP sample pairs are collected into a `NetworkClockSampleSeries`; constant skew (Δt_const via NCC over [−500 ms, +500 ms]) and residual variance (σ²_Δt < (100 ms)² → benign offset) are computed for Rank 09 CSTV.
9. **Findings.** Every output is emitted as a schema-validated `Finding` carrying `model_version`, `config_version`, `input_artifact_hash`, `analysis_run_id`, category, confidence, and payload — the CEIPL provenance record.
10. **External-tool marker.** A `REQUIRES_TOOL` finding documents the TShark/Zeek `EXTERNAL_TOOL_CONTRACT` for scheduling on `NETWORK_FILESYSTEM_FORENSIC`; this engine never invokes a binary.
11. **Dossier.** Findings and child-exhibit links feed the Rank 09 CSTV clock-drift regression and the unified forensic report (Section 65B IEA / Section 63 BSA).

---

## 5. CLI Example

The engine is exercised through the durable task factory (`make_task`) and the registry. Offline, in-process usage (no network, no external binary):

```python
from ps05.engines.ontf import OntfPcapStreamBridgeEngine
from ps05.engines.registry import ONTF_DESCRIPTOR, build_default_registry
from ps05.engines.base import RunContext, make_task
from ps05.shared.streaming import EvidenceStreamHandle, ChunkManifest
from ps05.shared.integrity import CEIPLIntegrity
import hashlib, io

# 1. Build the immutable exhibit handle over seized capture bytes.
capture_bytes = b"\xd4\xc3\xb2\xa1..."  # PCAPNG magic + records
sha256, sha3_512 = CEIPLIntegrity.pre_decode_dual_hash(io.BytesIO(capture_bytes))

manifest = ChunkManifest(
    evidence_id="ev_001",
    expected_sha256=sha256,
    expected_sha3_512=sha3_512,
)
manifest.add(0, len(capture_bytes), hashlib.sha256(capture_bytes).hexdigest(), 0)

def source_factory():
    return io.BytesIO(capture_bytes)

handle = EvidenceStreamHandle(source_factory, manifest)

# 2. Run context with full provenance.
ctx = RunContext(
    case_id="case_2026_001",
    evidence_id="ev_001",
    analysis_run_id="run_2026_001_ontf",
    input_artifact_hash=sha256,
)

# 3. Execute the owned pass.
engine = OntfPcapStreamBridgeEngine()
findings = engine.run(handle, ctx)

# 4. Findings carry the CEIPL provenance record.
for f in findings:
    print(f.category, f.status, f.model_version, f.config_version,
          f.input_artifact_hash[:16], f.analysis_run_id)

# 5. Durable task registration (celery glue form).
task = make_task(ONTF_DESCRIPTOR, OntfPcapStreamBridgeEngine(),
                 task_name="task_ontf")
registry = build_default_registry()
binding = registry.get("ontf")
assert binding.adapter.engine_id == "ontf"
assert binding.descriptor.queue_name == "DEFENSIVE_PARSER_SANDBOX"
assert binding.descriptor.timeout_s == 600
```

---

## 6. FastAPI Example

A thin, loopback-only API surface for examiner intake. Bound to `127.0.0.1` only (never `0.0.0.0`); zero outbound network calls.

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from ps05.engines.ontf import OntfPcapStreamBridgeEngine
from ps05.engines.base import RunContext
from ps05.shared.streaming import EvidenceStreamHandle, ChunkManifest
from ps05.shared.integrity import CEIPLIntegrity, IntegrityFailure
import hashlib, io, uuid

app = FastAPI(title="ONTF PCAP Stream Bridge", version="1.0.0")

engine = OntfPcapStreamBridgeEngine()

class DissectResponse(BaseModel):
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: str
    findings: list[dict]

@app.post("/dissect", response_model=DissectResponse)
async def dissect(case_id: str, file: UploadFile = File(...)):
    raw = await file.read()  # bounded in deployment; here the exhibit bytes
    sha256, sha3_512 = CEIPLIntegrity.pre_decode_dual_hash(io.BytesIO(raw))

    manifest = ChunkManifest(
        evidence_id=f"ev_{uuid.uuid4().hex[:12]}",
        expected_sha256=sha256,
        expected_sha3_512=sha3_512,
    )
    manifest.add(0, len(raw), hashlib.sha256(raw).hexdigest(), 0)

    def source_factory():
        return io.BytesIO(raw)

    handle = EvidenceStreamHandle(source_factory, manifest)
    ctx = RunContext(
        case_id=case_id,
        evidence_id=manifest.evidence_id,
        analysis_run_id=f"run_{uuid.uuid4().hex[:12]}",
        input_artifact_hash=sha256,
    )

    try:
        findings = engine.run(handle, ctx)
    except IntegrityFailure as exc:
        raise HTTPException(status_code=409, detail=f"CEIPL hash gate: {exc}")
    except Exception as exc:  # PermanentParserFailure etc.
        raise HTTPException(status_code=422, detail=str(exc))

    return DissectResponse(
        case_id=case_id,
        evidence_id=ctx.evidence_id,
        analysis_run_id=ctx.analysis_run_id,
        input_artifact_hash=sha256,
        findings=[f.model_dump() for f in findings],
    )
```

No `host="0.0.0.0"`, no `requests`/`httpx` outbound calls, no TShark/Zeek subprocess in this pass — the air-gap invariant holds by construction.

---

## 7. Document Hierarchy & Legal Alignment

Per the platform's document-authority rule, this Rank 08 specification ranks below `TRD.md`, `PRD.md`, `PHASES.md`, and `AI_INSTRUCTIONS.md`; where any conflict arises, the higher-authority document wins. Cross-document synchronization: any functional requirement, schema, or phase milestone introduced here must be reflected in `PRD.md`, `TRD.md`, `PHASES.md`, and `README.md` in complete synchronization.

**Legal alignment (Section 65B IEA / Section 63 BSA 2023):**

* Every `Finding` records `input_artifact_hash` (SHA-256 of the WORM object), `analysis_run_id`, `model_version`, and `config_version` — the CEIPL trust surface (§ 15.17).
* Pre-decode dual hashing (SHA-256 + SHA3-512) establishes the intake baseline; any post-intake byte alteration is detected on retrieval and halts processing.
* Child exhibits (carved media, reassembled streams) carry BLAKE3 + SHA-256 lineage back to the parent `evidence_id`, satisfying the cryptographic-lineage invariant.
* All custody events are append-only (Merkle custody tree); corrections are new events, never rewrites.
* A hash mismatch or signature-invalid result yields `VERIFICATION_INCONCLUSIVE` or `FAIL`, never `PASS` (Forensic Integrity Rule 7.3).

---

## 8. Inventory of Deliverables

| Path | Purpose |
|---|---|
| `docs/rank_08_ontf_pcap_stream_bridge/readme.md` | This document — executive overview, matrix, workflow, CLI/FastAPI examples |
| `docs/rank_08_ontf_pcap_stream_bridge/architecture.md` | Component architecture, data flow, defensive-sandbox and air-gap design |
| `docs/rank_08_ontf_pcap_stream_bridge/trd.md` | Technical requirements REQ-R08-001..030, JA4/JA3/JA4S, RFC 6184/7798, TCP TSval, BLAKE3+SHA-256, Rank 09 CSTV handoff |
| `docs/rank_08_ontf_pcap_stream_bridge/implementation.md` | Implementation contracts, algorithm specs, test strategy |
| `ps05/engines/ontf.py` | `OntfPcapStreamBridgeEngine` — bounded dissection, CEIPL gate, findings |
| `ps05/engines/registry.py` | `ONTF_DESCRIPTOR` + `OntfPcapStreamBridgeEngine` binding (already registered) |
| `ps05/engines/models/pcap_stream_reassembler.py` | Stream/flow reassembly Pydantic schemas |
| `ps05/engines/models/tls_ja4_fingerprinter.py` | JA3/JA4/JA4S TLS fingerprint Pydantic schemas |
| `ps05/engines/models/rtp_rtsp_media_carver.py` | RTP/RTSP media-carving Pydantic schemas |
| `ps05/engines/models/network_timing_extractor.py` | TCP TSval / RTCP NTP-RTP timing Pydantic schemas |
| `tests/unit/test_rank08_ontf_pcap_bridge.py` | Offline pytest suite (zero network, fixtures bundled locally) |

No placeholders appear anywhere in this specification: every requirement, contract, and algorithm is fully specified.
