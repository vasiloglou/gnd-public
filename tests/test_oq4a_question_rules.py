"""Phase OQ4a: the question-rules skill, its rules file and the check of rules against cases.

The gate runs the fourteen regression questions: their rules are a test
fixture, not skill content. The reader and the check are tested on the skill's
own worked example, a shop that hires out tools, which shares no name with the
regression case.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support import oq_rules as fixture

SKILL = case.REPO_ROOT / "src" / "gnd" / "skills" / "gnd-question-rules"
EXAMPLES = SKILL / "examples"
MODEL = EXAMPLES / "model.orm.yaml"
HIRES = EXAMPLES / "hires.pop.json"
RULES = EXAMPLES / "questions.rules.yaml"
CASES = EXAMPLES / "questions.cases.yaml"


def _check(model: Any, rules: Any, population: Any, cases: Any) -> tuple[int, dict[str, Any]]:
    result = case.gnd("rules", "check", model, rules, "--population", population, "--cases", cases)
    assert result.returncode in (0, 1), result.stderr
    return result.returncode, json.loads(result.stdout)


def _written(tmp_path: Path, name: str, document: Any) -> Path:
    path = tmp_path / name
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def _rules(tmp_path: Path, change, name: str = "rules.json") -> Path:
    document = case.load_yaml(RULES)
    change(document)
    return _written(tmp_path, name, document)


def _cases(tmp_path: Path, *cases: dict[str, Any], name: str = "cases.json") -> Path:
    return _written(tmp_path, name, {"format": "gnd-question-cases-v1", "cases": list(cases)})


def _refused(tmp_path: Path, rules: Any = RULES, cases: Any = CASES, population: Any = HIRES) -> str:
    result = case.gnd("rules", "check", MODEL, rules, "--population", population, "--cases", cases)
    assert result.returncode == 3 and result.stdout == b"", result.stderr
    return result.stderr.decode()


# --- R1: the skill and its worked example ---

def test_r1_the_worked_example_passes_its_cases() -> None:
    assert case.gnd("validate", MODEL).returncode == 0
    code, report = _check(MODEL, RULES, HIRES, CASES)
    assert code == 0 and report["format"] == "gnd-question-rules-report-v1"
    assert report["counts"] == {"pass": 6} and report["questions"] == 4
    assert report["inexpressible"] == [] and report["without_a_case"] == []
    answers = {item["case"]: (item["answer"], item["rows"]) for item in report["cases"]}
    assert answers["tools-due-ac-10"][0] == "reported" and len(answers["tools-due-ac-10"][1]) == 2
    assert answers["total-owed-ac-10"] == ("computed", [{"total": "42.5"}])
    assert answers["tools-on-hire-ac-10"] == ("computed", [{"count": 2}])
    # Two customers owe the same and both are returned.
    assert sorted(row["customer"] for row in answers["owes-most-all"][1]) == ["AC-10", "AC-20"]


def test_r1_the_skill_names_the_classes_the_forms_and_the_commands() -> None:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for needle in ("`reported`", "`computed`", "`inexpressible`", "fn: sum", "fn: count", "fn: max",
                   "gnd rules check", "A set is a role"):
        assert needle in text, needle
    declared = {fact["id"] for fact in case.load_yaml(RULES)["fact_types"]}
    for name in ("customer_has_tool_due", "customer_owes", "customer_has_number_of_tools", "compared_customer_owes_most"):
        assert name in declared and f"`{name}`" in text, name
    for page in ("rules-format.md",):
        assert f"(references/{page})" in text and (SKILL / "references" / page).is_file()


def test_r1_the_example_shares_no_name_with_the_regression_case() -> None:
    gold = case.load_yaml(case.EXPECTED / "facts.yaml")
    names = {row["firm"] for row in gold["observations"]} | set(gold["reports"])
    text = "".join(path.read_text(encoding="utf-8") for path in sorted(EXAMPLES.iterdir()))
    assert names and not [name for name in names if name in text]
    regression = {fact["id"] for fact in case.load_yaml(case.REPAIRED)["fact_types"]}
    assert not regression & {fact["id"] for fact in case.load_yaml(MODEL)["fact_types"]}


# --- The reader and the check, on the tool-hire example ---

def test_x1_a_wrong_expectation_fails_with_the_difference_counted(tmp_path: Path) -> None:
    cases = _cases(tmp_path,
                   {"id": "short", "question": "tools-due", "parameters": {"customer": "AC-10"},
                    "expect": [{"tool": "T-drill", "due": "2026-03-02"}]},
                   {"id": "other", "question": "tools-due", "parameters": {"customer": "AC-10"},
                    "expect": [{"tool": "T-drill", "due": "2026-03-02"}, {"tool": "T-saw", "due": "2026-03-09"}]},
                   {"id": "none", "question": "tools-due", "parameters": {"customer": "AC-99"}, "expect": []})
    code, report = _check(MODEL, RULES, HIRES, cases)
    found = {item["case"]: (item["outcome"], item["missing"], item["surplus"]) for item in report["cases"]}
    assert code == 1 and found == {"short": ("fail", 0, 1), "other": ("fail", 1, 1), "none": ("pass", 0, 0)}
    # Three questions have no case, and that alone keeps the exit at 1.
    assert report["without_a_case"] == ["owes-most", "tools-on-hire", "total-owed"]
    alone = _cases(tmp_path, {"id": "none", "question": "tools-due", "parameters": {"customer": "AC-99"}, "expect": []},
                   name="alone.json")
    code, report = _check(MODEL, RULES, HIRES, alone)
    assert code == 1 and report["counts"] == {"pass": 1}


def test_x1_a_sum_adds_once_for_each_hire_whatever_its_charge(tmp_path: Path) -> None:
    document = case.load_json(HIRES)
    next(row for row in document["facts"]["hire_has_charge"] if row["hire"] == "H-5")["charge"] = "18.00"
    population = _written(tmp_path, "same.pop.json", document)
    cases = _cases(tmp_path, {"id": "twice", "question": "total-owed", "parameters": {"customer": "AC-30"},
                              "expect": [{"total": "36"}]})
    _code, report = _check(MODEL, RULES, population, cases)
    assert report["cases"][0]["outcome"] == "pass", report["cases"][0]


def test_x1_values_are_compared_as_their_type_compares_them(tmp_path: Path) -> None:
    cases = _cases(tmp_path,
                   {"id": "padded", "question": "total-owed", "parameters": {"customer": "AC-10"}, "expect": [{"total": "42.500"}]},
                   {"id": "text", "question": "tools-on-hire", "parameters": {"customer": "AC-10"}, "expect": [{"count": "2"}]},
                   {"id": "name", "question": "tools-due", "parameters": {"customer": "ac-10"}, "expect": []})
    _code, report = _check(MODEL, RULES, HIRES, cases)
    # A decimal is equal to itself with a trailing zero, a count to its text; an account number is text and exact.
    assert [item["outcome"] for item in report["cases"]] == ["pass", "pass", "pass"]


def test_x1_a_set_holds_only_the_members_of_its_own_case(tmp_path: Path) -> None:
    cases = _cases(tmp_path,
                   {"id": "all", "question": "owes-most", "parameters": {"customers": ["AC-10", "AC-20", "AC-30"]},
                    "expect": [{"customer": "AC-10"}, {"customer": "AC-20"}]},
                   {"id": "one", "question": "owes-most", "parameters": {"customers": ["AC-30"]}, "expect": [{"customer": "AC-30"}]},
                   {"id": "absent", "question": "owes-most", "parameters": {"customers": ["AC-77"]}, "expect": []})
    _code, report = _check(MODEL, RULES, HIRES, cases)
    assert [item["outcome"] for item in report["cases"]] == ["pass", "pass", "pass"], report["cases"]


def test_x1_a_reported_answer_may_not_aggregate_however_far_down(tmp_path: Path) -> None:
    def reported(name: str):
        def change(document: dict[str, Any]) -> None:
            next(item for item in document["questions"] if item["id"] == name)["answer"] = "reported"
        return change
    assert "carries no aggregate" in _refused(tmp_path, _rules(tmp_path, reported("total-owed")))
    # owes-most has no aggregate of its own; it reads one two rules down.
    assert "aggregate" not in next(fact for fact in case.load_yaml(RULES)["fact_types"]
                                   if fact["id"] == "compared_customer_owes_most")["derivation_rule"]
    assert "carries no aggregate" in _refused(tmp_path, _rules(tmp_path, reported("owes-most")))
    code, _report = _check(MODEL, _rules(tmp_path, lambda document: None), HIRES, CASES)
    assert code == 0


def test_x1_a_question_that_cannot_be_written_is_reported_and_never_passes(tmp_path: Path) -> None:
    def add(document: dict[str, Any]) -> None:
        document["questions"].append({"id": "median-charge", "needs": ["N9"],
                                      "inexpressible": "A median needs an ordering the language does not have."})
    rules = _rules(tmp_path, add)
    code, report = _check(MODEL, rules, HIRES, CASES)
    assert code == 1 and report["counts"] == {"pass": 6}
    assert report["inexpressible"] == [{"question": "median-charge",
                                        "reason": "A median needs an ordering the language does not have."}]
    asked = _cases(tmp_path, {"id": "m", "question": "median-charge", "parameters": {}, "expect": [{"charge": "18"}]})
    code, report = _check(MODEL, rules, HIRES, asked)
    assert code == 1 and report["cases"][0]["outcome"] == "inexpressible"

    def both(document: dict[str, Any]) -> None:
        document["questions"][0]["inexpressible"] = "no"
    assert "has its reason and no rule" in _refused(tmp_path, _rules(tmp_path, both, "both.json"))


def test_x1_a_rule_that_reads_a_redacted_role_prints_no_row(tmp_path: Path) -> None:
    document = case.load_yaml(MODEL)
    next(fact for fact in document["fact_types"] if fact["id"] == "hire_due_on")["redact"] = True
    result = case.gnd("rules", "check", _written(tmp_path, "model.orm.yaml", document), RULES,
                      "--population", HIRES, "--cases", CASES)
    report = json.loads(result.stdout)
    found = {item["case"]: item for item in report["cases"]}
    assert result.returncode == 1 and b"2026-03-0" not in result.stdout
    assert found["tools-due-ac-10"]["outcome"] == "protected" and "rows" not in found["tools-due-ac-10"]
    assert found["total-owed-ac-10"]["outcome"] == "pass"   # a rule that reads no redacted role is answered


def test_x1_the_rules_file_is_bound_for_the_check_and_never_written_into_the_model(tmp_path: Path) -> None:
    before = MODEL.read_bytes(), RULES.read_bytes(), HIRES.read_bytes()
    _check(MODEL, RULES, HIRES, CASES)
    assert (MODEL.read_bytes(), RULES.read_bytes(), HIRES.read_bytes()) == before
    declared = {fact["id"] for fact in case.load_yaml(MODEL)["fact_types"]}
    assert not declared & {fact["id"] for fact in case.load_yaml(RULES)["fact_types"]}

    def clash(document: dict[str, Any]) -> None:
        document["fact_types"][0]["id"] = "hire_by_customer"
        document["questions"][0]["results"][0]["fact_type"] = "hire_by_customer"
    assert "already declares 'hire_by_customer'" in _refused(tmp_path, _rules(tmp_path, clash))


@pytest.mark.parametrize("name, change, needle", [
    ("format", lambda d: d.update(format="gnd-question-rules-v2"), "$.format"),
    ("twice", lambda d: d["questions"].append(dict(d["questions"][0])), "appears twice"),
    ("answer", lambda d: d["questions"][0].update(answer="guessed"), "$.questions[0].answer"),
    ("stored", lambda d: d["questions"][0]["results"][0].update(fact_type="question_compares_customer"), "derived fact type"),
    ("unknown", lambda d: d["questions"][0]["results"][0].update(fact_type="hire_by_customer"), "derived fact type"),
    ("role", lambda d: d["questions"][0]["results"][0]["returns"].update(tool="implement"), "no role 'implement'"),
    ("empty", lambda d: d["questions"][0]["results"][0].update(returns={}), "at least 1"),
    ("set", lambda d: d["questions"][3]["sets"]["customers"].update(fact_type="customer_owes"), "asserted fact type"),
    ("extra", lambda d: d["questions"][0].update(note="x"), "$.questions[0]"),
    ("rule", lambda d: d["fact_types"][0]["derivation_rule"]["body"][0]["bind"].pop("customer"), "refuses the declarations"),
    ("list", lambda d: d.update(questions="all"), "$.questions"),
])
def test_x1_a_rules_file_that_is_not_one_is_refused_with_its_place(tmp_path: Path, name: str, change, needle: str) -> None:
    assert needle in _refused(tmp_path, _rules(tmp_path, change)), name


@pytest.mark.parametrize("name, item, needle", [
    ("question", {"id": "a", "question": "tools-overdue", "parameters": {}, "expect": []}, "no question 'tools-overdue'"),
    ("missing", {"id": "a", "question": "tools-due", "parameters": {}, "expect": []}, "takes ['customer']"),
    ("surplus", {"id": "a", "question": "tools-due", "parameters": {"customer": "AC-10", "tool": "T-saw"}, "expect": []},
     "takes ['customer']"),
    ("scalar", {"id": "a", "question": "owes-most", "parameters": {"customers": "AC-10"}, "expect": []}, "a set parameter is a list"),
    ("several", {"id": "a", "question": "tools-due", "parameters": {"customer": ["AC-10"]}, "expect": []}, "holds one value"),
    ("float", {"id": "a", "question": "total-owed", "parameters": {"customer": "AC-10"}, "expect": [{"total": 42.5}]},
     "expected a Decimal value"),
    ("row", {"id": "a", "question": "tools-due", "parameters": {"customer": "AC-10"}, "expect": [{}]}, "expected at least 1 and at most 64 entries"),
    ("expect", {"id": "a", "question": "tools-due", "parameters": {"customer": "AC-10"}}, "$.cases[0]"),
])
def test_x1_a_case_that_does_not_fit_its_question_is_refused(tmp_path: Path, name: str, item: dict[str, Any], needle: str) -> None:
    assert needle in _refused(tmp_path, cases=_cases(tmp_path, item)), name


def test_x1_files_that_do_not_read(tmp_path: Path) -> None:
    absent = tmp_path / "absent.json"
    for arguments in ((absent, RULES, HIRES, CASES), (MODEL, absent, HIRES, CASES), (MODEL, RULES, absent, CASES),
                      (MODEL, RULES, HIRES, absent)):
        result = case.gnd("rules", "check", arguments[0], arguments[1], "--population", arguments[2], "--cases", arguments[3])
        assert result.returncode == 66 and result.stdout == b"", arguments
    for text in ("[1, 2]", "{", "format: gnd-question-rules-v1\nquestions: &a [*a]\n"):
        hostile = tmp_path / "hostile.yaml"
        hostile.write_text(text, encoding="utf-8")
        assert _refused(tmp_path, rules=hostile)
        assert _refused(tmp_path, cases=hostile)
    other = _written(tmp_path, "other.pop.json", {"population": {"model": "m", "model_id": "urn:example:other",
                                                                 "source": "fixture", "covers": []}, "facts": {}})
    assert _refused(tmp_path, population=other)


def test_x1_the_library_call_returns_the_command_report() -> None:
    from gnd import questionrules
    code, report, message = questionrules.run(MODEL, RULES, HIRES, CASES)
    assert (code, message) == (0, None) and report == _check(MODEL, RULES, HIRES, CASES)[1]


# --- R2: the fourteen regression questions ---

@pytest.fixture(scope="module")
def regression_cases(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return _written(tmp_path_factory.mktemp("cases"), "questions.cases.json", fixture.question_cases())


def _fourteen(report: dict[str, Any]) -> None:
    assert report["questions"] == 14 and report["inexpressible"] == [] and report["without_a_case"] == []
    assert report["counts"] == {"pass": len(report["cases"])} and len(report["cases"]) == 18
    assert len({item["question"] for item in report["cases"]}) == 14
    assert all(item["rows"] for item in report["cases"])


def test_r2_gate_the_rules_fixture_classes_every_question() -> None:
    from gnd import questionrules
    rules = questionrules.load_rules(fixture.RULES)
    classes = {question["id"]: question["answer"] for question in rules["questions"]}
    assert sorted(classes) == [f"Q{number:02d}" for number in range(1, 15)]
    assert {name for name, answer in classes.items() if answer == "computed"} == set(classes)
    needs = {need["id"] for need in case.project_needs("repaired")["needs"]}
    assert {name for question in rules["questions"] for name in question["needs"]} == needs


def test_raw_repaired_population_answers_all_questions(regression_cases: Path) -> None:
    code, report = _check(case.REPAIRED, fixture.RULES, case.POPULATIONS / "repaired.pop.json", regression_cases)
    assert code == 0
    _fourteen(report)
    by_question = [item["rows"] for item in report["cases"] if item["question"] == "Q08"]
    assert [len(rows) for rows in by_question] == [2, 1]
    assert all(set(row) == {"share_percent", "completed"} for row in by_question[0])
    assert set(by_question[1][0]) == {"amount", "completed"}
    rules = case.load_json(fixture.RULES)
    assert [q["id"] for q in rules["questions"] if not q["needs"]] == ["Q12", "Q13"]


APPROVALS = case.REPO_ROOT / "src/gnd/examples/approvals/model.orm.yaml"
STATE = APPROVALS.parent / "state.pop.yaml"


def _projection(fact, identifier="answer_row"):
    bind = {role["role_name"]: "$" + role["role_name"] for role in fact["roles"]}
    return {"id": identifier, "reading": fact["reading"], "roles": fact["roles"],
            "derivation": "derived", "storage": "computed",
            "derivation_rule": {"body": [{"fact_type": fact["id"], "bind": bind}], "head": bind}}


def _one_rule(fact, returns, parameters=None):
    return {"format": "gnd-question-rules-v1", "fact_types": [_projection(fact)],
            "questions": [{"id": "read", "answer": "reported",
                           "results": [{"fact_type": "answer_row", "parameters": parameters or {}, "returns": returns}]}]}


def _ask(rows, key="one", **parameters):
    return {"id": key, "question": "read", "parameters": parameters, "expect": rows}


def _fact(model, name):
    return next(f for f in model["fact_types"] if f["id"] == name)


def test_approvals_exact_columns_and_numeric_key(tmp_path):
    rules = _one_rule(_fact(case.load_yaml(APPROVALS), "expense_reimbursed"),
                      {"cost": "amount", "day": "paid_on"}, {"claim": "expense"})
    row = {"cost": "120", "day": "2026-09-30"}
    cases = _cases(tmp_path, _ask([row, row], claim="40"), _ask([{"cost": 120}], "short", claim=40),
                   _ask([{**row, "extra": 0}], "extra", claim=40), _ask([], "empty", claim=41),
                   _ask([{"cost": 0, "day": row["day"]}], "zero", claim=41))
    code, report = _check(APPROVALS, _written(tmp_path, "rules.json", rules), STATE, cases)
    assert code == 1
    assert [r["outcome"] for r in report["cases"]] == ["pass", "fail", "fail", "pass", "fail"]
    assert report["cases"][0]["rows"] == [{"cost": 120, "day": row["day"]}]


@pytest.mark.parametrize("mode", ["internal", "customer"])
def test_approvals_protected_dependency_and_coverage(tmp_path, mode):
    model = case.load_yaml(APPROVALS)
    fact = _fact(model, "expense_approved_by")
    parent = _projection(fact, "helper")
    model["fact_types"].append(parent)
    rules = _written(tmp_path, "rules.json", _one_rule(parent, {"who": "approver"}))
    cases = _cases(tmp_path, _ask([]))
    population = case.load_yaml(STATE)

    def run(expected):
        result = case.gnd("--disclosure", mode, "rules", "check", _written(tmp_path, "m.json", model), rules,
                          "--population", _written(tmp_path, "p.json", population), "--cases", cases)
        assert result.returncode == (0 if expected == "pass" else 1), result.stderr
        assert b"carol" not in result.stdout + result.stderr
        (item,) = json.loads(result.stdout)["cases"]
        assert item["outcome"] == expected
        assert ("rows" in item) == (expected == "pass")

    fact["redact"] = True
    run("protected")
    del fact["redact"]
    population["facts"].pop(fact["id"])
    population["population"]["covers"].remove(fact["id"])
    run("unavailable")
    population["population"]["covers"].append(fact["id"])
    run("pass")


def test_set_cases_in_both_orders_and_empty_input(tmp_path):
    rules = case.load_yaml(RULES)
    common = rules["questions"][-1]
    rules["questions"].append({**common, "id": "another"})
    rules_file = _written(tmp_path, "rules.json", rules)
    asks = [{"id": key, "question": question, "parameters": {"customers": members},
             "expect": [{"customer": name} for name in answer]}
            for key, question, members, answer in [
                ("tie", "owes-most", ["AC-20", "AC-10"], ["AC-10", "AC-20"]),
                ("empty", "another", [], []),
                ("one", "another", ["AC-30"], ["AC-30"]),
                ("repeat", "owes-most", ["AC-10", "AC-20", "AC-20"], ["AC-20", "AC-10"])]]
    asks.append(case.load_yaml(CASES)["cases"][0])
    for items in (asks, list(reversed(asks))):
        _, report = _check(MODEL, rules_file, HIRES, _cases(tmp_path, *items))
        assert report["counts"] == {"pass": 5}
        assert [item["case"] for item in report["cases"]] == [a["id"] for a in items]


@pytest.mark.parametrize("where", ["model", "rules", "alternate"])
def test_untested_hidden_computation(tmp_path, where):
    model = case.load_yaml(MODEL)
    charge = _fact(model, "hire_has_charge")
    helper = _projection(charge, "changed")
    rule = helper["derivation_rule"]
    rule["head"] = {**rule["head"], "charge": {"fn": "add", "args": ["$charge", "$charge"]}}
    if where == "alternate":
        helper["derivation_rule"] = {"clauses": [_projection(charge)["derivation_rule"], rule]}
    rules = _one_rule(helper, {"money": "charge"})
    (model if where == "model" else rules)["fact_types"].append(helper)
    rules["questions"].append({"id": "other", "inexpressible": "No primitive key."})
    cases = _cases(tmp_path, {"id": "other", "question": "other", "expect": []})
    for answer, code in [("reported", 3), ("computed", 1)]:
        rules["questions"][0]["answer"] = answer
        result = case.gnd("rules", "check", _written(tmp_path, "m.json", model), _written(tmp_path, "r.json", rules),
                          "--population", HIRES, "--cases", cases)
        assert result.returncode == code, result.stderr
        if code == 3:
            assert not result.stdout and b"computed" in result.stderr
        else:
            assert json.loads(result.stdout)["without_a_case"] == ["read"]


@pytest.mark.parametrize("defect", ["names", "parameters", "returns", "needs", "objects", "sets", "shadow"])
def test_bad_untested_declarations_before_evaluation(tmp_path, defect, monkeypatch):
    from gnd import checker

    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("evaluated before validation"))
    rules = case.load_yaml(RULES)
    q = rules["questions"][0]
    first = q["results"][0]
    if defect == "names":
        q["results"].append({**first, "parameters": {}})
    elif defect == "parameters":
        q["results"].append({**first, "parameters": {"customer": "due"}})
    elif defect == "returns":
        q["results"].append({**first, "returns": {"tool": "due"}})
    elif defect == "needs":
        q["needs"] = ["one", "one"]
    elif defect == "objects":
        rules["object_types"].append(case.load_yaml(MODEL)["object_types"][0])
    elif defect == "sets":
        q["sets"] = {"customer": rules["questions"][-1]["sets"]["customers"]}
    else:
        rules["questions"][-1]["sets"]["others"] = rules["questions"][-1]["sets"]["customers"]
    assert _refused(tmp_path, _written(tmp_path, "r.json", rules), _cases(tmp_path, case.load_yaml(CASES)["cases"][2]))


def test_invalid_late_parameter_precedes_evaluation(tmp_path, monkeypatch):
    from gnd import checker

    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("evaluated before validation"))
    first = case.load_yaml(CASES)["cases"][0]
    assert _refused(tmp_path, cases=_cases(tmp_path, first, {**first, "id": "bad", "parameters": {"customer": True}}))


@pytest.mark.parametrize("kind,value,equivalent,wrong,bad", [
    ("DateTime", "2025-01-02T00:00:00.50Z", "2025-01-01T19:00:00.5-05:00", "2025-01-02T00:00:00Z", "bad"),
    ("String", "001", "001", "1", 1),
    ("Boolean", True, True, False, 1),
    ("Integer", 1, "1", 2, True),
    ("Decimal", "1.10", "1.100", "1.11", "11/10"),
    ("Duration", 7, "7", 0, -1),
    ("Rational", "1/2", "2/4", "1/3", "1/0"),
    ("Number", 1.5, "1.5", 1.51, "nan"),
    ("Float", 1.5, "1.5", 1.51, "1e9999"),
])
def test_typed_comparison(tmp_path, kind, value, equivalent, wrong, bad):
    model = case.load_yaml(MODEL)
    model["object_types"].append({"id": "sample", "name": "Sample", "kind": "value", "primitive": kind})
    fact = {"id": "observed", "reading": "{Sample} is observed", "roles": [{"object_type": "sample", "role_name": "x"}]}
    model["fact_types"].append(fact)
    model = _written(tmp_path, "m.json", model)
    rules = _written(tmp_path, "r.json", _one_rule(fact, {"v": "x"}))
    pop = case.load_json(HIRES)
    pop["population"]["covers"].append("observed")
    pop["facts"]["observed"] = [{"x": value}]
    population = _written(tmp_path, "p.json", pop)
    code, report = _check(model, rules, population, _cases(tmp_path, _ask([{"v": equivalent}]), _ask([{"v": wrong}], "wrong")))
    assert code == 1 and [r["outcome"] for r in report["cases"]] == ["pass", "fail"]
    result = case.gnd("rules", "check", model, rules, "--population", population,
                      "--cases", _cases(tmp_path, _ask([{"v": bad}])))
    assert result.returncode == 3 and not result.stdout


@pytest.fixture
def checker_calls(monkeypatch):
    from gnd import checker

    calls = []
    original = checker.check

    def count(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(checker, "check", count)
    return calls


def test_256_distinct_evaluations_and_the_next(tmp_path, checker_calls):
    from time import monotonic

    entries = [{"id": str(n), "question": "owes-most", "parameters": {"customers": [str(n)]}, "expect": []}
               for n in range(257)]
    assert "256" in _refused(tmp_path, cases=_cases(tmp_path, *entries))
    assert not checker_calls
    start = monotonic()
    _, report = _check(MODEL, RULES, HIRES, _cases(tmp_path, *entries[:256]))
    assert len(checker_calls) == 256 and report["counts"] == {"pass": 256}
    assert monotonic() - start < 45


def test_full_division_key_in_both_directions(tmp_path):
    fact = _fact(case.load_yaml(case.REPAIRED), "division_has_name")
    rules = _one_rule(fact, {"unit": "division"}, {"label": "name"})
    rules["questions"].append({"id": "by_key", "answer": "reported",
                               "results": [{"fact_type": "answer_row", "parameters": {"unit": "division"},
                                            "returns": {"label": "name"}}]})
    rules_path = _written(tmp_path, "r.json", rules)
    pop = case.load_json(case.POPULATIONS / "repaired.pop.json")
    keys = [{"division_of_firm": {"firm": firm}, "division_has_name": {"name": "Retail"}}
            for firm in ("Alderbrook Pantry plc", "Birchmoor Haulage plc")]
    cases = _cases(tmp_path, _ask([{"unit": key} for key in keys], label="Retail"),
                   {"id": "lookup", "question": "by_key", "parameters": {"unit": keys[1]}, "expect": [{"label": "Retail"}]})
    for rows in pop["facts"].values():
        for row in rows:
            if "division" in row:
                row["division"] = "renamed-" + row["division"]
    population = _written(tmp_path, "p.json", pop)
    code, report = _check(case.REPAIRED, rules_path, population, cases)
    assert code == 0 and report["counts"] == {"pass": 2}
    assert len(report["cases"][0]["rows"]) == 2 and "renamed" not in json.dumps(report)
    for bad in ("Retail", {"division_has_name": {"name": "Retail"}}):
        bad_cases = _cases(tmp_path, _ask([{"unit": bad}], label="Retail"), name="bad.json")
        result = case.gnd("rules", "check", case.REPAIRED, rules_path, "--population", population, "--cases", bad_cases)
        assert result.returncode == 3 and not result.stdout
    absent = {**keys[0], "division_of_firm": {"firm": "Absent plc"}}
    for item in (_ask([{"unit": absent}], label="Retail"),
                 {"id": "lookup", "question": "by_key", "parameters": {"unit": absent}, "expect": []}):
        result = case.gnd("rules", "check", case.REPAIRED, rules_path, "--population", population,
                          "--cases", _cases(tmp_path, item, name="absent.json"))
        assert result.returncode == 3 and not result.stdout and b"unresolved external key" in result.stderr
    pop["facts"]["division_of_firm"][2]["firm"] = "Alderbrook Pantry plc"
    result = case.gnd("rules", "check", case.REPAIRED, rules_path, "--population",
                      _written(tmp_path, "ambiguous.json", pop), "--cases", cases)
    assert result.returncode == 3 and not result.stdout


def test_only_exercised_questions_require_population_keys(tmp_path):
    model = case.load_yaml(case.REPAIRED)
    rules = _one_rule(_fact(model, "acquisition_announced_on"), {"day": "date"})
    rules["fact_types"].append(_projection(_fact(model, "division_has_name"), "units"))
    rules["questions"].append({"id": "units", "answer": "reported",
                               "results": [{"fact_type": "units", "returns": {"unit": "division"}}]})
    pop = case.load_json(case.POPULATIONS / "repaired.pop.json")
    pop["facts"]["division_of_firm"].pop()
    population = _written(tmp_path, "partial.json", pop)
    path = _written(tmp_path, "rules.json", rules)
    dated = _ask([{"day": "2026-01-20"}, {"day": "2026-07-15"}, {"day": "2026-04-09"}])
    code, report = _check(case.REPAIRED, path, population, _cases(tmp_path, dated))
    assert code == 1 and report["counts"] == {"pass": 1} and report["without_a_case"] == ["units"]
    units = {"id": "units", "question": "units", "expect": []}
    for items in ([units], [units, dated], [dated, units]):
        result = case.gnd("rules", "check", case.REPAIRED, path, "--population", population,
                          "--cases", _cases(tmp_path, *items))
        assert result.returncode == 3 and not result.stdout and b"incomplete external key" in result.stderr


@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_hostile_values_and_io(tmp_path, mode):
    for data, status in [(b'{"x":NaN}', 3), (b'{"format":1e9999}', 3), (b"[" * 9000, 3),
                         (b"9" * 10000, 3), (b" " * (4 * 1024 * 1024 + 1), 3),
                         ((b'{"format":"gnd-question-cases-v1","cases":[{"id":"bad","question":"tools-due",'
                          b'"parameters":{"customer":{"$opaque":"HIDDEN"}},"expect":[]}]}'), 3),
                         (None, 74)]:
        path = tmp_path / "hostile.json"
        if data is not None:
            path.write_bytes(data)
        for rules, cases in ((RULES, path if data else tmp_path), (path if data else tmp_path, CASES)):
            result = case.gnd("--disclosure", mode, "rules", "check", MODEL, rules, "--population", HIRES, "--cases", cases)
            assert result.returncode == status and not result.stdout, result.stderr
            assert b"HIDDEN" not in result.stderr and b"Traceback" not in result.stderr


def test_joint_extension_budget(tmp_path):
    from time import monotonic

    fact = _fact(case.load_yaml(MODEL), "hire_of_tool")
    rules = _one_rule(fact, {"tool": "tool"})
    rules["fact_types"].append(_projection(fact, "another"))
    rules["questions"][0]["results"].append({"fact_type": "another", "returns": {"tool": "tool"}})
    r = _written(tmp_path, "r.json", rules)
    pop = case.load_json(HIRES)
    rows = [{"hire": str(n), "tool": str(n)} for n in range(5001)]
    cases = _cases(tmp_path, _ask([{"tool": str(i)} for i in range(5000)]))
    pop["facts"]["hire_of_tool"] = rows[:-1]
    start = monotonic()
    code, report = _check(MODEL, r, _written(tmp_path, "p.json", pop), cases)
    assert code == 0 and len(report["cases"][0]["rows"]) == 5000
    pop["facts"]["hire_of_tool"] = rows
    assert "10000" in _refused(tmp_path, r, cases, _written(tmp_path, "p.json", pop))
    assert monotonic() - start < 30


def test_composed_rule_shares_reference_snapshots(tmp_path, monkeypatch):
    """One reference load per model (base, extended), independent of case count."""
    from gnd import artifacts, checker

    include = _written(tmp_path, "included.json", case.load_yaml(MODEL))
    doc = case.load_json(HIRES)
    name = "hire_has_charge"
    ref = _written(tmp_path, "ref.json", {
        "population": {**doc["population"], "covers": [name]}, "facts": {name: doc["facts"].pop(name)}})
    doc["population"]["covers"].remove(name)
    doc["instances"] = {"tool": ["T-unused"]}
    population = _written(tmp_path, "input.json", doc)
    root = {"version": 5, "model_id": doc["population"]["model_id"],
            "source": {"kind": "text-conversation", "mode": "one-shot"},
            "object_types": [], "fact_types": [],
            "includes": [{"id": "part", "path": include.name, "sha256": case.sha256_file(include)}],
            "reference_populations": [{"id": "fees", "path": ref.name, "fact_types": [name],
                                       "sha256": case.sha256_file(ref)}]}
    model = _written(tmp_path, "root.json", root)
    before = {p: p.read_bytes() for p in (model, include, ref, population)}
    read = artifacts.read_regular_bounded_at
    check = checker.check
    reads, calls = [], []

    def observed_read(descriptor, path, **kwargs):
        if path == ref.name:
            reads.append(path)
        return read(descriptor, path, **kwargs)

    def check_owner(model, pop, **kwargs):
        assert name not in pop.facts and pop.instances == doc["instances"]
        calls.append(model)
        return check(model, pop, **kwargs)

    monkeypatch.setattr(artifacts, "read_regular_bounded_at", observed_read)
    monkeypatch.setattr(checker, "check", check_owner)
    cases = case.load_yaml(CASES)["cases"]
    cases.extend({**cases[-1], "id": str(i), "parameters": {"customers": ["AC-30", str(i)]},
                  "expect": [{"customer": "AC-30"}]} for i in range(8))
    code, report = _check(model, RULES, population, _cases(tmp_path, *cases))
    assert code == 0 and report["counts"] == {"pass": 14}
    assert len(reads) == 2 and len(calls) == 11 and all(m is calls[0] for m in calls)
    assert {p: p.read_bytes() for p in before} == before
    wrong = _written(tmp_path, "owner.json", case.load_json(HIRES))
    result = case.gnd("rules", "check", model, RULES, "--population", wrong, "--cases", CASES)
    assert result.returncode == 3 and not result.stdout and len(calls) == 11


@pytest.mark.parametrize("cited", [True, False])
def test_unattended_root_uses_only_its_declared_passage(tmp_path, cited):
    import shutil

    source = case.load_yaml(case.REPO_ROOT / "tests/fixtures/unattended/conforming.orm.yaml")
    root = case.load_yaml(case.PINNED_ROOT)
    if cited:
        root.update(source=source["source"], object_types=source["object_types"][:2])
    included = case.PINNED_ROOT.parent / root["includes"][0]["path"]
    shutil.copyfile(included, tmp_path / included.name)
    fact = case.load_yaml(included)["fact_types"][0]
    rules = _one_rule(fact, {"where": "exchange"})
    pop = {"population": {"model": "root.json", "model_id": root["model_id"], "source": "fixture", "covers": [fact["id"]]},
           "facts": {fact["id"]: [{"firm": "Example", "exchange": "L"}]}}
    result = case.gnd("rules", "check", _written(tmp_path, "root.json", root), _written(tmp_path, "r.json", rules),
                      "--population", _written(tmp_path, "p.json", pop), "--cases", _cases(tmp_path, _ask([{"where": "L"}])))
    if cited:
        assert result.returncode == 0 and json.loads(result.stdout)["counts"] == {"pass": 1}, result.stderr
    else:
        assert result.returncode == 3 and b"passage" in result.stderr and not result.stdout


def test_one_case_two_projections_and_both_column_differences(tmp_path):
    rules = case.load_yaml(RULES)
    q = rules["questions"][0]
    q["results"].append({**q["results"][0], "returns": {"tool": "tool"}})
    asks = case.load_yaml(CASES)["cases"][0]
    rows = asks["expect"] + [{"tool": "T-drill"}, {"tool": "T-sander"}]
    cases = _cases(tmp_path, {**asks, "expect": rows}, {**asks, "id": "missing"},
                   {**asks, "id": "extra", "expect": [*rows, {"tool": "T-drill", "unexpected": 1}]})
    _, report = _check(MODEL, _written(tmp_path, "r.json", rules), HIRES, cases)
    assert [(r["outcome"], r["missing"], r["surplus"]) for r in report["cases"]] == [
        ("pass", 0, 0), ("fail", 0, 2), ("fail", 1, 0)]


def test_per_case_row_cap_across_projections(tmp_path):
    fact = _fact(case.load_yaml(MODEL), "hire_of_tool")
    rules = _one_rule(fact, {"tool": "tool"})
    rules["questions"][0]["results"].append({"fact_type": "answer_row", "returns": {"asset": "tool"}})
    pop = case.load_json(HIRES)
    pop["facts"]["hire_of_tool"] = [{"hire": str(n), "tool": str(n)} for n in range(5001)]
    assert "10000" in _refused(tmp_path, _written(tmp_path, "r.json", rules), _cases(tmp_path, _ask([])),
                               _written(tmp_path, "p.json", pop))


def test_case_and_evidence_limits(tmp_path):
    from time import monotonic

    start = monotonic()
    fact = _fact(case.load_yaml(MODEL), "hire_of_tool")
    rules = _written(tmp_path, "r.json", _one_rule(fact, {"tool": "tool"}))
    pop = case.load_json(HIRES)
    rows = [{"hire": "H-1", "tool": "z" * 6500}]
    pop["facts"]["hire_of_tool"] = rows
    items = [_ask([], str(i)) for i in range(5001)]
    code, report = _check(MODEL, rules, _written(tmp_path, "p.json", pop), _cases(tmp_path, *items[:5000]))
    assert code == 1 and report["counts"] == {"fail": 5000}
    assert 32_000_000 < len(json.dumps(report)) <= 32 * 1024 * 1024
    assert "5000" in _refused(tmp_path, rules, _cases(tmp_path, *items))
    rows[0]["tool"] = "z" * 6800
    assert "32 MiB" in _refused(tmp_path, rules, _cases(tmp_path, *items[:5000]), _written(tmp_path, "p.json", pop))
    assert monotonic() - start < 30


def test_expected_and_cumulative_row_limits(tmp_path):
    from time import monotonic

    start = monotonic()
    rows = [{"count": 2}] * 10000
    items = [{"id": str(n), "question": "tools-on-hire", "parameters": {"customer": "AC-10"}, "expect": rows}
             for n in range(10)]
    items[-1]["expect"] = rows[:-13]  # 3 extension rows and 10 distinct projected rows
    _, report = _check(MODEL, RULES, HIRES, _cases(tmp_path, *items))
    assert report["counts"] == {"pass": 10}
    items[-1]["expect"].append({"count": 2})
    assert "100000" in _refused(tmp_path, cases=_cases(tmp_path, *items))
    assert "10000" in _refused(tmp_path, cases=_cases(tmp_path, {**items[0], "expect": [*rows, {"count": 2}]}))
    assert monotonic() - start < 30


def test_inexpressible_expectations_share_the_extension_row_budget(tmp_path):
    fact = _fact(case.load_yaml(MODEL), "hire_of_tool")
    rules = _one_rule(fact, {"tool": "tool"}, {"hire": "hire"})
    rules["questions"].append({"id": "median", "inexpressible": "No ordering."})
    path = _written(tmp_path, "rules.json", rules)
    pop = case.load_json(HIRES)
    pop["facts"]["hire_of_tool"] = [{"hire": str(n), "tool": str(n)} for n in range(8000)]
    population = _written(tmp_path, "pop.json", pop)
    # 92,000 expected rows plus 8,000 extension rows. The filter projects none.
    items = [{"id": str(n), "question": "median", "expect": [{"amount": 1}] * 9200} for n in range(10)]
    items.append(_ask([], hire="missing"))
    code, report = _check(MODEL, path, population, _cases(tmp_path, *items))
    assert code == 1 and report["counts"] == {"inexpressible": 10, "pass": 1}
    items[0]["expect"].append({"amount": 1})
    assert "100000 cumulative rows" in _refused(tmp_path, path, _cases(tmp_path, *items), population)


def test_work_is_charged_for_rows_times_cases_even_when_no_row_matches(tmp_path):
    from time import monotonic

    fact = _fact(case.load_yaml(MODEL), "hire_of_tool")
    rules = _written(tmp_path, "r.json", _one_rule(fact, {"tool": "tool"}, {"hire": "hire"}))
    pop = case.load_json(HIRES)
    pop["facts"]["hire_of_tool"] = [{"hire": str(n), "tool": str(n)} for n in range(1000)]
    population = _written(tmp_path, "p.json", pop)
    items = [_ask([], str(n), hire="missing") for n in range(1000)]
    start = monotonic()
    code, report = _check(MODEL, rules, population, _cases(tmp_path, *items[:990]))
    assert code == 0 and report["counts"] == {"pass": 990}
    assert "work limit" in _refused(tmp_path, rules, _cases(tmp_path, *items), population)
    assert monotonic() - start < 30


def test_set_and_question_ceilings(tmp_path):
    from time import monotonic

    start = monotonic()
    items = [str(n) for n in range(1000)]
    ask = {"id": "set", "question": "owes-most", "parameters": {"customers": items}, "expect": []}
    _, report = _check(MODEL, RULES, HIRES, _cases(tmp_path, ask))
    assert report["counts"] == {"pass": 1}
    items.append("one-more")
    assert "1000" in _refused(tmp_path, cases=_cases(tmp_path, ask))
    document = {"format": "gnd-question-rules-v1", "fact_types": [],
                "questions": [{"id": str(n), "inexpressible": "No primitive identity at this grain."} for n in range(500)]}
    code, report = _check(MODEL, _written(tmp_path, "r.json", document), HIRES, _cases(tmp_path))
    assert code == 1 and len(report["without_a_case"]) == len(report["inexpressible"]) == 500
    document["questions"].append({"id": "extra", "inexpressible": "No primitive key."})
    assert "500" in _refused(tmp_path, _written(tmp_path, "r.json", document))
    assert monotonic() - start < 30


def test_extension_count_limit(tmp_path):
    from time import monotonic

    fact = _fact(case.load_yaml(MODEL), "hire_of_tool")
    start = monotonic()
    for count in (64, 65):
        rules = {"format": "gnd-question-rules-v1", "fact_types": [], "questions": []}
        asks = []
        for i in range(count):
            name = f"result_{i}"
            rules["fact_types"].append(_projection(fact, name))
            rules["questions"].append({"id": name, "answer": "reported",
                                       "results": [{"fact_type": name, "returns": {"tool": "tool"}}]})
            asks.append({"id": name, "question": name, "expect": [{"tool": row["tool"]}
                                                                  for row in case.load_json(HIRES)["facts"]["hire_of_tool"]]})
        r = _written(tmp_path, "r.json", rules)
        c = _cases(tmp_path, *asks)
        if count == 64:
            code, report = _check(MODEL, r, HIRES, c)
            assert code == 0 and report["counts"] == {"pass": 64}
        else:
            assert "64 extensions" in _refused(tmp_path, r, c)
    assert monotonic() - start < 30


@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_hidden_aggregate_domain_is_protected(tmp_path, mode):
    model = case.load_yaml(MODEL)
    domain = {"id": "on_file", "reading": "{Customer} is on file", "roles": [
        {"role_name": "customer", "object_type": "customer"}]}
    model["fact_types"].append(domain)
    rules = case.load_yaml(RULES)
    aggregate = _fact(rules, "customer_has_number_of_tools")["derivation_rule"]["aggregate"]
    aggregate["domain"] = {"fact_type": "on_file", "bind": {"customer": "$customer"}}
    population = case.load_json(HIRES)
    population["facts"]["on_file"] = [{"customer": "AC-10"}, {"customer": "AC-SECRET"}]
    population["population"]["covers"].append("on_file")
    cases = _cases(tmp_path, {"id": "secret", "question": "tools-on-hire", "parameters": {"customer": "AC-SECRET"},
                              "expect": [{"count": 0}]})
    for protected in (False, True):
        if protected:
            domain["redact"] = True
        result = case.gnd("--disclosure", mode, "rules", "check", _written(tmp_path, "m.json", model),
                          _written(tmp_path, "r.json", rules), "--population",
                          _written(tmp_path, "p.json", population), "--cases", cases)
        assert result.returncode == 1, result.stderr
        item = json.loads(result.stdout)["cases"][0]
        if protected:
            assert item == {"case": "secret", "question": "tools-on-hire", "outcome": "protected"}
            assert b"AC-SECRET" not in result.stdout + result.stderr
        else:
            assert item["rows"] == [{"count": 0}] and item["outcome"] == "pass"


def test_nonfinite_declarations_and_bad_field_shapes(tmp_path):
    for malformed in [
        lambda d: d["questions"][0]["results"][0].update(fact_type=["bad"]),
        lambda d: d["questions"][0].update(sets={"bad": {"fact_type": {}, "role": "any"}}),
        lambda d: d["fact_types"][0].update(derivation_rule={"body": [None]}),
        lambda d: d["fact_types"][-1].update(roles={"bad": {}}),
        lambda d: d["questions"].append({"id": "   ", "inexpressible": "x"}),
        lambda d: d["questions"][0]["results"][0].update(parameters={"a": "customer", "b": "customer"}),
    ]:
        assert _refused(tmp_path, _rules(tmp_path, malformed))
    for text in ("!!python/object:bad {}", "format: .inf", "format: .nan", "format: x\nformat: x"):
        path = tmp_path / "bad.yaml"
        path.write_text(text)
        assert _refused(tmp_path, rules=path)
        assert _refused(tmp_path, cases=path)


def test_case_size_at_the_cap(tmp_path):
    from time import monotonic

    content = json.dumps(case.load_yaml(CASES)).encode()
    path = tmp_path / "padded.json"
    start = monotonic()
    path.write_bytes(content.ljust(4 * 1024 * 1024))
    code, report = _check(MODEL, RULES, HIRES, path)
    assert code == 0 and report["counts"] == {"pass": 6}
    with path.open("ab") as stream:
        stream.write(b" ")
    assert "4194304" in _refused(tmp_path, cases=path)
    assert monotonic() - start < 15


def test_repeated_reference_work_is_bounded_before_checking(tmp_path, monkeypatch):
    from time import monotonic

    from gnd import checker

    model = case.load_yaml(MODEL)
    doc = case.load_json(HIRES)
    name = "hire_has_charge"
    ref = _written(tmp_path, "fees.json", {
        "population": {**doc["population"], "covers": [name]}, "facts": {name: doc["facts"].pop(name)}})
    ref.write_bytes(ref.read_bytes().ljust(1024 * 1024))
    model["version"] = 5
    model["reference_populations"] = [{"id": "fees", "path": ref.name, "fact_types": [name],
                                       "sha256": case.sha256_file(ref)}]
    doc["population"]["covers"].remove(name)
    path = _written(tmp_path, "model.json", model)
    population = _written(tmp_path, "p.json", doc)
    asks = [{"id": str(n), "question": "owes-most", "parameters": {"customers": ["AC-20", str(n)]},
             "expect": [{"customer": "AC-20"}]} for n in range(128)]
    start = monotonic()
    code, report = _check(path, RULES, population, _cases(tmp_path, *asks[:125]))
    assert code == 1 and report["counts"] == {"pass": 125}
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("over budget before any evaluation"))
    result = case.gnd("rules", "check", path, RULES, "--population", population, "--cases", _cases(tmp_path, *asks))
    assert result.returncode == 3 and not result.stdout and b"128 MiB" in result.stderr
    assert monotonic() - start < 45


@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_external_component_outside_the_join_controls_disclosure(tmp_path, mode):
    import shutil

    model = case.load_yaml(case.REPAIRED)
    shutil.copytree(case.REPAIRED.parent / "references", tmp_path / "references")
    rules = _one_rule(_fact(model, "division_has_name"), {"unit": "division"})
    pop = case.load_json(case.POPULATIONS / "repaired.pop.json")
    name = "division_of_firm"
    for protected in (True, False):
        if protected:
            _fact(model, name)["redact"] = True
        else:
            del _fact(model, name)["redact"]
            pop["facts"].pop(name)
            pop["population"]["covers"].remove(name)
        result = case.gnd("--disclosure", mode, "rules", "check", _written(tmp_path, "model.json", model),
                          _written(tmp_path, "r.json", rules), "--population", _written(tmp_path, "p.json", pop),
                          "--cases", _cases(tmp_path, _ask([])))
        assert result.returncode == 1, result.stderr
        assert json.loads(result.stdout)["cases"] == [
            {"case": "one", "question": "read", "outcome": "protected" if protected else "unavailable"}]
        assert b"Alderbrook" not in result.stdout + result.stderr


def test_inherited_identity_keeps_distinct_roles_and_text(tmp_path):
    model = case.load_yaml(MODEL)
    model["object_types"].append({"id": "member", "kind": "entity", "name": "Member",
                                  "subtype_of": ["customer"], "inherits_reference": True})
    fact = {"id": "invites", "reading": "{Member} invites {Member}", "roles": [
        {"object_type": "member", "role_name": role} for role in ("host", "guest")]}
    model["fact_types"].append(fact)
    rules = _one_rule(fact, {"invited": "guest"}, {"inviter": "host"})
    doc = case.load_json(HIRES)
    doc["population"]["covers"].append("invites")
    doc["facts"]["invites"] = [{"host": "01", "guest": "1"}, {"host": "1", "guest": "03"}]
    cases = _cases(tmp_path, _ask([{"invited": "1"}], inviter="01"), _ask([{"invited": "1"}], "wrong", inviter="1"))
    code, report = _check(_written(tmp_path, "m.json", model), _written(tmp_path, "r.json", rules),
                          _written(tmp_path, "p.json", doc), cases)
    assert code == 1 and [r["outcome"] for r in report["cases"]] == ["pass", "fail"]
    assert report["cases"][1]["rows"] == [{"invited": "03"}]


def test_unreadable_root_and_population_have_no_partial_report(tmp_path):
    for model, population in [(MODEL, tmp_path), (tmp_path, HIRES)]:
        result = case.gnd("rules", "check", model, RULES, "--population", population, "--cases", CASES)
        assert result.returncode == 74 and not result.stdout
    for source in (b'{"facts":{"hire_has_charge":[{"charge":NaN}]}}', b'{"population":{},"facts":null}'):
        path = tmp_path / "bad.json"
        path.write_bytes(source)
        assert _refused(tmp_path, population=path)


def test_structured_value_checks_all_fields_even_without_a_source(tmp_path):
    model = case.REPO_ROOT / "tests/fixtures/typed-populations/structured.orm.yaml"
    rules = _one_rule(_fact(case.load_yaml(model), "event"), {"value": "key"})
    path = _written(tmp_path, "r.json", rules)
    key = {"region": "01", "id": 3}
    population = _written(tmp_path, "p.json", {
        "population": {"model": model.name, "model_id": "structured-events", "source": "fixture", "covers": ["event"]},
        "instances": {"key": [key]}, "facts": {"event": [{"key": key}]}})
    asks = _cases(tmp_path, _ask([{"value": {"id": "3", "region": "01"}}]),
                  _ask([{"value": {**key, "region": "1"}}], "wrong"))
    code, report = _check(model, path, population, asks)
    assert code == 1 and [r["outcome"] for r in report["cases"]] == ["pass", "fail"]
    for bad in ({"id": 3}, {**key, "id": True}, {**key, "unknown": 1}):
        result = case.gnd("rules", "check", model, path, "--population", population,
                          "--cases", _cases(tmp_path, _ask([{"value": bad}])))
        assert result.returncode == 3 and not result.stdout


def test_external_key_cannot_fall_back_to_an_unconfirmed_identifier(tmp_path):
    import shutil

    model = case.load_yaml(case.REPAIRED)
    shutil.copytree(case.REPAIRED.parent / "references", tmp_path / "references")
    key = next(c for c in model["constraints"] if {"fact_type": "division_has_name", "role": "name"}
               in c.get("role_refs", []))
    rules = _one_rule(_fact(model, "division_has_name"), {"unit": "division"})
    rules_path = _written(tmp_path, "r.json", rules)
    asked = _cases(tmp_path, _ask([]))
    for change in ({"preferred": False}, {"modality": "deontic"}):
        key.update(preferred=True, modality="alethic")
        key.update(change)
        path = _written(tmp_path, "model.json", model)
        assert case.gnd("validate", path).returncode == 0
        result = case.gnd("rules", "check", path, rules_path, "--population",
                          case.POPULATIONS / "repaired.pop.json", "--cases", asked)
        assert result.returncode == 3 and not result.stdout and b"preferred" in result.stderr


def _selection_rules(kind, literal=None):
    selected = {"id": "selected", "reading": "{Reading} is selected",
                "roles": [{"object_type": "reading", "role_name": "r"}]}
    rules = _one_rule(selected, {"value": "r"})
    rules["object_types"] = [{"id": "reading", "name": "Reading", "kind": "value", "primitive": kind}]
    rules["fact_types"].append(selected)
    question = rules["questions"][0]
    question["sets"] = {"selection": {"fact_type": "selected", "role": "r"}}
    if literal is not None:
        helper = _projection({**selected, "reading": "{Hire} provides {Reading}",
                              "roles": [{"object_type": "hire", "role_name": "hire"}, *selected["roles"]]}, "anchor_value")
        helper["derivation_rule"] = {"body": [{"fact_type": "hire_of_tool", "bind": {"hire": "$h", "tool": "$t"}}],
                                     "head": {"hire": "$h", "r": literal}}
        rules["fact_types"].append(helper)
        rules["fact_types"][0]["derivation_rule"]["body"].append(
            {"fact_type": "anchor_value", "bind": {"hire": "$h", "r": "$r"}})
        question["answer"] = "computed"
    return rules


UTC_INSTANT = "2026-03-02T00:00:00Z"
OFFSET_INSTANT = "2026-03-02T01:00:00+01:00"


@pytest.mark.parametrize("kind,first,second,literal,shown", [
    ("DateTime", UTC_INSTANT, OFFSET_INSTANT, None, [UTC_INSTANT, OFFSET_INSTANT]),
    ("DateTime", UTC_INSTANT, OFFSET_INSTANT, UTC_INSTANT, [UTC_INSTANT, None]),
    ("Decimal", "12.50", "12.500", None, ["12.5", "12.5"]),
    ("Number", 1, 1.0, None, [1, 1.0]),
    ("Float", 0.0, -0.0, None, [0.0, -0.0]),
])
def test_set_wires_without_population_matches_are_case_local(tmp_path, kind, first, second, literal, shown):
    rules = _written(tmp_path, "rules.json", _selection_rules(kind, literal))
    asks = [_ask([{"value": first}], str(n), selection=[value]) for n, value in enumerate((first, second))]

    def run(items):
        code, report = _check(MODEL, rules, HIRES, _cases(tmp_path, *items))
        assert code == int(any(row["outcome"] == "fail" for row in report["cases"]))
        return report["cases"]

    alone = [run([item])[0] for item in asks]
    for row, value in zip(alone, shown, strict=True):
        assert row["rows"] == ([] if value is None else [{"value": value}])
        assert row["outcome"] == ("fail" if value is None else "pass")
    for items, expected in ((asks, alone), (asks[::-1], alone[::-1])):
        # Python equality alone conflates 1 with 1.0 and the two signed zeros.
        assert json.dumps(run(items), sort_keys=True) == json.dumps(expected, sort_keys=True)


def test_set_evaluation_limit_counts_distinct_injected_values(tmp_path, checker_calls):
    from datetime import datetime, timedelta, timezone
    from time import monotonic

    start = monotonic()
    instant = datetime.fromisoformat(UTC_INSTANT)
    rules = _written(tmp_path, "r.json", _selection_rules("DateTime"))
    asks = [_ask([{"value": UTC_INSTANT}], str(n), selection=[instant.astimezone(timezone(timedelta(minutes=n))).isoformat()])
            for n in range(257)]
    assert "256" in _refused(tmp_path, rules, _cases(tmp_path, *asks))
    assert not checker_calls
    code, report = _check(MODEL, rules, HIRES, _cases(tmp_path, *asks[:256]))
    assert code == 0 and report["counts"] == {"pass": 256} and len(checker_calls) == 256
    checker_calls.clear()
    rules = _written(tmp_path, "r.json", _selection_rules("Decimal"))
    asks = [_ask([{"value": "12.5"}], str(n), selection=["12.5" + "0" * n]) for n in range(257)]
    code, report = _check(MODEL, rules, HIRES, _cases(tmp_path, *asks))
    assert code == 0 and report["counts"] == {"pass": 257} and len(checker_calls) == 1
    assert monotonic() - start < 45


def test_set_member_repetitions_and_permutations_are_stable(tmp_path):
    rules = _written(tmp_path, "rules.json", _selection_rules("DateTime"))
    other = "2026-03-03T00:00:00Z"
    expected = [{"value": UTC_INSTANT}, {"value": other}]
    members = [UTC_INSTANT, other, OFFSET_INSTANT]
    asks = [_ask(expected, str(i), selection=items) for i, items in enumerate(
        (members, members[::-1], [other, OFFSET_INSTANT, UTC_INSTANT, OFFSET_INSTANT]))]
    reports = [_check(MODEL, rules, HIRES, _cases(tmp_path, *items))
               for items in ([asks[0]], [asks[1]], [asks[2]], asks, asks[::-1])]
    assert all(code == 0 for code, _ in reports)
    rows = [item["rows"] for _, report in reports for item in report["cases"]]
    assert all(answer == rows[0] for answer in rows)


@pytest.mark.parametrize("kind,stored,equivalent", [
    ("Decimal", "12.50", "12.500"),
    ("DateTime", "2026-03-02T12:30:00Z", "2026-03-02T07:30:00-05:00"),
])
def test_equivalent_set_parameters_in_both_orders(tmp_path, kind, stored, equivalent):
    model = case.load_yaml(MODEL)
    model["object_types"].append({"id": "reading", "name": "Reading", "kind": "value", "primitive": kind})
    fact = {"id": "logged", "reading": "{Reading} is logged", "roles": [{"object_type": "reading", "role_name": "r"}]}
    model["fact_types"].append(fact)
    rules = _one_rule(fact, {"value": "r"})
    rules["fact_types"].append({**fact, "id": "selected", "reading": "{Reading} is selected"})
    rules["questions"][0]["sets"] = {"selection": {"fact_type": "selected", "role": "r"}}
    body = rules["fact_types"][0]["derivation_rule"]["body"]
    body.append({"fact_type": "selected", "bind": {"r": "$r"}})
    pop = case.load_json(HIRES)
    pop["population"]["covers"].append("logged")
    pop["facts"]["logged"] = [{"r": stored}]
    asks = [_ask([{"value": stored}], str(n), selection=items)
            for n, items in enumerate(([stored], [equivalent], [equivalent, stored]))]
    for ordered in (asks, list(reversed(asks)), [asks[1]], [asks[1], asks[0]]):
        code, report = _check(_written(tmp_path, "m.json", model), _written(tmp_path, "r.json", rules),
                              _written(tmp_path, "p.json", pop), _cases(tmp_path, *ordered))
        assert code == 0 and report["counts"] == {"pass": len(ordered)}, report

    # Distinct wire identities for the same instant cannot select a unique join key.
    pop["facts"]["logged"].append({"r": equivalent})
    result = case.gnd("rules", "check", _written(tmp_path, "m.json", model), _written(tmp_path, "r.json", rules),
                      "--population", _written(tmp_path, "p.json", pop), "--cases", _cases(tmp_path, *asks))
    if kind == "DateTime":
        assert result.returncode == 3 and not result.stdout and b"ambiguous" in result.stderr
    else:
        # The ordinary checker admits just one exact decimal identity.
        assert result.returncode == 0 and json.loads(result.stdout)["counts"] == {"pass": 3}


@pytest.mark.parametrize("condition", ["where", "negate"])
def test_reported_cannot_hide_a_filter_on_a_helper(tmp_path, condition):
    model = case.load_yaml(MODEL)
    helper = _projection(_fact(model, "hire_has_charge"), "filtered")
    rule = helper["derivation_rule"]
    if condition == "where":
        rule["where"] = [{"operator": ">=", "left": "$charge", "right": "$charge"}]
    else:
        rule["negate"] = [{"fact_type": "hire_has_charge", "bind": {"hire": "$hire", "charge": "$charge"}}]
    rules = _one_rule(helper, {"hire": "hire"})
    rules["fact_types"].append(helper)
    asked = _cases(tmp_path, _ask([]))
    assert "computed" in _refused(tmp_path, _written(tmp_path, "r.json", rules), asked)
    rules["questions"][0]["answer"] = "computed"
    code, report = _check(MODEL, _written(tmp_path, "r.json", rules), HIRES, asked)
    assert code == (0 if condition == "negate" else 1)
    assert len(report["cases"][0]["rows"]) == (0 if condition == "negate" else 5)


@pytest.mark.parametrize("mode", ["customer", "internal"])
def test_one_incomplete_projection_withholds_the_whole_answer(tmp_path, mode):
    model = case.load_yaml(MODEL)
    visible = _fact(model, "hire_of_tool")
    other = _fact(model, "hire_has_charge")
    rules = _one_rule(visible, {"tool": "tool"})
    rules["fact_types"].append(_projection(other, "costs"))
    rules["questions"][0]["results"].append({"fact_type": "costs", "returns": {"cost": "charge"}})
    pop = case.load_json(HIRES)
    for status in ("unavailable", "protected"):
        if status == "unavailable":
            pop["population"]["covers"].remove(other["id"])
            del pop["facts"][other["id"]]
        else:
            pop = case.load_json(HIRES)
            other["roles"][1]["redact"] = True
        result = case.gnd("--disclosure", mode, "rules", "check", _written(tmp_path, "m.json", model),
                          _written(tmp_path, "r.json", rules), "--population", _written(tmp_path, "p.json", pop),
                          "--cases", _cases(tmp_path, _ask([])))
        assert result.returncode == 1, result.stderr
        assert json.loads(result.stdout)["cases"] == [{"case": "one", "question": "read", "outcome": status}]
        assert not any(value in result.stdout + result.stderr for value in (b"42.5", b"T-sander"))


@pytest.mark.parametrize("component", [False, True])
def test_opaque_inputs_cannot_prove_a_result_is_empty(tmp_path, component):
    if component:
        model = case.REPAIRED
        pop = case.load_json(case.POPULATIONS / "repaired.pop.json")
        pop["facts"]["division_of_firm"][0]["firm"] = {"$opaque": "undisclosed"}
        rules = _one_rule(_fact(case.load_yaml(model), "division_has_name"), {"unit": "division"})
    else:
        model = MODEL
        pop = case.load_json(HIRES)
        pop["facts"]["hire_of_tool"][0]["tool"] = {"$opaque": "undisclosed"}
        rules = _one_rule(_fact(case.load_yaml(model), "hire_of_tool"), {"tool": "tool"})
    pop["format_version"] = 2
    code, report = _check(model, _written(tmp_path, "r.json", rules), _written(tmp_path, "p.json", pop),
                          _cases(tmp_path, _ask([])))
    assert code == 1 and report["cases"] == [{"case": "one", "question": "read", "outcome": "unavailable"}]
    assert "undisclosed" not in json.dumps(report)


def test_textual_integer_uses_the_same_limit_as_a_number(tmp_path):
    asked = next(item for item in case.load_yaml(CASES)["cases"] if item["question"] == "tools-on-hire")
    for render in (int, str):
        allowed = {**asked, "expect": [{"count": render(2**256 - 1)}]}
        code, report = _check(MODEL, RULES, HIRES, _cases(tmp_path, allowed))
        assert code == 1 and report["counts"] == {"fail": 1}
        oversized = {**asked, "expect": [{"count": render(2**256)}]}
        assert _refused(tmp_path, cases=_cases(tmp_path, oversized))
