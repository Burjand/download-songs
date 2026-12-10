"""
settings.py - the user's Options, stored in data/settings.json.

Only keys listed in DEFAULT_SETTINGS are read, so a hand-edited or old file
can't inject unknown options, and a damaged file falls back to the defaults.
"""

import json
import os
from pathlib import Path

from .paths import DEFAULT_LINKS_FILE, ROOT, SETTINGS_FILE

DEFAULT_SETTINGS = {
    "music_folder": "music",             # final songs, next to "songs download.pyw"
    "links_file": "",                    # "" = links.txt next to "songs download.pyw"
    "name_format": "{artist} - {song}",  # or "{song}"
    "pause_min": 3,                      # random pause between downloads (seconds)
    "pause_max": 8,
    "add_pasted_links_to_file": False,
    "full_treatment_for_pasted": True,   # the "also trim and add lyrics" checkbox
    "silence_threshold_db": -50.0,
    "keep_before": 0.10,
    "keep_after": 0.50,
    "replace_existing_lyrics": False,
    "show_log": True,
    "language": "",                      # "en" or "es"; "" = follow Windows until chosen
}


def load_settings() -> dict:
    settings = dict(DEFAULT_SETTINGS)
    try:
        saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        settings.update({k: v for k, v in saved.items() if k in DEFAULT_SETTINGS})
    except (OSError, ValueError):
        pass  # no file yet, or damaged: defaults
    return settings


def save_settings(settings: dict) -> None:
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = SETTINGS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SETTINGS_FILE)  # never leaves a half-written settings file


def music_dir(settings: dict) -> Path:
    return ROOT / settings["music_folder"]


def links_path(settings: dict) -> Path:
    return Path(settings["links_file"]) if settings["links_file"] else DEFAULT_LINKS_FILE
