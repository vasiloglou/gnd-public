"""Build a destination ORM model and reversible occurrence mappings in memory."""

from collections import defaultdict
from copy import deepcopy
from pathlib import PurePosixPath

from gnd.address import positional_constraint_ref
from gnd.artifacts import canonical_json_bytes, sha256_hex
from gnd.evolve.consolidation_inputs import digest
from gnd.evolve.nominations import located_spans
from gnd.evolve.publication_keys import SourceIdentities
from gnd.evolve.publication_rules import (
    lifted_rules,
    mandatory_lift_domains,
    scoped_mandatory_rules,
    translate_carried_derivation,
    translate_rule,
)
from gnd.model import _iter_guarded_atoms, body_components
from gnd.model._validation import _PLACEHOLDER
from gnd.model_queries import ordered_declared_roles, reference_fact_ids
from gnd.universe import _constraint_role_refs, _scope_fact_types, is_implemented, universe_types


def _ordered_spans(spans):
    located = {
        (s["document_sha256"], s["start"], s["end"], s["excerpt_sha256"]): s for s in spans if s
    }
    return [located[k] for k in sorted(located)]


class Destination:
    def __init__(self, bundle, choices, equivalents=(), *, mapped_fact_aliases=(), replay_legacy_names=False):
        self.bundle = bundle
        self.choices = choices
        self.sources = {s.sha256: s for s in bundle.sources}
        self.coords = {r["alias"]: r for r in bundle.table["declarations"]}
        self.reserved = set()
        self.names = {}
        self.objects = {}
        self.facts = {}
        self.rows = {}
        self.row_origins = defaultdict(set)
        self.occurrences = []
        self.audit = []
        self.files = {}
        self.constraints = []
        self.common_players = {}
        self.scoped_facts = {}
        self.rule_names = {}
        self.rule_origins = []
        self.carried_rules = []
        self.mandatory_domains = {}
        self.uncovered_rule_sources = {}
        self.membership_facts = {}
        self.protected = defaultdict(set)
        self.equivalence_blockers = defaultdict(set)
        self.value_projections = {}
        self.domain_references = defaultdict(set)
        self.must_carry = set()
        equivalent_players = {alias for group in equivalents for alias in group["members"]}
        mapped = frozenset(mapped_fact_aliases)
        unchanged = {alias: alias for alias in self.coords}
        for source in bundle.sources:
            local_players = {
                local for local, alias in source.aliases.items() if alias in equivalent_players
            }
            affected_facts = (
                set(source.index.scope_facts(source.model, local_players))
                if local_players
                else set()
            )
            for ref, rule, host in source.index.iter_constraints_shared():
                scoped = set(_scope_fact_types(rule, rule["type"], source.model, host))
                refs = list(_constraint_role_refs(rule))
                scoped.update(r["fact_type"] for r in refs if "fact_type" in r)
                if rule["type"] == "guarded":
                    scoped.update(atom["fact_type"] for _, atom in _iter_guarded_atoms(rule))
                self.protected[source.sha256].update(scoped)
                if not equivalents:
                    continue
                local_rule = self._is_source_local_rule(source, rule, host, scoped, mapped)
                if (
                    host is None
                    and rule["type"] == "value"
                    and rule.get("modality") == "deontic"
                    and not rule.get("role_ref")
                    and is_implemented(rule, host)
                ):
                    player = rule["object_type"]
                    if player not in local_players:
                        # Carry the original rule. The destination widening check still
                        # verifies its universe, including subtypes and reference schemes.
                        local_rule = True
                    else:
                        roles = self._source_value_roles(source, player, mapped)
                        if roles:
                            self.value_projections[source.sha256, ref] = roles
                            local_rule = True
                if local_rule and not scoped.isdisjoint(affected_facts):
                    self.must_carry.update(source.aliases[fact] for fact in scoped)
                references = set()
                translate_rule(rule, source, unchanged, references_used=references)
                # On a role-restricted value check, object_type types the bounds.
                # Only the referenced role supplies values to check.
                if (
                    local_rule
                    and rule["type"] == "value"
                    and (rule.get("role_ref") or (source.sha256, ref) in self.value_projections)
                ):
                    references.discard(source.aliases[rule["object_type"]])
                self.domain_references[source.sha256].update(references)
                if local_rule or self._is_carried_internal_key(source, rule, host, refs, mapped):
                    continue
                self.equivalence_blockers[source.sha256].update(scoped)

        self.locations = defaultdict(list)
        for entry in bundle.table["occurrences"]:
            self.locations[entry["origin"], entry["fact"], entry["row"]].append(entry)
        self.unattended = all(
            (s.model.source or {}).get("mode") == "unattended" for s in bundle.sources
        )
        if not self.unattended and any(
            (s.model.source or {}).get("mode") == "unattended" for s in bundle.sources
        ):
            modes = {
                s.sha256: (s.model.source or {}).get("mode", "unspecified") for s in bundle.sources
            }
            raise ValueError(
                f"mixed source modes require a representable reviewed provenance policy for {modes}"
            )
        # All retained seed IDs, including constraints, precede generated names.
        for source in bundle.seed_sources.values():
            self.reserved.update(r.element_id for r in source.model._provenance if r.element_id)
            self.reserved.update(source.aliases)
            for _, constraint, _ in source.index.iter_constraints_shared():
                if constraint.get("id"):
                    self.reserved.add(constraint["id"])
        for alias, coord in self.coords.items():
            if coord["origin"] in bundle.pins:
                self.names[alias] = coord["local_id"]
            else:
                self.names[alias] = self.allocate(alias)
        self.equivalents = equivalents
        for group in equivalents:
            members = sorted(group["members"])
            if any(self.coords[a]["origin"] in bundle.pins for a in members):
                raise ValueError("type equivalence requires source-owned declarations")
            kinds = {bundle.declarations[a]["kind"] for a in members}
            if kinds not in ({"entity"}, {"value"}):
                raise ValueError("equivalence requires a single kind of object type")
            for alias in members:
                self.names[alias] = self.names[members[0]]
        self._copy_objects()
        for group in equivalents:
            self._merge_equivalent(group, replay_legacy_names=replay_legacy_names)

    def _source_value_roles(self, source, player, mapped):
        """Project a scalar domain only when its occurrences come from carried roles."""
        if (
            source.index.kind(player) != "value"
            or universe_types(player, source.model) != {player}
            or source.population.instances.get(player)
        ):
            return []
        roles = []
        for fact in source.index.iter_fact_types_shared():
            for role in ordered_declared_roles(fact):
                if role["object_type"] != player:
                    continue
                alias = source.aliases[fact["id"]]
                if alias in mapped or self.coords[alias]["origin"] != source.sha256:
                    return []
                roles.append((fact["id"], role["role_name"]))
        return roles

    def _is_source_local_rule(self, source, rule, host, scoped, mapped):
        if rule.get("modality") != "deontic" or not scoped:
            return False
        if any(
            self.coords[source.aliases[fact]]["origin"] != source.sha256
            or source.aliases[fact] in mapped
            for fact in scoped
        ):
            return False
        family = rule["type"]
        if family == "uniqueness":
            # A single-fact role sequence is projected in order. Multi-fact
            # external keys infer join anchors from player types.
            return host is None and len(scoped) == 1 and is_implemented(rule, host)
        if family == "value":
            ref = rule.get("role_ref")
            return bool(
                ref
                and is_implemented(rule, host)
                and source.index.role_object_type(ref["fact_type"], ref["role"])
                == rule["object_type"]
            )
        if family == "ring":
            return is_implemented(rule, host) and len(ordered_declared_roles(host)) == 2
        if family == "guarded" and is_implemented(rule, host):
            # Explicit shared variables connect a guarded join. A disconnected
            # antecedent is outside the checker's implemented join fragment.
            return len(body_components({"body": rule["antecedent"]})) == 1
        return False

    def _is_carried_internal_key(self, source, rule, host, refs, mapped):
        if (
            host is None
            or refs
            or rule["type"] != "uniqueness"
            or rule.get("scope", "internal") != "internal"
        ):
            return False
        alias = source.aliases[host["id"]]
        if self.coords[alias]["origin"] != source.sha256 or alias in mapped:
            return False
        key = source.index.constraint_roles(rule)
        declared = {role["role_name"] for role in ordered_declared_roles(host)}
        return bool(key) and set(key) <= declared

    def allocate(self, proposed):
        key, suffix = proposed, 0
        while key in self.reserved:
            suffix += 1
            key = proposed + "_" + str(suffix)
        self.reserved.add(key)
        return key

    def generated(self, kind, *parts):
        return self.allocate("gnd_" + digest([kind, *parts]))

    def _rule(self, rule, source, names, host, position, *, source_role=None):
        result = translate_rule(rule, source, names)
        if source_role:
            fact, role = source_role
            result["role_ref"] = {"fact_type": names[source.aliases[fact]], "role": role}
        if rule.get("id"):
            coord = source.sha256, rule["id"]
            if source_role:
                coord += source_role
            if coord not in self.rule_names:
                self.rule_names[coord] = self.generated("constraint", *coord)
            result["id"] = self.rule_names[coord]
        self.carried_rules.append(
            (source.sha256, result, host, positional_constraint_ref(host, position))
        )
        self.rule_origins.append(
            {
                "origin": source.sha256,
                "source_rule_sha256": digest(rule),
                "published_rule_sha256": digest(result),
                "scope": host or "model",
            }
        )
        return result

    def _copy_objects(self):
        for alias, coord in self.coords.items():
            if coord["kind"] != "object":
                continue
            obj = deepcopy(self.bundle.declarations[alias])
            if coord["origin"] in self.sources:
                source = self.sources[coord["origin"]]
                if obj.get("derivation_rule") or obj.get("objectifies"):
                    raise ValueError("unrepresented carried object derivation or objectification")
                if obj.get("subtype_of"):
                    obj["subtype_of"] = [self.names[source.aliases[p]] for p in obj["subtype_of"]]
                reference = obj.get("reference") or {}
                if reference.get("value_type"):
                    reference["value_type"] = self.names[source.aliases[reference["value_type"]]]
            obj.setdefault("name", coord["local_id"])
            obj["id"] = self.names[alias]
            self.objects[obj["id"]] = obj

    def _merge_equivalent(self, group, *, replay_legacy_names):
        members = sorted(group["members"])
        target = self.names[members[0]]
        definitions = []
        structures = set()
        for alias in members:
            source = self.sources[self.coords[alias]["origin"]]
            obj = self.bundle.declarations[alias]
            reference = obj.get("reference", {})
            if obj["kind"] == "entity" and (
                not reference.get("value_type") or obj.get("subtype_of")
            ):
                raise ValueError("equivalent entities require an explicit common reference scheme")
            structure = {
                k: v
                for k, v in obj.items()
                if k not in {"id", "name", "description", "provenance", "reference"}
            }
            if obj["kind"] == "value" and (
                not obj.get("primitive") or obj.get("components") or obj.get("subtype_of")
            ):
                raise ValueError("value equivalence requires simple scalar declarations")
            if reference:
                structure["reference"] = dict(reference)
                if reference.get("value_type"):
                    structure["reference"]["value_type"] = self.names[
                        source.aliases[reference["value_type"]]
                    ]

            structure["provenance_metadata"] = {
                k: v for k, v in obj.get("provenance", {}).items() if k != "spans"
            }
            structures.add(digest(structure))
            definitions.append(
                {
                    "alias": alias,
                    "name": obj.get("name", self.coords[alias]["local_id"]),
                    "description": obj.get("description", {}),
                }
            )
            for fact_id in self.protected[source.sha256]:
                roles = ordered_declared_roles(source.index.fact_type(fact_id))
                if any(source.aliases[r["object_type"]] == alias for r in roles):
                    if fact_id in self.equivalence_blockers[source.sha256]:
                        raise ValueError(
                            "equivalence would change the player of a constrained source fact"
                        )
                    self.must_carry.add(source.aliases[fact_id])
            # A rule directly over one source type must not acquire the others' population.
            if alias in self.domain_references[source.sha256]:
                raise ValueError("equivalence would change the scope of a source constraint")
        if len(structures) != 1:
            raise ValueError(
                "equivalent types require matching reference and declaration semantics"
            )
        labels = [d["name"] for d in definitions]
        obj = self.objects[target]
        if "display_name" in group and obj["kind"] != "entity":
            raise ValueError("display_name is only supported for equivalent entity types")
        if (obj["kind"] == "entity" and len(set(labels)) > 1
                and "display_name" not in group and not replay_legacy_names):
            raise ValueError(
                f"equivalent entities {members} have different names {labels}; "
                "provide display_name in version 3 publication choices"
            )
        obj["name"] = group.get("display_name", labels[0])
        summaries = {d["description"].get("summary", "").strip() for d in definitions}
        if len(summaries) == 1:
            summary = summaries.pop() or group["assessment"]["rationale"]
        else:
            summary = "See the source definitions in verbalization/model.txt for this shared type."
        obj["description"] = {
            "summary": summary,
            "notes": "Reviewed equivalent source names: " + ", ".join(dict.fromkeys(labels)) + ".",
            "source_definitions": definitions,
        }
        obj.update(self._provenance([s for a in members for s in self._source_spans(a)]))
        self.audit.append(
            {
                "target": target,
                "equivalent_source_types": definitions,
                "assessment": group["assessment"],
                "group_id": group["group_id"],
            }
        )

    def _provenance(self, spans):
        spans = _ordered_spans(spans)
        if self.unattended and not spans:
            raise ValueError(
                "an unattended generated declaration requires a verified physical span"
            )
        return {"provenance": {"spans": spans}} if spans else {}

    def _source_spans(self, alias):
        spans, rows = located_spans(self.bundle.declarations[alias].get("provenance"))
        return spans or [span for _, span in rows]

    def _general_player(self, name, players, spans):
        underlying = [self.objects[self.names[p]] for p in players]
        kinds = {o["kind"] for o in underlying}
        if len(kinds) != 1:
            raise ValueError("a general player cannot mix value and entity types")
        if kinds == {"entity"}:
            domains = set(players)
            if name in self.names:
                domains.add(name)
            signatures = {
                digest(self.identities.key_shapes[p])
                for p in domains
                if p in self.identities.key_shapes
            }
            if len(signatures) != 1 or any(p not in self.identities.schemes for p in domains):
                raise ValueError(
                    "general player requires compatible reference modes, units and typed keys"
                )
        if name in self.names:
            target = self.names[name]
            if target not in self.objects or self.objects[target]["kind"] not in kinds:
                raise ValueError("reviewed general player is not a compatible object")
        else:
            target = self.common_players.get(name)
            if target is None:
                target = self.generated("general-player", name)
                self.common_players[name] = target
            obj = {
                "id": target,
                "name": name,
                "kind": underlying[0]["kind"],
                **self._provenance(spans),
            }
            if obj["kind"] == "value":
                properties = [
                    {k: o[k] for k in ("primitive", "precision", "scale", "components") if k in o}
                    for o in underlying
                ]
                if not all(p == properties[0] for p in properties):
                    raise ValueError("incompatible value representations for general player")
                obj.update(properties[0])
            else:
                value_type = min(self.names[self.identities.schemes[p][1]] for p in players)
                reference, _ = self.identities.key_shapes[players[0]]
                obj["reference"] = {**reference, "value_type": value_type}
            if target in self.objects:
                existing = self.objects[target]
                if any(
                    existing.get(k) != obj.get(k)
                    for k in ("kind", "primitive", "precision", "scale", "components", "reference")
                ):
                    raise ValueError("a reviewed general player has inconsistent identification")
                obj.update(
                    self._provenance([*existing.get("provenance", {}).get("spans", []), *spans])
                )
            self.objects[target] = obj
        dest = self.objects[target]
        for alias in players:
            coord = self.coords[alias]
            obj = self.objects[self.names[alias]]
            if obj["kind"] == "value":
                if any(
                    obj.get(k) != dest.get(k)
                    for k in ("primitive", "precision", "scale", "components")
                ):
                    raise ValueError("reviewed player changes value representation")
                continue
            source = self.sources.get(coord["origin"]) or self.bundle.seed_sources[coord["origin"]]
            possible = {
                self.names[source.aliases[p]]
                for p in {coord["local_id"], *source.index.supertype_closure(coord["local_id"])}
            }
            if target not in possible and target not in obj.get("subtype_of", []):
                if coord["origin"] in self.bundle.pins:
                    raise ValueError("generalization would change an immutable seed declaration")
                obj.setdefault("subtype_of", []).append(target)
                obj.setdefault("inherits_reference", not bool(obj.get("reference")))
        return target

    def _reading_label(self, player):
        label = self.objects[player]["name"]
        return player if any(char in label for char in "{}:") else label

    def _new_fact(self, identifier, role_specs, spans):
        roles = [{"role_name": name, "object_type": player} for name, player in role_specs]
        slots = []
        for name, player in role_specs:
            if not name or any(c in name for c in "{}:"):
                raise ValueError("target role cannot be represented in a named reading")
            label = self._reading_label(player)
            slots.append("{" + label + ":" + name + "}")
        tail = " and ".join(
            name + " " + slot for (name, _), slot in zip(role_specs[1:], slots[1:], strict=True)
        )
        reading = slots[0] + (" has " + tail if tail else " is recorded")
        self.facts[identifier] = {
            "id": identifier,
            "reading": reading,
            "roles": roles,
            **self._provenance(spans),
        }

    def _add(self, fact, row, spans, origins, *, source_row=None):
        index = self.rows.setdefault(fact, {})
        # A carried relation retains each ordered source occurrence, including
        # identical tuples. Reviewed mapping outputs still group by value.
        key = digest(row) if source_row is None else source_row
        if key not in index:
            index[key] = (len(index), row, [])
        number, _, observed = index[key]
        self.row_origins[fact, number].update(origins)
        observed.extend(s for s in spans if s)
        return number

    def _binding(self, role, fact, index, target_role, identity, result_role=None):
        return {
            "source_role": role,
            "target_fact": fact,
            "target_row": index,
            "target_role": target_role,
            **({"identity": identity} if identity else {}),
            **({"result_role": result_role} if result_role else {}),
        }

    def _witness(self, source, alias, index, result, bindings, dropped):
        local = self.coords[alias]["local_id"]
        for occurrence in self.locations[source.sha256, local, index]:
            self.occurrences.append(
                {**occurrence, "result": result, "bindings": bindings, "drops": dropped}
            )

    def _translated_roles(self, source, alias, index, row, role_names):
        return {
            role: self.identities.translate(source, alias, index, role, row[role])
            for role in role_names
        }

    def carried(self, source, alias, keep, *, witness_rows=None, target=None):
        original = source.index.fact_type(self.coords[alias]["local_id"])
        if original.get("objectified_as"):
            raise ValueError(f"carried fact {original['id']} requires objectification translation")
        declared = ordered_declared_roles(original)
        target = target or self.names[alias]
        fact = deepcopy(original)
        fact["id"] = target
        rule = original.get("derivation_rule")
        if rule is not None:
            local = original["id"]
            if not isinstance(rule, dict):
                raise ValueError(f"carried fact {local} has an opaque derivation")
            if alias not in self.wholly_carried:
                raise ValueError(f"derived fact {local} is not carried in full by its source")

            def resolve(dependency):
                coordinate = source.aliases.get(dependency)
                if coordinate not in self.wholly_carried:
                    raise ValueError(
                        f"derived fact {local} needs source-owned, wholly carried input {dependency}"
                    )
                return self.names[coordinate]

            fact["derivation_rule"] = translate_carried_derivation(rule, resolve)
            if "depends_on" in fact:
                fact["depends_on"] = [resolve(dep) for dep in fact["depends_on"]]
        elif fact.get("depends_on"):
            fact["depends_on"] = [self.names[source.aliases[name]] for name in fact["depends_on"]]
        fact["roles"] = [
            {**r, "object_type": self.names[source.aliases[r["object_type"]]]} for r in declared
        ]
        for field in ("reading", "inverse_reading"):
            if field not in fact:
                continue
            by_name = {r["role_name"]: r for r in ordered_declared_roles(fact)}
            tokens = iter(ordered_declared_roles(fact))

            def translate(match, field=field, by_name=by_name, tokens=tokens):
                _, sep, qualifier = match.group()[1:-1].partition(":")
                if field == "inverse_reading":
                    if not sep or qualifier.strip() not in by_name:
                        raise ValueError("inverse template needs a named source binding")
                    role = by_name[qualifier.strip()]
                else:
                    role = next(tokens)
                return (
                    "{"
                    + self._reading_label(role["object_type"])
                    + (sep + qualifier if sep else "")
                    + "}"
                )

            fact[field] = _PLACEHOLDER.sub(translate, fact[field])
        if (
            self.coords[alias]["origin"] in self.bundle.pins
            and original["id"] not in source.reference_owners
        ):
            # The immutable seed still hosts its own constraints. Its local
            # copies carry only attachments supplied by this root.
            fact["constraints"] = [
                rule
                for entry in source.attached_constraints
                if entry["fact_type"] == original["id"]
                for rule in entry["constraints"]
            ]
            if not fact["constraints"]:
                del fact["constraints"]
        if fact.get("constraints"):
            carried = []
            for i, rule in enumerate(fact["constraints"]):
                if (alias, i) not in self.mandatory_domains:
                    carried.append(self._rule(rule, source, self.names, target, len(carried)))
            if carried:
                fact["constraints"] = carried
            else:
                del fact["constraints"]
        if "sample_population" in fact:
            self.rows.setdefault(target, {})  # An explicitly empty sampled relation is covered.
        fact.pop("sample_population", None)
        if "provenance" in fact:
            fact["provenance"].pop("sample_spans", None)
        self.facts[target] = fact
        samples = source.samples(original)
        for i in keep:
            translated = self._translated_roles(
                source, alias, i, samples[i], [r["role_name"] for r in declared]
            )
            spans = [e["span"] for e in self.locations[source.sha256, original["id"], i]]
            number = self._add(
                target,
                {k: v for k, (v, _) in translated.items()},
                spans,
                [(source.sha256, original["id"], i)],
                source_row=i,
            )
            if witness_rows is None or i in witness_rows:
                bindings = [
                    self._binding(role, target, number, role, ident)
                    for role, (_, ident) in translated.items()
                ]
                self._witness(source, alias, i, None, bindings, [])

    def mapped(self, group):
        data = group["evidence"]
        target_name = data["target"]
        selected = data["sources"]
        general = self.generated("mapped-fact", target_name, group["members"])
        spans = [span for entry in selected for span in self._source_spans(entry["fact"])]
        code = self.generated("result-code", general)
        result = self.generated("result-object", general)
        self.objects[code] = {
            "id": code,
            "kind": "value",
            "name": target_name + " identifier",
            "primitive": "String",
            **self._provenance(spans),
        }
        self.objects[result] = {
            "id": result,
            "kind": "entity",
            "name": target_name + " result",
            "reference": {"mode": "popular", "value_type": code},
            **self._provenance(spans),
        }
        players = {
            k: self._general_player(name, data["source_players"][k], spans)
            for k, name in data["players"].items()
        }
        result_role = "result"
        while result_role in players:
            result_role += "_"
        general_roles = sorted(
            {
                r["target"]
                for s in selected
                for r in s["role_mappings"]
                if r["disposition"] == "role"
            }
        )
        self._new_fact(
            general, [(result_role, result), *[(r, players[r]) for r in general_roles]], spans
        )
        qualifier_facts = {}
        for name in sorted(players.keys() - set(general_roles)):
            qual = self.generated("qualifier", general, name)
            qualifier_facts[name] = qual
            qualifier_spans = [
                span
                for entry in selected
                for binding in entry["role_mappings"]
                if binding["disposition"] == "qualifier" and binding["target"] == name
                for span in self._source_spans(entry["fact"])
            ]
            self._new_fact(qual, [(result_role, result), (name, players[name])], qualifier_spans)
        result_rows = {}
        for entry in selected:
            alias = entry["fact"]
            source = self.sources[entry["origin"]]
            original = self.bundle.declarations[alias]
            if entry["scope_status"] != "checked":
                raise ValueError("publication needs a checked mapping condition")
            if (
                original.get("redact")
                or any(r.get("redact") for r in ordered_declared_roles(original))
                or original.get("derivation_rule")
                or original.get("objectified_as")
                or original.get("depends_on")
            ):
                raise ValueError(
                    "mapped fact requires a reviewed projection of its dependency, derivation or disclosure policy"
                )
            protected = original["id"] in self.protected[source.sha256]
            if (
                protected
                and entry["selected_rows"]
                and any(r["disposition"] == "drop" for r in entry["role_mappings"])
            ):
                raise ValueError(
                    "a protected source constraint needs a lossless projection before dropping that role"
                )
            if protected or entry["residual_rows"]:
                keep = (
                    list(range(len(source.samples(original))))
                    if protected
                    else entry["residual_rows"]
                )
                self.carried(source, alias, keep, witness_rows=frozenset(entry["residual_rows"]))
            for i in entry["selected_rows"]:
                raw = source.samples(original)[i]
                translated = self._translated_roles(source, alias, i, raw, raw)
                endpoints = (source.sha256, alias, i)
                rid = self.result_ids.get(endpoints, digest(["result", general, *endpoints]))
                values = {
                    r["target"]: translated[r["source_role"]][0]
                    for r in entry["role_mappings"]
                    if r["disposition"] != "drop"
                }
                if not set(general_roles) <= values.keys():
                    raise ValueError("a source cannot supply the required named general roles")
                if rid in result_rows and result_rows[rid] != values:
                    raise ValueError(
                        "reviewed result equivalence would combine distinct source contexts"
                    )
                result_rows[rid] = values
                locations = [e["span"] for e in self.locations[source.sha256, original["id"], i]]
                base_row = {result_role: rid, **{r: values[r] for r in general_roles}}
                coords = [(source.sha256, original["id"], i)]
                base_idx = self._add(general, base_row, locations, coords)
                bindings, dropped = [], []
                for choice in entry["role_mappings"]:
                    role = choice["source_role"]
                    if choice["disposition"] == "drop":
                        dropped.append(
                            {
                                "role": role,
                                "reason": choice["rationale"],
                                "lost_projection": [original["id"], i, role],
                            }
                        )
                        continue
                    name = choice["target"]
                    target, number = general, base_idx
                    if name in qualifier_facts:
                        target = qualifier_facts[name]
                        number = self._add(
                            target, {result_role: rid, name: values[name]}, locations, coords
                        )
                    binding = self._binding(
                        role, target, number, name, translated[role][1], result_role
                    )
                    local_player = self.names[choice["player"]]
                    obj = self.objects[local_player]
                    if obj["kind"] == "entity" and players[name] != local_player:
                        coord = (source.sha256, local_player)
                        membership = self.membership_facts.get(coord)
                        if membership is None:
                            membership = self.generated("source-membership", *coord)
                            self.membership_facts[coord] = membership
                            self._new_fact(
                                membership, [("member", local_player)], self._source_spans(alias)
                            )
                            self.facts[membership]["reading"] = (
                                "{"
                                + self._reading_label(local_player)
                                + ":member} is a "
                                + obj["name"]
                            )
                        mrow = self._add(membership, {"member": values[name]}, locations, coords)
                        binding["source_membership"] = {
                            "fact": membership,
                            "row": mrow,
                            "player": local_player,
                        }
                    bindings.append(binding)
                self._witness(source, alias, i, rid, bindings, dropped)
        lifted_rules(self, group, general, players, result_role)
        self.audit.append(
            {
                "group_id": group["group_id"],
                "target": general,
                "source_members": group["members"],
                "source_bindings": selected,
                "target_players": players,
                "result_type": result,
                "result_key_type": code,
                "mapping_rationale": group["rationale"],
                "source_label": target_name,
                "qualifier_facts": qualifier_facts,
                "result_role": result_role,
            }
        )

    def _reference_files(self, document, selected):
        """Rebind each fixed relation to its translated facts without making it writable."""
        for source in self.bundle.sources:
            if not source.model.reference_populations:
                continue
            context = source.model._references
            for entry, original in zip(
                source.model.reference_populations, context._populations, strict=True
            ):
                facts = {}
                for local in reference_fact_ids(entry):
                    alias = source.aliases[local]
                    if alias in selected:
                        raise ValueError(
                            "a mapped fixed reference relation needs a separate reviewed ownership policy"
                        )
                    target = self.scoped_facts.get((source.sha256, alias), self.names[alias])
                    facts[target] = self.facts[target].pop("sample_population", [])
                instances = {}
                for local, keys in original.instances.items():
                    if keys and source.index.kind(local) == "entity":
                        owner = self.identities.schemes.get(source.aliases[local])
                        if not owner or any(
                            digest([source.sha256, owner[0], raw]) not in self.identities.records
                            for raw in keys
                        ):
                            raise ValueError(
                                "a fixed entity roster needs a reviewed source key witness"
                            )
                    target_type = self.names[source.aliases[local]]
                    if target_type in instances:
                        raise ValueError(
                            "equivalence would combine separate fixed instance rosters"
                        )
                    instances[target_type] = keys
                ref_id = self.generated("reference", source.sha256, entry["id"])
                path = "references/" + ref_id + ".json"
                payload = {
                    "population": {
                        "model": "model.orm.json",
                        "model_id": document["model_id"],
                        "source": "tool-output",
                        "covers": sorted(facts),
                    },
                    "facts": facts,
                    "instances": instances,
                }
                raw = canonical_json_bytes(payload, exact_numbers=True)
                self.files[path] = raw
                document.setdefault("reference_populations", []).append(
                    {
                        "id": ref_id,
                        "path": path,
                        "sha256": sha256_hex(raw),
                        "fact_types": sorted(facts),
                    }
                )
                self.audit.append(
                    {
                        "origin": source.sha256,
                        "reference": entry["id"],
                        "source_sha256": entry["sha256"],
                        "target_reference": ref_id,
                        "fact_types": sorted(facts),
                    }
                )

    def build(self, groups):
        selected = {a for g in groups for a in g["members"]}
        # Every derived declaration is checked, including intermediate rules in recursive strata.
        self.wholly_carried = {
            alias
            for alias, coord in self.coords.items()
            if coord["kind"] == "fact"
            and coord["origin"] not in self.bundle.pins
            and alias not in selected
        }
        if self.must_carry.intersection(selected):
            raise ValueError("equivalence would change the player of a constrained source fact")
        self.identities = SourceIdentities(
            self.bundle, self.choices["identity_pairs"], groups, self.equivalents
        )
        self.result_ids = {}
        self.mandatory_domains = mandatory_lift_domains(self, groups)
        if sum(len(g["members"]) for g in groups) != len(selected):
            raise ValueError("one source fact has competing selected mappings")
        allowed = {
            (s["origin"], s["fact"], i): group["group_id"]
            for group in groups
            for s in group["evidence"]["sources"]
            for i in s["selected_rows"]
        }
        for pair in self.choices["same_results"]:
            if not isinstance(pair, list) or len(pair) < 2:
                raise ValueError("result identity requires at least two source rows")
            if any(
                not isinstance(r, dict)
                or set(r) != {"origin", "fact", "row"}
                or not isinstance(r["origin"], str)
                or not isinstance(r["fact"], str)
                or type(r["row"]) is not int
                for r in pair
            ):
                raise ValueError("invalid result identity occurrence")
            keys = [(r["origin"], r["fact"], r["row"]) for r in pair]
            if (
                not all(k in allowed for k in keys)
                or len({allowed[k] for k in keys}) != 1
                or len(set(keys)) != len(keys)
                or any(k in self.result_ids for k in keys)
            ):
                raise ValueError("result identity needs distinct rows of the same reviewed mapping")
            rid = digest(["shared-result", sorted(keys)])
            self.result_ids.update(dict.fromkeys(keys, rid))
        for source in self.bundle.sources:
            for original in source.index.iter_fact_types_shared():
                local = original["id"]
                alias = source.aliases[local]
                if alias in selected:
                    continue
                target = self.names[alias]
                if self.coords[alias]["origin"] in self.bundle.pins:
                    attached = any(a["fact_type"] == local for a in source.attached_constraints)
                    if not attached and not source.samples(original):
                        continue
                    target = self.generated("source-seed-view", source.sha256, alias)
                    self.scoped_facts[source.sha256, alias] = target
                self.carried(source, alias, range(len(source.samples(original))), target=target)
        if any(
            not isinstance(lift, dict)
            or not isinstance(lift.get("target"), str)
            or lift.get("target") not in {g["evidence"]["target"] for g in groups}
            for lift in self.choices["lift_constraints"]
        ):
            raise ValueError("a rule lift must name a selected target")
        for group in sorted(groups, key=lambda g: g["group_id"]):
            self.mapped(group)
        scoped_mandatory_rules(self, self.mandatory_domains)
        for fact, index in self.rows.items():
            model_fact = self.facts[fact]
            samples, locators = [], []
            for number, row, spans in index.values():
                samples.append(row)
                spans = _ordered_spans(spans)
                if self.unattended and not spans:
                    raise ValueError("an unattended destination row needs a source span")
                if spans:
                    locators.append({"row": number, "span": spans[0]})
            model_fact["sample_population"] = samples
            if locators:
                model_fact.setdefault("provenance", {})["sample_spans"] = locators
        docs = {}
        for s in self.bundle.sources:
            for entry in (s.model.source or {}).get("documents", []):
                docs[entry["sha256"]] = entry
            if s.model.operations or s.model.rejected_proposals:
                raise ValueError(
                    f"source {s.sha256} needs a scoped translation of its operations or rejected proposals"
                )
            original = {o.composed_address: o.origin for o in s.model._provenance}
            scoped_names = {
                **self.names,
                **{
                    alias: dest
                    for (origin, alias), dest in self.scoped_facts.items()
                    if origin == s.sha256
                },
            }
            # A root can separately own a fixed population for an included
            # relation. Its rows live on the rebound fact, unlike an ordinary
            # source view which simply repeats the immutable seed's rows.
            reference_names = dict(self.names)
            for local in s.reference_owners:
                alias = s.aliases[local]
                reference_names[alias] = scoped_names[alias]
            for i, rule in enumerate(s.model.constraints):
                owner = original.get(f"$.constraints[{i}]", "model")
                if owner == "model":
                    ref = positional_constraint_ref(None, i)
                    for role in self.value_projections.get((s.sha256, ref), (None,)):
                        self.constraints.append(
                            self._rule(
                                rule, s, scoped_names, None, len(self.constraints), source_role=role
                            )
                        )
                else:
                    self.rule_origins.append(
                        {
                            "origin": s.sha256,
                            "source_rule_sha256": digest(rule),
                            "retained_include": owner,
                            "scope": "model",
                        }
                    )
                    if s.reference_owners and translate_rule(rule, s, reference_names) != rule:
                        self.constraints.append(
                            self._rule(rule, s, reference_names, None, len(self.constraints))
                        )
        pins = []
        pin_ids = {self.names[a] for a, c in self.coords.items() if c["origin"] in self.bundle.pins}
        from gnd.documents import NestedIncludedFile

        mounts = {}
        inventory = self.bundle.sources[0].model._included
        for i, pin in enumerate(inventory):
            if isinstance(pin, NestedIncludedFile):
                outer = pin.id_path[0]
                original = PurePosixPath(pin.path)
                if len(pin.id_path) == 1:
                    mount = PurePosixPath("pins", f"seed{i}")
                    mounts[outer] = (original.parent, mount)
                    occupied = {PurePosixPath(child.path).relative_to(original.parent).parts[0]
                                for child in inventory if child.id_path[:1] == (outer,) and len(child.id_path) > 1}
                    suffix = ".json" if original.suffix.lower() == ".json" else ".yaml"
                    slot = 0
                    while (name := f"source{slot}{suffix}") in occupied:
                        slot += 1
                    path = (mount / name).as_posix()
                else:
                    parent, mount = mounts[outer]
                    path = (mount / original.relative_to(parent)).as_posix()
                self.files[path] = pin.raw
                if len(pin.id_path) > 1:
                    continue
            else:
                path = "pins/" + pin.sha256 + (".json" if pin.path.endswith(".json") else ".yaml")
                self.files[path] = pin.raw
            pins.append({"id": "seed" + str(i), "path": path, "sha256": pin.sha256})
        document = {
            "version": max(
                5 if pins or self.unattended else 1, *(s.model.version for s in self.bundle.sources)
            ),
            "model_id": "consolidated-" + self.bundle.identity["origin_sha256"],
            "object_types": [v for k, v in sorted(self.objects.items()) if k not in pin_ids],
            "fact_types": [v for _, v in sorted(self.facts.items())],
        }
        if self.constraints:
            document["constraints"] = self.constraints
        if pins:
            document["includes"] = pins
        if self.unattended:
            document["source"] = {
                "mode": "unattended",
                "kind": "prose",
                "reviewer": "none",
                "documents": [docs[k] for k in sorted(docs)],
            }
        self._reference_files(document, selected)
        self.files.update(
            {
                name: canonical_json_bytes(value, exact_numbers=True)
                for name, value in {
                    "model.orm.json": document,
                    "origin-table.json": {
                        "sources": self.bundle.table,
                        "aliases": self.names,
                        "scoped_seed_facts": [
                            {"origin": origin, "alias": alias, "target": target}
                            for (origin, alias), target in sorted(self.scoped_facts.items())
                        ],
                    },
                    "occurrences.json": self.occurrences,
                    "identities.json": self.identities.records,
                    "constraint-origins.json": self.rule_origins,
                    "mappings.json": self.audit,
                }.items()
            }
        )
        expected = {
            (e["origin"], e["fact"], e["row"], e["span_index"])
            for e in self.bundle.table["occurrences"]
        }
        observed = [(e["origin"], e["fact"], e["row"], e["span_index"]) for e in self.occurrences]
        if len(observed) != len(expected) or set(observed) != expected:
            raise ValueError("publication cannot account for all source occurrences")
        return self.files
