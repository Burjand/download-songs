"""
processes.py - starting external programs (ffmpeg, deno, pip). The only
module that does; it handles two Windows quirks for everyone:

  - A program started from a window app flashes a black console window
    unless it is created with CREATE_NO_WINDOW.
  - A program inherits our standard input, output and error streams unless
    told otherwise. Ours may not exist (the app runs without a console) or
    may have been swapped out (as pytest does), and then Windows refuses to
    start the program ("The handle is invalid"). So a program never inherits
    them: its input is always empty, and any output the caller doesn't
    capture is thrown away (DEVNULL).
"""

import os
import subprocess

NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def run_quiet(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    """Run cmd and wait; capture its output; raise CalledProcessError if it fails.
    input=<bytes> sends data to the program (through a pipe, never our own input)."""
    if "input" not in kwargs:
        kwargs["stdin"] = subprocess.DEVNULL
    return subprocess.run(cmd, capture_output=True, check=True, creationflags=NO_WINDOW, **kwargs)


def start_quiet(cmd: list[str], **kwargs) -> subprocess.Popen:
    """Start cmd without waiting, e.g. to read its output line by line.
    Pass stdout=subprocess.PIPE (and stderr=...) for the output you want;
    the rest is thrown away."""
    kwargs.setdefault("stdout", subprocess.DEVNULL)
    kwargs.setdefault("stderr", subprocess.DEVNULL)
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, **kwargs)
