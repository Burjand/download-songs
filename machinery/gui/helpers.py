"""
helpers.py - small utilities for the window.
"""

import os
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from ..processes import start_quiet


def shorten(text: str, limit: int = 70) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def open_folder(path: Path) -> None:
    """Open a folder in File Explorer (created first, so it never fails)."""
    path.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        os.startfile(path)
    else:
        start_quiet(["xdg-open", str(path)])


def open_document(path: Path) -> None:
    """Open a file with its usual program. Windows may have no program set for
    .md files: then Notepad opens it (Markdown is readable as plain text)."""
    if os.name != "nt":
        start_quiet(["xdg-open", str(path)])
        return
    try:
        os.startfile(path)
    except OSError:
        start_quiet(["notepad.exe", str(path)])


class PlaceholderEntry(ttk.Entry):
    """A text box that shows a grey hint while it's empty and not being typed
    in (e.g. "a YouTube link, or ? Artist - Song to search"). The hint is
    never part of the value: read it with value(), change it with set_value()."""

    def __init__(self, parent, variable: tk.StringVar, hint_color: str, hint: str = ""):
        super().__init__(parent, textvariable=variable)
        self.var, self.hint_color, self.hint = variable, hint_color, hint
        self.showing_hint = False
        self.bind("<FocusIn>", lambda e: self._hide_hint(), add="+")
        self.bind("<FocusOut>", lambda e: self._show_hint(), add="+")
        self._show_hint()

    def value(self) -> str:
        return "" if self.showing_hint else self.var.get()

    def set_value(self, text: str) -> None:
        self._hide_hint()
        self.var.set(text)
        self._show_hint()

    def set_placeholder(self, hint: str) -> None:
        """A new hint (when the language changes)."""
        showing = self.showing_hint
        self._hide_hint()
        self.hint = hint
        if showing:
            self._show_hint()

    def _has_focus(self) -> bool:
        try:
            return self.focus_get() is self
        except (KeyError, tk.TclError):  # focus is in a window Tk can't name (a dialog)
            return False

    def _show_hint(self) -> None:
        if not self.showing_hint and not self.var.get() and not self._has_focus():
            self.showing_hint = True
            self.var.set(self.hint)
            self.configure(foreground=self.hint_color)

    def _hide_hint(self) -> None:
        if self.showing_hint:
            self.showing_hint = False
            self.var.set("")
            self.configure(foreground="")
