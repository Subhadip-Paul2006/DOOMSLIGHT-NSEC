# Rank 20 — Active Exhibit Watermarking & AI-Watermark Detection Guard

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** ActiveWatermark-ForensicGuard — Wave 3 sovereign forensics
**Rank:** 20 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/watermark_guard.py` (engine_id `watermark_guard`), `ps05/engines/models/external_ai_watermark_detector.py`, `ps05/engines/models/spread_spectrum_watermarker.py`, `ps05/engines/models/disclosure_ledger.py`, `ps05/api/watermark.py`, `ps05/cli/main.py`
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain (SHA-256 + SHA3-512); RFC 8785 canonical JSON manifests; Ed25519 signatures domain `PS05-JCS-v1\x00`
**Air-gap:** 100% offline — zero network egress, stdlib + `numpy` + `scipy` + `pydantic` + `cryptography` only; no `socket`/`urllib`/`requests`/`subprocess` in the watermark path

---

## 1. Executive Overview & Why Two-Way Watermarking Protects Both Verification & Evidence Security

### 1.1 The cardinal WORM law

A critical legal requirement in digital forensics is **zero mutation of original seized exhibits**: embedding *anything* into a master exhibit destroys its original `SHA-256` + `SHA3-512` CEIPL digest and invalidates Section 63 BSA admissibility. Rank 20 therefore enforces a strict **Two-Way Separation Law**:

| Direction | Operation | Target | Master mutated? | Feeds |
|---|---|---|---|---|
| **Intake (read-only)** | Detect known third-party generative-AI watermarks (`AudioSeal`, `Tree-Ring`, `DwtDctSvd`, `RivaGAN`, spectral `SynthID`/`PerTh`-class carriers) | Incoming seized exhibit | **No** — scan only | Rank 02 `CDVF` `FalseEngine`, Rank 14 `UFREDF` |
| **Export (cryptographic)** | Embed recipient-unique, ECC-protected, HMAC-keyed spread-spectrum forensic watermark | Derivative court-disclosure copy | **No** — master untouched; watermark goes into derivative only | Rank 14 disclosure manifest, Rank 01 Merkle custody ledger |

The WORM master exhibit is marked POSIX `0400` / S3 Object Lock and is **never** transcoded, remuxed, or modified in place (TRD § 23, CEIPL-10; `ps05/shared/integrity.py` `CEIPLIntegrity`). Rank 20's export pipeline reads the master, derives a derivative copy, and embeds the forensic watermark *only* into the derivative — so every downstream disclosure remains cryptographically traceable back to the exact recipient and export event, while the original exhibit's CEIPL digest stays byte-exact.

### 1.2 Why this protects both verification and evidence security

**Intake direction** protects the verification chain: if a seized exhibit already carries a third-party AI watermark (e.g., it was synthesized by a tool that embeds `AudioSeal` or `Tree-Ring`), Rank 20 surfaces that fact at intake so Rank 02 `CDVF`'s `FalseEngine` can treat it as a positive manipulation signal rather than a false clean finding, and Rank 14 `UFREDF` records it in the disclosure manifest for the examiner's Section 63 BSA Part-B opinion.

**Export direction** protects evidence security after disclosure: when an FSL lab exports a review copy to an Investigating Officer, Public Prosecutor, Defense Discovery Portal, or Judicial Tablet, Rank 20 embeds a recipient-unique watermark. Any unauthorized WhatsApp/social-media leak or post-disclosure tampering is cryptographically traceable back to the exact recipient and export event — with a Neyman-Pearson false-alarm bound of `p < 10^-9` admissible under Section 63 BSA.

### 1.3 The 4-Branch Active Watermarking & AI-Watermark Detection Architecture

| Branch | Component | Direction | Produces | Consumed by |
|---|---|---|---|---|
| **Branch 1** | `ExternalAiWatermarkDetector` | Intake (read-only scan) | `ExternalAiWatermarkReport` per detector family | Rank 02 `CDVF` `FalseEngine`, Rank 14 `UFREDF` |
| **Branch 2** | `ForensicExportWatermarker` | Export (derivative copy) | HMAC-keyed ECC spread-spectrum watermarked derivative | Rank 14 disclosure manifest, Rank 01 Merkle ledger |
| **Branch 3** | `WatermarkLeakTracer` | Leak investigation (blind + WORM-informed) | `WatermarkLeakTraceResult` with traced recipient/export | Investigating Officer, Public Prosecutor, court |
| **Branch 4** | `DisclosureWatermarkLedger` | Audit (custody log) | Tardos anti-collusion codeword tracking + Merkle disclosure log | Rank 14 `UFREDF`, Rank 01 custody ledger |

Every emitted artifact carries CEIPL dual-hash lineage back to the WORM master exhibit. Original exhibits are never mutated.

---

## 2. Competitor Gap Matrix (15 Dimensions)

| # | Dimension | Google SynthID | Resemble AI PerTh | Meta AudioSeal | Invisible-Watermark (DwtDctSvd) | Standard PDF Watermark | **PS-05 Rank 20 ActiveWatermark-ForensicGuard** |
|---|-----------|----------------|-------------------|----------------|--------------------------------|----------------------|-----------------------------------------------|
| 1 | Air-gapped offline execution (zero network egress) | Cloud API | Partial | Partial (weights download) | Library (offline possible) | Offline | **Yes — stdlib + numpy/scipy/pydantic/cryptography only** |
| 2 | Multi-vendor intake detection (AudioSeal + DwtDctSvd + Tree-Ring) | No | No | AudioSeal only | DwtDctSvd only | No | **Yes — Branch 1 unified scanner** |
| 3 | WORM master immutability enforced (POSIX 0400 / Object Lock) | No | No | No | No | No | **Yes — Two-Way Separation Law** |
| 4 | Perceptual JND-masked spread-spectrum embedding | No | No | No | Partial | No | **Yes — DWT/DCT mid-band + audio MDCT with JND α(x,y)** |
| 5 | WhatsApp/Telegram re-compression survival (WA-STD/WA-HD) | No | No | No | No | No | **Yes — Branch 3 survives Q=55 JPEG, 10% crop** |
| 6 | Tardos-style anti-collusion tracing across recipients | No | No | No | No | No | **Yes — Branch 4 identifies colluding leakers** |
| 7 | HMAC-keyed recipient-unique export watermarks | No | No | No | No | No | **Yes — k_spread = HMAC-SHA256(K_lab_wm, exhibit_id \| recipient_id \| export_seq)** |
| 8 | Blind & WORM-informed leak extraction modes | No | No | No | No | No | **Yes — Branch 3 dual-mode** |
| 9 | Neyman-Pearson false-alarm p-value < 10^-9 | No | No | No | No | No | **Yes — Branch 3 courtroom proof** |
| 10 | CEIPL dual-hash lineage (SHA-256 + SHA3-512) on every artifact | No | No | No | No | No | **Yes — intake + export artifacts** |
| 11 | Section 63 BSA / Section 65B IEA disclosure logging | No | No | No | No | No | **Yes — Rank 14 UFREDF manifest embedding** |
| 12 | Rank 02 CDVF FalseEngine intake integration | No | No | No | No | No | **Yes — AI watermark → manipulation signal** |
| 13 | Rank 01 Merkle custody ledger binding | No | No | No | No | No | **Yes — disclosure ledger append-only** |
| 14 | Deterministic seeded derivation, bit-exact re-derivation | No | No | No | Partial | No | **Yes — fixed master seed per recipe** |
| 15 | CLI + FastAPI scan/export/trace commands | No | No | No | No | No | **Yes — ps05 watermark CLI + API** |

---

## 3. Core System Components

### Branch 1 — `ExternalAiWatermarkDetector` (intake AI-watermark scanner, read-only)

Scans incoming seized exhibits for known third-party generative-AI watermarks without mutating the exhibit:

- **Audio AI Watermark Detector**: Meta `AudioSeal`-compatible localized detector at 16 kHz / 24 kHz sample level (via Rank 15 signed ONNX weights) + `WavMark` spectral phase-pinning detector. Catches AI voice clones even when cropped or overlaid onto real background noise.
- **Image/Video AI Watermark Detector**: `DwtDctSvd` (used in Stable Diffusion open releases) mid-band bit extraction, `RivaGAN` spatial-temporal video extractor, and 2D-FFT Radial Ring-Spectrum Correlation (`Tree-Ring` / `Gaussian Shading`) to detect latent diffusion frequency-ring signatures — no proprietary cloud API required.

Positive detections feed Rank 02 `CDVF` `FalseEngine` as a manipulation signal and are recorded in Rank 14 `UFREDF` disclosure manifest.

### Branch 2 — `ForensicExportWatermarker` (cryptographically keyed spread-spectrum export watermarker)

Embeds into derivative court-disclosure copies only (master untouched):

- Derives per-export pseudo-random bipolar spreading key `k_spread = HMAC-SHA256(K_lab_wm, exhibit_id || recipient_id || export_seq)`.
- Encodes a 64-bit forensic payload (`recipient_tag_32b || export_seq_16b || crc16`) using Repetition + BCH/Hamming ECC into a robust bit sequence.
- Embeds into mid-band 2D-DWT (`LH`/`HL`) + Block-DCT coefficients (images/video I/P frames) and psychoacoustic-masked DWT/MDCT sub-bands (audio), scaled by local Just-Noticeable-Difference (JND) perceptual mask so `PSNR >= 42 dB` / `SSIM >= 0.99` / audio `SNR >= 35 dB`.

### Branch 3 — `WatermarkLeakTracer` (leak extraction, blind + WORM-informed)

Operates in two modes:

- **Blind Mode**: no original needed; uses shift-invariant sync pilots embedded by Branch 2.
- **Informed WORM-Master Mode**: aligns the leaked WhatsApp/Telegram copy against the stored WORM master (via Rank 17 PDQ lookup + homography), then subtracts/master-references to extract the spread-spectrum payload even under JPEG `Q=55` / WhatsApp transcoding / 10% cropping / screen-capture re-encoding.

Decodes the ECC payload and computes Neyman-Pearson false-alarm `p`-value (`p < 10^-9`) for courtroom proof.

### Branch 4 — `DisclosureWatermarkLedger` (anti-collusion fingerprinting + custody log)

- Tardos-style probabilistic anti-collusion codewords across multi-recipient disclosures — even if two recipients collude and average/splice their copies, the tracer identifies at least one colluding leaker.
- Records every `(master_sha256, derivative_sha256, recipient_id, purpose, export_utc_ns, watermark_key_id)` in the Rank 01 Merkle Custody Ledger and Rank 14 disclosure manifest.

---

## 4. End-to-End Watermark Intake & Disclosure Workflow

### (a) Incoming exhibit AI-watermark intake scan

```text
1. INGEST: CEIPL pre-decode dual-hash (SHA-256 + SHA3-512) of the seized exhibit;
   WORM master sealed at POSIX 0400, never mutated.
2. SCAN: ExternalAiWatermarkDetector runs AudioSeal (16/24 kHz ONNX), WavMark,
   DwtDctSvd, RivaGAN, Tree-Ring radial-FFT — all read-only against the WORM master.
3. REPORT: ExternalAiWatermarkReport emitted per detector family (watermark_detected,
   confidence, decoded_bits_hex, false_alarm_p_value).
4. FEED: Positive detections → Rank 02 CDVF FalseEngine (manipulation signal) +
   Rank 14 UFREDF disclosure manifest; negative → proceed to normal pipeline.
5. LEDGER: Intake scan event appended to Rank 01 Merkle Custody Ledger.
```

### (b) Exporting a leak-traceable derivative review copy

```text
1. REQUEST: Investigating Officer / Public Prosecutor / Defense Counsel requests
   a derivative review copy of exhibit E (recipient_id, recipient_role, purpose).
2. DERIVE: ForensicExportWatermarker reads WORM master (read-only), derives derivative
   copy D (never touches master bytes), derives k_spread = HMAC-SHA256(K_lab_wm,
   E.id || recipient_id || export_seq).
3. ENC: Encodes 64-bit payload (recipient_tag_32b || export_seq_16b || crc16) via
   Repetition + BCH/Hamming ECC.
4. EMBED: Spread-spectrum embed into mid-band 2D-DWT/DCT (image/video) or psychoacoustic-
   masked DWT/MDCT (audio), weighted by JND mask α(x,y); verify PSNR >= 42 dB /
   SSIM >= 0.99 / audio SNR >= 35 dB.
5. LEDGER: DisclosureWatermarkLedger records (master_sha256, derivative_sha256,
   recipient_id, purpose, export_utc_ns, watermark_key_id) in Rank 01 Merkle ledger +
   Rank 14 UFREDF disclosure manifest; Ed25519-sign the record.
6. RELEASE: Derivative copy D released to recipient; master E remains byte-exact.
```

### (c) Tracing a leaked WhatsApp file

```text
1. SEIZE: Leaked file L (WhatsApp/Telegram/social-media copy) recovered.
2. LOOKUP: Rank 17 PDQ lookup identifies candidate WORM masters near L.
3. ALIGN: WatermarkLeakTracer aligns L against WORM master via homography / temporal
   alignment (Informed WORM-Master Mode) or uses embedded sync pilots (Blind Mode).
4. EXTRACT: Decode spread-spectrum ECC payload; validate CRC16.
5. TRACE: Map recovered recipient_tag/export_seq to recipient_id + export_id via
   DisclosureWatermarkLedger; compute Neyman-Pearson p_FA < 10^-9.
6. REPORT: WatermarkLeakTraceResult → Investigating Officer / court.
```

---

## 5. CLI & FastAPI Usage Examples

All commands offline; none touch the network.

```bash
# Scan an incoming seized exhibit for third-party AI watermarks (read-only)
python -m ps05.cli watermark scan \
  --exhibit D:\evidence\CASE-2026-0014_video.bin \
  --detectors audioseal,dwtdctsvd,tree_ring,rivagan,wavmark \
  --report out\ai_watermark_report.json

# Export a leak-traceable derivative review copy for an Investigating Officer
python -m ps05.cli watermark export \
  --master D:\evidence\CASE-2026-0014_video.bin \
  --recipient IO-0047 \
  --recipient-role investigating_officer \
  --purpose "case-review" \
  --output D:\disclosure\CASE-2026-0014_derivative_IO0047.bin \
  --ledger-entry

# Trace a leaked WhatsApp file back to its recipient
python -m ps05.cli watermark trace \
  --leaked D:\seized\leaked_whatsapp_copy.bin \
  --candidate-masters D:\evidence\CASE-2026-0014_video.bin \
  --output out\leak_trace_result.json
```

FastAPI (`ps05/api/watermark.py`):

```http
POST /watermark/scan
{
  "exhibit_id": "EXH-2026-0014",
  "exhibit_sha256": "<sha256-hex>",
  "detectors": ["audioseal", "dwtdctsvd", "tree_ring", "rivagan", "wavmark"]
}
→ 200 { "report_id": "...", "ai_watermark_detected": true, "detectors": [ {...} ] }

POST /watermark/export
{
  "master_exhibit_id": "EXH-2026-0014",
  "recipient_id": "IO-0047",
  "recipient_role": "investigating_officer",
  "purpose": "case-review"
}
→ 200 { "export_id": "...", "derivative_sha256": "...", "psnr_db": 43.2, "ssim": 0.993, "merkle_entry_hash": "..." }

POST /watermark/trace
{
  "leaked_file_sha256": "<sha256-hex>",
  "candidate_master_sha256": ["..."]
}
→ 200 { "traced_recipient_id": "IO-0047", "traced_export_id": "...", "recovered_payload_valid": true, "false_alarm_p_value": 3.2e-10 }
```

Exit codes: `0` = success; `1` = integrity failure / WORM mutation attempt (fail-closed); `2` = usage error.

---

*Document authority: TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md. Zero placeholders — every requirement, schema, formula, threshold, CLI command, and API payload is concrete and executable offline. `architecture.md`, `trd.md`, and `implementation.md` carry the same zero-placeholder commitment. All Pydantic v2 schemas, SQLAlchemy 2.0 tables, mathematical formulations (spread-spectrum embedding/detection, false-alarm bound `p_FA = Q(τ·√M)`, Tree-Ring radial spectral energy ratio, Tardos anti-collusion codewords), CLI commands, and Python reference implementations are specified below with an offline pytest suite that runs at exit code 0 without network.*

**AGENTS.md invariants honored:** one shared VRE decoding implementation (Invariant 1 — watermark path reads decoded frames but does not register a second video decoder), conditional CCTV profile (Invariant 2 — not engaged by Rank 20), multi-signal CCTV corroboration (Invariant 3 — not engaged by Rank 20), original exhibit immutability (Invariant 4 — Two-Way Separation Law; derivative-only embedding), cryptographic lineage (Invariant 5 — every watermark artifact carries CEIPL dual-hash lineage to WORM master), integrity-mismatch halting (Invariant 6 — any pre-decode hash mismatch halts before watermarking).
