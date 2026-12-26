"""The one connection between the runtime gate and the checker of trace rules.

``gnd.gate`` asks here and nowhere else. Nothing is judged in this module: it
loads no file, fills in the fixed fields of a call log and passes the log on.
Two answers of the checker mean less than a gate needs, and ``judge`` says so
in the report: see ``_strict``.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from gnd import api
from gnd.documents import structured_derivation_ids
from gnd.model import TraceModel, dynamic_subject_is_functional
from gnd.model._trace import trace_rules_digest
from gnd.model_index import ModelIndex
from gnd.model_queries import named_fact_types, named_object_types
from gnd.population import Population
from gnd.trace import log_digest
from gnd.trace_log import asserted_inputs
from gnd.transition import (
    MAX_STEPS_BYTES,
    _touched_by,
    operations_digest,
    transition_model_identity,
)
from gnd.universe import _constraint_role_refs, _universe_types
from gnd.values import _content_digest

# Kinds of rule that read the facts and object types they name and nothing else. Any
# other kind, also a new one, is taken to range over every instance that plays its roles.
_READS_WHAT_IT_NAMES = frozenset({
    "uniqueness", "frequency", "exclusion", "subset", "equality", "ring", "value-comparison", "guarded", "textual",
    "value", "cardinality", "subtype-partition"})


def log_fits(header: dict[str, Any], events: list[dict[str, Any]]) -> bool:
    """Whether the written log can be read again, also after every call is settled and the session has ended.

    ``json.dumps`` escapes most, so no other way of writing the log is longer.
    A call without an outcome may still get two, unknown first and settled
    later, and an unknown one may get one. Their room is kept free.
    """
    to_come: dict[str, int] = {}
    for event in events:
        if event["event"] != "end":
            to_come[event["call_id"]] = {"call": 2, "unknown": 1}.get(event.get("status", "call"), 0)
    settling = sum(number * (len(json.dumps(name)) + 100) for name, number in to_come.items())
    return len(json.dumps({**header, "events": events})) + settling + 100 <= MAX_STEPS_BYTES


@dataclass(frozen=True, slots=True)
class Rule:
    type: str
    modality: str


@dataclass(frozen=True, slots=True)
class Operation:
    effects: bool
    preconditions: bool


class Checker:
    """One policy with its starting facts, as the gate needs them."""

    def __init__(self, policy: Any, population: Any) -> None:
        if not isinstance(policy, TraceModel) or not isinstance(population, Population):
            raise TypeError("the gate takes the results of load_trace_model and load_trace_population")
        self._policy, self._population = policy, population
        self._computed = set(structured_derivation_ids(policy._model))
        self._written = {row["id"]: _touched_by(row) for row in policy._model.operations or []}
        self._needs_a_player, self._unproved = self._players_needed(), self._unproved_changes()

    def _instance_places(self, kinds: set[Any]) -> set[str]:
        """Every fact type where an instance of one of these object types can appear."""
        model = self._policy._model
        types = {found for kind in kinds - {None} for found in _universe_types(str(kind), model)}
        return set(ModelIndex.for_model(model).facts_for_objects(types))

    def _players_needed(self) -> dict[str, frozenset[str] | None]:
        """The rules that somebody must fulfil, by their place in the model.

        Without a single fact in the relations that such a rule names, it is broken
        as soon as one of these fact types holds a fact. ``None``: it always is.
        """
        index, found = ModelIndex.for_model(self._policy._model), {}
        for place, rule, owner in index.iter_constraints_shared():
            if rule["type"] == "cardinality" and rule["scope"] == "role" and rule["bound"].get("min", 0) > 0:
                found[place] = None
            elif rule["type"] in ("mandatory", "mandatory-disjunctive") or (
                    rule["type"] == "exclusive-or" and all(len(roles) == 1 for roles in rule["role_seqs"])):
                kinds = {index.role_object_type(ref["fact_type"], ref["role"]) for ref in _constraint_role_refs(rule)}
                if "role" in rule and owner:
                    kinds.add(index.role_object_types()[str(owner["id"])][rule["role"]])
                found[place] = frozenset(self._instance_places(kinds))
        return found

    def _unproved_changes(self) -> dict[str, list[dict[str, Any]]]:
        """By operation: the rules about a change where only advice says that there is one old value."""
        model, found = self._policy._model, {}
        index = ModelIndex.for_model(model)
        firm = [(rule, owner["id"]) for _, rule, owner in index.iter_constraints_shared()
                if owner and rule["modality"] == "alethic"]
        fact_types = [{**row, "constraints": [rule for rule, owner in firm if owner == row["id"]]}
                      for row in index.iter_fact_types()]
        for operation in model.operations or []:
            changed = self._written[operation["id"]] | self._computed
            found[operation["id"]] = [rule for rule in operation.get("dynamic_rules") or []
                                      if rule["subject"]["fact_type"] in changed
                                      and dynamic_subject_is_functional(rule["subject"], fact_types) is False]
        return found

    def header(self) -> dict[str, str]:
        """The fields of a call log that name the policy."""
        model = self._policy._model
        return {"model": self._policy.model_id or "model", "model_digest": transition_model_identity(model),
                "operations_digest": operations_digest(model.operations),
                "trace_rules_digest": trace_rules_digest(self._policy.trace_rules)}

    def facts_digest(self) -> str:
        """Names the starting facts in the journal. A call log cannot carry it: its
        ``pre_digest`` names the bytes of a file, and the gate gets loaded facts."""
        return "sha256:" + _content_digest(self._population)

    def roster(self) -> tuple[dict[str, Rule], dict[str, Operation]]:
        """Every trace rule and every operation of the model, by ID."""
        return ({rule["id"]: Rule(rule["type"], rule["modality"]) for rule in self._policy.trace_rules},
                {row["id"]: Operation(row["effects"], row["preconditions"])
                 for row in self._policy.declared_operations})

    def state_rules(self) -> dict[str, str]:
        """The ID of each rule about facts, by the place that a report names it with."""
        return {place: str(rule.get("id") or place)
                for place, rule, _ in ModelIndex.for_model(self._policy._model).iter_constraints_shared()}

    def unusable_facts(self) -> tuple[str, str] | None:
        """Why the gate cannot start from these facts, as a cause and a message."""
        if listed := sorted(kind for kind, rows in self._population.instances.items() if rows):
            return "facts-instances", (f"the starting facts list instances of {listed} apart from the facts, and the "
                                       "checker forgets them after a call; state a fact about each one")
        if uncovered := self._uncovered():
            return "facts-uncovered", f"the checks read {uncovered}, which the starting facts do not cover"
        return None

    def _uncovered(self) -> list[str]:
        """Fact types that a check of the facts reads and the starting facts do not cover.

        The checker takes such facts as absent. It refuses only what a computed
        relation or a precondition reads. A rule may read the facts it names, or
        every known instance of an object type; so does ``create``, which must not
        meet an instance that exists. A computed relation needs its inputs too.
        """
        model, read, kinds = self._policy._model, set(), set()
        index = ModelIndex.for_model(model)
        for _, rule, owner in index.iter_constraints_shared():
            read |= named_fact_types(rule) | ({str(owner["id"])} if owner else set())
            if rule.get("type") in _READS_WHAT_IT_NAMES:
                kinds |= set() if "role_ref" in rule else named_object_types(rule)
            else:
                kinds |= named_object_types(rule)
                kinds |= {index.role_object_type(ref["fact_type"], ref["role"]) for ref in _constraint_role_refs(rule)}
                own = index.role_object_types()[str(owner["id"])] if owner else {}
                kinds |= {own[rule["role"]]} if "role" in rule else set(own.values())
        for operation in model.operations or []:
            kinds |= {effect["create"]["object_type"] for effect in operation["effects"] if "create" in effect}
        read |= self._instance_places(kinds)
        read |= {leaf for fact_type in read for leaf in asserted_inputs(model, fact_type)}
        return sorted(read - set(self._population.covers or []))

    def fact_count(self) -> int:
        return sum(len(rows) for rows in self._population.facts.values())

    def log_digest(self, events: list[dict[str, Any]]) -> str:
        return log_digest(events)

    def judge(self, log: dict[str, Any], proposed: dict[str, Any] | None, max_work: int) -> dict[str, Any]:
        """Report 18 for this log and the proposed call."""
        return self._strict(api.transition(self._policy, self._population, log, proposed=proposed, max_work=max_work))

    def _strict(self, report: dict[str, Any]) -> dict[str, Any]:
        """The report, without two answers that would let a call through.

        The checker calls a rule ``vacuous`` when the relations it names are empty,
        even if an instance is left that had to play a role there. And it takes
        advice as proof that a value it compares had one old value.
        """
        walk = (report["report"] or {}).get("transition")
        if not walk:
            return report
        if not self._computed:  # the report leaves out a list that must be empty
            walk["pre_snapshot"].setdefault("derivations", [])
        for state in (walk["pre_snapshot"], *(step["intermediate"] for step in walk["steps"])):
            for row in state["verdicts"]:
                if row["verdict"] == "vacuous" and row["constraint_ref"] in self._needs_a_player:
                    places = self._needs_a_player[row["constraint_ref"]]
                    if places is None or any(state["coverage"][place]["facts"] for place in places):
                        row["verdict"] = "fail" if row["modality"] == "alethic" else "warning"
        for step in walk["steps"]:
            # A relation that could not be computed is not among the changes; the walk itself says "unchecked".
            same = self._computed - self._written[step["operation"]] - {row["fact_type"] for row in step.get("derived_changes") or []}
            unproved = {rule["id"]: rule["modality"] for rule in self._unproved[step["operation"]]
                        if rule["subject"]["fact_type"] not in same}
            step["verdicts"] = [row for row in step["verdicts"]
                                if row["kind"] != "dynamic-rule" or row["obligation"] not in unproved]
            step["verdicts"] += [{"kind": "dynamic-rule", "obligation": name, "modality": modality,
                                  "verdict": "unchecked"} for name, modality in unproved.items()]
        return report
