import json
from copy import deepcopy
from io import StringIO

import pytest
from ruamel.yaml import YAML

from gnd import api
from gnd.model import ModelValidationError, load_model, load_model_bytes
from tests.test_model_and_population_authoring_phase1 import compact


@pytest.mark.parametrize("suffix", ["json", "yaml"])
def test_compact_clauses_and_readings_match_explicit_models(tmp_path, suffix):
    doc = compact()
    fact = doc["fact_types"][-1]
    clause = fact["derivation_rule"]
    second = deepcopy(clause)
    second["body"][0]["fact_type"] = "payment"
    fact["derivation_rule"] = [clause, second]
    del fact["reading"]
    fact["generate_reading"] = True
    explicit = deepcopy(doc)
    ef = explicit["fact_types"][-1]
    del ef["generate_reading"]
    ef["reading"] = "billable {item:id}"
    ef["derivation_rule"] = {"clauses": ef["derivation_rule"]}

    buf = StringIO()
    YAML().dump(doc, buf)
    raw = json.dumps(doc) if suffix == "json" else buf.getvalue()
    candidate = tmp_path / f"model.{suffix}"
    candidate.write_text(raw)
    reference = tmp_path / "reference.json"
    reference.write_text(json.dumps(explicit))
    assert load_model(candidate).model_dump() == load_model(reference).model_dump()
    pop = tmp_path / "input.json"
    pop.write_text(json.dumps({"population": {"source": "fixture", "model": candidate.name,
                                               "covers": ["request", "payment"]},
                               "facts": {"request": [{"id": "alpha"}], "payment": [{"id": "beta"}]}}))
    assert api.check(candidate, pop)["verdicts"] == api.check(reference, pop)["verdicts"]
    assert candidate.read_text() == raw


def test_repeated_types_and_order():
    doc = compact()
    fact = doc["fact_types"][0]
    del fact["reading"]
    fact.update(generate_reading=True, roles=[{"role_name": name, "object_type": "item"}
                                               for name in ("peer", "id")])
    doc["fact_types"] = [fact]
    model = load_model_bytes(json.dumps(doc).encode(), source="roles.json")
    assert model.fact_types[0]["reading"] == "request {item:peer} {item:id}"


@pytest.mark.parametrize("clauses", [[], [None], [{"clauses": []}], [{"head": {"id": "$x"}}]])
def test_invalid_clause_list(clauses):
    doc = compact()
    doc["fact_types"][-1]["derivation_rule"] = clauses
    with pytest.raises(ModelValidationError):
        load_model_bytes(json.dumps(doc).encode(), source="bad.json")


@pytest.mark.parametrize("directive,explicit", [(False, False), (True, True), (1, False)])
def test_invalid_reading_request(directive, explicit):
    doc = compact()
    fact = doc["fact_types"][0]
    if not explicit:
        del fact["reading"]
    fact["generate_reading"] = directive
    with pytest.raises(ModelValidationError, match="generate_reading"):
        load_model_bytes(json.dumps(doc).encode(), source="bad.json")
