"""AMIE-style mined rules: the typed triple export and the Horn-rule reader (ilp-learners IL4).

Spec: ``.gnd-planning/milestones/ilp-learners/notes/phase-IL4-spec.md`` §6.
Contract page: ``docs/reference/ilp-bridge.md``, "AMIE-style miner".

**Export.** One relation ``f_<fact type>`` per binary asserted fact type the
population covers; each value is spelled ``<object type id>:<value>``, so a
join inside the miner stays typed (IL4-D5 (o)). A type in a subtype
hierarchy is spelled by its family instead (:func:`family`, IL4-Q1), so a
subtype and its supertype meet in a join as the checker's values do. ``amie/facts.tsv`` holds one
sorted ``subject TAB relation TAB object`` line per distinct fact, and
``amie/relations.json`` the population digest, the relations and every skipped
fact type with its reason. No labels.

**Import.** :func:`parse_rules` reads AMIE's printed rule lines (closed, capped,
total); :func:`mapped` turns one into a ``guarded`` constraint with an ``atom``
consequent, refusing every other shape by name in :data:`MAPPING_REFUSALS`
order; :func:`count` counts it over distinct head pairs, and :func:`provenance`
names the head facts a holding rule's examples are (IL4-Q3, IH1). Nothing here
runs a learner or evaluates rule text.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from string import ascii_lowercase
from typing import Any

from gnd.exits import EXIT_ILL_FORMED
from gnd.export import ilp as _ilp
from gnd.export.ilp import IlpError

__all__ = [
    "ADAPTER_VERSION", "COUNT_REFUSALS", "EXPORT_REFUSALS", "FORMULA", "MAPPING_REFUSALS",
    "MAX_ATOMS", "MAX_DIGITS", "MAX_JOIN_ROWS", "MAX_RECOUNT_WORK", "MAX_RULES", "MAX_TEXT", "Counts", "MinedRule",
    "canonical", "count", "extract_rules", "family", "mapped", "parse_rules", "provenance", "recount_work",
    "reference_primitives", "relation_table", "render", "render_tables", "spell",
]

#: "2" spells a subtype hierarchy by its family (IL4-Q1, ILC-D4 (o)); a model with
#: no subtypes renders the same facts as "1".
ADAPTER_VERSION = "2"
#: IL4-D7 (o), fixed before results.
MAX_TEXT = 1024 * 1024
MAX_RULES = 256
MAX_ATOMS = 4
MAX_DIGITS = 18
MAX_JOIN_ROWS = 1_000_000
MAX_RECOUNT_WORK = 10_000_000
FORMULA = "std-confidence-head-pairs"
#: The export's refusals: its own two, then the shared neutral form's (IH0 finding J).
EXPORT_REFUSALS = ("no-relations", "unrepresentable", "opaque", "too-large")
#: The mapping's refusals in check order; ``type-confused-join`` is the shared
#: join check (``ilp_rewrite.check_join_types``), and ``own-reference-join``
#: refuses a join through an own-reference subtype, which the count cannot meet
#: as the checker does (IH2, IH-D1 (b)).
MAPPING_REFUSALS = ("open-world-head", "unknown-predicate", "constant-atom", "constant-spelling", "reflexive-atom",
                    "recursion", "unbound-head", "disconnected-body", "type-confused-join",
                    "own-reference-join")
#: The counting's and admission's refusals in check order (D11 (o): holds only).
COUNT_REFUSALS = ("too-large", "covers-nothing", "support-mismatch", "does-not-hold")

_VARIABLE = re.compile(r"\?[a-z]")
_TOKEN = re.compile(r"[!-~]+")
_COUNT = re.compile(rf"[0-9]{{1,{MAX_DIGITS}}}")
_FIGURE = re.compile(rf"-?[0-9]{{1,{MAX_DIGITS}}}(?:\.[0-9]{{1,{MAX_DIGITS}}})?")
_SIZE = re.compile(rf"-1|[0-9]{{1,{MAX_DIGITS}}}")
_ESCAPES = {"\\": "\\\\", "\t": "\\t", "\n": "\\n"}
_UNESCAPE = {encoded: raw for raw, encoded in _ESCAPES.items()}
_INTEGER_LITERAL = re.compile(r"0|-?[1-9][0-9]*")


# -- export ------------------------------------------------------------------

def family(model: Any) -> dict[str, str]:
    """Each object type's family: the least top-type id, in code-point order, of the
    weakly connected component of the subtype graph that holds it (ILC-D1 (o)).

    Only a subtype that inherits its supertype's reference joins its family: one
    with its own reference scheme (``inherits_reference`` not true) may spell a
    value its supertype spells differently, so it starts a family of its own, and
    the mapping refuses a join across the two ``own-reference-join`` (review 1, IH2).
    A subtype of both still joins them in one family; the mapping refuses a join
    there by :func:`reference_primitives` (IH2 review F1). A component with
    no top type (a cycle) is named by its least member (review 2). A type in no
    subtype relation is its own family. Types of one family that share no
    ancestor are refused by check 9b before any count. Linear in the subtype
    graph, read through ModelIndex."""
    from gnd.model_index import ModelIndex

    rows = ModelIndex.for_model(model).object_types_by_id()
    parent = {identifier: identifier for identifier in rows}

    def root(identifier: str) -> str:
        while parent[identifier] != identifier:
            parent[identifier] = parent[parent[identifier]]
            identifier = parent[identifier]
        return identifier

    joined = {identifier for identifier, row in rows.items()
              if row.get("subtype_of") and row.get("inherits_reference") is True}
    for identifier in joined:
        for supertype in rows[identifier]["subtype_of"]:
            if supertype in parent:
                parent[root(identifier)] = root(supertype)
    tops: dict[str, str] = {}
    members: dict[str, str] = {}
    for identifier in rows:
        component = root(identifier)
        members[component] = min(members.get(component, identifier), identifier)
        if identifier not in joined:
            tops[component] = min(tops.get(component, identifier), identifier)
    return {identifier: tops.get(root(identifier), members[root(identifier)]) for identifier in rows}


def reference_primitives(model: Any) -> dict[str, frozenset[str]]:
    """Each object type's reference primitives: a value type's own primitive; an
    entity's own reference's; and, for a subtype that inherits its reference, the
    union of its supertypes' (IH2 review F1). The mapping refuses a variable whose
    types' sets together hold more than one kind of value ``own-reference-join``,
    though :func:`family` may name them alike. Read through ModelIndex; a cycle
    contributes nothing more."""
    from gnd.model_index import ModelIndex

    rows = ModelIndex.for_model(model).object_types_by_id()
    out: dict[str, frozenset[str]] = {}

    def resolve(identifier: str, seen: frozenset[str]) -> frozenset[str]:
        if identifier in out:
            return out[identifier]
        row = rows.get(identifier) or {}
        if row.get("primitive"):
            return frozenset({str(row["primitive"])})
        if row.get("subtype_of") and row.get("inherits_reference") is True:
            return frozenset().union(*(resolve(parent, seen | {identifier})
                                       for parent in row["subtype_of"] if parent not in seen))
        value_type = (row.get("reference") or {}).get("value_type")
        return resolve(value_type, seen | {identifier}) if value_type and value_type not in seen \
            else frozenset()

    for identifier in rows:
        out[identifier] = resolve(identifier, frozenset())
    return out


def spell(family_name: str, value: Any, *, where: str) -> str:
    """``<family>:<value>``, the one spelling the export and the count share; the
    family is the object type itself outside a subtype hierarchy (:func:`family`)."""
    value = _ilp.export_value(value, where=where)
    if isinstance(value, bool):
        text = "true" if value else "false"
    elif isinstance(value, int):
        text = str(value)
    else:
        text = "".join(_ESCAPES.get(character, character) for character in value)
        if any(not character.isprintable() for character in text):
            raise IlpError(EXIT_ILL_FORMED, f"unrepresentable: {where} holds a non-printable character "
                           "the triple export cannot spell")
    return f"{family_name}:{text}"


@dataclass(frozen=True)
class Relation:
    """One exported relation: its fact type, its two role names, their object types,
    the families that spell their values and their reference primitives (IH2)."""

    fact_type: str
    roles: tuple[str, str]
    types: tuple[str, str]
    families: tuple[str, str]
    primitives: tuple[frozenset[str], frozenset[str]] = (frozenset(), frozenset())


def relation_table(model: Any, covers: list[str]) -> tuple[dict[str, Relation], dict[str, Relation],
                                                           list[dict[str, str]]]:
    """Exported relations, uncovered binary relations, and skipped fact types with reasons.

    Names come from the neutral form's own schema, so a name the ILP export
    refuses is refused here too."""
    from gnd.redaction import RedactionPolicy

    shape, columns = _ilp.schema(model, RedactionPolicy.from_model(model).effective_roles)
    object_types = {row["name"]: row["object_type"] for row in shape["types"]}
    families = family(model)
    primitives = reference_primitives(model)
    covered = set(covers)
    exported: dict[str, Relation] = {}
    uncovered: dict[str, Relation] = {}
    skipped = [{"fact_type": fact_type, "reason": "derived"}
               for fact_type in shape["skipped"]["derived_fact_types"]]
    for name, column in columns.items():
        if len(column.role_names) != 2:
            skipped.append({"fact_type": column.fact_type, "reason": "arity"})
            continue
        types = (object_types[column.types[1]], object_types[column.types[2]])
        relation = Relation(column.fact_type, (column.role_names[0], column.role_names[1]), types,
                            (families.get(types[0], types[0]), families.get(types[1], types[1])),
                            (primitives.get(types[0], frozenset()), primitives.get(types[1], frozenset())))
        if column.fact_type in covered:
            exported[name] = relation
        else:
            uncovered[name] = relation
            skipped.append({"fact_type": column.fact_type, "reason": "not-covered"})
    return exported, uncovered, sorted(skipped, key=lambda row: row["fact_type"])


def pairs(relations: Mapping[str, Relation], population: Any) -> dict[str, list[tuple[str, str]]]:
    """Each relation's facts as spelled (subject, object) pairs, in population row order."""
    out: dict[str, list[tuple[str, str]]] = {}
    for name, relation in relations.items():
        rows = []
        for row in population.facts.get(relation.fact_type) or []:
            where = f"fact type {relation.fact_type!r}"
            if not isinstance(row, dict) or not all(role in row for role in relation.roles):
                raise IlpError(EXIT_ILL_FORMED, f"unrepresentable: a {where} fact lacks a role")
            rows.append(tuple(spell(name, row[role], where=where)
                              for role, name in zip(relation.roles, relation.families, strict=True)))
        out[name] = rows
    return out


def canonical_bytes(document: Any) -> bytes:
    return _ilp.canonical_bytes(document)


def render(model: Any, population: Any, population_sha256: str) -> dict[str, bytes]:
    """``amie/facts.tsv`` and ``amie/relations.json`` for one population."""
    covers = list(getattr(population, "covers", None) or [])
    relations, _uncovered, skipped = relation_table(model, covers)
    if not relations:
        raise _no_relations()
    return render_tables(relations, skipped, pairs(relations, population), population_sha256)


def _no_relations() -> IlpError:
    return IlpError(EXIT_ILL_FORMED, "no-relations: the population covers no binary asserted "
                    "fact type, so there is nothing to mine")


def render_tables(relations: Mapping[str, Relation], skipped: list[dict[str, str]],
                  facts: Mapping[str, list[tuple[str, str]]], population_sha256: str) -> dict[str, bytes]:
    """:func:`render` over a relation table and pairs already built, so the mined
    import renders the facts it counts without building them twice (IH1-D3 (o))."""
    if not relations:
        raise _no_relations()
    lines = sorted({f"{s}\t{name}\t{o}" for name, rows in facts.items() for s, o in rows})
    if sum(len(line) for line in lines) > _ilp.MAX_FILE_BYTES or len(lines) > _ilp.MAX_FACTS:
        raise IlpError(EXIT_ILL_FORMED, f"too-large: the export exceeds {_ilp.MAX_FACTS} facts")
    index = {
        "population_sha256": population_sha256,
        "relations": [{"name": name, "fact_type": relation.fact_type, "roles": list(relation.roles),
                       "types": list(relation.types), "facts": len(set(facts[name]))}
                      for name, relation in relations.items()],
        "skipped": skipped,
    }
    return {"amie/facts.tsv": "".join(f"{line}\n" for line in lines).encode("utf-8"),
            "amie/relations.json": canonical_bytes(index)}


# -- reader ------------------------------------------------------------------

def _refuse(detail: str) -> IlpError:
    return IlpError(EXIT_ILL_FORMED, f"unparsable: {detail}")


def _atoms(tokens: list[str], number: int) -> list[list[str]]:
    if not tokens or len(tokens) % 3:
        raise _refuse(f"line {number}: an atom is a subject, a relation and an object")
    atoms = [tokens[k:k + 3] for k in range(0, len(tokens), 3)]
    for subject, relation, obj in atoms:
        if _VARIABLE.fullmatch(relation) or relation.startswith("?"):
            raise _refuse(f"line {number}: relation {relation!r} is a variable")
        for term in (subject, obj):
            if term.startswith("?") and not _VARIABLE.fullmatch(term):
                raise _refuse(f"line {number}: variable {term!r} is not ?a to ?z")
    return atoms


def _functional_spelling(value: str, head: list[str]) -> bool:
    # Older receipts admit a named figure or -1 independently of head membership.
    if value == "-1" or _VARIABLE.fullmatch(value):
        return True
    # AMIE 4.0.0 numbers ?a, ?b, ... from -1 downward in either head position.
    return any(
        value == f"-{ascii_lowercase.index(term[1]) + 1}"
        for term in (head[0], head[2]) if _VARIABLE.fullmatch(term)
    )


def parse_rules(text: str) -> list[dict[str, Any]]:
    """AMIE's printed rule lines to rules; anything else is ``unparsable`` (spec §6).

    One rule per ``\\n``-ended line (the last may lack it): the rule, then head
    coverage, standard confidence, PCA confidence, Support, body size, PCA body
    size and the functional variable, tab-separated, as AMIE 4.0.0 prints them
    (IL4-D10 probe). The rule is space-separated triples, ``=>``, one triple.
    Support and body size are read as counts; body size ``-1`` (AMIE computes
    it only with ``-enstd``) is ``None``; the other figures are kept verbatim."""
    if len(text) > MAX_TEXT:
        raise _refuse(f"the rules exceed {MAX_TEXT} characters")
    if not text:
        raise _refuse("no rule")
    lines = text[:-1].split("\n") if text.endswith("\n") else text.split("\n")
    if len(lines) > MAX_RULES:
        raise _refuse(f"more than {MAX_RULES} rules")
    rules, seen = [], set()
    for number, line in enumerate(lines, start=1):
        fields = line.split("\t")
        if len(fields) != 8:
            raise _refuse(f"line {number}: {len(fields)} tab-separated fields, not 8")
        rule, coverage, standard, pca, support, body_size, pca_body, functional = fields
        if not all(_TOKEN.fullmatch(token) for token in rule.split(" ") if token) or not rule.strip():
            raise _refuse(f"line {number}: the rule holds a character outside printable ASCII")
        tokens = rule.split()
        if tokens.count("=>") != 1:
            raise _refuse(f"line {number}: a rule has exactly one =>")
        arrow = tokens.index("=>")
        body, head = _atoms(tokens[:arrow], number), _atoms(tokens[arrow + 1:], number)
        if len(head) != 1:
            raise _refuse(f"line {number}: the head is one atom")
        if len(body) + 1 > MAX_ATOMS:
            raise _refuse(f"line {number}: more than {MAX_ATOMS} atoms")
        fields_to_check = (
            ("head coverage", coverage, _FIGURE.fullmatch),
            ("standard confidence", standard, _FIGURE.fullmatch),
            ("PCA confidence", pca, _FIGURE.fullmatch),
            ("Support", support, _COUNT.fullmatch),
            ("body size", body_size, _SIZE.fullmatch),
            ("PCA body size", pca_body, _SIZE.fullmatch),
            ("functional variable", functional, lambda value, atom=head[0]: _functional_spelling(value, atom)),
        )
        for name, value, accepts in fields_to_check:
            if not value.isascii() or not accepts(value):
                raise _refuse(f"line {number}: {name} {value[:40]!r} is not in AMIE's spelling")
        key = canonical(body, head[0])
        if key in seen:
            raise _refuse(f"line {number}: the rule is printed twice")
        seen.add(key)
        rules.append({"body": body, "head": head[0], "support": int(support),
                      "body_size": None if body_size == "-1" else int(body_size),
                      "figures": {"head_coverage": coverage, "std_confidence": standard,
                                  "pca_confidence": pca, "pca_body_size": pca_body,
                                  "functional_variable": functional}})
    return rules


def extract_rules(stdout: str) -> str:
    """Keep variable- and constant-first rule rows in AMIE's printed order."""
    lines = []
    for line in stdout.split("\n"):
        rule, tab, _ = line.partition("\t")
        words = rule.split()
        if line.startswith("?") or (tab and words and ":" in words[0] and "=>" in words):
            lines.append(line)
    return "".join(f"{line}\n" for line in lines)


def _variable(term: str) -> bool:
    return _VARIABLE.fullmatch(term) is not None


def canonical(body: list[list[str]], head: list[str]) -> tuple[tuple[str, str, str], ...]:
    """A rule up to variable renaming and body order: the least renaming over every
    body order, variables numbered by first appearance (review 3, IL4-F10)."""
    from itertools import permutations

    forms = []
    for order in permutations(body):
        names: dict[str, str] = {}

        def name(term: str, names: dict[str, str] = names) -> str:
            return names.setdefault(term, f"?{len(names)}") if _variable(term) else term

        forms.append(tuple((name(s), r, name(o)) for s, r, o in [*order, head]))
    return min(forms)


# -- mapping -----------------------------------------------------------------

@dataclass(frozen=True)
class MinedRule:
    """One rule after the mapping: its constraint core and its typed atoms."""

    core: dict[str, Any]
    body: tuple[tuple[str, str, str], ...]
    head: tuple[str, str, str]


def _kind(primitive: str) -> str:
    """The kind of value a reference primitive exports: the export renders a bool, an
    int or a string (``ilp.export_value``), and only values of different kinds can
    share a spelling the checker tells apart."""
    from gnd.terms import NUMERIC_PRIMITIVES

    if primitive == "Boolean":
        return "boolean"
    return "number" if primitive in NUMERIC_PRIMITIVES else "text"


def _mapping(name: str, index: int, detail: str) -> IlpError:
    return IlpError(EXIT_ILL_FORMED, f"rule {index}: {name}: {detail}")


def _constant(term: str, entry: Relation, position: int, index: int) -> str | int | bool:
    """Invert the exporter for one role, and require its exact spelling."""
    from gnd.popvalidate import _PRIMITIVE_PREDICATES

    family_name, separator, payload = term.partition(":")
    primitives = entry.primitives[position]
    kinds = {_kind(primitive) for primitive in primitives}
    if not separator or family_name != entry.families[position] or len(kinds) != 1:
        raise _mapping("constant-atom", index, "literal lacks the role's unambiguous export family")
    kind = next(iter(kinds))
    try:
        if kind == "boolean":
            value: str | int | bool = {"true": True, "false": False}[payload]
        elif kind == "number":
            if len(payload.removeprefix("-")) > 4300 or _INTEGER_LITERAL.fullmatch(payload) is None:
                raise ValueError
            value = int(payload)
        else:
            value = re.sub(r"\\.", lambda match: _UNESCAPE[match[0]], payload)
        if not all(_PRIMITIVE_PREDICATES[primitive](value) for primitive in primitives):
            raise ValueError
        if spell(family_name, value, where="rule literal") != term:
            raise ValueError
    except (IlpError, KeyError, OverflowError, ValueError):
        raise _mapping("constant-atom", index, "literal is outside the role's canonical export spelling") from None
    return value


def mapped(rule: dict[str, Any], index: int, relations: Mapping[str, Relation],
           uncovered: Mapping[str, Relation], shape: dict[str, Any],
           closures: Mapping[str, frozenset[str]]) -> MinedRule:
    """The mapping table of spec §6, in :data:`MAPPING_REFUSALS` order."""
    from gnd.export.ilp_rewrite import check_join_types

    body = [tuple(atom) for atom in rule["body"]]
    head = tuple(rule["head"])
    atoms = [*body, head]
    if head[1] in uncovered:
        raise _mapping("open-world-head", index, f"{head[1]} is outside the population's covers, "
                       "so a missing head fact is not evidence against the rule")
    for _subject, relation, _obj in atoms:
        if relation not in relations:
            raise _mapping("unknown-predicate", index, f"{relation} is not a relation of the export")
    decoded = [
        tuple("$" + term[1:] if _variable(term) else _constant(term, relations[relation], position, index)
              for position, term in enumerate((subject, obj)))
        for subject, relation, obj in atoms
    ]
    for (subject, _relation, obj), operands in zip(atoms, decoded, strict=True):
        for raw, value in zip((subject, obj), operands, strict=True):
            if not _variable(raw) and isinstance(value, str) and value.startswith("$"):
                raise _mapping("constant-spelling", index, "a decoded string starts with the reserved dollar prefix")
    for subject, relation, obj in atoms:
        if subject == obj and _variable(subject):
            raise _mapping("reflexive-atom", index, f"{relation} joins {subject} with itself")
    variable_head = _variable(head[0]) and _variable(head[2])
    if head in body or (variable_head and any(relation == head[1] for _s, relation, _o in body)):
        raise _mapping("recursion", index, f"the head relation {head[1]} is in the body")
    body_variables = [{term for term in (s, o) if _variable(term)} for s, _r, o in body]
    bound = set().union(*body_variables)
    for term in (head[0], head[2]):
        if _variable(term) and term not in bound:
            raise _mapping("unbound-head", index, f"head variable {term} is not in the body")
    # Constants constrain rows, while only variables connect body atoms.
    reached, frontier = set(), [0]
    while frontier:
        atom = frontier.pop()
        if atom not in reached:
            reached.add(atom)
            frontier += [k for k, names in enumerate(body_variables)
                         if k not in reached and body_variables[atom] & names]
    if len(reached) != len(body):
        raise _mapping("disconnected-body", index, "the body's atoms share no variable across parts")
    joins = [
        {"predicate": relation, "args": [{"var": "_"}, *(
            {"var": term} if _variable(term) else {"const": value}
            for term, value in zip((subject, obj), operands, strict=True)
        )]}
        for (subject, relation, obj), operands in zip(atoms, decoded, strict=True)
    ]
    try:
        check_join_types(joins, [], index, shape, closures=closures)
    except IlpError as error:
        raise IlpError(error.code, str(error).replace(f"clause {index}:", f"rule {index}:", 1)) from None
    # After 9b a variable's types are related by subtyping. Two families meet only through
    # an own-reference subtype, whose values the count spells apart (IH2). One family whose
    # references resolve to more than one kind of value, through a type under two references
    # (review F1, close review 1), spells "1" and 1 alike where the checker does not; even a
    # variable over that one type alone may hold both. Integer and Number spell alike and
    # compare alike, so they are one kind (close review 1, finding 3).
    spanned: dict[str, tuple[set[str], set[str]]] = {}
    for subject, relation, obj in atoms:
        entry = relations[relation]
        for term, name, kinds in zip((subject, obj), entry.families, entry.primitives, strict=True):
            if not _variable(term):
                continue
            names, seen = spanned.setdefault(term, (set(), set()))
            names.add(name)
            seen.update(kinds)
    for term, (names, seen) in spanned.items():
        if len(names) > 1:
            raise _mapping("own-reference-join", index, f"variable {term} joins the families "
                           f"{' and '.join(sorted(names))}, which the count spells apart")
        if len({_kind(primitive) for primitive in seen}) > 1:
            raise _mapping("own-reference-join", index, f"variable {term} joins references of "
                           f"{' and '.join(sorted(seen))} in one family, which the count spells alike")

    def atom(relation: str, operands: tuple) -> dict[str, Any]:
        entry = relations[relation]
        return {"fact_type": entry.fact_type, "bind": dict(zip(entry.roles, operands, strict=True))}

    core = {"type": "guarded", "antecedent": [
        atom(relation, operands) for (_s, relation, _o), operands in zip(body, decoded[:-1], strict=True)
    ], "consequent": {"atom": atom(head[1], decoded[-1])}}
    return MinedRule(core, tuple(body), head)


# -- counting ----------------------------------------------------------------

def provenance(head_pairs: list[tuple[str, str]], satisfied: tuple[tuple[str, str], ...],
               fact_id: Any, fact_type: str) -> list[str]:
    """Each satisfied head pair's first fact, named by FACT_ID, in satisfied order.

    HEAD_PAIRS is the counted relation's :func:`pairs`, in population row order,
    so no value is spelled twice; FACT_ID is the caller's (``PopulationView.fact_id``),
    so this module needs nothing from ``gnd.discover`` (IL4-Q3, IH1)."""
    first: dict[tuple[str, str], int] = {}
    for row, pair in enumerate(head_pairs):
        first.setdefault(pair, row)
    # Each satisfied pair is a head fact, so it has a first row (IK-R11: opaque ids).
    return [fact_id(fact_type, first[pair]) for pair in satisfied]


@dataclass(frozen=True)
class Counts:
    """Distinct head pairs: those the body reaches (denominator) and those that hold."""

    numerator: int
    denominator: int
    #: The satisfied head pairs, in first-reached order.
    satisfied: tuple[tuple[str, str], ...]


def recount_work(rule: MinedRule, facts: Mapping[str, list[tuple[str, str]]], index: int, *,
                 limit: int = MAX_JOIN_ROWS) -> int:
    """Bound join prefixes, distinct projection and two scans of the head relation."""
    sizes, visits = 1, 0
    for _subject, relation, _obj in rule.body:
        sizes *= max(len(facts[relation]), 1)
        if sizes > limit:
            raise IlpError(EXIT_ILL_FORMED, f"rule {index}: too-large: the body's join could reach "
                           f"more than {limit} rows")
        visits += sizes
    # Each reached pair can be projected, tested for membership, and used
    # for provenance. The head relation is scanned for membership and IDs.
    return visits + 3 * sizes + 2 * len(facts[rule.head[1]])


def count(rule: MinedRule, facts: Mapping[str, list[tuple[str, str]]], index: int, *,
          limit: int = MAX_JOIN_ROWS) -> Counts:
    """Recount distinct exported head pairs reached by literal-aware body joins."""
    recount_work(rule, facts, index, limit=limit)
    bindings: list[dict[str, str]] = [{}]
    for subject, relation, obj in rule.body:
        variable_subject, variable_object = _variable(subject), _variable(obj)
        extended = []
        for binding in bindings:
            for s, o in facts[relation]:
                joined = dict(binding)
                if (joined.setdefault(subject, s) if variable_subject else subject) != s:
                    continue
                if (joined.setdefault(obj, o) if variable_object else obj) != o:
                    continue
                extended.append(joined)
        bindings = extended
    head_subject, head_relation, head_object = rule.head
    variable_subject, variable_object = _variable(head_subject), _variable(head_object)
    held = set(facts[head_relation])
    reached = dict.fromkeys((
        binding[head_subject] if variable_subject else head_subject,
        binding[head_object] if variable_object else head_object,
    ) for binding in bindings)
    satisfied = tuple(pair for pair in reached if pair in held)
    return Counts(len(satisfied), len(reached), satisfied)
