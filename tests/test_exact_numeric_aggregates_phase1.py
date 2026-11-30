import json
from copy import deepcopy
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from gnd import api

FIXTURES = Path(__file__).parent / "fixtures/exact-numeric"


def count_model():
    doc = YAML(typ="safe").load((FIXTURES / "count.orm.yaml").read_text())
    rule = doc["fact_types"][-1]["derivation_rule"]
    rule["aggregate"]["domain"] = rule["body"].pop(0)
    return doc


def evaluate(tmp_path, model, facts, *, covers=None, version=1):
    m = tmp_path / "model.orm.json"
    p = tmp_path / "population.json"
    m.write_text(json.dumps(model))
    p.write_text(json.dumps({"format_version": version, "population": {"model": m.name, "source": "fixture",
                            "covers": list(facts) if covers is None else covers}, "facts": facts}))
    return api.check_with_extensions(m, p, fact_types=["reading_count"])


def rows():
    return {"catalogue": [{"id": "a"}, {"id": "b"}, {"id": "b"}],
            "reading": [{"id": "b", "amount": 1}, {"id": "b", "amount": 2},
                        {"id": "b", "amount": 2}, {"id": "outside", "amount": 5}],
            "reading_count": [{"id": "a", "n": 0}, {"id": "b", "n": 2}]}


def test_explicit_domain_counts(tmp_path):
    facts = rows()
    expected = facts["reading_count"]
    for source in (facts, {name: list(reversed(items)) for name, items in facts.items()}):
        report = evaluate(tmp_path, count_model(), source)
        assert report["report"]["exit_code"] == 0, report
        assert report["extensions"][0]["rows"] == expected
    facts["catalogue"] = []
    facts["reading_count"] = []
    report = evaluate(tmp_path, count_model(), facts)
    assert report["extensions"][0]["rows"] == []


@pytest.mark.parametrize("missing", ["reading", "catalogue"])
def test_uncovered_is_unavailable(tmp_path, missing):
    facts = rows()
    del facts[missing]
    result = evaluate(tmp_path, count_model(), facts)
    assert result["extensions"][0]["status"] == "unavailable"


def test_legacy_and_domain_validation(tmp_path):
    model = count_model()
    rule = model["fact_types"][-1]["derivation_rule"]
    rule["body"].insert(0, rule["aggregate"].pop("domain"))
    assert evaluate(tmp_path, model, rows())["report"]["exit_code"] == 1
    for domain, function in (({"fact_type": "catalogue", "bind": {"id": "$other"}}, "count"),
                             ({"fact_type": "catalogue", "bind": {"id": "$i"}}, "sum")):
        invalid = deepcopy(model)
        aggregate = invalid["fact_types"][-1]["derivation_rule"]["aggregate"]
        aggregate.update(domain=domain, fn=function)
        path = tmp_path / "invalid.orm.json"
        path.write_text(json.dumps(invalid))
        assert api.validate(path)["exit_code"] == 3


def test_catalog_row_bound(tmp_path):
    from gnd.extensions import DOMAIN_ROW_LIMIT

    facts = rows()
    facts["catalogue"] = [{"id": "a"}] * DOMAIN_ROW_LIMIT
    facts["reading_count"] = [{"id": "a", "n": 0}]
    assert evaluate(tmp_path, count_model(), facts)["extensions"][0]["rows"] == facts["reading_count"]
    facts["catalogue"].append({"id": "a"})
    assert evaluate(tmp_path, count_model(), facts)["extensions"][0]["status"] == "unavailable"


def test_compound_group_key(tmp_path):
    doc = count_model()
    for fact in doc["fact_types"]:
        fact["roles"].append({"object_type": "count", "role_name": "site"})
        fact["reading"] = fact["reading"].replace("{Count}", "{Count:n}") + " at {Count:site}"
    rule = doc["fact_types"][-1]["derivation_rule"]
    rule["head"]["site"] = "$site"
    rule["body"][0]["bind"]["site"] = "$site"
    rule["aggregate"]["domain"]["bind"]["site"] = "$site"
    facts = rows()
    for table in facts.values():
        for row in table:
            row["site"] = 1
    facts["catalogue"].append({"id": "b", "site": 2})
    facts["reading_count"].append({"id": "b", "n": 0, "site": 2})
    result = evaluate(tmp_path, doc, facts)
    assert result["report"]["exit_code"] == 0, result
    assert len(result["extensions"][0]["rows"]) == 3


def test_opaque_dependency_and_unrelated_opaque(tmp_path):
    doc = count_model()
    facts = rows()
    facts["reading"][0]["amount"] = {"$opaque": "unavailable"}
    assert evaluate(tmp_path, doc, facts, version=2)["extensions"][0]["status"] == "unavailable"
    facts = rows()
    extra = deepcopy(doc["fact_types"][0])
    extra["id"] = "unrelated_catalog"
    doc["fact_types"].append(extra)
    facts["unrelated_catalog"] = [{"id": {"$opaque": "unavailable"}}]
    assert evaluate(tmp_path, doc, facts, version=2)["extensions"][0]["rows"] == facts["reading_count"]


def test_intermediate_join_bound(tmp_path, monkeypatch):
    from gnd import extensions

    monkeypatch.setattr(extensions, "DOMAIN_ROW_LIMIT", 4)
    doc = count_model()
    body = doc["fact_types"][-1]["derivation_rule"]["body"]
    body.append({"fact_type": "reading", "bind": {"id": "$i", "amount": "$other"}})
    facts = rows()
    facts["reading"] = [{"id": "b", "amount": i} for i in range(2)]
    assert evaluate(tmp_path, doc, facts)["extensions"][0]["rows"] == facts["reading_count"]
    facts["reading"].append({"id": "b", "amount": 2})
    assert evaluate(tmp_path, doc, facts)["extensions"][0]["status"] == "unavailable"


def test_rules_export_refuses_domain():
    from gnd.export.pyrel_rules import _refuse_unsupported_model

    with pytest.raises(ValueError, match="count catalog"):
        _refuse_unsupported_model(count_model())
