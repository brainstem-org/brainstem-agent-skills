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


def test_mcp_connection_checks_target_before_reference_reads():
    text = (ROOT / "references" / "connection.md").read_text(encoding="utf-8")
    normalized = " ".join(text.split())
    target_check = normalized.index("configured endpoint URL")
    assert target_check < normalized.index('read_reference("index.md")')
    assert "self-reported metadata" in normalized
    assert "initialize.serverInfo.websiteUrl" in normalized
    assert "cannot be verified from the host" in normalized
    assert "An authenticated MCP connection can still be read-only" in normalized
    assert "never silently switch credential paths" in normalized


def test_mcp_delete_handoff_policy_is_identical():
    connection = (ROOT / "references" / "connection.md").read_text(encoding="utf-8")
    update = (ROOT / "skills" / "brainstem-update" / "SKILL.md").read_text(encoding="utf-8")
    policy = next(paragraph for paragraph in connection.split("\n\n") if paragraph.startswith("With MCP, stop"))
    assert policy in update
    normalized = " ".join(policy.split())
    assert "direct the user to the BrainSTEM web app" in normalized
    assert "Do not offer or switch to a local REST/CLI client" in normalized
    assert "explicit user approval" not in normalized
    assert "delete double-confirmation" in normalized


def test_create_and_update_route_log_entries_to_their_actions():
    for name in ("brainstem-create", "brainstem-update"):
        text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "MCP `log_entry`" in text
        assert "resources/subjectlog.md" in text and "resources/procedurelog.md" in text


def test_every_skill_is_in_the_manifest():
    import json

    manifest = json.loads((ROOT / "tools" / "skill_manifest.json").read_text(encoding="utf-8"))["skills"]
    assert {p.name for p in skill_dirs()} == set(manifest)
