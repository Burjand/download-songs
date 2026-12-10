r"""
lyrics.py - finding each song's lyrics on LRCLIB and storing them in the MP3.

For every song without lyrics it tries, in order:
  1. same artist and title, same duration (+-2 s)
  2. same artist and title, any duration (music videos run longer)
  3. a search, accepted only if the artist AND the title really match
each also with simpler names ("Song (Live)" -> "Song", "A, B" -> "A").
Lyrics are stored as plain text, the way most players read them.
"""

import re
import unicodedata
from pathlib import Path

from mutagen.id3 import ID3
from mutagen.mp3 import MP3

from ..corrections import LYRICS_LOOKUP_AS
from ..i18n import N, T
from ..paths import NOT_FOUND_FILE
from ..settings import music_dir
from .lrclib import NETWORK_ERRORS, api_get
from .progress import NO_CANCEL, CancelToken, Reporter, Summary
from .tags import existing_lyrics, read_tags, tag_text, write_lyrics

INSTRUMENTAL_TEXT = "[Instrumental]"  # stored for instrumentals, so they aren't looked up again

BRACKETS = re.compile(r"\s*[(\[][^)\]]*[)\]]")
FEATURING = re.compile(r"\s+(?:ft\.?|feat\.?|featuring)\s.*$", re.I)
ARTIST_SPLIT = re.compile(r"\s*(?:,|&| x | feat\.? | ft\.? )\s*", re.I)


# ----------------------------------------------------------------------------
# What to look up
# ----------------------------------------------------------------------------
def song_info(path: Path, tags: ID3) -> tuple[str, str, int]:
    """(artist, title, duration in seconds) to look up for one file."""
    artist, title = tag_text(tags, "TPE1"), tag_text(tags, "TIT2")
    if not (artist and title) and " - " in path.stem:
        artist, title = path.stem.split(" - ", 1)
    if path.name in LYRICS_LOOKUP_AS:
        artist, title = LYRICS_LOOKUP_AS[path.name]
    return artist, title, round(MP3(path).info.length)


def candidates(artist: str, title: str) -> list[tuple[str, str]]:
    """The names to try, from exact to simplified, without repeats."""
    clean_title = FEATURING.sub("", BRACKETS.sub("", title)).strip() or title
    first_artist = ARTIST_SPLIT.split(artist)[0].strip() or artist
    out = []
    for pair in [(artist, title), (artist, clean_title), (first_artist, clean_title)]:
        if pair not in out:
            out.append(pair)
    return out


# ----------------------------------------------------------------------------
# Judging LRCLIB's answers
# ----------------------------------------------------------------------------
def normalize(text: str) -> str:
    """Lowercase ASCII letters and digits only: "Café-Música!" -> "cafe musica"."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def same_song(artist: str, title: str, record: dict) -> bool:
    """Is this search result really our song? (An empty name never matches.)"""
    a, t = normalize(artist), normalize(title)
    rec_t = normalize(BRACKETS.sub("", record.get("trackName", "")))
    return bool(a and t) and a in normalize(record.get("artistName", "")) and t == rec_t


def plain_text(record: dict) -> str | None:
    """The lyrics as plain text. When only synced lyrics exist, the [mm:ss.xx]
    timestamps are removed."""
    if record.get("instrumental"):
        return INSTRUMENTAL_TEXT
    if (record.get("plainLyrics") or "").strip():
        return record["plainLyrics"].strip()
    synced = record.get("syncedLyrics") or ""
    lines = [re.sub(r"^(\[\d+:\d+(?:\.\d+)?\])+\s*", "", ln) for ln in synced.splitlines()]
    return "\n".join(lines).strip() or None


def find_lyrics(artist: str, title: str, duration: int,
                cancel: CancelToken = NO_CANCEL) -> tuple[str, str] | None:
    """(lyrics, what matched) or None. Exact version first, then any version of
    that artist/title, then a fuzzy search accepted only if both really match."""
    for a, t in candidates(artist, title):
        for params in ({"duration": duration}, {}):
            record = api_get("get", cancel, artist_name=a, track_name=t, **params)
            if record and (text := plain_text(record)):
                return text, f"{record['artistName']} - {record['trackName']}"
    a, t = candidates(artist, title)[-1]
    results = api_get("search", cancel, artist_name=a, track_name=t) or []
    good = [r for r in results if same_song(a, t, r) and plain_text(r)]
    if good:
        best = min(good, key=lambda r: abs((r.get("duration") or 0) - duration))
        return plain_text(best), T("{artist} - {title} (search)",
                                   artist=best["artistName"], title=best["trackName"])
    return None


# ----------------------------------------------------------------------------
# The step itself
# ----------------------------------------------------------------------------
def add_lyrics(files: list[Path] | None, settings: dict, rep: Reporter = Reporter(),
               cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
               base: Path | None = None, redo: bool | None = None, dry_run: bool = False,
               write_not_found_file: bool = True) -> Summary:
    """Add plain lyrics to songs that don't have them (or to all, with redo)."""
    summary = summary or Summary()
    base = base or music_dir(settings)
    redo = settings["replace_existing_lyrics"] if redo is None else redo
    if files is None:
        files = sorted(base.rglob("*.mp3")) if base.exists() else []
    rep.log(N(len(files), "Lyrics: checking {n} file on LRCLIB", "Lyrics: checking {n} files on LRCLIB")
            + (T(" (DRY RUN)") if dry_run else ""))
    not_found = []
    for i, path in enumerate(files, start=1):
        cancel.check()
        rel = path.relative_to(base) if path.is_relative_to(base) else Path(path.name)
        rep.task(T("Adding lyrics · file {i} of {n}", i=i, n=len(files)), (i - 1) / max(len(files), 1))
        rep.item(str(rel))
        rep.file_progress(None)
        missed = _lyrics_for_one(path, rel, redo, dry_run, cancel, rep, summary)
        if missed:
            not_found.append(missed)
    if write_not_found_file and not dry_run:
        NOT_FOUND_FILE.parent.mkdir(parents=True, exist_ok=True)
        NOT_FOUND_FILE.write_text("".join(n + "\n" for n in not_found), encoding="utf-8")
    c = summary.counts
    rep.log(T("Lyrics done: {added} added, {instrumental} instrumental, "
              "{already} already had lyrics, {not_found} not found, {errors} errors",
              added=c["lyrics_added"], instrumental=c["instrumental"], already=c["lyrics_already"],
              not_found=c["lyrics_not_found"], errors=c["lyrics_errors"]))
    rep.task(T("Adding lyrics · done"), 1.0)
    return summary


def _lyrics_for_one(path: Path, rel: Path, redo: bool, dry_run: bool, cancel: CancelToken,
                    rep: Reporter, summary: Summary) -> str | None:
    """One file. Returns its line for lyrics_not_found.txt if nothing was found."""
    try:
        tags = read_tags(path)
        if existing_lyrics(tags) and not redo:
            summary.counts["lyrics_already"] += 1
            return None
        artist, title, duration = song_info(path, tags)
        if not (artist and title):
            rep.log(T("{name}: no artist/title, skipped", name=rel), "warning")
            summary.counts["lyrics_not_found"] += 1
            return None
        found = find_lyrics(artist, title, duration, cancel)
    except NETWORK_ERRORS as e:
        rep.log(T("{name}: ERROR contacting LRCLIB ({error}); will retry next run",
                  name=rel, error=e), "error")
        summary.counts["lyrics_errors"] += 1
        return None
    if found is None:
        rep.log(T("{name}: lyrics not found (looked up: {artist} - {title})",
                  name=rel, artist=artist, title=title), "warning")
        summary.counts["lyrics_not_found"] += 1
        return f"{rel}\t" + T("(looked up: {artist} - {title})", artist=artist, title=title)
    text, match = found
    if not dry_run:
        write_lyrics(path, tags, text)
    if text == INSTRUMENTAL_TEXT:
        summary.counts["instrumental"] += 1
        rep.log(T("{name}: instrumental (match: {match})", name=rel, match=match), "detail")
        return None
    summary.counts["lyrics_added"] += 1
    n = len(text.splitlines())
    if dry_run:
        line = N(n, "{name}: would add, {n} line (match: {match})",
                 "{name}: would add, {n} lines (match: {match})", name=rel, match=match)
    else:
        line = N(n, "{name}: lyrics added, {n} line (match: {match})",
                 "{name}: lyrics added, {n} lines (match: {match})", name=rel, match=match)
    rep.log(line, "success")
    return None
