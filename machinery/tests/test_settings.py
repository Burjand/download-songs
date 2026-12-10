"""The settings rules (settings.py): one place, used by everything."""

import json

import pytest

from machinery import paths
from machinery.settings import (DEFAULT_SETTINGS, RULES, SettingsError, links_path, load_settings,
                                music_dir, save_settings, validate)


def write_file(content):
    paths.SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    paths.SETTINGS_FILE.write_text(content if isinstance(content, str) else json.dumps(content),
                                   encoding="utf-8")


def with_(**changes):
    return dict(DEFAULT_SETTINGS, **changes)


# --- the rules themselves --------------------------------------------------------
def test_every_setting_has_a_rule():
    assert RULES.keys() == DEFAULT_SETTINGS.keys()


def test_the_defaults_follow_the_rules():
    assert validate(DEFAULT_SETTINGS) == DEFAULT_SETTINGS


@pytest.mark.parametrize("name", ["music", "Canciones", "My Music 2", "música"])
def test_good_music_folder_names(name):
    assert validate(with_(music_folder=name))["music_folder"] == name


@pytest.mark.parametrize("name", ["", "   ", "a/b", "a\\b", "what?", 'say "hi"', "machinery", "MACHINERY",
                                  ".hidden", "trailing.", "x:y", 7])
def test_bad_music_folder_names(name):
    with pytest.raises(SettingsError, match="Music folder"):
        validate(with_(music_folder=name))


def test_music_folder_surrounding_spaces_are_removed():
    assert validate(with_(music_folder="  music  "))["music_folder"] == "music"


@pytest.mark.parametrize("changes", [
    {"pause_min": -1}, {"pause_max": 61}, {"pause_min": 9, "pause_max": 2},
    {"silence_threshold_db": -5}, {"silence_threshold_db": -100}, {"silence_threshold_db": float("nan")},
    {"keep_before": 6}, {"keep_after": 11}, {"keep_before": -0.1},
])
def test_numbers_out_of_range(changes):
    with pytest.raises(SettingsError):
        validate(with_(**changes))


@pytest.mark.parametrize("value", ["abc", None, True, [1]])
def test_not_a_number(value):
    with pytest.raises(SettingsError, match="numbers only"):
        validate(with_(keep_before=value))


def test_numbers_typed_as_text_become_numbers():
    clean = validate(with_(pause_min="2.5", pause_max="4", silence_threshold_db="-45"))
    assert (clean["pause_min"], clean["pause_max"], clean["silence_threshold_db"]) == (2.5, 4.0, -45.0)


@pytest.mark.parametrize("changes", [
    {"show_log": 1}, {"show_log": "yes"}, {"name_format": "{artist}"}, {"language": "fr"},
    {"links_file": 3},
])
def test_wrong_types_and_choices(changes):
    with pytest.raises(SettingsError):
        validate(with_(**changes))


def test_messages_are_translated():
    from machinery.i18n import set_language
    set_language("es")
    with pytest.raises(SettingsError, match="Pausa"):
        validate(with_(pause_min=50, pause_max=10))


# --- loading ----------------------------------------------------------------------
def test_no_file_gives_the_defaults():
    problems = []
    assert load_settings(problems) == DEFAULT_SETTINGS
    assert problems == []


def test_saved_values_are_used_and_unknown_keys_ignored():
    write_file({"music_folder": "Songs", "keep_after": 1.5, "made_up_option": 1})
    settings = load_settings()
    assert settings["music_folder"] == "Songs" and settings["keep_after"] == 1.5
    assert "made_up_option" not in settings


def test_wrong_values_fall_back_to_their_defaults_and_are_reported():
    write_file({"music_folder": "bad/name", "show_log": "yes", "keep_after": 2.0})
    problems = []
    settings = load_settings(problems)
    assert settings["music_folder"] == DEFAULT_SETTINGS["music_folder"]
    assert settings["show_log"] == DEFAULT_SETTINGS["show_log"]
    assert settings["keep_after"] == 2.0  # the good value next to them survives
    assert len(problems) == 2 and all("settings.json" in p for p in problems)


def test_pauses_in_the_wrong_order_fall_back_together():
    write_file({"pause_min": 9, "pause_max": 2})
    problems = []
    settings = load_settings(problems)
    assert (settings["pause_min"], settings["pause_max"]) == (3, 8)
    assert len(problems) == 1


@pytest.mark.parametrize("content", ["{not json", "[1, 2]", "null"])
def test_damaged_file_gives_the_defaults(content):
    write_file(content)
    problems = []
    assert load_settings(problems) == DEFAULT_SETTINGS
    assert len(problems) == 1


# --- saving -----------------------------------------------------------------------
def test_save_and_load_round_trip():
    save_settings(with_(music_folder="Songs", language="es", pause_min="1"))
    assert load_settings() == with_(music_folder="Songs", language="es", pause_min=1.0)
    assert not paths.SETTINGS_FILE.with_suffix(".tmp").exists()


def test_save_refuses_wrong_values():
    with pytest.raises(SettingsError):
        save_settings(with_(pause_min=99))
    assert not paths.SETTINGS_FILE.exists()


# --- derived locations ------------------------------------------------------------
def test_music_dir_and_links_path(app_dirs, tmp_path):
    assert music_dir(with_(music_folder="Songs")) == app_dirs / "Songs"
    assert links_path(DEFAULT_SETTINGS) == app_dirs / "links.txt"
    other = tmp_path / "other.txt"
    assert links_path(with_(links_file=str(other))) == other


@pytest.mark.parametrize("value, ok", [("", True), ("820x700+100+50", True), ("820x700+-1500+-8", True),
                                       ("820x700", False), ("big", False), (12, False)])
def test_window_geometry_rule(value, ok):
    from machinery.settings import RULES, SettingsError
    if ok:
        assert RULES["window_geometry"](value) == value
    else:
        with pytest.raises(SettingsError):
            RULES["window_geometry"](value)
