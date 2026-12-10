"""
requirements.py - what the app needs installed, and checks for it.

Checked without importing the packages, so a missing one gives a clear
message instead of an ImportError.
"""

import importlib.util
import re
import shutil
import subprocess

from .i18n import T
from .processes import NO_WINDOW

# (import name, pip name, what for). The "what for" texts are translated when shown.
PYTHON_PACKAGES = [
    ("yt_dlp", '"yt-dlp[default]"', "downloads from YouTube (also installs yt-dlp-ejs and mutagen)"),
    ("yt_dlp_ejs", '"yt-dlp[default]"', "solves YouTube's JavaScript challenges together with Deno"),
    ("mutagen", "mutagen", "reads and writes MP3 tags (names, lyrics)"),
    ("numpy", "numpy", "measures loudness to find the silence"),
    ("sv_ttk", "sv-ttk", "the Windows 11 look of the window"),
]
OPTIONAL_PACKAGES = {"sv_ttk"}  # only changes the look: the app works without it
PIP_COMMAND = 'python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk'

# (program, install command, what for)
PROGRAMS = [
    ("ffmpeg", "winget install --id Gyan.FFmpeg -e", "converts to MP3, cuts the silence"),
    ("deno", "winget install --id DenoLand.Deno -e", "JavaScript runtime yt-dlp needs for YouTube (2.3.0+)"),
]
DENO_MIN = (2, 3, 0)


def missing_packages() -> list[tuple[str, str, str]]:
    """Every Python package from PYTHON_PACKAGES that is not installed."""
    return [p for p in PYTHON_PACKAGES if importlib.util.find_spec(p[0]) is None]


def missing_required() -> list[tuple[str, str, str]]:
    """Like missing_packages(), without the optional ones."""
    return [p for p in missing_packages() if p[0] not in OPTIONAL_PACKAGES]


def program_problems() -> list[str]:
    """Human-readable problems with ffmpeg / Deno; empty if all is fine."""
    problems = []
    for name, install, purpose in PROGRAMS:
        if shutil.which(name) is None:
            problems.append(T("{name} not found ({purpose}). Install with:  {install}  "
                              "then close and reopen the app.",
                              name=name, purpose=T(purpose), install=install))
    if shutil.which("deno"):
        version = deno_version()
        if version and version < DENO_MIN:
            problems.append(T("Deno {version} is too old (needs 2.3.0+). "
                              "Update with:  winget upgrade --id DenoLand.Deno -e",
                              version=".".join(map(str, version))))
    return problems


def deno_version() -> tuple[int, ...] | None:
    try:
        out = subprocess.run(["deno", "--version"], capture_output=True, text=True,
                             timeout=15, creationflags=NO_WINDOW).stdout
        match = re.search(r"deno (\d+)\.(\d+)\.(\d+)", out)
        return tuple(int(x) for x in match.groups()) if match else None
    except (OSError, subprocess.SubprocessError):
        return None
