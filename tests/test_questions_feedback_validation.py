"""Follow the public validation hints through repair and evaluation."""

import json
from copy import deepcopy
from time import monotonic

import pytest
from support.cli_runner import run_gnd_text
from support.documents import write_model, write_population
from support.v62_phase4_corpus import document, population_document

from gnd import api
from gnd.model import _rule_reading_placeholders

RULE = "$.fact_types[2].derivation_rule"
FILTER = {"left": "$rb", "operator": "<=", "right": 110}


def _fact(doc, identifier):
    return next(fact for fact in doc["fact_types"] if fact["id"] == identifier)


def _validate(tmp_path, doc, expected=()):
    source = json.dumps(doc).encode()
    model = write_model(tmp_path, source)
    code = 3 if expected else 0
    text = run_gnd_text("validate", str(model))
    assert model.read_bytes() == source
    wire = run_gnd_text("validate", str(model), "--format", "json")
    assert model.read_bytes() == source
    for result in (text, wire):
        assert result.returncode == code
        assert not result.stderr
    report = json.loads(wire.stdout)
    assert report == api.validate(model)
    assert model.read_bytes() == source
    assert report["exit_code"] == code
    assert report["outcome"] == ("ill_formed" if expected else "accepted")
    assert report["issues_total"] == len(expected)
    assert report["issues_truncated"] is False
    issues = report["issues"]
    assert [(i["rule_id"], i["path"], i["severity"]) for i in issues] == [
        (rule, path, "error") for rule, path in expected
    ]
    if issues:
        assert text.stdout == "".join(
            f"ERROR at {i['path']}: {i['message']} [{i['rule_id']}]\n" for i in issues
        )
    return report


@pytest.mark.parametrize("explicit", [False, True])
@pytest.mark.parametrize("side", ["left", "right"])
def test_post_aggregate_scope(tmp_path, explicit, side):
    doc = document()
    rule = _fact(doc, "scenario_sum")["derivation_rule"]
    path = RULE
    if explicit:
        rule["clauses"] = [{"body": rule.pop("body")}]
        rule = rule["clauses"][0]
        path = "$.fact_types.scenario_sum.derivation_rule.clauses[0]"
    nested = {"left": 110, "operator": ">=", "right": {"fn": "abs", "args": ["$rb"]}}
    rule["where"] = [FILTER if side == "left" else nested]
    expected = [
        ("semantic:aggregate-where-scope", f"{path}.aggregate"),
        ("semantic:derivation-term-unbound", f"{path}.where[0].{side}"),
    ]
    for issue in _validate(tmp_path, doc, expected)["issues"]:
        message = issue["message"]
        assert "where runs after the aggregate" in message
        assert "group variables and the aggregate result" in message
        assert "filter in a lower derived fact type, then aggregate over it" in message
        assert "Exact aggregates in derivation bodies" in message


def _observe(tmp_path, doc, amounts):
    model = write_model(tmp_path, json.dumps(doc))
    data = population_document()
    data["population"].update(model=model.name, covers=["observation"])
    observations = [
        {"scenario": "north", "sample": f"sample-{i}", "rb": amount}
        for i, amount in enumerate(amounts)
    ]
    data["facts"] = {"observation": observations}
    population = write_population(tmp_path, json.dumps(data))
    before = model.read_bytes(), population.read_bytes()
    result = api.check_with_extensions(model, population, fact_types=["scenario_sum"])
    assert (model.read_bytes(), population.read_bytes()) == before
    return result


def _assert_sum(result, total):
    (extension,) = result["extensions"]
    assert extension["fact_type"] == "scenario_sum"
    assert extension["status"] == "complete"
    assert extension["rows"] == [{"scenario": "north", "sum": total}]
    assert type(extension["rows"][0]["sum"]) is int


def _expose_amount(doc):
    roles = _fact(doc, "observation")["roles"]
    del next(role for role in roles if role["role_name"] == "rb")["redact"]


def test_filter_samples_before_summing(tmp_path):
    doc = document()
    _expose_amount(doc)
    amounts = [100, 100, 120]
    _assert_sum(_observe(tmp_path, doc, amounts), 320)

    rule = _fact(doc, "scenario_sum")["derivation_rule"]
    rule["where"] = [dict(FILTER, left="$sum")]
    _validate(tmp_path, doc)
    assert _observe(tmp_path, doc, amounts)["extensions"] == [
        {"fact_type": "scenario_sum", "status": "complete", "rows": []}
    ]

    lower = deepcopy(_fact(doc, "observation"))
    lower.update(id="eligible_sample", derivation="derived")
    lower["derivation_rule"] = {
        "body": rule["body"],
        "head": rule["body"][0]["bind"].copy(),
        "where": [FILTER],
    }
    doc["fact_types"].append(lower)
    del rule["where"]
    rule["body"] = [{"fact_type": lower["id"], "bind": lower["derivation_rule"]["head"].copy()}]
    _validate(tmp_path, doc)
    _assert_sum(_observe(tmp_path, doc, amounts), 200)


@pytest.mark.parametrize("defect", ["nonaggregate", "malformed", "head"])
def test_no_comparison_advice_for_other_errors(tmp_path, defect):
    doc = document()
    rule = _fact(doc, "scenario_sum")["derivation_rule"]
    if defect == "nonaggregate":
        del rule["aggregate"]
        rule["head"]["sum"] = "$rb"
        rule["where"] = [dict(FILTER, left="$missing")]
        expected = [("semantic:derivation-term-unbound", f"{RULE}.where[0].left")]
    elif defect == "malformed":
        rule["where"] = [False]
        expected = [("jsonschema:oneOf", RULE)]
    else:
        rule["head"]["sum"] = {"fn": "abs", "args": ["$missing"]}
        expected = [
            ("semantic:aggregate-head-scope", f"{RULE}.aggregate"),
            ("semantic:term-unbound", f"{RULE}.head[sum]"),
        ]
    for issue in _validate(tmp_path, doc, expected)["issues"]:
        assert "lower derived" not in issue["message"]
        assert "where runs after" not in issue["message"]


def test_reorder_complete_role_declarations(tmp_path):
    doc = document()
    fact = _fact(doc, "scenario_sum")
    fact["reading"] = "{Integer:sum} is the sum for {Scenario:scenario}"
    expected = [("semantic:reading-placeholders", "$.fact_types[id=scenario_sum].reading")]
    report = _validate(tmp_path, doc, expected)
    order = ["sum", "scenario"]
    assert report["issues"][0]["message"] == (
        "reading placeholder '{Integer:sum}' at position 0 does not name role 0's object type "
        "'scenario'. The placeholders are out of order. Suggested role order: " + ", ".join(order)
    )
    roles = {role["role_name"]: role for role in fact["roles"]}
    fact["roles"] = [roles[name] for name in order]
    _validate(tmp_path, doc)


def test_complete_repeated_role_order():
    doc = document()
    names = [f"slot_{i}" for i in range(10_000)]
    roles = [{"role_name": name, "object_type": "sample"} for name in names]
    roles.insert(0, {"role_name": "total", "object_type": "integer"})
    reading = "{Sample}" * len(names) + "{Integer}"
    doc["fact_types"] = [{"id": "batch", "roles": roles, "reading": reading}]
    start = monotonic()
    (issue,) = _rule_reading_placeholders(doc)
    assert monotonic() - start < 2
    assert issue.message == (
        "reading placeholder '{Sample}' at position 0 does not name role 0's object type "
        "'integer'. The placeholders are out of order. Suggested role order: "
        + ", ".join([*names, "total"])
    )


def test_customer_protected_observation(tmp_path, monkeypatch):
    monkeypatch.setenv("GND_DISCLOSURE", "customer")
    doc = document()
    sentinel = 81372659
    report = _validate(tmp_path, doc)
    assert report["redaction"] == {
        "mode": "applied",
        "declarations": [
            {"case_id": None, "source": "role", "fact_type": "observation", "roles": ["rb"]}
        ],
    }
    result = _observe(tmp_path, doc, [sentinel])
    assert result["extensions"] == [{"fact_type": "scenario_sum", "status": "protected"}]
    assert str(sentinel) not in json.dumps(result)
    _expose_amount(doc)
    _assert_sum(_observe(tmp_path, doc, [sentinel]), sentinel)
