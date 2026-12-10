"""
library_window.py - the report that "Check library…" opens.

Lists what needs attention, each part with what to do about it, and offers
the two fixes the app can do by itself. Nothing changes until the user
presses a fix button (and, for the Recycle Bin, confirms).

Modal, like the Options window: the main window waits while it's open, so
its texts never need re-translating.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from ..core import LibraryReport
from ..i18n import N, T
from . import APP_NAME
from .theme import ACCENT_BUTTON, MONO_FONT


class LibraryWindow(tk.Toplevel):
    def __init__(self, app, report: LibraryReport):
        super().__init__(app.root)
        self.app, self.report = app, report
        self.title(T("{app} · Check library", app=T(APP_NAME)))
        self.transient(app.root)
        self._build()
        self.grab_set()

    def _build(self):
        r, p = self.report, self.app.palette
        f = ttk.Frame(self, padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(0, weight=1)
        f.rowconfigure(1, weight=1)
        heading = (T("All {n} songs look good.", n=r.total) if r.is_clean()
                   else N(r.total, "{n} song checked. What needs attention:",
                          "{n} songs checked. What needs attention:"))
        ttk.Label(f, text=heading, font=self.app.bold).grid(row=0, column=0, columnspan=2, sticky="w")
        self.txt = tk.Text(f, height=22, width=84, wrap="word", bg=p.bg, fg=p.fg, relief="flat",
                           borderwidth=8, font=(MONO_FONT, 9))
        self.txt.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        sb = ttk.Scrollbar(f, command=self.txt.yview)
        sb.grid(row=1, column=1, sticky="ns", pady=(8, 0))
        self.txt.configure(yscrollcommand=sb.set)
        self.txt.tag_configure("title", font=(MONO_FONT, 9, "bold"), spacing1=10)
        self.txt.tag_configure("hint", foreground=p.dim)
        self._fill()
        self.txt.configure(state="disabled")

        b = ttk.Frame(f)
        b.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.copies_btn = ttk.Button(b, command=self._remove_copies, text=N(
            len(r.copies), "Send {n} copy to the Recycle Bin", "Send {n} copies to the Recycle Bin"))
        self.copies_btn.pack(side="left")
        self.covers_btn = ttk.Button(b, command=self._square_covers, text=N(
            len(r.wide_cover), "Make {n} cover square", "Make {n} covers square"))
        self.covers_btn.pack(side="left", padx=(6, 0))
        if not r.copies:
            self.copies_btn.state(["disabled"])
        if not r.wide_cover:
            self.covers_btn.state(["disabled"])
        ttk.Button(b, text=T("Close"), style=ACCENT_BUTTON, command=self.destroy).pack(side="right")

    def _section(self, paths, one, many, hint):
        """A title with the count, what to do, then the songs."""
        if not paths:
            return
        self.txt.insert("end", N(len(paths), one, many) + "\n", "title")
        self.txt.insert("end", hint + "\n", "hint")
        for path in paths:
            self.txt.insert("end", "   " + str(path.relative_to(self.report.base)) + "\n")

    def _fill(self):
        r = self.report
        if r.is_clean():
            self.txt.insert("end", T("Nothing to do: every song is trimmed, evened and has lyrics "
                                     "and a square cover, and there are no extra copies.") + "\n")
            return
        self._section([main for main, _ in r.copies], "{n} song is also in a playlist folder",
                      "{n} songs are also in a playlist folder",
                      T("The same video is in the main folder and in a playlist folder. The playlist "
                        "copy keeps the playlist complete, so the main-folder copy can go: "
                        '"Send … to the Recycle Bin" (you can restore it from there).'))
        self._section(r.wide_cover, "{n} song with a cover that isn't square",
                      "{n} songs with a cover that isn't square",
                      T('"Make … square" keeps the centre of the picture. The sound is not touched.'))
        self._section(r.not_trimmed, "{n} song not trimmed yet", "{n} songs not trimmed yet",
                      T('Press "Trim silence".'))
        self._section(r.not_evened, "{n} song with its volume not evened yet",
                      "{n} songs with their volume not evened yet", T('Press "Even volume".'))
        self._section(r.no_lyrics, "{n} song without lyrics", "{n} songs without lyrics",
                      T('Press "Add lyrics". Songs the lyrics database doesn\'t know stay without them.'))
        self._section(r.no_cover, "{n} song without a cover", "{n} songs without a cover",
                      T("The video had no picture, or the song wasn't downloaded with this app."))
        self._section(r.unreadable, "{n} song that can't be read", "{n} songs that can't be read",
                      T("The file may be damaged: download it again."))

    # --- the fixes ------------------------------------------------------------
    def _remove_copies(self):
        n = len(self.report.copies)
        ask = N(n, "Send {n} main-folder copy to the Recycle Bin?\n\nIts playlist copy stays. "
                   "You can restore it from the Recycle Bin.",
                "Send {n} main-folder copies to the Recycle Bin?\n\nTheir playlist copies stay. "
                "You can restore them from the Recycle Bin.")
        if messagebox.askyesno(T(APP_NAME), ask, parent=self):
            self.destroy()
            self.app.remove_copies(self.report.copies)

    def _square_covers(self):
        self.destroy()
        self.app.square_covers(self.report.wide_cover)
