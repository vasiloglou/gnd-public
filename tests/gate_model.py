"""The booking of ``scenarios.json`` as a real GND policy, for the real checker.

It holds the rules that the scenario file lists and no others. Uniqueness rules
would apply to every write, so there are none, with one exception: GND compares
an old and a new value only if a reservation has one number of bags.
"""
from __future__ import annotations

import json
from pathlib import Path

from gnd.trace import load_trace_model, load_trace_population

MODEL_ID = "urn:gnd-fixture:runtime-gate:booking@1"


def said(quote, step=7):
    return {"source": "explicit", "status": "confirmed", "provenance": {"csdp_step": step, "user_quote": quote}}


def relation(name, reading, *roles, **more):
    return {"id": name, "reading": reading, "roles": [{"object_type": kind, "role_name": role} for role, kind in roles],
            **more}


def once(name):
    return {"id": name, "type": "uniqueness", "scope": "internal", "roles": ["reservation"], "modality": "alethic",
            **said("Once.", 4)}


def atom(fact_type, **bind):
    return {"fact_type": fact_type, "bind": bind}


R = {"reservation": "$reservation"}
FLIGHT = atom("reservation_has_flight", **R, flight="$result.flight")
LISTED = atom("flight_is_listed_as", flight="$result.flight", listing="listed")

TRACE_RULES = {
    "check_first": {"type": "requires-earlier", "when": {"op": "cancel_reservation"},
                    "earlier": {"op": "check_no_flown", "match": R, "result": {"flown": False}, "current": [FLIGHT]},
                    "invalidated_by": [{"op": "replace_flight", "match": R}], "modality": "alethic"},
    "status_is_cancelled": {"type": "result-matches-state", "when": {"op": "cancel_reservation"}, "modality": "alethic",
                            "current": [atom("cancellation_answers", answer="$result.status", kind="expected")]},
    "flight_is_listed": {"type": "result-matches-state", "when": {"op": "check_no_flown"}, "current": [LISTED],
                         "modality": "alethic"},
    "should_name_listed_flight": {"type": "result-matches-state", "when": {"op": "check_no_flown"}, "current": [LISTED],
                                  "modality": "deontic"},
    "notice_should_come_first": {"type": "requires-earlier", "when": {"op": "cancel_reservation"},
                                 "earlier": {"op": "send_notice", "match": R}, "invalidated_by": [],
                                 "modality": "deontic"},
    "should_be_checked": {"type": "requires-earlier", "when": {"op": "send_notice"},
                          "earlier": {"op": "check_no_flown", "match": R, "result": {"flown": False}},
                          "invalidated_by": [], "modality": "deontic"},
    "notice_after_cancel": {"type": "requires-later", "when": {"op": "cancel_reservation"},
                            "later": {"op": "send_notice", "match": R}, "released_by": [], "modality": "alethic"},
}


def operation(name, arguments, effects=(), results=(), **more):
    return {"id": name, "reading": f"{name} is called",
            "parameters": [{"name": key, "object_type": kind} for key, kind in arguments.items()],
            "effects": list(effects),
            **({"results": [dict(zip(("name", "object_type"), row, strict=True)) for row in results]} if results else {}),
            "frame": {"modality": "alethic"}, **said("The agent can do this."), **more}


def replaces(fact_type, role, key="reservation"):
    return [{"retract": atom(fact_type, **{key: f"${key}"})}]\
        + ([{"assert": atom(fact_type, **{key: f"${key}", **role})}] if role else [])


def documents(extra=(), *, version="1", covered=True, facts_version="1"):
    """The model with ``check_first`` and the named extra rules, and its starting facts."""
    kinds = {name: "String" for name in ("reservation", "flight", "status_name", "case_name", "word")}
    kinds |= {"bag_count": "Integer", "yes_or_no": "Boolean"}
    facts = [
        relation("reservation_has_flight", "{Reservation} has {Flight}", ("reservation", "reservation"), ("flight", "flight")),
        relation("reservation_has_status", "{Reservation} has {StatusName}", ("reservation", "reservation"),
                 ("status", "status_name")),
        relation("reservation_has_bags", "{Reservation} has {BagCount} bags", ("reservation", "reservation"),
                 ("bags", "bag_count"), **({"constraints": [once("one_bag_count")]} if "bags_never_drop" in extra else {})),
        relation("case_is_marked", "{Case} is {Word}", ("case", "case"), ("mark", "word")),
        relation("flight_is_listed_as", "{Flight} is {Word}", ("flight", "flight"), ("listing", "word")),
        relation("cancellation_answers", "{StatusName} is an {Word} answer", ("answer", "status_name"), ("kind", "word"))]
    reservation = {"reservation": "reservation"}
    cancel = {"preconditions": [{"id": "must_be_booked", "require": [atom("reservation_has_status", **R, status="booked")],
                                 "modality": "alethic", **said("Only a booked reservation.")}]} if "must_be_booked" in extra else {}
    bags = {"dynamic_rules": [{"id": "bags_never_drop", "op": ">=", "modality": "alethic", **said("Bags never go down."),
                               "subject": {**atom("reservation_has_bags", **R), "value_role": "bags"}}]}\
        if "bags_never_drop" in extra else {}
    operations = [
        operation("check_no_flown", reservation, results=[("flight", "flight"), ("flown", "yes_or_no")]),
        operation("replace_flight", {**reservation, "flight": "flight"},
                  replaces("reservation_has_flight", {"flight": "$flight"}), [("flight", "flight")]),
        operation("cancel_reservation", reservation, replaces("reservation_has_status", {"status": "cancelled"}),
                  [("status", "status_name")], **cancel),
        operation("send_notice", reservation, results=[("note", "word")]),
        operation("set_bags", {**reservation, "bags": "bag_count"},
                  replaces("reservation_has_bags", {"bags": "$bags"}), **bags),
        operation("open_case", {"case": "case"}, [{"create": {"object_type": "case", "param": "case"}},
                                                       {"assert": atom("case_is_marked", case="$case", mark="open")}]),
        operation("close_case", {"case": "case"}, [{"retract": atom("case_is_marked", case="$case", mark="open")}])]
    if version != "1":
        operations[0]["reading"] = "check_no_flown is called again"
    constraints = []
    if "not_cancelled_twice" in extra:
        facts.append(relation("cancelled_as", "{Reservation} was cancelled as {StatusName}", ("reservation", "reservation"),
                              ("status", "status_name"), derivation="derived", derivation_rule={"clauses": [{
                                  "head": {"reservation": "$r", "status": "cancelled"},
                                  "body": [atom("reservation_has_status", reservation="$r", status="cancelled")]}]},
                              constraints=[once("not_cancelled_twice")]))
    names = {"reservation": "Reservation", "flight": "Flight", "status_name": "StatusName", "case_name": "CaseName",
             "word": "Word", "bag_count": "BagCount", "yes_or_no": "YesOrNo"}
    model = {"version": 7, "model_id": MODEL_ID,
             "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
             "object_types": [{"id": key, "name": names[key], "kind": "value", "primitive": kind} for key, kind in kinds.items()]
             + [{"id": "case", "name": "Case", "kind": "entity", "reference": {"mode": "popular", "value_type": "case_name"}}],
             "fact_types": facts, "constraints": constraints, "operations": operations,
             "trace_rules": [{"id": name, **TRACE_RULES[name], **said(name)} for name in ("check_first", *extra)
                             if name in TRACE_RULES]}
    second = "booked" if facts_version == "1" else "cancelled"
    rows = {"reservation_has_flight": [{"reservation": "R01", "flight": "F01"}, {"reservation": "R02", "flight": "F01"}],
            "reservation_has_status": [{"reservation": "R01", "status": "booked"}, {"reservation": "R02", "status": second}],
            "reservation_has_bags": [{"reservation": "R01", "bags": 2}, {"reservation": "R02", "bags": 0}],
            "case_is_marked": [{"case": "K01", "mark": "open"}],
            "flight_is_listed_as": [{"flight": name, "listing": "listed"} for name in ("F01", "F02")],
            "cancellation_answers": [{"answer": "cancelled", "kind": "expected"}]}
    if not covered:
        del rows["reservation_has_status"]
    return model, {"population": {"model": "booking", "model_id": MODEL_ID, "source": "fixture", "covers": sorted(rows) + ["cancelled_as"] * ("not_cancelled_twice" in extra)},
                   "facts": rows}


def load(folder: Path, model, population):
    """Load both documents. The files get new names, so that loading twice never reads an old one."""
    folder.mkdir(parents=True, exist_ok=True)
    paths = [folder / "booking.orm.json", folder / "start.pop.json"]
    for path, document in zip(paths, (model, population), strict=True):
        path.write_text(json.dumps(document), encoding="utf-8")
    policy = load_trace_model(paths[0])
    return policy, load_trace_population(policy, paths[1])
