"""The checks of this milestone on models that have nothing to do with its regression case.

Each model here is one the repository already ships for another purpose; only
the needs files and the populations are written for these tests.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support.cli_runner import completed_text
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)

from gnd import api
from gnd.model import load_model, load_model_bytes

REPO = Path(__file__).resolve().parents[1]
FIXTURES = REPO / "tests/fixtures/ontology-from-questions/other-domain"
STAFFING = REPO / "src/gnd/examples/staffing/model.orm.yaml"
APPROVALS = REPO / "src/gnd/examples/approvals/model.orm.yaml"
SHAPES = REPO / "tests/fixtures/public-semantic-shapes/model.orm.yaml"


def _needs_check(model: Path, needs_file: Path, *extra: Any) -> tuple[int, dict[str, Any]]:
    result = completed_text(case.gnd("needs", "check", model, needs_file, *extra))
    assert result.stdout, result.stderr
    return result.returncode, json.loads(result.stdout)


def test_the_needs_check_names_each_outcome_on_the_staffing_example() -> None:
    """Unit U2 on a version-1 model of entities only, with no uniqueness constraint."""
    code, report = _needs_check(STAFFING, FIXTURES / "staffing.needs.yaml")
    written = [need["id"] for need in case.load_yaml(FIXTURES / "staffing.needs.yaml")["needs"]]
    assert [need["id"] for need in report["needs"]] == written and len(set(written)) == 8
    assert code == 1 and report["format"] == "gnd-needs-report-v1" and report["model_id"] == "staffing"
    cross, neighbour = "instances-cross-joined", "neighbour-matched"
    expected = {
        "cross-joined-team-sites": [(cross, "two instances sharing team return 4 rows where 2 are wanted")],
        "sound-team-of-a-staff-member": [],
        "sound-contractors": [],
        "neighbour-base-site": [(neighbour, "an instance of neighbour-parking-site changes the rows from 1 to 2")],
        "neighbour-parking-site": [(neighbour, "an instance of neighbour-base-site changes the rows from 1 to 2")],
        "missing-part-mentee": [("part-not-bound", "no head role holds part mentee"),
                                 (neighbour, "an instance of cross-joined-teams-and-mentees changes the rows from 1 to 2")],
        "unconnected-team-and-site": [("join-not-connected", "the body falls into 2 groups sharing no variable")],
        "cross-joined-teams-and-mentees": [(cross, "two instances sharing staff return 4 rows where 2 are wanted")],
    }
    assert report["needs"] == [
        {"id": name, "outcome": issues[0][0] if issues else "pass", "also": [kind for kind, _ in issues[1:]],
         "findings": [{"outcome": kind, "detail": detail} for kind, detail in issues], "unchecked": []}
        for name, issues in expected.items()]
    assert report["counts"] == {"instances-cross-joined": 2, "join-not-connected": 1, "neighbour-matched": 2,
                                "part-not-bound": 1, "pass": 2}
    assert all(not need["unchecked"] for need in report["needs"])


def test_the_needs_check_on_the_approvals_example_and_its_own_population() -> None:
    """Unit U2 on a version-2 model with a three-role fact type, a Date role and uniqueness constraints."""
    code, report = _needs_check(APPROVALS, FIXTURES / "approvals.needs.yaml",
                                "--population", APPROVALS.parent / "state.pop.yaml")
    by_id = {need["id"]: need for need in report["needs"]}
    assert [need["id"] for need in report["needs"]] == [
        need["id"] for need in case.load_yaml(FIXTURES / "approvals.needs.yaml")["needs"]] and len(by_id) == 3
    assert code == 1 and {name: need["outcome"] for name, need in by_id.items()} == {
        "sound-reimbursement": "pass", "sound-approved-and-paid": "pass", "mismatch-paid-on-as-text": "kind-mismatch"}
    stated = case.load_yaml(APPROVALS.parent / "state.pop.yaml")["facts"]
    assert report["model_id"] == "urn:gnd-example:approvals" and report["format"] == "gnd-needs-report-v1"
    assert report["counts"] == {"pass": 2, "kind-mismatch": 1}
    paid = stated["expense_reimbursed"]
    joined = [{"approver": approval["approver"], "expense": row["expense"], "paid_on": row["paid_on"]}
              for row in paid for approval in stated["expense_approved_by"] if approval["expense"] == row["expense"]]
    dates = [{"expense": row["expense"], "paid_on": row["paid_on"]} for row in paid]
    assert joined
    for name, wanted in (("sound-reimbursement", paid), ("sound-approved-and-paid", joined),
                         ("mismatch-paid-on-as-text", dates)):
        entry = by_id[name]
        issues = [{"outcome": "kind-mismatch", "detail": "part paid_on is Integer and is bound to the Date type paid_on"}]
        assert entry["findings"] == (issues if name == "mismatch-paid-on-as-text" else [])
        assert entry["also"] == entry["unchecked"] == []
        observed = entry["population_rows"]
        assert observed["status"] == "complete" and observed["count"] == len(wanted)
        assert case.ordered(observed["rows"]) == case.ordered(wanted)


PAID = [(1, "ada", "2026-10-09"), (2, "ada", "2026-09-30"), (3, "ada", "2026-11-02"), (4, "bo", "2025-12-31"),
        (5, "bo", "2026-01-01")]


@pytest.mark.parametrize(("function", "wanted"), [("max", {"ada": "2026-11-02", "bo": "2026-01-01"}),
                                                   ("min", {"ada": "2026-09-30", "bo": "2025-12-31"})])
def test_a_date_extreme_on_the_approvals_example(tmp_path: Path, function: str, wanted: dict[str, str]) -> None:
    """Unit U1 on another model: the earliest and latest payment day of each approver, one stored value per approver."""
    document = load_model(APPROVALS).model_dump(mode="json", exclude_none=True, exclude_unset=True, exclude={"warnings"})
    document["fact_types"].append({
        "id": "approver_payment_day", "reading": "{Approver} has payment day {PaidOn}",
        "roles": [{"object_type": "approver", "role_name": "approver"}, {"object_type": "paid_on", "role_name": "paid_on"}],
        "derivation": "derived", "storage": "computed",
        "derivation_rule": {
            "body": [{"fact_type": "expense_approved_by", "bind": {"expense": "$e", "approver": "$a"}},
                     {"fact_type": "expense_reimbursed", "bind": {"expense": "$e", "amount": "$amount", "paid_on": "$day"}}],
            "aggregate": {"fn": function, "of": "$day", "over": ["$e"], "as": "$chosen"},
            "head": {"approver": "$a", "paid_on": "$chosen"}}})
    model = load_model_bytes(json.dumps(document).encode(), source="approvals.json")
    population = tmp_path / "paid.pop.json"
    population.write_text(json.dumps({
        "population": {"model": "model.orm.yaml", "model_id": "urn:gnd-example:approvals", "source": "synthetic",
                       "covers": ["expense_approved_by", "expense_reimbursed"]},
        "facts": {"expense_approved_by": [{"expense": e, "approver": a} for e, a, _day in PAID],
                  "expense_reimbursed": [{"expense": e, "amount": 10 * e, "paid_on": day} for e, _a, day in PAID]}}),
        encoding="utf-8")
    (extension,) = api.check_with_extensions(model, str(population), fact_types=["approver_payment_day"])["extensions"]
    assert extension["status"] == "complete", extension
    assert case.ordered(extension["rows"]) == case.ordered(
        [{"approver": approver, "paid_on": day} for approver, day in wanted.items()])


OPENED = {"a": "2026-03-01T09:00:00+00:00", "b": "2026-03-01T10:30:00+02:00", "c": "2026-03-01T08:45:00-01:00"}


@pytest.mark.parametrize(("function", "wanted"), [("max", OPENED["c"]), ("min", OPENED["b"])])
def test_a_datetime_extreme_on_the_shapes_fixture_is_chosen_by_instant(tmp_path: Path, function: str, wanted: str) -> None:
    """Unit U1 on a version-1 fixture model: the latest instant is the least text here, and the earliest the greatest."""
    assert max(OPENED.values()) == OPENED["b"] and min(OPENED.values()) == OPENED["c"]
    document = load_model(SHAPES).model_dump(mode="json", exclude_none=True, exclude_unset=True, exclude={"warnings"})
    document["fact_types"].append({
        "id": "window_extreme", "reading": "the windows have extreme {Moment}",
        "roles": [{"object_type": "moment", "role_name": "opened"}], "derivation": "derived", "storage": "computed",
        "derivation_rule": {
            "body": [{"fact_type": "item_window", "bind": {"item": "$i", "opened": "$o", "closed": "$c"}}],
            "aggregate": {"fn": function, "of": "$o", "over": ["$i"], "as": "$chosen"}, "head": {"opened": "$chosen"}}})
    model = load_model_bytes(json.dumps(document).encode(), source="shapes.json")
    population = tmp_path / "windows.pop.json"
    population.write_text(json.dumps({
        "population": {"model": "model.orm.yaml", "model_id": document["model_id"], "source": "synthetic",
                       "covers": ["item_window"]},
        "facts": {"item_window": [{"item": item, "opened": opened, "closed": "2026-03-02T09:00:00+00:00"}
                                  for item, opened in OPENED.items()]}}), encoding="utf-8")
    (extension,) = api.check_with_extensions(model, str(population), fact_types=["window_extreme"])["extensions"]
    assert extension == {"fact_type": "window_extreme", "status": "complete", "rows": [{"opened": wanted}]}
