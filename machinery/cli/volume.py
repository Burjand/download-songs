r"""
python -m machinery volume  -  the "Even volume" button, with more control.

    python -m machinery volume                  the music folder, to the target in Options
    python -m machinery volume --target -16     another target for this run (LUFS)
    python -m machinery volume --dry-run        only report
    python -m machinery volume --undo           put every song back to its original volume
    python -m machinery volume --input "D:\Songs"   any folder (or one .mp3)

The volume is changed without re-encoding, and every change is noted inside
the MP3, so --undo restores the original sound exactly.
"""

import sys
from pathlib import Path

from ..i18n import T
from ..settings import SettingsError, music_dir, validate


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser("volume", help=T('make every song about equally loud (the "Even volume" button)'),
                              description=T("Make every song about equally loud, without re-encoding."))
    p.add_argument("--input", type=Path, default=music_dir(settings),
                   help=T("folder (subfolders included) or one .mp3"))
    p.add_argument("--target", type=float, default=settings["target_loudness"],
                   help=T("target loudness, LUFS"))
    p.add_argument("--undo", action="store_true", help=T("put the songs back to their original volume"))
    p.add_argument("--dry-run", action="store_true", help=T("only report, write nothing"))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from .. import core
    try:  # the same rules as the Options window
        settings = validate(dict(settings, target_loudness=args.target))
    except SettingsError as e:
        print(e, file=sys.stderr)
        return 2
    one_file = args.input.is_file()
    summary = core.even_volume([args.input] if one_file else None, settings, core.ConsoleReporter(),
                               base=args.input.parent if one_file else args.input,
                               undo=args.undo, dry_run=args.dry_run)
    print("\n" + summary.status_text(see=T("see above")))
    return 0
