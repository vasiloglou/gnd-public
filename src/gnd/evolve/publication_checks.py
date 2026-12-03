"""Validate and render a candidate, then recover each source through its target bindings."""

from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from gnd import input_policy
from gnd.address import positional_constraint_ref
from gnd.artifacts import canonical_json_bytes
from gnd.checker import check, structured_extension_view
from gnd.evolve.consolidation_inputs import digest
from gnd.evolve.nominations import read_input
from gnd.evolve.population_check import _sample_identity
from gnd.evolve.publication_rules import translate_carried_derivation, widened_population_scopes
from gnd.model import (
    _composed_view,
    bind_population,
    included_rows,
    unattended_span_coverage,
    unattended_span_issues,
)
from gnd.model._includes import CapturedFiles
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles, reference_fact_ids
from gnd.model_verbalization import render_model_verbalization
from gnd.population import load_population_bytes
from gnd.universe import _scope_fact_types, constraint_role_refs, instances_of, universe_types
from gnd.values import identity_key
from gnd.verbalize import description_lines, neutralize_text
from gnd.verbalize_population import render_witness, verbalize_population


def _population(model, facts, instances=None, *, covers=None):
    header = {
        "model": "model.orm.json",
        "source": "tool-output",
        "covers": sorted(facts if covers is None else covers),
    }
    if model.model_id is not None:
        header["model_id"] = model.model_id
    raw = canonical_json_bytes(
        {"population": header, "facts": facts, "instances": instances or {}}, exact_numbers=True
    )
    return load_population_bytes(raw, source="population.json", model=model), raw


def _destination_coverage(builder, facts):
    """A projection is complete only if every contributing source relation is covered."""
    covered = set(facts)
    incomplete = set()
    for mapping in builder.audit:
        if "lifted_fact" in mapping:
            target = mapping["lifted_fact"]
            covered.add(target)
            if mapping.get("uncovered_sources"):
                incomplete.add(target)
        for binding in mapping.get("source_bindings", []):
            origin = binding["origin"]
            targets = {mapping["target"]}
            for role in binding["role_mappings"]:
                if role["disposition"] == "drop":
                    continue
                name = role["target"]
                if role["disposition"] == "qualifier":
                    targets.add(mapping["qualifier_facts"][name])
                player = builder.names[role["player"]]
                if player != mapping["target_players"][name]:
                    membership = builder.membership_facts.get((origin, player))
                    if membership:
                        targets.add(membership)
            covered.update(targets)
            local = builder.coords[binding["fact"]]["local_id"]
            if local not in builder.sources[origin].population.covers:
                incomplete.update(targets)
    return covered - incomplete


def _measure(model, population, builder):
    report = check(model, population)
    verdicts = [v.model_dump(mode="json") for v in report.verdicts]
    index = ModelIndex.for_model(model)
    by_ref = {ref: (rule, host) for ref, rule, host in index.iter_constraints_shared()}
    # The ordinary snapshot reports an empty host relation as vacuous. A
    # covered source projection can still contain individuals of its player.
    for verdict in verdicts:
        if verdict["verdict"] != "vacuous":
            continue
        rule, host = by_ref[verdict["constraint_ref"]]
        if rule["type"] == "mandatory":
            roles = [(host["id"], rule["role"])]
        elif rule["type"] == "mandatory-disjunctive" or (
            rule["type"] == "exclusive-or" and all(len(seq) == 1 for seq in rule["role_seqs"])
        ):
            roles = [(ref["fact_type"], ref["role"]) for ref in constraint_role_refs(rule)]
        else:
            continue
        if any(fact not in population.covers for fact, _ in roles):
            continue
        players = {index.role_object_type(fact, role) for fact, role in roles}
        if len(players) != 1:
            continue
        known = instances_of(players.pop(), model, population)
        present = {
            identity_key(row[role])
            for fact, role in roles
            for row in population.facts.get(fact, [])
        }
        missing = sorted(
            (key for key in known if identity_key(key) not in present), key=identity_key
        )
        if missing:
            verdict["ordinary_verdict"] = "vacuous"
            verdict["verdict"] = "fail" if verdict["modality"] == "alethic" else "warning"
            verdict["offending_facts"] = missing
            verdict["witness"] = missing
            verdict["message"] = (
                "Known individuals lack a mandatory role in the complete projected population."
            )
    for verdict in verdicts:
        if missing_sources := builder.uncovered_rule_sources.get(verdict["constraint_ref"]):
            verdict.update(
                ordinary_verdict=verdict["verdict"],
                verdict="unchecked",
                message="A source required by this rule did not declare its population.",
                uncovered_sources=missing_sources,
                offending_facts=[],
            )
            verdict.pop("witness", None)
        if verdict["verdict"] in ("warning", "fail", "unchecked"):
            rule, host = by_ref[verdict["constraint_ref"]]
            scoped = set(_scope_fact_types(rule, rule["type"], model, host))
            offending = {digest(row) for row in verdict.get("offending_facts", [])}
            missing = {identity_key(v) for v in verdict.get("witness", [])}
            coords = set()
            if rule["type"] == "value":
                if ref := rule.get("role_ref"):
                    roles = [(ref["fact_type"], ref["role"])]
                else:
                    types = universe_types(rule["object_type"], model)
                    roles = [
                        (fact["id"], role["role_name"])
                        for fact in index.iter_fact_types_shared()
                        for role in ordered_declared_roles(fact)
                        if role["object_type"] in types
                    ]
                values = {identity_key(v) for v in verdict["offending_facts"]}
                for fact, role in roles:
                    for number, row, _ in builder.rows.get(fact, {}).values():
                        if role in row and identity_key(row[role]) in values:
                            coords.update(builder.row_origins[fact, number])
            else:
                for fact, entries in builder.rows.items():
                    for number, row, _ in entries.values():
                        if (fact in scoped and digest(row) in offending) or (
                            missing and any(identity_key(v) in missing for v in row.values())
                        ):
                            coords.update(builder.row_origins[fact, number])
            verdict["source_witnesses"] = [
                o for coord in sorted(coords) for o in builder.locations[coord]
            ]

    # The checker evaluates the entire candidate first. Keep all scope trials,
    # even when an earlier rule already has a counterexample.
    widened = widened_population_scopes(builder, model)
    scopes = dict(widened)
    for entry in builder.audit:
        if "lifted_fact" in entry:
            ref = positional_constraint_ref(entry["lifted_fact"], 0)
            scope = scopes.setdefault(ref, {})
            scope["reviewed_lift"] = entry["source_constraints"]
            if "uncovered_sources" in entry:
                scope["uncovered_sources"] = entry["uncovered_sources"]
    measured = {v["constraint_ref"]: v for v in verdicts}
    trials = []
    for ref, scope in scopes.items():
        result = measured.get(ref)
        if result is None:
            result = {
                "constraint_ref": ref,
                "verdict": "unchecked",
                "message": "No checker verdict.",
            }
        trials.append({**scope, **result})
        # Successful previews and receipts identify the same reviewed trial.
        result.update(scope)
    failures = [
        v
        for v in verdicts
        if v["modality"] == "alethic" and v["verdict"] not in ("pass", "vacuous")
    ]
    if widened or failures or any(v["verdict"] not in ("pass", "warning") for v in trials):
        if not scopes:
            first = failures[0]
            detail = {
                "constraint": first["constraint_ref"],
                "verdict": first["verdict"],
                "witness": first.get("offending_facts") or first.get("witness"),
                "source_witnesses": first["source_witnesses"],
            }
            raise ValueError(
                "destination constraint refuses publication: "
                + canonical_json_bytes(detail, exact_numbers=True).decode().strip()
            )
        detail = {"widenings": trials, "failures": failures}
        reason = (
            "cannot preserve source scope"
            if widened
            else "destination constraint refuses publication"
        )
        raise ValueError(
            reason
            + "; merged-population trials: "
            + canonical_json_bytes(detail, exact_numbers=True).decode().strip()
        )
    return verdicts


def _views(builder, model, files, facts):
    scoped = defaultdict(dict)
    for occurrence in builder.occurrences:
        origin, local, index = occurrence["origin"], occurrence["fact"], occurrence["row"]
        values = {}
        for b in occurrence["bindings"]:
            target = facts[b["target_fact"]][b["target_row"]]
            if b.get("result_role") and target[b["result_role"]] != occurrence["result"]:
                raise ValueError("source qualifier has a different result identity")
            value = target[b["target_role"]]
            if (membership := b.get("source_membership")) and identity_key(
                facts[membership["fact"]][membership["row"]]["member"]
            ) != identity_key(value):
                raise ValueError("source type membership differs from the target role")
            if b.get("identity"):
                entry = builder.identities.records[b["identity"]]
                if entry["origin"] != origin or identity_key(value) != identity_key(
                    entry["target_value"]
                ):
                    raise ValueError("source identity does not agree with its target occurrence")
                value = entry["source_value"]
            values[b["source_role"]] = value
        source = builder.sources[origin]
        original = source.samples(builder.bundle.declarations[source.aliases[local]])[index]
        lost = {e["role"] for e in occurrence["drops"]}
        if set(original) - lost != values.keys() or any(
            identity_key(v) != identity_key(original[k]) for k, v in values.items()
        ):
            raise ValueError("published role projection differs from the source")
        scoped[origin][local, index] = values
    for source in builder.bundle.sources:
        projected = defaultdict(list)
        for (local, _), row in sorted(scoped[source.sha256].items()):
            projected[local].append(row)
        slot = "views/" + source.sha256 + "/"
        files[slot + "projections.json"] = canonical_json_bytes(projected, exact_numbers=True)
        files[slot + "model.txt"] = render_model_verbalization(source.model).encode()
        if source.model.deontic_notes:
            origins = {entry.composed_address: entry for entry in source.model._provenance}
            owners = {f"includes[{pin.id}]": pin.sha256 for pin in source.model._included}
            owners["model"] = source.sha256
            notes = []
            for i, note in enumerate(source.model.deontic_notes):
                address = f"$.deontic_notes[{i}]"
                entry = origins.get(address)
                notes.append(
                    {
                        "owner_sha256": owners[entry.origin] if entry else source.sha256,
                        "address": entry.original_address if entry else address,
                        "note": note.model_dump(exclude_unset=True),
                    }
                )
            files[slot + "deontic-notes.json"] = canonical_json_bytes(notes)
        losses = [o for o in builder.occurrences if o["origin"] == source.sha256 and o["drops"]]
        if losses:
            files[slot + "approved-losses.json"] = canonical_json_bytes(losses, exact_numbers=True)
        lost_rows = {(o["fact"], o["row"]) for o in losses}
        unique = defaultdict(dict)
        supplements = []
        for (local, number), row in sorted(scoped[source.sha256].items()):
            if (local, number) in lost_rows:
                occurrence = next(o for o in losses if (o["fact"], o["row"]) == (local, number))
                targets = sorted(
                    {(b["target_fact"], b["target_row"]) for b in occurrence["bindings"]}
                )
                for target, target_row in targets:
                    supplements.append(
                        {
                            "source_fact": local,
                            "source_row": number,
                            "target_fact": target,
                            "sentence": render_witness(
                                model,
                                target,
                                facts[target][target_row],
                                unredacted=True,
                            ),
                        }
                    )
            elif local in source.reference_owners:
                supplements.append(
                    {
                        "source_fact": local,
                        "source_row": number,
                        "reference": source.reference_owners[local]["sha256"],
                        "sentence": render_witness(source.model, local, row, unredacted=True),
                    }
                )
            else:
                unique[local][tuple(sorted((k, identity_key(v)) for k, v in row.items()))] = row
        population, _ = _population(
            source.model, {k: list(rows.values()) for k, rows in unique.items()}
        )
        rendered = list(verbalize_population(source.model, population, unredacted=True))
        files[slot + "population.json"] = canonical_json_bytes(
            rendered + supplements, exact_numbers=True
        )


def _render_publication_model(model, builder, source=None):
    """Include reviewed definitions with their original source and declaration."""
    lines = []
    for group in builder.audit:
        definitions = group.get("equivalent_source_types", [])
        for definition in definitions:
            coord = builder.coords[definition["alias"]]
            if source is not None and coord["origin"] != source.sha256:
                continue
            fields = description_lines(definition["description"])
            detail = " ".join(f"{label}: '{value}'." for label, value in fields)
            name = neutralize_text(definition["name"])
            target = neutralize_text(group["target"])
            lines.append(
                f"Shared type '{target}', source {coord['origin']}, declaration '{name}': "
                + (detail or "No source description supplied.")
            )
    rendered = render_model_verbalization(model)
    if lines:
        rendered += "\nSource definitions\n" + "\n".join(lines) + "\n"
    return rendered.encode()


def _publication_pins(document, files):
    if document.get("version") == 6 and document.get("includes"):
        return CapturedFiles(files, by_digest=False)
    return {p["id"]: files[p["path"]] for p in document.get("includes", [])}


def _published_schema(builder, source, model, document, files, attributions, directory):
    """Render the destination vocabulary and observations attributable to one root."""
    view = deepcopy(document)
    index = ModelIndex.for_model(model)
    selected = {
        builder.scoped_facts.get((source.sha256, alias), builder.names[alias])
        for alias in source.aliases.values()
    }
    selected.update(
        f for (origin, _), f in builder.membership_facts.items() if origin == source.sha256
    )
    rule_digests = {
        r["published_rule_sha256"]
        for r in builder.rule_origins
        if r["origin"] == source.sha256 and "published_rule_sha256" in r
    }
    for mapping in builder.audit:
        relevant = [r for r in mapping.get("source_bindings", []) if r["origin"] == source.sha256]
        if relevant:
            selected.add(mapping["target"])
            selected.update(
                mapping["qualifier_facts"][b["target"]]
                for r in relevant
                for b in r["role_mappings"]
                if b["disposition"] == "qualifier"
            )
        if any(r["fact"] in source.aliases.values() for r in mapping.get("source_constraints", [])):
            selected.add(mapping["lifted_fact"])
    selected_facts = [
        f for f in index.iter_fact_types() if f["id"] in selected and f["id"] in builder.facts
    ]
    view["fact_types"] = selected_facts
    for fact in selected_facts:
        if "sample_population" not in fact:
            continue
        samples, spans = [], []
        for i, row in enumerate(fact["sample_population"]):
            witnesses = [o for o in attributions[fact["id"], i] if o["origin"] == source.sha256]
            if witnesses:
                physical = sorted(
                    (o["span"] for o in witnesses if o.get("span")),
                    key=lambda s: (s["document_sha256"], s["start"], s["end"], s["excerpt_sha256"]),
                )
                if physical:
                    spans.append({"row": len(samples), "span": physical[0]})
                samples.append(row)
        fact["sample_population"] = samples
        if "provenance" in fact:
            fact["provenance"].pop("sample_spans", None)
            if spans:
                fact["provenance"]["sample_spans"] = spans
    needed = {
        r["object_type"] for f in selected_facts for r in ordered_declared_roles(f)
    } | selected
    originals = {o["id"]: o for o in view["object_types"]}
    pending = list(needed.intersection(originals))
    while pending:
        obj = originals[pending.pop()]
        parents = set(obj.get("subtype_of", []))
        if key := obj.get("reference", {}).get("value_type"):
            parents.add(key)
        pending.extend((parents - needed).intersection(originals))
        needed.update(parents)
    view["object_types"] = [obj for key, obj in originals.items() if key in needed]
    if "constraints" in view:
        view["constraints"] = [r for r in view["constraints"] if digest(r) in rule_digests]
    if "reference_populations" in view:
        view["reference_populations"] = [
            r for r in view["reference_populations"] if set(reference_fact_ids(r)) <= selected
        ]
        if not view["reference_populations"]:
            del view["reference_populations"]
    pins = _publication_pins(document, files)
    model = _composed_view(
        canonical_json_bytes(view, exact_numbers=True),
        source=directory / "model.orm.json",
        root=directory,
        historical=pins or None,
        bind_references=False,
    )
    return _render_publication_model(model, builder, source)


def _verify_carried_derivations(builder, files, index, model, population):
    aliases = input_policy.loads(files["origin-table.json"])["aliases"]
    extension = None
    for source in builder.bundle.sources:
        owned = {
            local: aliases[alias]
            for local, alias in source.aliases.items()
            if alias in builder.wholly_carried
        }
        inverse = {target: local for local, target in owned.items()}
        for original in source.index.iter_fact_types_shared():
            local = original["id"]
            rule = original.get("derivation_rule")
            if rule is None or local not in owned:
                continue
            target = owned[local]
            published = index.fact_type(target)
            try:
                recovered = translate_carried_derivation(
                    published["derivation_rule"], inverse.__getitem__
                )
                deps = [inverse[dep] for dep in published.get("depends_on", [])]
            except (KeyError, TypeError, AttributeError) as exc:
                raise ValueError(f"cannot recover derived fact {local} from {target}") from exc
            if digest(recovered) != digest(rule) or deps != original.get("depends_on", []):
                raise ValueError(f"recovered derivation differs for {local} in {target}")
            samples = source.samples(original)
            if samples:
                if extension is None:
                    extension = structured_extension_view(model, population)
                if unavailable := extension.unavailable.get(target):
                    raise ValueError(
                        f"cannot verify derived sample for {local} in {target}: "
                        f"relation unavailable ({unavailable.reason})"
                    )
                expected = {_sample_identity(row) for row in extension.facts.get(target, ())}
                if any(_sample_identity(row) not in expected for row in samples):
                    raise ValueError(
                        f"derived sample for {local} lacks a computed answer in {target}"
                    )


def validate_destination(builder, files, document_paths, directory):
    raw = files["model.orm.json"]
    doc = input_policy.loads(raw)
    pins = _publication_pins(doc, files)
    if doc.get("reference_populations"):
        with TemporaryDirectory(dir=directory) as temp:
            root = Path(temp)
            (root / "references").mkdir()
            for ref in doc["reference_populations"]:
                (root / ref["path"]).write_bytes(files[ref["path"]])
            model = _composed_view(
                raw, source=root / "model.orm.json", root=root, historical=pins or None
            )
    else:
        model = _composed_view(
            raw, source=directory / "model.orm.json", root=directory, historical=pins or None
        )
    if builder.unattended:
        documents = {}
        for path in document_paths:
            data, stamp = read_input(path, input_policy.MAX_BYTES)
            documents[stamp.sha256] = data
        composed = model.model_dump(exclude={"warnings"})
        included = included_rows(composed, model._provenance)
        issues = unattended_span_issues(composed, documents, included=included)
        coverage = unattended_span_coverage(composed, documents, included=included)
        if issues or coverage is None or coverage.unchecked:
            raise ValueError("destination needs valid passages and all source documents")
    index = ModelIndex.for_model(model)
    facts = {
        f["id"]: f["sample_population"]
        for f in index.iter_fact_types_shared()
        if "sample_population" in f
    }
    population, raw_pop = _population(model, facts, covers=_destination_coverage(builder, facts))
    bound = (
        bind_population(model, population, references=model._references)
        if model.reference_populations
        else None
    )
    effective = bound.combined if bound else population
    _verify_carried_derivations(builder, files, index, model, effective)
    results = _measure(model, effective, builder)
    files["population.json"] = raw_pop
    files["constraints.json"] = canonical_json_bytes(results, exact_numbers=True)
    files["verbalization/model.txt"] = _render_publication_model(model, builder)
    rendered = list(verbalize_population(model, population, unredacted=True))
    target_rows = population.facts
    if bound:
        target_rows = bound.combined.facts
        for fact, owner in bound.references._owners:
            for i, row in enumerate(target_rows.get(fact, [])):
                rendered.append(
                    {
                        "fact_ref": {"fact_type": fact, "index": i},
                        "reference": owner,
                        "sentence": render_witness(model, fact, row, unredacted=True),
                    }
                )
    files["verbalization/population.json"] = canonical_json_bytes(rendered, exact_numbers=True)
    attributions = defaultdict(list)
    for fact, rows in target_rows.items():
        for i, row in enumerate(rows):
            coords = builder.row_origins.get((fact, i))
            if not coords:
                # Immutable seed facts can also appear directly through their
                # original included model. Check the actual row at its index.
                for pin in builder.bundle.seed_sources.values():
                    original = pin.index.fact_type(fact)
                    if (
                        original
                        and (not pin.model._included or any(o.element_id == fact and o.origin == "model"
                                                           for o in pin.model._provenance))
                        and i < len(pin.samples(original))
                        and pin.samples(original)[i] == row
                    ):
                        attributions[fact, i].append(
                            {"origin": pin.sha256, "fact": fact, "row": i, "included": True}
                        )
                if not attributions[fact, i]:
                    raise ValueError("published target row lacks a source occurrence")
                continue
            for coord in sorted(coords):
                for occurrence in builder.locations[coord]:
                    attributions[fact, i].append(
                        {k: occurrence[k] for k in ("origin", "fact", "row", "span_index", "span")}
                    )
            if not attributions[fact, i]:
                raise ValueError("target attribution names an absent source row")
    files["verbalization/attributions.json"] = canonical_json_bytes(
        [
            {"target_fact": k[0], "target_row": k[1], "source_occurrences": v}
            for k, v in sorted(attributions.items())
        ]
    )
    _views(builder, model, files, target_rows)
    for source in builder.bundle.sources:
        files["views/" + source.sha256 + "/published-model.txt"] = _published_schema(
            builder, source, model, doc, files, attributions, directory
        )
    return results
