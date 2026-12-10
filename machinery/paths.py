r"""
paths.py - where every file and folder lives. The only place that knows.

    <main folder>\
        songs download.pyw     the app (a tiny launcher)
        README.md, LEEME.md    the manual, in English and in Spanish
        links.txt              the user's links (created on first start)
        music\                 the songs (name set in Options: see settings.py)
        machinery\             this package
            assets\icon.png
            data\              created as needed, personal, never committed:
                settings.json, downloaded.txt, playlist_archives\,
                failed.txt, lyrics_not_found.txt, logs\, temp\

Code that writes into data\ creates the folder first (it doesn't exist in a
fresh copy of the app).

Other modules read these as  paths.NAME  when they need them, never with
"from .paths import NAME": that way the tests can point every location at a
temporary folder (see tests/conftest.py) and never touch real songs or data.
"""

from pathlib import Path

PACKAGE = Path(__file__).resolve().parent   # machinery\
ROOT = PACKAGE.parent                        # the main folder

# Next to the app
DEFAULT_LINKS_FILE = ROOT / "links.txt"
README_FILE = ROOT / "README.md"             # the manual in English (also the GitHub page)
LEEME_FILE = ROOT / "LEEME.md"               # the same manual in Spanish

# Shipped with the code
ICON_FILE = PACKAGE / "assets" / "icon.png"

# Created at run time
DATA = PACKAGE / "data"
SETTINGS_FILE = DATA / "settings.json"
ARCHIVE_FILE = DATA / "downloaded.txt"             # single songs already downloaded
PLAYLIST_ARCHIVE_DIR = DATA / "playlist_archives"  # the same, one file per playlist
FAILED_FILE = DATA / "failed.txt"                  # links that failed in the last run
NOT_FOUND_FILE = DATA / "lyrics_not_found.txt"     # songs without lyrics after the last run
LOG_DIR = DATA / "logs"
TEMP_DIR = DATA / "temp"                           # yt-dlp's work files; finished MP3s move to music\
