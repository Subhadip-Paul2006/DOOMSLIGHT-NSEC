"""Synthetic Rank 01 custody -> Rank 12 offline extraction."""

from __future__ import annotations

import ast
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import sha3_512, sha256
from io import BytesIO
from pathlib import Path
from struct import pack_into
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pytest
from doomslight_nsec import (
    EngineRegistry,
    EvidenceDescriptor,
    ExecutionContext,
    Orchestrator,
    ResultEnvelope,
    Settings,
)
from doomslight_nsec import ExecutionStatus as Status
from doomslight_nsec.engines import evidence_custody_and_lineage as custody
from doomslight_nsec.engines import forensic_container_ingestion as intake
from doomslight_nsec.forensic_contracts import OriginalStreamProvider, ReadCursor
from pydantic import ValidationError

_HEADER = b'<doomslight-export version="1">'
_FOOTER = b"</doomslight-export>"
_NAME = "attachments/note.txt"
_TEXT = b"abc"


def record(path: str = _NAME, data: bytes = _TEXT, key: str = "note") -> bytes:
    return (
        f'<member id="{key}" path="{path}" size="{len(data)}" '
        f'sha256="{sha256(data).hexdigest()}" sha3_512="{sha3_512(data).hexdigest()}" />'
    ).encode()


def archive(
    entries: tuple[tuple[str | ZipInfo, bytes], ...],
    *,
    compression: int = 0,
) -> bytes:
    buf = BytesIO()
    with ZipFile(buf, "w", compression=compression, allowZip64=False) as z:
        for name, data in entries:
            z.writestr(name, data)
    return buf.getvalue()


def fixture(
    xml: bytes = _HEADER + record() + _FOOTER,
    entries: tuple[tuple[str, bytes], ...] = ((_NAME, _TEXT),),
) -> bytes:
    return archive((("report.xml", xml), *entries))


def register(
    reader: custody.EvidenceCustodyEngine, data: bytes, media: str = "unknown"
) -> EvidenceDescriptor:
    return reader.register_original(
        custody.IntakeRequest(
            case_id="case",
            evidence_id="exhibit",
            media_type=media,
            collector_id="lab",
            acquisition_method="generated",
            exhibit_label="synthetic.ufdr",
            source_description="synthetic test",
            party="test",
            declared_size=len(data),
            idempotency_key="sample",
        ),
        BytesIO(data),
    ).evidence


def run(
    settings: Settings, reader: OriginalStreamProvider, ev: object
) -> ResultEnvelope:
    registry = EngineRegistry()
    registry.register(intake.ForensicContainerIngestion(reader, settings))
    ctx = ExecutionContext(
        run_id="test",
        case_id="case",
        seed=2,
        device="cpu",
        temp_dir=settings.derived_artifacts_dir.parent,
    )
    return Orchestrator(registry).run("rank_12", ev, ctx)


def test_verified_original_to_independent_child(settings: Settings) -> None:
    source = fixture()
    reader = custody.EvidenceCustodyEngine(settings)
    ev = register(reader, source)
    result = run(settings, reader, ev)
    assert result.status is Status.OK, result.errors
    (finding,) = result.findings
    report = intake.ContainerContext.model_validate(finding.payload["report"])
    assert report.state == "EXTRACTED"
    assert report.parent_sha256 == ev.sha256
    assert report.parent_sha3_512 == ev.sha3_512
    assert report.extracted_count == 1
    (child,) = report.children
    assert child.path == _NAME
    assert child.parent_evidence_id == ev.evidence_id
    assert (
        child.sha256
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    assert (
        child.sha3_512
        == "b751850b1a57168a5693cd924b6b096e08f621827444f70d884f5d0240d2712e10e116e9192af3c91a7ec57647e3934057340b4cf408d5a56592f8274eec53f0"
    )
    out = settings.derived_artifacts_dir / str(finding.payload["artifact_directory"])
    assert (out / child.artifact_name).read_bytes() == _TEXT
    assert (out / "complete").is_file()
    assert reader.read_verified(ev) == source


def observe(
    settings: Settings, data: bytes, media: str = "unknown"
) -> tuple[ResultEnvelope, EvidenceDescriptor]:
    reader = custody.EvidenceCustodyEngine(settings)
    ev = register(reader, data, media)
    return run(settings, reader, ev), ev


def refusal(
    settings: Settings, data: bytes, state: str, reason: str, media: str = "unknown"
) -> ResultEnvelope:
    result, _ev = observe(settings, data, media)
    assert result.status is not Status.OK
    assert result.errors[0].code == state, result
    assert result.errors[0].details["reason"] == reason, result
    assert not list(settings.derived_artifacts_dir.glob(".ml09-*"))
    for finding in result.findings:
        report = intake.ContainerContext.model_validate(finding.payload["report"])
        assert report.extracted_count == 0 and not report.children
        assert finding.payload["artifact_directory"] is None
    return result


def test_unsupported_preserves_verified_identity(settings: Settings) -> None:
    data = archive((("vendor-unknown", b"unknown"),))
    rejected = refusal(settings, data, "UNSUPPORTED_FORMAT", "NO_ALLOWLISTED_REPORT")
    report = intake.ContainerContext.model_validate(
        rejected.findings[0].payload["report"]
    )
    assert (
        report.evidence_id == "exhibit"
        and report.parent_sha256 == sha256(data).hexdigest()
    )
    assert report.parent_sha3_512 == sha3_512(data).hexdigest()
    assert report.observed_format == "ZIP" and not report.supported


@pytest.mark.parametrize(
    ("data", "state", "reason"),
    [
        (b"no ZIP", "UNSUPPORTED_FORMAT", "UNKNOWN_CONTAINER"),
        (b"", "UNSUPPORTED_FORMAT", "UNKNOWN_CONTAINER"),
        (b"XRY\x00synthetic", "UNSUPPORTED_FORMAT", "UNKNOWN_CONTAINER"),
        (
            b"EVF\x09\x0d\x0a\xff\x00" + b"synthetic",
            "PARSER_UNAVAILABLE",
            "NO_APPROVED_EWF_PARSER",
        ),
        (b"PK\x03\x04", "MALFORMED_CONTAINER", "CENTRAL_DIRECTORY"),
        (fixture()[:-11], "MALFORMED_CONTAINER", "CENTRAL_DIRECTORY"),
        (archive(()), "NO_SUPPORTED_MEMBERS", "EMPTY_ZIP"),
        (fixture(_HEADER + _FOOTER, ()), "NO_SUPPORTED_MEMBERS", "NO_ATTACHMENTS"),
        (fixture(b"<vendor/>", ()), "UNSUPPORTED_FORMAT", "UNKNOWN_REPORT_PROFILE"),
        (
            archive((("report.xml", _HEADER + _FOOTER),), compression=ZIP_DEFLATED),
            "UNSUPPORTED_MEMBER",
            "COMPRESSION_METHOD",
        ),
    ],
    ids=[
        "extension-only",
        "empty-bytes",
        "opaque-xry",
        "ewf",
        "corrupt",
        "truncated",
        "empty-zip",
        "no-children",
        "other-xml",
        "deflate",
    ],
)
def test_format(settings: Settings, data: bytes, state: str, reason: str) -> None:
    refusal(settings, data, state, reason, "application/x-ufdr")


@pytest.mark.parametrize(
    "path",
    [
        "../fixture.txt",
        "attachments/../fixture.txt",
        "/fixture.txt",
        "C:/fixture.txt",
        "//server/share/fixture.txt",
        r"attachments\..\fixture.txt",
        "attachments//fixture.txt",
        "attachments/a.txt.",
        "attachments/CON.txt",
        "attachments/alt:stream.txt",
    ],
)
def test_path_refusal_precedes_archive_open(
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
) -> None:
    def forbid(*_args: object, **_kwargs: object) -> None:
        pytest.fail("metadata preflight must precede any payload")

    data = fixture(entries=((_NAME, _TEXT), (path, b"inert")))
    monkeypatch.setattr(ZipFile, "open", forbid)
    refusal(settings, data, "MALFORMED_CONTAINER", "UNSAFE_MEMBER_PATH")


@pytest.mark.parametrize(
    "entries",
    [
        ((_NAME, b"x"), (_NAME, b"x")),
        ((_NAME, b"x"), ("attachments/NOTE.txt", b"x")),
        ((_NAME, b"x"), ("attachments/note.txt/deep.txt", b"x")),
    ],
    ids=["duplicate", "case-alias", "ancestor"],
)
def test_path_aliases(
    settings: Settings, entries: tuple[tuple[str, bytes], ...]
) -> None:
    if entries[1][0].startswith(_NAME + "/"):
        data, reason = fixture(entries=entries), "FILE_ANCESTOR_COLLISION"
    elif entries[0][0] == entries[1][0]:
        with pytest.warns(UserWarning, match="Duplicate name"):
            data = fixture(entries=entries)
        reason = "DUPLICATE_OR_ALIASED_PATH"
    else:
        data, reason = fixture(entries=entries), "DUPLICATE_OR_ALIASED_PATH"
    refusal(settings, data, "MALFORMED_CONTAINER", reason)


@pytest.mark.parametrize("file_type", [stat.S_IFLNK, stat.S_IFIFO, stat.S_IFCHR])
def test_rejected_special_members(settings: Settings, file_type: int) -> None:
    spec = ZipInfo(_NAME)
    spec.create_system = 3
    spec.external_attr = (file_type | 0o600) << 16
    data = archive((("report.xml", _HEADER + record() + _FOOTER), (spec, _TEXT)))
    refusal(settings, data, "UNSUPPORTED_MEMBER", "SPECIAL_MEMBER")


def test_nul_original_filename(settings: Settings) -> None:
    data = fixture(entries=((_NAME, _TEXT), ("bad1.txt", b"inert")))
    data = data.replace(b"bad1.txt", b"bad\x00.txt")
    refusal(settings, data, "MALFORMED_CONTAINER", "UNSAFE_MEMBER_PATH")


def test_encrypted_flag_rejected_without_read(settings: Settings) -> None:
    data = bytearray(fixture())
    cdh = data.index(b"PK\x01\x02")
    pack_into("<H", data, cdh + 8, 1)
    refusal(settings, bytes(data), "UNSUPPORTED_MEMBER", "ENCRYPTED_MEMBER")


def test_bad_local_size(settings: Settings) -> None:
    data = bytearray(fixture())
    pack_into("<I", data, 18, 1)
    refusal(settings, bytes(data), "MALFORMED_CONTAINER", "LOCAL_METADATA_MISMATCH")


def test_bad_member_crc(settings: Settings) -> None:
    data = fixture().replace(_NAME.encode() + _TEXT, _NAME.encode() + b"abd", 1)
    refusal(settings, data, "MALFORMED_CONTAINER", "CORRUPT_ZIP")


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (
            fixture(entries=tuple((f"attachments/a{i}.txt", b"x") for i in range(32))),
            "MEMBER_DIRECTORY_LIMIT",
        ),
        (fixture(entries=((_NAME, b"x" * (128 * 1024 + 1)),)), "MEMBER_SIZE_LIMIT"),
        (
            fixture(
                entries=tuple(
                    (f"attachments/a{i}.txt", b"x" * (128 * 1024)) for i in range(3)
                )
            ),
            "TOTAL_SIZE_LIMIT",
        ),
        (fixture(entries=(("attachments/" + "a" * 150 + ".txt", b"x"),)), "PATH_LIMIT"),
        (fixture(entries=(("attachments/a/b/c/d/e/f/g.txt", b"x"),)), "PATH_LIMIT"),
        (
            archive((("report.xml", b"x" * 2048),), compression=ZIP_DEFLATED),
            "COMPRESSION_RATIO_LIMIT",
        ),
        (fixture(_HEADER + b" " * (16 * 1024) + _FOOTER), "REPORT_SIZE_LIMIT"),
        (
            fixture(
                _HEADER
                + b"".join(
                    record(key=str(i), path=f"attachments/a{i}.txt") for i in range(17)
                )
                + _FOOTER
            ),
            "REPORT_RECORD_LIMIT",
        ),
        (
            fixture(
                _HEADER + record().replace(b" />", b"><inner/></member>") + _FOOTER
            ),
            "REPORT_DEPTH_LIMIT",
        ),
        (
            fixture(
                _HEADER
                + record().replace(b" />", b' label="' + b"a" * 81 + b'" />')
                + _FOOTER
            ),
            "METADATA_STRING_LIMIT",
        ),
    ],
    ids=[
        "directory-count",
        "entry-size",
        "cumulative",
        "path-length",
        "path-depth",
        "ratio",
        "xml-size",
        "record-count",
        "xml-depth",
        "metadata-length",
    ],
)
def test_limits(settings: Settings, data: bytes, reason: str) -> None:
    refusal(settings, data, "LIMIT_EXCEEDED", reason)


@pytest.mark.parametrize(
    ("xml", "state", "reason"),
    [
        (_HEADER + b"<member" + _FOOTER, "MALFORMED_CONTAINER", "INVALID_XML"),
        (_HEADER + b"\xff" + _FOOTER, "MALFORMED_CONTAINER", "REPORT_ENCODING"),
        (
            b'<?xml version="1.0" encoding="ISO-8859-1"?>' + _HEADER + _FOOTER,
            "MALFORMED_CONTAINER",
            "REPORT_ENCODING",
        ),
        (
            b"<!DOCTYPE inert>" + _HEADER + _FOOTER,
            "MALFORMED_CONTAINER",
            "FORBIDDEN_XML_CONSTRUCT",
        ),
        (
            b'<!DOCTYPE inert [<!ENTITY small "fixture">]>' + _HEADER + _FOOTER,
            "MALFORMED_CONTAINER",
            "FORBIDDEN_XML_CONSTRUCT",
        ),
        (
            b'<!DOCTYPE inert SYSTEM "urn:synthetic:unresolvable">' + _HEADER + _FOOTER,
            "MALFORMED_CONTAINER",
            "FORBIDDEN_XML_CONSTRUCT",
        ),
        (
            b'<!DOCTYPE inert [<!ENTITY small "fixture">]>'
            + _HEADER
            + b"&small;&small;"
            + _FOOTER,
            "MALFORMED_CONTAINER",
            "FORBIDDEN_XML_CONSTRUCT",
        ),
        (_HEADER + b"<inert />" + _FOOTER, "MALFORMED_RECORD", "UNKNOWN_RECORD"),
        (
            _HEADER + record(path="attachments/not-present.txt") + _FOOTER,
            "MALFORMED_RECORD",
            "MISSING_REFERENCED_MEMBER",
        ),
        (
            _HEADER + record(path="attachments/NOTE.txt") + _FOOTER,
            "MALFORMED_RECORD",
            "MISSING_REFERENCED_MEMBER",
        ),
        (
            _HEADER + record(path="../note.txt") + _FOOTER,
            "MALFORMED_RECORD",
            "RECORD_PATH",
        ),
        (
            _HEADER + record().replace(b'size="3"', b'size="x"') + _FOOTER,
            "MALFORMED_RECORD",
            "RECORD_VALUE",
        ),
        (
            _HEADER + record().replace(b'size="3"', b'size="4"') + _FOOTER,
            "MALFORMED_RECORD",
            "DECLARED_SIZE_MISMATCH",
        ),
        (
            _HEADER + record().replace(b"ba7816bf", b"qa7816bf") + _FOOTER,
            "MALFORMED_RECORD",
            "RECORD_VALUE",
        ),
        (
            _HEADER + record() + record(path="attachments/another.txt") + _FOOTER,
            "MALFORMED_RECORD",
            "DUPLICATE_RECORD",
        ),
        (
            _HEADER + record(data=b"abd") + _FOOTER,
            "INTEGRITY_FAILURE",
            "CHILD_DIGEST_DISCREPANCY",
        ),
        (_HEADER + _FOOTER, "MALFORMED_RECORD", "UNREFERENCED_MEMBER"),
    ],
    ids=[
        "unclosed",
        "invalid-utf8",
        "wrong-encoding",
        "doctype",
        "entity",
        "external",
        "expansion",
        "unknown-record",
        "missing",
        "case-mismatch",
        "unsafe-record",
        "bad-number",
        "size-mismatch",
        "bad-digest",
        "duplicate-id",
        "digest-mismatch",
        "unreferenced",
    ],
)
def test_report_refusals(
    settings: Settings, xml: bytes, state: str, reason: str
) -> None:
    refusal(settings, fixture(xml), state, reason)


@pytest.mark.parametrize(
    ("data", "reason"),
    [(archive(()), "NESTED_ARCHIVE"), (b"\x00", "NON_TEXT_ATTACHMENT")],
    ids=["nested", "binary"],
)
def test_nested_and_non_text_refused(
    settings: Settings, data: bytes, reason: str
) -> None:
    refusal(
        settings,
        fixture(_HEADER + record(data=data) + _FOOTER, ((_NAME, data),)),
        "UNSUPPORTED_MEMBER",
        reason,
    )


class InstrumentedReader:
    """Public stream double for negative gates, never a substitute for custody in success tests."""

    def __init__(self, data: tuple[bytes, ...]) -> None:
        self.data = data
        self.calls = 0
        self.requests: list[int] = []

    @contextmanager
    def open_reader(self, evidence: EvidenceDescriptor) -> Iterator[ReadCursor]:
        self.calls += 1
        raw = self.data[min(self.calls, len(self.data)) - 1]
        cursor = BytesIO(raw)
        owner = self

        class Cursor:
            def read(self, size: int, /) -> bytes:
                owner.requests.append(size)
                return cursor.read(size)

        with cursor:
            yield Cursor()


@pytest.mark.parametrize("field", ["sha256", "sha3_512", "absent", "short"])
def test_parent_fails_before_parser(
    settings: Settings,
    field: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data = fixture()
    custody_reader = custody.EvidenceCustodyEngine(settings)
    ev = register(custody_reader, data)

    def forbid(*_args: object, **_kwargs: object) -> None:
        pytest.fail("parser reached before independent byte verification")

    monkeypatch.setattr(intake, "central", forbid)
    reader = InstrumentedReader((data[:-1] if field == "short" else data,))
    injected: object = ev
    if field == "sha256":
        injected = ev.model_copy(
            update={"sha256": "0" * 64, "storage_uri": "urn:sha256:" + "0" * 64}
        )
    elif field == "sha3_512":
        injected = ev.model_copy(update={"sha3_512": "0" * 128})
    elif field == "absent":
        malformed = ev.model_dump()
        malformed.pop("sha3_512")
        injected = malformed
    result = run(settings, reader, injected)
    assert result.errors[0].code == (
        "MALFORMED_INPUT" if field == "absent" else "INTEGRITY_FAILURE"
    )
    assert reader.calls == (0 if field == "absent" else 1)
    assert not result.findings


def test_post_stage_original_refixity_required(settings: Settings) -> None:
    data = fixture()
    ev = register(custody.EvidenceCustodyEngine(settings), data)
    reader = InstrumentedReader((data, data[:-1] + b"x"))
    result = run(settings, reader, ev)
    assert result.status is Status.INTEGRITY_FAILURE
    assert result.errors[0].details["reason"] == "PARENT_FIXITY"
    assert reader.calls == 2 and all(0 < size <= 16384 for size in reader.requests)
    assert not result.findings
    assert not list(settings.derived_artifacts_dir.glob(".ml09-*"))


def test_late_failure_cleans_only_invocation(settings: Settings) -> None:
    a, b = "attachments/a.txt", "attachments/b.txt"
    data = fixture(
        _HEADER + record(a, b"abc", "a") + record(b, b"abc", "b") + _FOOTER,
        ((a, b"abc"), (b, b"abd")),
    )
    reader = custody.EvidenceCustodyEngine(settings)
    ev = register(reader, data)
    old = settings.derived_artifacts_dir / ".ml09-preexisting"
    old.mkdir()
    marker = old / "complete"
    sentinel = old / "preserve"
    marker.write_text("existing", encoding="utf-8")
    sentinel.write_text("old", encoding="utf-8")
    result = run(settings, reader, ev)
    assert result.errors[0].details["reason"] == "CHILD_DIGEST_DISCREPANCY"
    assert result.errors[0].details["record"] == 2
    assert list(settings.derived_artifacts_dir.glob(".ml09-*")) == [old]
    assert sentinel.read_text(encoding="utf-8") == "old"
    assert marker.read_text(encoding="utf-8") == "existing"
    assert reader.read_verified(ev) == data


def test_readback_checks_actual_staged_bytes(
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from doomslight_nsec.engines._container_intake.contracts import Pair
    from doomslight_nsec.engines._container_intake.staging import Stage

    verify = Stage.verify

    def changed(stage: Stage, name: str, expected: Pair, deadline: float) -> None:
        (path,) = stage.path.glob("*.txt")
        with path.open("r+b") as stream:
            stream.write(b"x")
        # Pass intact declared pair to the real independent verification.
        verify(stage, name, expected, deadline)

    monkeypatch.setattr(Stage, "verify", changed)
    refusal(settings, fixture(), "INTEGRITY_FAILURE", "CHILD_READBACK_FIXITY")


def test_reparse_guard_before_staging(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    np = Path.lstat
    reader = custody.EvidenceCustodyEngine(settings)
    ev = register(reader, fixture())
    writes = list(settings.derived_artifacts_dir.iterdir())

    def lstat(path: Path) -> object:
        observed = np(path)
        if path == settings.derived_artifacts_dir:
            from types import SimpleNamespace

            return SimpleNamespace(st_mode=observed.st_mode, st_file_attributes=0x400)
        return observed

    monkeypatch.setattr(Path, "lstat", lstat)
    result = run(settings, reader, ev)
    monkeypatch.undo()
    assert result.errors[0].details["reason"] == "UNSAFE_DIRECTORY"
    assert list(settings.derived_artifacts_dir.iterdir()) == writes


def test_repeat_has_stable_context_and_distinct_receipts(settings: Settings) -> None:
    paths = ("attachments/z.txt", "attachments/a.txt")
    report_bytes = (
        _HEADER + record(paths[0], key="z") + record(paths[1], key="a") + _FOOTER
    )
    data = fixture(report_bytes, tuple((p, _TEXT) for p in paths))
    reader = custody.EvidenceCustodyEngine(settings)
    ev = register(reader, data)
    x, y = (run(settings, reader, ev).findings[0] for _ in range(2))
    assert x.payload["artifact_directory"] != y.payload["artifact_directory"]
    assert x.payload["report"] == y.payload["report"]
    report = intake.ContainerContext.model_validate(x.payload["report"])
    assert [r.path for r in report.children] == sorted(paths)
    assert all(r.label is None and r.label_source is None for r in report.children)
    assert "blake3" not in report.deterministic_canonical_json().decode().lower()
    assert reader.read_verified(ev) == data
    with pytest.raises(ValidationError, match="frozen"):
        report.state = "MALFORMED_CONTAINER"


def test_no_network_subprocess_or_cross_rank_dependencies() -> None:
    owner = Path(intake.__file__ or "")
    for p in (owner, *sorted((owner.parent / "_container_intake").glob("*.py"))):
        tree = ast.parse(p.read_bytes())
        imports = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        } | {
            node.module.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module
        }
        assert not imports & {
            "subprocess",
            "socket",
            "http",
            "urllib",
            "requests",
            "httpx",
            "dotenv",
            "sqlite3",
            "evidence_custody_and_lineage",
            "_custody",
            "container_provenance_graph",
        }
        assert not any(
            isinstance(node, ast.Attribute)
            and node.attr in ("environ", "getenv", "system")
            for node in ast.walk(tree)
        )
