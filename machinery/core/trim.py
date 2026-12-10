r"""
trim.py - cutting the silence at the start and end of each song.

  1. decode the audio (ffmpeg) and measure its loudness in 10 ms windows
  2. find the first and last window louder than the threshold
  3. cut there, keeping a small margin, WITHOUT re-encoding (no quality loss)
  4. mark the file as trimmed, so later runs skip it instantly
Several files are processed at the same time (see _run_in_parallel).
"""

import os
import shutil
import subprocess
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..i18n import N, T
from ..processes import run_quiet
from ..settings import music_dir
from .progress import NO_CANCEL, CancelToken, Reporter, Summary
from .tags import is_marked_trimmed, mark_trimmed, read_tags

ANALYSIS_RATE = 22050  # Hz; loudness detection doesn't need full bandwidth
WINDOW = 0.010         # seconds per loudness window
MIN_TRIM = 0.25        # files where less than this would be removed are left as they are
# Several files at once: each one waits mostly on its own ffmpeg process, so
# threads are enough. More than 4 rarely helps (the disk becomes the limit).
MAX_WORKERS = min(4, os.cpu_count() or 1)


# ----------------------------------------------------------------------------
# Finding the sound
# ----------------------------------------------------------------------------
def decode_pcm(path: Path) -> np.ndarray:
    """The audio as stereo float samples at ANALYSIS_RATE."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0",
           "-ac", "2", "-ar", str(ANALYSIS_RATE), "-f", "f32le", "-"]
    raw = run_quiet(cmd).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def find_sound(samples: np.ndarray, threshold_db: float) -> tuple[float, float] | None:
    """(start, end) in seconds of the part louder than threshold_db, or None if
    nothing is. Loudness = RMS of each window, in dBFS (0 = the loudest possible)."""
    hop = int(ANALYSIS_RATE * WINDOW)
    n = len(samples) // hop
    if n == 0:
        return None
    windows = samples[: n * hop].reshape(n, hop, 2).astype(np.float64)
    level_db = 10 * np.log10((windows ** 2).mean(axis=(1, 2)) + 1e-12)
    loud = np.flatnonzero(level_db > threshold_db)
    if loud.size == 0:
        return None
    return loud[0] * WINDOW, (loud[-1] + 1) * WINDOW


# ----------------------------------------------------------------------------
# Cutting
# ----------------------------------------------------------------------------
def cut(src: Path, dst: Path, start: float, end: float, mark: str | None) -> None:
    """Keep [start, end] without re-encoding. -ss/-to go BEFORE -i: after -i,
    ffmpeg drops the cover art. ffmpeg also drops the lyrics, so they are read
    first and put back. Written to a temp file and swapped in at once."""
    lyrics = read_tags(src).getall("USLT")
    tmp = dst.with_name(dst.name + ".tmp")
    run_quiet(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
               "-i", str(src), "-map", "0", "-c", "copy", "-map_metadata", "0",
               "-id3v2_version", "3", "-f", "mp3", str(tmp)])
    tags = read_tags(tmp)
    if lyrics:
        tags.setall("USLT", lyrics)
    if mark:
        mark_trimmed(tags, mark)
    tags.save(tmp, v2_version=3)
    os.replace(tmp, dst)


def _mark_untouched(src: Path, dst: Path, output: Path | None, mark: str) -> None:
    """A song with (almost) no silence: copy it if writing elsewhere, and mark it."""
    if output is not None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    tags = read_tags(dst)
    mark_trimmed(tags, mark)
    tags.save(dst, v2_version=3)


# ----------------------------------------------------------------------------
# The step itself
# ----------------------------------------------------------------------------
@dataclass
class _Job:
    """One file to trim: where it is, where the result goes, how it's shown."""
    src: Path
    dst: Path
    rel: Path


@dataclass
class _Result:
    """What happened to one file. Workers return these instead of reporting
    themselves, so all counting and logging happens on one thread."""
    rel: Path
    count: str    # which counter to increase in the Summary
    level: str    # log level
    message: str


def trim(files: list[Path] | None, settings: dict, rep: Reporter = Reporter(),
         cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
         base: Path | None = None, output: Path | None = None, dry_run: bool = False,
         redo: bool = False, workers: int = MAX_WORKERS) -> Summary:
    """Trim silence at both ends.

    files=None -> every MP3 in the music folder (subfolders included).
    In place by default: files already marked as trimmed are skipped instantly.
    output=<folder> -> write copies there instead (command-line option).
    Up to `workers` files are processed at the same time."""
    summary = summary or Summary()
    base = base or music_dir(settings)
    if files is None:
        files = sorted(base.rglob("*.mp3")) if base.exists() else []
        if output is not None and output.resolve().is_relative_to(base.resolve()):
            files = [f for f in files if not f.resolve().is_relative_to(output.resolve())]
    threshold = settings["silence_threshold_db"]
    before, after = settings["keep_before"], settings["keep_after"]
    mark = f"threshold={threshold} keep={before}/{after}"
    rep.log(N(len(files),
              "Trimming silence: {n} file, threshold {threshold} dBFS, "
              "keeping {before} s before / {after} s after the sound",
              "Trimming silence: {n} files, threshold {threshold} dBFS, "
              "keeping {before} s before / {after} s after the sound",
              threshold=threshold, before=before, after=after)
            + (T(" (DRY RUN)") if dry_run else ""))
    rep.file_progress(None)
    jobs = _jobs_to_do(files, base, output, redo, rep, summary, cancel)
    _run_in_parallel(jobs, len(files) - len(jobs), len(files), settings, mark, output, dry_run,
                     workers, rep, summary, cancel)
    c = summary.counts
    rep.log(T("Trimming done: {trimmed} trimmed, {untouched} had no silence, "
              "{already} already done, {silent} silent, {errors} errors",
              trimmed=c["trimmed"], untouched=c["untouched"], already=c["already_trimmed"],
              silent=c["no_sound"], errors=c["trim_errors"]))
    rep.task(T("Trimming silence · done"), 1.0)
    return summary


def _jobs_to_do(files: list[Path], base: Path, output: Path | None, redo: bool,
                rep: Reporter, summary: Summary, cancel: CancelToken) -> list[_Job]:
    """The files that need work. Those already done are counted right away
    (reading one tag is instant), so a repeated run finishes in seconds."""
    jobs = []
    for src in files:
        cancel.check()
        rel = src.relative_to(base) if src.is_relative_to(base) else Path(src.name)
        dst = (output / rel) if output else src
        try:
            done = dst.exists() if output is not None else (not redo and is_marked_trimmed(src))
        except OSError as e:
            rep.log(T("{name}: ERROR {error}", name=rel, error=e), "error")
            summary.counts["trim_errors"] += 1
            continue
        if done:
            summary.counts["already_trimmed"] += 1
        else:
            jobs.append(_Job(src, dst, rel))
    return jobs


def _run_in_parallel(jobs: list[_Job], finished: int, total: int, settings: dict, mark: str,
                     output: Path | None, dry_run: bool, workers: int,
                     rep: Reporter, summary: Summary, cancel: CancelToken) -> None:
    """Trim the jobs, up to `workers` at a time; report each result as it arrives.

    Cancel: no new file is started, the files already being trimmed finish
    (each one is written all at once, see cut()), then Cancelled is raised."""
    waiting = iter(jobs)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        running = set()

        def start_next():
            job = next(waiting, None)
            if job is not None and not cancel.is_set():
                running.add(pool.submit(_trim_one, job, settings, mark, output, dry_run))
                rep.item(str(job.rel))

        for _ in range(max(1, workers)):
            start_next()
        while running:
            done, running = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                result = future.result()
                summary.counts[result.count] += 1
                if result.message:
                    rep.log(result.message, result.level)
                finished += 1
                rep.task(T("Trimming silence · file {i} of {n}", i=finished, n=total),
                         finished / max(total, 1))
                start_next()
    cancel.check()


def _trim_one(job: _Job, settings: dict, mark: str, output: Path | None, dry_run: bool) -> _Result:
    """One file, on a worker thread: measure, cut, mark. Never reports directly."""
    rel, threshold = job.rel, settings["silence_threshold_db"]
    try:
        samples = decode_pcm(job.src)
        duration = len(samples) / ANALYSIS_RATE
        sound = find_sound(samples, threshold)
        if sound is None:
            return _Result(rel, "no_sound", "warning",
                           T("{name}: no sound above {threshold} dBFS, skipped (broken download?)",
                             name=rel, threshold=threshold))
        start = max(0.0, sound[0] - settings["keep_before"])
        end = min(duration, sound[1] + settings["keep_after"])
        cut_start, cut_end = start, duration - end
        if cut_start + cut_end < MIN_TRIM:
            if not dry_run:
                _mark_untouched(job.src, job.dst, output, mark)
            return _Result(rel, "untouched", "detail", T("{name}: nothing to trim", name=rel))
        what = T("-{start:.2f}s start, -{end:.2f}s end ({old:.1f}s -> {new:.1f}s)",
                 start=cut_start, end=cut_end, old=duration, new=end - start)
        if not dry_run:
            job.dst.parent.mkdir(parents=True, exist_ok=True)
            cut(job.src, job.dst, start, end, mark)
        return _Result(rel, "trimmed", "success",
                       T("{name}: would trim {what}" if dry_run else "{name}: trimmed {what}",
                         name=rel, what=what))
    except (subprocess.CalledProcessError, OSError) as e:
        err = e.stderr.decode(errors="replace").strip() if getattr(e, "stderr", None) else str(e)
        return _Result(rel, "trim_errors", "error", T("{name}: ERROR {error}", name=rel, error=err))
