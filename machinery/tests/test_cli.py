"""The command line:  python -m machinery <command>"""

import subprocess
import sys

import pytest

from machinery import cli, corrections, paths
from machinery.core import lyrics
from machinery.core.tags import is_marked_trimmed
from machinery.settings import DEFAULT_SETTINGS, save_settings

from .conftest import duration, sound_bytes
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
    assert all(c in out for c in ("download", "trim", "volume", "lyrics", "check", "fix-names"))


@pytest.mark.parametrize("command", ["download", "trim", "volume", "lyrics", "check", "fix-names"])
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


# --- the newer commands ----------------------------------------------------------------------
def test_download_retry_failed_uses_only_the_failed_links(monkeypatch, capsys, app_dirs):
    from machinery import core
    (app_dirs / "links.txt").write_text("https://youtu.be/ok\n? Artist - Song\n", encoding="utf-8")
    paths.FAILED_FILE.parent.mkdir(parents=True, exist_ok=True)
    paths.FAILED_FILE.write_text("? Artist - Song\n", encoding="utf-8")
    asked = []

    def download(links, settings, rep, on_found=None):
        asked.append(links)
        on_found(links[0], "https://www.youtube.com/watch?v=found")
        return core.Summary()

    monkeypatch.setattr(core, "download", download)
    assert run(["download", "--retry-failed"]) == 0
    assert asked == [["? Artist - Song"]]
    # the search line in links.txt was replaced too
    assert (app_dirs / "links.txt").read_text(encoding="utf-8").splitlines() == [
        "https://youtu.be/ok", "https://www.youtube.com/watch?v=found  # ? Artist - Song"]


def test_download_retry_failed_with_nothing_to_retry(capsys):
    assert run(["download", "--retry-failed"]) == 0
    assert "0 links failed last time" in capsys.readouterr().out


def test_volume_and_undo(make_mp3, music, capsys):
    from machinery.core.volume import read_mark
    song = make_mp3(music / "a.mp3", sound=2, gain_db=+6)
    original = sound_bytes(song)
    assert run(["volume", "--target", "-16"]) == 0
    assert read_mark(song)[0] == -16
    assert run(["volume", "--undo"]) == 0
    assert read_mark(song) is None and sound_bytes(song) == original


def test_volume_refuses_a_wrong_target(capsys, music):
    assert run(["volume", "--target", "3"]) == 2
    assert "Target volume" in capsys.readouterr().err


def test_check_reports_and_squares_covers(make_mp3, make_picture, music, capsys):
    from machinery.core.covers import SQUARE, cover_state
    from machinery.core.tags import read_tags
    from .test_covers import with_cover
    song = with_cover(make_mp3(music / "a.mp3", sound=1), make_picture(320, 180))
    assert run(["check"]) == 0
    assert "1 song with a cover that isn't square:" in capsys.readouterr().out
    assert cover_state(read_tags(song)) != SQUARE  # only a report
    assert run(["check", "--square-covers"]) == 0
    assert cover_state(read_tags(song)) == SQUARE


def test_the_command_line_uses_the_bundled_programs(tmp_path, monkeypatch, capsys):
    """In the installed version, ffmpeg and Deno come with the app (paths.PROGRAMS_DIR)."""
    import os
    monkeypatch.setattr(paths, "PROGRAMS_DIR", tmp_path)
    monkeypatch.setenv("PATH", "/usual/place")
    run(["--help"])
    assert os.environ["PATH"].split(os.pathsep)[0] == str(tmp_path)


def test_version_flag(capsys):
    from machinery import __version__
    assert run(["--version"]) == 0
    assert capsys.readouterr().out.strip() == f"Songs download {__version__}"


def test_download_without_internet_says_so(online, capsys, app_dirs):
    (app_dirs / "links.txt").write_text("https://youtu.be/aaa\n", encoding="utf-8")
    online.up = False
    assert run(["download"]) == 1
    assert "No internet connection" in capsys.readouterr().err


def test_lyrics_without_internet_says_so(online, capsys, music):
    online.up = False
    assert run(["lyrics"]) == 1
    assert online.asked == ["lrclib.net"]   # the lyrics site, not YouTube
    assert "lrclib.net" in capsys.readouterr().err
