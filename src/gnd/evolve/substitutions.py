"""Bounded witnesses for existing fact readings under candidate kind replacements."""

from collections import Counter, defaultdict

from gnd.model_queries import ordered_declared_roles
from gnd.refscheme import role_player_signature

from .models import ElementLocator, EvolutionOperationKind


def _fact_lineage(base_facts, proposal, meter):
    added = set()
    origins = {i: i for i, _ in base_facts}
    for op in proposal.operations:
        meter.charge("substitutions")
        loc = op.locator
        if not isinstance(loc, ElementLocator) or loc.collection != "fact_types":
            continue
        if op.kind is EvolutionOperationKind.ADD:
            added.add(loc.element_id)
        elif op.kind in (EvolutionOperationKind.RENAME, EvolutionOperationKind.DELETE):
            original = origins.pop(loc.element_id, None)
            was_added = loc.element_id in added
            added.discard(loc.element_id)
            if op.kind is EvolutionOperationKind.RENAME:
                if was_added:
                    added.add(op.after["id"])
                elif original is not None:
                    origins[op.after["id"]] = original
    return added, {original: current for current, original in origins.items()}


def _signature(fact, meter):
    roles = ordered_declared_roles(fact)
    meter.charge("substitutions", 1 + len(roles))
    return role_player_signature({role["role_name"]: role["object_type"] for role in roles})


def _assignments(variables, choices, counts, remaining, meter):
    """Depth-first enumeration with one iterator and one assigned value per depth."""
    stack = [iter(choices[variables[0]])]
    selected = {}
    while stack:
        depth = len(stack) - 1
        source = variables[depth]
        if source in selected:
            remaining[selected.pop(source)] += counts[source]
        candidate = next(stack[-1], None)
        if candidate is None:
            stack.pop()
            continue
        meter.charge("substitutions")
        if remaining[candidate] < counts[source]:
            continue
        selected[source] = candidate
        remaining[candidate] -= counts[source]
        if depth + 1 == len(variables):
            yield selected
        else:
            stack.append(iter(choices[variables[depth + 1]]))


def fact_witnesses(base_facts, final_facts, proposal, origins, report, meter):
    if proposal is None:
        return
    added, survivors = _fact_lineage(base_facts, proposal, meter)
    if not added or not report["alternatives"]:
        return
    new_entities = {row["id"] for row in report["entities"] if row["added"]}
    choices = defaultdict(list)
    for row in report["alternatives"]:
        meter.charge("substitutions")
        choices[row["added"]].append(row["existing"])
    # Search in final ID space. Retired base entity IDs cannot fill an extant role.
    current_ids = {old: current for current, old in origins.items()}
    final = dict(final_facts)
    targets = defaultdict(lambda: defaultdict(list))
    for fact_id, fact in base_facts:
        signature = _signature(fact, meter)
        if all(p in current_ids for p in signature):
            target = tuple(sorted(current_ids[p] for p in signature))
            current_id = survivors.get(fact_id)
            current = final.get(current_id)
            if current is None:
                current_id = None
            agrees = (
                current is not None
                and current["reading"] == fact["reading"]
                and _signature(current, meter) == target
            )
            targets[len(signature)][target].append((fact_id, fact["reading"], current_id, agrees))
    for fact_id, fact in final_facts:
        if fact_id not in added:
            continue
        signature = _signature(fact, meter)
        counts = Counter(signature)
        variables = sorted(new_entities.intersection(counts))
        if not variables or any(v not in choices for v in variables):
            continue
        fixed = Counter({p: n for p, n in counts.items() if p not in new_entities})
        for target, members in targets[len(signature)].items():
            meter.charge("substitutions", 1 + len(target))
            remaining = Counter(target)
            if not fixed <= remaining:
                continue
            remaining.subtract(fixed)
            for mapping in _assignments(variables, choices, counts, remaining, meter):
                mapping_size = sum(len(k) + len(v) for k, v in mapping.items())
                for existing, reading, current_id, agrees in members:
                    chars = (
                        len(fact_id)
                        + len(existing)
                        + len(current_id or "")
                        + len(reading)
                        + mapping_size
                    )
                    meter.charge("substitutions", 1 + len(mapping) + (chars + 7) // 8)
                    report["fact_matches"].append(
                        {
                            "added": fact_id,
                            "existing": existing,
                            "reading": reading,
                            "candidate_fact": current_id,
                            "candidate_reading_and_players_match": agrees,
                            "substitutions": dict(mapping),
                        }
                    )
