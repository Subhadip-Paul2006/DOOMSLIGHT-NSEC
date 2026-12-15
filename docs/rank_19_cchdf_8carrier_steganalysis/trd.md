# Rank 19 — CCHDF 8-Carrier Steganalysis: Technical Requirements Document

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)  
**Subsystem:** Cross-Channel Concealment & Hidden-Data Forensics (CCHDF)  
**Rank:** 19 | **Status:** Complete specification — zero placeholders  
**Canonical Package:** `ps05/engines/cchdf.py` (engine_id `cchdf`, stage_id `cchdf_triage`) + `ps05/engines/models/{spatial_dct_steg.py, audio_video_steg.py, video_mv_steg.py, network_covert_channel.py}`  
**Document Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md > `README.md` §4.34  
**Air-gap:** 100% offline — zero network egress, zero socket calls, no remote model fetch, stdlib + `numpy` + `scipy` + `pydantic` + `sqlalchemy` + `alembic` only  
**Legal Alignment:** Section 63 BSA 2023; Section 65B IEA 1872; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests  

---

## 1. Formal Technical Requirements & Invariants (`REQ-R19-001` through `REQ-R19-030`)

### 1.1 Carrier detection & payload estimation

**REQ-R19-001** — Spatial LSB detection recall: The `RsAndChiSquareLsbDetector` shall detect LSB replacement on natural continuous-tone imagery with recall $\ge 95\%$ at $\ge 0.10$ bpp payload and $\text{FPR} \le 2.0\%$ on clean images.

**REQ-R19-002** — RS payload-rate estimation accuracy: The RS quadratic payload estimator shall recover embedded payload fraction with RMSE $\le 0.05$ across payload rates $0.05, 0.20, 0.50, 0.80$ bpp on the synthetic test corpus.

**REQ-R19-003** — SPA payload ratio: Sample Pairs Analysis shall emit `spa_payload_ratio` within $\pm 0.08$ of ground truth at $\ge 0.10$ bpp.

**REQ-R19-004** — Chi-Square PoV p-value: Chi-Square Pair-of-Values on paired pixel/DCT bins shall emit `chi_square_p_value`; $p < 0.01$ shall flag a LSB-replacement indicator.

**REQ-R19-005** — Adaptive spatial stego recall: The SRM + Rank 15 SRNet-lite ONNX path shall detect WOW / S-UNIWARD / HILL embedding at $\ge 0.15$ bpp with recall $\ge 90\%$ and $\text{FPR} \le 3.0\%$ on clean textured imagery.

**REQ-R19-006** — JPEG F5 shrinkage detection: The F5 $\pm1$ shrinkage ratio $S_{\text{shrink}} = h(0) / (h(-1) + h(1) + \epsilon)$ shall flag F5 embedding when $S_{\text{shrink}}$ deviates from clean-JPEG baseline by $> 2\sigma$.

**REQ-R19-007** — JPEG Chi-Square PoV on DCT pairs: Chi-Square PoV on quantized DCT coefficient pairs shall emit `chi_square_p_value` for Carrier 4 with the same $p < 0.01$ flag rule as REQ-R19-004.

**REQ-R19-008** — Audio PCM LSB parity anomaly: PCM LSB parity anomaly plus Wald-Wolfowitz runs test shall detect audio LSB embedding at $\ge 1$ bit-per-sample with recall $\ge 90\%$.

**REQ-R19-009** — Audio phase-coding recall: STFT unwrapped phase-discontinuity detection ($|\Delta\phi| > \pi/2$ in low-frequency carrier bins) shall detect phase-coding embeds with recall $\ge 93\%$.

**REQ-R19-010** — Audio echo-hiding recall: Power cepstrum peak z-score detection in $\tau \in [0.5\text{ ms}, 5.0\text{ ms}]$ shall detect echo-hiding ($\delta \in \{0.5, 1.0, 2.0, 3.0, 5.0\}$ ms) with recall $\ge 93\%$ and $\text{FPR} \le 3.0\%$ on clean audio.

**REQ-R19-011** — H.264/H.265 motion-vector `AoSO` recall: MV LSB/QIM stego detection via `AoSO` neighborhood smoothness residual shall achieve recall $\ge 90\%$ at $\ge 0.2$ bpmv (bits per motion vector).

**REQ-R19-012** — Polyglot magic-carving recall: Polyglot signature scan (`PK\x03\x04`, `7z\xbc\xaf`, `Rar!`, PGP) shall carve embedded archives hidden inside valid JPEG/MP4/PNG/PDF carriers with $100\%$ recall on the synthetic polyglot corpus.

**REQ-R19-013** — Zero-width Unicode text stego: ZWC scan (`U+200B`, `U+200C`, `U+200D`, `U+FEFF`) shall decode and report hidden bit count with $100\%$ accuracy on synthetic ZWC-encoded text.

**REQ-R19-014** — DNS tunneling detection recall: DNS subdomain Shannon entropy $\ge 3.6$ bits/char plus NXDOMAIN ratio shall detect DNS tunneling with recall $\ge 97\%$ and $\text{FPR} \le 2.0\%$ on normal recursive traffic.

**REQ-R19-015** — ICMP payload tunneling recall: ICMP Echo payload baseline diff vs standard OS ping patterns shall detect ICMP tunneling with recall $\ge 95\%$.

**REQ-R19-016** — IP/TCP unused header-bit detection: Non-zero `Reserved` bits, `Urgent Pointer` when `URG=0`, and anomalous `IP ID` sequences shall be scored as `TcpIpHeaderBits` findings.

**REQ-R19-017** — Covert timing IPD recall: IPD bimodality + Corrected Conditional Entropy + KS-test shall detect covert binary timing modulation with recall $\ge 90\%$ and $\text{FPR} \le 3.0\%$ on jittery TCP/UDP baseline traffic.

### 1.2 Integrity, immutability & legal alignment

**REQ-R19-018** — CEIPL pre-decode dual-hash gate: SHA-256 + SHA3-512 shall be computed on original exhibit bytes before any decode; any mismatch raises `IntegrityFailure` and halts with `QUARANTINE` (permanent, never retried).

**REQ-R19-019** — Original exhibit immutability: Rank 19 shall never modify, transcode, or overwrite original exhibit bytes; all reads are bounded-stream, independent readers per `ps05/engines/base.py` REO-014.

**REQ-R19-020** — CEIPL trust surface on every finding: every `Finding` shall carry `finding_id`, `engine_id`, `stage_id`, `case_id`, `evidence_id`, `analysis_run_id`, `input_artifact_hash`, `model_version`, `config_version`, `category`, `confidence`, `payload`, `status`.

**REQ-R19-021** — Section 63 BSA / 65B IEA provenance: every `Cchdf8CarrierResult` shall carry `case_id`, `evidence_id`, `analysis_run_id`, `input_artifact_hash`, `model_version`, `config_version` sufficient for Rank 14 `UFREDF` Section 63 BSA Part-B dossier citation.

**REQ-R19-022** — WORM child-exhibit linkage: every carved polyglot archive, post-EOF payload, or extractable cleartext/archive stego stream shall be ingested into Rank 01 CEIPL WORM as a cryptographically linked child exhibit ($100\%$ parent-child SHA-256 linkage).

**REQ-R19-023** — Texture-complexity minimum-SNR gate: RS/DCT tests shall abstain (emit `DATA_GAP`, not a false positive) on tiles $< 64\times64$ px or flat synthetic graphics below a configurable texture threshold.

**REQ-R19-024** — Low-light noise resilience: RS slope baseline shall adapt to camera sensor gain; high-ISO noise alone shall not trigger `CONFIRMED_CONCEALMENT`.

**REQ-R19-025** — Legitimate CDN/DoH separation: DNS tunneling scoring shall require sustained high entropy $+$ elevated NXDOMAIN ratio + long subdomain labels; isolated CDN hashes shall not trigger `DnsTunnel`.

**REQ-R19-026** — Audio echo single-tap rejection: cepstral peak z-score must exceed threshold within $[0.5, 5.0]$ ms; isolated single-tap reverberation shall not trigger `AudioEchoHiding`.

**REQ-R19-027** — MV smoothness noise floor: `AoSO` Delta must exceed the motion-vector neighborhood smoothness noise floor; static/scene-change MV fields shall not trigger `MvAosoAnomaly` alone.

**REQ-R19-028** — Timing-channel confirmation: both CCE bimodality and KS-test p-value must confirm; a single-flow anomaly shall not trigger `IpdTiming` alone.

**REQ-R19-029** — Detection $\neq$ decoded plaintext: Rank 19 shall strictly separate *detected statistical embedding anomaly* from *extracted cleartext payload*; it shall never claim readable decrypted plaintext from an encrypted payload (README §4.34.4 Invariant 3).

**REQ-R19-030** — Zero-execution policy: recovered bitstreams, trailing bytes, macros, script payloads, or steganographic files shall be quarantined in read-only WORM storage (`0400`, executable bits cleared) and **never executed** (README §4.34.4 Invariant 4, 5; PRD CCHDF-NFR-001/002).

### 1.3 Performance & air-gap invariants

**REQ-R19-031** (informational, tracked in PRD CCHDF-NFR-007) — Universal 10-step triage shall execute in $< 2.5$ s for exhibits up to 50 MB and $< 10.0$ s for exhibits up to 1 GB, peak worker memory $< 1$ GB.

**REQ-R19-032** (informational, tracked in PRD CCHDF-NFR-008) — All carrier parsers shall execute within unprivileged sandboxes with hard memory ceilings ($\le 2$ GB per worker) and strict timeouts (30 s header triage, 300 s deep scan).

---

## 2. Complete Mathematical Formulations

### 2.1 RS (Regular-Singular) Steganalysis Quadratic Payload Estimator

Given a 2D grayscale / color-plane array $I$, apply the flipping mask  
$M = [0, 1, 1, 0]$ over $2\times2$ pixel groups (and $-M$ for the flipped mask).

For each mask, classify each $2\times2$ group as:
- **Regular** ($R$): $|f(x) - f(x+1)|$ small / smooth
- **Singular** ($S$): high variation

Let:
- $R_M, R_{-M}$ = regular-group fractions under $M$ and $-M$
- $S_M, S_{-M}$ = singular-group fractions under $M$ and $-M$
- $d_0 = R_M - S_M$, $d_1 = R_{-M} - S_{-M}$, $d_{-0} = R_M + S_M$, $d_{-1} = R_{-M} + S_{-1}$

Solve the quadratic (Kodovsky et al.):
$$2(d_1 + d_0)x^2 + (d_{-0} - d_{-1} - d_1 - 3d_0)x + (d_0 - d_{-0}) = 0$$

The embedded payload fraction is recovered as:
$$\hat{p} = \frac{z}{z - 0.5}$$
where $z$ is the root in $[0,1]$. $\hat{p}$ is clamped to $[0,1]$; reported as `rs_estimated_payload_ratio`.

### 2.2 Chi-Square Pair-of-Values (PoV) Statistic

On paired bins $(2k, 2k+1)$ of the pixel / quantized-DCT histogram:
$$\chi^2 = \sum_{k} \frac{(h_{2k} - \bar{h}_k)^2}{\bar{h}_k}, \quad \bar{h}_k = \frac{h_{2k} + h_{2k+1}}{2}$$

Degrees of freedom = (number of non-empty pairs) $- 1$. The p-value is computed from the $\chi^2$ CDF via `scipy.stats.chi2.sf`. A finding is flagged when `chi_square_p_value < 0.01`.

### 2.3 Sample Pairs Analysis (SPA)

For pixel pairs separated by offset $m$, define $P_m$ and $P_{-m}$ as the regular/singular group fractions under the flipped/unflipped pair operator. The SPA payload estimate is derived analogously to RS:
$$\hat{p}_{\text{spa}} = \text{clamp}_{[0,1]}\left(\text{SPA quadratic root}\right)$$

Reported as `spa_payload_ratio`.

### 2.4 JPEG F5 $\pm1$ Shrinkage & Chi-Square PoV on DCT Pairs

F5 embedding changes AC coefficients by $\pm1$ with a tendency to shrink toward zero (change $+1 \to 0$ or $-1 \to 0$ more often than $0 \to \pm1$). The shrinkage ratio:
$$S_{\text{shrink}} = \frac{h(0)}{h(-1) + h(1) + \epsilon}$$

where $h(v)$ is the histogram count of quantized AC coefficient value $v$ and $\epsilon = 10^{-6}$. A significant deviation of $S_{\text{shrink}}$ from the clean-JPEG baseline (estimated per quality factor) flags F5 embedding.

Chi-Square PoV on quantized DCT pairs (REQ-R19-007) uses the same formula as §2.2 on DCT coefficient pairs.

### 2.5 Audio Power Cepstrum Echo-Hiding Peak Statistic

For audio signal $x(t)$, the power cepstrum is:
$$C_p(\tau) = \left|\mathcal{F}^{-1}\!\left(\log\bigl(|\mathcal{F}(x)|^2 + \epsilon\bigr)\right)\right|^2$$

where $\mathcal{F}$ is the FFT, $\epsilon = 10^{-12}$ prevents $\log(0)$, and $\tau$ is quefrency in seconds. Echo hiding introduces a delayed attenuated copy $0.3 \cdot x(t - \delta)$, producing a cepstral peak at $\tau = \delta$.

The detector scans $\tau \in [0.5\text{ ms}, 5.0\text{ ms}]$ and reports the maximum peak z-score:
$$\text{cepstrum\_peak\_zscore} = \frac{C_p(\tau^*) - \mu(C_p)}{\sigma(C_p)}$$

A peak with z-score above threshold flags echo-hiding; `detected_echo_delay_ms = \tau^* \times 1000`.

### 2.6 Audio Phase-Coding Discontinuity

For STFT frames $m, m+1$ and bin $k$, unwrapped phase $\phi(m,k) = \arg X(m,k)$. Natural audio exhibits smooth phase evolution; phase coding injects localized discontinuities:
$$\text{phase\_jump\_score} = \max_{m,k \in \text{low-freq bins}} |\Delta\phi(m,k)|$$

where $\Delta\phi(m,k) = \operatorname{wrap}(\phi(m+1,k) - \phi(m,k)) - \text{expected phase advance}$. Values $>\pi/2$ in low-frequency carrier bins flag phase-coding embeds.

### 2.7 Video Motion-Vector `AoSO` Perturbation Ratio

For H.264/H.265 motion vectors $(MV_x, MV_y)$ across P/B-frames, compute the neighborhood smoothness residual (MVRB):
$$\text{MVRB}(i) = |MV(i) - \text{median}\{MV(j) : j \in \mathcal{N}(i)\}|$$

where $\mathcal{N}(i)$ is the spatial/temporal neighborhood of macroblock $i$. The `AoSO` test flips the LSBs of $(MV_x, MV_y)$ and measures the smoothness change:
$$\Delta_{\text{AoSO}} = \text{MVRB}_{\text{perturbed}} - \text{MVRB}_{\text{clean}}$$

A sharp positive $\Delta_{\text{AoSO}}$ separation (vs. clean smooth motion fields) flags motion-vector stego; reported as `video_mv_aoso_ratio`.

### 2.8 Network Covert Timing: Corrected Conditional Entropy (`CCE`)

For an inter-packet-delay series $X_1, \dots, X_n$:
$$\text{CCE}(X_k \mid X_1..X_{k-1}) = H(X_k \mid X_1..X_{k-1}) + \operatorname{perc}(X_1..X_k) \cdot H(X_1)$$

where $H$ is Shannon entropy and $\operatorname{perc}$ is a percentile-based persistence weight. Combined with IPD bimodality (KS-test against the baseline jitter distribution), $\text{CCE} > \text{threshold}$ and $\text{ks\_p\_value} < 0.01$ flag `IPD_TIMING`.

### 2.9 DNS Shannon Entropy

For DNS subdomain labels $c$:
$$H(X) = -\sum_{c} p(c) \log_2 p(c)$$

$H(X) \ge 3.6$ bits/char on sustained label populations flags `DNS_TUNNEL` (REQ-R19-014).

---

## 3. Canonical JSON Schemas & Pydantic v2 Contracts

### 3.1 `SpatialDctStegReport` (Branch 1, Carriers 1–3)

```python
class SpatialDctStegReport(BaseModel):
    model_config = ConfigDict(frozen=True)
    carrier_domain: str  # "spatial_lsb" | "adaptive_spatial" | "slack_polyglot_zwc"
    carrier_number: int  # 1 | 2 | 3
    chi_square_p_value: float | None = Field(ge=0.0, le=1.0)
    rs_estimated_payload_ratio: float | None = Field(ge=0.0, le=1.0)
    spa_payload_ratio: float | None = Field(ge=0.0, le=1.0)
    adaptive_nn_score: float | None = Field(ge=0.0, le=1.0)
    texture_gate_abstained: bool = False
    verdict: str  # CLEAN | SUSPECT | CONFIRMED_CONCEALMENT | INCONCLUSIVE | QUARANTINE
    confidence: float = Field(ge=0.0, le=1.0)
    payload: dict[str, Any] = Field(default_factory=dict)
```

### 3.2 `AudioVideoStegReport` (Branch 2, Carriers 4–5)

```python
class AudioVideoStegReport(BaseModel):
    model_config = ConfigDict(frozen=True)
    carrier_domain: str  # "jpeg_dct" | "audio_lsb_phase_echo"
    carrier_number: int  # 4 | 5
    dct_f5_shrinkage_ratio: float | None = Field(ge=0.0)
    dct_chi_square_p_value: float | None = Field(ge=0.0, le=1.0)
    audio_cepstrum_peak_zscore: float | None = None
    audio_phase_jump_score: float | None = Field(ge=0.0)
    detected_echo_delay_ms: float | None = None
    audio_lsb_parity_anomaly: bool = False
    texture_gate_abstained: bool = False
    verdict: str
    confidence: float = Field(ge=0.0, le=1.0)
    payload: dict[str, Any] = Field(default_factory=dict)
```

### 3.3 `PolyglotAndSlackCarveRecord` (Branch 3, Carrier 3 & 7)

```python
class PolyglotAndSlackCarveRecord(BaseModel):
    model_config = ConfigDict(frozen=True)
    carrier_type: str  # "post_eof_trailing" | "mp4_free_skip_slack" | "polyglot_magic"
    carrier_number: int  # 3 | 7
    offset_bytes: int = Field(ge=0)
    byte_length: int = Field(ge=0)
    carved_magic: str | None  # "PK\x03\x04" | "7z\xbc\xaf" | "Rar!" | "PGP" | null
    child_exhibit_sha256: str | None  # CEIPL WORM child exhibit linkage
    zwc_hidden_bit_count: int = Field(default=0, ge=0)
    worm_ingested: bool = False
    verdict: str
    confidence: float = Field(ge=0.0, le=1.0)
```

### 3.4 `NetworkCovertChannelFinding` (Branch 4, Carrier 8)

```python
class NetworkCovertChannelFinding(BaseModel):
    model_config = ConfigDict(frozen=True)
    flow_id: str
    channel_type: str  # "DNS_TUNNEL" | "ICMP_STORAGE" | "TCP_IP_HEADER" | "IPD_TIMING"
    shannon_entropy: float | None = Field(ge=0.0)
    cce_score: float | None = Field(ge=0.0)
    ks_p_value: float | None = Field(ge=0.0, le=1.0)
    nxdomain_ratio: float | None = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    verdict: str
    payload: dict[str, Any] = Field(default_factory=dict)
```

### 3.5 `Cchdf8CarrierResult` (unified 8-carrier summary)

```python
class Cchdf8CarrierResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    result_id: str
    case_id: str
    evidence_id: str
    analysis_run_id: str
    input_artifact_hash: dict[str, str]  # {"sha256": ..., "sha3_512": ...}
    model_version: str
    config_version: str
    engine_id: str = "cchdf"
    stage_id: str = "cchdf_triage"
    verdict: str  # CLEAN | SUSPECT | CONFIRMED_CONCEALMENT | INCONCLUSIVE | QUARANTINE
    confidence: float = Field(ge=0.0, le=1.0)
    requires_human_review: bool
    spatial_dct_reports: list[SpatialDctStegReport] = Field(default_factory=list)
    audio_video_reports: list[AudioVideoStegReport] = Field(default_factory=list)
    video_mv_reports: list = Field(default_factory=list)
    polyglot_carve_records: list[PolyglotAndSlackCarveRecord] = Field(default_factory=list)
    network_cover_findings: list[NetworkCovertChannelFinding] = Field(default_factory=list)
    carved_child_exhibits: list[str] = Field(default_factory=list)  # WORM child SHA-256s
    created_utc: str
```

---

## 4. Database Schema Extensions (SQLAlchemy 2.0 Async + Alembic)

Migration: `0019_rank19_cchdf_8carrier_steganalysis`

```python
# Alembic migration 0019_rank19_cchdf_8carrier_steganalysis.py
"""rank 19 cchdf 8-carrier steganalysis

Revision ID: 0019_rank19_cchdf_8carrier_steganalysis
Revises: 0018_rank18_cdvf_bench_indian_adversarial
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0019_rank19_cchdf_8carrier_steganalysis"
down_revision = "0018_rank18_cdvf_bench_indian_adversarial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cchdf_steganalysis_runs",
        sa.Column("run_id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("case_id", sa.String(length=128), nullable=False, index=True),
        sa.Column("evidence_id", sa.String(length=128), nullable=False, index=True),
        sa.Column("analysis_run_id", sa.String(length=128), nullable=False, index=True),
        sa.Column("input_artifact_hash_sha256", sa.String(length=64), nullable=False),
        sa.Column("input_artifact_hash_sha3_512", sa.String(length=128), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column("config_version", sa.String(length=64), nullable=False),
        sa.Column("verdict", sa.String(length=32), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("requires_human_review", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_utc", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "cchdf_media_carrier_scores",
        sa.Column("score_id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("cchdf_steganalysis_runs.run_id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("branch_id", sa.String(length=16), nullable=False),  # "B1".."B4"
        sa.Column("carrier_number", sa.Integer(), nullable=False),    # 1..8
        sa.Column("carrier_domain", sa.String(length=64), nullable=False),
        sa.Column("report_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("verdict", sa.String(length=32), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("created_utc", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "cchdf_polyglot_carves",
        sa.Column("carve_id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("cchdf_steganalysis_runs.run_id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("carrier_type", sa.String(length=64), nullable=False),
        sa.Column("carrier_number", sa.Integer(), nullable=False),
        sa.Column("offset_bytes", sa.BigInteger(), nullable=False),
        sa.Column("byte_length", sa.BigInteger(), nullable=False),
        sa.Column("carved_magic", sa.String(length=32), nullable=True),
        sa.Column("child_exhibit_sha256", sa.String(length=64), nullable=True, index=True),
        sa.Column("zwc_hidden_bit_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("worm_ingested", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_utc", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "cchdf_network_covert_channels",
        sa.Column("channel_id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("cchdf_steganalysis_runs.run_id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("flow_id", sa.String(length=128), nullable=False, index=True),
        sa.Column("channel_type", sa.String(length=32), nullable=False),  # DNS_TUNNEL | ICMP_STORAGE | TCP_IP_HEADER | IPD_TIMING
        sa.Column("shannon_entropy", sa.Float(), nullable=True),
        sa.Column("cce_score", sa.Float(), nullable=True),
        sa.Column("ks_p_value", sa.Float(), nullable=True),
        sa.Column("nxdomain_ratio", sa.Float(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("verdict", sa.String(length=32), nullable=False),
        sa.Column("created_utc", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # Linkage to existing CEIPL evidence custody ledger and ONTF pcap runs.
    op.create_foreign_key(
        "fk_cchdf_runs_evidence",
        "cchdf_steganalysis_runs", "evidence_custody_ledger",
        ["evidence_id"], ["evidence_id"],
    )
    op.create_foreign_key(
        "fk_cchdf_network_ontf",
        "cchdf_network_covert_channels", "ontf_pcap_runs",
        ["flow_id"], ["flow_id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_cchdf_network_ontf", "cchdf_network_covert_channels", type_="foreignkey")
    op.drop_constraint("fk_cchdf_runs_evidence", "cchdf_steganalysis_runs", type_="foreignkey")
    op.drop_table("cchdf_network_covert_channels")
    op.drop_table("cchdf_polyglot_carves")
    op.drop_table("cchdf_media_carrier_scores")
    op.drop_table("cchdf_steganalysis_runs")
```

**Relationships:**
- `cchdf_steganalysis_runs.evidence_id` $\to$ `evidence_custody_ledger.evidence_id` (CEIPL custody ledger).
- `cchdf_network_covert_channels.flow_id` $\to$ `ontf_pcap_runs.flow_id` (Rank 08 ONTF flow summaries).
- `cchdf_polyglot_carves.child_exhibit_sha256` $\to$ CEIPL WORM child-exhibit SHA-256 (logical linkage, enforced at ingest time).

---

## 5. Anti-False-Positive & Adversarial Stego Defenses

| Threat | Defense | Requirement |
|---|---|---|
| Naturally noisy low-light smartphone photos | Texture-complexity minimum-SNR gate; RS slope baseline adapts to sensor gain | REQ-R19-023, REQ-R19-024 |
| Legitimate CDN DoH / random CDN hashes | DNS tunneling requires sustained entropy $+$ NXDOMAIN ratio $+$ long labels | REQ-R19-025 |
| Audio reverberation mistaken for echo-hiding | Cepstral peak z-score in $[0.5,5.0]$ ms; single-tap rejection | REQ-R19-026 |
| Static/scene-change MV fields mistaken for stego | `AoSO` Delta must exceed MV smoothness noise floor | REQ-R19-027 |
| Normal jittery TCP traffic mistaken for timing channel | CCE bimodality + KS-test must both confirm | REQ-R19-028 |
| Encrypted payload mislabeled as decoded plaintext | Strict anomaly-vs-cleartext separation; never claim unverified plaintext | REQ-R19-029 |
| Recovered payload execution | Zero-execution policy; WORM storage `0400`, executable bits cleared | REQ-R19-030 |
| Original exhibit mutation | Bounded-stream independent readers; no write to exhibit | REQ-R19-019 |
| Network egress / model download | Air-gap: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `PS05_AIRGAP_MODE=strict` | REQ-R19-032 (informational) |

---

## 6. Traceability Matrix

| REQ-R19 | Implemented in | Verified by |
|---|---|---|
| 001–004 | `RsAndChiSquareLsbDetector` + Chi-Square PoV | pytest synthetic LSB at 0/40/80% |
| 005 | `SpatialAndSlackStegAnalyzer` adaptive SRM/SRNet path | code review + SRNet-lite contract |
| 006–007 | `DctF5ShrinkageDetector` + DCT Chi-Square PoV | code review |
| 008–010 | `AudioCepstralEchoAndPhaseDetector` | pytest echo at 2.0 ms; phase jump |
| 011 | `VideoMotionVectorAosoAnalyzer` | pytest 50% MV LSB perturbation |
| 012–013 | `PolyglotAndZwcTextScanner` | pytest polyglot ZIP + ZWC bit count |
| 014–018 | `DnsIcmpEntropyDetector` + `IpdTimingCceDetector` | pytest DNS tunnel + IPD bimodal |
| 019–022 | `Cchdf8CarrierEngine.run` CEIPL gate + WORM child linkage | code review + pytest lineage |
| 023–029 | Calibration gates + anomaly-vs-cleartext separation | code review |
| 030 | Zero-execution quarantine (`0400`, no exec) | code review |
| 031–032 | bounded readers + timeouts (PRD CCHDF-NFR-007/008) | code review |
| 033 | Section 63 BSA / 65B IEA provenance fields | `Cchdf8CarrierResult` schema |
| 034 | SQLAlchemy DDL + Alembic 0019 migration | `trd.md` §4 |
| 035 | Rank 20 handoff fields (`carved_child_exhibits`, `confidence`) | `implementation.md` §handoff |

---

*End of trd.md.*
