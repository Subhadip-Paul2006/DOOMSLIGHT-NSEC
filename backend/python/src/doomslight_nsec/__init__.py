"""Public contracts for the DOOMSLIGHT-NSEC backend."""

from .engine_orchestration import (
    EngineRegistry,
    Orchestrator,
    RegistrationError,
    UnknownEngineError,
)
from .forensic_contracts import (
    EngineDescriptor,
    ErrorDetail,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    FindingRecord,
    NativeBackendContract,
    NativeCallRequest,
    NativeCallResponse,
    NativeErrorCode,
    NativeLimits,
    RankEngine,
    RankId,
    ResultEnvelope,
)
from .runtime_settings import ExecutionPolicy, Settings

__version__ = "0.1.0"

__all__ = [
    "EngineDescriptor",
    "EngineRegistry",
    "ErrorDetail",
    "EvidenceDescriptor",
    "ExecutionContext",
    "ExecutionPolicy",
    "ExecutionStatus",
    "FindingRecord",
    "NativeBackendContract",
    "NativeCallRequest",
    "NativeCallResponse",
    "NativeErrorCode",
    "NativeLimits",
    "Orchestrator",
    "RankEngine",
    "RankId",
    "RegistrationError",
    "ResultEnvelope",
    "Settings",
    "UnknownEngineError",
    "__version__",
]
