r"""
download_music.py - command-line version of the "Download list" button.

    python download_music.py            (run it from the machinery folder)

Downloads every link in the links file (links.txt next to "songs download.py",
or the file chosen in the app) into the music folder. Songs go to music\,
playlists to music\<playlist name>\. The engine is in toolkit_core.py.
"""
import sys

from toolkit_lang import N, T
from toolkit_settings import links_path, load_settings, missing_packages, program_problems, PIP_COMMAND

if missing_packages():
    sys.exit(T("Missing Python packages. Install them with:\n    {command}", command=PIP_COMMAND))
import toolkit_core as core  # noqa: E402  (after the check, so a missing package gives a clear message)


def main() -> None:
    settings = load_settings()
    for problem in program_problems():
        print(T("PROBLEM: ") + problem)
    path = links_path(settings)
    if not path.exists():
        sys.exit(T("Can't find the links file: {path}", path=path))
    links = core.read_links(path)
    print(N(len(links), "{n} link in {path}", "{n} links in {path}", path=path))
    summary = core.download(links, settings, core.ConsoleReporter())
    print("\n" + summary.status_text(see=T("see above")))


if __name__ == "__main__":
    main()
