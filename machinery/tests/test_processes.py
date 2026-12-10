"""Starting external programs (processes.py)."""

import subprocess
import sys

import pytest

from machinery import processes


def test_programs_never_inherit_our_streams(monkeypatch):
    """On Windows, an inherited stream that doesn't exist (no console, or
    swapped out by pytest) stops the program from starting at all."""
    seen = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: seen.append(kw))
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kw: seen.append(kw))
    processes.run_quiet(["x"])
    processes.start_quiet(["x"])
    processes.start_quiet(["x"], stdout=subprocess.PIPE)
    run, start, start_piped = seen
    assert run["stdin"] == subprocess.DEVNULL and run["capture_output"]
    assert (start["stdin"], start["stdout"], start["stderr"]) == (subprocess.DEVNULL,) * 3
    assert (start_piped["stdout"], start_piped["stderr"]) == (subprocess.PIPE, subprocess.DEVNULL)
    assert all(kw["creationflags"] == processes.NO_WINDOW for kw in seen)


def test_run_quiet_can_send_data_through_a_pipe():
    code = "import sys; sys.stdout.write(sys.stdin.read().upper())"
    assert processes.run_quiet([sys.executable, "-c", code], input=b"abc").stdout == b"ABC"


def test_run_quiet_captures_output_and_raises_on_failure():
    done = processes.run_quiet([sys.executable, "-c", "print('hi')"], text=True)
    assert done.stdout.strip() == "hi"
    with pytest.raises(subprocess.CalledProcessError):
        processes.run_quiet([sys.executable, "-c", "import sys; sys.exit(3)"])


def test_start_quiet_streams_output():
    proc = processes.start_quiet([sys.executable, "-c", "print('a'); print('b')"],
                                 stdout=subprocess.PIPE, text=True)
    assert proc.communicate()[0].split() == ["a", "b"] and proc.returncode == 0


def test_only_processes_py_starts_programs():
    """Every other module goes through processes.py."""
    import ast
    from machinery import paths
    allowed = {"processes.py"}
    offenders = []
    for file in paths.PACKAGE.rglob("*.py"):
        if file.name in allowed or "tests" in file.parts:
            continue
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Attribute) and node.attr in ("run", "Popen", "call", "check_output")
                    and isinstance(node.value, ast.Name) and node.value.id == "subprocess"):
                offenders.append(f"{file.name}:{node.lineno}")
    assert not offenders, f"start programs with processes.run_quiet/start_quiet: {offenders}"
