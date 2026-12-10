"""
naming.py - choosing "Artist - Song" from a YouTube video's information.

Most to least reliable:
  1. YouTube's own music data (the "Music" box under official videos and
     everything uploaded by "Artist - Topic" channels)
  2. the video title split at " - ", after removing words about the VIDEO:
     "(Official Music Video)", "[HD]", "(Lyrics)", "(Video Oficial)"...
  3. title = song, channel = artist
"""

import re

# Bracketed chunks that describe the *video*, not the song. Chunks like
# "(Remastered 2011)", "(Live)" or "(feat. X)" describe the song: kept.
JUNK_WORDS = r"official|oficial|video|videoclip|audio|lyrics?|letra|visuali[sz]er|hd|hq|4k|mv|m/v|new song"
JUNK = re.compile(rf"\s*[(\[][^)\]]*\b(?:{JUNK_WORDS})\b[^)\]]*[)\]]", re.IGNORECASE)
# "Artist - Song": a dash WITH spaces around it, so names like "Jay-Z" are not split.
ARTIST_SONG = re.compile(r"\s+[-–—]\s+")  # hyphen, en dash, em dash


def clean(text: str) -> str:
    """Remove the video words and tidy up spaces and stray dashes."""
    text = JUNK.sub("", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip(" -|–—")


def channel_as_artist(info: dict) -> str:
    channel = info.get("channel") or info.get("uploader") or ""
    channel = re.sub(r"\s*-\s*Topic$", "", channel)  # "Artist - Topic" -> "Artist"
    channel = re.sub(r"VEVO$", "", channel)            # "ArtistVEVO"     -> "Artist"
    return channel.strip()


def song_and_artist(info: dict) -> tuple[str, str]:
    """(song, artist) for one video, from yt-dlp's information about it."""
    if info.get("track"):  # YouTube's own music data
        return clean(info["track"]), info.get("artist") or channel_as_artist(info)
    title = clean(info.get("title") or info["id"])
    parts = ARTIST_SONG.split(title, maxsplit=1)
    if len(parts) == 2 and all(parts):
        artist, song = parts
        return song, artist
    return title, channel_as_artist(info)
