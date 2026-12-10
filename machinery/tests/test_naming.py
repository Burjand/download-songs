"""How songs are named: the rules most likely to break silently."""

import pytest

from machinery.core.naming import channel_as_artist, clean, song_and_artist


def video(title=None, channel="Some Channel", **extra):
    info = {"id": "test-video-id", "channel": channel, **extra}
    if title is not None:
        info["title"] = title
    return info


# (title, channel) -> (song, artist)
@pytest.mark.parametrize("title, channel, expected", [
    # the plain case
    ("Artist Name - Song Title", "x", ("Song Title", "Artist Name")),
    # words about the VIDEO are removed...
    ("Artist - Song (Official Music Video)", "x", ("Song", "Artist")),
    ("Artist - Song [HD]", "x", ("Song", "Artist")),
    ("Artist - Song (Lyrics)", "x", ("Song", "Artist")),
    ("Artist - Song (Lyric Video)", "x", ("Song", "Artist")),
    ("Artist - Song (Official Audio)", "x", ("Song", "Artist")),
    ("Artist - Song (Video Oficial)", "x", ("Song", "Artist")),
    ("Artist - Song (Letra)", "x", ("Song", "Artist")),
    ("Artist - Song [4K]", "x", ("Song", "Artist")),
    ("Artist - Song (M/V)", "x", ("Song", "Artist")),
    ("Artist - Song (Visualizer)", "x", ("Song", "Artist")),
    ("Artist - Song (NEW SONG)", "x", ("Song", "Artist")),
    ("Artist - Song (Official Video) [HD]", "x", ("Song", "Artist")),
    ("(Official Video) Artist - Song", "x", ("Song", "Artist")),
    # ...words about the SONG are kept
    ("Artist - Song (Remastered 2009)", "x", ("Song (Remastered 2009)", "Artist")),
    ("Artist - Song (Live)", "x", ("Song (Live)", "Artist")),
    ("Artist - Song (En Vivo)", "x", ("Song (En Vivo)", "Artist")),
    ("Artist - Song ft. Guest", "x", ("Song ft. Guest", "Artist")),
    ("Artist - Song (Official Video) (Live)", "x", ("Song (Live)", "Artist")),
    # dashes: only a dash WITH spaces splits; en and em dashes count too
    ("Mix-Master Crew - Song", "x", ("Song", "Mix-Master Crew")),
    ("Artist – Song", "x", ("Song", "Artist")),
    ("Artist — Song", "x", ("Song", "Artist")),
    ("Artist - Song - Part 2", "x", ("Song - Part 2", "Artist")),
    # no dash: title = song, channel = artist
    ("Song-Title", "Band", ("Song-Title", "Band")),
    ("Just A Song (Official Video)", "Band", ("Just A Song", "Band")),
    ("Just A Song", "Band - Topic", ("Just A Song", "Band")),
    ("Just A Song", "BandVEVO", ("Just A Song", "Band")),
])
def test_names_from_the_title(title, channel, expected):
    assert song_and_artist(video(title, channel)) == expected


@pytest.mark.parametrize("word", ["Official", "Oficial", "Video", "Videoclip", "Audio", "Lyrics", "Lyric",
                                  "Letra", "Visualizer", "Visualiser", "HD", "HQ", "4K", "MV", "M/V",
                                  "New Song"])
def test_each_video_word_on_its_own_is_removed(word):
    """One word per test, so dropping any word from JUNK_WORDS is noticed."""
    assert song_and_artist(video(f"Artist - Song ({word})")) == ("Song", "Artist")
    assert song_and_artist(video(f"Artist - Song [{word.lower()}]")) == ("Song", "Artist")


def test_youtube_music_information_wins_over_the_title():
    info = video("Uploader title - Something else", track="Real Song (Official Video)", artist="Real Artist")
    assert song_and_artist(info) == ("Real Song", "Real Artist")


def test_music_information_without_artist_uses_the_channel():
    assert song_and_artist(video("x", "Band - Topic", track="Real Song")) == ("Real Song", "Band")


def test_missing_title_falls_back_to_the_video_id():
    assert song_and_artist(video(None, "Band")) == ("test-video-id", "Band")


def test_channel_falls_back_to_the_uploader():
    assert channel_as_artist({"uploader": "Someone - Topic"}) == "Someone"
    assert channel_as_artist({}) == ""


@pytest.mark.parametrize("text, expected", [
    ("- Song -", "Song"),
    ("Song  (Official Video)  (Live)", "Song (Live)"),
    ("Song |", "Song"),
    ("  Song  ", "Song"),
])
def test_clean_tidies_up(text, expected):
    assert clean(text) == expected
