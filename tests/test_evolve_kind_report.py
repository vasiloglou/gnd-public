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


@pytest.mark.parametrize(("values", "grade"), [(["Child"], "exact"), (["one"], "singleton"), (["a", "b"], "multiple"), ([], "insufficient")])
def test_existing_subtype_edge_with_retained_samples(values, grade):
    base = _doc()
    child = entity("child", "Child")
    base["object_types"] += [child, entity("parent", "Parent")]
    base["fact_types"].append(fact(child, values))
    final = deepcopy(base)
    final["object_types"][-2]["subtype_of"] = ["parent"]
    (row,) = report(base, final)["entities"]
    assert row["new_supertypes"] == ["parent"] and not row["added"]
    assert (
        row["sample_source"] == "candidate-including-retained" and row["distinct_references"] == len(values)
    )
    assert row["evidence_grade"] == grade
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


def test_typed_samples_reject_wrong_primitive():
    before = _doc()
    final = deepcopy(before)
    obj = entity("system", "ExampleSystem")
    obj["reference"]["value_type"] = "order_id"
    final["object_types"].append(obj)
    final["fact_types"].append(fact(obj, ["ExampleSystem", True, []]))
    (row,) = report(before, final)["entities"]
    assert (row["distinct_references"], row["evidence_grade"]) == (0, "unresolved")
    assert row["unresolved_bindings"] == 3


def test_unit_and_counted_noun_eligibility():
    before = _doc()

    def measured(i, name, unit):
        obj = entity(i, name)
        obj["reference"] = {"mode": "unit-based", "unit": unit, "measure_type": "duration"}
        return obj

    before["object_types"].append(measured("item_count", "ItemCount", "seconds"))
    final = deepcopy(before)
    final["object_types"].append(measured("event_count", "EventCount", "minutes"))
    final["object_types"].append(entity("asset_count", "AssetCount"))
    found = report(before, final)["alternatives"]
    assert any(a["signals"] == ["counted-noun", "unit"] for a in found)
    assert not any("counted-noun" in a["signals"] and a["added"] == "asset_count" for a in found)


def test_number_references_with_two_json_spellings():
    before = _doc()
    final = deepcopy(before)
    final["object_types"].append(
        {"id": "number_id", "name": "NumberId", "kind": "value", "primitive": "Number"}
    )
    obj = entity("numbered", "Numbered")
    obj["reference"]["value_type"] = "number_id"
    final["object_types"].append(obj)
    final["fact_types"].append(fact(obj, [1, 1.0, 1.00]))
    (row,) = report(before, final)["entities"]
    assert (row["distinct_references"], row["evidence_grade"]) == (1, "singleton")


def test_partial_comparisons_keep_complete_samples():
    before = _doc()
    final = deepcopy(before)
    obj = entity("customer_kind", "NormalCustomer")
    final["object_types"].append(obj)
    final["fact_types"].append(fact(obj, ["Normal Customer"]))
    full = report(before, final)
    limit = full["work"]["declarations"] + full["work"]["bindings"]
    partial = report(before, final, limit=limit)
    assert not partial["complete"] and partial["work"]["comparisons"] == 0
    assert partial["entities"] == full["entities"]


def test_digit_modifier_and_unit_binding_scope():
    before = _doc()
    final = deepcopy(before)
    obj = entity("benchmark", "GPT4Benchmark")
    weight = entity("weight", "WeightLb")
    weight["reference"] = {"mode": "unit-based", "measure_type": "mass", "unit": "lb"}
    final["object_types"].extend([obj, weight])
    final["fact_types"].extend([fact(obj, ["GPT-4"]), fact(weight, [5, 5])])
    name, unit = report(before, final)["entities"]
    assert name["evidence_grade"] == "modifier"
    assert unit["evidence_grade"] == "unresolved" and unit["unresolved_bindings"] == 2


def test_rename_keeps_retained_samples_and_edges(tmp_path):
    doc = _doc()
    obj = entity("original", "Original")
    doc["object_types"].append(obj)
    op = _op("rename", "object_types", obj["id"], before=obj, after=dict(obj, id="renamed"))
    paths = _cli_workspace(tmp_path, (op,), before_text=json.dumps(doc))
    result = run_main(_preview_argv(paths, "--kind-report"))
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(paths["preview"].read_bytes())["kind_report"]
    assert report["entities"] == [] and report["alternatives"] == []


def test_parallel_signal_controls():
    base = _doc()
    def measured(identifier, name, unit, measure):
        obj = entity(identifier, name)
        obj["reference"] = {"mode": "unit-based", "unit": unit, "measure_type": measure}
        return obj

    base["object_types"].extend([
        entity("archive", "ExperimentalMeasurementArchive"),
        entity("dataset", "Dataset"),
        measured("items", "ItemCount", "seconds", "duration"),
    ])
    final = deepcopy(base)
    final["object_types"].extend([
        entity("archives", "ExperimentalMeasurementArchives"),
        entity("cultural", "CulturalDataset"),
        entity("unrelated", "Datasetting"),
        measured("events", "EventCount", "minutes", "duration"),
        measured("mass", "TotalWeight", "kg", "mass"),
    ])
    pairs = {(r["added"], r["existing"]): r["signals"] for r in report(base, final)["alternatives"]}
    assert pairs["archives", "archive"] == ["near-name"]
    assert pairs["cultural", "dataset"] == ["whole-token-suffix"]
    assert pairs["events", "items"] == ["counted-noun", "unit"]
    assert ("mass", "items") not in pairs
    assert not any(new == "unrelated" for new, _ in pairs)
