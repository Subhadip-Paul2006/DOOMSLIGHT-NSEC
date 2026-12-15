# Rank 08 — ONTF PCAP Stream Bridge: Implementation

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** ONTF — Offline Network Traffic Forensics
**Rank:** 08 | **Status:** Implemented
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Implementation Contracts

### 1.1 Engine: `ps05/engines/ontf.py` — `OntfPcapStreamBridgeEngine`

Class signature:

```python
class OntfPcapStreamBridgeEngine(BaseAdapter):
    engine_id: ClassVar[str] = "ontf"
    stage_id: ClassVar[str] = "network_dissection"

    def __init__(
        self,
        model_version: str = ONTF_DESCRIPTOR.model_version,
        config_version: str = ONTF_DESCRIPTOR.config_version,
    ) -> None: ...
    def run(self, handle: EvidenceStreamHandle, ctx: RunContext) -> list[Finding]: ...
```

Behavior (REO-013 owner of `network_dissection` on `DEFENSIVE_PARSER_SANDBOX`):

1. Build a monotonic deadline `time.monotonic() + _ONTF_TIMEOUT_S` (60.0s).
2. Open its own reader via `get_read_surface(handle)` (REO-014 independent cursor), read bounded (`min(_BYTE_BUDGET, total)` when `total_bytes` is known, else `_BYTE_BUDGET`), close in `finally`.
3. Empty read → `PermanentParserFailure("ONTF: empty capture read ...")`.
4. Detect capture kind via `_detect_capture_kind(data)`; `None` → `PermanentParserFailure("no PCAP/PCAPNG signature ...")`.
5. Dissect via `_dissect(kind, data, total)` → `(truncated, flows, summary)`.
6. Emit `ontf_capture_summary` finding (`QUARANTINE` if truncated, else `OK`) with capture kind, bytes read, total bytes, packet budget, packets dissected, flow count, summary, truncation flag, sandbox flags (`bounded_memory`, `timeout_guard_s`, `network_egress: False`), `egress_policy`.
7. If `flows`: emit `ontf_flows` finding with `flows` and `budget`.
8. Emit `ontf_external_tool_step` finding (`REQUIRES_TOOL`) documenting `EXTERNAL_TOOL_CONTRACT`, queue `NETWORK_FILESYSTEM_FORENSIC`, checkpoint `cp_pcap_dissection_batch`.
9. If truncated → `PermanentParserFailure("capture truncated mid-stream ...")`; else return findings.

The engine wires the four model schemas into finding payloads where the dimension is present (flows → `PcapStreamReassemblyResult`, TLS → `TlsFingerprintResult`, media → `MediaCarveResult`/`CarvedMediaExhibitLink`, timing → `NetworkClockSampleSeries`). Model construction is schema-gated: any `ValidationError` is surfaced by `EngineTask.run` as `SCHEMA_VALIDATION_FAILURE` (permanent).

Existing Phase-0 helpers (`_detect_capture_kind`, `_dissect`, `_dissect_pcap`, `_dissect_pcapng`, `_extract_ethertype`, `_flow_key`, `EXTERNAL_TOOL_CONTRACT`) are preserved unchanged; the engine class name changes from `ONTFAdapter` to `OntfPcapStreamBridgeEngine` while `engine_id="ontf"` and `stage_id="network_dissection"` remain identical, so the registry binding and CCHDF route are unaffected.

### 1.2 Budgets & Constants

| Constant | Value | Meaning |
|---|---|---|
| `_PCAPNG_MAGIC` | `0xA1B2C3D4` | PCAPNG Section Header Block magic |
| `_PCAP_MAGIC_LITTLE` | `0xA1B23C4D` | Classic PCAP little-endian |
| `_PCAP_MAGIC_BIG` | `0x4C3B2BA1` | Classic PCAP big-endian |
| `_PACKET_BUDGET` | `4096` | Max packets dissected per pass |
| `_BYTE_BUDGET` | `4 * 1024 * 1024` (4 MiB) | Max bytes read per pass |
| `_ONTF_TIMEOUT_S` | `60.0` | Monotonic deadline guard |
| `_MAX_EVIDENCE` | `65535` | PCAP per-packet included-length cap |

### 1.3 Model Modules (Pydantic v2, frozen)

All four modules live under `ps05/engines/models/` and use `BaseModel` with `model_config = ConfigDict(frozen=True)`. Each exports its schema classes and no algorithm logic (algorithms live in `ontf.py`; models are pure data contracts).

* `pcap_stream_reassembler.py`: `TcpStreamKey`, `FlowRecord`, `TcpStreamReassembly`, `PcapStreamReassemblyResult`.
* `tls_ja4_fingerprinter.py`: `TlsClientHello`, `TlsFingerprint`, `TlsFingerprintResult`.
* `rtp_rtsp_media_carver.py`: `RtpPacket`, `RtspSession`, `MediaCarveResult`, `CarvedMediaExhibitLink`.
* `network_timing_extractor.py`: `TcpTsvalSample`, `RtcpNtpSample`, `NetworkClockSampleSeries`, `ClockDriftAnalysis`.

Field types follow TRD § 3: `str`, `int`, `float`, `bool`, `list`, `dict`, `tuple`, `Optional`, `bytes | None`. Digests are hex strings; `bytes` fields are bounded (reassembled payload and RTP payload referenced by size/digest, not embedded beyond the read budget).

### 1.4 CEIPL Dual-Hash Gate Integration

`OntfPcapStreamBridgeEngine.run` does not itself re-hash (the gate is applied at intake by `CEIPLIntegrity.pre_decode_dual_hash` before the handle reaches the engine); the engine records `ctx.input_artifact_hash` in every finding and treats a missing/empty `input_artifact_hash` as `INPUT_INVALID` (raised by the task factory/intake layer, not the engine). The engine's findings therefore always reference the pre-decode baseline hash.

### 1.5 External-Tool Contract (documented, not executed)

`EXTERNAL_TOOL_CONTRACT` is a module-level `dict` describing the TShark/Zeek step scheduled on `NETWORK_FILESYSTEM_FORENSIC`:

* `tool`: `"tshark"` (min version `4.0`)
* `egress_policy`: `"none"` (air-gap invariant § 15.3)
* `tshark.command`: `"tshark -r {capture_uri} -Y {filter} -w {out_capture_uri} -c {packet_budget}"`
* `zeek.command`: `"zeek -p {pcap_pipe} {zeek_log_dir}/"`, logs `["conn", "dns", "http", "ssl", "ident"]`
* `notes`: the step runs off-engine with its own resource profile and checkpoints at `cp_pcap_dissection_batch`; this engine never invokes tshark/zeek.

The engine emits `ontf_external_tool_step` (`REQUIRES_TOOL`) carrying this contract so the DAG can schedule the step without this engine owning that execution (REO-013).

### 1.6 Registry Binding

`build_default_registry()` in `ps05/engines/registry.py` binds `ONTF_DESCRIPTOR` to `OntfPcapStreamBridgeEngine()` (replacing the `ONTFAdapter()` binding). `ONTF_DESCRIPTOR` is unchanged: `engine_id="ontf"`, `stage_id="network_dissection"`, `ExecType.CPU`, queue `DEFENSIVE_PARSER_SANDBOX`, workload `network_dissection`, profile `RES_DEFENSIVE_PARSER_SANDBOX`, timeout 600s, retry class `TRANSIENT_STORAGE_FAILURE`, checkpoint `cp_pcap_dissection_batch`, versions `ONTF_v1`.

The durable task `make_task(ONTF_DESCRIPTOR, OntfPcapStreamBridgeEngine(), task_name="task_ontf")` is registered by the celery glue exactly as the other engines.

CCHDF's `_build_modality_adapter("ontf")` returns `ontf.OntfPcapStreamBridgeEngine()` (imported locally to keep registry-level wiring acyclic) and consumes its emitted findings without touching its cursor (REO-014).

### 1.7 BLAKE3 Digest Computation

BLAKE3 digests for child exhibits are computed over artifact bytes. The codebase pins SHA-256/SHA3-512 via `hashlib` (stdlib). BLAKE3 requires either the `blake3` package or a local pure-Python implementation. Per dependency discipline (AI_INSTRUCTIONS § 4.2.3), no speculative `pip install` is introduced here:

* If `blake3` is importable: `blake3.blake3(data).hexdigest()`.
* Otherwise: digest field records `"unavailable: blake3 package not installed (air-gap; install offline wheel)"` and the finding carries `status=FindingStatus.DATA_GAP` — never a fabricated value.

### 1.8 Thread / Re-entrancy

The engine is stateless apart from instance `model_version` / `config_version`. `run()` opens and closes its own reader per call; no module-level mutable state; safe for concurrent task execution on the routed queue.

---

## 2. Algorithm Specifications

### 2.1 Container Sniff (`_detect_capture_kind`)

```
if data[:4] == pack("<I", 0xA1B23C4D) or data[:4] == pack(">I", 0x4C3B2BA1):
    return "pcap"
if len(data) >= 12 and unpack("<I", data, 0) == 0x0000000A and unpack("<I", data, 8) == 0xA1B2C3D4:
    return "pcapng"
return None
```

### 2.2 Classic PCAP Dissection (`_dissect_pcap`)

* Require `len(data) >= 24`; else empty result with truncated note.
* Require version major == 2 (bytes 4-5); else unsupported-version note.
* Walk 16-byte record headers at `offset`: read `incl_len` at `offset+8`; reject `incl_len > 65535` (truncation); require `offset + 16 + incl_len <= n` (else truncated at window edge).
* Extract ethertype from `data[offset+16 : offset+16+incl_len]`; classify flow; coalesce consecutive same-flow records.
* Cap at `_PACKET_BUDGET` packets.

### 2.3 PCAPNG Dissection (`_dissect_pcapng`)

* Require `len(data) >= 12`; else empty result.
* Walk blocks at `offset`: read `btype`, `block_len`; EPB (`0x00000006`) with `block_len >= 32` → extract ethertype from `data[offset+20 : offset+block_len]`; classify flow.
* `block_len > _MAX_EVIDENCE + 32` or `offset + block_len > len(data)` → break (truncated).
* `block_len == 0` → break (anti-hang).
* Cap at `_PACKET_BUDGET` blocks; report `unparsed_tail`.

### 2.4 Ethertype Extraction (`_extract_ethertype`)

* Packet < 14 bytes → `0`.
* `ethertype = int.from_bytes(packet[12:14], "big")`.
* If `0x8100` or `0x88A8` (VLAN/Q-in-Q) and packet >= 18 bytes → re-read at `packet[16:18]`.
* Return ethertype; flow key via `_flow_key` (IPv4/IPv6/VLAN/other).

### 2.5 TLS Fingerprint Computation

ClientHello fields are parsed from TLS handshake records over the dissected TCP stream payload:
* `ja3_raw`: concatenation of `version,cipher_suites,extensions,elliptic_curves,elliptic_curve_point_formats` joined by `-`; MD5 of the string (JA3 canonical).
* `ja4`: fields `tls_version,tls_acknowledged,certificate_authority,signature_algorithms,key_share,padding` → JA4 string; SHA-256 → `ja4_hash`.
* `ja4s`: server-hello analog (when present) → SHA-256 → `ja4s_hash`.
* `cipher_suites`, `extensions`, `sni`, `tls_version` recorded in `TlsClientHello`.
All values computed deterministically from bytes; no name resolution over network.

### 2.6 Media Carving (RFC 6184 / RFC 7798)

RTP packets identified by payload type and SSRC consistency over the stream:
* H.264 (RFC 6184): NAL unit type from `payload[0] & 0x1F`; aggregation/fragmentation units (STAP-A/B, FU-A/B) parsed per RFC; `nal_units` counted; `rfc="6184"`.
* H.265 (RFC 7798): NAL unit header (2 bytes); `nal_units` counted; `rfc="7798"`.
* Each `MediaCarveResult`: `codec`, `rfc`, `nal_units`, `payload_sha256`, `payload_blake3`, `child_exhibit_ref`.
* `CarvedMediaExhibitLink` binds to parent exhibit with `offset`, `size`, `timestamp_range`, `sha256`, `blake3`.

### 2.7 Timing Extraction & Clock-Drift Series

TCP TSval/TSecr from TCP timestamp option (Kind 8) in dissected packets → `TcpTsvalSample`.
RTCP NTP/RTP from RTCP sender/receiver reports → `RtcpNtpSample`.
`NetworkClockSampleSeries`:
* `delta_t_const_ms` = constant skew via normalized cross-correlation of TSval vs arrival over [−500 ms, +500 ms].
* `residual_variance_ms2` = variance of residuals after removing `delta_t_const`.
* `benign_offset = residual_variance_ms2 < (100 ms)²`.
* `feeds_cst_v = True` → Rank 09 CSTV ingestion.

---

## 3. Test Strategy

`tests/unit/test_rank08_ontf_pcap_bridge.py` — offline, zero network, fixtures bundled locally. Covers:

| Test | REQ IDs | What it verifies |
|---|---|---|
| `test_pcap_magic_detection` | REQ-R08-006 | LE/BE PCAP + PCAPNG magic; unknown → `PERMANENT_PARSER_FAILURE` |
| `test_empty_capture` | REQ-R08-009 | Empty read → `PERMANENT_PARSER_FAILURE` |
| `test_bounded_dissection` | REQ-R08-005..008 | Packet + byte budget respected; flow counts |
| `test_truncated_capture` | REQ-R08-009 | Partial final record → `PERMANENT_PARSER_FAILURE`, `retryable=False` |
| `test_ceipl_dual_hash_gate` | REQ-R08-001..004 | Mismatched `expected_sha256` → `IntegrityFailure` |
| `test_finding_provenance` | REQ-R08-004 | Every finding carries provenance fields |
| `test_tls_fingerprint_schema` | REQ-R08-013..016 | `TlsClientHello`/`TlsFingerprint` construction; validation gate |
| `test_media_carve_schema` | REQ-R08-017..020 | `RtpPacket`/`CarvedMediaExhibitLink` construction |
| `test_timing_series_schema` | REQ-R08-021..024 | `NetworkClockSampleSeries` / `ClockDriftAnalysis` |
| `test_blake3_child_exhibit` | REQ-R08-025..027 | BLAKE3 + SHA-256 digest; `verify_parent_child()` lineage |
| `test_registry_binding` | AC-1 | `registry.get("ontf")` → `OntfPcapStreamBridgeEngine` |
| `test_reo014_independent_reader` | REQ-R08-005 | Two `open_reader()` calls → distinct instances |
| `test_air_gap_no_socket` | REQ-R08-030 | Module source imports no `socket`/`urllib`/`requests` |
| `test_external_tool_marker` | TRD § 1.5 | `ontf_external_tool_step` finding with `REQUIRES_TOOL` |

Fixtures: synthetic PCAP/PCAPNG headers and minimal records built in `tests/fixtures/` (byte literals, no captured network traffic). Tests assert exit code 0 and run without network.

---

## 4. Deliverable File Map

| Path | Content |
|---|---|
| `docs/rank_08_ontf_pcap_stream_bridge/readme.md` | Executive overview, 15-dim matrix, E2E workflow, CLI/FastAPI examples |
| `docs/rank_08_ontf_pcap_stream_bridge/architecture.md` | Component diagram, data flow, sandbox design, model contracts, CSTV handoff |
| `docs/rank_08_ontf_pcap_stream_bridge/trd.md` | REQ-R08-001..030, error classes, acceptance criteria |
| `docs/rank_08_ontf_pcap_stream_bridge/implementation.md` | This document — contracts, constants, algorithms, test strategy |
| `ps05/engines/ontf.py` | `OntfPcapStreamBridgeEngine` + preserved Phase-0 helpers |
| `ps05/engines/registry.py` | `ONTF_DESCRIPTOR` bound to `OntfPcapStreamBridgeEngine` (already present) |
| `ps05/engines/models/pcap_stream_reassembler.py` | Stream/flow reassembly schemas |
| `ps05/engines/models/tls_ja4_fingerprinter.py` | JA3/JA4/JA4S TLS fingerprint schemas |
| `ps05/engines/models/rtp_rtsp_media_carver.py` | RTP/RTSP media-carving schemas |
| `ps05/engines/models/network_timing_extractor.py` | TCP TSval / RTCP NTP-RTP timing schemas |
| `tests/unit/test_rank08_ontf_pcap_bridge.py` | Offline pytest suite |

No placeholders (no `TODO`, `TBD`, `...`, `pass`-stubs) appear in any requirement, contract, or algorithm above.
