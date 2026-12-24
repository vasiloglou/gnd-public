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
from gnd.model_queries import named_fact_types
from gnd.population import Population
from gnd.trace import check_trace, log_digest
from gnd.transition import operations_digest, transition_model_identity
from gnd.values import _content_digest


class WorkLimit(Exception):
    """The trace rules need more work than the gate allows. Nothing was decided."""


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
        """Fact types that a rule about facts reads and the starting facts do not cover.
        The checker takes such facts as absent. It refuses only what a computed relation reads."""
        model, read = self._policy._model, set()
        for _, rule, owner in ModelIndex.for_model(model).iter_constraints_shared():
            read |= named_fact_types(rule) | ({str(owner["id"])} if owner else set())
        return sorted(read - set(structured_derivation_ids(model)) - set(self._population.covers or []))

    def fact_count(self) -> int:
        return sum(len(rows) for rows in self._population.facts.values())

    def log_digest(self, events: list[dict[str, Any]]) -> str:
        return log_digest(events)

    def judge(self, log: dict[str, Any], proposed: dict[str, Any] | None, max_work: int) -> dict[str, Any]:
        """Report 18 for this log and the proposed call.

        ``api.transition`` has no ``max_work``. For a proposed call the trace rules
        therefore run once alone, with the limit, before the full check starts.
        """
        if proposed is not None:
            trace = check_trace(self._policy, self._population, log, proposed=proposed, max_work=max_work)["trace"]
            if trace is not None and any(row["reason_code"] == "trace:work-limit" for row in trace["findings"]):
                raise WorkLimit
        return api.transition(self._policy, self._population, log, proposed=proposed)
