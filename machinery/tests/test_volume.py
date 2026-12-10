"""The "Even volume" step (volume.py)."""

import pytest

from machinery.core.mp3gain import STEP_DB
from machinery.core.progress import Cancelled, CancelToken, Reporter
from machinery.core.trim import trim
from machinery.core.volume import even_volume, measure, read_mark, steps_for
from machinery.settings import DEFAULT_SETTINGS

from .conftest import sound_bytes

TARGET = DEFAULT_SETTINGS["target_loudness"]


def test_measure_reports_loudness_and_peak(make_mp3, music):
    # "Á" and "Í" in the name: ffmpeg repeats the name in its output, and these
    # letters can't be read with the Windows code page (a real bug once)
    quiet, peak = measure(make_mp3(music / "Ánimo Ídolo.mp3", sound=2, gain_db=-10))
    loud, loud_peak = measure(make_mp3(music / "l.mp3", sound=2, gain_db=+5))
    assert loud - quiet == pytest.approx(15, abs=0.5) and loud_peak - peak == pytest.approx(15, abs=0.5)


@pytest.mark.parametrize("loudness, peak, expected", [
    (-8.0, -0.1, (-4, False)),    # too loud: down 6 dB (turning down is always safe)
    (-14.4, -3.0, (0, False)),    # close enough: less than half a step away
    (-20.0, -10.0, (4, False)),   # too quiet, low peaks: up 6 dB
    (-20.0, -3.0, (1, True)),     # too quiet, but its peaks are high: only up 1.5 dB
    (-20.0, -0.5, (0, True)),     # peaks already at the top: not raised at all
])
def test_steps_for(loudness, peak, expected):
    assert steps_for(loudness, peak, TARGET) == expected


def test_songs_end_up_about_equally_loud(make_mp3, music):
    loud = make_mp3(music / "loud.mp3", sound=3, gain_db=+6)
    quiet = make_mp3(music / "quiet.mp3", sound=3, gain_db=-12)
    summary = even_volume(None, DEFAULT_SETTINGS)
    assert summary.counts["volume_changed"] == 2
    for song in (loud, quiet):
        assert measure(song)[0] == pytest.approx(TARGET, abs=STEP_DB / 2 + 0.2)
        assert read_mark(song)[0] == TARGET


def test_evened_songs_are_skipped_until_the_target_changes(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=3, gain_db=+6)
    even_volume(None, DEFAULT_SETTINGS)
    steps = read_mark(song)[1]
    again = even_volume(None, DEFAULT_SETTINGS)
    assert again.counts["volume_already"] == 1 and again.counts["volume_changed"] == 0
    quieter = even_volume(None, dict(DEFAULT_SETTINGS, target_loudness=TARGET - 6))
    assert quieter.counts["volume_changed"] == 1
    assert read_mark(song) == (TARGET - 6, steps - 4)  # the total, so undo stays exact


def test_undo_restores_the_original_sound(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=3, gain_db=+6)
    original = sound_bytes(song)
    even_volume(None, DEFAULT_SETTINGS)
    even_volume(None, dict(DEFAULT_SETTINGS, target_loudness=-20))
    assert sound_bytes(song) != original
    summary = even_volume(None, DEFAULT_SETTINGS, undo=True)
    assert summary.counts["volume_changed"] == 1
    assert sound_bytes(song) == original and read_mark(song) is None


def test_dry_run_changes_nothing(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=3, gain_db=+6)
    before = song.read_bytes()
    summary = even_volume(None, DEFAULT_SETTINGS, dry_run=True)
    assert summary.counts["volume_changed"] == 1 and song.read_bytes() == before


def test_silent_and_broken_files(make_mp3, music):
    make_mp3(music / "silent.mp3", sound=0, before=2)
    (music / "broken.mp3").write_bytes(b"not an mp3 at all")
    summary = even_volume(None, DEFAULT_SETTINGS)
    assert summary.counts["volume_skipped"] == 1 and summary.counts["volume_errors"] == 1
    assert "1 error" in summary.status_text()


def test_the_mark_survives_trimming(make_mp3, music):
    """Trimming after evening (e.g. with new trim settings) keeps the volume mark."""
    song = make_mp3(music / "a.mp3", sound=2, before=2, after=2, gain_db=+6)
    even_volume(None, DEFAULT_SETTINGS)
    mark = read_mark(song)
    trim(None, DEFAULT_SETTINGS)
    assert read_mark(song) == mark


class CancelAfterFirstResult(Reporter):
    def __init__(self, token):
        self.token = token

    def log(self, text, level="info"):
        if level == "success":
            self.token.cancel()


def test_cancel_stops_at_a_safe_point(make_mp3, music):
    songs = [make_mp3(music / f"{i}.mp3", sound=1, gain_db=+6) for i in range(6)]
    token = CancelToken()
    with pytest.raises(Cancelled):
        even_volume(None, DEFAULT_SETTINGS, rep=CancelAfterFirstResult(token), cancel=token, workers=2)
    marked = [s for s in songs if read_mark(s)]
    assert 1 <= len(marked) < len(songs)  # some done, the rest untouched
    assert not list(music.glob("*.tmp"))
