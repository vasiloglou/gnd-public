"""Milestone 21: the call log, its refusals and the replay of the state checks.

``fixtures/trace-audit/cases.json`` holds the inputs and ``labels.json`` the
expected results. The labels were written by hand and committed before the
reader existed; this file only compares.
"""
from __future__ import annotations

import copy
import json
import random

import pytest
import test_trace_tool_compatibility as compat
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML, YAMLError
from support.repository import REPO_ROOT

from gnd import api, cli
from gnd.errors import ModelValidationError, TraceModelUnsupportedError
from gnd.model import load_model
from gnd.model._trace import trace_rules_digest
from gnd.report_schema import load_report_schema
from gnd.trace import load_trace_model
from gnd.trace_service import load_trace_population
from gnd.transition import operations_digest, transition_model_identity

FIXTURES = REPO_ROOT / "tests" / "fixtures" / "trace-audit"
CASES = json.loads((FIXTURES / "cases.json").read_text())
LABELS = json.loads((FIXTURES / "labels.json").read_text())
LOGS = {row["id"]: row for row in CASES["logs"]}
MARKER = "zz-marker-value"
#: Rows of the consumer table for the commands that support trace models.
SUPPORTED = {"validate", "validate-trace", "check-snapshot", "check-audit", "check-plan"}


def write(path, value):
    path.write_text(json.dumps(value))
    return path


@pytest.fixture(scope="module")
def desk(tmp_path_factory):
    """The fixture model and its populations as files, and the log header they need."""
    root = tmp_path_factory.mktemp("desk")
    model = write(root / "desk.orm.json", CASES["model"])
    policy = load_trace_model(model)
    pops = {name: write(root / f"{name}.pop.json", value) for name, value in CASES["populations"].items()}
    header = {
        "steps_schema": 2, "model": "desk", "session_id": "s-1", "history": "complete",
        "model_digest": transition_model_identity(policy._model),
        "operations_digest": operations_digest(policy._model.operations),
        "trace_rules_digest": trace_rules_digest([]),
    }
    return {"root": root, "model": model, "policy": policy, "populations": pops, "header": header}


def log_of(desk, case):
    document = {**desk["header"], **case.get("header", {}), "events": case["events"]}
    if "history" in case:
        document["history"] = case["history"]
    return {key: value for key, value in document.items() if value is not None}


def run(desk, case):
    post = case.get("post")
    return api.transition(
        desk["model"], desk["populations"][case.get("pre", "booked")], log_of(desk, case),
        desk["populations"][post] if post else None, proposed=case.get("proposed"))


def valid(report):
    Draft202012Validator(load_report_schema()).validate(report)
    return report


def failed_preconditions(report):
    return [[step["index"], verdict["obligation"]] for step in report["report"]["transition"]["steps"]
            for verdict in step["verdicts"] if verdict["kind"] == "precondition" and verdict["verdict"] == "fail"]


@pytest.mark.parametrize("name", sorted(LOGS))
def test_log_matches_its_label(desk, name):
    label, report = LABELS[name], valid(run(desk, LOGS[name]))
    assert report["schema_version"] == 18
    assert report["exit_code"] == label["exit"]
    if label["exit"] == 3:
        assert report["report"] is report["trace"] is None
        assert [{key: row.get(key) for key in ("rule_id", "path", "call_id")} for row in report["issues"]] == label["issues"]
        return
    trace = report["trace"]
    assert trace["session"] == label["session"]
    keys = ("call_id", "status", "start_state", "effects", "step")
    assert [{key: row[key] for key in keys} for row in trace["calls"]] == label["calls"]
    assert trace["state"] == label["state"]
    assert failed_preconditions(report) == label["failed_preconditions"]


def changed_rule(change):
    rule = copy.deepcopy(CASES["rules"][change["rule"]])
    for path, value in change["set"].items():
        *parents, last = [int(part) if part.isdigit() else part for part in path.split(".")]
        target = rule
        for part in parents:
            target = target[part]
        if value is None:
            del target[last]
        else:
            target[last] = value
    return rule


@pytest.mark.parametrize("change", CASES["rule_changes"], ids=lambda row: row["id"])
def test_rule_matches_its_label(tmp_path, change):
    model = write(tmp_path / "m.orm.json", {**CASES["model"], "trace_rules": [changed_rule(change)]})
    label, report = LABELS[f"model:{change['id']}"], valid(api.validate(model))
    assert report["exit_code"] == label["exit"]
    if label["exit"]:
        found = [(row["rule_id"], row["path"]) for row in report["issues"]]
        if label["rule_id"] == "schema:":
            assert found and all(rule_id.startswith("jsonschema:") for rule_id, _ in found)
        else:
            assert found == [(label["rule_id"], label["path"])]


# --- every other reader refuses ------------------------------------------------ #

LOOK = {"id": "look", "reading": "It is looked up", "effects": [], "frame": {"modality": "alethic"},
        "source": "explicit", "status": "confirmed", "provenance": {"csdp_step": 7, "user_quote": "Look."}}


def traced(document, kind):
    """``document`` as a version 7 model with one lookup and, for ``rule``, one trace rule."""
    changed = copy.deepcopy(document)
    changed["version"] = 7
    object_type = changed["object_types"][0]["id"]
    look = {**LOOK, "parameters": [{"name": "it", "object_type": object_type}],
            "results": [{"name": "seen", "object_type": object_type}]}
    changed["operations"] = [*changed.get("operations", []), look]
    if kind == "rule":
        changed["trace_rules"] = [{
            "id": "look_again", "type": "requires-later", "when": {"op": "look"},
            "later": {"op": "look", "match": {"it": "$it"}}, "released_by": [],
            "source": "explicit", "status": "confirmed", "modality": "alethic",
            "provenance": {"csdp_step": 7, "user_quote": "Twice."}}]
    return changed


CAUSE = {"rule": "look_again", "results": "'look'"}
#: Their refusal is one JSON reason code, so it names the cause and not the rule.
ONE_CODE = {"why-not", "export-souffle", "export-lean", "export-lean-operation-free"}


@pytest.mark.parametrize("kind", ["rule", "results"])
@pytest.mark.parametrize("consumer", [row["id"] for row in compat.CONSUMERS if row["id"] not in SUPPORTED])
def test_refusal(consumer, kind, tmp_path, monkeypatch):
    monkeypatch.setattr(compat, "_probe", lambda document, variant: traced(document, kind))
    result, out = compat._run_row(consumer, "A", tmp_path)
    printed = (result.stdout + result.stderr).decode()
    assert result.returncode == 3, printed
    assert "trace:unsupported-reader" in printed, printed
    assert consumer in ONE_CODE or CAUSE[kind] in printed.replace("\\", ""), printed
    assert not out.exists()


IN_PROCESS = ["coverage-transition", "evolve-preview", "exp-run", "session-replay", "check-operations-result", "plan-apps"]


@pytest.mark.parametrize("kind", ["rule", "results"])
@pytest.mark.parametrize("consumer", IN_PROCESS)
def test_refusal_in_process(consumer, kind, tmp_path, monkeypatch):
    monkeypatch.setattr(compat, "_probe", lambda document, variant: traced(document, kind) if variant == "A" else document)
    if consumer == "coverage-transition":
        folder = compat.FIXTURES / "coverage/refused"
        document = json.loads(json.dumps(compat.YAML(typ="safe").load(folder / "v2_worked_example.orm.yaml"), default=str))
        model = write(tmp_path / "model.orm.json", traced(document, kind))
        result = compat.run_main(["coverage", str(model), "--transition", str(folder / "evidence/transition-refused.json")])
    elif consumer == "evolve-preview":
        monkeypatch.setattr(compat, "run_main", lambda argv, run=compat.run_main: seen.append(run(argv)) or seen[-1])
        seen = []
        with pytest.raises(AssertionError):  # that test looks for its own unknown key; only the run matters here
            compat.test_evolve_preview_on_an_unknown_rule("A", tmp_path)
        result = seen[-1]
        assert not (tmp_path / "preview.json").exists()
    elif consumer == "exp-run":
        root, policy, _, agent = compat._walk_session(tmp_path, "A")
        result = compat.run_main(["exp", "run", str(root), "--adapter-policy", str(policy)])
        assert not (agent / "attempts").exists()
    elif consumer == "plan-apps":
        import shutil

        from gnd.examples.plan_apps.core import Example

        folder = tmp_path / "course"
        shutil.copytree(REPO_ROOT / "src/gnd/examples/plan_apps/course", folder)
        write(folder / "model.orm.json", traced(json.loads((folder / "model.orm.json").read_text()), kind))
        with pytest.raises(TraceModelUnsupportedError, match=CAUSE[kind]):
            Example(folder).digests()
        return
    elif consumer == "check-operations-result":
        model = write(tmp_path / "model.orm.json", traced(compat.TABLE["small_model"], kind))
        with pytest.raises(TraceModelUnsupportedError, match=CAUSE[kind]):
            api.prepare_derivations(model, write(tmp_path / "population.json", compat.TABLE["small_population"]))
        return
    else:
        refuse_replay(kind, tmp_path)
        return
    printed = (result.stdout + result.stderr).decode()
    assert result.returncode == 3, printed
    assert "trace:unsupported-reader" in printed and CAUSE[kind] in printed.replace("\\", ""), printed


def refuse_replay(kind, tmp_path):
    """A replay whose contract names the changed model by its new digest still reaches the loader."""
    from gnd.exp.session_contract import DataDrivenContract, SessionContractError
    from gnd.exp.session_replay import reconstruct
    from gnd.exp.session_store import SessionStore

    root, policy, _, _ = compat._walk_session(tmp_path)
    assert compat.run_main(["exp", "run", str(root), "--adapter-policy", str(policy)]).returncode == 0
    model, run = root / "model.orm.yaml", root / "runs/run-0001"
    write(model, traced(compat.YAML(typ="safe").load(model), kind))
    contract = json.loads((root / "session.contract.json").read_text())
    contract["cases"][0]["verify"]["model"] = compat._bound(root, "model.orm.yaml")
    with pytest.raises((SessionContractError, ModelValidationError, ValueError)) as refused:
        reconstruct(SessionStore(run, run_id=run.name), DataDrivenContract.model_validate(contract), allow_terminal=True)
    assert "integrity" in str(refused.value) or "trace:unsupported-reader" in str(refused.value)


def test_every_owed_refusal_is_covered():
    """The two lists above are the lists milestone 20 left behind."""
    pending = json.loads((compat.FIXTURES / "trace-compatibility/v1/pending.json").read_text())
    rows = [row["id"] for row in compat.CONSUMERS if row["id"] not in SUPPORTED]
    assert [row["consumer"] for row in pending["refusals"]] == rows + IN_PROCESS
    assert {row["consumer"] for row in pending["refusals"] if not row["names_the_rule"]} == ONE_CODE


def test_self_parsing_readers_refuse():
    from gnd.model import refuse_trace_document
    from gnd.model._includes import guard_document

    for document in (traced(compat.TABLE["small_model"], "rule"), traced(compat.TABLE["small_model"], "results")):
        for refuse in (refuse_trace_document, lambda value: guard_document(value, "any")):
            with pytest.raises(TraceModelUnsupportedError):
                refuse(document)
    refuse_trace_document(compat.TABLE["small_model"])
    refuse_trace_document("not a mapping")


@pytest.mark.parametrize("version", range(2, 7))
def test_earlier_versions_cannot_hold_the_new_sections(tmp_path, version):
    """An old version number must not carry a rule that old readers never check."""
    base = {**compat.TABLE["small_model"], "version": version}
    if version > 4:
        base["model_id"] = "urn:gnd-fixture:small@1"
    new = traced(base, "rule")
    parts = {
        "results": {**base, "operations": [{**base["operations"][0], "results": new["operations"][-1]["results"]}]},
        "rules": {**base, "trace_rules": new["trace_rules"]},
        "effects": {**base, "operations": [{**base["operations"][0], "effects": []}]},
    }
    assert api.validate(write(tmp_path / "base.orm.json", base))["exit_code"] == 0
    for name, document in parts.items():
        report = api.validate(write(tmp_path / f"{name}.orm.json", document))
        assert report["exit_code"] == 3 and report["issues"][0]["rule_id"].startswith("jsonschema:"), name


FIELD = {"name": "seen", "object_type": "token"}


@pytest.mark.parametrize(("results", "rule_id"), [
    ([FIELD, FIELD], "trace:duplicate-field"),
    ([{**FIELD, "object_type": "nothing"}], "trace:unknown-type"),
    ([{**FIELD, "nullable": True, "many": True}], "jsonschema:not"),
    ([], "jsonschema:minItems"),
])
def test_wrong_result_declarations(tmp_path, results, rule_id):
    document = traced(compat.TABLE["small_model"], "results")
    document["operations"][-1]["results"] = results
    report = api.validate(write(tmp_path / "m.orm.json", document))
    assert (report["exit_code"], [row["rule_id"] for row in report["issues"]]) == (3, [rule_id])


@pytest.mark.parametrize("section", ["includes", "reference_populations"])
def test_a_trace_model_has_no_includes_or_references(tmp_path, section):
    document = {**traced(compat.TABLE["small_model"], "rule"),
                section: [{"id": "a", "path": "a.json", "sha256": "0" * 64}]}
    assert api.validate(write(tmp_path / "m.orm.json", document))["exit_code"] == 3


# --- the loaded object ------------------------------------------------------------ #


def test_trace_model_is_accepted_only_where_it_is_supported(desk, tmp_path):
    policy = load_trace_model(write(tmp_path / "m.orm.json", {**CASES["model"], "trace_rules": [CASES["rules"][name] for name in CASES["rules"]]}))
    pre = load_trace_population(policy, desk["populations"]["booked"])
    assert api.validate(policy)["exit_code"] == 0
    checked = api.check(policy, pre)
    assert checked["exit_code"] == 0
    assert [row["rule_id"] for row in checked["warnings"]] == ["trace:not-judged"]
    assert api.transition(policy, pre, {"steps_schema": 2})["exit_code"] == 3
    assert not hasattr(policy, "operations") and "reservation" not in repr(policy)
    policy.trace_rules.clear()
    assert policy.trace_rules
    for call in (api.check_with_receipt, api.check_with_extensions, api.prepare_derivations, api.verbalize_model,
                 api.diff, api.compose):
        with pytest.raises(TypeError):
            call(policy, pre)
    for refused in (api.why_not(policy, pre, "reservation_has_flight"), api.export_souffle(policy, pre)):
        assert refused["exit_code"] == 3


@pytest.mark.parametrize("command", ["validate", "check"])
def test_supported_commands_name_the_model_file(desk, tmp_path, capsys, command):
    model = write(tmp_path / "m.orm.json", {**CASES["model"], "trace_rules": list(CASES["rules"].values())})
    argv = [command, str(model), *([str(desk["populations"]["booked"])] if command == "check" else []), "--format", "json"]
    assert cli.main(argv) == 0
    report = valid(json.loads(capsys.readouterr().out))
    assert report["model"] == str(model)
    assert cli.main(argv[:-2]) == 0
    assert ("not judged" in capsys.readouterr().out) is (command == "check")


def test_validate_trace_prints_the_digests_a_log_needs(desk, tmp_path, capsys):
    rules = list(CASES["rules"].values())
    model = write(tmp_path / "m.orm.json", {**CASES["model"], "trace_rules": rules})
    assert cli.main(["validate", str(model), "--trace"]) == 0
    printed = dict(line.split() for line in capsys.readouterr().out.splitlines()[1:4])
    assert printed == {"model_digest": desk["header"]["model_digest"], "operations_digest": desk["header"]["operations_digest"],
                       "trace_rules_digest": trace_rules_digest(rules)}
    assert trace_rules_digest(rules) != trace_rules_digest([])


# --- logs ------------------------------------------------------------------------------ #


def test_schema_1_walk_needs_a_call_log(desk):
    walk = {**desk["header"], "steps_schema": 1, "steps": []}
    del walk["session_id"], walk["history"], walk["trace_rules_digest"]
    report = valid(api.transition(desk["model"], desk["populations"]["booked"], walk))
    assert (report["schema_version"], report["exit_code"], report["issues"][0]["rule_id"]) == (18, 3, "trace:call-log-required")
    with pytest.raises(ValueError, match="call log"):
        api.transition(compat.EXPENSE / "v2_expense.orm.yaml", compat.WALK / "pre.pop.yaml", compat.WALK / "steps.json",
                       proposed={"call_id": "c", "op": "x", "bindings": {}})


def test_call_log_over_an_older_model(tmp_path):
    """The walk of milestone 19's fixture as a call log gives the same inner report."""
    walk = json.loads((compat.WALK / "steps.json").read_text())
    events = []
    for number, step in enumerate(walk["steps"], start=1):
        events += [{"event": "call", "call_id": f"c{number}", **step},
                   {"event": "outcome", "call_id": f"c{number}", "status": "succeeded"}]
    log = {**walk, "steps_schema": 2, "session_id": "s", "history": "complete", "trace_rules_digest": trace_rules_digest([]),
           "events": events}
    del log["steps"]
    args = (compat.EXPENSE / "v2_expense.orm.yaml", compat.WALK / "pre.pop.yaml")
    for post in (None, compat.WALK / "post.pop.yaml"):
        old, new = api.transition(*args, walk, post), valid(api.transition(*args, log, post))
        assert new["exit_code"] == old["exit_code"]
        ignored = ("assurance",)
        assert {k: v for k, v in new["report"].items() if k not in ignored} == {k: v for k, v in old.items() if k not in ignored}


ACCEPTED = [name for name in LOGS if LABELS[name]["exit"] != 3]


@pytest.mark.parametrize("name", ACCEPTED)
def test_every_prefix_is_a_legal_log(desk, name):
    """What is known at the start of a call does not change when the log grows."""
    case = {key: value for key, value in LOGS[name].items() if key not in ("post", "proposed")}
    whole = {row["call_id"]: row for row in run(desk, case)["trace"]["calls"]}
    for length in range(len(case["events"]) + 1):
        report = valid(run(desk, {**case, "events": case["events"][:length]}))
        assert report["exit_code"] in (0, 1, 2, 4)
        for row in report["trace"]["calls"]:
            for key in ("event", "operation", "start_state", "step"):
                assert row[key] == whole[row["call_id"]][key]


def test_errors_map_to_events(desk):
    """G6: a shape, an argument and a result error on one event give the same number and call."""
    lookup = {"event": "call", "call_id": "c7", "op": "look_up", "bindings": {"reservation": "R01"}}
    first = [{"event": "call", "call_id": "c1", "op": "look_up", "bindings": {"reservation": "R01"}}]
    broken = [
        [*first, {**lookup, "extra": 1}],
        [*first, {**lookup, "bindings": {"reservation": 7}}],
        [*first, {**lookup, "op": "fly"}],
    ]
    for events in broken:
        report = run(desk, {"events": events})
        assert [(row["path"].split("]")[0], row["call_id"]) for row in report["issues"]] == [("$.events[2", "c7")]


def test_a_file_and_a_loaded_document_give_the_same_report(desk, tmp_path, capsys):
    for name in ("write-times-out-and-succeeded", "result-null", "partial-history"):
        case = LOGS[name]
        steps = write(tmp_path / "log.json", log_of(desk, case))
        argv = ["check", str(desk["model"]), "--pre", str(desk["populations"]["booked"]), "--steps", str(steps)]
        code = cli.main([*argv, "--format", "json"])
        printed = json.loads(capsys.readouterr().out)
        assert code == printed["exit_code"] == LABELS[name]["exit"]
        assert printed == run(desk, case)
        assert cli.main(argv) == code
        text = capsys.readouterr().out
        if code == 3:
            assert "trace:result-null" in text
        else:
            assert "CALL LOG s-1" in text and all(call["call_id"] in text for call in LABELS[name]["calls"])


def test_no_argument_or_result_value_is_repeated(desk, tmp_path, capsys):
    """The inner report has its own redaction, so only the parts this milestone adds are checked."""
    call = {"event": "call", "call_id": "c1", "op": "look_up", "bindings": {"reservation": MARKER}}
    outcome = {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {"flight": MARKER, "note": MARKER}}
    good = [call, outcome]
    broken = [
        [{**call, "bindings": {"reservation": [MARKER]}}],
        [{**call, "bindings": {"reservation": {"x": MARKER}}}],
        [{**call, "op": "move"}],
        [{"event": MARKER}], [{**outcome, "status": MARKER}],
        [call, {**outcome, "status": "failed"}],
        [call, {**outcome, "result": {"flown": MARKER}}], [call, {**outcome, "result": {"seats": MARKER}}],
        [call, {**outcome, "result": {"flown_flights": MARKER}}], [call, {**outcome, "result": {"flight": [MARKER]}}],
        [{**call, "op": "cancel", "bindings": {"reservation": MARKER, "x": MARKER}}],
        [{"event": "end", "session": MARKER}],
    ]
    accepted = run(desk, {"events": good})
    assert accepted["exit_code"] == 0
    assert MARKER not in json.dumps({key: value for key, value in accepted.items() if key != "report"})
    for events in broken:
        report = run(desk, {"events": events})
        assert report["exit_code"] == 3 and MARKER not in json.dumps(report), events
        steps = write(tmp_path / "log.json", log_of(desk, {"events": events}))
        assert cli.main(["check", str(desk["model"]), "--pre", str(desk["populations"]["booked"]), "--steps", str(steps)]) == 3
        assert MARKER not in capsys.readouterr().out


def test_redacted_roles_stay_redacted(desk, tmp_path):
    document = copy.deepcopy(CASES["model"])
    document["fact_types"][0]["redact"] = True
    model = write(tmp_path / "m.orm.json", document)
    policy = load_trace_model(model)
    log = {**desk["header"], "model_digest": transition_model_identity(policy._model), "events": [
        {"event": "call", "call_id": "c1", "op": "move", "bindings": {"reservation": "R01", "flight": MARKER}},
        {"event": "outcome", "call_id": "c1", "status": "succeeded"}]}
    # The report schema does not know redacted facts in computed_post. Schema 1 walks have the same gap.
    report = api.transition(model, desk["populations"]["booked"], log)
    assert (report["exit_code"], report["report"]["schema_version"]) == (0, 9)
    assert MARKER not in json.dumps(report)


def test_uncovered_helper_inputs(tmp_path):
    """A snapshot rule over a computed relation, with and without the facts it is computed from."""
    document, population = compat._base("derived")
    document = json.loads(json.dumps(document))
    pop = compat.YAML(typ="safe").load(population) if not isinstance(population, dict) else population
    model = write(tmp_path / "m.orm.json", document)
    policy = load_trace_model(model)
    log = {"steps_schema": 2, "model": "m", "session_id": "s", "history": "complete", "events": [],
           "model_digest": transition_model_identity(policy._model),
           "operations_digest": operations_digest(policy._model.operations), "trace_rules_digest": trace_rules_digest([])}
    from gnd.model import derivation_dependency_closure, structured_derivation_ids
    from gnd.model_queries import named_fact_types

    heads = set(structured_derivation_ids(policy._model))
    read = named_fact_types([document["constraints"], [ft.get("constraints") for ft in document["fact_types"]]])
    leaf = min(derivation_dependency_closure(document, min(heads & read))[0])
    ok = api.transition(model, write(tmp_path / "full.json", pop), log)
    assert "trace:helper-inputs-uncovered" not in {row["rule_id"] for row in ok["issues"]}
    pop["population"]["covers"] = [name for name in pop["population"]["covers"] if name != leaf]
    pop["facts"].pop(leaf, None)
    less = write(tmp_path / "less.json", pop)
    full = tmp_path / "full.json"
    for pre, post, where in ((less, None, ["pre"]), (full, less, ["post"]), (less, less, ["pre", "post"])):
        refused = api.transition(model, pre, log, post)
        found = [row["path"] for row in refused["issues"] if row["rule_id"] == "trace:helper-inputs-uncovered"]
        assert (refused["exit_code"], found) == (3, [f"$.{name}.covers" for name in where])


@pytest.mark.parametrize("kind", ["derived", "semiderived"])
@pytest.mark.parametrize("flight,covers,exit_code", [
    ("F2", ["has_flight", "has_status", "active_flight"], 0),
    ("BAD", ["has_flight", "has_status", "active_flight"], 1),
    ("F2", ["has_flight", "has_status"], 3),
    ("F2", ["has_status", "active_flight"], 3),
])
def test_exit_code_with_a_state_rule_over_a_helper(tmp_path, kind, flight, covers, exit_code):
    """A session that follows every rule exits 0 if the helper and its inputs are covered at the start."""
    example = REPO_ROOT / "src/gnd/examples/tool_audit/model.orm.yaml"
    document = json.loads(json.dumps(YAML(typ="safe").load(example)))
    del document["trace_rules"]
    key = {"reservation": "$r", "flight": "$f"}
    document["fact_types"].append({
        **document["fact_types"][0], "id": "active_flight", "reading": "{Reservation} is active for {Flight}",
        "derivation": kind, "derivation_rule": {"head": key, "body": [
            {"fact_type": "has_flight", "bind": key},
            {"fact_type": "has_status", "bind": {"reservation": "$r", "status": "active"}}]}})
    document["constraints"] = [{
        "id": "no_bad_flight", "type": "guarded", "modality": "alethic", "source": "explicit", "status": "confirmed",
        "provenance": {"csdp_step": 4, "user_quote": "An active reservation has a flight that is not BAD."},
        "antecedent": [{"fact_type": "has_status", "bind": {"reservation": "$r", "status": "active"}}],
        "consequent": {"exists": {"atoms": [{"fact_type": "active_flight", "bind": key}],
                                  "where": [{"left": "$f", "operator": "!=", "right": "BAD"}]}}}]
    model = write(tmp_path / "m.orm.json", document)
    policy = load_trace_model(model)
    start = [{"reservation": "R", "flight": "F1"}]
    facts = {"has_flight": start, "has_status": [{"reservation": "R", "status": "active"}], "active_flight": start}
    pre = write(tmp_path / "p.json", {
        "population": {"model": "m", "model_id": document["model_id"], "source": "fixture", "covers": covers},
        "facts": {name: rows for name, rows in facts.items() if name in covers}})
    log = {"steps_schema": 2, "model": "m", "session_id": "s", "history": "complete",
           "model_digest": transition_model_identity(policy._model),
           "operations_digest": operations_digest(policy._model.operations), "trace_rules_digest": trace_rules_digest([]),
           "events": [{"event": "call", "call_id": "c1", "op": "rebook", "bindings": {"reservation": "R", "flight": flight}},
                      {"event": "outcome", "call_id": "c1", "status": "succeeded"},
                      {"event": "end", "session": "completed"}]}
    report = valid(api.transition(model, pre, log))
    assert report["exit_code"] == exit_code
    missing = ({"has_flight", "active_flight"} - set(covers)) if exit_code == 3 else set()
    for row in report["issues"]:
        assert all(f"'{name}'" in row["message"] for name in missing)
        assert "add each of these to `covers`, with its rows at the start" in row["message"]
    assert bool(report["issues"]) == bool(missing)


def test_a_quote_is_not_a_read(tmp_path):
    """The provenance of a rule may hold any key, also ``fact_type``."""
    from gnd.model import structured_derivation_ids

    document = json.loads(json.dumps(compat._base("derived")[0]))
    head = structured_derivation_ids(load_trace_model(write(tmp_path / "m.orm.json", document))._model)[0]
    for part in (document, *document["fact_types"]):
        part.pop("constraints", None)
    base = next(ft for ft in document["fact_types"] if not isinstance(ft.get("derivation_rule"), dict))
    base["constraints"] = [{"type": "uniqueness", "roles": [role["role_name"] for role in base["roles"]],
                            "modality": "alethic", "source": "explicit", "status": "confirmed",
                            "provenance": {"csdp_step": 4, "user_quote": "Once.", "fact_type": head}}]
    model = write(tmp_path / "m.orm.json", document)
    policy = load_trace_model(model)
    log = {"steps_schema": 2, "model": "m", "session_id": "s", "history": "complete", "events": [],
           "model_digest": transition_model_identity(policy._model),
           "operations_digest": operations_digest(policy._model.operations), "trace_rules_digest": trace_rules_digest([])}
    pop = write(tmp_path / "p.json", {"population": {"model": "m", "model_id": document.get("model_id"), "source": "fixture",
                                                     "covers": []}, "facts": {}})
    report = api.transition(model, pop, log)
    assert report["exit_code"] != 3, report["issues"]


def test_a_call_without_effects_buys_no_leniency(tmp_path):
    """The frame of a failed call says nothing about a change that another call must explain."""
    document = copy.deepcopy(CASES["model"])
    soft = copy.deepcopy(next(op for op in document["operations"] if op["id"] == "move"))
    document["operations"].append({**soft, "id": "soft_move", "frame": {"modality": "deontic"}})
    model = write(tmp_path / "m.orm.json", document)
    policy = load_trace_model(model)
    pre, post = CASES["populations"]["booked"], copy.deepcopy(CASES["populations"]["booked"])
    post["facts"]["reservation_has_flight"] = [{"reservation": "R01", "flight": "F09"}, {"reservation": "R02", "flight": "F07"}]
    pre, post = write(tmp_path / "pre.json", pre), write(tmp_path / "post.json", post)

    def exit_code(*calls):
        events = []
        for number, (op, status) in enumerate(calls):
            events += [{"event": "call", "call_id": f"c{number}", "op": op, "bindings": {"reservation": "R01", "flight": "F09"}},
                       {"event": "outcome", "call_id": f"c{number}", "status": status}]
        log = {"steps_schema": 2, "model": "m", "session_id": "s", "history": "complete", "events": events,
               "model_digest": transition_model_identity(policy._model), "trace_rules_digest": trace_rules_digest([]),
               "operations_digest": operations_digest(policy._model.operations)}
        return api.transition(model, pre, log, post)["exit_code"]

    assert exit_code(("move", "succeeded")) == 1
    assert exit_code(("move", "succeeded"), ("soft_move", "failed")) == 1
    assert exit_code(("move", "succeeded"), ("soft_move", "succeeded")) in (0, 2)


def test_earlier_models_mean_the_same_as_version_7(tmp_path):
    """Every fixture model of an earlier version that uses only sections version 7 has."""
    names = sorted(path for suffix in ("yaml", "json") for path in (REPO_ROOT / "tests/fixtures").rglob(f"*.orm.{suffix}"))
    compared = 0
    for name in names:
        try:
            document = compat.YAML(typ="safe").load(name.read_text(encoding="utf-8"))
        except (YAMLError, UnicodeDecodeError):  # some fixtures are unreadable on purpose
            continue
        if (not isinstance(document, dict) or document.get("version") not in range(1, 7)
                or {"includes", "reference_populations", "fact_type_constraints"} & set(document)):
            continue
        answers = []
        for version in (document["version"], 7):
            path = tmp_path / "m.orm.json"
            path.write_text(json.dumps({**document, "version": version}, default=str))
            report = api.validate(path)
            answers.append([report["exit_code"], *([(row["path"], row["rule_id"]) for row in report[key]]
                                                   for key in ("issues", "warnings"))])
        assert answers[0] == answers[1], name
        compared += 1
    assert compared > 300


@pytest.mark.parametrize("field", ["anchor", "reviewed_in"])
def test_an_imported_rule_needs_real_evidence(tmp_path, field):
    provenance = {"framework": "f", "artifact": "a", "commit": "c", "sha256": "0" * 64, "anchor": "text",
                  "reviewed_in": "r"}
    issues = []
    for value in (provenance, {**provenance, field: " \t\n "}):
        rule = {**CASES["rules"]["clean_check"], "source": "imported", "provenance": value}
        model = write(tmp_path / "m.orm.json", {**CASES["model"], "trace_rules": [rule]})
        issues.append([(row["rule_id"], row["path"]) for row in api.validate(model)["issues"]
                       if row["path"].endswith(field)])
    assert issues[0] == []
    assert issues[1] and issues[1][0][1] == f"$.trace_rules[id=clean_check].provenance.{field}"


def test_a_trace_model_lists_its_rules_and_operations(tmp_path):
    """A caller can tell which trace rules a report must account for, and which operations change facts."""
    document = {**CASES["model"], "trace_rules": [CASES["rules"]["clean_check"]]}
    policy = load_trace_model(write(tmp_path / "m.orm.json", document))
    assert [(rule["id"], rule["type"], rule["modality"]) for rule in policy.trace_rules] == [
        ("clean_check", "requires-earlier", "alethic")]
    assert policy.declared_operations == [
        {"id": op["id"], "effects": bool(op["effects"]), "preconditions": bool(op.get("preconditions"))}
        for op in document["operations"]]
    assert {(row["effects"], row["preconditions"]) for row in policy.declared_operations} >= {(False, False), (True, True)}
    policy.declared_operations[0]["effects"] = policy.trace_rules[0]["id"] = "changed"
    assert policy.declared_operations[0]["effects"] != "changed" and policy.trace_rules[0]["id"] == "clean_check"


HALF = "\ud800"


@pytest.mark.parametrize("place", ["session_id", "model_digest", "call_id", "argument", "field", "value", "in a list", "key"])
def test_half_a_surrogate_pair_is_refused(desk, tmp_path, capsys, place):
    call = {"event": "call", "call_id": "c1", "op": "look_up", "bindings": {"reservation": "R01"}}
    outcome = {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {}}
    log = {**desk["header"], "events": [call, outcome]}
    where = f"$.{place}"
    if place in log:
        log[place] = HALF
    elif place == "call_id":
        call["call_id"], where = HALF, "$.events[1].call_id"
    elif place == "argument":
        call["bindings"]["reservation"], where = HALF, "$.events[1].bindings.reservation"
    elif place == "field":
        outcome["result"][HALF], where = "x", "$.events[2].result"
    elif place == "key":
        log[HALF], where = 1, "$"
    else:
        name, value = ("flight", HALF) if place == "value" else ("flown_flights", ["F01", HALF])
        outcome["result"][name], where = value, f"$.events[2].result.{name}"
    report = valid(api.transition(desk["model"], desk["populations"]["booked"], log))
    about = "c1" if where.startswith("$.events") and place != "call_id" else None
    assert (report["exit_code"], [(row["path"], row["call_id"]) for row in report["issues"]]) == (3, [(where, about)])
    steps = write(tmp_path / "log.json", log)
    for flags in ([], ["--format", "json"]):
        assert cli.main(["check", str(desk["model"]), "--pre", str(desk["populations"]["booked"]),
                         "--steps", str(steps), *flags]) == 3
        capsys.readouterr().out.encode("utf-8")


@pytest.mark.parametrize("name", ["model_digest", "operations_digest", "trace_rules_digest"])
def test_a_digest_ends_where_it_ends(desk, name):
    log = {**desk["header"], "events": [], name: desk["header"][name] + "\n"}
    report = api.transition(desk["model"], desk["populations"]["booked"], log)
    assert [(row["path"], row["rule_id"]) for row in report["issues"]] == [(f"$.{name}", "transition:steps-shape")]


def test_nobody_gets_a_model_for_a_version_7_document():
    from gnd.model import Model

    for document in (CASES["model"], {**CASES["model"], "operations": []}):
        with pytest.raises(TraceModelUnsupportedError, match="load_trace_model"):
            Model.model_validate(document)
        with pytest.raises(TraceModelUnsupportedError):
            Model(**document)
        with pytest.raises(TraceModelUnsupportedError):
            Model.model_validate(document, context={"gnd.model loader": True})
    Model.model_validate({**compat.TABLE["small_model"]})


def test_the_plan_app_reports_the_verdict_of_a_call_log(tmp_path):
    import shutil

    from gnd.examples.plan_apps.core import Example, check_gnd
    from gnd.model import load_model

    folder = tmp_path / "course"
    shutil.copytree(REPO_ROOT / "src/gnd/examples/plan_apps/course", folder)
    example = Example(folder)
    operation = next(op for op in load_model(example.model).operations if op.get("effects"))
    state = json.loads(example.state.read_text())
    values = {}
    for parameter in operation["parameters"]:
        values[parameter["name"]] = next(
            (fact[role["role_name"]] for ft in example.document["fact_types"] for role in ft["roles"]
             if role["object_type"] == parameter["object_type"] for fact in state["facts"].get(ft["id"], [])), "x")
    log = {"steps_schema": 2, "model": "m", "session_id": "s", "history": "complete", **example.digests(),
           "trace_rules_digest": trace_rules_digest([]),
           "events": [{"event": "call", "call_id": "c1", "op": operation["id"], "bindings": values}]}
    steps = write(tmp_path / "log.json", log)
    wanted = api.transition(str(example.model), str(example.state), str(steps))
    answer = check_gnd(example, example.state, steps)
    assert wanted["exit_code"] == answer["exit"] != 0
    assert {"where": "call c1", "check": "state", "status": "not checked", "witness": None,
            "message": "trace:awaiting-result"} in answer["failures"]
    write(folder / "model.orm.json", traced(example.document, "results"))
    walk = write(tmp_path / "walk.json", {"steps_schema": 1, "steps": []})
    for steps_file in (walk, steps):
        refused = check_gnd(Example(folder), example.state, steps_file)
        assert refused["exit"] == 3 and refused["failures"]


def test_a_refusal_in_text_is_one_line_and_names_the_call(desk, tmp_path, capsys):
    log = log_of(desk, {"events": [
        {"event": "call", "call_id": "mañana", "op": "look_up", "bindings": {"reservation": "R01"}},
        {"event": "outcome", "call_id": "mañana", "status": "succeeded", "result": {"first\nsecond": "x"}}]})
    steps = write(tmp_path / "log.json", log)
    assert cli.main(["check", str(desk["model"]), "--pre", str(desk["populations"]["booked"]), "--steps", str(steps)]) == 3
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 1 and "(call mañana)" in lines[0]


def test_an_unreadable_log_with_a_proposed_call_is_a_report(desk, tmp_path):
    steps = tmp_path / "log.json"
    steps.write_text(json.dumps(log_of(desk, {"events": []})).replace('"events": []', '"events": [1e9999]'))
    proposed = {"call_id": "p", "op": "look_up", "bindings": {"reservation": "R01"}}
    for model in (desk["model"], compat.EXPENSE / "v2_expense.orm.yaml"):
        report = api.transition(model, desk["populations"]["booked"], steps, proposed=proposed)
        assert report["schema_version"] == 18 and report["exit_code"] == 3


def small(tmp_path, *, projection=False):
    """``stocked`` and ``archived`` with one write each, and on request a computed copy of ``stocked``."""
    said = {"source": "explicit", "status": "confirmed", "provenance": {"csdp_step": 3, "user_quote": "So."}}
    fact = lambda name, **more: {
        "id": name, "reading": "{Item} is " + name, "roles": [{"role_name": "item", "object_type": "item"}],
        "constraints": [{"type": "uniqueness", "roles": ["item"], "modality": "alethic", **said}], **more}
    change = lambda name, target: {
        "id": name, "reading": name + " {Item}", "parameters": [{"name": "item", "object_type": "item"}],
        "effects": [{"assert": {"fact_type": target, "bind": {"item": "$item"}}}], "frame": {"modality": "alethic"}, **said}
    facts = [fact("stocked"), fact("archived")]
    for unruled in facts[1:]:
        del unruled["constraints"]
    if projection:
        listing = fact("shelf_listing", derivation="derived", derivation_rule={
            "head": {"item": "$i"}, "body": [{"fact_type": "stocked", "bind": {"item": "$i"}}]})
        del listing["constraints"]
        facts.append(listing)
    model = write(tmp_path / "small.orm.json", {
        "version": 7, "model_id": "urn:gnd-fixture:small@1",
        "object_types": [{"id": "item", "kind": "value", "primitive": "String"}],
        "fact_types": facts, "operations": [change("stock", "stocked"), change("archive", "archived")]})
    policy = load_trace_model(model)

    def check(items, *events, post=None):
        pop = lambda rows, name: write(tmp_path / name, {
            "population": {"model": "m", "model_id": "urn:gnd-fixture:small@1", "source": "fixture", "covers": ["stocked"]},
            "facts": {"stocked": [{"item": item} for item in rows]}})
        log = {"steps_schema": 2, "model": "m", "session_id": "s", "history": "complete", "events": list(events),
               "model_digest": transition_model_identity(policy._model), "trace_rules_digest": trace_rules_digest([]),
               "operations_digest": operations_digest(policy._model.operations)}
        return api.transition(model, pop(items, "pre.json"), log, pop(post, "post.json") if post is not None else None)

    return check


def sent(call_id, op, item, status=None):
    events = [{"event": "call", "call_id": call_id, "op": op, "bindings": {"item": item}}]
    return events + ([{"event": "outcome", "call_id": call_id, "status": status}] if status else [])


@pytest.mark.parametrize("status", ["failed", "unknown", "succeeded"])
def test_a_call_without_effects_needs_no_coverage(tmp_path, status):
    """``archived`` is not covered. Only a call that changed it needs it to be."""
    check = small(tmp_path)
    stocked = sent("c1", "stock", "spruce", "succeeded")
    for post in (None, ["fir", "spruce"]) if status != "unknown" else (None,):
        assert check(["fir"], *stocked, post=post)["exit_code"] == 0
        report = check(["fir"], *stocked, *sent("c2", "archive", "spruce", status), post=post)
        assert report["exit_code"] == {"failed": 0, "unknown": 4, "succeeded": 3}[status], report["issues"]


def test_an_uncovered_computed_relation_is_no_crash(tmp_path):
    check = small(tmp_path, projection=True)
    for events in ([], sent("c1", "stock", "fir", "failed")):
        report = check(["spruce"], *events)
        assert report["exit_code"] in (0, 4) and report["error"] is None, report["error"]
        assert report["report"]["transition"]["post_snapshot"] is not None


def noise(rng, depth=0):
    kind = rng.randrange(9 if depth < 4 else 6)
    if kind < 6:
        return rng.choice([None, True, 0, -1.5, "", "call", "outcome", "end", "c1", "succeeded", "look_up", 2])
    if kind == 6:
        return [noise(rng, depth + 1) for _ in range(rng.randrange(4))]
    keys = ["event", "call_id", "op", "bindings", "status", "result", "session", "reservation", "x"]
    return {rng.choice(keys): noise(rng, depth + 1) for _ in range(rng.randrange(6))}


def test_random_json_is_refused_and_never_a_crash(desk):
    rng = random.Random(21)
    for _ in range(400):
        shape = rng.randrange(3)
        document = {**desk["header"], "events": noise(rng) if shape == 0 else [noise(rng) for _ in range(rng.randrange(5))]}
        if shape == 2:
            document[rng.choice(sorted(document))] = noise(rng)
            document["steps_schema"] = 2
        report = api.transition(desk["model"], desk["populations"]["booked"], document, proposed=noise(rng) if rng.random() < .2 else None)
        assert report["exit_code"] in ((3,) if report["trace"] is None else (0, 1, 2, 4)), report["error"]


@pytest.mark.parametrize("raw", [b"", b"[]", b"{", b'{"steps_schema": 2, "events": NaN}', b'{"steps_schema": 2, "steps_schema": 2}', b"\xff"])
def test_unreadable_files_are_refused(desk, tmp_path, raw):
    steps = tmp_path / "log.json"
    steps.write_bytes(raw)
    assert api.transition(desk["model"], desk["populations"]["booked"], steps)["exit_code"] == 3
    assert api.transition(desk["policy"], desk["populations"]["booked"], steps)["exit_code"] == 3


# --- the shared vectors ------------------------------------------------------------------ #

VECTORS = json.loads((REPO_ROOT / "tests/fixtures/trace-compatibility/v1/vectors.json").read_text())
SAID = {"modality": "alethic", "source": "explicit", "status": "confirmed",
        "provenance": {"csdp_step": 7, "user_quote": "The rule of the vector."}}
#: Each family's rule as a trace rule, and the result fields its operations return.
VECTOR_RULES = {
    "cancellation": ({
        "id": "judged", "type": "requires-earlier", "when": {"op": "cancel_reservation"}, **SAID,
        "earlier": {"op": "check_no_flown", "match": {"reservation": "$reservation"}, "result": {"flown": False},
                    "current": [{"fact_type": "reservation_has_flight",
                                 "bind": {"reservation": "$reservation", "flight": "$result.flight"}}]},
        "invalidated_by": [{"op": "replace_flight", "match": {"reservation": "$reservation"}}],
    }, {"flight": "flight", "flown": "flown", "status": "reservation_status"}),
    "read-after-write": ({
        "id": "judged", "type": "result-matches-state", "when": {"op": "read_setting"}, **SAID,
        "current": [{"fact_type": "setting_has_value", "bind": {"setting": "$setting", "value": "$result.value"}}],
    }, {"value": "setting_value"}),
}


@pytest.mark.parametrize("case", VECTORS["cases"], ids=lambda case: case["id"])
def test_vector(case, tmp_path):
    """The plain steps and the recorded results give the verdict that the vector asks for, at its call."""
    family = VECTORS["families"][case["family"]]
    rule, fields = VECTOR_RULES[case["family"]]
    document = copy.deepcopy(family["models"]["plain"])
    declared = {row["id"] for row in document["object_types"]}
    if "flown" in fields and "flown" not in declared:
        document["object_types"].append({"id": "flown", "name": "Flown", "kind": "value", "primitive": "Boolean"})
    returned = {step["op"]: set() for step in case["steps"]["plain"]}
    for event, step in zip(case["events"], case["steps"]["plain"], strict=True):
        returned[step["op"]] |= set(event["result"] or {})
    for operation in document["operations"]:
        # A field that no event of this case holds is declared as well, because the rule names it.
        names = returned.get(operation["id"], set()) | (
            {"flight", "flown"} if operation["id"] == "check_no_flown" else
            {"value"} if operation["id"] == "read_setting" else set())
        if names:
            operation["results"] = [{"name": name, "object_type": fields[name]} for name in sorted(names)]
    document.update(version=7, trace_rules=[rule])
    model = write(tmp_path / "vector.orm.json", document)
    policy = load_trace_model(model)
    events = []
    for event, step in zip(case["events"], case["steps"]["plain"], strict=True):
        done = {"event": "outcome", "call_id": event["id"], "status": "succeeded"}
        events += [{"event": "call", "call_id": event["id"], **step},
                   {**done, "result": event["result"]} if event["result"] is not None else done]
    log = {"steps_schema": 2, "model": "vector", "session_id": case["id"], "history": "complete",
           "model_digest": transition_model_identity(policy._model),
           "operations_digest": operations_digest(policy._model.operations),
           "trace_rules_digest": trace_rules_digest([rule]),
           "events": [*events, {"event": "end", "session": "completed"}]}
    population = write(tmp_path / "pre.pop.json", {
        "population": {"model": "vector", "model_id": document["model_id"], "source": "fixture",
                       "covers": [fact_type["id"] for fact_type in document["fact_types"]]},
        "facts": family["facts"]})
    [finding] = valid(api.transition(model, population, log))["trace"]["findings"]
    named = case["future"]["event_ids"]
    assert (finding["verdict"], finding["about"]) == (case["future"]["verdict"], named[-1])
    if finding["verdict"] != "fail":
        assert [*finding["evidence"], finding["about"]] == named


# --- coverage reads walk reports (gap G2) --------------------------------------------------- #


def covered_by(tmp_path, model, report):
    """The exit code and the output of ``gnd coverage --transition``."""
    result = compat.run_main(["coverage", str(model), "--transition", str(write(tmp_path / "walk.json", report)),
                              "--format", "json"])
    return result.returncode, result.stdout.decode()


@pytest.mark.parametrize(("post", "hidden", "version"), [(None, False, 8), ("claimed-post", False, 7), ("claimed-post", True, 9)])
def test_coverage_reads_walk_reports(tmp_path, post, hidden, version):
    """Every report version that a walk can have is accepted, and its rule IDs stay."""
    root = REPO_ROOT / "src/gnd/examples/approvals"
    document = YAML(typ="safe").load((root / "model.orm.yaml").read_text(encoding="utf-8"))
    if hidden:
        document["fact_types"][0]["redact"] = True
    model = write(tmp_path / "model.orm.json", json.loads(json.dumps(document, default=str)))
    loaded = load_model(model)
    steps = {**compat._read(root / "plan-draft-1.steps.json"), "model_digest": transition_model_identity(loaded),
             "operations_digest": operations_digest(loaded.operations)}
    report = api.transition(model, root / "state.pop.yaml", steps, root / f"{post}.pop.yaml" if post else None)
    assert (report["exit_code"], report["schema_version"]) == (1, version)
    code, text = covered_by(tmp_path, model, report)
    assert code == 0, text
    row = next(row for row in json.loads(text)["elements"] if row["address"].endswith("reimburse_expense"))
    failed = [v["locator"] for item in row["evidence"] for v in item["quote"]["verdicts"] if v["verdict"] == "fail"]
    assert "$.steps[1].preconditions[id=pre_submitted]" in failed
    code, text = covered_by(tmp_path, model, {**report, "model_digest": "sha256:" + "0" * 64})
    assert code == 3 and "coverage:model-digest-mismatch" in text


def test_coverage_names_a_call_log_report(tmp_path, desk):
    """Its findings are about rules that coverage has no element for."""
    case = CASES["logs"][0]
    code, text = covered_by(tmp_path, compat.EXPENSE / "v2_expense.orm.yaml", run(desk, case))
    assert code == 3 and "report of a call log" in text
