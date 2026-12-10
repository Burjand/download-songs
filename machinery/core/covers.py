"""
covers.py - square song covers.

The cover yt-dlp puts inside each MP3 is the video's thumbnail, which is
16:9, so phones show it with bars or crop it oddly. Most music thumbnails
are a square album cover with bars at its sides, so keeping the centre
square gives a clean cover. Only the picture inside the MP3 changes; the
sound is not touched.
"""

import struct
from pathlib import Path

from mutagen.id3 import APIC

from ..processes import run_quiet
from .tags import read_tags

MISSING, SQUARE, WIDE, UNKNOWN = "missing", "square", "wide", "unknown"
SQUARE_ENOUGH = 0.02  # sides within 2 % of each other count as square


# ----------------------------------------------------------------------------
# Looking at the picture
# ----------------------------------------------------------------------------
def image_size(data: bytes) -> tuple[int, int] | None:
    """(width, height) of a JPEG, PNG or WebP picture, read from its header."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X" and len(data) >= 30:
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8 " and len(data) >= 30:
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L" and len(data) >= 25:
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        return None
    if data[:2] == b"\xff\xd8":  # JPEG: walk the segments until a "start of frame"
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                return None
            marker = data[i + 1]
            if marker == 0xFF:  # padding
                i += 1
                continue
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:  # segments without a length
                i += 2
                continue
            length = struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + length
    return None


def front_cover(tags) -> APIC | None:
    """The song's cover picture (the "front cover" one if there are several)."""
    pictures = tags.getall("APIC")
    return next((p for p in pictures if p.type == 3), pictures[0] if pictures else None)


def cover_state(tags) -> str:
    """MISSING, SQUARE, WIDE (or tall) or UNKNOWN (a picture we can't measure)."""
    picture = front_cover(tags)
    if picture is None or not picture.data:
        return MISSING
    size = image_size(picture.data)
    if size is None or min(size) == 0:
        return UNKNOWN
    w, h = size
    return SQUARE if abs(w - h) <= SQUARE_ENOUGH * max(w, h) else WIDE


# ----------------------------------------------------------------------------
# Making it square
# ----------------------------------------------------------------------------
def square_image(data: bytes) -> bytes:
    """The centre square of a picture, as a JPEG (ffmpeg does the work)."""
    w, h = image_size(data) or (0, 0)
    side = min(w, h)
    crop = f"crop={side}:{side}" if side else "crop=min(iw\\,ih):min(iw\\,ih)"
    return run_quiet(["ffmpeg", "-v", "error", "-i", "pipe:0", "-vf", crop, "-frames:v", "1",
                      "-pix_fmt", "yuvj420p", "-q:v", "2", "-f", "image2pipe", "-c:v", "mjpeg", "pipe:1"],
                     input=data).stdout


def make_cover_square(path: Path) -> bool:
    """Replace the MP3's cover by its centre square. False if there was
    nothing to do (no cover, already square, or a picture we can't read)."""
    tags = read_tags(path)
    if cover_state(tags) != WIDE:
        return False
    picture = front_cover(tags)
    picture.data = square_image(picture.data)
    picture.mime = "image/jpeg"
    tags.save(path, v2_version=3)
    return True
