"""The window (opens real windows for a moment; skipped without a screen)."""

import gc
import time

import pytest

from machinery import paths
from machinery.core.tags import is_marked_trimmed
from machinery.settings import DEFAULT_SETTINGS, load_settings, save_settings

pytestmark = pytest.mark.gui
tk = pytest.importorskip("tkinter")


@pytest.fixture
def root():
    try:
        window = tk.Tk()
    except tk.TclError:
        pytest.skip("no screen available")
    yield window
    try:
        window.destroy()
    except tk.TclError:
        pass  # the test closed it already
    # Free this test's Tk objects now, on the main thread. Left to the garbage
    # collector, they could be freed later inside a task's background thread,
    # where Tk is not allowed to run.
    gc.collect()


def make_app(root, problems=()):
    from machinery.gui.app import App
    return App(root, load_settings(), problems)


def pump(root, until, timeout=30.0):
    """Let the window process events until until() is true."""
    end = time.monotonic() + timeout
    while not until():
        assert time.monotonic() < end, "timed out waiting for the window"
        root.update()
        time.sleep(0.02)


def log_text(app):
    return app.log_text.get("1.0", "end")


def test_the_window_opens_in_english(root):
    app = make_app(root)
    assert root.title() == "Songs download"
    assert app.btn_trim.cget("text") == "Trim silence"
    assert app.lang_btn.cget("text") == "Español"


class BrokenTheme:
    """A stand-in for sv_ttk whose theme file can't be read (as happened once on GitHub)."""
    def __init__(self, failures):
        self.failures, self.calls = failures, []

    def set_theme(self, name):
        self.calls.append(name)
        if len(self.calls) <= self.failures:
            raise tk.TclError('couldn\'t read file "sv.tcl": no such file or directory')


@pytest.fixture
def broken_theme(monkeypatch):
    from machinery.gui import app as app_module
    from machinery.gui import theme

    def install(failures):
        fake = BrokenTheme(failures)
        monkeypatch.setattr(theme, "sv_ttk", fake)
        monkeypatch.setattr(app_module, "sv_ttk", fake)   # (installed, just unreadable)
        monkeypatch.setattr(theme.time, "sleep", lambda seconds: None)
        return fake
    return install


def test_a_theme_that_fails_once_is_tried_again(broken_theme):
    from machinery.gui.theme import apply_theme
    fake = broken_theme(failures=1)
    assert apply_theme(dark=True) is True
    assert fake.calls == ["dark", "dark"]


def test_the_window_opens_even_if_the_theme_cant_be_read(root, broken_theme):
    fake = broken_theme(failures=99)
    app = make_app(root)
    root.update()
    assert len(fake.calls) == 2                       # tried twice, then gave up
    assert app.btn_all.winfo_class() == "TButton"      # the "Accent" style falls back to the plain button
    assert "couldn't be loaded" in log_text(app)


def test_first_start_creates_the_links_file(root, app_dirs):
    make_app(root)
    assert (app_dirs / "links.txt").read_text(encoding="utf-8").startswith("#")


def test_language_button_relabels_everything_and_is_remembered(root):
    app = make_app(root)
    app.lang_btn.invoke()
    assert root.title() == "Descarga de canciones"
    assert app.btn_trim.cget("text") == "Recortar silencio"
    assert all(str(widget.cget("text")) == make() for widget, make in app._texts)
    assert load_settings()["language"] == "es"
    app.lang_btn.invoke()
    assert app.btn_trim.cget("text") == "Trim silence"
    assert load_settings()["language"] == "en"


def test_wrong_settings_are_shown_in_the_log(root):
    app = make_app(root, ["settings.json: something was wrong."])
    assert "something was wrong" in log_text(app)


def test_a_task_runs_in_the_background_and_reports(root, make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=1, before=1, after=1)
    app = make_app(root)
    app.trim()
    assert app.runner.busy and "disabled" in app.btn_trim.state()
    pump(root, lambda: not app.runner.busy)
    assert app.status_var.get() == "Complete!" and app.task_var.get() == "Done"
    assert "disabled" not in app.btn_trim.state()
    assert is_marked_trimmed(song)
    assert "trimmed" in log_text(app)
    assert list(paths.LOG_DIR.glob("*Trim silence.log"))


def test_status_line_follows_the_language_after_a_task(root, music):
    app = make_app(root)
    app.trim()
    pump(root, lambda: not app.runner.busy)
    app.lang_btn.invoke()
    assert app.status_var.get() == "¡Completado!"


def test_options_refuse_wrong_values_and_save_good_ones(root, monkeypatch):
    from machinery.gui import options_window
    errors = []
    monkeypatch.setattr(options_window.messagebox, "showerror", lambda title, msg, parent=None: errors.append(msg))
    app = make_app(root)
    window = options_window.OptionsWindow(app)
    window.v["pause_min"].set("50")
    window.v["pause_max"].set("10")
    window._save()
    assert errors and "Pause" in errors[0]
    assert load_settings()["pause_min"] == DEFAULT_SETTINGS["pause_min"]  # nothing saved
    window.v["pause_min"].set("1")
    window.v["keep_after"].set("0.8")
    window._save()
    saved = load_settings()
    assert (saved["pause_min"], saved["keep_after"]) == (1.0, 0.8)
    assert app.settings["keep_after"] == 0.8


def test_help_window_follows_the_language_and_opens_once(root):
    app = make_app(root)
    app.show_help()
    first = app.help_win
    assert "HOW TO USE" in first.txt.get("1.0", "end")
    app.lang_btn.invoke()
    assert "CÓMO SE USA" in first.txt.get("1.0", "end")
    app.show_help()
    assert app.help_win is first


# --- new features ---------------------------------------------------------------------------
@pytest.fixture
def fake_download(monkeypatch):
    """core.download replaced: records what it was asked for, and "finds" searches."""
    from machinery import core
    calls = []

    def download(links, settings, rep, cancel, summary, write_failed_file=True, on_found=None):
        calls.append(list(links))
        for line in links:
            if line.startswith("?") and on_found:
                on_found(line, "https://www.youtube.com/watch?v=found")
        return summary

    monkeypatch.setattr(core, "download", download)
    return calls


def test_retry_button_shows_the_failures_and_retries_only_them(root, fake_download):
    app = make_app(root)
    assert "disabled" in app.btn_retry.state() and app.btn_retry.cget("text") == "↻  Retry failed links"
    paths.FAILED_FILE.parent.mkdir(parents=True, exist_ok=True)
    paths.FAILED_FILE.write_text("https://youtu.be/aaa\n? Artist - Song\n", encoding="utf-8")
    app._refresh_retry()
    assert "disabled" not in app.btn_retry.state() and app.btn_retry.cget("text") == "↻  Retry 2 failed links"
    app.btn_retry.invoke()
    pump(root, lambda: not app.runner.busy)
    assert fake_download == [["https://youtu.be/aaa", "? Artist - Song"]]


def test_a_found_search_replaces_its_line_in_the_links_file(root, app_dirs, fake_download):
    links = app_dirs / "links.txt"
    links.write_text("? Artist - Song\n", encoding="utf-8")
    app = make_app(root)
    app.download_list()
    pump(root, lambda: not app.runner.busy)
    assert links.read_text(encoding="utf-8") == "https://www.youtube.com/watch?v=found  # ? Artist - Song\n"


def test_the_paste_box_hint_is_never_downloaded(root, fake_download, monkeypatch):
    from machinery.gui import app as app_module
    asked = []  # answered here, so a wrong question fails the test instead of waiting forever
    monkeypatch.setattr(app_module.messagebox, "askyesno", lambda *a: asked.append(a) or False)
    app = make_app(root)
    assert app.url_entry.showing_hint and app.url_entry.value() == ""
    app.download_pasted()
    assert fake_download == [] and asked == [] and not app.runner.busy


def test_pasting_a_search(root, fake_download, app_dirs):
    save_settings(dict(DEFAULT_SETTINGS, add_pasted_links_to_file=True))
    app = make_app(root)
    app.url_entry.set_value("?  Artist - Song")
    app.full_var.set(False)
    app.download_pasted()
    pump(root, lambda: not app.runner.busy)
    assert fake_download == [["? Artist - Song"]]
    # the link it found is added to the links file, with the search as a reminder
    assert "https://www.youtube.com/watch?v=found  # ? Artist - Song" in \
        (app_dirs / "links.txt").read_text(encoding="utf-8")


def test_words_without_the_question_mark_offer_a_search(root, fake_download, monkeypatch):
    from machinery.gui import app as app_module
    asked = []
    monkeypatch.setattr(app_module.messagebox, "askyesno", lambda title, text: asked.append(text) or True)
    app = make_app(root)
    app.url_entry.set_value("Artist - Song")
    app.full_var.set(False)
    app.download_pasted()
    pump(root, lambda: not app.runner.busy)
    assert "? Artist - Song" in asked[0] and fake_download == [["? Artist - Song"]]


def test_even_volume_button(root, make_mp3, music):
    from machinery.core.volume import read_mark
    song = make_mp3(music / "a.mp3", sound=2, gain_db=+6)
    app = make_app(root)
    app.btn_volume.invoke()
    pump(root, lambda: not app.runner.busy)
    assert read_mark(song) is not None and app.status_var.get() == "Complete!"


def test_do_everything_shows_whether_it_evens_the_volume(root, monkeypatch):
    from machinery.gui import options_window
    app = make_app(root)
    assert "volume" in app.btn_all.cget("text") and "volume" in app.full_chk.cget("text")
    window = options_window.OptionsWindow(app)
    window.v["even_volume"].set(False)
    window._save()
    assert "volume" not in app.btn_all.cget("text") and "volume" not in app.full_chk.cget("text")
    assert load_settings()["even_volume"] is False


def test_options_refuse_a_wrong_target_volume(root, monkeypatch):
    from machinery.gui import options_window
    errors = []
    monkeypatch.setattr(options_window.messagebox, "showerror", lambda title, msg, parent=None: errors.append(msg))
    window = options_window.OptionsWindow(make_app(root))
    window.v["target_loudness"].set("5")
    window._save()
    assert errors and "Target volume" in errors[0]


def test_check_library_opens_the_report_and_removes_copies(root, make_mp3, music, monkeypatch):
    from machinery.core import library
    from machinery.gui import library_window
    from mutagen.id3 import TXXX
    from machinery.core.tags import read_tags
    for path in (music / "Song.mp3", music / "List" / "Song.mp3"):
        make_mp3(path, sound=1)
        tags = read_tags(path)
        tags.add(TXXX(encoding=3, desc="purl", text="https://www.youtube.com/watch?v=same"))
        tags.save(path, v2_version=3)
    sent = []
    monkeypatch.setattr(library, "to_recycle_bin", lambda paths: sent.extend(paths))
    monkeypatch.setattr(library_window.messagebox, "askyesno", lambda *a, **k: True)
    opened = []
    real = library_window.LibraryWindow
    monkeypatch.setattr("machinery.gui.app.LibraryWindow", lambda app, report: opened.append(real(app, report)))
    app = make_app(root)
    app.btn_check.invoke()
    pump(root, lambda: not app.runner.busy and opened)
    window = opened[0]
    text = window.txt.get("1.0", "end")
    assert "1 song is also in a playlist folder" in text and "Song.mp3" in text
    assert "disabled" not in window.copies_btn.state() and "disabled" in window.covers_btn.state()
    window.copies_btn.invoke()
    pump(root, lambda: not app.runner.busy)
    assert sent == [music / "Song.mp3"]


@pytest.mark.parametrize("even_volume, steps", [
    (True, ["download", "trim", "even_volume", "add_lyrics"]),
    (False, ["download", "trim", "add_lyrics"]),
])
def test_do_everything_runs_every_step_in_order(root, app_dirs, monkeypatch, even_volume, steps):
    from machinery import core
    done = []
    for name in ("download", "trim", "even_volume", "add_lyrics"):
        monkeypatch.setattr(core, name, lambda *a, name=name, **k: done.append(name))
    save_settings(dict(DEFAULT_SETTINGS, even_volume=even_volume))
    (app_dirs / "links.txt").write_text("https://youtu.be/aaa\n", encoding="utf-8")
    app = make_app(root)
    app.btn_all.invoke()
    pump(root, lambda: not app.runner.busy)
    assert done == steps


# --- interface and comfort ----------------------------------------------------------------------
def test_no_banner_when_yt_dlp_is_recent(root, monkeypatch):
    from datetime import date
    monkeypatch.setattr("machinery.gui.app.installed_ytdlp_version", lambda: date.today().strftime("%Y.%m.%d"))
    app = make_app(root)
    root.update()
    assert not app.banner.winfo_ismapped()


def test_old_yt_dlp_shows_a_banner_and_updating_says_to_restart(root, monkeypatch):
    from machinery import core
    monkeypatch.setattr("machinery.gui.app.installed_ytdlp_version", lambda: "2020.01.01")
    monkeypatch.setattr(core, "update_ytdlp", lambda rep: True)
    app = make_app(root)
    root.update()
    assert app.banner.winfo_ismapped() and "days old" in app.banner_lbl.cget("text")
    app.lang_btn.invoke()                                   # follows the language too
    assert "días" in app.banner_lbl.cget("text")
    app.lang_btn.invoke()
    app.banner_btn.invoke()
    pump(root, lambda: not app.runner.busy)
    root.update()
    assert "Close and reopen" in app.banner_lbl.cget("text") and not app.banner_btn.winfo_ismapped()


def test_a_failed_update_keeps_the_banner_and_says_so(root, monkeypatch):
    from machinery import core
    monkeypatch.setattr("machinery.gui.app.installed_ytdlp_version", lambda: "2020.01.01")
    monkeypatch.setattr(core, "update_ytdlp", lambda rep: False)
    app = make_app(root)
    app.banner_btn.invoke()
    pump(root, lambda: not app.runner.busy)
    assert "days old" in app.banner_lbl.cget("text") and "1 error" in app.status_var.get()


def test_edit_links_opens_the_file_and_creates_it_first(root, app_dirs, monkeypatch):
    opened = []
    monkeypatch.setattr("machinery.gui.app.open_in_notepad", opened.append)
    custom = app_dirs / "lists" / "my links.txt"
    save_settings(dict(DEFAULT_SETTINGS, links_file=str(custom)))
    app = make_app(root)
    app.edit_links()
    assert opened == [custom] and custom.read_text(encoding="utf-8").startswith("#")


def menu_entries(widget):
    from machinery.gui.helpers import build_context_menu
    menu = build_context_menu(widget)
    return menu, {menu.entrycget(i, "label"): i for i in range(menu.index("end") + 1)}


def test_right_click_paste_in_the_link_box(root):
    app = make_app(root)
    root.clipboard_clear()
    root.clipboard_append("https://youtu.be/abc\n")
    menu, items = menu_entries(app.url_entry)
    assert menu.entrycget(items["Copy"], "state") == "disabled"   # nothing selected (only the hint)
    assert menu.entrycget(items["Select all"], "state") == "disabled"
    menu.invoke(items["Paste"])
    assert app.url_entry.value() == "https://youtu.be/abc" and not app.url_entry.showing_hint
    menu, items = menu_entries(app.url_entry)
    menu.invoke(items["Select all"])
    assert app.url_entry.selection_present()


def test_right_click_menu_follows_the_language(root):
    app = make_app(root)
    app.lang_btn.invoke()
    assert "Pegar" in menu_entries(app.url_entry)[1]


def test_right_click_copy_from_the_log(root):
    app = make_app(root)
    app.log("ERROR something specific", "error")
    menu, items = menu_entries(app.log_text)
    assert menu.entrycget(items["Copy"], "state") == "disabled"
    menu.invoke(items["Select all"])
    menu, items = menu_entries(app.log_text)
    menu.invoke(items["Copy"])
    assert "ERROR something specific" in root.clipboard_get()


@pytest.fixture
def attention(monkeypatch):
    """Records notify.get_attention calls; the task counts as long."""
    from machinery.gui import notify
    calls = []
    monkeypatch.setattr(notify, "LONG_TASK", -1)
    monkeypatch.setattr(notify, "get_attention", lambda root, ok: calls.append(ok))
    return calls


@pytest.mark.parametrize("in_front, expected", [(False, [True]), (True, [])])
def test_a_long_task_gets_your_attention_only_from_behind(root, music, attention, monkeypatch, in_front, expected):
    from machinery.gui import notify
    monkeypatch.setattr(notify, "is_in_front", lambda root: in_front)
    app = make_app(root)
    app.trim()
    pump(root, lambda: not app.runner.busy)
    assert attention == expected


def test_short_or_cancelled_tasks_do_not(root, music, attention, monkeypatch):
    from machinery.gui import notify
    monkeypatch.setattr(notify, "is_in_front", lambda root: False)
    app = make_app(root)
    monkeypatch.setattr(notify, "LONG_TASK", 3600)
    app.trim()
    pump(root, lambda: not app.runner.busy)
    monkeypatch.setattr(notify, "LONG_TASK", -1)
    app.trim()
    app.cancel()
    pump(root, lambda: not app.runner.busy)
    assert attention == []


def place_of(window):
    window.update()
    return tuple(int(v) for v in window.geometry().replace("x", "+").split("+"))


def test_the_window_opens_where_it_was(root):
    app = make_app(root)
    root.geometry("700x650+40+30")
    before = place_of(root)
    app._close()
    assert load_settings()["window_geometry"]
    again = tk.Tk()
    try:
        make_app(again)
        assert place_of(again) == pytest.approx(before, abs=10)
    finally:
        again.destroy()


def test_a_place_that_is_off_screen_now_is_ignored(root):
    save_settings(dict(DEFAULT_SETTINGS, window_geometry="700x650+50000+30"))
    make_app(root)
    assert place_of(root)[2] < root.winfo_screenwidth()


@pytest.mark.parametrize("days, shown", [(40, False), (41, True)])
def test_the_banner_starts_after_40_days(root, monkeypatch, days, shown):
    from datetime import date, timedelta
    version = (date.today() - timedelta(days=days)).strftime("%Y.%m.%d")
    monkeypatch.setattr("machinery.gui.app.installed_ytdlp_version", lambda: version)
    app = make_app(root)
    root.update()
    assert bool(app.banner.winfo_ismapped()) == shown


def test_is_in_front_works_on_this_system(root):
    """Calls the real check (on Windows: GetForegroundWindow), without flashing anything."""
    from machinery.gui import notify
    root.update()
    assert notify.is_in_front(root) in (True, False)


def test_a_maximized_window_can_be_restored_and_remembered(root):
    from machinery.gui import placement
    settings = dict(DEFAULT_SETTINGS, window_geometry="700x650+40+30", window_maximized=True)
    placement.restore(root, settings)
    root.update()
    saved = placement.current(root, settings)
    assert set(saved) == {"window_geometry", "window_maximized"}


@pytest.mark.parametrize("installed", [False, True])
def test_help_offers_the_pip_command_only_in_the_zip_version(root, monkeypatch, installed):
    from machinery.gui.help_window import HelpWindow
    from machinery.gui.theme import Palette
    monkeypatch.setattr(paths, "INSTALLED", installed)
    window = HelpWindow(root, Palette(False))
    root.update()
    assert bool(window.copy_btn.winfo_ismapped()) is not installed


@pytest.fixture
def missing_then_installed(monkeypatch):
    """yt-dlp is missing until install_packages() "downloads" it."""
    from machinery.gui import startup
    state = {"installed": False, "downloads": 0}
    monkeypatch.setattr(startup, "missing_required",
                        lambda: [] if state["installed"] else [("yt_dlp", '"yt-dlp[default]"', "x")])

    def install():
        state["downloads"] += 1
        state["installed"] = True
        return True
    monkeypatch.setattr(startup, "install_packages", install)
    return state


@pytest.fixture
def dialogs(monkeypatch):
    """Answers every dialog of startup.py (yes to questions) and records them,
    so a wrong path fails the test instead of waiting for a click forever."""
    import tkinter.messagebox as mb
    asked = []
    monkeypatch.setattr(mb, "askyesno", lambda title, text: asked.append(("ask", text)) or True)
    monkeypatch.setattr(mb, "showerror", lambda title, text: asked.append(("error", text)))
    return asked


def test_installed_version_offers_to_download_missing_parts(monkeypatch, missing_then_installed, dialogs):
    from machinery.gui import startup
    monkeypatch.setattr(paths, "INSTALLED", True)
    try:
        assert startup._required_packages_installed() is True
    except tk.TclError:
        pytest.skip("no screen available")
    assert [kind for kind, _ in dialogs] == ["ask"] and missing_then_installed["downloads"] == 1


def test_zip_version_shows_the_pip_command_instead(monkeypatch, missing_then_installed, dialogs):
    from machinery.gui import startup
    monkeypatch.setattr(paths, "INSTALLED", False)
    try:
        assert startup._required_packages_installed() is False
    except tk.TclError:
        pytest.skip("no screen available")
    [(kind, text)] = dialogs
    assert kind == "error" and "pip install" in text and missing_then_installed["downloads"] == 0


# --- no internet --------------------------------------------------------------------------------
@pytest.fixture
def warnings_shown(monkeypatch):
    from machinery.gui import app as app_module
    shown = []
    monkeypatch.setattr(app_module.messagebox, "showwarning", lambda title, text: shown.append(text))
    return shown


def test_without_internet_a_download_explains_instead_of_starting(root, app_dirs, online, fake_download,
                                                                   warnings_shown):
    (app_dirs / "links.txt").write_text("https://youtu.be/aaa\n", encoding="utf-8")
    online.up = False
    app = make_app(root)
    app.download_list()
    assert not app.runner.busy and fake_download == []
    assert "No internet connection" in warnings_shown[0] and "www.youtube.com" in warnings_shown[0]
    assert "No internet connection" in log_text(app)


def test_without_internet_the_pasted_link_stays_in_the_box(root, online, fake_download, warnings_shown):
    online.up = False
    app = make_app(root)
    app.url_entry.set_value("https://youtu.be/abc")
    app.download_pasted()
    assert app.url_entry.value() == "https://youtu.be/abc" and fake_download == []


def test_tasks_on_your_own_songs_work_without_internet(root, music, online, warnings_shown):
    online.up = False
    app = make_app(root)
    app.trim()
    pump(root, lambda: not app.runner.busy)
    assert warnings_shown == [] and app.status_var.get() == "Complete!"


def test_each_internet_task_checks_its_own_site(root, music, online, monkeypatch, warnings_shown):
    from machinery import core
    monkeypatch.setattr(core, "add_lyrics", lambda *a, **k: None)
    monkeypatch.setattr(core, "update_ytdlp", lambda rep: True)
    app = make_app(root)
    online.asked.clear()
    app.lyrics()
    pump(root, lambda: not app.runner.busy)
    app.update_ytdlp()
    pump(root, lambda: not app.runner.busy)
    assert online.asked[0] == "lrclib.net" and "pypi.org" in online.asked


def test_a_connection_lost_during_the_task_is_explained(root, app_dirs, online, monkeypatch):
    from machinery import core
    (app_dirs / "links.txt").write_text("https://youtu.be/aaa\n", encoding="utf-8")

    def download(links, settings, rep, cancel, summary, **kw):
        online.up = False                       # the Wi-Fi goes away mid-task...
        summary.failed_links.extend(links)      # ...so the download fails
        return summary

    monkeypatch.setattr(core, "download", download)
    app = make_app(root)
    app.download_list()
    pump(root, lambda: not app.runner.busy)
    assert "internet connection lost" in app.status_var.get()
    assert "connection was lost during the task" in log_text(app)
