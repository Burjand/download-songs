r"""
python -m machinery trim  -  the "Trim silence" button, with more control.

    python -m machinery trim                         the music folder, in place
    python -m machinery trim --dry-run               only report
    python -m machinery trim --threshold -40         other settings for this run
    python -m machinery trim --input "D:\Songs" --output "D:\Songs trimmed"
                                                     any folder; --output writes copies

Files already trimmed are marked inside the MP3 and skipped instantly
(--redo trims them again). Defaults come from the app's Options.
"""

import sys
from pathlib import Path

from ..i18n import T
from ..settings import SettingsError, music_dir, validate


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser("trim", help=T('trim the silence of the songs (the "Trim silence" button)'),
                              description=T("Trim silence at the start and end of MP3 files."))
    p.add_argument("--input", type=Path, default=music_dir(settings),
                   help=T("folder (subfolders included) or one .mp3"))
    p.add_argument("--output", type=Path, help=T("write trimmed copies here instead of in place"))
    p.add_argument("--threshold", type=float, default=settings["silence_threshold_db"],
                   help=T("silence level, dBFS"))
    p.add_argument("--keep-before", type=float, default=settings["keep_before"],
                   help=T("seconds of silence to keep before the sound"))
    p.add_argument("--keep-after", type=float, default=settings["keep_after"],
                   help=T("seconds of silence to keep after the sound"))
    p.add_argument("--redo", action="store_true", help=T("also re-trim files already marked as trimmed"))
    p.add_argument("--dry-run", action="store_true", help=T("only report, write nothing"))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from .. import core
    try:  # the same rules as the Options window
        settings = validate(dict(settings, silence_threshold_db=args.threshold,
                                 keep_before=args.keep_before, keep_after=args.keep_after))
    except SettingsError as e:
        print(e, file=sys.stderr)
        return 2
    one_file = args.input.is_file()
    summary = core.trim([args.input] if one_file else None, settings, core.ConsoleReporter(),
                        base=args.input.parent if one_file else args.input, output=args.output,
                        dry_run=args.dry_run, redo=args.redo)
    print("\n" + summary.status_text(see=T("see above")))
    return 0
