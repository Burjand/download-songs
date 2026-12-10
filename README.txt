=============================================================================
  SONGS DOWNLOAD
  Download songs and playlists from YouTube as MP3 files, cut the silence at
  the start and end, and add the lyrics, all from one small window.
  (Versión en español: LEEME.txt)
=============================================================================

Contents
   1. Installation (once)
   2. Quick start
   3. What's in the folder
   4. Using the app
   5. Options
   6. Playlists
   7. How songs are named
   8. Trimming silence
   9. Lyrics
  10. Fixing a wrong name
  11. Command line (optional)
  12. Troubleshooting


=============================================================================
1. INSTALLATION (once)
=============================================================================
You need Python, four Python packages and two small programs. It takes
about 10 minutes. Everything is free.

STEP 1 - Install Python
   a. Open the Microsoft Store, search for "Python Install Manager" and
      press Install.
      (Alternatives: download "Python install manager" from
      python.org/downloads, or run in PowerShell:  winget install 9NQ7512CXL7T)
   b. Open PowerShell: press the Windows key, type  powershell  and press
      Enter.
   c. Type:
          python --version
      and press Enter. The first time, the install manager may ask a few
      setup questions: accept the suggested answers (press Enter / Y). If
      no Python is installed yet, it downloads the latest version by itself.
      When it prints something like  Python 3.14.x , Python is ready.

STEP 2 - Install the two programs
   In the same PowerShell window, run these two lines (one at a time):
          winget install --id Gyan.FFmpeg -e
          winget install --id DenoLand.Deno -e
   ffmpeg converts to MP3 and cuts the silence. Deno is needed by yt-dlp to
   download from YouTube.

STEP 3 - Install the Python packages
   CLOSE PowerShell and open a new one (so Windows finds the new programs).
   Then run this one line:
          python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk

   What they are:
     yt-dlp[default]   downloads from YouTube. "[default]" also installs
                       yt-dlp-ejs, which works with Deno to solve YouTube's
                       JavaScript challenges.
     mutagen           reads and writes the song information inside MP3s
                       (title, artist, lyrics).
     numpy             measures loudness to find the silence.
     sv-ttk            the Windows 11 look of the window (optional: without
                       it the app works with a plainer look).

STEP 4 - Check
   Run these three lines; each must print a version, not an error:
          python --version
          ffmpeg -version
          deno --version          (Deno must be 2.3.0 or newer)

STEP 5 - Open the app
   Double-click "songs download.py". If Windows asks which program to use,
   choose Python. Or, in PowerShell, go to the folder and run it:
          cd "<the folder where songs download.py is>"
          python "songs download.py"
   Tip: rename the file to "songs download.pyw" to open it without the
   black console window behind it.
   The app opens in the language of Windows (English or Spanish); the
   "Español" / "English" button switches it (section 4).

The app checks the installation every time it starts:
  - a missing Python package -> a message with the command from STEP 3
  - missing ffmpeg or Deno   -> a red "PROBLEM" line in the log, with the
                                command from STEP 2
Always install or update packages with "python -m pip", not plain "pip":
it installs into the same Python that runs the app.


=============================================================================
2. QUICK START
=============================================================================
   1. Open links.txt (next to the app) and paste YouTube links, one per
      line: songs, playlists or both. Save it.
   2. Open the app and press  ▶ Do everything.
   3. Your songs appear in the music folder ("Open music folder" button).
Or paste a single link in the app and press Download.


=============================================================================
3. WHAT'S IN THE FOLDER
=============================================================================
   songs download.py   the app
   README.txt          this manual
   LEEME.txt           this manual in Spanish
   links.txt           your links, one per line (created on first start)
   music\              your songs; playlists get a subfolder each
   machinery\          everything the app needs to work. You don't need to
                       open it, but don't delete it.

Inside machinery\:
   toolkit_settings.py    paths, settings, installation checks, log cleanup
   toolkit_core.py        the engine: download, trim, lyrics
   toolkit_lang.py        the app's texts in English and Spanish
   download_music.py      the buttons as command-line scripts (section 11)
   trim_silence.py
   add_lyrics.py
   fix_names.py           fixes wrong song names (section 10)
   icon.png               the app icon
 Created automatically when needed:
   settings.json          your Options (and the chosen language)
   downloaded.txt         which songs were downloaded      } keep these:
   playlist_archives\     the same, one file per playlist  } they make the
                                                           } app skip what's
                                                           } already done
   failed.txt             links that failed in the last "Download list"
   lyrics_not_found.txt   songs without lyrics after the last lyrics run
   logs\                  one log file per task; deleted after 7 days
   temp\                  work files while downloading (normally empty)


=============================================================================
4. USING THE APP
=============================================================================
Links file        links.txt next to the app (default). "Choose…" uses another
                  .txt file; "Default" goes back to links.txt. Remembered.
Paste a link      paste one link and press Download (or Enter).
                  "also trim and add lyrics" ticked: the whole treatment.
                  Unticked: download only. Remembered.
Download list     downloads every link in the links file. Only NEW songs:
                  everything already downloaded is skipped.
Trim silence      cuts the silence of every song not trimmed yet.
Add lyrics        adds lyrics to every song that doesn't have them yet.
Do everything     Download list -> Trim silence -> Add lyrics.
Open music folder opens the music folder in File Explorer.
⚙ Options         see section 5.
Español / English switches the whole app between English and Spanish:
                  buttons, Help, Options, messages and the log. The button
                  shows the language you switch TO. Remembered; the first
                  time, the app follows the language of Windows.
?                 short help, the installation commands, a button that copies
                  the pip command, and a button that opens this README (in
                  Spanish: LEEME.txt).

While a task runs
  - "Total" shows the whole task (link 2 of 5 · song 7 of 31). "File" shows
    the current file: download %, speed, "waiting 5 s", "converting to MP3".
  - The other buttons wait until it ends. Cancel, ?, "Open music folder"
    and the language button keep working.
  - Cancel stops at a SAFE POINT: immediately while downloading or waiting,
    after the current file while converting, trimming or writing tags.
    Nothing is left half-written. Run the same task again to continue where
    it stopped (a half-downloaded song resumes).
  - Closing the window asks whether to cancel; the window then closes by
    itself at the safe point.

When it finishes, the status line says:
  Complete!                                   everything went fine
  Complete: 2 links failed, 3 without lyrics, 1 warning (see log)
                                              read the orange/red lines
  Cancelled. Run it again to continue…        you pressed Cancel

The log ("Show log" switch) shows what happens under the hood: the
downloader's own messages (grey), songs saved/trimmed/lyrics added (green),
warnings (orange) and errors (red). Each task is also saved to
machinery\logs\ as "<date> <time> <task>.log". Logs older than 7 days are
deleted automatically every time the app starts.
The downloader's own messages are always in English (they come from
yt-dlp itself); everything else follows the language button. Lines
already in the log keep the language they were written in.


=============================================================================
5. OPTIONS (⚙)
=============================================================================
Music folder              name of the songs folder (next to the app).
                          Songs already downloaded stay in the old folder if
                          you change it; move them yourself.
File names                "Artist - Song" (default) or "Song".
Pause between downloads   random pause, default 3-8 seconds, so YouTube
                          doesn't block you. Raise it if downloads start
                          failing in bulk.
Add pasted links to the links file
                          also writes every pasted link into links.txt.
Silence is below          default -50 dBFS (0 = the loudest possible).
                          -60: keeps more of very quiet intros and endings.
                          -40: also removes hiss or noise at the ends.
Silence to keep           default 0.10 s before and 0.50 s after the sound,
                          so the first note and fade-outs aren't clipped.
Replace lyrics that are already there
Update yt-dlp             installs the newest yt-dlp (output in the log).
                          Close and reopen the app afterwards.
Restore defaults


=============================================================================
6. PLAYLISTS
=============================================================================
   Saved as a single song (in music\):
      youtube.com/watch?v=...              a normal video
      youtube.com/watch?v=...&list=...     a song you opened INSIDE a
                                           playlist or a Mix: only that song
      youtu.be/...   youtube.com/shorts/...
      music.youtube.com/watch?v=...        YouTube Music songs
   Saved as a playlist (every song, in music\<playlist name>\):
      youtube.com/playlist?list=...        a playlist page
      music.youtube.com/playlist?list=...  YouTube Music playlists and albums
      youtube.com/@Channel/videos          a whole channel (careful!)

The log shows "(song)" or "(PLAYLIST)" next to each link. To get a
playlist link, open the playlist itself (not one of its songs) or use its
Share button.

  - Each playlist folder is complete, even for songs you also downloaded on
    their own (those songs then exist twice, once in each place).
  - Keeping a playlist link in links.txt keeps the folder in sync: songs
    added to the playlist on YouTube are downloaded the next time.
  - A private or deleted video doesn't stop the rest. The playlist is then
    reported as failed, and the next run retries only what's missing.
  - To download a whole playlist again: delete its folder in music\ and its
    file in machinery\playlist_archives\.
  - If a playlist is renamed on YouTube, new songs go to a folder with the
    new name.


=============================================================================
7. HOW SONGS ARE NAMED
=============================================================================
Each song is named "Artist - Song.mp3", decided in this order:
  1. YouTube's own music information (the "Music" box under many official
     videos, and all "Artist - Topic" uploads). Most reliable.
  2. The video title, split at " - " (a dash with spaces, so "Jay-Z" stays
     whole), after removing video words in brackets: (Official Music Video),
     [HD], (Lyrics), (Video Oficial), (Letra), (NEW SONG)... Brackets about
     the SONG stay: (Remastered 2009), (En Vivo); "ft. X" stays too.
  3. No dash: the title is the song and the channel is the artist
     ("Queen - Topic" -> "Queen", "AdeleVEVO" -> "Adele").
The same artist and title are written inside the MP3, which is what phones
and music players show. Cover art is the video thumbnail.

Characters Windows doesn't allow in names become lookalikes: "AC/DC" ->
"AC⧸DC" (the artist inside the MP3 stays "AC/DC").

If a song with the same name is already in the folder:
  - it's the SAME video -> skipped (even if downloaded.txt was lost)
  - it's a DIFFERENT video -> the new one gets its video ID added:
    "Hello [dQw4w9WgXcQ].mp3". Nothing is skipped silently.

Limits: titles written "Song - Artist" or "Song | Artist" can't be told
apart automatically. The log line "Saved: ..." shows each name; fix
wrong ones with fix_names.py (section 10). The list of video words is
JUNK_WORDS in machinery\toolkit_core.py.


=============================================================================
8. TRIMMING SILENCE
=============================================================================
For each song not trimmed yet:
  1. The audio is measured in 10 ms steps to find where the sound starts
     and ends (anything quieter than the "Silence is below" option counts
     as silence).
  2. The silence before and after is cut, keeping a little margin (option
     "Silence to keep").
  3. The cut is made without re-encoding: no quality loss, and the song's
     information, cover art and lyrics are kept.
  4. The song is marked inside the MP3 as trimmed, so the next runs skip it
     instantly. Songs with less than 0.25 s of silence are left as they are
     (and marked too).

It only removes SILENCE: spoken intros, applause or video outros stay.
"no sound above threshold" usually means a broken download: see section 12.


=============================================================================
9. LYRICS
=============================================================================
Lyrics come from LRCLIB (lrclib.net), a free lyrics database (no account
needed). For each song without lyrics it tries:
  1. the same artist and title, with the same length (within 2 seconds)
  2. the same artist and title, any length (music videos are often longer
     than the album version; the lyrics are the same)
  3. a search, accepted only if artist AND title really match
Each step is also tried with simpler names: "The Fate of Ophelia (Rock
Cover by Our Last Night)" -> "The Fate of Ophelia"; "Industry Baby ft. Jack
Harlow" -> "Industry Baby"; "Eminem, Nate Dogg" -> also just "Eminem".
The log shows what each song matched, so a wrong match is easy to spot.

The lyrics are saved inside the MP3 as plain text, in the standard place
that Musicolet, Poweramp, foobar2000, iTunes and most other players read.
Instrumental songs get the text "[Instrumental]" so they aren't looked up
again. After adding lyrics, copy the songs to your phone again (and let the
player rescan) to see them.

Songs without a match are listed in machinery\lyrics_not_found.txt:
  - wrong name -> fix it (section 10), then press Add lyrics again
  - a cover whose performer isn't in LRCLIB -> add it to LOOKUP_AS in
    machinery\toolkit_core.py to look it up under the original song:
        "RichaadEB - Devil Trigger (Metal Cover) ft. Lollia & Little V.mp3":
            ("Casey Edwards", "Devil Trigger"),
  - parodies, rare songs, or titles LRCLIB stores in another alphabet may
    not exist there. Most players (Musicolet too) can add lyrics by hand.
"ERROR contacting LRCLIB" means a network problem: nothing is written and
the song is tried again next time.
To replace the lyrics of one song, see section 11 (add_lyrics.py --redo).


=============================================================================
10. FIXING A WRONG NAME (fix_names.py)
=============================================================================
   1. Open machinery\fix_names.py with Notepad. Near the top, between
      FIXES = {  and  } , add one entry per song:

          "Current name exactly as on disk.mp3":
              ("New Artist - New Title.mp3", "New Artist", "New Title"),

      Copy the current name from File Explorer (F2, Ctrl+C) so it matches
      exactly. New names can't contain  \ / : * ? " < > |  (the artist and
      title inside the MP3 can).
   2. Save, then in PowerShell (in the machinery folder):
          python fix_names.py
   3. It shows the plan and changes nothing until you type  y.

  - It finds the song in music\ and in all playlist folders.
  - It changes the file name and the artist/title inside the MP3. Audio,
    cover art, lyrics and everything else stay as they are.
  - Letter-case fixes work too, e.g. to make every song say "System Of A
    Down" (otherwise players may show "System of a Down" as another artist).
  - To change only the artist/title inside the MP3, use the same file name
    on both sides.
  - Entries already applied can stay in the list ("already fixed").
After fixing names, press "Add lyrics": songs whose lyrics weren't found
under their wrong name get another chance.


=============================================================================
11. COMMAND LINE (optional)
=============================================================================
The buttons also exist as scripts, for automation or one-off runs. They use
the same settings as the app, language included. In PowerShell, go to the
machinery folder:
      cd "<the folder where songs download.py is>\machinery"

   python download_music.py           = "Download list"
   python trim_silence.py             = "Trim silence"
       --dry-run                      only report, change nothing
       --threshold -40 --keep-before 0.1 --keep-after 1.0   for this run
       --redo                         trim songs already trimmed again
       --input "..\music\Artist - Song.mp3"   one song (or a folder)
       --input "D:\Songs" --output "D:\Songs trimmed"   any folder, writing
                                      trimmed copies elsewhere
   python add_lyrics.py               = "Add lyrics"
       --dry-run                      only look up and report
       --input "..\music\Artist - Song.mp3" --redo
                                      replace ONE song's lyrics (if nothing
                                      is found, the old lyrics are kept)
   python fix_names.py                see section 10
Add --help to any of them to see all its options.


=============================================================================
12. TROUBLESHOOTING
=============================================================================
The app says a Python package is missing
    Run:  python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk

"python" is not recognized
    Install Python (section 1, STEP 1), then close and reopen PowerShell.
    If it still fails, open "Python Install Manager" from the Start menu and
    accept its setup suggestions, or use  py  instead of  python .

Red line "PROBLEM: ffmpeg/deno not found"
    Install it with the winget command shown (section 1, STEP 2), then
    close and reopen the app.

"WARNING: ... Signature solving failed" or "n challenge solving failed"
    Important, don't ignore it: yt-dlp couldn't solve YouTube's JavaScript
    challenges, so songs may download in WORSE QUALITY, very slowly, or not
    at all. Fix: Options -> Update yt-dlp, then reopen the app. Also check
    that  deno --version  is 2.3.0 or newer (to update:
    winget upgrade --id DenoLand.Deno -e).
    To find the affected songs, look in that run's log for
        [info] <id>: Downloading 1 format(s): XXX
    251 (Opus) or 140 (AAC 128 kbps) is normal quality; anything else is
    worse: download that song again (next entry).
    Still failing? Get the full diagnosis in PowerShell:
        python -m yt_dlp -v --simulate "https://www.youtube.com/watch?v=<id>"
    and read the [debug] lines at the top and every WARNING before the
    "solving failed" ones.

Download one song again (bad quality, broken, trimmed too much)
    1. Delete the song from music\.
    2. Delete its line "youtube <id>" from machinery\downloaded.txt (or, for
       a playlist song, from its file in machinery\playlist_archives\).
    3. Download it again (paste the link, or "Download list").

Many downloads failing at once, "Sign in to confirm you're not a bot",
"HTTP Error 403", "Requested format is not available"
    Options -> Update yt-dlp first. If it continues, wait a while and/or
    raise the pause between downloads. Running it again is always safe.

A link keeps failing
    Usually the video is private, deleted, age-restricted or blocked in
    your country.

A song has a wrong name
    Section 10. To avoid it in future downloads, add the offending word to
    JUNK_WORDS in machinery\toolkit_core.py.

Trimming left hiss or noise at the ends
    Options: "Silence is below" -40, then in PowerShell (machinery folder):
        python trim_silence.py --redo --input "..\music\Artist - Song.mp3"

Trimming cut part of a quiet intro or ending
    Options: "Silence is below" -60 and keep 1.0 s after; then download that
    song again (see "Download one song again" above).

The window doesn't open or closes at once
    Run it from PowerShell to see the error message:
        python "songs download.py"
    The files in machinery\logs\ also show what the last tasks did.

Legal note
    YouTube's Terms of Service only allow downloading through YouTube's own
    features. Your own uploads and openly licensed music are fine; anything
    else is your responsibility.
