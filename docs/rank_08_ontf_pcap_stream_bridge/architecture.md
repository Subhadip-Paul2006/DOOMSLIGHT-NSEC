# Rank 08 — ONTF PCAP Stream Bridge: Architecture

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** ONTF — Offline Network Traffic Forensics
**Rank:** 08 | **Status:** Implemented
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Architecture Overview

The ONTF PCAP Stream Bridge is a defensive-parser-sandbox engine that dissects seized `.pcap` / `.pcapng` exhibits as bounded, digest-verified chunks and emits court-admissible `Finding` records. It sits in the `ps05.engines` hexagonal layer, behind the `EngineRegistry` and the `CCHDF` orchestrator's `NETWORK` carrier route, and feeds Rank 09 CSTV through the `NetworkClockSampleSeries` and `CarvedMediaExhibitLink` handoff contracts.

The architecture is driven by four invariants that are structural, not advisory:

1. **REO-013 (one owner per raw-execution modality):** `engine_id="ontf"` is the sole raw-executor of `network_dissection` on the `DEFENSIVE_PARSER_SANDBOX` queue. The registry rejects any duplicate `(stage_id, queue_name)` row or duplicate `engine_id`.
2. **REO-014 (independent re-opened readers):** Every consumer — triage scanner, this engine, any routed modality adapter — calls `handle.open_reader()` to obtain its own cursor. No shared file-pointer state exists across the scanner→adapter boundary.
3. **CEIPL pre-decode dual-hash gate:** SHA-256 + SHA3-512 over raw exhibit bytes precede any parse; mismatch → `IntegrityFailure`, permanent, never retried, hard-blocks dependents.
4. **Zero network egress:** No socket, no outbound HTTP/DNS, no subprocess to TShark/Zeek in this pass. Deep dissection is an external-tool step documented in `EXTERNAL_TOOL_CONTRACT` and scheduled off-engine.

---

## 2. Component Diagram

```mermaid
flowchart LR
    subgraph WORM["Immutable WORM exhibit store (CEIPL)"]
    E[Seized PCAP/PCAPNG bytes<br/>SHA-256 + SHA3-512 baseline]
    end

    subgraph Handle["EvidenceStreamHandle (TRD 23.17)"]
    R[open_reader() → independent cursor<br/>BoundedStreamReader, chunk-ID keyed]
    end

    subgraph ONTF["OntfPcapStreamBridgeEngine<br/>engine_id=ontf, network_dissection"]
    D[Container sniff:<br/>PCAP / PCAPNG magic]
    P[Bounded dissection:<br/>packet + byte budget]
    F[Flow reassembly<br/>TCP stream keys]
    T[TLS fingerprinting<br/>JA3 / JA4 / JA4S]
    M[RTP/RTSP media carve<br/>RFC 6184 / 7798]
    C[Timing extraction<br/>TCP TSval + RTCP NTP/RTP]
    end

    subgraph Models["Pydantic model schemas<br/>ps05/engines/models/"]
    SR[pcap_stream_reassembler<br/>TcpStreamKey, FlowRecord,<br/>TcpStreamReassembly]
    TF[tls_ja4_fingerprinter<br/>TlsClientHello, TlsFingerprint]
    MR[rtp_rtsp_media_carver<br/>RtpPacket, RtspSession,<br/>CarvedMediaExhibitLink]
    NT[network_timing_extractor<br/>TcpTsvalSample, RtcpNtpSample,<br/>NetworkClockSampleSeries]
    end

    subgraph Out["Findings + handoffs"]
    Fdg[Finding records<br/>CEIPL provenance<br/>Section 65B IEA / 63 BSA]
    CSTV[Rank 09 CSTV<br/>NetworkClockSampleSeries<br/>CarvedMediaExhibitLink]
    EXT[External-tool marker<br/>REQUIRES_TOOL<br/>NETWORK_FILESYSTEM_FORENSIC]
    end

    E --> Handle
    Handle --> ONTF
    ONTF --> D
    D --> P
    P --> F & T & M & C
    F --> SR
    T --> TF
    M --> MR
    C --> NT
    SR & TF & MR & NT --> Fdg
    Fdg --> CSTV
    Fdg --> EXT
```

---

## 3. Data Flow

### 3.1 Ingest → dual-hash gate → bounded dissection

1. **Exhibit intake.** Seized capture bytes are stored in the WORM vault (POSIX `0400` / S3 Object Lock compliance mode). The exhibit is never mutated; all derived artifacts reference the parent `evidence_id` by SHA-256.
2. **Handle construction.** An `EvidenceStreamHandle` wraps a `source_factory` that returns a fresh, independently positioned file-like over the object bytes, plus a `ChunkManifest` carrying deterministic chunk IDs (`sha256(f"{offset}:{size}:{parent_digest}")[:32]`) and optional whole-object `expected_sha256` / `expected_sha3_512`.
3. **CEIPL dual-hash gate.** `CEIPLIntegrity.pre_decode_dual_hash` streams the raw bytes in 1 MiB bounded reads, computing SHA-256 and SHA3-512 *before* any container parse. The computed digests are compared to the manifest expectations; any mismatch raises `IntegrityFailure` and halts the pipeline.
4. **Reader re-open.** `OntfPcapStreamBridgeEngine.run` calls `handle.open_reader()` to obtain its own `BoundedStreamReader` (REO-014), then performs a bounded read capped at `_BYTE_BUDGET` (4 MiB) and `_PACKET_BUDGET` (4096 packets).
5. **Container sniff.** The head is matched against PCAP little-endian magic (`0xA1B23C4D`), PCAP big-endian magic (`0x4C3B2BA1`), or PCAPNG Section Header Block magic (`0xA1B2C3D4`). No match → `PERMANENT_PARSER_FAILURE` (data condition, not retriable).
6. **Dissection.** Records are walked within budget; a partial final record or oversized included-length sets the truncation flag and raises `PERMANENT_PARSER_FAILURE`. Each packet's Ethernet ethertype is extracted (VLAN tags peeled) for flow classification.

### 3.2 Per-dimension analysis (model-schema gated)

Each dissection dimension emits its findings through a Pydantic model schema so a model output is a *result*, never a raw fact:

* **Flow reassembly** (`pcap_stream_reassembler`): `TcpStreamKey(src_ip, src_port, dst_ip, dst_port)` groups packets into flows; `FlowRecord` tallies packet/byte counts and first/last timestamps; `TcpStreamReassembly` holds reassembled payload, BLAKE3 + SHA-256 digests, and child-exhibit reference.
* **TLS fingerprinting** (`tls_ja4_fingerprinter`): `TlsClientHello` captures JA3 / JA4 / JA4S input fields (version, cipher suites, extensions, SNI); `TlsFingerprint` records the computed hashes plus algorithm provenance.
* **Media carving** (`rtp_rtsp_media_carver`): `RtpPacket` (sequence, timestamp, SSRC, payload type, marker, payload) and `RtspSession` (session ID, RTSP URL, method sequence) drive RFC 6184 H.264 / RFC 7798 H.265 NAL-unit carving; `CarvedMediaExhibitLink` binds each carved artifact to the parent exhibit with dual digest.
* **Timing extraction** (`network_timing_extractor`): `TcpTsvalSample` (TSval, TSecr, arrival time, packet offset) and `RtcpNtpSample` (NTP timestamp, RTP timestamp, SSRC) are accumulated into `NetworkClockSampleSeries`; constant skew (Δt_const via NCC over [−500 ms, +500 ms]) and residual variance (σ²_Δt < (100 ms)² → benign offset) are computed for Rank 09 CSTV.

### 3.3 Findings emission → external-tool marker → handoff

Every dimension's result is emitted as a `Finding` (frozen Pydantic) carrying `finding_id`, `engine_id`, `stage_id`, `case_id`, `evidence_id`, `analysis_run_id`, `model_version`, `config_version`, `input_artifact_hash`, `category`, `confidence`, `payload`, `status`. A finding that fails Pydantic validation becomes a permanent `SCHEMA_VALIDATION_FAILURE` (never retried, never silently emitted).

A `REQUIRES_TOOL` finding documents `EXTERNAL_TOOL_CONTRACT` (TShark / Zeek command strings, `NETWORK_FILESYSTEM_FORENSIC` queue, `cp_pcap_dissection_batch` checkpoint) for off-engine scheduling; this engine never invokes a binary.

Outputs feed:
* **Rank 09 CSTV:** `NetworkClockSampleSeries` (TCP TSval + RTCP NTP/RTP) for clock-drift regression, and `CarvedMediaExhibitLink` for carved-media exhibit linkage.
* **Unified forensic dossier (UFREDF):** findings and child-exhibit links compile into the Section 65B IEA / Section 63 BSA court-certified dossier.

---

## 4. Defensive Parser Sandbox Design

| Sandbox property | Mechanism | Enforcement point |
|---|---|---|
| Bounded memory | `_BYTE_BUDGET = 4 MiB` read cap; never whole-file | `run()` read call |
| Bounded packet count | `_PACKET_BUDGET = 4096` record cap | dissection loop |
| Timeout guard | `_ONTF_TIMEOUT_S = 60.0` monotonic deadline | `run()` entry |
| No unbounded loops | `block_len == 0` break in PCAPNG walk | `_dissect_pcapng` |
| Oversized header trap | `incl_len > _MAX_EVIDENCE (65535)` halts pass | `_dissect_pcap` |
| No socket | Module imports no `socket`; never binds/connects | static analysis |
| No subprocess | No `subprocess`/`os.system` in this pass | static analysis |
| Truncation = data condition | `PERMANENT_PARSER_FAILURE`, never retried | task factory retry posture |
| Independent readers | `handle.open_reader()` per call; `reader.close()` in `finally` | REO-014 |

The sandbox is CPU/`PARSER` exec type per `ONTF_DESCRIPTOR` (`ExecType.CPU`, queue `DEFENSIVE_PARSER_SANDBOX`, timeout 600s, retry class `TRANSIENT_STORAGE_FAILURE` only; `INPUT_INVALID` / `PERMANENT_PARSER_FAILURE` / `INTEGRITY_FAILURE` are permanent).

---

## 5. Model Schema Contracts

Four Pydantic model modules live under `ps05/engines/models/`. Each is schema-gated: invalid model output becomes `SCHEMA_VALIDATION_FAILURE`.

### 5.1 `pcap_stream_reassembler.py`

* `TcpStreamKey` — `src_ip: str`, `src_port: int`, `dst_ip: str`, `dst_port: int`; canonical ordering so `(A→B)` and `(B→A)` map to the same bidirectional flow key.
* `FlowRecord` — `flow_key: TcpStreamKey`, `packet_count: int`, `byte_count: int`, `first_ts: float | None`, `last_ts: float | None`, `ethertype: int`.
* `TcpStreamReassembly` — `stream_id: str`, `key: TcpStreamKey`, `payload_sha256: str`, `payload_blake3: str`, `child_exhibit_ref: str | None`, `reassembled_bytes: bytes | None` (bounded; large streams reference the child exhibit instead of embedding bytes).
* `PcapStreamReassemblyResult` — `streams: list[TcpStreamReassembly]`, `flows: list[FlowRecord]`, `total_packets: int`, `truncated: bool`.

### 5.2 `tls_ja4_fingerprinter.py`

* `TlsClientHello` — `ja3_raw: str`, `ja4_fields: dict[str, str]`, `ja4s_fields: dict[str, str]`, `cipher_suites: list[int]`, `extensions: list[int]`, `sni: str | None`, `tls_version: str | None`.
* `TlsFingerprint` — `fingerprint_id: str`, `ja3_hash: str | None`, `ja4_hash: str | None`, `ja4s_hash: str | None`, `algorithm: str`, `confidence: float | None`, `source_offset: int`.
* `TlsFingerprintResult` — `fingerprints: list[TlsFingerprint]`, `client_hellos: list[TlsClientHello]`.

### 5.3 `rtp_rtsp_media_carver.py`

* `RtpPacket` — `sequence: int`, `timestamp: int`, `ssrc: int`, `payload_type: int`, `marker: bool`, `payload: bytes`, `offset: int`.
* `RtspSession` — `session_id: str`, `rtsp_url: str`, `methods: list[str]`, `first_ts: float | None`, `last_ts: float | None`.
* `MediaCarveResult` — `carve_id: str`, `codec: str` (`h264` / `h265` / `unknown`), `rfc: str` (`6184` / `7798`), `nal_units: int`, `payload_sha256: str`, `payload_blake3: str`, `child_exhibit_ref: str | None`.
* `CarvedMediaExhibitLink` — `exhibit_id: str`, `source_pcap_evidence_id: str`, `carve_id: str`, `codec: str`, `offset: int`, `size: int`, `timestamp_range: tuple[float, float] | None`, `sha256: str`, `blake3: str`.

### 5.4 `network_timing_extractor.py`

* `TcpTsvalSample` — `tsval: int`, `tsecr: int`, `arrival_ms: float`, `packet_offset: int`, `src: tuple[str, int]`, `dst: tuple[str, int]`.
* `RtcpNtpSample` — `ntp_timestamp_ms: float`, `rtp_timestamp: int`, `ssrc: int`, `packet_offset: int`.
* `NetworkClockSampleSeries` — `series_id: str`, `tsval_samples: list[TcpTsvalSample]`, `ntp_samples: list[RtcpNtpSample]`, `delta_t_const_ms: float | None`, `residual_variance_ms2: float | None`, `benign_offset: bool`, `feeds_cst_v: bool` (True → Rank 09 CSTV handoff).
* `ClockDriftAnalysis` — `constant_skew_ms_per_s: float`, `residual_std_ms: float`, `verdict: str` (`benign_offset` / `clock_drift` / `indeterminate`).

---

## 6. Registry & Task Integration

`OntfPcapStreamBridgeEngine` is bound in `build_default_registry()` under `ONTF_DESCRIPTOR`:

* `engine_id="ontf"`, `stage_id="network_dissection"`, `exec_type=CPU`, `queue_name="DEFENSIVE_PARSER_SANDBOX"`, `workload_class="network_dissection"`, `profile_ref="RES_DEFENSIVE_PARSER_SANDBOX"`, `timeout_s=600`, `retry_error_classes=(TRANSIENT_STORAGE_FAILURE,)`, `checkpoint="cp_pcap_dissection_batch"`, `model_version="ONTF_v1"`, `config_version="ONTF_v1"`.

The durable task `make_task(ONTF_DESCRIPTOR, OntfPcapStreamBridgeEngine(), task_name="task_ontf")` is registered by the celery glue on the routed queue. CCHDF routes `NETWORK` carrier exhibits to this engine via `_build_modality_adapter("ontf")`, consuming its emitted findings without touching its cursor (REO-014).

No other engine may register `network_dissection` / `DEFENSIVE_PARSER_SANDBOX` or `engine_id="ontf"` — the registry raises `EngineRegistrationError` on any duplicate.

---

## 7. Rank 09 CSTV Handoff Contract

ONTF produces two handoff artifacts consumed by Rank 09 CSTV (clock-drift / Allen-algebra temporal verification):

1. **`NetworkClockSampleSeries`** — TCP TSval/TSecr samples and RTCP NTP/RTP sample pairs, with computed `delta_t_const_ms` (constant skew via NCC over [−500 ms, +500 ms]) and `residual_variance_ms2`. `benign_offset=True` when σ²_Δt < (100 ms)². `feeds_cst_v=True` signals the series is ready for CSTV ingestion.
2. **`CarvedMediaExhibitLink`** — per carved media artifact: parent `evidence_id`, `carve_id`, codec, offset, size, timestamp range, SHA-256 + BLAKE3 digests, enabling CSTV to correlate carved media timestamps with the capture's clock samples.

Both are emitted as `Finding` payloads (category `ontf_clock_series` and `ontf_media_link`) and are schema-gated; invalid payloads become `SCHEMA_VALIDATION_FAILURE`, never silently passed.

---

## 8. Air-Gap & Offline Guarantees

* **Zero network egress:** the module imports only `hashlib`, `struct`, `time`, `typing`, and Pydantic/stdlib dataclasses. No `socket`, no `urllib`, no `requests`, no `httpx`.
* **No external binary execution:** no `subprocess`, no `os.system`. `EXTERNAL_TOOL_CONTRACT` is a data structure (command strings) consumed by the celery glue's external-tool scheduler, not executed here.
* **No phone-home:** no telemetry endpoints, no update checks, no model-weight downloads.
* **Deterministic, offline-testable:** all parsing is pure functions over bytes; all fixtures are bundled locally in `tests/fixtures/`; tests run with exit code 0 without network.
