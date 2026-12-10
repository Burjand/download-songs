"""
startup.py - what happens when "songs download.pyw" is opened.

Order matters:
  1. pythonw has no console: give stray prints somewhere harmless to go
  2. sharp text on high-DPI screens, and the app's own taskbar identity
     (before any window exists); the installed version's ffmpeg and Deno
  3. load the settings (wrong values are reported in the log) and pick the language
  4. check the Python packages BEFORE importing the engine, so a missing
     one gives a clear message instead of a crash: the ZIP version shows the
     pip command; the installed version offers to download them (normally
     the installer did, but it may have had no internet)
  5. open the main window
"""

import os
import sys
import threading
import time

from .. import paths
from ..i18n import T, init_language
from ..requirements import PIP_COMMAND, install_packages, missing_required, use_bundled_programs
from ..settings import load_settings
from . import APP_NAME


def main() -> None:
    _give_streams_a_home()
    _sharp_text_on_high_dpi()
    _taskbar_identity()
    use_bundled_programs()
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


APP_USER_MODEL_ID = "Burjand.SongsDownload"  # the same as the installer's shortcuts


def _taskbar_identity() -> None:
    """Group the window under its own taskbar button (with the app's icon)
    instead of under "Python"."""
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except Exception:
            pass


def _required_packages_installed() -> bool:
    """True if everything is installed (or was just downloaded); otherwise
    explains what to do and returns False."""
    missing = missing_required()
    if not missing:
        return True
    import tkinter as tk
    from tkinter import messagebox
    root = tk.Tk()
    root.withdraw()
    unique = {}  # yt-dlp and yt-dlp-ejs come from the same pip package: list it once
    for _, pip, why in missing:
        unique.setdefault(pip.strip('"'), T(why))
    names = "\n".join(f"  • {pip}  ({why})" for pip, why in unique.items())
    title = T("{app}: missing Python packages", app=T(APP_NAME))
    try:
        if not paths.INSTALLED:
            messagebox.showerror(title, T("These packages are not installed:\n\n{names}\n\n"
                                          "Open PowerShell and run:\n\n{command}\n\nThen open the app again.",
                                          names=names, command=PIP_COMMAND))
            return False
        if not messagebox.askyesno(title, T("Some parts the app needs are missing:\n\n{names}\n\n"
                                            "Download them now from the internet? (about a minute)",
                                            names=names)):
            return False
        if _download_with_progress(root) and not missing_required():
            return True
        messagebox.showerror(title, T("The download didn't work. Check the internet connection "
                                      "and open the app again."))
        return False
    finally:
        root.destroy()


def _download_with_progress(root) -> bool:
    """install_packages() in the background, with a small "please wait" window."""
    from tkinter import Toplevel, ttk
    window = Toplevel(root)
    window.title(T(APP_NAME))
    window.resizable(False, False)
    ttk.Label(window, text=T("Downloading the parts the app needs…"), padding=16).pack()
    bar = ttk.Progressbar(window, mode="indeterminate", length=320)
    bar.pack(padx=16, pady=(0, 16))
    bar.start(12)
    result = []
    worker = threading.Thread(target=lambda: result.append(install_packages()), daemon=True)
    worker.start()
    while worker.is_alive():  # keep the window alive while pip works
        root.update()
        time.sleep(0.05)
    window.destroy()
    return bool(result and result[0])
