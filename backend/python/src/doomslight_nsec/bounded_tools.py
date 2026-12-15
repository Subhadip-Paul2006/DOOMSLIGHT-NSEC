"""Bounded, offline media transport to explicitly trusted local tools."""

from __future__ import annotations

import os
import stat
import subprocess
import threading
import time
from enum import StrEnum
from pathlib import Path
from typing import BinaryIO


class Failure(StrEnum):
    TOOL_NOT_CONFIGURED = "TOOL_NOT_CONFIGURED"
    TOOL_NOT_FOUND = "TOOL_NOT_FOUND"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    TIMEOUT = "TIMEOUT"
    TOOL_ERROR = "TOOL_ERROR"
    OUTPUT_LIMIT = "OUTPUT_LIMIT"
    DIAGNOSTIC = "DIAGNOSTIC"


class ToolError(Exception):
    def __init__(self, reason: Failure) -> None:
        self.reason = reason
        super().__init__(reason.value)


STDOUT_CAP = 256 * 1024
STDERR_CAP = 16 * 1024


def resolve_tool(tool: str, configured: str | None) -> Path:
    """No PATH lookup, links, mapped shares, scripts masquerading as .cmd, or arguments."""
    if (
        not configured
        or configured.startswith("\\")
        or configured.replace("\\", "/").startswith("//")
        or "\x00" in configured
    ):
        raise ToolError(Failure.TOOL_NOT_CONFIGURED)
    path = Path(configured)
    expected = tool + (".exe" if os.name == "nt" else "")
    if (
        not path.is_absolute()
        or path.name != expected
        or any(
            part.endswith((".", " ")) or ":" in part or "\\" in part
            for part in path.parts[1:]
        )
    ):
        raise ToolError(Failure.TOOL_NOT_CONFIGURED)
    if os.name == "nt":
        import ctypes

        if (
            len(path.drive) != 2
            or path.drive[1] != ":"
            or ctypes.windll.kernel32.GetDriveTypeW(path.anchor) != 3
        ):
            raise ToolError(Failure.TOOL_NOT_CONFIGURED)
    try:
        for part in (*reversed(path.parents), path):
            info = part.lstat()
            if (
                stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0)
                & stat.FILE_ATTRIBUTE_REPARSE_POINT
            ):
                raise ToolError(Failure.TOOL_NOT_CONFIGURED)
        if not stat.S_ISREG(info.st_mode):
            raise ToolError(Failure.TOOL_NOT_CONFIGURED)
        if not os.access(path, os.X_OK):
            raise ToolError(Failure.PERMISSION_DENIED)
    except FileNotFoundError:
        raise ToolError(Failure.TOOL_NOT_FOUND) from None
    except PermissionError:
        raise ToolError(Failure.PERMISSION_DENIED) from None
    except OSError:
        raise ToolError(Failure.TOOL_NOT_CONFIGURED) from None
    return path


def _environment() -> dict[str, str]:
    env = {"LC_ALL": "C"}
    if os.name == "nt":
        import ctypes

        buffer = ctypes.create_unicode_buffer(32768)
        if (
            not 0
            < ctypes.windll.kernel32.GetWindowsDirectoryW(buffer, len(buffer))
            < len(buffer)
        ):
            raise ToolError(Failure.TOOL_ERROR)
        env["SystemRoot"] = buffer.value
    return env


def run_tool(
    executable: Path,
    arguments: tuple[str, ...],
    data: bytes | None,
    *,
    timeout: float,
    reject_stderr: bool = False,
) -> bytes:
    """None selects DEVNULL; never buffer unconstrained diagnostics.

    This bounds direct trusted child processes, not a sandbox for arbitrary binaries.
    """
    if not 0 < timeout <= 10:
        raise ToolError(Failure.TIMEOUT)
    deadline = time.monotonic() + timeout
    try:
        child = subprocess.Popen(
            [str(executable), *arguments],
            shell=False,
            env=_environment(),
            cwd=executable.parent,
            stdin=subprocess.DEVNULL if data is None else subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            close_fds=True,
        )
    except FileNotFoundError:
        raise ToolError(Failure.TOOL_NOT_FOUND) from None
    except PermissionError:
        raise ToolError(Failure.PERMISSION_DENIED) from None
    except OSError:
        raise ToolError(Failure.TOOL_ERROR) from None
    assert child.stdout is not None and child.stderr is not None
    diagnostic = threading.Event()
    output = bytearray()
    exceeded = threading.Event()
    failed = threading.Event()

    def stop() -> None:
        if child.poll() is None:
            try:
                child.kill()
            except ProcessLookupError:
                pass

    def feed(pipe: BinaryIO) -> None:
        with pipe:
            try:
                assert data is not None
                remaining = memoryview(data)
                while remaining:
                    count = pipe.write(remaining[:65536])
                    if not count:
                        raise OSError
                    remaining = remaining[count:]
            except BrokenPipeError:
                # A header-only reader can finish before consuming the entire object.
                return
            except OSError:
                failed.set()
                stop()

    def drain(pipe: BinaryIO, limit: int, capture: bool) -> None:
        with pipe:
            try:
                while True:
                    chunk = pipe.read(min(limit + 1, 16384))
                    if not chunk:
                        return
                    limit -= len(chunk)
                    if limit < 0:
                        exceeded.set()
                        stop()
                        return
                    if capture:
                        output.extend(chunk)
                    else:
                        diagnostic.set()
            except OSError:
                failed.set()
                stop()

    workers = [
        threading.Thread(
            name="media-out",
            target=drain,
            args=(child.stdout, STDOUT_CAP, True),
            daemon=True,
        ),
        threading.Thread(
            name="media-err",
            target=drain,
            args=(child.stderr, STDERR_CAP, False),
            daemon=True,
        ),
    ]
    streams = [child.stdout, child.stderr]
    if child.stdin is not None:
        streams.append(child.stdin)
        workers.append(
            threading.Thread(
                name="media-in", target=feed, args=(child.stdin,), daemon=True
            )
        )
    try:
        for worker in workers:
            worker.start()
        code = child.wait(timeout=max(0, deadline - time.monotonic()))
    except subprocess.TimeoutExpired:
        raise ToolError(Failure.TIMEOUT) from None
    finally:
        stop()
        child.wait(timeout=1)
        cleanup = time.monotonic() + 1
        for worker, stream in zip(workers, streams, strict=True):
            if worker.ident is not None:
                worker.join(max(0, cleanup - time.monotonic()))
            else:
                stream.close()
    if any(worker.is_alive() for worker in workers):
        raise ToolError(Failure.TIMEOUT)
    if exceeded.is_set():
        raise ToolError(Failure.OUTPUT_LIMIT)
    if code or failed.is_set():
        raise ToolError(Failure.TOOL_ERROR)
    if reject_stderr and diagnostic.is_set():
        raise ToolError(Failure.DIAGNOSTIC)
    return bytes(output)
