"""Validate and render a candidate, then recover each source through its target bindings."""

from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from gnd import input_policy
from gnd.artifacts import canonical_json_bytes
from gnd.checker import check
from gnd.evolve.nominations import read_input
from gnd.model import (
    _composed_view,
    bind_population,
    included_rows,
    unattended_span_coverage,
    unattended_span_issues,
)
from gnd.model_index import ModelIndex
from gnd.model_verbalization import render_model_verbalization
from gnd.population import load_population_bytes
from gnd.universe import instances_of
from gnd.values import identity_key
from gnd.verbalize_population import render_witness, verbalize_population


def _population(model, facts, instances=None):
    header = {"model": "model.orm.json", "source": "tool-output", "covers": sorted(facts)}
    if model.model_id is not None:
        header["model_id"] = model.model_id
    raw = canonical_json_bytes(
        {"population": header, "facts": facts, "instances": instances or {}}, exact_numbers=True
    )
    return load_population_bytes(raw, source="population.json", model=model), raw


def _measure(model, population, origins):
    report = check(model, population)
    verdicts = [v.model_dump(mode="json") for v in report.verdicts]
    index = ModelIndex.for_model(model)
    by_ref = {ref: (rule, host) for ref, rule, host in index.iter_constraints_shared()}
    # The ordinary snapshot reports an empty host relation as vacuous. A
    # covered source projection can still contain individuals of its player.
    for verdict in verdicts:
        if verdict["constraint_type"] != "mandatory" or verdict["verdict"] != "vacuous":
            continue
        rule, host = by_ref[verdict["constraint_ref"]]
        role = rule["role"]
        player = index.role_object_type(host["id"], role)
        known = instances_of(player, model, population)
        present = {identity_key(row[role]) for row in population.facts.get(host["id"], [])}
        missing = sorted(
            (key for key in known if identity_key(key) not in present), key=identity_key
        )
        if missing:
            verdict["ordinary_verdict"] = "vacuous"
            verdict["verdict"] = "fail" if verdict["modality"] == "alethic" else "warning"
            verdict["witness"] = missing
            verdict["message"] = (
                "Known individuals lack a mandatory role in the complete projected population."
            )
    for verdict in verdicts:
        if verdict["modality"] == "alethic" and verdict["verdict"] in ("unchecked", "fail"):
            detail = {
                "constraint": verdict["constraint_ref"],
                "verdict": verdict["verdict"],
                "witness": verdict.get("witness"),
                "source_witnesses": origins,
            }
            raise ValueError(
                "destination constraint refuses publication: "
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


def validate_destination(builder, files, document_paths, directory):
    raw = files["model.orm.json"]
    doc = input_policy.loads(raw)
    pins = {p["id"]: files[p["path"]] for p in doc.get("includes", [])}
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
    population, raw_pop = _population(model, facts)
    origins = [
        {k: v for k, v in o.items() if k in {"origin", "fact", "row", "span"}}
        for o in builder.occurrences
    ]
    results = _measure(model, population, origins)
    files["population.json"] = raw_pop
    files["constraints.json"] = canonical_json_bytes(results, exact_numbers=True)
    files["verbalization/model.txt"] = render_model_verbalization(model).encode()
    rendered = list(verbalize_population(model, population, unredacted=True))
    target_rows = population.facts
    if model.reference_populations:
        bound = bind_population(model, population, references=model._references)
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
    for occurrence in builder.occurrences:
        targets = {(b["target_fact"], b["target_row"]) for b in occurrence["bindings"]}
        for fact, row in sorted(targets):
            attributions[fact, row].append(
                {k: occurrence[k] for k in ("origin", "fact", "row", "span_index", "span")}
            )
    files["verbalization/attributions.json"] = canonical_json_bytes(
        [
            {"target_fact": k[0], "target_row": k[1], "source_occurrences": v}
            for k, v in sorted(attributions.items())
        ]
    )
    _views(builder, model, files, target_rows)
    return results
