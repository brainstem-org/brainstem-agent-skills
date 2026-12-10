"""The import-plan illustration in references/import-protocol.md names only an import model, columns and
validation actions that exist in the server's agent reference, so it cannot drift silently."""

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


def _model(name):
    models = {model["model"]: model for model in BUNDLE["documents"]["api_surface"]["batch_import"]["models"]}
    assert name in models, f"unknown import model {name}"
    return models[name]


def test_example_names_a_real_model_and_its_columns():
    plan = _import_plan()
    columns = {field["column"] for field in _model(plan["import_model"])["fields"]}
    named = set(plan["columns"]) | set(plan["value_maps"]) | set(plan["defaults"])
    for sample in plan["samples"]:
        named |= set(sample["values"])
    assert named <= columns, f"{plan['import_model']} has no column {sorted(named - columns)}"


def test_example_fills_every_required_column():
    plan = _import_plan()
    required = {field["column"] for field in _model(plan["import_model"])["fields"] if field["required"]}
    assert required <= set(plan["columns"]), f"the illustration leaves out {sorted(required - set(plan['columns']))}"


def test_example_counts_use_the_validation_actions_of_the_reference():
    plan = _import_plan()
    page = BUNDLE["pages"]["batch-import.md"]
    for action in plan["rows"]["validated"]:
        assert f"| `{action}` |" in page, f"batch-import.md lists no validation action {action}"
    validated = plan["rows"]["validated"]
    assert sum(validated.values()) + plan["rows"]["left_out"] == plan["rows"]["in_source"]


def test_plan_replaces_the_itemised_list_only_for_tables():
    protocol = " ".join((ROOT / "references" / "write-protocol.md").read_text(encoding="utf-8").split())
    assert "`brainstem-import` skill's task" in protocol
    assert "the count is still confirmed explicitly" in protocol
    imports = " ".join((ROOT / "references" / "import-protocol.md").read_text(encoding="utf-8").split())
    assert "wait for an explicit yes that names the count" in imports
    assert "Never delete it, never edit it" in imports
