"""
search.py - choosing which YouTube video a "? Artist - Song" line means.

YouTube's top result is often the music video, with intros, dialogue or
scenes that don't belong in an MP3. So the first few results are ranked
by what their title says, and YouTube's own order only breaks ties:

    1. "Artist - Topic" channels: YouTube's official audio-only uploads
    2. titles saying audio / HQ / lyrics / letra (usually just the song)
    3. everything else
    4. official music videos (often have intros and extra scenes)
    5. live versions, covers, karaoke, remixes, slowed, 8D...  (unless the
       search itself asks for one, e.g. "? Artist - Song live")
    6. results that don't seem to be the song searched for, very long
       videos (compilations, "1 hour" loops) and live streams
"""

import re
import unicodedata
from dataclasses import dataclass

RESULTS = 8          # how many of YouTube's results are considered
MAX_MINUTES = 15     # longer videos are compilations or loops, not one song

GOOD_WORDS = ("audio", "hq", "lyrics", "lyric", "letra", "letras", "con letra")
VIDEO_WORDS = ("official video", "official music video", "music video", "video oficial",
               "videoclip", "video clip", "official mv", "mv")
OTHER_VERSION_WORDS = ("live", "en vivo", "en directo", "concert", "concierto", "cover",
                       "karaoke", "instrumental", "remix", "8d", "slowed", "sped up",
                       "reverb", "nightcore", "reaction", "acoustic", "acustico",
                       "piano version", "tutorial", "bass boosted", "1 hour", "loop")

TOPIC, GOOD, NEUTRAL, VIDEO, OTHER_VERSION, UNLIKELY = range(6)
REASONS = {  # why a result was picked (English keys, translated where shown)
    TOPIC: "official audio from the artist's Topic channel",
    GOOD: "its title says audio or lyrics",
    NEUTRAL: "best remaining match",
    VIDEO: "best remaining match",
    OTHER_VERSION: "best remaining match",
    UNLIKELY: "best remaining match",
}


@dataclass
class Choice:
    url: str
    title: str
    channel: str
    rank: int  # TOPIC, GOOD...: the reason it was picked is REASONS[rank]


def _plain(text: str) -> str:
    """Lowercase, no accents: "Acústico" and "acustico" compare equal."""
    text = unicodedata.normalize("NFKD", text or "").lower()
    return "".join(c for c in text if not unicodedata.combining(c))


def _has_any(text: str, words) -> bool:
    return any(re.search(rf"(?<![\w]){re.escape(w)}(?![\w])", text) for w in words)


def _words(text: str) -> set[str]:
    return set(re.findall(r"\w+", _plain(text)))


def rank(result: dict, query: str) -> int:
    """How well one search result fits (lower = better)."""
    title, channel = _plain(result.get("title", "")), _plain(result.get("channel") or result.get("uploader") or "")
    wanted = _words(query)
    found = _words(title) | _words(channel)
    seconds = result.get("duration") or 0
    if (wanted and len(wanted & found) < len(wanted) / 2      # not the song searched for
            or seconds > MAX_MINUTES * 60
            or result.get("live_status") in ("is_live", "is_upcoming")):
        return UNLIKELY
    asked = _plain(query)
    if _has_any(title, [w for w in OTHER_VERSION_WORDS if not _has_any(asked, [w])]):
        return OTHER_VERSION
    if channel.endswith(" - topic"):
        return TOPIC
    if _has_any(title, GOOD_WORDS):
        return GOOD
    if _has_any(title, VIDEO_WORDS):
        return VIDEO
    return NEUTRAL


def best_match(results: list[dict], query: str) -> Choice | None:
    """The best of YouTube's first RESULTS results; ties keep YouTube's order."""
    usable = [r for r in results[:RESULTS] if r and r.get("url")]
    if not usable:
        return None
    ranked = sorted(enumerate(usable), key=lambda ir: (rank(ir[1], query), ir[0]))
    best = ranked[0][1]
    return Choice(best["url"], best.get("title") or "", best.get("channel") or best.get("uploader") or "",
                  rank(best, query))


def search_youtube(query: str, ydl_options: dict) -> list[dict]:
    """YouTube's first results for query (only their information, nothing is downloaded)."""
    import yt_dlp
    opts = dict(ydl_options, extract_flat="in_playlist", skip_download=True)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"ytsearch{RESULTS}:{query}", download=False)
    return list((info or {}).get("entries") or [])
