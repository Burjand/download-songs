"""Translations: every text the code shows has a Spanish version.

The first test reads the source code itself: it finds every text passed to
T(), N() and the window's tr()/_start()/section()/row() helpers, and checks
es.py has it, with the same {placeholders}. A forgotten translation, or a
Spanish text whose {name} was mistyped, fails here instead of in the app.
"""

import ast
import string
from pathlib import Path

import pytest

from machinery import i18n, paths, requirements
from machinery.core import rename, search
from machinery.gui import APP_NAME
from machinery.i18n import ES, N, T, init_language, language, set_language

# Functions whose text arguments are translated, and which arguments those are
TRANSLATED_ARGS = {"T": slice(0, 1), "N": slice(1, 3), "tr": slice(1, 2), "_start": slice(0, 1),
                   "section": slice(0, 1), "row": slice(0, 1),
                   "_section": slice(1, 3)}  # (items, one, many, ...) in the library report

# Texts translated through a variable, so they can't be found by reading the calls
TEXTS_IN_VARIABLES = (
    [why for _, _, why in requirements.PYTHON_PACKAGES]
    + [why for _, _, why in requirements.PROGRAMS]
    + [rename.FIX, rename.ALREADY_FIXED, rename.CONFLICT, rename.NOT_FOUND]
    + list(search.REASONS.values())
    + [APP_NAME, "Ready", "Done", "Cancelled", "Language: English",
       # task names chosen in an if/elif (gui/app.py, download_pasted)
       "Download link", "Download link + trim + lyrics", "Download link + trim + volume + lyrics"]
)


def texts_in_the_code() -> dict[str, str]:
    """English text -> file it was found in."""
    found = {}
    for file in sorted(paths.PACKAGE.rglob("*.py")):
        if "tests" in file.parts:
            continue
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            if name not in TRANSLATED_ARGS:
                continue
            for arg in node.args[TRANSLATED_ARGS[name]]:
                options = [arg.body, arg.orelse] if isinstance(arg, ast.IfExp) else [arg]
                for a in options:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value:
                        found.setdefault(a.value, file.name)
    for text in TEXTS_IN_VARIABLES:
        found.setdefault(text, "(variable)")
    return found


def placeholders(text: str) -> set[str]:
    return {field for _, field, _, _ in string.Formatter().parse(text) if field}


def test_every_text_has_a_spanish_version():
    missing = {text: file for text, file in texts_in_the_code().items() if text not in ES}
    assert not missing, f"add these to i18n/es.py: {missing}"


def test_spanish_texts_keep_the_same_placeholders():
    wrong = {t: (placeholders(t), placeholders(ES[t])) for t in texts_in_the_code()
             if t in ES and placeholders(t) != placeholders(ES[t])}
    assert not wrong


def test_no_leftover_spanish_texts():
    unused = set(ES) - set(texts_in_the_code())
    assert not unused, f"no longer used anywhere, remove from i18n/es.py: {unused}"


def test_help_texts_have_the_same_placeholders():
    from machinery.gui import help_texts as h
    assert placeholders(h.HELP_EN) == placeholders(h.HELP_ES)
    assert placeholders(h.REQUIREMENTS_EN) == placeholders(h.REQUIREMENTS_ES)
    assert placeholders(h.INSTALLED_REQUIREMENTS_EN) == placeholders(h.INSTALLED_REQUIREMENTS_ES)


@pytest.mark.parametrize("installed", [False, True])
@pytest.mark.parametrize("lang", ["en", "es"])
def test_help_text_fills_in_everything(monkeypatch, installed, lang):
    from machinery import __version__
    from machinery.gui.help_texts import help_text
    monkeypatch.setattr(paths, "INSTALLED", installed)
    set_language(lang)
    text = help_text()
    assert __version__ in text and "{" not in text
    assert (str(paths.ROOT) in text) is installed       # where the songs are: installed only
    assert ("pip install" in text) is not installed     # pip instructions: ZIP version only


# --- T and N -----------------------------------------------------------------------
def test_t_translates_and_fills_in():
    assert T("Saved: {name}", name="x.mp3") == "Saved: x.mp3"
    set_language("es")
    assert T("Saved: {name}", name="x.mp3") == "Guardado: x.mp3"


def test_unknown_texts_stay_in_english():
    set_language("es")
    assert T("A text nobody translated") == "A text nobody translated"


def test_n_picks_singular_or_plural():
    for lang, one, many in (("en", "1 error", "3 errors"), ("es", "1 error", "3 errores")):
        set_language(lang)
        assert N(1, "{n} error", "{n} errors") == one
        assert N(3, "{n} error", "{n} errors") == many
        assert N(0, "{n} error", "{n} errors") == many.replace("3", "0")


def test_unknown_language_means_english():
    set_language("fr")
    assert language() == "en"


def test_saved_choice_wins_over_windows():
    init_language("es")
    assert language() == "es"
    init_language("")  # never chosen: whatever Windows uses
    assert language() in i18n.LANGUAGES


@pytest.mark.skipif(__import__("os").name == "nt", reason="Windows reads its display language instead")
@pytest.mark.parametrize("value, expected", [("es_MX.UTF-8", "es"), ("es", "es"), ("en_US.UTF-8", "en"),
                                             ("de_DE.UTF-8", "en")])
def test_system_language_outside_windows(monkeypatch, value, expected):
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("LANG", value)
    assert i18n.windows_language() == expected


def test_spanish_dictionary_file_is_valid_python_dict():
    assert isinstance(ES, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in ES.items())
    assert Path(i18n.__file__).with_name("es.py").exists()
