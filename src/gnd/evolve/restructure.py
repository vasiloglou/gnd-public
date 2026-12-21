"""Build the proposal of one reviewed fact-level restructuring.

A restructuring introduces an entity type for something several fact types
describe in parts, such as an event with its own parties and dates. The
reviewed decision states the change; the consolidation driver builds the
proposal and its preview from it, so the reviewer writes no proposal by hand.

The change is confined to the reviewed group: every removed or rewired fact
type is a member, every added fact type has a role the introduced entity type
plays, and nothing else is touched. Populated members need an explicit
assignment of each row to an instance of the introduced entity.
"""

from __future__ import annotations

import copy
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from gnd.artifacts import canonical_json_bytes
from gnd.model_queries import named_fact_types, named_object_types

from .models import (
    CommittedText,
    ConstraintLocator,
    ElementLocator,
    EvolutionOperation,
    EvolutionOperationAudit,
    EvolutionOperationKind,
    EvolutionProposal,
    canonical_sha256,
)
from .restructure_rows import RowMapping, move_rows

ORIGIN = "gnd.evolve.consolidation"


class Rewire(BaseModel):
    """One role of a surviving member that the introduced entity type plays from now on."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    fact_type: str = Field(min_length=1)
    role: str = Field(min_length=1)
    role_name: str | None = Field(default=None, min_length=1)
    reading: str = Field(min_length=1)


class ReviewedEdit(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    proposal_id: str = Field(min_length=1)
    requested_at: datetime
    rationale: str = Field(min_length=1)
    accepted_blast_radius_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


class Restructure(ReviewedEdit):
    entity: dict[str, Any]
    object_types: tuple[dict[str, Any], ...] = ()
    add: tuple[dict[str, Any], ...] = Field(min_length=1)
    constraints: tuple[dict[str, Any], ...] = ()
    remove: tuple[str, ...] = ()
    rewire: tuple[Rewire, ...] = ()
    # Omit the default to preserve the identity of existing journal decisions.
    row_mapping: tuple[RowMapping, ...] = Field(default=(), exclude_if=lambda items: not items)


def _identifier(element: Any, label: str) -> str:
    identifier = element.get("id") if isinstance(element, dict) else None
    if not isinstance(identifier, str) or not identifier or identifier != identifier.strip():
        raise ValueError(f"{label} needs an id that is a name")
    return identifier


def _rules(element: dict[str, Any], label: str) -> list[dict[str, Any]]:
    """The rules ELEMENT carries, read as a list of mappings or refused."""
    rules = element.get("constraints")
    if rules is None:
        return []
    if not isinstance(rules, list) or not all(isinstance(rule, dict) for rule in rules):
        raise ValueError(f"{label} carries constraints that are not a list of rules")
    return rules


def _computed(fact: dict[str, Any]) -> bool:
    """Whether FACT is computed from other fact types, wholly or in part."""
    return fact.get("derivation_rule") is not None or fact.get("derivation") not in (None, "asserted")


def _readers(document: dict[str, Any], facts: dict[Any, dict[str, Any]], fact_type: str) -> list[dict[str, Any]]:
    """Every rule, derivation or other declaration of DOCUMENT outside FACT_TYPE that names it as a fact type."""
    found = [rule for rule in document.get("constraints") or [] if isinstance(rule, dict) and fact_type in named_fact_types(rule)]
    for name, fact in facts.items():
        if name == fact_type:
            continue
        found += [rule for rule in fact.get("constraints") or [] if isinstance(rule, dict) and fact_type in named_fact_types(rule)]
        declared = {key: value for key, value in fact.items() if key != "constraints"}
        if fact_type in named_fact_types(declared):
            found.append(declared)
    for key, value in document.items():
        if key not in ("fact_types", "constraints") and fact_type in named_fact_types(value):
            found.append({"section": key})
    return found


def _spans(element: dict[str, Any]) -> list[Any]:
    provenance = element.get("provenance")
    spans = provenance.get("spans") if isinstance(provenance, dict) else None
    return list(spans) if isinstance(spans, list) else []


def _elements(document: dict[str, Any], collection: str) -> list[dict[str, Any]]:
    return [item for item in document.get(collection) or [] if isinstance(item, dict)]


def movement_id(summary):
    """Bind reviewed assignments and output row indices even when the candidate bytes are identical."""
    movement = {"row_mapping": summary["row_mapping"], "projected_rows": summary["projected_rows"]}
    return f"introduce-{canonical_sha256(movement)}"


def build(document: dict[str, Any], model_text: str, group: dict[str, Any], body: Restructure, *, index, actor: str,
          taken: set[str], passages: dict[str, list[Any]], serialize, redacted=frozenset()) -> tuple[EvolutionProposal, dict[str, Any]]:
    """The proposal for BODY over DOCUMENT, and the lists a reviewer reads: added, removed, rewired.

    TAKEN is every id of the composed model. PASSAGES maps an entity type a
    nomination proposes as missing to its located passages. SERIALIZE writes a
    candidate document as model text.
    """
    if group.get("kind") != "fact":
        raise ValueError("a restructuring is decided on a group of fact types")
    if body.requested_at.tzinfo is None:
        raise ValueError("requested_at needs a UTC offset")
    members = set(group["members"])
    facts = {item.get("id"): item for item in _elements(document, "fact_types")}
    rewired = [entry.fact_type for entry in body.rewire]
    touched = [*body.remove, *rewired]
    if len(set(touched)) != len(touched):
        raise ValueError("a fact type is removed or rewired once")
    if not touched:
        raise ValueError("a restructuring removes or rewires a member of the group")
    outside = sorted(set(touched) - members)
    if outside:
        raise ValueError(f"removed and rewired fact types must be members of the reviewed group: {', '.join(outside)}")
    absent = sorted(name for name in touched if name not in facts)
    if absent:
        raise ValueError(f"the root does not own {', '.join(absent)}: an included fact type is changed in its own file")

    entity = copy.deepcopy(body.entity)
    introduced = _identifier(entity, "the introduced entity type")
    if entity.get("kind") != "entity":
        raise ValueError("the introduced type is an entity type")
    new_objects = [entity, *(copy.deepcopy(item) for item in body.object_types)]
    new_facts = [copy.deepcopy(item) for item in body.add]
    names = [_identifier(item, "an added declaration") for item in (*new_objects, *new_facts)]
    if len(set(names)) != len(names) or taken.intersection(names):
        raise ValueError("an added declaration names an id the model or the decision already has")
    rule_ids: list[Any] = []
    for fact in new_facts:
        roles = fact.get("roles")
        if not isinstance(roles, list) or not all(isinstance(role, dict) for role in roles):
            raise ValueError(f"added fact type {fact['id']} needs a list of roles")
        if not any(role.get("object_type") == introduced for role in roles):
            raise ValueError(f"added fact type {fact['id']} has no role the introduced entity type plays")
        if fact.get("sample_population"):
            raise ValueError(f"added fact type {fact['id']} holds rows: the declaration moves and adds no rows. "
                             "Supply row_mapping instead")
        if body.row_mapping and _computed(fact):
            raise ValueError("a row mapping cannot populate computed facts")
        own = _rules(fact, f"added fact type {fact['id']}")
        if any(rule.get("status") == "confirmed" for rule in own):
            raise ValueError(f"a rule on added fact type {fact['id']} is confirmed: a restructuring confirms nothing")
        rule_ids += [rule["id"] for rule in own if "id" in rule]

    reshaped = {fact["id"] for fact in new_facts} | set(rewired)
    brought = {item["id"] for item in new_objects}
    rules = [copy.deepcopy(rule) for rule in body.constraints]
    for rule in rules:
        # What a rule reads is what the validator resolves in it; a quote or a rationale that spells an id reads nothing.
        if not isinstance(rule.get("type"), str) or not (named_fact_types(rule) & reshaped or named_object_types(rule) & brought):
            raise ValueError("a rule of the restructuring has a type and reads an added or rewired fact type, "
                             "or an object type the restructuring adds")
        if rule.get("status") == "confirmed":
            raise ValueError("a rule of the restructuring is confirmed: a restructuring confirms nothing")
    if body.row_mapping:
        added_rules = [rule for fact in new_facts for rule in _rules(fact, fact["id"])]
        if any(rule.get("status") != "proposed" for rule in (*added_rules, *rules)):
            raise ValueError("every new rule in a row-moving restructuring must be proposed")
    rule_ids += [rule["id"] for rule in rules if "id" in rule]
    # An id is taken while the model has it, whether or not this decision removes its holder: a reused id would
    # make a later reader take the new rule for the old one.
    if (not all(isinstance(name, str) and name for name in rule_ids) or len(set(rule_ids)) != len(rule_ids)
            or taken.intersection(rule_ids) or set(rule_ids) & set(names)):
        raise ValueError("an added rule names an id the model or the decision already has")

    dropped: list[dict[str, Any]] = []
    carried: list[Any] = list(_spans(entity)) + list(passages.get(introduced, ()))
    for name in body.remove:
        fact = facts[name]
        if fact.get("sample_population") and not body.row_mapping:
            raise ValueError(f"removed fact type {name} holds sample rows: supply row_mapping")
        if _computed(fact):
            raise ValueError(f"removed fact type {name} is computed by a derivation rule: change or retire the rule first")
        if _readers(document, facts, name):
            raise ValueError(f"removed fact type {name} is read by a rule or a derivation elsewhere in the model")
        for rule in _rules(fact, f"removed fact type {name}"):
            if rule.get("status") == "confirmed":
                raise ValueError(f"removed fact type {name} carries a confirmed rule")
            dropped.append({"fact_type": name, **{key: rule[key] for key in ("id", "type", "roles", "role") if key in rule}})
        carried.extend(_spans(fact))
    if body.row_mapping:
        for name in rewired:
            carried.extend(_spans(facts[name]))
    unique: dict[bytes, Any] = {}
    for span in carried:
        unique.setdefault(canonical_json_bytes(span), span)
    if unique:
        entity["provenance"] = {**(entity.get("provenance") if isinstance(entity.get("provenance"), dict) else {}),
                                "spans": list(unique.values())}

    movement = {}
    rewritten = {}
    if body.row_mapping:
        rewritten, destinations = move_rows(body, facts, new_facts, redacted, index=index)
        movement = {"row_mapping": [item.model_dump(mode="json") for item in body.row_mapping],
                    "projected_rows": destinations}
    operations: list[EvolutionOperation] = [
        EvolutionOperation(operation_id=(movement_id(movement) if movement and item is entity else f"add-object-{item['id']}"),
                           kind=EvolutionOperationKind.ADD,
                           locator=ElementLocator(collection="object_types", element_id=item["id"]), after=item)
        for item in new_objects]
    for name in body.remove:
        operations.append(EvolutionOperation(
            operation_id=f"remove-{name}", kind=EvolutionOperationKind.DELETE,
            locator=ElementLocator(collection="fact_types", element_id=name), before=copy.deepcopy(facts[name])))
    for entry in body.rewire:
        before = facts[entry.fact_type]
        roles = before.get("roles") or []
        held = [role for role in roles if isinstance(role, dict) and role.get("role_name") == entry.role]
        if len(held) != 1:
            raise ValueError(f"fact type {entry.fact_type} has no one role named {entry.role}")
        if before.get("sample_population") and not body.row_mapping:
            raise ValueError(f"rewired fact type {entry.fact_type} holds sample rows: supply row_mapping")
        if _computed(before):
            raise ValueError(f"rewired fact type {entry.fact_type} is computed by a derivation rule: change the rule first")
        own = _rules(before, f"rewired fact type {entry.fact_type}")
        readers = _readers(document, facts, entry.fact_type)
        # A confirmed rule was confirmed about the old role player. With another player it says something nobody reviewed.
        if any(rule.get("status") == "confirmed" for rule in (*own, *(reader for reader in readers if "type" in reader))):
            raise ValueError(f"rewired fact type {entry.fact_type} is read by a confirmed rule: a restructuring confirms "
                             "nothing, so the rule is decided again before the role changes its player")
        renamed = entry.role_name is not None and entry.role_name != entry.role
        if renamed:
            if any(isinstance(role, dict) and role.get("role_name") == entry.role_name for role in roles):
                raise ValueError(f"fact type {entry.fact_type} already has a role named {entry.role_name}")
            if own or readers:
                raise ValueError(f"role {entry.role} of {entry.fact_type} is renamed while a rule or another "
                                 "declaration reads the fact type: keep the role name")
        after = copy.deepcopy(before)
        if entry.fact_type in rewritten:
            after["sample_population"] = rewritten[entry.fact_type]
        after["reading"] = entry.reading
        for role in after["roles"]:
            if isinstance(role, dict) and role.get("role_name") == entry.role:
                role["object_type"] = introduced
                if renamed:
                    role["role_name"] = entry.role_name
        operations.append(EvolutionOperation(
            operation_id=f"rewire-{entry.fact_type}", kind=EvolutionOperationKind.MODIFY,
            locator=ElementLocator(collection="fact_types", element_id=entry.fact_type),
            before=copy.deepcopy(before), after=after))
    for fact in new_facts:
        operations.append(EvolutionOperation(
            operation_id=f"add-{fact['id']}", kind=EvolutionOperationKind.ADD,
            locator=ElementLocator(collection="fact_types", element_id=fact["id"]), after=fact))

    for number, rule in enumerate(rules):
        operations.append(EvolutionOperation(
            operation_id=f"add-rule-{number}", kind=EvolutionOperationKind.ADD,
            locator=ConstraintLocator(host="model", family=rule["type"]), after=rule))

    proposal = build_proposal(document, model_text, operations, body, actor, serialize)
    summary = {"introduced": [item["id"] for item in new_objects], "added": [fact["id"] for fact in new_facts],
               "removed": list(body.remove), "rewired": rewired, "dropped_proposed_rules": dropped,
               "added_rules": [{key: rule[key] for key in ("id", "type") if key in rule} for rule in rules]}
    if movement:
        summary.update(movement)
        summary["added_rules"].extend(
            {"fact_type": fact["id"], **{key: rule[key] for key in ("id", "type", "roles", "role") if key in rule}}
            for fact in new_facts for rule in _rules(fact, fact["id"]))
    return proposal, summary


def build_proposal(document, model_text, operations, body, actor, serialize) -> EvolutionProposal:
    """Replay a driver-built edit once to bind its candidate text to the reviewed operations."""
    from hashlib import sha256

    from .service import _apply_declared_operations

    candidate = _apply_declared_operations(document, tuple(operations))
    return EvolutionProposal(
        proposal_id=body.proposal_id, expected_model_sha256=sha256(model_text.encode("utf-8")).hexdigest(),
        candidate_model=CommittedText.from_text(serialize(candidate), media_type="application/yaml"),
        operations=tuple(operations), rationale=body.rationale,
        audit=EvolutionOperationAudit(actor_id=actor, origin=ORIGIN, requested_at=body.requested_at))
