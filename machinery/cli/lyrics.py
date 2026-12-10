r"""
python -m machinery lyrics  -  the "Add lyrics" button, with more control.

    python -m machinery lyrics                       songs without lyrics
    python -m machinery lyrics --dry-run             only look up and report
    python -m machinery lyrics --input "music\Artist - Song.mp3" --redo
                                                     replace ONE song's lyrics

Lyrics come from LRCLIB (free, no account). Covers whose performer isn't in
LRCLIB: list them in LYRICS_LOOKUP_AS in machinery\corrections.py.
"""

import sys
from pathlib import Path

from .. import network
from ..i18n import T
from ..settings import music_dir


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser("lyrics", help=T('add lyrics to the songs (the "Add lyrics" button)'),
                              description=T("Add plain lyrics to MP3 files (LRCLIB)."))
    p.add_argument("--input", type=Path, default=music_dir(settings), help=T("folder or one .mp3"))
    p.add_argument("--redo", action="store_true", help=T("replace lyrics that are already there"))
    p.add_argument("--dry-run", action="store_true", help=T("only look up and report"))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from .. import core
    if not network.reachable(network.LYRICS):
        print(T("No internet connection: can't reach {site}. Check the connection and try again.",
                site=network.LYRICS), file=sys.stderr)
        return 1
    one_file = args.input.is_file()
    summary = core.add_lyrics([args.input] if one_file else None, settings, core.ConsoleReporter(),
                              base=args.input.parent if one_file else args.input,
                              redo=args.redo or settings["replace_existing_lyrics"],
                              dry_run=args.dry_run, write_not_found_file=not one_file)
    print("\n" + summary.status_text(see=T("see above")))
    return 0
