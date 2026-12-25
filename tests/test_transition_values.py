"""The step checker reads decimals, rationals and date-times as values, not as text.

Codex found on December 24, 2026 that it compared and matched them letter by letter.
"""
from __future__ import annotations

import gate_model
import pytest

from gnd import transition


def walk(folder, model, facts, *steps):
    model, facts = gate_model.load(folder, model, facts)
    steps = [{"op": op, "bindings": bindings} for op, bindings in steps]
    return transition.evaluate_plan(model._model, facts, steps)


def verdicts(computed, number=-1):
    return [(row.kind, row.verdict) for row in computed.report.steps[number].verdicts]


def typed(primitive, old, *extra, op=">=", kind="bag_count"):
    model, facts = gate_model.documents(extra)
    next(row for row in model["object_types"] if row["id"] == kind)["primitive"] = primitive
    for operation in model["operations"]:
        for rule in operation.get("dynamic_rules", ()):
            rule["op"] = op
    facts["facts"]["reservation_has_bags"] = [{"reservation": "R01", "bags": old}]
    return model, facts


def named(model, name):
    return next(row for row in model["operations"] if row["id"] == name)


NOON_UTC, ONE_CAIRO = "2026-01-01T12:00:00Z", "2026-01-01T13:00:00+02:00"  # one hour before noon UTC
CHANGES = [
    ("Decimal", "10", ">=", "2", False), ("Decimal", "2", ">=", "10", True), ("Decimal", "-1", ">=", "-2", False),
    ("Decimal", "1.5", "=", "+01.50", True), ("Decimal", "1.5", "!=", "+01.50", False),
    ("Rational", "1/2", ">=", "1/3", False), ("Rational", "1/3", ">", "1/2", True), ("Rational", "1/2", "=", "2/4", True),
    ("DateTime", ONE_CAIRO, ">=", NOON_UTC, True), ("DateTime", NOON_UTC, ">=", ONE_CAIRO, False),
    # Only one of them names its offset, so nobody knows which is later.
    ("DateTime", "2026-01-01T12:00:00", ">=", NOON_UTC, False), ("DateTime", "2026-01-01T12:00:00", "<=", NOON_UTC, False),
    ("Date", "2026-01-02", ">=", "2026-01-01", False), ("Integer", 10, ">=", 2, False), ("String", "b", ">=", "a", False)]


@pytest.mark.parametrize("computed", [False, True], ids=["stored", "computed"])
@pytest.mark.parametrize(("primitive", "old", "op", "new", "holds"), CHANGES)
def test_a_change_is_compared_by_value(tmp_path, primitive, old, op, new, holds, computed):
    model, facts = typed(primitive, old, "bags_never_drop", op=op)
    if computed:
        row = {"reservation": "$r", "bags": "$n"}
        model["fact_types"].append(gate_model.relation(
            "counted", "{Reservation} counts {BagCount}", ("reservation", "reservation"), ("bags", "bag_count"),
            constraints=[gate_model.once("one_count")], derivation="derived",
            derivation_rule={"clauses": [{"head": row, "body": [gate_model.atom("reservation_has_bags", **row)]}]}))
        named(model, "set_bags")["dynamic_rules"][0]["subject"]["fact_type"] = "counted"
    found = verdicts(walk(tmp_path, model, facts, ("set_bags", {"reservation": "R01", "bags": new})))
    failed = [("dynamic-rule", "fail")]
    # A computed value that stays the same is no change, so its rule is not asked.
    expected = [] if holds or (computed and op == "!=") else failed
    assert [row for row in found if row[0] == "dynamic-rule"] == expected


@pytest.mark.parametrize(("primitive", "stored", "written"), [
    ("Decimal", "1", "+01.00"), ("Rational", "1/2", "2/4"), ("Decimal", "+01.00", "1")])
@pytest.mark.parametrize("computed", [False, True], ids=["stored", "computed"])
def test_a_precondition_holds_in_every_spelling(tmp_path, primitive, stored, written, computed):
    model, facts = typed(primitive, stored)
    relation = "reservation_has_bags"
    if computed:
        relation, row = "counted", {"reservation": "$r", "bags": "$n"}
        model["fact_types"].append(gate_model.relation(
            relation, "{Reservation} counts {BagCount}", ("reservation", "reservation"), ("bags", "bag_count"),
            derivation="derived",
            derivation_rule={"clauses": [{"head": row, "body": [gate_model.atom("reservation_has_bags", **row)]}]}))
        facts["population"]["covers"].append(relation)
        facts["facts"][relation] = facts["facts"]["reservation_has_bags"]
    named(model, "send_notice")["preconditions"] = [{
        "id": "one_bag", "require": [gate_model.atom(relation, reservation="$reservation", bags=written)],
        "modality": "alethic", **gate_model.said("Just one.")}]
    assert verdicts(walk(tmp_path, model, facts, ("send_notice", {"reservation": "R01"}))) == []


@pytest.mark.parametrize("second", ["1", "1.0", "+01.00"])
def test_the_same_thing_is_not_created_twice_in_another_spelling(tmp_path, second):
    model, facts = typed("Decimal", 2, kind="case_name")
    facts["facts"]["reservation_has_bags"] = [{"reservation": "R01", "bags": 2}]
    facts["facts"]["case_is_marked"] = [{"case": "2", "mark": "open"}]
    model["operations"].append(gate_model.operation(
        "mark", {"case": "case"}, [{"assert": gate_model.atom("case_is_marked", case="+01.00", mark="open")}]))
    done = walk(tmp_path, model, facts, ("mark", {"case": "2"}), ("open_case", {"case": second}))
    assert ("create-freshness", "fail") in verdicts(done)
    assert [row["case"] for row in done.computed_post["facts"]["case_is_marked"]] == ["2", "1"]


def test_a_fact_is_withdrawn_in_every_spelling(tmp_path):
    model, facts = typed("Decimal", "1.5")
    model["operations"].append(gate_model.operation("drop", {"reservation": "reservation"}, [
        {"retract": gate_model.atom("reservation_has_bags", reservation="$reservation", bags="01.50")}]))
    done = walk(tmp_path, model, facts, ("drop", {"reservation": "R01"}))
    assert verdicts(done) == [] and done.computed_post["facts"]["reservation_has_bags"] == []
