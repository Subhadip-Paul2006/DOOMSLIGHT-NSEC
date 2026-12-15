"""Acceptance gates for the ML-00 contract, not model quality."""

from __future__ import annotations

import json
import socket
from hashlib import sha256
from pathlib import Path
from typing import Any

import doomslight_nsec
import pytest
import tomllib
from doomslight_nsec import (
    EngineRegistry,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionStatus,
    NativeBackendContract,
    NativeCallRequest,
    NativeCallResponse,
    NativeErrorCode,
    NativeLimits,
    Orchestrator,
    RankId,
    RegistrationError,
    ResultEnvelope,
    Settings,
    UnknownEngineError,
)
from pydantic import ValidationError
from synthetic_fixtures import (
    AbstainStubEngine,
    FailingStubEngine,
    OkStubEngine,
    synthetic_evidence,
)


@pytest.fixture
def ctx(tmp_path: Path) -> ExecutionContext:
    return ExecutionContext(
        run_id="run-1", case_id="case-1", device="cpu", seed=7, temp_dir=tmp_path
    )


@pytest.fixture
def orchestration() -> Orchestrator:
    registry = EngineRegistry()
    registry.register(OkStubEngine())
    registry.register(AbstainStubEngine())
    registry.register(FailingStubEngine())
    return Orchestrator(registry)


def test_source_package_and_canonical_ids() -> None:
    root = Path(__file__).resolve().parents[1] / "python"
    package = tomllib.loads((root / "pyproject.toml").read_text("utf-8"))["project"]
    assert package["name"] == "doomslight-nsec"
    assert package["version"] == doomslight_nsec.__version__
    assert package["requires-python"] == ">=3.11,<3.13"
    assert (
        Path(doomslight_nsec.__file__).resolve().parent
        == root / "src" / "doomslight_nsec"
    )
    assert [r.value for r in RankId] == [f"rank_{i:02}" for i in range(1, 25)]
    assert {s.value for s in ExecutionStatus} == {
        "OK",
        "ABSTAINED",
        "UNSUPPORTED",
        "ERROR",
        "INTEGRITY_FAILURE",
    }


def test_offline_settings_and_all_public_keys(
    settings: Settings, tmp_path: Path
) -> None:
    assert (settings.env, settings.device, settings.fallback_to_cpu) == (
        "test",
        "cpu",
        True,
    )
    assert settings.host == "127.0.0.1" and not settings.debug
    for path in (
        settings.worm_root_dir,
        settings.derived_artifacts_dir,
        settings.models_cache_dir,
    ):
        assert path.parent == tmp_path
    public = settings.model_dump(
        mode="json", by_alias=True, exclude={"execution_policy"}
    )
    assert set(public) == {
        "DOOMSLIGHT_NSEC_ENV",
        "DOOMSLIGHT_NSEC_DEBUG",
        "DOOMSLIGHT_NSEC_HOST",
        "DOOMSLIGHT_NSEC_PORT",
        "DOOMSLIGHT_NSEC_STORAGE_BACKEND",
        "DOOMSLIGHT_NSEC_WORM_ROOT_DIR",
        "DOOMSLIGHT_NSEC_DERIVED_ARTIFACTS_DIR",
        "DOOMSLIGHT_NSEC_DEVICE",
        "DOOMSLIGHT_NSEC_FALLBACK_TO_CPU",
        "DOOMSLIGHT_NSEC_MODELS_CACHE_DIR",
        "FFMPEG_BINARY",
        "FFPROBE_BINARY",
        "EXIFTOOL_BINARY",
        "TESSERACT_BINARY",
        "LEGAL_JURISDICTION",
        "DEFAULT_CERTIFICATE_TYPE",
    }
    public.update(DOOMSLIGHT_NSEC_PORT="8000", DOOMSLIGHT_NSEC_DEBUG="false")
    assert Settings.model_validate(public) == settings
    with pytest.raises(ValidationError):
        Settings.model_validate({"unexpected": "field", **public})
    del public["DOOMSLIGHT_NSEC_WORM_ROOT_DIR"]
    with pytest.raises(ValidationError):
        Settings.model_validate(public)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("port", -1),
        ("port", 99999),
        ("port", 0),
        ("port", True),
        ("port", "1.0"),
        ("device", "tpu"),
        ("storage_backend", "mystery"),
        ("host", "0.0.0.0"),
        ("host", "example.invalid"),
        ("worm_root_dir", "../escape"),
        ("derived_artifacts_dir", r"a\..\escape"),
        ("worm_root_dir", r"\\host\..\escape"),
        ("models_cache_dir", "a\x00b"),
    ],
)
def test_bad_settings(settings: Settings, key: str, value: object) -> None:
    with pytest.raises(ValidationError):
        Settings.model_validate({**settings.model_dump(), key: value})


def test_development_bind_requires_explicit_opt_in(settings: Settings) -> None:
    data = dict(settings.model_dump(), env="development", host="192.0.2.1")
    with pytest.raises(ValidationError):
        Settings.model_validate(data)
    assert (
        Settings.model_validate(data, context={"allow_non_loopback": True}).host
        == "192.0.2.1"
    )


def test_evidence_is_read_only_and_detached() -> None:
    original = synthetic_evidence()
    assert (
        original.sha256 == synthetic_evidence().sha256 != synthetic_evidence(8).sha256
    )
    values = original.model_dump()
    copy = EvidenceDescriptor.model_validate(values)
    values["declared_metadata"]["items"][0]["seed"] = 999
    assert copy == original
    with pytest.raises(ValidationError):
        target: Any = copy
        target.case_id = "edited"
    metadata: Any = copy.declared_metadata
    with pytest.raises(TypeError):
        metadata["items"][0]["seed"] = 0
    with pytest.raises(TypeError):
        metadata["other"] = True
    with pytest.raises(AttributeError):
        metadata["items"].append(4)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("sha256", "bad"),
        ("sha3_512", "x" * 128),
        ("byte_size", -1),
        ("declared_metadata", {"nonfinite": float("nan")}),
        ("declared_metadata", {"invalid": object()}),
    ],
)
def test_invalid_evidence(key: str, value: object) -> None:
    with pytest.raises(ValidationError):
        EvidenceDescriptor.model_validate(
            {**synthetic_evidence().model_dump(), key: value}
        )


def test_socket_guard() -> None:
    with (
        socket.socket() as client,
        pytest.raises(pytest.fail.Exception, match="outbound network"),
    ):
        client.connect(("127.0.0.1", 9))
    with pytest.raises(pytest.fail.Exception, match="outbound network"):
        socket.getaddrinfo("example.invalid", 443)


def test_registry_rejects_both_duplicates() -> None:
    registry = EngineRegistry()
    first = OkStubEngine()
    registry.register(first)
    assert registry.lookup("rank_01") is first
    with pytest.raises(RegistrationError):
        registry.register(OkStubEngine(name="other"))
    with pytest.raises(RegistrationError):
        registry.register(OkStubEngine(RankId.RANK_02))
    assert registry.list() == (first.descriptor,)
    with pytest.raises(UnknownEngineError):
        registry.lookup("rank_24")


def test_canonical_utf8_round_trip(
    ctx: ExecutionContext, orchestration: Orchestrator
) -> None:
    def dispatch() -> ResultEnvelope:
        return orchestration.run("rank_01", synthetic_evidence(), ctx)

    result = dispatch()
    raw = result.deterministic_canonical_json()
    assert raw == dispatch().deterministic_canonical_json()
    assert result.sha256() == sha256(raw).hexdigest() == dispatch().sha256()
    assert raw == json.dumps(
        json.loads(raw), sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    assert "বাংলা".encode() in raw
    assert ResultEnvelope.model_validate_json(raw) == result
    assert result.config_digest != ctx.model_copy(update={"seed": 8}).config_digest()
    with pytest.raises(ValidationError):
        ResultEnvelope.model_validate({**result.model_dump(), "status": "ABSTAINED"})


def test_isolation_order_and_unknown(
    ctx: ExecutionContext, orchestration: Orchestrator
) -> None:
    results = orchestration.run_many(
        ["rank_01", "rank_03", "rank_02", "rank_24", "rank_01"],
        synthetic_evidence(),
        ctx,
    )
    assert [r.status.value for r in results] == [
        "OK",
        "ERROR",
        "ABSTAINED",
        "ERROR",
        "OK",
    ]
    assert results[0] == results[4]
    assert results[1].errors[0].code == "ENGINE_ERROR"
    assert b"sensitive" not in results[1].deterministic_canonical_json()
    assert results[2].abstention_reason == "insufficient evidence"
    assert results[3].errors[0].code == "UNKNOWN_ENGINE"
    assert results[3].rank_id == RankId.RANK_24


def test_malformed_inputs_do_not_trigger_a_run(
    ctx: ExecutionContext, orchestration: Orchestrator
) -> None:
    original = synthetic_evidence()
    for result in (
        orchestration.run("bogus", original, ctx),
        orchestration.run(
            "rank_01", original.model_copy(update={"case_id": "wrong"}), ctx
        ),
        orchestration.run("rank_01", {"byte_size": -1}, ctx),
        orchestration.run("rank_01", original, None),
        orchestration.run(
            "rank_01", original.model_copy(update={"sha256": "bad"}), ctx
        ),
    ):
        assert result.status is ExecutionStatus.ERROR
        assert result.errors[0].code == "MALFORMED_INPUT"


def test_mislinked_result_becomes_an_error(ctx: ExecutionContext) -> None:
    class WrongRun(OkStubEngine):
        def run(
            self, evidence: EvidenceDescriptor, ctx: ExecutionContext
        ) -> ResultEnvelope:
            return super().run(evidence, ctx).model_copy(update={"run_id": "other"})

    registry = EngineRegistry()
    registry.register(WrongRun())
    result = Orchestrator(registry).run("rank_01", synthetic_evidence(), ctx)
    assert result.status is ExecutionStatus.ERROR
    assert result.errors[0].code == "INVALID_RESULT"


class FakeNative:
    def call(self, request: NativeCallRequest) -> NativeCallResponse:
        return NativeCallResponse(payload=request.payload, code=NativeErrorCode.OK)


def test_native_contract_and_boundaries() -> None:
    native: NativeBackendContract = FakeNative()
    assert isinstance(native, NativeBackendContract)
    limits = NativeLimits(max_input_bytes=3, timeout_ms=100)
    request = NativeCallRequest(payload=b"\x00\xffA", limits=limits)
    assert (
        NativeCallRequest.model_validate_json(request.deterministic_canonical_json())
        == request
    )
    with pytest.raises(ValidationError):
        NativeCallRequest.model_validate(
            {**request.model_dump(), "schema_version": "2.0.0"}
        )
    response = native.call(request)
    assert response.schema_version == "1.0.0"
    assert response.payload == request.payload
    assert (
        response.deterministic_canonical_json()
        == native.call(request).deterministic_canonical_json()
    )
    with pytest.raises(ValidationError):
        NativeCallRequest(payload=b"1234", limits=limits)
    with pytest.raises(ValidationError):
        NativeLimits(max_input_bytes=1, timeout_ms=0)
    with pytest.raises(ValidationError):
        NativeCallResponse(payload=b"x", code=NativeErrorCode.TIMEOUT)
