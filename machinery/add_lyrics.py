r"""
add_lyrics.py - command-line version of the "Add lyrics" button.

    python add_lyrics.py                       songs without lyrics in the music folder
    python add_lyrics.py --dry-run             only look up and report
    python add_lyrics.py --input "..\music\Artist - Song.mp3" --redo
                                               replace ONE song's lyrics

Lyrics come from LRCLIB (free, no account). Covers whose performer isn't in
LRCLIB: add them to LOOKUP_AS in toolkit_core.py.
"""
import argparse
import sys
from pathlib import Path

from toolkit_lang import T
from toolkit_settings import load_settings, missing_packages, music_dir, PIP_COMMAND

if missing_packages():
    sys.exit(T("Missing Python packages. Install them with:\n    {command}", command=PIP_COMMAND))
import toolkit_core as core  # noqa: E402


def main() -> None:
    s = load_settings()
    p = argparse.ArgumentParser(description=T("Add plain lyrics to MP3 files (LRCLIB)."))
    p.add_argument("--input", type=Path, default=music_dir(s), help=T("folder or one .mp3"))
    p.add_argument("--redo", action="store_true", help=T("replace lyrics that are already there"))
    p.add_argument("--dry-run", action="store_true", help=T("only look up and report"))
    a = p.parse_args()
    one_file = a.input.is_file()
    summary = core.add_lyrics([a.input] if one_file else None, s, core.ConsoleReporter(),
                              base=a.input.parent if one_file else a.input,
                              redo=a.redo or s["replace_existing_lyrics"], dry_run=a.dry_run,
                              write_not_found_file=not one_file)
    print("\n" + summary.status_text(see=T("see above")))


if __name__ == "__main__":
    main()
