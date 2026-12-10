"""
python -m machinery download  -  the "Download list" button.

Downloads every link in the links file (links.txt, or the file chosen in the
app) into the music folder: songs to music\\, playlists to music\\<playlist>\\.
"""

import sys

from ..i18n import N, T
from ..requirements import program_problems
from ..settings import links_path


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser(
        "download", help=T('download every link in the links file (the "Download list" button)'),
        description=T("Downloads every link in the links file into the music folder."))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from .. import core
    for problem in program_problems():
        print(T("PROBLEM: ") + problem)
    path = links_path(settings)
    if not path.exists():
        print(T("Can't find the links file: {path}", path=path), file=sys.stderr)
        return 1
    links = core.read_links(path)
    print(N(len(links), "{n} link in {path}", "{n} links in {path}", path=path))
    summary = core.download(links, settings, core.ConsoleReporter())
    print("\n" + summary.status_text(see=T("see above")))
    return 0
