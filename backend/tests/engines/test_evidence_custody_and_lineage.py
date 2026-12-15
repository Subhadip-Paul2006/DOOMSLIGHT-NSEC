"""Synthetic ML-01 acceptance tests. Never open a real exhibit or remote service."""

from __future__ import annotations

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha3_512, sha256
from io import BytesIO
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest
from doomslight_nsec import (
    EngineRegistry,
    ExecutionContext,
    ExecutionStatus,
    Orchestrator,
    RankId,
    RegistrationError,
    ResultEnvelope,
    Settings,
    UnknownEngineError,
)
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from doomslight_nsec.engines._custody import storage
from pydantic import ValidationError

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)
MIB = 1024 * 1024
ABC = b"abc"
SHA = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
SHA3 = (
    "b751850b1a57168a5693cd924b6b096e08f621827444f70d884f5d0240d2712e"
    "10e116e9192af3c91a7ec57647e3934057340b4cf408d5a56592f8274eec53f0"
)


def request(**changes: Any) -> custody.IntakeRequest:
    return custody.IntakeRequest.model_validate(
        {
            "case_id": "case-1",
            "evidence_id": "item-1",
            "exhibit_label": "Exhibit A",
            "acquisition_method": "synthetic",
            "source_description": "fixture",
            "collector_id": "alice",
            "party": "lab",
            "media_type": "application/octet-stream",
            "declared_size": 3,
            "idempotency_key": "intake-1",
            **changes,
        }
    )


def derivative(**changes: Any) -> custody.DerivativeRequest:
    return custody.DerivativeRequest.model_validate(
        {
            "case_id": "case-1",
            "parent_evidence_id": "item-1",
            "parent_sha256": SHA,
            "derivative_id": "copy-1",
            "transform_name": "synthetic",
            "transform_version": "1",
            "parameters": {"bounds": [4, 8]},
            "actor_id": "bob",
            "declared_size": 3,
            "idempotency_key": "derive-1",
            **changes,
        }
    )


@pytest.fixture
def engine(settings: Settings) -> custody.EvidenceCustodyEngine:
    return custody.EvidenceCustodyEngine(settings, clock=lambda: NOW)


def original(settings: Settings) -> Path:
    return settings.worm_root_dir / "sha256" / "ba" / "78" / SHA


def db_path(settings: Settings) -> Path:
    return settings.worm_root_dir / "custody.sqlite3"


def test_known_answers_and_position(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    source = BytesIO(ABC)
    source.seek(2)
    typed = request(expected_sha256=SHA, expected_sha3_512=SHA3)
    result = engine.register_original(typed, source)
    assert not source.closed and source.tell() == 2 and source.getvalue() == ABC
    assert result.intake == typed
    assert (result.evidence.sha256, result.evidence.sha3_512) == (SHA, SHA3)
    assert result.evidence.byte_size == 3
    assert original(settings).read_bytes() == ABC
    assert str(settings.worm_root_dir) not in result.model_dump_json()
    assert result.manifest.chunks[0].sha256 == SHA
    assert engine.events("item-1")[0].occurred_at == NOW


def test_empty_vector(engine: custody.EvidenceCustodyEngine) -> None:
    record = engine.register_original(request(declared_size=0), BytesIO())
    assert record.evidence.sha256 == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    )
    assert record.evidence.sha3_512 == (
        "a69f73cca23a9ac5c8b567dc185a756e97c982164fe25859e0d1dcc1475c80a6"
        "15b2123af1f5f94c11e3e9402c3ac558f500199d95b6d3e301758586281dcd26"
    )
    assert record.manifest.chunks == ()


@pytest.mark.parametrize(
    "field,bad",
    [
        ("case_id", " "),
        ("collector_id", "../escape"),
        ("evidence_id", 12),
        ("declared_size", True),
        ("declared_size", -1),
        ("declared_size", "3"),
        ("idempotency_key", ""),
        ("expected_sha256", "F" * 64),
        ("expected_sha3_512", "0" * 127),
        ("declared_metadata", {"x": float("inf")}),
        ("declared_metadata", {"x": object()}),
        ("acquisition_method", " "),
        ("verified", True),
    ],
)
def test_bad_claims(field: str, bad: object) -> None:
    with pytest.raises(ValidationError):
        request(**{field: bad})


class Fragmented:
    def __init__(self, data: bytes) -> None:
        self.source = BytesIO(data)
        self.total = self.eof = 0

    def read(self, size: int) -> bytes:
        assert 0 < size <= MIB
        part = self.source.read(min(size, 4007))
        self.total += len(part)
        self.eof += int(not part)
        return part


def test_one_pass_fragmented_chunk_stability(settings: Settings) -> None:
    payload = b"\x00\xff" * MIB + b"tail"
    engine = custody.EvidenceCustodyEngine(
        Settings.model_validate(
            {
                **settings.model_dump(),
                "execution_policy": {"max_synthetic_input_bytes": len(payload)},
            }
        )
    )
    stream = Fragmented(payload)
    intake = request(declared_size=len(payload))
    result = engine.register_original(intake, stream)
    assert (stream.total, stream.eof) == (len(payload), 1)
    assert result.evidence.sha256 == sha256(payload).hexdigest()
    assert result.evidence.sha3_512 == sha3_512(payload).hexdigest()
    assert [(c.offset, c.length) for c in result.manifest.chunks] == [
        (0, MIB),
        (MIB, MIB),
        (2 * MIB, 4),
    ]
    assert len({c.chunk_id for c in result.manifest.chunks}) == 3
    assert result == engine.register_original(intake, BytesIO(payload))
    for chunk in result.manifest.chunks:
        end = chunk.offset + chunk.length
        assert chunk.sha256 == sha256(payload[chunk.offset : end]).hexdigest()


@pytest.mark.parametrize(
    "mutate",
    [
        {"offset": 1},
        {"offset": -1},
        {"length": 0},
        {"length": 2},
        {"sha256": "f" * 64},
        {"chunk_id": "bad"},
    ],
)
def test_manifest_validation(
    engine: custody.EvidenceCustodyEngine, mutate: dict[str, Any]
) -> None:
    manifest = engine.register_original(request(), BytesIO(ABC)).manifest
    data = manifest.model_dump()
    data["chunks"][0].update(mutate)
    with pytest.raises(ValidationError):
        type(manifest).model_validate(data)
    with pytest.raises(ValidationError):
        type(manifest).model_validate({**manifest.model_dump(), "chunks": ()})
    with pytest.raises(ValidationError):
        type(manifest).model_validate(
            {**manifest.model_dump(), "chunks": manifest.chunks * 2}
        )


@pytest.mark.parametrize(
    "data,claims",
    [
        (b"ab", {}),
        (b"abcd", {}),
        (b"abb", {"expected_sha256": SHA}),
        (ABC, {"expected_sha256": "0" * 64}),
        (ABC, {"expected_sha3_512": "0" * 128}),
    ],
)
def test_integrity_halt(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    data: bytes,
    claims: dict[str, str],
) -> None:
    stream = BytesIO(data)
    stream.seek(1)
    with pytest.raises(custody.IntegrityFailure):
        engine.register_original(request(**claims), stream)
    assert stream.tell() == 1 and stream.getvalue() == data
    assert engine.events("item-1") == ()
    assert not list(settings.worm_root_dir.glob("sha256/*/*/*"))


def test_oversized_declaration_rejected_before_read(
    engine: custody.EvidenceCustodyEngine,
) -> None:
    source = Mock()
    with pytest.raises(custody.IntegrityFailure):
        engine.register_original(request(declared_size=MIB + 1), source)
    source.read.assert_not_called()


def test_idempotency_distinct_identities_and_reuse(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    first = request(declared_metadata={"a": 1, "b": 2})
    record = engine.register_original(first, BytesIO(ABC))
    reopened = custody.EvidenceCustodyEngine(settings)
    assert (
        reopened.register_original(
            request(declared_metadata={"b": 2, "a": 1}), BytesIO(ABC)
        )
        == record
    )
    assert len(reopened.events("item-1")) == 1
    for conflict, data in [
        (first, b"abd"),
        (request(), ABC),
        (request(collector_id="bob"), ABC),
        (request(idempotency_key="other"), ABC),
    ]:
        with pytest.raises(custody.IdempotencyConflict):
            reopened.register_original(conflict, BytesIO(data))
    second = request(evidence_id="item-2", idempotency_key="collect-2")
    reopened.register_original(second, BytesIO(ABC))
    assert len(reopened.events("item-2")) == len(reopened.events("item-1")) == 1
    assert list(settings.worm_root_dir.glob("sha256/*/*/*")) == [original(settings)]


def test_concurrent_intake(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    def register(_: int) -> object:
        return custody.EvidenceCustodyEngine(settings).register_original(
            request(), BytesIO(ABC)
        )

    with ThreadPoolExecutor(max_workers=3) as workers:
        a, b, c = workers.map(register, range(3))
    assert a == b == c
    assert len(engine.events("item-1")) == 1


def test_collision_and_absent_mutators(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    path = original(settings)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"bad")
    with pytest.raises(custody.IntegrityFailure):
        engine.register_original(request(), BytesIO(ABC))
    assert path.read_bytes() == b"bad" and not engine.events("item-1")
    for action in ("delete", "overwrite", "replace", "delete_original", "update_event"):
        assert not hasattr(engine, action)


def test_append_only_sequence_and_replacement(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    initial = engine.events("item-1")[0]
    engine.correct("item-1", actor_id="alice", reason="Correct label")
    events = engine.events("item-1")
    assert events[0] == initial and [e.sequence for e in events] == [1, 2]
    assert events[1].previous_sha256 == initial.event_id
    assert events[1].event_type == "CORRECTION" and events[1].original_sha256 == SHA
    with closing(sqlite3.connect(db_path(settings))) as db:
        db.execute("PRAGMA recursive_triggers=OFF")
        for table in ["events", "records"]:
            for sql in [
                f"DELETE FROM {table}",
                f"UPDATE {table} SET body='changed'",
                f"INSERT OR REPLACE INTO {table} SELECT * FROM {table}",
            ]:
                with pytest.raises(sqlite3.IntegrityError):
                    db.execute(sql)
                db.rollback()
    assert engine.events("item-1") == events


@pytest.mark.parametrize(
    "point", ["staging", "staged", "published", "transaction", "committed"]
)
def test_restart(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
    point: str,
) -> None:
    class Interrupt(BaseException):
        pass

    def fail(at: str) -> None:
        if at == point:
            raise Interrupt

    with monkeypatch.context() as mp:
        mp.setattr(engine, "_checkpoint", fail)
        with pytest.raises(Interrupt):
            engine.register_original(request(), BytesIO(ABC))
    path = original(settings)
    committed = point in ("published", "transaction", "committed")
    assert path.exists() == committed
    inode = path.stat().st_ino if committed else None
    if point in ("staging", "staged"):
        assert list(settings.worm_root_dir.rglob("*.part"))
    fresh = custody.EvidenceCustodyEngine(settings)
    assert not list(settings.worm_root_dir.rglob("*.part"))
    assert len(fresh.events("item-1")) == int(point == "committed")
    fresh.register_original(request(), BytesIO(ABC))
    assert len(fresh.events("item-1")) == 1 and path.read_bytes() == ABC
    assert inode is None or path.stat().st_ino == inode


def test_stage_corruption(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def alter(at: str) -> None:
        if at == "staged":
            next(settings.worm_root_dir.rglob("*.part")).write_bytes(b"abb")

    monkeypatch.setattr(engine, "_checkpoint", alter)
    with pytest.raises(custody.IntegrityFailure):
        engine.register_original(request(), BytesIO(ABC))
    assert not original(settings).exists() and not engine.events("item-1")


def test_no_replace_primitive_failure(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with monkeypatch.context() as mp:
        mp.setattr(storage.os, "link", Mock(side_effect=OSError("private path")))
        with pytest.raises(custody.StorageFailure) as err:
            engine.register_original(request(), BytesIO(ABC))
    assert "private path" not in str(err.value)
    assert not original(settings).exists() and not engine.events("item-1")


def test_derivative_lineage(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    child = engine.register_derivative(derivative(), BytesIO(b"XYZ"))
    assert child.output_sha256 == sha256(b"XYZ").hexdigest()
    assert child.request.parent_sha256 == SHA and child.request.parameters[
        "bounds"
    ] == (4, 8)
    assert child.claim_type == "DECLARED" and child.relationship == "DERIVED_FROM"
    assert child.created_at == NOW
    assert engine.register_derivative(derivative(), BytesIO(b"XYZ")) == child
    assert engine.derivatives("item-1") == (child,)
    assert [e.event_type for e in engine.events("item-1")] == [
        "REGISTERED",
        "DERIVATIVE_REGISTERED",
    ]
    with pytest.raises(custody.IdempotencyConflict):
        engine.register_derivative(derivative(), BytesIO(b"abc"))
    path = next(settings.derived_artifacts_dir.glob("sha256/*/*/*"))
    assert path.read_bytes() == b"XYZ" and original(settings).read_bytes() == ABC
    assert not path.samefile(original(settings))


@pytest.mark.parametrize(
    "bad",
    [
        {"parent_evidence_id": "wrong"},
        {"case_id": "wrong"},
        {"parent_sha256": "a" * 64},
    ],
)
def test_wrong_parent(
    engine: custody.EvidenceCustodyEngine, settings: Settings, bad: dict[str, str]
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    with pytest.raises(custody.IntegrityFailure):
        engine.register_derivative(derivative(**bad), BytesIO(b"XYZ"))
    assert not engine.derivatives("item-1")
    assert not list(settings.derived_artifacts_dir.glob("sha256/*/*/*"))


def test_identical_output_separate_storage(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    engine.register_derivative(derivative(), BytesIO(ABC))
    assert not original(settings).samefile(
        next(settings.derived_artifacts_dir.glob("sha256/*/*/*"))
    )


@pytest.mark.parametrize(
    "bad",
    ["same", "nested", "outer", "root", "device", "alternate", "production", "gpu"],
)
def test_unsafe_configuration(settings: Settings, bad: str) -> None:
    root = settings.worm_root_dir
    cases: dict[str, dict[str, object]] = {
        "same": {"derived_artifacts_dir": root},
        "nested": {"derived_artifacts_dir": root / "generated"},
        "outer": {"derived_artifacts_dir": root.parent},
        "root": {"worm_root_dir": Path(root.anchor)},
        "device": {"worm_root_dir": root / "NUL"},
        "alternate": {"worm_root_dir": root / "x:stream"},
        "production": {"env": "production"},
        "gpu": {"device": "cuda"},
    }
    changes = cases[bad]
    with pytest.raises(custody.ConfigurationFailure):
        custody.EvidenceCustodyEngine(
            Settings.model_validate({**settings.model_dump(), **changes})
        )
    assert not root.exists()


def test_unsupported_backend(settings: Settings) -> None:
    with pytest.raises(custody.UnsupportedBackend):
        custody.EvidenceCustodyEngine(
            settings.model_copy(update={"storage_backend": "s3"})
        )
    assert not settings.worm_root_dir.exists()


def test_no_filename_or_declared_attribution(
    engine: custody.EvidenceCustodyEngine,
) -> None:
    record = engine.register_original(
        request(
            declared_platform="YouTube",
            declared_metadata={
                "filename": "VID-20261215-WA0012.mp4",
                "hdlr": "Telegram",
                "EXIF": "Instagram",
                "claim_type": "OBSERVED",
                "hop_count": 3,
                "authenticated": True,
            },
        ),
        BytesIO(ABC),
    )
    assert record.history.declared_platform == "YouTube"
    assert record.history.declaration_type == "DECLARED"
    assert record.history.platform_status == "UNKNOWN"
    assert record.history.hop_order is None and record.history.maximum_hops is None
    assert record.history.minimum_hops == 0


@pytest.mark.parametrize(
    "alteration", ["stored", "missing", "manifest", "corrupt_manifest", "claimed"]
)
def test_registry_and_integrity_gate(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    tmp_path: Path,
    alteration: str,
) -> None:
    registration = engine.register_original(request(), BytesIO(ABC))
    evidence = registration.evidence
    registry = EngineRegistry()
    registry.register(engine)
    with pytest.raises(RegistrationError):
        registry.register(engine)
    with pytest.raises(UnknownEngineError):
        registry.lookup("rank_24")
    assert registry.lookup(RankId.RANK_01) is engine
    ctx = ExecutionContext(
        case_id="case-1", run_id="run-1", device="cpu", seed=7, temp_dir=tmp_path
    )
    runner = Orchestrator(registry)
    success = runner.run("rank_01", evidence, ctx)
    assert (
        success.status is ExecutionStatus.OK
        and success.findings[0].provenance_sha256 == SHA
    )
    assert ResultEnvelope.model_validate_json(success.model_dump_json()) == success
    assert runner.run("rank_24", evidence, ctx).errors[0].code == "UNKNOWN_ENGINE"
    other = Mock()
    other.descriptor = engine.descriptor.model_copy(
        update={"rank_id": RankId.RANK_02, "engine_id": "next"}
    )
    registry.register(other)
    if alteration == "stored":
        original(settings).write_bytes(b"abb")
    elif alteration == "missing":
        original(settings).unlink()
    elif alteration == "claimed":
        evidence = evidence.model_copy(update={"sha3_512": "f" * 128})
    else:
        # Simulate out-of-band ledger corruption, not a production mutation API.
        with closing(sqlite3.connect(db_path(settings))) as db, db:
            db.execute("DROP TRIGGER records_no_update")
            if alteration == "manifest":
                db.execute("UPDATE records SET body=json_remove(body,'$.manifest')")
            else:
                db.execute(
                    "UPDATE records SET body=json_set(body,'$.manifest.chunks[0].sha256',?)",
                    ("a" * 64,),
                )
    results = runner.run_many(["rank_01", "rank_02"], evidence, ctx)
    assert len(results) == 1 and results[0].status is ExecutionStatus.INTEGRITY_FAILURE
    other.run.assert_not_called()
    assert str(tmp_path) not in results[0].model_dump_json()
    if alteration != "claimed":
        with pytest.raises(custody.IntegrityFailure):
            engine.register_derivative(derivative(), BytesIO(b"XYZ"))
        with pytest.raises(custody.IntegrityFailure):
            engine.register_original(request(), BytesIO(ABC))
        assert not list(settings.derived_artifacts_dir.glob("sha256/*/*/*"))


def test_sanitized_invalid_request(engine: custody.EvidenceCustodyEngine) -> None:
    invalid = request().model_copy(update={"case_id": "sensitive/invalid"})
    invalid_child = derivative().model_copy(update={"parent_sha256": "sensitive"})
    for action, value in (
        (engine.register_original, invalid),
        (engine.register_derivative, invalid_child),
    ):
        source = Mock()
        with pytest.raises(custody.InvalidRequest) as err:
            dispatch: Any = action
            dispatch(value, source)
        assert "sensitive" not in str(err.value)
        source.read.assert_not_called()


def test_immutable_root_pair(
    engine: custody.EvidenceCustodyEngine, settings: Settings, tmp_path: Path
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    engine.register_derivative(derivative(), BytesIO(b"XYZ"))
    with pytest.raises(custody.ConfigurationFailure):
        custody.EvidenceCustodyEngine(
            settings.model_copy(
                update={"derived_artifacts_dir": tmp_path / "different"}
            )
        )
    assert len(custody.EvidenceCustodyEngine(settings).derivatives("item-1")) == 1


def test_interruption_between_link_and_unlink(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class LostPower(BaseException):
        pass

    link = storage.os.link

    def stop_after_link(a: Path, b: Path) -> None:
        link(a, b)
        raise LostPower

    with monkeypatch.context() as mp:
        mp.setattr(storage.os, "link", stop_after_link)
        with pytest.raises(LostPower):
            engine.register_original(request(), BytesIO(ABC))
    target = original(settings)
    assert target.stat().st_nlink == 2
    inode = target.stat().st_ino
    restarted = custody.EvidenceCustodyEngine(settings)
    assert target.stat().st_nlink == 1 and not restarted.events("item-1")
    restarted.register_original(request(), BytesIO(ABC))
    assert target.stat().st_ino == inode and target.read_bytes() == ABC


def test_derivative_restart_and_parent_recheck(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine.register_original(request(), BytesIO(ABC))

    def interrupt(point: str) -> None:
        if point == "transaction":
            raise OSError("do not return this message")

    with monkeypatch.context() as mp:
        mp.setattr(engine, "_checkpoint", interrupt)
        with pytest.raises(custody.StorageFailure) as err:
            engine.register_derivative(derivative(), BytesIO(b"XYZ"))
    assert "do not return" not in str(err.value)
    restarted = custody.EvidenceCustodyEngine(settings)
    assert not restarted.derivatives("item-1") and len(restarted.events("item-1")) == 1
    restarted.register_derivative(derivative(), BytesIO(b"XYZ"))
    assert (
        len(restarted.derivatives("item-1")) == 1
        and len(restarted.events("item-1")) == 2
    )

    def corrupt(point: str) -> None:
        if point == "staged":
            original(settings).write_bytes(b"abb")

    monkeypatch.setattr(restarted, "_checkpoint", corrupt)
    with pytest.raises(custody.IntegrityFailure):
        restarted.register_derivative(
            derivative(derivative_id="second", idempotency_key="second"),
            BytesIO(b"123"),
        )
    assert len(list(settings.derived_artifacts_dir.glob("sha256/*/*/*"))) == 1


def test_root_redirection_rejected(settings: Settings, tmp_path: Path) -> None:
    import os

    target = tmp_path / "redirect"
    target.mkdir()
    root = settings.worm_root_dir
    if os.name == "nt":
        from importlib import import_module

        import_module("_winapi").CreateJunction(str(target), str(root))
    else:
        root.symlink_to(target, target_is_directory=True)
    try:
        with pytest.raises(custody.ConfigurationFailure):
            custody.EvidenceCustodyEngine(settings)
        assert not list(target.iterdir())
    finally:
        if os.name == "nt":
            root.rmdir()
        else:
            root.unlink()


def test_replayed_size_conflict_and_spoofed_stream(
    engine: custody.EvidenceCustodyEngine,
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    for payload in (b"", b"abc!"):
        with pytest.raises(custody.IdempotencyConflict):
            engine.register_original(request(), BytesIO(payload))
    source = Mock()
    source.seekable.return_value = False
    source.read.return_value = b"oversized"
    with pytest.raises(custody.IntegrityFailure):
        engine.register_original(
            request(idempotency_key="another", evidence_id="another"), source
        )
    assert not engine.events("another")


def test_chunk_ranges_with_matching_ids(settings: Settings) -> None:
    engine = custody.EvidenceCustodyEngine(
        Settings.model_validate(
            {
                **settings.model_dump(),
                "execution_policy": {"max_synthetic_input_bytes": MIB + 1},
            }
        )
    )
    manifest = engine.register_original(
        request(declared_size=MIB + 1), BytesIO(b"X" * (MIB + 1))
    ).manifest
    for offset in (MIB - 1, MIB + 1):
        raw = manifest.model_dump()
        part = raw["chunks"][1]
        part.update(offset=offset, chunk_id=f"{offset}:{part['sha256']}")
        with pytest.raises(ValidationError):
            custody.Manifest.model_validate(raw)


def test_outbox_and_sequence_constraints(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    with closing(sqlite3.connect(db_path(settings))) as db:
        assert db.execute("SELECT event_id FROM custody_outbox").fetchall() == [
            (engine.events("item-1")[0].event_id,)
        ]
        for sequence, previous in ((2, None), (3, engine.events("item-1")[0].event_id)):
            with pytest.raises(sqlite3.IntegrityError):
                db.execute(
                    "INSERT INTO events VALUES ('item-1',?,'other',?,'{}')",
                    (sequence, previous),
                )
            db.rollback()


@pytest.mark.parametrize(
    "change",
    [
        {"case_id": "another"},
        {"original_sha256": "a" * 64},
        {"actor_id": "another"},
        {"event_type": "CORRECTION"},
    ],
)
def test_receipt_linkage(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    tmp_path: Path,
    change: dict[str, str],
) -> None:
    sample = engine.register_original(request(), BytesIO(ABC)).evidence
    first = engine.events("item-1")[0]
    # Simulate a damaged fixture with a self-consistent hash but the wrong receipt.
    damaged = first.model_copy(update=change)
    with closing(sqlite3.connect(db_path(settings))) as db, db:
        db.execute("DROP TRIGGER events_no_update")
        db.execute(
            "UPDATE events SET event_id=?, body=?",
            (damaged.event_id, damaged.model_dump_json()),
        )
    ctx = ExecutionContext(
        case_id="case-1", run_id="run-1", device="cpu", seed=7, temp_dir=tmp_path
    )
    assert engine.run(sample, ctx).status is ExecutionStatus.INTEGRITY_FAILURE
    with pytest.raises(custody.IntegrityFailure):
        engine.events("item-1")
    with pytest.raises(custody.IntegrityFailure):
        engine.register_original(request(), BytesIO(ABC))


@pytest.mark.parametrize("fault", ["repeat", "orphan", "correction"])
def test_event_replay_rejects_unbound_entries(
    engine: custody.EvidenceCustodyEngine, settings: Settings, fault: str
) -> None:
    engine.register_original(request(), BytesIO(ABC))
    engine.register_derivative(derivative(), BytesIO(b"XYZ"))
    child = engine.events("item-1")[-1]
    if fault == "orphan":
        with closing(sqlite3.connect(db_path(settings))) as db, db:
            db.execute("DROP TRIGGER records_no_delete")
            db.execute("DELETE FROM records WHERE kind='derived'")
    else:
        extra = child.model_copy(
            update={
                "sequence": 3,
                "previous_sha256": child.event_id,
                "event_type": "CORRECTION"
                if fault == "correction"
                else child.event_type,
            }
        )
        with closing(sqlite3.connect(db_path(settings))) as db, db:
            db.execute(
                "INSERT INTO events VALUES(?,?,?,?,?)",
                ("item-1", 3, extra.event_id, child.event_id, extra.model_dump_json()),
            )
    with pytest.raises(custody.IntegrityFailure):
        engine.events("item-1")
    with pytest.raises(custody.IntegrityFailure):
        engine.derivatives("item-1")
    with pytest.raises(custody.IntegrityFailure):
        engine.correct("item-1", actor_id="alice", reason="must not extend")


@pytest.mark.parametrize("failure", ["unregistered", "exception", "wrong-result"])
def test_custody_gate_must_succeed(
    engine: custody.EvidenceCustodyEngine,
    tmp_path: Path,
    failure: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sample = engine.register_original(request(), BytesIO(ABC)).evidence
    ctx = ExecutionContext(
        case_id="case-1", run_id="run-1", device="cpu", seed=7, temp_dir=tmp_path
    )
    registry = EngineRegistry()
    if failure != "unregistered":
        registry.register(engine)
        if failure == "exception":
            monkeypatch.setattr(
                engine, "run", Mock(side_effect=RuntimeError("not verified"))
            )
        else:
            wrong = engine.run(sample, ctx).model_copy(
                update={"input_sha256": "f" * 64}
            )
            monkeypatch.setattr(engine, "run", Mock(return_value=wrong))
    next_engine = Mock()
    next_engine.descriptor = engine.descriptor.model_copy(
        update={"rank_id": RankId.RANK_02, "engine_id": "next"}
    )
    registry.register(next_engine)
    results = Orchestrator(registry).run_many(["rank_01", "rank_02"], sample, ctx)
    assert results[0].status is ExecutionStatus.ERROR
    next_engine.run.assert_not_called()
    assert len(results) == 1


def test_verified_snapshot(
    engine: custody.EvidenceCustodyEngine,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from doomslight_nsec.forensic_contracts import ClaimType, VerifiedEvidenceReader

    reader: VerifiedEvidenceReader = engine
    assert custody.ClaimType is ClaimType
    sample = engine.register_original(request(), BytesIO(ABC)).evidence
    real_open = Path.open
    modes = []

    def track(path: Path, *args: Any, **kwargs: Any) -> Any:
        if path == original(settings):
            modes.append(args[0] if args else kwargs["mode"])
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", track)
    before = db_path(settings).read_bytes()
    first = reader.read_verified(sample)
    assert first == ABC and type(first) is bytes
    assert reader.read_verified(sample) == ABC
    assert modes == ["rb", "rb"]
    assert db_path(settings).read_bytes() == before
    changes: list[dict[str, Any]] = [
        {"case_id": "other"},
        {"evidence_id": "missing"},
        {"storage_uri": "file:///outside"},
        {"sha3_512": "0" * 128},
        {"declared_metadata": {"extra": 1}},
    ]
    for change in changes:
        with pytest.raises(custody.IntegrityFailure):
            reader.read_verified(sample.model_copy(update=change))
    original(settings).write_bytes(b"abb")
    with pytest.raises(custody.IntegrityFailure):
        reader.read_verified(sample)
    assert first == ABC


def test_verified_ingestion_is_the_original_unattested_event(
    engine: custody.EvidenceCustodyEngine, settings: Settings
) -> None:
    evidence = engine.register_original(request(), BytesIO(ABC)).evidence
    first = engine.events(evidence.evidence_id)[0]
    engine.correct(evidence.evidence_id, actor_id="tester", reason="test")
    db = db_path(settings).read_bytes()
    data, stamp = engine.read_with_ingestion(evidence)
    assert data == ABC and db_path(settings).read_bytes() == db
    assert (stamp.event_id, stamp.occurred_at) == (first.event_id, NOW)
    assert (stamp.evidence_id, stamp.case_id, stamp.sha256) == ("item-1", "case-1", SHA)
    assert stamp.clock_basis == "LOCAL_UNATTESTED" and stamp.trusted_time is False
    with pytest.raises(ValidationError):
        type(stamp).model_validate({**stamp.model_dump(), "trusted_time": True})
    with pytest.raises(custody.IntegrityFailure):
        engine.read_with_ingestion(evidence.model_copy(update={"case_id": "different"}))
    original(settings).write_bytes(b"abd")
    with pytest.raises(custody.IntegrityFailure):
        engine.read_with_ingestion(evidence)
