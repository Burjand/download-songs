"""
network.py - is the internet there?

The app needs the internet to download songs (YouTube), lyrics (LRCLIB)
and updates (PyPI). Before such a task the window asks reachable(); if the
answer is no, it explains the problem instead of starting a task that would
only fill the log with errors. Uses only Python's standard library.
"""

import socket

YOUTUBE = "www.youtube.com"
LYRICS = "lrclib.net"
UPDATES = "pypi.org"


def reachable(host: str, port: int = 443, timeout: float = 4.0) -> bool:
    """True if a connection to host can be opened right now (no data is sent)."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:  # no network, no DNS, blocked, timed out...
        return False
