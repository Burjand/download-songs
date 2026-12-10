"""
links.py - the links file (one YouTube link per line) and what a link points to.
"""

import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

VIDEO_PATHS = ("/shorts/", "/live/", "/embed/")


def read_links(path: Path) -> list[str]:
    """Every link in the file, skipping blank lines and # comments.
    Links pasted without https:// get it added."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()  # -sig: Notepad's BOM
    links = [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]
    return [ln if "://" in ln else "https://" + ln for ln in links]


def add_link_to_file(url: str, path: Path) -> bool:
    """Append url to the links file unless it's already there."""
    existing = read_links(path) if path.exists() else []
    if url in existing:
        return False
    text = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    with path.open("a", encoding="utf-8") as f:
        f.write(("" if text.endswith("\n") or not text else "\n") + url + "\n")
    return True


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
