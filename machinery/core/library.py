r"""
library.py - "Check library": a report on the songs in the music folder.

check_library() only READS the songs' tags (nothing is changed) and lists:
  - copies: songs in the main folder that are also in a playlist folder (the
    same YouTube video). The playlist copy keeps the playlist complete, so
    the main-folder copy is the one that can go.
  - songs without lyrics
  - songs whose silence wasn't trimmed yet
  - songs whose volume wasn't evened yet (for the current target)
  - songs without a cover, and songs whose cover isn't square
Two fixes can follow, each only after the user agrees:
  remove_copies()   the main-folder copies go to the Recycle Bin
  square_covers()   non-square covers become their centre square
"""

from dataclasses import dataclass, field
from pathlib import Path

from ..i18n import N, T
from ..settings import music_dir
from .covers import MISSING, WIDE, cover_state, make_cover_square
from .links import video_id
from .parallel import MAX_WORKERS, Result, run_jobs
from .progress import NO_CANCEL, CancelToken, Reporter, Summary
from .recycle import to_recycle_bin
from .tags import TRIM_MARK, existing_lyrics, read_tags, source_links
from .volume import mark_in


@dataclass
class LibraryReport:
    base: Path                                    # the music folder
    total: int = 0                                # songs checked
    copies: list[tuple[Path, list[Path]]] = field(default_factory=list)  # (main copy, playlist copies)
    no_lyrics: list[Path] = field(default_factory=list)
    not_trimmed: list[Path] = field(default_factory=list)
    not_evened: list[Path] = field(default_factory=list)
    no_cover: list[Path] = field(default_factory=list)
    wide_cover: list[Path] = field(default_factory=list)
    unreadable: list[Path] = field(default_factory=list)

    def is_clean(self) -> bool:
        return not any((self.copies, self.no_lyrics, self.not_trimmed, self.not_evened,
                        self.no_cover, self.wide_cover, self.unreadable))


def _video_keys(tags) -> set[str]:
    """What identifies the video a song came from: its YouTube id when the
    stored link has one, otherwise the stored link itself."""
    return {video_id(link) or link for link in source_links(tags)}


def check_library(settings: dict, rep: Reporter = Reporter(), cancel: CancelToken = NO_CANCEL,
                  summary: Summary | None = None) -> LibraryReport:
    """Read every song in the music folder and report what needs attention."""
    summary = summary or Summary()
    base = music_dir(settings)
    files = sorted(base.rglob("*.mp3")) if base.exists() else []
    report = LibraryReport(base, total=len(files))
    target = settings["target_loudness"]
    rep.log(N(len(files), "Checking {n} song in {folder}\\", "Checking {n} songs in {folder}\\",
              folder=base.name))
    rep.file_progress(None)
    main_keys: dict[Path, set[str]] = {}
    playlist_songs: dict[str, list[Path]] = {}
    for i, path in enumerate(files, start=1):
        cancel.check()
        rel = path.relative_to(base)
        if i % 25 == 1 or i == len(files):
            rep.task(T("Checking library · song {i} of {n}", i=i, n=len(files)), i / len(files))
            rep.item(str(rel))
        try:
            tags = read_tags(path)
        except Exception:
            report.unreadable.append(path)
            continue
        if path.parent == base:
            main_keys[path] = _video_keys(tags)
        else:
            for key in _video_keys(tags):
                playlist_songs.setdefault(key, []).append(path)
        if not existing_lyrics(tags):
            report.no_lyrics.append(path)
        if not tags.getall(f"TXXX:{TRIM_MARK}"):
            report.not_trimmed.append(path)
        mark = mark_in(tags)
        if mark is None or mark[0] != target:
            report.not_evened.append(path)
        state = cover_state(tags)
        if state == MISSING:
            report.no_cover.append(path)
        elif state == WIDE:
            report.wide_cover.append(path)
    for path, keys in main_keys.items():
        elsewhere = sorted({p for key in keys for p in playlist_songs.get(key, [])})
        if elsewhere:
            report.copies.append((path, elsewhere))
    _log_report(report, rep)
    summary.counts["checked"] += report.total
    rep.task(T("Checking library · done"), 1.0)
    return report


def _log_report(r: LibraryReport, rep: Reporter) -> None:
    """The report in the log too (and so in the log file)."""
    def _section(items, one, many, paths):
        if items:
            rep.log(N(len(items), one, many), "warning")
            for p in paths:
                rep.log("    " + str(p.relative_to(r.base)), "detail")

    _section(r.copies, "{n} song is also in a playlist folder:", "{n} songs are also in a playlist folder:",
            [main for main, _ in r.copies])
    _section(r.no_lyrics, "{n} song without lyrics:", "{n} songs without lyrics:", r.no_lyrics)
    _section(r.not_trimmed, "{n} song not trimmed yet:", "{n} songs not trimmed yet:", r.not_trimmed)
    _section(r.not_evened, "{n} song with its volume not evened yet:",
            "{n} songs with their volume not evened yet:", r.not_evened)
    _section(r.no_cover, "{n} song without a cover:", "{n} songs without a cover:", r.no_cover)
    _section(r.wide_cover, "{n} song with a cover that isn't square:",
            "{n} songs with a cover that isn't square:", r.wide_cover)
    _section(r.unreadable, "{n} song that can't be read:", "{n} songs that can't be read:", r.unreadable)
    if r.is_clean():
        rep.log(T("Everything looks good."), "success")


# ----------------------------------------------------------------------------
# The fixes (each one only after the user agreed)
# ----------------------------------------------------------------------------
def remove_copies(copies: list[tuple[Path, list[Path]]], settings: dict, rep: Reporter = Reporter(),
                  cancel: CancelToken = NO_CANCEL, summary: Summary | None = None) -> Summary:
    """Send the main-folder copies to the Recycle Bin. A copy is only removed
    if its playlist copy is still there, so a song is never lost."""
    summary = summary or Summary()
    base = music_dir(settings)
    cancel.check()
    sure = [main for main, others in copies if main.exists() and any(p.exists() for p in others)]
    try:
        to_recycle_bin(sure)
    except OSError as e:
        rep.log(T("Couldn't move the copies to the Recycle Bin: {error}", error=e), "error")
        summary.counts["errors"] += 1
        return summary
    for path in sure:
        rep.log(T("To the Recycle Bin: {name}", name=path.relative_to(base)), "success")
    summary.counts["recycled"] += len(sure)
    rep.task(T("Removing copies · done"), 1.0)
    return summary


def square_covers(files: list[Path], settings: dict, rep: Reporter = Reporter(),
                  cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
                  workers: int = MAX_WORKERS) -> Summary:
    """Make the covers of these songs square (their sound is not touched)."""
    summary = summary or Summary()
    base = music_dir(settings)

    def one(path: Path) -> Result:
        rel = path.relative_to(base) if path.is_relative_to(base) else path.name
        try:
            changed = make_cover_square(path)
        except Exception as e:
            return Result("errors", "error", T("{name}: ERROR {error}", name=rel, error=e))
        return Result("covers_squared" if changed else "covers_ok", "success" if changed else "detail",
                      T("{name}: cover made square", name=rel) if changed else "")

    rep.log(N(len(files), "Making {n} cover square", "Making {n} covers square"))
    run_jobs(files, one, describe=lambda p: p.name,
             progress_text=lambda i, n: T("Square covers · song {i} of {n}", i=i, n=n),
             finished=0, total=len(files), rep=rep, summary=summary, cancel=cancel, workers=workers)
    rep.task(T("Square covers · done"), 1.0)
    return summary
