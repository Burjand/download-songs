# Songs download

Download songs and whole playlists from YouTube as MP3 files, from one small window.

**[Leer en español](LEEME.md)**

What it does for you:

- Saves each song as an MP3 named **"Artist - Song"**, with the right artist, title and a square cover picture inside, so phones and music players show them nicely.
- Downloads **whole playlists**, each into its own folder, keeping the playlist's order.
- No link at hand? Write **`? Artist - Song`** and it finds the song on YouTube.
- **Cuts the silence** at the start and end of each song.
- Makes every song **about equally loud**, without losing quality.
- Adds the **lyrics** of each song (when they can be found).
- **Checks your library**: what's missing, and songs you have twice.
- Works in **English and Spanish**.

It runs on Windows 10 and 11. It needs an **internet connection** to download songs and lyrics; cutting the silence, evening the volume and checking your library work without it.

> **Use it responsibly.** Only download what you have the right to keep, such as your own videos or music with a free licence. YouTube's terms only allow downloading through YouTube's own features; how you use this program is your responsibility. See [About](#16-about).

## Contents

1. [Install (once)](#1-install-once)
2. [Quick start](#2-quick-start)
3. [Using the app](#3-using-the-app)
4. [Options](#4-options)
5. [Playlists](#5-playlists)
6. [Searching by name](#6-searching-by-name)
7. [How songs are named](#7-how-songs-are-named)
8. [Cutting the silence](#8-cutting-the-silence)
9. [Even volume](#9-even-volume)
10. [Lyrics](#10-lyrics)
11. [Check library](#11-check-library)
12. [Fixing a wrong name](#12-fixing-a-wrong-name)
13. [When something goes wrong](#13-when-something-goes-wrong)
14. [For advanced users: the command line](#14-for-advanced-users-the-command-line)
15. [What's in the folder](#15-whats-in-the-folder)
16. [About](#16-about)

---

## 1. Install (once)

There are two ways. Both are free and give you the same app.

- **The installer** (easiest): one file that includes everything. Choose this if you're not sure.
- **The ZIP**: for people who already use Python, or want to see and change how the app works.

Both need an internet connection while installing.

### Option A: the installer (recommended)

1. Go to this project's **[Releases page](https://github.com/Burjand/download-songs/releases/latest)** and download **`Songs-download-setup-<version>.exe`**.
2. Open it. Windows may show **"Windows protected your PC"**, because the app is new and not signed with a paid certificate. Press **More info**, then **Run anyway**.
3. Follow the steps. One of them asks **where your songs should go**: by default, a **Songs download** folder in your Music folder. Your `links.txt` goes there too.
4. At the end it downloads yt-dlp and the other parts the app needs from PyPI, the official Python package site (about a minute: keep the internet connected). If that fails, the app offers to download them the first time it opens.
5. Done: open **Songs download** from the Start menu.

It installs only for your Windows user, and doesn't need administrator rights. Python, ffmpeg and Deno come inside it; nothing else on your computer changes. To update, download and run the newest installer: your songs, links and settings stay. To uninstall, use **Windows Settings → Apps**; your songs, `links.txt` and settings are kept.

### Option B: the ZIP, with your own Python

The ZIP contains **everything the app needs except Python and its add-ons** (a few Python packages, installed with one command). The two helper programs, **ffmpeg** and **Deno**, are already inside it. It takes about 5 minutes.

**Before you start: how to open PowerShell.** Some steps ask you to type a command in PowerShell, Windows' command window. Press the **Windows key**, type `powershell` and press **Enter**. To run a command, type it (or paste it with a right-click) and press **Enter**.

#### Step 1: Get the app

1. On the **[Releases page](https://github.com/Burjand/download-songs/releases/latest)**, download **`Songs-download-<version>.zip`**.
2. Right-click the downloaded file, choose **Extract All…**, and put the folder wherever you like (for example, in your Music folder).

Use the file from the Releases page, not the green **Code → Download ZIP** button: that one gives only the code, without ffmpeg and Deno, and it may be unfinished (see [Using the code instead](#using-the-code-instead)).

#### Step 2: Install Python

Python is the language the app is written in.

1. Open the **Microsoft Store**, search for **Python Install Manager** and press **Install** (or **Get**).
2. Open PowerShell and type:

   ```
   python --version
   ```

   The first time, it may ask you a few setup questions: accept the suggested answers (press **Enter** or **Y**). If you have no Python yet, it downloads the newest one by itself. When it shows something like `Python 3.14.0`, Python is ready.

*Other ways to get it: the "Python install manager" from python.org/downloads, or this command in PowerShell: `winget install 9NQ7512CXL7T`*

#### Step 3: Install the Python add-ons

**Close PowerShell and open a new one** (so Windows finds the Python you just installed). Then run this line:

```
python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk
```

When it finishes, it says `Successfully installed` and a list of names. What they are, in case you're curious:

- **yt-dlp** downloads from YouTube.
- **mutagen** writes the song's name, artist, lyrics and cover inside the MP3.
- **numpy** measures the volume to find the silence.
- **sv-ttk** gives the window its Windows 11 look (optional: without it the app looks plainer but works the same).

#### Step 4: Open the app

Double-click **`songs download.pyw`**. If Windows asks which program to use, choose **Python**.

The app opens in the language of Windows (English or Spanish). The **Español / English** button changes it at any time.

Every time it opens, the app checks that everything is there:

- If a Python add-on is missing, it shows a message with the command from Step 3.
- If ffmpeg or Deno is missing (the `bin` folder was deleted, or you use the code instead of the ZIP), a red line starting with **PROBLEM** appears in the app, with the command that installs it.

#### Using the code instead

The code (from the green **Code** button, or `git clone`) is the same app without the `bin` folder. To use it, follow Steps 2 to 4, and also install ffmpeg and Deno, one line at a time:

```
winget install --id Gyan.FFmpeg -e
winget install --id DenoLand.Deno -e
```

Then close PowerShell, open a new one, and check them: `ffmpeg -version` and `deno --version` must show a version number (Deno 2.3.0 or newer).

---

## 2. Quick start

1. Open **`links.txt`** (next to the app) with Notepad and paste YouTube links, **one per line**. They can be songs, playlists, or both. No link? Write the song's name after a question mark instead, like `? Artist - Song`. Save it.
2. Open the app and press **▶ Do everything**.
3. Press **Open music folder** to see your songs.

To get a single song quickly: paste its link (or type `? Artist - Song`) in the box at the top of the app and press **Download**.

Keep the computer connected to the internet while it downloads. If there is no connection, the app says so and doesn't start (see [When something goes wrong](#13-when-something-goes-wrong)).

---

## 3. Using the app

**Links file.** The app reads your links from `links.txt` next to the app. **Edit links** opens it in Notepad. **Choose…** lets you use another `.txt` file instead; **Default** goes back to `links.txt`. The app remembers your choice.

**Link or search.** Paste one link, or type `?` and a song's name (see [Searching by name](#6-searching-by-name)), then press **Download** (or Enter). Right-click the box for **Paste** (and Cut, Copy, Select all). If you type a name without the `?`, the app asks whether to search for it.
- With **"also trim, even volume and add lyrics"** ticked, the song gets the whole treatment.
- Unticked, it is only downloaded.

**The main buttons:**

- **Download list**: downloads every link in the links file. Only **new** songs: anything already downloaded is skipped, so you can run it as often as you like.
- **Trim silence**: cuts the silence of every song that hasn't been trimmed yet.
- **Even volume**: makes every song about equally loud (see [Even volume](#9-even-volume)).
- **Add lyrics**: adds lyrics to every song that doesn't have them yet.
- **▶ Do everything**: the four above, one after the other.

**Other buttons:**

- **↻ Retry failed links**: downloads again only the links that failed last time (the button shows how many). It is greyed out when nothing failed.
- **Check library…**: a report of what still needs doing, and songs you have twice (see [Check library](#11-check-library)).
- **Open music folder**: opens the folder with your songs.
- **⚙ Options**: see [Options](#4-options).
- **Español / English**: changes the language of the whole app. The button shows the language you will switch **to**.
- **?**: short help, the version, and a button that opens this manual. The installed version also shows where your files are; the ZIP version shows the install commands, with a button that copies the Step 3 command.

**While the app is working:**

- **Total** shows the whole task (for example, "link 2 of 5 · song 7 of 31"). **File** shows the current song.
- The other buttons wait until it finishes. **Cancel**, **?**, **Open music folder** and the language button keep working.
- **Cancel** always stops at a **safe point**, so no song is ever left broken. Press the same button again later and it continues where it stopped.
- If you close the window, the app asks whether to cancel, then closes by itself at the safe point.
- You can use other windows meanwhile. When a task that took more than 30 seconds ends while you are in another window, the app's **taskbar button flashes** and Windows plays its sound.

**When it finishes,** the line at the bottom says:

- **Complete!** Everything went fine.
- **Complete: 2 links failed, 3 without lyrics, 1 warning (see log).** Read the orange and red lines in the log.
- **Cancelled. Run it again to continue where it stopped.** You pressed Cancel.

**The log** (the "Show log" switch) shows what the app is doing, step by step: songs saved (green), warnings (orange) and errors (red). The grey lines come from the downloader itself and are always in English. Right-click it to **copy** lines, for example an error message to ask for help. A copy of each log is saved for 7 days in `machinery\data\logs\`.

**The window** opens where you left it last time, with the same size (or maximized, if it was). If that place is no longer on screen, for example after unplugging a second monitor, it opens in the normal place.

**"yt-dlp is 45 days old".** yt-dlp, the downloader inside the app, needs updating every few weeks because YouTube keeps changing. When it is more than 40 days old, an orange line at the top says so. Press **Update now**, wait for the log to say it's done, then close and reopen the app.

---

## 4. Options

Press **⚙ Options**:

- **Music folder**: the name of the folder for your songs (it's next to the app). If you change it, songs already downloaded stay in the old folder; move them yourself.
- **File names**: "Artist - Song" (the default) or just "Song".
- **Pause between downloads**: a short random wait between songs (3 to 8 seconds by default), so YouTube doesn't block you. Make it longer if many downloads start failing.
- **Add pasted links to the links file**: also saves every link you paste into `links.txt`. For a search, the link it found is saved.
- **Square covers**: keeps the centre square of each song's picture (on by default). Turn it off to keep the whole wide video picture.
- **Silence is below**: how quiet a sound must be to count as silence. The default, -50, is very quiet. Use -60 to keep very soft song intros and endings. Use -40 to also remove hiss or noise at the ends.
- **Silence to keep**: how much silence to leave before and after the music (0.1 and 0.5 seconds by default), so the first note and the fade-out are never cut.
- **Even the volume in "Do everything" and for pasted links**: on by default. The **Even volume** button works either way.
- **Target volume**: how loud songs should be, in LUFS. The default, -14, is about what YouTube and Spotify use. A lower number (like -18) makes all songs quieter, but lets more quiet songs reach it without distorting.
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

- Each playlist folder is complete, even if you also downloaded some of its songs separately (those songs then exist twice, once in each place). [Check library](#11-check-library) finds those copies and can remove the ones in the main folder.
- If you leave a playlist's link in `links.txt`, its folder stays up to date: songs added to the playlist on YouTube are downloaded next time.

**Keeping the playlist's order.** Music players show a folder's songs by name, so the order the playlist has on YouTube is lost. That's why each playlist folder also gets a small playlist file, **`<playlist name>.m3u8`**, listing its songs in YouTube's order. It is updated every time you download that playlist. To use it on your phone:

1. Copy the playlist's folder to the phone as usual (the `.m3u8` file is inside it).
2. On the phone, open a file manager, find the `.m3u8` file and tap it (or use **Open with…**) and choose **Musicolet**.
3. Choose **"Add to Musicolet's playlist"** and create a new playlist.
4. Check that the number of songs found matches the folder. Musicolet finds each song by its file name, so don't rename the files on the phone.

When the playlist changes later, delete the old playlist in Musicolet before importing the new file; otherwise the new songs are added at the end. Other players (Poweramp, VLC…) can open `.m3u8` files too.
- A private or deleted video doesn't stop the rest of the playlist. The playlist is reported as failed, and the next run only retries what is missing.
- To download a playlist again from scratch, delete its folder in `music\` and its file in `machinery\data\playlist_archives\`.
- If a playlist is renamed on YouTube, new songs go to a folder with the new name.

---

## 6. Searching by name

When you don't have a link, write the song's name on a line that starts with a **question mark**, in `links.txt` or in the box at the top of the app:

```
? Artist - Song
```

The app searches YouTube and looks at the first results. It **prefers**, in this order:

1. YouTube's official audio of the song (from the artist's "Topic" channel);
2. videos whose title says **audio**, **HQ**, **lyrics** or **letra**: they usually have just the song, without video scenes or intros;
3. other videos, with official music videos last (they often have intros or extra scenes).

Live versions, covers, karaoke, remixes, "slowed", "8D" and similar versions are skipped, **unless your search asks for one** (for example `? Artist - Song live`). Very long videos and live streams are skipped too.

After the song is downloaded, the app **replaces the line** in `links.txt` with the link it found, keeping your search as a note after `#`:

```
https://www.youtube.com/watch?v=...  # ? Artist - Song
```

That way the same video is used every time, and you can see what was picked. The log also shows the chosen video's title and channel. **If it picked the wrong one:** replace that line with the right link, delete the wrong song, and download again.

---

## 7. How songs are named

The app names each song **"Artist - Song.mp3"**. It decides the name in this order:

1. **YouTube's own music information.** That's the "Music" box shown under many official videos, and every video from an "Artist - Topic" channel. This is the most reliable source.
2. **The video title**, split at " - " (a dash with spaces around it, so names like "Jay-Z" stay whole). Words about the *video* are removed first: (Official Music Video), [HD], (Lyrics), (Video Oficial), (Letra)… Words about the *song* are kept, like (Remastered 2009), (Live) or "ft. Someone".
3. **No dash in the title:** the title is the song and the channel name is the artist.

The same artist and title are stored inside the MP3, which is what phones and music players show. The cover picture is the video's thumbnail, cut to its centre square (most music thumbnails are a square album cover with bars at the sides). The **Square covers** option turns this off.

Characters that Windows doesn't allow in file names are swapped for similar-looking ones. For example, "AC/DC" becomes "AC⧸DC" in the file name, while the artist stored inside the MP3 stays "AC/DC".

**If a song with the same name is already there:**

- If it is the **same video**, it is skipped. No duplicate is made.
- If it is a **different video**, the new one gets its video code added: "Song [video-code].mp3". Nothing is skipped without telling you.

**Limits:** titles written "Song - Artist" or "Song | Artist" can't be told apart automatically. The log line **"Saved: ..."** shows each name; fix wrong ones as shown in [Fixing a wrong name](#12-fixing-a-wrong-name).

---

## 8. Cutting the silence

For every song not trimmed yet, the app:

1. Listens to the song and finds where the music really starts and ends. Anything quieter than the **"Silence is below"** option counts as silence.
2. Cuts the silence before and after, leaving a small margin (the **"Silence to keep"** option).
3. Cuts **without converting the song again**, so there is no loss of quality. The name, cover and lyrics stay.
4. Marks the song as trimmed, so it is skipped instantly next time. Songs with almost no silence (under a quarter of a second) are left as they are, and marked too.

It works on several songs at the same time (up to 4, depending on your computer), so the first run on a big music folder is much faster.

It only removes **silence**. Spoken intros, applause or the end of a music video stay.

A warning saying **"no sound above ..."** usually means a broken download. See [When something goes wrong](#13-when-something-goes-wrong).

---

## 9. Even volume

Videos are uploaded at very different volumes. YouTube evens this out only while you watch, so downloaded songs keep the differences, and you notice them when your player shuffles. **Even volume** fixes that. For every song not evened yet, the app:

1. Measures how loud the song **sounds** to people (in LUFS, the unit YouTube and Spotify use), and its loudest peak.
2. Brings it to the **Target volume** in Options (-14 LUFS by default), in small steps of 1.5 dB, which is about the smallest difference you can hear.
3. Never makes a song so loud that it would distort. A quiet song is only raised as far as is safe, and the log says so.
4. Writes the change into the MP3's own volume setting, **without converting the song again**. So there is no loss of quality, and every player (on any phone or computer) plays it at the new volume.
5. Notes the change inside the song, so it is skipped next time.

It works on several songs at the same time, like trimming. If you change the target later, press **Even volume** again: the songs are adjusted to the new target.

**It can be undone**, exactly. In PowerShell, in the app's folder:

```
python -m machinery volume --undo
```

---

## 10. Lyrics

Lyrics come from **LRCLIB** (lrclib.net), a free lyrics database. You don't need an account.

For each song without lyrics, the app looks for:

1. the same artist and title, with the same length (give or take 2 seconds);
2. the same artist and title, any length (music videos are often longer than the album version, but the lyrics are the same);
3. a search, accepted only if the artist **and** the title really match.

Each look-up is also tried with simpler names. For example, "Song (Rock Cover by Some Band)" becomes "Song", "Song ft. Someone" becomes "Song", and "Artist A, Artist B" becomes "Artist A". The log shows what each song was matched with, so a wrong match is easy to spot.

The lyrics are stored inside the MP3 as plain text, where Musicolet, Poweramp, foobar2000, iTunes and most music players look for them. Instrumental songs get the text "[Instrumental]" so they aren't looked up again. **To see the lyrics on your phone, copy the songs to it again** and let the music player scan them.

Songs without lyrics are listed in `machinery\data\lyrics_not_found.txt`. What you can do:

- **The name is wrong:** fix it (see [Fixing a wrong name](#12-fixing-a-wrong-name)) and press **Add lyrics** again.
- **It's a cover by a performer LRCLIB doesn't know:** tell the app to look it up as the original song. Open `machinery\corrections.py` with Notepad and add a line to `LYRICS_LOOKUP_AS`, following the example written there.
- **Parodies, very unknown songs, or titles stored in another alphabet** may simply not be in LRCLIB. Most music players (Musicolet too) let you add lyrics by hand.

A red line saying **"ERROR contacting LRCLIB"** means a network problem. Nothing is written, and the song is tried again next time.

---

## 11. Check library

**Check library…** reads every song in your music folder and shows a report. Reading changes nothing. It lists:

- **Songs that are also in a playlist folder**: the same video in the main folder and inside a playlist's folder (this happens when you downloaded a song alone and later in a playlist).
- songs whose cover isn't square;
- songs not trimmed yet, not evened yet, or without lyrics: press **Trim silence**, **Even volume** or **Add lyrics**;
- songs without a cover (the video had no picture, or the song didn't come from this app);
- songs that can't be read (probably damaged: download them again).

Two buttons in the report can fix things for you:

- **Send … to the Recycle Bin**: removes the **main-folder** copies of songs that are in a playlist folder. The playlist copy stays, so the playlist is still complete. The app asks first, and you can restore them from the Recycle Bin. They won't be downloaded again.
- **Make … square**: makes those covers square. The sound is not touched.

The report is also written in the log.

---

## 12. Fixing a wrong name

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

## 13. When something goes wrong

**A message says "No internet connection".**
The app needs the internet to download songs, lyrics and updates, and it couldn't reach the website. Check that the computer is connected (Wi-Fi or cable) and that web pages open in your browser, then try again. If the connection drops in the middle of a task, the log and the status line say so: run the task again when it's back, and it continues where it stopped. Cutting the silence, Even volume and Check library work without the internet.

**The app says a Python add-on is missing.**
Run the command from [Step 3](#step-3-install-the-python-add-ons):
`python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk`
In the installed version, the app offers to download them instead: press **Yes** (with the internet connected).

**PowerShell says "python" is not recognized.**
Install Python ([Step 2](#step-2-install-python)), then close PowerShell and open it again. If it still fails, open **Python Install Manager** from the Start menu and accept its suggestions, or type `py` instead of `python`.

**A red line says "PROBLEM: ffmpeg not found" or "deno not found".**
The `bin` folder next to `songs download.pyw` is missing or incomplete. Extract the ZIP from the [Releases page](https://github.com/Burjand/download-songs/releases/latest) again (or, in the installed version, run the installer again). If you use the code instead of the ZIP, install them as shown in [Using the code instead](#using-the-code-instead). Then close and reopen the app.

**An orange line at the top says yt-dlp is old.**
Press **Update now**, then close and reopen the app. Most download problems come from an old yt-dlp.

**Warnings that say "Signature solving failed" or "n challenge solving failed".**
Don't ignore these: they mean YouTube changed something and songs may download in **worse quality**, very slowly, or not at all.
1. Press **⚙ Options → Update yt-dlp**, then close and reopen the app.
2. Check that you have the newest version of the app: each version on the Releases page brings an up-to-date Deno. (If you installed Deno yourself, `deno --version` must show 2.3.0 or newer; update it with `winget upgrade --id DenoLand.Deno -e`.)
3. Download the affected songs again (next problem). In the log of that run, a line like `[info] <code>: Downloading 1 format(s): 251` tells the quality: **251** or **140** is normal, any other number is worse.

**Downloading one song again** (bad quality, broken, or cut too much):
1. Delete the song from `music\`.
2. Open `machinery\data\downloaded.txt` with Notepad and delete the line with its video code (`youtube <code>`). If it came from a playlist, the line is in that playlist's file in `machinery\data\playlist_archives\`.
3. Download it again: paste its link, or press **Download list**.

**Many downloads fail at once** ("Sign in to confirm you're not a bot", "HTTP Error 403", "Requested format is not available").
First press **⚙ Options → Update yt-dlp**. If it keeps happening, wait a while and make the pause between downloads longer. Running a task again is always safe.

**An orange line in the log mentions "settings.json".**
The settings file was edited by hand (or is damaged) and one value is not valid. The app uses the default value for it instead, so nothing breaks. To fix it for good, open **⚙ Options**, check the values and press **Save**.

**Some links failed.**
Press **↻ Retry failed links** (or **Download list** again). If one keeps failing, the video is usually private, deleted, age-restricted or blocked in your country.

**A search (`? Artist - Song`) picked the wrong video.**
In `links.txt`, replace that line with the right link. Delete the wrong song and download again.

**A song sounds too quiet or too loud.**
Press **Even volume**. If you want all songs quieter or louder, change **Target volume** in Options and press it again. To go back to the original volume of every song: `python -m machinery volume --undo`.

**A song has a wrong name.**
See [Fixing a wrong name](#12-fixing-a-wrong-name).

**Trimming left hiss or noise at the ends.**
In Options, set "Silence is below" to -40. Then, in PowerShell in the app's folder, trim that song again:
`python -m machinery trim --redo --input "music\Artist - Song.mp3"`

**Trimming cut part of a soft intro or ending.**
In Options, set "Silence is below" to -60 and keep 1.0 second after. Then download that song again (see above).

**The window doesn't open, or closes at once.**
Open PowerShell in the app's folder and run `python "songs download.pyw"`: any error message appears there. The files in `machinery\data\logs\` also show what the last tasks did.

---

## 14. For advanced users: the command line

Everything the buttons do can also be run from PowerShell, for example to automate it. The commands use the same options and language as the app. Open PowerShell **in the app's folder** (the one with `songs download.pyw`).

*In the installed version (Option A),* the app's folder is `%LOCALAPPDATA%\Programs\Songs download\app`, and instead of `python` you write `..\python\python.exe`, for example `..\python\python.exe -m machinery check`.


```
python -m machinery download        same as "Download list"
python -m machinery trim            same as "Trim silence"
python -m machinery volume          same as "Even volume"
python -m machinery lyrics          same as "Add lyrics"
python -m machinery check           same as "Check library" (only the report)
python -m machinery fix-names       see "Fixing a wrong name"
```

Extra choices:

```
python -m machinery download --retry-failed
    only the links that failed last time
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
python -m machinery volume --target -16 --dry-run
    shows what evening to another target would do; changes nothing
python -m machinery volume --undo
    puts every song back to its original volume
python -m machinery check --square-covers --remove-copies
    the report, then both fixes (without asking)
```

Add `--help` to any command to see all its choices.

---

## 15. What's in the folder

**The ZIP version** keeps everything in the folder you extracted:

```
songs download.pyw   the app: double-click it
README.md            this manual
LEEME.md             this manual in Spanish
LICENSE              the license (see "About")
links.txt            your links, one per line (created the first time)
music\               your songs; each playlist gets its own folder (with a .m3u8 file)
bin\                 ffmpeg, ffprobe and Deno, the helper programs, and where their licences are
machinery\           everything the app needs to work
```

You never need to open `machinery`, but don't delete it. Inside it:

- **`data\`** holds your settings and records. It is created by itself and is personal:
  - `settings.json`: your options, language and where the window was;
  - `downloaded.txt` and `playlist_archives\`: which songs were already downloaded. **Keep them:** they are how the app skips what is done;
  - `failed.txt`: links that failed in the last "Download list" (what **↻ Retry failed links** uses);
  - `lyrics_not_found.txt`: songs without lyrics after the last search;
  - `logs\`: one log per task, deleted after 7 days;
  - `temp\`: work files while downloading (normally empty).
- **`corrections.py`** holds your hand-made fixes (sections 10 and 12).
- **The rest** is the program itself (`core\` downloads, searches, trims, evens the volume, finds lyrics and checks the library; `gui\` is the window; `cli\` is the command line; `i18n\` holds the texts in both languages).

**The installed version** keeps your things where you can find them, and the program out of the way:

```
Music\Songs download\                  (or the folder you chose while installing)
    links.txt                           your links
    music\                              your songs
AppData\Local\Songs download\data\     settings, download records, logs (what data\ holds above)
AppData\Local\Programs\Songs download\ the program: its own Python, ffmpeg and Deno
```

The **?** button shows these places on your computer. An update replaces the whole program folder, so if you use `corrections.py` (sections 10 and 12), keep a copy of your entries.

### For developers

Get the code with `git clone https://github.com/Burjand/download-songs.git`, and install ffmpeg and Deno as in [Using the code instead](#using-the-code-instead): the code doesn't carry them. (The release ZIP leaves out the tests and the build tools, which `.gitattributes` decides, and adds the `bin` folder.) Each folder and file inside `machinery` starts with a short explanation of what it does; `machinery\__init__.py` is the overview.

The automated tests check the whole app (naming rules, search choices, settings, translations, trimming, volume changes, covers, the library check, downloads from a local test server, the command line and the window) without touching your songs or needing the internet. Run them from the app's folder:

```
python -m pip install pytest
python -m pytest machinery
```

The full run takes under a minute. `python -m pytest machinery -m "not slow and not gui"` runs only the quick ones. See `machinery\tests\__init__.py` for more.

**On GitHub** (the **Actions** tab), the tests run by themselves on Windows, with Python 3.12, 3.13 and 3.14, after every push. A red ✗ next to a commit means something broke.

**Making a release:**

1. In `machinery\__init__.py`, set `__version__` (for example `1.1.0`).
2. In `CHANGELOG.md`, describe the changes under `## 1.1.0 (<today's date>)`. The tests insist that this section exists.
3. Commit, then create and push the tag: `git tag v1.1.0` and `git push origin v1.1.0`.

GitHub then runs the tests, builds the installer and the ZIP (`tools\build_release.py`, `installer\songs-download.iss`) and publishes them as a release, with that CHANGELOG section as the notes. It refuses if the tag, the version and the CHANGELOG don't agree. To try a build without publishing it, use **Actions → Release → Run workflow** and download the files from that run's page.

---

## 16. About

**Use it responsibly.** YouTube's Terms of Service only allow downloading through YouTube's own features. Downloading your own videos or freely licensed music is fine; for anything else, you are responsible for how you use this program.

**Built with** [yt-dlp](https://github.com/yt-dlp/yt-dlp) (downloading), [ffmpeg](https://ffmpeg.org) and [Deno](https://deno.com) (helper programs), [mutagen](https://github.com/quodlibet/mutagen) (song information), [numpy](https://numpy.org) (silence detection), [Sun Valley ttk theme](https://github.com/rdbende/Sun-Valley-ttk-theme) (the window's look), and lyrics from [LRCLIB](https://lrclib.net).

**License.** This program is free software under the GNU Affero General Public License v3. See [LICENSE](LICENSE). The release ZIP and the installer also include FFmpeg (GNU GPL v3) and Deno (MIT), and the installer includes Python; `bin\THIRD-PARTY-NOTICES.txt` says where their licences and source code are. yt-dlp and the other Python packages are not included: they are downloaded from PyPI while installing (by the installer, or by the command in Step 3).
