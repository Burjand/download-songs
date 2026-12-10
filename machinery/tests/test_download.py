"""Downloading with yt-dlp, from a local test server (no internet needed).

yt-dlp's "generic" extractor treats each test file as a video titled with its
file name, and an RSS feed as a playlist, so the whole pipeline runs for real:
download, convert to MP3, naming, tags, records, playlists, Cancel.
"""

import pytest

from machinery import paths
from machinery.core.download import download
from machinery.core.progress import Cancelled, CancelToken, Reporter
from machinery.core.tags import read_tags, tag_text
from machinery.settings import DEFAULT_SETTINGS

pytestmark = pytest.mark.slow

FAST = dict(DEFAULT_SETTINGS, pause_min=0, pause_max=0)
FIRST = "Test Artist - First Song (Official Video).webm"
SAME_NAME_OTHER_VIDEO = "Test Artist - First Song [Official Audio].webm"
SECOND = "Second Artist - Second Song.webm"


def songs(music):
    return sorted(str(p.relative_to(music)) for p in music.rglob("*.mp3"))


def test_a_song_is_saved_with_a_clean_name_and_tags(test_server, app_dirs):
    summary = download([test_server.song_url(FIRST)], FAST)
    music = app_dirs / "music"
    assert songs(music) == ["Test Artist - First Song.mp3"]
    tags = read_tags(music / "Test Artist - First Song.mp3")
    assert (tag_text(tags, "TPE1"), tag_text(tags, "TIT2")) == ("Test Artist", "First Song")
    assert summary.counts["downloaded"] == 1 and summary.new_files == [music / "Test Artist - First Song.mp3"]
    assert paths.ARCHIVE_FILE.read_text(encoding="utf-8").strip()
    assert not list(paths.TEMP_DIR.iterdir())  # work files cleaned up


def test_song_name_only_format(test_server, app_dirs):
    download([test_server.song_url(FIRST)], dict(FAST, name_format="{song}"))
    assert songs(app_dirs / "music") == ["First Song.mp3"]


def test_already_downloaded_songs_are_skipped(test_server, app_dirs):
    download([test_server.song_url(FIRST)], FAST)
    again = download([test_server.song_url(FIRST)], FAST)
    assert again.counts["downloaded"] == 0
    assert songs(app_dirs / "music") == ["Test Artist - First Song.mp3"]


def test_no_duplicate_when_the_records_were_lost(test_server, app_dirs):
    download([test_server.song_url(FIRST)], FAST)
    paths.ARCHIVE_FILE.unlink()
    again = download([test_server.song_url(FIRST)], FAST)
    assert again.counts["downloaded"] == 0
    assert songs(app_dirs / "music") == ["Test Artist - First Song.mp3"]
    assert paths.ARCHIVE_FILE.read_text(encoding="utf-8").strip()  # recorded again


def test_a_different_video_with_the_same_name_gets_its_id(test_server, app_dirs):
    download([test_server.song_url(FIRST), test_server.song_url(SAME_NAME_OTHER_VIDEO)], FAST)
    names = songs(app_dirs / "music")
    assert len(names) == 2 and "Test Artist - First Song.mp3" in names
    other = next(n for n in names if n != "Test Artist - First Song.mp3")
    assert other.startswith("Test Artist - First Song [") and "Official Audio" in other


def test_a_failing_link_is_recorded_and_the_rest_continues(test_server, app_dirs):
    bad = test_server.song_url("missing.webm")
    summary = download([bad, test_server.song_url(SECOND)], FAST)
    assert summary.failed_links == [bad]
    assert paths.FAILED_FILE.read_text(encoding="utf-8").splitlines() == [bad]
    assert songs(app_dirs / "music") == ["Second Artist - Second Song.mp3"]


def test_pasted_links_do_not_overwrite_the_failed_list(test_server):
    download([test_server.song_url("missing.webm")], FAST, write_failed_file=False)
    assert not paths.FAILED_FILE.exists()


def test_a_playlist_gets_its_own_folder(test_server, app_dirs):
    summary = download([test_server.base + "playlist.xml"], FAST)
    music = app_dirs / "music"
    [folder] = [p for p in music.iterdir() if p.is_dir()]
    assert folder.name.startswith("Test Playlist")
    assert sorted(p.name for p in folder.glob("*.mp3")) == ["Playlist Artist - Track One.mp3",
                                                            "Playlist Artist - Track Two.mp3"]
    assert summary.failed_links == []
    assert len(list(paths.PLAYLIST_ARCHIVE_DIR.iterdir())) == 1


def test_a_broken_item_does_not_stop_the_playlist(test_server, app_dirs):
    url = test_server.base + "broken_playlist.xml"
    summary = download([url], FAST)
    assert summary.failed_links == [url]                     # reported...
    assert any("Track One" in s for s in songs(app_dirs / "music"))  # ...but the good song is there


class CancelAfterFirstSong(Reporter):
    def __init__(self, token):
        self.token = token

    def log(self, text, level="info"):
        if text.startswith("Saved:"):
            self.token.cancel()


def test_cancel_during_the_pause_between_songs(test_server, app_dirs):
    token = CancelToken()
    links = [test_server.song_url(FIRST), test_server.song_url(SECOND)]
    with pytest.raises(Cancelled):
        download(links, dict(FAST, pause_min=30, pause_max=30), rep=CancelAfterFirstSong(token), cancel=token)
    assert songs(app_dirs / "music") == ["Test Artist - First Song.mp3"]
