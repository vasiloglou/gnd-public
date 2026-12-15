"""Typed comparison and population-local resolution of external question keys."""
from __future__ import annotations

from dataclasses import dataclass, field

from gnd import exact_numbers, input_policy
from gnd.artifacts import canonical_json_bytes
from gnd.model_index import ModelIndex
from gnd.model_queries import CompositePrimitive
from gnd.popvalidate import accepts_population_scalar
from gnd.question_inputs import RulesError, case_value
from gnd.refscheme import _select_role_refs
from gnd.rmap import is_confirmed_alethic
from gnd.universe import instance_values_of
from gnd.values import canonical_scalar, identity_key


def _opaque(value):
    """Recognize a validated v2 population marker before reading its value."""
    return isinstance(value, dict) and set(value) == {"$opaque"}


def _scalar(primitive, value, path, *, supplied):
    """Return a comparison token and its population wire value."""
    if isinstance(primitive, CompositePrimitive):
        if not isinstance(value, dict) or value.keys() != dict(primitive.fields).keys():
            raise RulesError(path, "expected all declared components")
        cells = {name: _scalar(kind, value[name], path, supplied=supplied) for name, kind in primitive.fields}
        return tuple(cell[0] for cell in cells.values()), {name: cell[1] for name, cell in cells.items()}
    if supplied and isinstance(value, str) and primitive in ("Integer", "Duration", "Float", "Number"):
        try:
            value = case_value(input_policy.loads(value), path)
        except ValueError as error:
            raise RulesError(path, f"invalid numeric text for {primitive}") from error
    if not accepts_population_scalar(primitive, value):
        raise RulesError(path, f"expected a {primitive} value")
    scalar = canonical_scalar(value, primitive)
    if scalar is None:
        raise RulesError(path, f"invalid {primitive} value")
    token = (scalar.kind, scalar.num, scalar.den) if scalar.ordered else (scalar.kind, scalar.token)
    return token, value


@dataclass
class Domain:
    """One declared player, with external key lookups scoped to one population."""

    primitive: str | None
    # Qualified names also distinguish components with identical role names.
    parts: dict[tuple[str, str], tuple[str, str | None]] = field(default_factory=dict)
    by_id: dict = field(default_factory=dict)
    by_key: dict = field(default_factory=dict)
    status: str | None = None

    def components(self, value, path):
        if not isinstance(value, dict) or not all(isinstance(row, dict) and row for row in value.values()):
            raise RulesError(path, "expected the full external key")
        if {(name, role) for name, row in value.items() for role in row} != self.parts.keys():
            raise RulesError(path, "expected the full external key")
        return tuple(_scalar(kind, value[name][role], path, supplied=True)[0]
                     for (name, role), (_, kind) in self.parts.items())

    def decode(self, value, path):
        """Type-check a supplied value without consulting a population."""
        if self.primitive is not None:
            return _scalar(self.primitive, value, path, supplied=True)
        return self.components(value, path), None

    def supplied(self, value, path):
        key, wire = self.decode(value, path)
        if self.primitive is not None:
            return key, wire
        if not self.status and key not in self.by_key:
            raise RulesError(path, "unresolved external key")
        return key, self.by_key.get(key)

    def index_members(self, player, model, population):
        """Match equivalent case spellings to the identities used by ordinary joins."""
        for value in instance_values_of(player, model, population):
            if _opaque(value):
                continue
            token, wire = self.produced(value)
            previous = self.by_key.setdefault(token, wire)
            if identity_key(previous) != identity_key(wire):
                self.by_key[token] = None

    def member(self, value, path):
        token, wire = self.supplied(value, path)
        if self.primitive is not None:
            wire = self.by_key.get(token, wire)
            if wire is None:
                raise RulesError(path, "ambiguous set member identity")
        return token, wire

    def members(self, values, path):
        """Deduplicate by typed value, batch by the identity and spelling actually injected."""
        chosen = {}
        for value in values:
            token, wire = self.member(value, path)
            # Match the population loader's normalization before batching.
            # A population match already fixes the wire. Otherwise equal
            # values may join or display differently across cases.
            if self.primitive in exact_numbers.KINDS:
                wire = str(exact_numbers.parse(self.primitive, wire))
            spelling = b"" if token in self.by_key else canonical_json_bytes(wire)
            if token not in chosen or spelling < chosen[token][0]:
                chosen[token] = spelling, wire
        return {(token, spelling): wire for token, (spelling, wire) in sorted(chosen.items())}

    def produced(self, value):
        if self.primitive is not None:
            return _scalar(self.primitive, value, "result", supplied=False)
        if identity_key(value) not in self.by_id:
            raise RulesError("result", "unresolved external identity")
        return self.by_id[identity_key(value)]

    def resolve(self, population, budget, *, nested_key=None):
        if not self.parts or self.status:
            return
        if not set(population.covers).issuperset(name for name, _ in self.parts):
            self.status = "unavailable"
            return
        held = {}
        for (name, role), (anchor, kind) in self.parts.items():
            rows = population.facts.get(name, ())
            budget.work(len(rows))
            for row in rows:
                local = row[anchor]
                if _opaque(local) or _opaque(row[role]):
                    self.status = "unavailable"
                    return
                if kind is None and nested_key is not None:
                    token, value = nested_key(name, role, row[role]), None
                else:
                    token, value = _scalar(kind, row[role], "identity", supplied=False)
                _, cells = held.setdefault(identity_key(local), (local, {}))
                previous = cells.setdefault((name, role), (token, value))
                if previous[0] != token:
                    raise RulesError("identity", "ambiguous external component")
        for local, cells in held.values():
            if cells.keys() != self.parts.keys():
                raise RulesError("identity", "incomplete external key")
            key = tuple(cells[part][0] for part in self.parts)
            if key in self.by_key:
                raise RulesError("identity", "ambiguous external key")
            shown = {}
            for (name, role), (_, value) in cells.items():
                shown.setdefault(name, {})[role] = value
            self.by_id[identity_key(local)] = key, shown
            self.by_key[key] = local


def _reference_owner(index, player):
    """Follow explicit inheritance only, requiring one common identifying ancestor."""
    pending, seen, owners = [player], set(), set()
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        declaration = index.object_type(current)
        if declaration.get("inherits_reference") is True and not declaration.get("reference"):
            pending.extend(declaration.get("subtype_of", ()))
        else:
            owners.add(current)
    if len(owners) != 1:
        raise RulesError("$.questions", "role has no unambiguous reference owner")
    return owners.pop()


def domain_for(model, index: ModelIndex, players, player, protected, *, nested=False) -> Domain:
    primitive = index.primitive(player, variant="strict")
    if primitive is not None:
        return Domain(primitive)
    # Use the reference scheme's selector before its display-only restriction
    # to direct components. Case wires still require direct components.
    owner = _reference_owner(index, player)
    refs = _select_role_refs(owner, model)
    if not refs:
        raise RulesError("$.questions", "role has no resolvable identity")
    # The rendering resolver can fall back to an arbitrary anchored constraint.
    # Only an actual identifying key can establish equality for an answer.
    def coordinates(roles):
        return tuple((ref["fact_type"], ref["role"]) for ref in roles)

    selected = coordinates(refs)
    if not any(parent is None and c.get("type") == "uniqueness" and c.get("scope") == "external"
               and c.get("preferred") and is_confirmed_alethic(c) and coordinates(c["role_refs"]) == selected
               for _, c, parent in index.iter_constraints_shared()):
        raise RulesError("$.questions", "external identity requires a confirmed alethic preferred key")
    domain = Domain(None)
    for ref in refs:
        name, role = ref["fact_type"], ref["role"]
        anchors = [r for r, obj in players[name].items() if r != role and obj == owner]
        component = index.primitive(players[name][role], variant="strict")
        if len(anchors) != 1 or (component is None and not nested) or index.fact_type(name).get("derivation_rule"):
            raise RulesError("$.questions", "external key requires an unambiguous asserted component")
        if name in protected:
            domain.status = "protected"
        domain.parts[name, role] = anchors[0], component
    return domain
