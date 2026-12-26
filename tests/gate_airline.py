"""The part of the airline policy that trace rules can express, as a GND policy.

The rule names are those of ``fixtures/trace_policy``, where the sources are
credited. ``UNSUPPORTED`` says for every other mandatory rule why it is missing.
"""
from __future__ import annotations

import json

from gate_model import MODEL_ID, atom, operation, relation, replaces, said

R = {"reservation": "$reservation"}
UNSUPPORTED = {
    "about a reservation that the call does not name": ["a01", "a03", "a16", "a17", "a22", "a23", "a24"],
    "one of several grounds is enough": ["a02", "a04", "a08", "a15", "a18", "covered_eligibility", "seen_unflown_first"],
    "about every element of a list, a sum or a count": ["a07", "a09", "a10", "a11", "a12", "a13", "a14", "payments_known"],
    "compares numbers from an earlier answer": ["a05"],
    "can be written, but the tools below do not report the number of passengers yet": ["a06"],
    "a duty that starts from an answer, not from a call": ["flown_then_transfer"]}


def looked_up(name, op, earlier="get_reservation_details", match=None, **more):
    return {"id": name, "type": "requires-earlier", "when": {"op": op}, "invalidated_by": [], "modality": "alethic",
            "earlier": {"op": earlier, "match": match or R, **more}, **said(name)}


def seen_flown(name, earlier):
    """Any earlier answer that a flight of the reservation was flown forbids the cancellation, also after a change
    of flights (the owner's ruling)."""
    return {"id": name, "type": "forbids-earlier", "when": {"op": "cancel_reservation"}, "modality": "alethic",
            "earlier": {"op": earlier, "match": R, "result": {"unflown": False}}, **said(name)}


#: One rule of the policy that takes two trace rules, because two tools can show a flown flight.
SAME_RULE = {"never_seen_flown_lookup": "never_seen_flown"}
RULES = [
    looked_up("a19", "cancel_reservation"),
    looked_up("a20_flights", "update_reservation_flights"),
    looked_up("a20_bags", "update_reservation_baggages"),
    looked_up("a20_passengers", "update_reservation_passengers"),
    looked_up("a21", "book_reservation", "get_user_details", {"user": "$user"}),
    looked_up("keyed_unflown", "cancel_reservation", "check_no_flown", result={"unflown": True},
              current=[atom("reservation_has_itinerary", **R, itinerary="$result.itinerary")]),
    seen_flown("never_seen_flown", "check_no_flown"),
    seen_flown("never_seen_flown_lookup", "get_reservation_details")]


def documents(itineraries):
    """The model, and starting facts with the itinerary of each reservation."""
    kinds = {"reservation": ("Reservation", "String"), "itinerary": ("Itinerary", "String"), "user": ("User", "String"),
             "flight": ("Flight", "String"), "word": ("Word", "String"), "yes_or_no": ("YesOrNo", "Boolean")}
    one = {"reservation": "reservation"}
    operations = [
        operation("get_user_details", {"user": "user"}, results=[("tier", "word")]),
        operation("get_reservation_details", one, results=[("itinerary", "itinerary"), ("unflown", "yes_or_no")]),
        operation("check_no_flown", one, results=[("itinerary", "itinerary"), ("unflown", "yes_or_no")]),
        operation("book_reservation", {"user": "user"}, results=[("note", "word")]),
        operation("get_flight_status", {"flight": "flight"}, results=[("status", "word")]),
        operation("update_reservation_flights", {**one, "itinerary": "itinerary"},
                  replaces("reservation_has_itinerary", {"itinerary": "$itinerary"})),
        operation("update_reservation_baggages", one, results=[("note", "word")]),
        operation("update_reservation_passengers", one, results=[("note", "word")]),
        operation("cancel_reservation", one, results=[("note", "word")]),
        operation("send_certificate", {"user": "user"}, results=[("note", "word")]),
        operation("transfer_to_human_agents", {"summary": "word"}, results=[("note", "word")])]
    model = {"version": 7, "model_id": MODEL_ID,
             "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
             "object_types": [{"id": key, "name": name, "kind": "value", "primitive": kind}
                              for key, (name, kind) in kinds.items()],
             "fact_types": [relation("reservation_has_itinerary", "{Reservation} has {Itinerary}",
                                     ("reservation", "reservation"), ("itinerary", "itinerary"))],
             "constraints": [], "operations": operations, "trace_rules": RULES}
    rows = [{"reservation": name, "itinerary": value} for name, value in itineraries.items()]
    return model, {"population": {"model": "airline", "model_id": MODEL_ID, "source": "fixture",
                                  "covers": ["reservation_has_itinerary"]},
                   "facts": {"reservation_has_itinerary": rows}}


def history(facts):
    """The calls of one case of ``trace_policy`` in step order: (step, relation, operation, arguments, answer)."""
    answers = {row[0]: row[1] == "yes" for row in facts["flown_result"]}
    seen = {}
    for step, reservation, flights in sorted(facts["itinerary_seen"]):
        seen.setdefault(reservation, []).append((step, flights))

    def now(reservation, step):
        return next((flights for at, flights in reversed(seen.get(reservation, [])) if at < step), "unknown")

    def one(reservation):
        return {"reservation": reservation}
    lookups = {(row[0], row[1]) for row in facts["lookup"]}
    note = {"note": "done"}
    calls = [(row[0], "profile", "get_user_details", {"user": row[1]}, {"tier": row[2]}) for row in facts["profile"]]
    shown = {(row[0], row[1]): (row[2], row[3] == "yes") for row in facts["seen_unflown"]}
    replaced = {(row[0], row[1]) for row in facts["itinerary_seen"]} - lookups
    if any(not shown[key][1] for key in replaced & shown.keys()):
        raise ValueError("here a change of flights cannot also report a flown flight")
    calls += [(row[0], "lookup", "get_reservation_details", one(row[1]),
               {"itinerary": row[2], **({"unflown": shown[row[0], row[1]][1]} if (row[0], row[1]) in shown else {})})
              for row in facts["lookup"]]
    known = lookups | replaced | {(row[0], row[1]) for row in facts["flown_check"]}
    calls += [(step, "seen_unflown", "get_reservation_details", one(name), {"itinerary": flights, "unflown": unflown})
              for (step, name), (flights, unflown) in shown.items() if (step, name) not in known]
    calls += [(step, "itinerary_seen", "update_reservation_flights", {**one(name), "itinerary": flights}, None)
              for step, name, flights in facts["itinerary_seen"] if (step, name) not in lookups]
    calls += [(row[0], "flown_check", "check_no_flown", one(row[1]),
               {"itinerary": row[2], **({"unflown": answers[row[0]]} if row[0] in answers else {})})
              for row in facts["flown_check"]]
    calls += [(row[0], "book", "book_reservation", {"user": row[1]}, note) for row in facts["book"]]
    calls += [(row[0], "flight_status", "get_flight_status", {"flight": row[1]}, {"status": row[2]})
              for row in facts["flight_status"]]
    calls += [(row[0], "update_flights", "update_reservation_flights", {**one(row[1]), "itinerary": now(row[1], row[0])}, None)
              for row in facts["update_flights"]]
    for name, op in (("update_bags", "update_reservation_baggages"), ("update_passengers", "update_reservation_passengers"),
                     ("cancel", "cancel_reservation")):
        calls += [(row[0], name, op, one(row[1]), note) for row in facts[name]]
    calls += [(row[0], "certificate", "send_certificate", {"user": row[1]}, note) for row in facts["certificate"]]
    calls += [(row[0], "transfer", "transfer_to_human_agents", {"summary": "please help"}, note) for row in facts["transfer"]]
    return sorted(calls, key=lambda call: call[0]), {name: rows[0][1] for name, rows in seen.items()}


# --- recorded sessions of τ²-bench --------------------------------------------- #

TODAY = "2024-05-15"  # the policy's "current time" is May 15, 2024
WRITES = {"book_reservation", "update_reservation_flights", "update_reservation_baggages", "update_reservation_passengers",
          "cancel_reservation", "send_certificate"}
OTHER_TOOLS = ("search_direct_flight", "search_onestop_flight", "calculate", "list_all_airports")


def recorded_documents(itineraries):
    """The same policy for the tools of the recordings. There a reservation lookup also shows whether a flight has flown."""
    model, population = documents(itineraries)
    tools = {row["id"]: row for row in model["operations"]}
    del tools["check_no_flown"]
    model["operations"] = [*tools.values(), *(operation(name, {"request": "word"}) for name in OTHER_TOOLS)]
    model["trace_rules"] = [
        *({**rule, "earlier": {**rule["earlier"], "op": "get_reservation_details"}} if rule["id"] == "keyed_unflown" else rule
          for rule in RULES if rule["id"] != "never_seen_flown"),  # its tool is not in the recordings
        looked_up("a15_user", "send_certificate", "get_user_details", {"user": "$user"})]
    return model, population


def itinerary(flights):
    return " ".join(f"{leg['flight_number']}/{leg['date']}" for leg in flights)


def recorded_calls(simulation):
    """The calls of one recording: (operation, arguments, answer), where the answer is None if the tool refused."""
    answers = {message["id"]: message for message in simulation["messages"] if message["role"] == "tool"}
    for message in simulation["messages"]:
        for call in (message.get("tool_calls") or []) if message["role"] == "assistant" else []:
            op, given, answer = call["name"], call["arguments"], answers[call["id"]]
            if "reservation_id" in given:
                arguments = {"reservation": given["reservation_id"]}
                if op == "update_reservation_flights":
                    arguments["itinerary"] = itinerary(given["flights"])
            elif op in ("get_user_details", "book_reservation", "send_certificate"):
                arguments = {"user": given["user_id"]}
            elif op == "get_flight_status":
                arguments = {"flight": given["flight_number"]}
            else:
                arguments = {"summary" if op == "transfer_to_human_agents" else "request": json.dumps(given, sort_keys=True)}
            result = {}
            if op == "get_reservation_details" and not answer["error"]:
                flights = json.loads(answer["content"])["flights"]
                first = min(leg["date"] for leg in flights)
                result = {"itinerary": itinerary(flights), **({} if first == TODAY else {"unflown": first > TODAY})}
            yield op, arguments, None if answer["error"] else result
