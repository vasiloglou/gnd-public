import json
from fractions import Fraction

import pytest
from ruamel.yaml import YAML

from gnd import api, exact_numbers
from gnd.model import load_model
from gnd.population import load_population
from gnd.terms import compare_terms
from tests.test_exact_numeric_aggregates_phase1 import FIXTURES, count_model, evaluate


def measured(tmp_path, kind, amounts):
    model = YAML(typ="safe").load((FIXTURES / "legacy-decimal.orm.yaml").read_text())
    model["object_types"][1]["primitive"] = kind
    m, p = tmp_path / "m.orm.json", tmp_path / "p.json"
    m.write_text(json.dumps(model))
    p.write_text(json.dumps({"population": {"source": "fixture", "model": m.name, "covers": ["measured"]},
                             "facts": {"measured": [{"id": str(i), "amount": v} for i, v in enumerate(amounts)]}}))
    return m, p


def test_large_decimals_and_legacy(tmp_path):
    amounts = ["9007199254740992.01", "9007199254740992.02"]
    assert api.check(*measured(tmp_path, "Decimal", amounts))["exit_code"] == 0
    assert api.check(*measured(tmp_path, "Number", list(map(float, amounts))))["exit_code"] == 1
    m, p = measured(tmp_path, "Rational", ["-8/4", "-2/1"])
    assert api.check(m, p)["exit_code"] == 1
    pop = load_population(p, model=load_model(m))
    assert [r["amount"] for r in pop.facts["measured"]] == ["-2/1", "-2/1"]


@pytest.mark.parametrize(("kind", "text", "canonical"), [
    ("Decimal", "-000.000", "0"), ("Decimal", "+0001.2500", "1.25"),
    ("Rational", "-00/001", "0/1"), ("Rational", "30/040", "3/4"),
    ("Decimal", "2" * 1024, "2" * 1024)])
def test_exact_round_trip(kind, text, canonical):
    value = exact_numbers.parse(kind, text)
    assert str(value) == canonical
    assert Fraction(value) == Fraction(text)
    assert exact_numbers.parse(kind, json.loads(json.dumps(value))) == value


@pytest.mark.parametrize(("kind", "value"), [("Decimal", 0.1), ("Rational", True),
    ("Decimal", "١"), ("Decimal", "1e3"), ("Decimal", "NaN"), ("Decimal", "0" * 1025),
    ("Rational", "1/0"), ("Rational", "1/-2"), ("Rational", "1.0")])
def test_native_rejects_invalid_exact(tmp_path, kind, value):
    assert api.check(*measured(tmp_path, kind, [value]))["exit_code"] == 3


def test_exact_catalog_group_identity(tmp_path):
    doc = count_model()
    doc["object_types"][0]["primitive"] = "Rational"
    facts = {"catalogue": [{"id": "1/2"}, {"id": "2/4"}, {"id": "-8/4"}],
             "reading": [{"id": "3/6", "amount": 1}],
             "reading_count": [{"id": "-2/1", "n": 0}, {"id": "1/2", "n": 1}]}
    result = evaluate(tmp_path, doc, facts)
    assert result["report"]["exit_code"] == 0, result
    assert result["extensions"][0]["rows"] == facts["reading_count"]
    assert compare_terms("<", {"decimal": "2"}, {"decimal": "11"}, {}).value is True
    assert not compare_terms("=", {"rational": "1/2"}, {"decimal": "0.5"}, {}).available


def test_typed_writer_round_trip(tmp_path):
    import runpy

    from gnd.codegen.service import _cmd_codegen

    m, _ = measured(tmp_path, "Decimal", ["000.50"])
    project = tmp_path / "generated"
    assert _cmd_codegen(str(m), str(project), typed_rows=True) == 0
    typed = runpy.run_path(str(next(project.glob("*/typed_rows.py"))))
    row = typed["Row_measured"](id="a", amount="000.500")
    document = typed["make_population"]([row], covers=["measured"]).to_document()
    assert document["facts"]["measured"][0]["amount"] == "0.5"
    path = tmp_path / "round-trip.json"
    path.write_text(json.dumps(document))
    assert typed["read_population"](path).to_document() == document
