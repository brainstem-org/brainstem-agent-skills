"""SKILL.md files follow the Agent Skills specification and stay within size limits."""

import re

import pytest
import yaml

from static_paths import ROOT, skill_dirs

SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_BODY_LINES = 500


def split_frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert match, "SKILL.md must start with YAML frontmatter between --- lines"
    return yaml.safe_load(match.group(1)), match.group(2)


@pytest.mark.parametrize("skill_dir", skill_dirs(), ids=lambda p: p.name)
def test_frontmatter_follows_spec(skill_dir):
    meta, body = split_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    assert set(meta) <= SPEC_KEYS, f"non-spec keys: {set(meta) - SPEC_KEYS}"
    assert meta["name"] == skill_dir.name
    assert len(meta["name"]) <= 64 and NAME_PATTERN.match(meta["name"])
    assert 1 <= len(meta["description"]) <= 1024
    if "compatibility" in meta:
        assert 1 <= len(meta["compatibility"]) <= 500
    if "metadata" in meta:
        assert all(isinstance(k, str) and isinstance(v, str) for k, v in meta["metadata"].items())
    assert len(body.splitlines()) < MAX_BODY_LINES


@pytest.mark.parametrize("skill_dir", skill_dirs(), ids=lambda p: p.name)
def test_skill_starts_with_connection_and_safety(skill_dir):
    _meta, body = split_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    assert "references/connection.md" in body
    assert "references/safety.md" in body


def _connection():
    return " ".join((ROOT / "references" / "connection.md").read_text(encoding="utf-8").split())


def _own_sources():
    """Skill and behavior files as written here, without the vendored copies under skills/*/references/."""
    files = list((ROOT / "references").glob("*.md")) + [p / "SKILL.md" for p in skill_dirs()]
    return {path: " ".join(path.read_text(encoding="utf-8").split()) for path in files}


def test_mcp_connection_checks_target_before_reference_reads():
    normalized = _connection()
    target_check = normalized.index("configured endpoint URL")
    assert target_check < normalized.index('read_reference("index.md")')
    assert "self-reported metadata" in normalized
    assert "initialize.serverInfo.websiteUrl" in normalized
    assert "cannot be verified from the host" in normalized


def test_connection_separates_the_two_credentials():
    normalized = _connection()
    assert "| | MCP sign-in | Personal token |" in normalized
    assert "Neither stands in for the other." in normalized
    assert "needs a personal token and does not need MCP" in normalized
    assert "Never try to read or reuse the MCP connection's token." in normalized
    assert "which credential it runs on (the MCP sign-in or a personal token)" in normalized


def test_user_chosen_route_comes_before_the_default_order():
    normalized = _connection()
    choice = normalized.index("If the user, unprompted, names a route")
    default = normalized.index("Otherwise use the first one available")
    assert choice < default
    assert "A local route needs the token check below to pass first." in normalized
    assert "Keep the whole task on that route" in normalized


def test_route_limits_never_switch_silently():
    normalized = _connection()
    assert "Never change route or credential silently." in normalized
    assert "Access limits take precedence over missing tools." in normalized
    assert "the current access level already permits the operation" in normalized
    assert "**A read-only connection or token**" in normalized
    assert "Continue on a local route only if they agree and the token check below passes" in normalized
    assert "**An operation beyond the token's access level**" in normalized
    assert "direct the user to the BrainSTEM web app" in normalized
    assert "Do not offer, suggest or start a switch to another route or credential" in normalized
    assert "approval of a switch you raised does not count" in normalized


def test_route_policy_is_stated_once_and_cited_elsewhere():
    connection = ROOT / "references" / "connection.md"
    for phrase in ("Do not offer, suggest or start a switch", "Never change route or credential silently",
                   "Neither stands in for the other"):
        holders = [path for path, text in _own_sources().items() if phrase in text]
        assert holders == [connection], (phrase, holders)
    sources = _own_sources()
    for cite_from in (ROOT / "skills" / "brainstem-update" / "SKILL.md",
                      ROOT / "skills" / "brainstem-export" / "SKILL.md",
                      ROOT / "references" / "write-protocol.md",
                      ROOT / "references" / "nwb-export.md"):
        assert "`references/connection.md`, section 3" in sources[cite_from], cite_from


def test_create_and_update_route_log_entries_to_their_actions():
    for name in ("brainstem-create", "brainstem-update"):
        text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "MCP `log_entry`" in text
        assert "resources/subjectlog.md" in text and "resources/procedurelog.md" in text


def test_every_skill_is_in_the_manifest():
    import json

    manifest = json.loads((ROOT / "tools" / "skill_manifest.json").read_text(encoding="utf-8"))["skills"]
    assert {p.name for p in skill_dirs()} == set(manifest)


def test_overview_routes_every_other_skill():
    overview = (ROOT / "skills" / "brainstem-overview" / "SKILL.md").read_text(encoding="utf-8")
    for skill_dir in skill_dirs():
        if skill_dir.name != "brainstem-overview":
            assert f"`{skill_dir.name}`" in overview, f"brainstem-overview does not list {skill_dir.name}"
