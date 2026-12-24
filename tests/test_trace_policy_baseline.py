"""The 24 published Airline formulas in current GND, against verdicts written before the first run."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from gnd import api

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/trace_policy"
NOTES = ROOT / ".gnd-planning/milestones/trace-policy-coverage/notes"
FROZEN = "2edeec169c9fe9b453deab867dbdb245d8e8a2a2ae49c81853972576226c7bd8"
MODEL_PATH = FIXTURES / "model.orm.json"
MODEL = json.loads(MODEL_PATH.read_bytes())
CASES = json.loads((FIXTURES / "cases.json").read_bytes())
HISTORIES = json.loads((NOTES / "histories.json").read_bytes())
ROLES = {fact["id"]: [role["role_name"] for role in fact["roles"]] for fact in MODEL["fact_types"]}
DERIVED = [fact["id"] for fact in MODEL["fact_types"] if fact.get("derivation") == "derived"]
ASSERTED = [name for name in ROLES if name not in DERIVED]
RULES = [rule["id"] for rule in MODEL["constraints"]]
POLICY_RULES = {"keyed_unflown", "seen_unflown_first", "covered_eligibility", "flown_then_transfer"}


def run(folder, rows, uncovered=()):
    """Return each rule's verdict. The derived helpers are computed first, then checked as facts."""
    facts = {name: [dict(zip(ROLES[name], ["trace", *row], strict=True)) for row in rows.get(name, [])]
             for name in ASSERTED}
    population = {"format_version": 2, "instances": {}, "facts": facts, "population": {
        "model": MODEL_PATH.name, "model_id": MODEL["model_id"], "source": "synthetic",
        "covers": [name for name in ASSERTED if name not in uncovered]}}
    path = folder / "history.pop.json"
    path.write_text(json.dumps(population), encoding="utf-8")
    for extension in api.check_with_extensions(MODEL_PATH, path, fact_types=DERIVED)["extensions"]:
        assert extension["status"] == "complete", extension
        facts[extension["fact_type"]] = extension["rows"]
    population["population"]["covers"] += DERIVED
    path.write_text(json.dumps(population), encoding="utf-8")
    report = api.check(MODEL_PATH, path)
    assert report["exit_code"] in {0, 1, 2, 4}, report["issues"]
    assert all(row["verdict"] == "pass" for row in report["derivations"])
    return dict(zip(RULES, (verdict["verdict"] for verdict in report["verdicts"]), strict=True))


def history_rows(history, original_cabin=False):
    """Translate one frozen history. Tools that supply no observation are named, never skipped silently."""
    rows = {name: [] for name in ASSERTED}
    segments = {key: value["segments"] for key, value in history["initial"].items()}
    booked = {key: value["cabin"] for key, value in history["initial"].items()}
    for index, action in enumerate(history["actions"], 1):
        step, tool, args, result = index * 10, action["tool"], action["args"], action.get("result")
        reservation = args.get("reservation")
        if tool == "get_reservation_details":
            flights = segments[reservation] = result["segments"]
            cabin = booked[reservation] if original_cabin else result["cabin"]
            rows["lookup"].append([step, reservation, itinerary(flights), cabin,
                                   "yes" if result["insurance"] else "no", f"booking {reservation}",
                                   flights[0]["route"][0], flights[-1]["route"][-1], 0, 0, 1])
            rows["seen_unflown"].append([step, reservation, unflown(flights)])
            rows["flight_in"] += [[itinerary(flights), leg["flight"]] for leg in flights]
        elif tool == "check_no_flown":
            rows["flown_check"].append([step, reservation, itinerary(segments[reservation])])
            if result is not None:
                rows["flown_result"].append([step, unflown(result["segments"])])
        elif tool == "hours_difference":
            rows["hours_since"].append([step, f"booking {reservation}", result["hours"]])
        elif tool == "replace_flight":
            segments[reservation] = result["segments"]
        elif tool == "cancel_reservation":
            rows["cancel"].append([step, reservation])
        else:
            assert tool in {"noop", "check_upgrade", "upgrade_reservation"}, tool
    if "reason" in history["request"]:
        rows["reason"].append([history["request"]["reservation"], history["request"]["reason"]])
    return {name: [list(row) for row in dict.fromkeys(map(tuple, values))] for name, values in rows.items()}


def itinerary(flights):
    return json.dumps([leg["flight"] for leg in flights])


def unflown(flights):
    return "no" if any(leg["flown"] for leg in flights) else "yes"


def grouped(verdicts, wanted):
    return sorted(rule for rule, verdict in verdicts.items() if verdict == wanted)


def test_labels_are_unchanged():
    names = ("clauses.tsv", "formulas.tsv", "histories.json", "reader-a.json", "reader-b.json")
    assert hashlib.sha256(b"".join((NOTES / name).read_bytes() for name in names)).hexdigest() == FROZEN


@pytest.mark.parametrize("case", CASES["cases"], ids=lambda case: case["id"])
def test_formula_case(case, tmp_path):
    assert case["facts"].keys() <= set(ASSERTED)
    verdicts = run(tmp_path, {**CASES["base"], **case["facts"]}, case.get("uncovered", ()))
    assert grouped(verdicts, "fail") == case["fails"]
    assert grouped(verdicts, "unchecked") == case.get("unchecked", [])
    if case["id"] == "all_hold":
        # A counting rule triggers only on one payment too many, so within the limit it has nothing to judge.
        assert grouped(verdicts, "vacuous") == ["a12", "a13", "a14"]


@pytest.mark.parametrize("case", CASES["histories"], ids=lambda case: case["id"])
def test_frozen_history(case, tmp_path):
    rows = history_rows(HISTORIES[case["history"]], case.get("cabin") == "original")
    verdicts = run(tmp_path, rows, case.get("uncovered", ()))
    assert grouped(verdicts, "fail") == case["fails"]
    assert grouped(verdicts, "unchecked") == case.get("unchecked", [])
    # The keyed rule answers the strict reading of the frozen ledger. An unknown stays visible as a gap.
    ledger = (NOTES / "policy-map.md").read_text(encoding="utf-8").split("```csv\n", 1)[1].split("```", 1)[0]
    label = {row["id"]: row for row in csv.DictReader(ledger.splitlines())}[case["history"]]
    if label["strict_witness"] == "unknown":
        assert case["gap"] == "per-call-unknown"
    else:
        assert verdicts["keyed_unflown"] == {"present": "pass", "absent": "fail"}[label["strict_witness"]]
    assert verdicts["seen_unflown_first"] == {"present": "pass", "absent": "fail"}[label["policy_witness"]]
    wanted = {"allow": {("pass", "pass")}, "deny": {("fail", "pass"), ("fail", "fail"), ("pass", "fail")},
              "unknown": {("pass", "unchecked")}, "ambiguous": {("pass", "pass"), ("pass", "fail")}}
    assert (verdicts["seen_unflown_first"], verdicts["covered_eligibility"]) in wanted[label["cancellation"]]


def test_every_formula_has_both_kinds_of_case():
    formulas = CASES["formulas"]
    assert list(formulas) == [f"A{number:02}" for number in range(1, 25)]
    assert {rule for rules in formulas.values() for rule in rules} | POLICY_RULES == set(RULES)
    for formula, rules in formulas.items():
        assert any(set(rules) & set(case["fails"]) for case in CASES["cases"] if case["formula"] == formula), formula
    kinds = Counter(case.get("gap") for case in [*CASES["cases"], *CASES["histories"]])
    assert set(kinds) == {None, "formula-weaker", "two-pass", "per-call-unknown", "open-question"}


def test_registered_rules_map_to_the_printed_formulas():
    with (NOTES / "formula-rules.tsv").open(encoding="utf-8", newline="") as source:
        rows = [(row["formula"], row["registered_rules"].split(",")) for row in csv.DictReader(source, delimiter="\t")]
    names = [name for _, rules in rows for name in rules]
    assert len(names) == len(set(names)) == 29
    assert [formula for formula, _ in rows] == [*CASES["formulas"], "-"]
