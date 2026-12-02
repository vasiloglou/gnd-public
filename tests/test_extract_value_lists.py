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
            assert text.splitlines().count(
                'String vocabulary for "polarity" (constraint "deontic", status confirmed, modality deontic): ["hidden-marker"]'
            ) == 1


@pytest.mark.parametrize("fact_local", [False, True])
def test_unnamed_included_declaration_uses_composed_location(tmp_path, fact_local):
    doc = YAML(typ="safe").load(MODEL.read_text())
    unnamed = dict(doc["constraints"][0], modality="deontic", allowed=["included"])
    del unnamed["id"]
    if fact_local:
        doc["fact_types"][0]["constraints"] = [unnamed]
    else:
        doc["constraints"].append(unnamed)
    path, root, _ = write_case(tmp_path, doc)
    root["constraints"] = [dict(unnamed, allowed=["local"])]
    path.write_text(json.dumps(root))
    out = tmp_path / "out"
    bundle(path, out, "--value-lists")
    flat = json.loads(next(out.glob("*.flat.orm.json")).read_bytes())
    origins = json.loads(next(out.glob("*.flattening.json")).read_bytes())["origins"]
    prose = next(out.glob("*.verbalization.txt")).read_text().splitlines()
    if fact_local:
        fact_id = "assertion_has_polarity"
        position = next(i for i, fact in enumerate(flat["fact_types"]) if fact["id"] == fact_id)
        assert flat["fact_types"][position]["constraints"][0]["allowed"] == ["included"]
        location = f"fact_types[{fact_id}].constraints[0]"
        composed = f"$.fact_types[{position}].constraints[0]"
        original = "$.fact_types[0].constraints[0]"
    else:
        assert flat["constraints"][2]["allowed"] == ["included"]
        location, composed, original = "constraints[2]", "$.constraints[2]", "$.constraints[1]"
    assert (f'String vocabulary for "polarity" (location "{location}", status confirmed, '
            'modality deontic): ["included"]') in prose
    origin = next(entry for entry in origins if entry["composed_address"] == composed)
    assert (origin["origin"], origin["original_address"]) == ("includes[vocab]", original)


@pytest.fixture
def unattended(tmp_path):
    passage = "An assertion has polarity asserted, negated or speculated."
    source = tmp_path / "source.txt"
    source.write_text(passage)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    span = {"document_sha256": digest, "start": 0, "end": len(passage), "excerpt_sha256": digest}
    doc = YAML(typ="safe").load(MODEL.read_text())
    doc["source"] = {
        "kind": "prose", "mode": "unattended", "reviewer": "none",
        "documents": [{"sha256": digest, "label": source.name}],
    }
    for element in doc["object_types"] + doc["fact_types"]:
        element["provenance"] = {"spans": [span]}
    rule = doc["constraints"][0]
    rule.update(source="sample", status="proposed", modality="deontic", provenance={"spans": [span]})
    path = tmp_path / "grown.orm.yaml"
    path.write_text(json.dumps(doc))
    result = run_main(["validate", str(path), "--document", str(source)])
    assert result.returncode == 0, result.stdout
    return path


@pytest.mark.parametrize("flags", [[], ["--guidelines"]])
def test_unattended_declaration_and_digest(tmp_path, unattended, flags):
    out = tmp_path / "out"
    _, before = bundle(unattended, out, *flags, "--value-lists")
    expected = ('String vocabulary for "polarity" (constraint "known_polarities", status proposed, modality deontic): '
                '["asserted", "negated", "speculated"]')
    prose = [name for name in before["artifacts"] if name.endswith((".txt", ".md"))]
    for name in prose:
        assert (out / name).read_text().splitlines().count(expected) == 1
    doc = json.loads(unattended.read_bytes())
    doc["constraints"][0]["allowed"].append("unknown")
    unattended.write_text(json.dumps(doc))
    _, after = bundle(unattended, out, *flags, "--value-lists")
    assert before["model"]["sha256"] != after["model"]["sha256"]
    for name in prose:
        assert before["artifacts"][name] != after["artifacts"][name]
    bundle(unattended, out, *flags)
    for name in prose:
        assert "String vocabulary for" not in (out / name).read_text()


def test_separate_labelled_declarations(tmp_path):
    doc = YAML(typ="safe").load(MODEL.read_text())
    rule = dict(doc["constraints"][0], status="proposed", source="common-sense",
                provenance={"library_entry": "polarity"})
    codes = ['Q"\nß', 'a', 'A', 'A']
    del rule["id"]
    doc["fact_types"][0]["constraints"] = [dict(rule, allowed=codes)]
    doc["constraints"].append(dict(rule, modality="deontic", id="alternative", allowed=["different"]))
    path = tmp_path / "case.orm.yaml"
    path.write_text(json.dumps(doc))
    first, index = bundle(path, tmp_path / "out", "--value-lists", "--guidelines")
    for name in index["artifacts"]:
        if name.endswith((".txt", ".md")):
            lines = (tmp_path / "out" / name).read_text().splitlines()
            assert [line for line in lines if line.startswith("String vocabulary for")] == [
                'String vocabulary for "polarity" (constraint "alternative", status proposed, modality deontic): ["different"]',
                ('String vocabulary for "polarity" (location "fact_types[assertion_has_polarity].constraints[0]", '
                f'status proposed, modality alethic): {json.dumps(sorted(set(codes)))}'),
            ]
    assert first == bundle(path, tmp_path / "out", "--value-lists", "--guidelines")[0]


@pytest.mark.parametrize(("flags", "expected"), [
    ([], "cd15774a06531e4f126747d7829e1fac01cea3b2803d3d8630df55f48522dc6e"),
    (["--guidelines"], "5a870a69d8a8cdd4c29649405e49043130cd1f31768fff4d23ba3f1b119049d2"),
    (["--value-lists"], "39728dda12f9020006b08a3de9e2f03664aa3d176a0970aed69c5790f5d6ba92"),
    (["--value-lists", "--guidelines"], "0d1a733d66dbd3421cc6da789fb7cfecb7835cb4e15dda3c369d1df002514a18"),
])
def test_v066_bundle_bytes(tmp_path, flags, expected, monkeypatch):
    from gnd.extract import service

    # Reproduce b3083a89's declared version and source spelling in the captured index.
    monkeypatch.setattr(service, "resolve_version", lambda: "0.6.6")
    monkeypatch.chdir(MODEL.parents[3])
    raw, _ = bundle(Path("tests/fixtures/models/polarity_codes.orm.yaml"), tmp_path, *flags)
    assert hashlib.sha256(raw).hexdigest() == expected


@pytest.mark.parametrize("labelled", [False, True])
def test_verify_preserves_out_of_list_literal_in_either_mode(tmp_path, unattended, labelled):
    model = unattended if labelled else MODEL
    outcomes = []
    for flags in ([], ["--value-lists"]):
        out = tmp_path / "bundle"
        _, index = bundle(model, out, *flags)
        schema = json.loads(next(out.glob("*.projection.schema.json")).read_text())
        responses = []
        for literal in ("asserted", "positive"):
            data = {"population": index["header_template"], "instances": {},
                    "facts": {"assertion_has_polarity": [{"assertion": "a", "polarity": literal}]}}
            jsonschema.validate(data, schema)
            path = tmp_path / "population.json"
            path.write_text(json.dumps(data))
            digest = index["artifacts"][next(out.glob("*.projection.schema.json")).name]["sha256"]
            sidecar = _write_sidecar(path, model, projection_sha256=digest)
            if flags:
                mismatch = run_main(["verify", str(model), str(path), "--artifacts", str(out), "--format", "json"])
                assert mismatch.returncode == 3 and b"sidecar disclosure differs" in mismatch.stdout
                sidecar.write_text(json.dumps(json.loads(sidecar.read_bytes()) | {"value_lists": True}))
            result = run_main(["verify", str(model), str(path), "--artifacts", str(out), "--format", "json"])
            assert result.returncode == (0 if labelled or literal == "asserted" else 1)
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


def test_advisory_exclusions_and_direct_targets():
    from gnd.documents import Model
    from gnd.extract.guidelines import labelled_code_lines

    doc = YAML(typ="safe").load(MODEL.read_text())
    rule = doc["constraints"][0]
    rule.update(status="proposed", modality="deontic")
    doc["object_types"].extend([
        {"id": "integer", "kind": "value", "name": "Number", "primitive": "Integer"},
        {"id": "child", "kind": "value", "name": "Child", "primitive": "String", "subtype_of": ["polarity"]},
    ])
    doc["constraints"].extend([
        dict(rule, object_type="integer", allowed=["1"]),
        dict(rule, allowed=["mixed", 1]),
        dict(rule, role_ref={"fact_type": "assertion_has_polarity", "role": "polarity"}),
        {k: v for k, v in rule.items() if k != "allowed"} | {"range": {"min": 1}},
    ])
    assert labelled_code_lines(Model.model_validate(doc)) == (
        ('String vocabulary for "polarity" (constraint "known_polarities", status proposed, modality deontic): '
        '["asserted", "negated", "speculated"]'),
    )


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
