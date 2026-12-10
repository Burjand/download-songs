"""The links file, and telling songs from playlists."""

import pytest

from machinery import paths
from machinery.core.links import (add_link_to_file, failed_links, is_single_song, playlist_key,
                                  read_links, record_found_link, video_id)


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


# --- "? Artist - Song" search lines ----------------------------------------------------------
def test_search_lines_are_kept_and_tidied(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("?Artist - Song\n?   Other Artist - Other Song   \n? \n", encoding="utf-8")
    assert read_links(f) == ["? Artist - Song", "? Other Artist - Other Song", "? "]


def test_text_after_space_hash_is_a_comment(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("https://youtu.be/aaa  # ? Artist - Song\nyoutu.be/bbb #note\n"
                 "https://www.youtube.com/watch?v=ccc#t=30\n", encoding="utf-8")
    assert read_links(f) == ["https://youtu.be/aaa", "https://youtu.be/bbb",
                             "https://www.youtube.com/watch?v=ccc#t=30"]  # a "#" inside a link stays


def test_a_found_search_is_replaced_by_its_link(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("# my songs\nhttps://youtu.be/aaa\n?Artist -  Song\n", encoding="utf-8")
    assert record_found_link(f, "? Artist -  Song", "https://www.youtube.com/watch?v=bbb")
    assert f.read_text(encoding="utf-8") == ("# my songs\nhttps://youtu.be/aaa\n"
                                             "https://www.youtube.com/watch?v=bbb  # ? Artist -  Song\n")
    assert read_links(f) == ["https://youtu.be/aaa", "https://www.youtube.com/watch?v=bbb"]


def test_recording_a_search_that_is_not_in_the_file_changes_nothing(tmp_path):
    f = tmp_path / "links.txt"
    f.write_text("https://youtu.be/aaa\n", encoding="utf-8")
    assert not record_found_link(f, "? Artist - Song", "https://youtu.be/bbb")
    assert not record_found_link(tmp_path / "missing.txt", "? Artist - Song", "https://youtu.be/bbb")
    assert f.read_text(encoding="utf-8") == "https://youtu.be/aaa\n"


def test_add_link_with_a_comment(tmp_path):
    f = tmp_path / "links.txt"
    add_link_to_file("https://youtu.be/aaa", f, comment="? Artist - Song")
    assert f.read_text(encoding="utf-8") == "https://youtu.be/aaa  # ? Artist - Song\n"
    assert add_link_to_file("https://youtu.be/aaa", f) is False  # the comment doesn't hide it


def test_failed_links_come_from_the_last_run(app_dirs):
    assert failed_links() == []
    paths.FAILED_FILE.parent.mkdir(parents=True)
    paths.FAILED_FILE.write_text("https://youtu.be/aaa\n? Artist - Song\n", encoding="utf-8")
    assert failed_links() == ["https://youtu.be/aaa", "? Artist - Song"]


@pytest.mark.parametrize("link, vid", [
    ("https://www.youtube.com/watch?v=abc123&list=PLx", "abc123"),
    ("https://youtu.be/abc123?si=x", "abc123"),
    ("https://www.youtube.com/shorts/abc123", "abc123"),
    ("https://www.youtube.com/playlist?list=PLx", None),
    ("http://127.0.0.1:8000/song.webm", None),
])
def test_video_id(link, vid):
    assert video_id(link) == vid
