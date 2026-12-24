"""Put each reviewed mistake back and show which case catches it. Run from the repository root."""
import copy, json, pathlib, sys, tempfile
sys.path.insert(0, "tests")
import test_trace_policy_baseline as t

good, folder = copy.deepcopy(t.MODEL), pathlib.Path(tempfile.mkdtemp())
rule = lambda model, name: next(r for r in model["constraints"] if r["id"] == name)
fact = lambda model, name: next(f for f in model["fact_types"] if f["id"] == name)


def caught(label, change, checks, itinerary=None):
    model = copy.deepcopy(good); change(model)
    t.MODEL_PATH = folder / "model.orm.json"; t.MODEL_PATH.write_text(json.dumps(model))
    kept, t.itinerary = t.itinerary, itinerary or t.itinerary
    failed = []
    for name, check in checks:
        try: check()
        except AssertionError: failed.append(name)
    t.itinerary = kept
    print(f"{label}: caught by {failed or 'NOTHING'}"); assert failed == [name for name, _ in checks]


def case(name):
    return name, lambda: t.test_formula_case(next(c for c in t.CASES["cases"] if c["id"] == name), folder)


def f1(model):
    for kind in ("gift_card", "certificate"):
        body, enough = fact(model, f"short_{kind}")["derivation_rule"], fact(model, f"enough_{kind}")["derivation_rule"]
        body["body"], body["where"] = enough["body"], [enough["where"][0], {**enough["where"][1], "operator": ">"}]
        del body["negate"]


def f3(model):
    keyed = rule(model, "keyed_unflown"); keyed["consequent"] = keyed["consequent"]["any_of"][0]


def f4(model):
    never = rule(model, "never_seen_flown"); never["consequent"]["comparison"]["right"] = "ignored"


caught("F1 missing method excused", f1, [case("a10_balance_only_in_older_lookup"), case("a11_balance_only_in_older_lookup")])
caught("F2 flight number only", lambda m: None, [("other date", lambda: t.test_same_flight_number_on_another_date_is_another_flight(folder))],
       lambda flights: json.dumps([leg["flight"] for leg in flights]))
caught("F3 every old itinerary", f3, [("replaced", lambda: t.test_replaced_flights_need_their_own_check(folder)), case("policy_replaced_only_new_checked")])
caught("F4 newer evidence ignored", f4, [("flown since", lambda: t.test_later_flown_evidence_wins(folder)), case("policy_flown_since")])
