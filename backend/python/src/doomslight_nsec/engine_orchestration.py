"""Single-owner engine registration and isolated, ordered dispatch."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TypeVar

from pydantic import BaseModel

from .forensic_contracts import (
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    RankEngine,
    RankId,
    ResultEnvelope,
)
from .runtime_settings import ExecutionPolicy


class RegistrationError(ValueError):
    """An invalid engine or duplicate owner was rejected."""


class UnknownEngineError(LookupError):
    """The requested rank or engine ID has no registered owner."""


class EngineRegistry:
    def __init__(self) -> None:
        self._owners: dict[RankId, tuple[EngineDescriptor, RankEngine]] = {}

    def register(self, engine: RankEngine) -> None:
        try:
            if not callable(engine.run) or not isinstance(
                engine.descriptor, EngineDescriptor
            ):
                raise TypeError("expected a typed descriptor and callable run method")
            desc = EngineDescriptor.model_validate(engine.descriptor)
        except Exception:  # noqa: BLE001 - external engine boundary
            raise RegistrationError(
                "invalid engine descriptor or implementation"
            ) from None
        if desc.rank_id in self._owners:
            raise RegistrationError("rank already registered")
        if any(item.engine_id == desc.engine_id for item in self.list()):
            raise RegistrationError("engine ID already registered")
        if desc.queue_name is not None and any(
            (item.stage_id, item.queue_name) == (desc.stage_id, desc.queue_name)
            for item in self.list()
        ):
            raise RegistrationError("stage and queue already registered")
        self._owners[desc.rank_id] = (desc, engine)

    def lookup(self, rank_id: str) -> RankEngine:
        return self.resolve(rank_id)[1]

    def lookup_by_engine_id(self, engine_id: str) -> RankEngine:
        for descriptor, engine in self._owners.values():
            if descriptor.engine_id == engine_id:
                return engine
        raise UnknownEngineError(engine_id)

    def resolve(self, rank_id: str) -> tuple[EngineDescriptor, RankEngine]:
        try:
            return self._owners[RankId(rank_id)]
        except (KeyError, ValueError) as exc:
            raise UnknownEngineError(rank_id) from exc

    def list(self) -> tuple[EngineDescriptor, ...]:
        return tuple(self._owners[key][0] for key in sorted(self._owners))


_Model = TypeVar("_Model", bound=BaseModel)


def _validate(model: type[_Model], value: object) -> _Model | None:
    try:
        return model.model_validate(value)
    except (TypeError, ValueError, RecursionError):
        return None


class Orchestrator:
    def __init__(
        self,
        registry: EngineRegistry,
        *,
        execution_policy: ExecutionPolicy | None = None,
    ) -> None:
        self._registry = registry
        self._execution_policy = execution_policy or ExecutionPolicy()

    def run_many(
        self, rank_ids: Iterable[str], evidence: object, ctx: object
    ) -> tuple[ResultEnvelope, ...]:
        # Custody and VRE parsing gate downstream work, unlike isolated analysis.
        results: list[ResultEnvelope] = []
        for rank in rank_ids:
            result = self.run(rank, evidence, ctx)
            results.append(result)
            if result.status is ExecutionStatus.INTEGRITY_FAILURE or (
                result.rank_id in (RankId.RANK_01, RankId.RANK_04)
                and result.status is not ExecutionStatus.OK
            ):
                break
        return tuple(results)

    def run(self, rank_id: str, evidence: object, ctx: object) -> ResultEnvelope:
        sample = _validate(EvidenceDescriptor, evidence)
        context = _validate(ExecutionContext, ctx)
        try:
            rank: RankId | None = RankId(rank_id)
        except (TypeError, ValueError):
            rank = None
        desc: EngineDescriptor | None = None

        def failure(code: str, message: str) -> ResultEnvelope:
            # Never reflect arbitrary exception messages or rejected input in a result.
            return ResultEnvelope(
                status=ExecutionStatus.ERROR,
                errors=(ErrorDetail(code=code, message=message),),
                rank_id=rank,
                engine_id=desc.engine_id if desc else None,
                engine_version=desc.version if desc else None,
                run_id=context.run_id if context else None,
                evidence_id=sample.evidence_id if sample else None,
                input_sha256=sample.sha256 if sample else None,
                config_digest=context.config_digest() if context else None,
            )

        if not rank or not sample or not context or sample.case_id != context.case_id:
            return failure(
                "MALFORMED_INPUT", "Invalid rank, evidence, context or case linkage."
            )
        try:
            desc, engine = self._registry.resolve(rank)
        except UnknownEngineError:
            return failure("UNKNOWN_ENGINE", "No registered engine for this rank.")
        if sample.byte_size > self._execution_policy.max_synthetic_input_bytes:
            return failure(
                "LIMIT_EXCEEDED", "Declared input exceeds the synthetic byte limit."
            )

        try:
            if engine.descriptor != desc:
                return failure(
                    "INVALID_RESULT", "Engine identity changed after registration."
                )
            result = _validate(ResultEnvelope, engine.run(sample, context))
        # Isolate arbitrary engine exceptions without logging private evidence.
        except Exception:  # noqa: BLE001 - public plugin boundary; return typed failure
            return failure("ENGINE_ERROR", "Engine execution failed.")

        if (
            result is None
            or result.rank_id != rank
            or result.engine_id != desc.engine_id
            or result.engine_version != desc.version
            or result.run_id != context.run_id
            or result.evidence_id != sample.evidence_id
            or result.input_sha256 != sample.sha256
            or result.config_digest != context.config_digest()
        ):
            return failure(
                "INVALID_RESULT", "Result did not match the dispatched request."
            )
        return result
