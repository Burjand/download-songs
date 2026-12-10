r"""
playlists.py - a playlist file (.m3u8) in each playlist folder, in YouTube's order.

Music players sort a folder's songs by file name, so the order the playlist
has on YouTube is lost. Each playlist folder therefore also gets
"<folder name>.m3u8": a small text file listing its songs in YouTube's
order. Players (Musicolet included) can import it as a playlist.

File names inside it are relative ("Artist - Song.mp3", no C:\...), so it
keeps working when the folder is copied to a phone.
"""

from pathlib import Path

from mutagen.mp3 import MP3

from .links import video_id
from .tags import read_tags, source_links, tag_text


def playlist_order(url: str, ydl_options: dict) -> dict:
    """The playlist's title, id and entries in YouTube's order: only their
    information (one quick request), nothing is downloaded."""
    import yt_dlp
    opts = dict(ydl_options, extract_flat="in_playlist", skip_download=True)
    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.extract_info(url, download=False) or {}


def _same_video(entry: dict, links: set[str]) -> bool:
    """Is this playlist entry the video a file was made from?"""
    url, vid = entry.get("url") or "", entry.get("id")
    return url in links or (vid is not None and any(video_id(link) == vid for link in links))


def write_playlist_file(folder: Path, entries: list[dict]) -> Path | None:
    """Write folder/<folder name>.m3u8: the songs in the order of `entries`,
    then any other songs of the folder (removed from the playlist on YouTube,
    say) by name. None if the folder has no songs."""
    files = sorted(folder.glob("*.mp3"))
    if not files:
        return None
    links = {f: source_links(read_tags(f)) for f in files}
    ordered = []
    for entry in entries:
        match = next((f for f in files if entry and _same_video(entry, links[f])), None)
        if match is not None and match not in ordered:
            ordered.append(match)
    ordered += [f for f in files if f not in ordered]
    lines = ["#EXTM3U"]
    for f in ordered:
        tags = read_tags(f)
        artist, title = tag_text(tags, "TPE1"), tag_text(tags, "TIT2")
        shown = f"{artist} - {title}" if artist and title else f.stem
        try:
            seconds = round(MP3(f).info.length)
        except Exception:
            seconds = -1  # "length unknown" in the M3U format
        lines += [f"#EXTINF:{seconds},{shown}", f.name]
    path = folder / f"{folder.name}.m3u8"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
