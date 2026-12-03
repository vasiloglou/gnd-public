"""Source-scoped derivations through a reviewed consolidation and later populations."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
from ruamel.yaml import YAML
from test_consolidation_publication import approve_and_publish, driver, reviewed_key_args
from test_cross_model_consolidation import finder

from gnd.checker import structured_extension_view
from gnd.evolve.consolidation_inputs import load_bundle
from gnd.evolve.publication_checks import validate_destination
from gnd.evolve.publication_model import Destination
from gnd.model import load_model
from gnd.population import load_population_bytes

ORACLE = (
    Path(__file__).resolve().parents[1]
    / ".gnd-planning/milestones/authored-model-consolidation/evidence/AC3/rate.orm.yaml"
)


def roots(tmp_path, suffix="json", *, equal=False, damage=None):
    inputs = []
    for name, numerator, parts in (("A", 6, [2]), ("B", 12 if equal else 8, [1, 3])):
        model = YAML(typ="safe").load(ORACLE)
        model["model_id"] = name
        model["object_types"][0].update(
            kind="entity", reference={"mode": "popular", "value_type": "sample"}
        )
        del model["object_types"][0]["primitive"]
        facts = {fact["id"]: fact for fact in model["fact_types"]}
        facts["part"]["sample_population"] = [
            {"group": "shared", "sample": str(i), "value": v} for i, v in enumerate(parts)
        ]
        facts["numerator"]["sample_population"] = [{"group": "shared", "n": numerator}]
        rate = numerator / sum(parts)
        facts["rate"]["sample_population"] = [{"group": "shared", "rate": rate}]
        facts["rate"]["depends_on"] = ["numerator", "denominator"]
        unary = {
            "roles": [{"role_name": "group", "object_type": "group_key"}],
            "reading": "{Group} meets the criterion",
        }
        model["fact_types"].extend(
            [
                {
                    **unary,
                    "id": "blocked",
                    "sample_population": [{"group": "shared"}] if name == "B" else [],
                },
                {
                    **deepcopy(unary),
                    "id": "qualified",
                    "derivation": "derived",
                    "derivation_rule": {
                        "body": [{"fact_type": "rate", "bind": {"group": "$g", "rate": "$r"}}],
                        "negate": [{"fact_type": "blocked", "bind": {"group": "$g"}}],
                        "where": [{"operator": ">", "left": "$r", "right": 2}],
                        "head": {"group": "$g"},
                    },
                },
            ]
        )
        # B uses the same local id for an assertion that A derives.
        overlap = {**deepcopy(unary), "id": "overlap"}
        if name == "A":
            overlap.update(
                derivation="derived",
                derivation_rule={
                    "clauses": [
                        {
                            "body": [
                                {"fact_type": "numerator", "bind": {"group": "$g", "n": "$n"}},
                                {"fact_type": "denominator", "bind": {"group": "$g", "d": "$d"}},
                            ],
                            "where": [{"operator": ">", "left": "$n", "right": "$d"}],
                        }
                    ],
                    "head": {"group": "$g"},
                },
            )
        else:
            overlap["sample_population"] = []
        model["fact_types"].append(overlap)
        # The explicit domain contributes groups even when there is no matching part.
        domain = {**deepcopy(unary), "id": "catalogue", "sample_population": [{"group": "shared"}]}
        counter = deepcopy(facts["denominator"])
        counter["id"] = "counted"
        counter["derivation_rule"]["aggregate"].update(
            fn="count", domain={"fact_type": "catalogue", "bind": {"group": "$g"}}
        )
        model["fact_types"].extend([domain, counter])
        if name == "A":
            model["fact_types"].append(
                {
                    **deepcopy(unary),
                    "id": "seen",
                    "derivation": "derived",
                    "derivation_rule": {
                        "clauses": [
                            {
                                "body": [
                                    {
                                        "fact_type": "part",
                                        "bind": {"group": "$g", "sample": "part", "value": "$v"},
                                    }
                                ],
                                "head": {"group": "$g"},
                            },
                            {
                                "body": [{"fact_type": "catalogue", "bind": {"group": "$g"}}],
                                "head": {"group": "$g"},
                            },
                        ]
                    },
                }
            )
        if damage and name == "A":
            damage(model, facts)
        path = tmp_path / f"{name}.{suffix}"
        if suffix == "yaml":
            YAML().dump(model, path)
        else:
            path.write_text(json.dumps(model))
        inputs.append(path)
    return inputs


def reviewed(tmp_path, capsys, inputs):
    args = reviewed_key_args(tmp_path, capsys, inputs, ("sample", "group_key"))
    bundle = load_bundle(inputs)
    choices = json.loads(args[-1].read_bytes())
    endpoints = [
        {"origin": s.sha256, "fact": s.aliases["numerator"], "row": 0, "role": "group"}
        for s in bundle.sources
    ]
    choices["identity_pairs"] = [
        {"left": endpoints[0], "right": endpoints[1], "rationale": "Same group."}
    ]
    args[-1].write_text(json.dumps(choices))
    return args, bundle


@pytest.mark.parametrize(("suffix", "equal"), [("yaml", False), ("json", True)])
def test_rate_publication(tmp_path, capsys, suffix, equal):
    inputs = roots(tmp_path, suffix, equal=equal)
    args, bundle = reviewed(tmp_path, capsys, inputs)
    out = tmp_path / "out"
    driver(capsys, *inputs, "--review-dir", tmp_path / "empty")
    assert "reviewed" in driver(
        capsys,
        *inputs,
        "--review-dir",
        tmp_path / "empty",
        "--destination",
        out,
        "--preview",
        expected=3,
    )
    assert not out.exists()
    choices = json.loads(args[-1].read_bytes())
    args[-1].write_text(json.dumps({**choices, "identity_pairs": []}))
    assert "identity approval" in driver(
        capsys, *args, "--destination", out, "--preview", expected=3
    )
    args[-1].write_text(json.dumps(choices))
    approve_and_publish(capsys, args, out, tmp_path)
    aliases = json.loads((out / "origin-table.json").read_bytes())["aliases"]
    doc = json.loads((out / "population.json").read_bytes())
    model = load_model(out / "model.orm.json")
    by_source = {
        s.model.model_id: {k: aliases[a] for k, a in s.aliases.items()} for s in bundle.sources
    }
    for s in bundle.sources:
        projection = json.loads((out / "views" / s.sha256 / "projections.json").read_bytes())
        assert projection["rate"] == s.index.fact_type("rate")["sample_population"]
        assert (
            hashlib.sha256((tmp_path / f"{s.model.model_id}.{suffix}").read_bytes()).hexdigest()
            == s.sha256
        )
    a, b = by_source["A"], by_source["B"]

    def view():
        pop = load_population_bytes(json.dumps(doc).encode(), source="probe.json", model=model)
        return structured_extension_view(model, pop)

    for changed in (False, True):
        if changed:
            doc["facts"][a["numerator"]][0]["n"] = 2
        ext = view()
        assert [r["rate"] for r in ext.facts[a["rate"]]] == [1 if changed else 3]
        assert [r["rate"] for r in ext.facts[b["rate"]]] == [3 if equal else 2]
        assert list(ext.facts[a["qualified"]]) == ([] if changed else [{"group": "shared"}])
        assert not ext.facts[b["qualified"]]
        assert list(ext.facts[a["overlap"]]) == ([] if changed else [{"group": "shared"}])
        for source in bundle.sources:
            translated = by_source[source.model.model_id]
            source_facts = {
                f["id"]: deepcopy(f["sample_population"])
                for f in source.index.iter_fact_types_shared()
                if "sample_population" in f
            }
            if changed and source.model.model_id == "A":
                source_facts["numerator"][0]["n"] = 2
            standalone = load_population_bytes(
                json.dumps(
                    {
                        "population": {
                            "source": "fixture",
                            "model": "source.json",
                            "covers": list(source_facts),
                        },
                        "facts": source_facts,
                    }
                ).encode(),
                source="probe.json",
                model=source.model,
            )
            original = structured_extension_view(source.model, standalone)
            for local, rows in original.facts.items():
                assert list(ext.facts[translated[local]]) == list(rows)
    doc["facts"][a["part"]] = []
    assert not view().facts[a["rate"]]
    assert list(view().facts[a["counted"]]) == [{"group": "shared", "d": 0}]
    doc["facts"][a["part"]] = [{"group": "shared", "sample": "0", "value": 0}]
    assert view().unavailable[a["rate"]].reason == "term:div-zero"


def test_builder_and_recovery_before_install(tmp_path):
    inputs = roots(tmp_path)
    bundle = load_bundle(inputs)
    builder = Destination(
        bundle, {"identity_pairs": [], "same_results": [], "lift_constraints": []}
    )
    files = builder.build([])
    validate_destination(builder, files, [], tmp_path)
    doc = json.loads(files["model.orm.json"])
    rate = next(f for f in doc["fact_types"] if f.get("depends_on"))
    # Changing rounding precision preserves the observed integral answer.
    rate["derivation_rule"]["head"]["rate"]["args"][1] = 3
    files["model.orm.json"] = json.dumps(doc).encode()
    with pytest.raises(ValueError, match="recovered derivation differs"):
        validate_destination(builder, files, [], tmp_path)


@pytest.mark.parametrize(
    ("damage", "diagnostic"),
    [
        (lambda m, f: f["rate"]["sample_population"][0].update(rate=8), "lacks a computed answer"),
        (
            lambda m, f: next(row for row in m["fact_types"] if row["id"] == "qualified").update(
                derivation_rule="A human assesses qualification."
            ),
            "opaque derivation",
        ),
    ],
)
def test_refuses_bad_derivation(tmp_path, capsys, damage, diagnostic):
    inputs = roots(tmp_path, damage=damage)
    args, _ = reviewed(tmp_path, capsys, inputs)
    out = tmp_path / "out"
    assert diagnostic in driver(capsys, *args, "--destination", out, "--preview", expected=3)
    assert not out.exists()


def test_mapped_dependency_refuses_preview(tmp_path, capsys):
    from test_cross_model_consolidation import make_mapping, simple_sources

    inputs = simple_sources(tmp_path)
    other = json.loads(inputs[1].read_bytes())
    for fact in other["fact_types"]:
        for row in fact["sample_population"]:
            for role in row:
                row[role] += "-B"
    inputs[1].write_text(json.dumps(other))
    src = json.loads(inputs[0].read_bytes())
    base = next(f for f in src["fact_types"] if f["id"] == "authored")
    src["fact_types"].append(
        {
            **base,
            "id": "credited",
            "derivation": "derived",
            "derivation_rule": {
                "head": {"author": "$a", "work": "$w"},
                "body": [{"fact_type": "authored", "bind": {"author": "$a", "work": "$w"}}],
            },
        }
    )
    inputs[0].write_text(json.dumps(src))
    mapping = make_mapping(tmp_path / "mapping.json", inputs)
    args = reviewed_key_args(tmp_path, capsys, inputs, ("name",), mapping=mapping)
    error = driver(capsys, *args, "--destination", tmp_path / "out", "--preview", expected=3)
    assert "derived fact credited needs source-owned, wholly carried input authored" in error
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("edge", ["body", "negate", "aggregate-domain"])
def test_seed_dependency_refuses_preview(tmp_path, capsys, edge):
    inputs = roots(tmp_path)
    seed_path = tmp_path / "seed.json"
    seed_path.write_text(
        json.dumps(
            {
                "version": 1,
                "object_types": [{"id": "catalog_code", "kind": "value", "primitive": "String"}],
                "fact_types": [
                    {
                        "id": "catalog",
                        "roles": [{"role_name": "code", "object_type": "catalog_code"}],
                        "reading": "{CatalogCode} exists",
                    }
                ],
            }
        )
    )
    pin = hashlib.sha256(seed_path.read_bytes()).hexdigest()
    for path in inputs:
        doc = json.loads(path.read_bytes())
        doc.update(version=5, includes=[{"id": "seed", "path": "seed.json", "sha256": pin}])
        if path == inputs[0]:
            doc["fact_types"].append(
                {
                    "id": "copied",
                    "roles": [{"role_name": "code", "object_type": "catalog_code"}],
                    "reading": "{CatalogCode} appears",
                    "derivation": "derived",
                    "derivation_rule": {
                        "head": {"code": "$x"},
                        "body": [{"fact_type": "catalog", "bind": {"code": "$x"}}],
                    },
                }
            )
            copied = doc["fact_types"][-1]
            atom = copied["derivation_rule"]["body"][0]
            # A downstream declaration appears first and reads the unsafe intermediate.
            downstream = deepcopy(copied)
            downstream.update(id="downstream")
            downstream["derivation_rule"]["body"][0]["fact_type"] = "copied"
            doc["fact_types"].insert(0, downstream)
            if edge != "body":
                doc["fact_types"].append(
                    {
                        "id": "entry",
                        "roles": [
                            {"role_name": "code", "object_type": "catalog_code"},
                            {"role_name": "value", "object_type": "amount"},
                        ],
                        "reading": "{CatalogCode} supplies {Amount}",
                    }
                )
                copied["derivation_rule"]["body"] = [
                    {"fact_type": "entry", "bind": {"code": "$x", "value": "$v"}}
                ]
                if edge == "negate":
                    copied["derivation_rule"]["negate"] = [atom]
                else:
                    copied["roles"].append({"role_name": "n", "object_type": "amount"})
                    copied["reading"] = "{CatalogCode} has count {Amount}"
                    copied["derivation_rule"]["head"]["n"] = "$count"
                    copied["derivation_rule"]["aggregate"] = {
                        "fn": "count",
                        "of": "$v",
                        "over": ["$v"],
                        "as": "$count",
                        "domain": atom,
                    }
                    # Bind both roles of the new intermediate.
                    downstream["derivation_rule"]["body"][0]["bind"]["n"] = "$n"
        path.write_text(json.dumps(doc))
    args, _ = reviewed(tmp_path, capsys, inputs)
    assert "wholly carried input catalog" in driver(
        capsys, *args, "--destination", tmp_path / "out", "--preview", expected=3
    )
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("shared_head", [False, True])
def test_rewrite_preserves_authored_clause_structure(shared_head):
    from gnd.evolve.publication_rules import translate_carried_derivation

    atom = {"fact_type": "label", "bind": {"label": "$label", "value": "label"}}
    head = {"value": {"fn": "add", "args": ["$v", 1]}}
    where = [{"operator": ">", "left": "$v", "right": "$threshold"}]
    clauses = [
        {"body": [deepcopy(atom)], "where": where},
        {"body": [deepcopy(atom)], "negate": [deepcopy(atom)]},
    ]
    rule = {
        "clauses": clauses,
        "aggregate": {"fn": "count", "domain": deepcopy(atom), "over": ["$v"], "as": "$count"},
    }
    if shared_head:
        rule["head"] = head
    else:
        for clause in clauses:
            clause["head"] = deepcopy(head)
    translated = translate_carried_derivation(rule, {"label": "qualified_label"}.__getitem__)
    assert translated["aggregate"]["domain"]["fact_type"] == "qualified_label"
    assert translated["clauses"][1]["negate"][0]["fact_type"] == "qualified_label"
    assert translated["clauses"][0]["body"][0]["bind"] == atom["bind"]
    assert (
        translate_carried_derivation(translated, {"qualified_label": "label"}.__getitem__) == rule
    )


def objectify(m, f):
    m["object_types"].append(
        {
            "id": "record",
            "name": "Record",
            "kind": "entity",
            "reference": {"mode": "popular", "value_type": "sample"},
        }
    )
    f["part"].update(objectified_as="record", objectification_independent=True)


def test_objectification(tmp_path, capsys):
    args, _ = reviewed(tmp_path, capsys, roots(tmp_path, damage=objectify))
    assert "carried fact part requires objectification" in driver(
        capsys, *args, "--destination", tmp_path / "out", "--preview", expected=3
    )
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("which", ["missing", "ambiguous"])
def test_input_stage(which, tmp_path):
    def damage(m, f):
        if which == "missing":
            f["rate"]["derivation_rule"]["body"][0]["fact_type"] = "unknown"
        else:
            m["fact_types"].append(deepcopy(f["part"]))

    ins = roots(tmp_path, damage=damage)
    result = finder(*ins, "--inventory")
    assert (b"derivation-term-ref" if which == "missing" else b"id-unique") in result.stderr
    assert result.returncode == 3


@pytest.mark.parametrize("lie", [False, True])
def test_cited(tmp_path, capsys, lie):
    home = ORACLE.parents[1] / "public-baseline"
    ins = []
    for label in ("a", "b"):
        source = json.loads((home / label / "derived.json").read_bytes())
        if label == "a":
            asserted, derived = source["fact_types"]
            derived["sample_population"] = [{"person": "Bob" if lie else "Alice"}]
            derived["provenance"] = deepcopy(asserted["provenance"])
        path = tmp_path / f"{label}.json"
        path.write_text(json.dumps(source))
        ins.append(path)
    args = reviewed_key_args(tmp_path, capsys, ins, ("person_name",))
    args.extend(["--document", home / "doc.txt"])
    dest = tmp_path / "out"
    if lie:
        assert "lacks a computed answer" in driver(
            capsys, *args, "--destination", dest, "--preview", expected=3
        )
        assert not dest.exists()
        return
    approve_and_publish(capsys, args, dest, tmp_path)
    rows = json.loads((dest / "verbalization/attributions.json").read_bytes())
    witnesses = [
        w for row in rows for w in row["source_occurrences"] if w["fact"] == "derived_person"
    ]
    assert len(witnesses) == 1 and witnesses[0]["span"]["start"] == 0


def test_unavailable_cited_relation_reports_evaluator_reason(tmp_path, capsys):
    def add_zero_group(model, facts):
        facts["numerator"]["sample_population"].append({"group": "second", "n": 6})
        facts["part"]["sample_population"].append({"group": "second", "sample": "z", "value": 0})

    inputs = roots(tmp_path, damage=add_zero_group)
    args, bundle = reviewed(tmp_path, capsys, inputs)
    source = next(s for s in bundle.sources if s.model.model_id == "A")
    assert (
        structured_extension_view(source.model, source.population).unavailable["rate"].reason
        == "term:div-zero"
    )
    out = tmp_path / "out"
    message = driver(capsys, *args, "--destination", out, "--preview", expected=3)
    assert "cannot verify derived sample for rate" in message and "term:div-zero" in message
    assert not out.exists()
