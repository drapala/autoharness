"""Local scope guard: keep the plugin off work repos and off unattended (headless) sessions.

The plugin has no per-directory switch, and its project layer follows the session cwd. This guard
runs before every event. It skips the event when the cwd is a work checkout (client code must not
feed skill learning) or when the session is headless (loop streams would flood the reflector).
A reflector child session always passes, because its Write/Edit deny lives in the dispatcher.
"""

import os
import subprocess
from pathlib import Path

from autoharness import config

WORK_PATH_PREFIXES = (
    Path.home() / "projects" / "archimetis",
    Path.home() / "projects" / "proofpoint",
    Path.home() / "projects" / "advantage-group",
    Path.home() / ".treehouse",
)
WORK_REMOTE_OWNERS = ("TCLabs-Systems", "ag-international", "proofpoint")


def _origin_url(cwd):
    try:
        out = subprocess.run(
            ["git", "-C", str(cwd), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=3,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def is_work_scope(cwd):
    path = Path(cwd).resolve()
    for prefix in WORK_PATH_PREFIXES:
        if path == prefix or prefix in path.parents:
            return True
    url = _origin_url(path).lower()
    return any(owner.lower() in url for owner in WORK_REMOTE_OWNERS)


def skip_reason(event, env=None):
    env = os.environ if env is None else env
    if env.get(config.CHILD_SESSION_ENV):
        return None
    if env.get("CLAUDE_CODE_SESSION_ATTENDED") == "0":
        return "unattended_session"
    cwd = event.get("cwd") or os.getcwd()
    try:
        if is_work_scope(cwd):
            return "work_scope"
    except OSError:
        return "work_scope"
    return None
