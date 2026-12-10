r"""
trim_silence.py - command-line version of the "Trim silence" button.

    python trim_silence.py                   trim the music folder (in place)
    python trim_silence.py --dry-run         only report
    python trim_silence.py --threshold -40   other settings for this run
    python trim_silence.py --input "D:\Songs" --output "D:\Songs trimmed"
                                             any folder; --output writes copies

Files already trimmed are marked inside the MP3 and skipped instantly
(--redo trims them again). Defaults come from the app's Options.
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
    p = argparse.ArgumentParser(description=T("Trim silence at the start and end of MP3 files."))
    p.add_argument("--input", type=Path, default=music_dir(s), help=T("folder (subfolders included) or one .mp3"))
    p.add_argument("--output", type=Path, help=T("write trimmed copies here instead of in place"))
    p.add_argument("--threshold", type=float, default=s["silence_threshold_db"], help=T("silence level, dBFS"))
    p.add_argument("--keep-before", type=float, default=s["keep_before"],
                   help=T("seconds of silence to keep before the sound"))
    p.add_argument("--keep-after", type=float, default=s["keep_after"],
                   help=T("seconds of silence to keep after the sound"))
    p.add_argument("--redo", action="store_true", help=T("also re-trim files already marked as trimmed"))
    p.add_argument("--dry-run", action="store_true", help=T("only report, write nothing"))
    a = p.parse_args()
    s.update(silence_threshold_db=a.threshold, keep_before=a.keep_before, keep_after=a.keep_after)
    one_file = a.input.is_file()
    summary = core.trim([a.input] if one_file else None, s, core.ConsoleReporter(),
                        base=a.input.parent if one_file else a.input, output=a.output,
                        dry_run=a.dry_run, redo=a.redo)
    print("\n" + summary.status_text(see=T("see above")))


if __name__ == "__main__":
    main()
