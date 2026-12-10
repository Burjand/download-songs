r"""
links.py - the links file and what each line in it means.

    https://www.youtube.com/watch?v=...         one song
    https://www.youtube.com/playlist?list=...   a playlist (gets its own folder)
    ? Artist - Song                             a search: the best YouTube match is downloaded
    # anything                                  a comment, ignored

Text after " #" is a comment too. When a search finds its song, the line is
replaced by the link it found, keeping the search as that kind of comment:

    https://www.youtube.com/watch?v=abc  # ? Artist - Song

so later runs download exactly that video instead of searching again.
"""

import os
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .. import paths

VIDEO_PATHS = ("/shorts/", "/live/", "/embed/")
SEARCH_MARK = "?"
_COMMENT_AFTER = re.compile(r"\s+#.*$")  # " # ..." at the end; a link never contains " #"


# ----------------------------------------------------------------------------
# Reading
# ----------------------------------------------------------------------------
def clean_line(line: str) -> str | None:
    """What a line asks for: a link, a "? search", or None (blank or comment).
    Links pasted without https:// get it added."""
    line = _COMMENT_AFTER.sub("", line.strip())
    if not line or line.startswith("#"):
        return None
    if is_search(line):
        return f"{SEARCH_MARK} {search_words(line)}"
    return line if "://" in line else "https://" + line


def read_links(path: Path) -> list[str]:
    """Every link and search in the file, skipping blank lines and comments."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()  # -sig: Notepad's BOM
    return [c for c in map(clean_line, lines) if c is not None]


def failed_links() -> list[str]:
    """The links (and searches) that failed in the last "Download list" run."""
    return read_links(paths.FAILED_FILE) if paths.FAILED_FILE.exists() else []


def is_search(line: str) -> bool:
    return line.strip().startswith(SEARCH_MARK)


def search_words(line: str) -> str:
    """ "?  Artist - Song " -> "Artist - Song" """
    return line.strip()[len(SEARCH_MARK):].strip()


# ----------------------------------------------------------------------------
# Writing
# ----------------------------------------------------------------------------
def add_link_to_file(url: str, path: Path, comment: str = "") -> bool:
    """Append url (with an optional " # comment") unless it's already there."""
    existing = read_links(path) if path.exists() else []
    if url in existing:
        return False
    text = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    line = f"{url}  # {comment}" if comment else url
    with path.open("a", encoding="utf-8") as f:
        f.write(("" if text.endswith("\n") or not text else "\n") + line + "\n")
    return True


def record_found_link(path: Path, search: str, url: str) -> bool:
    """Replace the first line asking for `search` by the link it found, keeping
    the search as a comment. False if the line isn't in the file any more."""
    if not path.exists():
        return False
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    for i, line in enumerate(lines):
        if clean_line(line) == search:
            lines[i] = f"{url}  # {search}"
            tmp = path.with_name(path.name + ".tmp")
            tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
            os.replace(tmp, path)  # never leaves a half-written links file
            return True
    return False


# ----------------------------------------------------------------------------
# What a link points to
# ----------------------------------------------------------------------------
def is_single_song(url: str) -> bool:
    """True if the link points at one video. watch?v=...&list=... (a song opened
    inside a playlist or a Mix) is ONE song; playlist?list=..., albums and
    channels are collections."""
    parts = urlparse(url)
    return ("v" in parse_qs(parts.query)
            or parts.netloc.endswith("youtu.be")
            or parts.path.startswith(VIDEO_PATHS))


def playlist_key(url: str) -> str:
    """A file-name-safe id for a playlist link (its list=... value)."""
    parts = urlparse(url)
    key = parse_qs(parts.query).get("list", [""])[0] or parts.netloc + parts.path
    return re.sub(r"[^A-Za-z0-9_-]+", "_", key).strip("_")


def video_id(link: str) -> str | None:
    """The YouTube video id in a link (watch?v=ID, youtu.be/ID, /shorts/ID...), or None."""
    parts = urlparse(link)
    v = parse_qs(parts.query).get("v")
    if v:
        return v[0]
    if parts.netloc.endswith("youtu.be"):
        return parts.path.strip("/") or None
    for prefix in VIDEO_PATHS:
        if parts.path.startswith(prefix):
            return parts.path[len(prefix):].strip("/") or None
    return None
