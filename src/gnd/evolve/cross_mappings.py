"""Review the source-side effects of a proposed mapping of named fact roles."""

from collections import defaultdict
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from gnd import input_policy
from gnd.evolve.consolidation_inputs import digest
from gnd.evolve.nominations import read_input
from gnd.model_queries import ordered_declared_roles
from gnd.universe import instances_of
from gnd.values import identity_key


class _Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


Name = Annotated[str, Field(min_length=1)]


class RoleChoice(_Record):
    disposition: Literal["role", "qualifier", "drop"]
    target: Name | None = None
    rationale: Name | None = None


class Restriction(_Record):
    role: Name
    subtype: Name


class FactChoice(_Record):
    fact: Name
    roles: dict[Name, RoleChoice]
    restriction: Restriction | None = None


class FactMapping(_Record):
    target: Name
    rationale: Name
    sources: list[FactChoice] = Field(min_length=2)
    players: dict[Name, Name]


def read_mappings(path, bundle):
    raw, _ = read_input(path, input_policy.MAX_BYTES)
    data = input_policy.loads(raw)
    if (not isinstance(data, dict) or set(data) != {"version", "subject", "mappings"}
            or type(data["version"]) is not int or data["version"] != 2
            or data["subject"] != bundle.identity or not isinstance(data["mappings"], list)):
        raise ValueError("mapping requires version 2 and the exact source set")
    return [FactMapping.model_validate(row) for row in data["mappings"]]


def _selected_rows(source, fact, choice, samples, index):
    condition = choice.restriction
    if condition is None:
        return list(range(len(samples))), [], []
    player = index.role_object_type(fact["id"], condition.role)
    subtype = next((local for local, alias in source.aliases.items() if alias == condition.subtype), None)
    if (not player or not subtype or index.kind(subtype) != "entity"
            or player not in {subtype, *index.supertype_closure(subtype)}):
        return [], list(range(len(samples))), [{"reason": "unavailable-subtype-predicate"}]
    members = instances_of(subtype, source.model, source.population)
    selected, residual = [], []
    for i, row in enumerate(samples):
        (selected if row.get(condition.role) in members else residual).append(i)
    return selected, residual, []


def preview_mapping(bundle, mapping, charge):
    coords = {r["alias"]: r for r in bundle.table["declarations"]}
    roots = {s.sha256: s for s in bundle.sources}
    members = [entry.fact for entry in mapping.sources]
    if len(set(members)) != len(members):
        raise ValueError("repeated source fact in mapping")
    review, missing, targets, used_players = [], [], {}, {}
    projected_keys = defaultdict(list)
    occurrences = defaultdict(list)
    for row in bundle.table["occurrences"]:
        occurrences[row["origin"], row["fact"], row["row"]].append(row)
    for entry in sorted(mapping.sources, key=lambda e: e.fact):
        coord = coords.get(entry.fact)
        if not coord or coord["kind"] != "fact" or coord["origin"] not in roots:
            raise ValueError("mapping must name root-owned facts")
        source = roots[coord["origin"]]
        index = source.index
        fact = bundle.declarations[entry.fact]
        samples = source.samples(fact)
        roles = {r["role_name"]: r["object_type"] for r in ordered_declared_roles(fact)}
        charge("items", 1 + len(samples) + len(roles))
        if not entry.roles.keys() <= roles.keys():
            raise ValueError("mapping names an unknown source role")
        if entry.restriction:
            if entry.restriction.role not in roles:
                raise ValueError("restriction names an unknown source role")
            charge("items", sum(1 + len(rows) for rows in source.population.facts.values())
                   + sum(len(values) for values in source.population.instances.values()))
        selected, residual, problems = _selected_rows(source, fact, entry, samples, index)
        taken = set()
        assignments = []
        for name, player in roles.items():
            choice = entry.roles.get(name)
            if choice is None:
                problems.append({"reason": "unmapped-role", "role": name})
                continue
            if choice.disposition == "drop":
                if choice.target is not None or not (choice.rationale or "").strip():
                    raise ValueError("a proposed role drop requires a reason and no target")
            else:
                if not choice.target or choice.target in taken:
                    raise ValueError("each source occurrence needs distinct named target roles")
                taken.add(choice.target)
                previous = targets.setdefault(choice.target, choice.disposition)
                if previous != choice.disposition:
                    raise ValueError("target used both as general role and qualifier")
                used_players.setdefault(choice.target, set()).add(source.aliases[player])
                target_player = mapping.players.get(choice.target)
                compatible = {source.aliases[p] for p in {player, *index.supertype_closure(player)}}
                if target_player not in compatible:
                    problems.append({"reason": "player-approval", "role": name})
                if index.kind(player) == "entity":
                    for row in selected:
                        charge("items")
                        value = samples[row][name]
                        projected_keys[choice.target, identity_key(value)].append({
                            "root": coord["origin"], "fact": entry.fact, "row": row, "role": name,
                            "player": source.aliases[player], "value": value,
                            "occurrences": occurrences[coord["origin"], fact["id"], row]})
            assignments.append({"source_role": name, "player": source.aliases[player], **choice.model_dump(exclude_none=True)})
        missing.extend({"fact": entry.fact, **problem} for problem in problems)
        review.append({"fact": entry.fact, "origin": coord["origin"], "role_mappings": assignments,
                       "source_schema_sha256": digest(fact), "source_rows_sha256": digest(samples),
                       "selected_rows": selected, "residual_rows": residual,
                       "restriction": entry.restriction.model_dump() if entry.restriction else None,
                       "scope_status": "unresolved" if any(p["reason"] == "unavailable-subtype-predicate" for p in problems) else "checked"})
    if mapping.players.keys() - targets.keys():
        raise ValueError("mapping proposes a player for an unused target")
    retained = sorted(k for k, c in coords.items() if c["kind"] == "fact" and k not in members)
    carried = [{"fact": key, "origin": coords[key]["origin"],
                "named_roles": [r["role_name"] for r in ordered_declared_roles(bundle.declarations[key])],
                "rows": len(bundle.declarations[key].get("sample_population", [])),
                "declaration_sha256": digest(bundle.declarations[key])} for key in retained]
    collisions = [{"target_role": target, "value": rows[0]["value"], "witnesses": rows}
                  for (target, _), rows in projected_keys.items() if len({r["root"] for r in rows}) > 1]
    evidence = {"projected_key_collisions": sorted(collisions, key=digest), "target": mapping.target, "sources": review, "carried_facts": retained, "carried": carried,
                "players": mapping.players, "unresolved": missing,
                "source_players": {k: sorted(v) for k, v in sorted(used_players.items())}}
    return {"kind": "fact", "signal": "proposed-mapping", "score": 95, "members": sorted(members),
            "group_id": digest(["fact-mapping", mapping.target, sorted(members)]),
            "evidence": evidence, "evidence_sha256": digest(evidence), "rationale": mapping.rationale}
