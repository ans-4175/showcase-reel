"""Shared helpers for driving anoa from the showcase-reel scripts.

anoa is started once per task on a high port (its default 9222 collides with Chrome's debug port), in
headless mode, and closed when the task ends. Use --ephemeral unless a logged-in session is needed.
"""
import os
import signal
import socket
import subprocess
import time
from pathlib import Path

DEFAULT_PORT = 9247


def port_is_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) != 0


def status(port):
    return subprocess.run(["anoa", "--port", str(port), "status"], capture_output=True, text=True).returncode == 0


def run(port, *args, tab=None):
    cmd = ["anoa", "--port", str(port)] + (["--tab", tab] if tab else []) + list(args)
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def start(port=DEFAULT_PORT, profile=None):
    """Start anoa unless one already listens. Returns (pid or None, started_here)."""
    if status(port):
        return None, False
    cmd = ["anoa", "--headless", "--port", str(port)]
    cmd += ["--profile", profile] if profile else ["--ephemeral"]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(20):
        time.sleep(0.5)
        if status(port):
            return proc.pid, True
        if proc.poll() is not None:
            break
    raise SystemExit(f"anoa did not start on port {port}: {' '.join(cmd)}")


def stop(port, pid=None, started_here=True):
    """Close anoa and make sure no renderer is left behind (each instance is ~190 MB)."""
    if not started_here:
        return
    run(port, "close")
    time.sleep(1)
    if pid and subprocess.run(["kill", "-0", str(pid)], capture_output=True).returncode == 0:
        os.kill(pid, signal.SIGTERM)
        time.sleep(1)
    if status(port) and pid:
        os.kill(pid, signal.SIGKILL)
        time.sleep(0.5)
    no_anoa_left = not subprocess.run(["pgrep", "-x", "anoa"], capture_output=True, text=True).stdout.strip()
    if not status(port) and no_anoa_left:
        for p in subprocess.run(["pgrep", "-f", "QtWebEngineProcess"], capture_output=True, text=True).stdout.split():
            try:
                os.kill(int(p), signal.SIGTERM)
            except ProcessLookupError:
                pass


def eval_js(port, js, tab=None):
    rc, out, err = run(port, "eval", js, tab=tab)
    if rc != 0:
        raise SystemExit(f"anoa eval failed: {err or out}")
    return out


def screenshot(port, path, tab=None):
    rc, out, err = run(port, "screenshot", str(path), tab=tab)
    if rc != 0 or not Path(path).exists():
        raise SystemExit(f"anoa screenshot failed: {err or out}")


HIDE_SCROLLBARS = ("const s=document.createElement('style');s.textContent="
                   "'::-webkit-scrollbar{display:none!important}html{scrollbar-width:none}*{caret-color:transparent!important}';"
                   "document.head.append(s);'ok'")
