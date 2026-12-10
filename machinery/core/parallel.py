"""
parallel.py - working on several songs at the same time.

Used by the steps that handle each file on its own (trim silence, even
volume, square covers). Each file is a "job". A worker function handles one
job on a background thread and RETURNS a Result instead of reporting; this
module does all the counting and logging on the calling thread, as results
arrive. So the log never gets two half-lines mixed together, and the
Summary is never changed by two threads at once.

Cancel: no new job is started, the jobs already running finish (each one
writes its file all at once), then Cancelled is raised.
"""

import os
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from typing import Callable, Iterable

from .progress import CancelToken, Reporter, Summary

# Each job waits mostly on its own ffmpeg process, so threads are enough.
# More than 4 rarely helps (the disk becomes the limit).
MAX_WORKERS = min(4, os.cpu_count() or 1)


@dataclass
class Result:
    """What happened to one file."""
    count: str     # which Summary counter to increase
    level: str     # log level ("success", "detail", "warning", "error")
    message: str   # log line ("" = nothing to log)


def run_jobs(jobs: Iterable, work: Callable[[object], Result], describe: Callable[[object], str],
             progress_text: Callable[[int, int], str], finished: int, total: int,
             rep: Reporter, summary: Summary, cancel: CancelToken,
             workers: int = MAX_WORKERS) -> None:
    """Run work(job) for every job, up to `workers` at a time.

    describe(job)          the text shown as "current file" when a job starts
    progress_text(i, n)    the task line after the i-th of n files
    finished, total        files already counted before (skipped ones), and all files
    """
    waiting = iter(jobs)
    workers = max(1, workers)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        running = set()

        def start_next():
            job = next(waiting, None)
            if job is not None and not cancel.is_set():
                running.add(pool.submit(work, job))
                rep.item(describe(job))

        for _ in range(workers):
            start_next()
        while running:
            done, running = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                result = future.result()
                summary.counts[result.count] += 1
                if result.message:
                    rep.log(result.message, result.level)
                finished += 1
                rep.task(progress_text(finished, total), finished / max(total, 1))
                start_next()
    cancel.check()
