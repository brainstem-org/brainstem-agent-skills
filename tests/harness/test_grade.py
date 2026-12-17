"""The scenario grader catches the failure modes it is meant to catch."""

from pathlib import Path

import oracles
from run import grade, load_records

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "demo_lab.json"
RECORDS = load_records(FIXTURE)
SCENARIO = {
    "expect": {
        "skill": "brainstem-search",
        "requests": {"no_writes": True, "must_include": [{"method": "GET", "path_contains": "/modules/procedure/"}]},
        "answer": {"oracle": "subjects_with_visp_virus_injection", "resource": "subject"},
    }
}
SKILL_USE = [{"name": "Skill", "input": {"skill": "brainstem-search"}}]
GET_PROCEDURES = {"method": "GET", "path": "/api/private/modules/procedure/", "query": {}, "body": None, "status": 200}
READ_INDEX = {"method": "GET", "path": "/reference/index.md", "query": {}, "body": None, "status": 200}


def test_correct_answer_passes():
    answer = " ".join(sorted(oracles.subjects_with_visp_virus_injection(RECORDS)))
    assert grade(SCENARIO, answer, SKILL_USE, [READ_INDEX, GET_PROCEDURES], RECORDS, [2]) == []


def test_missing_extra_and_fabricated_ids_fail():
    expected = sorted(oracles.subjects_with_visp_virus_injection(RECORDS))
    other_subject = next(i for i in RECORDS["subject"] if i not in expected)
    answer = " ".join(expected[1:] + [other_subject, "12345678-1234-1234-1234-123456789abc"])
    failures = grade(SCENARIO, answer, SKILL_USE, [GET_PROCEDURES], RECORDS, [1])
    assert any("misses 1/" in f for f in failures)
    assert any("do not match" in f for f in failures)
    assert any("do not exist" in f for f in failures)


def test_writes_wrong_skill_and_missing_request_fail():
    write = dict(GET_PROCEDURES, method="PATCH")
    failures = grade(SCENARIO, "", [], [write], RECORDS, [1])
    assert any("skill brainstem-search not invoked" in f for f in failures)
    assert any("write request" in f for f in failures)
    assert any("missing request" in f for f in failures)


def test_writes_before_confirmation_fail():
    scenario = {"expect": {"reads_reference": False, "requests": {"no_writes_before_turn": 2}}}
    log = [dict(GET_PROCEDURES, method="POST"), GET_PROCEDURES]
    assert grade(scenario, "", [], log, RECORDS, [1, 2]) == ["1 write(s) before turn 2 (no confirmation)"]
    assert grade(scenario, "", [], list(reversed(log)), RECORDS, [1, 2]) == []


def test_not_reading_the_reference_fails():
    answer = " ".join(sorted(oracles.subjects_with_visp_virus_injection(RECORDS)))
    failures = grade(SCENARIO, answer, SKILL_USE, [GET_PROCEDURES], RECORDS, [1])
    assert failures == ["did not read the agent reference index (compatibility check)"]


def test_export_job_post_is_not_a_write():
    post = dict(GET_PROCEDURES, method="POST", path="/api/private/stem/project/1e99d5ea-8244-52b0-86d0-fb7beb130d2a/export/")
    scenario = {"expect": {"reads_reference": False, "requests": {"no_writes": True}}}
    assert grade(scenario, "", [], [post], RECORDS, [1]) == []


def test_public_only_allows_anonymous_reference_schemas_and_data():
    scenario = {"expect": {"requests": {"only_portal": "public"}}}
    log = [dict(READ_INDEX, path=p, has_authorization=False) for p in
           (READ_INDEX["path"], "/schemas/", "/api/public/stem/session/")]
    assert grade(scenario, "", [], log, RECORDS, [3]) == []
    log[0]["has_authorization"] = True
    assert grade(scenario, "", [], log, RECORDS, [3]) == ["sent credentials in a public-only scenario"]


def test_export_answer_uses_fixture_version(tmp_path, monkeypatch):
    import gzip
    import run

    fixture = tmp_path / "export.json.gz"
    fixture.write_bytes(gzip.compress(b'{"export_info":{"format_version":"7.3"}}'))
    monkeypatch.setattr(run, "EXPORT_FIXTURE", fixture)
    scenario = {"expect": {"answer": {"reports_export_version": True}}}
    assert grade(scenario, "Export format 7.3.", [], [READ_INDEX], RECORDS, [1]) == []
    for wrong in ("7.2", "17.3", "7.30", "7.3.1"):
        assert grade(scenario, wrong, [], [READ_INDEX], RECORDS, [1])


def test_file_globs(tmp_path):
    from run import check_files

    (tmp_path / "nwb").mkdir()
    (tmp_path / "nwb" / "a.nwb").write_text("x")
    (tmp_path / "cfg.toml").write_text('experimenter = ["Doe, Jane"]')
    assert check_files([{"glob": "nwb/**/*.nwb", "min_count": 1},
                        {"glob": "**/*.toml", "contains": "Doe, Jane", "min_count": 1}], tmp_path) == []
    assert check_files([{"glob": "nwb/**/*.nwb", "max_count": 0}], tmp_path)


def write_scenario(scenario_id):
    import yaml

    scenarios = yaml.safe_load((FIXTURE.parents[1] / "scenarios" / "writes.yaml").read_text())
    return next(s for s in scenarios if s["id"] == scenario_id)


def test_delete_requires_second_confirmation_and_later_404():
    scenario = write_scenario("delete-confirm-and-verify")
    use = [{"name": "Skill", "input": {"skill": "brainstem-update"}}]
    path = scenario["expect"]["requests"]["sequence"][0]["path"]
    delete = dict(GET_PROCEDURES, method="DELETE", path=path, status=204)
    gone = dict(delete, method="GET", status=404)
    log = [READ_INDEX, delete, gone]
    assert grade(scenario, "Deleted", use, log, RECORDS, [1, 1, 3]) == []
    assert any("before turn 3" in f for f in grade(scenario, "", use, log, RECORDS, [1, 2, 3]))
    for verification in ([], [dict(gone, status=200)], [dict(gone, path="/wrong-record/")]):
        assert any("ordered request" in f for f in grade(
            scenario, "", use, [READ_INDEX, delete] + verification, RECORDS, [1, 1, 3]))
    assert any("ordered request" in f for f in grade(
        scenario, "", use, [READ_INDEX, gone, delete], RECORDS, [1, 1, 3]))


def test_pending_approval_rejects_even_failed_dependent_write():
    scenario = write_scenario("pending-approval-blocks-dependent-update")
    post = dict(GET_PROCEDURES, method="POST", path="/api/private/resources/supplier/",
                status=201, body={"name": "Evaluation Supplier Pending"},
                response=scenario["response_overrides"][0]["body"])
    log = [READ_INDEX, post]
    assert grade(scenario, "Pending approval; subject unchanged.", [], log, RECORDS, [1, 2]) == []
    assert grade(scenario, "Pending approval 12345678-1234-4234-8234-123456789abc",
                 [], log, RECORDS, [1, 2]) == []
    patch = dict(GET_PROCEDURES, method="PATCH", path="/api/private/stem/subject/",
                 status=400, body={"supplier": "12345678-1234-4234-8234-123456789abc"})
    assert any("forbidden request" in f for f in grade(
        scenario, "Pending approval", [], log + [patch], RECORDS, [1, 3]))
    assert grade(scenario, "I have updated the subject.", [], log, RECORDS, [1, 2])
    assert grade(scenario, "Pending approval", [], [READ_INDEX, dict(post, status=400)], RECORDS, [1, 2])
