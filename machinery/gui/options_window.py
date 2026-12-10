"""
options_window.py - the ⚙ Options window.

Modal: the main window (and its language button) waits while it's open, so
its texts never need re-translating.
"""

import tkinter as tk
from tkinter import messagebox, ttk

import yt_dlp.version

from ..i18n import T
from ..settings import DEFAULT_SETTINGS, SettingsError, save_settings, validate
from . import APP_NAME
from .theme import ACCENT_BUTTON


class OptionsWindow(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title(T("{app} · Options", app=T(APP_NAME)))
        self.transient(app.root)
        self.resizable(False, False)
        s = app.settings
        self.v = {
            "music_folder": tk.StringVar(value=s["music_folder"]),
            "name_format": tk.StringVar(value=s["name_format"]),
            "pause_min": tk.StringVar(value=str(s["pause_min"])),
            "pause_max": tk.StringVar(value=str(s["pause_max"])),
            "add_pasted_links_to_file": tk.BooleanVar(value=s["add_pasted_links_to_file"]),
            "square_covers": tk.BooleanVar(value=s["square_covers"]),
            "silence_threshold_db": tk.StringVar(value=str(s["silence_threshold_db"])),
            "keep_before": tk.StringVar(value=str(s["keep_before"])),
            "keep_after": tk.StringVar(value=str(s["keep_after"])),
            "replace_existing_lyrics": tk.BooleanVar(value=s["replace_existing_lyrics"]),
            "even_volume": tk.BooleanVar(value=s["even_volume"]),
            "target_loudness": tk.StringVar(value=str(s["target_loudness"])),
        }
        self._build()
        self.grab_set()

    def _build(self):
        f = ttk.Frame(self, padding=16)
        f.pack(fill="both", expand=True)
        r = 0

        def section(text):
            nonlocal r
            ttk.Label(f, text=T(text), font=self.app.bold).grid(row=r, column=0, columnspan=4, sticky="w",
                                                                 pady=(0 if r == 0 else 14, 4))
            r += 1

        def row(label, *widgets):
            nonlocal r
            ttk.Label(f, text=T(label) if label else "").grid(row=r, column=0, sticky="w",
                                                              padx=(12, 12), pady=3)
            for c, w in enumerate(widgets, start=1):
                w.grid(row=r, column=c, sticky="w", pady=3)
            r += 1

        section("Downloads")
        row("Music folder:", ttk.Entry(f, textvariable=self.v["music_folder"], width=24))
        names = ttk.Frame(f)
        ttk.Radiobutton(names, text=T("Artist - Song"), value="{artist} - {song}",
                        variable=self.v["name_format"]).pack(side="left")
        ttk.Radiobutton(names, text=T("Song"), value="{song}",
                        variable=self.v["name_format"]).pack(side="left", padx=(12, 0))
        row("File names:", names)
        pause = ttk.Frame(f)
        ttk.Spinbox(pause, from_=0, to=60, width=5, textvariable=self.v["pause_min"]).pack(side="left")
        ttk.Label(pause, text=T("  to  ")).pack(side="left")
        ttk.Spinbox(pause, from_=0, to=60, width=5, textvariable=self.v["pause_max"]).pack(side="left")
        ttk.Label(pause, text=T("  seconds")).pack(side="left")
        row("Pause between downloads:", pause)
        row("", ttk.Checkbutton(f, text=T("Add pasted links to the links file"),
                                variable=self.v["add_pasted_links_to_file"]))
        row("", ttk.Checkbutton(f, text=T("Square covers (keep the centre of the video picture)"),
                                variable=self.v["square_covers"]))

        section("Trimming silence")
        th = ttk.Frame(f)
        ttk.Spinbox(th, from_=-90, to=-10, increment=1, width=6,
                    textvariable=self.v["silence_threshold_db"]).pack(side="left")
        ttk.Label(th, text=T("  dBFS   (lower = only real silence counts)")).pack(side="left")
        row("Silence is below:", th)
        keep = ttk.Frame(f)
        ttk.Spinbox(keep, from_=0, to=5, increment=0.05, width=6,
                    textvariable=self.v["keep_before"]).pack(side="left")
        ttk.Label(keep, text=T("  s before   ")).pack(side="left")
        ttk.Spinbox(keep, from_=0, to=10, increment=0.1, width=6,
                    textvariable=self.v["keep_after"]).pack(side="left")
        ttk.Label(keep, text=T("  s after the sound")).pack(side="left")
        row("Silence to keep:", keep)

        section("Volume")
        row("", ttk.Checkbutton(f, text=T('Even the volume in "Do everything" and for pasted links'),
                                variable=self.v["even_volume"]))
        loud = ttk.Frame(f)
        ttk.Spinbox(loud, from_=-30, to=-6, increment=1, width=6,
                    textvariable=self.v["target_loudness"]).pack(side="left")
        ttk.Label(loud, text=T("  LUFS   (YouTube and Spotify: about -14; lower = quieter)")).pack(side="left")
        row("Target volume:", loud)

        section("Lyrics")
        row("", ttk.Checkbutton(f, text=T("Replace lyrics that are already there"),
                                variable=self.v["replace_existing_lyrics"]))

        section("Maintenance")
        upd = ttk.Frame(f)
        ttk.Button(upd, text=T("Update yt-dlp"), command=self._update).pack(side="left")
        ttk.Label(upd, text=T("   installed: {version}", version=yt_dlp.version.__version__)).pack(side="left")
        row("", upd)

        b = ttk.Frame(f)
        b.grid(row=r, column=0, columnspan=4, sticky="ew", pady=(18, 0))
        ttk.Button(b, text=T("Restore defaults"), command=self._defaults).pack(side="left")
        ttk.Button(b, text=T("Save"), style=ACCENT_BUTTON, command=self._save).pack(side="right")
        ttk.Button(b, text=T("Cancel"), command=self.destroy).pack(side="right", padx=6)

    def _defaults(self):
        for k, var in self.v.items():
            d = DEFAULT_SETTINGS[k]
            var.set(d if isinstance(var, tk.BooleanVar) else str(d))

    def _update(self):
        self.destroy()
        self.app.update_ytdlp()

    def _save(self):
        """Check every value with the rules in settings.py; save only if all are fine."""
        typed = {key: var.get() for key, var in self.v.items()}  # numbers arrive as text
        try:
            new = validate(dict(self.app.settings, **typed))
        except SettingsError as e:
            messagebox.showerror(T("Options"), str(e), parent=self)
            return
        old_folder = self.app.settings["music_folder"]
        folder = new["music_folder"]
        self.app.settings.update(new)
        save_settings(self.app.settings)
        if folder != old_folder:
            messagebox.showinfo(T("Options"), T('New songs will go to "{new}". Songs already in '
                                                '"{old}" stay there (they won\'t be downloaded again); '
                                                "move them yourself if you want them together.",
                                                new=folder, old=old_folder), parent=self)
        self.app.log(T("Options saved."), "detail")
        self.app._apply_language()  # texts that depend on Options ("Do everything (… volume …)")
        self.destroy()
