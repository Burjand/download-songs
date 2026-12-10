"""
update.py - updating yt-dlp. YouTube changes often; a new yt-dlp follows.
"""

import subprocess
import sys

from ..i18n import T
from ..processes import NO_WINDOW
from .progress import Reporter

PIP_UPDATE = ["-m", "pip", "install", "-U", "yt-dlp[default]"]


def update_ytdlp(rep: Reporter = Reporter()) -> bool:
    """python -m pip install -U "yt-dlp[default]", output streamed to the log.
    Uses the same Python that runs the app, so the right copy is updated."""
    rep.log(T("Running: {command}", command='python -m pip install -U "yt-dlp[default]"'))
    rep.task(T("Updating yt-dlp"), None)
    proc = subprocess.Popen([sys.executable, *PIP_UPDATE], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, creationflags=NO_WINDOW)
    for line in proc.stdout:
        if line.strip():
            rep.log(line.rstrip(), "detail")
    ok = proc.wait() == 0
    rep.log(T("yt-dlp updated. Close and reopen the app to use the new version.") if ok
            else T("Update failed (see above)."), "success" if ok else "error")
    rep.task(T("Updating yt-dlp · done"), 1.0)
    return ok
