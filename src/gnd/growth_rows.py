"""Rejected-row repairs for one unattended growth reply on a pinned snapshot."""
from collections.abc import Callable, Mapping
from copy import deepcopy
from typing import Any

Reply = dict[str, Any]
# Run the ordinary host gate in isolation. Return dropped row locations and
# reasons only after a successful gate. Raise on a whole-candidate failure.
RowGate = Callable[[Reply], Mapping[str, str]]


def _row_groups(reply: Reply):
    for collection in ("fact_types", "derived_fact_types"):
        facts = reply.get(collection, [])
        if not isinstance(facts, list):
            raise TypeError(f"{collection} must be a list")
        for index, fact in enumerate(facts):
            if not isinstance(fact, dict):
                raise TypeError(f"{collection}[{index}] must be a fact object")
            if "rows" in fact:
                if not isinstance(fact["rows"], list):
                    raise TypeError(f"{collection}[{index}].rows must be a list")
                if fact["rows"] and not isinstance(fact.get("id"), str):
                    raise ValueError(f"{collection}[{index}] needs a fact id for row repair")
                yield collection, index, fact


class GrowthRowRepairFailed(RuntimeError):
    """The loop stopped; .state retains its last full candidate and row decisions."""

    def __init__(self, state: "GrowthRowRepair"):
        super().__init__("growth repair failed; the last gated state is available on .state")
        self.state = state


class GrowthRowRepair:
    """A gated candidate. Each repair returns a new state on the same host gate."""

    def __init__(self, reply: Reply, gate: RowGate):
        self._reply = deepcopy(reply)
        self._gate = gate
        self._rejected = self._check(self._reply)
        self._slots = {
            f"{collection}[{index}].rows[{i}]": (fact, i)
            for collection, index, fact in _row_groups(self._reply)
            for i in range(len(fact["rows"]))
        }
        if self._rejected.keys() - self._slots.keys():
            raise ValueError("gate reported a rejection outside the candidate rows")

    def _check(self, reply: Reply) -> dict[str, str]:
        rejected = self._gate(deepcopy(reply))
        if not isinstance(rejected, Mapping):
            raise TypeError("gate must return a mapping of rejected slots to reasons")
        if any(not isinstance(reason, str) or not reason for reason in rejected.values()):
            raise ValueError("each rejected row needs a reason")
        return dict(rejected)

    def _project(self, *, patch=None, omit=()) -> Reply:
        # Rebuild each row-bearing path separately. A Python caller may reuse a
        # fact or rows list in another slot or in unrelated reply metadata.
        result = self._reply.copy()
        for collection, index, fact in _row_groups(self._reply):
            if result[collection] is self._reply[collection]:
                result[collection] = list(result[collection])
            rows = []
            for i, row in enumerate(fact["rows"]):
                slot = f"{collection}[{index}].rows[{i}]"
                if slot not in omit:
                    replacement = patch.get(slot, row) if patch is not None else row
                    rows.append(deepcopy(replacement))
            result[collection][index] = {**fact, "rows": rows}
        return result

    def repair_request(self) -> dict[str, dict[str, Any]]:
        """Return just the rows the grower can patch, keyed by stable location."""
        request = {}
        for slot, reason in self._rejected.items():
            fact, row_index = self._slots[slot]
            request[slot] = {"fact_type": fact["id"], "row": deepcopy(fact["rows"][row_index]), "reason": reason}
        return request

    def retry(self, patch: Mapping[str, dict[str, Any]]) -> "GrowthRowRepair":
        """Re-gate a sparse patch. Omitted rows and the prior state stay intact."""
        if not isinstance(patch, Mapping):
            raise TypeError("a row repair patch must be a mapping")
        if patch.keys() - self._rejected.keys():
            raise ValueError("repair may address only rejected row locations")
        if not patch:
            return self
        if any(not isinstance(row, dict) for row in patch.values()):
            raise TypeError("a row repair must be a replacement row object")
        result = GrowthRowRepair(self._project(patch=patch), self._gate)
        if result._rejected.keys() - self._rejected.keys():
            raise ValueError("repair would invalidate a previously accepted row")
        if result._rejected:
            result._accepted_candidate()
        return result

    def repair_with(
        self,
        grower: Callable[[dict[str, dict[str, Any]]], Mapping[str, dict[str, Any]]],
        *,
        max_retries: int = 1,
    ) -> "GrowthRowRepair":
        """Ask for sparse patches until the gate accepts, the grower defers, or the budget runs out."""
        if type(max_retries) is not int or max_retries < 0:
            raise ValueError("max_retries must be a nonnegative integer")
        state = self
        for _ in range(max_retries):
            request = state.repair_request()
            if not request:
                break
            try:
                updated = state.retry(grower(request))
            except Exception as error:
                raise GrowthRowRepairFailed(state) from error
            if updated is state:
                break
            state = updated
        return state

    def _accepted_candidate(self) -> Reply:
        reply = self._project(omit=self._rejected)
        if self._rejected and self._check(reply):
            raise ValueError("gate rejected remaining rows after unresolved rows were removed")
        return reply

    def accepted_reply(self) -> Reply:
        """Return the cumulative reply with rejected rows removed for final application."""
        return deepcopy(self._accepted_candidate())
