"""Local append-only receipts. The write lock also serializes vault recovery."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import Literal

from .contracts import (
    ConfigurationFailure,
    CustodyEvent,
    CustodyFailure,
    DerivativeRecord,
    IdempotencyConflict,
    IntegrityFailure,
    Registration,
    StorageFailure,
    digest,
)
from .storage import ledger_path

_SCHEMA = """
CREATE TABLE IF NOT EXISTS storage_binding(
    singleton INTEGER PRIMARY KEY CHECK(singleton=1), pair TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS records(
    operation TEXT PRIMARY KEY, kind TEXT NOT NULL, identity TEXT NOT NULL,
    parent TEXT NOT NULL, content TEXT NOT NULL, body TEXT NOT NULL,
    UNIQUE(kind, identity)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS content_index ON records(kind, content);
CREATE INDEX IF NOT EXISTS parent_index ON records(parent, kind);
CREATE TABLE IF NOT EXISTS events(
    evidence TEXT NOT NULL, sequence INTEGER NOT NULL CHECK(sequence > 0),
    event_id TEXT NOT NULL UNIQUE, previous TEXT, body TEXT NOT NULL,
    PRIMARY KEY(evidence, sequence)
) WITHOUT ROWID;
CREATE VIEW IF NOT EXISTS custody_outbox AS SELECT event_id, body FROM events;
CREATE TRIGGER IF NOT EXISTS records_no_update BEFORE UPDATE ON records
BEGIN SELECT RAISE(ABORT, 'immutable registration'); END;
CREATE TRIGGER IF NOT EXISTS records_no_delete BEFORE DELETE ON records
BEGIN SELECT RAISE(ABORT, 'immutable registration'); END;
CREATE TRIGGER IF NOT EXISTS records_no_replace BEFORE INSERT ON records
WHEN EXISTS(SELECT 1 FROM records WHERE operation=NEW.operation
            OR (kind=NEW.kind AND identity=NEW.identity))
BEGIN SELECT RAISE(ABORT, 'duplicate registration'); END;
CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events
BEGIN SELECT RAISE(ABORT, 'append only'); END;
CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events
BEGIN SELECT RAISE(ABORT, 'append only'); END;
CREATE TRIGGER IF NOT EXISTS events_next BEFORE INSERT ON events
WHEN NEW.sequence != (SELECT coalesce(max(sequence),0)+1 FROM events
                       WHERE evidence=NEW.evidence)
  OR NEW.previous IS NOT (SELECT event_id FROM events WHERE evidence=NEW.evidence
                          ORDER BY sequence DESC LIMIT 1)
  OR EXISTS(SELECT 1 FROM events WHERE event_id=NEW.event_id)
  OR NOT EXISTS(SELECT 1 FROM records WHERE kind='original' AND identity=NEW.evidence)
BEGIN SELECT RAISE(ABORT, 'invalid custody sequence'); END;
"""


@contextmanager
def transaction(
    vault: Path, *, initialize_with: Path | None = None, read_only: bool = False
) -> Iterator[sqlite3.Connection]:
    try:
        path = ledger_path(vault)
        if not path.exists() and initialize_with is None:
            raise IntegrityFailure()
        target = path.as_uri() + "?mode=ro" if read_only else str(path)
        with closing(
            sqlite3.connect(target, isolation_level=None, uri=read_only)
        ) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA recursive_triggers=ON")
            if initialize_with is not None:
                db.executescript("BEGIN IMMEDIATE;\n" + _SCHEMA)
                pair = sha256(
                    b"\0".join(
                        os.fsencode(os.path.normcase(p))
                        for p in (vault, initialize_with)
                    )
                ).hexdigest()
                db.execute("INSERT OR IGNORE INTO storage_binding VALUES(1,?)", (pair,))
                if db.execute("SELECT pair FROM storage_binding").fetchone() != (pair,):
                    raise ConfigurationFailure()
            else:
                db.execute("BEGIN" if read_only else "BEGIN IMMEDIATE")
            yield db
            db.commit()
            # Closing without commit rolls back any interrupted transaction.
    except CustodyFailure:
        raise
    except Exception:  # noqa: BLE001 - sanitize errors at the caller stream and persistence boundary.
        raise StorageFailure() from None


def _chain(db: sqlite3.Connection, evidence: str) -> tuple[CustodyEvent, ...]:
    history: list[CustodyEvent] = []
    previous = None
    for seq, event_id, prior, payload in db.execute(
        "SELECT sequence,event_id,previous,body FROM events WHERE evidence=? ORDER BY sequence",
        (evidence,),
    ):
        try:
            event = CustodyEvent.model_validate_json(payload)
        except ValueError:
            raise IntegrityFailure() from None
        if (
            event.evidence_id != evidence
            or seq != len(history) + 1
            or event.sequence != seq
            or event.event_id != event_id
            or previous != prior
            or event.previous_sha256 != prior
        ):
            raise IntegrityFailure()
        history.append(event)
        previous = event_id
    return tuple(history)


def append(
    db: sqlite3.Connection,
    parent: Registration,
    now: datetime,
    actor: str,
    *,
    child: DerivativeRecord | None = None,
    correction: str | None = None,
) -> CustodyEvent:
    evidence = parent.evidence
    # A receipt can already be pending in this transaction. Check the
    # complete binding after INSERT and before permitting COMMIT.
    history = _chain(db, evidence.evidence_id)
    kind: Literal["DERIVATIVE_REGISTERED", "CORRECTION", "REGISTERED"] = (
        "DERIVATIVE_REGISTERED"
        if child
        else "CORRECTION"
        if correction is not None
        else "REGISTERED"
    )
    event = CustodyEvent(
        evidence_id=evidence.evidence_id,
        case_id=evidence.case_id,
        sequence=len(history) + 1,
        event_type=kind,
        actor_id=actor,
        occurred_at=now,
        original_sha256=evidence.sha256,
        reason=correction,
        idempotency_key=child.request.idempotency_key
        if child
        else parent.intake.idempotency_key,
        previous_sha256=history[-1].event_id if history else None,
        record_sha256=digest(child or parent),
    )
    db.execute(
        "INSERT INTO events VALUES(?,?,?,?,?)",
        (
            event.evidence_id,
            event.sequence,
            event.event_id,
            event.previous_sha256,
            event.model_dump_json(),
        ),
    )
    events(db, evidence.evidence_id)
    return event


def known(db: sqlite3.Connection, kind: str, content: str) -> bool:
    return (
        db.execute(
            "SELECT 1 FROM records WHERE kind=? AND content=?", (kind, content)
        ).fetchone()
        is not None
    )


def save(db: sqlite3.Connection, record: Registration | DerivativeRecord) -> None:
    if isinstance(record, Registration):
        identity = parent = record.evidence.evidence_id
        kind, key, content = (
            "original",
            record.intake.idempotency_key,
            record.evidence.sha256,
        )
    else:
        identity, parent = (
            record.request.derivative_id,
            record.request.parent_evidence_id,
        )
        kind, key, content = (
            "derived",
            record.request.idempotency_key,
            record.output_sha256,
        )
    db.execute(
        "INSERT INTO records VALUES(?,?,?,?,?,?)",
        (key, kind, identity, parent, content, record.model_dump_json()),
    )


def _record(
    db: sqlite3.Connection, kind: str, identity: str, key: str | None = None
) -> Registration | DerivativeRecord | None:
    row = db.execute(
        "SELECT operation,parent,content,body FROM records WHERE kind=? AND identity=?",
        (kind, identity),
    ).fetchone()
    if row is None:
        if db.execute("SELECT 1 FROM records WHERE operation=?", (key,)).fetchone():
            raise IdempotencyConflict()
        return None
    operation, parent, content, payload = row
    if key is not None and operation != key:
        raise IdempotencyConflict()
    record: Registration | DerivativeRecord
    try:
        if kind == "original":
            record = Registration.model_validate_json(payload)
            expected = (
                record.intake.idempotency_key,
                record.evidence.evidence_id,
                record.evidence.evidence_id,
                record.evidence.sha256,
            )
        else:
            record = DerivativeRecord.model_validate_json(payload)
            expected = (
                record.request.idempotency_key,
                record.request.derivative_id,
                record.request.parent_evidence_id,
                record.output_sha256,
            )
    except ValueError:
        raise IntegrityFailure() from None
    if expected != (operation, identity, parent, content):
        raise IntegrityFailure()
    return record


def _children(db: sqlite3.Connection, parent: str) -> dict[str, DerivativeRecord]:
    results: dict[str, DerivativeRecord] = {}
    for (identity,) in db.execute(
        "SELECT identity FROM records WHERE kind='derived' AND parent=? ORDER BY identity",
        (parent,),
    ):
        child = _record(db, "derived", identity)
        if not isinstance(child, DerivativeRecord):
            raise IntegrityFailure()
        results[child.request.idempotency_key] = child
    return results


def events(db: sqlite3.Connection, evidence: str) -> tuple[CustodyEvent, ...]:
    """Validate both the chain and its one-to-one links to committed receipts."""
    history = _chain(db, evidence)
    parent = _record(db, "original", evidence)
    children = _children(db, evidence)
    if parent is None and not history and not children:
        return ()
    if not isinstance(parent, Registration) or not history:
        raise IntegrityFailure()
    exhibit = parent.evidence
    if (
        parent.intake.evidence_id != evidence
        or parent.intake.case_id != exhibit.case_id
    ):
        raise IntegrityFailure()
    parent_digest = digest(parent)
    for event in history:
        if (
            event.original_sha256 != exhibit.sha256
            or event.case_id != exhibit.case_id
            or (event.sequence == 1) != (event.event_type == "REGISTERED")
            or (event.reason is not None) != (event.event_type == "CORRECTION")
        ):
            raise IntegrityFailure()
        if event.event_type == "DERIVATIVE_REGISTERED":
            child = children.pop(event.idempotency_key, None)
            if (
                child is None
                or event.record_sha256 != digest(child)
                or event.actor_id != child.request.actor_id
                or event.occurred_at != child.created_at
                or child.request.case_id != exhibit.case_id
                or child.request.parent_sha256 != exhibit.sha256
            ):
                raise IntegrityFailure()
        elif (
            event.record_sha256 != parent_digest
            or event.idempotency_key != parent.intake.idempotency_key
            or (event.sequence == 1 and event.actor_id != parent.intake.collector_id)
        ):
            raise IntegrityFailure()
    if children:
        raise IntegrityFailure()
    return history


def load(
    db: sqlite3.Connection, kind: str, identity: str, key: str | None = None
) -> Registration | DerivativeRecord | None:
    record = _record(db, kind, identity, key)
    if isinstance(record, Registration):
        events(db, identity)
    elif record is not None:
        events(db, record.request.parent_evidence_id)
    return record


def derivatives(db: sqlite3.Connection, parent: str) -> tuple[DerivativeRecord, ...]:
    events(db, parent)
    return tuple(_children(db, parent).values())
