"""The links file, and telling songs from playlists."""

import pytest

from machinery.core.links import add_link_to_file, is_single_song, playlist_key, read_links


def test_read_links_skips_comments_and_blank_lines(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("# a comment\n\n  https://www.youtube.com/watch?v=aaa  \n   # indented comment\n"
                 "youtu.be/bbb\nhttp://example.com/x\n", encoding="utf-8")
    assert read_links(f) == ["https://www.youtube.com/watch?v=aaa", "https://youtu.be/bbb",
                             "http://example.com/x"]


def test_read_links_handles_notepads_bom(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("https://youtu.be/aaa\n", encoding="utf-8-sig")
    assert read_links(f) == ["https://youtu.be/aaa"]


def test_add_link_creates_the_file(tmp_path):
    f = tmp_path / "links.txt"
    assert add_link_to_file("https://youtu.be/aaa", f) is True
    assert f.read_text(encoding="utf-8") == "https://youtu.be/aaa\n"


def test_add_link_never_duplicates(tmp_path):
    f = tmp_path / "links.txt"
    add_link_to_file("https://youtu.be/aaa", f)
    assert add_link_to_file("https://youtu.be/aaa", f) is False
    assert read_links(f) == ["https://youtu.be/aaa"]


def test_add_link_after_a_last_line_without_newline(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("https://youtu.be/aaa", encoding="utf-8")
    add_link_to_file("https://youtu.be/bbb", f)
    assert read_links(f) == ["https://youtu.be/aaa", "https://youtu.be/bbb"]


@pytest.mark.parametrize("url, single", [
    ("https://www.youtube.com/watch?v=aaa", True),
    ("https://www.youtube.com/watch?v=aaa&list=PLxyz", True),   # a song opened inside a playlist
    ("https://www.youtube.com/watch?v=aaa&list=RDaaa", True),   # a Mix
    ("https://youtu.be/aaa", True),
    ("https://youtu.be/aaa?list=PLxyz", True),
    ("https://www.youtube.com/shorts/aaa", True),
    ("https://www.youtube.com/live/aaa", True),
    ("https://www.youtube.com/embed/aaa", True),
    ("https://music.youtube.com/watch?v=aaa", True),
    ("https://www.youtube.com/playlist?list=PLxyz", False),
    ("https://music.youtube.com/playlist?list=OLAKxyz", False),
    ("https://www.youtube.com/@SomeChannel/videos", False),
])
def test_song_or_playlist(url, single):
    assert is_single_song(url) is single


def test_playlist_key_is_the_list_id():
    assert playlist_key("https://www.youtube.com/playlist?list=PLab-c_1") == "PLab-c_1"


def test_playlist_key_without_list_is_file_name_safe():
    assert playlist_key("https://www.youtube.com/@Some Channel/videos") == "www_youtube_com_Some_Channel_videos"
