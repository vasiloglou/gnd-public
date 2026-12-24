"""The one connection between the runtime gate and the checker of trace rules.

``gnd.gate`` asks here and nowhere else. Nothing is judged in this module: it
loads no file, fills in the fixed fields of a call log and passes the log on.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from gnd import api
from gnd.documents import structured_derivation_ids
from gnd.model import TraceModel
from gnd.model._trace import trace_rules_digest
from gnd.model_index import ModelIndex
from gnd.model_queries import named_fact_types, named_object_types
from gnd.population import Population
from gnd.trace import log_digest
from gnd.transition import operations_digest, transition_model_identity
from gnd.universe import _constraint_role_refs, _universe_types
from gnd.values import _content_digest

# Kinds of rule that read the facts and object types they name and nothing else. Any
# other kind, also a new one, is taken to range over every instance that plays its roles.
_READS_WHAT_IT_NAMES = frozenset({
    "uniqueness", "frequency", "exclusion", "subset", "equality", "ring", "value-comparison", "guarded", "textual",
    "value", "cardinality", "subtype-partition"})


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

    def uncovered(self) -> list[str]:
        """Fact types that a check of the facts reads and the starting facts do not cover.

        The checker takes such facts as absent. It refuses only what a computed
        relation or a precondition reads. A rule may read the facts it names, or
        every known instance of an object type; so does ``create``, which must not
        meet an instance that exists.
        """
        model, read, kinds = self._policy._model, set(), set()
        index = ModelIndex.for_model(model)
        for _, rule, owner in index.iter_constraints_shared():
            read |= named_fact_types(rule) | ({str(owner["id"])} if owner else set())
            kinds |= named_object_types(rule)
            if rule.get("type") not in _READS_WHAT_IT_NAMES:
                kinds |= {index.role_object_type(ref["fact_type"], ref["role"]) for ref in _constraint_role_refs(rule)}
                own = index.role_object_types()[str(owner["id"])] if owner else {}
                kinds |= {own[rule["role"]]} if "role" in rule else set(own.values())
        for operation in model.operations or []:
            kinds |= {effect["create"]["object_type"] for effect in operation["effects"] if "create" in effect}
        for kind in kinds - {None}:
            read |= set(index.facts_for_objects(_universe_types(str(kind), model)))
        return sorted(read - set(structured_derivation_ids(model)) - set(self._population.covers or []))

    def fact_count(self) -> int:
        return sum(len(rows) for rows in self._population.facts.values())

    def log_digest(self, events: list[dict[str, Any]]) -> str:
        return log_digest(events)

    def judge(self, log: dict[str, Any], proposed: dict[str, Any] | None, max_work: int) -> dict[str, Any]:
        """Report 18 for this log and the proposed call."""
        return api.transition(self._policy, self._population, log, proposed=proposed, max_work=max_work)
