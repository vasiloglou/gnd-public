"""Judge trace rules, one event at a time.

``TraceSession`` is the only evaluator: a whole log, a live session and a
proposed call all go through it. The meaning of every verdict is in section 3 of
``trace-interface.md`` (milestone 21) and in ``representation-format.md``.

Truth has three values here: True, False, and None for unknown. False decides a
conjunction whatever else is unknown, and True decides a disjunction.
"""
from __future__ import annotations

import heapq
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Any

from gnd import patterns
from gnd.checking_service import _resolve_population
from gnd.documents import Model
from gnd.exact_numbers import normalized
from gnd.model._trace import ORDERED, TraceModel, variable
from gnd.model_index import ModelIndex
from gnd.population import Population
from gnd.semantic_ir import Scalar
from gnd.semantic_spec import scalar_order
from gnd.trace_log import Call, CallLog, refuse_unsupported
from gnd.universe import resolve_primitive
from gnd.values import canonical_scalar, identity_key

DEFAULT_MAX_WORK = 1_000_000
HISTORIES = ("complete", "partial")
#: The rules whose answer is fixed when the call is sent.
AT_CALL = ("requires-earlier", "forbids-earlier")

Entry = dict[str, Any]
_ABSENT = object()


class _OutOfWorkError(Exception):
    """``max_work`` ran out."""


@dataclass(slots=True)
class _Why:
    """What an unknown answer rests on: reasons in the order they are named, calls, and what to look up."""

    reasons: list[str] = field(default_factory=list)
    calls: list[Call] = field(default_factory=list)
    missing: list[Entry] = field(default_factory=list)

    def add(self, reason: str, calls: Iterable[Call] = (), missing: Iterable[Entry] = ()) -> None:
        self.reasons.append(reason)
        self.calls.extend(calls)
        self.missing.extend(missing)

    def join(self, other: _Why) -> None:
        self.reasons.extend(other.reasons)
        self.calls.extend(other.calls)
        self.missing.extend(other.missing)

    def unsettled(self, call: Call) -> None:
        self.add("trace:unsettled-call", [call], [{"call_id": call.call_id}])


def _after(later: Call, earlier: Call) -> bool:
    """Whether ``later`` was sent after ``earlier`` was settled."""
    return earlier.settled_at is not None and later.event is not None and later.event > earlier.settled_at


# --- facts --------------------------------------------------------------------- #


class _Facts:
    """Which facts hold, as far as the population and the calls so far tell."""

    def __init__(self, model: Model, pre: Population, spend: Callable[[], None]) -> None:
        self.covered = set(pre.covers or [])
        self.spend = spend
        index = ModelIndex.for_model(model)
        self.roles = index.fact_type_roles()
        self.kinds = {
            fact_type: {role: str(resolve_primitive(object_type, model)) for role, object_type in roles.items()}
            for fact_type, roles in index.role_object_types().items()}
        self.start: dict[tuple[str, Any, Any], list[dict[str, Any]]] = defaultdict(list)
        self.listed: dict[str, set[Any]] = defaultdict(set)
        self.writes: dict[tuple[str, Any, Any], list[Call]] = defaultdict(list)
        for fact_type, facts in pre.facts.items():
            for fact in map(dict, facts):
                self.listed[fact_type].add(_key(fact))
                for place in _places(fact):
                    self.start[fact_type, *place].append(fact)

    def ground(self, fact_type: str, roles: Mapping[str, Any]) -> dict[str, Any]:
        """``roles`` with every decimal and rational written as a loaded population writes it."""
        return {role: normalized(self.kinds[fact_type][role], value) for role, value in roles.items()}

    def changes(self, call: Call) -> Iterator[tuple[str, str, dict[str, Any]]]:
        for effect in call.operation.get("effects") or []:
            for kind in ("retract", "assert"):
                if kind in effect:
                    fact_type, roles = patterns.ground_atom(effect[kind], call.bindings)
                    yield kind, fact_type, self.ground(fact_type, roles)

    def wrote(self, call: Call) -> None:
        """Index a call by every fact it could change."""
        places = {(fact_type, *place): None for _, fact_type, roles in self.changes(call)
                  for place in [*_places(roles), *((role, _ABSENT) for role in self.roles[fact_type] - set(roles))]}
        for place in places:
            self.writes[place].append(call)

    def _touching(self, fact_type: str, roles: Mapping[str, Any]) -> Iterator[Call]:
        """The calls that could change a matching fact, latest first. One role narrows them down: the rarest."""
        def named(place: tuple[Any, Any]) -> list[list[Call]]:
            return [self.writes.get((fact_type, *key), []) for key in (place, (place[0], _ABSENT))]

        latest = heapq.merge(*map(reversed, min(map(named, _places(roles)), key=lambda found: sum(map(len, found)))),
                             key=lambda call: -(call.event or 0))
        previous = None
        for call in latest:
            if call is not previous:
                previous = call
                yield call

    def _starting(self, fact_type: str, roles: dict[str, Any]) -> Iterator[dict[str, Any]]:
        """The matching facts of the population."""
        for fact in min((self.start.get((fact_type, *place), []) for place in _places(roles)), key=len):
            self.spend()
            if patterns.matches(fact, roles, identity=identity_key):
                yield fact

    def matching(self, fact_type: str, roles: dict[str, Any], before: int,
                 trigger: Call) -> Iterator[tuple[dict[str, Any] | None, bool | None, list[Call]]]:
        """Every matching fact that held just before event ``before`` or might have, and the calls behind that.

        A fact of None stands for the facts that nobody listed, when the population does not cover the type."""
        covered = fact_type in self.covered
        candidates: dict[Any, dict[str, Any]] = {}
        if len(roles) < len(self.roles[fact_type]):
            candidates = {_key(fact): fact for fact in self._starting(fact_type, roles)}
            for call in self._touching(fact_type, roles):
                self.spend()
                for kind, changed, bound in self.changes(call):
                    if kind == "assert" and changed == fact_type and patterns.matches(
                            bound, roles, identity=identity_key):
                        candidates.setdefault(_key(bound), bound)
        if not covered or len(roles) == len(self.roles[fact_type]):
            candidates[_key(roles)] = roles
        for key, fact in candidates.items():
            listed = key in self.listed[fact_type]
            held, calls = self._one(fact_type, fact, True if listed else False if covered else None, trigger, before)
            if held is not False:
                yield fact if len(fact) == len(self.roles[fact_type]) else None, held, calls

    def holds(self, fact_type: str, roles: dict[str, Any], before: int, trigger: Call,
              why: _Why) -> tuple[bool | None, list[Call]]:
        """Whether a matching fact held just before event ``before``, and on a yes the calls that wrote it."""
        unknown: list[Call] = []
        answer: bool | None = False
        for _, held, calls in self.matching(fact_type, roles, before, trigger):
            if held:
                return True, calls
            answer = None
            unknown.extend(calls)
        if answer is None:
            why.add("trace:state-unknown", unknown, [{"call_id": c.call_id} for c in unknown if not c.settled])
            if fact_type not in self.covered:
                why.missing.append({"fact_type": fact_type})
        return answer, []

    def _one(self, fact_type: str, fact: dict[str, Any], base: bool | None, trigger: Call,
             before: int) -> tuple[bool | None, list[Call]]:
        """One fact. Known when every order and outcome the log allows gives the same answer."""
        certain: list[tuple[Call, bool]] = []
        possible: list[tuple[Call, bool]] = []
        for call in self._touching(fact_type, fact):
            self.spend()
            if call is trigger or call.status == "failed":
                continue
            value = self._leaves(call, fact_type, fact)
            if value is None:
                continue
            if call.status == "succeeded" and call.settled_at is not None and call.settled_at < before:
                if not any(_after(newer, call) for newer, _ in certain):
                    certain.append((call, value))
                if call.quiet:
                    break  # everything older was settled before this call, so it is overwritten
            else:
                possible.append((call, value))
        settled = {value for _, value in certain} or {base}
        if len(settled) > 1:
            return None, [call for call, _ in certain + possible]
        answer = settled.pop()
        doubtful = [call for call, value in possible if value is not answer]
        if answer is None or doubtful:
            return None, doubtful
        return answer, [call for call, _ in certain] if answer else []

    def _leaves(self, call: Call, fact_type: str, fact: dict[str, Any]) -> bool | None:
        """Whether the fact holds after this call; None when the call does not touch it."""
        found = {kind for kind, changed, roles in self.changes(call)
                 if changed == fact_type and patterns.matches(fact, roles, identity=identity_key)}
        return True if "assert" in found else False if found else None


def _places(roles: Mapping[str, Any]) -> list[tuple[Any, Any]]:
    """The keys that find a fact: one for each role, and one that finds every fact of the type."""
    return [(None, None), *((role, identity_key(value)) for role, value in roles.items())]


def _key(fact: Mapping[str, Any]) -> tuple[Any, ...]:
    return tuple(sorted((role, identity_key(value)) for role, value in fact.items()))


# --- one session ------------------------------------------------------------------ #


@dataclass(slots=True)
class _Obligation:
    rule: dict[str, Any]
    trigger: Call


def check_max_work(value: Any) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("max_work must be a whole number, 0 or more")


class TraceSession:
    """The trace rules of one session. It gives answers, not permissions, and it is not thread-safe."""

    def __init__(self, policy: TraceModel, pre: Population, *, session_id: str, history: str = "complete",
                 max_work: int = DEFAULT_MAX_WORK) -> None:
        if not isinstance(policy, TraceModel):
            raise TypeError("policy must be a TraceModel; see gnd.trace.load_trace_model")
        if not isinstance(pre, Population):
            raise TypeError("pre must be a Population; see gnd.trace.load_trace_population")
        if not isinstance(session_id, str) or not session_id:
            raise ValueError("session_id must be a text that is not empty")
        if history not in HISTORIES:
            raise ValueError("history must be 'complete' or 'partial'")
        check_max_work(max_work)
        model = policy._model
        refuse_unsupported(model)
        _resolve_population(pre, model=model, name="pre")
        self._log = CallLog(model, session_id, history)
        self._facts = _Facts(model, pre, self._spend)
        self._rules = [_one_spelling(rule, self._log, self._facts) for rule in policy._rules]
        self._rank = {str(rule["id"]): number for number, rule in enumerate(self._rules)}
        self._left, self._out_of_work = max_work, False
        self._findings: list[Entry] = []
        self._not_applicable: list[tuple[str, str]] = []
        self._open: dict[tuple[str, str], _Obligation] = {}
        #: Open ``requires-later`` obligations by rule, by the part that ends them and by the object it names.
        self._waiting: dict[Any, dict[str, _Obligation]] = defaultdict(dict)
        #: Calls by operation and by the arguments that some rule compares.
        self._calls: dict[Any, list[Call]] = defaultdict(list)
        self._compared: dict[str, set[tuple[str, ...]]] = defaultdict(lambda: {()})
        for rule in self._rules:
            for part in _parts(rule):
                self._compared[part["op"]].add(tuple(sorted(part["match"])))
        self._judges: dict[str, Callable[[dict[str, Any], Call], Entry]] = {
            "requires-earlier": self._judge_earlier,
            "forbids-earlier": self._judge_forbidden,
            "result-matches-state": self._judge_state,
            "requires-later": self._judge_later_at_end,
        }

    # public

    @property
    def pending(self) -> list[Entry]:
        """What is outstanding now."""
        return self._ordered([_pending(o.rule, o.trigger) for o in self._open.values()])

    def preview(self, proposed: Mapping[str, Any]) -> dict[str, list[Entry]]:
        """The answers about a call that has not been sent. Nothing is recorded."""
        call, left = self._log.propose(proposed), (self._left, self._out_of_work)
        try:
            return self._preview(call)
        finally:
            self._left, self._out_of_work = left

    def record(self, event: Mapping[str, Any]) -> dict[str, list[Entry]]:
        """Take one event and return what it decided. A refused event changes nothing."""
        found, skipped = len(self._findings), len(self._not_applicable)
        call = self._log.record(event)
        self._judge(call)
        return {
            "findings": self._ordered(self._findings[found:]),
            "pending": [_pending(rule, call) for rule in self._rules
                        if call is not None and (str(rule["id"]), call.call_id) in self._open],
            "not_applicable": _by_call(self._not_applicable[skipped:]),
        }

    # events

    def _take(self, event: Mapping[str, Any]) -> None:
        """An event that ``read_log`` already checked."""
        self._judge(self._log.apply(event))

    def _judge(self, call: Call | None) -> None:
        """``call`` is None at an end."""
        if call is None:
            self._finish()
        elif call.status == "running":
            self._sent(call)
        elif call.settled and self._log.end is None:
            self._settled(call)
        if self._out_of_work:
            self._give_up()

    def _sent(self, call: Call) -> None:
        for rule in self._rules:
            if not _applies(rule, call):
                self._not_applicable.append((call.call_id, str(rule["id"])))
            elif rule["type"] in AT_CALL:
                self._findings.append(self._decide(rule, call))
            else:
                self._open[str(rule["id"]), call.call_id] = obligation = _Obligation(rule, call)
                if rule["type"] == "requires-later":
                    for key in _waits(rule, call):
                        self._waiting[key][call.call_id] = obligation
        self._facts.wrote(call)
        for names in self._compared.get(str(call.operation["id"]), ()):
            self._calls[_index(call, names, self._log)].append(call)

    def _settled(self, call: Call) -> None:
        for rule in self._rules:
            if rule["type"] in AT_CALL:
                continue
            key = (str(rule["id"]), call.call_id)
            if key in self._open and call.status == "failed":
                self._close(rule, call)
                self._not_applicable.append((call.call_id, key[0]))
            elif key in self._open and rule["type"] == "result-matches-state":
                del self._open[key]
                self._findings.append(self._decide(rule, call))
            if rule["type"] == "requires-later" and call.status == "succeeded":
                self._resolve(rule, call)

    def _close(self, rule: dict[str, Any], trigger: Call) -> None:
        del self._open[str(rule["id"]), trigger.call_id]
        for key in _waits(rule, trigger):
            self._waiting[key].pop(trigger.call_id, None)

    def _finish(self) -> None:
        for obligation in self._open.values():
            self._findings.append(self._decide(obligation.rule, obligation.trigger, at="end"))
        self._open.clear()

    def _give_up(self) -> None:
        """No work is left: every duty that waits for a later call stays undecided."""
        for rule, trigger in [(o.rule, o.trigger) for o in self._open.values()]:
            if rule["type"] == "requires-later" and trigger.status == "succeeded":
                self._close(rule, trigger)
                self._findings.append(_finding(rule, trigger, "outcome", _unknown(_Why(["trace:work-limit"]))))

    def _preview(self, call: Call) -> dict[str, list[Entry]]:
        findings, pending, skipped = [], [], []
        for rule in self._rules:
            if not _applies(rule, call):
                skipped.append((call.call_id, str(rule["id"])))
            elif rule["type"] in AT_CALL:
                findings.append(self._decide(rule, call))
            else:
                pending.append(_pending(rule, call))
        return {"findings": findings, "pending": pending, "not_applicable": _by_call(skipped)}

    # work and order

    def _spend(self) -> None:
        if self._left <= 0:
            self._out_of_work = True
            raise _OutOfWorkError
        self._left -= 1

    def _ordered(self, entries: list[Entry]) -> list[Entry]:
        def place(entry: Entry) -> tuple[float, int]:
            call = self._log.calls.get(entry["about"])
            return (call.event if call is not None and call.event else float("inf")), self._rank[entry["rule"]]
        return sorted(entries, key=place)

    def _decide(self, rule: dict[str, Any], call: Call, *, at: str | None = None) -> Entry:
        judged_at = at or ("call" if rule["type"] in AT_CALL else "outcome")
        try:
            self._spend()
            entry = self._judges[rule["type"]](rule, call)
        except _OutOfWorkError:
            entry = _unknown(_Why(["trace:work-limit"]))
        return _finding(rule, call, judged_at, entry)

    # requires-earlier

    def _judge_any(self, rule: dict[str, Any], trigger: Call) -> Entry:
        """Each alternative is judged alone. One pass is enough; a failure needs all of them to fail."""
        why, ruled_out = _Why(), []
        for alternative in rule["any_of"]:
            entry = self._judge_earlier(alternative, trigger)
            if entry["verdict"] == "pass":
                return entry
            if entry["verdict"] == "unchecked":
                why.add(entry["reason_code"], entry["evidence"], entry["missing"])
            ruled_out += entry["evidence"]
        return _unknown(why) if why.reasons else {"verdict": "fail", "cause": "no-alternative", "evidence": ruled_out}

    def _judge_earlier(self, rule: dict[str, Any], trigger: Call) -> Entry:
        """``rule`` is the rule or one of its alternatives."""
        if "any_of" in rule:
            return self._judge_any(rule, trigger)
        part = rule["earlier"]
        settled_for_good = not rule["invalidated_by"] and "current" not in part
        partial = self._log.history == "partial"
        maybe: _Why | None = None
        closest: tuple[int, str, list[Call]] | None = None
        for call in self._matching(part, trigger):
            self._spend()
            if call.status == "failed":
                continue
            why = _Why()
            miss = self._tests(rule, call, trigger, why)
            if miss is not None:
                closest = miss if closest is None or miss[0] > closest[0] else closest
            elif why.reasons:
                maybe = maybe or why
            elif partial and not settled_for_good:
                return _unknown(_Why(["trace:partial-history"], [call]))
            else:
                return {"verdict": "pass", "evidence": [call]}
        if maybe is not None and not (partial and not settled_for_good):
            return _unknown(maybe)
        if partial:
            return _unknown(_Why(["trace:partial-history"]))
        if closest is None:
            other = next((c for c in self._of(part["op"]) if c.status != "failed"), None)
            closest = (0, "other-object", [other]) if other is not None else (0, "absent", [])
        return {"verdict": "fail", "cause": closest[1], "evidence": closest[2]}

    def _tests(self, rule: dict[str, Any], call: Call, trigger: Call,
               why: _Why) -> tuple[int, str, list[Call]] | None:
        """How many tests this call certainly passed and the one that rules it out as a witness, or None if none does.
        ``why`` collects what is unknown."""
        part, passed = rule["earlier"], 1
        if call.status != "succeeded":
            why.unsettled(call)
        else:
            why.calls.append(call)
            doubt = _result(part, call, trigger)
            if doubt is None:
                return passed, "result-differs", [call]
            passed += not doubt.reasons
            why.join(doubt)
        doubts = len(why.reasons)
        ended = self._invalidated(rule, call, trigger, why)
        if ended is not None:
            return passed, "stale", [call, ended]
        passed += len(why.reasons) == doubts
        if "current" in part and self._current(
                part["current"], trigger, call, why, part)[0] is False:
            return passed, "not-current", [call]
        return None

    def _invalidated(self, rule: dict[str, Any], call: Call, trigger: Call, why: _Why) -> Call | None:
        """The latest call that certainly ended this evidence."""
        unsettled, overlapping = [], []
        ended: Call | None = None
        for part in rule["invalidated_by"]:
            for other in self._matching(part, trigger):
                self._spend()
                if other is call or other.status == "failed":
                    continue
                if (other.event or 0) < (call.event or 0) and call.quiet:
                    break  # everything older was settled before this call was sent
                if _after(call, other):
                    continue
                if not other.settled:
                    unsettled.append(other)
                elif _after(other, call):
                    ended = other if ended is None or (other.event or 0) > (ended.event or 0) else ended
                    break
                else:
                    overlapping.append(other)
        if ended is None:
            for other in unsettled:
                why.unsettled(other)
            if overlapping:
                why.add("trace:overlapping-calls", overlapping)
        return ended

    # forbids-earlier

    def _judge_forbidden(self, rule: dict[str, Any], trigger: Call) -> Entry:
        """One certain call is enough to fail. To pass, every call must be ruled out, so ``why`` collects all doubts."""
        part, why = rule["earlier"], _Why()
        for call in self._matching(part, trigger):
            self._spend()
            if call.status == "failed":
                continue
            if call.status != "succeeded":
                why.unsettled(call)
                continue
            doubt = _result(part, call, trigger)
            if doubt is None:
                continue
            if not doubt.reasons:
                return {"verdict": "fail", "cause": "forbidden", "evidence": [call]}
            why.join(doubt)
        if self._log.history == "partial":
            why.add("trace:partial-history")
        return _unknown(why) if why.reasons else {"verdict": "pass", "evidence": []}

    # result-matches-state

    def _judge_state(self, rule: dict[str, Any], trigger: Call) -> Entry:
        if not trigger.settled:
            return _unknown(_Why(["trace:unsettled-call"], [], [{"call_id": trigger.call_id}]))
        if self._log.history == "partial":
            return _unknown(_Why(["trace:partial-history"]))
        why = _Why()
        answer, writers = self._current(rule["current"], trigger, trigger, why)
        if answer is None:
            if why.reasons[0] == "trace:missing-result":  # the reason comes first, and it needs no other call
                why = _Why(why.reasons, [], [row for row in why.missing if row.keys() != {"call_id"}])
            return _unknown(why)
        if answer:
            return {"verdict": "pass", "evidence": writers}
        return {"verdict": "fail", "cause": "not-current", "evidence": []}

    def _current(self, atoms: list[dict[str, Any]], trigger: Call, source: Call, why: _Why,
                 wanted: Mapping[str, Any] | None = None) -> tuple[bool | None, list[Call]]:
        """Whether every atom held when ``trigger`` was sent, and the calls that wrote those facts.

        ``$result`` names a field of ``source``. ``wanted`` is the part of the rule that says what that result
        must be: a field that was not recorded can only have such a value."""
        answer: bool | None = True
        writers: list[Call] = []
        missing: list[Entry] = []
        unknown = _Why()
        given = {name: _value(term, trigger, None) for name, term in ((wanted or {}).get("result") or {}).items()
                 if not isinstance(term, Mapping)}
        before = trigger.event if trigger.event is not None else self._log.events + 1
        unfinished: list[tuple[str, dict[str, Any], dict[str, str]]] = []
        for atom in atoms:
            fact_type, roles, fields = str(atom["fact_type"]), {}, {}
            for role, term in atom["bind"].items():
                value = _value(term, trigger, source)
                if value is _ABSENT:
                    name = variable(term)[1]  # type: ignore[index]
                    if source.status == "succeeded":
                        missing.append({"call_id": source.call_id, "field": name})
                    if name not in given:
                        fields[role] = name
                        continue
                    value = given[name]
                roles[role] = value
            if any(value is None for value in roles.values()):
                return False, []  # a recorded null matches no fact
            roles = self._facts.ground(fact_type, roles)
            if fields:
                unfinished.append((fact_type, roles, fields))
                answer = None
                continue
            held, calls = self._facts.holds(fact_type, roles, before, trigger, unknown)
            if held is False:
                return False, []
            answer = None if held is None else answer
            writers.extend(calls)
        if unfinished and not self._fits(unfinished, before, trigger, unknown, wanted or {}):
            return False, []
        if missing:
            why.add("trace:missing-result", missing=missing)
        if unknown.reasons:
            why.add(unknown.reasons[0], unknown.calls)
        why.missing.extend(unknown.missing)
        return answer, writers

    def _fits(self, atoms: list[tuple[str, dict[str, Any], dict[str, str]]], before: int, trigger: Call,
              unknown: _Why, wanted: Mapping[str, Any]) -> bool:
        """Whether some value for each missing field could make all these atoms hold.

        ``unknown`` gets what the first such choice of facts rests on. An atom that only an unlisted fact can
        satisfy is looked at again at the end, when later atoms have chosen the values. Lists are ``(rest, last)``."""
        paths: list[tuple[int, dict[str, Any], Any, Any]] = [(0, {}, None, None)]
        while paths:
            done, chosen, again, doubts = paths.pop()
            self._spend()
            if done < len(atoms):
                atom, first = atoms[done], True
            elif again is not None:
                (again, atom), first = again, False
            else:
                while doubts is not None:
                    doubts, (fact_type, calls) = doubts
                    unknown.add("trace:state-unknown", calls, [{"call_id": c.call_id} for c in calls if not c.settled])
                    if fact_type not in self._facts.covered:
                        unknown.missing.append({"fact_type": fact_type})
                return True
            fact_type, roles, fields = atom
            bound = {**roles, **{role: chosen[name] for role, name in fields.items() if name in chosen}}
            if not first and len(bound) < len(roles) + len(fields):
                paths.append((done, chosen, again, doubts))  # still free, so some unlisted fact fits
                continue
            found = sorted(self._facts.matching(fact_type, bound, before, trigger), key=lambda row: row[1] is None)
            for fact, held, calls in reversed(found):  # the last path is taken first: a fact that surely held
                values = dict(chosen)
                if fact is not None and any(
                        identity_key(values.setdefault(name, fact[role])) != identity_key(fact[role])
                        or self._rules_out(wanted, name, fact_type, role, values[name], trigger)
                        for role, name in fields.items()):
                    continue
                paths.append((done + first, values, (again, atom) if fact is None and first else again,
                              doubts if held else (doubts, (fact_type, calls))))
        return False

    def _rules_out(self, wanted: Mapping[str, Any], name: str, fact_type: str, role: str, value: Any, trigger: Call) -> bool:
        """Whether an answer that agrees with this fact would certainly fail the comparison of the rule.
        If the field has another primitive than the role, one fact has several spellings as an answer."""
        return (str((wanted.get("primitives") or {}).get(name)) == self._facts.kinds[fact_type][role]
                and _agrees(wanted, name, value, trigger) is False)

    # requires-later

    def _resolve(self, rule: dict[str, Any], call: Call) -> None:
        """End every obligation of this rule that ``call`` discharges or releases."""
        for number, part in enumerate(_parts(rule)):
            if part["op"] != str(call.operation["id"]):
                continue
            named = tuple(_key_at(part, "parameters", name, call.bindings[name]) for name in sorted(part["match"]))
            for obligation in list(self._waiting.get((str(rule["id"]), number, named), {}).values()):
                trigger = obligation.trigger
                try:
                    self._spend()
                except _OutOfWorkError:
                    return  # _give_up closes it
                if (trigger is not call and trigger.status == "succeeded" and _after(call, trigger)
                        and (doubt := _result(part, call, trigger)) is not None and not doubt.reasons):
                    self._close(rule, trigger)
                    self._findings.append(_finding(rule, trigger, "outcome", {
                        "verdict": "pass", "evidence": [call],
                        "resolved_by": "released" if number else "discharged"}))

    def _judge_later_at_end(self, rule: dict[str, Any], trigger: Call) -> Entry:
        if self._log.end != "completed":
            reason = "trace:session-aborted" if self._log.end == "aborted" else "trace:budget-exhausted"
            return _unknown(_Why([reason]))
        if not trigger.settled:
            return _unknown(_Why(["trace:unsettled-call"], [], [{"call_id": trigger.call_id}]))
        maybe: tuple[Call, _Why] | None = None
        differs: Call | None = None
        for part in (rule["later"], *rule["released_by"]):
            for call in self._matching(part, trigger):
                self._spend()
                if (call.event or 0) < (trigger.event or 0) and trigger.quiet:
                    break  # everything older was settled before the trigger was sent
                if call is trigger or call.status == "failed" or _after(trigger, call):
                    continue
                doubt = _result(part, call, trigger) if call.settled else _Why()
                if doubt is None:
                    if part is rule["later"] and _after(call, trigger):
                        differs = differs or call
                    continue
                why = _Why()
                if not call.settled:
                    why.unsettled(call)
                elif not _after(call, trigger):
                    why.add("trace:overlapping-calls", [call])
                why.join(doubt)
                if maybe is None or (call.event or 0) > (maybe[0].event or 0):
                    maybe = call, why
                break
        if maybe is not None:
            return _unknown(maybe[1])
        if self._log.history == "partial":
            return _unknown(_Why(["trace:partial-history"]))
        if differs is not None:
            return {"verdict": "fail", "cause": "result-differs", "evidence": [differs]}
        other = next((c for c in self._of(rule["later"]["op"])
                      if c is not trigger and c.status == "succeeded" and _after(c, trigger)), None)
        return ({"verdict": "fail", "cause": "other-object", "evidence": [other]} if other is not None
                else {"verdict": "fail", "cause": "absent", "evidence": []})

    def _of(self, operation: str) -> Iterator[Call]:
        """The calls of one operation, latest first."""
        for call in reversed(self._calls.get((operation, (), ()), [])):
            self._spend()
            yield call

    def _matching(self, part: dict[str, Any], trigger: Call) -> Iterator[Call]:
        """The calls of this operation with the arguments the rule names, latest first."""
        names = tuple(sorted(part["match"]))
        return reversed(self._calls.get((part["op"], names, _wanted(part, trigger)), []))

    # the whole log

    def _report(self, planned: Call | None) -> dict[str, list[Entry]]:
        """``findings``, ``pending`` and ``not_applicable`` so far, with those of a proposed call."""
        more = self._preview(planned) if planned is not None else {"findings": [], "pending": [], "not_applicable": []}
        place = {call_id: number for number, call_id in enumerate(self._log.calls)}
        skipped = sorted(self._not_applicable, key=lambda row: (place[row[0]], self._rank[row[1]]))
        return {
            "findings": self._ordered(self._findings) + more["findings"],
            "pending": self.pending + more["pending"],
            "not_applicable": _by_call(skipped) + more["not_applicable"],
        }


# --- reading a rule ------------------------------------------------------------------ #


def _parts(rule: Mapping[str, Any]) -> Iterator[dict[str, Any]]:
    for key in ("earlier", "later"):
        if key in rule:
            yield rule[key]
    for key in ("invalidated_by", "released_by"):
        yield from rule.get(key) or []
    for alternative in rule.get("any_of") or []:
        yield from _parts(alternative)


def _one_spelling(rule: dict[str, Any], log: CallLog, facts: _Facts) -> dict[str, Any]:
    """The rule with every decimal and rational literal written as a loaded population writes it."""
    def part(value: dict[str, Any]) -> dict[str, Any]:
        made = dict(value)
        if "op" in value:
            made["exact"] = {kind: log.exact(kind, value["op"]) for kind in ("parameters", "results")}
            made["match"] = log.one_spelling("parameters", value["op"], value.get("match") or {})
            made["result"] = log.one_spelling("results", value["op"], value.get("result") or {})
            made["primitives"] = log.result_primitives(value["op"])
        if "current" in value:
            made["current"] = [{**atom, "bind": facts.ground(str(atom["fact_type"]), atom["bind"])}
                               for atom in value["current"]]
        return made

    def body(value: dict[str, Any]) -> dict[str, Any]:
        made = part(value)
        for key in ("when", "earlier", "later"):
            if key in value:
                made[key] = part(value[key])
        for key in ("invalidated_by", "released_by"):
            if key in value:
                made[key] = [part(row) for row in value[key]]
        if "any_of" in value:
            made["any_of"] = [body(row) for row in value["any_of"]]
        return made

    return body(rule)


def _key_at(part: Mapping[str, Any], kind: str, name: str, value: Any) -> Any:
    """The identity of ``value`` as this argument or result field of the part's operation."""
    return identity_key(normalized(part["exact"][kind].get(name), value))


def _index(call: Call, names: tuple[str, ...], log: CallLog) -> tuple[Any, ...]:
    operation = str(call.operation["id"])
    bindings = log.one_spelling("parameters", operation, call.bindings)
    return operation, names, tuple(identity_key(bindings[name]) for name in names)


def _applies(rule: Mapping[str, Any], call: Call) -> bool:
    when = rule["when"]
    return when["op"] == str(call.operation["id"]) and all(
        _key_at(when, "parameters", name, call.bindings[name]) == identity_key(value) for name, value in (when.get("match") or {}).items())


def _value(term: Any, trigger: Call, source: Call | None) -> Any:
    """The value of a term; ``_ABSENT`` for a result field that was not recorded."""
    found = variable(term)
    if found is None:
        return term
    kind, name = found
    if kind == "parameter":
        return trigger.bindings[name]
    return ((source.result if source is not None else None) or {}).get(name, _ABSENT)


def _wanted(part: Mapping[str, Any], trigger: Call) -> tuple[Any, ...]:
    """The object that ``part`` names, for this trigger."""
    return tuple(_key_at(part, "parameters", name, _value(part["match"][name], trigger, None))
                 for name in sorted(part["match"]))


def _waits(rule: Mapping[str, Any], trigger: Call) -> list[Any]:
    """Where an obligation waits: one key for each part that can end it. Part 0 discharges, the others release."""
    return [(str(rule["id"]), number, _wanted(part, trigger)) for number, part in enumerate(_parts(rule))]


def _result(part: Mapping[str, Any], call: Call, trigger: Call) -> _Why | None:
    """None if a recorded field differs from what the rule wants, else what is not known: nothing if it agrees."""
    unrecorded, unordered = [], False
    for name, term in (part.get("result") or {}).items():
        given = (call.result or {}).get(name, _ABSENT)
        if given is _ABSENT:
            unrecorded.append({"call_id": call.call_id, "field": name})
        elif isinstance(term, Mapping) and "operator" in term:
            answer = _agrees(part, name, given, trigger)
            if answer is False:
                return None
            unordered |= answer is None
        elif isinstance(term, Mapping):
            if (len(given) == 0) is not term["empty"]:
                return None
        elif given is None or _key_at(part, "results", name, given) != _key_at(
                part, "results", name, _value(term, trigger, None)):
            return None
    why = _Why()
    if unrecorded:
        why.add("trace:missing-result", [call], unrecorded)
    if unordered:
        why.add("trace:not-comparable", [call])
    return why


def _agrees(part: Mapping[str, Any], name: str, given: Any, trigger: Call) -> bool | None:
    """Whether the answer ``given`` passes the comparison that ``part`` makes for this field, if it makes one.
    None if a side is null, or if the two have no order, as two date-times of which only one has an offset."""
    term = (part.get("result") or {}).get(name)
    if not isinstance(term, Mapping) or "operator" not in term:
        return True
    right, primitive = _value(term["right"], trigger, None), part["primitives"][name]
    if given is None or right is None:
        return None
    if primitive not in ORDERED:  # then the operator is !=
        return bool(identity_key(given) != identity_key(right))
    pair = [canonical_scalar(value, primitive) for value in (given, right)]
    if not all(isinstance(value, Scalar) for value in pair):
        return None
    order = scalar_order(pair[0], pair[1])
    if order == -2:
        return None
    return {"!=": order != 0, "<": order < 0, "<=": order <= 0, ">": order > 0, ">=": order >= 0}[term["operator"]]


# --- entries ---------------------------------------------------------------------------- #


def _unknown(why: _Why) -> Entry:
    return {"verdict": "unchecked", "reason_code": why.reasons[0], "evidence": why.calls, "missing": why.missing}


def _pending(rule: Mapping[str, Any], call: Call) -> Entry:
    waiting = "trace:awaiting-later-call" if call.status == "succeeded" else "trace:awaiting-result"
    return {"rule": str(rule["id"]), "type": rule["type"], "about": call.call_id, "reason": waiting}


def _by_call(rows: list[tuple[str, str]]) -> list[Entry]:
    grouped: dict[str, list[str]] = {}
    for about, rule in rows:
        grouped.setdefault(about, []).append(rule)
    return [{"about": about, "rules": rules} for about, rules in grouped.items()]


def _finding(rule: Mapping[str, Any], about: Call, judged_at: str, entry: Entry) -> Entry:
    verdict = entry["verdict"]
    if verdict == "fail" and rule["modality"] == "deontic":
        verdict = "warning"
    calls = {call.call_id: call for call in entry["evidence"]}
    evidence = sorted(calls, key=lambda call_id: calls[call_id].event or 0)
    missing = sorted({tuple(sorted(row.items())): row for row in entry.get("missing", [])}.values(),
                     key=lambda row: (row.get("fact_type", ""), row.get("call_id", ""), row.get("field", "")))
    found = {
        "rule": str(rule["id"]), "type": rule["type"], "modality": rule["modality"], "about": about.call_id,
        "judged_at": judged_at, "verdict": verdict, "reason_code": entry.get("reason_code"),
        "cause": entry.get("cause"), "resolved_by": entry.get("resolved_by"),
        "evidence": evidence, "missing": missing,
    }
    return {**found, "message": _message(rule, found)}


_CAUSES = {
    "absent": "no such call",
    "other-object": "the call was about another object",
    "result-differs": "the call returned something else",
    "stale": "a later call ended this evidence",
    "not-current": "the state does not agree",
    "forbidden": "there was such a call",
    "no-alternative": "none of them holds",
}
_REASONS = {
    "trace:missing-result": "a result field was not recorded",
    "trace:unsettled-call": "a call may or may not have happened",
    "trace:overlapping-calls": "two calls overlap and their order is not known",
    "trace:state-unknown": "the facts are not known",
    "trace:partial-history": "calls may be missing from the log",
    "trace:session-aborted": "the session was aborted",
    "trace:budget-exhausted": "the session ran out of budget",
    "trace:not-comparable": "an answer cannot be compared",
    "trace:work-limit": "max_work ran out",
}


def _message(rule: Mapping[str, Any], found: Entry) -> str:
    """Names of operations only, never a value."""
    if rule["type"] == "requires-earlier":
        wanted = (f"needs one of {len(rule['any_of'])} earlier calls" if "any_of" in rule
                  else f"needs an earlier '{rule['earlier']['op']}'")
    elif rule["type"] == "forbids-earlier":
        wanted = f"must not follow such a '{rule['earlier']['op']}'"
    elif rule["type"] == "requires-later":
        wanted = f"needs a later '{rule['later']['op']}'"
    else:
        wanted = "must return what the state holds"
    if found["resolved_by"] == "released":
        detail = "released by a later call"
    elif found["verdict"] == "pass":
        detail = "satisfied"
    else:
        detail = _REASONS[found["reason_code"]] if found["reason_code"] else _CAUSES[found["cause"]]
    return f"'{rule['when']['op']}' {wanted}: {detail}"
