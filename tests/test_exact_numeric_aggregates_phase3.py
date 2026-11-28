import math
from decimal import Decimal
from fractions import Fraction

import pytest

from gnd.terms import evaluate_term
from tests.test_exact_numeric_aggregates_phase1 import count_model, evaluate
from tests.test_exact_numeric_aggregates_phase2 import guarded_check


def aggregate_case(tmp_path, kind, values, claim, function="sum"):
    model = count_model()
    result_kind = "Rational" if function == "avg" and kind in ("Decimal", "Rational") else kind
    model["object_types"][2]["primitive"] = kind
    model["object_types"].append({"id": "answer", "name": "Answer", "kind": "value", "primitive": result_kind})
    fact = model["fact_types"][-1]
    fact["roles"][1]["object_type"] = "answer"
    fact["reading"] = "{Item} has result {Answer}"
    rule = fact["derivation_rule"]
    del rule["aggregate"]["domain"]
    rule["aggregate"]["fn"] = function
    facts = {"reading": [{"id": "a", "amount": value} for value in values],
             "reading_count": [{"id": "a", "n": claim}]}
    return evaluate(tmp_path, model, facts)


@pytest.mark.parametrize(("kind", "values", "function", "expected"), [
    ("Decimal", ["0.1", "0.2", "0.10"], "sum", str(Decimal("0.1") + Decimal("0.2"))),
    ("Rational", ["1/3", "2/3"], "sum", "1/1"),
    ("Decimal", ["0.1", "0.2", "0.4"], "avg", "7/30"),
    ("Rational", ["-8/7", "-2/7"], "min", "-8/7"),
    ("Decimal", ["2", "11"], "max", "11"),
    ("Float", [1e16, 1.0, -1e16], "sum", 1.0),
    ("Number", [0.1, 0.2], "sum", float(Fraction(0.1) + Fraction(0.2)))])
def test_native_aggregate(tmp_path, kind, values, function, expected):
    for ordered in (values, list(reversed(values))):
        result = aggregate_case(tmp_path, kind, ordered, expected, function)
        assert result["report"]["exit_code"] == 0, result
        assert result["extensions"][0]["rows"] == [{"id": "a", "n": expected}]


def test_native_exact_fraction_comparison_and_legacy_binary(tmp_path):
    exact = {"fn": "add", "args": [{"rational": "1/10"}, {"rational": "2/10"}]}
    assert guarded_check(tmp_path, exact, "=", {"rational": "3/10"})["exit_code"] == 0
    div = lambda n: {"fn": "div", "args": [n, 10]}
    assert guarded_check(tmp_path, {"fn": "add", "args": [div(1), div(2)]}, "=", div(3))["exit_code"] == 1
    converted = {"fn": "to_binary64", "args": [{"rational": "1/10"}]}
    assert guarded_check(tmp_path, converted, "=", 0.1)["exit_code"] == 0


@pytest.mark.parametrize(("number", "answer"), [
    (Fraction(2**53 + 1, 2**53), 1.0),
    (Fraction(2**53 + 3, 2**53), 1.0 + 2**-51),
    (Fraction(-1, 2**1075), -0.0),
    (Fraction(1, 2**1074), math.ulp(0.0))])
def test_binary64_nearest_even(number, answer):
    wire = f"{number.numerator}/{number.denominator}"
    result = evaluate_term({"fn": "to_binary64", "args": [{"rational": wire}]}, {})
    assert result.value.hex() == answer.hex()


def test_overflow_does_not_emit_partial_rows(tmp_path):
    result = aggregate_case(tmp_path, "Float", [1.7e308, 1.6e308], 0.0)
    assert result["extensions"][0]["status"] == "unavailable"
    huge = "1" + "0" * 400
    assert evaluate_term({"fn": "to_binary64", "args": [{"decimal": huge}]}, {}).reason == "term:float-overflow"
    result = aggregate_case(tmp_path, "Rational", [f"1/{2**2500}", f"1/{3**1500}"], "0/1")
    assert result["extensions"][0]["status"] == "unavailable"


def test_contribution_bound_before_fold(tmp_path, monkeypatch):
    from gnd import extensions

    monkeypatch.setattr(extensions, "DOMAIN_ROW_LIMIT", 2)
    result = aggregate_case(tmp_path, "Decimal", ["1", "2"], "3")
    assert result["extensions"][0]["rows"] == [{"id": "a", "n": "3"}]
    excess = aggregate_case(tmp_path, "Decimal", ["1", "2", "2"], "3")
    assert excess["extensions"][0]["status"] == "unavailable"
    assert "contribution-limit" in excess["report"]["derivations"][0]["message"]


def test_extended_inputs_cannot_project_binary_results_into_integer(tmp_path):
    import json

    from gnd import api

    aggregate_case(tmp_path, "Float", [1.5, 3.5], 5.0)
    path = tmp_path / "model.orm.json"
    doc = json.loads(path.read_bytes())
    doc["object_types"][-1]["primitive"] = "Integer"
    path.write_text(json.dumps(doc))
    assert api.validate(path)["exit_code"] == 3


def test_new_arithmetic_rejects_mixed_or_excessive_operands():
    mixed = {"fn": "add", "args": [{"rational": "1/2"}, {"decimal": "0.5"}]}
    assert evaluate_term(mixed, {}).reason == "term:argument-type"
    magnitude = {"decimal": "9" * 700}
    assert evaluate_term({"fn": "mul", "args": [magnitude, magnitude]}, {}).reason == "term:exact-value-too-wide"


@pytest.mark.parametrize("sign", [1, -1])
def test_explicit_binary64_public_head(tmp_path, sign):
    model = count_model()
    model["object_types"][0]["primitive"] = "Rational"
    model["object_types"][1]["primitive"] = "Float"
    model["fact_types"] = [model["fact_types"][0], model["fact_types"][-1]]
    model["fact_types"][-1]["derivation_rule"] = {
        "body": [{"fact_type": "catalogue", "bind": {"id": "$i"}}],
        "head": {"id": "$i", "n": {"fn": "to_binary64", "args": ["$i"]}}}
    value = f"{sign * (2**53 + 1)}/{2**53}"
    facts = {"catalogue": [{"id": value}], "reading_count": [{"id": value, "n": sign * 1.0}]}
    report = evaluate(tmp_path, model, facts)
    assert report["report"]["exit_code"] == 0, report
    assert report["extensions"][0]["rows"] == facts["reading_count"]


def test_real_contribution_boundary_and_signed_zero(tmp_path):
    maximum = 10_000
    full = aggregate_case(tmp_path, "Float", [-0.0] * maximum, 0.0)
    assert full["extensions"][0]["rows"][0]["n"].hex() == (0.0).hex()
    excess = aggregate_case(tmp_path, "Float", [-0.0] * (maximum + 1), 0.0)
    assert excess["extensions"][0]["status"] == "unavailable"
    assert "contribution-limit" in excess["report"]["derivations"][0]["message"]


def test_partial_population_limit_across_groups(tmp_path, monkeypatch):
    from copy import deepcopy

    from gnd import extensions

    monkeypatch.setattr(extensions, "DOMAIN_ROW_LIMIT", 3)
    aggregate_case(tmp_path, "Float", [1.0], 1.0)
    import json
    model = json.loads((tmp_path / "model.orm.json").read_bytes())
    unrelated = deepcopy(model["fact_types"][0])
    unrelated["id"] = "unrelated"
    model["fact_types"].append(unrelated)
    facts = {"reading": [{"id": key, "amount": v} for key in ("a", "b") for v in (1, 2)],
             "unrelated": [{"id": {"$opaque": "unknown"}}], "reading_count": []}
    report = evaluate(tmp_path, model, facts, version=2)
    assert report["extensions"][0]["status"] == "unavailable"
    assert "contribution-limit" in report["report"]["derivations"][0]["message"]


@pytest.mark.parametrize("uncertain", [False, True])
@pytest.mark.parametrize("reversed_atoms", [False, True])
def test_large_filtered_source_keeps_its_single_match(tmp_path, uncertain, reversed_atoms):
    import json
    from copy import deepcopy

    aggregate_case(tmp_path, "Decimal", ["0"], "0")
    model = json.loads((tmp_path / "model.orm.json").read_bytes())
    body = model["fact_types"][-1]["derivation_rule"]["body"]
    body.append({"fact_type": "catalogue", "bind": {"id": "$i"}})
    if reversed_atoms:
        body.reverse()
    facts = {"catalogue": [{"id": "a"}], "reading": [{"id": "a", "amount": "0"}],
             "reading_count": [{"id": "a", "n": "0"}]}
    facts["reading"].extend({"id": f"other{i}", "amount": "1"} for i in range(10_000))
    if uncertain:
        unrelated = deepcopy(model["fact_types"][0])
        unrelated["id"] = "unrelated"
        model["fact_types"].append(unrelated)
        facts["unrelated"] = [{"id": {"$opaque": "unknown"}}]
    result = evaluate(tmp_path, model, facts, version=2)
    assert result["report"]["exit_code"] == 0, result
    assert result["extensions"][0]["rows"] == facts["reading_count"]
