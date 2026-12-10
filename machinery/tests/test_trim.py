"""Cutting the silence: measurements, files, parallel work and Cancel."""

import numpy as np
import pytest

from machinery.core.progress import Cancelled, CancelToken, Reporter
from machinery.core.tags import existing_lyrics, is_marked_trimmed, read_tags, tag_text, write_lyrics
from machinery.core.trim import ANALYSIS_RATE, find_sound, trim
from machinery.settings import DEFAULT_SETTINGS

from .conftest import duration

KEEP = DEFAULT_SETTINGS["keep_before"] + DEFAULT_SETTINGS["keep_after"]


# --- finding the sound (pure numbers, no files) --------------------------------------
def stereo(*parts):
    """parts: (seconds, amplitude) pieces of a test signal."""
    chunks = [amp * np.sin(np.linspace(0, 2000 * sec, int(ANALYSIS_RATE * sec))) for sec, amp in parts]
    mono = np.concatenate(chunks).astype(np.float32)
    return np.stack([mono, mono], axis=1)


def test_finds_the_sound_between_silences():
    start, end = find_sound(stereo((1.0, 0.0), (2.0, 0.5), (1.5, 0.0)), -50)
    assert start == pytest.approx(1.0, abs=0.02) and end == pytest.approx(3.0, abs=0.02)


def test_quiet_noise_counts_as_silence_below_the_threshold():
    signal = stereo((1.0, 0.001), (1.0, 0.5), (1.0, 0.001))  # 0.001 ≈ -63 dBFS
    assert find_sound(signal, -50)[0] == pytest.approx(1.0, abs=0.02)
    assert find_sound(signal, -70)[0] == pytest.approx(0.0, abs=0.02)  # at -70 the noise is "sound"


def test_all_silence_or_empty_means_no_sound():
    assert find_sound(stereo((2.0, 0.0)), -50) is None
    assert find_sound(np.zeros((10, 2), dtype=np.float32), -50) is None


# --- trimming real files ----------------------------------------------------------------
def test_trims_both_ends_and_keeps_a_margin(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=3, before=2, after=2)
    summary = trim(None, DEFAULT_SETTINGS)
    assert summary.counts["trimmed"] == 1
    assert duration(song) == pytest.approx(3 + KEEP, abs=0.15)
    assert is_marked_trimmed(song)


def test_second_run_skips_trimmed_songs(make_mp3, music):
    make_mp3(music / "a.mp3", sound=1, before=1, after=1)
    trim(None, DEFAULT_SETTINGS)
    again = trim(None, DEFAULT_SETTINGS)
    assert (again.counts["already_trimmed"], again.counts["trimmed"]) == (1, 0)


def test_redo_trims_again(make_mp3, music):
    make_mp3(music / "a.mp3", sound=1, before=1, after=1)
    trim(None, DEFAULT_SETTINGS)
    assert trim(None, DEFAULT_SETTINGS, redo=True).counts["already_trimmed"] == 0


def test_song_without_silence_is_left_alone_but_marked(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=2)
    before = duration(song)
    summary = trim(None, DEFAULT_SETTINGS)
    assert summary.counts["untouched"] == 1
    assert is_marked_trimmed(song)
    assert duration(song) == before  # same audio: only a tag was added


def test_silent_file_is_reported_and_not_marked(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=0, before=2)
    summary = trim(None, DEFAULT_SETTINGS)
    assert summary.counts["no_sound"] == 1 and not is_marked_trimmed(song)


def test_tags_and_lyrics_survive_the_cut(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=2, before=1, after=1, artist="Artist", title="Song")
    write_lyrics(song, read_tags(song), "la la la")
    trim(None, DEFAULT_SETTINGS)
    tags = read_tags(song)
    assert (tag_text(tags, "TPE1"), tag_text(tags, "TIT2")) == ("Artist", "Song")
    assert existing_lyrics(tags) == "la la la"


def test_dry_run_changes_nothing(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=1, before=1, after=1)
    before = song.read_bytes()
    summary = trim(None, DEFAULT_SETTINGS, dry_run=True)
    assert summary.counts["trimmed"] == 1 and song.read_bytes() == before


def test_output_folder_gets_copies(make_mp3, music, tmp_path):
    song = make_mp3(music / "sub" / "a.mp3", sound=1, before=1, after=1)
    out = tmp_path / "out"
    trim(None, DEFAULT_SETTINGS, output=out)
    assert duration(out / "sub" / "a.mp3") < duration(song)
    assert not is_marked_trimmed(song)


def test_a_broken_file_does_not_stop_the_others(make_mp3, music):
    (music / "broken.mp3").write_bytes(b"this is not audio")
    make_mp3(music / "good.mp3", sound=1, before=1, after=1)
    summary = trim(None, DEFAULT_SETTINGS)
    assert (summary.counts["trim_errors"], summary.counts["trimmed"]) == (1, 1)


def test_threshold_setting_is_used(make_mp3, music):
    make_mp3(music / "a.mp3", sound=1, before=1)
    settings = dict(DEFAULT_SETTINGS, silence_threshold_db=-20.0)  # the -20 dBFS tone is now "silence"
    assert trim(None, settings).counts["no_sound"] == 1


# --- several at once, and Cancel ---------------------------------------------------------------
@pytest.fixture
def six_songs(make_mp3, music):
    return [make_mp3(music / f"song {i}.mp3", sound=1, before=1, after=1, freq=300 + 50 * i) for i in range(6)]


def test_parallel_gives_the_same_result_as_one_at_a_time(six_songs, music, tmp_path):
    one = trim(None, DEFAULT_SETTINGS, output=tmp_path / "one", workers=1)
    many = trim(None, DEFAULT_SETTINGS, output=tmp_path / "many", workers=4)
    assert one.counts == many.counts
    for song in six_songs:
        assert duration(tmp_path / "one" / song.name) == pytest.approx(duration(tmp_path / "many" / song.name))


class CancelAfterFirstResult(Reporter):
    def __init__(self, token):
        self.token = token

    def log(self, text, level="info"):
        if level == "success":
            self.token.cancel()


def test_cancel_stops_at_a_safe_point(six_songs, music):
    token = CancelToken()
    with pytest.raises(Cancelled):
        trim(None, DEFAULT_SETTINGS, rep=CancelAfterFirstResult(token), cancel=token, workers=2)
    trimmed = [s for s in six_songs if is_marked_trimmed(s)]
    assert 1 <= len(trimmed) < len(six_songs)            # stopped part-way...
    assert not list(music.glob("*.tmp"))                  # ...with no half-written file
    for song in six_songs:                                # ...and every song still playable
        assert duration(song) > 0.5
    assert trim(None, DEFAULT_SETTINGS).counts["already_trimmed"] == len(trimmed)  # resumes
