"""Rejected-row repairs for one unattended growth reply on a pinned snapshot."""
from collections.abc import Callable, Mapping
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from gnd.documents import Model
from gnd.exact_numbers import BINARY_KINDS, KINDS, encode
from gnd.model_index import ModelIndex
from gnd.popvalidate import accepts_population_scalar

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
    appended = reply.get("appended_rows", [])
    if not isinstance(appended, list):
        raise TypeError("appended_rows must be a list")
    for index, entry in enumerate(appended):
        if not isinstance(entry, dict) or not isinstance(entry.get("fact_type"), str):
            raise TypeError(f"appended_rows[{index}] needs a fact id for row repair")
        # Keep the target outside the editable row just as for nested rows.
        row = {key: value for key, value in entry.items() if key != "fact_type"}
        yield "appended_rows", index, {"id": entry["fact_type"], "rows": [row]}


def _slot(collection, index, row):
    if collection == "appended_rows":
        return f"appended_rows[{index}]"
    return f"{collection}[{index}].rows[{row}]"


@dataclass(frozen=True)
class SourceQuantity:
    """A trusted source measurement and its exact scale into the role's unit."""

    value: Fraction
    source_unit: str
    target_unit: str
    scale: Fraction

    def __post_init__(self):
        if not isinstance(self.value, Fraction) or not isinstance(self.scale, Fraction):
            raise TypeError("source quantity and conversion scale require exact fractions")
        if self.scale <= 0 or not all(isinstance(u, str) and u.strip() for u in (self.source_unit, self.target_unit)):
            raise ValueError("a conversion needs named units and a positive scale")


# The host resolves the row's quote to trusted evidence on the pinned source.
# A scalar is a canonical identifier in its population wire type. None means unresolved.
BindingResolver = Callable[[str, str, Mapping[str, Any], Mapping[str, Any]], SourceQuantity | str | int | float | bool | None]
_NUMERIC = BINARY_KINDS | KINDS | {"Integer"}


def _conversion_hint(role, expected):
    prefix = f"{role} uses {expected.target_unit}; convert the source value"
    try:
        return f"{prefix} {expected.value} {expected.source_unit} by factor {expected.scale}"
    except ValueError:
        # Python can refuse decimal display of large integers or fractions.
        return f"{prefix} from {expected.source_unit} using the declared scale"


def _quantity_issue(role, primitive, value, typed, expected):
    target = expected.value * expected.scale
    if primitive in BINARY_KINDS:
        # Integral results have an exact JSON integer representation, even past
        # binary64 precision. Round fractional results only once at the boundary.
        try:
            target = target.numerator if target.denominator == 1 else float(target)
        except OverflowError:
            return f"{role} exceeds the finite {primitive} range in {expected.target_unit}"
        matches = typed and value == target
    else:
        if primitive in KINDS:
            try:
                encode(primitive, target)
            except ValueError:
                return f"{role} cannot represent the source conversion exactly as {primitive} in {expected.target_unit}"
        elif target.denominator != 1:
            return f"{role} cannot represent a fractional source conversion as Integer in {expected.target_unit}"
        matches = typed and Fraction(value) == target
    return None if matches else _conversion_hint(role, expected)


def _binding_issues(index, layouts, contracts, reply, host_drops):
    rejected = {}
    for collection, n, fact in _row_groups(reply):
        layout = layouts.get(fact.get("id")) if fact["rows"] else None
        if layout is None:
            continue
        for i, row in enumerate(fact["rows"]):
            slot = _slot(collection, n, i)
            if slot in host_drops:
                continue
            values = row.get("values") if isinstance(row, Mapping) else None
            if isinstance(values, list) and len(values) == len(layout):
                values = dict(zip(layout, values, strict=True))
            if not isinstance(values, Mapping) or values.keys() != layout.keys():
                rejected[slot] = "expected values for the declared roles " + ", ".join(layout)
                continue
            issues = []
            for role, player in layout.items():
                value = values[role]
                primitive = index.primitive(player, variant="strict")
                numeric = isinstance(primitive, str) and primitive in _NUMERIC
                typed = not numeric or accepts_population_scalar(primitive, value)
                if not typed:
                    issues.append(f"{role} requires a finite {primitive} in its population representation")
                if player not in contracts:
                    continue
                expected = contracts[player](fact["id"], role, values, row)
                if expected is None:
                    issues.append(f"{role} lacks resolvable source evidence for {player}")
                elif isinstance(expected, (str, int, float)):
                    if numeric or primitive == "Boolean":
                        if not accepts_population_scalar(primitive, expected):
                            raise TypeError(f"source identifier for {player} must use the {primitive} wire type")
                        matches = typed and (Fraction(value) == Fraction(expected) if numeric
                                             else isinstance(value, bool) and value == expected)
                    elif isinstance(expected, str):
                        matches = value == expected
                    else:
                        raise TypeError(f"invalid source identifier type for {player}")
                    if not matches:
                        try:
                            explanation = repr(expected)
                        except ValueError:
                            explanation = f"in the declared {primitive} wire type"
                        issues.append(f"{role} requires the source identifier {explanation}")
                elif isinstance(expected, SourceQuantity) and numeric:
                    issue = _quantity_issue(role, primitive, value, typed, expected)
                    if issue:
                        issues.append(issue)
                else:
                    raise TypeError(f"invalid binding contract for {player}")
            if issues:
                rejected[slot] = "; ".join(issues)
    return rejected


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
            _slot(collection, index, i): (fact, i)
            for collection, index, fact in _row_groups(self._reply)
            for i in range(len(fact["rows"]))
        }
        if self._rejected.keys() - self._slots.keys():
            raise ValueError("gate reported a rejection outside the candidate rows")

    @classmethod
    def for_model(cls, reply: Reply, gate: RowGate, model: Model, *,
                  bindings: Mapping[str, BindingResolver] | None = None) -> "GrowthRowRepair":
        """Recheck reused numeric and source-contracted bindings on every sparse repair."""
        index = ModelIndex.for_model(model)
        layouts = index.role_object_types()
        contracts = dict(bindings or {})

        def checked(candidate):
            # The ordinary host handles quote and input-shape failures first.
            dropped = gate(deepcopy(candidate))
            if not isinstance(dropped, Mapping):
                raise TypeError("gate must return a mapping of rejected slots to reasons")
            issues = _binding_issues(index, layouts, contracts, candidate, dropped)
            return {**issues, **dropped}

        return cls(reply, checked)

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
        if "appended_rows" in result:
            result["appended_rows"] = []
        for collection, index, fact in _row_groups(self._reply):
            if result[collection] is self._reply[collection]:
                result[collection] = list(result[collection])
            rows = []
            for i, row in enumerate(fact["rows"]):
                slot = _slot(collection, index, i)
                if slot not in omit:
                    replacement = patch.get(slot, row) if patch is not None else row
                    rows.append(deepcopy(replacement))
            if collection == "appended_rows":
                result[collection].extend({**row, "fact_type": fact["id"]} for row in rows)
            else:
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
        replacements = dict(patch)
        for slot, replacement in patch.items():
            if "fact_type" in replacement or "row" in replacement:
                if not {"fact_type", "row"} <= replacement.keys():
                    raise ValueError("tagged repair requires both fact_type and row")
                if replacement.keys() - {"fact_type", "row", "reason"}:
                    raise ValueError("unexpected fields in tagged repair")
                fact, _ = self._slots[slot]
                if replacement["fact_type"] != fact["id"] or not isinstance(replacement["row"], dict):
                    raise ValueError("tagged repair must carry its original fact id and a row object")
                replacements[slot] = replacement["row"]
        result = GrowthRowRepair(self._project(patch=replacements), self._gate)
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
