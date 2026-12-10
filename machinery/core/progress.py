"""
progress.py - how the engine talks to whoever runs it (window or command line).

    Reporter      receives progress and log lines
    CancelToken   lets the caller stop the engine at a safe point
    Summary       counts what happened, for the final status line
"""

import threading
from collections import Counter
from pathlib import Path

from yt_dlp.utils import DownloadCancelled

from ..i18n import N, T


class Reporter:
    """Receives progress from the engine. Subclasses override what they need.

    log(text, level)       level: "info", "detail" (tool output), "success", "warning", "error"
    task(text, fraction)   the overall line and bar (fraction 0..1, None = unknown)
    item(text)             the song/file being processed now
    file_progress(f, txt)  the current file's bar (None = clear it)
    """
    def log(self, text, level="info"): pass
    def task(self, text, fraction=None): pass
    def item(self, text): pass
    def file_progress(self, fraction, text=""): pass


class ConsoleReporter(Reporter):
    """For the command line: just print."""
    def log(self, text, level="info"):
        prefix = "  " if level == "success" else ""
        print(prefix + text, flush=True)

    def task(self, text, fraction=None):
        print(f"\n== {text}", flush=True)


class Cancelled(DownloadCancelled):
    """Raised at a safe point after Cancel was pressed. It subclasses yt-dlp's
    DownloadCancelled because yt-dlp lets that one through its download loop
    instead of swallowing it."""
    def __init__(self):
        super().__init__("Cancelled by the user")


class CancelToken:
    def __init__(self):
        self._event = threading.Event()

    def cancel(self):
        self._event.set()

    def is_set(self) -> bool:
        return self._event.is_set()

    def check(self):
        """Call at a safe point: raises Cancelled if Cancel was pressed."""
        if self._event.is_set():
            raise Cancelled()

    def sleep(self, seconds: float):
        """Like time.sleep, but Cancel interrupts it immediately."""
        if self._event.wait(seconds):
            raise Cancelled()


NO_CANCEL = CancelToken()  # for callers that never cancel


class Summary:
    """What happened in a run; used for the final status line.

    One Summary can be passed through several steps (download, then trim,
    then lyrics), so "Do everything" ends with a single combined status.
    """
    def __init__(self):
        self.counts = Counter()
        self.failed_links: list[str] = []
        self.new_files: list[Path] = []
        self.report = None  # what "Check library" found (a LibraryReport)

    def _problems(self) -> list[str]:
        c = self.counts
        problems = []
        if self.failed_links:
            problems.append(N(len(self.failed_links), "{n} link failed", "{n} links failed"))
        errors = c["trim_errors"] + c["volume_errors"] + c["lyrics_errors"] + c["errors"]
        if errors:
            problems.append(N(errors, "{n} error", "{n} errors"))
        if c["no_sound"]:
            problems.append(N(c["no_sound"], "{n} silent file", "{n} silent files"))
        if c["lyrics_not_found"]:
            problems.append(N(c["lyrics_not_found"], "{n} without lyrics", "{n} without lyrics"))
        if c["warnings"]:
            problems.append(N(c["warnings"], "{n} warning", "{n} warnings"))
        return problems

    def is_clean(self, cancelled=False) -> bool:
        """True when the status line is a plain "Complete!"."""
        return not cancelled and not self._problems()

    def status_text(self, cancelled=False, see: str | None = None) -> str:
        """The final status line, in the current language. see: where to read
        the details ("see log" in the window, "see above" on the command line)."""
        if cancelled:
            return T("Cancelled. Run it again to continue where it stopped.")
        problems = self._problems()
        if not problems:
            return T("Complete!")
        return T("Complete: {problems} ({see})", problems=", ".join(problems),
                 see=see or T("see log"))
