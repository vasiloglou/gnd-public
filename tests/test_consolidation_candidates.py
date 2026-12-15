"""Public single-model consolidation candidate discovery."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
from ruamel.yaml import YAML
from support.cli_runner import run_main


def corpus():
    fixture = Path(__file__).parent / "fixtures/unattended/conforming.orm.yaml"
    original = YAML(typ="safe").load(fixture)
    original["source"].pop("mode")
    original["source"].pop("reviewer")
    objects = original["object_types"]
    proto = next(x for x in objects if x["id"] == "order_no")
    for name in ("LatencyMs", "LatencySeconds", "WeightKg", "FailedOrderCount", "FailedPaymentCount", "SuccessCount"):
        objects.append(dict(deepcopy(proto), id=name.lower(), name=name))
    fact = original["fact_types"][0]
    single = deepcopy(fact)
    single.update(id="purchase_placed_by_customer", reading="{Order} is placed by {Customer}")
    single["sample_population"] = single["sample_population"][:1]
    single["provenance"]["sample_spans"] = single["provenance"]["sample_spans"][:1]
    fact["sample_population"][1]["customer"] = fact["sample_population"][0]["customer"]
    # One type has a single observed value across both facts.
    original["fact_types"].append(single)
    return original


def run(tmp_path, doc, *args):
    path = tmp_path / "model.json"
    path.write_text(json.dumps(doc))
    before = path.read_bytes()
    result = run_main(["consolidate", "candidates", str(path), *args])
    report = json.loads(result.stdout)
    assert result.returncode == (0 if report["complete"] else 19), (result.stderr, result.stdout)
    if report["complete"]:
        assert not result.stderr
    else:
        assert report["reason"].encode() in result.stderr and b"may rank higher" in result.stderr
    assert path.read_bytes() == before
    return report


def test_signals_and_controls(tmp_path):
    doc = corpus()
    number = next(obj for obj in doc["object_types"] if obj["id"] == "customer_no")
    doc["object_types"].append(dict(deepcopy(number), id="customer_nos", name="CustomerNos"))
    groups = run(tmp_path, doc)["groups"]
    by_signal = {}
    for group in groups:
        by_signal.setdefault(group["signal"], []).append(group["members"])
    assert ["customer"] in by_signal["singleton"]
    assert ["order"] not in by_signal["singleton"]
    pair = ["order_placed_by_customer", "purchase_placed_by_customer"]
    assert pair in by_signal["role-players"]
    assert pair in by_signal["reading-shape"]
    assert ["latencyms", "latencyseconds"] in by_signal["unit"]
    assert ["failedordercount", "failedpaymentcount"] in by_signal["counted-noun"]
    assert ["customer_no", "customer_nos"] in by_signal["near-name"]
    assert ["customer", "customer_no"] not in by_signal["near-name"]
    assert all("weightkg" not in members for members in by_signal["unit"])
    assert all("successcount" not in members for members in by_signal["counted-noun"])


def test_permutations_and_changed_source(tmp_path):
    doc = corpus()
    first = run(tmp_path, doc)
    for name in ("object_types", "fact_types"):
        doc[name].reverse()
    assert first == run(tmp_path, doc)
    item = doc["fact_types"][0]
    span = deepcopy(item["provenance"]["spans"][0])
    span["document_sha256"] = "a" * 64
    item["provenance"]["spans"].append(span)
    old = {g["group_id"]: g["evidence_sha256"] for g in first["groups"] if item["id"] in g["members"]}
    new = {g["group_id"]: g["evidence_sha256"] for g in run(tmp_path, doc)["groups"] if item["id"] in g["members"]}
    assert old.keys() == new.keys() and old and all(old[k] != new[k] for k in old)


@pytest.mark.parametrize("kind", ["items", "pairs"])
def test_budget_frontier(tmp_path, kind):
    doc = corpus()
    unrestricted = run(tmp_path, doc)
    needed = unrestricted["work"][kind]
    assert needed > 0
    assert run(tmp_path, doc, "--max-" + kind, str(needed)) == unrestricted
    limited = run(tmp_path, doc, "--max-" + kind, str(needed-1))
    assert not limited["complete"] and limited["reason"] == kind + "-limit"
    assert limited["work"][kind] < needed


def test_cross_document_shape_and_incompatible_players(tmp_path):
    doc = corpus()
    source, copied = doc["fact_types"][0], doc["fact_types"][-1]
    other = deepcopy(next(o for o in doc["object_types"] if o["id"] == "order"))
    other.update(id="booking", name="Booking")
    other["provenance"]["spans"][0]["document_sha256"] = "a" * 64
    doc["object_types"].append(other)
    copied["id"] = source["id"] + "s"
    copied["roles"][0]["object_type"] = "booking"
    copied["reading"] = "{Booking:order} is placed by {Customer}"
    pair = sorted([source["id"], copied["id"]])
    groups = {g["signal"]: g for g in run(tmp_path, doc)["groups"] if g["members"] == pair}
    assert "reading-shape" in groups and "near-name" in groups and "role-players" not in groups
    assert len({tuple(e["role_players"]) for e in groups["near-name"]["evidence"]}) == 2
    extra = deepcopy(other["provenance"]["spans"][0])
    extra["document_sha256"] = "b" * 64
    other["provenance"]["spans"].append(extra)
    assert all(g["members"] != pair or g["signal"] != "reading-shape" for g in run(tmp_path, doc)["groups"])


def test_explicit_units(tmp_path):
    doc = corpus()
    by_id = {o["id"]: o for o in doc["object_types"]}
    for key, unit in (("latencyms", "milliseconds"), ("latencyseconds", "seconds")):
        by_id[key]["reference"] = {"mode": "unit-based", "unit": unit, "measure_type": "duration"}
    matches = [g for g in run(tmp_path, doc)["groups"] if g["signal"] == "unit"]
    assert len(matches) == 1
    assert {e["unit"] for e in matches[0]["evidence"]} == {"milliseconds", "seconds"}


def test_invalid_model_reports_failure_without_traceback(tmp_path):
    path = tmp_path / "broken.yaml"
    path.write_text("[")
    result = run_main(["consolidate", "candidates", str(path)])
    assert result.returncode == 3
    assert b"Traceback" not in result.stderr


def test_value_free_evidence_survives_value_substitution(tmp_path):
    doc = corpus()
    first = run(tmp_path, doc)
    for fact in doc["fact_types"]:
        for row in fact.get("sample_population", []):
            for role in row:
                row[role] += 2000
    assert run(tmp_path, doc) == first


def test_pair_budget_counts_distinct_comparisons(tmp_path):
    types = [{"id": key, "kind": "value", "primitive": "Integer"} for key in ("distance_longitude", "distance_longitudes")]
    doc = {"version": 1, "object_types": types, "fact_types": []}
    report = run(tmp_path, doc, "--max-pairs", "1")
    assert report["work"]["pairs"] == 1 and report["complete"]


def test_unicode_equivalent_readings(tmp_path):
    doc = corpus()
    one, two = doc["fact_types"][0], doc["fact_types"][-1]
    one["reading"] += " in café"
    two["reading"] += " in cafe\u0301"
    assert sorted([one["id"], two["id"]]) in [
        g["members"] for g in run(tmp_path, doc)["groups"] if g["signal"] == "reading-shape"
    ]


def test_lexical_unit_controls(tmp_path):
    doc = corpus()
    proto = doc["object_types"][1]
    for name in ("TTLSeconds", "TTLMinutes", "Lag2Ms", "Lag2Seconds", "SizeS", "SizeM"):
        doc["object_types"].append(dict(deepcopy(proto), id=name.lower(), name=name))
    units = [g["members"] for g in run(tmp_path, doc)["groups"] if g["signal"] == "unit"]
    assert ["ttlminutes", "ttlseconds"] in units and ["lag2ms", "lag2seconds"] in units
    assert ["sizem", "sizes"] not in units


def test_explicit_unit_entity_without_lexical_suffix(tmp_path):
    doc = corpus()
    for name, unit in (("FirstDuration", "milliseconds"), ("SecondDuration", "seconds")):
        doc["object_types"].append({"id": name.lower(), "kind": "entity", "name": name,
            "reference": {"mode": "unit-based", "unit": unit, "measure_type": "duration"}})
    assert sorted(["firstduration", "secondduration"]) in [
        g["members"] for g in run(tmp_path, doc)["groups"] if g["signal"] == "unit"
    ]


def test_included_candidates_are_read_only_context(tmp_path):
    from hashlib import sha256

    from gnd.evolve.candidates import discover_candidates
    from gnd.model import load_model

    doc = corpus()
    library = tmp_path / "library.json"
    library.write_text(json.dumps(doc))
    root = {"version": 5, "source": {"kind": "fixture"}, "includes": [
        {"id": "library", "path": library.name, "sha256": sha256(library.read_bytes()).hexdigest()}],
        "fact_types": [], "object_types": []}
    assert run(tmp_path, root)["groups"] == []
    model = load_model(tmp_path / "model.json")
    groups = discover_candidates(model, owned_only=False)["groups"]
    assert {g["signal"] for g in groups} == {"identical", "role-players"}
    for group in groups:
        assert group["allowed_actions"] == ["leave"]
        assert all(item["root_owned"] is False for item in group["evidence"])


def test_completed_empty_and_zero_budget_searches(tmp_path):
    empty = {"version": 1, "object_types": [], "fact_types": []}
    complete = run(tmp_path, empty, "--max-items", "1", "--max-pairs", "0")
    assert complete == {"schema_version": 1, "complete": True, "reason": "complete",
                        "work": {"items": 1, "pairs": 0}, "groups": []}
    partial = run(tmp_path, empty, "--max-items", "0", "--max-pairs", "0")
    assert not partial["complete"] and not partial["groups"] and partial["reason"] == "items-limit"
    rich = corpus()
    limited = run(tmp_path, rich, "--max-pairs", "0")
    assert not limited["complete"] and limited["reason"] == "pairs-limit"
    assert len(limited["groups"]) > 1
    assert limited["groups"] == sorted(limited["groups"], key=lambda x: (-x["score"], x["group_id"]))


def test_original_conforming_fixture_and_structured_api():
    from gnd.evolve.candidates import discover_candidates
    from gnd.model import load_model

    path = Path(__file__).parent / "fixtures/unattended/conforming.orm.yaml"
    model = load_model(path)
    for items, pairs, expected_exit in ((187, 4, 0), (186, 4, 19), (0, 4, 19), (187, 3, 19)):
        result = run_main(["consolidate", "candidates", str(path), "--max-items", str(items),
                           "--max-pairs", str(pairs)])
        assert result.returncode == expected_exit
        expected = discover_candidates(model, max_items=items, max_pairs=pairs)
        assert result.stdout.decode() == json.dumps(expected, ensure_ascii=False, sort_keys=True) + "\n"
        if expected_exit == 0:
            assert expected["work"] == {"items": 187, "pairs": 4} and expected["groups"] == []
        else:
            assert expected["reason"].encode() in result.stderr


def test_work_help_and_invalid_arguments():
    prefix = ["consolidate", "candidates"]
    result = run_main([*prefix, "--help"])
    assert result.returncode == 0
    for word in (b"20000000", b"1000000", b"19", b"stderr", b"distinct"):
        assert word in result.stdout
    for flag in ("--max-items", "--max-pairs"):
        invalid = run_main([*prefix, "missing.json", flag, "-1"])
        assert invalid.returncode == 64 and not invalid.stdout
    assert run_main([*prefix, "missing.json"]).returncode == 66


def test_missing_near_name_group_can_outrank_visible_groups(tmp_path):
    doc = corpus()
    proto = next(obj for obj in doc["object_types"] if obj["id"] == "order_no")
    for suffix in ("alpha", "alphb"):
        doc["object_types"].append(dict(proto, id="transit_" + suffix,
                                        name="SynchronizedTransitProcessingTime" + suffix))
    partial = run(tmp_path, doc, "--max-pairs", "0")
    full = run(tmp_path, doc)
    visible = {group["group_id"] for group in partial["groups"]}
    higher = [group for group in full["groups"] if group["group_id"] not in visible
              and group["score"] > partial["groups"][-1]["score"]]
    assert higher and higher[0]["signal"] == "near-name"
    assert partial["groups"] != full["groups"][:len(partial["groups"])]


@pytest.mark.parametrize("count", [2, 128, 1024])
def test_insufficient_declaration_budget_skips_model_index(monkeypatch, count):
    from gnd.evolve.candidates import discover_candidates
    from gnd.model import load_model_bytes
    from gnd.model_index import ModelIndex

    objects = [{"id": f"v{i}", "kind": "value", "primitive": "Integer"} for i in range(count)]
    model = load_model_bytes(json.dumps({"version": 1, "object_types": objects,
                                         "fact_types": []}).encode(), source="model.json")
    monkeypatch.setattr(ModelIndex, "for_model", lambda *_: pytest.fail("entered full index setup"))
    for limit in (1, count):
        report = discover_candidates(model, max_items=limit)
        assert report["reason"] == "items-limit" and not report["groups"]
        assert report["work"] == {"items": 1, "pairs": 0}


UNATTENDED = Path(__file__).parent / "fixtures/unattended"


@pytest.mark.parametrize("formats", [("yaml", "yaml"), ("json", "json"), ("yaml", "json")])
def test_cross_model_sample_locator_inventory(tmp_path, formats):
    original = YAML(typ="safe").load(UNATTENDED / "conforming.orm.yaml")
    first_doc = UNATTENDED / "source.txt"
    second_doc = tmp_path / "second.txt"
    first_sample = original["fact_types"][0]["provenance"]["sample_spans"][0]["span"]
    excerpt = first_doc.read_text()[first_sample["start"]:first_sample["end"]]
    second_doc.write_text(excerpt + "\n")
    second_hash = hashlib.sha256(second_doc.read_bytes()).hexdigest()
    docs = ["--document", str(first_doc), "--document", str(second_doc)]
    paths = []
    expected = []
    for label, suffix in zip(("A", "B"), formats, strict=True):
        model = deepcopy(original)
        model["model_id"] += label
        model["fact_types"] = model["fact_types"][:1]
        fact = model["fact_types"][0]
        locators = fact["provenance"]["sample_spans"]
        if label == "A":
            model["source"]["documents"].append({"label": second_doc.name, "sha256": second_hash})
            locators[0]["span"].update(document_sha256=second_hash, start=0, end=len(excerpt))
        path = tmp_path / f"{label}.{suffix}"
        if suffix == "json":
            path.write_text(json.dumps(model))
        else:
            YAML().dump(model, path)
        paths.append(str(path))
        validation_docs = docs if label == "A" else ["--document", str(first_doc)]
        validation = run_main(["validate", str(path), *validation_docs])
        assert validation.returncode == 0, validation.stderr
        origin = hashlib.sha256(path.read_bytes()).hexdigest()
        for i, locator in enumerate(locators):
            expected.append({"origin": origin, "fact": fact["id"], "row": i,
                             "span_index": 0, "span": locator["span"]})
    result = run_main(["consolidate", "candidates", *paths, *docs, "--inventory"])
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["complete"]
    assert report["origin_table"]["occurrences"] == sorted(
        expected, key=lambda item: (item["origin"], item["row"])
    )
    reading_group, = (group for group in report["groups"] if group["signal"] == "qualified-reading")
    assert reading_group["evidence"]["document_count"] == 2


@pytest.mark.parametrize("change", ["missing", True, False, "0", 0.5, -1, 2, "bad-span", "repeat"])
def test_invalid_unattended_sample_locator_refuses_inventory(tmp_path, change):
    valid = UNATTENDED / "conforming.orm.yaml"
    model = YAML(typ="safe").load(valid)
    locators = model["fact_types"][0]["provenance"]["sample_spans"]
    if change == "missing":
        del locators[0]["row"]
    elif change == "bad-span":
        locators[0]["span"] = "invalid"
    elif change == "repeat":
        locators[1]["row"] = 0
    else:
        locators[0]["row"] = change
    path = tmp_path / "invalid.yaml"
    YAML().dump(model, path)
    result = run_main(["consolidate", "candidates", str(path), str(valid), "--inventory"], cwd=tmp_path)
    assert result.returncode == 3, result.stderr
    assert not result.stdout
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("both_pinned", [False, True])
def test_identical_reading_spans_include_boundary(tmp_path, both_pinned):
    from test_mc1_model_includes import write_case

    from gnd.evolve.candidates import discover_candidates
    from gnd.model import load_model

    fixture = Path(__file__).parent / "fixtures/mc1-includes/vocabulary.orm.yaml"
    included = YAML(typ="safe").load(fixture)
    first = included["fact_types"][0]
    duplicate = {"id": "second_fact", "reading": first["reading"], "roles": first["roles"]}
    if both_pinned:
        included["fact_types"].append(duplicate)
    path, root, _ = write_case(tmp_path, included)
    if not both_pinned:
        root["fact_types"] = [duplicate]
        path.write_text(json.dumps(root))
    model = load_model(path)
    groups = discover_candidates(model)["groups"]
    if both_pinned:
        assert not any(g["signal"] == "identical" for g in groups)
        groups = discover_candidates(model, owned_only=False)["groups"]
    group, = [g for g in groups if g["signal"] == "identical"]
    assert group["members"] == sorted([first["id"], duplicate["id"]])
    assert {e["id"] for e in group["evidence"] if e.get("root_owned") is False} == (
        set(group["members"]) if both_pinned else {first["id"]}
    )
    if both_pinned:
        assert group["allowed_actions"] == ["leave"]
