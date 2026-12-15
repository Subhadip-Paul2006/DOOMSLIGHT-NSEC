"""CMMS compatibility layer over the shared bounded media process boundary."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Protocol

from ... import bounded_tools
from ...bounded_tools import STDERR_CAP, STDOUT_CAP
from .contracts import Reason, Tool, ToolFailure

__all__ = [
    "STDERR_CAP",
    "STDOUT_CAP",
    "Runner",
    "resolve_tool",
    "run_tool",
    "subprocess",
]


class Runner(Protocol):
    def __call__(
        self, executable: Path, arguments: tuple[str, ...], data: bytes
    ) -> bytes: ...


def resolve_tool(tool: Tool, configured: str | None) -> Path:
    try:
        return bounded_tools.resolve_tool(tool.value, configured)
    except bounded_tools.ToolError as exc:
        if exc.reason is bounded_tools.Failure.PERMISSION_DENIED:
            raise ToolFailure(Reason.TOOL_NOT_CONFIGURED) from None
        raise ToolFailure(Reason(exc.reason.value)) from None


def run_tool(
    executable: Path, arguments: tuple[str, ...], data: bytes, *, timeout: float = 5.0
) -> bytes:
    if not 0 < timeout <= 5:
        raise ToolFailure(Reason.TIMEOUT)
    try:
        return bounded_tools.run_tool(executable, arguments, data, timeout=timeout)
    except bounded_tools.ToolError as exc:
        if exc.reason is bounded_tools.Failure.PERMISSION_DENIED:
            raise ToolFailure(Reason.TOOL_ERROR) from None
        raise ToolFailure(Reason(exc.reason.value)) from None
