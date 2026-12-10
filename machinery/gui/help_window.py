"""
help_window.py - the ? window: short help, requirements, and the manual.
"""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from ..i18n import T, language
from .. import paths
from ..requirements import PIP_COMMAND
from . import APP_NAME
from .help_texts import help_text
from .helpers import open_document, open_folder
from .theme import MONO_FONT, Palette


def manual_file() -> Path:
    """LEEME.md in Spanish, README.md in English (whichever exists if one is missing)."""
    if language() == "es":
        preferred, other = paths.LEEME_FILE, paths.README_FILE
    else:
        preferred, other = paths.README_FILE, paths.LEEME_FILE
    return preferred if preferred.exists() or not other.exists() else other


class HelpWindow(tk.Toplevel):
    def __init__(self, parent: tk.Misc, palette: Palette):
        super().__init__(parent)
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.txt = tk.Text(f, width=84, height=32, wrap="word", bg=palette.bg, fg=palette.fg,
                           relief="flat", borderwidth=8, font=(MONO_FONT, 9))
        sb = ttk.Scrollbar(f, command=self.txt.yview)
        self.txt.configure(yscrollcommand=sb.set)
        self.txt.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        f.columnconfigure(0, weight=1)
        f.rowconfigure(0, weight=1)
        b = ttk.Frame(f)
        b.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        self.close_btn = ttk.Button(b, command=self.destroy)
        self.close_btn.pack(side="right")
        self.readme_btn = ttk.Button(b, command=self._open_manual)
        self.readme_btn.pack(side="right", padx=6)
        self.copy_btn = ttk.Button(b, command=self._copy)
        if not paths.INSTALLED:  # the installed version has nothing to install by hand
            self.copy_btn.pack(side="left")
        self.copied = ttk.Label(b, text="")
        self.copied.pack(side="left", padx=(8, 0))
        self.fill()

    def fill(self):
        """(Re)write every text: called when opened and when the language changes."""
        self.title(T("{app} · Help", app=T(APP_NAME)))
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.insert("1.0", help_text())
        self.txt.configure(state="disabled")
        self.close_btn.configure(text=T("Close"))
        self.readme_btn.configure(text=T("Open README"))
        self.copy_btn.configure(text=T("Copy pip command"))
        self.copied.configure(text="")

    def _open_manual(self):
        manual = manual_file()
        if manual.exists():
            open_document(manual)
        else:
            open_folder(paths.APP_DIR)

    def _copy(self):
        self.clipboard_clear()
        self.clipboard_append(PIP_COMMAND)
        self.copied.configure(text=T("Copied!"))
