r"""
volume.py - the "Even volume" step: every song about as loud as the others.

Uploads differ a lot in loudness; YouTube evens this out only while you
stream, so downloaded files keep the differences (you notice them on
shuffle). For each song:

  1. measure how loud it SOUNDS (ffmpeg's EBU R128 meter, in LUFS: the
     loudness people hear, not just the peaks) and its highest peak
  2. work out the change that brings it to the target (Options; -14 LUFS by
     default, about what YouTube and Spotify play music at), rounded to
     the MP3's volume steps of 1.5 dB
  3. never make a song so loud that its peaks would distort: a quiet song
     with high peaks is raised only as far as is safe
  4. write the change into the MP3 without re-encoding it (mp3gain.py),
     and note it in a tag: later runs skip the song, and it can be undone
     (python -m machinery volume --undo)
Several files are processed at the same time (see parallel.py).
"""

import math
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from mutagen.id3 import TXXX

from ..i18n import N, T
from ..processes import run_quiet
from ..settings import music_dir
from .mp3gain import STEP_DB, NotAnMp3, change_volume, possible_steps
from .parallel import MAX_WORKERS, Result, run_jobs
from .progress import NO_CANCEL, CancelToken, Reporter, Summary
from .tags import read_tags

MARK = "VolumeEvened"   # tag written once a song's volume was handled: "target=-14.0 steps=-3"
PEAK_LIMIT = -1.0       # dBTP: raising a song stops before its peaks pass this
TOO_QUIET = -60.0       # LUFS: (almost) silent files are left alone


# ----------------------------------------------------------------------------
# Measuring and deciding
# ----------------------------------------------------------------------------
def measure(path: Path) -> tuple[float, float]:
    """(loudness in LUFS, true peak in dBTP) of the whole song."""
    # ffmpeg writes UTF-8 (file names, tags). text=True would decode it with the
    # Windows code page, which fails on names with letters such as "Á" or "Í".
    done = run_quiet(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
                      "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"],
                     encoding="utf-8", errors="replace")
    loudness = re.findall(r"I:\s+(-?[\d.]+) LUFS", done.stderr)
    peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", done.stderr)
    if not loudness or not peak:
        raise OSError("ffmpeg didn't report the loudness")
    return float(loudness[-1]), float(peak[-1])


def steps_for(loudness: float, peak: float, target: float) -> tuple[int, bool]:
    """(volume steps to apply, True if limited to avoid distortion)."""
    wanted = round((target - loudness) / STEP_DB)
    if wanted <= 0:
        return wanted, False  # turning down is always safe
    safe = max(0, math.floor((PEAK_LIMIT - peak) / STEP_DB))
    return min(wanted, safe), safe < wanted


# --- the mark inside the MP3 --------------------------------------------------
def mark_in(tags) -> tuple[float, int] | None:
    """(target, total steps applied so far), or None if the song was never evened."""
    frames = tags.getall(f"TXXX:{MARK}")
    match = re.fullmatch(r"target=(-?[\d.]+) steps=(-?\d+)", frames[0].text[0]) if frames else None
    return (float(match[1]), int(match[2])) if match else None


def read_mark(path: Path) -> tuple[float, int] | None:
    return mark_in(read_tags(path))


def _write_mark(path: Path, target: float | None, steps: int) -> None:
    tags = read_tags(path)
    if target is None:
        tags.delall(f"TXXX:{MARK}")
    else:
        tags.setall(f"TXXX:{MARK}", [TXXX(encoding=3, desc=MARK, text=f"target={target} steps={steps}")])
    tags.save(path, v2_version=3)


# ----------------------------------------------------------------------------
# The step itself
# ----------------------------------------------------------------------------
@dataclass
class _Job:
    path: Path
    rel: Path


def even_volume(files: list[Path] | None, settings: dict, rep: Reporter = Reporter(),
                cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
                base: Path | None = None, undo: bool = False, dry_run: bool = False,
                workers: int = MAX_WORKERS) -> Summary:
    """Bring every song to the target loudness (or undo=True: back to how it was).

    files=None -> every MP3 in the music folder (subfolders included).
    Songs already evened for the current target are skipped instantly."""
    summary = summary or Summary()
    base = base or music_dir(settings)
    if files is None:
        files = sorted(base.rglob("*.mp3")) if base.exists() else []
    target = settings["target_loudness"]
    if undo:
        rep.log(N(len(files), "Undoing the volume change of {n} file",
                  "Undoing the volume change of {n} files"))
    else:
        rep.log(N(len(files), "Evening the volume of {n} file to {target} LUFS",
                  "Evening the volume of {n} files to {target} LUFS", target=target)
                + (T(" (DRY RUN)") if dry_run else ""))
    rep.file_progress(None)
    jobs = []
    for path in files:
        cancel.check()
        rel = path.relative_to(base) if path.is_relative_to(base) else Path(path.name)
        try:
            mark = read_mark(path)
        except OSError as e:
            rep.log(T("{name}: ERROR {error}", name=rel, error=e), "error")
            summary.counts["volume_errors"] += 1
            continue
        if (mark is None) if undo else (mark is not None and mark[0] == target):
            summary.counts["volume_already"] += 1
        else:
            jobs.append(_Job(path, rel))
    work = (lambda job: _undo_one(job, dry_run)) if undo else (lambda job: _even_one(job, target, dry_run))
    run_jobs(jobs, work, describe=lambda job: str(job.rel),
             progress_text=lambda i, n: T("Evening volume · file {i} of {n}", i=i, n=n),
             finished=len(files) - len(jobs), total=len(files),
             rep=rep, summary=summary, cancel=cancel, workers=workers)
    c = summary.counts
    rep.log(T("Volume done: {changed} changed, {ok} were right already, {already} already done, "
              "{skipped} too quiet, {errors} errors",
              changed=c["volume_changed"], ok=c["volume_ok"], already=c["volume_already"],
              skipped=c["volume_skipped"], errors=c["volume_errors"]))
    rep.task(T("Evening volume · done"), 1.0)
    return summary


def _even_one(job: _Job, target: float, dry_run: bool) -> Result:
    """One file, on a worker thread: measure, change, mark. Never reports directly."""
    rel = job.rel
    try:
        loudness, peak = measure(job.path)
        if loudness <= TOO_QUIET:
            return Result("volume_skipped", "warning",
                          T("{name}: too quiet to measure, left as it is (broken download?)", name=rel))
        steps, limited = steps_for(loudness, peak, target)
        down, up = possible_steps(job.path)
        steps = max(down, min(up, steps))
        before = (read_mark(job.path) or (target, 0))[1]
        if not dry_run:
            change_volume(job.path, steps, lambda f: _write_mark(f, target, before + steps))
        if steps == 0:
            return Result("volume_ok", "detail",
                          T("{name}: already at the right volume ({loudness:.1f} LUFS)",
                            name=rel, loudness=loudness))
        what = T("{change:+.1f} dB ({before:.1f} -> {after:.1f} LUFS)", change=steps * STEP_DB,
                 before=loudness, after=loudness + steps * STEP_DB)
        if limited:
            what += T(", limited so it doesn't distort")
        return Result("volume_changed", "success",
                      T("{name}: would change {what}" if dry_run else "{name}: {what}", name=rel, what=what))
    except (subprocess.CalledProcessError, OSError, NotAnMp3, ValueError) as e:
        err = e.stderr.strip() if isinstance(getattr(e, "stderr", None), str) else str(e)
        return Result("volume_errors", "error", T("{name}: ERROR {error}", name=rel, error=err))


def _undo_one(job: _Job, dry_run: bool) -> Result:
    rel = job.rel
    try:
        _, steps = read_mark(job.path)
        if not dry_run:
            change_volume(job.path, -steps, lambda f: _write_mark(f, None, 0))
        return Result("volume_changed", "success",
                      T("{name}: volume back to the original ({change:+.1f} dB)",
                        name=rel, change=-steps * STEP_DB))
    except (OSError, NotAnMp3, ValueError) as e:
        return Result("volume_errors", "error", T("{name}: ERROR {error}", name=rel, error=e))
