"""Created skills carry SKILL_NAME_SUFFIX in the directory name and in the frontmatter name."""
import pytest

from autoharness import config
from autoharness.hook.promoter import _with_suffix


@pytest.fixture(autouse=True)
def _suffix_on(monkeypatch):
    monkeypatch.setattr(config, "SKILL_NAME_SUFFIX", "-autoharness")

BODY = "---\nname: data-vetting\ndescription: Use when vetting a data source.\ncategory: data\n---\n\nRule.\n"


def test_create_gets_suffix_in_name_and_frontmatter():
    out = _with_suffix({"action": "create", "name": "data-vetting", "body": BODY})
    assert out["name"] == "data-vetting" + config.SKILL_NAME_SUFFIX
    assert f"name: data-vetting{config.SKILL_NAME_SUFFIX}\n" in out["body"]
    assert out["body"].count("name:") == 1


def test_already_suffixed_name_is_unchanged():
    name = "data-vetting" + config.SKILL_NAME_SUFFIX
    intent = {"action": "create", "name": name, "body": BODY.replace("data-vetting", name)}
    assert _with_suffix(intent) == intent


def test_modify_without_live_suffixed_skill_is_unchanged():
    for action in ("update", "patch", "delete", "remove_file"):
        intent = {"action": action, "name": "data-vetting", "body": BODY}
        assert _with_suffix(intent) == intent


def test_modify_points_at_live_suffixed_skill(monkeypatch):
    from autoharness.lib import skill_store
    live = {"data-vetting-autoharness", "umbrella-autoharness"}
    monkeypatch.setattr(skill_store, "find", lambda name, roots=None: "global" if name in live else None)
    out = _with_suffix({"action": "delete", "name": "data-vetting", "absorbed_into": "umbrella"})
    assert out["name"] == "data-vetting-autoharness"
    assert out["absorbed_into"] == "umbrella-autoharness"
