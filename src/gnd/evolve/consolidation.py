"""Drive one reviewed consolidation decision with the ordinary evolution transaction."""

import argparse
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from gnd import decision_log, input_policy
from gnd.artifacts import (
    ArtifactError,
    canonical_json_bytes,
    has_publication_evidence,
    publish_leaf_atomic,
    read_regular_bounded,
    sha256_hex,
)
from gnd.errors import (
    ModelLoadError,
    ModelValidationError,
    PopulationLoadError,
    ReferenceInputError,
)
from gnd.exits import EXIT_CONSOLIDATION_PARTIAL
from gnd.model import load_model_bytes_composed
from gnd.model._unattended import _is_int
from gnd.model_index import ModelIndex
from gnd.model_queries import named_fact_types, ordered_declared_roles
from gnd.redaction import RedactionPolicy
from gnd.values import identity_key

from .candidates import (
    DEFAULT_MAX_ITEMS,
    DEFAULT_MAX_PAIRS,
    ITEMS_HELP,
    LIMIT_REASONS,
    PAIRS_HELP,
    discover_candidates,
    partial_warning,
)
from .models import (
    ConstraintLocator,
    ElementLocator,
    EvolutionPreview,
    RoleLocator,
    canonical_sha256,
)
from .nominations import read_nomination_file, resolve_assessments, resolve_missing_entities
from .population_check import sample_population_report
from .rekey import (
    Rekey,
    UndoRekey,
    active_rekeys,
    check_dependents,
    check_rekeyed_samples,
    group_for,
    undo,
)
from .rekey import build as build_rekey
from .restructure import Restructure, movement_id
from .restructure import build as build_restructure
from .service import EvolutionError, EvolutionService, _missing_artifact, _parse_model_text


class Move(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    source: str
    target: str
    roles: dict[str, str]


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    action: Literal["leave", "merge", "demote-to-row", "link-subtype", "restructure", "rekey"]
    actor: str = Field(min_length=1)
    model_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    group_id: str = Field(pattern=r"^[a-f0-9]{64}$")
    evidence_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    preview: EvolutionPreview | None = None
    moves: tuple[Move, ...] = ()
    restructure: Restructure | None = None
    rekey: Rekey | UndoRekey | None = None
    supersedes: tuple[str, ...] = ()
    supersession_reason: str | None = None


def _payload(decision, *, exclude=()):
    omitted = set(exclude)
    if not decision.supersedes and decision.supersession_reason is None:
        omitted.update(("supersedes", "supersession_reason"))
    if decision.rekey is None:
        omitted.add("rekey")
    if decision.restructure is None:
        # Left out when unset, so every earlier decision keeps its identity.
        omitted.add("restructure")
    return decision.model_dump(mode="json", exclude=omitted)


def _located_rows(fact, mapping):
    spans = defaultdict(list)
    for entry in (fact.get("provenance") or {}).get("sample_spans", []):
        if not isinstance(entry, dict) or not _is_int(entry.get("row")) or "span" not in entry:
            raise ValueError("invalid source span entry")
        spans[entry["row"]].append(canonical_json_bytes(entry["span"]))
    result = Counter()
    for i, row in enumerate(fact.get("sample_population") or []):
        mapped = tuple(sorted((mapping[key], identity_key(value)) for key, value in row.items()))
        result[mapped, tuple(sorted(spans[i]))] += 1
    return result


def _redirects_entity_reference(operation, removed, survivors):
    """Check that a dependent entity changes only its reference value type."""
    if operation.kind != "modify" or operation.before.get("kind") != "entity":
        return False
    old_ref = operation.before.get("reference")
    new_ref = operation.after.get("reference")
    if not isinstance(old_ref, dict) or not isinstance(new_ref, dict):
        return False
    old_id, new_id = old_ref.get("value_type"), new_ref.get("value_type")
    if not isinstance(old_id, str) or old_id not in removed:
        return False
    if not isinstance(new_id, str) or new_id not in survivors:
        return False
    expected = {**operation.before, "reference": {**old_ref, "value_type": new_id}}
    return canonical_sha256(expected) == operation.after_sha256


def _contrary_evidence(group, groups, leaves, successors):
    if group["kind"] != "object":
        return []
    selected = set(group["members"])
    current = {g["evidence_sha256"]: g["assessment"] for g in groups if "assessment" in g}
    records = []
    recorded = set()
    for leave in leaves:
        claim = leave.get("assessment")
        if not claim:
            continue
        endpoints = successors.get(leave["id"], [[m] for m in claim["members"]])
        if sum(bool(selected.intersection(options)) for options in endpoints) >= 2:
            digest = leave["evidence_sha256"]
            recorded.add(digest)
            records.append({"id": leave["id"], "assessment": claim, "reviewed_leave": True,
                            "evidence_sha256": digest, "verified": digest in current,
                            **({"current_endpoints": endpoints} if leave["id"] in successors else {})})
    for digest, claim in sorted(current.items()):
        if (digest not in recorded and digest != group["evidence_sha256"]
                and len(selected.intersection(claim["members"])) >= 2):
            records.append({"id": digest, "assessment": claim, "reviewed_leave": False,
                            "evidence_sha256": digest, "verified": True})
    return records


def _check_assessed_mutation(decision, group, contrary, before, after):
    claim = group.get("assessment")
    if "allowed_actions" in group and decision.action not in group["allowed_actions"]:
        raise ValueError("action conflicts with entity assessment or pinned ownership")
    if claim and decision.action == "link-subtype":
        narrow, broad = claim["members"]
        old = ModelIndex.for_model(before).object_type(narrow)
        new = ModelIndex.for_model(after).object_type(narrow)
        if not new or broad not in set(new.get("subtype_of", ())) - set(old.get("subtype_of", ())):
            raise ValueError("subtype direction differs from assessment")
    if decision.action == "merge" and group["kind"] == "object":
        pinned = {e["id"] for e in group["evidence"] if e.get("root_owned") is False}
        if pinned:
            surviving = set(group["members"]) & ModelIndex.for_model(after).object_types_by_id().keys()
            if surviving != pinned:
                raise ValueError("the pinned member must be the unique survivor")
    if before._included != after._included:
        raise ValueError("mutation changed pinned includes")

    def conflicts(record):
        if record["reviewed_leave"]:
            return True
        other = record["assessment"]
        if decision.action == "merge":
            return other["relation"] != "equivalent"
        if decision.action == "link-subtype" and other["relation"] == "subtype":
            narrow, broad = other["members"]
            new = ModelIndex.for_model(after).object_type(narrow)
            return not new or broad not in (new.get("subtype_of") or ())
        return True

    required = {record["id"] for record in contrary if conflicts(record)}
    if (set(decision.supersedes) != required or len(decision.supersedes) != len(required)
            or bool((decision.supersession_reason or "").strip()) != bool(required)):
        raise ValueError("contrary evidence requires explicit supersession IDs and reason")


def _check_mutation(decision, group, before, after):
    old, new = ModelIndex.for_model(before), ModelIndex.for_model(after)
    old_roles, new_roles = old.role_object_types(), new.role_object_types()
    members = set(group["members"])
    old_facts = {fact["id"]: fact for fact in old.iter_fact_types_shared()}
    new_facts = {fact["id"]: fact for fact in new.iter_fact_types_shared()}
    old_objects, new_objects = old.object_types_by_id(), new.object_types_by_id()
    surviving = new_facts if group["kind"] == "fact" else new_objects
    removed = members.difference(surviving)
    if decision.action in ("merge", "demote-to-row") and not removed:
        raise ValueError("the reviewed decision did not remove a selected member")
    if decision.action == "link-subtype" and (
        group["kind"] != "object"
        or removed
        or not any(
            members.intersection(
                set(new_objects[m].get("subtype_of", ()))
                - set(old_objects[m].get("subtype_of", ()))
            )
            for m in members
        )
    ):
        raise ValueError("the reviewed decision did not link two group members")

    if decision.action == "merge" and not (members & surviving.keys()):
        raise ValueError("a merge needs a surviving group member")
    if (old_objects.keys() - new_objects.keys()) - members:
        raise ValueError("an unrelated object was removed")
    survivor_ids = (
        members & new_objects.keys() if decision.action == "merge" and group["kind"] == "object" else set()
    )
    if survivor_ids:
        for fact_id, roles in old_roles.items():
            for role, player in roles.items():
                if (
                    player in removed
                    and fact_id in new_roles
                    and new_roles[fact_id].get(role) not in survivor_ids
                ):
                    raise ValueError(
                        "a removed object role must reference a surviving group member"
                    )
    destinations = {}
    required = {}
    affected = set()
    for move in decision.moves:
        if move.source not in old_facts or move.source in new_facts or move.target not in new_facts:
            raise ValueError("a row transfer must name a removed source and surviving target")
        if (
            move.source in destinations
            or set(move.roles) != set(old_roles[move.source])
            or (
                set(move.roles.values()) != set(new_roles[move.target])
                or len(set(move.roles.values())) != len(move.roles)
            )
        ):
            raise ValueError(
                "each transfer requires a distinct source and a total role correspondence"
            )
        if group["kind"] == "fact" and (move.source not in members or move.target not in members):
            raise ValueError("row move is outside the selected fact group")
        destinations[move.source] = move.target
        required.setdefault(move.target, Counter()).update(
            _located_rows(old_facts[move.source], move.roles)
        )
        affected.add(move.target)
    # Allow selected declarations, their dependent references and row-transfer destinations.
    object_ids = members if group["kind"] == "object" else set()
    fact_ids = members if group["kind"] == "fact" else {
        key for key, roles in old_roles.items() if removed.intersection(roles.values())
    }
    if destinations.keys() - fact_ids:
        raise ValueError("a row source is outside the reviewed group")
    fact_ids = fact_ids.union(destinations.values())
    reference_redirected = False
    for operation in decision.preview.proposal.operations:
        locator = operation.locator
        if isinstance(locator, ElementLocator):
            if locator.collection == "object_types":
                if locator.element_id in object_ids:
                    continue
                if survivor_ids and _redirects_entity_reference(operation, removed, survivor_ids):
                    reference_redirected = True
                    continue
            if locator.collection == "fact_types" and locator.element_id in fact_ids:
                continue
        elif (isinstance(locator, RoleLocator) and locator.fact_type_id in fact_ids) or (
            isinstance(locator, ConstraintLocator) and locator.host_id in fact_ids
        ):
            continue
        raise ValueError("proposal operation outside the reviewed group")
    if reference_redirected:
        # Multiple parents can agree on a primitive even when their reference IDs differ.
        old_references, new_references = old.reference_value_types(), new.reference_value_types()
        players = {player for roles in new_roles.values() for player in roles.values()}
        dependent_players = {
            player for player in players
            if old_references.get(player) != new_references.get(player)
            or old.primitive(player, variant="strict") != new.primitive(player, variant="strict")
        }
        affected.update(
            key for key, roles in new_roles.items() if dependent_players.intersection(roles.values())
        )
    for key, fact in old_facts.items():
        if key not in new_facts:
            if (
                key not in removed
                and key not in destinations
                and not removed.intersection(old_roles[key].values())
            ):
                raise ValueError("an unrelated fact was removed")
            if fact.get("sample_population") and key not in destinations:
                raise ValueError("deleted observations lack a declared destination")
            continue
        if fact != new_facts[key]:
            affected.add(key)
        if fact.get("sample_population"):
            if not set(old_roles[key]) <= set(new_roles[key]):
                raise ValueError("a surviving sampled fact lost a role")
            required.setdefault(key, Counter()).update(
                _located_rows(fact, {r: r for r in old_roles[key]})
            )
    # Each removed declaration must retain its cited locations in the selected survivors.
    survivors = [surviving[m] for m in members.intersection(surviving)]
    survivors.extend(new_facts[key] for key in destinations.values())
    kept_spans = set()
    for element in survivors:
        provenance = element.get("provenance") or {}
        kept_spans.update(canonical_json_bytes(span) for span in provenance.get("spans", []))
        kept_spans.update(
            canonical_json_bytes(entry["span"]) for entry in provenance.get("sample_spans", [])
        )
    deleted = [old_objects[k] for k in old_objects.keys() - new_objects.keys()]
    deleted.extend(old_facts[k] for k in old_facts.keys() - new_facts.keys())
    for element in deleted:
        if any(
            canonical_json_bytes(span) not in kept_spans
            for span in (element.get("provenance") or {}).get("spans", [])
        ):
            raise ValueError("a removed declaration lost its source span")
    # A passing verdict cannot protect a constraint the proposal removed.
    # An unchanged predicate may move to the surviving host with its observations.
    current_constraints = {
        (host["id"] if host else None, canonical_json_bytes(rule, exact_numbers=True))
        for _, rule, host in new.iter_constraints_shared()
    }
    for _, rule, host in old.iter_constraints_shared():
        old_host = host["id"] if host else None
        new_host = destinations.get(old_host, old_host)
        if (new_host, canonical_json_bytes(rule, exact_numbers=True)) not in current_constraints:
            raise ValueError("consolidation dropped or altered an existing constraint")
    for key, rows in required.items():
        present = _located_rows(new_facts[key], {r: r for r in new_roles[key]})
        if rows - present:
            raise ValueError("the proposal lost a required sample row or source span")
    affected.update(new_facts.keys() - old_facts.keys())
    if decision.action == "demote-to-row" and not any(
        len(new_facts[k].get("sample_population", []))
        > len(old_facts.get(k, {}).get("sample_population", []))
        for k in affected
    ):
        raise ValueError("demotion requires a surviving fact to acquire a sample row")
    if new_facts and affected:
        _check_samples(after, affected)


def _check_samples(after, affected, *, rekey_from=None, row_additions=None):
    if after.reference_populations:
        raise ValueError("a reference-bound population needs separate review")
    moving_rows = row_additions is not None
    facts, results, subjects = sample_population_report(after)
    populated = {name for name, rows in facts.items() if rows}
    index = ModelIndex.for_model(after)
    for ref, constraint, host in index.iter_constraints_shared():
        touched = subjects.for_constraint(constraint, host["id"] if host else None)
        if touched and touched.isdisjoint(affected):
            continue
        verdict = results.get(ref)
        allow_unplayed = bool(rekey_from) or (moving_rows and verdict == "vacuous")
        if not touched and allow_unplayed and constraint.get("type") in ("value", "cardinality", "subtype-partition"):
            # A resolved object scope can have no players. Unknown dependencies still fail closed.
            scope = subjects.object_scope(constraint)
            if scope and rekey_from not in scope and all(index.object_type(oid) is not None for oid in scope):
                continue
        if rekey_from and touched and constraint.get("status") != "proposed":
            raise ValueError("rekey requires every affected rule to be proposed")
        missing = touched.difference(facts)
        if moving_rows and touched and all(index.fact_type(name) is not None for name in missing):
            # Leave proposals on empty declarations pending. A vacuous join
            # involving populated subjects still needs evidence.
            if verdict == "vacuous" and populated.isdisjoint(touched):
                if constraint.get("status") == "proposed":
                    continue
                # New rules must be proposed. An existing object-wide restriction
                # already covers empty additions. Vacuity supplies no new evidence.
                if (host is None and constraint.get("type") == "value" and constraint.get("status") == "confirmed"
                        and (touched & affected) <= row_additions):
                    scope = subjects.object_scope(constraint)
                    if scope and all(index.object_type(oid) is not None for oid in scope):
                        continue
            # The checker decides containment with an empty left side. Omitted
            # samples there count like an explicit empty list only on a pass.
            if (verdict == "pass" and constraint.get("type") == "subset" and constraint.get("status") == "proposed"
                    and missing <= named_fact_types(constraint.get("subset_role_seq"))):
                continue
            # An object-wide value rule checks every observed value even if
            # some other fact types played by the object have no samples.
            if verdict == "pass" and constraint.get("type") == "value" and subjects.object_scope(constraint):
                continue
        if not touched or missing or verdict != "pass":
            raise ValueError(f"candidate samples do not establish an affected constraint at {ref}")


def step(
    model_path,
    *,
    decision=None,
    nominations_path=None,
    document_paths=(),
    minimum_score=0,
    max_decisions=100,
    max_items=DEFAULT_MAX_ITEMS,
    max_pairs=DEFAULT_MAX_PAIRS,
    group_id=None,
    rekey=None,
    preview_only=False,
):
    """Recover a pending decision, apply one supplied decision, or return the next group.

    GROUP_ID selects a group other than the first eligible one. With
    PREVIEW_ONLY a restructuring or rekey decision is previewed without writes.
    REKEY selects an entity independently of pairwise discovery.
    """
    from fcntl import LOCK_EX, flock

    original = Path(model_path).absolute()
    root = original.parent.resolve(strict=True)
    path = root / original.name
    # Serialize a stale-intent retirement with every resume before testing the model CAS.
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        flock(descriptor, LOCK_EX)
        return _step_locked(
            path, root, decision, minimum_score, max_decisions, max_items, max_pairs, nominations_path, document_paths,
            group_id, preview_only, rekey,
        )
    finally:
        os.close(descriptor)


def _check_transition(candidate, journal, change=None):
    """Check the post-decision identities before publishing or resuming a mutation."""
    if change is not None:
        journal = [*journal, {"action": "rekey", "rekey": change}]
    check_rekeyed_samples(candidate, journal)


def _built_preview(supplied, group, model, raw, report, service, path, root, journal):
    """Build the candidate from the reviewed instructions and bind the acceptance to its preview."""
    body = supplied.rekey if supplied.action == "rekey" else supplied.restructure
    if body is None or supplied.preview or supplied.moves or supplied.supersedes or supplied.supersession_reason is not None:
        if supplied.action == "rekey":
            raise ValueError("a rekey carries its rekey body and no preview, row move or supersession")
        raise ValueError("a restructuring carries its restructure body and no preview, row move or supersession")
    if supplied.action not in group.get("allowed_actions", ("restructure",)):
        raise ValueError("action conflicts with entity assessment or pinned ownership")
    from gnd.discover.output import candidate_text

    index = ModelIndex.for_model(model)
    taken = {*index.object_types_by_id(), *(row.get("id") for row in index.iter_fact_types_shared()),
             *(rule.get("id") for _ref, rule, _host in index.iter_constraints_shared()),
             *(getattr(operation, "id", None) if not isinstance(operation, dict) else operation.get("id")
               for operation in getattr(model, "operations", None) or ())}
    taken.discard(None)
    passages = {row["id"]: [entry["span"] for entry in row["evidence"] if entry["bearing"] == "supports"]
                for row in report.get("missing_entities", ())}
    text = raw.decode("utf-8")
    document = _parse_model_text(text, "model")
    if isinstance(body, UndoRekey):
        from .service import read_evolution_preview

        recorded = group["evidence"].get("undo_proposal_id")
        if recorded != body.undo_proposal_id:
            raise ValueError("undo requires the most recent recorded rekey of the entity")
        relative = f".gnd-consolidation/{sha256_hex(path.name.encode())}/{recorded}/preview.json"
        prior = read_evolution_preview(root / relative, anchor=root, relative=relative)
        proposal, summary = undo(document, text, group, body, prior, model=model, actor=supplied.actor, serialize=candidate_text)
    elif supplied.action == "rekey":
        proposal, summary = build_rekey(document, text, group, body, model=model, actor=supplied.actor, taken=taken,
                                        serialize=candidate_text)
    else:
        redacted = RedactionPolicy.from_model(model).effective_roles if body.row_mapping else frozenset()
        proposal, summary = build_restructure(document, text, group, body, index=index, actor=supplied.actor, taken=taken,
                                              passages=passages, serialize=candidate_text, redacted=redacted)
    preview = service.preview(proposal)
    if preview.breaking and body.accepted_blast_radius_sha256 is not None:
        # The service takes an acceptance only for what its operation kinds call breaking; the driver asks for one always.
        preview = service.preview(proposal, accepted_blast_radius_sha256=body.accepted_blast_radius_sha256)
    candidate = load_model_bytes_composed(preview.candidate_model.text.encode(), source=path, root=root)
    if model._included != candidate._included:
        raise ValueError("mutation changed pinned includes")
    _check_transition(candidate, journal, summary if supplied.action == "rekey" else None)
    if isinstance(body, Rekey):
        check_dependents(model, candidate)
        _check_samples(candidate, set(summary["affected_facts"]), rekey_from=group["evidence"]["name_type"])
    elif isinstance(body, Restructure) and body.row_mapping:
        check_dependents(model, candidate)
        added = set(summary["added"])
        _check_samples(candidate, added.union(summary["rewired"]), row_additions=added)
    # Both edits change stored identities, whatever the operation kinds say.
    summary.update(breaking=True, blast_radius_sha256=preview.blast_radius.report_sha256,
                   candidate_model_sha256=preview.candidate_model.sha256)
    return preview, summary, body.accepted_blast_radius_sha256


def _selection_work(model, limit, *, nominations=(), missing_entities=(), document_paths=()):
    """Validate any supplied citations and bound a direct selection without comparing pairs."""
    _, admission = resolve_assessments(model, nominations, document_paths, DEFAULT_MAX_ITEMS)
    resolve_missing_entities(model, missing_entities, document_paths)
    count = admission + ModelIndex.declaration_count(model)
    if count <= limit:
        for fact in ModelIndex.for_model(model).iter_fact_types_shared():
            count += len(ordered_declared_roles(fact)) + len(fact.get("sample_population") or ())
            if count > limit:
                break
    return {"complete": count <= limit, "reason": "items-limit" if count > limit else None,
            "groups": [], "work": {"items": min(count, limit), "pairs": 0}}


def _step_locked(path, root, decision, minimum_score, max_decisions, max_items, max_pairs, nominations_path, document_paths,
                 group_id=None, preview_only=False, rekey=None):
    if min(max_decisions, max_items, max_pairs, minimum_score) < 0 or minimum_score > 100:
        raise ValueError("invalid consolidation limits")
    folder = ".gnd-consolidation/" + sha256_hex(path.name.encode())
    journal = folder + "/decisions.json"
    service = EvolutionService(
        model_path=path, evidence_root=root / folder, allowed_project_root=root
    )
    cap = 64 * 1024 * 1024
    try:
        raw, stamp = read_regular_bounded(root, journal, max_bytes=cap)
    except (FileNotFoundError, ArtifactError) as error:
        if not _missing_artifact(error):
            raise
        stamp = None
        state = {"version": 1, "completed": [], "pending": None}
    else:
        state = input_policy.loads(raw, max_bytes=cap)

    def save():
        nonlocal stamp
        payload = canonical_json_bytes(state)
        if len(payload) > cap:
            raise ValueError("decision journal size limit")
        stamp = publish_leaf_atomic(root, journal, payload, expected=stamp)

    pending = state["pending"]
    recovering = pending is not None
    supplied = Decision.model_validate(decision) if decision is not None else None
    decision_id = (
        sha256_hex(canonical_json_bytes(_payload(supplied))) if supplied else None
    )
    if preview_only and (supplied is None or supplied.action not in ("restructure", "rekey")):
        raise ValueError("--preview-only reads a restructuring decision or a rekey decision")
    if supplied and supplied.action == "rekey":
        if supplied.rekey is None or rekey not in (None, supplied.rekey.entity):
            raise ValueError("a rekey needs a body for the selected entity")
        rekey = supplied.rekey.entity
    elif supplied and (rekey is not None or supplied.rekey is not None):
        raise ValueError("only a rekey decision may select an entity for rekeying")
    if pending and rekey is not None and (pending["decision"].get("rekey") or {}).get("entity") != rekey:
        raise ValueError("recover the pending decision before selecting another entity")
    if pending and (preview_only or (supplied and pending["id"] != decision_id)):
        raise ValueError("recover the pending decision before submitting another")
    if pending and group_id is not None and pending["decision"].get("group_id") != group_id:
        raise ValueError("the pending decision is for another group: recover it before selecting this one")
    if not pending:
        if supplied and any(row["id"] == decision_id for row in state["completed"]):
            return {"reason": "already-completed", "decision_id": decision_id}
        if len(state["completed"]) >= max_decisions:
            return {"reason": "decision-limit", "completed": len(state["completed"])}
        raw, observed = read_regular_bounded(root, path.name, max_bytes=input_policy.MAX_BYTES)
        decision_log.require_complete(path, observed.sha256)
        model = load_model_bytes_composed(raw, source=path, root=root)
        spent = {
            counter: sum(entry["work"][counter] for entry in state["completed"])
            for counter in ("items", "pairs")
        }
        limits = {"items": max_items, "pairs": max_pairs}
        available = {
            "items": max(0, max_items - spent["items"]),
            "pairs": max(0, max_pairs - spent["pairs"]),
        }
        options = {}
        if document_paths and nominations_path is None:
            raise ValueError("--document requires a submitted nominations file")
        if nominations_path is not None:
            options["nominations"], options["missing_entities"] = read_nomination_file(nominations_path, observed.sha256)
            options["document_paths"] = document_paths
        if rekey is not None:
            report = _selection_work(model, available["items"], **options)
        else:
            report = discover_candidates(model, max_items=available["items"], max_pairs=available["pairs"], **options)
        if not report["complete"]:
            return {
                "reason": report["reason"],
                "work": report["work"],
                "budget": {"limit": limits, "completed": spent, "available_at_start": available},
            }
        verified = journal_entries(path) if rekey is not None or supplied else []
        groups = ([group_for(model, rekey, previous=active_rekeys(verified).get(rekey))]
                  if rekey is not None else report["groups"])
        superseded = {ref for d in state["completed"] for ref in d.get("supersedes", ())}
        leaves = [d for d in state["completed"] if d["action"] == "leave" and d["id"] not in superseded]
        declined = {(d["group_id"], d["evidence_sha256"]) for d in leaves}
        group = next(
            (
                g
                for g in groups
                if g["score"] >= minimum_score
                and (g["group_id"], g["evidence_sha256"]) not in declined
                and group_id in (None, g["group_id"])
            ),
            None,
        )
        if group is None:
            if group_id is not None:
                raise ValueError("no eligible group has the selected id")
            return {"reason": "no-eligible-group", "work": report["work"]}
        successors = state.get("leave_successors", {})
        contrary = _contrary_evidence(group, report["groups"], leaves, successors)
        if not supplied:
            return {
                **({"contrary_evidence": contrary} if contrary else {}),
                "reason": "needs-decision",
                "model_sha256": observed.sha256,
                "group": group,
                "work": report["work"],
            }
        if (supplied.model_sha256, supplied.group_id, supplied.evidence_sha256) != (
            observed.sha256,
            group["group_id"],
            group["evidence_sha256"],
        ):
            raise ValueError("decision differs from the current model or selected group")
        redirected = {}
        preview = supplied.preview
        built = None
        if supplied.action != "restructure" and supplied.restructure is not None:
            raise ValueError("only a restructuring carries a restructure body")
        intent = supplied.rekey or supplied.restructure or (preview and preview.proposal)
        if intent and any(row.get("proposal_id") == intent.proposal_id for row in state["completed"]):
            raise ValueError("use a fresh proposal id for each consolidation change")
        if supplied.action == "leave":
            if preview or supplied.moves or supplied.supersedes or supplied.supersession_reason is not None:
                raise ValueError("a leave cannot carry a mutation")
        elif supplied.action in ("restructure", "rekey"):
            built, summary, acceptance = _built_preview(supplied, group, model, raw, report, service, path, root, verified)
            if preview_only:
                return {"reason": "preview", "model_sha256": observed.sha256, "group_id": group["group_id"],
                        supplied.action: summary}
            if acceptance != built.blast_radius.report_sha256:
                raise ValueError("mutation needs acceptance of the reviewed blast radius")
        else:
            if not preview or preview.before_model.sha256 != observed.sha256:
                raise ValueError("mutation requires the reviewed preview for this model")
            if (
                preview.breaking
                and preview.accepted_blast_radius_sha256 != preview.blast_radius.report_sha256
            ):
                raise ValueError("mutation needs acceptance of the reviewed blast radius")
            if preview.proposal.audit.actor_id != supplied.actor:
                raise ValueError("decision and proposal actors differ")
            candidate = load_model_bytes_composed(
                preview.candidate_model.text.encode(), source=path, root=root
            )
            _check_assessed_mutation(supplied, group, contrary, model, candidate)
            _check_mutation(supplied, group, model, candidate)
            _check_transition(candidate, verified)
            if supplied.action == "merge" and group["kind"] == "object" and leaves:
                chosen = set(group["members"])
                survivors = chosen & ModelIndex.for_model(candidate).object_types_by_id().keys()
                removed = chosen - survivors
                for leave in leaves:
                    claim = leave.get("assessment")
                    if not claim or leave["id"] in supplied.supersedes:
                        continue
                    endpoints = successors.get(leave["id"], [[m] for m in claim["members"]])
                    if any(removed.intersection(options) for options in endpoints):
                        redirected[leave["id"]] = [
                            sorted((set(options) - removed) | survivors) if removed.intersection(options)
                            else options for options in endpoints
                        ]
        after_ids = set()
        if supplied.action != "leave":
            mutated = load_model_bytes_composed((built or preview).candidate_model.text.encode(), source=path, root=root)
            after_index = ModelIndex.for_model(mutated)
            after_ids = ({fact["id"] for fact in after_index.iter_fact_types_shared()} if group["kind"] == "fact"
                         else set(after_index.object_types_by_id()))
        pending = {
            "id": decision_id,
            "decision": _payload(supplied),
            # What a later reader needs to say which declarations this decision consolidated, and into what.
            **({"group": {"kind": group["kind"], "signal": group["signal"], "members": group["members"],
                          "into": summary["introduced"][:1] if supplied.action == "restructure"
                          else sorted(after_ids.intersection(group["members"]))}}
               if supplied.action != "leave" else {}),
            **({"superseded_evidence": [r for r in contrary if r["id"] in supplied.supersedes]}
               if supplied.supersedes else {}),
            **({"redirected": redirected} if redirected else {}),
            **({"assessment": group["assessment"]} if "assessment" in group else {}),
            **({"preview": built.model_dump(mode="json"), supplied.action: summary} if built is not None else {}),
            "work": report["work"],
        }
        state["pending"] = pending
        save()
    accepted = Decision.model_validate(pending["decision"])
    if pending["id"] != sha256_hex(canonical_json_bytes(_payload(accepted))):
        raise ValueError("pending decision identity differs from its contents")
    # A restructuring or rekey preview is built by the driver and journalled with the pending decision.
    reviewed = accepted.preview or (EvolutionPreview.model_validate(pending["preview"]) if "preview" in pending else None)
    if accepted.restructure and accepted.restructure.row_mapping:
        summary = pending.get("restructure")
        if (not reviewed or not isinstance(summary, dict)
                or summary.get("row_mapping") != [m.model_dump(mode="json") for m in accepted.restructure.row_mapping]
                or reviewed.blast_radius.report_sha256 != accepted.restructure.accepted_blast_radius_sha256):
            raise ValueError("restore the pending restructuring and its accepted preview")
        _check_movement(summary, reviewed.proposal.operations)
    if reviewed:
        _, live = read_regular_bounded(root, path.name, max_bytes=input_policy.MAX_BYTES)
        decision_log.require_complete(path, live.sha256)
        if live.sha256 not in (accepted.model_sha256, reviewed.candidate_model.sha256):
            relative = folder + "/" + reviewed.proposal.proposal_id + "/proposal.json"
            try:
                read_regular_bounded(root, relative, max_bytes=cap)
            except (FileNotFoundError, ArtifactError) as error:
                if not _missing_artifact(error):
                    raise
                state.setdefault("superseded", []).append(
                    {"id": pending["id"], "model_sha256": live.sha256}
                )
                state["pending"] = None
                save()
                return {"reason": "superseded-before-publication", "decision_id": pending["id"]}
            raise ValueError(
                "model changed after evolution evidence was staged; reconcile the recorded proposal"
            )
        if recovering:
            candidate = load_model_bytes_composed(reviewed.candidate_model.text.encode(), source=path, root=root)
            _check_transition(candidate, journal_entries(path), pending.get("rekey"))
        record = service.finalize(service.apply(reviewed))
        result = {
            "after": record.new_model_sha256,
            "proposal_id": reviewed.proposal.proposal_id,
            "proposal_sha256": record.proposal_sha256,
            "conformance_exit": record.conformance_exit_code,
        }
    else:
        result = {"after": accepted.model_sha256}
    completed = {
        **_payload(accepted, exclude={"preview", "moves", "restructure", "rekey"}),
        **({"assessment": pending["assessment"]} if "assessment" in pending else {}),
        **({accepted.action: pending[accepted.action]} if "preview" in pending else {}),
        **({"group": pending["group"]} if "group" in pending else {}),
        **({"superseded_evidence": pending["superseded_evidence"]} if "superseded_evidence" in pending else {}),
        **result,
        "id": pending["id"],
        "work": pending["work"],
    }
    if pending.get("redirected"):
        state.setdefault("leave_successors", {}).update(pending["redirected"])
    state["completed"].append(completed)
    state["pending"] = None
    save()
    return {"reason": "completed", "decision": completed}


_HEX = frozenset("0123456789abcdef")
#: The actions of a decision that change the model.
MUTATIONS = ("merge", "demote-to-row", "link-subtype", "restructure", "rekey")


def _digest(value):
    return isinstance(value, str) and len(value) == 64 and set(value) <= _HEX


def _check_movement(summary, operations):
    """The stored source and output row numbers must belong to the accepted proposal."""
    first = operations[0].operation_id if operations else ""
    mapped = isinstance(summary, dict) and ("row_mapping" in summary or "projected_rows" in summary)
    if not mapped and not first.startswith("introduce-"):
        return
    if (not mapped or not summary.get("row_mapping") or not summary.get("projected_rows")
            or first != movement_id(summary)):
        raise ValueError("restore the row mapping matching the recorded restructuring")


def _check_rekey_record(summary, record):
    """The journal must identify the entity and direction of the recorded change."""
    changes = [op for op in record.operations if isinstance(op.locator, ElementLocator)
               and op.locator.collection == "object_types" and op.kind == "modify"]
    if isinstance(summary, dict) and len(changes) == 1:
        change, = changes
        external = change.before if "undo_proposal_id" in summary else change.after
        if change.locator.element_id == summary.get("entity") and external.get("reference") == {"mode": "external"}:
            if "undo_proposal_id" in summary:
                return
            keys = [op.after.get("role_refs") for op in record.operations if isinstance(op.locator, ConstraintLocator)
                    and op.locator.host == "model" and op.kind == "add" and op.after.get("preferred")]
            if len(keys) == 1 and keys[0] and canonical_sha256(keys[0]) == canonical_sha256(summary.get("identifier")):
                return
    raise ValueError("restore the rekey entry matching the recorded reference change")


def journal_entries(model_path):
    """The completed mutations in the consolidation journal of the model at MODEL_PATH that their records prove, oldest first.

    Read-only. An entry counts when it is a completed decision other than a
    leave, it names the proposal that made the change, and the evolution
    record of that proposal, kept beside the journal, reads and gives the same
    proposal digest and the same model digests before and after. An entry
    that fails any of this accounts for nothing. An unverified rekey or
    undo makes the active identifiers unknown, so refuse the journal
    instead of silently disabling their checks.
    """
    from .service import read_evolution_record

    original = Path(model_path).absolute()
    root = original.parent.resolve(strict=True)
    folder = ".gnd-consolidation/" + sha256_hex(original.name.encode())
    try:
        raw, _ = read_regular_bounded(root, folder + "/decisions.json", max_bytes=64 * 1024 * 1024)
    except (FileNotFoundError, ArtifactError) as error:
        if not _missing_artifact(error):
            raise
        if has_publication_evidence(root, folder + "/decisions.json"):
            raise ValueError("restore the missing consolidation journal before continuing") from error
        return []
    state = input_policy.loads(raw, max_bytes=64 * 1024 * 1024)
    completed = state.get("completed") if isinstance(state, dict) else None
    if not isinstance(completed, list) or not all(isinstance(entry, dict) for entry in completed):
        raise ValueError("the consolidation journal does not read as one")
    proven = []
    for entry in completed:
        name = entry.get("proposal_id")
        rekey = entry.get("action") == "rekey"
        if not rekey and "rekey" in entry:
            raise ValueError("restore the invalid rekey entry in the consolidation journal")
        if (entry.get("action") not in MUTATIONS
                or not all(_digest(entry.get(key)) for key in ("id", "model_sha256", "after", "proposal_sha256"))
                or not isinstance(entry.get("group_id"), str)
                or not isinstance(name, str) or not name or name in (".", "..") or "/" in name or "\\" in name):
            if rekey:
                raise ValueError("restore the invalid rekey entry in the consolidation journal")
            continue
        try:
            record = read_evolution_record(root / folder / name / "record.json", anchor=root,
                                           relative=f"{folder}/{name}/record.json")
        except (EvolutionError, ArtifactError, ValueError, OSError) as error:
            if rekey:
                raise ValueError("restore the missing or unreadable rekey evolution record") from error
            continue
        if (record.proposal_id, record.proposal_sha256, record.old_model_sha256, record.new_model_sha256) == (
                name, entry["proposal_sha256"], entry["model_sha256"], entry["after"]):
            if rekey:
                _check_rekey_record(entry.get("rekey"), record)
            if entry.get("action") == "restructure":
                _check_movement(entry.get("restructure"), record.operations)
            proven.append(entry)
        elif rekey:
            raise ValueError("restore the rekey evolution record matching the consolidation journal")
    active_rekeys(proven)  # An undo needs the original decision in the same verified history.
    return proven


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, epilog="Work limits are cumulative across completed decisions. Partial discovery exits 19.")
    parser.add_argument("model", type=Path)
    parser.add_argument("other_models", type=Path, nargs="*")
    parser.add_argument("--review-dir", type=Path, help="shared decision directory for multiple sources")
    parser.add_argument("--mappings", type=Path, help="source-bound proposed fact and role mappings")
    parser.add_argument("--group-id", help="select a group by id; for several sources, a qualified group")
    parser.add_argument("--rekey", metavar="ENTITY", help="select a name-keyed entity for review")
    parser.add_argument("--preview-only", action="store_true",
                        help="build and print the preview of a restructuring or rekey decision; write nothing")
    parser.add_argument("--document", action="append", default=[], help="source document for cited passages (repeatable)")
    parser.add_argument("--nominations", type=Path, help="model-bound entity assessments")
    parser.add_argument("--decision", type=Path, help="one reviewed JSON decision")
    parser.add_argument("--minimum-score", type=int, default=0)
    parser.add_argument("--max-decisions", type=int, default=100)
    parser.add_argument("--max-items", type=int, default=DEFAULT_MAX_ITEMS, help=ITEMS_HELP)
    parser.add_argument("--max-pairs", type=int, default=DEFAULT_MAX_PAIRS, help=PAIRS_HELP)
    parser.add_argument("--destination", type=Path, help="fresh consolidated output directory")
    parser.add_argument("--publication-choices", type=Path, help="reviewed source identities, results and rule scopes")
    publish_action = parser.add_mutually_exclusive_group()
    publish_action.add_argument("--preview", action="store_true")
    publish_action.add_argument("--approve", type=Path, help="record one named publication approval")
    publish_action.add_argument("--publish", action="store_true")
    publish_action.add_argument("--recover", action="store_true")
    args = parser.parse_args(argv)
    try:
        decision = None
        if args.decision:
            decision_path = args.decision.absolute()
            data, _ = read_regular_bounded(
                decision_path.parent, decision_path.name, max_bytes=input_policy.MAX_BYTES
            )
            decision = input_policy.loads(data)
        options = {"decision": decision, "nominations_path": args.nominations, "document_paths": args.document,
                       "minimum_score": args.minimum_score, "max_decisions": args.max_decisions,
                       "max_items": args.max_items, "max_pairs": args.max_pairs}
        publication = bool(args.destination or args.publication_choices or args.preview or args.approve or args.publish or args.recover)
        if publication and not args.review_dir:
            raise ValueError("publication requires --review-dir")
        multiple = bool(args.other_models or args.review_dir)
        if multiple and args.rekey is not None:
            raise ValueError("--rekey requires one model")
        if multiple and args.preview_only:
            raise ValueError("--preview-only reads a restructuring decision on one model or a rekey decision")
        if multiple:
            from gnd.evolve.consolidation_inputs import envelope_at
            from gnd.evolve.cross_review import step_bundle

            envelope = None if args.other_models else envelope_at(args.model)
            if publication:
                from gnd.evolve.publication import publication_step

                if args.decision or args.group_id or not (args.preview or args.approve or args.publish or args.recover):
                    raise ValueError("choose one destination publication action")
                result = publication_step([args.model, *args.other_models], envelope, args)
            else:
                result = step_bundle([args.model, *args.other_models], envelope, args.review_dir,
                                     group_id=args.group_id, mappings_path=args.mappings, **options)
        else:
            if args.mappings:
                raise ValueError("--mappings requires a multiple-source review directory")
            result = step(args.model, group_id=args.group_id, rekey=args.rekey, preview_only=args.preview_only, **options)
    except (
        OSError,
        ValueError,
        ArtifactError,
        EvolutionError,
        PopulationLoadError,
        ModelValidationError,
        ModelLoadError,
        ReferenceInputError,
    ) as error:
        print(f"consolidation refused: {error}", file=sys.stderr)
        return 3
    print(canonical_json_bytes(result, exact_numbers=multiple).decode())
    if result["reason"] in LIMIT_REASONS:
        spent = result["budget"]["completed"]
        print(partial_warning(result["reason"], result["work"]),
              f"Completed decisions used {spent['items']} items and {spent['pairs']} pairs.",
              file=sys.stderr)
        return EXIT_CONSOLIDATION_PARTIAL
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
