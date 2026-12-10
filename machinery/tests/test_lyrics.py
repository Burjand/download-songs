"""Finding lyrics: matching rules (no network: LRCLIB is replaced by a fake)."""

import urllib.error

import pytest

from machinery import paths
from machinery.core import lyrics
from machinery.core.lyrics import (INSTRUMENTAL_TEXT, add_lyrics, candidates, find_lyrics, normalize,
                                   plain_text, same_song)
from machinery.core.tags import existing_lyrics, read_tags, write_lyrics
from machinery.settings import DEFAULT_SETTINGS


class FakeLrclib:
    """Answers like LRCLIB from a small table and records every request."""
    def __init__(self, songs=(), search=(), fail=False):
        self.songs = {(a, t): rec for a, t, rec in songs}  # (artist, title) -> record
        self.search_results = list(search)
        self.fail = fail
        self.calls = []

    def __call__(self, endpoint, cancel=None, **params):
        self.calls.append((endpoint, params))
        if self.fail:
            raise urllib.error.URLError("no network")
        if endpoint == "search":
            return self.search_results
        record = self.songs.get((params["artist_name"], params["track_name"]))
        if record and "duration" in params and abs(record.get("duration", 0) - params["duration"]) > 2:
            return None
        return record


def record(artist, title, text="line one\nline two", duration=180, **extra):
    return {"artistName": artist, "trackName": title, "plainLyrics": text, "duration": duration, **extra}


# --- names to look up -----------------------------------------------------------------
def test_candidates_go_from_exact_to_simple():
    assert candidates("Artist A, Artist B", "Song (Live) ft. Guest") == [
        ("Artist A, Artist B", "Song (Live) ft. Guest"),
        ("Artist A, Artist B", "Song"),
        ("Artist A", "Song"),
    ]


def test_candidates_without_repeats():
    assert candidates("Artist", "Song") == [("Artist", "Song")]


@pytest.mark.parametrize("text, expected", [("Café-Música!", "cafe musica"), ("  ÁÉÍ  óú ", "aei ou"),
                                            ("Song (Live)", "song live")])
def test_normalize(text, expected):
    assert normalize(text) == expected


def test_same_song():
    assert same_song("artist", "song", {"artistName": "Artist & Friends", "trackName": "Song (Remix)"})
    assert not same_song("artist", "song", {"artistName": "Artist", "trackName": "Other Song"})
    assert not same_song("", "", {"artistName": "Anyone", "trackName": ""})  # empty never matches


def test_plain_text_choices():
    assert plain_text({"instrumental": True}) == INSTRUMENTAL_TEXT
    assert plain_text({"plainLyrics": "  hello \n"}) == "hello"
    assert plain_text({"syncedLyrics": "[00:01.00]one\n[00:02.50][00:10.00] two"}) == "one\ntwo"
    assert plain_text({"plainLyrics": "", "syncedLyrics": ""}) is None


# --- the search order -----------------------------------------------------------------
def test_exact_length_first(monkeypatch):
    fake = FakeLrclib(songs=[("Artist", "Song", record("Artist", "Song", duration=200))])
    monkeypatch.setattr(lyrics, "api_get", fake)
    assert find_lyrics("Artist", "Song", 200) == ("line one\nline two", "Artist - Song")
    assert fake.calls[0] == ("get", {"artist_name": "Artist", "track_name": "Song", "duration": 200})


def test_any_length_when_the_video_is_longer(monkeypatch):
    fake = FakeLrclib(songs=[("Artist", "Song", record("Artist", "Song", duration=200))])
    monkeypatch.setattr(lyrics, "api_get", fake)
    assert find_lyrics("Artist", "Song", 260)[1] == "Artist - Song"
    assert [c[0] for c in fake.calls] == ["get", "get"]


def test_search_is_accepted_only_if_artist_and_title_match(monkeypatch):
    fake = FakeLrclib(search=[record("Someone Else", "Song", text="wrong"),
                              record("Artist", "Song", text="far", duration=400),
                              record("Artist", "Song", text="close", duration=185)])
    monkeypatch.setattr(lyrics, "api_get", fake)
    assert find_lyrics("Artist", "Song", 180) == ("close", "Artist - Song (search)")


def test_nothing_found(monkeypatch):
    monkeypatch.setattr(lyrics, "api_get", FakeLrclib(search=[record("Other", "Thing")]))
    assert find_lyrics("Artist", "Song", 180) is None


# --- the whole step, on real files --------------------------------------------------------
@pytest.fixture
def two_songs(make_mp3, music):
    make_mp3(music / "Artist - Song.mp3", sound=1, artist="Artist", title="Song")
    make_mp3(music / "Nobody - Unknown.mp3", sound=1, artist="Nobody", title="Unknown")
    return music


def fake_with_artist_song():
    return FakeLrclib(songs=[("Artist", "Song", record("Artist", "Song", text="la la", duration=1))])


def test_add_lyrics_writes_them_and_lists_the_missing(monkeypatch, two_songs):
    monkeypatch.setattr(lyrics, "api_get", fake_with_artist_song())
    summary = add_lyrics(None, DEFAULT_SETTINGS)
    assert existing_lyrics(read_tags(two_songs / "Artist - Song.mp3")) == "la la"
    assert existing_lyrics(read_tags(two_songs / "Nobody - Unknown.mp3")) == ""
    assert (summary.counts["lyrics_added"], summary.counts["lyrics_not_found"]) == (1, 1)
    assert "Nobody - Unknown.mp3" in paths.NOT_FOUND_FILE.read_text(encoding="utf-8")


def test_songs_with_lyrics_are_skipped_unless_redo(monkeypatch, two_songs):
    song = two_songs / "Artist - Song.mp3"
    write_lyrics(song, read_tags(song), "old")
    monkeypatch.setattr(lyrics, "api_get", fake_with_artist_song())
    add_lyrics([song], DEFAULT_SETTINGS)
    assert existing_lyrics(read_tags(song)) == "old"
    add_lyrics([song], DEFAULT_SETTINGS, redo=True)
    assert existing_lyrics(read_tags(song)) == "la la"


def test_instrumental(monkeypatch, two_songs):
    fake = FakeLrclib(songs=[("Artist", "Song", record("Artist", "Song", duration=1, instrumental=True))])
    monkeypatch.setattr(lyrics, "api_get", fake)
    summary = add_lyrics([two_songs / "Artist - Song.mp3"], DEFAULT_SETTINGS)
    assert summary.counts["instrumental"] == 1
    assert existing_lyrics(read_tags(two_songs / "Artist - Song.mp3")) == INSTRUMENTAL_TEXT


def test_network_error_writes_nothing_and_counts_an_error(monkeypatch, two_songs):
    monkeypatch.setattr(lyrics, "api_get", FakeLrclib(fail=True))
    summary = add_lyrics(None, DEFAULT_SETTINGS)
    assert summary.counts["lyrics_errors"] == 2
    assert existing_lyrics(read_tags(two_songs / "Artist - Song.mp3")) == ""


def test_dry_run_writes_nothing(monkeypatch, two_songs):
    monkeypatch.setattr(lyrics, "api_get", fake_with_artist_song())
    summary = add_lyrics(None, DEFAULT_SETTINGS, dry_run=True)
    assert summary.counts["lyrics_added"] == 1
    assert existing_lyrics(read_tags(two_songs / "Artist - Song.mp3")) == ""
    assert not paths.NOT_FOUND_FILE.exists()


def test_lookup_under_another_name(monkeypatch, make_mp3, music):
    song = make_mp3(music / "Cover Band - Song (Metal Cover).mp3", sound=1,
                    artist="Cover Band", title="Song (Metal Cover)")
    monkeypatch.setitem(lyrics.LYRICS_LOOKUP_AS, song.name, ("Original Artist", "Song"))
    fake = FakeLrclib(songs=[("Original Artist", "Song", record("Original Artist", "Song", duration=1))])
    monkeypatch.setattr(lyrics, "api_get", fake)
    assert add_lyrics([song], DEFAULT_SETTINGS).counts["lyrics_added"] == 1


def test_name_from_the_file_when_tags_are_missing(monkeypatch, make_mp3, music):
    song = make_mp3(music / "Artist - Song.mp3", sound=1)  # no tags inside
    monkeypatch.setattr(lyrics, "api_get", fake_with_artist_song())
    assert add_lyrics([song], DEFAULT_SETTINGS).counts["lyrics_added"] == 1
