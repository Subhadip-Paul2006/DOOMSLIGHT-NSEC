"""Offline-only fixtures: no ambient configuration or external services."""

from __future__ import annotations

import socket
from pathlib import Path
from typing import Never

import pytest
from doomslight_nsec import Settings


@pytest.fixture(autouse=True)
def offline_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def block(*args: object, **kwargs: object) -> Never:
        pytest.fail("outbound network access is forbidden", pytrace=False)

    for name in (
        "create_connection",
        "getaddrinfo",
        "gethostbyname",
        "gethostbyname_ex",
        "gethostbyaddr",
        "getnameinfo",
    ):
        monkeypatch.setattr(socket, name, block)
    for name in ("connect", "connect_ex", "sendto", "send", "sendall", "sendmsg"):
        if hasattr(socket.socket, name):
            monkeypatch.setattr(socket.socket, name, block)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings.for_offline_tests(tmp_path)
