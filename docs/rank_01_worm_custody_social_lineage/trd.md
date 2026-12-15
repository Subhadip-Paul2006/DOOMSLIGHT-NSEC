# Rank 01 technical requirements and verification design

## Normative authority and claim types

`TRD.md` controls the original SHA-256/SHA3-512 pair. The BSA Schedule controls which declarations humans must make ([India Code](https://www.indiacode.nic.in/indiacode/bitstream/123456789/20063/1/aa202347.pdf)). `OBSERVED` means derived from verified bytes or authenticated third-party records; `DECLARED` means a person's unverified statement; `INFERRED` is a calibrated hypothesis; `UNKNOWN` is a meaningful output. A valid signature on a declaration never changes its claim type to `OBSERVED`.

## Testable requirements

| ID | Requirement and pass criterion |
|---|---|
| REQ-R01-001 | Raw bytes are SHA-256 hashed before any parser reads them; instrumented read order proves this. |
| REQ-R01-002 | Raw bytes are SHA3-512 hashed in the same bounded pass; known-answer vectors pass. |
| REQ-R01-003 | A short read or either expected-hash mismatch raises `IntegrityFailure` and dispatch count remains zero. |
| REQ-R01-004 | Peak application read buffer is at most 1 MiB per active stream, excluding storage driver buffers. |
| REQ-R01-005 | Every chunk has offset, size, SHA-256, deterministic ID; overlaps and gaps fail manifest validation. |
| REQ-R01-006 | WORM object key is content-addressed; same key with different bytes fails and overwrite/delete tests fail. |
| REQ-R01-007 | S3 deployment proves Object Lock Compliance retention on a versioned bucket; POSIX mode requires external tamper-resistant control and audit. |
| REQ-R01-008 | Original bytes are never transcoded or rewritten; before/after dual digests match in integration tests. |
| REQ-R01-009 | Each derivative stores parent SHA-256, transform version, coordinates and output SHA-256; missing parent blocks publication. |
| REQ-R01-010 | Custody sequence is strictly increasing per exhibit and corrections are new events; update/delete DB privileges denied to app role. |
| REQ-R01-011 | JCS signing accepts only RFC 8785/I-JSON data and yields identical bytes for property-order permutations. |
| REQ-R01-012 | RFC 6962 leaves and branches use distinct 0x00/0x01 domains; published root replay detects changed/deleted events. |
| REQ-R01-013 | Node, party and expert Ed25519 keys are distinct; substitution or altered payload fails verification. |
| REQ-R01-014 | Online TSA verifier checks token imprint, nonce, policy, chain and genTime; failed check blocks trusted-time claim. |
| REQ-R01-015 | Offline quorum output is labelled local attestation and cannot be presented as an RFC 3161 token. |
| REQ-R01-016 | CMMS parses boxes within size/depth/count/budget limits; malformed length terminates without out-of-range read. |
| REQ-R01-017 | A filename alone never produces a confirmed platform or CCTV classification. |
| REQ-R01-018 | Metadata strings are recorded with byte span and untrusted status; injected `hdlr` cannot become proof of origin. |
| REQ-R01-019 | VRE is the sole video decoder for both general and CCTV; registry test finds exactly five VISTA engines. |
| REQ-R01-020 | CCTV CFITSA activates only when `cctv_profile_eligible` is true with two independent corroboration categories. |
| REQ-R01-021 | Authenticated transfer edges carry source/target artifact SHA-256, transfer record ID, time interval and verification status. |
| REQ-R01-022 | Inferred hop edges carry confidence interval, model version, corpus ID and alternatives; missing calibration yields `UNKNOWN`. |
| REQ-R01-023 | A single final exhibit cannot produce a fixed historical hop count; estimator emits lower bound and unbounded upper range. |
| REQ-R01-024 | Platform signature reference corpus is stratified by app version, device, date, quality mode and region; held-out false attribution rate is reported. |
| REQ-R01-025 | Part A has source device, lawful control, regular operation, device health, person, place, IST time and hash-report fields; missing required attestations blocks signing. |
| REQ-R01-026 | Part B has expert identity/designation, source identification, hash and hash-report fields; independent expert signature verifies. |
| REQ-R01-027 | IEA 65B output requires a documented section 170 savings determination; otherwise legal basis is BSA 63. |
| REQ-R01-028 | Dossier export rechecks exhibit SHA-256/SHA3-512, custody root, key validity and signatures; any failure blocks lock. |
| REQ-R01-029 | Intake p95 latency is reported for 1 GiB and 10 GiB files on specified storage/CPU; no universal throughput is claimed without benchmark data. |
| REQ-R01-030 | Air-gap test runs intake, inspection, signatures and verification with network blocked; TSA absence is explicit. |

`REQ-R01-001..005`, `011..013`, `016..018`, `023` have partial executable coverage in this iteration. The remaining rows are release gates, not completion claims.

## Mathematics

Let `J(x)` be RFC 8785 bytes and `H` SHA-256. An event digest is `d_i = H(0x00 || J(e_i))`. The event contains `previous_event_sha256 = H(J(e_{i-1}))`, `sequence=i`, and exhibit digest. The RFC 6962 tree is `M([])=H(ε)`, `M([e])=H(0x00||J(e))`, and for `n>1`, `M(E)=H(0x01||M(E[:k])||M(E[k:]))`, where `k` is the largest power of two smaller than `n`. A node signature is `Ed25519.sign(K_node, "PS05-JCS-v1\0" || J(payload))`. The signed tree head must include tree size and an externally archived root; a root held only in the same mutable database does not defeat truncation.

For generation `G in {0,1,2,…,K}`, define observation vector `x=(v,g,d,r,a)` for VPF statistic `v`, GOP periodicity evidence `g`, double-DCT log likelihood `d`, resolution ladder `r`, and audio history `a`. A *trained* model may estimate

`P(G=k | x,c) = softmax_k(log P(G=k|c) + log p_theta(x|G=k,c))`,

where `c` is codec, content and platform context. Likelihoods must be estimated on labelled source/intermediate chains with held-out devices and platform versions. Correlated features cannot be treated as conditionally independent without validation. A prior based on authenticated transfers may impose `G >= G_observed`; VPF or double-DCT alone cannot impose an exact `G`. The shipped estimator accordingly returns `[G_observed, infinity)`.

For platform hypothesis `h`, a calibrated fusion model may use `z_h = b_h + w_h^T φ(atom,codec,ladder,audio,naming)` and `p_h = softmax(z)_h`. Hierarchical calibration groups app version and profile. Report a conformal candidate set `C_alpha(x)` with held-out coverage at least `1-alpha` for each supported stratum; if the stratum is out of distribution, return `UNKNOWN`. Dempster-Shafer masses are allowed only with an explicit dependence model; no naïve multiplication of related muxer and codec signals. A human-editable filename receives zero weight for a confirmed claim. A verified platform export can establish an observed edge but still does not prove earlier history.

For pre-share tampering, partition a sample into local regions `r` and derive residual anomaly `A(r,t)` after conditioning on global compression `q(t)`. Define `Δ_local = robust_median_{r in target} A(r,t) - robust_median_{r in controls} A(r,t)` and `Δ_global = robust_median_{all r} q(t)`. Use `T = Δ_local / (MAD_controls + epsilon)` only as a candidate score. Authentic reference clips passed through the same platform chain define the null distribution; a p-value or confidence requires a held-out calibration set. Uniform degradation cannot exclude a pre-share edit, and localized residuals may reflect motion, text or recompression boundaries.

## Pydantic v2 contracts

The named models below are implemented in `ps05.shared.integrity`, `ps05.engines.trans_lineage`, and `ps05.reporting.certificates`. Their compact declarations here are contract summaries; the source files are executable. The persistent schema adds:

```python
class WormCustodyRecord(BaseModel):
    evidence_id: UUID
    case_id: UUID
    sha256: str                 # 64 lowercase hex
    sha3_512: str               # 128 lowercase hex
    size_bytes: int             # nonnegative
    storage_urn: str
    sealed_at_utc: datetime
    storage_policy_id: str
    manifest_sha256: str

class MerkleAuditEntry(BaseModel):
    evidence_id: UUID
    sequence: int               # positive, unique per exhibit
    previous_event_sha256: str | None
    event_jcs_sha256: str
    tree_size: int
    tree_root_sha256: str
    node_key_id: str
    node_signature_b64: str

class BitstreamReverseEngineeringReport(BaseModel):
    exhibit_sha256: str
    atom_tree: list[Atom]
    sps_pps_sei: list[dict]
    gop_cadence: list[int]
    vpf_score: float | None
    quantization_matches: list[dict]
    audio_cutoff_hz: float | None
    parser_version: str
    data_gaps: list[str]

class CompressionDegradationProfile(BaseModel):
    schema_version: Literal["1.0"]
    exhibit_sha256: str
    observed_transform_count: int
    candidate_hops: list[PlatformTranscodeHop]
    codec_history: list[dict]
    spatial_scale: list[dict]
    frame_rate_history: list[dict]
    audio_bandwidth: list[dict]
    uncertainty: str
    calibration_corpus_id: str | None
```

The above Pydantic models are executable; durable database and API persistence remain target contracts. JSON schema snapshots must be versioned before persisted production use. `PlatformTranscodeHop.order=None` is required when order is unknown. `TransmissionLineageGraph` contains the exhibit digest and a limitation list; authenticated edge records are a separate extension.

## Relational extension

Migration `0002_rank01` must add the following PostgreSQL tables alongside existing `case_investigations(case_id)` and `evidence_objects(id,case_id,sha256,sha3_512)`. All four tables are append-only to the application role. A separate migration role owns DDL. `JSONB` records are mirrored by JCS byte digests; PostgreSQL JSONB serialization is not used for signing.

```sql
CREATE TABLE evidence_custody_ledger (
 id uuid PRIMARY KEY, case_id uuid NOT NULL REFERENCES case_investigations(case_id),
 evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
 sequence_no bigint NOT NULL CHECK(sequence_no > 0), event_kind varchar(64) NOT NULL,
 actor_id varchar(128) NOT NULL, occurred_at timestamptz NOT NULL,
 clock_source varchar(128) NOT NULL, event_payload jsonb NOT NULL,
 event_jcs_sha256 char(64) NOT NULL, previous_event_sha256 char(64),
 tree_size bigint NOT NULL, tree_root_sha256 char(64) NOT NULL,
 node_key_id varchar(128) NOT NULL, node_signature bytea NOT NULL,
 UNIQUE(evidence_id,sequence_no), UNIQUE(evidence_id,event_jcs_sha256));
CREATE INDEX ix_custody_case_time ON evidence_custody_ledger(case_id,occurred_at);

CREATE TABLE transmission_lineage_graphs (
 id uuid PRIMARY KEY, case_id uuid NOT NULL REFERENCES case_investigations(case_id),
 evidence_id uuid NOT NULL REFERENCES evidence_objects(id), version_no integer NOT NULL,
 exhibit_sha256 char(64) NOT NULL, graph_payload jsonb NOT NULL,
 graph_jcs_sha256 char(64) NOT NULL, review_status varchar(32) NOT NULL,
 created_at timestamptz NOT NULL, UNIQUE(evidence_id,version_no));
CREATE INDEX ix_graph_case_evidence ON transmission_lineage_graphs(case_id,evidence_id);

CREATE TABLE transmission_hops (
 id uuid PRIMARY KEY, graph_id uuid NOT NULL REFERENCES transmission_lineage_graphs(id),
 hop_order integer, platform varchar(64), mode varchar(64),
 claim_status varchar(32) NOT NULL, confidence double precision,
 confidence_lower double precision, confidence_upper double precision,
 signals jsonb NOT NULL, authenticated_record_sha256 char(64),
 calibration_corpus_id varchar(128), CHECK(confidence IS NULL OR confidence BETWEEN 0 AND 1),
 CHECK(confidence_lower IS NULL OR confidence_lower BETWEEN 0 AND 1),
 CHECK(confidence_upper IS NULL OR confidence_upper BETWEEN 0 AND 1));
CREATE INDEX ix_hops_graph_order ON transmission_hops(graph_id,hop_order);

CREATE TABLE statutory_certificates (
 id uuid PRIMARY KEY, case_id uuid NOT NULL REFERENCES case_investigations(case_id),
 evidence_id uuid NOT NULL REFERENCES evidence_objects(id),
 legal_basis varchar(32) NOT NULL CHECK(legal_basis IN ('BSA_63','IEA_65B_SAVINGS')),
 payload jsonb NOT NULL, payload_jcs_sha256 char(64) NOT NULL,
 party_key_id varchar(128), expert_key_id varchar(128), node_key_id varchar(128),
 party_signature bytea, expert_signature bytea, node_signature bytea,
 status varchar(32) NOT NULL, signed_at timestamptz, dossier_sha256 char(64),
 supersedes_id uuid REFERENCES statutory_certificates(id));
CREATE INDEX ix_cert_case_evidence ON statutory_certificates(case_id,evidence_id);
```

## Threats and courtroom replay

An adversary can rewrite `moov` atoms, spoof `hdlr` strings, rename files, alter filesystem times, and strip manifests. The system preserves the raw exhibit, source-labelled parser offsets, and alternative hypotheses; two untrusted metadata fields are not two independent corroboration sources. A readback hash detects changes after intake but not a false pre-intake story. A clock rollback is exposed by signed external tree heads, monotonically increasing sequence and clock-source audit. A fake platform claim is challenged by requesting authenticated exports or intermediate matched artifacts. A Google Drive direct download may preserve bytes; lack of a transcode signature cannot prove no relay. Cross-examination replay exports exact original hashes, parser versions, reference corpus ID, calibration intervals, human declarations, key IDs and proof paths. No automated certificate purports to decide admissibility.


