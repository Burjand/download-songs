"""The final status line, and Cancel."""

import threading
import time

import pytest

from machinery.core.progress import Cancelled, CancelToken, Summary
from machinery.i18n import set_language


def test_clean_run():
    s = Summary()
    assert s.is_clean() and s.status_text() == "Complete!"


def test_problems_are_listed_with_plurals():
    s = Summary()
    s.failed_links = ["a", "b"]
    s.counts.update(lyrics_not_found=3, warnings=1, trim_errors=1, lyrics_errors=1, no_sound=1)
    assert not s.is_clean()
    assert s.status_text() == ("Complete: 2 links failed, 2 errors, 1 silent file, 3 without lyrics, "
                               "1 warning (see log)")
    assert s.status_text(see="see above").endswith("(see above)")


def test_status_in_spanish():
    set_language("es")
    s = Summary()
    s.failed_links = ["a"]
    assert s.status_text() == "Completado: 1 enlace falló (ver registro)"
    assert Summary().status_text() == "¡Completado!"


def test_cancelled_wins():
    s = Summary()
    assert not s.is_clean(cancelled=True)
    assert s.status_text(cancelled=True).startswith("Cancelled.")


def test_cancel_token_check():
    token = CancelToken()
    token.check()  # nothing happens before Cancel
    token.cancel()
    with pytest.raises(Cancelled):
        token.check()


def test_cancel_interrupts_a_pause_immediately():
    token = CancelToken()
    threading.Timer(0.1, token.cancel).start()
    start = time.monotonic()
    with pytest.raises(Cancelled):
        token.sleep(10)
    assert time.monotonic() - start < 2
