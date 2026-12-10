r"""
core - the engine: download, trim silence, even volume, add lyrics. No window code here.

Pipeline, all inside the music folder:
    download     ->  music\Artist - Song.mp3   (playlists: music\<playlist>\...)
    trim         ->  the same files, silence cut, marked as trimmed
    even_volume  ->  the same files, all about equally loud, marked
    lyrics       ->  the same files, plain lyrics added
check_library reports what still needs doing (and finds extra copies).

Every long operation reports what it is doing to a Reporter (the window shows
it, the command line prints it) and checks a CancelToken at safe points, so
Cancel never leaves a broken file.

Modules:
    progress.py   Reporter, CancelToken, Summary: how the engine talks to callers
    parallel.py   working on several songs at the same time
    links.py      reading links.txt; song, playlist or "? search"?
    search.py     choosing the best YouTube video for a "? Artist - Song" line
    naming.py     choosing "Artist - Song" from a video's information
    tags.py       reading and writing the information stored inside MP3s
    covers.py     square covers
    playlists.py  the .m3u8 file that keeps a playlist's order
    download.py   yt-dlp: downloading, converting, naming
    trim.py       finding and cutting the silence
    mp3gain.py    changing an MP3's volume without re-encoding
    volume.py     measuring loudness and evening it out
    library.py    "Check library": the report and its fixes
    recycle.py    sending files to the Recycle Bin
    lrclib.py     talking to the lyrics database (LRCLIB)
    lyrics.py     finding the right lyrics and storing them
    rename.py     fixing wrong song names (python -m machinery fix-names)
    update.py     updating yt-dlp

Needs yt-dlp, mutagen and numpy: import it only after requirements.py has
checked they are installed.
"""

from .download import download
from .library import LibraryReport, check_library, remove_copies, square_covers
from .links import add_link_to_file, failed_links, read_links, record_found_link
from .lyrics import add_lyrics
from .progress import Cancelled, CancelToken, ConsoleReporter, Reporter, Summary
from .trim import trim
from .update import update_ytdlp
from .volume import even_volume

__all__ = [
    "download", "trim", "even_volume", "add_lyrics", "update_ytdlp",
    "check_library", "LibraryReport", "remove_copies", "square_covers",
    "read_links", "add_link_to_file", "failed_links", "record_found_link",
    "Reporter", "ConsoleReporter", "CancelToken", "Cancelled", "Summary",
]
