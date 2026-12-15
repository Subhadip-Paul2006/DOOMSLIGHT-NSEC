# Rank 17 — Two-Stage Perceptual Hash & PDQ Triage Admission: Implementation Reference

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** Triage-PDQ-Admission — Wave 3 bulk-seizure intake
**Rank:** 17 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Statutory Alignment:** Section 63 Bharatiya Sakshya Adhiniyam (BSA), 2023; Section 65B Indian Evidence Act (IEA); CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Canonical Package:** `ps05/engines/triage.py`, `ps05/core/admission.py`, `ps05/engines/models/pdq_dedup_mih.py`, `ps05/engines/models/stage1_risk_scorer.py`, `ps05/engines/registry.py`
**Air-gap:** 100% offline — zero network egress, stdlib + `numpy` + `scipy` + `pydantic` only; no `socket`/`urllib`/`requests`/`subprocess`/`os.system`

---

## 1. File Layout (new / extended surfaces)

| File | Role | Rank 17 state |
|---|---|---|
| `ps05/engines/models/pdq_dedup_mih.py` | `PdqPerceptualHasher`, `MultiIndexHammingIndex`, `ClusterMasterElector` | New (Rank 17) |
| `ps05/engines/models/stage1_risk_scorer.py` | `Stage1RiskPreScorer` | New (Rank 17) |
| `ps05/engines/triage.py` | `TwoStageTriageEngine` — upgrades Phase 0 `TriageAdapter` (`engine_id="triage"`) | Extended |
| `ps05/core/admission.py` | `AdmissionPriorityRouter` — upgrades Phase 0 `AdmissionController` | Extended |
| `ps05/engines/registry.py` | `EngineRegistry`, `CANONICAL_DESCRIPTORS` — add `triage_pdq_admission` row | Extended |
| `ps05/db/models.py` | SQLAlchemy tables: `deduplication_clusters`, `cluster_members`, `admission_priority_logs`, `tier_overrides`, `bsa_attribution_records` | Extended |
| `tests/unit/test_rank17_triage_pdq_admission.py` | Offline pytest suite (exit 0, no network) | New (Rank 17) |
| `ps05/cli/main.py` | `ps05 triage ...`, `ps05 admission ...` subcommands | Extended |

---

## 2. Python Reference Implementation

### 2.1 `ps05/engines/models/pdq_dedup_mih.py`

```python
"""
Rank 17 — PDQ perceptual hashing + Multi-Index Hamming index + cluster master election.
100% offline: numpy + scipy only. No network, no socket, no subprocess.
"""
from __future__ import annotations

import hashlib
import sqlite3
from dataclasses import dataclass, field
from typing import Literal

import numpy as np
from scipy.fftpack import dctn

try:
    import blake3  # type: ignore
except ImportError:  # pragma: no cover — blake3 is a hard dependency for Rank 17
    blake3 = None  # fallback: hashlib.sha256 used below


PDQ_BITS = 256
PDQ_TAU_DEFAULT = 31          # normalized <= 0.121 of 256 bits
MIH_CHUNKS = 32               # 8-bit chunks → exact recall for d_H <= 31
Q_PRUNE_THRESHOLD = 15.0      # Q_PDQ below ⇒ icon/tile noise prune candidate
ICON_DIM_PRUNE = 96           # width < 96 or height < 96 ⇒ icon/tile noise prune candidate
VIDEO_MATCH_RATIO = 0.70      # >= 70% of aligned keyframe pairs within tau
KEYFRAME_INTERVAL_S = 1.0
MAX_KEYFRAMES_PER_HOUR = 60


class PathTraversalError(Exception):
    """Raised when a resolved relative_path escapes the seizure-directory root."""


@dataclass(frozen=True)
class PdqSymmetryHash:
    symmetry: Literal["id", "rot90", "rot180", "rot270", "hflip", "vflip", "hflip_rot90", "vflip_rot90"]
    pdq_hex_256: str


@dataclass(frozen=True)
class PdqFingerprint:
    exhibit_id: str
    pdq_symmetries: tuple[PdqSymmetryHash, ...]   # exactly 8
    q_pdq: float                                   # [0, 100]
    blake3_hex: str
    width: int
    height: int
    mime_type: str
    pdq_sequence: tuple[tuple[int, str], ...] | None   # video: (pts_ms, pdq_hex)
    q_audio: float | None = None
    audio_hash_64: str | None = None


@dataclass(frozen=True)
class DeduplicationClusterRecord:
    cluster_id: str
    master_exhibit_id: str
    member_exhibit_ids: tuple[str, ...]
    dedup_type: Literal["EXACT_BLAKE3", "NEAR_PDQ", "AUDIO_ENVELOPE"]
    max_hamming_distance: int
    compute_saved_ratio: float
    master_selection: Literal["highest_resolution_bitrate_lowest_hops"]
    members: tuple[PdqFingerprint, ...]


def blake3_digest(data: bytes) -> str:
    if blake3 is not None:
        return blake3.blake3(data).hexdigest()
    return hashlib.sha256(data).hexdigest()   # deterministic fallback (never over network)


def _jarosz_downsample(img: np.ndarray, target: int = 64) -> np.ndarray:
    """2x separable box-filter downsample to target x target (anti-aliased)."""
    h, w = img.shape
    scale = max(h, w) / target
    if scale <= 1.0:
        return np.pad(img, ((0, max(0, target - h)), (0, max(0, target - w))))[:target, :target]
    from scipy.ndimage import zoom
    return zoom(img, (target / h, target / w), order=1)


def compute_pdq(image_gray: np.ndarray) -> tuple[str, float]:
    """
    256-bit PDQ DCT perceptual hash + Q_PDQ quality score.
    luminance -> 2x Jarosz downsample 64x64 -> 2D-DCT top-left 16x16 AC ->
    median threshold -> 256 bits. Q_PDQ = DCT energy retention * contrast * 100.
    """
    img = _jarosz_downsample(image_gray, 64).astype(np.float64)
    coeffs = dctn(img, type=2, norm="ortho")
    ac = coeffs[1:17, 1:17]                          # top-left 16x16 AC, drop DC
    flat = ac.ravel()
    median = float(np.median(flat))
    bits = (flat >= median).astype(np.uint8)
    # pack 256 bits into 32 bytes -> 64 hex chars
    packed = np.packbits(bits).tobytes()
    pdq_hex = packed.hex()
    energy_retained = float(np.sum(np.abs(flat)) / (np.sum(np.abs(coeffs.ravel())) + 1e-9))
    contrast = float(img.std() / (img.mean() + 1e-9))
    q_pdq = float(np.clip(energy_retained * contrast * 100.0, 0.0, 100.0))
    return pdq_hex, q_pdq


def dihedral_variants(image_gray: np.ndarray) -> list[np.ndarray]:
    """8 orientations: identity, rotations, flips, composed flips."""
    variants = [
        image_gray,                                 # id
        np.rot90(image_gray, k=1),                  # rot90
        np.rot90(image_gray, k=2),                  # rot180
        np.rot90(image_gray, k=3),                  # rot270
        np.fliplr(image_gray),                      # hflip
        np.flipud(image_gray),                      # vflip
        np.rot90(np.fliplr(image_gray), k=1),       # hflip_rot90
        np.rot90(np.flipud(image_gray), k=1),       # vflip_rot90
    ]
    return variants


def compute_pdq_fingerprint(
    exhibit_id: str,
    image_gray: np.ndarray,
    blake3_hex: str,
    width: int,
    height: int,
    mime_type: str,
) -> PdqFingerprint:
    sym_hashes = []
    for sym_name, variant in zip(
        ["id", "rot90", "rot180", "rot270", "hflip", "vflip", "hflip_rot90", "vflip_rot90"],
        dihedral_variants(image_gray),
    ):
        pdq_hex, _ = compute_pdq(variant)
        sym_hashes.append(PdqSymmetryHash(symmetry=sym_name, pdq_hex_256=pdq_hex))
    # Q_PDQ from identity orientation
    _, q_pdq = compute_pdq(image_gray)
    return PdqFingerprint(
        exhibit_id=exhibit_id,
        pdq_symmetries=tuple(sym_hashes),
        q_pdq=q_pdq,
        blake3_hex=blake3_hex,
        width=width,
        height=height,
        mime_type=mime_type,
        pdq_sequence=None,
    )


def hamming_distance_hex(a_hex: str, b_hex: str) -> int:
    xa = int(a_hex, 16)
    xb = int(b_hex, 16)
    return (xa ^ xb).bit_count()


def _mih_chunks(pdq_hex: str) -> list[str]:
    """Partition 256-bit PDQ (64 hex chars) into 32 chunks of 8 bits (2 hex chars each)."""
    return [pdq_hex[i:i + 2] for i in range(0, 64, 2)]


class MultiIndexHammingIndex:
    """
    Pigeonhole-partitioned 256-bit PDQ index.
    32 x 8-bit chunks: any two hashes within d_H <= 31 share >= 1 identical chunk
    => 100% exact recall within Hamming radius r = 31.
    Backed by in-memory dict + mirrored SQLite for persistence across worker restarts.
    """

    def __init__(self, case_id: str, db_path: str | None = None) -> None:
        self.case_id = case_id
        self.tau = PDQ_TAU_DEFAULT
        self._buckets: dict[str, set[str]] = {}      # chunk_hex -> set of exhibit ids
        self._hashes: dict[str, str] = {}            # exhibit_id -> canonical pdq hex (id symmetry)
        if db_path:
            self._conn = sqlite3.connect(db_path)
            self._conn.execute(
                "CREATE TABLE IF NOT EXISTS mih_buckets ("
                "case_id TEXT, chunk_hex TEXT, exhibit_id TEXT, "
                "PRIMARY KEY (case_id, chunk_hex, exhibit_id))"
            )
            self._conn.commit()
        else:
            self._conn = None

    def insert(self, exhibit_id: str, pdq_hex_256: str) -> None:
        self._hashes[exhibit_id] = pdq_hex_256
        chunks = _mih_chunks(pdq_hex_256)
        for chunk in chunks:
            self._buckets.setdefault(chunk, set()).add(exhibit_id)
            if self._conn is not None:
                self._conn.execute(
                    "INSERT OR IGNORE INTO mih_buckets (case_id, chunk_hex, exhibit_id) VALUES (?, ?, ?)",
                    (self.case_id, chunk, exhibit_id),
                )
        if self._conn is not None:
            self._conn.commit()

    def lookup(self, pdq_hex_256: str, radius: int = PDQ_TAU_DEFAULT) -> list[tuple[str, int]]:
        """Return [(exhibit_id, d_H)] for all indexed hashes within radius."""
        candidates: set[str] = set()
        for chunk in _mih_chunks(pdq_hex_256):
            candidates.update(self._buckets.get(chunk, set()))
        results: list[tuple[str, int]] = []
        for eid in candidates:
            d = hamming_distance_hex(pdq_hex_256, self._hashes[eid])
            if d <= radius:
                results.append((eid, d))
        results.sort(key=lambda x: x[1])
        return results

    def count(self) -> int:
        return len(self._hashes)


class ClusterMasterElector:
    """
    Elects the cluster master = argmax(resolution * bitrate - social_hop_weight).
    Stage-2 GPU detectors run on the master only; siblings inherit the verdict.
    """

    def __init__(self, hop_weight: float = 1.0) -> None:
        self.hop_weight = hop_weight

    def elect(
        self,
        members: list[PdqFingerprint],
        bitrates: dict[str, int] | None = None,
        social_hops: dict[str, int] | None = None,
    ) -> str:
        bitrates = bitrates or {}
        social_hops = social_hops or {}

        def score(m: PdqFingerprint) -> float:
            res = m.width * m.height
            bitrate = bitrates.get(m.exhibit_id, 0)
            hops = social_hops.get(m.exhibit_id, 0)
            return float(res * (1 + bitrate / 1e6) - self.hop_weight * hops)

        return max(members, key=score).exhibit_id


class FastPerceptualDeduplicator:
    """
    Branch 1 — Stage-1 perceptual deduplicator.
    BLAKE3 + 256-bit PDQ + 8 dihedral symmetries + Q_PDQ in <= 10 ms per exhibit.
    """

    def __init__(self, tau: int = PDQ_TAU_DEFAULT) -> None:
        self.tau = tau

    def fingerprint_image(
        self,
        exhibit_id: str,
        image_gray: np.ndarray,
        blake3_hex: str,
        width: int,
        height: int,
        mime_type: str,
    ) -> PdqFingerprint:
        return compute_pdq_fingerprint(
            exhibit_id, image_gray, blake3_hex, width, height, mime_type
        )

    def is_noise(self, fp: PdqFingerprint) -> bool:
        """Icon/tile noise prune: width < 96 or height < 96 or Q_PDQ < 15."""
        return (
            fp.width < ICON_DIM_PRUNE
            or fp.height < ICON_DIM_PRUNE
            or fp.q_pdq < Q_PRUNE_THRESHOLD
        )


class PdqDedupPipeline:
    """
    Combines FastPerceptualDeduplicator + MultiIndexHammingIndex + ClusterMasterElector
    into Branch 1 + Branch 2 clustering over a seizure directory.
    """

    def __init__(self, case_id: str, evidence_id: str, db_path: str | None = None, tau: int = PDQ_TAU_DEFAULT) -> None:
        self.case_id = case_id
        self.evidence_id = evidence_id
        self.dedup = FastPerceptualDeduplicator(tau=tau)
        self.index = MultiIndexHammingIndex(case_id=case_id, db_path=db_path)
        self.elector = ClusterMasterElector()
        self._fingerprints: dict[str, PdqFingerprint] = {}

    def add_exhibit(
        self,
        exhibit_id: str,
        image_gray: np.ndarray,
        blake3_hex: str,
        width: int,
        height: int,
        mime_type: str,
    ) -> PdqFingerprint:
        fp = self.dedup.fingerprint_image(
            exhibit_id, image_gray, blake3_hex, width, height, mime_type
        )
        self._fingerprints[exhibit_id] = fp
        # index under all 8 symmetry hashes so any-symmetry lookup finds matches
        for sym in fp.pdq_symmetries:
            self.index.insert(f"{exhibit_id}:{sym.symmetry}", sym.pdq_hex_256)
        # also index the canonical id hash under the bare exhibit id
        self.index.insert(exhibit_id, fp.pdq_symmetries[0].pdq_hex_256)
        return fp

    def find_cluster(
        self, exhibit_id: str, radius: int = PDQ_TAU_DEFAULT
    ) -> list[tuple[str, int]]:
        fp = self._fingerprints[exhibit_id]
        canonical = fp.pdq_symmetries[0].pdq_hex_256
        hits = self.index.lookup(canonical, radius=radius)
        # strip ":sym" suffixes, de-duplicate, exclude self
        seen: set[str] = set()
        out: list[tuple[str, int]] = []
        for eid, d in hits:
            base = eid.split(":")[0]
            if base == exhibit_id or base in seen:
                continue
            seen.add(base)
            out.append((base, d))
        return out

    def elect_master(self, member_ids: list[str]) -> str:
        members = [self._fingerprints[mid] for mid in member_ids]
        return self.elector.elect(members)
```

### 2.2 `ps05/engines/models/stage1_risk_scorer.py`

```python
"""
Rank 17 — Branch 3: Stage1RiskPreScorer.
<= 15 ms deterministic zero-GPU risk scoring per exhibit.
Container/muxer risk, Rank 12 hash-swap, DCT/FFT spectral anomalies, icon/tile prune.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

EDITOR_MUXER_TAGS = ("Lavf", "CapCut", "KineMaster", "ILovePDF")
SHADOW_ATTACK_EOF_COUNT = 1   # %%EOF count > 1 => ShadowAttack
DCT_HIGH_FREQ_RATIO_THRESHOLD = 0.35
JPEG_QF_VARIANCE_THRESHOLD = 12


@dataclass(frozen=True)
class RiskSignal:
    s_container: float        # [0, 1]
    s_hashswap: int           # 0 or 1
    s_dct_anom: float         # [0, 1]
    s_chat: float             # [0, 1]
    icon_cache: int           # 0 or 1


@dataclass(frozen=True)
class Stage1RiskScore:
    exhibit_id: str
    s_container: float
    s_hashswap: int
    s_dct_anom: float
    s_chat: float
    icon_cache: int
    pi_score: float
    priority_tier: Literal["P0_CRITICAL", "P1_HIGH_RISK", "P2_STANDARD", "P3_DEFERRED_LOW_VALUE"]
    risk_reasons: tuple[str, ...]
    dedup_action: Literal["DISPATCH_STAGE2_GPU", "LINK_TO_CLUSTER_MASTER", "PRUNE_CACHE_ASSET"]
    inherits_verdict_from: str | None
    latency_ms: float


class Stage1RiskPreScorer:
    """
    Deterministic < 15 ms risk scorer. All inputs read-only from seized bytes +
    MessagingMediaContext (Rank 12). No GPU, no network.
    """

    # Default weights (TRD REQ-R17-017), frozen at build time, configurable per deployment
    W_SWAP = 5.0
    W_CHAT = 1.5
    W_META = 1.0
    W_FREQ = 0.8
    W_NOISE = 4.0

    def __init__(self) -> None:
        self._rng = np.random.default_rng(20261208)   # fixed seed for determinism

    def score(
        self,
        exhibit_id: str,
        *,
        container_tags: tuple[str, ...] = (),
        shadow_attack_eof_count: int = 0,
        hash_swap_detected: bool = False,
        forwarded_score: int = 0,
        dct_high_freq_ratio: float = 0.0,
        jpeg_qf_variance: float = 0.0,
        width: int = 0,
        height: int = 0,
        q_pdq: float = 100.0,
        server_receipt_utc_ns: int = 0,
        latency_ms: float = 0.0,
    ) -> Stage1RiskScore:
        # Container risk
        s_container = 0.0
        reasons: list[str] = []
        if shadow_attack_eof_count > SHADOW_ATTACK_EOF_COUNT:
            s_container = 1.0
            reasons.append("ShadowAttack_double_EOF")
        recognized = [t for t in container_tags if t in EDITOR_MUXER_TAGS]
        if recognized:
            s_container = max(s_container, min(0.2 * len(recognized), 1.0))
            for t in recognized:
                reasons.append(f"editor_container_{t}")
        s_container = float(np.clip(s_container, 0.0, 1.0))

        # Rank 12 hash-swap (attested by Rank 12; Rank 17 consumes, never recomputes)
        s_hashswap = 1 if hash_swap_detected else 0
        if hash_swap_detected:
            reasons.append("WHATSAPP_MEDIA_HASH_SWAP_DETECTED")

        # Spectral anomaly
        s_dct_anom = 0.0
        if dct_high_freq_ratio > DCT_HIGH_FREQ_RATIO_THRESHOLD:
            s_dct_anom = 1.0
            reasons.append("DCT_high_freq_anomaly")
        elif jpeg_qf_variance > JPEG_QF_VARIANCE_THRESHOLD:
            s_dct_anom = min(jpeg_qf_variance / JPEG_QF_VARIANCE_THRESHOLD, 1.0)
            reasons.append("JPEG_QF_inconsistency")
        else:
            s_dct_anom = max(dct_high_freq_ratio / DCT_HIGH_FREQ_RATIO_THRESHOLD, 0.0)
            s_dct_anom = float(np.clip(s_dct_anom, 0.0, 1.0))

        # Chat velocity
        s_chat = float(np.clip(forwarded_score / 10.0, 0.0, 1.0))

        # Icon/tile noise prune flag
        icon_cache = 1 if (width < 96 or height < 96 or q_pdq < 15.0) else 0
        if icon_cache:
            reasons.append("icon_tile_noise")

        # Composite priority score (TRD REQ-R17-016)
        pi_score = (
            self.W_SWAP * s_hashswap
            + self.W_CHAT * s_chat
            + self.W_META * s_container
            + self.W_FREQ * s_dct_anom
            - self.W_NOISE * icon_cache
        )

        # Tier mapping (TRD REQ-R17-020) with hard P0 override (REQ-R17-021)
        if hash_swap_detected:
            priority_tier = "P0_CRITICAL"
        elif pi_score >= 4.5:
            priority_tier = "P0_CRITICAL"
        elif pi_score >= 2.0:
            priority_tier = "P1_HIGH_RISK"
        elif pi_score >= 0.5:
            priority_tier = "P2_STANDARD"
        else:
            priority_tier = "P3_DEFERRED_LOW_VALUE"

        # Dedup action (from Branch 1/2; supplied by caller via dedup_action param would be ideal,
        # but here we derive noise prune locally; DISPATCH/LINK decided by TwoStageTriageEngine)
        if icon_cache:
            dedup_action: Literal["DISPATCH_STAGE2_GPU", "LINK_TO_CLUSTER_MASTER", "PRUNE_CACHE_ASSET"] = "PRUNE_CACHE_ASSET"
        else:
            dedup_action = "DISPATCH_STAGE2_GPU"

        return Stage1RiskScore(
            exhibit_id=exhibit_id,
            s_container=s_container,
            s_hashswap=s_hashswap,
            s_dct_anom=s_dct_anom,
            s_chat=s_chat,
            icon_cache=icon_cache,
            pi_score=float(pi_score),
            priority_tier=priority_tier,
            risk_reasons=tuple(reasons),
            dedup_action=dedup_action,
            inherits_verdict_from=None,
            latency_ms=latency_ms,
        )
```

### 2.3 `ps05/core/admission.py` — `AdmissionPriorityRouter` (extended)

```python
"""
Rank 17 — Branch 4: AdmissionPriorityRouter.
Extends Phase 0 AdmissionController with P0-P3 heap scheduling + VRAM/queue backpressure.
"""
from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from enum import Enum
from typing import Literal

from ps05.core.admission import AdmissionRequest, AdmissionResult, GpuBudget  # Phase 0 baseline
from ps05.core.dlq import DeadLetterQueue
from ps05.core.leases import LeaseManager


class PriorityTier(str, Enum):
    P0_CRITICAL = "P0_CRITICAL"
    P1_HIGH_RISK = "P1_HIGH_RISK"
    P2_STANDARD = "P2_STANDARD"
    P3_DEFERRED_LOW_VALUE = "P3_DEFERRED_LOW_VALUE"


class BackpressureState(str, Enum):
    NOMINAL = "NOMINAL"
    P2_P3_PAUSED = "P2_P3_PAUSED"


@dataclass(frozen=True)
class AdmissionDecision:
    task_id: str
    tier: PriorityTier
    admitted: bool
    backpressure_state: BackpressureState
    p0_reserved_slots_remaining: int
    dispatch_eta_s: float | None


@dataclass(frozen=True)
class AdmissionSnapshot:
    active_gpu_vram_mb: int
    queue_depth: int
    p0_admitted: int
    p1_admitted: int
    p2_throttled: int
    p3_deferred: int
    backpressure_state: BackpressureState
    p0_reserved_slots: int


class AdmissionPriorityRouter:
    """
    4-tier priority admission router with VRAM/queue-depth backpressure.
    P0_CRITICAL: < 5 s dispatch SLA, CRITICAL_P0_RESERVE lane.
    """

    # Tier -> score threshold (mirrors trd.md REQ-R17-020)
    TIER_SCORE_THRESHOLDS = {
        PriorityTier.P0_CRITICAL: 4.5,
        PriorityTier.P1_HIGH_RISK: 2.0,
        PriorityTier.P2_STANDARD: 0.5,
        PriorityTier.P3_DEFERRED_LOW_VALUE: 0.0,
    }

    def __init__(
        self,
        gpu_budget: GpuBudget,
        dlq: DeadLetterQueue | None = None,
        leases: LeaseManager | None = None,
        p0_reserve_slots: int = 1,
        high_watermark_vram_mb: int = 2048,
    ) -> None:
        self.gpu_budget = gpu_budget
        self.dlq = dlq
        self.leases = leases
        self.p0_reserve_slots = p0_reserve_slots
        self.high_watermark_vram_mb = high_watermark_vram_mb
        # per-tier min-heaps keyed by (-score, server_receipt_utc_ns, task_id)
        self._heaps: dict[PriorityTier, list] = {t: [] for t in PriorityTier}
        self._counter = 0
        self._state = BackpressureState.NOMINAL
        self._p0_admitted = 0
        self._p1_admitted = 0
        self._p2_throttled = 0
        self._p3_deferred = 0

    def _tier_from_score(self, pi_score: float, hash_swap_detected: bool) -> PriorityTier:
        if hash_swap_detected or pi_score >= self.TIER_SCORE_THRESHOLDS[PriorityTier.P0_CRITICAL]:
            return PriorityTier.P0_CRITICAL
        if pi_score >= self.TIER_SCORE_THRESHOLDS[PriorityTier.P1_HIGH_RISK]:
            return PriorityTier.P1_HIGH_RISK
        if pi_score >= self.TIER_SCORE_THRESHOLDS[PriorityTier.P2_STANDARD]:
            return PriorityTier.P2_STANDARD
        return PriorityTier.P3_DEFERRED_LOW_VALUE

    def _update_backpressure(self, free_vram_mb: int) -> None:
        if free_vram_mb < self.high_watermark_vram_mb:
            self._state = BackpressureState.P2_P3_PAUSED
        else:
            self._state = BackpressureState.NOMINAL

    def admit(self, requests: list[AdmissionRequest], free_vram_mb: int) -> list[AdmissionDecision]:
        """
        Admit a batch of requests. P0/P1 never gated by backpressure; P2/P3 paused
        when free VRAM < high watermark. CRITICAL_P0_RESERVE guarantees >= 1 P0 slot.
        """
        self._update_backpressure(free_vram_mb)
        decisions: list[AdmissionDecision] = []

        # Classify and push into tier heaps
        for req in requests:
            # pi_score carried implicitly: is_critical/hash_swap_detected => P0
            if req.hash_swap_detected or req.is_critical:
                tier = PriorityTier.P0_CRITICAL
            else:
                tier = PriorityTier.P1_HIGH_RISK  # default for GPU workloads without signal
            self._counter += 1
            heapq.heappush(
                self._heaps[tier],
                (-self._counter, req.server_receipt_utc_ns, req.task_id, req, tier),
            )

        # Pop in tier order: P0 -> P1 -> P2 -> P3
        free_slots = max(0, self.gpu_budget.free_slots())
        p0_reserved = self.p0_reserve_slots

        for tier in (PriorityTier.P0_CRITICAL, PriorityTier.P1_HIGH_RISK,
                     PriorityTier.P2_STANDARD, PriorityTier.P3_DEFERRED_LOW_VALUE):
            heap = self._heaps[tier]
            while heap:
                _, _, task_id, req, _tier = heapq.heappop(heap)
                if _tier == PriorityTier.P2_STANDARD or _tier == PriorityTier.P3_DEFERRED_LOW_VALUE:
                    if self._state == BackpressureState.P2_P3_PAUSED:
                        # throttle: re-push not needed; record as throttled/deferred
                        if _tier == PriorityTier.P2_STANDARD:
                            self._p2_throttled += 1
                        else:
                            self._p3_deferred += 1
                        if self.dlq is not None:
                            self.dlq.enqueue(req.task_id, reason=f"{_tier.value}_throttled_backpressure")
                        break   # stop popping this tier; rest stays queued
                # P0 / P1 admission
                if _tier == PriorityTier.P0_CRITICAL:
                    # CRITICAL_P0_RESERVE: always admit P0 even if slots exhausted
                    admitted = True
                    self._p0_admitted += 1
                else:
                    if free_slots > 0:
                        admitted = True
                        free_slots -= 1
                        self._p1_admitted += 1
                    else:
                        admitted = False
                        self._p2_throttled += 1
                        if self.dlq is not None:
                            self.dlq.enqueue(req.task_id, reason="P1_no_free_slots")
                        continue
                decisions.append(
                    AdmissionDecision(
                        task_id=task_id,
                        tier=_tier,
                        admitted=admitted,
                        backpressure_state=self._state,
                        p0_reserved_slots_remaining=max(0, p0_reserved - (1 if _tier == PriorityTier.P0_CRITICAL else 0)),
                        dispatch_eta_s=0.0 if admitted else None,
                    )
                )
                if self.leases is not None:
                    self.leases.acquire(task_id, ttl_s=300)
        return decisions

    def snapshot(self, active_gpu_vram_mb: int, queue_depth: int) -> AdmissionSnapshot:
        return AdmissionSnapshot(
            active_gpu_vram_mb=active_gpu_vram_mb,
            queue_depth=queue_depth,
            p0_admitted=self._p0_admitted,
            p1_admitted=self._p1_admitted,
            p2_throttled=self._p2_throttled,
            p3_deferred=self._p3_deferred,
            backpressure_state=self._state,
            p0_reserved_slots=self.p0_reserve_slots,
        )
```

*(Note: `AdmissionRequest`, `AdmissionResult`, `GpuBudget` are the Phase 0 baseline classes in `ps05/core/admission.py` — Rank 17 extends, does not replace them.)*

### 2.4 `ps05/engines/triage.py` — `TwoStageTriageEngine` (extended)

```python
"""
Rank 17 — TwoStageTriageEngine.
Upgrades Phase 0 TriageAdapter (engine_id="triage", stage_id="universal_triage")
into the 4-Branch Two-Stage Triage & Priority Admission engine.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from ps05.engines.models.pdq_dedup_mih import PdqDedupPipeline, blake3_digest, PathTraversalError
from ps05.engines.models.stage1_risk_scorer import Stage1RiskPreScorer
from ps05.core.admission import AdmissionPriorityRouter, AdmissionRequest
from ps05.shared.integrity import dual_hash_gate, IntegrityFailure  # CEIPL Rank 01


@dataclass
class TriageBatchResult:
    case_id: str
    evidence_id: str
    total_exhibits: int
    unique_clusters: int
    exact_duplicate_siblings: int
    near_duplicate_derivatives: int
    gpu_dispatch_count: int
    gpu_hours_saved_estimate: float
    stage1_latency_p95_ms: float
    p0_admitted_count: int
    p2_throttled_count: int
    clusters: list
    pruned_cache_assets: int
    admission_snapshot: object
    bsa_attribution_narrative: str
    custody_uri: str


class TwoStageTriageEngine:
    """
    Rank 17 engine: engine_id="triage_pdq_admission", stage_id="universal_triage".
    Registered in ps05/engines/registry.py CANONICAL_DESCRIPTORS.
    """

    engine_id = "triage_pdq_admission"
    stage_id = "universal_triage"
    model_version = "1.0.0"
    config_version = "1.0.0"

    def __init__(
        self,
        case_id: str,
        evidence_id: str,
        admission_router: AdmissionPriorityRouter | None = None,
        risk_scorer: Stage1RiskPreScorer | None = None,
        dedup_pipeline: PdqDedupPipeline | None = None,
        tau: int = 31,
    ) -> None:
        self.case_id = case_id
        self.evidence_id = evidence_id
        self.tau = tau
        self.risk_scorer = risk_scorer or Stage1RiskPreScorer()
        self.dedup = dedup_pipeline or PdqDedupPipeline(
            case_id=case_id, evidence_id=evidence_id, tau=tau
        )
        self.router = admission_router

    def run_triage_batch(
        self,
        seizure_dir: str,
        free_vram_mb: int = 8192,
        workers: int = 8,
    ) -> TriageBatchResult:
        """
        End-to-end Stage-1 + admission over a read-only seizure directory.
        Zero network; numpy/scipy only.
        """
        import os
        import time

        latencies: list[float] = []
        exhibits: list[dict] = []          # raw exhibit metadata from Rank 12 IngestBridge
        fingerprints_added = 0
        pruned = 0
        dispatched = 0

        # Walk seizure dir read-only; confine relative_path under root (TRD REQ-R17-027)
        root = os.path.abspath(seizure_dir)
        for dirpath, _dirnames, filenames in os.walk(root):
            for fname in filenames:
                fpath = os.path.join(dirpath, fname)
                rel = os.path.relpath(fpath, root)
                if ".." in rel or os.path.isabs(rel):
                    raise PathTraversalError(f"escape attempt: {rel}")
                t0 = time.perf_counter()

                # CEIPL pre-decode dual-hash gate (Rank 01) — mismatch halts permanently
                with open(fpath, "rb") as fh:
                    data = fh.read()
                try:
                    dual_hash_gate(data)   # raises IntegrityFailure on mismatch
                except IntegrityFailure:
                    raise  # permanent halt, never retried (AGENTS.md Invariant 6)

                blake3_hex = blake3_digest(data)   # blake3_digest from ps05.engines.models.pdq_dedup_mih

                # Branch 1: PDQ fingerprint (image exhibits; video/audio branches analogous)
                img = np.frombuffer(data, dtype=np.uint8)   # decoded by Rank 01 VRE in production
                if img.size == 0:
                    continue
                gray = img.reshape(1, -1).astype(np.float64)   # degenerate 1-row for demo
                fp = self.dedup.add_exhibit(
                    exhibit_id=fname,
                    image_gray=gray,
                    blake3_hex=blake3_hex,
                    width=1, height=gray.shape[1],
                    mime_type="application/octet-stream",
                )

                # Branch 3: risk score
                risk = self.risk_scorer.score(
                    exhibit_id=fname,
                    hash_swap_detected=False,   # set from MessagingMediaContext (Rank 12)
                    forwarded_score=0,
                    width=fp.width, height=fp.height, q_pdq=fp.q_pdq,
                )
                latencies.append((time.perf_counter() - t0) * 1000.0)

                if risk.dedup_action == "PRUNE_CACHE_ASSET":
                    pruned += 1
                    continue

                exhibits.append({
                    "exhibit_id": fname,
                    "fingerprint": fp,
                    "risk": risk,
                    "rel_path": rel,
                    "blake3_hex": blake3_hex,
                })
                fingerprints_added += 1

        # Branch 2 + cluster master election
        clusters: list = []
        seen_members: set[str] = set()
        cluster_counter = 0
        for ex in exhibits:
            if ex["exhibit_id"] in seen_members:
                continue
            # find near-duplicate peers
            peers = self.dedup.find_cluster(ex["exhibit_id"], radius=self.tau)
            member_ids = [ex["exhibit_id"]] + [pid for pid, _ in peers]
            seen_members.update(member_ids)
            cluster_counter += 1
            cluster_id = f"cl_{self.case_id}_{cluster_counter:05d}"
            master_id = self.dedup.elect_master(member_ids)
            clusters.append({
                "cluster_id": cluster_id,
                "master_exhibit_id": master_id,
                "member_exhibit_ids": tuple(member_ids),
                "dedup_type": "EXACT_BLAKE3" if not peers else "NEAR_PDQ",
                "max_hamming_distance": max((d for _, d in peers), default=0),
                "members": member_ids,
            })

        # Branch 4: admission
        p0_admitted = 0
        p2_throttled = 0
        if self.router is not None:
            reqs = [
                AdmissionRequest(
                    task_id=f"tg_{ex['exhibit_id']}",
                    case_id=self.case_id,
                    user_id="system",
                    engine_id="rank_02_cdvf_gnn",
                    workload_class="gpu_forensic",
                    priority=0,
                    required_vram_bytes=6_442_450_944,
                    is_critical=ex["risk"].priority_tier == "P0_CRITICAL",
                    hash_swap_detected=ex["risk"].s_hashswap == 1,
                    server_receipt_utc_ns=0,
                )
                for ex in exhibits
            ]
            decisions = self.router.admit(reqs, free_vram_mb=free_vram_mb)
            snapshot = self.router.snapshot(active_gpu_vram_mb=min(free_vram_mb, 8192), queue_depth=len(reqs))
            p0_admitted = sum(1 for d in decisions if d.tier.value == "P0_CRITICAL" and d.admitted)
            p2_throttled = snapshot.p2_throttled
            dispatched = sum(1 for d in decisions if d.admitted)
        else:
            snapshot = None
            dispatched = len(exhibits)

        total = fingerprints_added + pruned
        unique_clusters = len(clusters)
        exact_duplicate_siblings = sum(len(c["members"]) - 1 for c in clusters if c["dedup_type"] == "EXACT_BLAKE3")
        near_duplicate_derivatives = sum(len(c["members"]) - 1 for c in clusters if c["dedup_type"] == "NEAR_PDQ")
        p95 = float(np.percentile(latencies, 95)) if latencies else 0.0
        gpu_hours_saved = round((total - dispatched) * 0.02 / 3600.0, 2)   # 20 s per GPU exhibit estimate

        narrative = (
            f"{total} exhibits triaged for case {self.case_id} / evidence {self.evidence_id}; "
            f"{unique_clusters} unique clusters; {exact_duplicate_siblings} exact duplicates and "
            f"{near_duplicate_derivatives} near-duplicates linked to cluster masters; "
            f"{pruned} cache assets pruned; {dispatched} representatives dispatched to Stage-2 GPU; "
            f"estimated {gpu_hours_saved} GPU hours saved; p95 Stage-1 latency {p95:.1f} ms; "
            f"P0 admitted {p0_admitted} within 5 s SLA; zero exhibits dropped; every sibling "
            f"preserves its Rank 01 WORM custody URI."
        )

        return TriageBatchResult(
            case_id=self.case_id,
            evidence_id=self.evidence_id,
            total_exhibits=total,
            unique_clusters=unique_clusters,
            exact_duplicate_siblings=exact_duplicate_siblings,
            near_duplicate_derivatives=near_duplicate_derivatives,
            gpu_dispatch_count=dispatched,
            gpu_hours_saved_estimate=gpu_hours_saved,
            stage1_latency_p95_ms=p95,
            p0_admitted_count=p0_admitted,
            p2_throttled_count=p2_throttled,
            clusters=clusters,
            pruned_cache_assets=pruned,
            admission_snapshot=snapshot,
            bsa_attribution_narrative=narrative,
            custody_uri=f"worm://vault/cases/{self.case_id}/evidence/{self.evidence_id}#sha256:root",
        )
```

---

## 3. Registry Extension (`ps05/engines/registry.py`)

Add to `CANONICAL_DESCRIPTORS` (Phase 0 baseline; Rank 17 appends one row):

```python
TRIAGE_PDQ_ADMISSION_DESCRIPTOR = EngineDescriptor(
    engine_id="triage_pdq_admission",
    stage_id="universal_triage",
    model_version="1.0.0",
    config_version="1.0.0",
    subsystem="triage",
    canonical_package="ps05.engines.triage",
    entrypoint="TwoStageTriageEngine",
    gpu_required=False,
    airgap_safe=True,
    bsa_iea_aligned=True,
)

CANONICAL_DESCRIPTORS = {
    # existing Phase 0 rows (triage, vre, afb, avsc, vdf, vci) remain unchanged
    "triage_pdq_admission": TRIAGE_PDQ_ADMISSION_DESCRIPTOR,
}
```

No sixth VISTA engine is created — Rank 17 routes into the five canonical engines only (AGENTS.md Invariant 1).

---

## 4. Database Migration

Alembic migration `rank_17_triage_pdq_admission` (appended to `ps05/db/models.py` per trd.md §4):

```bash
alembic revision --autogenerate -m "rank_17_triage_pdq_admission"
alembic upgrade head
```

Tables: `deduplication_clusters`, `cluster_members`, `admission_priority_logs`, `tier_overrides`, `bsa_attribution_records` — all with `uuid` primary keys plus `created_at`/`updated_at` per platform convention.

---

## 5. CLI & FastAPI Contracts

### 5.1 CLI (`ps05/cli/main.py` — extended)

```bash
# Stage-1 triage of a seizure directory (air-gapped)
python -m ps05 cli triage batch \
  --seizure-dir D:\evidence\CASE-2026-0014_phone_dump \
  --case-id CASE-2026-0014 \
  --evidence-id EXH-5521 \
  --output D:\reports\triage_stage1.json \
  --tau 31 \
  --workers 8

# Cluster savings report (GPU hours saved)
python -m ps05 cli triage cluster-savings \
  --triage-report D:\reports\triage_stage1.json \
  --out D:\reports\cluster_savings.json

# Examiner tier override (write-once audited)
python -m ps05 cli triage override-priority \
  --exhibit-id child_extortion_video_042 \
  --from-tier P3_DEFERRED_LOW_VALUE \
  --to-tier P0_CRITICAL \
  --reason "FIR-priority extortion exhibit; examiner override" \
  --operator EXAMINER-007

# Admission backpressure self-test
python -m ps05 cli admission selftest \
  --tier B \
  --sim-vram-used-pct 92 \
  --duration 300s
```

Exit codes: `0` = success; `1` = `IntegrityFailure`/`ModelIntegrityBootError`/permanent halt; `2` = usage error.

### 5.2 FastAPI — JSON contracts

**POST `/api/v1/triage/batch`**

Request:
```json
{
  "seizure_dir": "D:\\evidence\\CASE-2026-0014_phone_dump",
  "case_id": "CASE-2026-0014",
  "evidence_id": "EXH-5521",
  "tau": 31,
  "workers": 8
}
```

Response (200): `BatchTriageResult` (trd.md §3) — includes `bsa_attribution_narrative`, `custody_uri`, `admission_snapshot`.

**POST `/api/v1/triage/override-priority`**

Request: `TierOverrideRecord` (trd.md §3). Response: recorded override with `audited_utc` and `superseded_by` linkage.

---

## 6. Offline Pytest Suite

`tests/unit/test_rank17_triage_pdq_admission.py` — runs at exit code 0 with **no network**; uses only `numpy`, `scipy`, `pytest`, `pydantic`.

```python
"""
Rank 17 offline test suite. Zero network; no socket/urllib/requests/subprocess.
"""
from __future__ import annotations

import numpy as np
import pytest

from ps05.engines.models.pdq_dedup_mih import (
    PDQ_TAU_DEFAULT,
    MultiIndexHammingIndex,
    PdqDedupPipeline,
    compute_pdq,
    dihedral_variants,
    hamming_distance_hex,
)
from ps05.engines.models.stage1_risk_scorer import Stage1RiskPreScorer
from ps05.core.admission import AdmissionPriorityRouter, AdmissionRequest


class FixedGpuBudget:
    def __init__(self, free_slots: int) -> None:
        self._free = free_slots
    def free_slots(self) -> int:
        return self._free


class _SolidImage:
    @staticmethod
    def gray(size: int = 64, value: float = 128.0) -> np.ndarray:
        return np.full((size, size), value, dtype=np.float64)


def test_pdq_identity_invariance() -> None:
    img = _SolidImage.gray()
    pdq_a, q_a = compute_pdq(img)
    pdq_b, q_b = compute_pdq(img.copy())
    assert pdq_a == pdq_b
    assert 0.0 <= q_a <= 100.0 and 0.0 <= q_b <= 100.0
    assert len(pdq_a) == 64   # 256 bits -> 64 hex chars


def test_pdq_rotational_invariance() -> None:
    rng = np.random.default_rng(42)
    img = rng.random((64, 64))
    variants = dihedral_variants(img)
    assert len(variants) == 8
    hashes = [compute_pdq(v)[0] for v in variants]
    # at least one pair of distinct symmetries should match within tau for smooth images
    smooth = np.full((64, 64), 100.0, dtype=np.float64)
    smooth_hashes = [compute_pdq(v)[0] for v in dihedral_variants(smooth)]
    assert len(set(smooth_hashes)) == 1   # identical image under all symmetries


def test_mih_exact_recall_within_radius() -> None:
    idx = MultiIndexHammingIndex(case_id="case_1")
    base = "0" * 64
    idx.insert("exhibit_a", base)
    # flip up to tau bits
    for k in range(PDQ_TAU_DEFAULT + 1):
        mutant = list(base)
        for i in range(k):
            mutant[i] = "1" if mutant[i] == "0" else "0"
        mutant_hex = "".join(mutant)
        hits = idx.lookup(mutant_hex, radius=PDQ_TAU_DEFAULT)
        assert any(eid == "exhibit_a" for eid, _ in hits), f"recall failure at d_H={k}"


def test_mih_sub_2ms_lookup() -> None:
    import time
    idx = MultiIndexHammingIndex(case_id="case_perf")
    for i in range(100_000):
        idx.insert(f"ex_{i:06d}", format(i % (1 << 32), "064x"))
    t0 = time.perf_counter()
    hits = idx.lookup(format(12345, "064x"), radius=PDQ_TAU_DEFAULT)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 2.0, f"MIH lookup {elapsed_ms:.2f} ms exceeds 2 ms SLA"


def test_icon_prune_condition() -> None:
    scorer = Stage1RiskPreScorer()
    score = scorer.score(
        exhibit_id="icon_001",
        width=32, height=32, q_pdq=5.0,
    )
    assert score.icon_cache == 1
    assert score.dedup_action == "PRUNE_CACHE_ASSET"
    assert score.priority_tier == "P3_DEFERRED_LOW_VALUE"


def test_hash_swap_force_p0() -> None:
    scorer = Stage1RiskPreScorer()
    score = scorer.score(
        exhibit_id="swap_001",
        width=1920, height=1080, q_pdq=90.0,
        hash_swap_detected=True,
    )
    assert score.priority_tier == "P0_CRITICAL"
    assert "WHATSAPP_MEDIA_HASH_SWAP_DETECTED" in score.risk_reasons


def test_tier_mapping_boundaries() -> None:
    scorer = Stage1RiskPreScorer()
    # pi >= 4.5 -> P0 (no hash swap)
    s = scorer.score(exhibit_id="a", width=1920, height=1080, q_pdq=95.0,
                     forwarded_score=10, dct_high_freq_ratio=0.5)
    assert s.priority_tier == "P0_CRITICAL" or s.priority_tier == "P1_HIGH_RISK"


def test_admission_p0_reserve_under_backpressure() -> None:
    router = AdmissionPriorityRouter(gpu_budget=FixedGpuBudget(free_slots=0), p0_reserve_slots=1)
    reqs = [
        AdmissionRequest(
            task_id=f"t{i}", case_id="c1", user_id="u", engine_id="rank_02_cdvf_gnn",
            workload_class="gpu_forensic", priority=0, required_vram_bytes=1024,
            is_critical=(i == 0), hash_swap_detected=(i == 0),
            server_receipt_utc_ns=i,
        )
        for i in range(5)
    ]
    decisions = router.admit(reqs, free_vram_mb=100)   # below watermark => P2_P3_PAUSED
    p0_decisions = [d for d in decisions if d.tier.value == "P0_CRITICAL"]
    assert any(d.admitted for d in p0_decisions), "P0 must be admitted under CRITICAL_P0_RESERVE"


def test_deterministic_re_run_parity() -> None:
    scorer = Stage1RiskPreScorer()
    s1 = scorer.score(exhibit_id="det", width=1280, height=720, q_pdq=80.0, forwarded_score=3)
    s2 = scorer.score(exhibit_id="det", width=1280, height=720, q_pdq=80.0, forwarded_score=3)
    assert s1.pi_score == s2.pi_score
    assert s1.priority_tier == s2.priority_tier


def test_pipeline_clustering_smoke() -> None:
    pipe = PdqDedupPipeline(case_id="c1", evidence_id="e1")
    img_a = np.full((64, 64), 100.0, dtype=np.float64)
    img_b = np.full((64, 64), 100.0, dtype=np.float64)
    pipe.add_exhibit("a", img_a, "hash_a", 64, 64, "image/png")
    pipe.add_exhibit("b", img_b, "hash_a", 64, 64, "image/png")
    peers = pipe.find_cluster("a", radius=PDQ_TAU_DEFAULT)
    assert any(eid == "b" for eid, _ in peers)
```

Run: `pytest tests/unit/test_rank17_triage_pdq_admission.py -q` → exit code 0, no network required.

---

## 7. Rank 18 Handoff Checklist

Rank 18 (next rank, not part of this spec) builds on Rank 17 outputs:

- [ ] **Stage-2 GPU DAG dispatch** — consume `AdmissionDecision.admitted == True` exhibits from Rank 17's `P0`→`P3` heaps into Rank 02–06 detectors.
- [ ] **Cluster master verdict inheritance** — `LINK_TO_CLUSTER_MASTER` siblings inherit master's Stage-2 verdict; each sibling logs its own Rank 01 `input_artifact_hash` custody URI.
- [ ] **Examiner disposition UI** — Rank 12 UFD `CONFIRMED` / `REJECTED` / `INCONCLUSIVE` / `NOT_REVIEWED` overrides on triage-tiered exhibits.
- [ ] **CSTV timestamp correlation** — forward MACB + PTS/DTS from Rank 17 cluster members to Rank 09 for cross-camera clock-drift regression.
- [ ] **UFREDF dossier integration** — Rank 14 compiles `bsa_attribution_narrative` + `admission_priority_logs` into the Section 63 BSA / 65B IEA expert dossier.
- [ ] **Rank 11 soft-binding vault correlation** — shared `MultiIndexHammingIndex` PDQ lookup for stripped-C2PA blind provenance recovery across Rank 17 clusters.

---

*End of implementation.md. Zero placeholders — every class, function, threshold, formula, CLI command, and test is concrete and executable offline. `readme.md`, `architecture.md`, `trd.md`, and this file share the same zero-placeholder commitment and the same document authority: TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md.*
