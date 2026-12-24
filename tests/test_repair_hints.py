"""Repair hints cite the model, carry no population value and change no verdict."""
import copy
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import pytest

from gnd import api, disclosure
from gnd.exp.repair_hints import HintError, build_hints, render_hints, repeated_failures
from gnd.model import load_model

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "tests/fixtures/trace_policy"
WALKS = ROOT / "tests/fixtures/v62-phase2"
TOOL = ROOT / "src/gnd/examples/tool_policy"
CASES = json.loads((POLICY / "cases.json").read_bytes())
SECRET = "SECRET-TICKET-314159"


def rows_population(model, facts, covers=None):
    names = [row["id"] for row in model["fact_types"] if "derivation" not in row]
    return {"format_version": 2, "instances": {}, "facts": facts, "population": {
        "model": "model.orm.json", "model_id": model["model_id"], "source": "synthetic",
        "covers": names if covers is None else covers}}


@pytest.fixture(scope="module")
def policy():
    return load_model(POLICY / "model.orm.json")


@pytest.fixture(scope="module")
def policy_reports(tmp_path_factory):
    """The report of every written policy case, checked once."""
    folder = tmp_path_factory.mktemp("cases")
    model = json.loads((POLICY / "model.orm.json").read_bytes())
    roles = {row["id"]: [role["role_name"] for role in row["roles"]] for row in model["fact_types"]}
    reports = {}
    for case in CASES["cases"]:
        rows = {**CASES["base"], **case["facts"]}
        facts = {row["id"]: [dict(zip(roles[row["id"]], ["trace", *values], strict=True))
                             for values in rows.get(row["id"], [])]
                 for row in model["fact_types"] if "derivation" not in row}
        uncovered = set(case.get("uncovered", ()))
        document = rows_population(model, {k: v for k, v in facts.items() if k not in uncovered},
                                   [name for name in facts if name not in uncovered])
        path = folder / f"{case['id']}.pop.json"
        path.write_text(json.dumps(document))
        reports[case["id"]] = api.check(POLICY / "model.orm.json", path)
    return reports


def violated(document):
    return [hint["rule"] for hint in document["hints"] if hint["state"] == "violated"]


@pytest.mark.parametrize("case", [case for case in CASES["cases"] if case["fails"]], ids=lambda case: case["id"])
def test_every_failing_policy_case_names_its_rules_and_quotes(case, policy, policy_reports):
    document = build_hints(policy_reports[case["id"]], policy, audience="candidate")
    declared = {row["id"]: row for row in policy.constraints}
    assert set(violated(document)) == set(case["fails"])
    for hint in document["hints"]:
        if hint["basis"] == "derivation":
            assert hint["state"] == "undecided"
            continue
        rule = declared[hint["rule"]]
        assert (hint["quote"], hint["source"], hint["status"]) == (
            rule["provenance"]["user_quote"], rule["source"], rule["status"])


def test_a_declared_order_names_the_missing_payment_method_first(policy, policy_reports):
    report = policy_reports["a10_unknown_card"]
    plain = build_hints(report, policy, audience="candidate")
    assert set(violated(plain)) == {"a09", "a10"}
    assert all(hint["repair_first"] == [] for hint in plain["hints"])
    ordered = build_hints(report, policy, audience="candidate", first={"a10": ["a09"]})
    assert violated(ordered) == ["a09", "a10"]
    assert ordered["hints"][1]["repair_first"] == ["constraint:a09"]
    assert "Repair first: a09." in render_hints(ordered)
    assert "Supply the missing evidence" not in render_hints(ordered)
    assert "Computed, with no claim to compare: listed, " in render_hints(ordered)
    turned = build_hints(report, policy, audience="candidate", first={"a09": ["a10"]})
    assert violated(turned) == ["a10", "a09"]


@pytest.mark.parametrize("first", [
    {"a10": ["nope"]}, {"nope": ["a10"]}, {"a10": ["a10"]}, {"a09": ["a10"], "a10": ["a09"]},
    {"a10": "a09"}, {"a10": 3}, ["a10"], {"a10": [["a09"]]}, {3: ["a09"]},
])
def test_a_bad_declared_order_is_refused(first, policy, policy_reports):
    with pytest.raises(HintError):
        build_hints(policy_reports["a10_unknown_card"], policy, audience="candidate", first=first)


# Walks ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def walk_model():
    return load_model(WALKS / "models/dynamic.orm.yaml")


def broken_walk(model, operations_digest):
    """One hand-written finding of every kind, in the shape of a real report."""
    snapshot = {"verdicts": [], "coverage": {}, "derivations": []}

    def finding(family, kind, verdict="fail", **extra):
        return {"family": family, "locator": f"$.steps[9].{SECRET}", "kind": kind, "modality": "alethic",
                "verdict": verdict, "message": SECRET, "offending_facts": [{"ticket": SECRET}],
                "reason_code": None, "direction": None, "fact_type": None, "obligation": None,
                "value": SECRET, **extra}

    steps = [{"index": 1, "operation": "resolve", "bindings": {"ticket": SECRET}, "intermediate": snapshot, "verdicts": [
        finding("step", "precondition", fact_type="ready", obligation="must_be_ready"),
        finding("step", "retract-target", fact_type="ticket_status"),
        finding("step", "assert-redundant", "warning", fact_type="ticket_status", modality="deontic"),
        finding("step", "create-freshness"),
        finding("step", "intermediate-unloadable", "unchecked", reason_code="transition:intermediate-state-unloadable"),
    ]}, {"index": 2, "operation": "raise_score", "bindings": {}, "intermediate": {"verdicts": [
        {"constraint_ref": "fact_types[ticket_status].constraints[0]", "verdict": "fail", "modality": "alethic",
         "message": SECRET, "offending_facts": [SECRET], "reason_code": None}], "derivations": [
        {"derivation_ref": "derivation:ready", "verdict": "fail", "modality": "alethic", "message": SECRET,
         "findings": [{"witness": SECRET}], "reason_code": None}]}, "verdicts": [
        finding("step", "dynamic-rule", fact_type="ticket_score", obligation="score_never_decreases")]}]
    digest = api.check(WALKS / "models/dynamic.orm.yaml", WALKS / "populations/pre-open.pop.yaml")["model_digest"]
    return {"tool": "gnd", "command": "check", "population": None, "exit_code": 1, "model_digest": digest, "verdicts": [], "transition": {
        "evaluated": True, "operations_digest": operations_digest, "pre_snapshot": snapshot,
        "pre_snapshot_verdicts": [], "steps": steps, "post_snapshot": snapshot, "frame_verdicts": [
            finding("frame", "frame-delta", fact_type="note", direction="undeclared-assert")]}}


@pytest.fixture
def walk_report(walk_model):
    from gnd.transition import operations_digest

    return broken_walk(walk_model, operations_digest(walk_model.operations))


def test_every_walk_finding_says_what_its_source_is(walk_model, walk_report):
    document = build_hints(walk_report, walk_model, audience="operator")
    hints = {hint["key"]: hint for hint in document["hints"]}
    assert len(hints) == 9
    rule = hints["operation:resolve/precondition:must_be_ready"]
    assert (rule["basis"], rule["rule"], rule["quote"], rule["remedy"]) == (
        "rule", "must_be_ready", "Only ready tickets may be resolved.", None)
    dynamic = hints["operation:raise_score/dynamic-rule:score_never_decreases"]
    assert (dynamic["source"], dynamic["quote"]) == ("user-supplied", "Computed ticket score never decreases.")
    for key in ("retract-target:ticket_status", "assert-redundant:ticket_status", "create-freshness"):
        effect = hints[f"operation:resolve/{key}"]
        assert (effect["basis"], effect["rule"], effect["quote"]) == (
            "operation", None, "Resolution changes only status.")
    frame = hints["frame:note/undeclared-assert"]
    assert (frame["basis"], frame["source"], frame["quote"]) == ("none", None, None)
    assert hints["derivation:ready"]["basis"] == "derivation"
    undecided = hints["operation:resolve/intermediate-unloadable"]
    assert undecided["state"] == "undecided"
    assert "is violated" not in render_hints({**document, "hints": [undecided]})
    text = render_hints(document)
    assert SECRET not in json.dumps(document) + text
    assert "must_be_ready is violated at step 1 (resolve)." in text


def test_a_real_walk_and_a_real_failure(walk_model):
    steps = json.loads((WALKS / "walks/ticket.steps.json").read_bytes())
    walk = copy.deepcopy(steps)
    walk["steps"] = [step for step in walk["steps"] if step["op"] == "resolve"] if "op" in walk["steps"][0] else [
        step for step in walk["steps"] if step.get("operation") == "resolve"]
    assert walk["steps"]
    report = api.transition(walk_model, WALKS / "populations/pre-open.pop.yaml", walk)
    assert report["exit_code"] == 1
    document = build_hints(report, walk_model, audience="operator")
    assert "must_be_ready" in violated(document)
    assert SECRET not in json.dumps(document) + render_hints(document)


def test_the_same_rule_id_in_two_operations_keeps_its_own_source(walk_model, walk_report):
    model = walk_model.model_copy(deep=True)
    second = next(row for row in model.operations if row["id"] == "raise_score")
    second["preconditions"] = [{**copy.deepcopy(model.operations[1]["preconditions"][0]),
                                "provenance": {"user_quote": "Another sentence."}}]
    from gnd.transition import operations_digest

    walk_report["transition"]["operations_digest"] = operations_digest(model.operations)
    finding = copy.deepcopy(walk_report["transition"]["steps"][0]["verdicts"][0])
    walk_report["transition"]["steps"][1]["verdicts"].append(finding)
    quotes = {hint["key"]: hint["quote"] for hint in build_hints(walk_report, model, audience="operator")["hints"]}
    assert quotes["operation:resolve/precondition:must_be_ready"] == "Only ready tickets may be resolved."
    assert quotes["operation:raise_score/precondition:must_be_ready"] == "Another sentence."


def test_an_operation_edited_after_the_report_is_refused(walk_model, walk_report):
    model = walk_model.model_copy(deep=True)
    model.operations[1]["preconditions"][0]["provenance"]["user_quote"] = "Edited."
    with pytest.raises(HintError, match="digest of this model's operations"):
        build_hints(walk_report, model, audience="operator")


def test_a_compiled_rule_is_joined_through_its_declared_locator():
    from gnd.compiled_obligations import compiled_entries
    from gnd.transition import operations_digest

    path = ROOT / "src/gnd/examples/approvals/model.orm.yaml"
    model = load_model(path)
    entries = compiled_entries(model)
    if not entries:
        path = ROOT / "tests/fixtures/public-transition-contract/v2_expense.orm.yaml"
        model = load_model(path)
        entries = compiled_entries(model)
    operation, entry = entries[0]
    empty = {"verdicts": []}
    from gnd.values import _model_digest

    report = {"command": "check", "exit_code": 1, "model_digest": f"sha256:{_model_digest(model)}", "verdicts": [], "transition": {
        "evaluated": True, "operations_digest": operations_digest(model.operations), "pre_snapshot": empty,
        "steps": [], "post_snapshot": empty, "frame_verdicts": [], "pre_snapshot_verdicts": [
            {"kind": "compiled-subset", "locator": entry["locator"], "obligation": entry["obligation"],
             "verdict": "fail", "modality": "alethic"}]}}
    hint, = build_hints(report, model, audience="operator")["hints"]
    assert hint["key"] == f"operation:{operation['id']}/precondition:{entry['obligation']}"
    report["transition"]["pre_snapshot_verdicts"][0]["locator"] = "elsewhere"
    with pytest.raises(HintError, match="compiled rule"):
        build_hints(report, model, audience="operator")


# Audience and disclosure -----------------------------------------------------


def recount(report):
    """An edited snapshot report with totals that fit its findings again."""
    found = Counter(row["verdict"] for row in [*report["verdicts"], *(report["derivations"] or [])])
    return {**report, "counts": {name: found[name] for name in report["counts"]}}


def owned_model(tmp_path, owner):
    text = (TOOL / "model.orm.yaml").read_text()
    marked = text.replace("  - id: look_up_before_cancelling\n", f"  - id: look_up_before_cancelling\n    owner: {owner}\n")
    assert marked != text
    path = tmp_path / "model.orm.yaml"
    path.write_text(marked)
    return path


@pytest.mark.parametrize("owner", ["reference", "host"])
def test_a_candidate_never_learns_of_another_owners_rule(owner, tmp_path):
    path = owned_model(tmp_path, owner)
    model = load_model(path)
    population = tmp_path / "bad.pop.yaml"
    population.write_text((TOOL / "allowed.pop.yaml").read_text())
    source = (TOOL / "late_check.pop.yaml").read_text()
    population.write_text(source)
    report = api.check(path, population)
    first = {"check_unflown_before_cancelling": ["look_up_before_cancelling"]}
    # Every rule fails here except the ones a real session satisfies; force the hidden one.
    for row in report["verdicts"]:
        if row["constraint_ref"] == "constraints[0]":
            row["verdict"] = "fail"
    report = recount({**report, "exit_code": 1})
    candidate = build_hints(report, model, audience="candidate", first=first)
    operator = build_hints(report, model, audience="operator", first=first)
    assert "look_up_before_cancelling" not in json.dumps(candidate) + render_hints(candidate)
    assert "look_up_before_cancelling" in violated(operator)
    for row in report["verdicts"][1:]:
        row["verdict"] = "pass"
    report = recount(report)
    alone = build_hints(report, model, audience="candidate", first=first)
    assert alone["hints"] == []
    assert alone["exit_code"] == 1
    assert "did not pass" in render_hints(alone)
    with pytest.raises(HintError) as refused:
        build_hints(report, model, audience="candidate", first={"nope": ["look_up_before_cancelling"]})
    assert "look_up" not in str(refused.value)


def test_a_walk_stays_closed_to_a_candidate(walk_model, walk_report):
    with pytest.raises(HintError, match="closed"):
        build_hints(walk_report, walk_model, audience="candidate")
    walk_report.update(transition={"evaluated": False}, exit_code=3)
    with pytest.raises(HintError, match="closed"):
        build_hints(walk_report, walk_model, audience="candidate")


def test_customer_mode_refuses_before_anything_else():
    with disclosure.invocation("customer"), pytest.raises(disclosure.DisclosureRefused):
        build_hints(None, None, audience="nobody")


def test_no_value_of_a_real_report_reaches_a_hint(tmp_path):
    text = (TOOL / "later_no.pop.yaml").read_text().replace("R1", SECRET).replace("S1", SECRET + "S")
    population = tmp_path / "p.pop.yaml"
    population.write_text(text)
    report = api.check(TOOL / "model.orm.yaml", population, unredacted=True)
    assert SECRET in json.dumps(report)
    document = build_hints(report, load_model(TOOL / "model.orm.yaml"), audience="operator")
    assert document["hints"]
    assert SECRET not in json.dumps(document) + render_hints(document)


# Three values ------------------------------------------------------------------


def test_an_unknown_answer_is_undecided_and_never_a_violation(tmp_path):
    model = load_model(TOOL / "model.orm.yaml")
    report = api.check(TOOL / "model.orm.yaml", TOOL / "answer_unknown.pop.yaml")
    document = build_hints(report, model, audience="candidate")
    undecided = [hint for hint in document["hints"] if hint["state"] == "undecided"]
    assert undecided
    assert violated(document) == []
    text = render_hints(document)
    assert "This is not a violation" in text
    assert "is violated" not in text
    assert "Remedy" not in text


@pytest.mark.parametrize(("code", "phrase"), [(0, "not yet an accepted task"), (1, "did not pass"), (2, "did not pass"),
                                              (3, "was not checked"), (4, "did not pass"), (70, "was not checked")])
def test_an_empty_document_says_what_the_check_said(code, phrase):
    assert phrase in render_hints({"format": "gnd-repair-hints/1", "exit_code": code, "hints": []})


# Repeats -------------------------------------------------------------------------


def attempt(*violations, undecided=(), code=1):
    return {"format": "gnd-repair-hints/1", "model_digest": "sha256:x", "audience": "candidate",
            "exit_code": code, "hints": [{"key": key, "state": "violated"} for key in violations]
            + [{"key": key, "state": "undecided"} for key in undecided]}


@pytest.mark.parametrize(("history", "expected"), [
    ([], []),
    ([None], []),
    ([attempt("a")], [("a", 1, 1, False)]),
    ([attempt("a"), attempt("a", "b")], [("a", 2, 1, True), ("b", 1, 2, False)]),
    ([attempt("a"), attempt("b"), attempt("a")], [("a", 1, 3, False)]),
    ([attempt("a"), None, attempt("a")], [("a", 2, 1, True)]),
    ([attempt("a"), attempt(undecided=["a"]), attempt("a")], [("a", 2, 1, True)]),
    ([attempt("a"), attempt("a", undecided=["a"])], [("a", 2, 1, True)]),
    ([attempt("a"), attempt(code=3), attempt("a")], [("a", 2, 1, True)]),
    ([attempt("a"), attempt(undecided=["a"])], []),
    ([attempt("a"), attempt("a"), None], [("a", 2, 1, True)]),
    ([attempt("a"), attempt(code=0)], []),
])
def test_repeated_failures(history, expected):
    assert [(row["key"], row["failures"], row["first_attempt"], row["repeated"])
            for row in repeated_failures(history)] == expected


def test_a_repeat_is_found_when_the_candidate_changes(tmp_path):
    model = load_model(TOOL / "model.orm.yaml")
    documents = []
    for reservation in ("R1", "R7", "R9"):
        population = tmp_path / f"{reservation}.pop.yaml"
        population.write_text((TOOL / "later_no.pop.yaml").read_text().replace("R1", reservation))
        documents.append(build_hints(api.check(TOOL / "model.orm.yaml", population), model, audience="candidate"))
    assert len({document["report_sha256"] for document in documents}) == 3
    assert repeated_failures(documents) == [
        {"key": "constraint:never_cancel_after_no", "failures": 3, "first_attempt": 1, "repeated": True}]


def test_mixed_histories_are_refused():
    other = {**attempt("a"), "model_digest": "sha256:y"}
    for history in ([attempt("a"), other], [attempt("a"), {**attempt("a"), "audience": "operator"}],
                    [{}], ["x"]):
        with pytest.raises(HintError):
            repeated_failures(history)
    for threshold in (0, True, 1.5):
        with pytest.raises(HintError):
            repeated_failures([attempt("a")], threshold=threshold)


# Refusals, bytes and work ----------------------------------------------------------


def damaged(report):
    row = report["verdicts"][0]
    yield None
    yield []
    yield {}
    yield {**report, "exit_code": True}
    yield {**report, "exit_code": 9}
    yield {**report, "verdicts": {}}
    yield {**report, "verdicts": None}
    yield {**report, "verdicts": [3]}
    yield {**report, "transition": 3}
    yield {**report, "model_digest": None}
    yield {**report, "model_digest": "sha256:" + "0" * 64}
    yield {name: value for name, value in report.items() if name != "model_digest"}
    yield {**report, "report": 3}
    for change in ({"verdict": "maybe"}, {"verdict": None}, {"constraint_ref": "constraints[99]"},
                   {"constraint_ref": ["x"]}, {"verdict": "fail", "modality": SECRET}):
        yield recount({**report, "verdicts": [{**row, **change}]})
    yield {**report, "verdicts": []}
    yield {**report, "command": "validate"}
    yield {**report, "transition": {}}
    yield {**report, "transition": {"evaluated": False, "steps": []}}
    yield {name: value for name, value in report.items() if name != "transition"}
    yield {name: value for name, value in report.items() if name != "counts"}
    yield {**report, "derivations": [{"derivation_ref": "derivation:nope", "verdict": "fail"}]}
    yield {**report, "extra": float("nan")}
    yield {**report, "extra": object()}


def test_damaged_reports_are_refused_without_quoting_them():
    model = load_model(TOOL / "model.orm.yaml")
    report = api.check(TOOL / "model.orm.yaml", TOOL / "later_no.pop.yaml")
    for document in damaged(report):
        with pytest.raises(HintError) as refused:
            build_hints(document, model, audience="operator")
        assert SECRET not in str(refused.value)


@pytest.mark.parametrize("path", [
    ("verdicts",), ("transition", "pre_snapshot"), ("transition", "pre_snapshot", "verdicts"),
    ("transition", "pre_snapshot_verdicts"), ("transition", "steps"), ("transition", "steps", 0, "verdicts"),
    ("transition", "steps", 0, "intermediate"), ("transition", "steps", 0, "intermediate", "verdicts"),
    ("transition", "frame_verdicts"), ("transition", "post_snapshot"),
], ids=lambda path: ".".join(map(str, path)))
@pytest.mark.parametrize("damage", ["null", "missing"])
def test_a_list_that_is_not_there_never_reads_as_no_findings(path, damage, walk_model, walk_report):
    if path == ("verdicts",):
        walk_report["transition"] = None
    holder = walk_report
    for name in path[:-1]:
        holder = holder[name]
    if damage == "null":
        holder[path[-1]] = None
    else:
        del holder[path[-1]]
    with pytest.raises(HintError):
        build_hints(walk_report, walk_model, audience="operator")


def test_a_computed_walk_whose_states_cannot_be_loaded_keeps_its_findings(walk_model, monkeypatch):
    from gnd import population as population_module
    from gnd.population import load_population

    pre = load_population(WALKS / "populations/pre-open.pop.yaml", model=walk_model)
    walk = json.loads((WALKS / "walks/ticket.steps.json").read_bytes())
    monkeypatch.setattr(population_module, "MAX_POPULATION_BYTES", 10)
    report = api.transition(walk_model, pre, walk)
    assert report["transition"]["evaluated"] is True
    assert report["transition"]["post_snapshot"] is None
    states = {(hint["kind"], hint["state"]) for hint in build_hints(report, walk_model, audience="operator")["hints"]}
    assert ("intermediate-unloadable", "undecided") in states


@pytest.mark.parametrize("audience", ["candidate", "operator"])
def test_a_redacted_snapshot_report_keeps_its_findings(audience):
    """Newer snapshot reports carry an empty transition block. It is not a walk."""
    folder = ROOT / "tests/fixtures/rof1-projected-text"
    path = folder / "models/contacts-redacted.orm.yaml"
    report = api.check(path, folder / "populations/contacts-fail.pop.yaml")
    assert report["transition"]["evaluated"] is False
    document = build_hints(report, load_model(path), audience=audience)
    assert sum(len(hint["where"]) for hint in document["hints"]) == sum(report["counts"].values()) == 3


@pytest.mark.parametrize("reason", [None, 3, "two words", "reservation-314159", "transition:intermediate-state-unloadable",
                                    "derivation-not-covered"])
def test_only_a_reason_registered_for_the_finding_is_shown(reason):
    path = TOOL / "model.orm.yaml"
    model, report = load_model(path), api.check(path, TOOL / "answer_unknown.pop.yaml")
    assert build_hints(report, model, audience="candidate")["hints"]
    for row in report["verdicts"]:
        if row["verdict"] == "unchecked":
            row["reason_code"] = reason
    with pytest.raises(HintError, match="reason"):
        build_hints(report, model, audience="candidate")


def test_a_validation_is_not_a_check():
    path = TOOL / "model.orm.yaml"
    with pytest.raises(HintError, match="not a GND check report"):
        build_hints(api.validate(path), load_model(path), audience="operator")


def declared_walk(model):
    walk = json.loads((WALKS / "walks/ticket.steps.json").read_bytes())
    walk["steps"] = [step for step in walk["steps"] if step["op"] == "resolve"]
    assert walk["steps"]
    return api.transition(model, WALKS / "populations/pre-open.pop.yaml", walk, WALKS / "populations/post-resolved.pop.yaml")


def test_a_declared_walk_cannot_lose_its_final_findings(walk_model):
    report = declared_walk(walk_model)
    before = build_hints(report, walk_model, audience="operator")
    assert {"derivation:ready", "derivation:ticket_score"} <= {hint["key"] for hint in before["hints"]}
    lost = copy.deepcopy(report)
    lost["transition"].update(computed_post=None, frame_verdicts=None, post_snapshot=None)
    with pytest.raises(HintError):
        build_hints(lost, walk_model, audience="operator")


@pytest.mark.parametrize("name", ["evaluated", "pre_snapshot", "pre_snapshot_verdicts", "steps", "frame_verdicts",
                                  "post_snapshot", "operations_digest"])
@pytest.mark.parametrize("build", ["computed", "declared"])
def test_a_walk_without_one_of_its_parts_is_refused(name, build, walk_model):
    if build == "declared":
        report = declared_walk(walk_model)
    else:
        walk = json.loads((WALKS / "walks/ticket.steps.json").read_bytes())
        report = api.transition(walk_model, WALKS / "populations/pre-open.pop.yaml", walk)
    build_hints(report, walk_model, audience="operator")
    del report["transition"][name]
    with pytest.raises(HintError):
        build_hints(report, walk_model, audience="operator")


@pytest.mark.parametrize("damage", ["null", "missing"])
def test_missing_derivation_findings_are_not_read_as_none(damage, walk_model):
    report = declared_walk(walk_model)
    holder = report["transition"]["post_snapshot"]
    assert any(row["verdict"] == "fail" for row in holder["derivations"])
    if damage == "missing":
        del holder["derivations"]
    else:
        holder["derivations"] = None
    with pytest.raises(HintError):
        build_hints(report, walk_model, audience="operator")


def test_refusal_order():
    model = load_model(TOOL / "model.orm.yaml")
    report = {**api.check(TOOL / "model.orm.yaml", TOOL / "later_no.pop.yaml"), "model_digest": "sha256:x"}
    for arguments, reason in (
        (({}, "nobody", {"nope": ["x"]}), "audience"),
        (({}, "operator", {"nope": ["x"]}), "check report"),
        ((report, "operator", {"nope": ["x"]}), "digest"),
    ):
        document, audience, first = arguments
        with pytest.raises(HintError, match=reason):
            build_hints(document, model, audience=audience, first=first)


def test_report_bytes_do_not_change():
    model = load_model(TOOL / "model.orm.yaml")
    report = api.check(TOOL / "model.orm.yaml", TOOL / "later_no.pop.yaml")
    before = json.dumps(report)
    build_hints(report, model, audience="operator")
    assert json.dumps(report) == before
    assert json.dumps(api.check(TOOL / "model.orm.yaml", TOOL / "later_no.pop.yaml")) == before
    loaded = subprocess.run([sys.executable, "-c", "import sys, gnd.api, gnd.cli; print('gnd.exp.repair_hints' in sys.modules)"],
                            capture_output=True, text=True, check=True)
    assert loaded.stdout.strip() == "False"


def test_many_findings_take_linear_work():
    model = load_model(TOOL / "model.orm.yaml")
    report = api.check(TOOL / "model.orm.yaml", TOOL / "later_no.pop.yaml")
    report["verdicts"] = report["verdicts"] * 7000
    report["counts"] = {name: count * 7000 for name, count in report["counts"].items()}
    start = time.perf_counter()
    document = build_hints(report, model, audience="operator")
    assert time.perf_counter() - start < 10
    assert len(document["hints"]) == 1
    assert document["hints"][0]["where"] == [{"family": "snapshot"}]
