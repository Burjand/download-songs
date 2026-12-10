"""
machinery - everything behind "songs download.pyw".

Package layout (each folder has its own docstring with the details):

    paths.py         where every file and folder lives
    settings.py      the user's Options (data/settings.json)
    requirements.py  which Python packages and programs are needed, and checks
    processes.py     running external programs without console windows
    logfiles.py      one log file per task; old ones are deleted
    corrections.py   hand-maintained fixes: wrong song names, lyrics look-ups
    i18n/            the app's texts in English and Spanish
    core/            the engine: download, trim silence, add lyrics
    gui/             the window
    cli/             the command line:  python -m machinery --help
    tests/           the automated tests:  python -m pytest machinery
    assets/          the icon
    data/            created at run time: settings, download records, logs
                     (personal; never committed)

The foundation modules (paths, settings, requirements, processes, logfiles,
i18n) use only Python's standard library. That way the app can always start
and explain what is missing, even before yt-dlp, mutagen or numpy are
installed; core/ is imported only after that check.
"""

__version__ = "0.2.0.dev0"
