"""
helpers.py - small utilities for the window.
"""

import os
import subprocess
from pathlib import Path


def shorten(text: str, limit: int = 70) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def open_folder(path: Path) -> None:
    """Open a folder in File Explorer (created first, so it never fails)."""
    path.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        os.startfile(path)
    else:
        subprocess.Popen(["xdg-open", str(path)])


def open_document(path: Path) -> None:
    """Open a file with its usual program. Windows may have no program set for
    .md files: then Notepad opens it (Markdown is readable as plain text)."""
    if os.name != "nt":
        subprocess.Popen(["xdg-open", str(path)])
        return
    try:
        os.startfile(path)
    except OSError:
        subprocess.Popen(["notepad.exe", str(path)])
