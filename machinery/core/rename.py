r"""
rename.py - fixing songs whose names the automatic rules got wrong.

The fixes themselves are listed by hand in machinery\corrections.py
(NAME_FIXES). For each one, wherever the song is (music folder or a playlist
subfolder), this changes:
  - the file name
  - the artist and title stored inside the MP3 (what phones and players show)
and nothing else: audio, cover, lyrics and every other tag stay as they are.

Letter-case-only fixes work ("Artist" -> "ARTIST"), and so do tag-only fixes
(the same file name on both sides).
"""

import os
import shutil
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .tags import read_tags, set_artist_title, tag_text

# Status of one fix in one folder (translated when shown)
FIX = "fix"
ALREADY_FIXED = "already fixed"
CONFLICT = "CONFLICT: both names exist, skipping"
NOT_FOUND = "not found"


@dataclass
class PlannedFix:
    folder: Path
    old: str
    new: str
    artist: str
    title: str
    status: str


def index_mp3s(root: Path) -> dict[str, list[Path]]:
    """file name -> folders containing it, for root and all its subfolders.

    Exact name matching on purpose: searching with the name as a glob pattern
    would break on names like "Song [a1B2c3D4e5F].mp3", because [...] is glob syntax.
    """
    where = defaultdict(list)
    for f in root.rglob("*.mp3"):
        where[f.name].append(f.parent)
    return where


def current_artist_title(path: Path) -> tuple[str, str]:
    tags = read_tags(path)
    return tag_text(tags, "TPE1"), tag_text(tags, "TIT2")


def status(folder: Path, old: str, new: str, artist: str, title: str) -> str:
    """What applying this fix in this folder would mean: FIX, ALREADY_FIXED, CONFLICT or NOT_FOUND."""
    old_path, new_path = folder / old, folder / new
    old_exists, new_exists = old_path.exists(), new_path.exists()
    if old_exists and new_exists and os.path.samefile(old_path, new_path):
        # One and the same file: a tag-only fix, or a letter-case change
        # (Windows treats "a.mp3" and "A.mp3" as the same name).
        exact_name_on_disk = new in os.listdir(folder)  # listdir keeps the real case
        if exact_name_on_disk and current_artist_title(new_path) == (artist, title):
            return ALREADY_FIXED
        return FIX
    if old_exists and not new_exists:
        return FIX
    if new_exists and not old_exists:
        return ALREADY_FIXED
    if old_exists and new_exists:
        return CONFLICT
    return NOT_FOUND


def plan_fixes(fixes: dict, root: Path) -> list[PlannedFix]:
    """Every (folder, fix) pair under root, with its status. Nothing is changed."""
    where = index_mp3s(root) if root.exists() else {}
    plan = []
    for old, (new, artist, title) in fixes.items():
        # every folder (root or subfolder) holding either the old or the new name
        folders = sorted(set(where.get(old, [])) | set(where.get(new, []))) or [root]
        for folder in folders:
            plan.append(PlannedFix(folder, old, new, artist, title,
                                   status(folder, old, new, artist, title)))
    return plan


def apply_fix(fix: PlannedFix) -> None:
    """Edit the two tags directly (mutagen) instead of re-creating the file with
    ffmpeg: ffmpeg would drop the lyrics, mutagen leaves everything else alone."""
    src, dst = fix.folder / fix.old, fix.folder / fix.new
    tmp = fix.folder / (fix.new + ".tmp")
    shutil.copy2(src, tmp)            # work on a copy...
    tags = read_tags(tmp)
    set_artist_title(tags, fix.artist, fix.title)
    tags.save(tmp, v2_version=3)
    os.replace(tmp, src)              # ...and swap it in at once: a crash never
                                      # leaves a half-written song
    if fix.old != fix.new:
        os.rename(src, dst)           # a rename never deletes anything, so it is
                                      # also safe for letter-case-only changes
