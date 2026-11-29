"""Rejected-row repairs for one unattended growth reply on a pinned snapshot."""
from collections.abc import Callable, Mapping
from copy import deepcopy
from typing import Any

Reply = dict[str, Any]
# Run the ordinary host gate in isolation. Return dropped row locations and
# reasons only after a successful gate. Raise on a whole-candidate failure.
RowGate = Callable[[Reply], Mapping[str, str]]


def _row_slots(reply: Reply):
    for collection in ("fact_types", "derived_fact_types"):
        for fact_index, fact in enumerate(reply.get(collection, [])):
            for row_index, _ in enumerate(fact.get("rows", [])):
                yield f"{collection}[{fact_index}].rows[{row_index}]", (collection, fact_index, row_index)


class GrowthRowRepairFailed(RuntimeError):
    """A bounded loop stopped after obtaining a usable gated state."""

    def __init__(self, state: "GrowthRowRepair"):
        super().__init__("growth repair failed; the last gated state is available on .state")
        self.state = state


class GrowthRowRepair:
    """A gated candidate. Each repair returns a new state on the same host gate."""

    def __init__(self, reply: Reply, gate: RowGate):
        self._reply = deepcopy(reply)
        self._slots = dict(_row_slots(self._reply))
        self._gate = gate
        self._rejected = dict(gate(deepcopy(self._reply)))
        if self._rejected.keys() - self._slots.keys():
            raise ValueError("gate reported a rejection outside the candidate rows")
        if any(not isinstance(reason, str) or not reason for reason in self._rejected.values()):
            raise ValueError("each rejected row needs a reason")

    def repair_request(self) -> dict[str, dict[str, Any]]:
        """Return just the rows the grower can patch, keyed by stable location."""
        request = {}
        for slot, reason in self._rejected.items():
            collection, fact_index, row_index = self._slots[slot]
            fact = self._reply[collection][fact_index]
            request[slot] = {"fact_type": fact["id"], "row": deepcopy(fact["rows"][row_index]), "reason": reason}
        return request

    def retry(self, patch: Mapping[str, dict[str, Any]]) -> "GrowthRowRepair":
        """Re-gate a sparse patch. Omitted rows and the prior state stay intact."""
        if not isinstance(patch, Mapping) or patch.keys() - self._rejected.keys():
            raise ValueError("repair may address only rejected row locations")
        if not patch:
            return self
        candidate = deepcopy(self._reply)
        for slot, row in patch.items():
            if not isinstance(row, dict):
                raise TypeError("a row repair must be a replacement row object")
            collection, fact_index, row_index = self._slots[slot]
            candidate[collection][fact_index]["rows"][row_index] = deepcopy(row)
        result = GrowthRowRepair(candidate, self._gate)
        if result._rejected.keys() - self._rejected.keys():
            raise ValueError("repair would invalidate a previously accepted row")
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

    def accepted_reply(self) -> Reply:
        """Return the cumulative reply with rejected rows removed for final application."""
        reply = deepcopy(self._reply)
        # Remove from the end within each fact so original locations remain valid.
        for slot, (collection, fact_index, row_index) in reversed(self._slots.items()):
            if slot in self._rejected:
                del reply[collection][fact_index]["rows"][row_index]
        return reply
