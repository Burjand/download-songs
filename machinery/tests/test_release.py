"""Packaging and releases: the installed layout, the build script, and
consistency between the installer (Inno Setup), the workflows and the code.

The installer itself can only be compiled on Windows (GitHub Actions does
it); these tests check everything around it that can be checked anywhere.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from machinery import __version__, paths, requirements

MAIN = paths.PACKAGE.parent
TOOLS = MAIN / "tools" / "build_release.py"
ISS = MAIN / "installer" / "songs-download.iss"

pytestmark = pytest.mark.skipif(not TOOLS.exists(), reason="the release tools are not in this copy")


@pytest.fixture(scope="module")
def build():
    spec = importlib.util.spec_from_file_location("build_release", TOOLS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --- the installed layout ---------------------------------------------------------------------------
def test_without_an_install_file_everything_is_in_one_folder(tmp_path):
    where = paths.locations(tmp_path / "installed.json")
    assert where == (tmp_path, tmp_path / "machinery" / "data", tmp_path / "bin", False)


def test_the_install_file_moves_songs_data_and_programs(tmp_path):
    install = tmp_path / "installed.json"
    # as the installer writes it: UTF-8 with a BOM, backslashes doubled, an accent in the user name
    install.write_text('{\r\n  "library": "C:\\\\Users\\\\Andrés\\\\Music\\\\Songs download",\r\n'
                       '  "data": "C:\\\\Users\\\\Andrés\\\\AppData\\\\Local\\\\Songs download",\r\n'
                       '  "programs": "C:\\\\Progs\\\\bin"\r\n}\r\n', encoding="utf-8-sig")
    root, data, programs, installed = paths.locations(install)
    assert str(root) == "C:\\Users\\Andrés\\Music\\Songs download"
    assert str(data) == "C:\\Users\\Andrés\\AppData\\Local\\Songs download"
    assert str(programs) == "C:\\Progs\\bin"
    assert installed is True


@pytest.mark.parametrize("content", ["not json", '{"library": "x"}', "[1, 2]"])
def test_a_broken_install_file_falls_back_to_one_folder(tmp_path, content):
    install = tmp_path / "installed.json"
    install.write_text(content, encoding="utf-8")
    assert paths.locations(install).installed is False


def test_bundled_programs_come_first_on_path(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "PROGRAMS_DIR", tmp_path)
    monkeypatch.setenv("PATH", os.pathsep.join(["/somewhere", "/else"]))
    requirements.use_bundled_programs()
    requirements.use_bundled_programs()  # twice: still only once
    assert os.environ["PATH"].split(os.pathsep) == [str(tmp_path), "/somewhere", "/else"]


def test_without_bundled_programs_path_is_untouched(tmp_path, monkeypatch):
    """The code from GitHub's green button has no bin folder: winget's programs are used."""
    monkeypatch.setattr(paths, "PROGRAMS_DIR", tmp_path / "bin")   # doesn't exist
    monkeypatch.setenv("PATH", "/only/this")
    requirements.use_bundled_programs()
    assert os.environ["PATH"] == "/only/this"


def test_no_python_file_has_a_bad_escape():
    """A backslash in a normal string ("AppData\\Local") is a warning today and
    an error in a future Python. Windows paths in docstrings need r\"\"\"."""
    import warnings
    files = [p for folder in ("machinery", "tools") for p in (MAIN / folder).rglob("*.py")]
    files.append(MAIN / "songs download.pyw")
    for file in files:
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            compile(file.read_text(encoding="utf-8"), str(file), "exec")


# --- the installer script agrees with the code -------------------------------------------------------
def test_installer_writes_the_keys_paths_reads():
    text = ISS.read_text(encoding="utf-8-sig")
    assert all(f'"{key}"' in text for key in ("library", "data", "programs"))
    assert "installed.json" in text and "SaveStringsToUTF8File" in text  # UTF-8: accents in folder names


def test_installer_script_is_utf8_with_bom():
    """Without the BOM, Inno Setup reads the Spanish texts in the wrong encoding."""
    assert ISS.read_bytes()[:3] == b"\xef\xbb\xbf"


def test_installer_and_app_share_the_taskbar_identity():
    from machinery.gui.startup import APP_USER_MODEL_ID
    assert f'#define AppUserModelID "{APP_USER_MODEL_ID}"' in ISS.read_text(encoding="utf-8-sig")


def test_installer_files_exist():
    text = ISS.read_text(encoding="utf-8-sig")
    for relative in re.findall(r"=\.\.\\([^\r\n]+)", text):  # LicenseFile=..\LICENSE and the like
        assert (MAIN / relative.replace("\\", "/")).exists(), relative


# --- requirements, version, CHANGELOG ----------------------------------------------------------------
def test_requirements_txt_matches_requirements_py():
    listed = {line.strip() for line in (MAIN / "requirements.txt").read_text(encoding="utf-8").splitlines()
              if line.strip() and not line.startswith("#")}
    assert listed == {pip.strip('"') for _, pip, _ in requirements.PYTHON_PACKAGES}
    assert all(name in requirements.PIP_COMMAND for name in listed)


def test_the_version_is_read_the_same_way_by_the_build(build):
    assert build.version() == __version__
    assert re.fullmatch(r"\d+\.\d+\.\d+", __version__), "releases use plain versions like 1.2.3"


def test_the_changelog_has_a_section_for_this_version(build):
    section = build.changelog_section((MAIN / "CHANGELOG.md").read_text(encoding="utf-8"), __version__)
    assert section is not None and section[1], f'add "## {__version__} (unreleased)" to CHANGELOG.md'


CHANGELOG = """# Changelog

## 1.1.0 (unreleased)
- something new

## 1.0.0 (2026-12-20)
- first

## 0.9.0 (2026-11-01)
- old
"""


def test_changelog_section(build):
    assert build.changelog_section(CHANGELOG, "1.0.0") == ("2026-12-20", "- first")
    assert build.changelog_section(CHANGELOG, "1.1.0") == ("unreleased", "- something new")
    assert build.changelog_section(CHANGELOG, "0.9.0") == ("2026-11-01", "- old")
    assert build.changelog_section(CHANGELOG, "1.0") is None


def test_release_check(build):
    assert build.check("v1.0.0", "1.0.0", CHANGELOG) == []
    assert "tag" in build.check("v1.0.1", "1.0.0", CHANGELOG)[0]
    assert "release date" in build.check("v1.1.0", "1.1.0", CHANGELOG)[0]
    assert "no" in build.check("v2.0.0", "2.0.0", CHANGELOG)[0]


# --- the build script's parts ---------------------------------------------------------------------
RELEASE = {"tag_name": "20261201", "assets": [
    {"name": "cpython-3.12.12+20261201-x86_64-pc-windows-msvc-install_only_stripped.tar.gz"},
    {"name": "cpython-3.12.12+20261201-x86_64-unknown-linux-gnu-install_only.tar.gz"},
    {"name": "cpython-3.13.9+20261201-x86_64-pc-windows-msvc-install_only.tar.gz"},
    {"name": "cpython-3.12.12+20261201-x86_64-pc-windows-msvc-install_only.tar.gz", "browser_download_url": "u"},
    {"name": "cpython-3.12.12+20261201-x86_64-pc-windows-msvc-pgo-full.tar.zst"},
]}


def test_pick_python_takes_the_windows_install_only_build(build):
    assert build.pick_python(RELEASE, "3.12")["browser_download_url"] == "u"
    assert build.pick_python(RELEASE, "3.13")["name"].startswith("cpython-3.13.9")
    with pytest.raises(SystemExit):
        build.pick_python(RELEASE, "3.11")


def fake_which(folder: Path, programs):
    """A stand-in for shutil.which: the programs as tiny files in folder."""
    folder.mkdir(exist_ok=True)
    for name in programs:
        (folder / f"{name}.exe").write_bytes(b"MZ")
    return lambda name: str(folder / f"{name}.exe")


def test_collect_programs(build, tmp_path):
    which = fake_which(tmp_path / "found", build.PROGRAMS)
    copied = build.collect_programs(tmp_path / "bin", which=which)
    assert sorted(p.name for p in copied) == ["deno.exe", "ffmpeg.exe", "ffprobe.exe"]
    notices = (tmp_path / "bin" / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
    assert "GPL" in notices and "https://ffmpeg.org/download.html" in notices and "python\\" not in notices
    with pytest.raises(SystemExit):
        build.collect_programs(tmp_path / "bin2", which=lambda name: None)


def test_the_installers_notices_also_name_python(build, tmp_path):
    build.collect_programs(tmp_path / "bin", which=fake_which(tmp_path / "found", build.PROGRAMS), with_python=True)
    assert "python-build-standalone" in (tmp_path / "bin" / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")


APP_FILES = ["Songs download/LICENSE", "Songs download/README.md", "Songs download/machinery/__init__.py",
             "Songs download/requirements.txt", "Songs download/songs download.pyw"]


@pytest.fixture
def small_repo(build, tmp_path, monkeypatch):
    """A small repo with the real .gitattributes, as the build's main folder."""
    if shutil.which("git") is None:
        pytest.skip("git is not installed")
    repo = tmp_path / "repo"
    for relative in [".gitattributes", "songs download.pyw", "README.md", "LICENSE", "requirements.txt",
                     "CHANGELOG.md", "machinery/__init__.py", "machinery/tests/test_x.py",
                     "tools/build_release.py", "installer/songs-download.iss", ".github/workflows/tests.yml"]:
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        source = MAIN / relative
        target.write_bytes(source.read_bytes() if source.is_file() else b"x")
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "t"]):
        subprocess.run(git + args, cwd=repo, check=True, stdin=subprocess.DEVNULL, capture_output=True)
    monkeypatch.setattr(build, "MAIN", repo)
    return repo


def test_the_zip_has_what_the_app_needs_and_nothing_else(build, small_repo, tmp_path):
    """Tests, tools and the installer script stay out (like in GitHub's
    "Download ZIP"); ffmpeg, ffprobe and Deno come in bin\\."""
    which = fake_which(tmp_path / "found", build.PROGRAMS)
    target = build.build_zip(tmp_path / "dist", "9.9.9", which=which)
    names = zipfile.ZipFile(target).namelist()
    assert sorted(n for n in names if not n.endswith("/")) == sorted(APP_FILES + [
        "Songs download/bin/THIRD-PARTY-NOTICES.txt", "Songs download/bin/deno.exe",
        "Songs download/bin/ffmpeg.exe", "Songs download/bin/ffprobe.exe"])
    assert [p.name for p in (tmp_path / "dist").iterdir()] == [target.name]   # nothing else gets published


def test_the_installers_app_folder_has_only_the_apps_files(build, small_repo, tmp_path):
    """The installer puts bin\\ next to app\\, so app\\ itself has no programs."""
    app = build._app(tmp_path / "build", "9.9.9")
    files = sorted(p.relative_to(app).as_posix() for p in app.rglob("*") if p.is_file())
    assert files == sorted(name.removeprefix("Songs download/") for name in APP_FILES)


# --- the installer downloads the packages instead of carrying them ------------------------------
def fake_python_archive(with_pip=True) -> bytes:
    """A tiny stand-in for python-build-standalone's Windows archive."""
    import io
    import tarfile
    files = {"python/python.exe": b"MZ", "python/Lib/test/test_x.py": b"", "python/Lib/EXTERNALLY-MANAGED": b""}
    if with_pip:
        files["python/Lib/site-packages/pip/__init__.py"] = b""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def fake_fetch(archive: bytes, digest: str | None = None):
    import hashlib
    import json as _json
    asset = {"name": "cpython-3.12.12+20261201-x86_64-pc-windows-msvc-install_only.tar.gz",
             "browser_download_url": "archive",
             "digest": digest or "sha256:" + hashlib.sha256(archive).hexdigest()}
    return lambda url: archive if url == "archive" else _json.dumps({"assets": [asset]}).encode()


def test_the_installers_python_has_pip_and_no_app_packages(build, tmp_path):
    python = build.prepare_python(tmp_path, fetch=fake_fetch(fake_python_archive()))
    assert (python / "Lib" / "site-packages" / "pip").is_dir()
    assert sorted(p.name for p in (python / "Lib" / "site-packages").iterdir()) == ["pip"]  # no yt-dlp
    assert not (python / "Lib" / "test").exists()              # Python's own tests removed
    assert not list(python.rglob("EXTERNALLY-MANAGED"))        # pip may install into it


def test_a_damaged_or_pipless_python_stops_the_build(build, tmp_path):
    with pytest.raises(SystemExit):
        build.prepare_python(tmp_path / "a", fetch=fake_fetch(fake_python_archive(), "sha256:" + "0" * 64))
    with pytest.raises(SystemExit):
        build.prepare_python(tmp_path / "b", fetch=fake_fetch(fake_python_archive(with_pip=False)))


def test_the_installer_downloads_the_packages_with_pip():
    text = ISS.read_text(encoding="utf-8-sig")
    assert "-m pip install" in text and "requirements.txt" in text


def test_every_installer_message_exists_in_both_languages():
    text = ISS.read_text(encoding="utf-8-sig")
    english = set(re.findall(r"^en\.(\w+)=", text, re.M))
    spanish = set(re.findall(r"^es\.(\w+)=", text, re.M))
    assert english and english == spanish
    used = set(re.findall(r"CustomMessage\('(\w+)'\)", text))
    assert used <= english


def test_install_packages_runs_pip_with_requirements_txt(monkeypatch):
    seen = []
    monkeypatch.setattr(requirements, "run_quiet", lambda cmd, **kw: seen.append(cmd))
    assert requirements.install_packages() is True
    [cmd] = seen
    assert cmd[1:4] == ["-m", "pip", "install"] and cmd[-1] == str(paths.APP_DIR / "requirements.txt")

    def fail(cmd, **kw):
        raise subprocess.CalledProcessError(1, cmd)
    monkeypatch.setattr(requirements, "run_quiet", fail)
    assert requirements.install_packages() is False
