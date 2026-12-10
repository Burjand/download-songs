"""The command line:  python -m machinery <command>"""

import subprocess
import sys

import pytest

from machinery import cli, corrections, paths
from machinery.core import lyrics
from machinery.core.tags import is_marked_trimmed
from machinery.settings import DEFAULT_SETTINGS, save_settings

from .conftest import duration
from .test_lyrics import FakeLrclib, record


def run(argv):
    """Exit code of main(argv), also when argparse exits by itself."""
    try:
        return cli.main(argv)
    except SystemExit as e:
        return e.code


# --- the commands and their help -------------------------------------------------------------
def test_help_lists_every_command(capsys):
    assert run(["--help"]) == 0
    out = capsys.readouterr().out
    assert all(c in out for c in ("download", "trim", "lyrics", "fix-names"))


@pytest.mark.parametrize("command", ["download", "trim", "lyrics", "fix-names"])
def test_each_command_has_help(command, capsys):
    assert run([command, "--help"]) == 0


def test_a_command_is_required(capsys):
    assert run([]) == 2


def test_help_follows_the_saved_language(capsys):
    save_settings(dict(DEFAULT_SETTINGS, language="es"))
    run(["--help"])
    assert "Descarga canciones" in capsys.readouterr().out


def test_runs_as_python_dash_m():
    """The real entry point, in a separate Python (read-only: --help)."""
    done = subprocess.run([sys.executable, "-m", "machinery", "--help"], cwd=paths.PACKAGE.parent,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0 and "fix-names" in done.stdout


def test_missing_packages_are_explained(monkeypatch, capsys):
    monkeypatch.setattr(cli, "missing_required", lambda: [("numpy", "numpy", "x")])
    assert run(["trim"]) == 1
    assert "pip install" in capsys.readouterr().err


def test_wrong_settings_are_reported(capsys, music):
    paths.SETTINGS_FILE.parent.mkdir(parents=True)
    paths.SETTINGS_FILE.write_text('{"show_log": "yes"}', encoding="utf-8")
    run(["trim", "--dry-run"])
    assert "settings.json" in capsys.readouterr().err


def test_settings_problems_are_reported_in_the_saved_language(capsys, music):
    """The language is stored in the same file as the wrong value."""
    paths.SETTINGS_FILE.parent.mkdir(parents=True)
    paths.SETTINGS_FILE.write_text('{"language": "es", "show_log": "yes"}', encoding="utf-8")
    run(["trim", "--dry-run"])
    assert "debe ser true o false" in capsys.readouterr().err


# --- trim -----------------------------------------------------------------------------------
def test_trim_dry_run(make_mp3, music, capsys):
    song = make_mp3(music / "a.mp3", sound=1, before=1, after=1)
    before = song.read_bytes()
    assert run(["trim", "--dry-run"]) == 0
    assert "would trim" in capsys.readouterr().out and song.read_bytes() == before


def test_trim_one_file(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=1, before=1, after=1)
    other = make_mp3(music / "b.mp3", sound=1, before=1, after=1)
    assert run(["trim", "--input", str(song)]) == 0
    assert is_marked_trimmed(song) and not is_marked_trimmed(other)


def test_trim_options_follow_the_same_rules_as_the_window(make_mp3, music, capsys):
    make_mp3(music / "a.mp3", sound=1)
    assert run(["trim", "--threshold", "-5"]) == 2
    assert "Silence threshold" in capsys.readouterr().err


def test_trim_with_other_settings_for_this_run(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=2, before=1, after=1)
    run(["trim", "--keep-before", "0", "--keep-after", "0"])
    assert duration(song) == pytest.approx(2.0, abs=0.15)


# --- lyrics, fix-names, download -----------------------------------------------------------------
def test_lyrics(monkeypatch, make_mp3, music, capsys):
    make_mp3(music / "Artist - Song.mp3", sound=1, artist="Artist", title="Song")
    fake = FakeLrclib(songs=[("Artist", "Song", record("Artist", "Song", duration=1))])
    monkeypatch.setattr(lyrics, "api_get", fake)
    assert run(["lyrics"]) == 0
    assert "lyrics added" in capsys.readouterr().out


def fix_one(monkeypatch, answer):
    monkeypatch.setitem(corrections.NAME_FIXES, "Song - Artist.mp3", ("Artist - Song.mp3", "Artist", "Song"))
    monkeypatch.setattr("builtins.input", lambda prompt="": answer)


def test_fix_names_applies_after_yes(monkeypatch, make_mp3, music):
    make_mp3(music / "Song - Artist.mp3", sound=1)
    fix_one(monkeypatch, "y")
    assert run(["fix-names"]) == 0
    assert (music / "Artist - Song.mp3").exists() and not (music / "Song - Artist.mp3").exists()


def test_fix_names_accepts_spanish_yes(monkeypatch, make_mp3, music):
    make_mp3(music / "Song - Artist.mp3", sound=1)
    fix_one(monkeypatch, "s")
    run(["fix-names"])
    assert (music / "Artist - Song.mp3").exists()


def test_fix_names_changes_nothing_without_yes(monkeypatch, make_mp3, music):
    make_mp3(music / "Song - Artist.mp3", sound=1)
    fix_one(monkeypatch, "")
    assert run(["fix-names"]) == 0
    assert (music / "Song - Artist.mp3").exists()


def test_download_needs_the_links_file(capsys):
    assert run(["download"]) == 1
    assert "links file" in capsys.readouterr().err


@pytest.mark.slow
def test_download_from_the_links_file(test_server, app_dirs):
    save_settings(dict(DEFAULT_SETTINGS, pause_min=0, pause_max=0))
    paths.DEFAULT_LINKS_FILE.write_text("# my songs\n" + test_server.song_url("Second Artist - Second Song.webm")
                                        + "\n", encoding="utf-8")
    assert run(["download"]) == 0
    assert (app_dirs / "music" / "Second Artist - Second Song.mp3").exists()
