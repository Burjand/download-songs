"""
helpers.py - small utilities for the window.
"""

import os
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from ..i18n import T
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


def open_in_notepad(path: Path) -> None:
    """Open a text file in Notepad (on Linux: the usual text editor)."""
    start_quiet(["notepad.exe" if os.name == "nt" else "xdg-open", str(path)])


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

    def start_typing(self) -> None:
        """Remove the hint now (e.g. before pasting from the right-click menu)."""
        self._hide_hint()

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


# ----------------------------------------------------------------------------
# Right-click menus (Windows' text boxes have one; Tk's don't by default)
# ----------------------------------------------------------------------------
def add_context_menu(widget, items) -> None:
    """Right-click on widget shows a menu. items: (label, command, enabled)
    where label() gives the text in the current language and enabled() says
    whether the entry can be used right now."""
    widget.context_items = items
    widget.bind("<Button-3>", lambda e: _popup(widget, e), add="+")


def build_context_menu(widget) -> tk.Menu:
    menu = tk.Menu(widget, tearoff=0)
    for label, command, enabled in widget.context_items:
        menu.add_command(label=label(), command=command, state="normal" if enabled() else "disabled")
    return menu


def _popup(widget, event) -> None:
    menu = build_context_menu(widget)
    try:
        menu.tk_popup(event.x_root, event.y_root)
    finally:
        menu.grab_release()


def _clipboard_text(widget) -> str:
    try:
        return widget.clipboard_get()
    except tk.TclError:  # empty, or not text (a picture...)
        return ""


def entry_menu(entry: "PlaceholderEntry") -> list:
    """Cut, Copy, Paste and Select all for a text box."""
    def usable():
        return "disabled" not in entry.state()

    def selected():
        return not entry.showing_hint and entry.selection_present()

    def paste():
        text = " ".join(_clipboard_text(entry).split())  # one line: links pasted with a line break
        entry.start_typing()
        if entry.selection_present():
            entry.delete("sel.first", "sel.last")
        entry.insert("insert", text)
        entry.focus_set()

    def select_all():
        entry.focus_set()
        entry.select_range(0, "end")
        entry.icursor("end")

    return [
        (lambda: T("Cut"), lambda: entry.event_generate("<<Cut>>"), lambda: usable() and selected()),
        (lambda: T("Copy"), lambda: entry.event_generate("<<Copy>>"), selected),
        (lambda: T("Paste"), paste, lambda: usable() and bool(_clipboard_text(entry).strip())),
        (lambda: T("Select all"), select_all, lambda: bool(entry.value())),
    ]


def text_menu(text: tk.Text) -> list:
    """Copy and Select all for a read-only text area (the log)."""
    def copy():
        text.clipboard_clear()
        text.clipboard_append(text.get("sel.first", "sel.last"))

    def select_all():
        text.tag_add("sel", "1.0", "end-1c")
        text.focus_set()

    return [
        (lambda: T("Copy"), copy, lambda: bool(text.tag_ranges("sel"))),
        (lambda: T("Select all"), select_all, lambda: bool(text.get("1.0", "end-1c").strip())),
    ]
