# Changelog

What changed in each version of Songs download. The newest version is at the top.

How to write it: one section per version, `## <version> (<date>)`, with
short lines that a user understands. Until a version is released, its date
is `(unreleased)`; the release refuses to publish a version without a date.
The section's text becomes the release notes on GitHub.

## 1.0.0 (2026-12-10)

The first public version.

**Downloading**
- Songs and whole playlists from YouTube as MP3 files named "Artist - Song", with artist, title and cover inside.
- `? Artist - Song` lines find the song on YouTube by name, preferring official audio and "audio"/"lyrics" uploads.
- Each playlist folder gets a `.m3u8` file with the songs in YouTube's order (Musicolet can import it).
- Square covers, retry of failed links, and a pause between downloads so YouTube doesn't block you.

**Improving the songs**
- Cuts the silence at the start and end, without converting the song again.
- Makes every song about equally loud, without losing quality (and can undo it).
- Adds the lyrics from LRCLIB.
- "Check library" lists what's missing and songs you have twice.

**The app**
- English and Spanish, a Windows 11 look, right-click menus, and a window that reopens where you left it.
- Warns when yt-dlp is old and updates it with one button.
- Without an internet connection, it says so clearly instead of starting a download that can only fail.
- A Windows installer (it includes Python, ffmpeg and Deno, and downloads yt-dlp from PyPI while installing), or a ZIP for people who already use Python (it includes ffmpeg and Deno).
