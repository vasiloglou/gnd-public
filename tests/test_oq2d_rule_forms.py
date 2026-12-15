"""Phase OQ2d: which of combined, largest of, how many and grew fastest today's rules express.

The measurement runs on the regression case: the four questions are written
with joins, negation, aggregates and exact arithmetic, and the checker's own
evaluator returns their rows. The same answers are then put to ``gnd check``
as claims, right and wrong. The forms themselves are tested on unrelated
material in ``test_oq4a_question_rules.py``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support import oq_rules as fixture

from gnd import api
from gnd.population import load_population

FIRMS = ["Alderbrook Pantry plc", "Birchmoor Haulage plc", "Cobwell Instruments plc"]
SET = {"question_compares_firm": [{"firm": firm} for firm in FIRMS]}
#: question -> (result fact type, the roles that pick the asked row, the wrong value to claim in its place)
FORMS = {
    "Q11": ("compared_firms_operating_profit_for_period", {"period": "2026-Q2"}, {"amount": "37850001"}),
    "Q12": ("compared_firm_has_largest_revenue", {"period": "2026-Q2"}, {"firm": "Birchmoor Haulage plc"}),
    "Q13": ("compared_firm_grew_fastest", {"earlier": "2026-Q1", "later": "2026-Q2"}, {"firm": "Alderbrook Pantry plc"}),
    "Q14": ("firm_reports_number_of_divisions", {"firm": "Birchmoor Haulage plc", "period": "2026-Q3"}, {"count": 3}),
}


@pytest.fixture(scope="module")
def rules() -> dict[str, Any]:
    return case.load_json(fixture.RULES)


@pytest.fixture(scope="module")
def bound(rules, tmp_path_factory):
    from gnd import questionrules

    return questionrules.Bound(case.REPAIRED, questionrules.load_rules(fixture.RULES))


@pytest.fixture(scope="module")
def extensions(rules, tmp_path_factory):
    workspace = tmp_path_factory.mktemp("measured")
    model = fixture.write_rules_model(case.REPAIRED, workspace, rules)
    population = case.write_claim(case.POPULATIONS / "repaired.pop.json", workspace, SET)
    wanted = [fact["id"] for fact in rules["fact_types"] if fact.get("derivation_rule")]
    result = api.check_with_extensions(model, population, fact_types=wanted, max_rows=10000)
    assert {row["status"] for row in result["extensions"]} == {"complete"}, result["report"]
    return {row["fact_type"]: row["rows"] for row in result["extensions"]}


def _cases(*questions: str) -> list[dict[str, Any]]:
    return [item for item in fixture.question_cases()["cases"] if item["question"] in questions]


def test_m1_the_four_forms_are_written_with_what_the_language_has(rules: dict[str, Any]) -> None:
    """Combined is a sum, how many is a count, largest of and grew fastest are a negated 'is exceeded'."""
    declared = {fact["id"]: fact.get("derivation_rule") for fact in rules["fact_types"]}
    assert declared["compared_firms_operating_profit_for_period"]["aggregate"]["fn"] == "sum"
    assert declared["firm_reports_number_of_divisions"]["aggregate"]["fn"] == "count"
    for result, helper in (("compared_firm_has_largest_revenue", "compared_firm_revenue_is_exceeded"),
                           ("compared_firm_grew_fastest", "compared_firm_growth_is_exceeded")):
        assert [atom["fact_type"] for atom in declared[result]["negate"]] == [helper]
        assert "aggregate" not in declared[result] and declared[helper]["where"]
    # No question of the file is marked as one the language cannot express.
    assert not [question for question in rules["questions"] if "inexpressible" in question]
    assert {question["id"]: question["answer"] for question in rules["questions"]
            if question["id"] in FORMS} == dict.fromkeys(FORMS, "computed")


def test_m1_the_checkers_evaluator_returns_the_answer_key_for_the_four(bound) -> None:
    population = load_population(case.POPULATIONS / "repaired.pop.json")
    results = bound.answer(population, _cases(*FORMS))
    assert [(item["question"], item["outcome"]) for item in results] == [(name, "pass") for name in FORMS]
    assert all(item["rows"] for item in results)


def test_m1_the_set_of_firms_is_a_role_the_case_fills(bound) -> None:
    """The same rule over two of the three firms answers for those two: the set is data, not part of the rule."""
    population = load_population(case.POPULATIONS / "repaired.pop.json")
    asked = {"id": "two", "question": "Q12", "parameters": {"firms": FIRMS[1:], "quarter": "2026-Q2"},
             "expect": [{"firm": "Cobwell Instruments plc"}]}
    (result,) = bound.answer(population, [asked])
    gold = case.load_yaml(case.EXPECTED / "facts.yaml")
    wanted = case.ANSWERERS["Q12"](gold, asked["parameters"])
    assert wanted != case.ANSWERERS["Q12"](gold, {"firms": FIRMS, "quarter": "2026-Q2"})
    assert result["rows"] == wanted and (result["outcome"] == "pass") is (wanted == asked["expect"])


def _claimed(tmp_path: Path, rules: dict[str, Any], extensions: dict[str, Any], name: str, *, wrong: bool) -> int:
    fact_type, asked, change = FORMS[name]
    # The model declares the result and what it reads, and the population claims each of them whole.
    needed = fixture.rule_closure(rules, fact_type)
    claims = {name: [dict(row) for row in extensions[name]] for name in needed if name in extensions}
    picked = [row for row in claims[fact_type] if all(str(row[role]) == str(value) for role, value in asked.items())]
    assert len(picked) == 1, (name, picked)
    if wrong:
        picked[0].update(change)
    sets = {name: rows for name, rows in SET.items() if name in needed}
    model = fixture.write_rules_model(case.REPAIRED, tmp_path, rules, only=needed)
    population = case.write_claim(case.POPULATIONS / "repaired.pop.json", tmp_path, {**sets, **claims})
    return case.gnd("check", model, population).returncode


@pytest.mark.parametrize("name", sorted(FORMS))
def test_m2_gnd_check_accepts_the_right_claim_and_refuses_a_wrong_one(
        tmp_path: Path, rules: dict[str, Any], extensions: dict[str, Any], name: str) -> None:
    key = case.load_yaml(case.EXPECTED / "answers.yaml")["answers"]
    fact_type, asked, _change = FORMS[name]
    question = next(item for item in rules["questions"] if item["id"] == name)
    returns = question["results"][0]["returns"]
    picked = [row for row in extensions[fact_type] if all(str(row[role]) == str(value) for role, value in asked.items())]
    # The row the claim is about is the answer key's row for the question.
    (instance,) = [item for item in fixture.question_cases(key)["cases"] if item["question"] == name]
    assert [{column: str(row[role]) for column, role in returns.items()} for row in picked] == instance["expect"]
    assert _claimed(tmp_path / "right", rules, extensions, name, wrong=False) == 0
    assert _claimed(tmp_path / "wrong", rules, extensions, name, wrong=True) == 1


def test_m2_ranking_by_absolute_change_is_a_wrong_claim_for_grew_fastest() -> None:
    """The wrong claim of Q13 above is the firm whose revenue rose most in amount, not in proportion."""
    gold = case.load_yaml(case.EXPECTED / "facts.yaml")
    asked = {"firms": FIRMS, "quarter1": "2026-Q1", "quarter2": "2026-Q2"}
    change = {firm: case.growth(gold, firm, asked) for firm in FIRMS}
    by_amount = max(FIRMS, key=lambda firm: change[firm][1])
    by_proportion = max(FIRMS, key=lambda firm: change[firm][0])
    assert by_amount == FORMS["Q13"][2]["firm"] != by_proportion
    assert case.ANSWERERS["Q13"](gold, asked) == [{"firm": by_proportion}]


def test_m3_a_tie_returns_both_firms(tmp_path: Path, bound) -> None:
    ledger = {row["id"]: row for row in case.load_yaml(case.EXPECTED / "ledger.yaml")["inputs"]}["tie-case"]
    document = case.load_json(case.POPULATIONS / "repaired.pop.json")
    for change in ledger["content"]["changed"]:
        (row,) = [row for row in document["facts"]["observation_has_amount"] if row["observation"] == change["id"]]
        row.update(change["set"])
    tied = tmp_path / "tie.pop.json"
    tied.write_text(json.dumps(document), encoding="utf-8")
    wanted = ledger["expected"]
    asked = next(item for item in fixture.question_cases()["cases"] if item["id"] == wanted["question"])
    (result,) = bound.answer(load_population(tied), [{**asked, "expect": wanted["rows"]}])
    assert result["outcome"] == "pass" and len(result["rows"]) == 2
    assert sorted(row["firm"] for row in result["rows"]) == sorted(row["firm"] for row in wanted["rows"])
    # Without the change one firm is largest, so the two rows come from the tie and not from the rule.
    (before,) = bound.answer(load_population(case.POPULATIONS / "repaired.pop.json"), [asked])
    assert before["outcome"] == "pass" and len(before["rows"]) == 1


def test_count_uses_the_divisions_parent_and_ignores_repeated_observations(bound, tmp_path):
    document = case.load_json(case.POPULATIONS / "repaired.pop.json")
    facts = document["facts"]
    # Two observations about one Retail division still contribute one division.
    for rows in facts.values():
        for row in list(rows):
            if row.get("observation") == "B-4":
                clone = {**row, "observation": "second"}
                if "line_ref" in row:
                    clone["line_ref"] = "second"
                rows.append(clone)
    path = tmp_path / "copy.pop.json"
    for owner, count in [(FIRMS[1], 2), (FIRMS[0], 1)]:
        # Now both observations point at the other firm's division with the same name.
        division = next(row["division"] for row in facts["division_of_firm"] if row["firm"] == owner
                        and {"division": row["division"], "name": "Retail"} in facts["division_has_name"])
        for row in facts["observation_for_division"]:
            if row["observation"] in ("B-4", "second"):
                row["division"] = division
        path.write_text(json.dumps(document))
        (item,) = bound.answer(load_population(path), _cases("Q14"))
        assert item["rows"] == [{"count": count}]
        assert item["outcome"] == ("pass" if count == 2 else "fail")


def test_external_id_is_not_a_primitive_to_count(tmp_path, rules):
    from copy import deepcopy

    direct = deepcopy(rules)
    fact = next(item for item in direct["fact_types"] if item["id"] == FORMS["Q14"][0])
    fact["derivation_rule"]["aggregate"].update(of="$o_division", over=["$o_division"])
    candidate = fixture.write_rules_model(case.REPAIRED, tmp_path, direct)
    result = case.gnd("validate", candidate)
    assert result.returncode == 3 and b"aggregate" in result.stderr + result.stdout
