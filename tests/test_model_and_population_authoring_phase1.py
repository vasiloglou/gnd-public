import hashlib
import json
from pathlib import Path

import pytest

from gnd import api
from gnd.model import ModelValidationError, load_model, load_model_bytes
from gnd.model._parsing import parse_scope

EXPLICIT = Path(__file__).parent / "fixtures/model-authoring/explicit.orm.json"


def compact():
    doc = json.loads(EXPLICIT.read_bytes())
    rules = [ft["constraints"][0] for ft in doc["fact_types"] if ft.get("constraints")]
    fields = ("source", "modality", "status", "provenance")
    doc["defaults"] = {"constraints": {key: rules[0][key] for key in fields}}
    for rule in rules:
        for field in fields:
            rule.pop(field)
    return doc


def test_defaults_match_explicit_model_and_check(tmp_path):
    path = tmp_path / EXPLICIT.name
    raw = json.dumps(compact()).encode()
    path.write_bytes(raw)
    assert load_model(path).model_dump() == load_model(EXPLICIT).model_dump()
    origins = load_model(path).constraint_default_origins
    assert len(origins) == 2 and origins[0].source == str(path)
    assert set(origins[0].fields) == {"source", "status", "modality", "provenance"}
    pop = tmp_path / "pop.json"
    pop.write_text(json.dumps({"population": {"source": "fixture", "model": EXPLICIT.name, "covers": ["request", "payment"]},
                               "facts": {"request": [{"id": "a"}], "payment": [{"id": "a"}]}}))
    assert api.check(path, pop)["verdicts"] == api.check(EXPLICIT, pop)["verdicts"]
    with parse_scope():
        for name in ("left.json", "right.json"):
            assert load_model_bytes(raw, source=name).constraint_default_origins[0].source == name
    assert path.read_bytes() == raw


def test_overrides_and_invalid_defaults(tmp_path):
    doc = compact()
    rule = doc["fact_types"][0]["constraints"][0]
    rule["modality"] = "deontic"
    rule["provenance"] = {"user_quote": "Local quote"}
    def load():
        return load_model_bytes(json.dumps(doc).encode(), source="declaring.json")
    checked = load()
    assert checked.fact_types[0]["constraints"][0]["provenance"] == {"user_quote": "Local quote"}
    assert set(checked.constraint_default_origins[0].fields) == {"source", "status"}
    rule["modality"] = None
    with pytest.raises(ModelValidationError) as invalid:
        load()
    assert "inherited from $.defaults.constraints" in str(invalid.value)
    rule["modality"] = "deontic"
    del doc["defaults"]["constraints"]["provenance"]
    with pytest.raises(ModelValidationError):
        load()
    for field, value in (("bogus", 1), ("source", False), ("provenance", [])):
        doc["defaults"]["constraints"] = {field: value}
        with pytest.raises(ModelValidationError, match="declaring.json"):
            load()


def test_each_included_file_and_attachment_owns_its_fields(tmp_path):
    includes = []
    for name, modality in (("left", "deontic"), ("right", "alethic")):
        doc = compact()
        obj = doc["object_types"][0]
        obj.update(id=name, name=name.title())
        fact = doc["fact_types"][0]
        fact.update(id=name + "_fact", reading="{" + name.title() + "} occurs")
        fact["roles"][0]["object_type"] = name
        doc.update(model_id=name, fact_types=[fact])
        doc["defaults"]["constraints"]["modality"] = modality
        file = tmp_path / (name + ".orm.json")
        file.write_text(json.dumps(doc))
        includes.append({"id": name, "path": file.name, "sha256": hashlib.sha256(file.read_bytes()).hexdigest()})
    defaults = compact()["defaults"]
    root = {"version": 5, "includes": includes, "defaults": defaults,
            "fact_type_constraints": [{"fact_type": "left_fact", "constraints": [{"type": "uniqueness", "roles": ["id"]}]}],
            "constraints": [{"type": "subset", "id": "self_subset",
                             "subset_role_seq": [{"fact_type": "left_fact", "role": "id"}],
                             "superset_role_seq": [{"fact_type": "left_fact", "role": "id"}]}]}
    path = tmp_path / "combined.orm.json"
    path.write_text(json.dumps(root))
    model = load_model(path)
    assert [f["constraints"][0]["modality"] for f in model.fact_types] == ["deontic", "alethic"]
    origins = model.constraint_default_origins
    assert len(origins) == len(set(origins)) == 4
    assert {Path(o.source).name for o in origins} == {"combined.orm.json", "left.orm.json", "right.orm.json"}
    assert {o.address for o in origins} >= {"$.constraints[0]", "$.fact_type_constraints[0].constraints[0]"}

    left = tmp_path / "left.orm.json"
    left_doc = json.loads(left.read_bytes())
    left_doc["defaults"]["constraints"]["status"] = "rejected"
    left.write_text(json.dumps(left_doc))
    root["includes"][0]["sha256"] = hashlib.sha256(left.read_bytes()).hexdigest()
    path.write_text(json.dumps(root))
    with pytest.raises(ModelValidationError) as invalid:
        load_model(path)
    assert "inherited from $.defaults.constraints" in str(invalid.value) and left.name in str(invalid.value)


def test_malformed_defaults_keep_service_refusals():
    from gnd.evolve.service import EvolutionError, _parse_model_text
    from gnd.model._includes import bytes_declare_includes

    text = '{"defaults":{"constraints":{"unknown":true}}}'
    assert not bytes_declare_includes(text.encode(), source="input.json")
    with pytest.raises(EvolutionError, match="validation failed"):
        _parse_model_text(text, label="candidate")


def test_expansion_budget_on_added_fields():
    from gnd.model._authoring import expand

    doc = {"defaults": {"constraints": {"status": "confirmed"}}, "constraints": [{}]}
    added = len(json.dumps("confirmed")) + len("status") + 4
    assert expand(doc, "fixture.json", added)["constraints"][0]["status"] == "confirmed"
    with pytest.raises(ModelValidationError, match="byte budget"):
        expand(doc, "fixture.json", added - 1)
