# Songs download

Download songs and whole playlists from YouTube as MP3 files, from one small window.

**[Leer en español](LEEME.md)**

What it does for you:

- Saves each song as an MP3 named **"Artist - Song"**, with the right artist, title and cover picture inside, so phones and music players show them nicely.
- Downloads **whole playlists**, each into its own folder.
- **Cuts the silence** at the start and end of each song.
- Adds the **lyrics** of each song (when they can be found).
- Works in **English and Spanish**.

It runs on Windows 10 and 11.

## Contents

1. [Install (once)](#1-install-once)
2. [Quick start](#2-quick-start)
3. [Using the app](#3-using-the-app)
4. [Options](#4-options)
5. [Playlists](#5-playlists)
6. [How songs are named](#6-how-songs-are-named)
7. [Cutting the silence](#7-cutting-the-silence)
8. [Lyrics](#8-lyrics)
9. [Fixing a wrong name](#9-fixing-a-wrong-name)
10. [When something goes wrong](#10-when-something-goes-wrong)
11. [For advanced users: the command line](#11-for-advanced-users-the-command-line)
12. [What's in the folder](#12-whats-in-the-folder)
13. [About](#13-about)

---

## 1. Install (once)

You need four things. It takes about 10 minutes and everything is free.

**Before you start: how to open PowerShell.** Some steps ask you to type a command in PowerShell, Windows' command window. Press the **Windows key**, type `powershell` and press **Enter**. To run a command, type it (or paste it with a right-click) and press **Enter**.

### Step 1: Install Python

Python is the language the app is written in.

1. Open the **Microsoft Store**, search for **Python Install Manager** and press **Install** (or **Get**).
2. Open PowerShell and type:

   ```
   python --version
   ```

   The first time, it may ask you a few setup questions: accept the suggested answers (press **Enter** or **Y**). If you have no Python yet, it downloads the newest one by itself. When it shows something like `Python 3.14.0`, Python is ready.

*Other ways to get it: the "Python install manager" from python.org/downloads, or this command in PowerShell: `winget install 9NQ7512CXL7T`*

### Step 2: Install two helper programs

In PowerShell, run these two lines, one at a time:

```
winget install --id Gyan.FFmpeg -e
winget install --id DenoLand.Deno -e
```

- **ffmpeg** converts the songs to MP3 and cuts the silence.
- **Deno** is needed to download from YouTube.

### Step 3: Install the Python add-ons

**Close PowerShell and open a new one** (so Windows finds the programs you just installed). Then run this line:

```
python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk
```

What they are, in case you're curious:

- **yt-dlp** downloads from YouTube.
- **mutagen** writes the song's name, artist, lyrics and cover inside the MP3.
- **numpy** measures the volume to find the silence.
- **sv-ttk** gives the window its Windows 11 look (optional: without it the app looks plainer but works the same).

### Step 4: Check that everything is there

Run these three lines. Each one should show a version number, not an error:

```
python --version
ffmpeg -version
deno --version
```

Deno must be version 2.3.0 or newer.

### Step 5: Get the app

1. On this project's GitHub page, press the green **Code** button and choose **Download ZIP**.
2. Right-click the downloaded file, choose **Extract All…**, and put the folder wherever you like (for example, in your Music folder).

### Step 6: Open the app

Double-click **`songs download.pyw`**. If Windows asks which program to use, choose **Python**.

The app opens in the language of Windows (English or Spanish). The **Español / English** button changes it at any time.

Every time it opens, the app checks that everything is installed:

- If a Python add-on is missing, it shows a message with the command from Step 3.
- If ffmpeg or Deno is missing, a red line starting with **PROBLEM** appears in the app, with the command from Step 2.

---

## 2. Quick start

1. Open **`links.txt`** (next to the app) with Notepad and paste YouTube links, **one per line**. They can be songs, playlists, or both. Save it.
2. Open the app and press **▶ Do everything**.
3. Press **Open music folder** to see your songs.

To get a single song quickly: paste its link in the app and press **Download**.

---

## 3. Using the app

**Links file.** The app reads your links from `links.txt` next to the app. **Choose…** lets you use another `.txt` file instead; **Default** goes back to `links.txt`. The app remembers your choice.

**Paste a link.** Paste one link and press **Download** (or Enter).
- With **"also trim and add lyrics"** ticked, the song gets the whole treatment.
- Unticked, it is only downloaded.

**The four main buttons:**

- **Download list**: downloads every link in the links file. Only **new** songs: anything already downloaded is skipped, so you can run it as often as you like.
- **Trim silence**: cuts the silence of every song that hasn't been trimmed yet.
- **Add lyrics**: adds lyrics to every song that doesn't have them yet.
- **▶ Do everything**: the three above, one after the other.

**Other buttons:**

- **Open music folder**: opens the folder with your songs.
- **⚙ Options**: see [Options](#4-options).
- **Español / English**: changes the language of the whole app. The button shows the language you will switch **to**.
- **?**: short help, the install commands, a button that copies the Step 3 command, and a button that opens this manual.

**While the app is working:**

- **Total** shows the whole task (for example, "link 2 of 5 · song 7 of 31"). **File** shows the current song.
- The other buttons wait until it finishes. **Cancel**, **?**, **Open music folder** and the language button keep working.
- **Cancel** always stops at a **safe point**, so no song is ever left broken. Press the same button again later and it continues where it stopped.
- If you close the window, the app asks whether to cancel, then closes by itself at the safe point.

**When it finishes,** the line at the bottom says:

- **Complete!** Everything went fine.
- **Complete: 2 links failed, 3 without lyrics, 1 warning (see log).** Read the orange and red lines in the log.
- **Cancelled. Run it again to continue where it stopped.** You pressed Cancel.

**The log** (the "Show log" switch) shows what the app is doing, step by step: songs saved (green), warnings (orange) and errors (red). The grey lines come from the downloader itself and are always in English. A copy of each log is saved for 7 days in `machinery\data\logs\`.

---

## 4. Options

Press **⚙ Options**:

- **Music folder**: the name of the folder for your songs (it's next to the app). If you change it, songs already downloaded stay in the old folder; move them yourself.
- **File names**: "Artist - Song" (the default) or just "Song".
- **Pause between downloads**: a short random wait between songs (3 to 8 seconds by default), so YouTube doesn't block you. Make it longer if many downloads start failing.
- **Add pasted links to the links file**: also saves every link you paste into `links.txt`.
- **Silence is below**: how quiet a sound must be to count as silence. The default, -50, is very quiet. Use -60 to keep very soft song intros and endings. Use -40 to also remove hiss or noise at the ends.
- **Silence to keep**: how much silence to leave before and after the music (0.1 and 0.5 seconds by default), so the first note and the fade-out are never cut.
- **Replace lyrics that are already there**: look up lyrics again even for songs that have them.
- **Update yt-dlp**: installs the newest version of the downloader (the result appears in the log). Then close and reopen the app.
- **Restore defaults**: puts every option back as it was.

---

## 5. Playlists

**Saved as one song** (in `music\`):

- a normal video: `youtube.com/watch?v=...`
- a song you opened **inside** a playlist or a Mix: `youtube.com/watch?v=...&list=...` (only that song is downloaded)
- `youtu.be/...`, `youtube.com/shorts/...`, YouTube Music songs

**Saved as a playlist** (every song, in `music\<playlist name>\`):

- a playlist's own page: `youtube.com/playlist?list=...`
- YouTube Music playlists and albums
- a whole channel: `youtube.com/@Channel/videos` (careful, it can be a lot)

To get a playlist's link, open the playlist itself (not one of its songs), or use its **Share** button. The log shows "(song)" or "(PLAYLIST)" next to each link.

Good to know:

- Each playlist folder is complete, even if you also downloaded some of its songs separately (those songs then exist twice, once in each place).
- If you leave a playlist's link in `links.txt`, its folder stays up to date: songs added to the playlist on YouTube are downloaded next time.
- A private or deleted video doesn't stop the rest of the playlist. The playlist is reported as failed, and the next run only retries what is missing.
- To download a playlist again from scratch, delete its folder in `music\` and its file in `machinery\data\playlist_archives\`.
- If a playlist is renamed on YouTube, new songs go to a folder with the new name.

---

## 6. How songs are named

The app names each song **"Artist - Song.mp3"**. It decides the name in this order:

1. **YouTube's own music information.** That's the "Music" box shown under many official videos, and every video from an "Artist - Topic" channel. This is the most reliable source.
2. **The video title**, split at " - " (a dash with spaces around it, so names like "Jay-Z" stay whole). Words about the *video* are removed first: (Official Music Video), [HD], (Lyrics), (Video Oficial), (Letra)… Words about the *song* are kept, like (Remastered 2009), (Live) or "ft. Someone".
3. **No dash in the title:** the title is the song and the channel name is the artist.

The same artist and title are stored inside the MP3, which is what phones and music players show. The cover picture is the video's thumbnail.

Characters that Windows doesn't allow in file names are swapped for similar-looking ones. For example, "AC/DC" becomes "AC⧸DC" in the file name, while the artist stored inside the MP3 stays "AC/DC".

**If a song with the same name is already there:**

- If it is the **same video**, it is skipped. No duplicate is made.
- If it is a **different video**, the new one gets its video code added: "Song [a1B2c3D4e5F].mp3". Nothing is skipped without telling you.

**Limits:** titles written "Song - Artist" or "Song | Artist" can't be told apart automatically. The log line **"Saved: ..."** shows each name; fix wrong ones as shown in [Fixing a wrong name](#9-fixing-a-wrong-name).

---

## 7. Cutting the silence

For every song not trimmed yet, the app:

1. Listens to the song and finds where the music really starts and ends. Anything quieter than the **"Silence is below"** option counts as silence.
2. Cuts the silence before and after, leaving a small margin (the **"Silence to keep"** option).
3. Cuts **without converting the song again**, so there is no loss of quality. The name, cover and lyrics stay.
4. Marks the song as trimmed, so it is skipped instantly next time. Songs with almost no silence (under a quarter of a second) are left as they are, and marked too.

It works on several songs at the same time (up to 4, depending on your computer), so the first run on a big music folder is much faster.

It only removes **silence**. Spoken intros, applause or the end of a music video stay.

A warning saying **"no sound above ..."** usually means a broken download. See [When something goes wrong](#10-when-something-goes-wrong).

---

## 8. Lyrics

Lyrics come from **LRCLIB** (lrclib.net), a free lyrics database. You don't need an account.

For each song without lyrics, the app looks for:

1. the same artist and title, with the same length (give or take 2 seconds);
2. the same artist and title, any length (music videos are often longer than the album version, but the lyrics are the same);
3. a search, accepted only if the artist **and** the title really match.

Each look-up is also tried with simpler names. For example, "Song (Rock Cover by Some Band)" becomes "Song", "Song ft. Someone" becomes "Song", and "Artist A, Artist B" becomes "Artist A". The log shows what each song was matched with, so a wrong match is easy to spot.

The lyrics are stored inside the MP3 as plain text, where Musicolet, Poweramp, foobar2000, iTunes and most music players look for them. Instrumental songs get the text "[Instrumental]" so they aren't looked up again. **To see the lyrics on your phone, copy the songs to it again** and let the music player scan them.

Songs without lyrics are listed in `machinery\data\lyrics_not_found.txt`. What you can do:

- **The name is wrong:** fix it (see [Fixing a wrong name](#9-fixing-a-wrong-name)) and press **Add lyrics** again.
- **It's a cover by a performer LRCLIB doesn't know:** tell the app to look it up as the original song. Open `machinery\corrections.py` with Notepad and add a line to `LYRICS_LOOKUP_AS`, following the example written there.
- **Parodies, very unknown songs, or titles stored in another alphabet** may simply not be in LRCLIB. Most music players (Musicolet too) let you add lyrics by hand.

A red line saying **"ERROR contacting LRCLIB"** means a network problem. Nothing is written, and the song is tried again next time.

---

## 9. Fixing a wrong name

1. Open `machinery\corrections.py` with Notepad. Near the top, between `NAME_FIXES = {` and `}`, add one entry per song, like this:

   ```
   "Current name exactly as it is.mp3":
       ("Artist - Title.mp3", "Artist", "Title"),
   ```

   Copy the current name from File Explorer (select the file, press **F2**, then **Ctrl+C**) so it matches exactly. File names can't contain `\ / : * ? " < > |`; the artist and title can. Save the file.

2. Open PowerShell **in the app's folder**. In File Explorer, open the folder, click the address bar, type `powershell` and press **Enter**. Then run:

   ```
   python -m machinery fix-names
   ```

3. It shows what it will do, and changes nothing until you type **y** and press Enter.

Good to know:

- It finds the song in `music\` and in every playlist folder.
- It changes the file name, and the artist and title stored inside the MP3. The sound, cover, lyrics and everything else stay as they are.
- It can also fix capital letters, so that all songs of a band show the same name. Otherwise players may show "The Band" and "The band" as two different artists.
- To change only the artist and title inside the MP3, use the same file name on both sides.
- Entries already applied can stay in the list. They show as "already fixed".

After fixing names, press **Add lyrics**: songs whose lyrics weren't found under the wrong name get another chance.

---

## 10. When something goes wrong

**The app says a Python add-on is missing.**
Run the command from [Step 3](#step-3-install-the-python-add-ons):
`python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk`

**PowerShell says "python" is not recognized.**
Install Python ([Step 1](#step-1-install-python)), then close PowerShell and open it again. If it still fails, open **Python Install Manager** from the Start menu and accept its suggestions, or type `py` instead of `python`.

**A red line says "PROBLEM: ffmpeg not found" or "deno not found".**
Install it with its command from [Step 2](#step-2-install-two-helper-programs), then close and reopen the app.

**Warnings that say "Signature solving failed" or "n challenge solving failed".**
Don't ignore these: they mean YouTube changed something and songs may download in **worse quality**, very slowly, or not at all.
1. Press **⚙ Options → Update yt-dlp**, then close and reopen the app.
2. Check that Deno is up to date: `deno --version` must show 2.3.0 or newer (update it with `winget upgrade --id DenoLand.Deno -e`).
3. Download the affected songs again (next problem). In the log of that run, a line like `[info] <code>: Downloading 1 format(s): 251` tells the quality: **251** or **140** is normal, any other number is worse.

**Downloading one song again** (bad quality, broken, or cut too much):
1. Delete the song from `music\`.
2. Open `machinery\data\downloaded.txt` with Notepad and delete the line with its video code (`youtube <code>`). If it came from a playlist, the line is in that playlist's file in `machinery\data\playlist_archives\`.
3. Download it again: paste its link, or press **Download list**.

**Many downloads fail at once** ("Sign in to confirm you're not a bot", "HTTP Error 403", "Requested format is not available").
First press **⚙ Options → Update yt-dlp**. If it keeps happening, wait a while and make the pause between downloads longer. Running a task again is always safe.

**An orange line in the log mentions "settings.json".**
The settings file was edited by hand (or is damaged) and one value is not valid. The app uses the default value for it instead, so nothing breaks. To fix it for good, open **⚙ Options**, check the values and press **Save**.

**One link keeps failing.**
Usually the video is private, deleted, age-restricted or blocked in your country.

**A song has a wrong name.**
See [Fixing a wrong name](#9-fixing-a-wrong-name).

**Trimming left hiss or noise at the ends.**
In Options, set "Silence is below" to -40. Then, in PowerShell in the app's folder, trim that song again:
`python -m machinery trim --redo --input "music\Artist - Song.mp3"`

**Trimming cut part of a soft intro or ending.**
In Options, set "Silence is below" to -60 and keep 1.0 second after. Then download that song again (see above).

**The window doesn't open, or closes at once.**
Open PowerShell in the app's folder and run `python "songs download.pyw"`: any error message appears there. The files in `machinery\data\logs\` also show what the last tasks did.

---

## 11. For advanced users: the command line

Everything the buttons do can also be run from PowerShell, for example to automate it. The commands use the same options and language as the app. Open PowerShell **in the app's folder** (the one with `songs download.pyw`):

```
python -m machinery download        same as "Download list"
python -m machinery trim            same as "Trim silence"
python -m machinery lyrics          same as "Add lyrics"
python -m machinery fix-names       see "Fixing a wrong name"
```

Extra choices:

```
python -m machinery trim --dry-run
    only shows what it would do; changes nothing
python -m machinery trim --threshold -40 --keep-before 0.1 --keep-after 1.0
    other trimming settings, just for this run
python -m machinery trim --redo
    trims again the songs already trimmed
python -m machinery trim --input "music\Artist - Song.mp3"
    one song (or a folder)
python -m machinery trim --input "D:\Songs" --output "D:\Songs trimmed"
    any folder, saving trimmed copies somewhere else
python -m machinery lyrics --dry-run
    only looks up and reports
python -m machinery lyrics --input "music\Artist - Song.mp3" --redo
    replaces ONE song's lyrics (if nothing is found, the old ones stay)
```

Add `--help` to any command to see all its choices.

---

## 12. What's in the folder

```
songs download.pyw   the app: double-click it
README.md            this manual
LEEME.md             this manual in Spanish
LICENSE              the license (see "About")
links.txt            your links, one per line (created the first time)
music\               your songs; each playlist gets its own folder
machinery\           everything the app needs to work
```

You never need to open `machinery`, but don't delete it. Inside it:

- **`data\`** holds your settings and records. It is created by itself and is personal:
  - `settings.json`: your options and language;
  - `downloaded.txt` and `playlist_archives\`: which songs were already downloaded. **Keep them:** they are how the app skips what is done;
  - `failed.txt`: links that failed in the last "Download list";
  - `lyrics_not_found.txt`: songs without lyrics after the last search;
  - `logs\`: one log per task, deleted after 7 days;
  - `temp\`: work files while downloading (normally empty).
- **`corrections.py`** holds your hand-made fixes (sections 8 and 9).
- **The rest** is the program itself (`core\` downloads, trims and finds lyrics; `gui\` is the window; `cli\` is the command line; `i18n\` holds the texts in both languages; `tests\` checks that everything works).

### For developers

Each folder and file inside `machinery` starts with a short explanation of what it does; `machinery\__init__.py` is the overview.

The automated tests check the whole app (naming rules, settings, translations, trimming, downloads from a local test server, the command line and the window) without touching your songs or needing the internet. Run them from the app's folder:

```
python -m pip install pytest
python -m pytest machinery
```

The full run takes under a minute. `python -m pytest machinery -m "not slow and not gui"` runs only the quick ones. See `machinery\tests\__init__.py` for more.

---

## 13. About

**Use it responsibly.** YouTube's Terms of Service only allow downloading through YouTube's own features. Downloading your own videos or freely licensed music is fine; for anything else, you are responsible for how you use this program.

**Built with** [yt-dlp](https://github.com/yt-dlp/yt-dlp) (downloading), [ffmpeg](https://ffmpeg.org) and [Deno](https://deno.com) (helper programs), [mutagen](https://github.com/quodlibet/mutagen) (song information), [numpy](https://numpy.org) (silence detection), [Sun Valley ttk theme](https://github.com/rdbende/Sun-Valley-ttk-theme) (the window's look), and lyrics from [LRCLIB](https://lrclib.net).

**License.** This program is free software under the GNU Affero General Public License v3. See [LICENSE](LICENSE).
