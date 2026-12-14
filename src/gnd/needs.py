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
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from gnd.model import Model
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
        self.spans: dict[str, list] = {}
        self.allowed: dict[str, list] = {}
        self.keys: dict[str, list[tuple[str, ...]]] = {}
        self.reference: dict[str, list[dict]] = {}
        for fact in index.iter_fact_types():
            rule = fact.get("derivation_rule")
            if isinstance(rule, dict) and fact.get("derivation") == "derived":
                self.rules[str(fact.get("id"))] = rule
            cited = fact.get("provenance")
            if isinstance(cited, dict) and isinstance(cited.get("spans"), list):
                self.spans[str(fact.get("id"))] = cited["spans"]
        for _ref, constraint, fact in index.iter_constraints():
            if fact is None and constraint.get("type") == "value" and isinstance(constraint.get("allowed"), list):
                self.allowed[str(constraint.get("object_type"))] = constraint["allowed"]
            if fact is not None and constraint.get("type") == "uniqueness" and constraint.get("modality") == "alethic":
                key = tuple(ModelIndex.constraint_roles(constraint))
                if key:
                    self.keys.setdefault(str(fact.get("id")), []).append(key)

    def roles(self, fact_type: str) -> dict[str, str]:
        return self.players[fact_type]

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

    def value(self, shape: _Shape, object_type: str, used: set[str]) -> Any:
        """A value for OBJECT_TYPE; where the type has few values, one whose token is not in USED if there is one."""
        self.count += 1
        allowed = shape.allowed.get(object_type)
        if allowed:
            return next((value for value in allowed if _token(value) not in used), allowed[0])
        primitive = shape.primitive(object_type)
        if primitive == "Integer":
            return 1000 + self.count
        if primitive in ("Decimal", "Rational", "Float"):
            return f"{1000 + self.count}.5"
        if primitive == "Date":
            return (date(2001, 1, 1) + timedelta(days=self.count)).isoformat()
        if primitive == "DateTime":
            return (datetime(2001, 1, 1, tzinfo=UTC) + timedelta(hours=self.count)).isoformat()
        if primitive == "Boolean":
            return next((value for value in (False, True) if _token(value) not in used), False)
        return f"{object_type}-{self.count}"


def _unfolded(shape: _Shape, atoms: list[dict[str, Any]], counter: list[int],
              values: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """ATOMS over stored fact types: a derived atom is replaced by its rule's first positive body.

    A variable that a rule's head fills with a literal gets that literal in
    VALUES. A rule that leads back to itself is refused, and so is a body
    that unfolds to more than MAX_UNFOLDED_ATOMS atoms.
    """
    result: list[tuple[str, dict[str, Any]]] = []
    pending: list[tuple[str, dict[str, Any], tuple[str, ...]]] = [
        (atom["fact_type"], dict(atom["bind"]), ()) for atom in reversed(atoms)]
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
        clause = (rule.get("clauses") or [rule])[0]
        counter[0] += 1
        rename = {}
        for role, term in (clause.get("head") or {}).items():
            if role not in bind:
                continue
            if _variable(term):
                rename.setdefault(term, bind[role])
            elif _variable(bind[role]):
                values.setdefault(bind[role], term)
        for atom in reversed(clause.get("body") or []):
            inner = {role: (rename.get(term, f"$u{counter[0]}_{term[1:]}") if _variable(term) else term)
                     for role, term in atom["bind"].items()}
            pending.append((atom["fact_type"], inner, (*path, fact_type)))
    return result


def _reference_rows_fit(shape: _Shape, atoms: list[tuple[str, dict[str, Any]]], values: dict[str, Any]) -> bool | None:
    """Value the variables of the reference-owned ATOMS from rows that fit the whole body together.

    The atoms are tried most constrained first, whatever order the body
    writes them in. None when the search limit was reached before an answer.
    """
    owned = sorted(((fact_type, bind) for fact_type, bind in atoms if fact_type in shape.reference),
                   key=lambda atom: (-sum(1 for term in atom[1].values() if not _variable(term) or term in values),
                                     len(shape.reference[atom[0]]), atom[0], _token(atom[1])))
    budget = [MAX_REFERENCE_STEPS]

    def fit(index: int, current: dict[str, Any]) -> bool:
        if index == len(owned):
            values.update(current)
            return True
        fact_type, bind = owned[index]
        for row in shape.reference[fact_type]:
            budget[0] -= 1
            if budget[0] < 0:
                return False
            trial = dict(current)
            if all(_token(trial.setdefault(term, row.get(role)) if _variable(term) else term) == _token(row.get(role))
                   for role, term in bind.items()) and fit(index + 1, trial):
                return True
        return False

    found = fit(0, dict(values))
    return None if not found and budget[0] < 0 else found


SEARCH_LIMIT = "the search for fitting reference rows reached its limit"


def _instance(shape: _Shape, atoms: list[tuple[str, dict[str, Any]]], values: dict[str, Any], fresh: _Fresh,
              used: frozenset[str] = frozenset()) -> dict[str, Any] | str | None:
    """A made-up instance of ATOMS: VALUES gains a reference row's or a fresh value per unvalued variable.

    ``free`` names the variables that got a fresh value: only those may give
    way when a uniqueness constraint ties two rows. ``link`` maps a variable
    to the one it was made equal to. USED holds the tokens of values another
    instance already has: a value-constrained variable avoids them where it
    can. None when no reference row fits; SEARCH_LIMIT when that is unknown.
    """
    fitted = _reference_rows_fit(shape, atoms, values)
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
                taken.add(_token(values[term]))
                free.add(term)
    return {"atoms": stored, "values": values, "free": free, "link": {}}


def _root(instance: dict[str, Any], variable: str) -> str:
    link = instance["link"]
    while variable in link:
        variable = link[variable]
    return variable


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

def _terms_of(need: dict[str, Any], side: str, term: Any) -> tuple:
    if not _variable(term):
        return ("literal", side, type(term).__name__, term)
    name = term[1:]
    if name in need["constants"]:
        return ("given", name)
    if name in need["fixed"]:
        return ("fixed", side, name)
    return ("variable", side, name)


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


def _merged(need: dict[str, Any], clause: dict[str, Any], other: dict[str, Any], theirs: dict[str, Any],
            given: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """A true instance of OTHER that is as near NEED as OTHER's binding allows.

    It holds OTHER's body and NEED's, joined on the fact types both use. Where
    they disagree OTHER's binding wins, except that the instance answers
    NEED's question constants. GIVEN holds the values NEED's own instance gave
    its parts; the result shares its parameters and entity parts.
    """
    parent: dict[tuple, tuple] = {}

    def find(item: tuple) -> tuple:
        parent.setdefault(item, item)
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    first: dict[str, dict[str, Any]] = {}
    for atom in theirs["body"]:
        first.setdefault(atom["fact_type"], atom)
    joined, extra = set(), []
    for atom in clause["body"]:
        match = first.get(atom["fact_type"])
        if match is None or atom["fact_type"] in joined:
            extra.append(atom)
            continue
        joined.add(atom["fact_type"])
        for role, term in atom["bind"].items():
            if role in match["bind"]:
                parent[find(_terms_of(need, "need", term))] = find(_terms_of(other, "other", match["bind"][role]))
        extra_roles = {role: term for role, term in atom["bind"].items() if role not in match["bind"]}
        if extra_roles:
            extra.append({"fact_type": atom["fact_type"], "bind": atom["bind"]})
    members: dict[tuple, list[tuple]] = {}
    for item in list(parent):
        members.setdefault(find(item), []).append(item)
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
            elif item[0] == "fixed":
                ranked.append((0, other["fixed"][item[2]]) if item[1] == "other" else (4, need["fixed"][item[2]]))
            elif item[0] == "given":
                ranked.append((-1, need["constants"][item[1]]) if item[1] in need["constants"]
                              else (1, other["constants"][item[1]]))
            elif item[1] == "need":
                mine_here.update(held for held in my_parts.get("$" + item[2], ()) if held in shared and held in given)
            else:
                theirs_here.update(their_parts.get("$" + item[2], ()))
        # Which part's value the place shares, decided over every part held there, in no order of writing:
        # a parameter always; another entity part unless the neighbour holds only parts of other names here.
        part = None
        if mine_here & parameters:
            part = min(mine_here & parameters)
        elif mine_here and (not theirs_here or mine_here & theirs_here):
            part = min(mine_here & theirs_here or mine_here)
        if ranked:
            names[root] = min(ranked, key=lambda entry: entry[0])[1]
        else:
            names[root] = f"$m{len(names)}"
            if part is not None:
                values[names[root]] = given[part]
        return names[root]

    def atoms(items: list[dict[str, Any]], owner: dict[str, Any], side: str) -> list[dict[str, Any]]:
        return [{"fact_type": atom["fact_type"],
                 "bind": {role: settle(find(_terms_of(owner, side, term))) for role, term in atom["bind"].items()}}
                for atom in items]

    return atoms(theirs["body"], other, "other") + atoms(extra, need, "need"), values


# --- The check ---

def _result_fact_type(shape: _Shape, need: dict[str, Any], identifier: str) -> dict[str, Any]:
    clauses = [_substituted(need, clause) for clause in need["clauses"]]
    inferred: dict[str, str] = {}
    for clause in clauses:  # a variable is local to its clause
        players: dict[str, str] = {}
        for atom in clause["body"]:
            for role, term in atom["bind"].items():
                if _variable(term):
                    players.setdefault(term, shape.roles(atom["fact_type"])[role])
        for name, term in clause["head"].items():
            if _variable(term) and term in players:
                inferred.setdefault(name, players[term])
    roles = []
    for name in clauses[0]["head"]:
        object_type = need["head_types"].get(name) or inferred.get(name)
        if object_type is None:
            raise NeedsError(f"need {need['id']}", f"head role {name!r} has no type: bind it in the body or give head_types")
        roles.append({"object_type": object_type, "role_name": name})
    reading = identifier.replace("_", " ") + " " + " ".join("{" + r["object_type"] + ":" + r["role_name"] + "}" for r in roles)
    rule = clauses[0] if len(clauses) == 1 else {"clauses": clauses}
    fact_type = {"id": identifier, "reading": reading, "roles": roles, "derivation": "derived", "storage": "computed",
                 "derivation_rule": rule}
    spans = shape.spans.get(clauses[0]["body"][0]["fact_type"])
    if spans:  # an unattended model wants a cited source on every fact type
        fact_type["provenance"] = {"spans": spans}
    return fact_type


def _every_clause(need: dict[str, Any]) -> list[dict[str, Any]] | None:
    """The bodies of all clauses as one body: one instance that satisfies every clause.

    Each later clause is laid over the body so far: as many of its atoms as
    can be are taken to be atoms already there (same fact type, no two
    different literals in one role, each of its variables standing for one
    term), whatever the order or spelling of atoms and variables. The other
    atoms are added. None when the search limit was reached.
    """
    clauses = [_substituted(need, clause)["body"] for clause in need["clauses"]]

    def node(index: int, term: Any) -> tuple:
        return ("variable", index, term) if _variable(term) else ("literal", type(term).__name__, _token(term), term)

    merged = [(atom["fact_type"], {role: node(0, term) for role, term in atom["bind"].items()}) for atom in clauses[0]]
    forced: dict[tuple, tuple] = {}  # a variable of the body so far that a later clause fixes to a literal
    budget = [MAX_MATCH_STEPS]
    for index, body in enumerate(clauses[1:], 1):
        atoms = [(atom["fact_type"], {role: node(index, term) for role, term in atom["bind"].items()}) for atom in body]
        best: list[Any] = [-1, None, None, None]

        def lay(position: int, matched: tuple, stands: dict, fixes: dict, count: int,
                atoms=atoms, best=best) -> None:
            budget[0] -= 1
            if budget[0] < 0 or count + len(atoms) - position <= best[0]:
                return
            if position == len(atoms):
                best[:] = [count, matched, stands, fixes]
                return
            fact_type, bind = atoms[position]
            for target, (other_type, other) in enumerate(merged):
                if other_type != fact_type or target in matched:
                    continue
                trial, fixed, fits = dict(stands), dict(fixes), True
                for role, mine in bind.items():
                    theirs = other.get(role)
                    if theirs is None:
                        continue
                    theirs = fixed.get(theirs, forced.get(theirs, theirs))
                    if mine[0] == "variable":
                        fits = trial.setdefault(mine, theirs) == theirs
                    elif theirs[0] == "variable":
                        fixed[theirs] = mine
                    else:
                        fits = mine == theirs
                    if not fits:
                        break
                if fits:
                    lay(position + 1, (*matched, target), trial, fixed, count + 1)
            lay(position + 1, (*matched, None), stands, fixes, count)

        lay(0, (), {}, {}, 0)
        if budget[0] < 0 or best[1] is None:
            return None
        _count, matched, stands, fixes = best
        forced.update(fixes)
        for (fact_type, bind), target in zip(atoms, matched, strict=True):
            placed = {role: stands.get(term, term) for role, term in bind.items()}
            if target is None:
                merged.append((fact_type, placed))
            else:
                merged[target] = (fact_type, {**placed, **merged[target][1]})
    names: dict[tuple, str] = {}
    result, done = [], set()
    for fact_type, bind in merged:
        written = {}
        for role, term in bind.items():
            term = forced.get(term, term)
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
               skip: bool = False, protected: bool = False) -> dict[str, Any]:
    """One need's report. EVALUATE maps rows to the binding's rows, or to a reason string.

    With SKIP nothing is evaluated (a part is not bound). With PROTECTED
    nothing is built or compared either: no value the binding reads may show.
    """
    found = _static(need, shape)
    unchecked: list[str] = []
    spent = [0]

    def rows_of(rows):
        spent[0] += 1
        if spent[0] > MAX_SCENARIOS:
            return f"more than {MAX_SCENARIOS} made-up populations for one need"
        return evaluate(rows)

    def instance(atoms, values, used=frozenset()):
        return _instance(shape, _unfolded(shape, atoms, counter, values), values, fresh, used)

    if protected:
        unchecked.append(PROTECTED)
    elif "join-not-connected" not in found and not skip:
        fresh, counter = _Fresh(), [0]
        baselines = []
        for index, clause in enumerate(need["clauses"]):
            body = _substituted(need, clause)["body"]
            own = instance(body, {})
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
            parts = _part_variables(need, clause)
            if any(variable not in own["values"] for variable in parts.values()):
                # A part the binding computes: the made-up values do not hold it, so no second instance can share it.
                unchecked.append(f"clause {index + 1}: a part is computed, not read from a stored role")
                continue
            baselines.append(len(base))
            if need["rows_per_instance"] == 1 and len(base) > 1:
                found.setdefault("instances-cross-joined", []).append(f"one instance returned {len(base)} rows")
            given = {name: _value(own, variable) for name, variable in parts.items()}
            used = frozenset(_token(value) for _fact_type, row in first for value in row.values())
            for other in needs:
                if other is need or not _is_neighbour(need, other):
                    continue
                for theirs in other["clauses"]:
                    merged, shared = _merged(need, clause, other, theirs, given)
                    near = instance(merged, shared, used)
                    if near is None:
                        continue
                    if isinstance(near, str):
                        unchecked.append(f"neighbour {other['id']}: {near}")
                        continue
                    _chase(shape, first, near)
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
                second = instance(body, {parts[name]: given[name]}, used)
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
                elif both != base | alone:
                    found.setdefault("instances-cross-joined", []).append(
                        f"two instances sharing {name} return {len(both)} rows where {len(base | alone)} are wanted")
        if len(need["clauses"]) > 1 and len(baselines) == len(need["clauses"]):
            joined = _every_clause(need)
            made = instance(joined, {}) if joined is not None else SEARCH_LIMIT
            if joined is None:
                unchecked.append("an instance of every clause: the search for how the clauses fit together reached its limit")
            elif isinstance(made, str):
                unchecked.append(f"an instance of every clause: {made}")
            elif made is not None and not _chase(shape, [], made):
                both = rows_of(_rows(shape, made))
                if isinstance(both, str):
                    unchecked.append(f"an instance of every clause: {both}")
                elif len(both) > max(baselines):
                    found.setdefault("neighbour-matched", []).append(
                        f"an instance of every clause returns {len(both)} rows where {max(baselines)} are wanted")
    failures = [outcome for outcome in OUTCOMES if outcome in found]
    outcome = failures[0] if failures else ("unchecked" if unchecked else "pass")
    return {"id": need["id"], "outcome": outcome, "also": failures[1:],
            "findings": [{"outcome": name, "detail": detail} for name in failures for detail in found[name]],
            "unchecked": unchecked}


def _plain(value: Any) -> Any:
    """VALUE as plain data: the YAML reader's own scalar and container classes become the built-in ones.

    An anchored or specially written integer is an integer, an anchored
    boolean is a boolean. A value of any other class is left as it is and is
    refused where it is read.
    """
    from collections.abc import Mapping

    from ruamel.yaml.scalarbool import ScalarBoolean

    if isinstance(value, ScalarBoolean):
        return bool(value)
    if value is None or isinstance(value, bool):
        return value
    for kind in (int, float, str):
        if isinstance(value, kind):
            return kind(value)
    if isinstance(value, Mapping):
        return {_plain(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value


def load_needs(path: str | Path) -> dict[str, Any]:
    """The needs file at PATH, read under the size cap; raises NeedsError."""
    from ruamel.yaml.error import YAMLError

    from gnd.errors import ModelLoadError
    from gnd.model._parsing import _parse_model_document
    from gnd.safefs import read_bytes_bounded

    try:
        data = read_bytes_bounded(path, max_bytes=MAX_BYTES)
    except ValueError as error:
        raise NeedsError("$", f"larger than {MAX_BYTES} bytes") from error
    try:
        # The guarded reader of model files, without the authoring keys a model file may carry.
        document = _plain(_parse_model_document(data, source=Path(path)))
    except (ModelLoadError, YAMLError, ArithmeticError, AssertionError, LookupError, TypeError, ValueError,
            RecursionError) as error:  # a YAML tag's constructor can fail in any of these ways
        raise NeedsError("$", "not a YAML or JSON document this reader accepts") from error
    return parse_needs(document)


def check(model: str | Path, needs: str | Path, *, population: str | Path | None = None) -> tuple[dict[str, Any], int]:
    """The round-trip report for the needs file NEEDS over MODEL, and its exit code.

    Exit 1 when a need fails, else 4 when one could not be checked, else 0.
    With POPULATION each need also reports its binding's rows over it.
    """
    from gnd import api
    from gnd.errors import ModelLoadError, ModelValidationError, PopulationLoadError
    from gnd.model import load_model, load_model_bytes
    from gnd.model_queries import reference_fact_ids
    from gnd.population import MAX_POPULATION_BYTES, load_population, load_population_bytes
    from gnd.redaction import RedactionPolicy
    from gnd.safefs import read_bytes_bounded

    parsed = load_needs(needs)
    loaded = load_model(model)
    shape = _Shape(loaded)
    # The document as it was written: a key the model leaves out stays out, whatever its version allows.
    shown = loaded.model_dump(mode="json", exclude_none=True, exclude_unset=True, exclude={"warnings"})
    held: list[tuple[str, dict[str, Any]]] = []
    for declaration in loaded.reference_populations or []:
        facts = load_population(Path(model).parent / str(declaration.get("path"))).facts
        for fact_type in reference_fact_ids(declaration):
            shape.reference[fact_type] = [dict(row) for row in facts.get(fact_type, [])]
            held += [(fact_type, row) for row in shape.reference[fact_type]]
    base = {key: value for key, value in shown.items() if key not in ("fact_types", "reference_populations")}
    stored = list(shape.index.iter_fact_types())
    gold = None
    if population is not None:
        # One read of the caller's population serves both its admission and the rows: admitted as
        # gnd check admits it, reference ownership included.
        data = read_bytes_bounded(population, max_bytes=MAX_POPULATION_BYTES)
        gold = load_population_bytes(data, source=Path(population), model=loaded)
        if api.check(loaded, gold).get("exit_code") in (3, 70):
            raise PopulationLoadError("the model refuses the population")
    taken = {str(key) for key in (*shape.players, *(item.get("id") for item in shown.get("object_types", [])))}
    # Every need is read against the model before any is checked: a later need the model refuses
    # refuses the file, whatever its place.
    prepared = []
    for position, need in enumerate(parsed["needs"]):
        _fit(need, shape)
        skip = _unbound(need)
        identifier = f"{RESULT_PREFIX}{position}"
        while identifier in taken:
            identifier += "_"
        bound_model = protected = None
        if not skip:
            bound = {**base, "fact_types": [*stored, _result_fact_type(shape, need, identifier)]}
            try:
                bound_model = load_model_bytes(json.dumps(bound).encode(), source="needs-check.json")
            except ModelValidationError as error:
                codes = ", ".join(sorted({issue.rule_id for issue in error.issues}))
                raise NeedsError(f"need {need['id']}", f"the model refuses the binding: {codes}") from error
            except ModelLoadError as error:
                raise NeedsError(f"need {need['id']}", "the model refuses the binding") from error
            policy = RedactionPolicy.from_model(bound_model)
            protected = bool(policy.fact_roles(identifier) or policy.derivation_roles(identifier))
        prepared.append((need, identifier, skip, bound_model, protected))
    budget = [MAX_EVALUATIONS]
    reports = []
    for need, identifier, skip, bound_model, protected in prepared:

        def rows_over(document: dict[str, Any], *, limited: bool = True, identifier=identifier, bound_model=bound_model):
            if limited:
                if budget[0] <= 0:
                    return f"more than {MAX_EVALUATIONS} made-up populations for one file"
                budget[0] -= 1
            try:
                made = load_population_bytes(json.dumps(document).encode(), source="needs-check.pop.json",
                                             model=bound_model)
            except PopulationLoadError:
                return "the model refuses the made-up population"
            extension = api.check_with_extensions(bound_model, made, fact_types=[identifier])["extensions"][0]
            if extension["status"] != "complete":
                return f"the binding's rows are {extension['status']}"
            return extension["rows"]

        def evaluate(rows, rows_over=rows_over):
            result = rows_over(_population(str(loaded.model_id), shape, held + rows))
            return result if isinstance(result, str) else frozenset(_token(row) for row in result)

        report = check_need(shape, need, parsed["needs"], evaluate, skip=skip, protected=bool(protected))
        if gold is not None:
            if skip:
                report["population_rows"] = {"status": "not evaluated"}
            elif protected:
                report["population_rows"] = {"status": "protected"}
            else:
                facts = {key: [dict(row) for row in rows] for key, rows in gold.facts.items()}
                for fact_type, row in held:
                    facts.setdefault(fact_type, []).append(row)
                covers = sorted({*gold.covers, *shape.reference})
                result = rows_over({"population": {"model": "model.orm.yaml", "model_id": str(loaded.model_id),
                                                   "source": "synthetic", "covers": covers}, "facts": facts}, limited=False)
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


def run(model: str | Path, needs: str | Path, *, population: str | Path | None = None,
        ) -> tuple[int, dict[str, Any] | None, str | None]:
    """``check`` for a command: the exit code, and the report or the reason there is none."""
    from ruamel.yaml.error import YAMLError

    from gnd.errors import (
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ReferenceInputError,
    )
    from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT

    try:
        report, code = check(model, needs, population=population)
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
