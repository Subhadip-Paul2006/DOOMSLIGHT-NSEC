# Rank 08 — ONTF PCAP Stream Bridge: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform**
**Subsystem:** ONTF — Offline Network Traffic Forensics
**Rank:** 08 | **Status:** Implemented
**Document authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md (this TRD outranks PRD/PHASES/AI_INSTRUCTIONS; conflicts resolve upward)
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Document Hierarchy

Per AI_INSTRUCTIONS § 3, the authoritative order is:

```
TRD.md  (HOW the forensic system works technically)
  > PRD.md  (WHAT the product must achieve & legal standards)
  > PHASES.md  (IN WHAT ORDER to build)
  > AI_INSTRUCTIONS.md  (HOW agents must behave)
```

This Rank 08 TRD is a subordinate technical specification of the platform TRD.md for the ONTF subsystem. Where this document conflicts with PRD.md, PHASES.md, or AI_INSTRUCTIONS.md, the higher-authority document governs. Cross-document synchronization: every requirement ID, schema, and milestone here must be reflected in PRD.md, TRD.md (platform), PHASES.md, and README.md.

**Legal standards referenced throughout:** Section 65B of the Indian Evidence Act (IEA) and Section 63 of the Bharatiya Sakshya Adhiniyam (BSA) 2023, for electronic-record admissibility, certificate requirements, and chain-of-custody integrity.

---

## 2. Scope

The ONTF PCAP Stream Bridge provides:

| Capability | Requirement IDs |
|---|---|
| Exhibit intake & CEIPL dual-hash gate | REQ-R08-001..004 |
| Defensive bounded PCAP/PCAPNG dissection | REQ-R08-005..009 |
| TCP stream reassembly & flow records | REQ-R08-010..012 |
| TLS JA3 / JA4 / JA4S fingerprinting | REQ-R08-013..016 |
| RTP/RTSP media carving (RFC 6184 / 7798) | REQ-R08-017..020 |
| TCP TSval / RTCP NTP-RTP timing extraction | REQ-R08-021..024 |
| BLAKE3 + SHA-256 child exhibits | REQ-R08-025..027 |
| Rank 09 CSTV handoff | REQ-R08-028 |
| Section 65B IEA / 63 BSA alignment | REQ-R08-029 |
| Air-gap / offline operation | REQ-R08-030 |

---

## 3. Requirements

### 3.1 Exhibit Intake & CEIPL Dual-Hash Gate

**REQ-R08-001** — The engine shall accept seized exhibit bytes through an `EvidenceStreamHandle` (TRD 23.17) whose `source_factory` returns a fresh, independently positioned file-like over the immutable object bytes on every `open_reader()` call.

**REQ-R08-002** — Before any container parse, the engine shall compute SHA-256 and SHA3-512 over the raw exhibit bytes via `CEIPLIntegrity.pre_decode_dual_hash`, streaming in bounded 1 MiB reads (never whole-file in RAM).

**REQ-R08-003** — The computed dual digest shall be compared against the `ChunkManifest`'s `expected_sha256` / `expected_sha3_512` when present. Any mismatch raises `IntegrityFailure` (ErrorClass `INTEGRITY_FAILURE`), which is permanent and never retried; all downstream processing halts.

**REQ-R08-004** — Every emitted `Finding` shall carry the full CEIPL provenance record: `input_artifact_hash` (SHA-256 of the WORM object), `analysis_run_id`, `model_version`, `config_version`, plus `case_id` and `evidence_id` from `RunContext`.

### 3.2 Defensive Bounded PCAP/PCAPNG Dissection

**REQ-R08-005** — The engine shall re-open its own reader via `handle.open_reader()` (REO-014) and perform a bounded read capped at `_BYTE_BUDGET = 4 MiB` and `_PACKET_BUDGET = 4096` packets. No unbounded whole-file read is permitted.

**REQ-R08-006** — Container kind shall be detected from the head: PCAP little-endian magic `0xA1B23C4D`, PCAP big-endian magic `0x4C3B2BA1`, or PCAPNG Section Header Block magic `0xA1B2C3D4` (block type `0x0000000A` at offset 0, `magicNumber` `0xA1B2C3D4` at offset 8). No recognized signature raises `PERMANENT_PARSER_FAILURE` (data condition, not retriable).

**REQ-R08-007** — Classic PCAP dissection shall walk the 24-byte global header then 16-byte record headers, extracting the Ethernet ethertype (VLAN tags `0x8100` / `0x88A8` peeled) per packet, bounded to `_PACKET_BUDGET` records.

**REQ-R08-008** — PCAPNG dissection shall walk Interface Description Blocks (type `0x00000001`) and Enhanced Packet Blocks (type `0x00000006`), bounded to `_PACKET_BUDGET` blocks; a `block_len == 0` breaks the loop (sandbox anti-hang invariant).

**REQ-R08-009** — A truncated capture (read window ends on a partial record, or `incl_len > _MAX_EVIDENCE = 65535`) raises `PERMANENT_PARSER_FAILURE` — a data condition, never retried, per the ONTF `network_dissection` matrix row. Empty capture read raises `PERMANENT_PARSER_FAILURE` as well.

### 3.3 TCP Stream Reassembly & Flow Records

**REQ-R08-010** — Packets shall be grouped into flows keyed by `TcpStreamKey(src_ip, src_port, dst_ip, dst_port)` with canonical bidirectional ordering (the reversed 4-tuple maps to the same flow key).

**REQ-R08-011** — Each `FlowRecord` shall record `packet_count`, `byte_count`, `first_ts`, `last_ts`, and `ethertype` (IPv4 `0x0800`, IPv6 `0x86DD`, VLAN `0x8100`, or `ethertype_0xXXXX`).

**REQ-R08-012** — Reassembled TCP stream payloads shall be recorded in `TcpStreamReassembly` with `stream_id`, BLAKE3 + SHA-256 digests of the payload, and an optional `child_exhibit_ref`; large streams reference the child exhibit rather than embedding raw bytes.

### 3.4 TLS JA3 / JA4 / JA4S Fingerprinting

**REQ-R08-013** — The engine shall scan dissected TLS handshake records for ClientHello payloads and populate `TlsClientHello` with `ja3_raw`, `ja4_fields`, `ja4s_fields`, `cipher_suites`, `extensions`, `sni`, and `tls_version`.

**REQ-R08-014** — JA3, JA4, and JA4S hashes shall be computed and recorded in `TlsFingerprint` with `fingerprint_id`, `algorithm`, `confidence`, and `source_offset` into the capture.

**REQ-R08-015** — `TlsFingerprintResult` aggregates `fingerprints` and `client_hellos`; every fingerprint is schema-gated — a validation failure becomes `SCHEMA_VALIDATION_FAILURE`, never silently emitted.

**REQ-R08-016** — Fingerprint computation is deterministic over the ClientHello bytes; no network call is made to resolve cipher-suite or extension names (offline lookup tables only).

### 3.5 RTP/RTSP Media Carving (RFC 6184 / RFC 7798)

**REQ-R08-017** — RTP streams shall be identified from dissected packets; each `RtpPacket` records `sequence`, `timestamp`, `ssrc`, `payload_type`, `marker`, `payload`, and `offset` into the capture.

**REQ-R08-018** — RTSP sessions shall be tracked via `RtspSession` (`session_id`, `rtsp_url`, `methods`, `first_ts`, `last_ts`).

**REQ-R08-019** — H.264 NAL units shall be carved per RFC 6184 and H.265 NAL units per RFC 7798, recorded in `MediaCarveResult` with `codec` (`h264` / `h265` / `unknown`), `rfc` (`6184` / `7798`), `nal_units` count, and BLAKE3 + SHA-256 payload digests.

**REQ-R08-020** — Each carved media artifact shall produce a `CarvedMediaExhibitLink` binding `exhibit_id`, `source_pcap_evidence_id`, `carve_id`, `codec`, `offset`, `size`, `timestamp_range`, `sha256`, and `blake3` — the cryptographic lineage from carved artifact back to the parent exhibit.

### 3.6 TCP TSval / RTCP NTP-RTP Timing Extraction

**REQ-R08-021** — TCP timestamp options shall be extracted as `TcpTsvalSample` (`tsval`, `tsecr`, `arrival_ms`, `packet_offset`, `src`, `dst`).

**REQ-R08-022** — RTCP sender/receiver reports shall be extracted as `RtcpNtpSample` (`ntp_timestamp_ms`, `rtp_timestamp`, `ssrc`, `packet_offset`).

**REQ-R08-023** — Samples shall be accumulated into `NetworkClockSampleSeries` with `series_id`, `tsval_samples`, `ntp_samples`, `delta_t_const_ms`, `residual_variance_ms2`, `benign_offset`, and `feeds_cst_v`.

**REQ-R08-024** — Constant skew `Δt_const` shall be computed by normalized cross-correlation over [−500 ms, +500 ms]; `benign_offset=True` iff residual variance `σ²_Δt < (100 ms)²`; otherwise the series is flagged for Rank 09 CSTV clock-drift regression.

### 3.7 BLAKE3 + SHA-256 Child Exhibits

**REQ-R08-025** — Every derived artifact (reassembled stream, carved media) shall carry both a SHA-256 and a BLAKE3 digest, computed over the artifact bytes in bounded streaming reads.

**REQ-R08-026** — BLAKE3 shall be computed via the platform's local BLAKE3 implementation (standard-library fallback: a pure-Python BLAKE3 is prohibited; if the `blake3` package is unavailable, the digest field records `"unavailable"` and the finding carries `status=DATA_GAP`, never a fabricated value).

**REQ-R08-027** — Child-exhibit digests shall form a verifiable lineage chain: `ChunkManifest.chunk_id(offset, size, parent_digest)` keys each chunk to the parent exhibit's digest, and `verify_parent_child()` recomputes every chunk ID to confirm the chain.

### 3.8 Rank 09 CSTV Handoff

**REQ-R08-028** — The engine shall emit two handoff finding categories consumed by Rank 09 CSTV:
* `ontf_clock_series` — payload schema `NetworkClockSampleSeries` (TCP TSval + RTCP NTP/RTP, constant skew, residual variance, `feeds_cst_v=True`).
* `ontf_media_link` — payload schema `CarvedMediaExhibitLink` (carved-media exhibit linkage with codec, offset, size, timestamp range, dual digest).

Both are schema-gated; invalid payloads raise `SCHEMA_VALIDATION_FAILURE`.

### 3.9 Section 65B IEA / Section 63 BSA Alignment

**REQ-R08-029** — Findings and exhibits shall satisfy Section 65B Indian Evidence Act and Section 63 BSA 2023 electronic-record requirements: pre-decode dual-hash baseline, append-only custody linkage (Merkle tree), RFC 8785 canonical JSON for manifests, Ed25519 signature support via `sign_canonical`, and `VERIFICATION_INCONCLUSIVE` / `FAIL` (never `PASS`) on any cryptographic or integrity failure.

### 3.10 Air-Gap / Offline Operation

**REQ-R08-030** — The module shall execute with zero network egress: no `socket`, no outbound HTTP/DNS, no subprocess to TShark/Zeek, no telemetry, no updates. `EXTERNAL_TOOL_CONTRACT` is a data structure (command strings) consumed by the celery glue's external-tool scheduler on `NETWORK_FILESYSTEM_FORENSIC`; this engine never invokes a binary. All tests run offline with locally bundled fixtures.

---

## 4. Error Classes & Retry Posture

Per TRD § 23.10 and the `network_dissection` matrix row:

| Error class | Retried? | ONTF handling |
|---|---|---|
| `TRANSIENT_STORAGE_FAILURE` | Yes | WORM readback blip; descriptor's `retry_error_classes` lists it |
| `INPUT_INVALID` | No | Corrupt/unsupported container; permanent |
| `PERMANENT_PARSER_FAILURE` | No | Truncated/malformed capture; data condition, permanent |
| `INTEGRITY_FAILURE` | No | Dual-hash mismatch; permanent, hard-blocks dependents |
| `SCHEMA_VALIDATION_FAILURE` | No | Invalid finding/model output; permanent |

The task factory maps each raised `EngineExecutionError` to `ForensicTaskError` with `retryable = error_class in descriptor.retry_error_classes`; permanent classes route to FAILED/DLQ, never auto-retry.

---

## 5. Acceptance Criteria

| # | Criterion | Verification |
|---|---|---|
| AC-1 | `OntfPcapStreamBridgeEngine` registered under `engine_id="ontf"` in `build_default_registry()` | `registry.get("ontf").adapter.engine_id == "ontf"` |
| AC-2 | REO-014: each `run()` opens its own reader; two calls never share pointer state | `handle.open_reader()` returns distinct instances |
| AC-3 | CEIPL dual-hash gate halts on SHA-256/SHA3-512 mismatch | `IntegrityFailure` raised, no findings emitted |
| AC-4 | PCAP/PCAPNG magic detection; unknown container → `PERMANENT_PARSER_FAILURE` | Unit tests with synthetic headers |
| AC-5 | Truncated capture → `PERMANENT_PARSER_FAILURE`, never retried | Task factory `retryable=False` |
| AC-6 | JA3/JA4/JA4S schema-gated; invalid → `SCHEMA_VALIDATION_FAILURE` | Pydantic validation gate in `EngineTask.run` |
| AC-7 | RFC 6184 H.264 / RFC 7798 H.265 NAL carving; `CarvedMediaExhibitLink` emitted | Model instances in finding payloads |
| AC-8 | `NetworkClockSampleSeries` emitted with `delta_t_const_ms` / `residual_variance_ms2` | Rank 09 CSTV handoff contract |
| AC-9 | BLAKE3 + SHA-256 child-exhibit lineage verifiable via `verify_parent_child()` | ChunkManifest lineage check |
| AC-10 | Zero network egress: module imports no socket/urllib/requests | Static import audit + offline test run |
| AC-11 | All findings carry CEIPL provenance record | `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version` present |
| AC-12 | Section 65B/63 BSA alignment: failure → `FAIL`/`INCONCLUSIVE`, never `PASS` | Integrity-failure test paths |
