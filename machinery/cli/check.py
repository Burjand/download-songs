r"""
python -m machinery check  -  the "Check library" button.

    python -m machinery check                    only the report (changes nothing)
    python -m machinery check --remove-copies    also send main-folder copies of songs
                                                 that are in a playlist folder to the Recycle Bin
    python -m machinery check --square-covers    also make the covers square
"""

from ..i18n import T


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser("check", help=T('report what needs doing in the music folder (the "Check library" button)'),
                              description=T("Report copies, missing lyrics, untrimmed songs, uneven volume "
                                            "and missing or non-square covers."))
    p.add_argument("--remove-copies", action="store_true",
                   help=T("send main-folder copies of songs that are also in a playlist folder to the Recycle Bin"))
    p.add_argument("--square-covers", action="store_true", help=T("make the covers that aren't square square"))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from .. import core
    rep = core.ConsoleReporter()
    summary = core.Summary()
    report = core.check_library(settings, rep, summary=summary)
    if args.remove_copies and report.copies:
        core.remove_copies(report.copies, settings, rep, summary=summary)
    if args.square_covers and report.wide_cover:
        core.square_covers(report.wide_cover, settings, rep, summary=summary)
    print("\n" + summary.status_text(see=T("see above")))
    return 0
