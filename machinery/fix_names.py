r"""
fix_names.py - fix songs whose names the download heuristic got wrong.

    python fix_names.py            (run it from the machinery folder)

Command-line only (not part of the app). It shows the plan first and changes
nothing until you type  y.
For every entry in FIXES it corrects, in the music folder and its subfolders
(e.g. playlist folders), wherever the song is:
  - the file name
  - the title and artist tags inside the MP3 (what phones and players show)
Only those two tags and the name change: the audio, cover art, lyrics and
every other tag are left exactly as they are.
Letter-case-only fixes work too ("System of a Down" -> "System Of A Down"),
and so do tag-only fixes (same name on both sides of the line).

Reusable: to fix another song later, add a line to FIXES and run it again.
Songs already fixed are reported as "already fixed" and left alone.
"""

import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

from toolkit_lang import N, T
from toolkit_settings import ROOT, load_settings, music_dir

try:
    from mutagen import MutagenError
    from mutagen.id3 import ID3, TIT2, TPE1, ID3NoHeaderError
except ImportError:
    sys.exit(T("mutagen is missing. Install with:  {command}",
               command='python -m pip install -U "yt-dlp[default]"'))

HERE = ROOT  # paths in the output are shown relative to the main folder
FOLDERS = [music_dir(load_settings())]

# current file name  ->  (new file name, artist tag, title tag)
# File names can't contain  \ / : * ? " < > |  on Windows; tags can.
# Copy the current name from File Explorer (F2, Ctrl+C): it must match exactly.
# Example (remove the # at the start of both lines to use it):
#   "Bodies - Drowning Pool.mp3":
#       ("Drowning Pool - Bodies.mp3", "Drowning Pool", "Bodies"),
FIXES = {
}


def index_mp3s(root: Path) -> dict[str, list[Path]]:
    """file name -> folders containing it, for root and all its subfolders.

    Exact name matching on purpose: searching with the name as a glob pattern
    would break on names like "Hello [abc123].mp3", because [...] is glob syntax.
    """
    where = defaultdict(list)
    for f in root.rglob("*.mp3"):
        where[f.name].append(f.parent)
    return where


def load_tags(path: Path) -> ID3:
    try:
        return ID3(path)
    except ID3NoHeaderError:
        return ID3()


def current_tags(path: Path) -> tuple[str, str]:
    tags = load_tags(path)
    get = lambda key: ", ".join(str(v) for v in tags[key].text) if key in tags else ""
    return get("TPE1"), get("TIT2")


def status(folder: Path, old: str, new: str, artist: str, title: str) -> str:
    old_path, new_path = folder / old, folder / new
    old_exists, new_exists = old_path.exists(), new_path.exists()
    if old_exists and new_exists and os.path.samefile(old_path, new_path):
        # One and the same file: a tag-only fix, or a letter-case change
        # (Windows treats "a.mp3" and "A.mp3" as the same name).
        exact_name_on_disk = new in os.listdir(folder)  # listdir keeps the real case
        if exact_name_on_disk and current_tags(new_path) == (artist, title):
            return "already fixed"
        return "fix"
    if old_exists and not new_exists:
        return "fix"
    if new_exists and not old_exists:
        return "already fixed"
    if old_exists and new_exists:
        return "CONFLICT: both names exist, skipping"
    return "not found"


def retag_and_rename(folder: Path, old: str, new: str, artist: str, title: str) -> None:
    """Edit the two tags directly (mutagen) instead of re-creating the file with
    ffmpeg: ffmpeg would drop the lyrics, mutagen leaves everything else alone."""
    src, dst = folder / old, folder / new
    tmp = folder / (new + ".tmp")
    shutil.copy2(src, tmp)            # work on a copy...
    tags = load_tags(tmp)
    tags.setall("TPE1", [TPE1(encoding=3, text=artist)])
    tags.setall("TIT2", [TIT2(encoding=3, text=title)])
    tags.save(tmp, v2_version=3)
    os.replace(tmp, src)              # ...and swap it in at once: a crash never
                                      # leaves a half-written song
    if old != new:
        os.rename(src, dst)           # a rename never deletes anything, so it is
                                      # also safe for letter-case-only changes


def main() -> None:
    plan = []
    for root in FOLDERS:
        print(f"\n{root.name}\\")
        where = index_mp3s(root) if root.exists() else {}
        for old, (new, artist, title) in FIXES.items():
            # every folder (root or subfolder) holding either the old or the new name
            folders = sorted(set(where.get(old, [])) | set(where.get(new, []))) or [root]
            for folder in folders:
                st = status(folder, old, new, artist, title)
                place = "" if folder == root else f"{folder.relative_to(root)}\\"
                print(f"  [{T(st)}]  {place}{old}\n      -> {new}   "
                      + T("(artist: {artist} | title: {title})", artist=artist, title=title))
                if st == "fix":
                    plan.append((folder, old, new, artist, title))

    if not plan:
        print("\n" + T("Nothing to do."))
        return
    answer = input("\n" + N(len(plan), "Apply {n} change? [y/N] ", "Apply {n} changes? [y/N] "))
    if answer.strip().lower() not in ("y", "s"):  # y = yes, s = sí
        print(T("Cancelled, nothing changed."))
        return

    errors = 0
    for folder, old, new, artist, title in plan:
        try:
            retag_and_rename(folder, old, new, artist, title)
            print(f"  OK  {folder.relative_to(HERE)}\\{new}")
        except (OSError, MutagenError) as e:
            errors += 1
            print(f"  ERROR  {folder.relative_to(HERE)}\\{old}: {e}")
    print("\n" + T("Done: {fixed} fixed, {errors} errors.", fixed=len(plan) - errors, errors=errors))


if __name__ == "__main__":
    main()
