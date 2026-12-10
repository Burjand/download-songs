r"""
songs download.py - download songs from YouTube as MP3s, trim the silence and
add lyrics, from one small window. English or Spanish (button in the header).

Double-click it, or run:  python "songs download.py"
(Tip: rename it to "songs download.pyw" to open it without the black console
window behind it.)

Everything else lives in the "machinery" folder. Press ? in the window for help.
"""

import os
import queue
import sys
import threading
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MACHINERY = ROOT / "machinery"
sys.path.insert(0, str(MACHINERY))

# Started with pythonw (no console)? Give stray prints somewhere harmless to go.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import tkinter as tk  # noqa: E402
from tkinter import filedialog, messagebox, ttk  # noqa: E402
import tkinter.font as tkfont  # noqa: E402

import toolkit_settings as ts  # noqa: E402  (standard library only: always importable; sets the language)
from toolkit_lang import N, T, language, set_language  # noqa: E402

APP_NAME = "Songs download"  # English key; T(APP_NAME) is the name shown

# ----------------------------------------------------------------------------
# Missing packages: explain how to install them instead of crashing
# ----------------------------------------------------------------------------
_missing = ts.missing_packages()
_required_missing = [m for m in _missing if m[0] != "sv_ttk"]  # sv-ttk only changes the look
if _required_missing:
    _r = tk.Tk()
    _r.withdraw()
    unique = {}  # yt-dlp and yt-dlp-ejs come from the same pip package: list it once
    for _, pip, why in _required_missing:
        unique.setdefault(pip, T(why))
    names = "\n".join(f"  • {pip}  ({why})" for pip, why in unique.items())
    messagebox.showerror(T("{app}: missing Python packages", app=T(APP_NAME)),
                         T("These packages are not installed:\n\n{names}\n\n"
                           "Open PowerShell and run:\n\n{command}\n\nThen open the app again.",
                           names=names, command=ts.PIP_COMMAND))
    sys.exit(1)

import toolkit_core as core  # noqa: E402

try:
    import sv_ttk  # Windows 11 ("Sun Valley") look
except ImportError:
    sv_ttk = None


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def windows_dark_mode() -> bool:
    if os.name != "nt":
        return False
    try:
        import winreg
        key = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except OSError:
        return False


def shorten(text: str, limit: int = 70) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def open_in_explorer(path: Path):
    path.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        os.startfile(path)
    else:
        import subprocess
        subprocess.Popen(["xdg-open", str(path)])


class QueueReporter(core.Reporter):
    """Runs in the worker thread. Tkinter may only be touched from the main
    thread, so everything goes into a queue that the window reads 10x/second.
    Log lines are also written to machinery\\logs\\<date time> <task>.log."""
    def __init__(self, q: queue.Queue, log_path: Path):
        self.q = q
        self.file = open(log_path, "a", encoding="utf-8")

    def log(self, text, level="info"):
        self.file.write(f"{time.strftime('%H:%M:%S')}  {level.upper():<7}  {text}\n")
        self.file.flush()
        self.q.put(("log", text, level))

    def task(self, text, fraction=None):
        self.q.put(("task", text, fraction))

    def item(self, text):
        self.q.put(("item", text))

    def file_progress(self, fraction, text=""):
        self.q.put(("file", fraction, text))

    def close(self):
        self.file.close()


# ----------------------------------------------------------------------------
# Main window
# ----------------------------------------------------------------------------
class App:
    POLL_MS = 100

    def __init__(self, root: tk.Tk):
        self.root = root
        self.settings = ts.load_settings()
        self.q: queue.Queue = queue.Queue()
        self.worker: threading.Thread | None = None
        self.cancel_token: core.CancelToken | None = None
        self.close_when_done = False
        self.dark = windows_dark_mode()
        # Language: every widget with a fixed text is registered here, so the
        # language button can re-label them all without rebuilding the window.
        self._texts: list[tuple[tk.Misc, object]] = []
        self._idle_task = "Ready"          # English key of the task line when idle
        self._last_result = None           # (Summary, cancelled) of the last task
        self.help_win: HelpWindow | None = None

        root.title(T(APP_NAME))
        try:
            self.icon = tk.PhotoImage(file=str(ts.ICON_FILE))
            root.iconphoto(True, self.icon)
        except tk.TclError:
            pass
        if sv_ttk:
            sv_ttk.set_theme("dark" if self.dark else "light")
        self.bold = tkfont.nametofont("TkDefaultFont").copy()
        self.bold.configure(weight="bold")
        self.title_font = tkfont.nametofont("TkDefaultFont").copy()
        self.title_font.configure(size=self.title_font.cget("size") + 4, weight="bold")

        self._build()
        self._startup_checks()
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        root.after(self.POLL_MS, self._poll)

    # ------------------------------------------------------------ language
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
        self._log_now(T("Language: English"), "detail")

    def _apply_language(self):
        self.root.title(T(APP_NAME))
        for widget, make in self._texts:
            widget.configure(text=make())
        self._refresh_links_label()
        if not self.worker:  # while a task runs, the engine's next message updates these
            self.task_var.set(T(self._idle_task))
            if self._last_result:
                self._show_result(*self._last_result)
        if self.help_win is not None and self.help_win.winfo_exists():
            self.help_win.fill()

    # ------------------------------------------------------------------ layout
    def _build(self):
        f = ttk.Frame(self.root, padding=16)
        f.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        f.columnconfigure(1, weight=1)
        self.frame = f
        tr = self.tr

        # header: title, language, Options, ?
        hdr = ttk.Frame(f)
        hdr.grid(row=0, column=0, columnspan=3, sticky="ew")
        tr(ttk.Label(hdr, font=self.title_font), lambda: "♫  " + T(APP_NAME)).pack(side="left")
        ttk.Button(hdr, text="?", width=3, command=self.show_help).pack(side="right")
        self.options_btn = tr(ttk.Button(hdr, command=self.show_options), "⚙  Options")
        self.options_btn.pack(side="right", padx=(0, 6))
        # shows the language you switch TO, written in that language
        self.lang_btn = tr(ttk.Button(hdr, command=self.toggle_language),
                           lambda: "Español" if language() == "en" else "English")
        self.lang_btn.pack(side="right", padx=(0, 6))

        # links file
        tr(ttk.Label(f), "Links file:").grid(row=1, column=0, sticky="w", pady=(14, 4))
        self.links_var = tk.StringVar()
        ttk.Label(f, textvariable=self.links_var).grid(row=1, column=1, sticky="w", padx=8, pady=(14, 4))
        lf = ttk.Frame(f)
        lf.grid(row=1, column=2, sticky="e", pady=(14, 4))
        self.choose_btn = tr(ttk.Button(lf, command=self.choose_links), "Choose…")
        self.choose_btn.pack(side="left")
        self.default_btn = tr(ttk.Button(lf, command=self.default_links), "Default")
        self.default_btn.pack(side="left", padx=(6, 0))

        # pasted link
        tr(ttk.Label(f), "Paste a link:").grid(row=2, column=0, sticky="w", pady=4)
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(f, textvariable=self.url_var)
        self.url_entry.grid(row=2, column=1, sticky="ew", padx=8, pady=4)
        self.url_entry.bind("<Return>", lambda e: self.download_pasted())
        self.paste_btn = tr(ttk.Button(f, command=self.download_pasted), "Download")
        self.paste_btn.grid(row=2, column=2, sticky="ew", pady=4)
        self.full_var = tk.BooleanVar(value=self.settings["full_treatment_for_pasted"])
        self.full_chk = tr(ttk.Checkbutton(f, variable=self.full_var,
                                           command=lambda: self._save_setting("full_treatment_for_pasted",
                                                                              self.full_var.get())),
                           "also trim and add lyrics")
        self.full_chk.grid(row=3, column=1, sticky="w", padx=8)

        # actions
        acts = ttk.Frame(f)
        acts.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(14, 6))
        for c in range(3):
            acts.columnconfigure(c, weight=1, uniform="a")
        self.btn_download = tr(ttk.Button(acts, command=self.download_list), "Download list")
        self.btn_trim = tr(ttk.Button(acts, command=self.trim), "Trim silence")
        self.btn_lyrics = tr(ttk.Button(acts, command=self.lyrics), "Add lyrics")
        for c, b in enumerate((self.btn_download, self.btn_trim, self.btn_lyrics)):
            b.grid(row=0, column=c, sticky="ew", padx=(0 if c == 0 else 4, 0 if c == 2 else 4))
        style = "Accent.TButton" if sv_ttk else "TButton"
        self.btn_all = tr(ttk.Button(f, style=style, command=self.do_everything),
                          "▶   Do everything   (download → trim → lyrics)")
        self.btn_all.grid(row=5, column=0, columnspan=3, sticky="ew")

        ttk.Separator(f).grid(row=6, column=0, columnspan=3, sticky="ew", pady=14)

        # progress
        self.task_var = tk.StringVar(value=T(self._idle_task))
        ttk.Label(f, textvariable=self.task_var, font=self.bold).grid(row=7, column=0, columnspan=3, sticky="w")
        self.item_var = tk.StringVar(value="")
        ttk.Label(f, textvariable=self.item_var).grid(row=8, column=0, columnspan=3, sticky="w", pady=(2, 6))
        tr(ttk.Label(f), "Total").grid(row=9, column=0, sticky="w")
        self.total_bar = ttk.Progressbar(f, maximum=100)
        self.total_bar.grid(row=9, column=1, sticky="ew", padx=8, pady=3)
        self.total_pct = ttk.Label(f, text="", width=18)
        self.total_pct.grid(row=9, column=2, sticky="w")
        tr(ttk.Label(f), "File").grid(row=10, column=0, sticky="w")
        self.file_bar = ttk.Progressbar(f, maximum=100)
        self.file_bar.grid(row=10, column=1, sticky="ew", padx=8, pady=3)
        self.file_txt = ttk.Label(f, text="", width=18)
        self.file_txt.grid(row=10, column=2, sticky="w")

        # log
        self.show_log_var = tk.BooleanVar(value=self.settings["show_log"])
        chk_style = "Switch.TCheckbutton" if sv_ttk else "TCheckbutton"
        tr(ttk.Checkbutton(f, variable=self.show_log_var, style=chk_style, command=self._toggle_log),
           "Show log").grid(row=11, column=0, columnspan=3, sticky="w", pady=(10, 4))
        self.log_frame = ttk.Frame(f)
        self.log_frame.grid(row=12, column=0, columnspan=3, sticky="nsew")
        f.rowconfigure(12, weight=1)
        self.log_frame.columnconfigure(0, weight=1)
        self.log_frame.rowconfigure(0, weight=1)
        bg, fg = ("#1c1c1c", "#e6e6e6") if self.dark else ("#ffffff", "#1c1c1c")
        mono = "Consolas" if os.name == "nt" else "DejaVu Sans Mono"
        self.log = tk.Text(self.log_frame, height=11, width=86, wrap="word", state="disabled",
                           bg=bg, fg=fg, relief="flat", borderwidth=6, font=(mono, 9))
        self.log.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(self.log_frame, command=self.log.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.log.configure(yscrollcommand=sb.set)
        colors = ({"warning": "#ffb900", "error": "#ff6b6b", "success": "#6ccb5f", "detail": "#9a9a9a", "info": fg}
                  if self.dark else
                  {"warning": "#b35c00", "error": "#c42b1c", "success": "#0f7b0f", "detail": "#707070", "info": fg})
        for level, color in colors.items():
            self.log.tag_configure(level, foreground=color)
        self.log.tag_configure("header", foreground=fg, font=(mono, 9, "bold"))
        if not self.show_log_var.get():
            self.log_frame.grid_remove()

        # status + buttons
        bottom = ttk.Frame(f)
        bottom.grid(row=13, column=0, columnspan=3, sticky="ew", pady=(12, 0))
        self.status_var = tk.StringVar(value="")
        self.status_lbl = ttk.Label(bottom, textvariable=self.status_var, font=self.bold)
        self.status_lbl.pack(side="left")
        self.cancel_btn = tr(ttk.Button(bottom, command=self.cancel), "Cancel")
        self.cancel_btn.pack(side="right")
        self.cancel_btn.state(["disabled"])
        tr(ttk.Button(bottom, command=lambda: open_in_explorer(ts.music_dir(self.settings))),
           "Open music folder").pack(side="right", padx=(0, 6))

        self._busy_widgets = [self.options_btn, self.choose_btn, self.default_btn, self.url_entry,
                              self.paste_btn, self.full_chk, self.btn_download, self.btn_trim,
                              self.btn_lyrics, self.btn_all]
        self._refresh_links_label()
        self.root.minsize(620, 0)

    # ----------------------------------------------------------------- startup
    def _startup_checks(self):
        deleted = ts.cleanup_old_logs()
        links = ts.links_path(self.settings)
        if not links.exists() and not self.settings["links_file"]:
            links.write_text(T("# Paste one YouTube link per line (songs or playlists).\n"
                               "# Lines starting with # are ignored.\n"), encoding="utf-8")
        import yt_dlp.version
        self._log_now(T("Ready · yt-dlp {version} · songs go to {folder}\\",
                        version=yt_dlp.version.__version__, folder=ts.music_dir(self.settings).name), "info")
        if deleted:
            self._log_now(N(deleted, "Deleted {n} log file older than {days} days.",
                            "Deleted {n} log files older than {days} days.", days=ts.LOG_KEEP_DAYS), "detail")
        if sv_ttk is None:
            self._log_now(T("The Windows 11 look needs sv-ttk:  {command}",
                            command="python -m pip install sv-ttk"), "warning")
        for problem in ts.program_problems():
            self._log_now(T("PROBLEM: ") + problem, "error")

    # ------------------------------------------------------------- links file
    def _refresh_links_label(self):
        path = ts.links_path(self.settings)
        default = not self.settings["links_file"]
        where = T("  (default)") if default else f"  ({path.parent})"
        self.links_var.set(shorten(path.name + where, 60))
        self.default_btn.state(["disabled"] if default or self.worker else ["!disabled"])

    def choose_links(self):
        current = ts.links_path(self.settings)
        chosen = filedialog.askopenfilename(title=T("Choose the links file"), initialdir=current.parent,
                                            filetypes=[(T("Text files"), "*.txt"), (T("All files"), "*.*")])
        if chosen:
            self._save_setting("links_file", str(Path(chosen)))
            self._refresh_links_label()

    def default_links(self):
        self._save_setting("links_file", "")
        self._refresh_links_label()

    def _save_setting(self, key, value):
        self.settings[key] = value
        ts.save_settings(self.settings)

    # ----------------------------------------------------------------- actions
    def _links_from_file(self) -> list[str] | None:
        path = ts.links_path(self.settings)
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

    def download_list(self):
        links = self._links_from_file()
        if links:
            s = dict(self.settings)
            self._start("Download list", lambda rep, c, summ: core.download(links, s, rep, c, summ))

    def trim(self):
        s = dict(self.settings)
        self._start("Trim silence", lambda rep, c, summ: core.trim(None, s, rep, c, summ))

    def lyrics(self):
        s = dict(self.settings)
        self._start("Add lyrics", lambda rep, c, summ: core.add_lyrics(None, s, rep, c, summ))

    def do_everything(self):
        links = self._links_from_file()
        if not links:
            return
        s = dict(self.settings)

        def job(rep, c, summ):
            core.download(links, s, rep, c, summ)
            core.trim(None, s, rep, c, summ)
            core.add_lyrics(None, s, rep, c, summ)
        self._start("Do everything", job)

    def download_pasted(self):
        if self.worker:
            return
        url = self.url_var.get().strip()
        if not url:
            self.url_entry.focus_set()
            return
        if "://" not in url:
            url = "https://" + url
        if not any(h in url for h in ("youtube.com/", "youtu.be/")):
            if not messagebox.askyesno(T(APP_NAME), T("This doesn't look like a YouTube link:\n\n"
                                                      "{url}\n\nTry anyway?", url=url)):
                return
        s = dict(self.settings)
        full = self.full_var.get()
        if s["add_pasted_links_to_file"]:
            core.add_link_to_file(url, ts.links_path(s))

        def job(rep, c, summ):
            core.download([url], s, rep, c, summ, write_failed_file=False)
            if full and summ.new_files:
                new = list(summ.new_files)
                core.trim(new, s, rep, c, summ)
                core.add_lyrics(new, s, rep, c, summ, write_not_found_file=False)
        self.url_var.set("")
        self._start("Download link + trim + lyrics" if full else "Download link", job)

    def update_ytdlp(self):
        self._start("Update yt-dlp", lambda rep, c, summ: core.update_ytdlp(rep), cancellable=False)

    # ------------------------------------------------------- running a task
    def _start(self, name: str, job, cancellable: bool = True):
        """name: the task's English name (shown translated)."""
        if self.worker:
            return
        shown = T(name)
        rep = QueueReporter(self.q, ts.new_log_path(shown))
        self.cancel_token = core.CancelToken()
        summary = core.Summary()
        token = self.cancel_token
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
        self._log_now(f"── {shown} · {time.strftime('%H:%M')} " + "─" * 40, "header")

        def run():
            cancelled = False
            try:
                job(rep, token, summary)
            except core.Cancelled:
                cancelled = True
                rep.log(T("Cancelled by the user (stopped at a safe point)."), "warning")
            except Exception as e:  # never let the window die silently
                rep.log(T("Unexpected error:") + "\n" + "".join(traceback.format_exception(e)), "error")
                summary.counts["errors"] += 1
            rep.log(summary.status_text(cancelled), "success" if summary.is_clean(cancelled) else "warning")
            rep.close()
            self.q.put(("done", summary, cancelled))

        self.worker = threading.Thread(target=run, daemon=True)
        self.worker.start()

    def cancel(self):
        if self.worker and self.cancel_token:
            self.cancel_token.cancel()
            self.cancel_btn.state(["disabled"])
            self.status_var.set(T("Cancelling… (stopping at a safe point)"))

    def _set_busy(self, busy: bool, cancellable: bool = True):
        for w in self._busy_widgets:
            w.state(["disabled"] if busy else ["!disabled"])
        if not busy:
            self._refresh_links_label()  # re-disables "Default" if appropriate
        self.cancel_btn.state(["!disabled"] if busy and cancellable else ["disabled"])

    @staticmethod
    def _set_bar(bar: ttk.Progressbar, fraction):
        if fraction is None:
            if str(bar.cget("mode")) != "indeterminate":
                bar.configure(mode="indeterminate")
                bar.start(12)
        else:
            if str(bar.cget("mode")) != "determinate":
                bar.stop()
                bar.configure(mode="determinate")
            bar["value"] = max(0.0, min(1.0, fraction)) * 100

    def _poll(self):
        """Main thread: apply everything the worker reported since last time."""
        logs, latest, done = [], {}, None
        try:
            while True:
                ev = self.q.get_nowait()
                if ev[0] == "log":
                    logs.append((ev[1], ev[2]))
                elif ev[0] == "done":
                    done = ev
                else:
                    latest[ev[0]] = ev[1:]  # only the newest progress value matters
        except queue.Empty:
            pass
        for text, level in logs:
            self._log_now(text, level)
        if "task" in latest:
            text, frac = latest["task"]
            self.task_var.set(text)
            self._set_bar(self.total_bar, frac)
            self.total_pct.configure(text="" if frac is None else f"{frac:.0%}")
        if "item" in latest:
            self.item_var.set(shorten(latest["item"][0], 80))
        if "file" in latest:
            frac, text = latest["file"]
            self._set_bar(self.file_bar, 0 if frac is None else frac)
            self.file_txt.configure(text=text or ("" if frac is None else f"{frac:.0%}"))
        if done:
            self._finish(done[1], done[2])
        self.root.after(self.POLL_MS, self._poll)

    def _show_result(self, summary: core.Summary, cancelled: bool):
        """The status line, in the current language (re-drawn if the language changes)."""
        self.status_var.set(summary.status_text(cancelled))
        green, amber = ("#6ccb5f", "#ffb900") if self.dark else ("#0f7b0f", "#b35c00")
        self.status_lbl.configure(foreground=green if summary.is_clean(cancelled) else amber)

    def _finish(self, summary: core.Summary, cancelled: bool):
        self.worker = None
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
            self.root.destroy()

    # --------------------------------------------------------------------- log
    def _log_now(self, text: str, level: str = "info"):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", level)
        lines = int(self.log.index("end-1c").split(".")[0])
        if lines > 4000:  # keep the widget light; the full log is in the file
            self.log.delete("1.0", f"{lines - 4000}.0")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _toggle_log(self):
        show = self.show_log_var.get()
        if show:
            self.log_frame.grid()
        else:
            self.log_frame.grid_remove()
        self.root.geometry("")  # let the window shrink/grow to fit
        self._save_setting("show_log", show)

    # ------------------------------------------------------------------ close
    def on_close(self):
        if self.worker:
            if messagebox.askyesno(T(APP_NAME), T("A task is running.\n\nCancel it and close? "
                                                  "It stops at a safe point, and running it again "
                                                  "continues where it stopped.")):
                self.close_when_done = True
                self.cancel()
            return
        self.root.destroy()

    # ------------------------------------------------------------ sub-windows
    def show_help(self):
        if self.help_win is not None and self.help_win.winfo_exists():
            self.help_win.deiconify()
            self.help_win.lift()
            self.help_win.focus_set()
        else:
            self.help_win = HelpWindow(self)

    def show_options(self):
        if not self.worker:
            OptionsWindow(self)


# ----------------------------------------------------------------------------
# Help window
# ----------------------------------------------------------------------------
HELP_EN = """HOW TO USE

1. Put your links in links.txt (next to "songs download.py"), one per line.
   Song links and playlist links can be mixed. Lines starting with # are
   ignored. "Choose…" uses another .txt file; "Default" goes back to links.txt.

2. Press "Do everything": it downloads every link, trims the silence at the
   start and end of each song, and adds the lyrics.
   Or use one step at a time:
     Download list   only download (new songs only; already downloaded ones
                     are skipped)
     Trim silence    cut the silence of songs not trimmed yet
     Add lyrics      add lyrics to songs that don't have them yet

3. Or paste a single link and press Download (or Enter). Tick "also trim and
   add lyrics" to give that song the whole treatment.

4. Your songs end up in the music folder (button "Open music folder").
   A playlist link creates a subfolder named after the playlist.

LANGUAGE
   The "Español" button next to "⚙ Options" switches the whole app to
   Spanish, and back ("English"). Your choice is remembered; the first time,
   the app follows the language of Windows. The manual exists in both
   languages: README.txt (English) and LEEME.txt (Spanish).

PLAYLISTS
   A playlist link is the playlist's own page (youtube.com/playlist?list=…).
   A link to a song you opened INSIDE a playlist (watch?v=…&list=…) downloads
   only that song. Keeping a playlist link in links.txt keeps it in sync:
   songs added to it on YouTube are downloaded next time.

CANCEL
   Cancel stops at a safe point: immediately while downloading or waiting,
   after the current file while converting, trimming or tagging. Nothing is
   left half-written; running the same task again continues where it stopped.

LOG
   The log shows what happens under the hood: yt-dlp's own messages (grey),
   saved songs (green), warnings (orange) and errors (red). Every run is also
   saved in machinery\\logs; logs older than {days} days are deleted automatically.
   If the status line says "Complete: …", read the orange/red lines.

OPTIONS (⚙)
   Music folder name, file names ("Artist - Song" or "Song"), pause between
   downloads, silence threshold, how much silence to keep, replacing lyrics,
   adding pasted links to links.txt, and the "Update yt-dlp" button.

REQUIREMENTS
   Python packages:
{packages}
   (yt-dlp-ejs, installed with yt-dlp[default], works together with Deno to
    solve YouTube's JavaScript challenges.)

   Install or update all of them at once (PowerShell):
       {pip}

   Programs (then close and reopen the app):
{programs}
   Deno must be version 2.3.0 or newer (check with: deno --version).

COMMON PROBLEMS
   • "Signature solving failed" / "n challenge solving failed", or many
     downloads failing at once: YouTube changed something. Press
     Options → Update yt-dlp, then reopen the app. These warnings can mean
     worse audio: delete that song, remove its line from
     machinery\\downloaded.txt, and download it again.
   • A song has a wrong name: fix it with machinery\\fix_names.py (command
     line; instructions in README.txt, section 10).
   • Songs without lyrics are listed in machinery\\lyrics_not_found.txt.
   • A link keeps failing: it's usually private, deleted or region-locked.

Everything else (scripts, settings, archives, logs) lives in machinery\\.
The full manual, including how to install everything from scratch, is
README.txt next to "songs download.py" (button "Open README").
"""

HELP_ES = """CÓMO SE USA

1. Pon tus enlaces en links.txt (junto a "songs download.py"), uno por línea.
   Puedes mezclar enlaces de canciones y de listas de reproducción. Las líneas
   que empiezan con # se ignoran. "Elegir…" usa otro archivo .txt;
   "Predeterminado" vuelve a links.txt.

2. Presiona "Hacer todo": descarga todos los enlaces, recorta el silencio al
   inicio y al final de cada canción y agrega la letra.
   O usa un paso a la vez:
     Descargar lista     solo descarga (solo canciones nuevas; las que ya se
                         descargaron se omiten)
     Recortar silencio   recorta el silencio de las canciones que aún no se
                         han recortado
     Agregar letras      agrega la letra a las canciones que aún no la tienen

3. O pega un solo enlace y presiona Descargar (o Enter). Marca "también
   recortar y agregar letras" para darle a esa canción el tratamiento completo.

4. Tus canciones quedan en la carpeta de música (botón "Abrir carpeta de
   música"). Un enlace de lista de reproducción crea una subcarpeta con el
   nombre de la lista.

IDIOMA
   El botón "English", junto a "⚙ Opciones", cambia toda la app a inglés, y
   de vuelta ("Español"). Tu elección se recuerda; la primera vez, la app usa
   el idioma de Windows. El manual está en los dos idiomas: LEEME.txt
   (español) y README.txt (inglés).

LISTAS DE REPRODUCCIÓN
   Un enlace de lista es la página de la propia lista
   (youtube.com/playlist?list=…). Un enlace a una canción que abriste DENTRO
   de una lista (watch?v=…&list=…) descarga solo esa canción. Si dejas el
   enlace de una lista en links.txt, su carpeta se mantiene al día: las
   canciones que se agreguen a la lista en YouTube se descargan la próxima vez.

CANCELAR
   Cancelar se detiene en un punto seguro: de inmediato mientras descarga o
   espera, y al terminar el archivo actual mientras convierte, recorta o
   escribe etiquetas. Nada queda a medio escribir; al volver a ejecutar la
   misma tarea, continúa donde se quedó.

REGISTRO
   El registro muestra lo que pasa por dentro: los mensajes de yt-dlp (en
   gris, y en inglés porque vienen del propio yt-dlp), las canciones guardadas
   (verde), las advertencias (naranja) y los errores (rojo). Cada ejecución se
   guarda también en machinery\\logs; los registros de más de {days} días se
   borran solos. Si la línea de estado dice "Completado: …", lee las líneas
   naranjas y rojas.

OPCIONES (⚙)
   Nombre de la carpeta de música, nombres de archivo ("Artista - Canción" o
   "Canción"), pausa entre descargas, umbral de silencio, cuánto silencio
   conservar, reemplazar letras, agregar a links.txt los enlaces pegados, y el
   botón "Actualizar yt-dlp".

REQUISITOS
   Paquetes de Python:
{packages}
   (yt-dlp-ejs, que se instala con yt-dlp[default], trabaja junto con Deno
    para resolver los retos de JavaScript de YouTube.)

   Instalar o actualizar todos a la vez (PowerShell):
       {pip}

   Programas (después cierra y vuelve a abrir la app):
{programs}
   Deno debe ser la versión 2.3.0 o una más nueva (revísalo con: deno --version).

PROBLEMAS FRECUENTES
   • "Signature solving failed" / "n challenge solving failed", o muchas
     descargas fallando a la vez: YouTube cambió algo. Presiona
     Opciones → Actualizar yt-dlp y vuelve a abrir la app. Estas advertencias
     pueden significar peor audio: borra esa canción, quita su línea de
     machinery\\downloaded.txt y descárgala de nuevo.
   • Una canción tiene un nombre equivocado: corrígelo con
     machinery\\fix_names.py (línea de comandos; instrucciones en LEEME.txt,
     sección 10).
   • Las canciones sin letra aparecen en machinery\\lyrics_not_found.txt.
   • Un enlace sigue fallando: casi siempre es privado, fue borrado o está
     bloqueado en tu país.

Todo lo demás (scripts, ajustes, historiales de descarga y registros) está
en machinery\\. El manual completo, con la instalación desde cero, es
LEEME.txt, junto a "songs download.py" (botón "Abrir LEEME").
"""


def help_text() -> str:
    packages = "\n".join(f"   • {pip:<18} {T(why)}" for name, pip, why in ts.PYTHON_PACKAGES
                         if name != "yt_dlp_ejs")
    programs = "\n".join(f"   • {name:<8} {T(why)}\n       {cmd}" for name, cmd, why in ts.PROGRAMS)
    template = HELP_ES if language() == "es" else HELP_EN
    return template.format(days=ts.LOG_KEEP_DAYS, packages=packages, programs=programs,
                           pip=ts.PIP_COMMAND)


class HelpWindow(tk.Toplevel):
    def __init__(self, app: App):
        super().__init__(app.root)
        self.transient(app.root)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        bg, fg = ("#1c1c1c", "#e6e6e6") if app.dark else ("#ffffff", "#1c1c1c")
        mono = "Consolas" if os.name == "nt" else "DejaVu Sans Mono"
        self.txt = tk.Text(f, width=84, height=32, wrap="word", bg=bg, fg=fg, relief="flat",
                           borderwidth=8, font=(mono, 9))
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
        self.readme_btn = ttk.Button(b, command=self._readme)
        self.readme_btn.pack(side="right", padx=6)
        self.copy_btn = ttk.Button(b, command=self._copy)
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

    def _readme(self):
        manual = ts.manual_file()  # LEEME.txt in Spanish, README.txt in English
        if os.name == "nt" and manual.exists():
            os.startfile(manual)  # opens in Notepad (or your .txt editor)
        else:
            open_in_explorer(ts.ROOT)

    def _copy(self):
        self.clipboard_clear()
        self.clipboard_append(ts.PIP_COMMAND)
        self.copied.configure(text=T("Copied!"))


# ----------------------------------------------------------------------------
# Options window
# ----------------------------------------------------------------------------
class OptionsWindow(tk.Toplevel):
    """Modal: the main window (and its language button) waits while it's open."""
    FORBIDDEN = set('\\/:*?"<>|')

    def __init__(self, app: App):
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
            "silence_threshold_db": tk.StringVar(value=str(s["silence_threshold_db"])),
            "keep_before": tk.StringVar(value=str(s["keep_before"])),
            "keep_after": tk.StringVar(value=str(s["keep_after"])),
            "replace_existing_lyrics": tk.BooleanVar(value=s["replace_existing_lyrics"]),
        }
        f = ttk.Frame(self, padding=16)
        f.pack(fill="both", expand=True)
        r = 0

        def section(text):
            nonlocal r
            ttk.Label(f, text=T(text), font=app.bold).grid(row=r, column=0, columnspan=4, sticky="w",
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

        section("Lyrics")
        row("", ttk.Checkbutton(f, text=T("Replace lyrics that are already there"),
                                variable=self.v["replace_existing_lyrics"]))

        section("Maintenance")
        import yt_dlp.version
        upd = ttk.Frame(f)
        ttk.Button(upd, text=T("Update yt-dlp"), command=self._update).pack(side="left")
        ttk.Label(upd, text=T("   installed: {version}", version=yt_dlp.version.__version__)).pack(side="left")
        row("", upd)

        b = ttk.Frame(f)
        b.grid(row=r, column=0, columnspan=4, sticky="ew", pady=(18, 0))
        ttk.Button(b, text=T("Restore defaults"), command=self._defaults).pack(side="left")
        style = "Accent.TButton" if sv_ttk else "TButton"
        ttk.Button(b, text=T("Save"), style=style, command=self._save).pack(side="right")
        ttk.Button(b, text=T("Cancel"), command=self.destroy).pack(side="right", padx=6)
        self.grab_set()

    def _defaults(self):
        for k, var in self.v.items():
            d = ts.DEFAULT_SETTINGS[k]
            var.set(d if isinstance(var, tk.BooleanVar) else str(d))

    def _update(self):
        self.destroy()
        self.app.update_ytdlp()

    def _save(self):
        try:
            folder = self.v["music_folder"].get().strip()
            if not folder or set(folder) & self.FORBIDDEN or folder.lower() == "machinery" \
                    or folder.strip(". ") != folder:
                raise ValueError(T('Music folder: a simple folder name, without \\ / : * ? " < > | '
                                   'and not "machinery".'))
            pmin, pmax = float(self.v["pause_min"].get()), float(self.v["pause_max"].get())
            if not 0 <= pmin <= pmax <= 60:
                raise ValueError(T("Pause: 0 to 60 seconds, and the first number can't be bigger."))
            thr = float(self.v["silence_threshold_db"].get())
            if not -90 <= thr <= -10:
                raise ValueError(T("Silence threshold: between -90 and -10 dBFS."))
            kb, ka = float(self.v["keep_before"].get()), float(self.v["keep_after"].get())
            if not (0 <= kb <= 5 and 0 <= ka <= 10):
                raise ValueError(T("Silence to keep: 0-5 s before, 0-10 s after."))
        except ValueError as e:
            msg = str(e) if "could not convert" not in str(e) else T("Please enter numbers only.")
            messagebox.showerror(T("Options"), msg, parent=self)
            return
        old_folder = self.app.settings["music_folder"]
        self.app.settings.update({
            "music_folder": folder, "name_format": self.v["name_format"].get(),
            "pause_min": pmin, "pause_max": pmax,
            "add_pasted_links_to_file": self.v["add_pasted_links_to_file"].get(),
            "silence_threshold_db": thr, "keep_before": kb, "keep_after": ka,
            "replace_existing_lyrics": self.v["replace_existing_lyrics"].get(),
        })
        ts.save_settings(self.app.settings)
        if folder != old_folder:
            messagebox.showinfo(T("Options"), T('New songs will go to "{new}". Songs already in '
                                                '"{old}" stay there (they won\'t be downloaded again); '
                                                "move them yourself if you want them together.",
                                                new=folder, old=old_folder), parent=self)
        self.app._log_now(T("Options saved."), "detail")
        self.destroy()


# ----------------------------------------------------------------------------
def main():
    if os.name == "nt":  # sharp text on high-DPI screens
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
