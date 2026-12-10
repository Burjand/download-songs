"""The window (opens real windows for a moment; skipped without a screen)."""

import gc
import time

import pytest

from machinery import paths
from machinery.core.tags import is_marked_trimmed
from machinery.settings import DEFAULT_SETTINGS, load_settings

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
