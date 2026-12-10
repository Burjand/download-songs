"""
app.py - the main window.

    header       title, language button, ⚙ Options, ?
    banner       "yt-dlp is N days old [Update now]" (only when it is)
    links        which links file (Edit links opens it); a link or "? Artist - Song"
    actions      Download list, Trim silence, Even volume, Add lyrics, Do everything
    tools        Retry failed links, Check library
    progress     task line, current file, Total and File bars
    log          what happens under the hood (can be hidden)
    bottom       status line, Open music folder, Cancel

The tasks themselves run in the background through runner.TaskRunner, which
calls the on_* methods below with their progress. When a long one ends while
you are in another window, notify.py gets your attention. placement.py
remembers where the window was.
"""

import time
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import yt_dlp.version

from .. import __version__, core, network
from ..core.links import is_search, search_words
from ..core.update import OLD_AFTER_DAYS, installed_ytdlp_version, ytdlp_age_days
from ..i18n import N, T, language, set_language
from ..logfiles import LOG_KEEP_DAYS, cleanup_old_logs
from .. import paths
from ..requirements import program_problems
from ..settings import links_path, music_dir, save_settings
from . import APP_NAME
from .help_window import HelpWindow
from . import notify, placement
from .helpers import (PlaceholderEntry, add_context_menu, entry_menu, open_folder, open_in_notepad,
                      shorten, text_menu)
from .library_window import LibraryWindow
from .options_window import OptionsWindow
from .runner import TaskRunner
from .theme import ACCENT_BUTTON, MONO_FONT, SWITCH, Palette, apply_theme, sv_ttk, windows_dark_mode

LOG_MAX_LINES = 4000  # the log widget keeps the last lines only; the full log is in the file


class App:
    def __init__(self, root: tk.Tk, settings: dict, settings_problems: list[str] = ()):
        self.root = root
        self.settings = settings
        self.settings_problems = list(settings_problems)  # wrong values found in settings.json
        self.palette = Palette(windows_dark_mode())
        self.runner = TaskRunner(root, self)
        self.close_when_done = False
        # Language: every widget with a fixed text is registered here, so the
        # language button can re-label them all without rebuilding the window.
        self._texts: list[tuple[tk.Misc, object]] = []
        self._idle_task = "Ready"   # English key of the task line when idle
        self._last_result = None    # (Summary, cancelled) of the last task
        self._after_task = None     # called with the Summary when the current task ends well
        self._started_at = 0.0      # time.monotonic() when the current task started
        self._task_needs: str | None = None   # the website the current task needs (network.py)
        self._connection_lost = False         # the last task failed because the internet went away
        self._ytdlp_age: int | None = None   # days, when yt-dlp is old enough to warn about
        self._ytdlp_updated = False
        self.help_win: HelpWindow | None = None

        root.title(T(APP_NAME))
        try:
            self.icon = tk.PhotoImage(file=str(paths.ICON_FILE))
            root.iconphoto(True, self.icon)
        except tk.TclError:
            pass
        self.themed = apply_theme(self.palette.dark)
        self.bold = tkfont.nametofont("TkDefaultFont").copy()
        self.bold.configure(weight="bold")
        self.title_font = tkfont.nametofont("TkDefaultFont").copy()
        self.title_font.configure(size=self.title_font.cget("size") + 4, weight="bold")

        self._build()
        placement.restore(root, settings)
        self._startup_checks()
        root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ================================================================ language
    def tr(self, widget, text):
        """Give a widget a text that follows the language button.
        text: an English text (translated with T), or a function returning the text."""
        make = text if callable(text) else (lambda: T(text))
        self._texts.append((widget, make))
        widget.configure(text=make())
        return widget

    def toggle_language(self):
        new = "es" if language() == "en" else "en"
        set_language(new)
        self._save_setting("language", new)
        self._apply_language()
        self.log(T("Language: English"), "detail")

    def _apply_language(self):
        """Re-label everything (also after Options change a text, e.g. "Do everything")."""
        self.root.title(T(APP_NAME))
        for widget, make in self._texts:
            widget.configure(text=make())
        self.url_entry.set_placeholder(T("a YouTube link, or  ? Artist - Song"))
        self._refresh_links_label()
        self._refresh_retry()
        if not self.runner.busy:  # while a task runs, the engine's next message updates these
            self.task_var.set(T(self._idle_task))
            if self._last_result:
                self._show_result(*self._last_result)
        if self.help_win is not None and self.help_win.winfo_exists():
            self.help_win.fill()

    # ================================================================== layout
    def _build(self):
        f = ttk.Frame(self.root, padding=16)
        f.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        f.columnconfigure(1, weight=1)
        self._build_header(f)
        self._build_links(f)
        self._build_actions(f)
        ttk.Separator(f).grid(row=7, column=0, columnspan=3, sticky="ew", pady=14)
        self._build_progress(f)
        self._build_log(f)
        self._build_bottom(f)
        self._busy_widgets = [self.options_btn, self.choose_btn, self.default_btn, self.url_entry,
                              self.paste_btn, self.full_chk, self.btn_download, self.btn_trim,
                              self.btn_volume, self.btn_lyrics, self.btn_all, self.btn_retry, self.btn_check,
                              self.banner_btn]
        self._refresh_links_label()
        self._refresh_retry()
        self.root.minsize(620, 0)

    def _build_header(self, f):
        top = ttk.Frame(f)
        top.grid(row=0, column=0, columnspan=3, sticky="ew")
        hdr = ttk.Frame(top)
        hdr.pack(fill="x")
        self._build_banner(top)
        self.tr(ttk.Label(hdr, font=self.title_font), lambda: "♫  " + T(APP_NAME)).pack(side="left")
        ttk.Button(hdr, text="?", width=3, command=self.show_help).pack(side="right")
        self.options_btn = self.tr(ttk.Button(hdr, command=self.show_options), "⚙  Options")
        self.options_btn.pack(side="right", padx=(0, 6))
        # shows the language you switch TO, written in that language
        self.lang_btn = self.tr(ttk.Button(hdr, command=self.toggle_language),
                                lambda: "Español" if language() == "en" else "English")
        self.lang_btn.pack(side="right", padx=(0, 6))

    def _build_banner(self, parent):
        """The orange "yt-dlp is old" line; shown by _check_ytdlp_age() when needed."""
        self.banner = ttk.Frame(parent)
        self.banner_lbl = self.tr(ttk.Label(self.banner, font=self.bold, foreground=self.palette.warn,
                                            wraplength=470), self._banner_text)
        self.banner_lbl.pack(side="left", fill="x", expand=True)
        self.banner_btn = self.tr(ttk.Button(self.banner, command=self.update_ytdlp), "Update now")
        self.banner_btn.pack(side="right")

    def _banner_text(self) -> str:
        if self._ytdlp_updated:
            return T("yt-dlp was updated. Close and reopen the app to use the new version.")
        if self._ytdlp_age is None:
            return ""
        return T("yt-dlp is {days} days old. Old versions cause most download failures.",
                 days=self._ytdlp_age)

    def _show_banner(self):
        self.banner_lbl.configure(text=self._banner_text())
        if self._ytdlp_updated:
            self.banner_btn.pack_forget()
        if not self.banner.winfo_ismapped():
            self.banner.pack(fill="x", pady=(12, 0))

    def _build_links(self, f):
        self.tr(ttk.Label(f), "Links file:").grid(row=1, column=0, sticky="w", pady=(14, 4))
        self.links_var = tk.StringVar()
        ttk.Label(f, textvariable=self.links_var).grid(row=1, column=1, sticky="w", padx=8, pady=(14, 4))
        lf = ttk.Frame(f)
        lf.grid(row=1, column=2, sticky="e", pady=(14, 4))
        self.tr(ttk.Button(lf, command=self.edit_links), "Edit links").pack(side="left", padx=(0, 6))
        self.choose_btn = self.tr(ttk.Button(lf, command=self.choose_links), "Choose…")
        self.choose_btn.pack(side="left")
        self.default_btn = self.tr(ttk.Button(lf, command=self.default_links), "Default")
        self.default_btn.pack(side="left", padx=(6, 0))

        self.tr(ttk.Label(f), "Link or search:").grid(row=2, column=0, sticky="w", pady=4)
        self.url_var = tk.StringVar()
        self.url_entry = PlaceholderEntry(f, self.url_var, self.palette.dim,
                                          T("a YouTube link, or  ? Artist - Song"))
        self.url_entry.grid(row=2, column=1, sticky="ew", padx=8, pady=4)
        self.url_entry.bind("<Return>", lambda e: self.download_pasted())
        add_context_menu(self.url_entry, entry_menu(self.url_entry))
        self.paste_btn = self.tr(ttk.Button(f, command=self.download_pasted), "Download")
        self.paste_btn.grid(row=2, column=2, sticky="ew", pady=4)
        self.full_var = tk.BooleanVar(value=self.settings["full_treatment_for_pasted"])
        self.full_chk = self.tr(
            ttk.Checkbutton(f, variable=self.full_var,
                            command=lambda: self._save_setting("full_treatment_for_pasted",
                                                               self.full_var.get())),
            lambda: T("also trim, even volume and add lyrics") if self.settings["even_volume"]
            else T("also trim and add lyrics"))
        self.full_chk.grid(row=3, column=1, sticky="w", padx=8)

    def _build_actions(self, f):
        acts = ttk.Frame(f)
        acts.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(14, 6))
        steps = [("btn_download", self.download_list, "Download list"),
                 ("btn_trim", self.trim, "Trim silence"),
                 ("btn_volume", self.even_volume, "Even volume"),
                 ("btn_lyrics", self.lyrics, "Add lyrics")]
        last = len(steps) - 1
        for c, (attr, command, text) in enumerate(steps):
            acts.columnconfigure(c, weight=1, uniform="a")
            button = self.tr(ttk.Button(acts, command=command), text)
            button.grid(row=0, column=c, sticky="ew", padx=(0 if c == 0 else 4, 0 if c == last else 4))
            setattr(self, attr, button)
        self.btn_all = self.tr(ttk.Button(f, style=ACCENT_BUTTON, command=self.do_everything),
                               lambda: T("▶   Do everything   (download → trim → volume → lyrics)")
                               if self.settings["even_volume"]
                               else T("▶   Do everything   (download → trim → lyrics)"))
        self.btn_all.grid(row=5, column=0, columnspan=3, sticky="ew")
        tools = ttk.Frame(f)
        tools.grid(row=6, column=0, columnspan=3, sticky="ew", pady=(6, 0))
        for c in range(2):
            tools.columnconfigure(c, weight=1, uniform="t")
        self.btn_retry = self.tr(ttk.Button(tools, command=self.retry_failed), self._retry_text)
        self.btn_retry.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.btn_check = self.tr(ttk.Button(tools, command=self.check_library), "Check library…")
        self.btn_check.grid(row=0, column=1, sticky="ew", padx=(4, 0))

    def _build_progress(self, f):
        self.task_var = tk.StringVar(value=T(self._idle_task))
        ttk.Label(f, textvariable=self.task_var, font=self.bold).grid(row=8, column=0, columnspan=3, sticky="w")
        self.item_var = tk.StringVar(value="")
        ttk.Label(f, textvariable=self.item_var).grid(row=9, column=0, columnspan=3, sticky="w", pady=(2, 6))
        self.tr(ttk.Label(f), "Total").grid(row=10, column=0, sticky="w")
        self.total_bar = ttk.Progressbar(f, maximum=100)
        self.total_bar.grid(row=10, column=1, sticky="ew", padx=8, pady=3)
        self.total_pct = ttk.Label(f, text="", width=18)
        self.total_pct.grid(row=10, column=2, sticky="w")
        self.tr(ttk.Label(f), "File").grid(row=11, column=0, sticky="w")
        self.file_bar = ttk.Progressbar(f, maximum=100)
        self.file_bar.grid(row=11, column=1, sticky="ew", padx=8, pady=3)
        self.file_txt = ttk.Label(f, text="", width=18)
        self.file_txt.grid(row=11, column=2, sticky="w")

    def _build_log(self, f):
        self.show_log_var = tk.BooleanVar(value=self.settings["show_log"])
        self.tr(ttk.Checkbutton(f, variable=self.show_log_var, style=SWITCH, command=self._toggle_log),
                "Show log").grid(row=12, column=0, columnspan=3, sticky="w", pady=(10, 4))
        self.log_frame = ttk.Frame(f)
        self.log_frame.grid(row=13, column=0, columnspan=3, sticky="nsew")
        f.rowconfigure(13, weight=1)
        self.log_frame.columnconfigure(0, weight=1)
        self.log_frame.rowconfigure(0, weight=1)
        p = self.palette
        self.log_text = tk.Text(self.log_frame, height=11, width=86, wrap="word", state="disabled",
                                bg=p.bg, fg=p.fg, relief="flat", borderwidth=6, font=(MONO_FONT, 9))
        self.log_text.grid(row=0, column=0, sticky="nsew")
        add_context_menu(self.log_text, text_menu(self.log_text))
        sb = ttk.Scrollbar(self.log_frame, command=self.log_text.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.log_text.configure(yscrollcommand=sb.set)
        for level, color in p.log_colors.items():
            self.log_text.tag_configure(level, foreground=color)
        self.log_text.tag_configure("header", foreground=p.fg, font=(MONO_FONT, 9, "bold"))
        if not self.show_log_var.get():
            self.log_frame.grid_remove()

    def _build_bottom(self, f):
        bottom = ttk.Frame(f)
        bottom.grid(row=14, column=0, columnspan=3, sticky="ew", pady=(12, 0))
        self.status_var = tk.StringVar(value="")
        self.status_lbl = ttk.Label(bottom, textvariable=self.status_var, font=self.bold)
        self.status_lbl.pack(side="left")
        self.cancel_btn = self.tr(ttk.Button(bottom, command=self.cancel), "Cancel")
        self.cancel_btn.pack(side="right")
        self.cancel_btn.state(["disabled"])
        self.tr(ttk.Button(bottom, command=lambda: open_folder(music_dir(self.settings))),
                "Open music folder").pack(side="right", padx=(0, 6))

    # ================================================================= startup
    def _startup_checks(self):
        deleted = cleanup_old_logs()
        links = links_path(self.settings)
        if not links.exists() and not self.settings["links_file"]:
            self._write_links_template(links)
        self.log(T("Ready · version {app_version} · yt-dlp {version} · songs go to {folder}",
                   app_version=__version__, version=yt_dlp.version.__version__,
                   folder=music_dir(self.settings)), "info")
        if deleted:
            self.log(N(deleted, "Deleted {n} log file older than {days} days.",
                       "Deleted {n} log files older than {days} days.", days=LOG_KEEP_DAYS), "detail")
        if sv_ttk is None:
            self.log(T("The Windows 11 look needs sv-ttk:  {command}",
                       command="python -m pip install sv-ttk"), "warning")
        elif not self.themed:
            self.log(T("The Windows 11 look couldn't be loaded this time; the window uses the plain "
                       "look. Close and reopen the app to try again."), "warning")
        for problem in program_problems():
            self.log(T("PROBLEM: ") + problem, "error")
        for problem in self.settings_problems:
            self.log(problem, "warning")
        self._check_ytdlp_age()

    def _check_ytdlp_age(self):
        version = installed_ytdlp_version()
        age = ytdlp_age_days(version)
        if age is not None and age > OLD_AFTER_DAYS:
            self._ytdlp_age = age
            self._show_banner()
            self.log(T("yt-dlp {version} is {days} days old: update it (button at the top).",
                       version=version, days=age), "warning")

    # ============================================================== links file
    @staticmethod
    def _write_links_template(path: Path):
        path.write_text(T("# Paste one YouTube link per line (songs or playlists).\n"
                          "# Or search by name: start the line with ?   for example:\n"
                          "#     ? Artist - Song\n"
                          "# Lines starting with # are ignored.\n"), encoding="utf-8")

    def edit_links(self):
        """Open the links file in Notepad (created first if it doesn't exist yet)."""
        path = links_path(self.settings)
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            self._write_links_template(path)
        open_in_notepad(path)

    def _refresh_links_label(self):
        path = links_path(self.settings)
        default = not self.settings["links_file"]
        where = T("  (default)") if default else f"  ({path.parent})"
        self.links_var.set(shorten(path.name + where, 60))
        self.default_btn.state(["disabled"] if default or self.runner.busy else ["!disabled"])

    def choose_links(self):
        current = links_path(self.settings)
        chosen = filedialog.askopenfilename(title=T("Choose the links file"), initialdir=current.parent,
                                            filetypes=[(T("Text files"), "*.txt"), (T("All files"), "*.*")])
        if chosen:
            self._save_setting("links_file", str(Path(chosen)))
            self._refresh_links_label()

    def default_links(self):
        self._save_setting("links_file", "")
        self._refresh_links_label()

    def _retry_text(self) -> str:
        n = len(core.failed_links())
        return N(n, "↻  Retry {n} failed link", "↻  Retry {n} failed links") if n else T("↻  Retry failed links")

    def _refresh_retry(self):
        """The Retry button shows how many links failed last time (disabled if none)."""
        self.btn_retry.configure(text=self._retry_text())
        empty = not core.failed_links()
        self.btn_retry.state(["disabled"] if empty or self.runner.busy else ["!disabled"])

    def _save_setting(self, key, value):
        self.settings[key] = value
        save_settings(self.settings)

    def _links_from_file(self) -> list[str] | None:
        path = links_path(self.settings)
        if not path.exists():
            messagebox.showwarning(T(APP_NAME), T("The links file doesn't exist:\n{path}", path=path))
            return None
        links = core.read_links(path)
        if not links:
            messagebox.showinfo(T(APP_NAME), T("{name} has no links yet.\n\n"
                                               "Put one YouTube link per line, save it, and try again.",
                                               name=path.name))
            return None
        return links

    # ================================================================= actions
    # Each action builds a job(reporter, cancel_token, summary) and starts it.
    # The settings are copied first, so changing Options during a task can't
    # affect the task that is running.
    def _replace_found_searches(self, s):
        """on_found for the links file: a "? search" line becomes the link it found."""
        path = links_path(s)
        return lambda line, url: core.record_found_link(path, line, url)

    def download_list(self):
        links = self._links_from_file()
        if links:
            s = dict(self.settings)
            found = self._replace_found_searches(s)
            self._start("Download list",
                        lambda rep, c, summ: core.download(links, s, rep, c, summ, on_found=found),
                        needs=network.YOUTUBE)

    def retry_failed(self):
        links = core.failed_links()
        if links:
            s = dict(self.settings)
            found = self._replace_found_searches(s)
            self._start("Retry failed links",
                        lambda rep, c, summ: core.download(links, s, rep, c, summ, on_found=found),
                        needs=network.YOUTUBE)

    def trim(self):
        s = dict(self.settings)
        self._start("Trim silence", lambda rep, c, summ: core.trim(None, s, rep, c, summ))

    def even_volume(self):
        s = dict(self.settings)
        self._start("Even volume", lambda rep, c, summ: core.even_volume(None, s, rep, c, summ))

    def lyrics(self):
        s = dict(self.settings)
        self._start("Add lyrics", lambda rep, c, summ: core.add_lyrics(None, s, rep, c, summ),
                    needs=network.LYRICS)

    def do_everything(self):
        links = self._links_from_file()
        if not links:
            return
        s = dict(self.settings)
        found = self._replace_found_searches(s)

        def job(rep, c, summ):
            core.download(links, s, rep, c, summ, on_found=found)
            core.trim(None, s, rep, c, summ)
            if s["even_volume"]:
                core.even_volume(None, s, rep, c, summ)
            core.add_lyrics(None, s, rep, c, summ)
        self._start("Do everything", job, needs=network.YOUTUBE)

    def _pasted_line(self) -> str | None:
        """What the paste box asks for: a link, a "? search", or None (nothing to do)."""
        text = self.url_entry.value().strip()
        if not text:
            self.url_entry.focus_set()
            return None
        if is_search(text):
            return f"? {search_words(text)}"
        if "://" not in text and (" " in text or "." not in text):
            # words, not a link: offer to search (and teach the "?" shortcut)
            ask = T('"{words}" is not a link.\n\nSearch YouTube for it and download the best match?\n\n'
                    "Tip: start with ? to search directly, e.g.  ? Artist - Song", words=text)
            return f"? {text}" if messagebox.askyesno(T(APP_NAME), ask) else None
        url = text if "://" in text else "https://" + text
        if not any(h in url for h in ("youtube.com/", "youtu.be/")):
            if not messagebox.askyesno(T(APP_NAME), T("This doesn't look like a YouTube link:\n\n"
                                                      "{url}\n\nTry anyway?", url=url)):
                return None
        return url

    def download_pasted(self):
        if self.runner.busy:
            return
        line = self._pasted_line()
        if line is None:
            return
        s = dict(self.settings)
        full = self.full_var.get()
        path = links_path(s)
        found = None
        if s["add_pasted_links_to_file"]:
            if is_search(line):  # add the link it finds, with the search as a comment
                found = lambda search, url: core.add_link_to_file(url, path, comment=search)  # noqa: E731
            else:
                core.add_link_to_file(line, path)

        def job(rep, c, summ):
            core.download([line], s, rep, c, summ, write_failed_file=False, on_found=found)
            if full and summ.new_files:
                new = list(summ.new_files)
                core.trim(new, s, rep, c, summ)
                if s["even_volume"]:
                    core.even_volume(new, s, rep, c, summ)
                core.add_lyrics(new, s, rep, c, summ, write_not_found_file=False)
        if not full:
            name = "Download link"
        elif s["even_volume"]:
            name = "Download link + trim + volume + lyrics"
        else:
            name = "Download link + trim + lyrics"
        if self._start(name, job, needs=network.YOUTUBE):
            self.url_entry.set_value("")  # (kept if the task couldn't start, e.g. without internet)

    def check_library(self):
        s = dict(self.settings)

        def job(rep, c, summ):
            summ.report = core.check_library(s, rep, c, summ)
        self._start("Check library", job,
                    after=lambda summary: summary.report and LibraryWindow(self, summary.report))

    def remove_copies(self, copies):
        s = dict(self.settings)
        self._start("Remove copies", lambda rep, c, summ: core.remove_copies(copies, s, rep, c, summ))

    def square_covers(self, files):
        s = dict(self.settings)
        self._start("Square covers", lambda rep, c, summ: core.square_covers(files, s, rep, c, summ))

    def update_ytdlp(self):
        def job(rep, c, summ):
            if not core.update_ytdlp(rep):
                summ.counts["errors"] += 1

        def after(summary):
            if summary.is_clean():  # the new version is used after a restart: say so at the top
                self._ytdlp_updated = True
                self._show_banner()
        self._start("Update yt-dlp", job, cancellable=False, after=after, needs=network.UPDATES)

    # ========================================================= running a task
    def _start(self, name: str, job, cancellable: bool = True, after=None, needs: str | None = None) -> bool:
        """Start a task; True if it started.
        name: the task's English name (shown translated).
        after(summary): called on the main thread if the task ends without Cancel.
        needs: the website the task needs (network.YOUTUBE...); without a
        connection to it, a clear message is shown instead of starting."""
        if self.runner.busy:
            return False
        if needs and not network.reachable(needs):
            self.log(T("No internet connection (can't reach {site}).", site=needs), "error")
            messagebox.showwarning(T(APP_NAME), T(
                "No internet connection.\n\nThe app needs the internet to download songs, lyrics and "
                "updates, and it can't reach {site} right now.\n\nCheck that the computer is connected "
                "(Wi-Fi or cable) and try again.", site=needs))
            return False
        self._after_task = after
        self._task_needs = needs
        self._connection_lost = False
        shown = T(name)
        self._set_busy(True, cancellable)
        self._last_result = None
        self.status_var.set("")
        self.status_lbl.configure(foreground="")
        self.task_var.set(shown)
        self.item_var.set("")
        self._set_bar(self.total_bar, 0)
        self._set_bar(self.file_bar, 0)
        self.total_pct.configure(text="")
        self.file_txt.configure(text="")
        self.log(f"── {shown} · {time.strftime('%H:%M')} " + "─" * 40, "header")
        self._started_at = time.monotonic()
        self.runner.start(shown, job)
        return True

    def cancel(self):
        if self.runner.busy:
            self.runner.cancel()
            self.cancel_btn.state(["disabled"])
            self.status_var.set(T("Cancelling… (stopping at a safe point)"))

    def _set_busy(self, busy: bool, cancellable: bool = True):
        for w in self._busy_widgets:
            w.state(["disabled"] if busy else ["!disabled"])
        if not busy:
            self._refresh_links_label()  # re-disables "Default" if appropriate
            self._refresh_retry()        # ...and "Retry", which also shows the new count
        self.cancel_btn.state(["!disabled"] if busy and cancellable else ["disabled"])

    @staticmethod
    def _set_bar(bar: ttk.Progressbar, fraction):
        """fraction 0..1, or None for "busy, amount unknown" (a moving bar)."""
        if fraction is None:
            if str(bar.cget("mode")) != "indeterminate":
                bar.configure(mode="indeterminate")
                bar.start(12)
        else:
            if str(bar.cget("mode")) != "determinate":
                bar.stop()
                bar.configure(mode="determinate")
            bar["value"] = max(0.0, min(1.0, fraction)) * 100

    # --- called by the TaskRunner, on the main thread ---------------------------
    def on_log(self, text, level):
        self.log(text, level)

    def on_task(self, text, fraction):
        self.task_var.set(text)
        self._set_bar(self.total_bar, fraction)
        self.total_pct.configure(text="" if fraction is None else f"{fraction:.0%}")

    def on_item(self, text):
        self.item_var.set(shorten(text, 80))

    def on_file(self, fraction, text):
        self._set_bar(self.file_bar, 0 if fraction is None else fraction)
        self.file_txt.configure(text=text or ("" if fraction is None else f"{fraction:.0%}"))

    def on_done(self, summary: core.Summary, cancelled: bool):
        after, self._after_task = self._after_task, None
        needs, self._task_needs = self._task_needs, None
        if needs and not cancelled and not summary.is_clean() and not network.reachable(needs):
            self._connection_lost = True  # the failures are most likely because of that
            self.log(T("The internet connection was lost during the task. When it's back, run the "
                       "task again: it continues where it stopped."), "error")
        self._set_busy(False)
        self._last_result = (summary, cancelled)
        self._show_result(summary, cancelled)
        self._idle_task = "Cancelled" if cancelled else "Done"
        self.task_var.set(T(self._idle_task))
        if not cancelled:
            self._set_bar(self.total_bar, 1.0)
            self.total_pct.configure(text="100%")
        self._set_bar(self.file_bar, 0)       # the current file is over either way
        self.file_txt.configure(text="")
        self.item_var.set("")
        if self.close_when_done:
            self._close()
            return
        if after is not None and not cancelled:
            after(summary)
        long_task = time.monotonic() - self._started_at > notify.LONG_TASK
        if long_task and not cancelled and not notify.is_in_front(self.root):
            notify.get_attention(self.root, summary.is_clean())

    def _show_result(self, summary: core.Summary, cancelled: bool):
        """The status line, in the current language (re-drawn if the language changes)."""
        text = summary.status_text(cancelled)
        if self._connection_lost:
            text += " · " + T("internet connection lost")
        self.status_var.set(text)
        ok = summary.is_clean(cancelled) and not self._connection_lost
        self.status_lbl.configure(foreground=self.palette.ok if ok else self.palette.warn)

    # ===================================================================== log
    def log(self, text: str, level: str = "info"):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", text + "\n", level)
        lines = int(self.log_text.index("end-1c").split(".")[0])
        if lines > LOG_MAX_LINES:
            self.log_text.delete("1.0", f"{lines - LOG_MAX_LINES}.0")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _toggle_log(self):
        show = self.show_log_var.get()
        if show:
            self.log_frame.grid()
        else:
            self.log_frame.grid_remove()
        self.root.geometry("")  # let the window shrink/grow to fit
        self._save_setting("show_log", show)

    # ============================================================ windows, close
    def show_help(self):
        if self.help_win is not None and self.help_win.winfo_exists():
            self.help_win.deiconify()
            self.help_win.lift()
            self.help_win.focus_set()
        else:
            self.help_win = HelpWindow(self.root, self.palette)

    def show_options(self):
        if not self.runner.busy:
            OptionsWindow(self)

    def on_close(self):
        if self.runner.busy:
            if messagebox.askyesno(T(APP_NAME), T("A task is running.\n\nCancel it and close? "
                                                  "It stops at a safe point, and running it again "
                                                  "continues where it stopped.")):
                self.close_when_done = True
                self.cancel()
            return
        self._close()

    def _close(self):
        """Remember where the window is, then close."""
        try:
            self.settings.update(placement.current(self.root, self.settings))
            save_settings(self.settings)
        except Exception:  # never block closing
            pass
        self.root.destroy()
