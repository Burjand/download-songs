r"""
build_release.py - builds what a GitHub Release publishes.

GitHub Actions runs it (.github/workflows/release.yml); it also works by hand
on Windows, from the main folder:

    python tools/build_release.py check v1.0.0       tag, version and CHANGELOG agree
    python tools/build_release.py zip dist           dist\Songs-download-1.0.0.zip  (needs ffmpeg and Deno on PATH)
    python tools/build_release.py installer dist     dist\Songs-download-setup-1.0.0.exe  (Windows)
    python tools/build_release.py notes notes.md     this version's CHANGELOG section
    python tools/build_release.py publish v1.0.0 dist    the GitHub Release (needs the gh tool)

The ZIP is "git archive" of the current commit, so .gitattributes decides
what is left out (tests, these tools...), exactly as in GitHub's "Download ZIP",
plus a bin\ folder with ffmpeg, ffprobe and Deno (taken from PATH, like the
installer's). So the user only installs Python and the pip packages.

The installer is compiled by Inno Setup (installer/songs-download.iss) from:
    python\   a private, complete Python (python-build-standalone, which
              includes Tk), with pip but WITHOUT the app's packages
    app\      the same files as the ZIP
    bin\      ffmpeg, ffprobe and Deno, taken from PATH (the workflow sets
              them up), plus where their licences and sources are
yt-dlp and the other packages of requirements.txt are not inside the
installer: it downloads them from PyPI while installing, like the ZIP
version's pip command does. So the installer never redistributes yt-dlp.
"""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

MAIN = Path(__file__).resolve().parent.parent   # the repo's main folder
PY_MINOR = "3.12"                               # the Python inside the installer
PBS_LATEST = "https://api.github.com/repos/astral-sh/python-build-standalone/releases/latest"
PROGRAMS = ("ffmpeg", "ffprobe", "deno")


# ----------------------------------------------------------------------------
# Version and release notes
# ----------------------------------------------------------------------------
def version() -> str:
    """machinery.__version__, read from the file (no import needed)."""
    text = (MAIN / "machinery" / "__init__.py").read_text(encoding="utf-8")
    return re.search(r'^__version__ = "([^"]+)"', text, re.M)[1]


def changelog_section(changelog: str, ver: str) -> tuple[str, str] | None:
    """(date text, notes) of the "## <ver> (<date>)" section, or None."""
    match = re.search(rf"^## {re.escape(ver)} \(([^)]*)\)[ \t]*\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    return (match[1].strip(), match[2].strip()) if match else None


def check(tag: str, ver: str, changelog: str) -> list[str]:
    """Why this tag can't be released (empty list = it can)."""
    problems = []
    if tag != f"v{ver}":
        problems.append(f'the tag is "{tag}" but machinery/__init__.py says version {ver}: '
                        f'tag "v{ver}" or change the version')
    section = changelog_section(changelog, ver)
    if section is None:
        problems.append(f'CHANGELOG.md has no "## {ver} (<date>)" section')
    elif section[0].lower() in ("", "unreleased"):
        problems.append(f'CHANGELOG.md: put the release date in "## {ver} ({section[0]})"')
    return problems


# ----------------------------------------------------------------------------
# The ZIP
# ----------------------------------------------------------------------------
ZIP_FOLDER = "Songs download/"   # the folder the ZIP unpacks into


def source_zip(out_dir: Path, ver: str) -> Path:
    """The app's own files: "git archive" of the current commit."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"Songs-download-{ver}-source.zip"
    subprocess.run(["git", "archive", "--format=zip", f"--prefix={ZIP_FOLDER}", "-o", str(target), "HEAD"],
                   cwd=MAIN, check=True)
    return target


def build_zip(out_dir: Path, ver: str, which=shutil.which) -> Path:
    """The release ZIP: the app's own files plus bin\\ (ffmpeg, ffprobe, Deno)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"Songs-download-{ver}.zip"
    with tempfile.TemporaryDirectory() as tmp:   # (not in out_dir: everything there gets published)
        shutil.copyfile(source_zip(Path(tmp), ver), target)
        bin_dir = Path(tmp) / "bin"
        collect_programs(bin_dir, which)
        with zipfile.ZipFile(target, "a", compression=zipfile.ZIP_DEFLATED) as z:
            for file in sorted(bin_dir.iterdir()):
                z.write(file, f"{ZIP_FOLDER}bin/{file.name}")
    return target


# ----------------------------------------------------------------------------
# The installer
# ----------------------------------------------------------------------------
def _download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "download-songs-build"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        request.add_header("Authorization", f"Bearer {token}")  # avoids GitHub's anonymous rate limit
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def pick_python(release: dict, minor: str = PY_MINOR) -> dict:
    """The Windows x64 "install_only" asset of that Python version in a
    python-build-standalone release (as GitHub's API describes it)."""
    name = re.compile(rf"cpython-{re.escape(minor)}\.\d+\+\d+-x86_64-pc-windows-msvc(?:-shared)?"
                      r"-install_only\.tar\.gz")
    for asset in release.get("assets", []):
        if name.fullmatch(asset["name"]):
            return asset
    raise SystemExit(f"no Python {minor} for Windows in python-build-standalone {release.get('tag_name')}")


def prepare_python(build: Path, fetch=_download) -> Path:
    """build\\python: Python itself, with pip, and nothing else installed."""
    asset = pick_python(json.loads(fetch(PBS_LATEST)))
    print(f"Python: {asset['name']}")
    data = fetch(asset["browser_download_url"])
    digest = asset.get("digest") or ""
    if digest.startswith("sha256:") and hashlib.sha256(data).hexdigest() != digest[7:]:
        raise SystemExit("the Python download is damaged (wrong SHA-256)")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(build, filter="data")   # creates build\\python
    python = build / "python"
    for marker in python.rglob("EXTERNALLY-MANAGED"):
        marker.unlink()                             # it's our private copy: pip may install into it
    if not (python / "Lib" / "site-packages" / "pip").is_dir():
        raise SystemExit("this Python has no pip: the installer couldn't download the app's packages")
    shutil.rmtree(python / "Lib" / "test", ignore_errors=True)  # Python's own tests: not needed
    return python


def _app(build: Path, ver: str) -> Path:
    """build\\app: the app's own files (bin\\ goes next to it, not inside)."""
    archive = source_zip(build / "zip", ver)
    with zipfile.ZipFile(archive) as z:
        z.extractall(build / "unzipped")
    shutil.move(str(build / "unzipped" / ZIP_FOLDER.rstrip("/")), build / "app")
    return build / "app"


NOTICES = """\
Programs included with Songs download, and where their sources are:

ffmpeg.exe, ffprobe.exe  FFmpeg, GNU GPL version 3 (https://ffmpeg.org/legal.html)
                         Windows build from https://www.gyan.dev/ffmpeg/builds/
                         source code: https://ffmpeg.org/download.html
deno.exe                 Deno, MIT licence (https://github.com/denoland/deno)
{python}
yt-dlp, mutagen, numpy and sv-ttk are not included: they are downloaded from
PyPI (https://pypi.org) when installing (by the installer, or by the pip
command of the ZIP version). Their licences are in the *.dist-info folders
that pip installs next to them.
"""
PYTHON_NOTICE = """\
python\\                  Python (PSF licence, https://www.python.org) from python-build-standalone
                         (https://github.com/astral-sh/python-build-standalone)
"""


def collect_programs(bin_dir: Path, which=shutil.which, with_python: bool = False) -> list[Path]:
    """Copy ffmpeg, ffprobe and Deno from PATH into bin_dir, with the notices
    (with_python: the installer also carries Python)."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in PROGRAMS:
        found = which(name)
        if found is None:
            raise SystemExit(f"{name} is not on PATH (the workflow should set it up)")
        target = bin_dir / (name + Path(found).suffix)
        shutil.copy2(found, target)
        copied.append(target)
    notices = NOTICES.format(python=PYTHON_NOTICE if with_python else "")
    (bin_dir / "THIRD-PARTY-NOTICES.txt").write_text(notices, encoding="utf-8", newline="\r\n")  # Notepad-friendly
    return copied


def _iscc() -> str:
    found = shutil.which("iscc")
    default = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Inno Setup 6" / "ISCC.exe"
    if found or default.exists():
        return found or str(default)
    raise SystemExit("Inno Setup's ISCC.exe not found (choco install innosetup)")


def build_installer(out_dir: Path, ver: str) -> Path:
    if os.name != "nt":
        raise SystemExit("the installer is built on Windows")
    build = MAIN / "build" / "installer"
    shutil.rmtree(build, ignore_errors=True)
    build.mkdir(parents=True)
    prepare_python(build)
    _app(build, ver)
    collect_programs(build / "bin", with_python=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([_iscc(), f"/DAppVersion={ver}", f"/DBuildDir={build}", f"/O{out_dir.resolve()}",
                    str(MAIN / "installer" / "songs-download.iss")], check=True)
    return out_dir / f"Songs-download-setup-{ver}.exe"


# ----------------------------------------------------------------------------
# Publishing
# ----------------------------------------------------------------------------
def publish(tag: str, dist: Path, ver: str) -> None:
    _, notes = changelog_section((MAIN / "CHANGELOG.md").read_text(encoding="utf-8"), ver)
    notes_file = dist.parent / "release-notes.md"
    notes_file.write_text(notes + "\n", encoding="utf-8")
    files = sorted(str(p) for p in dist.iterdir() if p.is_file())
    subprocess.run(["gh", "release", "create", tag, *files, "--title", f"Songs download {ver}",
                    "--notes-file", str(notes_file)], check=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build a release of Songs download.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("version")
    sub.add_parser("check").add_argument("tag")
    sub.add_parser("zip").add_argument("out", type=Path)
    sub.add_parser("installer").add_argument("out", type=Path)
    sub.add_parser("notes").add_argument("out", type=Path)
    p = sub.add_parser("publish")
    p.add_argument("tag")
    p.add_argument("dist", type=Path)
    args = parser.parse_args(argv)
    ver = version()
    changelog = (MAIN / "CHANGELOG.md").read_text(encoding="utf-8")
    if args.command == "version":
        print(ver)
    elif args.command == "check":
        problems = check(args.tag, ver, changelog)
        for problem in problems:
            print("ERROR:", problem, file=sys.stderr)
        return 1 if problems else 0
    elif args.command == "zip":
        print(build_zip(args.out, ver))
    elif args.command == "installer":
        print(build_installer(args.out, ver))
    elif args.command == "notes":
        section = changelog_section(changelog, ver)
        args.out.write_text((section[1] if section else "") + "\n", encoding="utf-8")
    elif args.command == "publish":
        publish(args.tag, args.dist, ver)
    return 0


if __name__ == "__main__":
    sys.exit(main())
