"""Run the packaged measurement and readiness policies on opaque integer relations."""
from __future__ import annotations

from importlib.resources import as_file, files

from gnd import acceptance, extension_selection
from gnd.datafile import load_model_file
from gnd.population import MAX_POPULATION_BYTES, load_population_bytes

MAX_SELECTED = 10_000


def decide(policy, facts, outputs, budget):
    """Only a complete selection over validated facts can supply a decision."""
    resource = files("gnd").joinpath("policies", policy + ".orm.yaml")
    with as_file(resource) as path:
        model = load_model_file(path)
    data = acceptance._encode({
        "population": {"model": resource.name, "source": "tool-output",
                       "producer": "gnd", "covers": sorted(facts)}, "facts": facts,
    }, MAX_POPULATION_BYTES)
    budget.read(len(data) + len(model.model_dump_json().encode()))
    pop = load_population_bytes(data, source="policy.json", model=model)
    names = extension_selection.extension_request(tuple(outputs), MAX_SELECTED)
    with extension_selection.selected_extensions(names, MAX_SELECTED) as selected:
        budget.check(model, pop)
    if selected.keys() != outputs.keys():
        raise acceptance.Withheld("missing policy result")
    results = {}
    for name, (roles, domain) in outputs.items():
        relation = selected[name]
        if (not isinstance(relation, dict) or relation.get("status") != "complete"
                or relation.get("fact_type") != name or not isinstance(relation.get("rows"), list)):
            raise acceptance.Withheld("incomplete policy result")
        keys = set()
        for row in relation["rows"]:
            if not isinstance(row, dict) or row.keys() != set(roles):
                raise acceptance.Withheld("invalid policy result")
            key = tuple(row[role] for role in roles)
            if not all(type(i) is int for i in key) or key not in domain or key in keys:
                raise acceptance.Withheld("invalid policy result")
            keys.add(key)
        results[name] = keys
    return results


def readiness(outcomes, held):
    required = [{"run": 0, "need": i} for i in range(len(outcomes))]
    facts = {"required": required, "held": [{"run": 0}] if held else [],
             "passing": [row for row, item in zip(required, outcomes, strict=True) if item["outcome"] == "pass"]}
    return bool(decide("readiness", facts, {"ready": (("run",), {(0,)})}, acceptance._Budget())["ready"])


def links(questions, needs):
    """Validate every explicit link, including questions that have no cases."""
    units = {entry["id"]: i for i, entry in enumerate(needs if needs is not None else questions)}
    linked = []
    for i, q in enumerate(questions):
        for name in q["needs"] if needs is not None else [q["id"]]:
            if name not in units:
                raise ValueError("undeclared need")
            linked.append({"unit": units[name], "question": i})
    return len(units), linked


def credits(gold, found, questions, answers, units, linked, budget):
    """Enumerate each side independently. Identical descriptions share an ID and
    the j-th occurrence on either side has ordinal j. No pairing search is needed.
    """
    descriptions, sources, measures, rows = {}, {}, {}, {}

    def instances(side):
        occurrences = {}
        for description in side.descriptions:
            number = descriptions.setdefault(description, len(descriptions))
            ordinal = occurrences.get(number, 0)
            occurrences[number] = ordinal + 1
            yield {"description": number, "ordinal": ordinal}

    def source(key):
        return sources.setdefault(key, len(sources))

    if any("wanted" not in result for result in answers):
        raise acceptance.Withheld("incomplete case evidence")
    # Reserve all evidence rows before constructing the native population.
    budget.rows(len(gold.descriptions) + len(found.descriptions) + len(gold.by_source)
                + sum(map(len, found.by_source.values())) + len(answers)
                + sum(len(r["wanted"]) + len(r["returned"]) for r in answers))
    facts = {"expected": list(instances(gold)), "extracted": list(instances(found)),
             "caption": [{"source": source(key)} for key in gold.by_source],
             "observed": [{"source": source(key), "measure": measures.setdefault(value, len(measures))}
                          for key, values in found.by_source.items() for value in values],
             "linked": linked, "exercises": [], "wanted": [], "returned": []}
    numbers = {q["id"]: i for i, q in enumerate(questions)}
    for trial, result in enumerate(answers):
        facts["exercises"].append({"trial": trial, "question": numbers[result["question"]]})
        for name in ("wanted", "returned"):
            for row in result[name]:
                facts[name].append({"trial": trial, "answer": rows.setdefault(row, len(rows))})

    budget.charge(sum(map(len, facts.values())))
    trials = {(i,) for i in range(len(answers))}
    selected = decide("scoring", facts, {
        "matched": (("description", "ordinal"), {(r["description"], r["ordinal"]) for r in facts["expected"]}),
        "single": (("source",), {(r["source"],) for r in facts["caption"]}),
        "correct": (("trial",), trials), "nonempty": (("trial",), trials),
        "rejoined": (("unit",), {(i,) for i in range(units)}),
    }, budget)
    budget.rows(sum(map(len, selected.values())))
    return {"expected_instances": len(gold.descriptions), "extracted_instances": len(found.descriptions),
            "instances_right": len(selected["matched"]), "source_units": len(gold.by_source),
            "source_units_on_one_value": len(selected["single"]), "needs": units,
            "needs_that_rejoin": len(selected["rejoined"]), "cases": len(answers),
            "cases_right": len(selected["correct"]), "cases_with_rows": len(selected["nonempty"])}
