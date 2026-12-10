"""yt-dlp's age, read from its version number (which is its release date)."""

from datetime import date

import pytest

from machinery.core.update import OLD_AFTER_DAYS, installed_ytdlp_version, ytdlp_age_days

TODAY = date(2027, 1, 15)


@pytest.mark.parametrize("version, age", [
    ("2026.12.06", 40),
    ("2026.12.6", 40),               # without leading zeros
    ("2026.12.06.232415", 40),       # a nightly build
    ("2027.01.15", 0),
    ("2027.02.01", 0),               # "from the future" (clock wrong): not negative
    ("2025.01.15", 730),
    ("2026.13.40", None),            # not a real date
    ("unknown", None),
    ("", None),
])
def test_ytdlp_age_days(version, age):
    assert ytdlp_age_days(version, TODAY) == age


def test_the_warning_starts_after_40_days():
    assert OLD_AFTER_DAYS == 40


def test_the_installed_version_looks_like_a_date():
    assert ytdlp_age_days(installed_ytdlp_version()) is not None
