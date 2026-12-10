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
