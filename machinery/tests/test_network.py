"""Is the internet there? (network.py). No real connection is ever opened here."""

import socket

from machinery.network import reachable as real_reachable  # imported before conftest replaces it


class FakeConnection:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_reachable_when_a_connection_opens(monkeypatch):
    opened = []
    monkeypatch.setattr(socket, "create_connection", lambda address, timeout: opened.append(address) or FakeConnection())
    assert real_reachable("example.test") is True
    assert opened == [("example.test", 443)]


def test_not_reachable_without_network(monkeypatch):
    def fail(address, timeout):
        raise socket.gaierror("no DNS")   # what happens without internet
    monkeypatch.setattr(socket, "create_connection", fail)
    assert real_reachable("example.test") is False

    def timeout(address, timeout):
        raise TimeoutError()
    monkeypatch.setattr(socket, "create_connection", timeout)
    assert real_reachable("example.test") is False
