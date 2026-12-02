"""Run the real program in a pseudo-terminal."""

import os
import pty
import select
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="needs a pty")


def run_in_pty(args, key_after=None, timeout=10.0):
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(TERM="xterm-256color", LANG="C.UTF-8", LC_ALL="C.UTF-8",
                          LINES="24", COLUMNS="80")
        os.execv(sys.executable, [sys.executable, str(ROOT / "67"), *args])
    out, start, sent = b"", time.monotonic(), False
    while time.monotonic() - start < timeout:
        if key_after and not sent and time.monotonic() - start > key_after[0]:
            os.write(fd, key_after[1])
            sent = True
        r, _, _ = select.select([fd], [], [], 0.05)
        if r:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            out += chunk
    done, status = os.waitpid(pid, os.WNOHANG)
    if not done:
        os.kill(pid, 9)
        os.waitpid(pid, 0)
        return out, None, time.monotonic() - start
    return out, os.waitstatus_to_exitcode(status), time.monotonic() - start


def test_runs_and_exits():
    out, code, took = run_in_pty(["-d", "1"])
    assert code == 0
    assert took < 5
    assert "SIX".encode() in out


def test_forever_quits_on_q():
    out, code, _ = run_in_pty(["-f"], key_after=(1.0, b"q"))
    assert code == 0


def test_name_is_a_valid_command(tmp_path):
    # a command can be called "67": bash finds it on PATH like any other
    import subprocess
    link = tmp_path / "67"
    link.symlink_to(ROOT / "67")
    r = subprocess.run(["bash", "-c", "67 --version"], capture_output=True, text=True,
                       env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"})
    assert r.stdout.strip() == "67 1.0.0"
