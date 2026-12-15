"""Unit U2 (phase OQ2a): the typed needs file and its round-trip check.

The gates run ``gnd needs check`` over the grown and the repaired model of the
regression case and compare each need's outcome with the ledger. The other
tests use a made-up lending model, so no rule of the check is fitted to the
case.
"""

from __future__ import annotations

import copy
import itertools
import json
import shutil
import time
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support.cli_runner import completed_text
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)

from gnd import needs

REPO = Path(__file__).resolve().parents[1]
HOME = REPO / "src/gnd/skills/gnd-orm-core/references/needs-format.md"


def _ledger() -> dict[str, Any]:
    return case.load_yaml(case.EXPECTED / "ledger.yaml")


def _targets() -> dict[str, dict[str, Any]]:
    return {row["id"]: row for row in case.load_yaml(case.EXPECTED / "targets.yaml")["targets"]}


def _write(folder: Path, name: str, document: Any) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def grown(tmp_path_factory) -> tuple[int, dict[str, Any]]:
    folder = tmp_path_factory.mktemp("grown").resolve()
    result = _run("needs", "check", case.GROWN, _write(folder, "needs.json", case.project_needs("as_grown")))
    return result.returncode, json.loads(result.stdout)


@pytest.fixture(scope="module")
def repaired(tmp_path_factory) -> tuple[int, dict[str, Any]]:
    folder = tmp_path_factory.mktemp("repaired").resolve()
    result = _run("needs", "check", case.REPAIRED, _write(folder, "needs.json", case.project_needs("repaired")),
                      "--population", case.POPULATIONS / "repaired.pop.json")
    return result.returncode, json.loads(result.stdout)


def _run(*arguments: Any):
    """The command run in process, with its streams as text."""
    return completed_text(case.gnd(*arguments))


def _outcomes(report: dict[str, Any]) -> dict[str, str]:
    assert len({need["id"] for need in report["needs"]}) == len(report["needs"])
    return {need["id"]: need["outcome"] for need in report["needs"]}


def _counted(report: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for need in report["needs"]:
        counts[need["outcome"]] = counts.get(need["outcome"], 0) + 1
    return counts


# --- The projection of OQ0's file (decision D7) ---

@pytest.mark.parametrize("key", ["as_grown", "repaired"])
def test_t1_projection_keeps_every_binding_of_the_v0_file(key: str) -> None:
    source = {need["id"]: need for need in case.load_yaml(case.CASE / "needs.v0.yaml")["needs"]}
    parsed = needs.parse_needs(case.project_needs(key))
    assert [need["id"] for need in parsed["needs"]] == list(source)
    for need in parsed["needs"]:
        original = source[need["id"]][key]
        clauses = original.get("clauses", [original])
        for clause, wanted in zip(need["clauses"], clauses, strict=True):
            constants = {**need["constants"], **need["fixed"]}
            for atom, expected in zip(clause["body"], wanted["body"], strict=True):
                for role, term in expected["bind"].items():
                    if role in constants and term == constants[role]:
                        assert atom["bind"][role] == "$" + role
            written = needs._substituted(need, clause)
            assert written["body"] == wanted["body"]
            assert written["head"] == (wanted.get("head") or original["head"])
            assert written.get("negate") == wanted.get("negate")
            assert written.get("where") == wanted.get("where")
        assert need["constants"] == (source[need["id"]].get("constants") or {})
        assert need["fixed"] == (original.get("constants") or {})
        renamed = case.NEEDS_PART_NAMES.get(need["id"], {})
        assert [(part["name"], part["kind"], part["primitive"], part["parameter"]) for part in need["parts"]] == [
            (renamed.get(part["name"], part["name"]), part["kind"], part.get("primitive"), part.get("parameter", False))
            for part in source[need["id"]]["parts"]]
        assert (need["grain"], need["rows_per_instance"]) == (
            source[need["id"]]["grain"], source[need["id"]]["rows_per_instance"])
        assert need["head_types"] == (original.get("head_types") or {})
        assert need["part_roles"] == {renamed.get(part, part): role
                                      for part, role in (original.get("part_roles") or {}).items()}
    assert case.NEEDS_PART_NAMES == {"N08-share-or-amount": {"amount": "consideration"}}
    if key == "repaired":
        by_id = {need["id"]: need for need in parsed["needs"]}
        acquisition, choice = by_id["N07-acquisition"], by_id["N08-share-or-amount"]
        assert not needs._is_neighbour(acquisition, choice)
        assert choice["part_roles"].pop("consideration") == "quantity"
        choice["part_roles"]["amount"] = "quantity"
        next(part for part in choice["parts"] if part["name"] == "consideration")["name"] = "amount"
        assert needs._is_neighbour(acquisition, choice)


# --- Gates over the grown model ---

def test_g1_grown_model_exits_1_with_the_named_outcomes(grown) -> None:
    code, report = grown
    found = _outcomes(report)
    assert code == 1 and report["format"] == "gnd-needs-report-v1"
    assert found["N01-total-revenue"] == "neighbour-matched"
    assert found["N07-acquisition"] == "instances-cross-joined"
    assert found["N04-division-region-revenue"] == "part-not-bound"
    assert found["N07a-completion-date"] == found["N07b-announcement-date"] == "neighbour-matched"
    assert found["N07c-seller"] == "kind-mismatch"
    assert found["N03-region-revenue"] == "join-not-connected"
    assert found["N08-share-or-amount"] == "part-not-bound"


def test_g2_grown_outcomes_and_counts_equal_the_ledger(grown) -> None:
    _code, report = grown
    wanted = _ledger()["counts"]["c1_outcomes"]
    assert _outcomes(report) == wanted["needs"]
    assert report["counts"] == wanted["per_outcome"] == _counted(report)
    assert sum(report["counts"].values()) == 15


def test_g2_datum_targets_of_findings_4_5_6_and_9(grown) -> None:
    _code, report = grown
    by_id = {need["id"]: need for need in report["needs"]}
    targets = _targets()
    for name in ("T04-n01-neighbour-matched", "T05-n07-cross-joined"):
        assert targets[name]["owner"] == "OQ2a"
        assert by_id[targets[name]["subject"]]["outcome"] == targets[name]["expected"]
    retail = by_id[targets["T06-n10-instance-check"]["subject"]]
    assert retail["outcome"] == "neighbour-matched" and "instances-cross-joined" in retail["also"]
    assert any("sharing division return 4 rows" in finding["detail"] for finding in retail["findings"])
    assert targets["T09-c1-outcomes"]["subject"] == "needs.v0.yaml"
    # Every finding carries a sentence, and the first failure in the ledger's order names the need.
    for need in report["needs"]:
        failures = [finding["outcome"] for finding in need["findings"]]
        assert all(finding["detail"] for finding in need["findings"])
        assert [need["outcome"], *need["also"]] == (sorted(set(failures), key=needs.OUTCOMES.index) or ["pass"])


# --- Gates over the repaired model ---

def test_g3_repaired_model_passes_every_need(repaired) -> None:
    code, report = repaired
    assert code == 0
    roster = [need["id"] for need in case.load_yaml(case.CASE / "needs.v0.yaml")["needs"]]
    assert [need["id"] for need in report["needs"]] == roster and len(set(roster)) == 15
    assert set(_outcomes(report).values()) == {"pass"}
    assert report["counts"] == _ledger()["counts"]["c1_outcomes"]["repaired"] == {"pass": 15} == _counted(report)
    assert all(not need["findings"] and not need["unchecked"] and not need["also"] for need in report["needs"])


def test_g4_n08_returns_three_rows_over_the_gold_facts(repaired) -> None:
    _code, report = repaired
    rows = {need["id"]: need["population_rows"] for need in report["needs"]}["N08-share-or-amount"]
    assert rows["status"] == "complete"
    assert rows["count"] == _ledger()["counts"]["c1_outcomes"]["n08_repaired_rows"] == 3
    stated = case.load_yaml(case.EXPECTED / "facts.yaml")["acquisitions"]
    wanted = [{"firm": row["acquirer"], "business": row["business"], "completed": row["completed"],
               "basis": "share" if row["share_percent"] is not None else "amount",
               "quantity": row["share_percent"] if row["share_percent"] is not None else row["consideration"]}
              for row in stated]
    assert len(rows["rows"]) == 3 and case.ordered(rows["rows"]) == case.ordered(wanted)


# --- A made-up lending model: each rule of the check with its counterpart ---

QUOTE = {"user_quote": "Stated by the librarian."}
LENDING: dict[str, Any] = {
    "version": 5, "model_id": "urn:example:lending", "source": {"kind": "text-conversation", "mode": "one-shot"},
    "object_types": [
        {"id": "loan", "kind": "entity", "reference": {"mode": "popular", "value_type": "loan_number"}},
        {"id": "loan_number", "kind": "value", "primitive": "String"},
        {"id": "member", "kind": "entity", "reference": {"mode": "popular", "value_type": "member_name"}},
        {"id": "member_name", "kind": "value", "primitive": "String"},
        {"id": "book", "kind": "entity", "reference": {"mode": "popular", "value_type": "book_title"}},
        {"id": "book_title", "kind": "value", "primitive": "String"},
        {"id": "due_date", "kind": "value", "primitive": "Date"},
        {"id": "term", "kind": "value", "primitive": "String"},
        {"id": "shelf", "kind": "value", "primitive": "String"},
    ],
    "fact_types": [
        {"id": "loan_by_member", "reading": "{Loan} is by {Member}",
         "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "member", "role_name": "member"}],
         "constraints": [{"type": "uniqueness", "roles": ["loan"], "modality": "alethic", "source": "explicit", "provenance": QUOTE,
                          "status": "confirmed"}]},
        {"id": "loan_of_book", "reading": "{Loan} is of {Book}",
         "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "book", "role_name": "book"}],
         "constraints": [{"type": "uniqueness", "roles": ["loan"], "modality": "alethic", "source": "explicit", "provenance": QUOTE,
                          "status": "confirmed"}]},
        {"id": "loan_due_on", "reading": "{Loan} is due on {DueDate}",
         "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "due_date", "role_name": "due"}]},
        {"id": "loan_has_term", "reading": "{Loan} has {Term}",
         "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "term", "role_name": "term"}],
         "constraints": [{"type": "uniqueness", "roles": ["loan"], "modality": "alethic", "source": "explicit", "provenance": QUOTE,
                          "status": "confirmed"}]},
        {"id": "member_borrowed_book", "reading": "{Member} borrowed {Book}",
         "roles": [{"object_type": "member", "role_name": "member"}, {"object_type": "book", "role_name": "book"}]},
        {"id": "member_has_due_date", "reading": "{Member} has {DueDate}",
         "roles": [{"object_type": "member", "role_name": "member"}, {"object_type": "due_date", "role_name": "due"}]},
        {"id": "book_on_shelf", "reading": "{Book} is on {Shelf}",
         "roles": [{"object_type": "book", "role_name": "book"}, {"object_type": "shelf", "role_name": "shelf"}],
         "constraints": [{"type": "uniqueness", "roles": ["book"], "modality": "deontic", "source": "explicit", "provenance": QUOTE,
                          "status": "confirmed"}]},
    ],
    "constraints": [{"type": "value", "object_type": "term", "allowed": ["standard", "short"], "modality": "alethic",
                     "source": "explicit", "provenance": QUOTE, "status": "confirmed"}],
}
PARTS = [{"name": "member", "kind": "entity", "parameter": True}, {"name": "book", "kind": "entity"},
         {"name": "due", "kind": "value", "primitive": "Date"}]
BY_LOAN = [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$member"}},
           {"fact_type": "loan_of_book", "bind": {"loan": "$l", "book": "$book"}},
           {"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$due"}}]
HEAD = {"member": "$member", "book": "$book", "due": "$due"}


def _need(identifier: str, body: list[dict[str, Any]], *, head: dict[str, Any] | None = None, grain: str = "loan",
          parts: list[dict[str, Any]] | None = None, rows: Any = "many", **binding: Any) -> dict[str, Any]:
    return {"id": identifier, "parts": copy.deepcopy(parts or PARTS), "grain": grain, "rows_per_instance": rows,
            "binding": {"body": copy.deepcopy(body), "head": dict(head or HEAD), **binding}}


def _lending(tmp_path: Path, *items: dict[str, Any], model: dict[str, Any] | None = None) -> tuple[dict[str, Any], int]:
    folder = tmp_path.resolve()
    return needs.check(_write(folder, "model.orm.yaml", model or LENDING),
                       _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": list(items)}))


def test_t10_a_sound_binding_passes(tmp_path: Path) -> None:
    report, code = _lending(tmp_path, _need("loans", BY_LOAN))
    assert (code, report["counts"]) == (0, {"pass": 1})


def test_t10_part_not_bound(tmp_path: Path) -> None:
    head = {"member": "$member", "book": "$book"}
    report, code = _lending(tmp_path, _need("loans", BY_LOAN, head=head),
                            _need("unbound-variable", BY_LOAN[:2], head=HEAD))
    assert code == 1 and _outcomes(report) == {"loans": "part-not-bound", "unbound-variable": "part-not-bound"}
    assert report["needs"][0]["findings"] == [{"outcome": "part-not-bound", "detail": "no head role holds part due"}]


def test_t10_part_roles_name_the_head_role(tmp_path: Path) -> None:
    head = {"borrower": "$member", "book": "$book", "due": "$due"}
    report, code = _lending(tmp_path, _need("loans", BY_LOAN, head=head, part_roles={"member": "borrower"}))
    assert code == 0, report


def test_t10_join_not_connected(tmp_path: Path) -> None:
    body = copy.deepcopy(BY_LOAN)
    body[2]["bind"]["loan"] = "$other"
    report, code = _lending(tmp_path, _need("loans", body))
    assert code == 1 and _outcomes(report) == {"loans": "join-not-connected"}


def test_t10_a_constant_does_not_join_two_atoms(tmp_path: Path) -> None:
    body = [{"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "$term"}},
            {"fact_type": "loan_has_term", "bind": {"loan": "$k", "term": "$term"}},
            {"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$member"}},
            {"fact_type": "loan_of_book", "bind": {"loan": "$k", "book": "$book"}}]
    parts = PARTS[:2]
    item = _need("loans", body, head={"member": "$member", "book": "$book"}, parts=parts)
    item["constants"] = {"term": "short"}
    report, code = _lending(tmp_path, item)
    assert code == 1 and _outcomes(report) == {"loans": "join-not-connected"}


@pytest.mark.parametrize("part,detail", [
    ({"name": "member", "kind": "value", "primitive": "String", "parameter": True}, "is value and is bound to the entity type member"),
    ({"name": "due", "kind": "value", "primitive": "Decimal"}, "is Decimal and is bound to the Date type due_date"),
    ({"name": "due", "kind": "entity"}, "is entity and is bound to the value type due_date"),
])
def test_t10_kind_mismatch(tmp_path: Path, part: dict[str, Any], detail: str) -> None:
    parts = [part if item["name"] == part["name"] else item for item in PARTS]
    report, code = _lending(tmp_path, _need("loans", BY_LOAN, parts=parts))
    assert code == 1 and _outcomes(report) == {"loans": "kind-mismatch"}
    assert detail in report["needs"][0]["findings"][0]["detail"]


def _terms(fixed: bool) -> list[dict[str, Any]]:
    items = []
    for term in ("short", "standard"):
        body = copy.deepcopy(BY_LOAN)
        if fixed:
            body.append({"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "$term"}})
        item = _need(f"{term}-loans", body, grain=f"{term}-loan")
        if fixed:
            item["binding"]["constants"] = {"term": term}
        items.append(item)
    return items


def test_t10_neighbour_matched_when_two_grains_share_one_binding(tmp_path: Path) -> None:
    report, code = _lending(tmp_path, *_terms(fixed=False))
    assert code == 1 and set(_outcomes(report).values()) == {"neighbour-matched"}
    assert "an instance of standard-loans changes the rows from 1 to 2" in report["needs"][0]["findings"][0]["detail"]


def test_t10_neighbours_told_apart_by_a_binding_constant_pass(tmp_path: Path) -> None:
    report, code = _lending(tmp_path, *_terms(fixed=True))
    assert (code, report["counts"]) == (0, {"pass": 2})


def test_t10_neighbour_matched_when_one_role_holds_two_parts(tmp_path: Path) -> None:
    returned = [{"name": "book", "kind": "entity"}, {"name": "returned", "kind": "value", "primitive": "Date"}]
    due = [{"name": "book", "kind": "entity"}, {"name": "due", "kind": "value", "primitive": "Date"}]
    body = BY_LOAN[1:]
    first = _need("due-dates", body, head={"book": "$book", "due": "$due"}, parts=due)
    second = _need("return-dates", body, head={"book": "$book", "returned": "$due"}, parts=returned)
    report, code = _lending(tmp_path, first, second)
    assert code == 1 and set(_outcomes(report).values()) == {"neighbour-matched"}
    same = _need("due-dates-again", body, head={"book": "$book", "due": "$due"}, parts=due)
    report, code = _lending(tmp_path / "same", first, same)
    assert (code, report["counts"]) == (0, {"pass": 2})


def test_t10_question_constants_alone_do_not_make_neighbours(tmp_path: Path) -> None:
    items = []
    for term in ("short", "standard"):
        body = [*copy.deepcopy(BY_LOAN), {"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "$term"}}]
        item = _need(f"{term}-loans", body)
        item["constants"] = {"term": term}
        items.append(item)
    report, code = _lending(tmp_path, *items)
    assert (code, report["counts"]) == (0, {"pass": 2})


def test_t10_instances_cross_joined(tmp_path: Path) -> None:
    body = [{"fact_type": "member_borrowed_book", "bind": {"member": "$member", "book": "$book"}},
            {"fact_type": "member_has_due_date", "bind": {"member": "$member", "due": "$due"}}]
    report, code = _lending(tmp_path, _need("loans", body))
    assert code == 1 and _outcomes(report) == {"loans": "instances-cross-joined"}
    assert report["needs"][0]["findings"] == [{
        "outcome": "instances-cross-joined",
        "detail": "two instances sharing member return 4 rows where 2 are wanted"}]


def test_t10_only_alethic_uniqueness_shapes_the_instances(tmp_path: Path) -> None:
    parts = [{"name": "book", "kind": "entity"}, {"name": "shelf", "kind": "value", "primitive": "String"},
             {"name": "member", "kind": "entity"}]
    body = [{"fact_type": "book_on_shelf", "bind": {"book": "$book", "shelf": "$shelf"}},
            {"fact_type": "member_borrowed_book", "bind": {"member": "$member", "book": "$book"}}]
    item = _need("shelves", body, head={"book": "$book", "shelf": "$shelf", "member": "$member"}, parts=parts)
    report, code = _lending(tmp_path / "deontic", item)
    assert code == 1 and _outcomes(report) == {"shelves": "instances-cross-joined"}
    model = copy.deepcopy(LENDING)
    model["fact_types"][-1]["constraints"][0]["modality"] = "alethic"
    report, code = _lending(tmp_path / "alethic", item, model=model)
    assert (code, report["counts"]) == (0, {"pass": 1})


def test_t10_one_row_per_instance(tmp_path: Path) -> None:
    parts = [{"name": "book", "kind": "entity", "parameter": True}, {"name": "shelf", "kind": "value", "primitive": "String"}]
    body = [{"fact_type": "book_on_shelf", "bind": {"book": "$book", "shelf": "$shelf"}}]
    report, code = _lending(tmp_path, _need("shelf", body, head={"book": "$book", "shelf": "$shelf"}, parts=parts, rows=1))
    assert (code, report["counts"]) == (0, {"pass": 1})
    # The two values differ in what is built: with one row per member no second instance shares the member.
    borrowed = [{"fact_type": "member_borrowed_book", "bind": {"member": "$member", "book": "$book"}},
                {"fact_type": "member_has_due_date", "bind": {"member": "$member", "due": "$due"}}]
    for rows, wanted in ((1, {"pass": 1}), ("many", {"instances-cross-joined": 1})):
        report, _code = _lending(tmp_path / str(rows), _need("due", borrowed, rows=rows))
        assert report["counts"] == wanted, (rows, report)


def test_t10_clauses_that_overlap_are_neighbour_matched(tmp_path: Path) -> None:
    parts = [{"name": "member", "kind": "entity", "parameter": True}, {"name": "book", "kind": "entity"}]
    loaned = {"body": copy.deepcopy(BY_LOAN[:2]), "head": {"member": "$member", "book": "$book", "by": "loan"}}
    borrowed = {"body": [{"fact_type": "member_borrowed_book", "bind": {"member": "$member", "book": "$book"}}],
                "head": {"member": "$member", "book": "$book", "by": "record"}}
    item = {"id": "books", "parts": parts, "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": [loaned, borrowed], "head_types": {"by": "shelf"}}}
    report, code = _lending(tmp_path, item)
    assert code == 1 and _outcomes(report) == {"books": "neighbour-matched"}
    assert report["needs"][0]["findings"] == [{
        "outcome": "neighbour-matched", "detail": "an instance of every clause returns 2 rows where 1 are wanted"}]


def test_t10_a_condition_no_made_up_value_meets_is_unchecked(tmp_path: Path) -> None:
    item = _need("loans", BY_LOAN, where=[{"operator": "<", "left": "$due", "right": "$due"}])
    report, code = _lending(tmp_path, item)
    assert code == 4 and _outcomes(report) == {"loans": "unchecked"}
    assert "no row from a true instance" in report["needs"][0]["unchecked"][0]


# --- Refused files (exit 3) ---

def _valid() -> dict[str, Any]:
    return {"format": "gnd-needs-v1", "needs": [_need("loans", BY_LOAN)]}


def _broken() -> list[tuple[str, Any]]:
    def changed(edit) -> dict[str, Any]:
        document = _valid()
        edit(document)
        return document

    def first(document):
        return document["needs"][0]

    return [
        ("not a mapping", ["needs"]),
        ("wrong format", changed(lambda d: d.update(format="oq-needs-v0"))),
        ("unknown top key", changed(lambda d: d.update(extra=1))),
        ("no needs", changed(lambda d: d.update(needs=[]))),
        ("needs not a list", changed(lambda d: d.update(needs={"a": 1}))),
        ("duplicate need", changed(lambda d: d["needs"].append(copy.deepcopy(d["needs"][0])))),
        ("unknown need key", changed(lambda d: first(d).update(as_grown={}))),
        ("missing grain", changed(lambda d: first(d).pop("grain"))),
        ("id not text", changed(lambda d: first(d).update(id=7))),
        ("long text", changed(lambda d: first(d).update(grain="g" * 513))),
        ("rows", changed(lambda d: first(d).update(rows_per_instance=2))),
        ("rows true", changed(lambda d: first(d).update(rows_per_instance=True))),
        ("part kind", changed(lambda d: first(d)["parts"][0].update(kind="thing"))),
        ("part parameter", changed(lambda d: first(d)["parts"][0].update(parameter="yes"))),
        ("entity primitive", changed(lambda d: first(d)["parts"][0].update(primitive="String"))),
        ("duplicate part", changed(lambda d: first(d)["parts"].append(dict(first(d)["parts"][0])))),
        ("body and clauses", changed(lambda d: first(d)["binding"].update(clauses=[{"body": BY_LOAN, "head": HEAD}]))),
        ("empty body", changed(lambda d: first(d)["binding"].update(body=[]))),
        ("atom key", changed(lambda d: first(d)["binding"]["body"][0].update(args={}))),
        ("float term", changed(lambda d: first(d)["binding"]["body"][0]["bind"].update(loan=1.5))),
        ("nested term", changed(lambda d: first(d)["binding"]["body"][0]["bind"].update(loan={"x": 1}))),
        ("null head", changed(lambda d: first(d)["binding"].update(head=None))),
        ("constant twice", changed(lambda d: (first(d).update(constants={"term": "short"}),
                                              first(d)["binding"].update(constants={"term": "short"})))),
        ("part_roles not a mapping", changed(lambda d: first(d)["binding"].update(part_roles=1))),
        ("head_types not a mapping", changed(lambda d: first(d)["binding"].update(head_types=1))),
        ("constants a list", changed(lambda d: first(d)["binding"].update(constants=[]))),
        ("need constants zero", changed(lambda d: first(d).update(constants=0))),
        ("part_roles false", changed(lambda d: first(d)["binding"].update(part_roles=False))),
        ("head_types zero", changed(lambda d: first(d)["binding"].update(head_types=0))),
        ("rows a float", changed(lambda d: first(d).update(rows_per_instance=1.0))),
        ("constant spelled as a variable", changed(lambda d: first(d).update(constants={"term": "$fixed"}))),
        ("extra head variable no body binds", changed(lambda d: (
            first(d)["binding"]["head"].update(extra="$free"),
            first(d)["binding"].update(head_types={"extra": "member_name"})))),
        ("unknown fact type", changed(lambda d: first(d)["binding"]["body"][0].update(fact_type="loan_missing"))),
        ("unknown role", changed(lambda d: first(d)["binding"]["body"][0]["bind"].update(lender="$x"))),
        ("unknown head type", changed(lambda d: first(d)["binding"].update(head_types={"member": "nobody"}))),
        ("head literal without type", changed(lambda d: first(d)["binding"]["head"].update(note="x"))),
        ("unsafe negation", changed(lambda d: first(d)["binding"].update(
            negate=[{"fact_type": "book_on_shelf", "bind": {"book": "$free", "shelf": "$unseen"}}]))),
    ]


@pytest.mark.parametrize("name,document", _broken(), ids=[name for name, _document in _broken()])
def test_t6_a_malformed_needs_file_exits_3(tmp_path: Path, name: str, document: Any) -> None:
    folder = tmp_path.resolve()
    result = _run("needs", "check", _write(folder, "model.orm.yaml", LENDING), _write(folder, "needs.json", document))
    assert result.returncode == 3, (name, result.stdout, result.stderr)
    assert result.stdout == "" and "needs file refused" in result.stderr


def test_t6_hostile_files_exit_3_and_a_missing_one_66(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    model = _write(folder, "model.orm.yaml", LENDING)
    alias = folder / "alias.yaml"
    alias.write_text("format: gnd-needs-v1\nbase: &a [x, x, x]\nneeds: [*a, *a]\n", encoding="utf-8")
    deep = folder / "deep.yaml"
    deep.write_text("format: gnd-needs-v1\nneeds: " + "[" * 400 + "]" * 400 + "\n", encoding="utf-8")
    large = folder / "large.json"
    large.write_text(json.dumps({"format": "gnd-needs-v1", "needs": [], "pad": "x" * needs.MAX_BYTES}), encoding="utf-8")
    binary = folder / "binary.yaml"
    binary.write_bytes(b"\xff\xfe\x00needs")
    for path in (alias, deep, large, binary):
        result = _run("needs", "check", model, path)
        assert result.returncode == 3, (path.name, result.stderr)
        assert "needs file refused" in result.stderr
    assert _run("needs", "check", model, folder / "absent.yaml").returncode == 66
    assert _run("needs", "check", folder / "absent.orm.yaml", _write(folder, "needs.json", _valid())).returncode == 66
    bad_model = folder / "bad.orm.yaml"
    bad_model.write_text("version: 5\nfact_types: 7\n", encoding="utf-8")
    assert _run("needs", "check", bad_model, folder / "needs.json").returncode == 3


def test_t6_the_size_cap_is_exact(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    assert needs.MAX_BYTES == 1_048_576  # the page's figure, stated here and not read from the module
    document = json.dumps(_valid())
    at_cap = folder / "at-cap.json"
    at_cap.write_text(document + " " * (needs.MAX_BYTES - len(document.encode())), encoding="utf-8")
    assert at_cap.stat().st_size == needs.MAX_BYTES
    assert len(needs.load_needs(at_cap)["needs"]) == len(_valid()["needs"])
    over = folder / "over.json"
    over.write_text(document + " " * (needs.MAX_BYTES - len(document.encode()) + 1), encoding="utf-8")
    with pytest.raises(needs.NeedsError, match="larger than"):
        needs.load_needs(over)


# --- Bounds (plan rule B9) ---

def test_t7_the_reader_is_bounded_in_time_at_the_size_cap(tmp_path: Path) -> None:
    atoms = [{"fact_type": f"fact_type_{index}", "bind": {f"role_{role}": f"$v{role}" for role in range(needs.MAX_ROLES)}}
             for index in range(needs.MAX_ATOMS)]
    clause = {"body": atoms, "head": {"member": "$v0"}}
    document = {"format": "gnd-needs-v1", "needs": []}
    while len(json.dumps(document)) < needs.MAX_BYTES - 200_000 and len(document["needs"]) < needs.MAX_NEEDS:
        document["needs"].append({"id": f"need-{len(document['needs'])}", "parts": PARTS, "grain": "loan",
                                  "rows_per_instance": "many", "binding": {"clauses": [clause] * 2}})
    path = _write(tmp_path.resolve(), "needs.json", document)
    assert path.stat().st_size <= needs.MAX_BYTES
    started = time.monotonic()
    parsed = needs.load_needs(path)
    assert time.monotonic() - started < 20
    assert len(parsed["needs"]) == len(document["needs"]) >= 16
    too_many = {"format": "gnd-needs-v1", "needs": [_need(f"n{index}", BY_LOAN) for index in range(needs.MAX_NEEDS + 1)]}
    with pytest.raises(needs.NeedsError):
        needs.parse_needs(too_many)


def test_t7_neighbour_generation_is_bounded(tmp_path: Path) -> None:
    from gnd.model import load_model

    shape = needs._Shape(load_model(_write(tmp_path.resolve(), "model.orm.yaml", LENDING)))
    items = []
    for index in range(needs.MAX_NEEDS):
        item = _need(f"need-{index}", BY_LOAN, grain=f"grain-{index}")
        clause = {"body": item["binding"].pop("body"), "head": item["binding"].pop("head")}
        item["binding"]["clauses"] = [clause] * 3
        items.append(item)
    parsed = needs.parse_needs({"format": "gnd-needs-v1", "needs": items})["needs"]
    calls = []

    def evaluate(rows):
        calls.append(len(rows))
        return frozenset({str(len(calls))})

    started = time.monotonic()
    report = needs.check_need(shape, parsed[0], parsed, evaluate)
    assert time.monotonic() - started < 20
    assert len(calls) == needs.MAX_SCENARIOS and max(calls) <= 2 * len(BY_LOAN)
    assert report["outcome"] == "neighbour-matched" and report["findings"]
    assert report["unchecked"] == ["more than 256 made-up populations for one need"]


def test_t7_an_unfolding_that_does_not_end_is_refused(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    roles = [{"object_type": "book", "role_name": "book"}, {"object_type": "book", "role_name": "next"}]
    model["fact_types"] += [
        {"id": "book_precedes", "reading": "{Book} precedes {Book:next}", "roles": roles},
        {"id": "book_reaches", "reading": "{Book} reaches {Book:next}", "roles": roles, "derivation": "derived",
         "storage": "computed", "derivation_rule": {"clauses": [
             {"body": [{"fact_type": "book_reaches", "bind": {"book": "$a", "next": "$b"}},
                       {"fact_type": "book_reaches", "bind": {"book": "$b", "next": "$c"}}],
              "head": {"book": "$a", "next": "$c"}},
             {"body": [{"fact_type": "book_precedes", "bind": {"book": "$a", "next": "$c"}}],
              "head": {"book": "$a", "next": "$c"}}]}}]
    parts = [{"name": "book", "kind": "entity"}, {"name": "next", "kind": "entity"}]
    item = _need("reach", [{"fact_type": "book_reaches", "bind": {"book": "$book", "next": "$next"}}],
                 head={"book": "$book", "next": "$next"}, parts=parts)
    folder = tmp_path.resolve()
    started = time.monotonic()
    result = _run("needs", "check", _write(folder, "model.orm.yaml", model),
                      _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": [item]}))
    assert time.monotonic() - started < 20
    assert result.returncode == 3 and "unfolds" in result.stderr


# --- The normative home (plan rule B7) ---

def _table_rows(page: str) -> dict[str, list[str]]:
    """Each table row of PAGE by its first cell, without the backticks around that cell."""
    from support.markdown_sections import markdown_blocks

    rows = {}
    for block in markdown_blocks(page):
        if block.kind == "table":
            for name, *cells in block.rows:
                key = name.strip("`")
                if key in rows:
                    assert key == "constants" and len(rows[key]) == 2 and len(cells) == 1
                rows[key] = cells
    return rows


def test_t9_the_reference_page_states_the_format_and_formats_cites_it() -> None:
    page = HOME.read_text(encoding="utf-8")
    rows = _table_rows(page)
    keys = {"format", "needs", "id", "question", "parts", "constants", "grain", "rows_per_instance", "binding",
            "name", "kind", "primitive", "parameter", "body", "negate", "where", "head", "part_roles", "head_types"}
    assert set(rows) == keys | {*needs.OUTCOMES, "pass", "unchecked", "0", "1", "3", "4", "66", "74"}
    assert rows["0"] == ["Every need passes"]
    assert rows["4"] == ["No need fails and at least one is `unchecked`"]
    assert rows["1"] == ["At least one need fails"]
    assert rows["name"] == ["yes", ("Unique in the need. Part names are the file's vocabulary: "
                             "one name means one thing in every need, and two names mean two things")]
    # Each limit stands in the row or sentence of the thing it limits.
    assert rows["needs"] == ["yes", f"1 to `{needs.MAX_NEEDS}` needs"]
    assert rows["parts"][1].startswith(f"1 to `{needs.MAX_PARTS}` parts")
    assert rows["body"][1].startswith(f"1 to `{needs.MAX_ATOMS}` atoms") and f"1 to `{needs.MAX_ROLES}` roles" in rows["body"][1]
    assert rows["where"] == ["no", "Comparisons, each with `operator`, `left` and `right`"]
    assert rows["rows_per_instance"][1].startswith("`1` or `many`")
    assert rows["format"] == ["yes", f"The text `{needs.FORMAT}`"]
    text = " ".join(page.split())
    assert "first clause" not in text
    for sentence in ("A pass gives evidence about storing inputs. It does not establish that the question's answer is right.",
                     "The check flags the extra combinations even when the question intends every pair.",
                     "The check tries every equally large fit within its budget.",
                     "Local variables are private to each invocation.",
                     ("Each need has separate budgets for fitting reference rows, pairing neighbours "
                      "and fitting clauses together. Each budget allows `100000` steps."),
                     f"`clauses` holding 1 to `{needs.MAX_CLAUSES}` of them",
                     f"A text is at most `{needs.MAX_TEXT}` characters",
                     f"at most `{needs.MAX_SCENARIOS}` made-up populations and one file over at most `{needs.MAX_EVALUATIONS}`",
                     f"a body unfolds to at most `{needs.MAX_UNFOLDED_ATOMS}` atoms",
                     f"`{needs.MAX_BYTES}`", f"`{needs.REPORT_FORMAT}`", "`fact_type` and `bind`"):
        assert sentence in text, sentence
    formats = (REPO / "docs/reference/formats.md").read_text(encoding="utf-8")
    assert "src/gnd/skills/gnd-orm-core/references/needs-format.md" in formats


# --- Regressions from the joint review of units U1 and U2 (checkpoint round 1) ---

def _redacting() -> dict[str, Any]:
    model = copy.deepcopy(LENDING)
    model["fact_types"][-1]["roles"][1]["redact"] = True
    return model


SHELF_PARTS = [{"name": "book", "kind": "entity", "parameter": True}, {"name": "shelf", "kind": "value", "primitive": "String"}]
SHELF_BODY = [{"fact_type": "book_on_shelf", "bind": {"book": "$book", "shelf": "$shelf"}}]
STORED = ["book_on_shelf", "loan_by_member", "loan_due_on", "loan_has_term", "loan_of_book", "member_borrowed_book",
          "member_has_due_date"]


def _shelf_population(folder: Path, **header: Any) -> Path:
    return _write(folder, "gold.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": "urn:example:lending", "source": "fixture",
                       "covers": STORED, **header},
        "facts": {"book_on_shelf": [{"book": "A Book", "shelf": "ONLY_IN_POP"}]}})


@pytest.mark.parametrize("mode", [None, "internal", "customer"])
def test_r1_a_redacted_role_is_never_printed(tmp_path: Path, monkeypatch, mode: str | None) -> None:
    folder = tmp_path.resolve()
    if mode is None:
        monkeypatch.delenv("GND_DISCLOSURE", raising=False)
    else:
        monkeypatch.setenv("GND_DISCLOSURE", mode)
    model = _write(folder, "model.orm.yaml", _redacting())
    item = _need("shelf", SHELF_BODY, head={"book": "$book", "shelf": "$shelf"}, parts=SHELF_PARTS)
    needs_path = _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": [item]})
    for extra in ([], ["--population", _shelf_population(folder)]):
        for flags in ([], ["--disclosure", "internal"]):
            result = _run(*flags, "needs", "check", model, needs_path, *extra)
            assert "ONLY_IN_POP" not in result.stdout + result.stderr, (mode, flags)
            report = json.loads(result.stdout)
            assert result.returncode == 4 and _outcomes(report) == {"shelf": "unchecked"}
            if extra:
                assert report["needs"][0]["population_rows"] == {"status": "protected"}


def _derived_deadline(*clauses: dict[str, Any]) -> dict[str, Any]:
    model = copy.deepcopy(LENDING)
    model["fact_types"].append({
        "id": "loan_deadline", "reading": "{Loan} has deadline {DueDate}", "derivation": "derived", "storage": "computed",
        "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "due_date", "role_name": "due"}],
        "derivation_rule": clauses[0] if len(clauses) == 1 else {"clauses": list(clauses)}})
    return model


DEADLINE = [{"fact_type": "loan_deadline", "bind": {"loan": "$l", "due": "$due"}}]
DEADLINE_PARTS = [{"name": "loan", "kind": "entity"}, {"name": "due", "kind": "value", "primitive": "Date"}]
STORED_DUE = {"body": [{"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$due"}}],
              "head": {"loan": "$l", "due": "$due"}}


def test_r2_a_rule_that_copies_itself_ends_in_a_refusal(tmp_path: Path) -> None:
    import subprocess
    import sys

    itself = {"body": copy.deepcopy(DEADLINE), "head": {"loan": "$l", "due": "$due"}}
    folder = tmp_path.resolve()
    model = _write(folder, "model.orm.yaml", _derived_deadline(itself, STORED_DUE))
    item = _need("deadlines", DEADLINE, head={"loan": "$l", "due": "$due"}, parts=DEADLINE_PARTS)
    needs_path = _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": [item]})
    done = subprocess.run([sys.executable, "-m", "gnd", "needs", "check", str(model), str(needs_path)],
                          capture_output=True, text=True, timeout=60, check=False)
    assert done.returncode == 3 and "unfolds" in done.stderr, done.stderr


@pytest.mark.parametrize("rule", [
    {"body": [{"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$d"}}], "head": {"loan": "$l", "due": "2026-01-01"}},
    {"body": [{"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$d"}}],
     "aggregate": {"fn": "max", "of": "$d", "over": ["$l"], "as": "$latest"}, "head": {"loan": "$l", "due": "$latest"}},
], ids=["head-literal", "aggregate-result"])
def test_r5_a_derived_value_the_instance_does_not_hold_is_not_a_crash(tmp_path: Path, rule: dict[str, Any]) -> None:
    item = _need("deadlines", DEADLINE, head={"loan": "$l", "due": "$due"}, parts=DEADLINE_PARTS)
    report, code = _lending(tmp_path, item, model=_derived_deadline(rule))
    # A head literal is a value the instance holds, so the need is checked; an aggregate result is computed.
    wanted = (4, "unchecked") if "aggregate" in rule else (0, "pass")
    assert (code, report["needs"][0]["outcome"]) == wanted, report
    assert report["needs"] == [_evidence("deadlines", wanted[1], reason=(
        "clause 1: a part is computed, not read from a stored role" if "aggregate" in rule else None))]
    assert report["counts"] == {wanted[1]: 1}


def test_r7_the_repaired_acquisition_needs_pass_in_any_part_order(tmp_path: Path) -> None:
    document = case.project_needs("repaired")
    chosen = [need for need in document["needs"] if need["id"] in ("N07-acquisition", "N08-share-or-amount")]
    assert len(chosen) == 2
    for label, order in (("given", lambda parts: parts), ("reversed", lambda parts: parts[::-1])):
        items = [{**need, "parts": order(need["parts"])} for need in chosen]
        result = _run("needs", "check", case.REPAIRED,
                      _write(tmp_path.resolve() / label, "needs.json", {"format": "gnd-needs-v1", "needs": items}))
        assert result.returncode == 0, (label, result.stdout)
        report = json.loads(result.stdout)
        assert report["counts"] == {"pass": 2}
        assert report["needs"] == [_evidence("N07-acquisition"), _evidence("N08-share-or-amount")]


@pytest.mark.parametrize("allowed,modality,wanted", [
    (["standard", "short"], "deontic", "instances-cross-joined"),
    (["standard", "short", "long"], "deontic", "instances-cross-joined"),
    (["standard", "short", "long"], "alethic", "pass"),
    (["standard"], "alethic", "pass"),
])
def test_r8_value_constrained_parts_are_distinct_and_follow_uniqueness(tmp_path: Path, allowed, modality, wanted) -> None:
    model = copy.deepcopy(LENDING)
    model["constraints"][0]["allowed"] = allowed
    (term,) = [fact for fact in model["fact_types"] if fact["id"] == "loan_has_term"]
    term["constraints"][0]["modality"] = modality
    parts = [{"name": "loan", "kind": "entity"}, {"name": "term", "kind": "value", "primitive": "String"},
             {"name": "due", "kind": "value", "primitive": "Date"}]
    body = [{"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "$t"}},
            {"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$due"}}]
    report, _code = _lending(tmp_path, _need("terms", body, head={"loan": "$l", "term": "$t", "due": "$due"}, parts=parts),
                             model=model)
    assert _outcomes(report) == {"terms": wanted}, report


def test_r9_a_population_the_model_refuses_exits_3(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    model = _write(folder, "model.orm.yaml", LENDING)
    item = _need("shelf", SHELF_BODY, head={"book": "$book", "shelf": "$shelf"}, parts=SHELF_PARTS)
    needs_path = _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": [item]})
    good = _run("needs", "check", model, needs_path, "--population", _shelf_population(folder / "good"))
    assert good.returncode == 0 and json.loads(good.stdout)["needs"][0]["population_rows"]["count"] == 1
    wrong_model = _shelf_population(folder / "id", model_id="urn:example:wrong")
    wrong_type = _write(folder / "type", "gold.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": "urn:example:lending", "source": "fixture", "covers": STORED},
        "facts": {"book_on_shelf": [{"book": "A Book", "shelf": 999}]}})
    for path in (wrong_model, wrong_type):
        result = _run("needs", "check", model, needs_path, "--population", path)
        assert result.returncode == 3 and result.stdout == "", (path, result.stdout)
    owned = _run("needs", "check", case.REPAIRED, _write(folder, "repaired.json", {"format": "gnd-needs-v1", "needs": [
        _need("scales", [{"fact_type": "scale_has_exponent", "bind": {"scale": "$scale", "exponent": "$e"}}],
              head={"scale": "$scale"}, parts=[{"name": "scale", "kind": "value", "primitive": "String"}])]}),
                 "--population", case.REPAIRED.parent / "references" / "tables.pop.json")
    assert owned.returncode == 3 and owned.stdout == "", owned.stdout


def test_r14_clauses_that_say_the_same_thing_do_not_overlap(tmp_path: Path) -> None:
    renamed = [{"fact_type": atom["fact_type"], "bind": {role: term + "2" for role, term in atom["bind"].items()}}
               for atom in BY_LOAN]
    item = {"id": "loans", "parts": copy.deepcopy(PARTS), "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": [{"body": copy.deepcopy(BY_LOAN), "head": dict(HEAD)},
                                    {"body": renamed, "head": {role: term + "2" for role, term in HEAD.items()}}]}}
    report, code = _lending(tmp_path, item)
    assert (code, report["counts"]) == (0, {"pass": 1}), report


@pytest.mark.parametrize("order", [(0, 1), (1, 0)])
def test_r15_reference_rows_are_chosen_across_the_whole_body(tmp_path: Path, order: tuple[int, int]) -> None:
    atoms = [{"fact_type": "measure_has_definition", "bind": {"measure": "$s", "definition": "$d"}},
             {"fact_type": "measure_has_alias", "bind": {"measure": "$s", "alias": "trading profit"}}]
    item = _need("aliased", [atoms[index] for index in order], head={"measure": "$s"},
                 parts=[{"name": "measure", "kind": "value", "primitive": "String"}])
    result = _run("needs", "check", case.REPAIRED,
                  _write(tmp_path.resolve(), "needs.json", {"format": "gnd-needs-v1", "needs": [item]}))
    assert result.returncode == 0, result.stdout
    report = json.loads(result.stdout)
    assert report["needs"] == [_evidence("aliased")] and report["counts"] == {"pass": 1}


def test_r17_names_the_check_makes_do_not_collide_with_the_caller_s(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    (due,) = [fact for fact in model["fact_types"] if fact["id"] == "loan_due_on"]
    due["id"] = "need_binding_0"
    body = [dict(atom, fact_type="need_binding_0" if atom["fact_type"] == "loan_due_on" else atom["fact_type"])
            for atom in copy.deepcopy(BY_LOAN)]
    report, code = _lending(tmp_path / "id", _need("loans", body), model=model)
    assert (code, report["counts"]) == (0, {"pass": 1})
    assert report["needs"] == [_evidence("loans")]
    literal_first = {"id": "dues", "parts": copy.deepcopy(DEADLINE_PARTS), "grain": "loan", "rows_per_instance": "many",
                     "binding": {"clauses": [
                         {"body": [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$m"}}],
                          "head": {"loan": "$l", "due": "2026-01-01"}},
                         {"body": [{"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$due"}}],
                          "head": {"loan": "$l", "due": "$due"}}]}}
    report, code = _lending(tmp_path / "head", literal_first)
    # Every loan with a member gets the literal date as well as its own: one row per loan is not kept.
    assert (code, report["counts"]) == (1, {"neighbour-matched": 1})
    assert report["needs"] == [_evidence("dues", "neighbour-matched",
        detail="an instance of every clause returns 2 rows where 1 are wanted")]


@pytest.mark.parametrize("order", [(0, 1), (1, 0)])
def test_r11_the_kind_of_a_part_is_read_from_every_role_that_holds_it(tmp_path: Path, order: tuple[int, int]) -> None:
    model = copy.deepcopy(LENDING)
    (shelf,) = [item for item in model["object_types"] if item["id"] == "shelf"]
    shelf.update(subtype_of=["due_date"], inherits_reference=False)
    atoms = [{"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$due"}},
             {"fact_type": "book_on_shelf", "bind": {"book": "$b", "shelf": "$due"}}]
    item = _need("due", [atoms[index] for index in order], head={"due": "$due"},
                 parts=[{"name": "due", "kind": "value", "primitive": "Date"}])
    report, _code = _lending(tmp_path, item, model=model)
    assert _outcomes(report) == {"due": "kind-mismatch"}, report


# --- Regressions from the second review round of the repaired bytes (checkpoint round 2) ---

def _cli(tmp_path: Path, model: Any, items: list[dict[str, Any]], *extra: Any):
    folder = tmp_path.resolve()
    path = model if isinstance(model, Path) else _write(folder, "model.orm.yaml", model)
    return _run("needs", "check", path, _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": items}), *extra)


@pytest.mark.parametrize("alias", ["trading profit", "no such alias"])
@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_s1_a_redacted_reference_value_is_not_compared(tmp_path: Path, alias: str, monkeypatch, mode) -> None:
    """Whether a protected value matches must not show: both literals give the same protected result."""
    model = case.load_yaml(case.REPAIRED)
    (fact,) = [item for item in model["fact_types"] if item["id"] == "measure_has_alias"]
    (role,) = [item for item in fact["roles"] if item["role_name"] == "alias"]
    role["redact"] = True
    folder = tmp_path.resolve() / "case"
    shutil.copytree(case.REPAIRED.parent, folder)
    path = folder / "model.orm.yaml"
    path.write_text(json.dumps(model, default=str), encoding="utf-8")
    item = _need("aliased", [{"fact_type": "measure_has_alias", "bind": {"measure": "$s", "alias": alias}}],
                 head={"measure": "$s"}, parts=[{"name": "measure", "kind": "value", "primitive": "String"}])
    from gnd import api

    monkeypatch.setenv("GND_DISCLOSURE", mode)

    def forbidden(*args, **kwargs):
        pytest.fail("protected probe reached construction, fitting or evaluation")

    monkeypatch.setattr(needs._Fresh, "value", forbidden)
    monkeypatch.setattr(needs, "_reference_rows_fit", forbidden)
    monkeypatch.setattr(api, "check_with_extensions", forbidden)
    result = _cli(tmp_path, path, [item])
    report = json.loads(result.stdout)
    assert result.returncode == 4 and report["counts"] == {"unchecked": 1}
    assert report["needs"] == [_evidence("aliased", "unchecked",
        reason="the binding reads a role that declares redact: its rows are not read")]


def _term_model(allowed: list[str], modality: str) -> dict[str, Any]:
    model = copy.deepcopy(LENDING)
    model["constraints"][0]["allowed"] = allowed
    (term,) = [fact for fact in model["fact_types"] if fact["id"] == "loan_has_term"]
    term["constraints"][0]["modality"] = modality
    return model


TERM_PARTS = [{"name": "loan", "kind": "entity"}, {"name": "term", "kind": "value", "primitive": "String"},
              {"name": "due", "kind": "value", "primitive": "Date"}]
TERM_BODY = [{"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "$t"}},
             {"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$due"}}]


@pytest.mark.parametrize("order", [(0, 1, 2), (2, 1, 0), (2, 0, 1), (1, 0, 2), (1, 2, 0), (0, 2, 1)])
def test_s2_value_constrained_parts_do_not_depend_on_part_order(tmp_path: Path, order: tuple[int, ...]) -> None:
    item = _need("terms", TERM_BODY, head={"loan": "$l", "term": "$t", "due": "$due"},
                 parts=[TERM_PARTS[index] for index in order])
    report, _code = _lending(tmp_path, item, model=_term_model(["standard", "short"], "deontic"))
    assert _outcomes(report) == {"terms": "instances-cross-joined"}, report


@pytest.mark.parametrize("split", [True, False])
def test_s3_an_instance_is_made_consistent_before_it_is_used(tmp_path: Path, split: bool) -> None:
    other = "$y" if split else "$x"
    body = [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$x"}},
            {"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": other}},
            {"fact_type": "member_borrowed_book", "bind": {"member": "$x", "book": "$b"}},
            {"fact_type": "member_has_due_date", "bind": {"member": other, "due": "$d"}}]
    parts = [{"name": "loan", "kind": "entity"}, {"name": "book", "kind": "entity"},
             {"name": "due", "kind": "value", "primitive": "Date"}]
    report, _code = _lending(tmp_path, _need("x", body, head={"loan": "$l", "book": "$b", "due": "$d"}, parts=parts))
    assert _outcomes(report) == {"x": "instances-cross-joined"}, report


@pytest.mark.parametrize(("modality", "wanted"), [("alethic", "pass"), ("deontic", "neighbour-matched")])
def test_s4_clauses_with_other_literals_exclude_each_other_only_under_uniqueness(tmp_path: Path, modality, wanted) -> None:
    clauses = [{"body": [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$member"}},
                         {"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": term}}],
                "head": {"loan": "$l", "tag": term}} for term in ("standard", "short")]
    item = {"id": "tagged", "parts": [{"name": "loan", "kind": "entity"}], "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": clauses, "head_types": {"tag": "term"}}}
    report, _code = _lending(tmp_path, item, model=_term_model(["standard", "short"], modality))
    assert _outcomes(report) == {"tagged": wanted}, report


@pytest.mark.parametrize("swap", [False, True])
def test_s5_a_clause_written_twice_is_one_clause_whatever_its_atom_order(tmp_path: Path, swap: bool) -> None:
    atoms = [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$m"}},
             {"fact_type": "loan_by_member", "bind": {"loan": "$other", "member": "$m"}},
             {"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": "$d"}}]
    second = [atoms[1], atoms[0], atoms[2]] if swap else atoms
    alone = _need("alone", atoms, head={"loan": "$other"}, parts=[{"name": "loan", "kind": "entity"}])
    twice = {**copy.deepcopy(alone), "id": "twice",
             "binding": {"clauses": [{"body": copy.deepcopy(atoms), "head": {"loan": "$other"}},
                                     {"body": copy.deepcopy(second), "head": {"loan": "$other"}}]}}
    for item in (alone, twice):
        report, code = _lending(tmp_path / item["id"], item)
        assert (code, report["counts"], report["needs"]) == (0, {"pass": 1}, [_evidence(item["id"])])


def test_s6_a_clause_with_an_unbound_head_variable_is_refused_with_or_without_a_population(tmp_path: Path) -> None:
    item = {"id": "half", "parts": copy.deepcopy(PARTS), "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": [{"body": copy.deepcopy(BY_LOAN), "head": dict(HEAD)},
                                    {"body": copy.deepcopy(BY_LOAN[:2]), "head": dict(HEAD)}]}}
    empty = _write(tmp_path.resolve(), "empty.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": "urn:example:lending", "source": "fixture",
                       "covers": STORED}, "facts": {}})
    for extra in ([], ["--population", empty]):
        result = _cli(tmp_path, LENDING, [item], *extra)
        assert result.returncode == 3 and result.stdout == "", (extra, result.stdout)


@pytest.mark.parametrize("order", [("borrower", "reader"), ("reader", "borrower")])
def test_s7_neighbours_do_not_depend_on_part_order(tmp_path: Path, order: tuple[str, str]) -> None:
    body = [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$member"}}]
    first = _need("x", body, head={"person": "$member"}, grain="one",
                  parts=[{"name": name, "kind": "entity"} for name in order],
                  part_roles={"borrower": "person", "reader": "person"})
    second = _need("y", body, head={"reader": "$member"}, grain="two", parts=[{"name": "reader", "kind": "entity"}])
    report, _code = _lending(tmp_path, first, second)
    assert _outcomes(report) == {"x": "pass", "y": "pass"}, report


@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_s9_a_later_need_the_model_lacks_is_refused_before_any_check(tmp_path: Path, monkeypatch, mode) -> None:
    from gnd import api

    monkeypatch.setenv("GND_DISCLOSURE", mode)
    monkeypatch.setattr(api, "check_with_extensions", lambda *a, **k: pytest.fail("early evaluation"))
    monkeypatch.setattr(api, "check", lambda *a, **k: pytest.fail("early admission check"))
    bogus = _need("later", [*BY_LOAN, {"fact_type": "bogus", "bind": {"l": "$l"}}], grain="other")
    hidden = _need("hidden", SHELF_BODY, head={"book": "$book", "shelf": "$shelf"}, parts=SHELF_PARTS)
    result = _cli(tmp_path, _redacting(), [_need("loans", BY_LOAN), hidden, bogus],
                  "--population", _shelf_population(tmp_path))
    assert result.returncode == 3 and not result.stdout
    assert "needs file refused: need later" in result.stderr and "bogus" in result.stderr


@pytest.mark.parametrize("line", ["needs: !!int ''", "needs: !!bool xx", "needs: !!omap [{a: a},{a: b}]",
                                  "needs: !!timestamp 9999-12-31T23:59:59.9999999Z", "needs: !!python/object:os.system x",
                                  "needs: !!binary '@@'", "needs: !!float 'x'", "needs: !!set {a, b}"])
def test_s10_a_yaml_tag_the_reader_cannot_build_is_a_refusal(tmp_path: Path, line: str) -> None:
    folder = tmp_path.resolve()
    path = folder / "needs.yaml"
    folder.mkdir(parents=True, exist_ok=True)
    path.write_text("format: gnd-needs-v1\n" + line + "\n", encoding="utf-8")
    result = _run("needs", "check", _write(folder, "model.orm.yaml", LENDING), path)
    assert result.returncode == 3 and "needs file refused" in result.stderr, result.stderr


@pytest.mark.parametrize(("text", "code"), [("&one 1", 0), ("0x1", 0), ("01", 0), ("1", 0), ("many", 0), ("true", 3),
                                            ("&flag true", 3), ("1.0", 3), ("2", 3)])
def test_s12_rows_per_instance_is_read_by_its_yaml_type(tmp_path: Path, text: str, code: int) -> None:
    folder = tmp_path.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    document = json.loads(json.dumps(_valid()))
    document["needs"][0]["rows_per_instance"] = "@ROWS@"
    path = folder / "needs.yaml"
    path.write_text(json.dumps(document).replace('"@ROWS@"', text), encoding="utf-8")
    result = _run("needs", "check", _write(folder, "model.orm.yaml", LENDING), path)
    assert result.returncode == code, (text, result.stdout, result.stderr)


def test_s12_an_anchored_boolean_is_not_a_constant(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    document = _valid()
    document["needs"][0]["constants"] = {"k": "@FLAG@"}
    path = folder / "needs.yaml"
    path.write_text(json.dumps(document).replace('"@FLAG@"', "&flag true"), encoding="utf-8")
    assert _run("needs", "check", _write(folder, "model.orm.yaml", LENDING), path).returncode == 3


def test_s13_a_model_authoring_key_is_an_unknown_key_of_a_needs_file(tmp_path: Path) -> None:
    result = _run("needs", "check", _write(tmp_path.resolve(), "model.orm.yaml", LENDING),
                  _write(tmp_path.resolve(), "needs.json", {**_valid(), "defaults": {"constraints": {}}}))
    assert result.returncode == 3 and "defaults" in result.stderr, result.stderr


def test_s14_a_finite_unfolding_of_exactly_the_limit_is_read(tmp_path: Path, monkeypatch) -> None:
    original = needs._instance
    sizes = []

    def observe(shape, atoms, *args, **kwargs):
        sizes.append(len(atoms))
        assert all(name == D for name, _bind in atoms)
        return original(shape, atoms, *args, **kwargs)

    monkeypatch.setattr(needs, "_instance", observe)
    model = copy.deepcopy(LENDING)
    previous = "loan_due_on"
    for level in range(8):  # two atoms over the level below, eight times: 256 stored atoms
        name = f"due_level_{level}"
        model["fact_types"].append({
            "id": name, "reading": "{Loan} has level date {DueDate}", "derivation": "derived", "storage": "computed",
            "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "due_date", "role_name": "due"}],
            "derivation_rule": {"body": [{"fact_type": previous, "bind": {"loan": "$l", "due": "$d"}}] * 2,
                                "head": {"loan": "$l", "due": "$d"}}})
        previous = name
    item = _need("deep", [{"fact_type": previous, "bind": {"loan": "$l", "due": "$d"}}], head={"loan": "$l"}, rows=1,
                 parts=[{"name": "loan", "kind": "entity", "parameter": True}])
    started = time.monotonic()
    report, code = _lending(tmp_path, item, model=model)
    assert time.monotonic() - started < 20
    assert (code, report["needs"], sizes) == (0, [_evidence("deep")], [256])
    item["binding"]["body"].append(_atom(D, loan="$l", due="$d"))
    result = _cli(tmp_path, model, [_need("first", BY_LOAN), item])
    assert result.returncode == 3 and "unfolds to more than 256" in result.stderr
    assert sizes == [256]


@pytest.mark.parametrize("literal_first", [True, False])
def test_s15_a_long_reference_join_does_not_depend_on_atom_order(tmp_path: Path, literal_first: bool) -> None:
    free = [{"fact_type": "measure_has_alias", "bind": {"measure": "$s", "alias": f"$a{index}"}} for index in range(13)]
    fixed = [{"fact_type": "measure_has_alias", "bind": {"measure": "$s", "alias": "trading profit"}}]
    item = _need("aliased", fixed + free if literal_first else free + fixed, head={"measure": "$s"}, rows=1,
                 parts=[{"name": "measure", "kind": "value", "primitive": "String", "parameter": True}])
    result = _cli(tmp_path, case.REPAIRED, [item])
    assert result.returncode == 0 and _outcomes(json.loads(result.stdout)) == {"aliased": "pass"}, result.stdout


@pytest.mark.parametrize("variable", ["$due", "$m"])
def test_s16_a_head_role_is_typed_clause_by_clause(tmp_path: Path, variable: str) -> None:
    item = {"id": "dues", "parts": copy.deepcopy(DEADLINE_PARTS), "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": [
                {"body": [{"fact_type": "loan_by_member", "bind": {"loan": "$l", "member": "$m"}}],
                 "head": {"loan": "$l", "due": "2026-01-01"}},
                {"body": [{"fact_type": "loan_due_on", "bind": {"loan": "$l", "due": variable}}],
                 "head": {"loan": "$l", "due": variable}}]}}
    report, code = _lending(tmp_path, item)
    assert (code, report["counts"]) == (1, {"neighbour-matched": 1})
    assert report["needs"] == [_evidence("dues", "neighbour-matched",
        detail="an instance of every clause returns 2 rows where 1 are wanted")]


def test_s19_a_missing_population_exits_66(tmp_path: Path) -> None:
    result = _cli(tmp_path, LENDING, [_need("loans", BY_LOAN)], "--population", tmp_path.resolve() / "absent.pop.json")
    assert result.returncode == 66 and result.stdout == "", result.stderr


def test_s8_the_population_is_read_once(tmp_path: Path, monkeypatch) -> None:
    """The rows come from the bytes that were admitted: a second read could differ from the first."""
    from gnd import safefs

    folder = tmp_path.resolve()
    model = _write(folder, "model.orm.yaml", LENDING)
    file = _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": [_need("loans", BY_LOAN)]})
    population = _write(folder, "gold.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": "urn:example:lending", "source": "fixture",
                       "covers": STORED},
        "facts": {B: [{"loan": "1", "member": "Pat"}], O: [{"loan": "1", "book": "North"}],
                  D: [{"loan": "1", "due": "2027-01-01"}]}})
    opened = []
    original = safefs.open_regular

    def counted(path, *args, **kwargs):
        opened.append(Path(path).name)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(safefs, "open_regular", counted)
    read = safefs.read_bytes_bounded

    def replace_after_read(path, **kwargs):
        data = read(path, **kwargs)
        if Path(path) == population:
            population.write_bytes(b"invalid")
        return data

    monkeypatch.setattr(safefs, "read_bytes_bounded", replace_after_read)
    report, code = needs.check(model, file, population=population)
    assert code == 0 and opened.count("gold.pop.json") == 1 and population.read_bytes() == b"invalid"
    assert report["needs"] == [{**_evidence("loans"), "population_rows": {
        "status": "complete", "count": 1, "rows": [{"member": "Pat", "book": "North", "due": "2027-01-01"}]}}]


def test_s17_a_binding_constant_and_the_same_literal_give_one_result(tmp_path: Path) -> None:
    for label in ("constant", "literal"):
        short, standard = _terms(fixed=True)
        standard["binding"].pop("constants")
        standard["constants"] = {"term": "standard"}
        if label == "literal":
            short["binding"].pop("constants")
            for atom in short["binding"]["body"]:
                if atom["fact_type"] == "loan_has_term":
                    atom["bind"]["term"] = "short"
        report, code = _lending(tmp_path / label, short, standard)
        assert (code, report["counts"]) == (1, {"pass": 1, "neighbour-matched": 1})
        assert report["needs"] == [_evidence("short-loans"), _evidence("standard-loans", "neighbour-matched",
            detail="an instance of short-loans changes the rows from 1 to 2")]


# --- Regressions from the third review round (entry to unit U3) ---

B = "loan_by_member"
T = "loan_has_term"
D = "loan_due_on"
O = "loan_of_book"


def _atom(fact_type: str, **bind: Any) -> dict[str, Any]:
    return {"fact_type": fact_type, "bind": bind}


def _part(name: str, kind: str = "entity", **more: Any) -> dict[str, Any]:
    return {"name": name, "kind": kind, **({"primitive": "String"} if kind == "value" and "primitive" not in more else {}), **more}


@pytest.mark.parametrize("alias", ["trading profit", "no such alias"])
@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_e1_a_protected_need_does_not_show_through_a_public_neighbour(tmp_path: Path, monkeypatch, alias: str,
                                                                        mode: str) -> None:
    """A need that reads a redact role is no neighbour: whether its literal matches a row must not show anywhere."""
    monkeypatch.setenv("GND_DISCLOSURE", mode)
    model = case.load_yaml(case.REPAIRED)
    (fact,) = [item for item in model["fact_types"] if item["id"] == "measure_has_alias"]
    (role,) = [item for item in fact["roles"] if item["role_name"] == "alias"]
    role["redact"] = True
    folder = tmp_path.resolve() / "case"
    shutil.copytree(case.REPAIRED.parent, folder)
    path = folder / "model.orm.yaml"
    path.write_text(json.dumps(model, default=str), encoding="utf-8")
    parts = [_part("measure", "value")]
    public = _need("public", [_atom("observation_has_measure", observation="$o", measure="$s")], head={"measure": "$s"},
                   parts=parts, grain="observation")
    hidden = _need("hidden", [_atom("observation_has_measure", observation="$o", measure="$s"),
                              _atom("measure_has_alias", measure="$s", alias=alias)], head={"measure": "$s"},
                   parts=parts, grain="aliased observation")
    built: list[str] = []
    fitted: list[str] = []
    fresh, fit = needs._Fresh.value, needs._reference_rows_fit
    monkeypatch.setattr(needs._Fresh, "value", lambda self, shape, object_type, *rest: (
        built.append(object_type), fresh(self, shape, object_type, *rest))[1])
    monkeypatch.setattr(needs, "_reference_rows_fit", lambda shape, atoms, *rest: (
        fitted.extend(name for name, _bind in atoms), fit(shape, atoms, *rest))[1])
    for extra in ((), ("--population", folder.parent / "repaired.pop.json")):
        if extra:
            held = case.load_json(case.POPULATIONS / "repaired.pop.json")
            held["population"]["model"] = "case/model.orm.yaml"
            _write(folder.parent, "repaired.pop.json", held)
        report, code = needs.check(path, _write(tmp_path.resolve(), "needs.json",
                                                {"format": "gnd-needs-v1", "needs": [public, hidden]}),
                                   **({"population": extra[1]} if extra else {}))
        assert (code, _outcomes(report)) == (4, {"public": "pass", "hidden": "unchecked"}), report
    assert "measure_has_alias" not in fitted and "alias" not in built


def test_e2_a_value_of_another_type_does_not_use_up_an_allowed_value(tmp_path: Path) -> None:
    """An unrelated book title that reads like a term must not hide the cross-join of two terms."""
    for title in ("short", "novel"):
        item = _need("terms", [_atom(T, loan="$l", term="$t"), _atom(D, loan="$l", due="$d"), _atom(O, loan="$l", book=title)],
                     head={"loan": "$l", "term": "$t", "due": "$d"}, parts=TERM_PARTS)
        report, code = _lending(tmp_path / title, item, model=_term_model(["standard", "short"], "deontic"))
        assert (code, _outcomes(report)) == (1, {"terms": "instances-cross-joined"}), (title, report)


def test_e5_a_neighbour_the_models_uniqueness_rules_out_is_not_judged(tmp_path: Path) -> None:
    """A loan has one term (alethic): an instance of the neighbour with another term for the same loan cannot exist."""
    for literal in ("short", "standard"):
        x = _need("x", [_atom(T, loan="$l", term="$t")], head={"loan": "$l", "term": "$t"},
                  parts=[_part("loan"), _part("term", "value")], grain="loan")
        y = _need("y", [_atom(T, loan="$l", term=literal)], head={"loan": "$l"}, parts=[_part("loan")], grain="short loan")
        report, code = _lending(tmp_path / literal, x, y)
        assert (code, _outcomes(report)) == (0, {"x": "pass", "y": "pass"}), (literal, report)


@pytest.mark.parametrize("extra", [{"where": [{"operator": "<", "left": 1, "right": 1}]},
                                    {"negate": [{"fact_type": B, "bind": {"loan": "$l", "member": "$m"}}]}])
def test_e8_a_clause_that_returns_nothing_is_not_hidden_by_another(tmp_path: Path, extra: dict[str, Any]) -> None:
    clause = {"body": [_atom(B, loan="$l", member="$m")], "head": {"loan": "$l"}}
    item = {"id": "loans", "parts": [_part("loan")], "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": [clause, {**copy.deepcopy(clause), **extra}]}}
    report, code = _lending(tmp_path, item)
    assert (code, _outcomes(report)) == (4, {"loans": "unchecked"}), report
    assert any(reason.startswith("clause 2: no row from a true instance") for reason in report["needs"][0]["unchecked"])


def test_e9_a_computed_part_stays_computed_when_another_atom_holds_its_variable(tmp_path: Path) -> None:
    rule = {"body": [{"fact_type": D, "bind": {"loan": "$l", "due": "$d"}}],
            "aggregate": {"fn": "max", "of": "$d", "over": ["$l"], "as": "$latest"}, "head": {"loan": "$l", "due": "$latest"}}
    body = [*copy.deepcopy(DEADLINE), _atom(D, loan="$l", due="$due")]
    parts = [{"name": "loan", "kind": "entity", "parameter": True}, {"name": "due", "kind": "value", "primitive": "Date"}]
    item = _need("deadlines", body, head={"loan": "$l", "due": "$due"}, parts=parts, rows=1)
    report, code = _lending(tmp_path, item, model=_derived_deadline(rule))
    assert (code, _outcomes(report)) == (4, {"deadlines": "unchecked"}), report
    assert report["needs"][0]["unchecked"] == ["clause 1: a part is computed, not read from a stored role"]


@pytest.mark.parametrize("text", ["format: gnd-needs-v1\nneeds: !!omap x\n", "format: gnd-needs-v1\nneeds: !!set x\n",
                                  "format: gnd-needs-v1\nneeds: !!python/name:os.system x\n", "!!binary x\n"])
def test_e10_a_yaml_tag_this_reader_does_not_take_is_refused(tmp_path: Path, text: str) -> None:
    folder = tmp_path.resolve()
    path = folder / "needs.yaml"
    path.write_text(text, encoding="utf-8")
    result = _run("needs", "check", _write(folder, "model.orm.yaml", LENDING), path)
    assert result.returncode == 3 and "Traceback" not in result.stderr, result.stderr


@pytest.mark.parametrize("data", [b"!!int ''\n", b"!!bool xx\n", b"\xff", b"- 1\n", b"x" * (10 * 1024 * 1024 + 1)],
                         ids=["int-tag", "bool-tag", "not-utf8", "a-list", "over-the-cap"])
def test_e11_a_population_the_reader_refuses_exits_3(tmp_path: Path, data: bytes) -> None:
    folder = tmp_path.resolve()
    population = folder / "p.yaml"
    population.write_bytes(data)
    result = _cli(tmp_path, LENDING, [_need("loans", BY_LOAN)], "--population", population)
    assert result.returncode == 3 and "Traceback" not in result.stderr, result.stderr


def test_e11_a_missing_population_is_still_a_missing_file(tmp_path: Path) -> None:
    result = _cli(tmp_path, LENDING, [_need("loans", BY_LOAN)], "--population", tmp_path.resolve() / "absent.json")
    assert result.returncode == 66, result.stderr


def test_e12_a_scalar_no_report_can_carry_is_refused(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    model = _write(folder, "model.orm.yaml", LENDING)
    huge = folder / "huge.yaml"
    item = _need("loans", [_atom(B, loan="$l", member="MEMBER")], head={"loan": "$l"}, parts=[_part("loan")])
    huge.write_text(json.dumps({"format": "gnd-needs-v1", "needs": [item]}).replace('"MEMBER"', "0x" + "a" * 3700),
                    encoding="utf-8")
    lone = folder / "lone.json"
    item["id"] = "SURROGATE"
    lone.write_text(json.dumps({"format": "gnd-needs-v1", "needs": [item]}).replace("SURROGATE", "\\ud800"), encoding="utf-8")
    for path in (huge, lone):
        result = _run("needs", "check", model, path)
        assert result.returncode == 3 and "Traceback" not in result.stderr, (path.name, result.stderr[-400:])


def test_e13_reference_fitting_does_not_depend_on_variable_spelling(tmp_path: Path) -> None:
    def body(shared: str) -> list[dict[str, Any]]:
        return [_atom("measure_has_alias", measure="$p", alias=shared), _atom("measure_has_alias", measure="$q", alias=shared),
                _atom("measure_has_alias", measure="$q", alias="trading profit"),
                *[_atom("measure_has_alias", measure="$p", alias=f"$b{index}") for index in range(13)]]

    outcomes = []
    for shared in ("$a", "$z"):
        item = _need("aliases", body(shared), head={"measure": "$p"},
                     parts=[{"name": "measure", "kind": "value", "primitive": "String", "parameter": True}], rows=1)
        report, code = needs.check(case.REPAIRED, _write(tmp_path.resolve() / shared[1:], "needs.json",
                                                         {"format": "gnd-needs-v1", "needs": [item]}))
        outcomes.append((code, _outcomes(report)))
    assert outcomes == [(0, {"aliases": "pass"})] * 2, outcomes


def _typed_model() -> dict[str, Any]:
    model = copy.deepcopy(LENDING)
    model["object_types"] += [{"id": "first", "kind": "value", "primitive": "String"},
                              {"id": "second", "kind": "value", "primitive": "String"},
                              {"id": "both", "kind": "value", "primitive": "String", "subtype_of": ["first", "second"], "inherits_reference": True}]
    model["fact_types"] += [{"id": f"loan_{name}", "reading": "{Loan} has " + "{" + name + "}",
                             "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": name, "role_name": "tag"}]}
                            for name in ("first", "second", "both")]
    return model


def test_e15_head_type_inference_does_not_depend_on_clause_order(tmp_path: Path) -> None:
    import itertools

    clauses = {name: {"body": [_atom(f"loan_{name}", loan="$l", tag="$v")], "head": {"loan": "$l", "tag": "$v"}}
               for name in ("first", "second", "both")}
    seen = set()
    for position, order in enumerate(itertools.permutations(clauses)):
        item = {"id": "tags", "parts": [_part("loan"), _part("tag", "value")], "grain": "loan", "rows_per_instance": "many",
                "binding": {"clauses": [copy.deepcopy(clauses[name]) for name in order]}}
        result = _cli(tmp_path / str(position), _typed_model(), [item])
        assert "invalid model" not in result.stderr, result.stderr
        seen.add((result.returncode, result.stderr.strip() if result.returncode == 3 else ""))
    # No one of the three types is what the other two are: the binding is refused, the same in every order.
    assert len(seen) == 1 and {code for code, _reason in seen} == {3}, seen


def test_e3_clauses_fit_together_the_same_way_in_either_order(tmp_path: Path) -> None:
    """The second clause is contained in the first: adding it cannot enlarge the answer, in any order."""
    shared = [_atom(B, loan="$l", member="$m"), _atom(O, loan="$l", book="$b")]
    wide = {"body": [*shared, _atom("member_borrowed_book", member="$x", book="$b")], "head": {"member": "$x"}}
    narrow = {"body": [*shared, _atom("member_borrowed_book", member="$m", book="$b")], "head": {"member": "$m"}}
    for position, clauses in enumerate(([wide, narrow], [narrow, wide])):
        item = {"id": "borrowers", "parts": [_part("member")], "grain": "member", "rows_per_instance": "many",
                "binding": {"clauses": copy.deepcopy(clauses)}}
        report, code = _lending(tmp_path / str(position), item)
        assert (code, _outcomes(report)) == (0, {"borrowers": "pass"}), (position, report)


def test_e4_clauses_with_other_literals_keep_their_common_subject(tmp_path: Path) -> None:
    """One loan cannot have both terms (alethic): the two clauses never hold of one loan, with no helping atom."""
    clauses = [{"body": [_atom(T, loan="$l", term=term)], "head": {"loan": "$l", "tag": term}}
               for term in ("standard", "short")]
    item = {"id": "tagged", "parts": [{"name": "loan", "kind": "entity", "parameter": True}], "grain": "loan",
            "rows_per_instance": 1, "binding": {"clauses": clauses, "head_types": {"tag": "term"}}}
    report, code = _lending(tmp_path, item)
    assert (code, _outcomes(report)) == (0, {"tagged": "pass"}), report


def _review(tmp_path: Path, *items: dict[str, Any], model: dict[str, Any] | None = None) -> tuple[dict[str, Any], int]:
    folder = tmp_path.resolve()
    return needs.review(_write(folder, "model.orm.yaml", model or LENDING),
                        _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": list(items)}))


def _with_term(identifier: str, term: Any, *, where: str = "need", negate: bool = False) -> dict[str, Any]:
    atom = {"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": term if where == "inline" else "$kind"}}
    item = _need(identifier, BY_LOAN if negate else [*BY_LOAN, atom])
    if negate:
        item["binding"]["negate"] = [atom]
    if where == "need":
        item["constants"] = {"kind": term}
    elif where == "binding":
        item["binding"]["constants"] = {"kind": term}
    return item


@pytest.mark.parametrize("where", ["need", "binding", "inline"])
@pytest.mark.parametrize("negate", [False, True])
def test_q2_the_review_reads_a_fixed_value_with_the_role_its_binding_gives_it(tmp_path: Path, where: str, negate: bool) -> None:
    """The constant is named ``kind``: the tie to the closed list of ``term`` is the role, not the name."""
    report, code = _review(tmp_path, _with_term("listed", "short", where=where, negate=negate),
                           _with_term("unlisted", "overnight", where=where, negate=negate))
    assert code == 1 and report["format"] == "gnd-needs-review-v1" and report["constants_checked"] == 2
    assert report["outside_closed_list"] == [{
        "need": "unlisted", "constant": None if where == "inline" else "kind", "value": "overnight",
        "object_type": "term", "fact_type": "loan_has_term", "role": "term"}]


def test_q2_the_review_passes_listed_values_and_ignores_roles_without_a_list(tmp_path: Path) -> None:
    item = _with_term("listed", "standard")
    item["binding"]["body"][2]["bind"]["due"] = "2026-03-01"  # due_date has no closed list
    report, code = _review(tmp_path, item, _need("no-constant", BY_LOAN))
    assert (code, report["outside_closed_list"], report["constants_checked"], report["needs"]) == (0, [], 1, 2)


def test_q2_the_review_tells_a_value_of_another_type_from_a_listed_one(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    model["constraints"][0]["allowed"] = ["1", "2"]
    report, code = _review(tmp_path, _with_term("text", "1"), _with_term("number", 1), model=model)
    assert code == 1 and [item["need"] for item in report["outside_closed_list"]] == ["number"]


def test_q2_the_review_refuses_a_needs_file_it_cannot_read(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    model = _write(folder, "model.orm.yaml", LENDING)
    code, report, message = needs.run(model, _write(folder, "needs.json", {"format": "other", "needs": []}), action="review")
    assert (code, report) == (3, None) and "needs file refused" in message
    assert needs.run(model, folder / "absent.json", action="review")[0] == 66


# --- The review after its first independent review: which lists govern a role, and when two values are equal ---

def _listed(allowed: list[Any], **more: Any) -> dict[str, Any]:
    return {"type": "value", "allowed": allowed, "modality": "alethic", "source": "explicit", "provenance": QUOTE,
            "status": "confirmed", **more}


def _fixed(identifier: str, fact_type: str, role: str, value: Any, subject: str = "loan") -> dict[str, Any]:
    """A need over the loans that also fixes VALUE in ROLE of FACT_TYPE."""
    return _need(identifier, [*BY_LOAN, {"fact_type": fact_type, "bind": {subject: f"${subject[0]}", role: value}}])


def test_q2_a_list_written_inside_a_fact_type_governs_its_type_all_the_same(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    (rule,) = model.pop("constraints")
    model["fact_types"][3]["constraints"].append(rule)
    report, code = _review(tmp_path, _with_term("unlisted", "overnight"), _with_term("listed", "short"), model=model)
    assert code == 1 and report["constants_checked"] == 2
    assert [item["need"] for item in report["outside_closed_list"]] == ["unlisted"]


def test_q2_a_list_on_a_supertype_or_on_the_identifying_value_type_governs_the_role(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    model["object_types"].append({"id": "patron", "kind": "entity", "subtype_of": ["member"], "inherits_reference": True})
    model["fact_types"].append({"id": "patron_sponsors_book", "reading": "{Patron} sponsors {Book}", "roles": [
        {"object_type": "patron", "role_name": "patron"}, {"object_type": "book", "role_name": "book"}]})
    model["constraints"] = [_listed(["ann", "bo"], object_type="member_name")]
    by_reference = _need("member", [{**BY_LOAN[0], "bind": {"loan": "$l", "member": "zed"}}, *BY_LOAN])
    by_supertype = _need("patron", [*BY_LOAN, {"fact_type": "patron_sponsors_book", "bind": {"patron": "zed", "book": "$book"}}])
    listed = _need("ann", [*BY_LOAN, {"fact_type": "patron_sponsors_book", "bind": {"patron": "ann", "book": "$book"}}])
    report, code = _review(tmp_path, by_reference, by_supertype, listed, model=model)
    assert code == 1 and report["constants_checked"] == 3
    assert [(item["need"], item["object_type"], item["role"]) for item in report["outside_closed_list"]] == [
        ("member", "member", "member"), ("patron", "patron", "patron")]


@pytest.mark.parametrize("reverse", [False, True])
def test_q2_every_list_of_a_type_holds_at_once_whatever_their_order(tmp_path: Path, reverse: bool) -> None:
    model = copy.deepcopy(LENDING)
    lists = [_listed(["standard", "short"], object_type="term"), _listed(["overnight", "short"], object_type="term")]
    model["constraints"] = lists[::-1] if reverse else lists
    report, code = _review(tmp_path, _with_term("in-one", "overnight"), _with_term("in-both", "short"), model=model)
    assert code == 1 and [item["need"] for item in report["outside_closed_list"]] == ["in-one"]


def test_q2_a_list_narrowed_to_one_role_governs_that_role_only(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    model["fact_types"].append({"id": "book_has_term", "reading": "{Book} has {Term}", "roles": [
        {"object_type": "book", "role_name": "book"}, {"object_type": "term", "role_name": "term"}]})
    model["constraints"] = [_listed(["standard"], object_type="term", role_ref={"fact_type": "book_has_term", "role": "term"})]
    elsewhere, _ = _review(tmp_path / "a", _with_term("loan", "overnight"), model=model)
    assert (elsewhere["constants_checked"], elsewhere["outside_closed_list"]) == (0, [])
    there, code = _review(tmp_path / "b", _need("book", [*BY_LOAN, {"fact_type": "book_has_term",
                                                                    "bind": {"book": "$book", "term": "overnight"}}]), model=model)
    assert code == 1 and [(item["fact_type"], item["role"]) for item in there["outside_closed_list"]] == [("book_has_term", "term")]


def test_q2_a_number_is_one_value_however_the_model_writes_it(tmp_path: Path) -> None:
    model = copy.deepcopy(LENDING)
    next(item for item in model["object_types"] if item["id"] == "term")["primitive"] = "Integer"
    model["constraints"] = [_listed([10, 18], object_type="term")]
    folder = tmp_path.resolve()
    folder.mkdir(exist_ok=True)
    text = json.dumps(model)
    assert text.count("[10, 18]") == 1
    path = folder / "model.orm.yaml"
    path.write_text(text.replace("[10, 18]", "[10, 0x12]"), encoding="utf-8")
    items = [_with_term("hex", 18), _with_term("other", 11)]
    report, code = needs.review(path, _write(folder, "needs.json", {"format": "gnd-needs-v1", "needs": items}))
    assert code == 1 and [item["need"] for item in report["outside_closed_list"]] == ["other"]


def test_q2_a_value_fixed_twice_in_a_need_is_counted_once_for_its_type(tmp_path: Path) -> None:
    item = _with_term("twice", "overnight")
    item["binding"]["body"].append({"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "overnight"}})
    report, code = _review(tmp_path, item)
    assert code == 1 and report["constants_checked"] == 1 and len(report["outside_closed_list"]) == 1


def test_q2_the_review_reads_no_reference_population(tmp_path: Path) -> None:
    """The model pins a catalogue file; the review reads the lists and never opens it."""
    folder = tmp_path.resolve()
    example = REPO / "src/gnd/skills/gnd-question-spec/examples"
    shutil.copyfile(example / "vocabulary.orm.yaml", folder / "vocabulary.orm.yaml")
    shutil.copyfile(example / "questions.needs.yaml", folder / "questions.needs.yaml")
    assert not (folder / "references").exists()
    with_file, _ = needs.review(example / "vocabulary.orm.yaml", example / "questions.needs.yaml")
    without, _ = needs.review(folder / "vocabulary.orm.yaml", folder / "questions.needs.yaml")
    assert without == with_file and without["constants_checked"] > 0


def test_q2_a_root_with_includes_binds_whatever_its_files_and_rules_are_called(tmp_path: Path) -> None:
    """The included file has the name the check gives its own probe, and a rule with the id the probe would take."""
    import hashlib

    said = {"source": "explicit", "status": "confirmed", "modality": "alethic", "provenance": {"user_quote": "made up"}}
    included = {
        "version": 4, "model_id": "urn:example:q2-included", "source": {"kind": "text-conversation", "mode": "one-shot"},
        "object_types": [
            {"id": "crate", "name": "Crate", "kind": "entity", "reference": {"mode": "popular", "value_type": "crate_tag"}},
            {"id": "crate_tag", "name": "CrateTag", "kind": "value", "primitive": "String"},
            {"id": "grade", "name": "Grade", "kind": "value", "primitive": "String"}],
        "fact_types": [{"id": "crate_has_grade", "reading": "{Crate} has {Grade}",
                        "roles": [{"object_type": "crate", "role_name": "crate"}, {"object_type": "grade", "role_name": "grade"}],
                        "constraints": [{"id": "need_binding_0", "type": "uniqueness", "roles": ["crate"], **said}]}]}
    part = tmp_path / "needs-check.orm.yaml"
    part.write_text(json.dumps(included), encoding="utf-8")
    root = tmp_path / "model.orm.yaml"
    root.write_text(json.dumps({
        "version": 5, "model_id": "urn:example:q2-root", "source": {"kind": "text-conversation", "mode": "one-shot"},
        "includes": [{"id": "part", "path": part.name, "sha256": hashlib.sha256(part.read_bytes()).hexdigest()}],
        "object_types": [], "fact_types": []}), encoding="utf-8")
    wanted = tmp_path / "needs.json"
    wanted.write_text(json.dumps({"format": "gnd-needs-v1", "needs": [{
        "id": "grade-of-crate", "question": "What grade does the crate have?",
        "parts": [{"name": "crate", "kind": "entity", "parameter": True}, {"name": "grade", "kind": "value", "primitive": "String"}],
        "grain": "crate", "rows_per_instance": 1,
        "binding": {"body": [{"fact_type": "crate_has_grade", "bind": {"crate": "$crate", "grade": "$grade"}}],
                    "head": {"crate": "$crate", "grade": "$grade"}}}]}), encoding="utf-8")
    before = part.read_bytes(), root.read_bytes()
    report, _code = needs.check(root, wanted)
    assert _code == 0 and report["counts"] == {"pass": 1}, report
    assert (part.read_bytes(), root.read_bytes()) == before and sorted(path.name for path in tmp_path.iterdir()) == [
        "model.orm.yaml", "needs-check.orm.yaml", "needs.json"]


# Questions feedback, phase 2. Exact evidence includes empty lists on clean outcomes.
def _evidence(identifier, outcome="pass", *, detail=None, reason=None):
    return {"id": identifier, "outcome": outcome, "also": [],
            "findings": [{"outcome": outcome, "detail": detail}] if detail else [],
            "unchecked": [reason] if reason else []}


def _shared_dates():
    parts = copy.deepcopy(DEADLINE_PARTS)
    parts[1]["parameter"] = True
    by = _atom(B, loan="$l", member="$m")
    clauses = [{"body": [by, _atom(D, loan="$l", due=day)], "head": {"loan": "$l", "due": day}}
               for day in ("2027-01-01", "2027-02-01")]
    clauses.append({"body": [by, _atom("member_has_due_date", member="$m", due="$d")],
                    "head": {"loan": "$l", "due": "$d"}})
    return {"id": "dates", "parts": parts, "grain": "loan", "rows_per_instance": "many",
            "binding": {"clauses": clauses, "head_types": {"due": "due_date"}}}


@pytest.mark.parametrize("order", list(itertools.permutations(range(3))))
def test_shared_head_literals(tmp_path, order):
    item = _shared_dates()
    item["binding"]["clauses"] = [item["binding"]["clauses"][i] for i in order]
    report, code = _lending(tmp_path, item)
    assert (code, report["needs"]) == (1, [_evidence("dates", "neighbour-matched",
        detail="an instance of every clause returns 3 rows where 1 are wanted")])


def test_shared_head_variables_stay_equal_despite_conflicting_literals(tmp_path):
    model = copy.deepcopy(LENDING)
    due = next(f for f in model["fact_types"] if f["id"] == D)
    model["fact_types"].append({**due, "id": "loan_extended_to", "reading": "{Loan} extended to {DueDate}"})
    item = _shared_dates()
    item["binding"]["clauses"].append({"body": [_atom("loan_extended_to", loan="$x", due="$when")],
                                       "head": {"loan": "$x", "due": "$when"}})
    # Two distinct constants and one shared variable, even across different facts.
    report, code = _lending(tmp_path, item, model=model)
    assert (code, report["needs"]) == (1, [_evidence("dates", "neighbour-matched",
        detail="an instance of every clause returns 3 rows where 1 are wanted")])
    due["constraints"] = next(f for f in model["fact_types"] if f["id"] == B)["constraints"]
    report, code = _lending(tmp_path, item, model=model)
    assert (code, report["needs"]) == (0, [_evidence("dates")])


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("loan", ["$a", "$renamed"])
def test_competing_neighbours(tmp_path, reverse, loan):
    # Pairing with the first loan shares the subject. Only the differently named
    # second loan can add a new deadline to the answer.
    mine = _need("dated", [_atom(B, loan="$l", member="$m"), _atom(D, loan="$l", due="$d")],
                 head={"loan": "$l"}, parts=[_part("loan")])
    pair = [_atom(B, loan=loan, member="$person"), _atom(B, loan="$b", member="$person")]
    other = _need("pair", list(reversed(pair)) if reverse else pair, grain="pair",
                  head={"second": "$b"}, parts=[_part("second")])
    report, code = _lending(tmp_path, mine, other)
    assert code == 1
    assert report["needs"][0] == _evidence("dated", "neighbour-matched",
                                          detail="an instance of pair changes the rows from 1 to 2")


@pytest.mark.parametrize("reverse", [False, True])
def test_competing_clauses(tmp_path, reverse):
    # Two equally large fits identify the holiday with either date. Only the
    # second gives two distinct answers, one backed by each clause.
    model = copy.deepcopy(LENDING)
    model["fact_types"].append({"id": "holiday", "reading": "{DueDate} is a holiday",
                                "roles": [{"object_type": "due_date", "role_name": "day"}]})
    pair = [_atom(D, loan="$l", due="$first"), _atom(D, loan="$l", due="$second")]
    if reverse:
        pair.reverse()
    item = _need("dates", [], parts=[DEADLINE_PARTS[1]])
    item["binding"] = {"clauses": [
        {"body": [*pair, _atom("member_has_due_date", member="$m", due="$first")], "head": {"due": "$first"}},
        {"body": [_atom(D, loan="$x", due="$other"), _atom("holiday", day="$other")], "head": {"due": "$other"}}]}
    report, code = _lending(tmp_path, item, model=model)
    assert (code, report["needs"]) == (1, [_evidence("dates", "neighbour-matched",
        detail="an instance of every clause returns 2 rows where 1 are wanted")])


@pytest.mark.parametrize("fixed", [False, True])
def test_equal_literals_do_not_link_unrelated_positions(tmp_path, fixed):
    # The question fixes the copy. It must not also change the unrelated book
    # of the neighbour's borrowing record just because both read "East".
    mine = _need("loans", [_atom(B, loan="$l", member="$m"), _atom(O, loan="$l", book="$copy"),
                           _atom("member_borrowed_book", member="$m", book="West")],
                 head={"member": "$m"}, parts=[_part("member")])
    mine["constants"] = {"copy": "West"}
    other = _need("copies", [_atom(O, loan="$x", book="$title" if fixed else "East"),
                             _atom("member_borrowed_book", member="$who", book="East"),
                             _atom(B, loan="$x", member="$who")],
                  head={"borrower": "$who"}, parts=[_part("borrower")], grain="copy",
                  constants={"title": "East"} if fixed else {})
    report, code = _lending(tmp_path, mine, other)
    assert (code, report["needs"]) == (0, [_evidence("loans"), _evidence("copies")])


def _same_loan():
    model = copy.deepcopy(LENDING)
    body = [_atom(B, loan="$source", member="$private")]
    for name, head in (("same_loan", {"loan": "$source", "again": "$source"}),
                       ("nested", {"loan": "$outer", "again": "$inner"})):
        model["fact_types"].append({
            "id": name, "reading": "{Loan:loan} repeats {Loan:again}", "derivation": "derived", "storage": "computed",
            "roles": [{"object_type": "loan", "role_name": role} for role in head],
            "derivation_rule": {"body": body, "head": head}})
        body = [_atom(name, loan="$outer", again="$inner")]
    return model


@pytest.mark.parametrize("fact", ["same_loan", "nested"])
def test_repeated_head(tmp_path, fact):
    item = _need("repeat", [_atom(fact, loan="$a", again="$b"), _atom(D, loan="$b", due="$d")],
                 head={"loan": "$a", "again": "$b"}, parts=[_part("loan"), _part("again")])
    report, code = _lending(tmp_path, item, model=_same_loan())
    assert (code, report["needs"]) == (0, [_evidence("repeat")])


@pytest.mark.parametrize("fact", ["same_loan", "nested"])
def test_repeated_head_conflict(tmp_path, fact):
    item = _need("conflict", [_atom(fact, loan="one", again="$b"), _atom(fact, loan="two", again="$b")],
                 head={"loan": "$b"}, parts=[_part("loan")])
    report, code = _lending(tmp_path, item, model=_same_loan())
    assert (code, report["needs"]) == (4, [_evidence("conflict", "unchecked",
        reason="clause 1: conflicting assignments to a derived head")])


@pytest.mark.parametrize("caller", ["$u1_private", "$u1", "$outside"])
def test_private_variables_do_not_capture(tmp_path, caller):
    # A local Member cannot supply a Date. Both must get their own typed value.
    item = _need("private", [_atom("same_loan", loan="$a", again="$a"), _atom(D, loan="$a", due=caller)],
                 head={"loan": "$a", "due": caller}, parts=DEADLINE_PARTS)
    report, code = _lending(tmp_path, item, model=_same_loan())
    assert (code, report["needs"]) == (0, [_evidence("private")])


def test_function_head(tmp_path):
    model = _derived_deadline({"body": [_atom(D, loan="$l", due="$d")],
                               "head": {"loan": "$l", "due": {"fn": "abs", "args": ["$d"]}}})
    next(t for t in model["object_types"] if t["id"] == "due_date")["primitive"] = "Integer"
    item = _need("computed", [*DEADLINE, _atom(D, loan="$l", due="$due")],
                 head={"loan": "$l", "due": "$due"},
                 parts=[_part("loan"), _part("due", "value", primitive="Integer")])
    report, code = _lending(tmp_path, item, model=model)
    assert (code, report["needs"]) == (4, [_evidence("computed", "unchecked",
        reason="clause 1: a part is computed, not read from a stored role")])


@pytest.mark.parametrize("size", [128, 129])
def test_unfolding_counts_alternate_bodies_together(tmp_path, size):
    clause = {**STORED_DUE, "body": STORED_DUE["body"] * size}
    item = _need("dates", DEADLINE, head=STORED_DUE["head"], parts=DEADLINE_PARTS)
    result = _cli(tmp_path, _derived_deadline(clause, clause), [item])
    if size == 128:
        assert result.returncode == 4
        assert json.loads(result.stdout)["needs"] == [_evidence("dates", "unchecked",
            reason="clause 1: cannot unfold loan_deadline with clauses")]
    else:
        assert result.returncode == 3 and "unfolds to more than 256" in result.stderr


@pytest.mark.parametrize("condition", ["where", "negate", "clauses"])
def test_derived_condition(tmp_path, condition):
    rule = copy.deepcopy(STORED_DUE)
    extra = []
    if condition == "where":
        rule["body"].append(_atom(T, loan="$l", term="$term"))
        rule["where"] = [{"operator": "!=", "left": "$term", "right": "short"}]
    elif condition == "negate":
        rule["negate"] = [_atom(T, loan="$l", term="short")]
    else:
        extra.append({**STORED_DUE, "head": {"loan": "$l", "due": "2025-01-01"}})
    item = _need("conditional", DEADLINE, head=STORED_DUE["head"], parts=DEADLINE_PARTS)
    pop = _write(tmp_path, "state.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": "urn:example:lending",
                       "source": "fixture", "covers": STORED},
        "facts": {D: [{"loan": "A", "due": "2026-03-01"}], T: [{"loan": "A", "term": "short"}]}})
    result = _cli(tmp_path, _derived_deadline(rule, *extra), [item], "--population", pop)
    assert result.returncode == 4, (result.stdout, result.stderr)
    rows = [{"loan": "A", "due": day} for day in ("2025-01-01", "2026-03-01")] if extra else []
    assert json.loads(result.stdout)["needs"] == [
        {**_evidence("conditional", "unchecked", reason=f"clause 1: cannot unfold loan_deadline with {condition}"),
         "population_rows": {"status": "complete", "count": len(rows), "rows": rows}}]


@pytest.mark.parametrize("primitive", ["Rational", "Float", "Number", "Duration"])
def test_typed_witness(tmp_path, primitive, monkeypatch):
    from gnd import api

    model = copy.deepcopy(LENDING)
    next(t for t in model["object_types"] if t["id"] == "shelf")["primitive"] = primitive
    item = _need("typed", SHELF_BODY, head={"book": "$book", "shelf": "$shelf"},
                 parts=[_part("book"), _part("shelf", "value", primitive=primitive)])
    evaluate = api.check_with_extensions
    returned = set()

    def observe(*args, **kwargs):
        result = evaluate(*args, **kwargs)
        extension, = result["extensions"]
        assert extension["status"] == "complete"
        returned.update(row["shelf"] for row in extension["rows"])
        return result

    monkeypatch.setattr(api, "check_with_extensions", observe)
    report, code = _lending(tmp_path, item, model=model)
    assert (code, report["needs"]) == (0, [_evidence("typed")])
    assert len(returned) == 2


@pytest.mark.parametrize("spelling", ['"007"', "!!str 007", "!<tag:yaml.org,2002:str> 007"])
def test_explicit_text(tmp_path, spelling):
    path = tmp_path / "needs.yaml"
    path.write_text(json.dumps(_valid()).replace('"loans"', spelling).replace('"many"', '!!str many' if spelling.startswith("!") else '"many"'))
    code, report, error = needs.run(_write(tmp_path, "model.orm.yaml", LENDING), path)
    assert (code, error) == (0, None)
    assert report["needs"] == [_evidence("007")]


@pytest.mark.parametrize("key", ['!!str id: second, "id"', '!unknown id', '!!python/name:foo id'])
def test_refuse_tagged_keys(tmp_path, key):
    path = tmp_path / "needs.yaml"
    path.write_text(json.dumps(_valid()).replace('"id"', key))
    assert needs.run(_write(tmp_path, "model.orm.yaml", LENDING), path)[:2] == (3, None)


@pytest.mark.parametrize("tag", ["!unknown", "!!python/object:example"])
def test_refuse_tagged_container(tmp_path, tag):
    path = tmp_path / "needs.yaml"
    path.write_text(tag + " " + json.dumps(_valid()))
    assert needs.run(_write(tmp_path, "model.orm.yaml", LENDING), path)[:2] == (3, None)


@pytest.mark.parametrize("cited", [False, True])
@pytest.mark.parametrize("foreign", [False, True])
def test_composed_reference(tmp_path, cited, foreign, monkeypatch):
    import hashlib

    from gnd import api

    library = copy.deepcopy(LENDING)
    if foreign:
        # A reviewed include may cite a document this root does not declare.
        span = {"document_sha256": "a" * 64, "start": 1, "end": 5, "excerpt_sha256": "b" * 64}
        library["fact_types"][0]["provenance"] = {"spans": [span]}
    included = _write(tmp_path, "book.orm.yaml", {**library, "version": 4})
    reference = _write(tmp_path, "reference.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": "urn:example:root", "source": "fixture", "covers": [B]},
        "facts": {B: [{"loan": "L1", "member": "Ada"}]}})
    source = case.load_yaml(REPO / "tests/fixtures/unattended/conforming.orm.yaml")
    root = _write(tmp_path, "model.orm.yaml", {
        "version": 5, "model_id": "urn:example:root", "source": source["source"],
        "object_types": source["object_types"][:2] if cited else [], "fact_types": [],
        "includes": [{"id": "library", "path": included.name, "sha256": hashlib.sha256(included.read_bytes()).hexdigest()}],
        "reference_populations": [{"id": "loans", "path": reference.name, "fact_types": [B],
                                   "sha256": hashlib.sha256(reference.read_bytes()).hexdigest()}]})
    pop = _write(tmp_path, "input.pop.json", {
        "population": {"model": root.name, "model_id": "urn:example:root", "source": "fixture", "covers": [D]},
        "facts": {D: [{"loan": "L1", "due": "2025-11-30"}, {"loan": "L2", "due": "2026-01-02"}]}})
    item = _need("borrowers", [_atom(B, loan="$l", member="$m"), _atom(D, loan="$l", due="$d")],
                 head={"member": "$m", "due": "$d"}, parts=[PARTS[0], PARTS[2]])
    path = _write(tmp_path, "needs.json", {"format": "gnd-needs-v1", "needs": [item]})
    before = {p: p.read_bytes() for p in (root, included, reference)}
    original = api.check_with_extensions

    def check_owner(model, population, **kwargs):
        assert model.reference_populations and B not in population.facts
        return original(model, population, **kwargs)

    monkeypatch.setattr(api, "check_with_extensions", check_owner)
    code, report, reason = needs.run(root, path, population=pop)
    assert {p: p.read_bytes() for p in before} == before
    if not cited:
        assert (code, report) == (3, None) and "need borrowers" in reason and "passage" in reason
    else:
        assert code == 0, reason
        assert report["needs"] == [{**_evidence("borrowers"), "population_rows": {
            "status": "complete", "count": 1, "rows": [{"member": "Ada", "due": "2025-11-30"}]}}]


def test_exact_file_budget(tmp_path, monkeypatch):
    from gnd import api

    calls = []

    def evaluate(*args, **kwargs):
        calls.append(kwargs["fact_types"])
        return {"extensions": [{"status": "complete", "rows": [{"loan": "A"}]}]}

    monkeypatch.setattr(api, "check_with_extensions", evaluate)
    items = [_need(str(n), [BY_LOAN[0]], grain=str(n), head={"loan": "$l"},
                   parts=[_part("loan", parameter=True)], rows=1) for n in range(32)]
    # 32 baselines and 32 x 31 neighbours. The last need shares no atom.
    started = time.monotonic()
    report, code = _lending(tmp_path, *items, _need("last", SHELF_BODY, head={"book": "$book"}, parts=[_part("book")]))
    assert time.monotonic() - started < 30
    assert len(calls) == needs.MAX_EVALUATIONS == 1024 and code == 4
    assert report["needs"][:-1] == [_evidence(str(i)) for i in range(32)]
    assert "more than 1024 made-up populations for one file" in report["needs"][-1]["unchecked"][0]


def test_reference_search_boundary(tmp_path):
    from gnd.model import load_model

    shape = needs._Shape(load_model(_write(tmp_path, "model.orm.yaml", LENDING)))
    assert needs.MAX_REFERENCE_STEPS == needs.MAX_MATCH_STEPS == 100_000
    atoms = [(B, {"member": "Pat", "loan": "$l"})]
    shape.reference[B] = [{"loan": "x", "member": "Lee"}] * 99_999 + [{"loan": "last", "member": "Pat"}]
    values = {}
    started = time.monotonic()
    assert needs._reference_rows_fit(shape, atoms, values) is True and values == {"$l": "last"}
    shape.reference[B].insert(0, {"loan": "0", "member": "Lee"})
    assert needs._reference_rows_fit(shape, atoms, {}) is None
    assert time.monotonic() - started < 10


@pytest.mark.parametrize("neighbour", [True, False])
def test_fit_exhaustion(tmp_path, neighbour):
    from gnd.model import load_model

    shape = needs._Shape(load_model(_write(tmp_path, "model.orm.yaml", LENDING)))
    atoms = [_atom(B, loan=f"$l{i}", member="$m") for i in range(10)]
    item = _need("group", atoms, parts=[_part("member")], head={"member": "$m"})
    if neighbour:
        items = [item, {**item, "id": "others", "grain": "pair"}]
    else:
        items = [{**item, "binding": {"clauses": [item["binding"]] * 2}}]
    parsed = needs.parse_needs({"format": "gnd-needs-v1", "needs": items})["needs"]
    started = time.monotonic()
    report = needs.check_need(shape, parsed[0], parsed, lambda rows: frozenset({"one"}))
    assert time.monotonic() - started < 10
    assert report["outcome"] == "unchecked" and any("limit" in why or "256" in why for why in report["unchecked"])


def test_exact_scenario_budget(tmp_path):
    from gnd.model import load_model

    shape = needs._Shape(load_model(_write(tmp_path, "model.orm.yaml", LENDING)))
    first = _need("first", [BY_LOAN[0]], head={"loan": "$l"}, rows=1, parts=[_part("loan", parameter=True)])
    others = [{**first, "id": str(i), "grain": str(i), "binding": {"clauses": [first["binding"]] * (3 if i == 0 else 2)}}
              for i in range(127)]
    parsed = needs.parse_needs({"format": "gnd-needs-v1", "needs": [first, *others]})["needs"]
    calls = []

    def evaluate(rows):
        calls.append(len(rows))
        return frozenset({"one"})

    started = time.monotonic()
    assert needs.check_need(shape, parsed[0], parsed, evaluate) == _evidence("first")
    assert len(calls) == needs.MAX_SCENARIOS == 256
    assert time.monotonic() - started < 10


@pytest.mark.parametrize("neighbour", [True, False])
def test_matching_step_limit(neighbour):
    from math import factorial

    # Seven repeated facts have 5040 different bijections. Eight run out
    # of work even without evaluating any of the resulting populations.
    started = time.monotonic()
    budget = [100_000]
    atoms = [(B, {})] * 7
    assert sum(1 for _ in needs._overlays(atoms, atoms, {}, budget, neighbour=neighbour)) == factorial(7)
    assert 0 < budget[0] < 50_000
    budget = [100_000]
    atoms.append((B, {}))
    with pytest.raises(needs._Limit, match="reached its limit"):
        for _ in needs._overlays(atoms, atoms, {}, budget, neighbour=neighbour):
            pass
    assert budget[0] == -1 and time.monotonic() - started < 10


@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_hidden_unsupported_and_unbound(tmp_path, monkeypatch, mode):
    monkeypatch.setenv("GND_DISCLOSURE", mode)
    model = _derived_deadline({**STORED_DUE, "where": [{"operator": "<", "left": "$due", "right": "$due"}]})
    model["fact_types"][-2]["roles"][1]["redact"] = True
    hidden = _need("hidden", [*DEADLINE, _atom(O, loan="$l", book="$book"), *SHELF_BODY],
                   head={"missing": "$free"}, parts=[_part("missing")], grain="other")
    public = _need("public", [BY_LOAN[1]], head={"book": "$book"}, parts=[_part("book")])
    result = _cli(tmp_path, model, [public, hidden], "--population", _shelf_population(tmp_path))
    assert result.returncode == 1 and "ONLY_IN_POP" not in result.stdout + result.stderr
    assert json.loads(result.stdout)["needs"] == [
        {**_evidence("public"), "population_rows": {"status": "complete", "count": 0, "rows": []}},
        {**_evidence("hidden", "part-not-bound", detail="no head role holds part missing",
                     reason="the binding reads a role that declares redact: its rows are not read"),
         "population_rows": {"status": "protected"}}]


@pytest.mark.parametrize("block", [False, True])
def test_self_contained_negation_uses_the_original_rule(tmp_path, block):
    # The positive witness already supplies the whole relation the negation
    # reads. The evaluator can establish whether this exact row survives.
    rule = {**STORED_DUE, "negate": [_atom(D, loan="$l", due="$due" if block else "2027-05-01")]}
    item = _need("dates", DEADLINE, head=STORED_DUE["head"], parts=DEADLINE_PARTS)
    report, code = _lending(tmp_path, item, model=_derived_deadline(rule))
    expected = _evidence("dates", "unchecked",
                         reason="clause 1: no row from a true instance (the binding returned nothing)")
    assert (code, report["needs"]) == ((4, [expected]) if block else (0, [_evidence("dates")]))


@pytest.mark.parametrize("reverse", [False, True])
def test_distinct_givens_cannot_be_one_neighbour_value(tmp_path, reverse):
    dates = [_atom(D, loan="$mine", due="$early"), _atom(D, loan="$mine", due="$late")]
    mine = _need("mine", list(reversed(dates)) if reverse else dates, head={"loan": "$mine"}, parts=[_part("loan")])
    mine["constants"] = {"early": "2027-01-01", "late": "2027-02-01"}
    other = _need("other", [_atom(D, loan="$x", due="$single")] * 2, grain="copy",
                  head={"copy": "$x"}, parts=[_part("copy")])
    report, code = _lending(tmp_path, mine, other)
    assert (code, report["needs"]) == (0, [_evidence("mine"), _evidence("other")])


def test_string_tagged_key_and_nested_collision(tmp_path):
    path = tmp_path / "needs.yaml"
    model = _write(tmp_path, "model.orm.yaml", LENDING)
    tagged = json.dumps(_valid()).replace('"id":', '!!str id:')
    path.write_text(tagged)
    assert needs.run(model, path)[0] == 0
    path.write_text(tagged.replace('"member":', '!!str member: "x", "member":'))
    assert needs.run(model, path)[:2] == (3, None)


@pytest.mark.parametrize("filtered", [False, True])
def test_semiderived_probe_uses_only_stored_inputs(tmp_path, filtered):
    rule = copy.deepcopy(STORED_DUE)
    if filtered:
        rule["where"] = [{"operator": "<", "left": "$due", "right": "$due"}]
    model = _derived_deadline(rule)
    model["fact_types"][-1]["derivation"] = "semiderived"
    item = _need("dates", DEADLINE, head=STORED_DUE["head"], parts=DEADLINE_PARTS)
    report, code = _lending(tmp_path, item, model=model)
    expected = _evidence("dates", "unchecked", reason="clause 1: cannot unfold loan_deadline with where")
    assert (code, report["needs"]) == ((4, [expected]) if filtered else (0, [_evidence("dates")]))


def test_neighbours_share_a_composite_reference_identity(tmp_path):
    model = copy.deepcopy(LENDING)
    number = next(obj for obj in model["object_types"] if obj["id"] == "loan_number")
    del number["primitive"]
    number["components"] = {"branch": "String", "sequence": "Integer"}
    ref = _write(tmp_path.resolve(), "fixed.json", {
        "population": {"model": "model.orm.yaml", "model_id": model["model_id"],
                       "source": "fixture", "covers": ["loan_by_member"]},
        "facts": {"loan_by_member": [{"loan": {"branch": "west", "sequence": 9}, "member": "S"}]},
    })
    model["reference_populations"] = [{"id": "fixed", "path": ref.name, "fact_types": ["loan_by_member"],
                                       "sha256": case.sha256_file(ref)}]
    parts = [_part("loan", parameter=True), _part("member")]
    body = [_atom("loan_by_member", loan="$l", member="$m")]
    items = [_need("by-" + grain, body, head={"loan": "$l", "member": "$m"}, grain=grain, parts=parts)
             for grain in ("loan", "member")]
    report, code = _lending(tmp_path, *items, model=model)
    assert (code, report["counts"]) == (0, {"pass": 2})
