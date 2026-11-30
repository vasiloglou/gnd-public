"""Scope checked type and role correspondences for constraint publication."""

from copy import deepcopy

from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles
from gnd.universe import constraint_role_refs, universe_types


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


def widened_population_scopes(builder, model):
    """Identify carried rules whose domain admits individuals from another source."""
    index = ModelIndex.for_model(model)
    owners = {}
    for alias, coord in builder.coords.items():
        if coord["kind"] == "object":
            origins = (
                builder.sources if coord["origin"] in builder.bundle.pins else [coord["origin"]]
            )
            owners.setdefault(builder.names[alias], set()).update(origins)
    widened = {}
    for origin, rule, host, ref in builder.carried_rules:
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
        elif family == "value" or (family == "cardinality" and rule.get("scope") == "object"):
            players.add(rule["object_type"])
        shared = sorted(
            player
            for player in players
            if any(owners.get(p, set()) - {origin} for p in universe_types(player, model))
        )
        if shared:
            widened[ref] = {"source_root": origin, "shared_players": shared}
    return widened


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
        if rules[0]["type"] == "ring":
            # Every supported binary ring property is invariant when the
            # relation is replaced everywhere by its converse.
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
        for index, row, row_spans in builder.rows.get(general, {}).values():
            builder._add(
                lifted, {n: row[n] for n in names}, row_spans, builder.row_origins[general, index]
            )
        builder.audit.append(
            {
                "lifted_fact": lifted,
                "source_constraints": choice["sources"],
                "target": general,
                "projected_roles": names,
                "rationale": choice["rationale"],
            }
        )
