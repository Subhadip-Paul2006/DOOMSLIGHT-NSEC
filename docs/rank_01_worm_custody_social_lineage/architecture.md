# Rank 01 architecture

## Trust boundaries and dataflow

```mermaid
flowchart LR
  U[Untrusted source bytes and claims] --> I[shared.ingestion staging]
  I --> H[shared.integrity raw SHA-256 and SHA3-512]
  H -->|mismatch: halt| Q[Quarantine and critical audit]
  H -->|verified| W[(WORM object and manifest)]
  W --> O[core.orchestrator DAG]
  O --> C[CMMS technical metadata]
  O --> V[VISTA VRE sole video decoder]
  O --> A[AURAS audio telemetry]
  C --> T[TransLineage-RE candidate graph]
  V --> T
  A --> T
  T --> R[Examiner review]
  R --> S[Party and expert declarations]
  S --> D[UFREDF dossier and Archify IR]
  W --> D
```

```text
Untrusted input -> deterministic chunk staging -> raw dual hash -> readback
  -> immutable object URI + manifest -> durable custody transaction + outbox
  -> CMMS and canonical VRE/AURAS -> lineage observations -> human review
  -> statutory declarations + independent signatures -> locked dossier
```

The untrusted source and the WORM zone are separate trust domains. The `ps05.core.orchestrator` DAG receives only the committed object URI and baseline digests. Every adapter opens an independent bounded reader; no parser shares a mutable cursor. The `trans_lineage` module is not a VISTA engine and cannot parse video frames in place of VRE. `ps05.engines.cmms` owns technical metadata extraction; `trans_lineage` presently contains a bounded atom walker that must be moved behind CMMS's versioned report contract before registry integration.

## Custody commit protocol

1. Accept declared size and expected digests as **claims**, never verified fields. Stage chunks under random upload ID, per-chunk SHA-256, offset, length and idempotency key. Stream original bytes exactly once through both canonical digests; a second bounded readback verifies staging bytes and expected size.
2. Create content address `sha256/<first-two>/<next-two>/<full-digest>` in a vault zone that prohibits overwrite and deletion. POSIX `0400` is an access permission, not full WORM protection against a privileged operator. Production POSIX deployment needs protected append-only storage, external audit copies and restricted administration; S3 Object Lock **Compliance** mode needs versioning, retention and policy tests. MinIO compatibility must be proven for the deployed version.
3. Commit object, manifest row, custody row and outbox record with a recoverable saga: storage commit precedes database commit, and orphan object reconciliation is idempotent. Do not announce registered evidence before the DB commit. A fixity mismatch creates an immutable incident and blocks all dependent tasks.
4. Encode each custody event using [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html). The event includes sequence, exhibit ID, actor identity, action, UTC timestamp, clock-source evidence, previous event digest, input/output object digests and reason. Sign the JCS bytes with the active node key. Store signer key ID, algorithm and public-key fingerprint.
5. Build [RFC 6962](https://www.rfc-editor.org/rfc/rfc6962.html) leaves as `SHA256(0x00 || JCS(event))` and branches as `SHA256(0x01 || left || right)`. Publish signed tree heads outside the database at each checkpoint so a database administrator cannot silently truncate the log. Inclusion and consistency proof verification is required before court export.

`ps05.shared.integrity.MerkleCustodyLedger` currently implements the deterministic in-memory root; it does not claim durable publication or inclusion proof delivery. `CEIPLIntegrity.build_merkle_root` is an older chunk-digest tree with a different construction and must never be labelled an RFC 6962 custody root.

## Keys, time and evidence of time

Node keys sign machine manifests; examiner and party keys sign their own reviewed statements; an institutional lab key countersigns issuance policy and key roster. Keys are distinct, versioned and non-exportable in a production HSM. A signature verifies control of a key, not real-world identity without enrollment, revocation and an operator audit. UTC creation time and IST form time are stored separately with source, uncertainty and leap/rollback evidence.

Online RFC 3161 tokens require validation of message imprint, TSA signature, certificate chain, policy OID, nonce and acceptable clock interval. In air-gap mode, a monotonic hardware clock and independently signed quorum observations provide a local time attestation **that is not an RFC 3161 token**. Export identifies this limitation. A later TSA token can anchor the already signed root without rewriting history.

## Six analysis layers

| Layer | Owner and bounded input | Output and limit |
|---|---|
| 1. Container topology | CMMS; atom offsets, size, order, brands, handler fields, MKV/AVI/JPEG/WAV structural readers | Validated tree; string fields remain spoofable |
| 2. Naming and sidecars | Intake plus CMMS; filename, ZIP/Takeout records, EXIF/XMP/IPTC | Source-labelled claim graph; filename never suffices |
| 3. Bitstream history | VRE; SPS/PPS/SEI, GOP, PTS/DTS, QP and VPF | Calibrated generation likelihood; decoder stays canonical |
| 4. Ladder | VRE/CMMS; dimensions, SAR, FPS, bitrate, chroma | Dataset-versioned profile likelihood; presets drift over time |
| 5. Compression | AIF and AURAS; DCT tables/histograms, MDCT/spectrum | Quantization and cutoff observations with codec confounders |
| 6. Residual source | AIF/VRE; temporal residual, PRNU survival, localized anomalies | Pre-share tamper *candidate* only; no source claim without reference and calibration |

Layer outputs are immutable, typed observations carrying exhibit SHA-256, parser/tool version, byte span or frame/sample coordinates, error/status, uncertainty and provenance. The fusion stage consumes them but cannot promote an unverified sidecar to a cryptographic fact. A platform upload may strip metadata and a user can rewrite muxer strings; absence or presence alone has weak evidentiary value.

## Platform signature research matrix

These are hypotheses for a **versioned local reference corpus**, not fixed platform fingerprints. A platform may use different behavior by app build, device, region, date, quality setting and upload mode. No numeric resolution or cutoff is hard-coded as proof.

| Platform/mode | Candidate observations | Stronger corroboration | Ambiguity |
|---|---|---|---|
| WhatsApp standard | Naming grammar, encode settings, atom layout | Authenticated chat export plus matching attachment hash | Renaming and re-muxing |
| WhatsApp HD | Profile and resolution relative to known source | Original and received pair | Device-dependent ladder |
| WhatsApp document | Byte identity may survive | Sender/recipient hash match | Any binary relay can preserve bytes |
| WhatsApp voice note | Opus/Ogg and speech bandwidth | Chat export and known voice-note metadata | Generic Opus files |
| Telegram stream | Container/codec conversion | Telegram export with message ID | User-transcoded upload |
| Telegram file | Possible byte identity | Export and SHA-256 match | Generic file relay |
| Instagram Reel/Story/Feed | Aspect, frame cadence, metadata | Platform export or authenticated URL/archive | Shared presets |
| Facebook | Codec/container profile | Account export, source/received pair | Shared Meta pipeline |
| YouTube | Streaming representation | Video ID and retrieved rendition manifest | Download tool re-mux |
| X | Streaming rendition | Tweet archive and content reference | Generic H.264 |
| Google Drive preview | Stream rendition | Drive revision ID and export metadata | Browser/download transform |
| Google Drive direct | Byte identity | Drive checksum plus matched bytes | No detectable transform |

iCloud, OneDrive and email are represented as relay hypotheses; direct binary transfer often leaves no unique media fingerprint. Historical `source -> edit -> platform A -> platform B` order is emitted only if intermediate artifacts or authenticated records establish edges. Otherwise the graph contains unordered candidates and `UNKNOWN_SOURCE`.

## Statutory state machine

The certificate submachine is **inside** the existing `InvestigationState` lifecycle, not a replacement for it:

```text
INGESTING -> WORM_SEALED -> LINEAGE_RECONSTRUCTED -> EXAMINER_REVIEWED
  -> PART_A_SIGNED -> PART_B_SIGNED -> DOSSIER_LOCKED
```

`WORM_SEALED` maps to platform `WORM_COMMITTED`; review maps to `REVIEW_COMPLETED`; dossier lock maps to `REPORTED` only after the platform report snapshot exists. Each transition is an append-only row with actor, role, case, evidence, current root, signature validation and transaction ID. `LINEAGE_RECONSTRUCTED` permits an explicit “unknown history” report. A failed verification transitions to `FAILED`/quarantine, never a certificate state. Part A and Part B cannot be auto-signed by the node key. A legacy IEA 65B form is a separate legal-regime branch after section 170 review.

## Cross-subsystem contracts

Rank 02 receives `CompressionDegradationProfile(schema_version, exhibit_sha256, observed_transforms, candidate_hops, codec_history, spatial_scale, frame_rate_history, audio_bandwidth, uncertainty, calibration_corpus_id)`. It may adjust thresholds only if its calibration set covers the profile; otherwise abstain. Rank 03 receives quantization and residual masks with pixel-transform coordinates. Rank 04 receives VRE GOP/PTS telemetry and conditional CCTV profile eligibility, never a second decoder. Rank 05 receives audio codec and bandwidth history with sample-rate lineage. Rank 08 passes carved payload SHA-256 and parent PCAP byte offsets to CEIPL before CMMS analysis. All receive `UNKNOWN` when evidence is insufficient.
