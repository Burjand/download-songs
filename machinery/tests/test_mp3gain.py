"""Changing an MP3's volume without re-encoding (mp3gain.py)."""

import struct

import numpy as np
import pytest
from mutagen.id3 import TIT2

from machinery.core import mp3gain
from machinery.core.tags import read_tags
from machinery.core.trim import decode_pcm
from machinery.processes import run_quiet

from .conftest import HAS_FFMPEG



def level_db(path) -> float:
    samples = decode_pcm(path).astype(np.float64)
    return 20 * np.log10(np.sqrt((samples ** 2).mean()))


def channel_levels_db(path) -> np.ndarray:
    """Left and right level separately."""
    samples = decode_pcm(path).astype(np.float64)
    return 20 * np.log10(np.sqrt((samples ** 2).mean(axis=0)))


def two_tone_mp3(path, extra=()):
    """A different tone on each side. (With the same tone on both, the
    encoder stores "middle + side", and the side is silence: a mistake in
    the second channel would go unnoticed.)"""
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg is not installed")
    path.parent.mkdir(parents=True, exist_ok=True)
    run_quiet(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
               "-f", "lavfi", "-i", "sine=frequency=990:duration=2",
               "-filter_complex", "[0][1]amerge=inputs=2,volume=0.7[l];[l]pan=stereo|c0=c0|c1=0.5*c1",
               "-c:a", "libmp3lame", *extra, str(path)])
    return path


def decode_errors(path) -> str:
    return run_quiet(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"], text=True).stderr


@pytest.mark.parametrize("kind, extra", [
    ("stereo, variable bitrate", ("-q:a", "0")),
    ("stereo, fixed bitrate", ("-b:a", "192k")),
    ("mono, MPEG-2 (22 kHz)", ("-ac", "1", "-ar", "22050")),
    ("stereo, MPEG-2 (22 kHz)", ("-ar", "22050")),
    ("stereo, MPEG-2.5 (8 kHz)", ("-ar", "8000")),
])
def test_each_step_is_1_5_db_and_undo_restores_every_byte(music, kind, extra):
    song = two_tone_mp3(music / "a.mp3", extra)
    original = song.read_bytes()
    before = channel_levels_db(song)
    mp3gain.change_volume(song, 2)
    expected = [2 * mp3gain.STEP_DB] * len(before)  # every channel, not just the first
    assert channel_levels_db(song) - before == pytest.approx(expected, abs=0.02)
    assert decode_errors(song) == ""
    mp3gain.change_volume(song, -2)
    assert song.read_bytes() == original


def test_turning_down(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=2)
    before = level_db(song)
    mp3gain.change_volume(song, -4)
    assert level_db(song) - before == pytest.approx(-4 * mp3gain.STEP_DB, abs=0.02)


def test_only_sound_frames_change_and_tags_stay(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=2, title="My Title")
    data = song.read_bytes()
    first = mp3gain._first_frame(data, *mp3gain._audio_range(data))
    info_frame = data[first.offset:first.offset + first.length]
    assert mp3gain._is_info_frame(data, first)  # ffmpeg's MP3s start with one
    mp3gain.change_volume(song, 3)
    after = song.read_bytes()
    assert after[first.offset:first.offset + first.length] == info_frame
    assert len(after) == len(data)
    assert str(read_tags(song)["TIT2"]) == "My Title"


def test_tags_at_the_end_of_the_file_are_not_touched(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=1)
    ape = b"APETAGEX" + struct.pack("<IIII", 2000, 32, 0, 0) + bytes(8)  # an empty APE tag
    id3v1 = b"TAG" + b"\xff" * 125  # 0xFF bytes would look like frame starts if read as sound
    song.write_bytes(song.read_bytes() + ape + id3v1)
    mp3gain.change_volume(song, 1)
    assert song.read_bytes().endswith(ape + id3v1)


def test_an_old_style_tag_that_looks_like_sound_is_not_touched(make_mp3, music):
    """The 128-byte ID3v1 tag at the end can hold any bytes, e.g. in a title.
    Here they happen to form a valid small frame of the same kind as the
    song's (MPEG-2.5, 8 kHz, 8 kbit/s: 72 bytes) that ends exactly at the
    end of the file. It must be left alone."""
    song = make_mp3(music / "a.mp3", sound=1, extra=("-ac", "1", "-ar", "8000", "-b:a", "8k"))
    fake = bytes([0xFF, 0xE3, 0x18, 0xC0]) + bytes([0x55] * 68)  # header + 68 bytes = 72
    assert mp3gain._header(fake, 0).length == 72
    id3v1 = b"TAG" + bytes(53) + fake
    song.write_bytes(song.read_bytes() + id3v1)
    mp3gain.change_volume(song, 1)
    assert song.read_bytes().endswith(id3v1)


def test_the_finish_step_sees_the_changed_file_before_it_replaces_the_original(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=1)

    def finish(changed):
        assert changed != song and changed.exists()
        tags = read_tags(changed)
        tags.add(TIT2(encoding=3, text="marked"))
        tags.save(changed, v2_version=3)

    mp3gain.change_volume(song, 1, finish)
    assert str(read_tags(song)["TIT2"]) == "marked"
    assert [p.name for p in music.iterdir()] == ["a.mp3"]  # no leftover temporary file


def test_a_change_that_goes_too_far_is_refused(make_mp3, music):
    song = make_mp3(music / "a.mp3", sound=1)
    down, up = mp3gain.possible_steps(song)
    assert down < 0 < up
    original = song.read_bytes()
    with pytest.raises(ValueError):
        mp3gain.change_volume(song, up + 1)
    assert song.read_bytes() == original


def test_a_file_that_is_not_an_mp3(tmp_path, make_mp3):
    not_mp3 = tmp_path / "a.mp3"
    not_mp3.write_bytes(b"\xff\xfb" + bytes(5000))  # a lone header, nothing after it
    with pytest.raises(mp3gain.NotAnMp3):
        mp3gain.change_volume(not_mp3, 1)
    wav = make_mp3(tmp_path / "a.wav", sound=1, codec="pcm_s16le")
    with pytest.raises(mp3gain.NotAnMp3):
        mp3gain.change_volume(wav, 1)


# --- frames with a CRC (rare, but they must stay valid) -----------------------------------------
def test_crc_matches_the_standard_check_value():
    assert mp3gain.crc16(b"123456789") == 0xAEE7  # CRC-16 with polynomial 0x8005, start 0xFFFF


def protected_frames(count=3, gain=100):
    """MPEG-1, 128 kbit/s, 44.1 kHz, stereo frames WITH a CRC; global_gain = gain."""
    header = bytes([0xFF, 0xFA, 0x90, 0x00])  # protection bit 0 = has a CRC
    frame = mp3gain._header(header + bytes(500), 0)
    out = bytearray()
    for _ in range(count):
        data = bytearray(header + bytes(frame.length - 4))
        f = mp3gain._header(data, 0)
        for byte, bit in mp3gain._gain_positions(f):
            mp3gain._set8(data, byte, bit, gain)
        crc = mp3gain.crc16(data[2:4] + data[f.side_info:f.side_info + f.side_info_size])
        data[4:6] = crc.to_bytes(2, "big")
        out += data
    return bytes(out)


def test_frames_with_a_crc_get_a_new_correct_crc(tmp_path):
    song = tmp_path / "a.mp3"
    song.write_bytes(protected_frames())
    mp3gain.change_volume(song, 5)
    data = song.read_bytes()
    found = mp3gain.frames(data)
    assert len(found) == 3 and mp3gain.gain_range(data, found) == (105, 105)
    for f in found:
        crc = mp3gain.crc16(data[f.offset + 2:f.offset + 4] + data[f.side_info:f.side_info + f.side_info_size])
        assert data[f.offset + 4:f.offset + 6] == crc.to_bytes(2, "big")
