"""The gap report of an ontology run: what a model still leaves open before it is used.

``report`` reads a run record, the model it grows and, when the run names
one, its needs file, and lists seven kinds of item. Each kind is a rule over
those inputs; none knows a domain. An item is *cleared* by a resolution that
gives a reason; an open question is cleared by a status. The checkpoint of
the run is held while an item is uncleared. The normative home of the report
and of the resolutions file is ``run-format.md`` in the gnd-ontology
references.

The resolutions file and the population are untrusted input, read under a
byte cap and checked key by key.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from gnd.datafile import DataFileError, parse_data

__all__ = [
    "KINDS",
    "MAX_BYTES",
    "QUESTION_STATUSES",
    "REPORT_FORMAT",
    "RESOLUTIONS_FORMAT",
    "GapReportError",
    "parse_resolutions",
    "report",
    "uncleared_items",
]

REPORT_FORMAT: Final = "gnd-gap-report-v1"
RESOLUTIONS_FORMAT: Final = "gnd-resolutions-v1"
MAX_BYTES: Final = 4 * 1_048_576
MAX_ENTRIES: Final = 4096
MAX_TEXT: Final = 4096
KINDS: Final = ("unclosed-text-types", "name-keyed-entities", "unconstrained-fact-types",
                "constants-named-in-fact-types", "needs-with-unused-constant", "open-questions",
                "figures-without-document-link")
QUESTION_STATUSES: Final = ("resolved by a change", "kept with a reason", "sent back as an amendment")
_NEEDS_KINDS: Final = ("unclosed-text-types", "constants-named-in-fact-types", "needs-with-unused-constant",
                       "figures-without-document-link")


class GapReportError(ValueError):
    """A resolutions file or a population that the gap report refuses."""


def _fail(path: str, problem: str) -> GapReportError:
    return GapReportError(f"{path}: {problem}")


def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_TEXT:
        raise _fail(path, f"must be a non-empty text of at most {MAX_TEXT} characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise _fail(path, "must be text that UTF-8 can write") from None
    return value


def _closed(value: Any, path: str, required: tuple[str, ...], optional: tuple[str, ...] = ()) -> dict[str, Any]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise _fail(path, "must be a mapping")
    missing = [key for key in required if key not in value]
    unknown = sorted(set(value) - set(required) - set(optional))
    if missing or unknown:
        raise _fail(path, f"lacks {', '.join(missing)}" if missing else f"has unknown keys {', '.join(unknown)}")
    return value


def _entries(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list) or len(value) > MAX_ENTRIES:
        raise _fail(path, f"must be a list of at most {MAX_ENTRIES} entries")
    return value


def parse_resolutions(document: Any) -> dict[str, Any]:
    """DOCUMENT as checked resolutions: the kept items by kind, and a status per open question."""
    root = _closed(document, "resolutions", ("format",), ("kept", "open_questions"))
    if root["format"] != RESOLUTIONS_FORMAT:
        raise _fail("resolutions.format", f"expected {RESOLUTIONS_FORMAT!r}")
    kept: dict[tuple[str, str], str] = {}
    for number, entry in enumerate(_entries(root.get("kept", []), "resolutions.kept")):
        path = f"resolutions.kept[{number}]"
        row = _closed(entry, path, ("kind", "item", "reason"))
        if row["kind"] not in KINDS or row["kind"] == "open-questions":
            raise _fail(f"{path}.kind", "names no kind whose items a reason clears")
        key = (row["kind"], _text(row["item"], f"{path}.item"))
        if key in kept:
            raise _fail(path, "repeats an earlier entry")
        kept[key] = _text(row["reason"], f"{path}.reason")
    questions: dict[tuple[str, int], dict[str, str]] = {}
    for number, entry in enumerate(_entries(root.get("open_questions", []), "resolutions.open_questions")):
        path = f"resolutions.open_questions[{number}]"
        row = _closed(entry, path, ("round", "question", "status", "reason"))
        if type(row["question"]) is not int or not 0 <= row["question"] < MAX_ENTRIES:
            raise _fail(f"{path}.question", "must be the question's position in its round, from 0")
        if row["status"] not in QUESTION_STATUSES:
            raise _fail(f"{path}.status", f"must be one of: {'; '.join(QUESTION_STATUSES)}")
        key = (_text(row["round"], f"{path}.round"), row["question"])
        if key in questions:
            raise _fail(path, "repeats an earlier entry")
        questions[key] = {"status": row["status"], "reason": _text(row["reason"], f"{path}.reason")}
    return {"kept": kept, "open_questions": questions}


def _read_data(read: Any, path: str | Path, what: str) -> Any:
    try:
        return parse_data(read(Path(path), MAX_BYTES), source=path, max_bytes=MAX_BYTES)
    except FileNotFoundError:
        raise
    except (DataFileError, ValueError) as error:
        raise GapReportError(f"{what} refused: {error}") from None


def _population_rows(read: Any, path: str | Path) -> dict[str, list[dict[str, Any]]]:
    """The rows of a population file by fact type. The file is read, not checked against the model."""
    document = _read_data(read, path, "population")
    facts = document.get("facts") if isinstance(document, dict) else None
    if not isinstance(facts, dict):
        raise GapReportError("population refused: it has no facts mapping")
    rows: dict[str, list[dict[str, Any]]] = {}
    for name, held in facts.items():
        if not isinstance(name, str) or not isinstance(held, list) or not all(isinstance(row, dict) for row in held):
            raise GapReportError("population refused: facts maps a fact type to a list of rows")
        rows[name] = held
    return rows


class _View:
    """The model as the rules read it: every element, whichever file holds it."""

    def __init__(self, model: Any) -> None:
        from gnd.evolve.nominations import located_spans
        from gnd.model_index import ModelIndex

        self.index = ModelIndex.for_model(model)
        self.objects = self.index.object_types_by_id()
        self.players = self.index.role_object_types()
        self.fact_types = {str(row.get("id")): row for row in self.index.iter_fact_types_shared()}
        self._located = located_spans
        self.listed: set[str] = set()
        self.cited: set[str] = set()
        self.unique_roles: dict[str, list[set[str]]] = {}
        from gnd.decisions import named_fact_types

        for _ref, rule, host in self.index.iter_constraints_shared():
            if rule.get("type") == "value" and isinstance(rule.get("object_type"), str):
                self.listed.add(rule["object_type"])
            if host is not None:
                self.cited.add(str(host.get("id")))
                if rule.get("type") == "uniqueness" and isinstance(rule.get("roles"), list):
                    self.unique_roles.setdefault(str(host.get("id")), []).append(
                        {role for role in rule["roles"] if isinstance(role, str)})
            else:
                # A rule cites the fact types it names. A list on an object type names none.
                self.cited.update(named_fact_types(rule))
        self.name_types = {(row.get("reference") or {}).get("value_type") for row in self.objects.values()
                           if isinstance(row.get("reference"), dict)} - {None}

    def primitive(self, identifier: str) -> Any:
        return self.index.primitive(identifier, variant="strict") if identifier in self.objects else None

    def kind(self, identifier: str) -> Any:
        return self.objects.get(identifier, {}).get("kind")

    def spans(self, identifier: str) -> set[tuple[Any, ...]]:
        located, _ = self._located(self.objects.get(identifier, {}).get("provenance"))
        return {(span["document_sha256"], span["start"], span["end"]) for span in located}

    def asserted(self, identifier: str) -> bool:
        return self.fact_types[identifier].get("derivation") in (None, "asserted")


def _variable(term: Any) -> bool:
    return isinstance(term, str) and term.startswith("$")


def _need_facts(view: _View, need: dict[str, Any]) -> dict[str, Any]:
    """What the binding of NEED does with the model's roles, over all its clauses.

    ``fixed`` and ``joined`` are the object types a constant fixes and a
    variable joins across two fact types, a parameter aside. ``unused`` are
    the question constants no atom binds. ``returned`` maps each fact type to
    the value parts the need returns from it.
    """
    constants = {"$" + name for name in (*need["constants"], *need["fixed"])}
    parameters = {part["name"] for part in need["parts"] if part["parameter"]}
    values = {part["name"] for part in need["parts"] if part["kind"] == "value" and not part["parameter"]}
    fixed: set[str] = set()
    joined: set[str] = set()
    used: set[str] = set()
    returned: dict[str, set[str]] = {}
    for clause in need["clauses"]:
        head = {need["part_roles"].get(part["name"], part["name"]): part["name"] for part in need["parts"]}
        # A variable may stand for several parts; all of them count, whatever order the head lists them in.
        parts_of: dict[str, set[str]] = {}
        for role, term in clause["head"].items():
            if role in head and _variable(term):
                parts_of.setdefault(term, set()).add(head[role])
        seen: dict[str, set[str]] = {}
        types: dict[str, set[str]] = {}
        for negated, atoms in ((False, clause["body"]), (True, clause.get("negate", ()))):
            for atom in atoms:
                roles = view.players.get(atom["fact_type"], {})
                for role, term in atom["bind"].items():
                    if term in constants:
                        used.add(term[1:])
                    player = roles.get(role)
                    if player is None:
                        continue
                    if not _variable(term) or term in constants:
                        fixed.add(player)
                        continue
                    if parts_of.get(term, set()) & parameters:
                        continue
                    # A negated atom filters as a positive one does; it returns nothing.
                    seen.setdefault(term, set()).add(atom["fact_type"])
                    types.setdefault(term, set()).add(player)
                    if not negated and parts_of.get(term, set()) & values:
                        returned.setdefault(atom["fact_type"], set()).update(parts_of[term] & values)
        for term, facts in seen.items():
            if len(facts) > 1:
                joined |= types[term]
        for test in clause.get("where", ()):
            used |= {term[1:] for term in (test["left"], test["right"]) if term in constants}
    return {"fixed": fixed, "joined": joined, "unused": sorted(set(need["constants"]) - used), "returned": returned}


def _item(identifier: str, **detail: Any) -> dict[str, Any]:
    return {"item": identifier, **detail}


def _collisions(view: _View, entity: str, rows: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Instances of ENTITY that a fact type relates to more than one partner, where the model does not say
    whether that may be. Every role ENTITY plays is examined; the partner is what the other roles hold."""
    found = []
    for name, roles in sorted(view.players.items()):
        if len(roles) < 2 or name not in rows:
            continue
        for role in sorted(role for role, player in roles.items() if player == entity):
            # A rule on this role alone makes a second partner the checker's finding. A rule that leaves
            # this role out keys the fact type from the other side, so many partners is its declared shape.
            if any(unique == {role} or role not in unique for unique in view.unique_roles.get(name, [])):
                continue
            others = sorted(set(roles) - {role})
            partners: dict[str, set[str]] = {}
            for row in rows[name]:
                if role in row and all(other in row for other in others):
                    partners.setdefault(repr(row[role]), set()).add(
                        repr(row[others[0]]) if len(others) == 1 else repr([row[other] for other in others]))
            for instance, held in sorted(partners.items()):
                if len(held) > 1:
                    found.append({"fact_type": name, "role": role, "instance": instance, "partners": sorted(held)})
    return found


def report(run: dict[str, Any], base: Path, *, run_sha256: str, read: Any, inside: Any,
           resolutions: str | Path | None = None,
           population: str | Path | None = None) -> dict[str, Any]:
    """The gap report (``gnd-gap-report-v1``) of the checked run record RUN, whose paths are relative to BASE.

    READ is the caller's bounded file reader, ``read(path, most) -> bytes``,
    and INSIDE its resolver of a recorded path, ``inside(relative) -> Path``:
    the run record's module owns how a file of a run is found and read.
    """
    import hashlib

    from gnd import needs as needs_module
    from gnd.datafile import load_model_file

    root = inside(run["model"]["path"])
    view = _View(load_model_file(root))
    resolved = parse_resolutions(_read_data(read, resolutions, "resolutions")) if resolutions is not None else \
        {"kept": {}, "open_questions": {}}
    rows = _population_rows(read, population) if population is not None else None
    kinds: dict[str, dict[str, Any]] = {kind: {"status": "checked", "items": []} for kind in KINDS}

    # 2: an entity type identified by one String whose name type has no passage of its own.
    for identifier, row in sorted(view.objects.items()):
        reference = row.get("reference") if isinstance(row.get("reference"), dict) else {}
        name_type = reference.get("value_type")
        if row.get("kind") != "entity" or name_type not in view.objects or view.primitive(name_type) != "String":
            continue
        if view.spans(name_type) - view.spans(identifier):
            continue
        detail: dict[str, Any] = {"name_type": name_type}
        if rows is not None:
            detail["candidate_collisions"] = _collisions(view, identifier, rows)
        kinds["name-keyed-entities"]["items"].append(_item(identifier, **detail))

    # 3: an asserted fact type no rule cites.
    for identifier in sorted(view.fact_types):
        if view.asserted(identifier) and identifier not in view.cited:
            kinds["unconstrained-fact-types"]["items"].append(_item(identifier))

    # 6: every open question of the run's replies.
    for entry in run["rounds"]:
        for number, question in enumerate(entry["open_questions"]):
            kinds["open-questions"]["items"].append(
                {"item": f"{entry['round']}#{number}", "round": entry["round"], "question": number,
                 "note": question["note"]})

    if run["needs"] is None:
        for kind in _NEEDS_KINDS:
            kinds[kind].update(status="unchecked", reason="the run names no needs file")
    else:
        try:
            needs = needs_module.load_needs(inside(run["needs"]))
        except needs_module.NeedsError as error:
            raise GapReportError(f"needs file refused: {error}") from None
        unclosed: dict[str, set[str]] = {}
        named: dict[str, dict[str, list[str]]] = {}
        unlinked: dict[str, set[str]] = {}
        document_type = run["document_type"]
        linked = set()
        if document_type is not None:
            for roles in view.players.values():
                if document_type in roles.values():
                    linked |= set(roles.values())
        for need in needs["needs"]:
            facts = _need_facts(view, need)
            for player in sorted(facts["fixed"] | facts["joined"]):
                if (view.kind(player) == "value" and view.primitive(player) == "String"
                        and player not in view.listed and player not in view.name_types):
                    unclosed.setdefault(player, set()).add(need["id"])
            if facts["unused"]:
                kinds["needs-with-unused-constant"]["items"].append(_item(need["id"], constants=facts["unused"]))
                for fact_type in facts["returned"]:
                    named.setdefault(fact_type, {})[need["id"]] = facts["unused"]
            if need["constants"]:
                for fact_type in facts["returned"]:
                    holders = {player for player in view.players.get(fact_type, {}).values()
                               if view.kind(player) == "entity"}
                    if holders and not holders & linked:
                        unlinked.setdefault(fact_type, set()).add(need["id"])
        for identifier, by in sorted(unclosed.items()):
            kinds["unclosed-text-types"]["items"].append(_item(identifier, needs=sorted(by)))
        for identifier, by in sorted(named.items()):
            # A candidate: the report sees that the constant restricts no role, not what the name means.
            kinds["constants-named-in-fact-types"]["items"].append(
                _item(identifier, needs=sorted(by), constants=sorted({name for names in by.values() for name in names})))
        if document_type is None:
            kinds["figures-without-document-link"].update(status="unchecked", reason="the run names no document type")
        else:
            for identifier, by in sorted(unlinked.items()):
                kinds["figures-without-document-link"]["items"].append(_item(identifier, needs=sorted(by)))

    total = 0
    for kind, section in kinds.items():
        for item in section["items"]:
            if kind == "open-questions":
                answer = resolved["open_questions"].get((item["round"], item["question"]))
                item.update(status=answer["status"] if answer else "open", cleared=answer is not None,
                            **({"reason": answer["reason"]} if answer else {}))
            else:
                reason = resolved["kept"].get((kind, item["item"]))
                item.update(cleared=reason is not None, **({"reason": reason} if reason is not None else {}))
        section["count"] = len(section["items"])
        section["uncleared"] = sum(1 for item in section["items"] if not item["cleared"])
        total += section["uncleared"]
    present = {(kind, item["item"]) for kind, section in kinds.items() for item in section["items"]}
    stale = sorted(f"{kind}: {item}" for kind, item in resolved["kept"] if (kind, item) not in present)
    questions = {(item["round"], item["question"]) for item in kinds["open-questions"]["items"]}
    stale += sorted(f"open-questions: {name}#{number}" for name, number in resolved["open_questions"]
                    if (name, number) not in questions)
    return {"format": REPORT_FORMAT, "run_sha256": run_sha256,
            "model_sha256": hashlib.sha256(read(root, 16 * MAX_BYTES)).hexdigest(),
            "kinds": kinds, "uncleared": total,
            "unchecked": sorted(kind for kind, section in kinds.items() if section["status"] == "unchecked"),
            "resolutions_without_item": stale}


def uncleared_items(report_document: dict[str, Any]) -> list[str]:
    """The uncleared items of a report, each as ``kind: item``."""
    return [f"{kind}: {item['item']}" for kind, section in report_document["kinds"].items()
            for item in section["items"] if not item["cleared"]]
