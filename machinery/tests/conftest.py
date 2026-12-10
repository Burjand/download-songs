"""
conftest.py - shared test fixtures (pytest loads this file automatically).

    app_dirs     (automatic) every test gets its own empty app folder
    make_mp3     builds a test MP3: silence + a tone + silence, with tags
    test_server  a local web server that yt-dlp downloads from, like YouTube
"""

import functools
import http.server
import shutil
import threading
from pathlib import Path

import pytest

from machinery import i18n, paths
from machinery.processes import run_quiet

HAS_FFMPEG = shutil.which("ffmpeg") is not None
needs_ffmpeg = pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg is not installed")

REAL_PACKAGE = paths.PACKAGE  # the real machinery folder, to check nothing points into it


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: downloads from a local test server (seconds each)")
    config.addinivalue_line("markers", "gui: opens real windows (needs a screen)")


# ----------------------------------------------------------------------------
# Isolation: every test runs in its own empty app folder
# ----------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def app_dirs(tmp_path, monkeypatch):
    """Point every location in machinery/paths.py at tmp_path/app, so tests
    never read or write the real music, links or data. Returns the app root."""
    root = tmp_path / "app"
    root.mkdir()
    data = root / "machinery" / "data"
    monkeypatch.setattr(paths, "ROOT", root)
    monkeypatch.setattr(paths, "DEFAULT_LINKS_FILE", root / "links.txt")
    monkeypatch.setattr(paths, "DATA", data)
    for name, relative in [("SETTINGS_FILE", "settings.json"), ("ARCHIVE_FILE", "downloaded.txt"),
                           ("PLAYLIST_ARCHIVE_DIR", "playlist_archives"), ("FAILED_FILE", "failed.txt"),
                           ("NOT_FOUND_FILE", "lyrics_not_found.txt"), ("LOG_DIR", "logs"),
                           ("TEMP_DIR", "temp")]:
        monkeypatch.setattr(paths, name, data / relative)
    # Safety net: if someone adds a new location to paths.py and forgets it here,
    # every test fails instead of one of them writing into the real data folder.
    real_data = REAL_PACKAGE / "data"
    leaks = [n for n, v in vars(paths).items() if isinstance(v, Path) and v.is_relative_to(real_data)]
    assert not leaks, f"add these to the app_dirs fixture: {leaks}"
    i18n.set_language("en")
    yield root
    i18n.set_language("en")


@pytest.fixture
def music(app_dirs):
    """The (empty, existing) music folder of the test app."""
    folder = app_dirs / "music"
    folder.mkdir()
    return folder


# ----------------------------------------------------------------------------
# Test songs
# ----------------------------------------------------------------------------
def build_audio(path: Path, sound: float = 3.0, before: float = 0.0, after: float = 0.0,
                freq: int = 440, codec: str = "libmp3lame", artist: str = "", title: str = "") -> Path:
    """silence(before) + tone(sound) + silence(after), encoded with codec.
    sound=0 makes a completely silent file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    parts, inputs = [], []
    for seconds, source in ((before, "anullsrc=r=44100:cl=stereo"),
                            (sound, f"sine=frequency={freq}:sample_rate=44100"),
                            (after, "anullsrc=r=44100:cl=stereo")):
        if seconds > 0:
            inputs += ["-f", "lavfi", "-t", str(seconds), "-i", source]
            parts.append(f"[{len(parts)}]aformat=channel_layouts=stereo[a{len(parts)}]")
    if not inputs:
        raise ValueError("empty audio")
    n = len(parts)
    graph = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1"
    metadata = []
    if artist:
        metadata += ["-metadata", f"artist={artist}"]
    if title:
        metadata += ["-metadata", f"title={title}"]
    run_quiet(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph,
               "-c:a", codec, *metadata, str(path)])
    return path


@pytest.fixture
def make_mp3():
    """make_mp3(path, sound=3, before=0, after=0, artist="", title="") -> path"""
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg is not installed")
    return build_audio


def duration(path: Path) -> float:
    from mutagen.mp3 import MP3
    return MP3(path).info.length


# ----------------------------------------------------------------------------
# A local "YouTube" for download tests
# ----------------------------------------------------------------------------
class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class TestServer:
    """Serves generated songs and a playlist feed from a temporary folder.

    yt-dlp's generic extractor treats each file as a video titled with the
    file name, and the RSS feed as a playlist."""
    __test__ = False  # not a test class, despite its name

    SONGS = {  # file name -> tone frequency
        "Test Artist - First Song (Official Video).webm": 440,
        "Test Artist - First Song [Official Audio].webm": 550,  # same final name, different video
        "Second Artist - Second Song.webm": 660,
        "Playlist Artist - Track One [HD].webm": 770,
        "Playlist Artist - Track Two.webm": 880,
    }
    PLAYLIST_TITLE = "Test Playlist: Best of?"
    PLAYLIST_ITEMS = ["Playlist Artist - Track One [HD].webm", "Playlist Artist - Track Two.webm"]

    def __init__(self, folder: Path):
        self.folder = folder
        for name, freq in self.SONGS.items():
            build_audio(folder / name, sound=2.0, freq=freq, codec="libopus")
        handler = functools.partial(_QuietHandler, directory=str(folder))
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}/"
        self._write_feed("playlist.xml", self.PLAYLIST_ITEMS)
        self._write_feed("broken_playlist.xml", self.PLAYLIST_ITEMS[:1] + ["missing.webm"])
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def url(self, name: str) -> str:
        from urllib.parse import quote
        return self.base + quote(name)

    def song_url(self, name: str, video_id: str = "x") -> str:
        """A link that counts as ONE song, like youtube.com/watch?v=..."""
        return self.url(name) + f"?v={video_id}"

    def _write_feed(self, name: str, items: list[str]):
        entries = "".join(
            f"<item><title>{n.rsplit('.', 1)[0]}</title><guid>{i}</guid>"
            f'<enclosure url="{self.url(n)}" type="video/webm" length="1"/></item>'
            for i, n in enumerate(items))
        (self.folder / name).write_text(
            '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
            f"<title>{self.PLAYLIST_TITLE}</title><link>{self.base}</link><description>t</description>"
            f"{entries}</channel></rss>", encoding="utf-8")

    def close(self):
        self.httpd.shutdown()


@pytest.fixture(scope="session")
def test_server(tmp_path_factory):
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg is not installed")
    server = TestServer(tmp_path_factory.mktemp("server"))
    yield server
    server.close()
