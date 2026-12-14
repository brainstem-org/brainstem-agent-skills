"""Keep import plans generic and require the capabilities the protocol reads from the server."""

import json
import re

import yaml

from static_paths import ROOT

BUNDLE = json.loads((ROOT / "tests" / "fixtures" / "agent_reference.json").read_text(encoding="utf-8"))


def _import_plan():
    text = (ROOT / "references" / "import-protocol.md").read_text(encoding="utf-8")
    match = re.search(r"```yaml\n(.*?)```", text, re.S)
    assert match, "import-protocol.md has no yaml import plan"
    return yaml.safe_load(match.group(1))["import_plan"]


def test_template_leaves_server_facts_to_the_reference():
    plan = _import_plan()
    assert plan["import_model"] in plan["kinds_in_source"]
    assert plan["existing_records"]
    assert plan["import_model"].startswith("<")
    for section in ("columns", "value_maps", "defaults"):
        assert all(key.startswith("<") for key in plan[section])
    for sample in plan["samples"]:
        assert sample["values"].keys() <= plan["columns"].keys()
    rows = plan["rows"]
    assert all(action.startswith("<") for action in rows["validated"])
    assert sum(rows["validated"].values()) + rows["left_out"] == rows["in_source"]


def test_server_supports_stage_planning_and_safe_resumption():
    page = BUNDLE["pages"]["batch-import.md"]
    assert "| Holds | Existing records | Required columns | After |" in page
    assert "`account_id`" in page
    feed = BUNDLE["documents"]["api_surface"]["batch_import"]
    assert feed["limits"]["result_retention_days"] > 0
    for model in feed["models"]:
        assert "holds" in model
        assert f"batch-import/{model['model']}.md" in BUNDLE["pages"]


def test_the_user_decides_which_kinds_of_record_are_created():
    protocol = " ".join((ROOT / "references" / "import-protocol.md").read_text(encoding="utf-8").split())
    assert "show the user that split **before you map anything**" in protocol
    assert "**Ask which kinds to create.**" in protocol
    assert "never fold one kind of record into another" in protocol
    skill = " ".join((ROOT / "skills" / "brainstem-import" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "ask which kinds to create" in skill


def test_plan_replaces_the_itemised_list_only_for_tables():
    protocol = " ".join((ROOT / "references" / "write-protocol.md").read_text(encoding="utf-8").split())
    assert "`brainstem-import` skill's task" in protocol
    assert "the count is still confirmed explicitly" in protocol
    imports = " ".join((ROOT / "references" / "import-protocol.md").read_text(encoding="utf-8").split())
    assert "wait for an explicit yes that names the count" in imports
    assert "Never delete it, never edit it" in imports
    assert "Batch writes require the supported Python client or its CLI" in imports
    assert "Correct only confirmed unwritten rows" in imports
