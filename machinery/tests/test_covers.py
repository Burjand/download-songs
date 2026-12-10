"""Square covers: measuring the picture inside an MP3 and keeping its centre."""

import pytest
from mutagen.id3 import APIC

from machinery.core.covers import (MISSING, SQUARE, UNKNOWN, WIDE, cover_state, front_cover,
                                   image_size, make_cover_square)
from machinery.core.download import SONG_TEMPLATE, _new_ydl, _RunState
from machinery.core.tags import read_tags
from machinery.settings import DEFAULT_SETTINGS

from .conftest import sound_bytes


def with_cover(path, picture: bytes, mime="image/jpeg"):
    tags = read_tags(path)
    tags.add(APIC(encoding=3, mime=mime, type=3, desc="", data=picture))
    tags.save(path, v2_version=3)
    return path


@pytest.mark.parametrize("fmt", ["mjpeg", "png", "webp"])
def test_image_size(make_picture, fmt):
    assert image_size(make_picture(320, 180, fmt)) == (320, 180)


def test_image_size_of_something_that_is_not_a_picture():
    assert image_size(b"not a picture at all") is None
    assert image_size(b"\xff\xd8\xff") is None  # a JPEG cut short


def test_cover_states(make_mp3, make_picture, music):
    assert cover_state(read_tags(make_mp3(music / "none.mp3", sound=1))) == MISSING
    wide = with_cover(make_mp3(music / "wide.mp3", sound=1), make_picture(1280, 720))
    assert cover_state(read_tags(wide)) == WIDE
    square = with_cover(make_mp3(music / "square.mp3", sound=1), make_picture(500, 500))
    assert cover_state(read_tags(square)) == SQUARE
    odd = with_cover(make_mp3(music / "odd.mp3", sound=1), b"GIF89a....")
    assert cover_state(read_tags(odd)) == UNKNOWN


@pytest.mark.parametrize("fmt, mime", [("mjpeg", "image/jpeg"), ("png", "image/png")])
def test_a_wide_cover_becomes_its_centre_square(make_mp3, make_picture, music, fmt, mime):
    song = with_cover(make_mp3(music / "a.mp3", sound=1, title="T"), make_picture(1280, 720, fmt), mime)
    sound_before = sound_bytes(song)
    assert make_cover_square(song) is True
    tags = read_tags(song)
    assert image_size(front_cover(tags).data) == (720, 720)
    assert front_cover(tags).mime == "image/jpeg"
    assert str(tags["TIT2"]) == "T"                      # other tags are kept
    assert sound_bytes(song) == sound_before             # the sound is not touched


def test_nothing_to_do_for_square_or_missing_covers(make_mp3, make_picture, music):
    square = with_cover(make_mp3(music / "s.mp3", sound=1), make_picture(300, 300))
    before = square.read_bytes()
    assert make_cover_square(square) is False and square.read_bytes() == before
    assert make_cover_square(make_mp3(music / "n.mp3", sound=1)) is False


def test_downloads_square_the_cover_only_when_the_option_is_on(tmp_path):
    def post_processors(settings):
        state = _RunState(settings, None, None, None, tmp_path, 1)
        ydl = _new_ydl(state, tmp_path / "a.txt", SONG_TEMPLATE)
        return [type(pp).__name__ for pp in ydl._pps["post_process"]]

    on = post_processors(DEFAULT_SETTINGS)
    assert on.index("SquareCoverPP") > on.index("EmbedThumbnailPP")  # square the cover once it's in
    assert "SquareCoverPP" not in post_processors(dict(DEFAULT_SETTINGS, square_covers=False))
