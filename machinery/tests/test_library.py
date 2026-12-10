"""Check library: the report, and its two fixes."""

import importlib
import os

import pytest
from mutagen.id3 import TXXX

from machinery.core.covers import SQUARE, cover_state
from machinery.core.library import check_library, remove_copies, square_covers
from machinery.core.tags import mark_trimmed, read_tags, write_lyrics
from machinery.core.volume import _write_mark
from machinery.settings import DEFAULT_SETTINGS

from .test_covers import with_cover

library_module = importlib.import_module("machinery.core.library")


def song(make_mp3, path, video="", lyrics=False, trimmed=False, evened=False, cover=None):
    """A test song with exactly the given things done to it."""
    make_mp3(path, sound=1)
    tags = read_tags(path)
    if video:
        tags.add(TXXX(encoding=3, desc="purl", text=f"https://www.youtube.com/watch?v={video}"))
    if trimmed:
        mark_trimmed(tags, "test")
    tags.save(path, v2_version=3)
    if lyrics:
        write_lyrics(path, read_tags(path), "la la la")
    if evened:
        _write_mark(path, DEFAULT_SETTINGS["target_loudness"], 0)
    if cover is not None:
        with_cover(path, cover)
    return path


def test_a_complete_song_is_not_reported(make_mp3, make_picture, music):
    song(make_mp3, music / "a.mp3", "aaa", lyrics=True, trimmed=True, evened=True,
         cover=make_picture(300, 300))
    report = check_library(DEFAULT_SETTINGS)
    assert report.total == 1 and report.is_clean()


def test_each_missing_step_is_reported(make_mp3, make_picture, music):
    done = dict(lyrics=True, trimmed=True, evened=True, cover=make_picture(300, 300))
    no_lyrics = song(make_mp3, music / "1.mp3", **dict(done, lyrics=False))
    untrimmed = song(make_mp3, music / "2.mp3", **dict(done, trimmed=False))
    not_evened = song(make_mp3, music / "3.mp3", **dict(done, evened=False))
    no_cover = song(make_mp3, music / "4.mp3", **dict(done, cover=None))
    wide = song(make_mp3, music / "5.mp3", **dict(done, cover=make_picture(320, 180)))
    report = check_library(DEFAULT_SETTINGS)
    assert (report.no_lyrics, report.not_trimmed, report.not_evened, report.no_cover, report.wide_cover) == \
        ([no_lyrics], [untrimmed], [not_evened], [no_cover], [wide])


def test_songs_evened_for_another_target_are_reported(make_mp3, music):
    s = song(make_mp3, music / "a.mp3", evened=True)
    assert check_library(DEFAULT_SETTINGS).not_evened == []
    assert check_library(dict(DEFAULT_SETTINGS, target_loudness=-18)).not_evened == [s]


def test_only_main_folder_songs_also_in_a_playlist_are_copies(make_mp3, music):
    main = song(make_mp3, music / "Song A.mp3", "aaa")
    in_playlist = song(make_mp3, music / "My List" / "Song A.mp3", "aaa")
    song(make_mp3, music / "Song B.mp3", "bbb")                      # only in the main folder
    song(make_mp3, music / "My List" / "Song C.mp3", "ccc")          # only in a playlist
    song(make_mp3, music / "Other List" / "Song C.mp3", "ccc")       # in two playlists: wanted
    report = check_library(DEFAULT_SETTINGS)
    assert report.copies == [(main, [in_playlist])]


def test_unreadable_songs_are_reported(music, monkeypatch):
    (music / "broken.mp3").write_bytes(b"ID3\x04\x00\x00\x7f\x7f\x7f\x7f garbage")
    report = check_library(DEFAULT_SETTINGS)
    assert report.unreadable == [music / "broken.mp3"]


def test_the_report_is_also_logged(make_mp3, music):
    song(make_mp3, music / "a.mp3")
    lines = []

    class Collect:
        def log(self, text, level="info"):
            lines.append(text)
        task = item = file_progress = lambda *a, **k: None

    check_library(DEFAULT_SETTINGS, rep=Collect())
    assert "1 song without lyrics:" in lines and "    a.mp3" in lines


def test_an_empty_or_missing_music_folder(app_dirs):
    report = check_library(DEFAULT_SETTINGS)
    assert report.total == 0 and report.is_clean()


# --- the fixes -----------------------------------------------------------------------------------
@pytest.fixture
def recycle_bin(monkeypatch):
    """Records what would go to the Recycle Bin (and removes it, like Windows would)."""
    sent = []

    def to_recycle_bin(paths):
        sent.extend(paths)
        for p in paths:
            p.unlink()

    monkeypatch.setattr(library_module, "to_recycle_bin", to_recycle_bin)
    return sent


def test_copies_go_to_the_recycle_bin_and_the_playlist_copy_stays(make_mp3, music, recycle_bin):
    main = song(make_mp3, music / "Song A.mp3", "aaa")
    kept = song(make_mp3, music / "My List" / "Song A.mp3", "aaa")
    summary = remove_copies(check_library(DEFAULT_SETTINGS).copies, DEFAULT_SETTINGS)
    assert recycle_bin == [main] and not main.exists() and kept.exists()
    assert summary.counts["recycled"] == 1


def test_a_copy_whose_playlist_song_disappeared_is_kept(make_mp3, music, recycle_bin):
    main = song(make_mp3, music / "Song A.mp3", "aaa")
    other = song(make_mp3, music / "My List" / "Song A.mp3", "aaa")
    copies = check_library(DEFAULT_SETTINGS).copies
    other.unlink()  # deleted between the check and the fix
    remove_copies(copies, DEFAULT_SETTINGS)
    assert recycle_bin == [] and main.exists()


def test_a_recycle_bin_failure_is_reported(make_mp3, music, monkeypatch):
    song(make_mp3, music / "Song A.mp3", "aaa")
    song(make_mp3, music / "My List" / "Song A.mp3", "aaa")

    def refuse(paths):
        raise OSError("no Recycle Bin here")

    monkeypatch.setattr(library_module, "to_recycle_bin", refuse)
    summary = remove_copies(check_library(DEFAULT_SETTINGS).copies, DEFAULT_SETTINGS)
    assert summary.counts["errors"] == 1 and "1 error" in summary.status_text()


def test_square_covers_fixes_the_reported_songs(make_mp3, make_picture, music):
    wide = song(make_mp3, music / "a.mp3", cover=make_picture(640, 360))
    report = check_library(DEFAULT_SETTINGS)
    summary = square_covers(report.wide_cover, DEFAULT_SETTINGS)
    assert summary.counts["covers_squared"] == 1 and cover_state(read_tags(wide)) == SQUARE
    assert check_library(DEFAULT_SETTINGS).wide_cover == []


def test_recycle_bin_file_list_format(tmp_path):
    from machinery.core.recycle import _from_list
    a, b = tmp_path / "a.mp3", tmp_path / "b c.mp3"
    assert _from_list([a, b]) == f"{a.resolve()}\0{b.resolve()}\0\0"


@pytest.mark.skipif(os.name != "nt" or not os.environ.get("SONGS_TEST_RECYCLE_BIN"),
                    reason="uses the real Recycle Bin: set SONGS_TEST_RECYCLE_BIN=1 on Windows to run it")
def test_the_real_windows_recycle_bin(tmp_path):
    from machinery.core.recycle import to_recycle_bin
    f = tmp_path / "download-songs test file (safe to delete).txt"
    f.write_text("test", encoding="utf-8")
    to_recycle_bin([f])
    assert not f.exists()
