r"""
cli - the command line. Run it from the main folder (the one with
"songs download.pyw"):

    python -m machinery download     = the "Download list" button
    python -m machinery trim         = the "Trim silence" button
    python -m machinery volume       = the "Even volume" button
    python -m machinery lyrics       = the "Add lyrics" button
    python -m machinery check        = the "Check library" button
    python -m machinery fix-names    fix names listed in machinery\corrections.py

Add --help after any command to see its options. The commands use the same
settings and language as the app.

Each command is one module with two functions:
    add_parser(subparsers, settings)   declares the command and its options
    run(args, settings) -> int         does the work; returns the exit code
The engine is imported inside run(), after the package check below.
"""

import argparse
import sys

from .. import __version__
from ..i18n import T, init_language
from ..requirements import PIP_COMMAND, missing_required, use_bundled_programs
from ..settings import load_settings
from . import check, download, fix_names, lyrics, trim, volume

COMMANDS = (download, trim, volume, lyrics, check, fix_names)


def main(argv: list[str] | None = None) -> int:
    use_bundled_programs()
    init_language(load_settings()["language"])  # the language is itself a setting...
    problems: list[str] = []
    settings = load_settings(problems)          # ...so read again to report problems in it
    for problem in problems:
        print(problem, file=sys.stderr)
    parser = argparse.ArgumentParser(
        prog="python -m machinery",
        description=T("Download songs from YouTube as MP3s, trim the silence, even the volume "
                      "and add lyrics."))
    parser.add_argument("--version", action="version", version=f"Songs download {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True, metavar="command")
    for command in COMMANDS:
        command.add_parser(subparsers, settings)
    args = parser.parse_args(argv)
    if missing_required():
        print(T("Missing Python packages. Install them with:\n    {command}", command=PIP_COMMAND),
              file=sys.stderr)
        return 1
    return args.run(args, settings)
