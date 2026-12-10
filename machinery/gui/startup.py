"""
startup.py - what happens when "songs download.pyw" is opened.

Order matters:
  1. pythonw has no console: give stray prints somewhere harmless to go
  2. sharp text on high-DPI screens (before any window exists)
  3. load the settings (wrong values are reported in the log) and pick the language
  4. check the Python packages BEFORE importing the engine, so a missing
     one shows a clear message with the install command instead of a crash
  5. open the main window
"""

import os
import sys

from ..i18n import T, init_language
from ..requirements import PIP_COMMAND, missing_required
from ..settings import load_settings
from . import APP_NAME


def main() -> None:
    _give_streams_a_home()
    _sharp_text_on_high_dpi()
    init_language(load_settings()["language"])  # the language is itself a setting...
    problems: list[str] = []
    settings = load_settings(problems)          # ...so read again to report problems in it
    if not _required_packages_installed():
        sys.exit(1)

    import tkinter as tk
    from .app import App  # imports the engine: only now that it is safe
    root = tk.Tk()
    App(root, settings, problems)
    root.mainloop()


def _give_streams_a_home() -> None:
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")


def _sharp_text_on_high_dpi() -> None:
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def _required_packages_installed() -> bool:
    """True if everything is installed; otherwise explains what to install."""
    missing = missing_required()
    if not missing:
        return True
    import tkinter as tk
    from tkinter import messagebox
    root = tk.Tk()
    root.withdraw()
    unique = {}  # yt-dlp and yt-dlp-ejs come from the same pip package: list it once
    for _, pip, why in missing:
        unique.setdefault(pip, T(why))
    names = "\n".join(f"  • {pip}  ({why})" for pip, why in unique.items())
    messagebox.showerror(T("{app}: missing Python packages", app=T(APP_NAME)),
                         T("These packages are not installed:\n\n{names}\n\n"
                           "Open PowerShell and run:\n\n{command}\n\nThen open the app again.",
                           names=names, command=PIP_COMMAND))
    root.destroy()
    return False
