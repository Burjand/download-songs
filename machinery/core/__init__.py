r"""
core - the engine: download, trim silence, add lyrics. No window code here.

Pipeline, all inside the music folder:
    download  ->  music\Artist - Song.mp3   (playlists: music\<playlist>\...)
    trim      ->  the same files, silence cut, marked as trimmed
    lyrics    ->  the same files, plain lyrics added

Every long operation reports what it is doing to a Reporter (the window shows
it, the command line prints it) and checks a CancelToken at safe points, so
Cancel never leaves a broken file.

Modules:
    progress.py   Reporter, CancelToken, Summary: how the engine talks to callers
    links.py      reading links.txt; song link or playlist link?
    naming.py     choosing "Artist - Song" from a video's information
    tags.py       reading and writing the information stored inside MP3s
    download.py   yt-dlp: downloading, converting, naming
    trim.py       finding and cutting the silence
    lrclib.py     talking to the lyrics database (LRCLIB)
    lyrics.py     finding the right lyrics and storing them
    rename.py     fixing wrong song names (python -m machinery fix-names)
    update.py     updating yt-dlp

Needs yt-dlp, mutagen and numpy: import it only after requirements.py has
checked they are installed.
"""

from .download import download
from .links import add_link_to_file, read_links
from .lyrics import add_lyrics
from .progress import Cancelled, CancelToken, ConsoleReporter, Reporter, Summary
from .trim import trim
from .update import update_ytdlp

__all__ = [
    "download", "trim", "add_lyrics", "update_ytdlp",
    "read_links", "add_link_to_file",
    "Reporter", "ConsoleReporter", "CancelToken", "Cancelled", "Summary",
]
