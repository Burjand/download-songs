r"""
toolkit_core.py - the engine: download, trim silence, add lyrics.

Used by "songs download.py" (the window) and by the command-line scripts in
this folder. Every long operation:
  - reports what it is doing to a Reporter (the window shows it, the command
    line prints it), and
  - checks a CancelToken at safe points, so Cancel never leaves a broken file.

Pipeline, all inside the music folder:
  download   ->  music\Artist - Song.mp3  (playlists: music\<playlist>\...)
  trim       ->  the same files, silence cut, marked as trimmed
  lyrics     ->  the same files, plain lyrics added
"""

import json
import os
import random
import re
import shutil
import subprocess
import threading
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np
import yt_dlp
from mutagen.id3 import ID3, TXXX, USLT, ID3NoHeaderError
from mutagen.mp3 import MP3
from yt_dlp.postprocessor import PostProcessor
from yt_dlp.utils import DownloadCancelled, DownloadError

from toolkit_lang import N, T
from toolkit_settings import (ARCHIVE_FILE, FAILED_FILE, NOT_FOUND_FILE, PLAYLIST_ARCHIVE_DIR,
                              TEMP_DIR, music_dir)

_NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0  # no console flashes on Windows


# ============================================================================
# Reporting and cancelling
# ============================================================================
class Reporter:
    """Receives progress from the engine. Override what you need.

    log(text, level)       level: "info", "detail" (tool output), "success", "warning", "error"
    task(text, fraction)   the overall line and bar (fraction 0..1, None = unknown)
    item(text)             the song/file being processed now
    file_progress(f, txt)  the current file's bar (None = clear it)
    """
    def log(self, text, level="info"): pass
    def task(self, text, fraction=None): pass
    def item(self, text): pass
    def file_progress(self, fraction, text=""): pass


class ConsoleReporter(Reporter):
    """For the command-line scripts: just print."""
    def log(self, text, level="info"):
        prefix = {"warning": "", "error": "", "success": "  "}.get(level, "")
        print(prefix + text, flush=True)

    def task(self, text, fraction=None):
        print(f"\n== {text}", flush=True)


class Cancelled(DownloadCancelled):
    """Raised at a safe point after Cancel was pressed. yt-dlp lets this
    exception through its download loop instead of swallowing it."""
    def __init__(self):
        super().__init__("Cancelled by the user")


class CancelToken:
    def __init__(self):
        self._event = threading.Event()

    def cancel(self):
        self._event.set()

    def is_set(self) -> bool:
        return self._event.is_set()

    def check(self):
        if self._event.is_set():
            raise Cancelled()

    def sleep(self, seconds: float):
        """Like time.sleep, but Cancel interrupts it immediately."""
        if self._event.wait(seconds):
            raise Cancelled()


NO_CANCEL = CancelToken()  # for callers that never cancel


class Summary:
    """What happened in a run; used for the final status line."""
    def __init__(self):
        self.counts = Counter()
        self.failed_links: list[str] = []
        self.new_files: list[Path] = []

    def _problems(self) -> list[str]:
        c = self.counts
        problems = []
        if self.failed_links:
            problems.append(N(len(self.failed_links), "{n} link failed", "{n} links failed"))
        errors = c["trim_errors"] + c["lyrics_errors"] + c["errors"]
        if errors:
            problems.append(N(errors, "{n} error", "{n} errors"))
        if c["no_sound"]:
            problems.append(N(c["no_sound"], "{n} silent file", "{n} silent files"))
        if c["lyrics_not_found"]:
            problems.append(N(c["lyrics_not_found"], "{n} without lyrics", "{n} without lyrics"))
        if c["warnings"]:
            problems.append(N(c["warnings"], "{n} warning", "{n} warnings"))
        return problems

    def is_clean(self, cancelled=False) -> bool:
        """True when the status line is a plain "Complete!"."""
        return not cancelled and not self._problems()

    def status_text(self, cancelled=False, see: str | None = None) -> str:
        """The final status line, in the current language. see: where to read
        the details ("see log" in the window, "see above" on the command line)."""
        if cancelled:
            return T("Cancelled. Run it again to continue where it stopped.")
        problems = self._problems()
        if not problems:
            return T("Complete!")
        return T("Complete: {problems} ({see})", problems=", ".join(problems),
                 see=see or T("see log"))


def run_quiet(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, check=True, creationflags=_NO_WINDOW)


# ============================================================================
# DOWNLOAD
# ============================================================================
# Bracketed chunks that describe the *video*, not the song:
# "(Official Music Video)", "[HD]", "(Lyrics)", "(Video Oficial)", "(Letra)", ...
# Chunks like "(Remastered 2011)", "(Live)", "(feat. X)" are kept on purpose.
JUNK_WORDS = r"official|oficial|video|videoclip|audio|lyrics?|letra|visuali[sz]er|hd|hq|4k|mv|m/v|new song"
JUNK = re.compile(rf"\s*[(\[][^)\]]*\b(?:{JUNK_WORDS})\b[^)\]]*[)\]]", re.IGNORECASE)
# "Artist - Song": a dash WITH spaces around it, so names like "Jay-Z" are not split.
ARTIST_SONG = re.compile(r"\s+[-–—]\s+")  # hyphen, en dash, em dash
VIDEO_PATHS = ("/shorts/", "/live/", "/embed/")
SONG_TEMPLATE = "%(nice_name)s.%(ext)s"
# A "/" in the template creates a folder; inside %(...)s fields yt-dlp replaces
# "/" and other characters Windows forbids, so a field can never create one.
PLAYLIST_TEMPLATE = "%(playlist_title,playlist_id|.)s/%(nice_name)s.%(ext)s"


def clean(text: str) -> str:
    text = JUNK.sub("", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip(" -|–—")


def channel_as_artist(info: dict) -> str:
    channel = info.get("channel") or info.get("uploader") or ""
    channel = re.sub(r"\s*-\s*Topic$", "", channel)  # "Queen - Topic" -> "Queen"
    channel = re.sub(r"VEVO$", "", channel)            # "AdeleVEVO"    -> "Adele"
    return channel.strip()


def song_and_artist(info: dict) -> tuple[str, str]:
    """(song, artist) for one video, from most to least reliable source."""
    if info.get("track"):  # YouTube's own music data
        return clean(info["track"]), info.get("artist") or channel_as_artist(info)
    title = clean(info.get("title") or info["id"])
    parts = ARTIST_SONG.split(title, maxsplit=1)
    if len(parts) == 2 and all(parts):
        artist, song = parts
        return song, artist
    return title, channel_as_artist(info)


def is_single_song(url: str) -> bool:
    """True if the link points at one video. watch?v=...&list=... (a song opened
    inside a playlist or a Mix) is ONE song; playlist?list=..., albums and
    channels are collections."""
    parts = urlparse(url)
    return ("v" in parse_qs(parts.query)
            or parts.netloc.endswith("youtu.be")
            or parts.path.startswith(VIDEO_PATHS))


def playlist_key(url: str) -> str:
    parts = urlparse(url)
    key = parse_qs(parts.query).get("list", [""])[0] or parts.netloc + parts.path
    return re.sub(r"[^A-Za-z0-9_-]+", "_", key).strip("_")


def read_links(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()  # -sig: Notepad's BOM
    links = [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]
    return [ln if "://" in ln else "https://" + ln for ln in links]


def add_link_to_file(url: str, path: Path) -> bool:
    """Append url to the links file unless it's already there."""
    existing = read_links(path) if path.exists() else []
    if url in existing:
        return False
    text = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    with path.open("a", encoding="utf-8") as f:
        f.write(("" if text.endswith("\n") or not text else "\n") + url + "\n")
    return True


class _RunState:
    """Shared between the yt-dlp hooks of one download run."""
    def __init__(self, settings, rep, cancel, summary, music, n_links):
        self.settings, self.rep, self.cancel, self.summary = settings, rep, cancel, summary
        self.music, self.n_links = music, n_links
        self.link_index = 0
        self.downloads_started = 0


def _holds_video(path: Path, info: dict) -> bool:
    """Does this MP3 already contain that video? yt-dlp stores the video's web
    address inside every MP3 it makes (tags "purl" and "comment")."""
    try:
        tags = ID3(path)
    except Exception:
        return False
    stored = [t for f in tags.getall("TXXX:purl") for t in f.text]
    stored += [t for f in tags.getall("COMM") for t in f.text]
    return any(t == info.get("webpage_url") or info["id"] in t for t in stored)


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
            if _holds_video(target, info):
                # Same video already in the music folder (its archive entry was lost):
                # record it, and yt-dlp skips it right after this step. No duplicate,
                # no re-tagging (which would also erase its lyrics).
                self._downloader.record_download_archive(info)
                st.rep.log(T("Already in the music folder: {name} (skipped)", name=target.name), "detail")
                return [], info
            # A DIFFERENT video already took this name -> add this one's ID
            info["nice_name"] = f"{name} [{info['id']}]"
        final = Path(self._downloader.prepare_filename(info)).with_suffix(".mp3")
        rel = final.relative_to(st.music) if final.is_relative_to(st.music) else final.name
        # progress: link i of n, and song j of m inside a playlist
        text = T("Downloading · link {i} of {n}", i=st.link_index, n=st.n_links)
        frac = (st.link_index - 1) / st.n_links
        j, m = info.get("playlist_index"), info.get("n_entries") or info.get("playlist_count")
        if j and m:
            text += T(" · song {j} of {m}", j=j, m=m)
            frac += (j - 1) / m / st.n_links
        st.rep.task(text, frac)
        st.rep.item(str(rel))
        st.rep.file_progress(None)
        return [], info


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


class SavedPP(PostProcessor):
    """After the finished MP3 is in the music folder: remember it."""
    def __init__(self, state: _RunState):
        super().__init__()
        self.state = state

    def run(self, info):
        path = Path(info["filepath"])
        self.state.summary.new_files.append(path)
        self.state.summary.counts["downloaded"] += 1
        rel = path.relative_to(self.state.music) if path.is_relative_to(self.state.music) else path.name
        self.state.rep.log(T("Saved: {name}", name=rel), "success")
        self.state.rep.file_progress(1.0, T("done"))
        return [], info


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


def _ydl_options(state: _RunState, archive: Path, template: str) -> dict:
    return {
        "format": "bestaudio/best",
        "paths": {"home": str(state.music), "temp": str(TEMP_DIR)},  # work files stay in machinery\temp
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
    ydl.add_post_processor(SavedPP(state), when="after_move")
    return ydl


def download(links: list[str], settings: dict, rep: Reporter = Reporter(),
             cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
             write_failed_file: bool = True) -> Summary:
    """Download every link (songs and playlists) into the music folder."""
    summary = summary or Summary()
    music = music_dir(settings)
    music.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    state = _RunState(settings, rep, cancel, summary, music, len(links))
    rep.log(N(len(links), "yt-dlp {version} · {n} link · saving to {folder}\\",
              "yt-dlp {version} · {n} links · saving to {folder}\\",
              version=yt_dlp.version.__version__, folder=music.name))
    with _new_ydl(state, ARCHIVE_FILE, SONG_TEMPLATE) as song_ydl:
        for i, url in enumerate(links, start=1):
            cancel.check()
            state.link_index = i
            single = is_single_song(url)
            rep.task(T("Downloading · link {i} of {n}", i=i, n=len(links)), (i - 1) / len(links))
            rep.item(url)
            rep.log(f"[{i}/{len(links)}] ({T('song') if single else T('PLAYLIST')}) {url}")
            before = summary.counts["downloaded"]
            try:
                if single:
                    song_ydl.download([url])
                    ok = True
                else:
                    PLAYLIST_ARCHIVE_DIR.mkdir(exist_ok=True)
                    archive = PLAYLIST_ARCHIVE_DIR / f"{playlist_key(url)}.txt"
                    with _new_ydl(state, archive, PLAYLIST_TEMPLATE, ignore_errors=True) as pl_ydl:
                        ok = pl_ydl.download([url]) == 0
            except Cancelled:
                raise
            except DownloadError:
                ok = False  # yt-dlp already logged why
            if not ok:
                summary.failed_links.append(url)
                rep.log(T("Failed: {url}", url=url), "error")
            elif summary.counts["downloaded"] == before:
                rep.log(T("Nothing new (already downloaded)."), "detail")
    rep.task(T("Downloading · done"), 1.0)
    if write_failed_file:
        FAILED_FILE.write_text("".join(u + "\n" for u in summary.failed_links), encoding="utf-8")
    return summary


# ============================================================================
# TRIM SILENCE
# ============================================================================
ANALYSIS_RATE = 22050  # Hz; loudness detection doesn't need full bandwidth
WINDOW = 0.010         # seconds per loudness window
MIN_TRIM = 0.25        # skip files where less than this would be removed
TRIM_MARK = "SilenceTrimmed"  # TXXX tag written after a file is processed


def decode_pcm(path: Path) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0",
           "-ac", "2", "-ar", str(ANALYSIS_RATE), "-f", "f32le", "-"]
    raw = run_quiet(cmd).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def find_sound(samples: np.ndarray, threshold_db: float) -> tuple[float, float] | None:
    hop = int(ANALYSIS_RATE * WINDOW)
    n = len(samples) // hop
    if n == 0:
        return None
    windows = samples[: n * hop].reshape(n, hop, 2).astype(np.float64)
    level_db = 10 * np.log10((windows ** 2).mean(axis=(1, 2)) + 1e-12)
    loud = np.flatnonzero(level_db > threshold_db)
    if loud.size == 0:
        return None
    return loud[0] * WINDOW, (loud[-1] + 1) * WINDOW


def _read_tags(path: Path) -> ID3:
    try:
        return ID3(path)
    except ID3NoHeaderError:
        return ID3()


def is_marked_trimmed(path: Path) -> bool:
    return bool(_read_tags(path).getall(f"TXXX:{TRIM_MARK}"))


def _mark_trimmed(tags: ID3, settings_text: str):
    tags.setall(f"TXXX:{TRIM_MARK}", [TXXX(encoding=3, desc=TRIM_MARK, text=settings_text)])


def cut(src: Path, dst: Path, start: float, end: float, mark: str | None) -> None:
    """Keep [start, end] without re-encoding. -ss/-to go BEFORE -i: after -i,
    ffmpeg drops the cover art. ffmpeg also drops the lyrics, so they are read
    first and put back. Written to a temp file and swapped in at once."""
    lyrics = _read_tags(src).getall("USLT")
    tmp = dst.with_name(dst.name + ".tmp")
    run_quiet(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
               "-i", str(src), "-map", "0", "-c", "copy", "-map_metadata", "0",
               "-id3v2_version", "3", "-f", "mp3", str(tmp)])
    tags = _read_tags(tmp)
    if lyrics:
        tags.setall("USLT", lyrics)
    if mark:
        _mark_trimmed(tags, mark)
    tags.save(tmp, v2_version=3)
    os.replace(tmp, dst)


def trim(files: list[Path] | None, settings: dict, rep: Reporter = Reporter(),
         cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
         base: Path | None = None, output: Path | None = None, dry_run: bool = False,
         redo: bool = False) -> Summary:
    """Trim silence at both ends.

    files=None -> every MP3 in the music folder (subfolders included).
    In place by default: files already marked as trimmed are skipped instantly.
    output=<folder> -> write copies there instead (command-line option)."""
    summary = summary or Summary()
    base = base or music_dir(settings)
    if files is None:
        files = sorted(base.rglob("*.mp3")) if base.exists() else []
        if output is not None and output.resolve().is_relative_to(base.resolve()):
            files = [f for f in files if not f.resolve().is_relative_to(output.resolve())]
    threshold = settings["silence_threshold_db"]
    before, after = settings["keep_before"], settings["keep_after"]
    mark = f"threshold={threshold} keep={before}/{after}"
    rep.log(N(len(files),
              "Trimming silence: {n} file, threshold {threshold} dBFS, "
              "keeping {before} s before / {after} s after the sound",
              "Trimming silence: {n} files, threshold {threshold} dBFS, "
              "keeping {before} s before / {after} s after the sound",
              threshold=threshold, before=before, after=after)
            + (T(" (DRY RUN)") if dry_run else ""))
    for i, src in enumerate(files, start=1):
        cancel.check()  # between files only: a file being written is always finished
        rel = src.relative_to(base) if src.is_relative_to(base) else Path(src.name)
        dst = (output / rel) if output else src
        rep.task(T("Trimming silence · file {i} of {n}", i=i, n=len(files)), (i - 1) / max(len(files), 1))
        rep.item(str(rel))
        rep.file_progress(None)
        try:
            if output is None and not redo and is_marked_trimmed(src):
                summary.counts["already_trimmed"] += 1
                continue
            if output is not None and dst.exists():
                summary.counts["already_trimmed"] += 1
                continue
            samples = decode_pcm(src)
            duration = len(samples) / ANALYSIS_RATE
            sound = find_sound(samples, threshold)
            if sound is None:
                rep.log(T("{name}: no sound above {threshold} dBFS, skipped (broken download?)",
                          name=rel, threshold=threshold), "warning")
                summary.counts["no_sound"] += 1
                continue
            start = max(0.0, sound[0] - before)
            end = min(duration, sound[1] + after)
            cut_start, cut_end = start, duration - end
            if cut_start + cut_end < MIN_TRIM:
                summary.counts["untouched"] += 1
                if not dry_run:
                    if output is not None:
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, dst)
                    tags = _read_tags(dst)
                    _mark_trimmed(tags, mark)
                    tags.save(dst, v2_version=3)
                rep.log(T("{name}: nothing to trim", name=rel), "detail")
                continue
            msg = T("-{start:.2f}s start, -{end:.2f}s end ({old:.1f}s -> {new:.1f}s)",
                    start=cut_start, end=cut_end, old=duration, new=end - start)
            if not dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                cut(src, dst, start, end, mark)
            summary.counts["trimmed"] += 1
            rep.log(T("{name}: would trim {what}" if dry_run else "{name}: trimmed {what}",
                      name=rel, what=msg), "success")
        except (subprocess.CalledProcessError, OSError) as e:
            err = e.stderr.decode(errors="replace").strip() if getattr(e, "stderr", None) else str(e)
            rep.log(T("{name}: ERROR {error}", name=rel, error=err), "error")
            summary.counts["trim_errors"] += 1
    c = summary.counts
    rep.log(T("Trimming done: {trimmed} trimmed, {untouched} had no silence, "
              "{already} already done, {silent} silent, {errors} errors",
              trimmed=c["trimmed"], untouched=c["untouched"], already=c["already_trimmed"],
              silent=c["no_sound"], errors=c["trim_errors"]))
    rep.task(T("Trimming silence · done"), 1.0)
    return summary


# ============================================================================
# LYRICS (from LRCLIB, lrclib.net: free, no account, no API key)
# ============================================================================
API = "https://lrclib.net/api"
USER_AGENT = "Canciones-descargadas-toolkit/2.0 (personal app; uses https://lrclib.net)"
API_PAUSE = 0.3
INSTRUMENTAL_TEXT = "[Instrumental]"

# Songs to look up under ANOTHER artist/title (covers whose performer isn't in
# the lyrics database):  "file name.mp3": ("artist to look up", "title to look up"),
LOOKUP_AS = {
    "RichaadEB - Devil Trigger (Metal Cover) ft. Lollia & Little V.mp3":
        ("Casey Edwards", "Devil Trigger"),
}

BRACKETS = re.compile(r"\s*[(\[][^)\]]*[)\]]")
FEATURING = re.compile(r"\s+(?:ft\.?|feat\.?|featuring)\s.*$", re.I)
ARTIST_SPLIT = re.compile(r"\s*(?:,|&| x | feat\.? | ft\.? )\s*", re.I)


def existing_lyrics(tags: ID3) -> str:
    frames = tags.getall("USLT")
    return frames[0].text.strip() if frames else ""


def write_lyrics(path: Path, tags: ID3, text: str) -> None:
    tags.delall("USLT")  # one frame: some players only read the first
    # lang "eng" + empty description = what most taggers write and players expect
    tags.add(USLT(encoding=3, lang="eng", desc="", text=text))
    tags.save(path, v2_version=3)  # v2.3: best compatibility; text stored as UTF-16


def _tag_text(tags: ID3, frame_id: str) -> str:
    frame = tags.get(frame_id)
    return ", ".join(str(v) for v in frame.text).strip() if frame else ""


def song_info(path: Path, tags: ID3) -> tuple[str, str, int]:
    artist, title = _tag_text(tags, "TPE1"), _tag_text(tags, "TIT2")
    if not (artist and title) and " - " in path.stem:
        artist, title = path.stem.split(" - ", 1)
    if path.name in LOOKUP_AS:
        artist, title = LOOKUP_AS[path.name]
    return artist, title, round(MP3(path).info.length)


def candidates(artist: str, title: str) -> list[tuple[str, str]]:
    clean_title = FEATURING.sub("", BRACKETS.sub("", title)).strip() or title
    first_artist = ARTIST_SPLIT.split(artist)[0].strip() or artist
    out = []
    for pair in [(artist, title), (artist, clean_title), (first_artist, clean_title)]:
        if pair not in out:
            out.append(pair)
    return out


def api_get(endpoint: str, cancel: CancelToken = NO_CANCEL, **params):
    """GET an LRCLIB endpoint: parsed JSON, or None for 404. Network problems raise."""
    url = f"{API}/{endpoint}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    cancel.sleep(API_PAUSE)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def same_song(artist: str, title: str, record: dict) -> bool:
    a, t = normalize(artist), normalize(title)
    rec_t = normalize(BRACKETS.sub("", record.get("trackName", "")))
    return bool(a and t) and a in normalize(record.get("artistName", "")) and t == rec_t


def plain_text(record: dict) -> str | None:
    if record.get("instrumental"):
        return INSTRUMENTAL_TEXT
    if (record.get("plainLyrics") or "").strip():
        return record["plainLyrics"].strip()
    synced = record.get("syncedLyrics") or ""
    lines = [re.sub(r"^(\[\d+:\d+(?:\.\d+)?\])+\s*", "", ln) for ln in synced.splitlines()]
    return "\n".join(lines).strip() or None


def find_lyrics(artist: str, title: str, duration: int,
                cancel: CancelToken = NO_CANCEL) -> tuple[str, str] | None:
    """(lyrics, what matched) or None. Exact version first, then any version of
    that artist/title, then a fuzzy search accepted only if both really match."""
    for a, t in candidates(artist, title):
        for params in ({"duration": duration}, {}):
            record = api_get("get", cancel, artist_name=a, track_name=t, **params)
            if record and (text := plain_text(record)):
                return text, f"{record['artistName']} - {record['trackName']}"
    a, t = candidates(artist, title)[-1]
    results = api_get("search", cancel, artist_name=a, track_name=t) or []
    good = [r for r in results if same_song(a, t, r) and plain_text(r)]
    if good:
        best = min(good, key=lambda r: abs((r.get("duration") or 0) - duration))
        return plain_text(best), T("{artist} - {title} (search)",
                                   artist=best["artistName"], title=best["trackName"])
    return None


def add_lyrics(files: list[Path] | None, settings: dict, rep: Reporter = Reporter(),
               cancel: CancelToken = NO_CANCEL, summary: Summary | None = None,
               base: Path | None = None, redo: bool | None = None, dry_run: bool = False,
               write_not_found_file: bool = True) -> Summary:
    """Add plain lyrics to songs that don't have them (or to all, with redo)."""
    summary = summary or Summary()
    base = base or music_dir(settings)
    redo = settings["replace_existing_lyrics"] if redo is None else redo
    if files is None:
        files = sorted(base.rglob("*.mp3")) if base.exists() else []
    rep.log(N(len(files), "Lyrics: checking {n} file on LRCLIB", "Lyrics: checking {n} files on LRCLIB")
            + (T(" (DRY RUN)") if dry_run else ""))
    not_found = []
    for i, path in enumerate(files, start=1):
        cancel.check()
        rel = path.relative_to(base) if path.is_relative_to(base) else Path(path.name)
        rep.task(T("Adding lyrics · file {i} of {n}", i=i, n=len(files)), (i - 1) / max(len(files), 1))
        rep.item(str(rel))
        rep.file_progress(None)
        try:
            tags = _read_tags(path)
            if existing_lyrics(tags) and not redo:
                summary.counts["lyrics_already"] += 1
                continue
            artist, title, duration = song_info(path, tags)
            if not (artist and title):
                rep.log(T("{name}: no artist/title, skipped", name=rel), "warning")
                summary.counts["lyrics_not_found"] += 1
                continue
            found = find_lyrics(artist, title, duration, cancel)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
            rep.log(T("{name}: ERROR contacting LRCLIB ({error}); will retry next run",
                      name=rel, error=e), "error")
            summary.counts["lyrics_errors"] += 1
            continue
        if found is None:
            rep.log(T("{name}: lyrics not found (looked up: {artist} - {title})",
                      name=rel, artist=artist, title=title), "warning")
            not_found.append(f"{rel}\t" + T("(looked up: {artist} - {title})", artist=artist, title=title))
            summary.counts["lyrics_not_found"] += 1
            continue
        text, match = found
        if not dry_run:
            write_lyrics(path, tags, text)
        if text == INSTRUMENTAL_TEXT:
            summary.counts["instrumental"] += 1
            rep.log(T("{name}: instrumental (match: {match})", name=rel, match=match), "detail")
        else:
            summary.counts["lyrics_added"] += 1
            n = len(text.splitlines())
            if dry_run:
                line = N(n, "{name}: would add, {n} line (match: {match})",
                         "{name}: would add, {n} lines (match: {match})", name=rel, match=match)
            else:
                line = N(n, "{name}: lyrics added, {n} line (match: {match})",
                         "{name}: lyrics added, {n} lines (match: {match})", name=rel, match=match)
            rep.log(line, "success")
    if write_not_found_file and not dry_run:
        NOT_FOUND_FILE.write_text("".join(n + "\n" for n in not_found), encoding="utf-8")
    c = summary.counts
    rep.log(T("Lyrics done: {added} added, {instrumental} instrumental, "
              "{already} already had lyrics, {not_found} not found, {errors} errors",
              added=c["lyrics_added"], instrumental=c["instrumental"], already=c["lyrics_already"],
              not_found=c["lyrics_not_found"], errors=c["lyrics_errors"]))
    rep.task(T("Adding lyrics · done"), 1.0)
    return summary


# ============================================================================
# Maintenance
# ============================================================================
def update_ytdlp(rep: Reporter = Reporter()) -> bool:
    """python -m pip install -U "yt-dlp[default]", output streamed to the log."""
    import sys
    cmd = [sys.executable, "-m", "pip", "install", "-U", "yt-dlp[default]"]
    rep.log(T("Running: {command}", command='python -m pip install -U "yt-dlp[default]"'))
    rep.task(T("Updating yt-dlp"), None)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            creationflags=_NO_WINDOW)
    for line in proc.stdout:
        if line.strip():
            rep.log(line.rstrip(), "detail")
    ok = proc.wait() == 0
    rep.log(T("yt-dlp updated. Close and reopen the app to use the new version.") if ok
            else T("Update failed (see above)."), "success" if ok else "error")
    rep.task(T("Updating yt-dlp · done"), 1.0)
    return ok
