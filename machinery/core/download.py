r"""
download.py - downloading with yt-dlp, converting to MP3, naming the files.

yt-dlp is used as a library. Our own steps plug into its pipeline as
"post-processors" that run at fixed moments for every video:

    pre_process  SongNamePP   decide "Artist - Song", skip what we already have
    before_dl    PausePP      a short random pause between downloads
    (yt-dlp downloads, converts to MP3, adds tags and the cover)
    post_process SquareCoverPP  keep the centre square of the cover (Options)
    after_move   SavedPP      the MP3 is in the music folder: count it

Single songs and playlists use separate download records (archives), so a
playlist folder always gets every song, even ones also downloaded alone.
After a playlist, its folder gets a .m3u8 file in YouTube's order
(playlists.py). A "? Artist - Song" line is first turned into a link by
searching YouTube (search.py).
"""

import os
import random
from pathlib import Path
from typing import Callable

import yt_dlp
from yt_dlp.postprocessor import PostProcessor
from yt_dlp.utils import DownloadError

from ..i18n import N, T
from .. import paths
from ..settings import music_dir
from .covers import make_cover_square
from .links import is_search, is_single_song, playlist_key, search_words
from .naming import song_and_artist
from .playlists import playlist_order, write_playlist_file
from .progress import NO_CANCEL, Cancelled, CancelToken, Reporter, Summary
from .search import REASONS, best_match, search_youtube
from .tags import holds_video

SONG_TEMPLATE = "%(nice_name)s.%(ext)s"
# A "/" in the template creates a folder; inside %(...)s fields yt-dlp replaces
# "/" and other characters Windows forbids, so a field can never create one.
PLAYLIST_TEMPLATE = "%(playlist_title,playlist_id|.)s/%(nice_name)s.%(ext)s"


class _RunState:
    """Shared by the yt-dlp hooks of one download run."""
    def __init__(self, settings, rep, cancel, summary, music, n_links):
        self.settings, self.rep, self.cancel, self.summary = settings, rep, cancel, summary
        self.music, self.n_links = music, n_links
        self.link_index = 0
        self.downloads_started = 0

    def relative(self, path: Path):
        """A path as shown in the log: relative to the music folder when inside it."""
        return path.relative_to(self.music) if path.is_relative_to(self.music) else path.name


# ----------------------------------------------------------------------------
# Our steps in yt-dlp's pipeline
# ----------------------------------------------------------------------------
class SongNamePP(PostProcessor):
    """Before downloading: decide the file name and fix the title/artist tags."""
    def __init__(self, state: _RunState):
        super().__init__()
        self.state = state

    def run(self, info):
        st = self.state
        st.cancel.check()
        if self._downloader.in_download_archive(info):
            return [], info  # already downloaded: yt-dlp skips it right after this
        song, artist = song_and_artist(info)
        fmt = st.settings["name_format"]
        name = fmt.format(song=song, artist=artist) if artist else song
        info["track"], info["artist"], info["nice_name"] = song, artist, name
        target = Path(self._downloader.prepare_filename(info)).with_suffix(".mp3")
        if target.exists():
            if holds_video(target, info):
                # Same video already in the music folder (its record was lost):
                # record it, and yt-dlp skips it right after this step. No duplicate,
                # no re-tagging (which would also erase its lyrics).
                self._downloader.record_download_archive(info)
                st.rep.log(T("Already in the music folder: {name} (skipped)", name=target.name), "detail")
                return [], info
            # A DIFFERENT video already took this name -> add this one's ID
            info["nice_name"] = f"{name} [{info['id']}]"
        final = Path(self._downloader.prepare_filename(info)).with_suffix(".mp3")
        self._report_progress(info, final)
        return [], info

    def _report_progress(self, info, final: Path):
        """Link i of n, and song j of m inside a playlist."""
        st = self.state
        text = T("Downloading · link {i} of {n}", i=st.link_index, n=st.n_links)
        frac = (st.link_index - 1) / st.n_links
        j, m = info.get("playlist_index"), info.get("n_entries") or info.get("playlist_count")
        if j and m:
            text += T(" · song {j} of {m}", j=j, m=m)
            frac += (j - 1) / m / st.n_links
        st.rep.task(text, frac)
        st.rep.item(str(st.relative(final)))
        st.rep.file_progress(None)


class PausePP(PostProcessor):
    """Right before each download (except the first): a random pause, so YouTube
    doesn't see a burst of requests. Cancel interrupts the pause immediately."""
    def __init__(self, state: _RunState):
        super().__init__()
        self.state = state

    def run(self, info):
        st = self.state
        if st.downloads_started:
            seconds = random.uniform(st.settings["pause_min"], st.settings["pause_max"])
            st.rep.log(T("Waiting {s:.0f} s (avoids YouTube blocking)", s=seconds), "detail")
            st.rep.file_progress(None, T("waiting {s:.0f} s", s=seconds))
            st.cancel.sleep(seconds)
        st.downloads_started += 1
        return [], info


class SquareCoverPP(PostProcessor):
    """After the cover is embedded: keep its centre square (see covers.py)."""
    def run(self, info):
        try:
            make_cover_square(Path(info["filepath"]))
        except Exception as e:  # a cover problem must never lose the song
            self.report_warning(T("Couldn't make the cover square: {error}", error=e))
        return [], info


class SavedPP(PostProcessor):
    """After the finished MP3 is in the music folder: remember it."""
    def __init__(self, state: _RunState):
        super().__init__()
        self.state = state

    def run(self, info):
        path = Path(info["filepath"])
        self.state.summary.new_files.append(path)
        self.state.summary.counts["downloaded"] += 1
        self.state.rep.log(T("Saved: {name}", name=self.state.relative(path)), "success")
        self.state.rep.file_progress(1.0, T("done"))
        return [], info


# ----------------------------------------------------------------------------
# yt-dlp's messages and progress
# ----------------------------------------------------------------------------
class _YtdlpLogger:
    """Routes yt-dlp's own messages into our log ("under the hood")."""
    def __init__(self, state: _RunState):
        self.state = state

    def _short(self, msg: str) -> str:
        """Full paths are noise in the log: show them relative to the main folder."""
        root = str(self.state.music.parent)
        return msg.replace(root + os.sep, "").replace(root + "/", "")

    def debug(self, msg):
        if not msg.startswith("[debug] "):
            self.state.rep.log(self._short(msg), "detail")

    info = debug

    def warning(self, msg):
        self.state.summary.counts["warnings"] += 1
        self.state.rep.log(T("WARNING: ") + self._short(msg), "warning")

    def error(self, msg):
        self.state.rep.log(self._short(msg), "error")


def _progress_hook(state: _RunState):
    def hook(d):
        state.cancel.check()  # Cancel stops a download immediately; the .part file resumes next time
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            frac = d.get("downloaded_bytes", 0) / total if total else None
            speed = d.get("speed")
            state.rep.file_progress(frac, f"{speed / 1e6:.1f} MB/s" if speed else "")
        elif d["status"] == "finished":
            state.rep.file_progress(1.0, T("converting to MP3"))
    return hook


# ----------------------------------------------------------------------------
# Setting up yt-dlp
# ----------------------------------------------------------------------------
def _ydl_options(state: _RunState, archive: Path, template: str) -> dict:
    return {
        "format": "bestaudio/best",
        "paths": {"home": str(state.music), "temp": str(paths.TEMP_DIR)},  # work files stay in data\temp
        "outtmpl": template,
        "final_ext": "mp3",
        "noplaylist": True,                 # watch?v=...&list=... = one song
        "download_archive": str(archive),
        "writethumbnail": True,             # the song's cover, embedded then deleted
        "allow_playlist_files": False,      # but no playlist cover/info files in the music folder
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "0"},
            {"key": "FFmpegMetadata", "add_metadata": True},
            {"key": "EmbedThumbnail"},
        ],
        "logger": _YtdlpLogger(state),
        "noprogress": True,
        "progress_hooks": [_progress_hook(state)],
    }


def _new_ydl(state: _RunState, archive: Path, template: str, ignore_errors=False):
    opts = _ydl_options(state, archive, template)
    if ignore_errors:
        opts["ignoreerrors"] = "only_download"  # one private/deleted video doesn't stop a playlist
    ydl = yt_dlp.YoutubeDL(opts)
    ydl.add_post_processor(SongNamePP(state), when="pre_process")
    ydl.add_post_processor(PausePP(state), when="before_dl")
    if state.settings["square_covers"]:
        ydl.add_post_processor(SquareCoverPP(), when="post_process")  # runs after EmbedThumbnail
    ydl.add_post_processor(SavedPP(state), when="after_move")
    return ydl


# ----------------------------------------------------------------------------
# The step itself
# ----------------------------------------------------------------------------
def download(links: list[str], settings: dict, rep: Reporter = Reporter(),
             cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
             write_failed_file: bool = True,
             on_found: Callable[[str, str], None] | None = None) -> Summary:
    """Download every link (songs, playlists and "? searches") into the music folder.

    on_found(search, url) is called when a search line's song was downloaded
    (or was already there), so the caller can replace the line by the link."""
    summary = summary or Summary()
    music = music_dir(settings)
    music.mkdir(parents=True, exist_ok=True)
    paths.TEMP_DIR.mkdir(parents=True, exist_ok=True)  # also creates data\ for the records
    state = _RunState(settings, rep, cancel, summary, music, len(links))
    rep.log(N(len(links), "yt-dlp {version} · {n} link · saving to {folder}\\",
              "yt-dlp {version} · {n} links · saving to {folder}\\",
              version=yt_dlp.version.__version__, folder=music.name))
    with _new_ydl(state, paths.ARCHIVE_FILE, SONG_TEMPLATE) as song_ydl:
        for i, url in enumerate(links, start=1):
            cancel.check()
            state.link_index = i
            ok = _download_line(url, i, state, song_ydl, on_found)
            if not ok:
                summary.failed_links.append(url)
                rep.log(T("Failed: {url}", url=url), "error")
    rep.task(T("Downloading · done"), 1.0)
    if write_failed_file:
        paths.FAILED_FILE.write_text("".join(u + "\n" for u in summary.failed_links), encoding="utf-8")
    return summary


def _download_line(line: str, i: int, state: _RunState, song_ydl, on_found) -> bool:
    """One line of the list: a link, or a "? search". True if it worked."""
    if not is_search(line):
        return _download_link(line, i, state, song_ydl)
    url = _search(line, i, state)
    if url is None:
        return False
    ok = _download_link(url, i, state, song_ydl, shown=line)
    if ok and on_found is not None:
        on_found(line, url)
    return ok


def _search(line: str, i: int, state: _RunState) -> str | None:
    """The link of the best YouTube match for a "? Artist - Song" line."""
    rep, words = state.rep, search_words(line)
    rep.task(T("Downloading · link {i} of {n}", i=i, n=state.n_links), (i - 1) / state.n_links)
    rep.item(line)
    rep.log(f"[{i}/{state.n_links}] ({T('search')}) {words}")
    if not words:
        rep.log(T('Empty search: write the song after the "?", e.g.  ? Artist - Song'), "error")
        return None
    try:
        results = search_youtube(words, {"logger": _YtdlpLogger(state), "noprogress": True})
    except DownloadError:
        return None  # yt-dlp already logged why
    choice = best_match(results, words)
    if choice is None:
        rep.log(T('Nothing found on YouTube for "{words}".', words=words), "error")
        return None
    state.summary.counts["searched"] += 1
    rep.log(T('Picked: "{title}" ({channel}), {reason}: {url}', title=choice.title,
              channel=choice.channel or "?", reason=T(REASONS[choice.rank]), url=choice.url), "success")
    return choice.url


def _download_link(url: str, i: int, state: _RunState, song_ydl, shown: str | None = None) -> bool:
    """One link: a single song, or a whole playlist. True if it worked.
    shown: the search line the link came from, if any (already logged)."""
    rep, summary, n = state.rep, state.summary, state.n_links
    single = is_single_song(url)
    if shown is None:
        rep.task(T("Downloading · link {i} of {n}", i=i, n=n), (i - 1) / n)
        rep.item(url)
        rep.log(f"[{i}/{n}] ({T('song') if single else T('PLAYLIST')}) {url}")
    before = summary.counts["downloaded"]
    try:
        if single:
            song_ydl.download([url])
            ok = True
        else:
            paths.PLAYLIST_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
            archive = paths.PLAYLIST_ARCHIVE_DIR / f"{playlist_key(url)}.txt"
            with _new_ydl(state, archive, PLAYLIST_TEMPLATE, ignore_errors=True) as pl_ydl:
                ok = pl_ydl.download([url]) == 0
                _write_playlist_order(url, state, pl_ydl)
    except Cancelled:
        raise
    except DownloadError:
        ok = False  # yt-dlp already logged why
    if ok and summary.counts["downloaded"] == before:
        rep.log(T("Nothing new (already downloaded)."), "detail")
    return ok


def _write_playlist_order(url: str, state: _RunState, pl_ydl) -> None:
    """Write the playlist folder's .m3u8 in YouTube's order (see playlists.py)."""
    state.cancel.check()
    try:
        info = playlist_order(url, {"logger": _YtdlpLogger(state), "noprogress": True})
    except DownloadError:
        return  # yt-dlp already logged why; the songs themselves are fine
    fields = {"playlist_title": info.get("title"), "playlist_id": info.get("id"),
              "nice_name": "x", "ext": "mp3", "id": "x"}
    folder = Path(pl_ydl.prepare_filename(fields)).parent
    if not folder.is_dir():
        return
    written = write_playlist_file(folder, list(info.get("entries") or []))
    if written is not None:
        state.rep.log(T("Playlist order saved: {name}", name=state.relative(written)), "detail")
