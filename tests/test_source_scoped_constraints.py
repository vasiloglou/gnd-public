"""Source-local deontic checks over reviewed type equivalences."""

import hashlib
import shutil
from copy import deepcopy

import pytest
from ruamel.yaml import YAML
from test_authored_model_acceptance import FIXTURE, population, publish, read, route
from test_cross_model_consolidation import driver

from gnd.checker import check
from gnd.evolve.consolidation_inputs import load_bundle
from gnd.evolve.publication_model import Destination
from gnd.model import load_model
from gnd.model_index import ModelIndex


def roots(tmp_path, *, change=None):
    fixture = tmp_path / "roots"
    shutil.copytree(FIXTURE, fixture)
    path = fixture / "A.yaml"
    yaml = YAML()
    doc = yaml.load(path)
    measurement = next(f for f in doc["fact_types"] if f["id"] == "measurement")
    template = deepcopy(measurement["constraints"][0])
    del template["roles"]
    template["modality"] = "deontic"

    def rule(name, family, **fields):
        return {**deepcopy(template), "id": name, "type": family, **fields}

    numerator = {"fact_type": "measurement", "role": "numerator"}
    doc["constraints"] = [
        rule(
            "pair_key",
            "uniqueness",
            scope="external",
            role_refs=[{"fact_type": "measurement", "role": "work"}, numerator.copy()],
        ),
        rule(
            "allowed_measure", "value", object_type="percent_type", role_ref=numerator, allowed=[6]
        ),
        rule(
            "has_witness",
            "guarded",
            antecedent=[
                {
                    "fact_type": "measurement",
                    "bind": {"work": "$w", "numerator": "$n", "denominator": "$d"},
                },
                {"fact_type": "rate", "bind": {"work": "$w", "value": "$r"}},
            ],
            consequent={"atom": {"fact_type": "qualifies", "bind": {"work": "$w"}}},
        ),
    ]
    doc["fact_types"].append(
        {
            "id": "links",
            "reading": "{Work:left} links {Work:right}",
            "roles": [{"role_name": r, "object_type": "work_type"} for r in ("left", "right")],
            "provenance": {"spans": deepcopy(measurement["provenance"]["spans"])},
            "sample_population": [],
            "constraints": [rule("no_self", "ring", variant="irreflexive")],
        }
    )
    if change:
        change(doc)
    yaml.dump(doc, path)
    return fixture


def test_preserves_scoped_warnings(tmp_path, capsys):
    fixture = roots(tmp_path)
    folder = tmp_path / "case"
    opts, coords, _ = route(folder, capsys, ["work", "percent", "count"], fixture=fixture)
    dest = publish(folder, capsys, opts)
    model = load_model(dest / "model.orm.json")
    source = load_model(fixture / "A.yaml")
    aliases = read(dest, "origin-table.json")["aliases"]
    rows = read(dest, "population.json")["facts"]
    source_rows = {
        fact["id"]: deepcopy(rows[aliases[coords["A", fact["id"]]]])
        for fact in source.fact_types
        if ("A", fact["id"]) in coords
    }

    def outcomes(model, facts):
        return [
            (v.constraint_type, v.verdict, v.offending_facts)
            for v in check(model, population(model, facts)).verdicts
            if v.modality == "deontic"
        ]

    for label in ("B", "A"):
        mutations = {
            "measurement": [
                {"work": "W1", "numerator": 6, "denominator": 3},
                {"work": "new", "numerator": 1, "denominator": 2},
            ]
        }
        if label == "B":
            mutations["qualifies"] = [{"work": "new"}]
        if label == "A":
            mutations["rate"] = [{"work": "new", "value": 0.5}]
            mutations["links"] = [{"left": "W1", "right": "W1"}]
        for local, additions in mutations.items():
            rows[aliases[coords[label, local]]].extend(additions)
            if label == "A":
                source_rows[local].extend(additions)
        expected = outcomes(source, source_rows)
        assert outcomes(model, rows) == expected
        assert sum(v == "warning" for _, v, _ in expected) == (4 if label == "A" else 0)


@pytest.mark.parametrize(
    "mutation",
    ["indirect_domain", "alethic", "multi_fact_key", "disconnected_guard", "mapped_consequent"],
)
def test_refuses_unsafe_scope(tmp_path, capsys, mutation):
    def change(doc):
        if mutation == "indirect_domain":
            del doc["constraints"][1]["role_ref"]
            # A denoted entity also supplies instances, outside the scalar's direct roles.
            entity = deepcopy(next(obj for obj in doc["object_types"] if obj["id"] == "work_type"))
            entity.update(id="score_entity", name="ScoreEntity")
            entity["reference"]["value_type"] = "percent_type"
            doc["object_types"].append(entity)
        if mutation == "alethic":
            doc["constraints"][0]["modality"] = "alethic"
        if mutation == "multi_fact_key":
            doc["constraints"][0]["role_refs"][0] = {"fact_type": "qualifies", "role": "work"}
        if mutation == "disconnected_guard":
            doc["constraints"][2]["antecedent"].append(
                {"fact_type": "listed", "bind": {"entry": "$other"}}
            )
        if mutation == "mapped_consequent":
            doc["constraints"][2]["consequent"] = {
                "atom": {"fact_type": "listed", "bind": {"entry": "shared"}}
            }

    fixture = roots(tmp_path, change=change)
    folder = tmp_path / "case"
    opts, _, _ = route(
        folder, capsys, ["percent"], fixture=fixture, mapping=mutation == "mapped_consequent"
    )
    assert "equivalence would change" in driver(capsys, *opts, "--preview", expected=3)


@pytest.mark.parametrize("with_key", [True, False])
def test_carried_rows_keep_source_multiplicity(tmp_path, capsys, with_key):
    def duplicate(doc):
        fact = next(f for f in doc["fact_types"] if f["id"] == "measurement")
        del fact["constraints"]
        if not with_key:
            doc["constraints"] = [r for r in doc["constraints"] if r["type"] != "uniqueness"]
        fact["sample_population"].append(deepcopy(fact["sample_population"][0]))
        fact["provenance"]["sample_spans"].append(
            {**deepcopy(fact["provenance"]["sample_spans"][0]), "row": 1}
        )

    fixture = roots(tmp_path, change=duplicate)
    folder = tmp_path / "case"
    opts, coords, _ = route(folder, capsys, ["percent"], fixture=fixture)
    dest = publish(folder, capsys, opts)
    aliases = read(dest, "origin-table.json")["aliases"]
    rows = read(dest, "population.json")["facts"]
    observed = rows[aliases[coords["A", "measurement"]]]
    assert len(observed) == 2 and observed[0] == observed[1]
    verdicts = read(dest, "constraints.json")
    source = load_model(fixture / "A.yaml")
    samples = {
        f["id"]: f["sample_population"] for f in source.fact_types if "sample_population" in f
    }
    original = check(source, population(source, samples))
    expected = [
        v.verdict
        for v in original.verdicts
        if v.constraint_type == "uniqueness" and v.modality == "deontic"
    ]
    actual = [
        v["verdict"]
        for v in verdicts
        if v["constraint_type"] == "uniqueness" and v["modality"] == "deontic"
    ]
    assert actual == expected == (["warning"] if with_key else [])


@pytest.mark.parametrize(("fact", "player"), [("links", "work"), ("qualifies", "percent")])
def test_rechecks_mapped_dependencies_at_build(tmp_path, fact, player):
    fixture = roots(tmp_path)
    bundle = load_bundle([fixture / f"{label}.yaml" for label in "ABC"])
    source = next(s for s in bundle.sources if s.model.model_id == "A")
    names = (
        {"A": "work_type", "B": "publication_type", "C": "paper_type"}
        if player == "work"
        else {"A": "percent_type", "C": "percentage_type"}
    )
    group = {
        "group_id": "reviewed-" + player,
        "members": [
            s.aliases[names[s.model.model_id]] for s in bundle.sources if s.model.model_id in names
        ],
        "assessment": {"rationale": "Matching source declarations."},
    }
    if player == "work":
        group["display_name"] = "Scholarly Work"
    alias = source.aliases[fact]
    with pytest.raises(ValueError, match="constrained source fact"):
        Destination(bundle, {}, [group], mapped_fact_aliases=[alias])
    dest = Destination(bundle, {}, [group])
    with pytest.raises(ValueError, match="constrained source fact"):
        dest.build([{"members": [alias]}])


def test_guard_cannot_acquire_an_included_witness_relation(tmp_path, capsys):
    def bind_seed(doc):
        doc["constraints"][2]["consequent"] = {
            "atom": {"fact_type": "seed_witness", "bind": {"entry": "shared"}}
        }

    fixture = roots(tmp_path, change=bind_seed)
    yaml = YAML()
    seed_path = fixture / "seed.yaml"
    seed = yaml.load(seed_path)
    seed["fact_types"] = [
        {
            "id": "seed_witness",
            "reading": "{Key} is recorded",
            "roles": [{"object_type": "key", "role_name": "entry"}],
        }
    ]
    yaml.dump(seed, seed_path)
    pin = hashlib.sha256(seed_path.read_bytes()).hexdigest()
    for label in "ABC":
        path = fixture / f"{label}.yaml"
        model = yaml.load(path)
        model["includes"][0]["sha256"] = pin
        yaml.dump(model, path)
    opts, _, _ = route(tmp_path / "case", capsys, ["percent"], fixture=fixture)
    assert "constrained source fact" in driver(capsys, *opts, "--preview", expected=3)


@pytest.mark.parametrize("merge_value", [False, True])
@pytest.mark.parametrize("predicate", ["range", "allowed"])
def test_typewide_value_rules_keep_source_scope(tmp_path, capsys, merge_value, predicate):
    fixture = tmp_path / "roots"
    shutil.copytree(FIXTURE, fixture)
    yaml = YAML()
    for label, player in (("A", "percent_type"), ("C", "percentage_type")):
        path = fixture / f"{label}.yaml"
        doc = yaml.load(path)
        measurement = next(f for f in doc["fact_types"] if f["id"] == "measurement")
        rule = deepcopy(measurement["constraints"][0])
        del rule["roles"]
        rule.update(type="value", modality="deontic", object_type=player)
        if predicate == "range":
            rule["range"] = {"min": 0, "max": 100}
        else:
            rule["id"] = "source_values"
            rule["allowed"] = [7] if label == "A" else [9, 101]
        # Include two roles of the same type and a foreign occurrence of the
        # offending scalar in an unrelated role. Only the original witness counts.
        extra = deepcopy(measurement)
        extra["id"] = "additional_measurement"
        extra.pop("constraints")
        if label == "A":
            extra["roles"][2]["object_type"] = player
            extra["reading"] = "{Work:work} compares {Percent:numerator} with {Percent:denominator}"
            extra["sample_population"][0].update(numerator=7, denominator=7)
        else:
            extra["sample_population"][0]["denominator"] = 6
        doc["fact_types"].append(extra)
        doc.setdefault("constraints", []).append(rule)
        yaml.dump(doc, path)

    selected = ["work", "percent"] if merge_value else ["work"]
    opts, coords, _ = route(tmp_path / "case", capsys, selected, fixture=fixture)
    dest = publish(tmp_path / "case", capsys, opts)
    model = load_model(dest / "model.orm.json")
    aliases = read(dest, "origin-table.json")["aliases"]
    facts = read(dest, "population.json")["facts"]
    rules = [r for r in model.constraints if r["type"] == "value"]
    assert rules and all(("role_ref" in r) == merge_value for r in rules)
    if predicate == "allowed":
        warnings = [
            v
            for v in read(dest, "constraints.json")
            if v["constraint_type"] == "value" and v["verdict"] == "warning"
        ]
        assert len(warnings) == 1
        assert {(w["origin"], w["fact"]) for w in warnings[0]["source_witnesses"]} == {
            (hashlib.sha256((fixture / "A.yaml").read_bytes()).hexdigest(), "measurement")
        }
    by_ref = {ref: rule for ref, rule, _ in ModelIndex.for_model(model).iter_constraints_shared()}
    for label in ("A", "C"):
        fact = aliases[coords[label, "measurement"]]
        modified = deepcopy(facts)
        modified[aliases[coords["A", "measurement"]]][0]["numerator"] = 7
        modified[fact][0]["numerator"] = 101
        verdicts = check(model, population(model, modified)).verdicts
        warnings = [v for v in verdicts if v.constraint_type == "value" and v.verdict == "warning"]
        assert len(warnings) == (0 if label == "C" and predicate == "allowed" else 1)
        for warning in warnings:
            rule = by_ref[warning.constraint_ref]
            assert (
                rule["object_type"]
                == aliases[coords[label, "percent_type" if label == "A" else "percentage_type"]]
            )
            if merge_value:
                assert rule["role_ref"] == {"fact_type": fact, "role": "numerator"}
