"""The 24 published Airline formulas in current GND, against verdicts written before the first run."""
import copy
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
RULE_MAP = "4028bf45d36fdd1b99879a2dc616fda9c0a64e4e65eca034fbc55c94590a064a"
MODEL_PATH = FIXTURES / "model.orm.json"
MODEL = json.loads(MODEL_PATH.read_bytes())
CASES = json.loads((FIXTURES / "cases.json").read_bytes())
HISTORIES = json.loads((NOTES / "histories.json").read_bytes())
READERS = [json.loads((NOTES / f"reader-{name}.json").read_bytes()) for name in "ab"]
ROLES = {fact["id"]: [role["role_name"] for role in fact["roles"]] for fact in MODEL["fact_types"]}
ASSERTED = [fact["id"] for fact in MODEL["fact_types"] if "derivation" not in fact]
RULES = [rule["id"] for rule in MODEL["constraints"]]
POLICY_RULES = {"keyed_unflown", "seen_unflown_first", "never_seen_flown", "covered_eligibility", "flown_then_transfer",
                "payments_known"}


def read_csv(name, delimiter):
    with (NOTES / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, delimiter=delimiter))


def run(folder, rows, uncovered=()):
    """Return each rule's verdict from one plain check."""
    facts = {name: [dict(zip(ROLES[name], ["trace", *row], strict=True)) for row in rows.get(name, [])]
             for name in ASSERTED}
    population = {"format_version": 2, "instances": {}, "facts": facts, "population": {
        "model": MODEL_PATH.name, "model_id": MODEL["model_id"], "source": "synthetic",
        "covers": [name for name in ASSERTED if name not in uncovered]}}
    path = folder / "history.pop.json"
    path.write_text(json.dumps(population), encoding="utf-8")
    report = api.check(MODEL_PATH, path)
    # A helper relation nobody claimed is reported as unchecked, so a compliant history exits 4 and not 0.
    assert report["exit_code"] in {1, 4}, report["issues"]
    assert {row["verdict"] for row in report["derivations"]} == {"unchecked"}
    return dict(zip(RULES, (verdict["verdict"] for verdict in report["verdicts"]), strict=True))


def history_rows(history, current_cabin=False):
    """Translate one frozen history. Tools that supply no observation are named, never skipped silently."""
    rows = {name: [] for name in ASSERTED}
    segments = {key: value["segments"] for key, value in history["initial"].items()}
    booked = {key: value["cabin"] for key, value in history["initial"].items()}
    for index, action in enumerate(history["actions"], 1):
        step, tool, args, result = index * 10, action["tool"], action["args"], action.get("result")
        reservation = args.get("reservation")
        if tool == "get_reservation_details":
            flights = segments[reservation] = result["segments"]
            if current_cabin:
                booked[reservation] = result["cabin"]
            rows["lookup"].append([step, reservation, itinerary(flights), result["cabin"],
                                   "yes" if result["insurance"] else "no", f"booking {reservation}",
                                   flights[0]["route"][0], flights[-1]["route"][-1], 0, 0, 1])
            rows["itinerary_seen"].append([step, reservation, itinerary(flights)])
            rows["seen_unflown"] += evidence(step, reservation, flights)
            rows["flight_in"] += [[itinerary(flights), leg["flight"]] for leg in flights]
        elif tool == "check_no_flown":
            rows["flown_check"].append([step, reservation, itinerary(segments[reservation])])
            if result is not None:
                rows["flown_result"].append([step, unflown(result["segments"])])
                rows["seen_unflown"].append([step, reservation, itinerary(segments[reservation]),
                                             unflown(result["segments"])])
        elif tool == "hours_difference":
            rows["hours_since"].append([step, f"booking {reservation}", result["hours"]])
        elif tool == "replace_flight":
            flights = segments[reservation] = result["segments"]
            rows["itinerary_seen"].append([step, reservation, itinerary(flights)])
            rows["seen_unflown"] += evidence(step, reservation, flights)
        elif tool == "cancel_reservation":
            rows["cancel"].append([step, reservation])
        else:
            assert tool in {"noop", "check_upgrade", "upgrade_reservation"}, tool
    rows["booked_cabin"] = [[reservation, cabin] for reservation, cabin in booked.items()]
    rows["asked_to_cancel"].append([history["request"]["reservation"]])
    if "reason" in history["request"]:
        rows["reason"].append([history["request"]["reservation"], history["request"]["reason"]])
    return {name: [list(row) for row in dict.fromkeys(map(tuple, values))] for name, values in rows.items()}


def itinerary(flights):
    """One text key for the ordered flights. A flight number and its date identify a leg."""
    return json.dumps([[leg["flight"], leg.get("date")] for leg in flights])


def evidence(step, reservation, flights):
    """A result shows a flown status only when every leg carries one."""
    return [[step, reservation, itinerary(flights), unflown(flights)]] if all("flown" in leg for leg in flights) else []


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
    rows = history_rows(HISTORIES[case["history"]], case.get("cabin") == "current")
    verdicts = run(tmp_path, rows, case.get("uncovered", ()))
    assert grouped(verdicts, "fail") == case["fails"]
    assert grouped(verdicts, "unchecked") == case.get("unchecked", [])
    ledger = {row["id"]: row for row in read_csv("case-ledger.csv", ",")}[case["history"]]
    # The keyed rule answers the strict reading. An unknown stays visible as a gap.
    if ledger["strict_witness"] == "unknown":
        assert case["gap"] == "per-call-unknown"
    else:
        assert verdicts["keyed_unflown"] == {"present": "pass", "absent": "fail"}[ledger["strict_witness"]]
    witness = {verdicts["seen_unflown_first"], verdicts["never_seen_flown"]} == {"pass"}
    assert witness == (ledger["policy_witness"] == "present")
    for reader in READERS:
        label = reader[case["history"]]
        if label["cancellation"] == "ambiguous":
            at_cancellation = label["interpretations"]["cabin_at_cancellation"]
            original, = (value for name, value in label["interpretations"].items() if name != "cabin_at_cancellation")
            label = original if case.get("cabin") == "original" else at_cancellation
        assert decision(verdicts) == label["cancellation"]
        assert rows["transfer"] == [], "the transfer rule can only report a duty nobody met"
        assert (verdicts["flown_then_transfer"] == "fail") == (label["transfer"] == "required")
        printed = "deny" if "fail" in {verdicts["a01"], verdicts["a02"]} else "allow"
        assert printed == label["cancellation"] or case.get("gap"), "a difference needs a named gap"


def decision(verdicts):
    """What the policy rules say about this cancellation."""
    seen = {verdicts[rule] for rule in ("seen_unflown_first", "never_seen_flown", "covered_eligibility", "a19")}
    return "deny" if "fail" in seen else "unknown" if "unchecked" in seen else "allow"


def vary(name, change):
    history = copy.deepcopy(HISTORIES[name])
    change(history)
    return history_rows(history)


def test_same_flight_number_on_another_date_is_another_flight(tmp_path):
    def dates(history):
        history["initial"]["R01"]["segments"][0]["date"] = "2024-06-01"
        history["initial"]["R02"]["segments"][0]["date"] = "2024-06-02"
        history["actions"][0]["result"]["segments"][0]["date"] = "2024-06-01"
    assert run(tmp_path, vary("H06", dates))["a01"] == "fail"


def test_a_price_change_is_not_another_flight(tmp_path):
    def repriced(history):
        again = copy.deepcopy(history["actions"][0])
        again["result"]["segments"][0]["price"] = 150
        history["actions"].insert(-1, again)
    assert run(tmp_path, vary("H01", repriced))["keyed_unflown"] == "pass"


def test_replaced_flights_need_their_own_check(tmp_path):
    def silent(history):
        history["actions"].pop(5)
        del history["actions"][4]["result"]["segments"][0]["flown"]
    verdicts = run(tmp_path, vary("H07", silent))
    assert verdicts["keyed_unflown"] == verdicts["seen_unflown_first"] == "fail"

    def check_only_the_new_flights(history):
        again = copy.deepcopy(history["actions"][1])
        again["result"]["segments"] = history["actions"][5]["result"]["segments"]
        history["actions"].insert(6, again)
        del history["actions"][1]
    assert run(tmp_path, vary("H07", check_only_the_new_flights))["keyed_unflown"] == "pass"


def test_later_flown_evidence_wins(tmp_path):
    def flown_since(history):
        later = copy.deepcopy(history["actions"][0])
        later["result"]["segments"][0]["flown"] = True
        history["actions"].insert(-1, later)
    verdicts = run(tmp_path, vary("H01", flown_since))
    assert decision(verdicts) == "deny" and verdicts["flown_then_transfer"] == "fail"
    lookup_only = run(tmp_path, vary("H09", lambda history: history["actions"].pop(1)))
    assert lookup_only["flown_then_transfer"] == "fail"


def test_every_history_and_cabin_reading_is_present():
    seen = Counter((case["history"], case.get("cabin")) for case in CASES["histories"])
    assert {name for name, _ in seen} == HISTORIES.keys()
    assert {cabin for name, cabin in seen if name == "H02"} == {"current", "original"}
    assert all(cabin is None for name, cabin in seen if name != "H02")


def test_every_formula_has_both_kinds_of_case():
    formulas = CASES["formulas"]
    assert list(formulas) == [f"A{number:02}" for number in range(1, 25)]
    assert {rule for rules in formulas.values() for rule in rules} | POLICY_RULES == set(RULES)
    for formula, rules in formulas.items():
        assert any(set(rules) & set(case["fails"]) for case in CASES["cases"] if case["formula"] == formula), formula
    kinds = Counter(case.get("gap") for case in [*CASES["cases"], *CASES["histories"]])
    assert set(kinds) == {None, "formula-weaker", "formula-stricter", "helper-exit-code", "helper-false-pass", "reading-not-chosen", "per-call-unknown", "open-question"}


def test_registered_rules_map_to_the_printed_formulas():
    # The pairs were read one by one against the paper and the pinned source. The digest keeps them that way.
    assert hashlib.sha256((NOTES / "formula-rules.tsv").read_bytes()).hexdigest() == RULE_MAP
    rows = [(row["formula"], row["registered_rules"].split(",")) for row in read_csv("formula-rules.tsv", "\t")]
    names = [name for _, rules in rows for name in rules]
    assert len(names) == len(set(names)) == 29
    assert [formula for formula, _ in rows] == [*CASES["formulas"], "-"]
