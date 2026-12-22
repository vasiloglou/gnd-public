"""Verify consolidation decisions and the identifiers they establish without building edits."""

from __future__ import annotations

from gnd.model_index import ModelIndex
from gnd.refscheme import reference_identity
from gnd.values import identity_key

from .models import ConstraintLocator, ElementLocator, canonical_sha256

_HEX = frozenset("0123456789abcdef")
#: The actions of a decision that change the model.
MUTATIONS = ("merge", "demote-to-row", "link-subtype", "restructure", "rekey")


def _digest(value):
    return isinstance(value, str) and len(value) == 64 and set(value) <= _HEX


def movement_id(summary):
    """Bind reviewed assignments and output row indices even when the candidate bytes are identical."""
    movement = {"row_mapping": summary["row_mapping"], "projected_rows": summary["projected_rows"]}
    return f"introduce-{canonical_sha256(movement)}"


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


def verified_entries(state, read_record):
    """Match completed journal entries to their immutable records in decision order."""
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
            record = read_record(name)
        except (ValueError, OSError) as error:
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


def _check_scope(model, index, entity):
    # An inherited composite is not resolvable by the reference reader. Keep
    # the same boundary when later growth introduces a subtype link.
    if model.reference_populations or index.descendants(entity) != {entity} or index.supertype_closure(entity):
        raise ValueError(f"reference populations and subtype identities need separate review for {entity}")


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
