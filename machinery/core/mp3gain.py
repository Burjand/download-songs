"""
mp3gain.py - changing an MP3's volume without re-encoding it.

An MP3 is a chain of small "frames" of sound (about 26 ms each). Every frame
stores a number, global_gain, that the player uses while decoding: one more
= 1.5 dB louder, one less = 1.5 dB quieter. Changing that number in every
frame changes the volume exactly as a re-encode would, but nothing else in
the sound changes. So:
  - no quality loss,
  - every player plays it (nothing for the player to support),
  - the opposite change restores the original file byte for byte.
This is what the classic tool "mp3gain" does.

Frame layout (MPEG audio, Layer III), only the parts needed here:
    4 bytes   header: version, bitrate, sample rate, mono/stereo...
    2 bytes   CRC (only in "protected" frames; recomputed after a change)
    9-32 bytes "side information", where global_gain sits: one 8-bit value
              per granule and channel, at fixed bit positions
    the sound itself (not touched)
The first frame of most files is an "Info"/"Xing" frame with no sound in it
(it holds the file's length for seeking); it is left alone.
"""

import os
from dataclasses import dataclass
from pathlib import Path

STEP_DB = 1.505  # one global_gain step: 20*log10(2**0.25) dB

_BITRATES = {  # kbit/s by bitrate index, Layer III
    1: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),   # MPEG-1
    2: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160),       # MPEG-2 and 2.5
}
_SAMPLE_RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


class NotAnMp3(ValueError):
    """The file has no MPEG Layer III frames we can change safely."""


@dataclass
class Frame:
    offset: int        # where the frame starts in the file
    length: int        # bytes
    mpeg1: bool        # MPEG-1 (2 granules) or MPEG-2/2.5 (1 granule)
    channels: int      # 1 or 2
    protected: bool    # has a CRC after the header
    key: tuple         # (version, sample rate): the same in every frame of a file

    @property
    def side_info(self) -> int:
        """Where the side information starts."""
        return self.offset + 4 + (2 if self.protected else 0)

    @property
    def side_info_size(self) -> int:
        if self.mpeg1:
            return 17 if self.channels == 1 else 32
        return 9 if self.channels == 1 else 17

    def gain_bits(self) -> list[int]:
        """Bit positions of every global_gain value, counted from side_info."""
        mono = self.channels == 1
        if self.mpeg1:
            # main_data_begin 9, private bits 5/3, scfsi 4 per channel; then
            # per granule and channel 59 bits, global_gain after the first 21
            start = 9 + (5 if mono else 3) + 4 * self.channels
            return [start + (gr * self.channels + ch) * 59 + 21
                    for gr in range(2) for ch in range(self.channels)]
        # MPEG-2/2.5: main_data_begin 8, private bits 1/2; 63 bits per channel
        start = 8 + (1 if mono else 2)
        return [start + ch * 63 + 21 for ch in range(self.channels)]


# ----------------------------------------------------------------------------
# Finding the frames
# ----------------------------------------------------------------------------
def _header(data: bytes, i: int) -> Frame | None:
    """The frame starting at i, or None if there is no valid Layer III header there."""
    if i + 4 > len(data) or data[i] != 0xFF or data[i + 1] & 0xE0 != 0xE0:
        return None
    version = (data[i + 1] >> 3) & 3      # 3 = MPEG-1, 2 = MPEG-2, 0 = MPEG-2.5, 1 = reserved
    layer = (data[i + 1] >> 1) & 3        # 1 = Layer III
    bitrate_index = data[i + 2] >> 4
    rate_index = (data[i + 2] >> 2) & 3
    if version == 1 or layer != 1 or bitrate_index in (0, 15) or rate_index == 3:
        return None  # (bitrate index 0 = "free format": not supported, like most players)
    mpeg1 = version == 3
    bitrate = _BITRATES[1 if mpeg1 else 2][bitrate_index] * 1000
    rate = _SAMPLE_RATES[version][rate_index]
    padding = (data[i + 2] >> 1) & 1
    length = (144 if mpeg1 else 72) * bitrate // rate + padding
    channels = 1 if data[i + 3] >> 6 == 3 else 2
    protected = not data[i + 1] & 1
    return Frame(i, length, mpeg1, channels, protected, (version, rate))


def _audio_range(data: bytes) -> tuple[int, int]:
    """Where the frames are: after the ID3v2 tag, before the ID3v1/APE tags at the end."""
    start = 0
    while data[start:start + 3] == b"ID3" and len(data) >= start + 10:  # (sometimes there are two)
        size = sum(b << (7 * (3 - k)) for k, b in enumerate(data[start + 6:start + 10]))
        start += 10 + size + (10 if data[start + 5] & 0x10 else 0)
    end = len(data)
    if data[end - 128:end - 125] == b"TAG":
        end -= 128
    if data[end - 32:end - 24] == b"APETAGEX":
        size = int.from_bytes(data[end - 20:end - 16], "little")
        end -= size + (32 if data[end - 9] & 0x80 else 0)  # footer + items (+ header if present)
    return start, max(start, end)


def _first_frame(data: bytes, i: int, end: int, key=None) -> Frame | None:
    """The next real frame at or after i: a valid header followed by another
    one where it says the next frame starts (a lone 0xFF byte in other data
    can look like a header; two in a row almost never do)."""
    while i < end - 4:
        i = data.find(b"\xff", i, end - 4)
        if i < 0:
            return None
        frame = _header(data, i)
        if frame is not None and (key is None or frame.key == key):
            after = frame.offset + frame.length
            following = _header(data, after)
            if after == end or (following is not None and following.key == frame.key):
                return frame
        i += 1
    return None


def frames(data: bytes) -> list[Frame]:
    """Every sound frame of the file (the Info/Xing frame excluded)."""
    start, end = _audio_range(data)
    first = _first_frame(data, start, end)
    if first is None:
        raise NotAnMp3("no MPEG Layer III frames found")
    found, frame = [], first
    while frame is not None and frame.offset + frame.length <= end:
        if not (frame is first and _is_info_frame(data, frame)):
            found.append(frame)
        nxt = _header(data, frame.offset + frame.length)
        if nxt is None or nxt.key != first.key:  # damaged spot: look for the next real frame
            nxt = _first_frame(data, frame.offset + frame.length, end, first.key)
        frame = nxt
    if not found:
        raise NotAnMp3("no sound frames found")
    return found


def _is_info_frame(data: bytes, frame: Frame) -> bool:
    xing = frame.side_info + frame.side_info_size
    return (data[xing:xing + 4] in (b"Xing", b"Info")
            or data[frame.offset + 36:frame.offset + 40] == b"VBRI")


# ----------------------------------------------------------------------------
# Reading and changing global_gain
# ----------------------------------------------------------------------------
def _get8(data, byte: int, bit: int) -> int:
    word = (data[byte] << 8) | data[byte + 1]
    return (word >> (8 - bit)) & 0xFF


def _set8(data: bytearray, byte: int, bit: int, value: int) -> None:
    word = (data[byte] << 8) | data[byte + 1]
    mask = 0xFF << (8 - bit)
    word = (word & ~mask & 0xFFFF) | (value << (8 - bit))
    data[byte], data[byte + 1] = word >> 8, word & 0xFF


def _gain_positions(frame: Frame):
    for bits in frame.gain_bits():
        yield frame.side_info + bits // 8, bits % 8


def gain_range(data: bytes, found: list[Frame]) -> tuple[int, int]:
    """The lowest and highest global_gain in the file (each between 0 and 255)."""
    values = [_get8(data, b, bit) for f in found for b, bit in _gain_positions(f)]
    return min(values), max(values)


def crc16(data: bytes, crc: int = 0xFFFF) -> int:
    """The CRC used by MPEG audio frames (polynomial 0x8005, start 0xFFFF)."""
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x8005) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc


def possible_steps(path: Path) -> tuple[int, int]:
    """How many steps the volume can go down and up (as negative, positive)
    before some frame's global_gain would leave 0..255."""
    data = path.read_bytes()
    low, high = gain_range(data, frames(data))
    return -low, 255 - high


def change_volume(path: Path, steps: int, finish=None) -> None:
    """Make the MP3 `steps` x 1.5 dB louder (or quieter if negative), in place.
    finish(file): called on the changed copy just before it replaces the
    original (to update its tags), so both changes land together.
    Raises NotAnMp3, or ValueError if a frame can't go that far."""
    if steps == 0:
        if finish is not None:
            finish(path)
        return
    data = bytearray(path.read_bytes())
    found = frames(data)
    low, high = gain_range(data, found)
    if not (0 <= low + steps and high + steps <= 255):
        raise ValueError(f"the volume can't change by {steps} steps")
    for frame in found:
        for byte, bit in _gain_positions(frame):
            _set8(data, byte, bit, _get8(data, byte, bit) + steps)
        if frame.protected:  # the CRC covers header bytes 2-3 and the side information
            covered = data[frame.offset + 2:frame.offset + 4] + \
                data[frame.side_info:frame.side_info + frame.side_info_size]
            crc = crc16(covered)
            data[frame.offset + 4], data[frame.offset + 5] = crc >> 8, crc & 0xFF
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_bytes(data)
        if finish is not None:
            finish(tmp)
        os.replace(tmp, path)  # the file is replaced all at once: never half-changed
    finally:
        tmp.unlink(missing_ok=True)
