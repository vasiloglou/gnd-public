"""Scope checked type and role correspondences for constraint publication."""

from copy import deepcopy

from gnd.address import positional_constraint_ref
from gnd.evolve.consolidation_inputs import digest
from gnd.model import _derivation_atoms
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles
from gnd.universe import constraint_role_refs, universe_types


def translate_carried_derivation(rule, resolve_fact):
    """Rewrite authored atom coordinates without expanding shared clauses or rewriting terms."""
    translated = deepcopy(rule)
    # The root owns an optional aggregate domain even for a union of clauses.
    for clause in (translated, *translated.get("clauses", ())):
        for _, atom, _ in _derivation_atoms(clause):
            atom["fact_type"] = resolve_fact(atom["fact_type"])
    return translated


def translate_rule(rule, source, names, *, references_used=None):
    """Translate model coordinates only, preserving literals and provenance."""
    references = {"fact_type", "object_type", "supertype", "subtype"}
    lists = {"subtypes", "fact_types"}
    opaque = {
        "provenance",
        "literal",
        "values",
        "value",
        "expression",
        "description",
        "interval",
        "bound",
        "bind",
        "allowed",
    }

    def mapped(local):
        alias = source.aliases[local]
        if references_used is not None:
            references_used.add(alias)
        return names[alias]

    def translate(value):
        if isinstance(value, list):
            return [translate(item) for item in value]
        if not isinstance(value, dict):
            return value
        projected = {}
        for field, item in value.items():
            if field in references and isinstance(item, str):
                projected[field] = mapped(item)
            elif field in lists and isinstance(item, list):
                projected[field] = [mapped(name) for name in item]
            elif field in opaque:
                projected[field] = deepcopy(item)
            else:
                projected[field] = translate(item)
        return projected

    result = translate(rule)
    return result


def _population_players(rule, host, index):
    family = rule["type"]
    players = set()
    if family == "mandatory":
        players.add(index.role_object_type(host, rule["role"]))
    elif family == "mandatory-disjunctive" or (
        family == "exclusive-or" and all(len(seq) == 1 for seq in rule["role_seqs"])
    ):
        players.update(
            index.role_object_type(ref["fact_type"], ref["role"])
            for ref in constraint_role_refs(rule)
        )
    elif family == "subtype-partition":
        players.update(rule["subtypes"])
        if rule.get("exhaustive"):
            players.add(rule["supertype"])
    elif (family == "value" and not rule.get("role_ref")) or (
        family == "cardinality" and rule.get("scope") == "object"
    ):
        players.add(rule["object_type"])
    return players


def _seed_scope_trials(builder, model, projections):
    """Compare each source's original type domain with its destination image.

    Each root already imports the seed. A foreign source alone is therefore
    no evidence of a scope change: some source type outside the original
    universe must now be able to supply a value inside the published one.
    """
    if not model._included:
        return {}
    index = ModelIndex.for_model(model)
    rules = []
    origin_by_address = {o.composed_address: o.origin for o in model._provenance}
    pins = {f"includes[{p.id}]": p.sha256 for p in model._included}
    for position, rule in enumerate(model.constraints):
        owner = origin_by_address.get(f"$.constraints[{position}]")
        if owner in pins:
            rules.append((pins[owner], positional_constraint_ref(None, position), rule, None))
    for pin in model._included:
        seed = builder.bundle.seed_sources[pin.sha256]
        for i, host in enumerate(seed.index.iter_fact_types_shared()):
            for j, rule in enumerate(host.get("constraints", [])):
                if seed.owns(f"$.fact_types[{i}].constraints[{j}]"):
                    ref = positional_constraint_ref(host["id"], j)
                    rules.append((pin.sha256, ref, rule, host["id"]))

    # Several rules may quantify over the same player.
    changed = {}
    trials = {}
    for pin, ref, rule, host in rules:
        players = _population_players(rule, host, index)
        for player in players:
            if player in changed:
                continue
            destination = universe_types(player, model)
            contributors = set()
            for source in builder.bundle.sources:
                original = universe_types(player, source.model)
                if any(
                    local not in original and target in destination
                    for local, target in projections[source.sha256]
                ):
                    contributors.add(source.sha256)
            changed[player] = contributors
        shared = sorted(p for p in players if changed[p])
        if shared:
            trials[ref] = {
                "source_seed": pin,
                "shared_players": shared,
                "contributing_roots": sorted(set().union(*(changed[p] for p in shared))),
            }
    return trials


def widened_population_scopes(builder, model):
    """Identify carried rules whose domain admits individuals from another source."""
    index = ModelIndex.for_model(model)
    owners = {}
    projections = {origin: set() for origin in builder.sources}
    for alias, coord in builder.coords.items():
        if coord["kind"] == "object" and coord["origin"] in builder.sources:
            target = builder.names[alias]
            owners.setdefault(target, set()).add(coord["origin"])
            projections[coord["origin"]].add((coord["local_id"], target))
    # Importing a shared vocabulary alone contributes no individuals. Count
    # the source facts and explicit rosters that can populate its players.
    for source in builder.bundle.sources:
        for fact in source.index.iter_fact_types_shared():
            alias = source.aliases[fact["id"]]
            if (
                builder.coords[alias]["origin"] != source.sha256
                and fact["id"] not in source.reference_owners
            ):
                continue
            for role in ordered_declared_roles(fact):
                player = builder.names[source.aliases[role["object_type"]]]
                owners.setdefault(player, set()).add(source.sha256)
        for local, values in source.population.instances.items():
            if values:
                owners.setdefault(builder.names[source.aliases[local]], set()).add(source.sha256)

    # A mapping can populate an existing scalar type without creating a subtype.
    # Attribute the destination role to every source allowed to populate it,
    # including mappings whose current projection is empty.
    for entry in builder.audit:
        for binding in entry.get("source_bindings", []):
            for role in binding["role_mappings"]:
                if role["disposition"] != "drop":
                    player = entry["target_players"][role["target"]]
                    owners.setdefault(player, set()).add(binding["origin"])
                    local = builder.coords[role["player"]]["local_id"]
                    projections[binding["origin"]].add((local, player))

    widened = _seed_scope_trials(builder, model, projections)
    for origin, rule, host, ref in builder.carried_rules:
        players = _population_players(rule, host, index)
        shared = sorted(
            player
            for player in players
            if any(owners.get(p, set()) - {origin} for p in universe_types(player, model))
        )
        if shared:
            widened[ref] = {"source_root": origin, "shared_players": shared}
    # A lift names specific source facts. A third source can still contribute
    # members to a shared mandatory player without signing that broader rule.
    for entry in builder.audit:
        if "lifted_fact" not in entry:
            continue
        host = entry["lifted_fact"]
        rule = builder.facts[host]["constraints"][0]
        if rule["type"] == "mandatory":
            player = index.role_object_type(host, rule["role"])
            origins = {builder.coords[r["fact"]]["origin"] for r in entry["source_constraints"]}
            if any(owners.get(p, set()) - origins for p in universe_types(player, model)):
                widened[positional_constraint_ref(host, 0)] = {"shared_players": [player]}
    return widened


def mandatory_lift_domains(builder, groups):
    """Find original role populations for precisely the mandatory rules being lifted."""
    domains = {}
    for group in groups:
        for choice in builder.choices["lift_constraints"]:
            if not isinstance(choice, dict) or choice.get("target") != group["evidence"]["target"]:
                continue
            refs = choice.get("sources")
            if not isinstance(refs, list):
                continue  # lifted_rules diagnoses malformed proposals.
            for ref in refs:
                if not isinstance(ref, dict) or ref.get("fact") not in group["members"]:
                    continue
                alias = ref["fact"]
                position = ref.get("constraint_index")
                rules = builder.bundle.declarations[alias].get("constraints", [])
                if type(position) is not int or not 0 <= position < len(rules):
                    continue
                rule = rules[position]
                if rule["type"] != "mandatory":
                    continue
                coord = builder.coords[alias]
                source = builder.sources[coord["origin"]]
                player = source.index.role_object_type(coord["local_id"], rule["role"])
                types = universe_types(player, source.model)
                if any(source.population.instances.get(t) for t in types):
                    raise ValueError(
                        "a source mandatory lift needs a projection of its fixed roster"
                    )
                roles = [
                    (fact["id"], role["role_name"])
                    for fact in source.index.iter_fact_types_shared()
                    for role in ordered_declared_roles(fact)
                    if role["object_type"] in types
                ]
                domains[alias, position] = roles
                builder.protected[source.sha256].update(f for f, _ in roles)
    return domains


def scoped_mandatory_rules(builder, domains):
    """Each original domain role must project into the original required role.

    The separately reviewed lift governs the union relation. Keeping a mandatory
    on each original fact would instead require participation in *every* source.
    """
    for (alias, position), roles in domains.items():
        coord = builder.coords[alias]
        source = builder.sources[coord["origin"]]
        original = builder.bundle.declarations[alias]["constraints"][position]
        target = {"fact_type": builder.names[alias], "role": original["role"]}
        for fact, role in roles:
            member = source.aliases[fact]
            host = builder.scoped_facts.get((source.sha256, member), builder.names[member])
            subject = {"fact_type": host, "role": role}
            rule = {k: deepcopy(v) for k, v in original.items() if k not in ("id", "type", "role")}
            rule.update(type="subset", subset_role_seq=[subject], superset_role_seq=[target])
            if coord["local_id"] not in source.population.covers:
                ref = positional_constraint_ref(None, len(builder.constraints))
                builder.uncovered_rule_sources[ref] = [alias]
            builder.constraints.append(rule)
            builder.rule_origins.append(
                {
                    "origin": source.sha256,
                    "source_rule_sha256": digest(original),
                    "published_rule_sha256": digest(rule),
                    "scope": target["fact_type"],
                }
            )


def lifted_rules(builder, group, general, player_types, result_role):
    for choice in builder.choices["lift_constraints"]:
        if choice.get("target") != group["evidence"]["target"]:
            continue
        if (
            set(choice) != {"target", "sources", "rationale"}
            or not isinstance(choice["sources"], list)
            or not isinstance(choice["rationale"], str)
            or not choice["rationale"].strip()
        ):
            raise ValueError("a rule lift needs source constraints and a reviewed scope rationale")
        if any(
            not isinstance(ref, dict)
            or set(ref) != {"fact", "constraint_index"}
            or not isinstance(ref["fact"], str)
            or type(ref["constraint_index"]) is not int
            for ref in choice["sources"]
        ):
            raise ValueError("invalid source constraint witness")
        references = {r["fact"]: r["constraint_index"] for r in choice["sources"]}
        entries = group["evidence"]["sources"]
        if len(references) != len(choice["sources"]) or set(references) != {
            e["fact"] for e in entries
        }:
            raise ValueError("a wider rule needs support from every mapped source")
        rules = []
        signatures = []
        projections = []
        for entry in entries:
            fact = builder.bundle.declarations[entry["fact"]]
            i = references[entry["fact"]]
            available = fact.get("constraints", [])
            if type(i) is not int or not 0 <= i < len(available):
                raise ValueError("unknown source constraint")
            rule = deepcopy(available[i])
            by_role = {
                r["source_role"]: r["target"]
                for r in entry["role_mappings"]
                if r["disposition"] == "role"
            }
            if rule["type"] == "ring":
                projected = [by_role.get(r["role_name"]) for r in ordered_declared_roles(fact)]
            elif rule["type"] in {"mandatory", "uniqueness"}:
                projected = sorted(by_role.values())
                if rule["type"] == "mandatory":
                    rule["role"] = by_role.get(rule["role"])
                else:
                    rule["roles"] = [by_role.get(r) for r in ModelIndex.constraint_roles(rule)]
                if (
                    not projected
                    or (rule["type"] == "mandatory" and rule["role"] is None)
                    or (
                        rule["type"] == "uniqueness"
                        and not all(
                            by_role.get(role) for role in ModelIndex.constraint_roles(available[i])
                        )
                    )
                ):
                    raise ValueError("rule lift would discard a protected source role")
            else:
                raise ValueError(
                    "unchecked affected alethic or unsupported lifted constraint family"
                )
            if None in projected or len(set(projected)) != len(projected):
                raise ValueError("lifted rule requires an unambiguous general-role projection")
            projections.append(projected)
            signatures.append({k: v for k, v in rule.items() if k not in ("id", "provenance")})
            rule.pop("id", None)
            rules.append(rule)
        if rules[0]["type"] == "ring" and rules[0].get("variant") != "reflexive":
            # Reflexivity uses the first role's domain. The other supported
            # ring properties are invariant under taking the converse.
            projections = [sorted(names) for names in projections]
        if any(s != signatures[0] for s in signatures) or any(
            p != projections[0] for p in projections
        ):
            raise ValueError("source rule directions, statuses or modalities differ")
        names = projections[0]
        lifted = builder.generated("scope-lift", general, signatures[0], names)
        spans = [span for entry in entries for span in builder._source_spans(entry["fact"])]
        builder._new_fact(lifted, [(n, player_types[n]) for n in names], spans)
        if builder.unattended and rules[0].get("status") != "proposed":
            raise ValueError("an unattended wider rule needs an explicitly proposed status")
        if builder.unattended:
            rule_spans = [s for rule in rules for s in rule.get("provenance", {}).get("spans", [])]
            rules[0].setdefault("provenance", {}).update(
                builder._provenance(rule_spans)["provenance"]
            )
        builder.facts[lifted]["constraints"] = [rules[0]]
        uncovered = [
            entry["fact"]
            for entry in entries
            if builder.coords[entry["fact"]]["local_id"]
            not in builder.sources[entry["origin"]].population.covers
        ]
        if uncovered:
            builder.uncovered_rule_sources[positional_constraint_ref(lifted, 0)] = uncovered
        else:
            builder.rows.setdefault(lifted, {})
        for index, row, row_spans in builder.rows.get(general, {}).values():
            builder._add(
                lifted, {n: row[n] for n in names}, row_spans, builder.row_origins[general, index]
            )
        builder.audit.append(
            {
                "lifted_fact": lifted,
                **({"uncovered_sources": uncovered} if uncovered else {}),
                "source_constraints": choice["sources"],
                "target": general,
                "projected_roles": names,
                "rationale": choice["rationale"],
            }
        )
