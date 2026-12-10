"""
processes.py - running external programs (ffmpeg, deno, pip) quietly.

On Windows, a program started from a window app flashes a black console
window unless it is created with CREATE_NO_WINDOW.
"""

import os
import subprocess

NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def run_quiet(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    """Run cmd, capture its output, raise CalledProcessError if it fails."""
    return subprocess.run(cmd, capture_output=True, check=True, creationflags=NO_WINDOW, **kwargs)
