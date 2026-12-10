"""
settings.py - the user's Options (data/settings.json) and the rules every
value must follow.

RULES is the one place that knows what a valid setting is, and everything
that changes settings goes through it:
  - load_settings()   a wrong value in the file (edited by hand, or left by an
                      older version) is replaced by its default and reported
  - the Options window shows the rule's message and stays open
  - the command line  rejects a wrong --threshold and the like
  - save_settings()   refuses to write an invalid value
Each rule returns the cleaned value (numbers typed as text become numbers)
or raises SettingsError with a message for the user.
"""

import json
import math
import os
import re
from pathlib import Path

from . import paths
from .i18n import T

DEFAULT_SETTINGS = {
    "music_folder": "music",             # final songs, next to "songs download.pyw"
    "links_file": "",                    # "" = links.txt next to "songs download.pyw"
    "name_format": "{artist} - {song}",  # or "{song}"
    "pause_min": 3,                      # random pause between downloads (seconds)
    "pause_max": 8,
    "add_pasted_links_to_file": False,
    "full_treatment_for_pasted": True,   # the "also trim, even volume, add lyrics" checkbox
    "square_covers": True,               # keep the centre square of each cover
    "silence_threshold_db": -50.0,
    "keep_before": 0.10,
    "keep_after": 0.50,
    "replace_existing_lyrics": False,
    "even_volume": True,                 # part of "Do everything" and the pasted-link treatment
    "target_loudness": -14.0,            # LUFS; YouTube and Spotify play music at about -14
    "show_log": True,
    "language": "",                      # "en" or "es"; "" = follow Windows until chosen
    "window_geometry": "",               # "820x700+100+50" (size + position); "" = let the app decide
    "window_maximized": False,
}

NAME_FORMATS = ("{artist} - {song}", "{song}")
LANGUAGES = ("", "en", "es")
FORBIDDEN_IN_NAMES = set('\\/:*?"<>|')  # characters Windows doesn't allow in folder names


class SettingsError(ValueError):
    """A value broke its rule. str(error) is the message for the user (translated)."""


# ----------------------------------------------------------------------------
# The rules
# ----------------------------------------------------------------------------
def _number_between(value, low: float, high: float) -> float | None:
    """value as a number if it is between low and high, None if it is outside.
    Raises SettingsError if it is not a number at all."""
    if isinstance(value, bool):  # True/False would otherwise count as 1/0
        raise SettingsError(T("Please enter numbers only."))
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise SettingsError(T("Please enter numbers only.")) from None
    return number if math.isfinite(number) and low <= number <= high else None


def _music_folder(value) -> str:
    folder = value.strip() if isinstance(value, str) else ""
    if (not folder or set(folder) & FORBIDDEN_IN_NAMES or folder.lower() == "machinery"
            or folder.strip(". ") != folder):
        raise SettingsError(T('Music folder: a simple folder name, without \\ / : * ? " < > | '
                              'and not "machinery".'))
    return folder


def _links_file(value) -> str:
    if not isinstance(value, str):
        raise SettingsError(T('"{key}" must be a file path.', key="links_file"))
    return value


def _pause(value) -> float:
    number = _number_between(value, 0, 60)
    if number is None:
        raise SettingsError(T("Pause: 0 to 60 seconds, and the first number can't be bigger."))
    return number


def _threshold(value) -> float:
    number = _number_between(value, -90, -10)
    if number is None:
        raise SettingsError(T("Silence threshold: between -90 and -10 dBFS."))
    return number


def _keep(high: float):
    def rule(value) -> float:
        number = _number_between(value, 0, high)
        if number is None:
            raise SettingsError(T("Silence to keep: 0-5 s before, 0-10 s after."))
        return number
    return rule


def _loudness(value) -> float:
    number = _number_between(value, -30, -6)
    if number is None:
        raise SettingsError(T("Target volume: between -30 and -6 LUFS."))
    return number


def _geometry(value) -> str:
    if not isinstance(value, str) or (value and not re.fullmatch(r"\d+x\d+\+-?\d+\+-?\d+", value)):
        raise SettingsError(T('"{key}" must be a window size and position like "820x700+100+50".',
                              key="window_geometry"))
    return value


def _yes_no(key: str):
    def rule(value) -> bool:
        if not isinstance(value, bool):
            raise SettingsError(T('"{key}" must be true or false.', key=key))
        return value
    return rule


def _one_of(key: str, choices: tuple[str, ...]):
    def rule(value) -> str:
        if value not in choices:
            raise SettingsError(T('"{key}" must be one of: {choices}.', key=key,
                                  choices=", ".join(f'"{c}"' for c in choices)))
        return value
    return rule


RULES = {
    "music_folder": _music_folder,
    "links_file": _links_file,
    "name_format": _one_of("name_format", NAME_FORMATS),
    "pause_min": _pause,
    "pause_max": _pause,
    "add_pasted_links_to_file": _yes_no("add_pasted_links_to_file"),
    "full_treatment_for_pasted": _yes_no("full_treatment_for_pasted"),
    "square_covers": _yes_no("square_covers"),
    "silence_threshold_db": _threshold,
    "keep_before": _keep(5),
    "keep_after": _keep(10),
    "replace_existing_lyrics": _yes_no("replace_existing_lyrics"),
    "even_volume": _yes_no("even_volume"),
    "target_loudness": _loudness,
    "show_log": _yes_no("show_log"),
    "language": _one_of("language", LANGUAGES),
    "window_geometry": _geometry,
    "window_maximized": _yes_no("window_maximized"),
}


def validate(settings: dict) -> dict:
    """A checked, cleaned copy of a complete settings dict.
    Raises SettingsError with the message for the first broken rule."""
    clean = {key: RULES[key](settings[key]) for key in DEFAULT_SETTINGS}
    if clean["pause_min"] > clean["pause_max"]:
        raise SettingsError(T("Pause: 0 to 60 seconds, and the first number can't be bigger."))
    return clean


# ----------------------------------------------------------------------------
# Reading and writing data/settings.json
# ----------------------------------------------------------------------------
def load_settings(problems: list[str] | None = None) -> dict:
    """The saved settings, with defaults for anything missing or wrong.

    Pass a list as `problems` to receive a message for every value that was
    wrong (the app shows them in its log). Unknown keys are ignored.
    """
    problems = [] if problems is None else problems
    settings = dict(DEFAULT_SETTINGS)
    try:
        saved = json.loads(paths.SETTINGS_FILE.read_text(encoding="utf-8"))
    except OSError:
        return settings  # no file yet: defaults
    except ValueError:
        saved = None
    if not isinstance(saved, dict):
        problems.append(T("settings.json can't be read (damaged?); the default settings are used."))
        return settings
    for key, value in saved.items():
        if key in RULES:
            try:
                settings[key] = RULES[key](value)
            except SettingsError as e:
                problems.append(T("settings.json: {problem} The default value is used instead.", problem=e))
    if settings["pause_min"] > settings["pause_max"]:
        problems.append(T("settings.json: {problem} The default value is used instead.",
                          problem=T("Pause: 0 to 60 seconds, and the first number can't be bigger.")))
        settings["pause_min"], settings["pause_max"] = DEFAULT_SETTINGS["pause_min"], DEFAULT_SETTINGS["pause_max"]
    return settings


def save_settings(settings: dict) -> None:
    """Write the settings (checked first: raises SettingsError if one is wrong)."""
    clean = validate(settings)
    paths.SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = paths.SETTINGS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(clean, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, paths.SETTINGS_FILE)  # never leaves a half-written settings file


def music_dir(settings: dict) -> Path:
    return paths.ROOT / settings["music_folder"]


def links_path(settings: dict) -> Path:
    return Path(settings["links_file"]) if settings["links_file"] else paths.DEFAULT_LINKS_FILE
