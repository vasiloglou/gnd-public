"""Read-only correspondences over authenticated, origin-qualified source declarations."""

from collections import defaultdict
from itertools import combinations
from unicodedata import normalize

from gnd import input_policy
from gnd.artifacts import canonical_json_bytes
from gnd.documents import Model
from gnd.evolve.candidates import DEFAULT_MAX_ITEMS, DEFAULT_MAX_PAIRS, discover_candidates
from gnd.evolve.consolidation_inputs import Bundle, digest
from gnd.evolve.cross_mappings import preview_mapping
from gnd.evolve.nominations import (
    _verify_documents,
    citation_resolver,
    located_spans,
    read_input,
    resolve_groups,
)
from gnd.model._validation import _PLACEHOLDER
from gnd.model_queries import ordered_declared_roles
from gnd.values import identity_key


def load_nominations(path, bundle):
    raw, _ = read_input(path, input_policy.MAX_BYTES)
    value = input_policy.loads(raw)
    if (not isinstance(value, dict) or set(value) != {"version", "subject", "groups"}
            or type(value["version"]) is not int or value["version"] != 2
            or not isinstance(value["groups"], list)):
        raise ValueError("multiple sources require version 2 nominations")
    if value["subject"] != bundle.identity:
        raise ValueError("stale consolidation source set or origin table")
    return value["groups"]


def _assess(bundle, groups, documents, by_alias):
    if not groups:
        return [], 0
    required, resolvers = set(), {}
    remaining = [DEFAULT_MAX_ITEMS]
    contexts = {s.sha256: s for s in bundle.sources}
    pinned = set(bundle.pins)

    def resolve(cite):
        member = by_alias[cite.member]
        declaration = by_alias.get(cite.declaration)
        if not declaration or (member["origin"] != declaration["origin"]
                               and declaration["origin"] not in pinned):
            raise ValueError("citation must support the member in its own source")
        origin = member["origin"]
        if origin in pinned and declaration["origin"] != origin:
            raise ValueError("shared seed member needs a declaration in its defining pin")
        source = bundle.seed_sources[origin] if origin in pinned else contexts[origin]
        if source.aliases.get(declaration["local_id"]) != cite.declaration:
            raise ValueError("citation belongs to a different source")
        if source.sha256 not in resolvers:
            resolvers[source.sha256] = citation_resolver(source.model, required, remaining)
        local = cite.model_copy(update={"member": member["local_id"], "declaration": declaration["local_id"]})
        resolved = resolvers[source.sha256](local)
        return {**resolved, "member": cite.member, "declaration": cite.declaration}

    objects = {k: bundle.declarations[k] for k, v in by_alias.items() if v["kind"] == "object"}
    readonly = {k for k, v in by_alias.items() if v["origin"] in pinned}
    claims = resolve_groups(groups, objects, readonly, resolve, allow_value_equivalence=True)
    _verify_documents(sorted(required), tuple(documents))
    return claims, DEFAULT_MAX_ITEMS - remaining[0]


def _source_documents(bundle, paths):
    """Verify any supplied unattended documents against their owning root."""
    from gnd.model import included_rows, unattended_span_coverage, unattended_span_issues

    supplied = {}
    for path in paths:
        raw, stamp = read_input(path, input_policy.MAX_BYTES)
        supplied[stamp.sha256] = raw
    evidence = []
    for source in bundle.sources:
        header = source.model.source or {}
        if header.get("mode") != "unattended":
            continue
        doc = source.model.model_dump(exclude={"warnings"})
        declared = {d["sha256"] for d in header["documents"]}
        subset = {k: supplied[k] for k in sorted(declared.intersection(supplied))}
        included = included_rows(doc, source.model._provenance)
        issues = unattended_span_issues(doc, subset, included=included)
        if issues:
            raise ValueError("source document verification failed: " + ", ".join(sorted({i.rule_id for i in issues})))
        coverage = unattended_span_coverage(doc, subset, included=included)
        evidence.append({"root": source.sha256, "verified_documents": sorted(subset),
                         "missing_documents": sorted(declared - subset.keys()),
                         "unchecked_spans": coverage.unchecked if coverage else 0})
    if evidence and set(supplied) - {k for row in evidence for k in row["verified_documents"]}:
        # Earlier ORM versions may attach physical locators without a v5 header.
        other = set()
        for source in bundle.sources:
            if (source.model.source or {}).get("mode") == "unattended":
                continue
            for rows in source.index.sorted_vocabulary():
                for _, declaration in rows:
                    spans, row_spans = located_spans(declaration.get("provenance"))
                    other.update(s["document_sha256"] for s in spans)
                    other.update(s["document_sha256"] for _, s in row_spans)
        if set(supplied) - other - {k for row in evidence for k in row["verified_documents"]}:
            raise ValueError("supplied document does not match a source document digest")
    return evidence


def _reading_slots(reading, roles, inverse):
    """Use named slots in reverse templates, as population verbalization does."""
    if not isinstance(reading, str):
        return None
    tokens = _PLACEHOLDER.findall(reading)
    if inverse and not tokens and len(roles) == 2:
        return "{} " + reading + " {}", list(reversed(roles))
    if len(tokens) != len(roles):
        return None
    by_name = {role["name"]: role for role in roles}
    names = [token[1:-1].partition(":")[2].strip() for token in tokens]
    if not inverse:
        if any(name in by_name and name != role["name"] for name, role in zip(names, roles, strict=True)):
            return None
        return _PLACEHOLDER.sub("{}", reading), roles
    if set(names) == by_name.keys():
        return _PLACEHOLDER.sub("{}", reading), [by_name[name] for name in names]
    return None


def _player_schemas(source, objects, ancestors, schemes, charge):
    """Visit each declared inheritance edge before charging its reachable ancestry."""
    parents = {local: obj.get("subtype_of", ()) for local, obj in objects}
    declarations = dict(objects)
    for local, obj in objects:
        alias = source.aliases[local]
        if alias in ancestors:
            continue
        stack = [(local, False)]
        while stack:
            node, expanded = stack.pop()
            qualified = source.aliases[node]
            if qualified in ancestors:
                continue
            charge("items", 1 + len(parents[node]))
            if not expanded:
                stack.append((node, True))
                stack.extend((p, False) for p in parents[node] if source.aliases[p] not in ancestors)
                continue
            closure = {qualified}
            inherited = set()
            for parent in parents[node]:
                parent_alias = source.aliases[parent]
                charge("items", len(ancestors[parent_alias]))
                closure.update(ancestors[parent_alias])
                if parent_alias in schemes:
                    inherited.add(schemes[parent_alias])
            ancestors[qualified] = closure
            declaration = declarations[node]
            reference = declaration.get("reference") or {}
            if reference.get("value_type") in source.aliases:
                schemes[qualified] = qualified, source.aliases[reference["value_type"]]
            elif declaration.get("inherits_reference") and len(inherited) == 1:
                schemes[qualified] = inherited.pop()


def _signal_model(bundle, charge):
    """Project the fields used by the ordinary finder onto qualified declaration IDs."""
    sources = {**bundle.seed_sources, **{s.sha256: s for s in bundle.sources}}
    facts, objects = [], []
    for coord in bundle.table["declarations"]:
        charge("items")
        source = sources[coord["origin"]]
        alias = coord["alias"]
        authored = bundle.declarations[alias]
        row = {**authored, "id": alias, "name": authored.get("name") or coord["local_id"]}
        if coord["kind"] == "fact":
            row["roles"] = [{**r, "object_type": source.aliases[r["object_type"]]} for r in ordered_declared_roles(authored)]
            row["sample_population"] = source.samples(authored)
            facts.append(row)
        else:
            if "subtype_of" in row:
                row["subtype_of"] = [source.aliases[p] for p in row["subtype_of"]]
            reference = row.get("reference") or {}
            if reference.get("value_type"):
                row["reference"] = {**reference, "value_type": source.aliases[reference["value_type"]]}
            objects.append(row)
    return Model(version=1, object_types=objects, fact_types=facts)


class _Incomplete(Exception):
    pass


def discover_bundle(bundle: Bundle, *, max_items=DEFAULT_MAX_ITEMS, max_pairs=DEFAULT_MAX_PAIRS,
                    inventory=False, nominations=(), mappings=(), document_paths=()):
    if min(max_items, max_pairs) < 0:
        raise ValueError("discovery budgets must be nonnegative")
    by_alias = {r["alias"]: r for r in bundle.table["declarations"]}
    claims, admission = _assess(bundle, nominations, document_paths, by_alias)
    document_evidence = _source_documents(bundle, document_paths)
    work = {"items": 0, "pairs": 0}
    ceilings = {"items": max_items, "pairs": max_pairs}
    groups, declarations, unresolved = [], [], []
    eligible = {"root": [], "read_only": []}
    buckets, observed = defaultdict(dict), defaultdict(list)
    ancestors = {}
    schemes = {}
    compared = set()
    visited = set()

    def charge(kind, count=1):
        if count > ceilings[kind] - work[kind]:
            raise _Incomplete(kind + "-limit")
        work[kind] += count

    def pairs(kind, members):
        for pair in combinations(sorted(members), 2):
            charge("items")
            key = (kind, *pair)
            if key not in compared:
                charge("pairs")
                compared.add(key)
            yield pair

    def emit(signal, kind, members, evidence):
        ordered = sorted(members)
        groups.append({"signal": signal, "kind": kind, "members": ordered, "score": 90,
                       "group_id": digest([signal, kind, ordered, evidence.get("shape")]), "evidence_sha256": digest(evidence),
                       "evidence": evidence})

    try:
        charge("items", 1 + admission)
        for source in bundle.sources:
            index = source.index
            objects, facts = index.sorted_vocabulary()
            _player_schemas(source, objects, ancestors, schemes, charge)
            for kind, elements in (("object", objects), ("fact", facts)):
                for local, element in elements:
                    alias = source.aliases[local]
                    first = alias not in visited
                    visited.add(alias)
                    charge("items")
                    coord = by_alias[alias]
                    readonly = coord["origin"] in bundle.pins
                    if readonly:
                        element = bundle.declarations[alias]
                    if first and kind == "object" and element["kind"] in ("entity", "value"):
                        eligible["read_only" if readonly else "root"].append(alias)
                    if first and inventory:
                        declarations.append({**coord, "root_owned": not readonly, "declaration": element})
                    if kind != "fact":
                        continue
                    roles = ordered_declared_roles(element)
                    bindings = [{"name": r["role_name"], "player": source.aliases[r["object_type"]]} for r in roles]
                    spans, row_spans = located_spans(element.get("provenance"), charge)
                    locators = defaultdict(list)
                    for row, span in row_spans:
                        locators[row].append(span)
                    documents = sorted({span["document_sha256"] for span in spans}
                                       | {span["document_sha256"] for _, span in row_spans})
                    for i, sample in enumerate(source.samples(element)):
                        for role in roles:
                            charge("items")
                            player = role["object_type"]
                            key = role["role_name"]
                            if index.kind(player) == "entity" and key in sample:
                                scheme = schemes.get(source.aliases[player])
                                if scheme is not None:
                                    typed = identity_key(sample[key])
                                    observed[scheme, typed].append({
                                        "root": source.sha256, "fact": alias, "row": i, "role": key,
                                        "player": source.aliases[player], "value": sample[key],
                                        "spans": locators[i]})
                    if readonly and not first:
                        continue
                    for field in ("reading", "inverse_reading"):
                        reading = element.get(field)
                        slots = _reading_slots(reading, bindings, field == "inverse_reading")
                        if slots is None:
                            if isinstance(reading, str):
                                unresolved.append({"fact": alias, "direction": field, "reading": reading,
                                                   "reason": "reading does not determine a complete role binding"})
                            continue
                        template, oriented = slots
                        shape = " ".join(normalize("NFC", template).casefold().split())
                        candidate = {"fact": alias, "origin": coord["origin"], "local_id": local, "reading": reading,
                                     "direction": field, "bindings": oriented, "documents": documents, "document_count": len(documents)}
                        buckets[shape].setdefault(alias, []).append(candidate)
        for shape, rows in sorted(buckets.items()):
            if len(rows) < 2 or all(by_alias[a]["origin"] in bundle.pins for a in rows):
                continue
            for _ in pairs("fact", rows):
                pass
            witnesses = [w for a in sorted(rows) for w in rows[a]]
            slots = []
            for i in range(len(witnesses[0]["bindings"])):
                players = {w["bindings"][i]["player"] for w in witnesses}
                common = set.intersection(*(ancestors[p] for p in players))
                nearest = sorted(p for p in common if not any(p != q and p in ancestors.get(q, ()) for q in common))
                slots.append({"position": i, "players": sorted(players), "common_supertypes": nearest,
                              "bindings": [{"fact": w["fact"], "role": w["bindings"][i]["name"],
                                            "direction": w["direction"]} for w in witnesses]})
            emit("qualified-reading", "fact", rows, {"shape": shape, "sources": witnesses, "role_slots": slots,
                                                   "ambiguous_orientation": any(len(v) > 1 for v in rows.values()),
                                                   "document_count": len({d for w in witnesses for d in w["documents"]})})
        mapping_ids = set()
        for mapping in mappings:
            group = preview_mapping(bundle, mapping, charge)
            if group["group_id"] in mapping_ids:
                raise ValueError("duplicate fact mapping with the same target and sources")
            mapping_ids.add(group["group_id"])
            for _ in pairs("fact", group["members"]):
                pass
            groups.append(group)
        ordinary = discover_candidates(_signal_model(bundle, charge),
                                       max_items=max_items - work["items"], max_pairs=max_pairs - work["pairs"],
                                       _compared=compared)
        for counter, used in ordinary["work"].items():
            charge(counter, used)
        for group in ordinary["groups"]:
            if any(by_alias[a]["origin"] not in bundle.pins for a in group["members"]):
                groups.append(group)
        if not ordinary["complete"]:
            raise _Incomplete(ordinary["reason"])
        relations = {}
        for claim, rationale in claims:
            charge("items", 1 + len(claim["members"]) + len(claim["evidence"]))
            interpretation = claim["relation"], claim["members"][0] if claim["relation"] == "subtype" else None
            for pair in pairs("object", claim["members"]):
                if relations.setdefault(pair, interpretation) != interpretation:
                    raise ValueError("inconsistent nomination relations")
            emit("nominated", "object", claim["members"], claim)
            groups[-1]["assessment"] = {**claim, "rationale": rationale}
    except _Incomplete as error:
        reason = str(error)
    else:
        reason = "complete"
    collisions = [{"reference_scheme": scheme[0], "value_type": scheme[1], "value": rows[0]["value"], "witnesses": rows}
                  for (scheme, _), rows in observed.items() if len({r["root"] for r in rows}) > 1]
    return {"schema_version": 2, "subject": bundle.identity, "preparation": bundle.preparation, "origin_table": bundle.table,
            "complete": reason == "complete", "reason": reason, "work": work,
            "groups": sorted(groups, key=lambda g: (-g["score"], g["group_id"])),
            "unresolved_readings": unresolved,
            "document_verification": document_evidence,
            "reference_populations": [{"origin": s.sha256, "declared": s.model.reference_populations,
                                       "facts": {f: s.population.facts.get(f, []) for f in s.reference_owners},
                                       "instances": s.population.instances} for s in bundle.sources if s.reference_owners],
            "source_constraints": [{"origin": s.sha256, "fact_type_constraints": s.attached_constraints,
                                    "global_constraints": s.model.constraints} for s in bundle.sources],
            "key_collisions": sorted(collisions, key=lambda c: canonical_json_bytes(c, exact_numbers=True)),
            **({"inventory": sorted(declarations, key=lambda r: r["alias"]),
                "eligible_nomination_members": {k: sorted(v) for k, v in eligible.items()}} if inventory else {})}
