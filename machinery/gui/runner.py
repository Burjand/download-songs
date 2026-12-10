r"""
runner.py - runs one task at a time in a background thread.

Why a thread: a download can take minutes, and the window must keep
responding (progress bars, Cancel) meanwhile.
Why a queue: Tkinter may only be touched from the main thread. The task
puts its progress in a queue; the window empties it 10 times per second.

Every task also writes its own log file (machinery\data\logs).
"""

import queue
import threading
import time
import traceback
from pathlib import Path

from .. import core
from ..i18n import T
from ..logfiles import new_log_path


class QueueReporter(core.Reporter):
    """The engine's progress -> the queue (and log lines also -> the log file)."""
    def __init__(self, q: queue.Queue, log_path: Path):
        self.q = q
        self.file = open(log_path, "a", encoding="utf-8")

    def log(self, text, level="info"):
        self.file.write(f"{time.strftime('%H:%M:%S')}  {level.upper():<7}  {text}\n")
        self.file.flush()
        self.q.put(("log", text, level))

    def task(self, text, fraction=None):
        self.q.put(("task", text, fraction))

    def item(self, text):
        self.q.put(("item", text))

    def file_progress(self, fraction, text=""):
        self.q.put(("file", fraction, text))

    def close(self):
        self.file.close()


class TaskRunner:
    """Starts tasks and delivers their progress to a view on the main thread.

    The view must have: on_log(text, level), on_task(text, fraction),
    on_item(text), on_file(fraction, text), on_done(summary, cancelled).
    A task is a function job(reporter, cancel_token, summary).
    """
    POLL_MS = 100

    def __init__(self, root, view):
        self.root = root
        self.view = view
        self.q: queue.Queue = queue.Queue()
        self.thread: threading.Thread | None = None
        self.token: core.CancelToken | None = None
        root.after(self.POLL_MS, self._poll)

    @property
    def busy(self) -> bool:
        return self.thread is not None

    def start(self, name: str, job) -> None:
        """name: the task's name as shown (also used for its log file)."""
        rep = QueueReporter(self.q, new_log_path(name))
        token = self.token = core.CancelToken()
        summary = core.Summary()

        def run():
            cancelled = False
            try:
                job(rep, token, summary)
            except core.Cancelled:
                cancelled = True
                rep.log(T("Cancelled by the user (stopped at a safe point)."), "warning")
            except Exception as e:  # never let the window die silently
                rep.log(T("Unexpected error:") + "\n" + "".join(traceback.format_exception(e)), "error")
                summary.counts["errors"] += 1
            rep.log(summary.status_text(cancelled), "success" if summary.is_clean(cancelled) else "warning")
            rep.close()
            self.q.put(("done", summary, cancelled))

        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()

    def cancel(self) -> None:
        if self.token:
            self.token.cancel()

    def _poll(self) -> None:
        """Main thread: deliver everything the task reported since last time."""
        logs, latest, done = [], {}, None
        try:
            while True:
                event = self.q.get_nowait()
                if event[0] == "log":
                    logs.append(event[1:])
                elif event[0] == "done":
                    done = event[1:]
                else:
                    latest[event[0]] = event[1:]  # only the newest progress value matters
        except queue.Empty:
            pass
        for text, level in logs:
            self.view.on_log(text, level)
        if "task" in latest:
            self.view.on_task(*latest["task"])
        if "item" in latest:
            self.view.on_item(*latest["item"])
        if "file" in latest:
            self.view.on_file(*latest["file"])
        if done:
            self.thread = None
            self.token = None
            self.view.on_done(*done)
        self.root.after(self.POLL_MS, self._poll)
