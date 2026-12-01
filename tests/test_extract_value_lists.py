import hashlib
import json
from pathlib import Path

import jsonschema
import pytest
from ruamel.yaml import YAML
from support.cli_runner import run_main
from test_mc1_model_includes import write_case
from test_verify_cli import _write_sidecar

MODEL = Path(__file__).parent / "fixtures/models/polarity_codes.orm.yaml"


def bundle(model, out, *flags):
    result = run_main(["extract", str(model), "--out", str(out), *flags])
    assert result.returncode == 0, result.stdout + result.stderr
    raw = next(out.glob("*.artifacts.json")).read_bytes()
    index = json.loads(raw)
    for name, fields in index["artifacts"].items():
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == fields["sha256"]
    return raw, index


@pytest.mark.parametrize("guidelines", [False, True])
def test_disclosure_modes_and_reuse(tmp_path, guidelines):
    flags = ["--guidelines"] if guidelines else []
    blind, before = bundle(MODEL, tmp_path, *flags)
    blind_schema = json.loads(next(tmp_path.glob("*.projection.schema.json")).read_bytes())
    first, after = bundle(MODEL, tmp_path, *flags, "--value-lists")
    assert "value_lists" not in before and after["value_lists"] is True
    assert before["header_template"] == after["header_template"]
    assert before["artifacts"].keys() == after["artifacts"].keys()
    assert any(n.endswith(".guidelines.md") for n in after["artifacts"]) is guidelines
    for name in after["artifacts"]:
        if name.endswith((".txt", ".md")):
            assert (tmp_path / name).read_text().count(
                'String codes for "polarity": ["asserted", "negated", "speculated"]') == 1
        elif name.endswith(".projection.schema.json"):
            assert json.loads((tmp_path / name).read_bytes()) == blind_schema
            assert before["artifacts"][name] != after["artifacts"][name]
        else:
            assert before["artifacts"][name] == after["artifacts"][name]
    assert first == bundle(MODEL, tmp_path, *flags, "--value-lists")[0]
    assert blind == bundle(MODEL, tmp_path, *flags)[0]


@pytest.mark.parametrize("overlap", [True, False])
def test_include_intersection_and_escaping(tmp_path, overlap):
    doc = YAML(typ="safe").load(MODEL.read_text())
    hostile = 'A"\n\u2028`ß'
    doc["constraints"][0]["allowed"].extend([hostile, "A", "a"])
    doc["constraints"].append(dict(doc["constraints"][0], id="second_codes",
                                   allowed=[hostile, "a"] if overlap else ["other"]))
    doc["constraints"].append(dict(doc["constraints"][0], id="deontic", modality="deontic",
                                   allowed=["hidden-marker"]))
    path, _, _ = write_case(tmp_path, doc)
    _, index = bundle(path, tmp_path / "out", "--guidelines", "--value-lists")
    for name in index["artifacts"]:
        if name.endswith((".txt", ".md")):
            text = (tmp_path / "out" / name).read_text()
            prefix = 'String codes for "polarity": '
            arrays = [json.loads(line.removeprefix(prefix)) for line in text.splitlines() if line.startswith(prefix)]
            assert arrays == [sorted([hostile, "a"]) if overlap else []]
            assert "hidden-marker" not in text


def test_verify_preserves_out_of_list_literal_in_either_mode(tmp_path):
    outcomes = []
    for flags in ([], ["--value-lists"]):
        out = tmp_path / "bundle"
        _, index = bundle(MODEL, out, *flags)
        schema = json.loads(next(out.glob("*.projection.schema.json")).read_text())
        responses = []
        for literal in ("asserted", "positive"):
            data = {"population": index["header_template"], "instances": {},
                    "facts": {"assertion_has_polarity": [{"assertion": "a", "polarity": literal}]}}
            jsonschema.validate(data, schema)
            path = tmp_path / "population.json"
            path.write_text(json.dumps(data))
            digest = index["artifacts"][next(out.glob("*.projection.schema.json")).name]["sha256"]
            sidecar = _write_sidecar(path, MODEL, projection_sha256=digest)
            if flags:
                mismatch = run_main(["verify", str(MODEL), str(path), "--artifacts", str(out), "--format", "json"])
                assert mismatch.returncode == 3 and b"sidecar disclosure differs" in mismatch.stdout
                sidecar.write_text(json.dumps(json.loads(sidecar.read_bytes()) | {"value_lists": True}))
            result = run_main(["verify", str(MODEL), str(path), "--artifacts", str(out), "--format", "json"])
            report = json.loads(result.stdout)
            assert report["extraction"].pop("projection_sha256") == digest
            responses.append((result.returncode, json.dumps(report).encode()))
            assert json.loads(path.read_bytes()) == data
        outcomes.append(responses)
    assert outcomes[0] == outcomes[1]
    assert b'positive' in outcomes[0][1][1] and b'positive' not in outcomes[0][0][1]


def test_fidelity_refuses_disclosed_index(tmp_path):
    bundle(MODEL, tmp_path, "--value-lists")
    result = run_main(["fidelity", str(MODEL), "--cases", str(tmp_path), "--artifacts", str(tmp_path)])
    assert result.returncode == 3 and b"blind fidelity" in result.stdout


def test_selector_targets_and_exclusions():
    from gnd.documents import Model
    from gnd.extract.guidelines import string_code_lists

    doc = YAML(typ="safe").load(MODEL.read_text())
    rule = doc["constraints"][0]
    doc["object_types"].extend([
        {"id": "child", "name": "Child", "kind": "entity", "inherits_reference": True, "subtype_of": ["parent"]},
        {"id": "parent", "name": "Parent", "kind": "entity",
         "reference": {"mode": "popular", "value_type": "polarity"}},
        {"id": "number", "name": "Number", "kind": "value", "primitive": "Integer"},
    ])
    doc["constraints"].extend([
        dict(rule, object_type="assertion", allowed=["b", "B", "B"]),
        dict(rule, object_type="child", allowed=["child-code"]),
        dict(rule, object_type="number", allowed=["3"]),
        dict(rule, status="proposed", allowed=["proposed"]),
        dict(rule, allowed=["mixed", 2]),
        dict(rule, role_ref={"fact_type": "assertion_has_polarity", "role": "polarity"}, allowed=["scoped"]),
        {k: v for k, v in rule.items() if k != "allowed"} | {"range": {"min": 1}},
    ])
    doc["fact_types"][0]["constraints"] = [dict(rule, allowed=["local"])]
    assert string_code_lists(Model.model_validate(doc)) == {
        "assertion": ("B", "b"),
        "polarity": (),
    }


@pytest.mark.parametrize("inline", [True, False], ids=["inline-type-wide", "mixed-type-wide"])
def test_visible_codes_respect_all_type_wide_intersections(tmp_path, inline):
    doc = YAML(typ="safe").load(MODEL.read_text())
    constraint = dict(doc["constraints"][0], id="restriction", allowed=["asserted", "negated"] if inline else ["asserted", 2])
    owner = doc["fact_types"][0] if inline else doc
    owner.setdefault("constraints", []).append(constraint)
    path = tmp_path / "restricted.orm.json"
    path.write_text(json.dumps(doc))
    bundle(path, tmp_path / "out", "--value-lists")
    prose = next((tmp_path / "out").glob("*.verbalization.txt")).read_text().splitlines()
    assert json.loads(prose[-1].removeprefix('String codes for "polarity": ')) == (
        ["asserted", "negated"] if inline else ["asserted"]
    )


@pytest.mark.parametrize("declared", [True, False])
def test_disclosed_case_cannot_be_scored_using_rebuilt_blind_bundle(tmp_path, declared):
    import shutil

    fixtures = MODEL.parents[1]
    model = fixtures / "checker/setfam.orm.yaml"
    root = tmp_path / "cases"
    shutil.copytree(fixtures / "roundtrip/faithful", root / "faithful")
    out = tmp_path / "bundle"
    _, index = bundle(model, out, "--value-lists")
    sidecar = root / "faithful/extracted.population.extraction.json"
    handoff = json.loads(sidecar.read_text())
    projection = next(out.glob("*.projection.schema.json"))
    handoff["projection_sha256"] = index["artifacts"][projection.name]["sha256"]
    if declared:
        handoff["value_lists"] = True
    sidecar.write_text(json.dumps(handoff))
    bundle(model, out)
    result = run_main(["fidelity", str(model), "--cases", str(root), "--artifacts", str(out)])
    assert result.returncode == 3
    assert (b"disclosed extraction" if declared else b"projection_sha256") in result.stdout


def test_ancestor_list_narrows_declared_subtype_vocabulary(tmp_path):
    doc = YAML(typ="safe").load(MODEL.read_text())
    doc["object_types"].append({"id": "strong", "kind": "value", "name": "Strong", "primitive": "String",
                                "subtype_of": ["polarity"], "inherits_reference": True})
    doc["constraints"].append(dict(doc["constraints"][0], id="strong_codes", object_type="strong",
                                   allowed=["asserted", "emphatic"]))
    path = tmp_path / "subtype.orm.json"
    path.write_text(json.dumps(doc))
    bundle(path, tmp_path / "out", "--value-lists")
    prose = next((tmp_path / "out").glob("*.verbalization.txt")).read_text()
    assert 'String codes for "strong": ["asserted"]' in prose.splitlines()
