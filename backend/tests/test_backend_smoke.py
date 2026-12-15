"""Foundation smoke and adversarial checks runnable without pytest."""

from __future__ import annotations

import socket
import unittest
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from unittest.mock import patch

from doomslight_nsec import (
    EngineDescriptor,
    EngineRegistry,
    EvidenceDescriptor,
    ExecutionContext,
    ExecutionPolicy,
    ExecutionStatus,
    FindingRecord,
    Orchestrator,
    RegistrationError,
    Settings,
    UnknownEngineError,
)
from pydantic import ValidationError
from synthetic_fixtures import OkStubEngine, synthetic_evidence


class BackendSmokeTests(unittest.TestCase):
    def test_cpu_offline_smoke_is_stable_and_temp_is_cleaned(self) -> None:
        registry = EngineRegistry()
        engine = OkStubEngine()
        registry.register(engine)
        self.assertIs(registry.lookup_by_engine_id(engine.descriptor.engine_id), engine)
        with TemporaryDirectory() as directory:
            temp = Path(directory)
            settings = Settings.for_offline_tests(temp)
            self.assertEqual(settings.device, "cpu")
            self.assertTrue(settings.execution_policy.offline_only)
            for workspace in (
                settings.worm_root_dir,
                settings.derived_artifacts_dir,
                settings.models_cache_dir,
            ):
                self.assertEqual(workspace.parent, temp)
                self.assertFalse(workspace.exists())
            evidence = synthetic_evidence()
            ctx = ExecutionContext(
                run_id="smoke",
                case_id=evidence.case_id,
                device=settings.device,
                seed=7,
                temp_dir=temp,
            )
            with (
                patch.object(
                    socket.socket, "connect", side_effect=AssertionError("no network")
                ) as connect,
                patch.object(
                    socket, "getaddrinfo", side_effect=AssertionError("no DNS")
                ) as dns,
            ):
                runner = Orchestrator(registry)
                first = runner.run("rank_01", evidence, ctx)
                second = runner.run("rank_01", evidence, ctx)
                connect.assert_not_called()
                dns.assert_not_called()
                self.assertEqual(first.status, ExecutionStatus.OK)
                self.assertEqual(
                    first.deterministic_canonical_json(),
                    second.deterministic_canonical_json(),
                )
                self.assertEqual(first.sha256(), second.sha256())
        self.assertFalse(temp.exists())

    def test_oversize_input_stops_before_engine_dispatch(self) -> None:
        registry = EngineRegistry()
        engine = OkStubEngine()
        registry.register(engine)
        evidence = synthetic_evidence()
        policy = ExecutionPolicy(max_synthetic_input_bytes=evidence.byte_size - 1)
        with TemporaryDirectory() as directory, patch.object(engine, "run") as run:
            ctx = ExecutionContext(
                run_id="limit",
                case_id=evidence.case_id,
                device="cpu",
                seed=7,
                temp_dir=Path(directory),
            )
            result = Orchestrator(registry, execution_policy=policy).run(
                "rank_01", evidence, ctx
            )
            run.assert_not_called()
        self.assertEqual(result.status, ExecutionStatus.ERROR)
        self.assertEqual(result.errors[0].code, "LIMIT_EXCEEDED")

    def test_invalid_registry_entries_never_register(self) -> None:
        @dataclass
        class InvalidEngine:
            descriptor: Any
            run: Any

        good = OkStubEngine()
        registry = EngineRegistry()
        for candidate in (
            object(),
            InvalidEngine(good.descriptor, None),
            InvalidEngine(
                EngineDescriptor.model_construct(
                    **{**good.descriptor.model_dump(), "engine_id": " "}
                ),
                good.run,
            ),
        ):
            with (
                self.subTest(candidate=candidate),
                self.assertRaises(RegistrationError),
            ):
                invalid: Any = candidate
                registry.register(invalid)
        self.assertEqual(registry.list(), ())
        with self.assertRaises(UnknownEngineError):
            registry.lookup_by_engine_id("not-registered")

    def test_rejects_ambiguous_settings_and_invalid_metadata(self) -> None:
        with TemporaryDirectory() as directory:
            current = Settings.for_offline_tests(Path(directory))
            for key, value in (
                ("debug", 1),
                ("fallback_to_cpu", "yes"),
                ("execution_policy", {"logging_level": "MYSTERY"}),
                ("execution_policy", {"max_synthetic_input_bytes": 0}),
                ("execution_policy", {"offline_only": False}),
                ("execution_policy", {"offline_only": 1}),
            ):
                with (
                    self.subTest(key=key, value=value),
                    self.assertRaises(ValidationError),
                ):
                    Settings.model_validate(
                        {**current.model_dump(exclude={"execution_policy"}), key: value}
                    )
            for field, invalid_value in (
                ("evidence_id", " "),
                ("case_id", 12),
                ("media_type", 3),
                ("declared_metadata", {"infinity": float("inf")}),
            ):
                with (
                    self.subTest(key=field, value=invalid_value),
                    self.assertRaises(ValidationError),
                ):
                    EvidenceDescriptor.model_validate(
                        {**synthetic_evidence().model_dump(), field: invalid_value}
                    )
            self.assertEqual(current.execution_policy.logging_level, "INFO")

    def test_finding_does_not_accept_non_finite_or_invalid_categories(self) -> None:
        evidence = synthetic_evidence()
        payload = {
            "finding_id": "synthetic-finding",
            "engine_id": "synthetic-engine",
            "evidence_id": evidence.evidence_id,
            "status": "OK",
            "confidence": None,
            "provenance_sha256": evidence.sha256,
        }
        self.assertIsNone(FindingRecord.model_validate(payload).severity)
        for key, value in (
            ("confidence", float("inf")),
            ("payload", {"nested": object()}),
            ("category_code", ""),
            ("severity", "mystery"),
            ("status", "certain"),
        ):
            with self.subTest(key=key, value=value), self.assertRaises(ValidationError):
                FindingRecord.model_validate({**payload, key: value})


if __name__ == "__main__":
    unittest.main()
