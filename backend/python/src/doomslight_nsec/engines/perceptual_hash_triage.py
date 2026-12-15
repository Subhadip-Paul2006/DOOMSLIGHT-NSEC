"""Rank 17. Bounded, exact-first synthetic image candidate discovery."""

from __future__ import annotations

from hashlib import sha3_512, sha256
from time import monotonic

from ..forensic_contracts import (
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    RankId,
    ResultEnvelope,
)
from ..image_raster import PamDecoder, PamRejection
from ..runtime_settings import Settings
from ..temporal_handoff import IngestionClock, TemporalEvidenceReader
from ._triage.contracts import (
    MAX_EXHIBITS,
    PAM,
    Edge,
    Group,
    Identity,
    Image,
    Member,
    TriageReport,
    connected,
)
from ._triage.fingerprint import fingerprint
from ._triage.matching import MultiIndex, SearchIncomplete

__all__ = ["PerceptualHashTriage", "TriageReport"]
_TIMEOUT = 10


class _Unverified(Exception):
    """No downstream work on a rejected custody read or identity mismatch."""


def _verified(
    reader: TemporalEvidenceReader, ev: EvidenceDescriptor, case_id: str
) -> tuple[bytes, Member]:
    if ev.case_id != case_id or ev.storage_uri != "urn:sha256:" + ev.sha256:
        raise _Unverified
    try:
        source, link = reader.read_with_ingestion(ev)
        event = IngestionClock.model_validate(link)
    except Exception as error:
        raise _Unverified from error
    if (
        (event.case_id, event.evidence_id, event.sha256)
        != (case_id, ev.evidence_id, ev.sha256)
        or type(source) is not bytes
        or len(source) != ev.byte_size
        or sha256(source).hexdigest() != ev.sha256
        or sha3_512(source).hexdigest() != ev.sha3_512
    ):
        raise _Unverified
    return source, Member(
        evidence=ev,
        event_id=event.event_id,
        media_status="PAM_DECLARED" if ev.media_type == PAM else "UNSUPPORTED_IMAGE",
    )


def _image(decode: PamDecoder, source: bytes | None) -> Image:
    if source is None:
        return Image(status="UNSUPPORTED_IMAGE", reason="UNSUPPORTED_MEDIA_TYPE")
    try:
        raster = decode(source)
    except PamRejection as exc:
        return Image(status="UNSUPPORTED_IMAGE", reason=exc.reason)
    return fingerprint(raster)


def _search(
    groups: dict[Identity, list[Member]],
    snapshots: dict[Identity, bytes],
    decode: PamDecoder,
    deadline: float,
) -> TriageReport:
    index = MultiIndex()
    images = {}
    edges = []
    matched: set[str] = set()
    for key in sorted(groups):
        if monotonic() >= deadline:
            raise SearchIncomplete
        image = images[key] = _image(decode, snapshots.get(key))
        if image.fingerprint is None:
            continue
        variants = image.fingerprint.variants
        ids = [
            member.evidence.evidence_id
            for member in groups[key]
            if member.media_status == "PAM_DECLARED"
        ]
        # Complete queries for one content group before inserting any sibling.
        for name in ids:
            for edge in index.lookup(name, variants):
                edges.append(edge)
                matched.update((edge.left, edge.right))
        for name in ids:
            index.insert(name, variants)
    records = []
    for key, members in sorted(groups.items()):
        image = images[key]
        if any(m.evidence.evidence_id in matched for m in members):
            image = image.model_copy(update={"status": "NEAR_DUPLICATE_CANDIDATE"})
        records.append(
            Group(
                identity=key,
                kind="EXACT_CONTENT_DUPLICATE" if len(members) > 1 else "SINGLETON",
                members=tuple(members),
                image=image,
            )
        )
    pairs = tuple(sorted(edges, key=Edge.sort_key))
    return TriageReport(groups=tuple(records), edges=pairs, components=connected(pairs))


class PerceptualHashTriage:
    """One anchor and an immutable peer tuple per dispatch; no retained index."""

    descriptor = EngineDescriptor(
        rank_id=RankId.RANK_17,
        engine_id="triage",
        version="0.1.0",
        stage_id="perceptual_hash_triage",
        requires_gpu=False,
        supported_media_types=(PAM,),
        timeout_s=_TIMEOUT,
    )

    def __init__(
        self,
        reader: TemporalEvidenceReader,
        settings: Settings,
        decode: PamDecoder,
        *,
        peers: tuple[EvidenceDescriptor, ...] = (),
    ) -> None:
        self._reader = reader
        self._settings = Settings.model_validate(settings.model_dump())
        self._decode = decode
        if type(peers) is not tuple:
            raise TypeError("bounded descriptor tuple required")
        self._peers = peers

    def run(
        self, evidence: EvidenceDescriptor, ctx: ExecutionContext
    ) -> ResultEnvelope:
        deadline = monotonic() + _TIMEOUT
        desc = self.descriptor

        def result(
            status: ExecutionStatus,
            code: str | None = None,
            finding: FindingRecord | None = None,
        ) -> ResultEnvelope:
            return ResultEnvelope(
                rank_id=desc.rank_id,
                engine_id=desc.engine_id,
                engine_version=desc.version,
                evidence_id=evidence.evidence_id,
                input_sha256=evidence.sha256,
                run_id=ctx.run_id,
                config_digest=ctx.config_digest(),
                status=status,
                findings=(finding,) if finding else (),
                errors=(
                    ErrorDetail(
                        code=code, message="Batch stopped; no matches released."
                    ),
                )
                if code
                else (),
            )

        if (
            self._settings.env != "test"
            or ctx.offline_only is not True
            or ctx.device != "cpu"
            or self._settings.device != "cpu"
        ):
            return result(ExecutionStatus.ERROR, "INVALID_OFFLINE_CONTEXT")
        if len(self._peers) >= MAX_EXHIBITS:
            return result(ExecutionStatus.ERROR, "SEARCH_INCOMPLETE")
        try:
            batch = tuple(
                EvidenceDescriptor.model_validate(e) for e in (evidence, *self._peers)
            )
            if len({e.evidence_id for e in batch}) != len(batch):
                return result(ExecutionStatus.ERROR, "DUPLICATE_EVIDENCE_ID")
            limit = min(
                1048576, self._settings.execution_policy.max_synthetic_input_bytes
            )
            if any(
                len(e.evidence_id) > 128
                or e.byte_size > limit
                or len(e.deterministic_canonical_json()) > 16384
                for e in batch
            ):
                return result(ExecutionStatus.ERROR, "SEARCH_INCOMPLETE")
        except (ValueError, TypeError, RecursionError):
            return result(ExecutionStatus.ERROR, "MALFORMED_INPUT")
        groups: dict[Identity, list[Member]] = {}
        snapshots: dict[Identity, bytes] = {}
        try:
            for ev in sorted(batch, key=lambda e: e.evidence_id):
                if monotonic() >= deadline:
                    raise SearchIncomplete
                source, member = _verified(self._reader, ev, ctx.case_id)
                key = (ev.sha256, ev.sha3_512, ev.byte_size)
                groups.setdefault(key, []).append(member)
                if ev.media_type == PAM:
                    snapshots.setdefault(key, source)
            report = _search(groups, snapshots, self._decode, deadline)
        except _Unverified:
            return result(ExecutionStatus.INTEGRITY_FAILURE, "INTEGRITY_FAILURE")
        except SearchIncomplete:
            return result(ExecutionStatus.ERROR, "SEARCH_INCOMPLETE")
        finding = FindingRecord(
            finding_id="image-similarity-candidates",
            category_code=desc.stage_id,
            engine_id=desc.engine_id,
            evidence_id=evidence.evidence_id,
            status=ExecutionStatus.OK,
            confidence=None,
            provenance_sha256=evidence.sha256,
            uncertainty_note="Similarity candidates only. No authenticity, source, history or alteration conclusions.",
            payload={
                "report": report.model_dump(mode="json"),
                "report_sha256": sha256(
                    report.deterministic_canonical_json()
                ).hexdigest(),
            },
        )
        response = result(ExecutionStatus.OK, finding=finding)
        if monotonic() >= deadline:
            return result(ExecutionStatus.ERROR, "SEARCH_INCOMPLETE")
        return response
