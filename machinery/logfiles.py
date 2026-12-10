"""
logfiles.py - one log file per task in data/logs/, deleted after a week.
"""

import time
from pathlib import Path

from . import paths

LOG_KEEP_DAYS = 7


def new_log_path(task_name: str) -> Path:
    """data/logs/<date> <time> <task>.log (the folder is created if needed)."""
    paths.LOG_DIR.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y-%m-%d %H-%M-%S")
    return paths.LOG_DIR / f"{stamp} {task_name}.log"


def cleanup_old_logs(days: int = LOG_KEEP_DAYS) -> int:
    """Delete log files older than `days` days. Returns how many were deleted."""
    if not paths.LOG_DIR.exists():
        return 0
    cutoff = time.time() - days * 24 * 3600
    deleted = 0
    for log in paths.LOG_DIR.glob("*.log"):
        try:
            if log.stat().st_mtime < cutoff:
                log.unlink()
                deleted += 1
        except OSError:
            pass  # e.g. open in an editor: try again next time
    return deleted
