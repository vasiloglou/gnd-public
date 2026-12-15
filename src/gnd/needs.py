"""Typed needs files and the round-trip check of a need's binding.

A needs file lists what a set of questions asks for. Each need names its
parts, the constants the question gives, its grain and a binding: a
structured derivation body over one model that returns the need's rows. The
check builds small made-up populations for each need, evaluates the binding
with the derivation evaluator and compares the rows with the ones the
populations were built to give. The format's normative home is the
``needs-format.md`` reference of the gnd-orm-core skill.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from gnd.model import (
    Model,
    _derivation_dependency_closures,
    iter_derivation_clauses,
    structured_derivation_ids,
)
from gnd.model._unattended import _declared_spans
from gnd.model_index import ModelIndex

FORMAT = "gnd-needs-v1"
OUTCOMES = ("part-not-bound", "join-not-connected", "neighbour-matched", "instances-cross-joined", "kind-mismatch")
MAX_BYTES = 1_048_576
MAX_NEEDS = 128
MAX_PARTS = 32
MAX_CLAUSES = 8
MAX_ATOMS = 32
MAX_ROLES = 16
MAX_TEXT = 512
MAX_INTEGER_BITS = 256
MAX_UNFOLDED_ATOMS = 256
MAX_SCENARIOS = 256
MAX_EVALUATIONS = 1024
MAX_REFERENCE_STEPS = 100_000
MAX_MATCH_STEPS = 100_000
REPORT_FORMAT = "gnd-needs-report-v1"
RESULT_PREFIX = "need_binding_"


class NeedsError(ValueError):
    """A needs file this reader refuses, with the JSON path of the fault."""

    def __init__(self, path: str, message: str):
        super().__init__(f"{path}: {message}")
        self.path = path
        self.message = message


# --- Reader ---

def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value or len(value) > MAX_TEXT:
        raise NeedsError(path, f"expected a nonempty string of at most {MAX_TEXT} characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise NeedsError(path, "expected text that UTF-8 can write") from error
    return value


def _mapping(value: Any, path: str, allowed: tuple[str, ...], required: tuple[str, ...] = ()) -> dict:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise NeedsError(path, "expected a mapping with string keys")
    unknown = sorted(set(value) - set(allowed))
    if unknown:
        raise NeedsError(path, f"unknown key {unknown[0]!r}")
    for key in required:
        if key not in value:
            raise NeedsError(path, f"missing key {key!r}")
    return value


def _sequence(value: Any, path: str, most: int, least: int = 1) -> list:
    if not isinstance(value, list) or not least <= len(value) <= most:
        raise NeedsError(path, f"expected a list of {least} to {most} items")
    return value


def _scalar(value: Any, path: str) -> Any:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise NeedsError(path, "expected a string or an integer")
    if isinstance(value, str):
        _text(value, path)
    elif value.bit_length() > MAX_INTEGER_BITS:
        raise NeedsError(path, f"expected an integer of at most {MAX_INTEGER_BITS} bits")
    return value


def _terms(value: Any, path: str) -> dict[str, Any]:
    terms = _mapping(value, path, tuple(value) if isinstance(value, dict) else ())
    if not 1 <= len(terms) <= MAX_ROLES:
        raise NeedsError(path, f"expected 1 to {MAX_ROLES} roles")
    return {_text(role, path): _scalar(term, f"{path}.{role}") for role, term in terms.items()}


def _atoms(value: Any, path: str, least: int = 1) -> list[dict[str, Any]]:
    atoms = []
    for index, item in enumerate(_sequence(value, path, MAX_ATOMS, least)):
        here = f"{path}[{index}]"
        atom = _mapping(item, here, ("fact_type", "bind"), ("fact_type", "bind"))
        atoms.append({"fact_type": _text(atom["fact_type"], f"{here}.fact_type"),
                      "bind": _terms(atom["bind"], f"{here}.bind")})
    return atoms


def _clause(value: Any, path: str) -> dict[str, Any]:
    clause = _mapping(value, path, ("body", "negate", "where", "head"), ("body", "head"))
    result: dict[str, Any] = {"body": _atoms(clause["body"], f"{path}.body"),
                              "head": _terms(clause["head"], f"{path}.head")}
    if "negate" in clause:
        result["negate"] = _atoms(clause["negate"], f"{path}.negate")
    if "where" in clause:
        result["where"] = []
        for index, item in enumerate(_sequence(clause["where"], f"{path}.where", MAX_ATOMS)):
            here = f"{path}.where[{index}]"
            test = _mapping(item, here, ("operator", "left", "right"), ("operator", "left", "right"))
            result["where"].append({key: _scalar(test[key], f"{here}.{key}") for key in ("operator", "left", "right")})
    return result


def _optional(container: dict, key: str, path: str) -> dict:
    """The mapping CONTAINER holds under KEY, or an empty one when the key is absent."""
    if key not in container:
        return {}
    value = container[key]
    return _mapping(value, f"{path}.{key}", tuple(value) if isinstance(value, dict) else ())


def _constants(container: dict, path: str) -> dict[str, Any]:
    constants = _optional(container, "constants", path)
    path = f"{path}.constants"
    if len(constants) > MAX_ROLES:
        raise NeedsError(path, f"expected at most {MAX_ROLES} constants")
    result = {}
    for name, item in constants.items():
        result[_text(name, path)] = _scalar(item, f"{path}.{name}")
        if _variable(item):
            raise NeedsError(f"{path}.{name}", "a constant is a value; a text that starts with '$' is a variable")
    return result


def _names(container: dict, key: str, path: str) -> dict[str, str]:
    return {_text(name, f"{path}.{key}"): _text(item, f"{path}.{key}.{name}")
            for name, item in _optional(container, key, path).items()}


def parse_needs(document: Any) -> dict[str, Any]:
    """The needs file DOCUMENT holds, checked whole; raises NeedsError."""
    root = _mapping(document, "$", ("format", "needs"), ("format", "needs"))
    if root["format"] != FORMAT:
        raise NeedsError("$.format", f"expected {FORMAT!r}")
    needs, seen = [], set()
    for index, item in enumerate(_sequence(root["needs"], "$.needs", MAX_NEEDS)):
        here = f"$.needs[{index}]"
        need = _mapping(item, here, ("id", "question", "parts", "constants", "grain", "rows_per_instance", "binding"),
                        ("id", "parts", "grain", "rows_per_instance", "binding"))
        identifier = _text(need["id"], f"{here}.id")
        if identifier in seen:
            raise NeedsError(f"{here}.id", "repeats an earlier need")
        seen.add(identifier)
        parts, names = [], set()
        for number, entry in enumerate(_sequence(need["parts"], f"{here}.parts", MAX_PARTS)):
            there = f"{here}.parts[{number}]"
            part = _mapping(entry, there, ("name", "kind", "primitive", "parameter"), ("name", "kind"))
            name = _text(part["name"], f"{there}.name")
            if name in names:
                raise NeedsError(f"{there}.name", "repeats an earlier part")
            names.add(name)
            if part["kind"] not in ("entity", "value"):
                raise NeedsError(f"{there}.kind", "expected 'entity' or 'value'")
            if "primitive" in part and part["kind"] != "value":
                raise NeedsError(f"{there}.primitive", "only a value part has a primitive")
            if not isinstance(part.get("parameter", False), bool):
                raise NeedsError(f"{there}.parameter", "expected true or false")
            parts.append({"name": name, "kind": part["kind"],
                          "primitive": _text(part["primitive"], f"{there}.primitive") if "primitive" in part else None,
                          "parameter": part.get("parameter", False)})
        rows = need["rows_per_instance"]
        if not (type(rows) is int and rows == 1) and not (isinstance(rows, str) and rows == "many"):
            raise NeedsError(f"{here}.rows_per_instance", "expected 1 or 'many'")
        there = f"{here}.binding"
        binding = _mapping(need["binding"], there,
                           ("body", "negate", "where", "head", "clauses", "head_types", "part_roles", "constants"))
        if "clauses" in binding:
            if any(key in binding for key in ("body", "negate", "where", "head")):
                raise NeedsError(there, "a binding has clauses or one body, not both")
            clauses = [_clause(entry, f"{there}.clauses[{number}]")
                       for number, entry in enumerate(_sequence(binding["clauses"], f"{there}.clauses", MAX_CLAUSES))]
        else:
            clauses = [_clause({key: binding[key] for key in ("body", "negate", "where", "head") if key in binding}, there)]
        if any(set(clause["head"]) != set(clauses[0]["head"]) for clause in clauses):
            raise NeedsError(f"{there}.clauses", "every clause has the same head roles")
        question = _constants(need, here)
        fixed = _constants(binding, there)
        if set(question) & set(fixed):
            raise NeedsError(f"{there}.constants", "repeats a constant of the need")
        needs.append({
            "id": identifier, "question": _text(need["question"], f"{here}.question") if "question" in need else None,
            "parts": parts, "constants": question, "grain": _text(need["grain"], f"{here}.grain"),
            "rows_per_instance": need["rows_per_instance"], "clauses": clauses, "fixed": fixed,
            "head_types": _names(binding, "head_types", there),
            "part_roles": _names(binding, "part_roles", there),
        })
    return {"format": FORMAT, "needs": needs}


# --- The model as the check reads it ---

def _variable(term: Any) -> bool:
    return isinstance(term, str) and term.startswith("$")


class _Shape:
    """What the check reads of one model, through its index."""

    def __init__(self, model: Model):
        index = ModelIndex.for_model(model)
        self.index = index
        self.players = index.role_object_types()
        self.rules: dict[str, dict] = {}
        self.dependencies = _derivation_dependency_closures(model.model_dump())
        self.spans: dict[str, list] = {}
        source = getattr(model, "source", None)
        self.unattended = isinstance(source, dict) and source.get("mode") == "unattended"
        declared = {d["sha256"] for d in source.get("documents", [])} if self.unattended else set()
        self.fallback = None

        def passages(owner):
            spans = [span for _, span in _declared_spans(owner, declared, samples=False)]
            if spans and self.fallback is None:
                self.fallback = spans[0]
            return spans

        self.allowed: dict[str, list] = {}
        self.type_lists: dict[str, list[list]] = {}
        self.role_lists: dict[tuple[str, str], list[list]] = {}
        self.keys: dict[str, list[tuple[str, ...]]] = {}
        self.reference: dict[str, list[dict]] = {}
        structured = set(structured_derivation_ids(model))
        for fact in index.iter_fact_types():
            name = str(fact.get("id"))
            if name in structured:
                self.rules[name] = fact["derivation_rule"]
            if self.unattended:
                self.spans[name] = passages(fact)
        if self.unattended and self.fallback is None:
            for obj in index.object_types_by_id().values():
                if passages(obj):
                    break
        for _ref, constraint, fact in index.iter_constraints():
            if self.unattended and self.fallback is None:
                passages(constraint)
            if fact is None and constraint.get("type") == "value" and isinstance(constraint.get("allowed"), list):
                self.allowed[str(constraint.get("object_type"))] = constraint["allowed"]
            if constraint.get("type") == "value" and isinstance(constraint.get("allowed"), list):
                # Where the rule is written does not change what it governs: its role when it names one, else its type.
                narrowed = constraint.get("role_ref")
                if isinstance(narrowed, dict):
                    place = (str(narrowed.get("fact_type")), str(narrowed.get("role")))
                    self.role_lists.setdefault(place, []).append(constraint["allowed"])
                elif narrowed is None and constraint.get("object_type") is not None:
                    self.type_lists.setdefault(str(constraint["object_type"]), []).append(constraint["allowed"])
            if fact is not None and constraint.get("type") == "uniqueness" and constraint.get("modality") == "alethic":
                key = tuple(ModelIndex.constraint_roles(constraint))
                if key:
                    self.keys.setdefault(str(fact.get("id")), []).append(key)

    def roles(self, fact_type: str) -> dict[str, str]:
        return self.players[fact_type]

    def closed_lists(self, fact_type: str, role: str) -> list[list]:
        """Every closed list a value in ROLE of FACT_TYPE must be in; all of them hold at once.

        A type-wide list governs the members of its type: so it governs a role
        of that type, of a subtype of it, and of an entity type the listed
        value type identifies. A list narrowed to one role governs that role.
        """
        player = self.players.get(fact_type, {}).get(role)
        if player is None:
            return []
        governing = {player, *self.index.supertype_closure(player)}
        identifies = self.index.reference_value_types()
        for name in tuple(governing):
            value_type = identifies.get(name)
            if value_type is not None:
                governing |= {value_type, *self.index.supertype_closure(value_type)}
        lists = [listed for name in sorted(governing) for listed in self.type_lists.get(name, ())]
        return [*lists, *self.role_lists.get((fact_type, role), ())]

    def derived(self, fact_type: str) -> dict | None:
        return self.rules.get(fact_type)

    def primitive(self, object_type: str) -> str | None:
        if self.index.kind(object_type) == "value":
            return self.index.primitive(object_type, variant="strict")
        value_type = self.index.reference_value_types().get(object_type)
        return self.index.primitive(value_type, variant="strict") if value_type else "String"


def _substituted(need: dict[str, Any], clause: dict[str, Any]) -> dict[str, Any]:
    """CLAUSE with the need's constants written in place of their variables."""
    constants = {"$" + name: value for name, value in {**need["constants"], **need["fixed"]}.items()}

    def term(value):
        return constants.get(value, value) if _variable(value) else value

    def atoms(items):
        return [{"fact_type": atom["fact_type"], "bind": {role: term(item) for role, item in atom["bind"].items()}}
                for atom in items]

    result = {"body": atoms(clause["body"]), "head": {role: term(item) for role, item in clause["head"].items()}}
    if "negate" in clause:
        result["negate"] = atoms(clause["negate"])
    if "where" in clause:
        result["where"] = [{"operator": test["operator"], "left": term(test["left"]), "right": term(test["right"])}
                           for test in clause["where"]]
    return result


def _part_variables(need: dict[str, Any], clause: dict[str, Any]) -> dict[str, str]:
    """Part name to the body variable CLAUSE's head binds it to."""
    constants = {"$" + name for name in (*need["constants"], *need["fixed"])}
    bound = {term for atom in clause["body"] for term in atom["bind"].values() if _variable(term)} - constants
    result = {}
    for part in need["parts"]:
        term = clause["head"].get(need["part_roles"].get(part["name"], part["name"]))
        if term in bound:
            result[part["name"]] = term
    return result


def _fit(need: dict[str, Any], shape: _Shape) -> None:
    """Refuse a binding that names what the model lacks."""
    for clause in need["clauses"]:
        for atom in (*clause["body"], *clause.get("negate", ())):
            if atom["fact_type"] not in shape.players:
                raise NeedsError(f"need {need['id']}", f"the model has no fact type {atom['fact_type']!r}")
            missing = sorted(set(atom["bind"]) - set(shape.roles(atom["fact_type"])))
            if missing:
                raise NeedsError(f"need {need['id']}", f"{atom['fact_type']} has no role {missing[0]!r}")
    for name in need["head_types"].values():
        if shape.index.object_type(name) is None:
            raise NeedsError(f"need {need['id']}", f"the model has no object type {name!r}")


def _static(need: dict[str, Any], shape: _Shape) -> dict[str, list[str]]:
    """The failures a reading of the binding alone shows, by outcome."""
    found: dict[str, list[str]] = {}
    bound: set[str] = set()
    for clause in need["clauses"]:
        variables = _part_variables(need, clause)
        bound |= set(variables)
        players: dict[str, set[str]] = {}
        for atom in clause["body"]:
            for role, term in atom["bind"].items():
                players.setdefault(term, set()).add(shape.roles(atom["fact_type"])[role])
        for part in need["parts"]:
            if part["name"] not in variables:
                continue
            for player in sorted(players[variables[part["name"]]]):  # every role that holds the part
                kind, primitive = shape.index.kind(player), shape.primitive(player)
                if kind != part["kind"]:
                    found.setdefault("kind-mismatch", []).append(
                        f"part {part['name']} is {part['kind']} and is bound to the {kind} type {player}")
                elif part["kind"] == "value" and part["primitive"] not in (None, primitive):
                    found.setdefault("kind-mismatch", []).append(
                        f"part {part['name']} is {part['primitive']} and is bound to the {primitive} type {player}")
        constants = {"$" + name for name in (*need["constants"], *need["fixed"])}
        groups = [{term for term in atom["bind"].values() if _variable(term)} - constants for atom in clause["body"]]
        merged = True
        while merged:
            merged = False
            for index, group in enumerate(groups):
                for other in groups[index + 1:]:
                    if group & other:
                        group |= other
                        groups.remove(other)
                        merged = True
                        break
                if merged:
                    break
        if len(groups) > 1:
            found.setdefault("join-not-connected", []).append(f"the body falls into {len(groups)} groups sharing no variable")
    for part in need["parts"]:
        if part["name"] not in bound:
            found.setdefault("part-not-bound", []).append(f"no head role holds part {part['name']}")
    return found


# --- Made-up instances ---

class _Fresh:
    """Distinct made-up values, by the object type that plays the role."""

    def __init__(self):
        self.count = 0

    def value(self, shape: _Shape, object_type: str, used: set[tuple[str, str]]) -> Any:
        """A value for OBJECT_TYPE; where the type has few values, one that USED does not hold for this type.

        USED holds pairs of an object type and a value's token: a value of
        another type that happens to read the same takes nothing away.
        """
        self.count += 1
        allowed = shape.allowed.get(object_type)
        if allowed:
            return next((value for value in allowed if (object_type, _token(value)) not in used), allowed[0])
        primitive = shape.primitive(object_type)
        if primitive in ("Integer", "Duration"):
            return 1000 + self.count
        if primitive in ("Float", "Number"):
            return 1000.5 + self.count
        if primitive == "Rational":
            return f"{2001 + 2 * self.count}/2"
        if primitive == "Decimal":
            return f"{1000 + self.count}.5"
        if primitive == "Date":
            return (date(2001, 1, 1) + timedelta(days=self.count)).isoformat()
        if primitive == "DateTime":
            return (datetime(2001, 1, 1, tzinfo=UTC) + timedelta(hours=self.count)).isoformat()
        if primitive == "Boolean":
            return next((value for value in (False, True) if (object_type, _token(value)) not in used), False)
        return f"{object_type}-{self.count}"


COMPUTED = "a part is computed, not read from a stored role"


def _unfolded(shape: _Shape, atoms: list[dict], values: dict | None = None, link: dict | None = None,
              *, projected: bool = False) -> list[tuple[str, dict]] | str:
    """Expand positive bodies. With no assignments, check size and cycles only.

    Each rule invocation has a private namespace. Equate repeated head
    positions before fitting references, including earlier occurrences and
    values supplied by the caller. Keep links for the uniqueness chase.
    """
    result = []
    pending = [(atom["fact_type"], atom["bind"], ()) for atom in reversed(atoms)]
    reserved = {term for _, bind, _ in pending for term in bind.values() if _variable(term)}
    counter = 0
    if link is None:
        link = {}

    def equate(left, right):
        left, right = _find(link, left), _find(link, right)
        if not _variable(left):
            left, right = right, left
        if not _variable(left):
            return _token(left) == _token(right)
        if _variable(right):
            if left == right:
                return True
            link[right] = left
            if right not in values:
                return True
            right = values.pop(right)
        return _token(values.setdefault(left, right)) == _token(right)

    while pending:
        if len(result) + len(pending) > MAX_UNFOLDED_ATOMS:
            raise NeedsError("binding", f"unfolds to more than {MAX_UNFOLDED_ATOMS} atoms")
        fact_type, bind, path = pending.pop()
        rule = shape.derived(fact_type)
        if rule is None:
            result.append((fact_type, bind))
            continue
        if fact_type in path:
            raise NeedsError("binding", f"unfolds without end: the rule of {fact_type} leads back to itself")
        clauses = iter_derivation_clauses(rule)
        if len(result) + len(pending) + sum(len(c["body"]) for c in clauses) > MAX_UNFOLDED_ATOMS:
            raise NeedsError("binding", f"unfolds to more than {MAX_UNFOLDED_ATOMS} atoms")
        if values is None:
            pending.extend((atom["fact_type"], atom["bind"], (*path, fact_type))
                           for clause in clauses for atom in clause["body"])
            continue
        if len(clauses) != 1:
            return f"cannot unfold {fact_type} with clauses"
        clause, = clauses
        if clause.get("aggregate") or any(isinstance(term, dict) for term in clause["head"].values()):
            return COMPUTED
        if clause.get("where"):
            return f"cannot unfold {fact_type} with where"
        if clause.get("negate"):
            # A fully projected anti-join can be checked by the original
            # evaluator when all its inputs are in the positive witness.
            leaves, complete, _ = shape.dependencies[fact_type]
            positive = set()
            for atom in clause["body"]:
                name = atom["fact_type"]
                positive.update(shape.dependencies[name][0] if shape.derived(name) else [name])
            if path or not projected or not complete or not leaves <= positive:
                return f"cannot unfold {fact_type} with negate"
        rename = {}
        for role, term in clause["head"].items():
            if role in bind:
                target = rename.setdefault(term, bind[role]) if _variable(term) else term
                if not equate(bind[role], target):
                    return "conflicting assignments to a derived head"
        for atom in reversed(clause["body"]):
            inner = {}
            for role, term in atom["bind"].items():
                if _variable(term) and term not in rename:
                    counter += 1
                    while f"$u{counter}" in reserved:
                        counter += 1
                    rename[term] = f"$u{counter}"
                inner[role] = rename.get(term, term) if _variable(term) else term
            pending.append((atom["fact_type"], inner, (*path, fact_type)))
    if values is None or not link:
        return result
    return [(name, {role: _find(link, term) for role, term in bind.items()}) for name, bind in result]


def _reference_rows_fit(shape: _Shape, atoms: list[tuple[str, dict[str, Any]]], values: dict[str, Any],
                        budget: list[int] | None = None) -> bool | None:
    """Value the variables of the reference-owned ATOMS from rows that fit the whole body together.

    At each step the atom with the most roles already valued is tried next
    (then the one with the fewest rows), so a variable one atom values
    narrows the next: the order does not read how the body orders its atoms
    or spells its variables. None when the search limit was reached before an
    answer.
    """
    owned = [(fact_type, bind) for fact_type, bind in atoms if fact_type in shape.reference]
    if budget is None:
        budget = [MAX_REFERENCE_STEPS]

    def rank(atom: tuple[str, dict[str, Any]], current: dict[str, Any]) -> tuple:
        fact_type, bind = atom
        valued = {role: (term if not _variable(term) else current[term]) for role, term in bind.items()
                  if not _variable(term) or term in current}
        return (-len(valued), len(shape.reference[fact_type]), fact_type, _token(valued), _token(sorted(bind)))

    def fit(left: list[tuple[str, dict[str, Any]]], current: dict[str, Any]) -> bool:
        if not left:
            values.update(current)
            return True
        chosen = min(range(len(left)), key=lambda position: rank(left[position], current))
        fact_type, bind = left[chosen]
        rest = left[:chosen] + left[chosen + 1:]
        for row in shape.reference[fact_type]:
            budget[0] -= 1
            if budget[0] < 0:
                return False
            trial = dict(current)
            if all(_token(trial.setdefault(term, row.get(role)) if _variable(term) else term) == _token(row.get(role))
                   for role, term in bind.items()) and fit(rest, trial):
                return True
        return False

    found = fit(owned, dict(values))
    return None if not found and budget[0] < 0 else found


SEARCH_LIMIT = "the search for fitting reference rows reached its limit"


def _instance(shape: _Shape, atoms: list[tuple[str, dict[str, Any]]], values: dict[str, Any], fresh: _Fresh,
              used: frozenset[tuple[str, str]] = frozenset(), budget: list[int] | None = None) -> dict[str, Any] | str | None:
    """A made-up instance of ATOMS: VALUES gains a reference row's or a fresh value per unvalued variable.

    ``free`` names the variables that got a fresh value: only those may give
    way when a uniqueness constraint ties two rows. ``link`` maps a variable
    to the one it was made equal to. USED holds, by object type, the tokens of
    values another instance already has: a value-constrained variable avoids
    them where it can. None when no reference row fits; SEARCH_LIMIT when that is unknown.
    """
    fitted = _reference_rows_fit(shape, atoms, values, budget)
    if not fitted:
        return SEARCH_LIMIT if fitted is None else None
    stored = [(fact_type, bind) for fact_type, bind in atoms if fact_type not in shape.reference]
    free: set[str] = set()
    taken = set(used)
    for fact_type, bind in stored:
        players = shape.roles(fact_type)
        for role, term in bind.items():
            if _variable(term) and term not in values:
                values[term] = fresh.value(shape, players[role], taken)
                taken.add((players[role], _token(values[term])))
                free.add(term)
    return {"atoms": stored, "values": values, "free": free, "link": {}}


def _root(instance: dict[str, Any], variable: str) -> str:
    return _find(instance["link"], variable)


def _value(instance: dict[str, Any], variable: str) -> Any:
    return instance["values"][_root(instance, variable)]


def _bound_rows(shape: _Shape, instance: dict[str, Any]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    """Each row of INSTANCE with, per role, the variable that fills it (None for a literal)."""
    rows = []
    for fact_type, bind in instance["atoms"]:
        if set(bind) != set(shape.roles(fact_type)):
            continue
        roots = {role: _root(instance, term) if _variable(term) else None for role, term in bind.items()}
        rows.append((fact_type, {role: bind[role] if roots[role] is None else instance["values"][roots[role]]
                                 for role in bind}, roots))
    return rows


def _rows(shape: _Shape, instance: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    return [(fact_type, row) for fact_type, row, _roots in _bound_rows(shape, instance)]


def _chase(shape: _Shape, first: list[tuple[str, dict[str, Any]]], instance: dict[str, Any]) -> bool:
    """Make INSTANCE consistent with itself and with the rows FIRST under alethic uniqueness.

    Where two rows have one key, a free variable of INSTANCE takes the other
    row's value; two free variables become one. Returns whether two values
    that are not free had to differ: then no such instance exists.
    """
    values, free, link = instance["values"], instance["free"], instance["link"]
    for _ in range(len(free) + 2):
        changed = conflict = False
        seen: dict[tuple, tuple[dict[str, Any], dict[str, Any] | None]] = {}
        for fact_type, row, roots in (*((fact_type, row, None) for fact_type, row in first),
                                      *_bound_rows(shape, instance)):
            for key in shape.keys.get(fact_type, ()):
                identity = (fact_type, key, tuple(_token(row[role]) for role in key))
                kept, kept_roots = seen.setdefault(identity, (row, roots))
                for role, value in row.items():
                    if _token(kept[role]) == _token(value):
                        continue
                    mine = roots[role] if roots is not None and roots[role] in free else None
                    theirs = kept_roots[role] if kept_roots is not None and kept_roots[role] in free else None
                    if mine is not None and theirs is not None:
                        link[mine] = theirs
                        free.discard(mine)
                    elif mine is not None:
                        values[mine] = kept[role]
                        free.discard(mine)
                    elif theirs is not None:
                        values[theirs] = value
                        free.discard(theirs)
                    else:
                        conflict = True
                        continue
                    changed = True
                    break
                if changed:
                    break
            if changed:
                break
        if not changed:
            return conflict
    return True


def _token(value: Any) -> str:
    return json.dumps(value, sort_keys=True)


def _population(model_id: str, shape: _Shape, rows: list[tuple[str, dict[str, Any]]]) -> dict[str, Any]:
    stored = sorted(key for key in shape.players if shape.derived(key) is None)
    facts: dict[str, list[dict[str, Any]]] = {}
    for fact_type, row in rows:
        if row not in facts.setdefault(fact_type, []):
            facts[fact_type].append(row)
    return {"population": {"model": "model.orm.yaml", "model_id": model_id, "source": "synthetic", "covers": stored},
            "facts": facts}


# --- Neighbours ---

class _Limit(Exception):
    """An incomplete search or probe. Earlier counterexamples still stand."""


def _find(parent, item):
    while item in parent:
        item = parent[item]
    return item


def _overlays(atoms, targets, parent, budget, *, neighbour=False):
    """Stream all maximum one-to-one fits, without retaining a frontier.

    Try sizes downwards from the multiset intersection. Every edge tried
    costs a step, including incompatible pairs. Clause literals unify only
    with equal literals. Neighbours resolve competing values by source.
    """
    choices = [[i for i, (name, _) in enumerate(targets) if name == fact] for fact, _ in atoms]
    maximum = sum((Counter(name for name, _ in atoms) & Counter(name for name, _ in targets)).values())

    def lay(position, remaining, matched, equal):
        if position == len(atoms):
            yield matched, equal
            return
        _, bind = atoms[position]
        for target in (*choices[position], None):
            budget[0] -= 1
            if budget[0] < 0:
                subject = "neighbours" if neighbour else "clauses"
                raise _Limit(f"the search for how the {subject} fit together reached its limit")
            if target is None:
                if remaining < len(atoms) - position:
                    yield from lay(position + 1, remaining, (*matched, None), equal)
                continue
            if not remaining or target in matched:
                continue
            other = targets[target][1]
            trial = equal.copy()
            for role in bind.keys() & other.keys():
                left, right = _find(trial, bind[role]), _find(trial, other[role])
                if left == right:
                    continue
                if not neighbour and left[0] == "literal":
                    if right[0] == "literal":
                        break
                    left, right = right, left
                trial[left] = right
            else:
                yield from lay(position + 1, remaining - 1, (*matched, target), trial)

    for size in range(maximum, -1, -1):
        found = False
        for matched, equal in lay(0, size, (), parent):
            found = True
            merged = targets.copy()
            for (fact, bind), target in zip(atoms, matched, strict=True):
                if target is None:
                    merged.append((fact, bind))
                else:
                    merged[target] = (fact, {**bind, **targets[target][1]})
            yield merged, equal
        if found:
            return


def _part_names(need: dict[str, Any], clause: dict[str, Any]) -> dict[str, list[str]]:
    """Body variable to the parts CLAUSE's head binds to it."""
    result: dict[str, list[str]] = {}
    for name, variable in _part_variables(need, clause).items():
        result.setdefault(variable, []).append(name)
    return result


def _held(need: dict[str, Any]) -> dict[tuple[str, str], set[str]]:
    """Fact type and role to the parts a binding holds there, in any clause."""
    result: dict[tuple[str, str], set[str]] = {}
    for clause in need["clauses"]:
        parts = _part_names(need, clause)
        for atom in clause["body"]:
            for role, term in atom["bind"].items():
                if term in parts:
                    result.setdefault((atom["fact_type"], role), set()).update(parts[term])
    return result


def _fact_types(need: dict[str, Any]) -> set[str]:
    return {atom["fact_type"] for clause in need["clauses"] for atom in clause["body"]}


def _is_neighbour(need: dict[str, Any], other: dict[str, Any]) -> bool:
    """Whether OTHER means something else than NEED over fact types they share."""
    if not _fact_types(need) & _fact_types(other):
        return False
    if need["grain"] != other["grain"]:
        return True
    mine, theirs = _held(need), _held(other)
    return any(not mine[key] & theirs[key] for key in mine.keys() & theirs.keys())


def _merged(need, clause, other, theirs, given, budget):
    """Question constants are shared by name. A binding constant, like a
    literal, fixes only the position where it occurs, never a join key.
    """
    def nodes(owner, side, body):
        def node(term, position, role):
            if _variable(term):
                name = term[1:]
                if name in owner["constants"]:
                    return ("given", name)
                if name not in owner["fixed"]:
                    return ("variable", side, name)
                term = owner["fixed"][name]
            return ("literal", side, position, term, role)

        return [(atom["fact_type"], {role: node(term, i, role) for role, term in atom["bind"].items()})
                for i, atom in enumerate(body)]

    mine = nodes(need, "need", clause["body"])
    targets = nodes(other, "other", theirs["body"])
    for merged, parent in _overlays(mine, targets, {}, budget, neighbour=True):
        members = {}
        for item in parent.keys() | set(parent.values()):
            members.setdefault(_find(parent, item), []).append(item)
        yield _settled(need, clause, other, theirs, given, merged, parent, members)


def _settled(need, clause, other, theirs, given, merged, parent, members):
    """Resolve one fit. Reject incompatible assignments at equal priority."""
    parameters = {part["name"] for part in need["parts"] if part["parameter"]}
    shared = parameters | {part["name"] for part in need["parts"] if part["kind"] == "entity"}
    their_parts, my_parts = _part_names(other, theirs), _part_names(need, clause)
    values: dict[str, Any] = {}
    names: dict[tuple, Any] = {}

    def settle(root: tuple) -> Any:
        if root in names:
            return names[root]
        group = members.get(root, [root])
        ranked: list[tuple[int, Any]] = []
        mine_here: set[str] = set()
        theirs_here: set[str] = set()
        for item in group:
            if item[0] == "literal":
                ranked.append((0 if item[1] == "other" else 4, item[3]))
            elif item[0] == "given":
                ranked.append((-1, need["constants"][item[1]]) if item[1] in need["constants"]
                              else (1, other["constants"][item[1]]))
            elif item[1] == "need":
                mine_here.update(held for held in my_parts.get("$" + item[2], ()) if held in shared and held in given)
            else:
                theirs_here.update(their_parts.get("$" + item[2], ()))
        # Which part's value the place shares, decided over every part held there, in no order of writing:
        # a parameter always; another entity part unless the neighbour holds only parts of other names here.
        parts = mine_here & parameters
        if not parts:
            parts = mine_here & theirs_here if theirs_here else mine_here
        if ranked:
            priority = min(rank for rank, _ in ranked)
            choices = {value for rank, value in ranked if rank == priority}
            names[root] = choices.pop() if len(choices) == 1 else None
        else:
            names[root] = f"$m{len(names)}"
            shared_values = {given[part] for part in parts}
            if len(shared_values) > 1:
                return None
            if shared_values:
                values[names[root]] = shared_values.pop()
        return names[root]

    result = []
    for fact, bind in merged:
        written = {role: settle(_find(parent, term)) for role, term in bind.items()}
        if None in written.values():
            return None
        result.append({"fact_type": fact, "bind": written})
    return result, values


# --- The check ---

def _head_types(shape: _Shape, need: dict[str, Any]) -> dict[str, str]:
    """The object type of each head role of NEED's binding, in head order; refuses a role with no one type."""
    clauses = [_substituted(need, clause) for clause in need["clauses"]]
    candidates: dict[str, set[str]] = {}
    for clause in clauses:  # a variable is local to its clause
        players: dict[str, set[str]] = {}
        for atom in clause["body"]:
            for role, term in atom["bind"].items():
                if _variable(term):
                    players.setdefault(term, set()).add(shape.roles(atom["fact_type"])[role])
        for name, term in clause["head"].items():
            if _variable(term) and term in players:
                candidates.setdefault(name, set()).update(players[term])
    types: dict[str, str] = {}
    for name in clauses[0]["head"]:
        object_type = need["head_types"].get(name)
        if object_type is None:
            # Every clause and every atom has its say, in no order: the one type all the others are, or a refusal.
            found = candidates.get(name, set())
            widest = sorted(kind for kind in found
                            if all(kind == other or kind in shape.index.supertype_closure(other) for other in found))
            if len(widest) != 1:
                raise NeedsError(f"need {need['id']}", f"head role {name!r} has no one type: "
                                 + ("bind it in the body or give head_types" if not found else "give head_types"))
            object_type = widest[0]
        types[name] = object_type
    return types


def _result_fact_type(shape: _Shape, need: dict[str, Any], identifier: str) -> dict[str, Any]:
    clauses = [_substituted(need, clause) for clause in need["clauses"]]
    roles = [{"object_type": object_type, "role_name": name} for name, object_type in _head_types(shape, need).items()]
    reading = identifier.replace("_", " ") + " " + " ".join("{" + r["object_type"] + ":" + r["role_name"] + "}" for r in roles)
    rule = clauses[0] if len(clauses) == 1 else {"clauses": clauses}
    fact_type = {"id": identifier, "reading": reading, "roles": roles, "derivation": "derived", "storage": "computed",
                 "derivation_rule": rule}
    # An unattended root asks every fact type it owns for a cited passage, and the result fact type is the root's
    # for the length of the check. It cites what it reads: the passages of the fact types in its clauses. Where
    # those are reviewed declarations that cite none, it cites the passages of the root's other declarations.
    read = [atom["fact_type"] for clause in clauses for key in ("body", "negate") for atom in clause.get(key, ())]
    spans = [span for name in dict.fromkeys(read) for span in shape.spans.get(name, ())]
    if not spans and shape.unattended:
        if shape.fallback is None:
            raise NeedsError(f"need {need['id']}", "no citable source passage for the binding")
        spans = [shape.fallback]
    if spans:
        fact_type["provenance"] = {"spans": spans}
    return fact_type


def _every_clause(need: dict[str, Any]):
    """The bodies of all clauses as one body: one instance that satisfies every clause.

    The clauses share their parameters and entity parts: a head variable
    that holds such a part is one term in every clause. Each later clause is
    then laid over the body so far: as many of its atoms as can be are taken
    to be atoms already there (same fact type, the terms of each role made
    equal, no two different literals made equal). Making terms equal works
    both ways, so a variable of the body so far may become a variable or a
    literal of the later clause as well as the reverse. The other atoms are
    added. Carry each equally large fit through every remaining clause.
    """
    clauses = [_substituted(need, clause) for clause in need["clauses"]]
    shared = {part["name"] for part in need["parts"] if part["parameter"] or part["kind"] == "entity"}
    roles = {need["part_roles"].get(name, name) for name in shared}

    def node(index: int, term: Any) -> tuple:
        return ("variable", index, term) if _variable(term) else ("literal", type(term).__name__, _token(term), term)

    parent: dict[tuple, tuple] = {}
    # A variable may hold several shared roles. Finish their equivalence
    # classes before deciding whether a class has one unambiguous literal.
    assignments = []
    for role in sorted(roles):
        held = [node(index, clause["head"][role]) for index, clause in enumerate(clauses) if role in clause["head"]]
        variables = [term for term in held if term[0] == "variable"]
        if not variables:
            continue
        root = _find(parent, variables[0])
        for other in variables[1:]:
            other = _find(parent, other)
            if other != root:
                parent[other] = root
        assignments.extend((root, term) for term in held if term[0] == "literal")
    literals = {}
    for variable, literal in assignments:
        literals.setdefault(_find(parent, variable), set()).add(literal)
    for root, choices in literals.items():
        if len(choices) == 1:
            parent[root] = choices.pop()
    merged = [(atom["fact_type"], {role: node(0, term) for role, term in atom["bind"].items()})
              for atom in clauses[0]["body"]]
    budget = [MAX_MATCH_STEPS]

    def extend(index, body, equal):
        if index == len(clauses):
            yield _written(body, equal)
            return
        atoms = [(atom["fact_type"], {role: node(index, term) for role, term in atom["bind"].items()})
                 for atom in clauses[index]["body"]]
        for joined, trial in _overlays(atoms, body, equal, budget):
            yield from extend(index + 1, joined, trial)

    yield from extend(1, merged, parent)


def _written(merged, parent):
    names: dict[tuple, str] = {}
    result, done = [], set()
    for fact_type, bind in merged:
        written = {}
        for role, term in bind.items():
            term = _find(parent, term)
            written[role] = term[3] if term[0] == "literal" else names.setdefault(term, f"$c{len(names)}")
        key = (fact_type, _token(written))
        if key not in done:
            done.add(key)
            result.append({"fact_type": fact_type, "bind": written})
    return result


def _unbound(need: dict[str, Any]) -> bool:
    """Whether a head variable lacks a body atom in a way that is a part not bound; any other is refused.

    A part that no clause binds is ``part-not-bound`` and the need is not
    evaluated. A head variable that its own clause does not bind while
    another clause binds the part, or that holds no part, makes the binding
    one the derivation grammar refuses.
    """
    nowhere = {part["name"] for part in need["parts"]}
    for clause in need["clauses"]:
        nowhere -= set(_part_variables(need, clause))
    roles: dict[str, set[str]] = {}
    for part in need["parts"]:
        roles.setdefault(need["part_roles"].get(part["name"], part["name"]), set()).add(part["name"])
    result = False
    for clause in need["clauses"]:
        bound = {term for atom in clause["body"] for term in atom["bind"].values()}
        bound.add((clause.get("aggregate") or {}).get("as"))
        for role, term in _substituted(need, clause)["head"].items():
            if not _variable(term) or term in bound:
                continue
            if not roles.get(role) or not roles[role] <= nowhere:
                raise NeedsError(f"need {need['id']}", f"head role {role!r} holds {term}, which no body atom of its clause binds")
            result = True
    return result


PROTECTED = "the binding reads a role that declares redact: its rows are not read"


def check_need(shape: _Shape, need: dict[str, Any], needs: list[dict[str, Any]], evaluate, *,
               skip: bool = False, protected: bool = False, evaluate_clause=None) -> dict[str, Any]:
    """One need's report. EVALUATE maps rows to the binding's rows, or to a reason string.

    NEEDS are the needs it may be compared with: a protected one is not among
    them. EVALUATE_CLAUSE maps a clause's position and rows to what that
    clause alone returns; with it, each clause of several has to return a
    row of its own from its own instance. With SKIP nothing is evaluated (a
    part is not bound). With PROTECTED nothing is built or compared either:
    no value the binding reads may show.
    """
    found = _static(need, shape)
    unchecked: list[str] = []
    spent = [0]

    def rows_of(rows, clause_index=None):
        spent[0] += 1
        if spent[0] > MAX_SCENARIOS:
            raise _Limit(f"more than {MAX_SCENARIOS} made-up populations for one need")
        if clause_index is not None:
            return evaluate_clause(clause_index, rows)
        return evaluate(rows)

    # Tied overlays that fail before evaluation still cost reference work.
    reference_budget = [MAX_REFERENCE_STEPS]

    def instance(atoms, values, used=frozenset(), *, projected=False):
        link = {}
        stored = _unfolded(shape, atoms, values, link, projected=projected)
        if isinstance(stored, str):
            return stored
        made = _instance(shape, stored, values, fresh, used, reference_budget)
        if made == SEARCH_LIMIT:
            raise _Limit(SEARCH_LIMIT)
        if isinstance(made, dict):
            made["link"] = link
        return made

    fresh = _Fresh()

    def probe():
        budget = [MAX_MATCH_STEPS]
        baselines = []
        for index, clause in enumerate(need["clauses"]):
            binding = _substituted(need, clause)
            body = binding["body"]
            projected = (len(body) == len(need["clauses"]) == 1
                         and set(body[0]["bind"]) == set(shape.roles(body[0]["fact_type"]))
                         and set(body[0]["bind"].values()) <= set(binding["head"].values()))
            conditional = projected and any(c.get("negate") for c in
                iter_derivation_clauses(shape.derived(body[0]["fact_type"])))

            def witnessed(made, rows, head=binding["head"]):
                return _token({role: _value(made, term) if _variable(term) else term
                               for role, term in head.items()}) in rows

            own = instance(body, {}, projected=projected)
            if isinstance(own, str):
                unchecked.append(f"clause {index + 1}: {own}")
                continue
            if not isinstance(own, dict):
                unchecked.append(f"clause {index + 1}: no row from a true instance "
                                 f"({own or 'no reference row fits the body'})")
                continue
            if _chase(shape, [], own):
                unchecked.append(f"clause {index + 1}: the model's uniqueness constraints leave no instance of the body")
                continue
            first = _rows(shape, own)
            base = rows_of(first)
            if isinstance(base, str) or not base:
                unchecked.append(f"clause {index + 1}: no row from a true instance ({base or 'the binding returned nothing'})")
                continue
            if conditional and not witnessed(own, base):
                unchecked.append(f"clause {index + 1}: the projected witness did not survive negation")
                continue
            if evaluate_clause is not None and len(need["clauses"]) > 1:
                alone = rows_of(first, index)
                if isinstance(alone, str) or not alone:
                    unchecked.append(f"clause {index + 1}: no row from a true instance "
                                     f"({alone or 'the clause returned nothing'})")
                    continue
            parts = _part_variables(need, clause)
            if any(_root(own, variable) not in own["values"] for variable in parts.values()):
                # A part the binding computes: the made-up values do not hold it, so no second instance can share it.
                unchecked.append(f"clause {index + 1}: a part is computed, not read from a stored role")
                continue
            baselines.append(len(base))
            if need["rows_per_instance"] == 1 and len(base) > 1:
                found.setdefault("instances-cross-joined", []).append(f"one instance returned {len(base)} rows")
            given = {name: _value(own, variable) for name, variable in parts.items()}
            used = frozenset((shape.roles(fact_type)[role], _token(value))
                             for fact_type, row in first for role, value in row.items())
            for other in needs:
                if other is need or not _is_neighbour(need, other):
                    continue
                for theirs in other["clauses"]:
                    for fit in _merged(need, clause, other, theirs, given, budget):
                        if fit is None:
                            continue
                        merged, shared = fit
                        near = instance(merged, shared, used)
                        if near is None:
                            continue
                        if isinstance(near, str):
                            unchecked.append(f"neighbour {other['id']}: {near}")
                            continue
                        if _chase(shape, first, near):
                            continue  # the model's uniqueness constraints leave no such instance beside this one
                        both = rows_of(first + _rows(shape, near))
                        if isinstance(both, str):
                            unchecked.append(f"neighbour {other['id']}: {both}")
                        elif both != base:
                            found.setdefault("neighbour-matched", []).append(
                                f"an instance of {other['id']} changes the rows from {len(base)} to {len(both)}")
            parameters = {part["name"] for part in need["parts"] if part["parameter"]}
            for name in sorted(parts):
                if need["rows_per_instance"] == 1 and parameters == {name}:
                    continue  # one instance per parameter value: a second one sharing it is the same instance
                second = instance(body, {parts[name]: given[name]}, used, projected=projected)
                if second is None:
                    continue
                if isinstance(second, str):
                    unchecked.append(f"two instances sharing {name}: {second}")
                    continue
                if _chase(shape, first, second):
                    continue  # the model's uniqueness constraints leave no second instance here
                rows = _rows(shape, second)
                alone, both = rows_of(rows), rows_of(first + rows)
                if isinstance(alone, str) or isinstance(both, str):
                    unchecked.append(f"two instances sharing {name}: {alone if isinstance(alone, str) else both}")
                elif conditional and not witnessed(second, alone):
                    unchecked.append(f"two instances sharing {name}: the projected witness did not survive negation")
                elif both != base | alone:
                    found.setdefault("instances-cross-joined", []).append(
                        f"two instances sharing {name} return {len(both)} rows where {len(base | alone)} are wanted")
        if len(need["clauses"]) > 1 and len(baselines) == len(need["clauses"]):
            for joined in _every_clause(need):
                made = instance(joined, {})
                if isinstance(made, str):
                    unchecked.append(f"an instance of every clause: {made}")
                elif made is not None and not _chase(shape, [], made):
                    both = rows_of(_rows(shape, made))
                    if isinstance(both, str):
                        unchecked.append(f"an instance of every clause: {both}")
                    elif len(both) > max(baselines):
                        found.setdefault("neighbour-matched", []).append(
                            f"an instance of every clause returns {len(both)} rows where {max(baselines)} are wanted")

    if protected:
        unchecked.append(PROTECTED)
    elif "join-not-connected" not in found and not skip:
        try:
            probe()
        except _Limit as error:
            unchecked.append(str(error))
    failures = [outcome for outcome in OUTCOMES if outcome in found]
    outcome = failures[0] if failures else ("unchecked" if unchecked else "pass")
    return {"id": need["id"], "outcome": outcome, "also": failures[1:],
            "findings": [{"outcome": name, "detail": detail} for name in failures for detail in dict.fromkeys(found[name])],
            "unchecked": list(dict.fromkeys(unchecked))}


def load_needs(path: str | Path) -> dict[str, Any]:
    """The needs file at PATH, read under the size cap; raises NeedsError."""
    from gnd.datafile import DataFileError, read_data_file

    try:
        # The guarded reader of model files, without the authoring keys a model file may carry.
        document = read_data_file(path, max_bytes=MAX_BYTES, explicit_strings=True)
    except DataFileError as error:
        raise NeedsError("$", str(error)) from error
    return parse_needs(document)


def check(model: str | Path, needs: str | Path, *, population: str | Path | None = None) -> tuple[dict[str, Any], int]:
    """The round-trip report for the needs file NEEDS over MODEL, and its exit code.

    Exit 1 when a need fails, else 4 when one could not be checked, else 0.
    With POPULATION each need also reports its binding's rows over it.
    """
    from ruamel.yaml.error import YAMLError

    from gnd import api
    from gnd.datafile import load_model_file
    from gnd.errors import ModelLoadError, ModelValidationError, PopulationLoadError
    from gnd.model import load_model_bytes, load_model_bytes_composed, resolve_context
    from gnd.model_queries import reference_fact_ids
    from gnd.population import MAX_POPULATION_BYTES, load_population_bytes
    from gnd.redaction import RedactionPolicy
    from gnd.safefs import read_bytes_bounded

    parsed = load_needs(needs)
    loaded = load_model_file(model)
    shape = _Shape(loaded)
    # The document as it was written: a key the model leaves out stays out, whatever its version allows.
    shown = loaded.model_dump(mode="json", exclude_none=True, exclude_unset=True, exclude={"warnings"})
    if loaded.reference_populations:
        # Fit against the authenticated snapshot. Evaluation keeps ownership
        # and coverage with the loader, including reference-only populations.
        context = resolve_context(loaded)
        for declaration in loaded.reference_populations:
            for fact_type in reference_fact_ids(declaration):
                shape.reference[fact_type] = []
        for reference in context._populations:
            for fact_type, rows in reference.facts.items():
                shape.reference[fact_type] = list(rows)
    base = {key: value for key, value in shown.items() if key != "fact_types"}
    folder = Path(model).absolute().parent
    stored = list(shape.index.iter_fact_types())
    composed = bool(shown.get("includes"))
    if composed:
        # A root that includes other files is bound as it is written: its own document with the
        # result fact type added, composed again under its folder. The included files keep their
        # own standing (a reviewed file's confirmed rules stay the reviewed file's).
        from gnd.discover.output import candidate_text
        from gnd.model import parse_model_document

        own = parse_model_document(read_bytes_bounded(model, max_bytes=MAX_POPULATION_BYTES), source=model)
        base = {key: value for key, value in own.items() if key != "fact_types"}
        stored = [fact for fact in own.get("fact_types") or []]
    taken = {str(key) for key in (*shape.players, *(item.get("id") for item in shown.get("object_types", [])),
                                  *(rule.get("id") for _ref, rule, _fact in shape.index.iter_constraints()))}
    # Every need is read against the model before any is checked: a later need the model refuses
    # refuses the file, whatever its place.
    base_policy = RedactionPolicy.from_model(loaded)
    prepared = []
    for position, need in enumerate(parsed["needs"]):
        _fit(need, shape)
        skip = _unbound(need)
        for clause in need["clauses"]:
            _unfolded(shape, clause["body"])
        identifier = f"{RESULT_PREFIX}{position}"
        while identifier in taken:
            identifier += "_"
        bound_model = None
        inputs = {atom["fact_type"] for clause in need["clauses"] for key in ("body", "negate")
                  for atom in clause.get(key, ())}
        protected = any(base_policy.fact_roles(name) or base_policy.derivation_roles(name) for name in inputs)
        alone: list[Any] = []

        def bind(fact_type: dict[str, Any], need=need):
            try:
                document = {**base, "fact_types": [*stored, fact_type]}
                if composed or loaded.reference_populations:
                    data = candidate_text(document) if composed and Path(model).suffix != ".json" else json.dumps(document)
                    return load_model_bytes_composed(data.encode(), source=Path(model).absolute(), root=folder)
                return load_model_bytes(json.dumps(document).encode(), source="needs-check.json")
            except ModelValidationError as error:
                codes = ", ".join(sorted({issue.rule_id for issue in error.issues}))
                raise NeedsError(f"need {need['id']}", f"the model refuses the binding: {codes}") from error
            except ModelLoadError as error:
                raise NeedsError(f"need {need['id']}", "the model refuses the binding") from error

        if not skip:
            whole = _result_fact_type(shape, need, identifier)
            bound_model = bind(whole)
            policy = RedactionPolicy.from_model(bound_model)
            protected = protected or bool(policy.fact_roles(identifier) or policy.derivation_roles(identifier))
            if len(need["clauses"]) > 1 and not protected:
                # Each clause on its own, with the head types the whole binding has.
                types = _head_types(shape, need)
                alone = [bind(_result_fact_type(shape, {**need, "clauses": [clause], "head_types": types}, identifier))
                         for clause in need["clauses"]]
        prepared.append((need, identifier, skip, bound_model, protected, alone))
    population_bytes = None
    if population is not None:
        # One read of the caller's population serves both its admission and the rows: admitted as
        # gnd check admits it, reference ownership included.
        try:
            population_bytes = read_bytes_bounded(population, max_bytes=MAX_POPULATION_BYTES)
            gold = load_population_bytes(population_bytes, source=Path(population), model=loaded)
        except OSError:
            raise
        except (YAMLError, ArithmeticError, AssertionError, AttributeError, LookupError, TypeError, ValueError,
                RecursionError) as error:  # over the cap, not UTF-8, or a YAML tag whose constructor fails
            raise PopulationLoadError("the population is not one this reader accepts") from error
        if api.check(loaded, gold).get("exit_code") in (3, 70):
            raise PopulationLoadError("the model refuses the population")
    budget = [MAX_EVALUATIONS]
    reports = []
    # A protected need is compared with nothing and nothing is compared with it: no other need's
    # scenario is built from its body.
    comparable = [need for need, _identifier, _skip, _model, protected, _alone in prepared if not protected]
    for need, identifier, skip, bound_model, protected, alone in prepared:

        def rows_over(document: Any, *, limited: bool = True, identifier=identifier, bound_model=bound_model):
            if limited:
                if budget[0] <= 0:
                    raise _Limit(f"more than {MAX_EVALUATIONS} made-up populations for one file")
                budget[0] -= 1
            try:
                if limited:
                    made = load_population_bytes(json.dumps(document).encode(), source="needs-check.pop.json",
                                                 model=bound_model)
                else:
                    made = load_population_bytes(document, source=Path(population), model=bound_model)
            except PopulationLoadError:
                return "the model refuses the made-up population"
            extension = api.check_with_extensions(bound_model, made, fact_types=[identifier])["extensions"][0]
            if extension["status"] != "complete":
                return f"the binding's rows are {extension['status']}"
            return extension["rows"]

        def evaluate(rows, rows_over=rows_over):
            result = rows_over(_population(str(loaded.model_id), shape, rows))
            return result if isinstance(result, str) else frozenset(_token(row) for row in result)

        def evaluate_clause(index, rows, rows_over=rows_over, alone=alone):
            result = rows_over(_population(str(loaded.model_id), shape, rows), bound_model=alone[index])
            return result if isinstance(result, str) else frozenset(_token(row) for row in result)

        report = check_need(shape, need, comparable, evaluate, skip=skip, protected=bool(protected),
                            evaluate_clause=evaluate_clause if alone else None)
        if population_bytes is not None:
            if protected:
                report["population_rows"] = {"status": "protected"}
            elif skip:
                report["population_rows"] = {"status": "not evaluated"}
            else:
                result = rows_over(population_bytes, limited=False)
                if result == "the model refuses the made-up population":
                    raise PopulationLoadError("the model refuses the population")
                report["population_rows"] = ({"status": result} if isinstance(result, str)
                                             else {"status": "complete", "count": len(result), "rows": result})
        reports.append(report)
    counts: dict[str, int] = {}
    for report in reports:
        counts[report["outcome"]] = counts.get(report["outcome"], 0) + 1
    failed = any(report["outcome"] in OUTCOMES for report in reports)
    code = 1 if failed else 4 if counts.get("unchecked") else 0
    return {"format": REPORT_FORMAT, "model_id": str(loaded.model_id), "needs": reports,
            "counts": dict(sorted(counts.items()))}, code


REVIEW_FORMAT = "gnd-needs-review-v1"


def _scalar_key(value: Any) -> tuple[str, Any]:
    """The identity of a scalar as a value constraint compares it: a boolean is not a number, and a number has one value however it is written."""
    from decimal import Decimal

    if isinstance(value, bool):
        return ("boolean", value)
    if isinstance(value, (int, float, Decimal)):
        try:
            return ("number", Decimal(str(value)) if isinstance(value, float) else Decimal(int(value) if isinstance(value, int) else value))
        except ArithmeticError:
            return ("number", repr(value))
    if isinstance(value, str):
        return ("string", str(value))
    return (type(value).__name__, repr(value))


def review(model: str | Path, needs: str | Path) -> tuple[dict[str, Any], int]:
    """The completeness review of NEEDS against the closed lists of MODEL, and its exit code.

    A value a need fixes, as a constant or written in its binding, is read
    with the role its binding gives it. Where that role's player has a closed
    list, a value the list does not allow is an item: the vocabulary cannot
    say what the question asks about. Exit 1 with an item, else 0.
    """
    from gnd.datafile import parse_failures
    from gnd.errors import (
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ReferenceInputError,
    )
    from gnd.model import load_model_bytes_composed
    from gnd.population import MAX_POPULATION_BYTES
    from gnd.safefs import read_bytes_bounded

    parsed = load_needs(needs)
    try:
        # Composed and validated as every reader composes it, without the reference populations: the review reads lists.
        loaded = load_model_bytes_composed(read_bytes_bounded(model, max_bytes=MAX_POPULATION_BYTES), source=Path(model),
                                           root=Path(model).absolute().parent, bind_references=False)
    except (ModelLoadError, ModelValidationError, PopulationLoadError, ReferenceInputError, OSError):
        raise
    except parse_failures() as error:
        raise ModelLoadError("not a model file this reader accepts") from error
    shape = _Shape(loaded)
    items: list[dict[str, Any]] = []
    checked = 0
    for need in parsed["needs"]:
        names = {"$" + name: name for name in (*need["constants"], *need["fixed"])}
        values = {"$" + name: value for name, value in {**need["constants"], **need["fixed"]}.items()}
        seen: set[tuple[Any, ...]] = set()
        for clause in need["clauses"]:
            for key in ("body", "negate"):
                for atom in clause.get(key, ()):
                    roles = shape.players.get(atom["fact_type"], {})
                    for role, term in atom["bind"].items():
                        if _variable(term) and term not in values:
                            continue
                        lists = shape.closed_lists(atom["fact_type"], role)
                        if not lists:
                            continue
                        value = values[term] if _variable(term) else term
                        mark = (*_scalar_key(value), roles[role])
                        if mark in seen:
                            continue
                        seen.add(mark)
                        checked += 1
                        if not all(any(_scalar_key(value) == _scalar_key(listed) for listed in allowed) for allowed in lists):
                            items.append({"need": need["id"], "constant": names.get(term) if _variable(term) else None,
                                          "value": value, "object_type": roles[role], "fact_type": atom["fact_type"],
                                          "role": role})
    report = {"format": REVIEW_FORMAT, "needs": len(parsed["needs"]), "constants_checked": checked,
              "outside_closed_list": items}
    return report, 1 if items else 0


def run(model: str | Path, needs: str | Path, *, population: str | Path | None = None, action: str = "check",
        ) -> tuple[int, dict[str, Any] | None, str | None]:
    """``check`` or ``review`` for a command: the exit code, and the report or the reason there is none."""
    from ruamel.yaml.error import YAMLError

    from gnd.errors import (
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ReferenceInputError,
    )
    from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT

    try:
        report, code = review(model, needs) if action == "review" else check(model, needs, population=population)
    except FileNotFoundError as error:
        return EXIT_NO_INPUT, None, str(error)
    except NeedsError as error:
        return EXIT_ILL_FORMED, None, f"needs file refused: {error}"
    except ModelValidationError as error:
        return EXIT_ILL_FORMED, None, "invalid model: " + ", ".join(sorted({issue.rule_id for issue in error.issues}))
    except (ModelLoadError, PopulationLoadError, ReferenceInputError, YAMLError):
        return EXIT_ILL_FORMED, None, "could not load the model, its references or the population"
    except OSError as error:
        return EXIT_IO, None, str(error)
    return code, report, None
