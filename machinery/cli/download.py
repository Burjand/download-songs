r"""
python -m machinery download  -  the "Download list" button.

    python -m machinery download                  every link in the links file
    python -m machinery download --retry-failed   only the links that failed last time

Songs go to music\, playlists to music\<playlist>\ (with a .m3u8 file in
YouTube's order). A "? Artist - Song" line downloads the best YouTube match,
and the line is then replaced by the link it found.
"""

import sys

from .. import network
from ..i18n import N, T
from ..requirements import program_problems
from ..settings import links_path


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser(
        "download", help=T('download every link in the links file (the "Download list" button)'),
        description=T("Downloads every link in the links file into the music folder."))
    p.add_argument("--retry-failed", action="store_true",
                   help=T("only the links that failed last time (machinery\\data\\failed.txt)"))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from .. import core
    for problem in program_problems():
        print(T("PROBLEM: ") + problem)
    if not network.reachable(network.YOUTUBE):
        print(T("No internet connection: can't reach {site}. Check the connection and try again.",
                site=network.YOUTUBE), file=sys.stderr)
        return 1
    path = links_path(settings)
    if args.retry_failed:
        links = core.failed_links()
        print(N(len(links), "{n} link failed last time", "{n} links failed last time"))
        if not links:
            return 0
    else:
        if not path.exists():
            print(T("Can't find the links file: {path}", path=path), file=sys.stderr)
            return 1
        links = core.read_links(path)
        print(N(len(links), "{n} link in {path}", "{n} links in {path}", path=path))
    summary = core.download(links, settings, core.ConsoleReporter(),
                            on_found=lambda line, url: core.record_found_link(path, line, url))
    print("\n" + summary.status_text(see=T("see above")))
    return 0
