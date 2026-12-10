"""Fixing wrong song names (core/rename.py)."""

from machinery.core.rename import ALREADY_FIXED, CONFLICT, FIX, NOT_FOUND, apply_fix, plan_fixes
from machinery.core.tags import existing_lyrics, read_tags, tag_text, write_lyrics

FIXES = {"Song - Artist.mp3": ("Artist - Song.mp3", "Artist", "Song")}


def statuses(plan):
    return [(p.folder.name, p.status) for p in plan]


def test_plan_finds_the_song_in_any_subfolder(make_mp3, music):
    make_mp3(music / "Some Playlist" / "Song - Artist.mp3", sound=1)
    assert statuses(plan_fixes(FIXES, music)) == [("Some Playlist", FIX)]


def test_plan_statuses(make_mp3, music):
    assert statuses(plan_fixes(FIXES, music)) == [("music", NOT_FOUND)]
    make_mp3(music / "a" / "Song - Artist.mp3", sound=1)
    make_mp3(music / "b" / "Artist - Song.mp3", sound=1)
    make_mp3(music / "c" / "Song - Artist.mp3", sound=1)
    make_mp3(music / "c" / "Artist - Song.mp3", sound=1)
    assert sorted(statuses(plan_fixes(FIXES, music))) == [("a", FIX), ("b", ALREADY_FIXED), ("c", CONFLICT)]


def test_apply_renames_and_retags_and_keeps_the_lyrics(make_mp3, music):
    song = make_mp3(music / "Song - Artist.mp3", sound=1, artist="Song", title="Artist")
    write_lyrics(song, read_tags(song), "la la")
    [fix] = plan_fixes(FIXES, music)
    apply_fix(fix)
    fixed = music / "Artist - Song.mp3"
    assert fixed.exists() and not song.exists()
    tags = read_tags(fixed)
    assert (tag_text(tags, "TPE1"), tag_text(tags, "TIT2")) == ("Artist", "Song")
    assert existing_lyrics(tags) == "la la"
    assert not list(music.glob("*.tmp"))
    assert statuses(plan_fixes(FIXES, music)) == [("music", ALREADY_FIXED)]


def test_tag_only_fix(make_mp3, music):
    make_mp3(music / "Artist - Song.mp3", sound=1, artist="artist", title="song")
    fixes = {"Artist - Song.mp3": ("Artist - Song.mp3", "Artist", "Song")}
    [fix] = plan_fixes(fixes, music)
    assert fix.status == FIX
    apply_fix(fix)
    assert statuses(plan_fixes(fixes, music)) == [("music", ALREADY_FIXED)]


def test_missing_music_folder(app_dirs):
    assert statuses(plan_fixes(FIXES, app_dirs / "nowhere")) == [("nowhere", NOT_FOUND)]
