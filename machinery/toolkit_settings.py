r"""
toolkit_settings.py - paths, settings, requirement checks and log cleanup.

Deliberately light: it imports nothing outside Python's standard library, so
"songs download.py" can always start and tell you what is missing, even when
yt-dlp, numpy or mutagen are not installed yet.

Folder layout:
    <main folder>\
      songs download.py        the app
      README.txt, LEEME.txt    the manual, in English and in Spanish
      links.txt                your links (created on first start)
      music\                   your songs (name changeable in Options)
      machinery\               everything else:
        toolkit_settings.py, toolkit_core.py, toolkit_lang.py (English/Spanish
        texts), the command-line scripts, icon.png,
        and, created as needed: settings.json, downloaded.txt, playlist_archives\,
        failed.txt, lyrics_not_found.txt, logs\, temp\
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from toolkit_lang import T, language, set_language, windows_language

MACHINERY = Path(__file__).resolve().parent
ROOT = MACHINERY.parent

SETTINGS_FILE = MACHINERY / "settings.json"
ARCHIVE_FILE = MACHINERY / "downloaded.txt"
PLAYLIST_ARCHIVE_DIR = MACHINERY / "playlist_archives"
FAILED_FILE = MACHINERY / "failed.txt"
NOT_FOUND_FILE = MACHINERY / "lyrics_not_found.txt"
LOG_DIR = MACHINERY / "logs"
TEMP_DIR = MACHINERY / "temp"            # yt-dlp's work files; finished MP3s move to music\
ICON_FILE = MACHINERY / "icon.png"
README_FILE = ROOT / "README.txt"      # the manual in English
LEEME_FILE = ROOT / "LEEME.txt"        # the same manual in Spanish
LOG_KEEP_DAYS = 7

# ----------------------------------------------------------------------------
# Requirements
# ----------------------------------------------------------------------------
# (import name, pip name, what for)
PYTHON_PACKAGES = [
    ("yt_dlp", '"yt-dlp[default]"', "downloads from YouTube (also installs yt-dlp-ejs and mutagen)"),
    ("yt_dlp_ejs", '"yt-dlp[default]"', "solves YouTube's JavaScript challenges together with Deno"),
    ("mutagen", "mutagen", "reads and writes MP3 tags (names, lyrics)"),
    ("numpy", "numpy", "measures loudness to find the silence"),
    ("sv_ttk", "sv-ttk", "the Windows 11 look of the window"),
]
PIP_COMMAND = 'python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk'
PROGRAMS = [
    ("ffmpeg", "winget install --id Gyan.FFmpeg -e", "converts to MP3, cuts the silence"),
    ("deno", "winget install --id DenoLand.Deno -e", "JavaScript runtime yt-dlp needs for YouTube (2.3.0+)"),
]
DENO_MIN = (2, 3, 0)

_NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0  # no black console flashes


def missing_packages() -> list[tuple[str, str, str]]:
    """Python packages that are not installed (checked without importing them)."""
    return [p for p in PYTHON_PACKAGES if importlib.util.find_spec(p[0]) is None]


def program_problems() -> list[str]:
    """Human-readable problems with ffmpeg / Deno, empty if all is fine."""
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
                             timeout=15, creationflags=_NO_WINDOW).stdout
        match = re.search(r"deno (\d+)\.(\d+)\.(\d+)", out)
        return tuple(int(x) for x in match.groups()) if match else None
    except (OSError, subprocess.SubprocessError):
        return None


# ----------------------------------------------------------------------------
# Settings (machinery\settings.json)
# ----------------------------------------------------------------------------
DEFAULT_SETTINGS = {
    "music_folder": "music",            # final songs, next to "songs download.py"
    "links_file": "",                   # "" = links.txt next to "songs download.py"
    "name_format": "{artist} - {song}",  # or "{song}"
    "pause_min": 3,                     # random pause between downloads (seconds)
    "pause_max": 8,
    "add_pasted_links_to_file": False,
    "full_treatment_for_pasted": True,   # the "also trim and add lyrics" checkbox
    "silence_threshold_db": -50.0,
    "keep_before": 0.10,
    "keep_after": 0.50,
    "replace_existing_lyrics": False,
    "show_log": True,
    "language": "",                     # "en" or "es"; "" = follow Windows until chosen
}


def load_settings() -> dict:
    settings = dict(DEFAULT_SETTINGS)
    try:
        saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        settings.update({k: v for k, v in saved.items() if k in DEFAULT_SETTINGS})
    except (OSError, ValueError):
        pass  # no file yet, or damaged: defaults
    # Every script loads the settings first, so this sets the language everywhere.
    set_language(settings["language"] or windows_language())
    return settings


def save_settings(settings: dict) -> None:
    tmp = SETTINGS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SETTINGS_FILE)  # never leaves a half-written settings file


def manual_file() -> Path:
    """README.txt or LEEME.txt, whichever matches the current language."""
    preferred, other = (LEEME_FILE, README_FILE) if language() == "es" else (README_FILE, LEEME_FILE)
    return preferred if preferred.exists() or not other.exists() else other


def music_dir(settings: dict) -> Path:
    return ROOT / settings["music_folder"]


def links_path(settings: dict) -> Path:
    return Path(settings["links_file"]) if settings["links_file"] else ROOT / "links.txt"


# ----------------------------------------------------------------------------
# Logs
# ----------------------------------------------------------------------------
def cleanup_old_logs(days: int = LOG_KEEP_DAYS) -> int:
    """Delete log files older than `days` days. Returns how many were deleted."""
    if not LOG_DIR.exists():
        return 0
    cutoff = time.time() - days * 24 * 3600
    deleted = 0
    for log in LOG_DIR.glob("*.log"):
        try:
            if log.stat().st_mtime < cutoff:
                log.unlink()
                deleted += 1
        except OSError:
            pass  # e.g. open in an editor: try again next time
    return deleted


def new_log_path(task_name: str) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y-%m-%d %H-%M-%S")
    return LOG_DIR / f"{stamp} {task_name}.log"


load_settings()  # sets the language as soon as any script imports this module
