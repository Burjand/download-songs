"""The information stored inside MP3s."""

from machinery.core.tags import (existing_lyrics, holds_video, is_marked_trimmed, mark_trimmed, read_tags,
                                 set_artist_title, tag_text, write_lyrics)


def test_a_file_without_tags_reads_as_empty(make_mp3, tmp_path):
    song = make_mp3(tmp_path / "plain.mp3", sound=1)
    tags = read_tags(song)
    assert tag_text(tags, "TPE1") == "" and existing_lyrics(tags) == ""


def test_lyrics_round_trip_with_accents_and_line_breaks(make_mp3, tmp_path):
    song = make_mp3(tmp_path / "s.mp3", sound=1)
    write_lyrics(song, read_tags(song), "Canción\nañoranza ♪")
    assert existing_lyrics(read_tags(song)) == "Canción\nañoranza ♪"
    write_lyrics(song, read_tags(song), "new")  # replaces, never adds a second set
    assert len(read_tags(song).getall("USLT")) == 1


def test_trimmed_mark(make_mp3, tmp_path):
    song = make_mp3(tmp_path / "s.mp3", sound=1)
    assert not is_marked_trimmed(song)
    tags = read_tags(song)
    mark_trimmed(tags, "threshold=-50")
    tags.save(song, v2_version=3)
    assert is_marked_trimmed(song)


def test_artist_and_title(make_mp3, tmp_path):
    song = make_mp3(tmp_path / "s.mp3", sound=1, artist="Old", title="Old")
    tags = read_tags(song)
    set_artist_title(tags, "AC/DC", "Título")
    tags.save(song, v2_version=3)
    tags = read_tags(song)
    assert (tag_text(tags, "TPE1"), tag_text(tags, "TIT2")) == ("AC/DC", "Título")


def test_holds_video_reads_the_address_yt_dlp_stores(make_mp3, tmp_path):
    from mutagen.id3 import COMM, TXXX
    song = make_mp3(tmp_path / "s.mp3", sound=1)
    tags = read_tags(song)
    tags.add(TXXX(encoding=3, desc="purl", text="https://www.youtube.com/watch?v=test-video-id"))
    tags.save(song, v2_version=3)
    assert holds_video(song, {"id": "test-video-id", "webpage_url": "https://www.youtube.com/watch?v=test-video-id"})
    assert not holds_video(song, {"id": "zzzzzzzzzzz", "webpage_url": "https://www.youtube.com/watch?v=zzz"})
    other = make_mp3(tmp_path / "o.mp3", sound=1)
    tags = read_tags(other)
    tags.add(COMM(encoding=3, lang="eng", desc="", text="https://youtu.be/test-video-id"))
    tags.save(other, v2_version=3)
    assert holds_video(other, {"id": "test-video-id"})


def test_holds_video_on_a_broken_file(tmp_path):
    broken = tmp_path / "broken.mp3"
    broken.write_bytes(b"not an mp3")
    assert not holds_video(broken, {"id": "x"})
