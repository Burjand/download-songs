r"""
paths.py - where every file and folder lives. The only place that knows.

The ZIP version (and the code repo) keeps everything in one folder:

    <main folder>\
        songs download.pyw     the app (a tiny launcher)
        README.md, LEEME.md    the manual, in English and in Spanish
        links.txt              the user's links (created on first start)
        music\                 the songs (name set in Options: see settings.py)
        bin\                   ffmpeg, ffprobe and Deno: only in the ZIP of a
                               release (the code itself doesn't carry them)
        machinery\             this package
            assets\icon.png, icon.ico
            data\              created as needed, personal, never committed:
                settings.json, downloaded.txt, playlist_archives\,
                failed.txt, lyrics_not_found.txt, logs\, temp\

The Windows installer puts the program in AppData\Local\Programs\Songs download
and writes "installed.json" next to "songs download.pyw", which moves the
personal parts somewhere the user can find them:

    "library"   links.txt and music\  (default: Music\Songs download)
    "data"      what data\ holds above (AppData\Local\Songs download)
    "programs"  the ffmpeg and Deno that come with the installer

Code that writes into data\ creates the folder first (it doesn't exist in a
fresh copy of the app).

Other modules read these as  paths.NAME  when they need them, never with
"from .paths import NAME": that way the tests can point every location at a
temporary folder (see tests/conftest.py) and never touch real songs or data.
"""

import json
from pathlib import Path
from typing import NamedTuple

PACKAGE = Path(__file__).resolve().parent   # machinery\
APP_DIR = PACKAGE.parent                     # where "songs download.pyw" is
INSTALL_FILE = APP_DIR / "installed.json"    # only in the installed version


class Locations(NamedTuple):
    root: Path         # links.txt and the music folder
    data: Path         # settings, download records, logs
    programs: Path     # ffmpeg, ffprobe and Deno, if the app brings them
    installed: bool    # True for the installed version, False for the ZIP version


def locations(install_file: Path) -> Locations:
    """Where things are. Without a (readable) install file: the one-folder
    layout of the ZIP version."""
    app_dir = install_file.parent
    try:
        info = json.loads(install_file.read_text(encoding="utf-8-sig"))  # -sig: the installer may add a BOM
        return Locations(Path(info["library"]), Path(info["data"]), Path(info["programs"]), True)
    except (OSError, ValueError, KeyError, TypeError):
        return Locations(app_dir, app_dir / "machinery" / "data", app_dir / "bin", False)


ROOT, DATA, PROGRAMS_DIR, INSTALLED = locations(INSTALL_FILE)

# Where the user's links and songs are
DEFAULT_LINKS_FILE = ROOT / "links.txt"

# Shipped with the code
README_FILE = APP_DIR / "README.md"          # the manual in English (also the GitHub page)
LEEME_FILE = APP_DIR / "LEEME.md"            # the same manual in Spanish
ICON_FILE = PACKAGE / "assets" / "icon.png"

# Created at run time
SETTINGS_FILE = DATA / "settings.json"
ARCHIVE_FILE = DATA / "downloaded.txt"             # single songs already downloaded
PLAYLIST_ARCHIVE_DIR = DATA / "playlist_archives"  # the same, one file per playlist
FAILED_FILE = DATA / "failed.txt"                  # links that failed in the last run
NOT_FOUND_FILE = DATA / "lyrics_not_found.txt"     # songs without lyrics after the last run
LOG_DIR = DATA / "logs"
TEMP_DIR = DATA / "temp"                           # yt-dlp's work files; finished MP3s move to music\
