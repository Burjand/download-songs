"""
i18n - the app's texts in English and Spanish ("i18n" = internationalization).

The English text is the key. Every visible text goes through T(), which
returns it in the current language:

    T("Saved: {name}", name="Artist - Song.mp3")
        English  ->  Saved: Artist - Song.mp3
        Spanish  ->  Guardado: Artist - Song.mp3

N() picks the singular or plural form first ("1 error" / "3 errors").
A text missing from the Spanish dictionary (es.py) stays in English, so a
forgotten translation can never break anything.

Standard library only (see machinery/__init__.py).
"""

import locale
import os

from .es import ES

LANGUAGES = ("en", "es")
_current = "en"


def set_language(code: str) -> None:
    global _current
    _current = code if code in LANGUAGES else "en"


def language() -> str:
    return _current


def init_language(saved_choice: str) -> None:
    """The language chosen in the app, or Windows' language if never chosen."""
    set_language(saved_choice or windows_language())


def windows_language() -> str:
    """'es' if Windows is in Spanish (any country), otherwise 'en'."""
    if os.name == "nt":
        try:
            import ctypes
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()  # display language
            return "es" if lang_id & 0x3FF == 0x0A else "en"  # 0x0A = Spanish, all countries
        except Exception:
            pass
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):  # Linux / macOS
        if os.environ.get(var):
            return "es" if os.environ[var].lower().startswith("es") else "en"
    try:
        name = locale.getlocale()[0] or ""
    except ValueError:
        name = ""
    return "es" if name.lower().startswith(("es", "spanish")) else "en"


def T(text: str, **values) -> str:
    """text in the current language, with {placeholders} filled in."""
    if _current == "es":
        text = ES.get(text, text)
    return text.format(**values) if values else text


def N(count: int, singular: str, plural: str, **values) -> str:
    """Like T(), choosing the singular or the plural form. {n} is the count."""
    return T(singular if count == 1 else plural, n=count, **values)
