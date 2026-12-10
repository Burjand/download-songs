"""
tags.py - the information stored inside each MP3 (ID3 tags).

Shared by download (is this video already here?), trim (the "already
trimmed" mark), lyrics and rename. Always saved as ID3 v2.3: the version
phones and car stereos read best.
"""

from pathlib import Path

from mutagen.id3 import ID3, TIT2, TPE1, TXXX, USLT, ID3NoHeaderError

TRIM_MARK = "SilenceTrimmed"  # custom tag written once a song's silence was handled


def read_tags(path: Path) -> ID3:
    """The file's tags, or an empty set if it has none yet."""
    try:
        return ID3(path)
    except ID3NoHeaderError:
        return ID3()


def tag_text(tags: ID3, frame_id: str) -> str:
    """One tag as text ("TPE1" = artist, "TIT2" = title); "" if missing."""
    frame = tags.get(frame_id)
    return ", ".join(str(v) for v in frame.text).strip() if frame else ""


# --- which video a file came from --------------------------------------------
def source_links(tags: ID3) -> set[str]:
    """The video's web address that yt-dlp stores inside every MP3 it makes
    (tags "purl" and "comment")."""
    stored = [t for f in tags.getall("TXXX:purl") for t in f.text]
    stored += [t for f in tags.getall("TXXX:comment") for t in f.text]
    stored += [t for f in tags.getall("COMM") for t in f.text]
    return {t.strip() for t in stored if t.strip()}


def holds_video(path: Path, info: dict) -> bool:
    """Does this MP3 already contain that video?"""
    try:
        tags = ID3(path)
    except Exception:
        return False
    return any(t == info.get("webpage_url") or info["id"] in t for t in source_links(tags))


# --- trimmed mark -------------------------------------------------------------
def is_marked_trimmed(path: Path) -> bool:
    return bool(read_tags(path).getall(f"TXXX:{TRIM_MARK}"))


def mark_trimmed(tags: ID3, settings_text: str) -> None:
    """Add the mark (not saved yet). settings_text records the trim settings used."""
    tags.setall(f"TXXX:{TRIM_MARK}", [TXXX(encoding=3, desc=TRIM_MARK, text=settings_text)])


# --- lyrics --------------------------------------------------------------------
def existing_lyrics(tags: ID3) -> str:
    frames = tags.getall("USLT")
    return frames[0].text.strip() if frames else ""


def write_lyrics(path: Path, tags: ID3, text: str) -> None:
    tags.delall("USLT")  # one frame: some players only read the first
    # lang "eng" + empty description = what most taggers write and players expect
    tags.add(USLT(encoding=3, lang="eng", desc="", text=text))
    tags.save(path, v2_version=3)  # text is stored as UTF-16 in v2.3


# --- artist and title -----------------------------------------------------------
def set_artist_title(tags: ID3, artist: str, title: str) -> None:
    """Replace the artist and title (not saved yet)."""
    tags.setall("TPE1", [TPE1(encoding=3, text=artist)])
    tags.setall("TIT2", [TIT2(encoding=3, text=title)])
