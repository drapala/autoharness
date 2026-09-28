from autoharness import config
from autoharness.hook import dispatch, scope_guard


def test_work_path_is_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr(scope_guard, "WORK_PATH_PREFIXES", (tmp_path,))
    assert scope_guard.skip_reason({"cwd": str(tmp_path / "tc")}, env={}) == "work_scope"


def test_work_remote_is_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr(scope_guard, "WORK_PATH_PREFIXES", ())
    monkeypatch.setattr(scope_guard, "_origin_url", lambda cwd: "https://github.com/TCLabs-Systems/tc.git")
    assert scope_guard.skip_reason({"cwd": str(tmp_path)}, env={}) == "work_scope"


def test_unattended_is_skipped(tmp_path):
    env = {"CLAUDE_CODE_SESSION_ATTENDED": "0"}
    assert scope_guard.skip_reason({"cwd": str(tmp_path)}, env=env) == "unattended_session"


def test_personal_attended_passes(tmp_path, monkeypatch):
    monkeypatch.setattr(scope_guard, "WORK_PATH_PREFIXES", ())
    monkeypatch.setattr(scope_guard, "_origin_url", lambda cwd: "git@github.com:drapala/metaxon.git")
    env = {"CLAUDE_CODE_SESSION_ATTENDED": "1"}
    assert scope_guard.skip_reason({"cwd": str(tmp_path)}, env=env) is None


def test_reflector_child_passes_even_unattended_in_work_path(tmp_path, monkeypatch):
    monkeypatch.setattr(scope_guard, "WORK_PATH_PREFIXES", (tmp_path,))
    env = {config.CHILD_SESSION_ENV: "1", "CLAUDE_CODE_SESSION_ATTENDED": "0"}
    assert scope_guard.skip_reason({"cwd": str(tmp_path)}, env=env) is None


def test_dispatch_ignores_work_scope_event(tmp_path, monkeypatch):
    monkeypatch.setattr(scope_guard, "WORK_PATH_PREFIXES", (tmp_path,))
    monkeypatch.delenv(config.CHILD_SESSION_ENV, raising=False)
    verdict = dispatch.dispatch({"hook_event_name": "Stop", "cwd": str(tmp_path)})
    assert verdict == {"ignored": True, "reason": "work_scope"}
