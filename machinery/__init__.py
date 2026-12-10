r"""
machinery - everything behind "songs download.pyw".

Package layout (each folder has its own docstring with the details):

    paths.py         where every file and folder lives (ZIP and installed versions)
    settings.py      the user's Options (data/settings.json)
    requirements.py  which Python packages and programs are needed, checks,
                     and installing what's missing
    processes.py     running external programs without console windows
    network.py       is the internet there? (checked before downloads)
    logfiles.py      one log file per task; old ones are deleted
    corrections.py   hand-maintained fixes: wrong song names, lyrics look-ups
    i18n/            the app's texts in English and Spanish
    core/            the engine: download (also by name), trim silence, even
                     the volume, add lyrics, square covers, check the library
    gui/             the window
    cli/             the command line:  python -m machinery --help
    tests/           the automated tests:  python -m pytest machinery
    assets/          the icon (.png for the window, .ico for Windows)
    data/            created at run time: settings, download records, logs
                     (personal; never committed; the installed version keeps
                     it in AppData\Local\Songs download instead)

Outside this package, for developers only (not in the ZIP or the installer):
tools/build_release.py and installer/ build the releases; .github/workflows/
runs the tests and the releases on GitHub.

The foundation modules (paths, settings, requirements, processes, network,
logfiles, i18n) use only Python's standard library. That way the app can always start
and explain what is missing, even before yt-dlp, mutagen or numpy are
installed; core/ is imported only after that check.
"""

__version__ = "1.0.0"   # also in CHANGELOG.md; a release is made by pushing the tag v<version>
