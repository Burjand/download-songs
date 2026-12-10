"""
update.py - keeping yt-dlp up to date. YouTube changes often; a new yt-dlp follows.

yt-dlp's version number is its release date (2026.12.06), so its age is
known without asking the internet. An old yt-dlp is behind most mass
download failures, so the window warns after OLD_AFTER_DAYS.
"""

import re
import subprocess
import sys
from datetime import date

from ..i18n import T
from ..processes import start_quiet
from .progress import Reporter

PIP_UPDATE = ["-m", "pip", "install", "-U", "yt-dlp[default]"]
OLD_AFTER_DAYS = 40


def installed_ytdlp_version() -> str:
    """The version installed right now. Read from disk, so right after an
    update it is already the new one (the running app still uses the old one)."""
    from importlib.metadata import PackageNotFoundError, version
    try:
        return version("yt-dlp")
    except PackageNotFoundError:
        import yt_dlp.version
        return yt_dlp.version.__version__


def ytdlp_age_days(version: str, today: date | None = None) -> int | None:
    """Days since that yt-dlp version was released ("2026.12.06", or a nightly
    "2026.12.06.232415"). None if the version doesn't look like a date."""
    match = re.match(r"(\d{4})\.(\d{1,2})\.(\d{1,2})(?:\D|$)", version or "")
    if not match:
        return None
    try:
        released = date(int(match[1]), int(match[2]), int(match[3]))
    except ValueError:
        return None
    return max(0, ((today or date.today()) - released).days)


def update_ytdlp(rep: Reporter = Reporter()) -> bool:
    """python -m pip install -U "yt-dlp[default]", output streamed to the log.
    Uses the same Python that runs the app, so the right copy is updated."""
    rep.log(T("Running: {command}", command='python -m pip install -U "yt-dlp[default]"'))
    rep.task(T("Updating yt-dlp"), None)
    proc = start_quiet([sys.executable, *PIP_UPDATE], stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    for line in proc.stdout:
        if line.strip():
            rep.log(line.rstrip(), "detail")
    ok = proc.wait() == 0
    rep.log(T("yt-dlp updated. Close and reopen the app to use the new version.") if ok
            else T("Update failed (see above)."), "success" if ok else "error")
    rep.task(T("Updating yt-dlp · done"), 1.0)
    return ok
