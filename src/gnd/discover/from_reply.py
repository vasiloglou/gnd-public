"""One growth reply as an evolve proposal: ``gnd evolve from-reply``.

A growth reply names new elements and rules for one document, each with a
quote. The host locates every quote in the document's canonical text, drops
and logs an entry whose quote does not locate or which restates an element
the model already has, and writes what is left as operations over the
model, with the candidate model they give. The reply's normative home is
``unattended-growth.md`` in the gnd-model-from-text references; this module
is the host that page describes.

A reply may declare a *specification gap*: the document cannot be modelled
until the specification is amended. Such a reply yields no proposal.

The reply is untrusted input: it is read under a byte cap as strict JSON and
checked key by key before anything is located.
"""

from __future__ import annotations

import copy
import hashlib
import heapq
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Final

from gnd import input_policy
from gnd.anchors import canonical_document_text
from gnd.discover import output
from gnd.evolve.models import (
    CommittedText,
    ConstraintLocator,
    ElementLocator,
    EvolutionOperation,
    EvolutionOperationAudit,
    EvolutionOperationKind,
    EvolutionProposal,
    RoundDocument,
    SourceDocumentLocator,
    canonical_sha256,
)

__all__ = [
    "BASIS_SOURCE",
    "MAX_ENTRIES",
    "MAX_LOCATE_STEPS",
    "MAX_QUOTE",
    "REPORT_FORMAT",
    "ReplyError",
    "locate",
    "parse_reply",
    "proposal_text",
    "round_file",
    "run",
    "translate",
]

REPORT_FORMAT: Final = "gnd-from-reply-v1"
MAX_ENTRIES: Final = 4096
MAX_QUOTE: Final = 4096
MAX_TEXT: Final = 4096
MAX_SAMPLE_TRIALS: Final = 128
MAX_LOCATE_STEPS: Final = 1_000_000
BASIS_SOURCE: Final = {"text-cue": "llm-inferred", "rows": "sample", "library": "common-sense"}
DEFAULT_ORIGIN: Final = "unattended-growth.md"
DEFAULT_RATIONALE: Final = "One unattended growth round over one specification document."
_LISTS: Final = ("object_types", "fact_types", "subtype_links", "constraints", "derived_fact_types", "appended_rows", "open_questions")
_ELEMENT_QUOTE: Final = ("quote", "quote_occurrence")


class ReplyError(ValueError):
    """A reply, or a document it cites, that the host refuses."""


def _fail(path: str, problem: str) -> ReplyError:
    return ReplyError(f"{path}: {problem}")


def _text(value: Any, path: str, most: int = MAX_TEXT) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > most:
        raise _fail(path, f"must be a non-empty text of at most {most} characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise _fail(path, "must be text that UTF-8 can write") from None
    return value


def _quoted(entry: Any, path: str, required: tuple[str, ...], optional: tuple[str, ...] = (), *,
            open_shape: bool = False) -> dict[str, Any]:
    """ENTRY as a mapping with a quote; a closed shape unless OPEN_SHAPE (an element in the model's own shape)."""
    if not isinstance(entry, dict) or not all(isinstance(key, str) for key in entry):
        raise _fail(path, "must be a mapping")
    missing = [key for key in (*required, "quote") if key not in entry]
    if missing:
        raise _fail(path, f"lacks {', '.join(missing)}")
    if not open_shape:
        unknown = sorted(set(entry) - {*required, *optional, *_ELEMENT_QUOTE})
        if unknown:
            raise _fail(path, f"has unknown keys {', '.join(unknown)}")
    _text(entry["quote"], f"{path}.quote", MAX_QUOTE)
    occurrence = entry.get("quote_occurrence")
    if occurrence is not None and (type(occurrence) is not int or not 0 <= occurrence < input_policy.MAX_BYTES):
        raise _fail(f"{path}.quote_occurrence", "must be a whole number from 0")
    return entry


def _roles(entry: dict[str, Any], path: str) -> None:
    roles = entry.get("roles")
    if not isinstance(roles, list) or not roles or not all(
            isinstance(role, dict) and isinstance(role.get("object_type"), str) for role in roles):
        raise _fail(f"{path}.roles", "must be a list of roles, each with an object_type")


def parse_reply(document: Any) -> dict[str, Any]:
    """DOCUMENT as a checked reply; raises ReplyError naming the first key it refuses."""
    if not isinstance(document, dict):
        raise _fail("reply", "must be a mapping")
    unknown = sorted(set(document) - {"document", "specification_gap", *_LISTS})
    if unknown:
        raise _fail("reply", f"has unknown keys {', '.join(map(str, unknown))}")
    reply: dict[str, Any] = {"document": _text(document.get("document"), "document", 512)}
    if Path(reply["document"]).name != reply["document"]:
        raise _fail("document", "must be a file name, not a path")
    for key in _LISTS:
        entries = document.get(key, [])
        if not isinstance(entries, list) or len(entries) > MAX_ENTRIES:
            raise _fail(key, f"must be a list of at most {MAX_ENTRIES} entries")
        reply[key] = entries
    for key in ("object_types", "fact_types", "derived_fact_types"):
        for number, entry in enumerate(reply[key]):
            path = f"{key}[{number}]"
            _quoted(entry, path, ("id",), open_shape=True)
            _text(entry["id"], f"{path}.id", 256)
            if key == "object_types":
                if "subtype_of" in entry and not (isinstance(entry["subtype_of"], list)
                                                  and all(isinstance(name, str) for name in entry["subtype_of"])):
                    raise _fail(f"{path}.subtype_of", "must be a list of object type ids")
                continue
            _roles(entry, path)
            rows = entry.get("rows", [])
            if key == "derived_fact_types" and "rows" in entry:
                raise _fail(path, "a derived fact type holds no rows")
            if not isinstance(rows, list) or len(rows) > MAX_ENTRIES:
                raise _fail(f"{path}.rows", f"must be a list of at most {MAX_ENTRIES} rows")
            for index, row in enumerate(rows):
                _quoted(row, f"{path}.rows[{index}]", ("values",))
                if not isinstance(row["values"], dict):
                    raise _fail(f"{path}.rows[{index}].values", "must be a mapping")
    for number, row in enumerate(reply["appended_rows"]):
        path = f"appended_rows[{number}]"
        _quoted(row, path, ("fact_type", "values"))
        _text(row["fact_type"], f"{path}.fact_type", 256)
        if not isinstance(row["values"], dict):
            raise _fail(f"{path}.values", "must be a mapping")
    for number, entry in enumerate(reply["derived_fact_types"]):
        rule = entry.get("derivation_rule")
        clauses = rule.get("clauses", [rule]) if isinstance(rule, dict) else None
        if not isinstance(clauses, list) or not all(isinstance(clause, dict) for clause in clauses):
            raise _fail(f"derived_fact_types[{number}].derivation_rule", "must be a structured rule")
    for number, entry in enumerate(reply["subtype_links"]):
        path = f"subtype_links[{number}]"
        _quoted(entry, path, ("subtype", "supertype"), ("inherits_reference", "rationale"))
        for key in ("subtype", "supertype"):
            _text(entry[key], f"{path}.{key}", 256)
        if not isinstance(entry.get("inherits_reference", False), bool):
            raise _fail(f"{path}.inherits_reference", "must be true or false")
        if "rationale" in entry:
            _text(entry["rationale"], f"{path}.rationale")
    for number, entry in enumerate(reply["constraints"]):
        path = f"constraints[{number}]"
        _quoted(entry, path, ("host", "basis", "constraint", "cue", "rationale"), ("library_entry",))
        _text(entry["host"], f"{path}.host", 256)
        if not isinstance(entry["basis"], str) or entry["basis"] not in BASIS_SOURCE:
            raise _fail(f"{path}.basis", f"must be one of {', '.join(BASIS_SOURCE)}")
        if (entry["basis"] == "library") != ("library_entry" in entry):
            raise _fail(f"{path}.library_entry", "is given with the basis library, and only with it")
        if "library_entry" in entry:
            _text(entry["library_entry"], f"{path}.library_entry", 512)
        body = entry["constraint"]
        if not isinstance(body, dict) or not isinstance(body.get("type"), str):
            raise _fail(f"{path}.constraint", "must be a constraint body with a type")
        written = sorted({"source", "status", "modality", "provenance", "rationale"} & set(body))
        if written:
            raise _fail(f"{path}.constraint", f"must not carry {', '.join(written)}: the host writes them")
        for key in ("cue", "rationale"):
            _text(entry[key], f"{path}.{key}")
    for number, entry in enumerate(reply["open_questions"]):
        path = f"open_questions[{number}]"
        _quoted(entry, path, ("note",), ("step",))
        _text(entry["note"], f"{path}.note")
        if "step" in entry and (type(entry["step"]) is not int or not 0 <= entry["step"] <= 99):
            raise _fail(f"{path}.step", "must be a step number")
    if "specification_gap" in document:
        gap = _quoted(document["specification_gap"], "specification_gap", ("note",))
        _text(gap["note"], "specification_gap.note")
        reply["specification_gap"] = gap
    return reply


def locate(text: str, quote: str, occurrence: int | None = None, *, budget: list[int] | None = None
           ) -> tuple[int, int] | None:
    """The half-open code-point span of QUOTE in TEXT, by the host's locating rule.

    Without OCCURRENCE the quote must match exactly once. With it (0-based) it
    selects that match. Anything else does not locate. Matches are counted
    where they start, so they may overlap. BUDGET, when given, holds the
    number of searches that may still be made; each search for a match is one
    step, and past the budget the reply is refused.
    """
    if not quote:
        return None

    def find(start: int) -> int:
        if budget is not None:
            budget[0] -= 1
            if budget[0] < 0:
                raise ReplyError(f"locating quotes took more than {MAX_LOCATE_STEPS} steps")
        return text.find(quote, start)

    position = find(0)
    if occurrence is None:
        if position < 0 or find(position + 1) >= 0:
            return None
        return position, position + len(quote)
    for _ in range(occurrence):
        if position < 0:
            return None
        position = find(position + 1)
    return None if position < 0 else (position, position + len(quote))


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


class _Document:
    """One document's canonical text, and the model span of a quote in it."""

    def __init__(self, raw: bytes) -> None:
        self.sha256 = _sha(raw)
        try:
            self.text = canonical_document_text(raw)
        except (UnicodeDecodeError, ValueError) as error:
            raise ReplyError(f"the document is not text this host reads: {error}") from None
        self._budget = [MAX_LOCATE_STEPS]

    def span(self, entry: dict[str, Any]) -> dict[str, Any] | None:
        found = locate(self.text, entry["quote"], entry.get("quote_occurrence"), budget=self._budget)
        if found is None:
            return None
        start, end = found
        return {"document_sha256": self.sha256, "start": start, "end": end,
                "excerpt_sha256": _sha(self.text[start:end].encode("utf-8"))}


def _add(operation_id: str, locator: Any, after: dict[str, Any]) -> EvolutionOperation:
    return EvolutionOperation(operation_id=operation_id, kind=EvolutionOperationKind.ADD,
                              locator=locator, after=after)


def _constraint(entry: dict[str, Any], span: dict[str, Any]) -> dict[str, Any]:
    """A reply constraint as the model holds it: always proposed and deontic."""
    evidence = ({"library_entry": entry["library_entry"]} if entry["basis"] == "library"
                else {"rationale_world_fact": entry["cue"]})
    return {**entry["constraint"], "source": BASIS_SOURCE[entry["basis"]], "status": "proposed",
            "modality": "deontic", "rationale": entry["rationale"], "provenance": {**evidence, "spans": [span]}}


def _restated(held: list[dict[str, Any]], constraint: dict[str, Any]) -> dict[str, Any] | None:
    """The model's value constraint on the object type CONSTRAINT lists, when it has exactly one.

    A reply that lists the values of an object type the model already lists
    changes that rule; it does not add a second one.
    """
    if constraint["type"] != "value":
        return None
    matches = [item for item in held if isinstance(item, dict)
               and item.get("type") == "value" and item.get("object_type") == constraint.get("object_type")]
    return matches[0] if len(matches) == 1 else None


def _named(reply: dict[str, Any], collection: str) -> set[str]:
    """The ids of COLLECTION the reply names where a field takes an id."""
    if collection == "object_types":
        names = {role["object_type"] for entry in [*reply["fact_types"], *reply["derived_fact_types"]]
                 for role in entry["roles"]}
        names |= {entry["reference"]["value_type"] for entry in reply["object_types"]
                  if isinstance(entry.get("reference"), dict) and isinstance(entry["reference"].get("value_type"), str)}
        names |= {entry["constraint"]["object_type"] for entry in reply["constraints"]
                  if isinstance(entry["constraint"].get("object_type"), str)}
        names |= {entry[key] for entry in reply["subtype_links"] for key in ("subtype", "supertype")}
        return names
    names = {entry["host"] for entry in reply["constraints"] if entry["host"] != "model"}
    names.update(row["fact_type"] for row in reply["appended_rows"])
    for entry in reply["derived_fact_types"]:
        rule = entry["derivation_rule"]
        for clause in rule.get("clauses", [rule]):
            for key in ("body", "negate"):
                atoms = clause.get(key, [])
                names |= {atom["fact_type"] for atom in atoms if isinstance(atom, dict)
                          and isinstance(atom.get("fact_type"), str)} if isinstance(atoms, list) else set()
    return names


def _elements(model: dict[str, Any], collection: str) -> list[dict[str, Any]]:
    held = model.get(collection, [])
    return [item for item in held if isinstance(item, dict)] if isinstance(held, list) else []


def _indexed_drop(kind, name, index, reason):
    """Keep the full host name even when its indexed ID would exceed the wire limit."""
    from gnd.evolve.summary import MAX_DROP_ID

    identifier = f"{name}#{index}"
    if len(identifier) > MAX_DROP_ID:
        identifier, reason = f"{kind}[{index}]", f"{name}: {reason}"
    return {"kind": kind, "id": identifier, "reason": reason}


def _append_rows(model, rows, source, document, known, operations, insert_at, drops, model_path, new_rows):
    """Check complete batches first so related facts can supply each other's coverage."""
    from gnd.errors import ModelValidationError
    from gnd.evolve.population_check import SampleRefusal, sample_append_outcomes
    from gnd.model import load_model_bytes_composed

    facts = {fact["id"]: fact for fact in _elements(model, "fact_types")}
    rejected = {}
    located = []
    for number, row in enumerate(rows):
        name = row["fact_type"]
        if name not in facts:
            rejected[number] = ("the fact type belongs to an include" if name in known else "names no fact type")
        elif facts[name].get("derivation") == "derived":
            rejected[number] = "a derived fact type holds no rows"
        elif (span := source.span(row)) is None:
            rejected[number] = "quote does not locate"
        else:
            located.append((number, span))

    # Rows declared in the same reply are part of the same population.
    # Keep their source locations distinct and fold survivors into their ADD.
    appended_count = len(rows)
    rows = list(rows)
    additions = {}
    for name, position, index, values, span in new_rows:
        if name not in additions:
            additions[name] = position
            facts[name] = operations[position].model_dump(mode="json")["after"]
        located.append((len(rows), span))
        rows.append({"fact_type": name, "values": values, "index": index})

    def modifications(selected):
        changed = {}
        for number, span in selected:
            row = rows[number]
            name = row["fact_type"]
            if name not in changed:
                changed[name] = copy.deepcopy(facts[name])
            after = changed[name]
            population = after.setdefault("sample_population", [])
            bindings = after.setdefault("provenance", {}).setdefault("sample_spans", [])
            bindings.append({"row": len(population), "span": span})
            population.append(row["values"])
        return [EvolutionOperation(
            operation_id=f"append-{name}", kind=EvolutionOperationKind.MODIFY,
            locator=ElementLocator(collection="fact_types", element_id=name),
            before=facts[name], after=after) for name, after in changed.items()]

    def check_batch(batch):
        """Return row positions implicated by each refusal, in proposal order."""
        if not batch:
            return {}
        changes = modifications(batch)
        trial = (*operations[:insert_at], *changes, *operations[insert_at:])
        text = output.candidate_text(output.candidate_document(model, trial))
        try:
            candidate = load_model_bytes_composed(text.encode("utf-8"), source=model_path, root=model_path.parent)
        except ModelValidationError as error:
            # A bad declaration cannot be repaired by discarding its evidence.
            empty = output.candidate_text(output.candidate_document(model, operations))
            try:
                load_model_bytes_composed(empty.encode("utf-8"), source=model_path, root=model_path.parent)
            except ModelValidationError as invalid:
                raise ReplyError(f"the reply makes a model that does not validate: {invalid}") from None
            reason = f"sample does not validate ({error.issues[0].rule_id})"
            return {SampleRefusal(reason, structural=True): ({number for number, _ in batch}, set(), set(), None)}
        outcomes = sample_append_outcomes(candidate, changes, {source.sha256: document}, declarations=additions)
        # Map fact-local offsets back to the original reply, including interleaved facts.
        positions = {}
        for number, _ in batch:
            positions.setdefault(rows[number]["fact_type"], []).append(number)

        def numbers(offsets):
            return {positions[name][offset] for name, offset in offsets}

        affected = {}
        for pos, issues in outcomes.items():
            name = changes[pos].locator.element_id
            for issue in issues:
                affected.setdefault(issue, set()).update(positions[name])
        failures = {}
        for issue, scope in affected.items():
            choices = numbers(issue.rows or issue.conflict) or scope
            preferred = numbers(issue.preferred)
            alternative = None
            if issue.pairs and not issue.rows:
                # Every disjoint pair requires a distinct drop. Try the later
                # occurrence of each, keeping a single pair for branching.
                choices = numbers(issue.pairs[0])
                used = set()
                for pair in issue.pairs:
                    members = numbers(pair)
                    if used.isdisjoint(members):
                        preferred.add(max(members))
                        used.update(members)
                        # Flipping the pair with the latest first observation
                        # gives the next tie in reply order. This can restore
                        # coverage if the first choice emptied a relation.
                        if alternative is None or min(members) > min(alternative):
                            alternative = members
            failures[issue] = (choices, preferred, scope, alternative)
        return failures

    batch, refused = _select_rows(located, check_batch)
    rejected.update(refused)
    appends = []
    for op in modifications(batch):
        name = op.locator.element_id
        if name in additions:
            position = additions[name]
            original = operations[position]
            # Preserve the established declaration order in candidate model bytes.
            after = dict(op.after)
            for key in ("provenance", "constraints"):
                if key in after:
                    after[key] = after.pop(key)
            operations[position] = _add(original.operation_id, original.locator, after)
        else:
            appends.append(op)
    operations[insert_at:insert_at] = appends
    for number, reason in sorted(rejected.items()):
        row = rows[number]
        if number < appended_count:
            drops.append(_indexed_drop("appended_rows", row["fact_type"], number, reason))
        else:
            drops.append(_indexed_drop("rows", row["fact_type"], row["index"], reason))


def _minimum_repairs(dropped, failures):
    """Try independent lower bounds and the next tie for pair conflicts."""
    trial = dict(dropped)
    used = set()
    swaps = []
    for failure, (_, exclusions, affected, pair) in failures.items():
        if exclusions and used.isdisjoint(affected):
            trial.update(dict.fromkeys(exclusions, failure.reason))
            used.update(affected)
            if pair:
                swaps.append(pair)
    yield trial
    if swaps and len(swaps) == len(failures):
        pair = max(swaps, key=min)
        alternative = dict(trial)
        alternative[min(pair)] = alternative.pop(max(pair))
        yield alternative


def _select_rows(located, check_batch):
    """Best-first search over exclusions, using the admission gate as the oracle.

    Every solution must address a failed rule. Remove forced witnesses
    together, otherwise branch on one implicated observation at a time.
    Only queue the next sibling of each branch. Exhausting the work budget
    must never turn an incomplete search into a claim that a row is bad.
    """
    frontier = []
    visited = set()

    def enqueue(drops, reason, choices):
        for choice in choices:
            trial = {**drops, **dict.fromkeys(choice, reason)}
            key = tuple(-number for number in sorted(trial))
            if key not in visited:
                visited.add(key)
                heapq.heappush(frontier, (len(key), key, trial, drops, reason, choices))
                break

    def survivors(drops):
        return [item for item in located if item[0] not in drops]

    enqueue({}, "", iter([()]))
    trials = 0
    while frontier:
        _, _, dropped, parent, reason, siblings = heapq.heappop(frontier)
        enqueue(parent, reason, siblings)
        if trials >= MAX_SAMPLE_TRIALS:
            raise ReplyError("sample conflicts exceed the repair budget, reconcile conflicting observations and retry")
        batch = survivors(dropped)
        trials += 1
        failures = check_batch(batch)
        if not failures:
            return batch, dropped
        issue = min(failures, key=lambda item: (item.priority, len(failures[item][0])))
        scope, preferred, _, _ = failures[issue]
        if issue.rows or issue.reject_scope:
            enqueue(dropped, issue.reason, iter([scope]))
            continue
        if preferred and trials < MAX_SAMPLE_TRIALS:
            # Minimum repairs on disjoint scopes add up. Never combine
            # overlapping lower bounds or trust a trial without rechecking.
            for trial in _minimum_repairs(dropped, failures):
                if trials >= MAX_SAMPLE_TRIALS:
                    break
                if frontier and (len(trial), tuple(-n for n in sorted(trial))) >= frontier[0][:2]:
                    break
                trials += 1
                if not check_batch(survivors(trial)):
                    return survivors(trial), trial
        enqueue(dropped, issue.reason, ((n,) for n in sorted(scope, reverse=True)))
    raise ReplyError("no sample repair satisfies the admission checks")


def translate(model: dict[str, Any], reply: dict[str, Any], document: bytes, *,
              known: dict[str, set[str]] | None = None,
              model_path: Path = Path("model.orm.yaml")) -> tuple[tuple[EvolutionOperation, ...], dict[str, Any]]:
    """REPLY as operations over MODEL, with the host's log of the round.

    The log holds what a ``gnd-round/1`` file records: the existing ids the
    reply names (``reused``) and the entries the host dropped, each with its
    reason. MODEL is the root as plain data. KNOWN holds the ids of the object
    types and fact types the composed model has, its includes' among them;
    without it only the root's own are known.
    """
    source = _Document(document)
    own = {collection: {item.get("id") for item in _elements(model, collection)}
           for collection in ("object_types", "fact_types")}
    known = {collection: own[collection] | (known or {}).get(collection, set()) for collection in own}
    declared_source = model.get("source") if isinstance(model.get("source"), dict) else {}
    declared = {item.get("sha256") for item in declared_source.get("documents", []) if isinstance(item, dict)}
    operations: list[EvolutionOperation] = []
    drops: list[dict[str, str]] = []
    if source.sha256 not in declared:
        label = reply["document"]
        operations.append(_add(f"declare-{label}", SourceDocumentLocator(sha256=source.sha256),
                               {"sha256": source.sha256, "label": label}))

    def admitted(collection: str, entry: dict[str, Any]) -> dict[str, Any] | None:
        if entry["id"] in known[collection]:
            drops.append({"kind": collection, "id": entry["id"], "reason": "restates an existing element"})
            return None
        span = source.span(entry)
        if span is None:
            drops.append({"kind": collection, "id": entry["id"], "reason": "quote does not locate"})
        return span

    links: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = {}
    for number, entry in enumerate(reply["subtype_links"]):
        span = source.span(entry)
        if span is None:
            drops.append({"kind": "subtype_links", "id": f"subtype_links[{number}]", "reason": "quote does not locate"})
        else:
            links.setdefault(entry["subtype"], []).append((entry, span))

    def linked(element: dict[str, Any], entries: list[tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
        """ELEMENT with each subtype link written into it, as the reply's page says."""
        after = copy.deepcopy(element)
        provenance = after.setdefault("provenance", {})
        for entry, span in entries:
            supertypes = after.setdefault("subtype_of", [])
            if entry["supertype"] not in supertypes:
                supertypes.append(entry["supertype"])
            if entry.get("inherits_reference"):
                after["inherits_reference"] = True
            if span not in provenance.setdefault("spans", []):
                provenance["spans"].append(span)
            if "rationale" in entry:
                provenance["rationale"] = entry["rationale"]
        return after

    for entry in reply["object_types"]:
        span = admitted("object_types", entry)
        if span is None:
            continue
        after = {key: value for key, value in entry.items() if key not in _ELEMENT_QUOTE}
        after["provenance"] = {"spans": [span]}
        if entry["id"] in links:
            after = linked(after, links.pop(entry["id"]))
        operations.append(_add(f"add-{entry['id']}",
                               ElementLocator(collection="object_types", element_id=entry["id"]), after))

    inline: dict[str, list[dict[str, Any]]] = {}
    top_level: list[dict[str, Any]] = []
    modified: list[tuple[dict[str, Any], dict[str, Any]]] = []
    held_rules = model.get("constraints", []) if isinstance(model.get("constraints"), list) else []
    for number, entry in enumerate(reply["constraints"]):
        span = source.span(entry)
        if span is None:
            drops.append({"kind": "constraints", "id": f"constraints[{number}]",
                          "reason": "quote does not locate"})
        elif entry["host"] == "model":
            constraint = _constraint(entry, span)
            held = _restated(held_rules, constraint)
            if held is None:
                top_level.append(constraint)
            else:
                modified.append((held, constraint))
        else:
            inline.setdefault(entry["host"], []).append(_constraint(entry, span))

    new_rows = []
    for entry in [*reply["fact_types"], *reply["derived_fact_types"]]:
        span = admitted("fact_types", entry)
        if span is None:
            continue
        after = {key: value for key, value in entry.items()
                 if key not in (*_ELEMENT_QUOTE, "rows", "rationale")}
        provenance: dict[str, Any] = {"spans": [span]}
        if "rationale" in entry:
            provenance["rationale"] = entry["rationale"]
        for index, row in enumerate(entry.get("rows", [])):
            row_span = source.span(row)
            if row_span is None:
                drops.append(_indexed_drop("rows", entry["id"], index, "quote does not locate"))
            else:
                new_rows.append((entry["id"], len(operations), index, row["values"], row_span))
        after["provenance"] = provenance
        if entry["id"] in inline:
            after["constraints"] = inline.pop(entry["id"])
        operations.append(_add(f"add-{entry['id']}",
                               ElementLocator(collection="fact_types", element_id=entry["id"]), after))

    insert_at = len(operations)  # Replay sample changes before attaching new constraints.
    known_facts = known["fact_types"]
    for host, constraints in inline.items():
        if host not in own["fact_types"]:
            reason = ("the fact type belongs to an include" if host in known_facts else "names no fact type")
            drops.extend(_indexed_drop("constraints", host, number, reason) for number in range(len(constraints)))
            continue
        for number, constraint in enumerate(constraints):
            operations.append(_add(f"constrain-{host}-{number}",
                                   ConstraintLocator(host="fact_type", host_id=host, family=constraint["type"]),
                                   constraint))
    for number, constraint in enumerate(top_level):
        operations.append(_add(f"constrain-model-{number}",
                               ConstraintLocator(host="model", family=constraint["type"]), constraint))
    for number, (before, after) in enumerate(modified):
        locator = ConstraintLocator(host="model", family=after["type"],
                                    canonical_before_sha256=canonical_sha256(before))
        operations.append(EvolutionOperation(operation_id=f"widen-model-{number}", kind=EvolutionOperationKind.MODIFY,
                                             locator=locator, before=before, after=after))
    existing = {item["id"]: item for item in _elements(model, "object_types") if isinstance(item.get("id"), str)}
    for subtype, entries in links.items():
        # A link on a type the model already has changes that type.
        if subtype not in existing:
            reason = ("the object type belongs to an include" if subtype in known["object_types"]
                      else "names no object type")
            drops.extend({"kind": "subtype_links", "id": subtype, "reason": reason} for _ in entries)
            continue
        operations.append(EvolutionOperation(
            operation_id=f"link-{subtype}", kind=EvolutionOperationKind.MODIFY,
            locator=ElementLocator(collection="object_types", element_id=subtype),
            before=existing[subtype], after=linked(existing[subtype], entries)))

    if reply["appended_rows"] or new_rows:
        _append_rows(model, reply["appended_rows"], source, document, known_facts, operations,
                     insert_at, drops, model_path, new_rows)
    reused = {collection: sorted(name for name in _named(reply, collection) if name in known[collection])
              for collection in known}
    return tuple(operations), {"reused": reused, "host_drops": drops}


def proposal_text(built: EvolutionProposal) -> str:
    return json.dumps(built.model_dump(mode="json"), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def round_file(round_id: str, reply: dict[str, Any], log: dict[str, Any]) -> dict[str, Any]:
    """The round's ``gnd-round/1`` file: what the host knows that no artifact holds."""
    return {"schema_version": 1, "round": round_id, "document": reply["document"],
            "reused": [{"collection": collection, "id": identifier}
                       for collection in ("object_types", "fact_types") for identifier in log["reused"][collection]],
            "host_drops": log["host_drops"]}


class _OnlyDrops(ReplyError):
    def __init__(self, log):
        self.log = log
        first = log["host_drops"][0]
        super().__init__(f"no operations remain (drops: {len(log['host_drops'])}), "
                         f"first at {first['id']}: {first['reason']}")


def _relative_document(model_path: Path, document_path: Path) -> str:
    """Match aliases of common ancestors, retaining the original path below them."""
    base = model_path.absolute().parent
    document = document_path.absolute()
    if document.is_relative_to(base):
        return os.path.relpath(document, base)
    ancestors = {parent.resolve(): parent for parent in (*base.parents, base)}
    for parent in document.parents:
        if (common := ancestors.get(parent.resolve())) is not None:
            return os.path.relpath(common / document.relative_to(parent), base)
    return os.path.relpath(document, base)


def build(model_text: str, model: dict[str, Any], reply: dict[str, Any], document: bytes, *, proposal_id: str,
          actor: str, origin: str, requested_at: datetime, rationale: str = DEFAULT_RATIONALE,
          known: dict[str, set[str]] | None = None, model_path: Path = Path("model.orm.yaml"),
          document_path: Path | None = None) -> tuple[EvolutionProposal, dict[str, Any]]:
    """The proposal REPLY makes over MODEL (whose bytes are MODEL_TEXT), and the host's log."""
    operations, log = translate(model, reply, document, known=known, model_path=model_path)
    if not operations and reply["appended_rows"] and log["host_drops"]:
        raise _OnlyDrops(log)
    sample = None
    if any(op.kind is EvolutionOperationKind.MODIFY and isinstance(op.locator, ElementLocator)
           and op.locator.collection == "fact_types" for op in operations):
        relative = _relative_document(model_path, document_path) if document_path else reply["document"]
        sample = RoundDocument(path=relative, sha256=_sha(document))
    candidate = output.candidate_document(model, operations)
    built = EvolutionProposal(
        schema_version=3, proposal_id=proposal_id, expected_model_sha256=_sha(model_text.encode("utf-8")),
        candidate_model=CommittedText.from_text(output.candidate_text(candidate), media_type="application/yaml"),
        operations=operations, rationale=rationale, sample_document=sample,
        audit=EvolutionOperationAudit(actor_id=actor, origin=origin, requested_at=requested_at))
    return built, log


def read_reply(path: str | Path) -> tuple[dict[str, Any], str]:
    """The checked reply at PATH and the digest of its bytes."""
    from gnd.evolve.nominations import read_input

    raw, stamp = read_input(path, input_policy.MAX_BYTES)
    try:
        document = input_policy.loads(raw)
    except (ValueError, RecursionError) as error:
        raise ReplyError(f"the reply is not strict JSON: {error}") from None
    return parse_reply(document), stamp.sha256


def gap_of(reply: dict[str, Any], document: bytes) -> dict[str, Any] | None:
    """The reply's specification gap with its located span, or None; a gap whose quote does not locate is refused."""
    gap = reply.get("specification_gap")
    if gap is None:
        return None
    span = _Document(document).span(gap)
    if span is None:
        raise ReplyError("specification_gap.quote: does not locate in the document")
    return {"note": gap["note"], "span": span}


def _checked(model_path: Path, document: bytes, built: EvolutionProposal, before: Any) -> None:
    """Refuse a proposal the additive preview would refuse: its candidate must load and no operation may break the policy."""
    from gnd.decision_log import require_complete
    from gnd.errors import ModelLoadError, ModelValidationError
    from gnd.evolve.consolidation_history import check_rekeyed_samples
    from gnd.evolve.policy import additive_policy_issues, effective_populated
    from gnd.evolve.population_check import verified_sample_appends
    from gnd.evolve.service import journal_entries
    from gnd.model import load_model_bytes_composed

    try:
        candidate = load_model_bytes_composed(built.candidate_model.text.encode("utf-8"), source=model_path,
                                              root=model_path.parent)
    except (ModelLoadError, ModelValidationError) as error:
        raise ReplyError(f"the reply makes a model that does not validate: {error}") from None
    require_complete(model_path, built.expected_model_sha256, candidate=built.candidate_model.sha256)
    check_rekeyed_samples(candidate, journal_entries(model_path))
    verified = (verified_sample_appends(candidate, built, {_sha(document): document})
                if built.sample_document is not None else frozenset())
    issues = additive_policy_issues(before, built, populated=effective_populated(before, built, populated_args=()),
                                    verified_appends=verified)
    if issues:
        listed = "; ".join(f"{issue.operation_id}: {issue.cell} ({issue.detail})" for issue in issues[:5])
        raise ReplyError(f"the additive policy refuses {len(issues)} operation(s) of the reply: {listed}")


def _same_file(left: Path, right: Path) -> bool:
    try:
        return left.resolve() == right.resolve() or (left.exists() and right.exists() and left.samefile(right))
    except OSError:
        return False


def run(model: str | Path, reply_path: str | Path, *, document: str | Path, proposal_id: str, actor: str,
        requested_at: datetime, out: str | Path, round_file_path: str | Path | None = None,
        origin: str = DEFAULT_ORIGIN) -> tuple[int, dict[str, Any] | None, str]:
    """Run ``gnd evolve from-reply``: (exit code, report or None, message).

    Only an accepted translation writes a proposal. If all observations
    are dropped, a requested round file still carries their diagnostics.
    """
    from pydantic import ValidationError

    from gnd.artifacts import ArtifactError
    from gnd.datafile import DataFileError, parse_data
    from gnd.errors import ModelLoadError, ModelValidationError, ReferenceInputError
    from gnd.evolve.nominations import read_input
    from gnd.evolve.service import EvolutionError
    from gnd.evolve.summary import parse_round_file
    from gnd.model import load_model_bytes_composed
    from gnd.model_index import ModelIndex

    try:
        outputs = [Path(out), *([Path(round_file_path)] if round_file_path is not None else [])]
        inputs = [Path(model), Path(reply_path), Path(document)]
        if any(_same_file(target, source) for target in outputs for source in inputs) or (
                len(outputs) == 2 and _same_file(*outputs)):
            raise ReplyError("an output path names an input or the other output")
        reply, reply_sha = read_reply(reply_path)
        raw_document, _ = read_input(document, input_policy.MAX_BYTES)
        if Path(document).name != reply["document"]:
            raise ReplyError(f"the reply is about {reply['document']}, not {Path(document).name}")
        gap = gap_of(reply, raw_document)
        report: dict[str, Any] = {"format": REPORT_FORMAT, "round": proposal_id, "document": reply["document"],
                                  "reply_sha256": reply_sha, "open_questions": len(reply["open_questions"])}
        refusal = None
        if gap is not None:
            log = {"reused": {"object_types": [], "fact_types": []}, "host_drops": []}
            report.update(outcome="held", specification_gap=gap)
            built = None
        else:
            raw_model, _ = read_input(model, input_policy.MAX_BYTES)
            data = parse_data(raw_model, source=model, max_bytes=input_policy.MAX_BYTES)
            if not isinstance(data, dict):
                raise ReplyError("the model is not a mapping")
            before = load_model_bytes_composed(raw_model, source=Path(model), root=Path(model).parent)
            index = ModelIndex.for_model(before)
            known = {"object_types": {str(name) for name in index.object_types_by_id()},
                     "fact_types": {str(row.get("id")) for row in index.iter_fact_types_shared()}}
            try:
                built, log = build(raw_model.decode("utf-8"), data, reply, raw_document, proposal_id=proposal_id,
                                   actor=actor, origin=origin, requested_at=requested_at, known=known,
                                   model_path=Path(model), document_path=Path(document))
                _checked(Path(model), raw_document, built, before)
                report.update(outcome="proposal", operations=len(built.operations),
                              expected_model_sha256=built.expected_model_sha256,
                              candidate_model_sha256=built.candidate_model.sha256)
            except _OnlyDrops as error:
                built, log, refusal = None, error.log, str(error)
        report.update(reused=log["reused"], host_drops=log["host_drops"])
        logged = output.canonical_bytes(round_file(proposal_id, reply, log)) if round_file_path is not None else None
        if logged is not None:
            parse_round_file(logged, round_file_path)
            if len(log["host_drops"]) > MAX_ENTRIES or any(len(ids) > MAX_ENTRIES for ids in log["reused"].values()):
                raise ReplyError("round file exceeds the run record's entry limit")
        if built is not None:
            output.write(Path(out), proposal_text(built).encode("utf-8"))
        if logged is not None:
            output.write(Path(round_file_path), logged)
        if refusal:
            raise ReplyError(refusal)
    except FileNotFoundError as error:
        return 66, None, f"from-reply refused: {error}"
    except (ReplyError, DataFileError, ValidationError, UnicodeDecodeError) as error:
        detail = f"{error.error_count()} error(s) in the proposal" if isinstance(error, ValidationError) else error
        return 3, None, f"from-reply refused: {detail}"
    except (ModelLoadError, ModelValidationError, ReferenceInputError, EvolutionError) as error:
        return 3, None, f"from-reply refused: {error}"
    except (ArtifactError, ValueError) as error:
        return 3, None, f"from-reply refused: {error}"
    except OSError as error:
        return 74, None, f"from-reply could not read or write: {error}"
    return 0, report, ""
