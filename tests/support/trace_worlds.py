"""A second meaning for trace rules, by brute force.

It lists every history that a call log allows: each unsettled call happened or did not, each call took effect
at some moment between its ``call`` and its settling, each missing result had some value, each uncovered fact
held or did not, and a partial history may hide one more call. A rule is then simply true or false in each.
Written from ``trace-interface.md``; it shares no code with ``gnd.trace_rules``."""
from __future__ import annotations

import operator
from itertools import permutations, product

FLIGHTS = ("F01", "F02", "F09")
VALUES = {"flight": (*FLIGHTS, None), "flown": (True, False), "flown_flights": ((), ("F01",)), "seats": (1, 2, 3)}
COMPARE = {"!=": operator.ne, "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def calls_until(events, last):
    """What the first ``last`` events say about each call."""
    calls = {}
    for number, event in enumerate(events[:last], start=1):
        if event["event"] == "call":
            calls[event["call_id"]] = {**event, "sent": number, "settled": None, "status": "running", "result": {}}
        elif event["event"] == "outcome":
            call = calls[event["call_id"]]
            call["status"], call["result"] = event["status"], event.get("result", {})
            if event["status"] != "unknown":
                call["settled"] = number
        else:
            break  # the end is final: what is said later changes no answer
    return list(calls.values())


def orders(calls, last):
    """Every order in which the calls can have taken effect up to event ``last``."""
    options = []
    for call in calls:
        if call["status"] == "failed":
            options.append([None])
        elif call["settled"] is not None:
            options.append(list(range(call["sent"], call["settled"])))
        else:
            options.append([None, *range(call["sent"], last)])
    for slots in product(*options):
        by_slot = {}
        for call, slot in zip(calls, slots, strict=True):
            if slot is not None:
                by_slot.setdefault(slot, []).append(call)
        for parts in product(*(permutations(by_slot[slot]) for slot in sorted(by_slot))):
            yield [call for part in parts for call in part]


def value(term, trigger, source=None):
    if isinstance(term, str) and term.startswith("$result."):
        return source["result"][term[len("$result."):]]
    return trigger["bindings"][term[1:]] if isinstance(term, str) and term.startswith("$") else term


def matches(part, call, trigger):
    if part["op"] != call["op"] or any(call["bindings"][k] != value(v, trigger) for k, v in part["match"].items()):
        return False
    for name, term in part.get("result", {}).items():
        given = call["result"][name]
        if isinstance(term, dict) and "operator" in term:
            if given is None:
                raise NotImplementedError("a null answer cannot be compared, so no world is simply true or false")
            if not COMPARE[term["operator"]](given, value(term["right"], trigger)):
                return False
        elif isinstance(term, dict):
            if (len(given) == 0) != term["empty"]:
                return False
        elif given is None or given != value(term, trigger):
            return False
    return True


def step(state, call, operations):
    """``state`` is a set of (fact type, ((role, value), ...)) after ``call``."""
    def ground(atom):
        return atom["fact_type"], {role: value(term, call) for role, term in atom["bind"].items()}

    effects = operations[call["op"]]["effects"]
    gone = [ground(effect["retract"]) for effect in effects if "retract" in effect]
    new = [ground(effect["assert"]) for effect in effects if "assert" in effect]
    kept = {(kind, roles) for kind, roles in state
            if not any(kind == other and bound.items() <= dict(roles).items() for other, bound in gone)}
    return kept | {(kind, tuple(sorted(roles.items()))) for kind, roles in new}


def holds(atoms, state, trigger, source):
    for atom in atoms:
        bound = {role: value(term, trigger, source) for role, term in atom["bind"].items()}
        if None in bound.values() or not any(
                kind == atom["fact_type"] and bound.items() <= dict(roles).items() for kind, roles in state):
            return False
    return True


def fields(rule):
    """The result fields that the rule reads."""
    names = set().union(*(fields(alternative) for alternative in rule.get("any_of", [])))
    for part in [rule, *(rule[k] for k in ("earlier", "later") if k in rule)]:
        names |= set(part.get("result", {}))
        names |= {term[len("$result."):] for atom in part.get("current", []) for term in atom["bind"].values()
                  if isinstance(term, str) and term.startswith("$result.")}
    return names


def answers(rule, finding, events, start, covered, operations, *, partial):
    """The set of truth values of one finding over all worlds, and the calls that are a witness in every world."""
    sent = {event["call_id"]: number for number, event in enumerate(events, start=1) if event["event"] == "call"}
    about = finding["about"]
    if rule["type"] in ("requires-earlier", "forbids-earlier"):
        last = sent[about]
    elif rule["type"] == "result-matches-state":
        last = max(n for n, event in enumerate(events, start=1) if event.get("call_id") == about)
    else:
        last = len(events)
    calls = calls_until(events, last)
    trigger = next(call for call in calls if call["call_id"] == about)
    if rule["type"] in ("requires-earlier", "forbids-earlier"):
        calls.remove(trigger)
    here = trigger["bindings"]["reservation"]
    bodies = [rule, *rule.get("any_of", [])]
    atoms = [atom for body in bodies for part in (body, body.get("earlier", {})) for atom in part.get("current", [])]
    places = (here,)
    named = [part["match"].get("reservation") for body in bodies for key in ("invalidated_by", "released_by")
             for part in body.get(key, [])]
    if {*(atom["bind"].get("reservation") for atom in atoms), *named} <= {"$reservation"}:
        calls = [call for call in calls if call["bindings"]["reservation"] == here]
    else:
        places = ("R01", "R02")
    hidden = [None]
    if partial:
        hidden += [{"call_id": "hidden", "op": op, "sent": 0, "settled": None, "status": "running", "result": {},
                    "bindings": {"reservation": here, "flight": flight}}
                   for op in operations for flight in FLIGHTS]
    unclaimed = [(kind, (("flight", flight), ("reservation", place))) for kind in ("reservation_has_flight",)
                 if kind not in covered for flight in FLIGHTS for place in places]
    starts = [start | {fact for fact, there in zip(unclaimed, chosen, strict=True) if there}
              for chosen in product((False, True), repeat=len(unclaimed))]
    needed = fields(rule)
    truths, always = set(), None
    for extra in hidden:
        world = calls + ([extra] if extra else [])
        gaps = [(call, name) for call in world if call["status"] != "failed"
                for name in sorted(needed & {row["name"] for row in operations[call["op"]].get("results", [])})
                if name not in call["result"]]
        for filling in product(*(VALUES[name] for _, name in gaps)):
            for (call, name), given in zip(gaps, filling, strict=True):
                call["result"][name] = given
            for order in orders(world, last):
                for state in starts:
                    seen = witnesses(rule, trigger, order, state, operations)
                    truths.add(bool(seen))
                    always = seen if always is None else always & seen
        for call, name in gaps:
            del call["result"][name]
    return truths, always


def witnesses(rule, trigger, order, state, operations):
    """The calls that satisfy the rule in one world, empty if it is broken."""
    if "any_of" in rule:
        return set().union(*(witnesses({**alternative, "type": rule["type"]}, trigger, order, state, operations)
                             for alternative in rule["any_of"]))
    if rule["type"] == "result-matches-state":
        for call in order:
            if call is trigger:
                return {"state"} if holds(rule["current"], state, trigger, trigger) else set()
            state = step(state, call, operations)
        raise AssertionError("the trigger is in every order")
    if rule["type"] == "requires-later":
        after = order[order.index(trigger) + 1:]
        return {call["call_id"] for call in after
                if any(matches(part, call, trigger) for part in (rule["later"], *rule["released_by"]))}
    if rule["type"] == "forbids-earlier":
        return set() if any(matches(rule["earlier"], call, trigger) for call in order) else {"no such call"}
    for call in order:
        state = step(state, call, operations)
    part = rule["earlier"]
    return {call["call_id"] for at, call in enumerate(order)
            if matches(part, call, trigger)
            and not any(matches(end, later, trigger) for end in rule["invalidated_by"] for later in order[at + 1:])
            and holds(part.get("current", []), state, trigger, call)}
