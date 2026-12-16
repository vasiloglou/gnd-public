"""Picklable private test adapter for the prepared derivation process boundary."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass


@dataclass
class SpyAdapter:
    mode: str = "ok"
    unsupported_kind: str | None = None
    unsupported_head: str | None = None

    def runtime_available(self):
        return self.mode != "missing"

    def supports(self, kind, clause):
        return kind != self.unsupported_kind and clause.head != self.unsupported_head

    def compile(self, plan, documents):
        assert documents["model"] and documents["population"]
        if self.mode == "hang-compile":
            time.sleep(30)
        if self.mode == "die-compile":
            os._exit(7)
        return plan

    def execute(self, plan, base):
        produced = {}
        for component in plan.components:
            for head in component.heads:
                clause = next(item for item in component.clauses if item.head == head)
                source = clause.rule["body"][0]["fact_type"]
                relation = produced.get(source)
                if relation is None:
                    relation = [list(row) for row in base[source].rows]
                produced[head] = relation
        if self.mode == "hang-after-partial":
            time.sleep(30)
        if self.mode == "duplicate":
            head = plan.heads[0]
            produced[head] = produced[head] + produced[head][:1]
        if self.mode == "extra":
            produced["unexpected"] = []
        if self.mode == "missing-head":
            produced.pop(plan.heads[0])
        if self.mode == "wrong-type":
            produced[plan.heads[0]] = [[True]]
        if self.mode == "wrong-arity":
            produced[plan.heads[0]] = [["a", "b"]]
        work = sum(map(len, produced.values()))
        if self.mode == "work-limit":
            work = 100_001
        return {"relations": produced, "intermediate_rows": work}

    def close(self):
        if self.mode == "hang-close":
            time.sleep(30)
        if self.mode == "close-failure":
            raise RuntimeError("private secret in close")
