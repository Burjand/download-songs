"""Choosing the right video for a "? Artist - Song" line (no internet needed).

The results below are made up, shaped like what yt-dlp returns for a
YouTube search: url, title, channel, duration (seconds), live_status.
"""

import pytest

from machinery.core.search import (GOOD, NEUTRAL, OTHER_VERSION, TOPIC, UNLIKELY, VIDEO,
                                   best_match, rank)

QUERY = "Some Band - Night Drive"


def result(title, channel="Some Band", duration=210, n=0, **extra):
    return {"url": f"https://www.youtube.com/watch?v=v{n}", "title": title, "channel": channel,
            "duration": duration, **extra}


@pytest.mark.parametrize("title, channel, expected", [
    ("Night Drive", "Some Band - Topic", TOPIC),
    ("Some Band - Night Drive (Official Audio)", "Some Band", GOOD),
    ("Some Band - Night Drive [HQ]", "Some Band", GOOD),
    ("Some Band - Night Drive (Lyrics)", "Lyrics Channel", GOOD),
    ("Some Band - Night Drive (Letra)", "Letras", GOOD),
    ("Some Band - Night Drive", "Some Band", NEUTRAL),
    ("Some Band - Night Drive (Official Music Video)", "Some Band", VIDEO),
    ("Some Band - Night Drive (Live at the Arena)", "Some Band", OTHER_VERSION),
    ("Night Drive - Some Band (cover)", "A Fan", OTHER_VERSION),
    ("Some Band - Night Drive (slowed + reverb)", "Edits", OTHER_VERSION),
    ("Some Band - Night Drive 8D AUDIO", "Edits", OTHER_VERSION),   # "8D" wins over "audio"
    ("Night Drive (Live)", "Some Band - Topic", OTHER_VERSION),     # a live album on Topic
    ("Some Band - Night Drive (Acústico)", "Some Band", OTHER_VERSION),  # accents don't matter
    ("A Completely Different Song", "Someone Else", UNLIKELY),
])
def test_rank(title, channel, expected):
    assert rank(result(title, channel), QUERY) == expected


def test_words_inside_other_words_do_not_count():
    """"live" must not match "Oliver" or "delivery"; "mv" must not match "mvp"."""
    assert rank(result("Some Band - Night Drive (Oliver's delivery mvp)"), QUERY) == NEUTRAL


def test_a_version_the_search_asks_for_is_not_pushed_down():
    assert rank(result("Some Band - Night Drive (Live at the Arena)"), QUERY + " live") == NEUTRAL


def test_long_videos_and_live_streams_are_unlikely():
    assert rank(result("Some Band - Night Drive (Audio)", duration=3 * 3600), QUERY) == UNLIKELY
    assert rank(result("Some Band - Night Drive", live_status="is_live"), QUERY) == UNLIKELY


def test_topic_audio_beats_the_top_result():
    results = [result("Some Band - Night Drive (Official Video)", n=0),
               result("Some Band - Night Drive (Lyrics)", "Lyrics Channel", n=1),
               result("Night Drive", "Some Band - Topic", n=2)]
    choice = best_match(results, QUERY)
    assert choice.url.endswith("v2") and choice.rank == TOPIC and choice.channel == "Some Band - Topic"


def test_audio_or_lyrics_beat_the_music_video():
    results = [result("Some Band - Night Drive (Official Video)", n=0),
               result("Some Band - Night Drive (Live)", n=1),
               result("Some Band - Night Drive (Lyrics)", "Lyrics Channel", n=2)]
    assert best_match(results, QUERY).url.endswith("v2")


def test_ties_keep_youtubes_order():
    results = [result("Some Band - Night Drive (Audio)", n=0), result("Some Band - Night Drive (HQ)", n=1)]
    assert best_match(results, QUERY).url.endswith("v0")


def test_if_nothing_fits_well_the_first_result_is_still_used():
    results = [result("Unrelated thing", "X", n=0), result("Another thing", "Y", n=1)]
    assert best_match(results, QUERY).url.endswith("v0")


def test_only_the_first_results_count():
    results = [result(f"Some Band - Night Drive part {i}", n=i) for i in range(8)]
    results.append(result("Night Drive", "Some Band - Topic", n=99))  # 9th: too far down
    assert best_match(results, QUERY).url.endswith("v0")


def test_no_results():
    assert best_match([], QUERY) is None
    assert best_match([None, {"title": "no url"}], QUERY) is None
