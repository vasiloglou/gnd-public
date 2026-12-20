"""Build a reviewed, occurrence-preserving change from a name to an external identifier."""

from __future__ import annotations

from copy import deepcopy

from pydantic import BaseModel, ConfigDict, Field

from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles
from gnd.redaction import RedactionPolicy
from gnd.refscheme import reference_identity
from gnd.values import identity_key

from .models import ConstraintLocator, ElementLocator, EvolutionOperation, canonical_sha256
from .nominations import located_spans
from .policy import ConstraintSubjects
from .restructure import ReviewedEdit, _elements, build_proposal


class Component(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    fact_type: str = Field(min_length=1)
    role: str = Field(min_length=1)


class Occurrence(Component):
    row: int = Field(strict=True, ge=0)


class Assignment(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    old: str
    new: str = Field(min_length=1)
    at: tuple[Occurrence, ...] | None = Field(default=None, min_length=1)


class Rekey(ReviewedEdit):
    entity: str = Field(min_length=1)
    identifier: tuple[Component, ...] = Field(min_length=2)
    name_fact: str | None = Field(default=None, min_length=1)
    mapping: tuple[Assignment, ...] = Field(min_length=1)


class UndoRekey(ReviewedEdit):
    entity: str = Field(min_length=1)
    undo_proposal_id: str = Field(min_length=1)


def _check_scope(model, index, entity):
    # An inherited composite is not resolvable by the reference reader. Keep
    # the same boundary when later growth introduces a subtype link.
    if model.reference_populations or index.descendants(entity) != {entity} or index.supertype_closure(entity):
        raise ValueError(f"reference populations and subtype identities need separate review for {entity}")


def group_for(model, entity, *, previous=None):
    """A single named entity can need review even when no pair is a merge candidate."""
    index = ModelIndex.for_model(model)
    obj = index.object_type(entity)
    reference = (obj or {}).get("reference") or {}
    value = reference.get("value_type")
    undo = previous if reference.get("mode") == "external" else None
    simple = value and index.primitive(value, variant="strict") == "String"
    if not obj or obj.get("kind") != "entity" or not (undo or simple):
        raise ValueError("rekey needs an entity identified by a single text value")
    _check_scope(model, index, entity)
    facts = sorted(index.facts_for_objects({entity}))
    foreign = {row.element_id for row in model._provenance if row.origin != "model"}
    if foreign.intersection({entity, *facts}):
        raise ValueError("the root must own the entity and every fact it plays in. Rekey before confirming "
                         "dependent rules or review the change separately at the owning root")
    group = {"kind": "object", "signal": "rekey", "members": [entity]}
    evidence = {"entity": entity, "name_type": value, "affected_facts": facts}
    if undo:
        evidence.update(undo_proposal_id=undo["proposal_id"], proposal_sha256=undo["proposal_sha256"])
    return {**group, "group_id": canonical_sha256(group), "evidence": evidence,
            "evidence_sha256": canonical_sha256(evidence), "allowed_actions": ["rekey"], "score": 100}


def _assignments(mapping):
    """Index whole-value replacements and explicit splits separately. Neither overrides the other."""
    whole, specific, old_by_key = {}, {}, {}
    for entry in mapping:
        if old_by_key.setdefault(entry.new, entry.old) != entry.old:
            raise ValueError("rekey cannot merge different old names")
        if entry.at is None:
            if entry.old in whole:
                raise ValueError("duplicate whole-name mapping")
            whole[entry.old] = entry.new
        else:
            for address in entry.at:
                if address in specific:
                    raise ValueError("duplicate occurrence in rekey mapping")
                specific[address] = entry
    if any(entry.old in whole for entry in specific.values()):
        raise ValueError("a split name requires explicit occurrences throughout")
    return whole, specific, old_by_key


def _rewrite(facts, body):
    whole, specific, old_by_key = _assignments(body.mapping)
    used = set()
    citations = {}
    for fact in facts.values():
        roles = [role.get("role_name") for role in ordered_declared_roles(fact) if role["object_type"] == body.entity]
        spans = dict(located_spans(fact.get("provenance"))[1])
        for i, row in enumerate(fact.get("sample_population") or []):
            for role in roles:
                if not role or not isinstance(row, dict) or not isinstance(row.get(role), str):
                    raise ValueError("each rekeyed sample needs a named role with a text value")
                old = row[role]
                if old in whole:
                    key = whole[old]
                    used.add(old)
                else:
                    entry = specific.pop(Occurrence(fact_type=fact["id"], role=role, row=i), None)
                    if entry is None or entry.old != old:
                        raise ValueError("rekey mapping must cover every occurrence with its current name")
                    key = entry.new
                row[role] = key
                if i in spans:
                    citations.setdefault(key, spans[i])
    if specific or whole.keys() != used:
        raise ValueError("unused name or occurrence in rekey mapping")
    return old_by_key, citations


def _project_names(body, entity, value, old_by_key, citations):
    """Project the old name once per new instance. Keep all original rows and their bindings in place."""
    rows, bindings = [], []
    for key, old in old_by_key.items():
        if key in citations:
            bindings.append({"row": len(rows), "span": citations[key]})
        rows.append({"subject": key, "value": old})
    provenance = {}
    if bindings:
        provenance["sample_spans"] = bindings
    spans, _ = located_spans(entity.get("provenance"))
    if spans:
        provenance["spans"] = spans
    return {"id": body.name_fact, "reading": f"{{{body.entity}}} has {{{value}}}",
            "roles": [{"object_type": body.entity, "role_name": "subject"},
                      {"object_type": value, "role_name": "value"}],
            "sample_population": rows, **({"provenance": provenance} if provenance else {})}


def _proposed(body, spans):
    return {"type": "uniqueness", "source": "llm-inferred", "status": "proposed", "modality": "deontic",
            "rationale": body.rationale, "provenance": {"rationale_world_fact": body.rationale,
                                                       **({"spans": spans} if spans else {})}}


def _component_values(fact, subject, partner):
    """The unique partner value observed for each instance in one binary component."""
    values = {}
    for row in fact.get("sample_population") or ():
        if not isinstance(row, dict) or not isinstance(row.get(subject), str) or row.get(partner) is None:
            raise ValueError("missing identifier component")
        key = row[subject]
        value = identity_key(row[partner])
        if values.setdefault(key, value) != value:
            raise ValueError("an instance has conflicting identifier components")
    return values


def active_rekeys(journal):
    """The last unreversed change for each entity in verified journal order."""
    active = {}
    for entry in journal:
        if entry["action"] != "rekey":
            continue
        summary = entry["rekey"]
        entity = summary["entity"]
        if "undo_proposal_id" in summary:
            previous = active.pop(entity, None)
            if previous is None or previous["proposal_id"] != summary["undo_proposal_id"]:
                raise ValueError("restore the rekey history matching the recorded undo")
        else:
            if entity in active:
                raise ValueError("restore the missing undo before the next rekey")
            active[entity] = entry
    return active


def _subject_unique(fact, subject):
    return any(rule.get("type") == "uniqueness" and rule.get("scope") != "external"
               and ModelIndex.constraint_roles(rule) == [subject] for rule in fact.get("constraints") or ())


def check_rekeyed_samples(model, journal):
    """Validate the effective model against every still-active reviewed identifier."""
    active = active_rekeys(journal)
    if not active:
        return
    index = ModelIndex.for_model(model)
    players = index.role_object_types()
    preferred = [rule.get("role_refs") for _, rule, host in index.iter_constraints_shared()
                 if host is None and rule.get("type") == "uniqueness" and rule.get("scope") == "external"
                 and rule.get("preferred")]
    complete = {}
    for entity, entry in active.items():
        _check_scope(model, index, entity)
        kind, refs = reference_identity(entity, model)
        expected = entry["rekey"]["identifier"]
        if (kind != "composite" or expected not in preferred
                or [{"fact_type": ref["fact_type"], "role": ref["role"]} for ref in refs] != expected):
            raise ValueError(f"cannot resolve the reviewed identifier of {entity}")
        components = []
        for ref in refs:
            name, partner = ref["fact_type"], ref["role"]
            roles = players[name]
            subjects = [role for role, player in roles.items() if player == entity]
            if len(roles) != 2 or len(subjects) != 1 or partner in subjects:
                raise ValueError(f"cannot resolve the identifier component {name} of {entity}")
            fact = index.fact_type(name)
            if not _subject_unique(fact, subjects[0]):
                raise ValueError(f"the reviewed identifier of {entity} requires uniqueness on {name}.{subjects[0]}")
            components.append(_component_values(fact, subjects[0], partner))
        keys = set.intersection(*(set(component) for component in components))
        if len({tuple(component[key] for component in components) for key in keys}) != len(keys):
            raise ValueError(f"duplicate compound identifier for {entity}")
        complete[entity] = keys
    for fact in index.iter_fact_types_shared():
        for role, entity in players[fact["id"]].items():
            if entity not in complete:
                continue
            for row in fact.get("sample_population") or ():
                key = row.get(role) if isinstance(row, dict) else None
                if not isinstance(key, str) or key not in complete[entity]:
                    raise ValueError(f"incomplete identifier for {entity} in {fact['id']}.{role}. "
                                     "Use an evidenced instance key or hold the reply for review")


def _identifier(body, facts, keys):
    """Each component must be a total function of the new instance. The checker verifies joint uniqueness."""
    seen = set()
    spans = []
    for ref in body.identifier:
        fact = facts.get(ref.fact_type)
        if not fact or ref.fact_type in seen or len(ordered_declared_roles(fact)) != 2:
            raise ValueError("each identifier component needs a distinct binary fact of the entity")
        seen.add(ref.fact_type)
        roles = {r.get("role_name"): r["object_type"] for r in ordered_declared_roles(fact)}
        subjects = [role for role, player in roles.items() if player == body.entity]
        if len(subjects) != 1 or ref.role not in roles or ref.role in subjects:
            raise ValueError("the identifier must name the partner role of the entity")
        values = _component_values(fact, subjects[0], ref.role)
        if values.keys() != keys:
            raise ValueError("an identifier component is missing for an instance")
        evidence = located_spans(fact.get("provenance"))[0]
        spans.extend(evidence)
        if not _subject_unique(fact, subjects[0]):
            fact.setdefault("constraints", []).append({**_proposed(body, evidence), "roles": subjects})
    if body.name_fact and body.name_fact not in seen:
        raise ValueError("the projected name must participate in the identifier")
    return {**_proposed(body, spans), "scope": "external", "preferred": True,
            "role_refs": [ref.model_dump() for ref in body.identifier]}


def check_dependents(before, candidate):
    """A different entity may now have a nested composite through the rekeyed one."""
    for oid, obj in ModelIndex.for_model(before).object_types_by_id().items():
        if ((obj.get("reference") or {}).get("mode") == "external"
                and reference_identity(oid, before)[0] == "composite"
                and reference_identity(oid, candidate)[0] == "unmatchable"):
            raise ValueError(f"the reviewed identifier makes the reference for {oid} unmatchable")


def build(document, model_text, group, body, *, model, actor, taken, serialize):
    if body.requested_at.tzinfo is None:
        raise ValueError("requested_at needs a UTC offset")
    if group["evidence"].get("undo_proposal_id"):
        raise ValueError("undo the previous rekey before selecting a new identifier")
    if body.name_fact in taken:
        raise ValueError("the new name fact needs an unused id")
    entity = next((obj for obj in _elements(document, "object_types") if obj["id"] == body.entity), None)
    affected = set(group["evidence"]["affected_facts"])
    originals = {fact["id"]: fact for fact in _elements(document, "fact_types") if fact["id"] in affected}
    if entity is None or originals.keys() != affected:
        raise ValueError("the root must own the entity and every fact it plays in. Rekey before confirming "
                         "dependent rules or review the change separately at the owning root")
    facts = deepcopy(originals)
    old_by_key, citations = _rewrite(facts, body)
    if body.name_fact:
        value = group["evidence"]["name_type"]
        projected = _project_names(body, entity, value, old_by_key, citations)
        players = ModelIndex.for_model(model).role_object_types()
        if any(players.get(name, {}).get(role) == body.entity
               for name, role in RedactionPolicy.from_model(model).effective_roles):
            projected["redact"] = True
        facts[body.name_fact] = projected
    rule = _identifier(body, facts, old_by_key.keys())
    operations = [EvolutionOperation(
        operation_id="change-reference", kind="modify",
        locator=ElementLocator(collection="object_types", element_id=body.entity),
        before=entity, after={**entity, "reference": {"mode": "external"}})]
    for name, original in originals.items():
        fact = facts[name]
        if fact != original:
            operations.append(EvolutionOperation(
                operation_id=f"remap-{name}", kind="modify", before=original, after=fact,
                locator=ElementLocator(collection="fact_types", element_id=name)))
    if body.name_fact:
        operations.append(EvolutionOperation(
            operation_id="project-name", kind="add", after=facts[body.name_fact],
            locator=ElementLocator(collection="fact_types", element_id=body.name_fact)))
    operations.append(EvolutionOperation(operation_id="add-identifier", kind="add", after=rule,
                                         locator=ConstraintLocator(host="model", family="uniqueness")))
    summary = {"entity": body.entity, "identifier": rule["role_refs"], "name_fact": body.name_fact,
               "instances": len(old_by_key), "affected_facts": sorted(facts)}
    return build_proposal(document, model_text, operations, body, actor, serialize), summary


def undo(document, model_text, group, body, prior, *, model, actor, serialize):
    """Reverse only the verified rekey operations, leaving unrelated checkpoints intact."""
    from .service import _parse_model_text

    if body.requested_at.tzinfo is None or body.proposal_id == body.undo_proposal_id:
        raise ValueError("undo needs a fresh proposal id and requested_at with a UTC offset")
    evidence = group["evidence"]
    if (prior.proposal.proposal_id != body.undo_proposal_id
            or prior.proposal_sha256 != evidence.get("proposal_sha256")):
        raise ValueError("undo needs the recorded rekey proposal")
    expected = _parse_model_text(prior.candidate_model.text, "model")
    names = set(evidence["affected_facts"])

    def affected(doc):
        return {fact["id"]: fact for fact in _elements(doc, "fact_types")
                if any(role["object_type"] == body.entity for role in ordered_declared_roles(fact))}

    subjects = ConstraintSubjects(ModelIndex.for_model(model))

    def dependent_rules(doc):
        return [rule for rule in _elements(doc, "constraints") if subjects.for_constraint(rule, None) & names]

    original = affected(expected)
    if (original.keys() != names or canonical_sha256(original) != canonical_sha256(affected(document))
            or canonical_sha256(dependent_rules(expected)) != canonical_sha256(dependent_rules(document))):
        raise ValueError("facts or rules changed since the rekey. Review later edits before undo")
    operations = []
    for operation in reversed(prior.proposal.operations):
        locator = operation.locator
        if isinstance(locator, ConstraintLocator) and locator.host == "model" and operation.kind == "add":
            locator = ConstraintLocator(host="model", family="uniqueness",
                                        canonical_before_sha256=operation.after_sha256)
        elif not (isinstance(locator, ElementLocator) and (
                (locator.collection == "object_types" and locator.element_id == body.entity and operation.kind == "modify")
                or (locator.collection == "fact_types" and locator.element_id in names
                    and operation.kind in ("add", "modify")))):
            raise ValueError("operation outside the recorded rekey")
        operations.append(EvolutionOperation(
            operation_id=operation.operation_id, kind="delete" if operation.kind == "add" else "modify",
            locator=locator, before=operation.after, after=operation.before))
    summary = {"entity": body.entity, "undo_proposal_id": body.undo_proposal_id, "affected_facts": sorted(names)}
    return build_proposal(document, model_text, operations, body, actor, serialize), summary
