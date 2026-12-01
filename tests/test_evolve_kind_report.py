import json
from copy import deepcopy

import pytest
from support.cli_runner import run_main
from test_evolve_shape_matches import _apply_argv, _cli_workspace, _doc, _op, _preview_argv

from gnd.documents import Model
from gnd.evolve.kinds import kind_evidence


def entity(identifier, name):
    return {
        "id": identifier,
        "name": name,
        "kind": "entity",
        "reference": {"mode": "popular", "value_type": "note"},
    }


def fact(obj, values):
    return {
        "id": "observe_" + obj["id"],
        "reading": "{" + obj["name"] + "} is observed",
        "roles": [{"role_name": "subject", "object_type": obj["id"]}],
        "sample_population": [{"subject": v} for v in values],
    }


def report(base, final, **kwargs):
    return kind_evidence(Model.model_validate(base), Model.model_validate(final), **kwargs)


@pytest.mark.parametrize(
    ("name", "values", "grade"),
    [
        ("CoffeeBench", ["Coffee-Bench", "Coffee-Bench"], "exact"),
        ("PAINTMethod", ["PAINT"], "modifier"),
        ("MethodPAINT", ["ＰＡＩＮＴ"], "modifier"),
        ("RepaintedMethod", ["paint"], "singleton"),
        ("BAO", ["Benchmark of Agent Outcomes"], "singleton"),
        ("Qϕ", ["Quantum Phase"], "singleton"),
        ("MIRAGE", [], "insufficient"),
        ("LargeAudioLanguageModel", ["A", "B", "C"], "multiple"),
        ("CoffeeBench", ["coffee", "Coffee"], "multiple"),
    ],
)
def test_observed_references(name, values, grade):
    base = _doc()
    doc = deepcopy(base)
    obj = entity("added", name)
    doc["object_types"].append(obj)
    doc["fact_types"].append(fact(obj, values))
    (row,) = report(base, doc)["entities"]
    assert (row["evidence_grade"], row["distinct_references"]) == (grade, len(set(values)))


def test_parallel_alternatives_and_partial_scan():
    base = _doc()
    for i, name in enumerate(("Dataset", "Benchmark", "NoiseModel", "Model", "CulturalRecord")):
        base["object_types"].append(entity(f"old_{i}", name))
    doc = deepcopy(base)
    for i, name in enumerate(("CulturalDataset", "SWMBenchmark", "LabelNoiseModel")):
        obj = entity(f"new_{i}", name)
        doc["object_types"].append(obj)
        doc["fact_types"].append(fact(obj, ["a", "b"]))
    evidence = report(base, doc)
    assert evidence["complete"]
    assert {(r["added"], r["existing"]) for r in evidence["alternatives"]} == {
        ("new_0", "old_0"),
        ("new_1", "old_1"),
        ("new_2", "old_2"),
        ("new_2", "old_3"),
    }
    limit = evidence["work"]["declarations"] + 1
    short = report(base, doc, limit=limit)
    assert not short["complete"] and sum(short["work"].values()) == limit
    assert all(e["evidence_grade"] == "incomplete" for e in short["entities"])
    assert report(base, doc, limit=limit) == short


def test_existing_subtype_edge_with_retained_samples():
    base = _doc()
    child = entity("child", "Child")
    base["object_types"] += [child, entity("parent", "Parent")]
    base["fact_types"].append(fact(child, ["one"]))
    final = deepcopy(base)
    final["object_types"][-2]["subtype_of"] = ["parent"]
    (row,) = report(base, final)["entities"]
    assert row["new_supertypes"] == ["parent"] and not row["added"]
    assert (
        row["sample_source"] == "candidate-including-retained" and row["distinct_references"] == 1
    )
    assert report(final, final)["entities"] == []


def test_kind_cli_and_apply(tmp_path):
    obj = entity("new_customer", "GoldCustomer")
    paths = _cli_workspace(tmp_path, (_op("add", "object_types", obj["id"], after=obj),))
    assert run_main(_preview_argv(paths)).returncode == 0
    plain = json.loads(paths["preview"].read_bytes())
    assert "kind_report" not in plain
    paths["preview"].unlink()
    result = run_main(_preview_argv(paths, "--shape-report", "--kind-report"))
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(paths["preview"].read_bytes())
    assert payload["blast_radius"] == plain["blast_radius"]
    assert payload["kind_report"]["alternatives"][0]["existing"] == "customer"
    assert "shape_matches" in payload
    assert run_main(_apply_argv(paths)).returncode == 0
