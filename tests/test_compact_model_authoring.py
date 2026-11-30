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


def test_nested_terms_and_pinned_includes(tmp_path):
    import hashlib

    doc = compact()
    doc["object_types"][0]["primitive"] = "Integer"
    derived = doc["fact_types"][-1]
    clause = derived["derivation_rule"]
    clause["head"]["id"] = {"fn": "abs", "args": [{"fn": "neg", "args": ["$x"]}]}
    derived["derivation_rule"] = [clause, deepcopy(clause)]
    derived.pop("reading")
    derived["generate_reading"] = True
    raw = json.dumps(doc).encode()
    included = tmp_path / "vocab.json"
    included.write_bytes(raw)
    root = tmp_path / "root.json"
    root.write_text(json.dumps({"version": 5, "source": {"kind": "fixture"},
                                "includes": [{"id": "vocab", "path": included.name,
                                              "sha256": hashlib.sha256(raw).hexdigest()}]}))
    expanded = load_model(root).fact_types[-1]
    assert expanded["reading"] == "billable {item:id}"
    assert expanded["derivation_rule"] == {"clauses": [clause, clause]}
    assert included.read_bytes() == raw


def test_renamed_reversed_role_claims(tmp_path):
    doc = compact()
    base, derived = doc["fact_types"][0], doc["fact_types"][-1]
    base.update(id="input_pair", roles=[{"object_type": "item", "role_name": n} for n in ("id", "peer")],
                reading="{Item:id} precedes {Item:peer}")
    base.pop("constraints")
    derived.update(id="reversed_pair", roles=deepcopy(list(reversed(base["roles"]))), generate_reading=True)
    derived.pop("reading")
    clause = {"body": [{"fact_type": "input_pair", "bind": {"peer": "$b", "id": "$a"}}],
              "head": {"peer": "$b", "id": "$a"}}
    derived["derivation_rule"] = [clause]
    doc["fact_types"] = [base, derived]
    candidate = tmp_path / "compact.yaml"
    with candidate.open("w") as stream:
        YAML().dump(doc, stream)
    derived["reading"] = "reversed_pair {item:peer} {item:id}"
    derived.pop("generate_reading")
    derived["derivation_rule"] = {"clauses": [clause]}
    reference = tmp_path / "long.json"
    reference.write_text(json.dumps(doc))
    assert load_model(candidate).model_dump() == load_model(reference).model_dump()
    row = {"id": "a", "peer": "b"}
    pop = tmp_path / "population.json"
    pop.write_text(json.dumps({"population": {"model": candidate.name, "source": "fixture",
                                               "covers": ["input_pair", "reversed_pair"]},
                               "facts": {"input_pair": [row], "reversed_pair": [row]}}))
    result = api.check(candidate, pop)
    assert result["exit_code"] == 0
    assert result["verdicts"] == api.check(reference, pop)["verdicts"]
