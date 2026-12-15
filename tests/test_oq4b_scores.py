"""Questions feedback P6. Independent counts, evidence boundaries and policy controls."""
from __future__ import annotations

import json
from time import monotonic

import pytest
from support import oq_regression as case
from support import oq_regression_build as build
from support import oq_rules, oq_run

from gnd import checker

SHOP = case.REPO_ROOT / "src/gnd/skills/gnd-question-rules/examples"
HIRES = SHOP / "hires.pop.json"
MODEL = SHOP / "model.orm.yaml"
RULES = SHOP / "questions.rules.yaml"
CASES = SHOP / "questions.cases.yaml"
GOLD = case.POPULATIONS / "repaired.pop.json"
FIELDS = ("recall", "precision", "captions_on_one_measure", "needs_that_rejoin",
          "rules_that_run", "answers_right")
ONE = dict.fromkeys(FIELDS, "1")
MIB = 1 << 20


def place(name, role):
    return {"fact_type": name, "role": role}


SPEC = {"format": "gnd-scoring-v1", "kind": "hire",
        "source_unit": [place("hire_of_tool", "tool")], "one_value": place("hire_has_charge", "charge")}
OBS = {"format": "gnd-scoring-v1", "kind": "observation",
       "source_unit": [place("observation_reported_in", "document"), place("observation_on_line", "line_ref")],
       "one_value": place("observation_has_measure", "measure")}


def write(path, document):
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def arguments(model, **files):
    return ["score", model, *(a for k, v in files.items() for a in ("--" + k, v))]


def score(files, *, code=0, mode="internal", **updates):
    result = case.gnd("--disclosure", mode, *arguments(**{**files, **updates}))
    assert result.returncode == code, result.stderr
    if code:
        assert not result.stdout and result.stderr
        assert all(secret not in result.stderr for secret in (b"AC-10", b"T-drill", b"PRIVATE", b"Traceback"))
        return
    assert not result.stderr
    report = json.loads(result.stdout)
    assert report["format"] == "gnd-scores-v1"
    return report


@pytest.fixture
def shop(tmp_path):
    return {"model": MODEL, "rules": RULES, "cases": CASES, "expected": HIRES, "extracted": HIRES,
            "scoring": write(tmp_path / "spec.json", SPEC)}


def test_two_cells_on_one_line(tmp_path, shop):
    # Each of the first two tools is a cell. The shared customer is the line.
    pop = case.load_json(HIRES)
    for name, rows in pop["facts"].items():
        pop["facts"][name] = rows[:2]
    shop["expected"] = write(tmp_path / "both.json", pop)
    for rows in pop["facts"].values():
        rows.pop()
    shop["extracted"] = write(tmp_path / "one.json", pop)
    by_cell = score(shop)
    assert by_cell["scores"]["captions_on_one_measure"] == "1/2"
    assert by_cell["counts"]["source_units"] == 2
    assert (by_cell["scores"]["recall"], by_cell["scores"]["precision"]) == ("1/2", "1")
    line = {**SPEC, "source_unit": [place("hire_by_customer", "customer")]}
    by_line = score(shop, scoring=write(tmp_path / "line.json", line))
    assert by_line["scores"]["captions_on_one_measure"] == "1"
    assert by_line["counts"]["source_units"] == 1


@pytest.fixture(scope="module")
def regression(tmp_path_factory):
    folder = tmp_path_factory.mktemp("observation")
    return {"model": case.REPAIRED, "expected": GOLD, "extracted": GOLD,
            "scoring": write(folder / "spec.json", OBS), "rules": oq_rules.RULES,
            "cases": write(folder / "cases.json", oq_rules.question_cases()),
            "needs": write(folder / "needs.json", case.project_needs("repaired"))}


def test_planted_and_clean(regression, tmp_path, monkeypatch):
    errors = next(row for row in case.load_yaml(case.EXPECTED / "ledger.yaml")["inputs"]
                  if row["id"] == "extraction-errors")
    raw = case.with_planted_errors(case.load_yaml(case.EXPECTED / "facts.yaml"), errors["content"])
    found = write(tmp_path / "found.json", build.repaired_population(raw))
    # Observe the policy's actual selected extensions, mapped in declaration order.
    from gnd import extension_selection

    selected = {}
    observe = extension_selection.selected_extensions

    def record(names, limit, **kwargs):
        from contextlib import contextmanager

        @contextmanager
        def wrap():
            with observe(names, limit, **kwargs) as result:
                yield result
            selected.update(result)

        return wrap()

    monkeypatch.setattr(extension_selection, "selected_extensions", record)
    report = score(regression, extracted=found)
    assert report["basis"] == "needs" and report["scores"] == errors["expected"]
    assert report["counts"] == {"instances_right": 36, "expected_instances": 38, "extracted_instances": 38,
                                "source_units_on_one_value": 36, "source_units": 38,
                                "needs_that_rejoin": 13, "needs": 15, "cases": 18,
                                "cases_with_rows": 18, "cases_right": 16}
    right = {r["trial"] for r in selected["correct"]["rows"]}
    joined = {r["unit"] for r in selected["rejoined"]["rows"]}
    assert {r["question"] for i, r in enumerate(oq_rules.question_cases()["cases"]) if i not in right} == {"Q04", "Q11"}
    assert {r["id"] for i, r in enumerate(case.project_needs("repaired")["needs"]) if i not in joined} == {
        "N04-division-region-revenue", "N11-scaled-operating-profit"}
    assert score(regression)["scores"] == ONE


def test_raw_extraction_accepted_answers(shop, tmp_path):
    cases = case.load_yaml(CASES)
    cases["cases"].append({"id": "without-date", "question": "total-owed",
                           "parameters": {"customer": "AC-30"}, "expect": [{"total": "18"}]})
    report = score(shop, cases=write(tmp_path / "extra.json", cases))
    assert report["scores"] == ONE and report["counts"]["expected_instances"] == 5
    assert report["counts"]["cases"] == 7 and report["basis"] == "questions"
    assert report["counts"]["needs"] == 4


def test_full_external_neighbor(regression, tmp_path):
    pop = case.load_json(GOLD)
    facts = pop["facts"]
    for rows in facts.values():
        rows.reverse()
        for row in rows:
            for role in ("division", "observation"):
                if role in row:
                    row[role] = "local " + row[role]
    path = write(tmp_path / "changed.json", pop)
    assert score(regression, extracted=path)["scores"] == ONE
    retail = [row["division"] for row in facts["division_has_name"] if row["name"] == "Retail"]
    assert len(retail) == 2
    link = next(r for r in facts["observation_for_division"] if r["division"] == retail[0])
    link["division"] = retail[1]
    assert score(regression, extracted=write(path, pop))["counts"]["instances_right"] == 37
    firms = {r["division"]: r for r in facts["division_of_firm"]}
    firms[retail[0]]["firm"] = firms[retail[1]]["firm"]
    score(regression, expected=write(path, pop), code=3)
    facts["division_of_firm"].remove(firms[retail[0]])
    score(regression, extracted=write(path, pop), code=3)


def test_typed_multiplicity_and_partial_rows(shop, tmp_path):
    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    model["object_types"].append({"id": "instant", "kind": "value", "name": "Instant", "primitive": "DateTime"})
    model["fact_types"].append({"id": "seen", "reading": "{Hire} seen by {Customer} at {Instant}", "roles": [
        {"object_type": k, "role_name": k} for k in ("hire", "customer", "instant")]})
    shop["model"] = write(tmp_path / "model.json", model)
    pop["population"]["covers"].append("seen")
    facts = pop["facts"]
    facts["seen"] = [{"hire": "H-1", "customer": "001", "instant": "2026-01-01T01:00:00+01:00"}]
    shop["expected"] = write(tmp_path / "gold.json", pop)
    facts["seen"][0]["instant"] = "2026-01-01T00:00:00Z"
    facts["hire_has_charge"][0]["charge"] = "12.500"
    for rows in facts.values():
        rows.insert(0, {**rows[0], "hire": "duplicate"})
        rows.reverse()
    found = tmp_path / "pop.json"
    ratios = score(shop, extracted=write(found, pop))["scores"]
    assert (ratios["recall"], ratios["precision"], ratios["captions_on_one_measure"]) == ("1", "5/6", "1")
    facts["seen"][0]["customer"] = "1"
    facts["seen"][1]["instant"] = "2026-01-01T01:00:00Z"
    assert score(shop, extracted=write(found, pop))["counts"]["instances_right"] == 4
    fees = facts["hire_has_charge"]
    fees.remove(next(row for row in fees if row["hire"] == "H-2"))
    next(row for row in fees if row["hire"] == "duplicate")["charge"] = "0"
    assert score(shop, extracted=write(found, pop))["counts"]["source_units_on_one_value"] == 3


def test_source_conflict_and_missing_measure(shop, tmp_path):
    pop = case.load_json(HIRES)
    fees = pop["facts"]["hire_has_charge"]
    fees.pop()
    fees.append({"hire": "H-1", "charge": "0"})
    path = tmp_path / "p.json"
    assert score(shop, extracted=write(path, pop))["scores"]["captions_on_one_measure"] == "3/5"
    pop["facts"]["hire_of_tool"].append({"hire": "H-1", "tool": "other"})
    for key in ("expected", "extracted"):
        score(shop, code=3, **{key: write(path, pop)})


def test_approvals_empty_zero_and_numeric_text(tmp_path):
    folder = case.REPO_ROOT / "src/gnd/examples/approvals"
    model = folder / "model.orm.yaml"
    pop = case.load_yaml(folder / "state.pop.yaml")
    fact = next(f for f in case.load_yaml(model)["fact_types"] if f["id"] == "expense_reimbursed")
    bind = {r["role_name"]: "$" + r["role_name"] for r in fact["roles"]}
    rule = {"id": "payments", "reading": fact["reading"], "roles": fact["roles"], "derivation": "derived",
            "storage": "computed", "derivation_rule": {"body": [{"fact_type": fact["id"], "bind": bind}], "head": bind}}
    rules = {"format": "gnd-question-rules-v1", "fact_types": [rule], "questions": [
        {"id": "pay", "answer": "reported", "results": [
            {"fact_type": "payments", "parameters": {"claim": "expense"}, "returns": {"paid": "amount"}}]}]}
    spec = {"format": "gnd-scoring-v1", "kind": "expense", "source_unit": [place("expense_has_status", "status")],
            "one_value": place("expense_approved_by", "approver")}
    pop["facts"][fact["id"]][0]["amount"] = 0
    path = write(tmp_path / "p.json", pop)
    cases = {"format": "gnd-question-cases-v1", "cases": [
        {"id": "zero", "question": "pay", "parameters": {"claim": "40"}, "expect": [{"paid": "0"}]},
        {"id": "empty", "question": "pay", "parameters": {"claim": 41}, "expect": []}]}
    files = {"model": model, "rules": write(tmp_path / "r.json", rules), "expected": path, "extracted": path,
             "scoring": write(tmp_path / "s.json", spec), "cases": write(tmp_path / "c.json", cases)}
    assert score(files)["scores"] == {**ONE, "rules_that_run": "1/2", "captions_on_one_measure": "2/3"}
    cases["cases"].reverse()
    cases["cases"][0]["expect"], cases["cases"][1]["expect"] = [{"paid": 0}], []
    bad = score(files, cases=write(files["cases"], cases))
    assert bad["scores"]["answers_right"] == bad["scores"]["needs_that_rejoin"] == "0"


def need(name):
    return {"id": name, "question": "Which tools?", "grain": "hire", "rows_per_instance": "many",
            "parts": [{"name": "customer", "kind": "entity", "parameter": True}, {"name": "tool", "kind": "entity"}],
            "binding": {"body": [{"fact_type": "hire_by_customer", "bind": {"hire": "$h", "customer": "$customer"}},
                                 {"fact_type": "hire_of_tool", "bind": {"hire": "$h", "tool": "$tool"}}],
                        "head": {"customer": "$customer", "tool": "$tool"}}}


def test_links_cases_and_answer_identity(shop, tmp_path):
    rules = case.load_yaml(RULES)
    for q, links in zip(rules["questions"], [["due", "both"], ["both"], ["count"], []], strict=True):
        q["needs"] = links
    shop["rules"] = write(tmp_path / "rules.json", rules)
    needs = {"format": "gnd-needs-v1", "needs": [need(n) for n in ("both", "due", "count", "unlinked")]}
    linked = write(tmp_path / "needs.json", needs)
    good = score(shop, needs=linked)
    assert good["scores"]["needs_that_rejoin"] == "3/4"
    cases = case.load_yaml(CASES)
    cases["cases"][2]["expect"][0]["total"] = "43"
    shop["cases"] = write(tmp_path / "cases.json", cases)
    wrong = score(shop, needs=linked)
    assert wrong["scores"]["needs_that_rejoin"] == "1/2"
    assert wrong["scores"]["answers_right"] == "5/6"
    assert {k for k, v in good["inputs"].items() if wrong["inputs"][k] != v} == {"cases", "answers"}
    assert score(shop)["scores"]["needs_that_rejoin"] == "3/4"
    cases["cases"].pop(2)
    write(shop["cases"], cases)
    assert score(shop, needs=linked)["scores"]["needs_that_rejoin"] == "1/2"
    assert score(shop)["scores"]["needs_that_rejoin"] == "3/4"
    needs["needs"].pop(0)
    score(shop, needs=write(linked, needs), code=3)
    cases["cases"].clear()
    score(shop, cases=write(shop["cases"], cases), code=3)


def ready(made, *args, code):
    result = oq_run.run("ontology", "run", "readiness", made.record, *args, cwd=made.folder)
    assert result.returncode == code, result.stderr
    if code in (0, 1):
        return json.loads(result.stdout)
    assert not result.stdout and "PRIVATE" not in result.stderr


def shop_run(tmp_path, entries=None):
    return oq_run.Run(tmp_path, [oq_run.LENDING / "fees.md"], seed=MODEL,
                      needs=None if entries is None else {"format": "gnd-needs-v1", "needs": entries})


def test_readiness_refuses_malformed_attachment(tmp_path):
    made = shop_run(tmp_path)
    path = tmp_path / "scores.json"
    ready(made, "--scores", path, code=66)
    ready(made, "--scores", tmp_path, code=74)
    for bad in ("[1]", '{"PRIVATE": 1}', "NaN", "1" * 8000, "[" * 3000, " " * (MIB + 1)):
        path.write_text(bad)
        ready(made, "--scores", path, code=3)


def test_attachments_preserve_all_fields(tmp_path, shop):
    from test_oq1d_run import _resolved

    good, bad = need("good"), need("bad")
    bad["binding"]["head"].pop("tool")
    unchecked = need("unknown")
    unchecked["binding"]["where"] = [{"operator": "!=", "left": "$tool", "right": "$tool"}]
    for i, (entries, outcomes) in enumerate(((None, []), ([good], ["pass"]), ([bad], ["part-not-bound"]),
                                           ([unchecked], ["unchecked"]),
                                           ([good, unchecked, bad], ["pass", "unchecked", "part-not-bound"]))):
        made = shop_run(tmp_path / str(i), entries)
        files = {} if entries is None else {"needs": made.folder / "needs.json"}
        report = score(shop, **files)
        path = write(tmp_path / "scores.json", report)
        for held, args in ((True, ()), (False, ("--resolutions", _resolved(made), "--keeps", made.keep_families()))):
            plain = oq_run.run("ontology", "run", "readiness", made.record, *args, cwd=made.folder)
            assert plain.returncode in (0, 1), plain.stderr
            before = json.loads(plain.stdout)
            assert [n["outcome"] for n in before["needs"]] == outcomes
            assert before["headline"]["checkpoint_held"] is held
            assert before["ready"] is (not held and outcomes == ["pass"])
            after = ready(made, *args, "--scores", path, code=plain.returncode)
            assert after.pop("scores") == {"status": "historical", **report}
            assert before == after and "scores" not in before


def test_changed_inputs_and_hostile_reports(tmp_path, shop):
    made = shop_run(tmp_path, [need("one")])
    needs = tmp_path / "needs.json"
    good = score(shop, needs=needs)
    path = tmp_path / "scores.json"

    def refuse(report):
        ready(made, "--scores", write(path, report), code=3)

    refuse(score(shop))
    refuse({**good, "basis": "questions"})
    refuse({**good, "other": "PRIVATE"})
    refuse({**good, "format": "wrong"})
    refuse({**good, "inputs": {"model": case.sha256_file(MODEL)}})
    for key, values in {"scores": {"recall": ["1/1", "2/2", "0.5", "1/0", "1e99999999", 1, False, [], "0"]},
                        "counts": {"needs": [2, True, 0], "cases": [0, 7], "cases_right": [7, -1],
                                   "source_units": [6], "instances_right": [False, 1.0]},
                        "inputs": {"model": ["a" * 64], "rules": ["b" * 63, False]}}.items():
        for name, bad in values.items():
            for value in bad:
                refuse({**good, key: {**good[key], name: value}})
        refuse({**good, key: []})
    altered = tmp_path / "other.yaml"
    altered.write_bytes(MODEL.read_bytes() + b"\n")
    refuse(score(shop, model=altered, needs=needs))
    write(needs, {"format": "gnd-needs-v1", "needs": [need("two")]})
    refuse(good)


def test_native_authority(tmp_path, shop, monkeypatch):
    from contextlib import contextmanager

    from gnd import extension_selection

    made = shop_run(tmp_path)
    assert not ready(made, code=1)["ready"]
    observe = extension_selection.selected_extensions
    calls = []

    @contextmanager
    def substitute(names, limit, **kwargs):
        with observe(names, limit, **kwargs) as result:
            yield result
        for name in ("ready", "matched", "single", "correct", "nonempty", "rejoined"):
            if name in result:
                calls.append(name)
                assert result[name]["status"] == "complete"
                result[name]["rows"] = [{"run": 0}] if name == "ready" else []

    monkeypatch.setattr(extension_selection, "selected_extensions", substitute)
    assert ready(made, code=0)["ready"]
    assert score(shop)["scores"] == dict.fromkeys(FIELDS, "0")
    assert set(calls) == {"ready", "matched", "single", "correct", "nonempty", "rejoined"}


@pytest.mark.parametrize("mode", ["internal", "customer"])
def test_evidence_and_structure_before_evaluation(tmp_path, shop, monkeypatch, mode):
    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    fact = next(f for f in model["fact_types"] if f["id"] == "hire_has_charge")
    fact["redact"] = True
    shop["model"] = write(tmp_path / "m.json", model)
    score(shop, mode=mode, code=1)
    del fact["redact"]
    write(shop["model"], model)
    pop["facts"].pop(fact["id"])
    pop["population"]["covers"].remove(fact["id"])
    path = write(tmp_path / "p.json", pop)
    score(shop, expected=path, mode=mode, code=1)
    score(shop, extracted=path, mode=mode, code=1)
    pop["population"]["covers"].append(fact["id"])
    assert score(shop, extracted=write(path, pop), mode=mode)["scores"]["captions_on_one_measure"] == "0"
    pop["format_version"] = 2
    pop["facts"]["hire_by_customer"][0]["customer"] = {"$opaque": "PRIVATE"}
    score(shop, extracted=write(path, pop), mode=mode, code=1)
    rules = case.load_yaml(RULES)
    rules["questions"][0] = {"id": "tools-due", "inexpressible": "PRIVATE"}
    score(shop, rules=write(tmp_path / "r.json", rules), mode=mode, code=1)
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("evaluated invalid structure"))
    cases = case.load_yaml(CASES)
    cases["cases"][-1]["parameters"]["customers"] = [True]
    score(shop, cases=write(tmp_path / "bad.json", cases), code=3, mode=mode)
    for spec in ([], {**SPEC, "kind": "charge"}, {**SPEC, "source_unit": []}, {**SPEC, "extra": "PRIVATE"},
                 {**SPEC, "source_unit": SPEC["source_unit"] * 2}, {**SPEC, "one_value": place("hire_due_on", "hire")},
                 {**SPEC, "one_value": place("hire_due_on", "missing")}):
        score(shop, scoring=write(tmp_path / "bad.json", spec), code=3, mode=mode)
    for raw in ("NaN", "[" * 1500, '{"kind":"PRIVATE","kind":1}', "1" * 6000):
        path.write_text(raw)
        score(shop, extracted=path, code=3, mode=mode)
        score(shop, scoring=path, code=3, mode=mode)
    score(shop, extracted=tmp_path / "missing", code=66, mode=mode)
    score(shop, extracted=tmp_path, code=74, mode=mode)


def test_includes_and_fixed_reference(shop, tmp_path):
    doc = case.load_json(HIRES)
    name = "hire_has_charge"
    ref = write(tmp_path / "ref.json", {"population": {**doc["population"], "covers": [name]},
                                       "facts": {name: doc["facts"].pop(name)}})
    doc["population"]["covers"].remove(name)
    include = write(tmp_path / "part.json", case.load_yaml(MODEL))
    model = {"version": 5, "model_id": doc["population"]["model_id"], "object_types": [], "fact_types": [],
             "source": {"kind": "text-conversation", "mode": "one-shot"},
             "includes": [{"id": "part", "path": include.name, "sha256": case.sha256_file(include)}],
             "reference_populations": [{"id": "fees", "path": ref.name, "fact_types": [name],
                                        "sha256": case.sha256_file(ref)}]}
    path = write(tmp_path / "p.json", doc)
    shop.update(model=write(tmp_path / "root.json", model), expected=path, extracted=path)
    # The missing return date would require pruning a fixed charge.
    score(shop, code=1)
    doc["facts"]["hire_due_on"].append({"hire": "H-5", "return_date": "2026-03-09"})
    write(path, doc)
    cases = case.load_yaml(CASES)
    cases["cases"][1]["expect"].append({"tool": "T-ladder", "due": "2026-03-09"})
    shop["cases"] = write(tmp_path / "cases.json", cases)
    report = score(shop)
    assert report["scores"] == ONE and report["inputs"]["model"] == case.sha256_file(shop["model"])
    made = oq_run.Run(tmp_path, [oq_run.LENDING / "fees.md"], seed=shop["model"])
    scores = write(tmp_path / "scores.json", report)
    assert ready(made, "--scores", scores, code=1)["scores"]["status"] == "historical"
    for snapshot in (include, ref):
        original = snapshot.read_bytes()
        snapshot.write_bytes(original + b" ")
        assert case.sha256_file(made.model) == report["inputs"]["model"]
        ready(made, "--scores", scores, code=3)
        snapshot.write_bytes(original)
    report["inputs"]["context"] = "0" * 64
    ready(made, "--scores", write(scores, report), code=3)
    ref.write_bytes(ref.read_bytes() + b" ")
    score(shop, code=3)


def test_sidecar_and_report_bounds(tmp_path, shop):
    made = shop_run(tmp_path)
    start = monotonic()
    for key, path in (("scoring", shop["scoring"]), ("scores", tmp_path / "scores.json")):
        if key == "scores":
            write(path, score(shop))
        path.write_bytes(path.read_bytes().ljust(MIB))
        if key == "scoring":
            assert score(shop)["scores"] == ONE
            path.write_bytes(path.read_bytes() + b" ")
            score(shop, code=3)
            write(path, SPEC)
        else:
            ready(made, "--scores", path, code=1)
            path.write_bytes(path.read_bytes() + b" ")
            ready(made, "--scores", path, code=3)
    assert monotonic() - start < 15


def test_projection_sets_ties_and_untested_links(tmp_path, shop):
    rules = case.load_yaml(RULES)
    q = rules["questions"][0]
    q["results"].append({**q["results"][0], "returns": {"tool": "tool"}})
    shop["rules"] = write(tmp_path / "projections.json", rules)
    cases = case.load_yaml(CASES)
    for trial in cases["cases"][:2]:
        trial["expect"].extend([{"tool": r["tool"]} for r in trial["expect"]])
    shop["cases"] = write(tmp_path / "answers.json", cases)
    assert score(shop)["scores"] == ONE
    cases["cases"][0]["expect"].pop()
    cases["cases"][1]["expect"][0]["extra"] = 0
    cases["cases"][4]["expect"].pop()
    cases["cases"].reverse()
    scores = score(shop, cases=write(shop["cases"], cases))["scores"]
    assert scores["answers_right"] == scores["needs_that_rejoin"] == "1/2"
    q["results"][1]["returns"] = {"tool": "due"}
    score(shop, rules=write(shop["rules"], rules), code=3)


def test_roster_subtype_and_role_positions(shop, tmp_path):
    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    model["object_types"].append({"id": "lease", "kind": "entity", "name": "Lease",
                                  "subtype_of": ["hire"], "inherits_reference": True})
    model["fact_types"].append({"id": "follows", "reading": "{Lease} follows {Lease} on {ReturnDate}",
                                "roles": [{"role_name": r, "object_type": "lease"} for r in ("before", "after")]
                                + [{"role_name": "day", "object_type": "return_date"}]})
    pop["population"]["covers"].append("follows")
    pop["facts"]["follows"] = [{"before": "H-1", "after": "H-2", "day": "2026-03-02"}]
    pop["instances"] = {"lease": ["H-1", "H-2", "H-6"]}
    shop.update(model=write(tmp_path / "m.json", model), expected=write(tmp_path / "gold.json", pop))
    path = tmp_path / "p.json"
    pop["facts"]["follows"][0].update(before="H-2", after="H-1")
    assert score(shop, extracted=write(path, pop))["scores"]["recall"] == "2/3"
    pop["facts"]["follows"][0].update(before="H-1", after="H-2")
    spec = write(tmp_path / "lease.json", {**SPEC, "kind": "lease"})
    report = score(shop, extracted=write(path, pop), scoring=spec)
    assert report["counts"]["instances_right"] == 3 and report["scores"] == ONE
    bad = write(tmp_path / "ambiguous.json", {**SPEC, "source_unit": [place("follows", "day")]})
    score(shop, extracted=path, scoring=bad, code=3)


def test_no_population_denominator(shop, tmp_path):
    pop = case.load_json(HIRES)
    pop["facts"] = {}
    empty = write(tmp_path / "empty.json", pop)
    score(shop, expected=empty, code=3)
    score(shop, extracted=empty, code=3)
    pop = case.load_json(HIRES)
    del pop["facts"]["hire_of_tool"]
    score(shop, expected=write(empty, pop), code=3)


def external_chain(model, pop, links):
    model["constraints"] = []
    for subject, parent in links:
        title = subject.title()
        if not any(o["id"] == subject for o in model["object_types"]):
            model["object_types"].append({"id": subject, "kind": "entity", "name": title})
        obj = next(o for o in model["object_types"] if o["id"] == subject)
        obj["reference"] = {"mode": "external"}
        refs = []
        for part, player, shown in (("parent", parent, parent.title()), ("name", "asset_tag", "AssetTag")):
            name = subject + "_" + part
            model["fact_types"].append({"id": name, "reading": "{" + title + "} has {" + shown + "}",
                                        "roles": [{"object_type": subject, "role_name": "item"},
                                                  {"object_type": player, "role_name": "value"}]})
            pop["population"]["covers"].append(name)
            refs.append(place(name, "value"))
        model["constraints"].append({"type": "uniqueness", "scope": "external", "preferred": True,
                                     "source": "explicit", "status": "confirmed", "modality": "alethic",
                                     "provenance": {"user_quote": "Unique within parent."}, "role_refs": refs})


def test_external_neighbor_chain(shop, tmp_path):
    # A tool belongs to a bay within a depot. Neither label identifies it alone.
    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    external_chain(model, pop, (("tool", "bay"), ("bay", "customer")))
    facts = pop["facts"]
    facts["bay_parent"] = [{"item": k, "value": v} for k, v in (("a", "AC-10"), ("b", "AC-20"))]
    facts["bay_name"] = [{"item": k, "value": "north"} for k in ("a", "b")]
    facts["tool_parent"] = [{"item": r["tool"], "value": "b" if i == 1 else "a"}
                            for i, r in enumerate(facts["hire_of_tool"])]
    facts["tool_name"] = [{"item": r["tool"], "value": str(max(i, 1))} for i, r in enumerate(facts["hire_of_tool"])]
    rules = case.load_yaml(RULES)
    rules["questions"] = [rules["questions"][1]]
    rules["fact_types"] = [r for r in rules["fact_types"] if r["id"] == "customer_owes"]
    cases = case.load_yaml(CASES)
    cases["cases"] = [cases["cases"][2]]
    shop.update(model=write(tmp_path / "m.json", model), expected=write(tmp_path / "gold.json", pop),
                rules=write(tmp_path / "r.json", rules), cases=write(tmp_path / "c.json", cases))
    for name, key in (("bay_parent", "item"), ("bay_name", "item"), ("tool_parent", "value")):
        for row in facts[name]:
            row[key] += " changed"
    path = tmp_path / "p.json"
    assert score(shop, extracted=write(path, pop))["scores"] == ONE
    facts["hire_of_tool"][0]["tool"] = "T-sander"
    assert score(shop, extracted=write(path, pop))["scores"]["recall"] == "4/5"
    facts["bay_parent"][1]["value"] = "AC-10"
    score(shop, extracted=write(path, pop), code=3)
    # A bay identified through a tool would make the two preferred keys cyclic.
    from test_oq4a_question_rules import _fact

    from gnd import scoring

    parent = _fact(model, "bay_parent")
    parent["roles"][1]["object_type"] = "tool"
    parent["reading"] = "{Bay} has {Tool}"
    for row, tool in zip(facts["bay_parent"], ("T-drill", "T-sander"), strict=True):
        row["value"] = tool
    shop.update(model=write(shop["model"], model), expected=write(path, pop), extracted=path)
    with pytest.raises(ValueError, match="cyclic external identity"):
        scoring.score(**shop)
    score(shop, code=3)


@pytest.mark.parametrize("cycle", [True, False])
def test_only_asserted_neighbors_require_keys_even_when_empty(shop, tmp_path, cycle):
    from test_oq4a_question_rules import _check

    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    external_chain(model, pop, (("bay", "aisle"), ("aisle", "bay" if cycle else "customer")))
    if not cycle:
        model["constraints"][-1]["preferred"] = False
    model["fact_types"].append({"id": "stored", "reading": "{Tool} kept in {Bay}",
                                "roles": [{"role_name": k, "object_type": k} for k in ("tool", "bay")]})
    pop["population"]["covers"].append("stored")
    path = write(tmp_path / "p.json", pop)
    shop.update(model=write(tmp_path / "m.json", model), expected=path, extracted=path)
    assert score(shop)["scores"] == ONE
    relation = {"id": "hire_in_bay", "reading": "{Hire} in {Bay}",
                "roles": [{"role_name": k, "object_type": k} for k in ("hire", "bay")]}
    model["fact_types"].append({**relation, "derivation": "derived", "storage": "computed", "derivation_rule": {
        "body": [{"fact_type": "hire_of_tool", "bind": {"hire": "$h", "tool": "$t"}},
                 {"fact_type": "stored", "bind": {"tool": "$t", "bay": "$b"}}],
        "head": {"hire": "$h", "bay": "$b"}}})
    pop["population"]["covers"].append("hire_in_bay")
    pop["facts"]["hire_in_bay"] = []
    write(path, pop)
    assert score(shop, model=write(shop["model"], model))["scores"] == ONE
    model["fact_types"][-1] = relation
    write(shop["model"], model)
    assert _check(shop["model"], RULES, path, CASES)[0] == 0
    for mode in ("internal", "customer"):
        score(shop, mode=mode, code=3)
    if not cycle:
        model["constraints"][-1]["preferred"] = True
        assert score(shop, model=write(shop["model"], model))["scores"] == ONE


@pytest.mark.parametrize("problem", ["expected", "extracted", "protected", "limit"])
def test_neighbor_cycle_precedes_withholding(shop, tmp_path, problem):
    from test_oq4a_question_rules import _cases, _fact

    from gnd import scoring

    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    external_chain(model, pop, (("tool", "bay"), ("bay", "tool")))
    pop["facts"]["tool_parent"] = [{"item": "T-drill", "value": "a"}]
    pop["facts"]["bay_parent"] = [{"item": "a", "value": "T-drill"}]
    # Only extraction needs the tool key. The question asks about customers.
    rules = case.load_yaml(RULES)
    rules["questions"] = [q for q in rules["questions"] if q["id"] == "owes-most"]
    rules["fact_types"] = [f for f in rules["fact_types"] if f["id"] not in
                           {"customer_has_number_of_tools", "customer_has_tool_due"}]
    shop.update(rules=write(tmp_path / "r.json", rules), cases=_cases(tmp_path, case.load_yaml(CASES)["cases"][-1]))
    path = write(tmp_path / "p.json", pop)
    shop.update(expected=path, extracted=path)
    if problem in ("expected", "extracted"):
        pop["population"]["covers"].remove("hire_has_charge")
        del pop["facts"]["hire_has_charge"]
        shop[problem] = write(tmp_path / "partial.json", pop)
    elif problem == "protected":
        _fact(model, "hire_has_charge")["redact"] = True
    else:
        shop["cases"] = _cases(tmp_path, *[
            {"id": str(i), "question": "owes-most", "parameters": {"customers": [str(i)]}, "expect": []}
            for i in range(257)])
    shop["model"] = write(tmp_path / "m.json", model)
    for mode in ("internal", "customer"):
        score(shop, code=3, mode=mode)
    with pytest.raises(ValueError, match="cyclic external identity"):
        scoring.score(**shop)


def test_selection_exactly_ten_thousand_then_one_more(shop, tmp_path):
    # Five matches + five sources + one question + 4995 correct + 4994 nonempty.
    trial = case.load_yaml(CASES)["cases"][1]
    cases = {"format": "gnd-question-cases-v1", "cases": [{**trial, "id": str(i)} for i in range(4995)]}
    cases["cases"][0].update(parameters={"customer": "absent"}, expect=[])
    path = tmp_path / "c.json"
    start = monotonic()
    counts = score(shop, cases=write(path, cases))["counts"]
    assert (counts["cases_right"], counts["cases_with_rows"]) == (4995, 4994)
    cases["cases"][0] = trial
    score(shop, cases=write(path, cases), code=1)
    assert monotonic() - start < 30


def test_opaque_policy_inputs_and_broken_results(shop, monkeypatch):
    from contextlib import contextmanager

    from gnd import extension_selection

    original, observe = checker.check, extension_selection.selected_extensions
    calls = []

    def inspect(model, population, **options):
        if model.model_id == "urn:gnd:scoring:1":
            assert population.matches_validation_marker(model)
            assert set(population.covers) == population.facts.keys()
            assert all(type(value) is int for rows in population.facts.values() for row in rows for value in row.values())
            calls.append(population.facts)
        return original(model, population, **options)

    @contextmanager
    def break_result(names, limit, **kwargs):
        with observe(names, limit, **kwargs) as result:
            yield result
        if "matched" in result:
            damage(result)

    monkeypatch.setattr(checker, "check", inspect)
    monkeypatch.setattr(extension_selection, "selected_extensions", break_result)
    for damage in (lambda d: d.pop("matched"), lambda d: d["matched"].update(status="unavailable"),
                   lambda d: d["correct"]["rows"][0].update(trial=False),
                   lambda d: d["single"]["rows"][0].update(source=99),
                   lambda d: d["rejoined"]["rows"].append(d["rejoined"]["rows"][0])):
        score(shop, code=1)
    assert len(calls) == 5 and len(calls[0]["exercises"]) == 6


@pytest.fixture
def meters(monkeypatch):
    from gnd import scoring

    observed = []
    budget = scoring._Budget

    class Meter(budget):
        def __init__(self):
            super().__init__()
            observed.append(self)

    monkeypatch.setattr(scoring, "_Budget", Meter)
    return observed


def test_joint_work_limits(shop, monkeypatch, meters):
    from gnd import scoring

    start = monotonic()
    assert score(shop)["scores"] == ONE
    assert len(meters) == 1
    used = meters[0]
    for key, left, maximum in (("MAX_WORK", used.visits, 2_000_000), ("MAX_ROWS", used.rows_left, 100_000),
                               ("MAX_INPUT", used.remaining, 256 * MIB)):
        assert getattr(scoring, key) == maximum and 0 < left < maximum
        with monkeypatch.context() as patch:
            patch.setattr(scoring, key, maximum - left)
            assert score(shop)["scores"] == ONE
            patch.setattr(scoring, key, maximum - left - 1)
            score(shop, code=1)
    assert monotonic() - start < 15


def test_limits_on_repeated_evaluations(shop, tmp_path, monkeypatch):
    asks = [{"id": str(i), "question": "owes-most", "parameters": {"customers": ["AC-20", str(i)]},
             "expect": [{"customer": "AC-20"}]} for i in range(257)]
    path = tmp_path / "repeat.json"
    start = monotonic()
    report = score(shop, cases=write(path, {"format": "gnd-question-cases-v1", "cases": asks[:-1]}))
    assert report["counts"]["cases_right"] == 256
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("checked despite invalid budget"))
    score(shop, cases=write(path, {"format": "gnd-question-cases-v1", "cases": asks}), code=1)
    assert monotonic() - start < 30


def test_repeated_case_row_product_is_priced_before_comparison(shop, tmp_path):
    # 1000 tool rows for a single complete subject, one projection with a filter.
    doc = case.load_json(HIRES)
    doc["facts"]["hire_of_tool"] = [{"hire": "H-1", "tool": str(i)} for i in range(1000)]
    model = case.load_yaml(MODEL)
    fact = next(f for f in model["fact_types"] if f["id"] == "hire_of_tool")
    fact.pop("constraints")
    bind = {"hire": "$h", "tool": "$t"}
    query = {**fact, "id": "tools", "derivation": "derived", "storage": "computed",
             "derivation_rule": {"body": [{"fact_type": "hire_of_tool", "bind": bind}], "head": bind}}
    rules = {"format": "gnd-question-rules-v1", "fact_types": [query], "questions": [
        {"id": "tools", "answer": "reported", "results": [{"fact_type": "tools", "parameters": {"id": "hire"},
                                                           "returns": {"tool": "tool"}}]}]}
    spec = {**SPEC, "source_unit": [place("hire_by_customer", "customer")]}
    path = write(tmp_path / "many.json", doc)
    shop.update(expected=path, extracted=path, rules=write(tmp_path / "r.json", rules),
                scoring=write(tmp_path / "s.json", spec), model=write(tmp_path / "m.json", model))
    trials = [{"id": str(i), "question": "tools", "parameters": {"id": "absent"}, "expect": []} for i in range(1000)]
    cases = tmp_path / "c.json"
    start = monotonic()
    scores = score(shop, cases=write(cases, {"format": "gnd-question-cases-v1", "cases": trials[:975]}))["scores"]
    assert scores["answers_right"] == "1" and scores["rules_that_run"] == "0"
    score(shop, cases=write(cases, {"format": "gnd-question-cases-v1", "cases": trials}), code=1)
    assert monotonic() - start < 30


@pytest.mark.parametrize("changed", ["model", "needs", "run"])
def test_reject_changes_during_attachment(tmp_path, shop, monkeypatch, changed):
    from gnd import needs

    made = shop_run(tmp_path, [need("n")])
    path = tmp_path / "needs.json"
    scores = write(tmp_path / "scores.json", score(shop, needs=path))
    check = needs.check

    def edit(*args, **kwargs):
        result = check(*args, **kwargs)
        target = {"model": made.model, "needs": path, "run": made.record}[changed]
        target.write_bytes(target.read_bytes() + b" ")
        return result

    monkeypatch.setattr(needs, "check", edit)
    ready(made, "--scores", scores, code=3)


@pytest.mark.parametrize("mode", ["internal", "customer"])
def test_case_only_evidence_never_proves_a_false_empty(shop, tmp_path, mode):
    # Unrelated to the measured subjects. Only the case reads this relation.
    model = case.load_yaml(MODEL)
    fact = {"id": "closed", "reading": "{Customer} has closed the account",
            "roles": [{"role_name": "who", "object_type": "customer"}]}
    model["fact_types"].append(fact)
    pop = case.load_json(HIRES)
    rules = case.load_yaml(RULES)
    rules["fact_types"].append({**fact, "id": "inactive", "derivation": "derived", "storage": "computed",
                                "derivation_rule": {"body": [{"fact_type": "closed", "bind": {"who": "$c"}}],
                                                    "head": {"who": "$c"}}})
    rules["questions"].append({"id": "closed", "answer": "reported",
                               "results": [{"fact_type": "inactive", "returns": {"account": "who"}}]})
    cases = case.load_yaml(CASES)
    cases["cases"].append({"id": "last", "question": "closed", "expect": []})
    shop.update(model=write(tmp_path / "m.json", model), rules=write(tmp_path / "r.json", rules),
                cases=write(tmp_path / "c.json", cases))
    score(shop, mode=mode, code=1)
    pop["population"]["covers"].append("closed")
    shop["extracted"] = write(tmp_path / "p.json", pop)
    assert score(shop, mode=mode)["scores"] == {**ONE, "rules_that_run": "6/7"}
    pop["facts"]["closed"] = [{"who": "PRIVATE"}]
    write(shop["extracted"], pop)
    fact["roles"][0]["redact"] = True
    score(shop, model=write(shop["model"], model), mode=mode, code=1)


def test_two_source_components_cannot_multiply_credit(shop, tmp_path):
    spec = {**SPEC, "source_unit": [*SPEC["source_unit"], place("hire_by_customer", "customer")]}
    shop["scoring"] = write(tmp_path / "s.json", spec)
    pop = case.load_json(HIRES)
    assert score(shop)["counts"]["source_units"] == 5
    for name, role in (("hire_by_customer", "customer"), ("hire_of_tool", "tool")):
        pop["facts"][name].append({"hire": "H-1", role: "extra"})
        score(shop, extracted=write(tmp_path / "p.json", pop), code=3)


def test_packaged_example_and_input_digests(shop):
    from gnd.artifacts import canonical_json_bytes, sha256_hex

    shop["scoring"] = SHOP / "hires.scoring.yaml"
    report = score(shop)
    assert report["scores"] == ONE
    answers = {trial["id"]: trial["expect"] for trial in case.load_yaml(CASES)["cases"]}
    assert report["inputs"] == {
        **{name: case.sha256_file(path) for name, path in shop.items()},
        "answers": sha256_hex(canonical_json_bytes(answers)),
        "context": sha256_hex(canonical_json_bytes({"includes": [], "references": []}))}


def fixed_dates(shop, tmp_path, *, pad=False):
    model = case.load_yaml(MODEL)
    pop = case.load_json(HIRES)
    name = "hire_due_on"
    fixed = write(tmp_path / "days.json", {"population": {**pop["population"], "covers": [name]},
                                           "facts": {name: pop["facts"].pop(name)}})
    if pad:
        fixed.write_bytes(fixed.read_bytes().ljust(MIB))
    pop["population"]["covers"].remove(name)
    model.update(version=5, reference_populations=[{"id": "days", "path": fixed.name, "fact_types": [name],
                                                     "sha256": case.sha256_file(fixed)}])
    path = write(tmp_path / "p.json", pop)
    shop.update(model=write(tmp_path / "model.json", model), expected=path, extracted=path)


def test_repeated_fixed_references_and_budget(shop, tmp_path, monkeypatch):
    fixed_dates(shop, tmp_path, pad=True)
    cases = {"format": "gnd-question-cases-v1", "cases": [
        {"id": str(i), "question": "owes-most", "parameters": {"customers": ["AC-20", str(i)]},
         "expect": [{"customer": "AC-20"}]} for i in range(127)]}
    start = monotonic()
    assert score(shop, cases=write(tmp_path / "c.json", cases))["counts"]["cases_right"] == 127
    cases["cases"].append({**cases["cases"][0], "id": "other", "parameters": {"customers": []}})
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("checked beyond repeated input cap"))
    score(shop, cases=write(tmp_path / "c.json", cases), code=1)
    assert monotonic() - start < 30


def test_duplicate_expectations_still_consume_the_row_budget(shop, tmp_path):
    # Each set has one element, but validation and accepted-view preparation
    # must each visit every supplied row before deduplication.
    item = case.load_yaml(CASES)["cases"][1]
    cases = {"format": "gnd-question-cases-v1",
             "cases": [{**item, "id": str(n), "expect": item["expect"] * 9900} for n in range(5)]}
    start = monotonic()
    path = tmp_path / "c.json"
    assert score(shop, cases=write(path, cases))["counts"]["cases_right"] == 5
    for trial in cases["cases"]:
        trial["expect"] = item["expect"] * 10_000
    score(shop, cases=write(path, cases), code=1)
    assert monotonic() - start < 30


def test_large_join_cannot_hide_behind_a_small_projection(shop, tmp_path):
    # Many matches collapse to one row. The intermediate bindings still cost space.
    query = {"id": "shared", "reading": "{Customer} has a pair",
             "roles": [{"role_name": "customer", "object_type": "customer"}],
             "derivation": "derived", "storage": "computed", "derivation_rule": {
                 "body": [{"fact_type": "hire_by_customer", "bind": {"customer": "$c", "hire": term}}
                          for term in ("$first", "$second")], "head": {"customer": "$c"}}}
    rules = {"format": "gnd-question-rules-v1", "fact_types": [query], "questions": [
        {"id": "pairs", "answer": "reported", "results": [{"fact_type": "shared", "returns": {"who": "customer"}}]}]}
    cases = {"format": "gnd-question-cases-v1",
             "cases": [{"id": "all", "question": "pairs", "expect": [{"who": "shared"}]}]}
    shop.update(rules=write(tmp_path / "r.json", rules), cases=write(tmp_path / "c.json", cases))
    pop = case.load_json(HIRES)
    start = monotonic()
    for n, code in ((100, 0), (320, 1)):
        pop["facts"] = {"hire_by_customer": [{"hire": str(i), "customer": "shared"} for i in range(n)],
                        "hire_due_on": [{"hire": str(i), "return_date": "2026-03-01"} for i in range(n)],
                        "hire_of_tool": [{"hire": str(i), "tool": str(i)} for i in range(n)]}
        path = write(tmp_path / "p.json", pop)
        report = score(shop, expected=path, extracted=path, code=code)
        if not code:
            assert report["scores"]["answers_right"] == "1"
    assert monotonic() - start < 15


def test_source_key_uses_the_whole_declared_tuple(shop, tmp_path):
    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    selectors = []
    for i in range(21):
        name = f"attribute_{i}"
        model["fact_types"].append({"id": name, "reading": "{Hire} uses {AssetTag} at position " + str(i),
                                    "roles": [{"object_type": "hire", "role_name": "hire"},
                                              {"object_type": "asset_tag", "role_name": "tag"}]})
        selectors.append(place(name, "tag"))
        pop["population"]["covers"].append(name)
        pop["facts"][name] = [{"hire": row["hire"], "tag": "common"} for row in pop["facts"]["hire_of_tool"]]
    pop["facts"][name][0]["tag"] = "different"
    path = write(tmp_path / "p.json", pop)
    report = score(shop, model=write(tmp_path / "m.json", model), expected=path, extracted=path,
                   scoring=write(tmp_path / "s.json", {**SPEC, "source_unit": selectors}))
    assert report["counts"]["source_units"] == 2
    assert report["scores"]["captions_on_one_measure"] == "1/2"


def test_fixed_facts_cannot_evade_the_raw_row_budget(shop, tmp_path, monkeypatch, meters):
    from gnd import scoring

    assert score(shop)["scores"] == ONE
    limit = scoring.MAX_ROWS - meters[0].rows_left
    fixed_dates(shop, tmp_path)
    monkeypatch.setattr(scoring, "MAX_ROWS", limit)
    assert score(shop)["scores"] == ONE
    monkeypatch.setattr(scoring, "MAX_ROWS", limit - 1)
    score(shop, code=1)


def test_score_rechecks_root_bytes_even_with_same_stamp(shop, tmp_path, monkeypatch):
    from gnd import acceptance, questionrules

    path = tmp_path / "model.yaml"
    original = MODEL.read_bytes() + b"\n# A\n"
    changed = MODEL.read_bytes() + b"\n# B\n"
    path.write_bytes(original)
    assert original != changed and len(original) == len(changed)
    stamp = acceptance._stamp(path)
    load = questionrules.load_model_file

    def overwrite(root):
        path.write_bytes(changed)
        return load(root)

    # Simulate a coarse filesystem clock. The overwrite and both reads are real.
    monkeypatch.setattr(acceptance, "_stamp", lambda root: stamp)
    monkeypatch.setattr(questionrules, "load_model_file", overwrite)
    score(shop, model=path, code=74)
    assert case.load_yaml(path) == case.load_yaml(MODEL)


def test_readiness_rechecks_root_bytes_after_checkpoint(shop, tmp_path, monkeypatch):
    from gnd import runrecord

    made = shop_run(tmp_path)
    scores = write(tmp_path / "scores.json", score(shop))
    checkpoint = runrecord.checkpoint

    def edit(*args, **kwargs):
        packet = checkpoint(*args, **kwargs)
        made.model.write_bytes(made.model.read_bytes() + b"\n")
        return packet

    monkeypatch.setattr(runrecord, "checkpoint", edit)
    ready(made, "--scores", scores, code=3)
    assert case.load_yaml(made.model) == case.load_yaml(MODEL)


def external_key(model, pop, kind):
    """Identify an entity by a customer and a string code."""
    model.setdefault("constraints", [])
    refs = []
    for role, player, title in (("customer", "customer", "Customer"), ("code", "asset_tag", "AssetTag")):
        name = kind + "_" + role
        model["fact_types"].append({"id": name, "reading": "{" + kind.title() + "} has {" + title + "}",
                                    "roles": [{"object_type": kind, "role_name": kind},
                                              {"object_type": player, "role_name": role}]})
        pop["population"]["covers"].append(name)
        refs.append(place(name, role))
    model["constraints"].append({"type": "uniqueness", "scope": "external", "preferred": True,
                                 "source": "explicit", "status": "confirmed", "modality": "alethic",
                                 "provenance": {"user_quote": "Unique per customer."}, "role_refs": refs})


@pytest.mark.parametrize("codes", [["A", "B"], [], ["kept"]])
def test_case_keys_only_on_accepted_population(shop, tmp_path, codes, monkeypatch):
    from test_oq4a_question_rules import _ask, _cases, _fact, _one_rule

    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    model["object_types"].append({"id": "voucher", "name": "Voucher", "kind": "entity",
                                  "reference": {"mode": "external"}})
    external_key(model, pop, "voucher")
    due = {"id": "voucher_due", "reading": "{Voucher} due on {ReturnDate}",
           "roles": [{"object_type": "voucher", "role_name": "voucher"},
                     {"object_type": "return_date", "role_name": "day"}],
           "constraints": [{"type": "mandatory", "role": "voucher", "source": "explicit",
                            "status": "confirmed", "modality": "alethic",
                            "provenance": {"user_quote": "Every voucher has a date."}}]}
    model["fact_types"].append(due)
    pop["population"]["covers"].append("voucher_due")
    facts = pop["facts"]
    facts["voucher_customer"] = [{"voucher": "one", "customer": "AC-10"}]
    facts["voucher_code"] = [{"voucher": "one", "code": "kept"}]
    facts["voucher_due"] = [{"voucher": "one", "day": "2026-03-02"}]
    key = {"voucher_customer": {"customer": "AC-10"}, "voucher_code": {"code": "kept"}}
    rules = _one_rule(_fact(model, "voucher_customer"), {"v": "voucher"})
    shop.update(model=write(tmp_path / "m.json", model), expected=write(tmp_path / "gold.json", pop),
                rules=write(tmp_path / "r.json", rules), cases=_cases(tmp_path, _ask([{"v": key}])))
    # A well-typed but unresolved answer key invalidates the case.
    other = {**key, "voucher_code": {"code": "other"}}
    score(shop, extracted=shop["expected"], cases=_cases(tmp_path, _ask([{"v": other}]), name="missing.json"), code=3)
    facts["voucher_customer"].append({"voucher": "two", "customer": "AC-10"})
    facts["voucher_code"].extend({"voucher": "two", "code": code} for code in codes)
    path = write(tmp_path / "raw.json", pop)
    # The standalone command uses the supplied population as it stands.
    raw = case.gnd("rules", "check", shop["model"], shop["rules"], "--population", path, "--cases", shop["cases"])
    assert raw.returncode == 3 and b"external" in raw.stderr
    assert score(shop, extracted=path)["scores"] == ONE
    facts["voucher_due"].append({"voucher": "two", "day": "2026-03-03"})
    score(shop, extracted=write(path, pop), code=3)
    facts["voucher_due"].pop()
    # A key needed for raw extraction must be complete even on an excluded hire.
    model["fact_types"].append({"id": "applied", "reading": "{Hire} used {Voucher}",
                                "roles": [{"role_name": k, "object_type": k} for k in ("hire", "voucher")]})
    write(shop["model"], model)
    pop["population"]["covers"].append("applied")
    gold = case.load_json(shop["expected"])
    gold["population"]["covers"].append("applied")
    write(shop["expected"], gold)
    facts["applied"] = [{"hire": "H-5", "voucher": "two"}]
    score(shop, extracted=write(path, pop), code=3)
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("evaluated invalid component"))
    bad = {**key, "voucher_code": {"code": True}}
    score(shop, extracted=shop["expected"], cases=_cases(tmp_path, _ask([{"v": bad}])), code=3)


@pytest.mark.parametrize("last", [
    {"question": "owes-most", "parameters": {"customers": [True]}, "expect": []},
    {"question": "total-owed", "parameters": {"customer": "AC-10"}, "expect": [{"total": True}]},
    {"question": "unknown", "expect": []},
])
def test_check_last_case_before_batch_limit(shop, tmp_path, monkeypatch, last):
    from test_oq4a_question_rules import _cases

    asks = [{"id": str(i), "question": "owes-most", "parameters": {"customers": [str(i)]},
             "expect": []} for i in range(257)]
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("checked invalid cases"))
    trials = [*asks, {"id": "invalid", **last}]
    for index, order in ((257, trials), (0, reversed(trials))):
        path = _cases(tmp_path, *order)
        score(shop, cases=path, code=3)
        result = case.gnd("rules", "check", MODEL, RULES, "--population", HIRES, "--cases", path)
        assert result.returncode == 3 and f"$.cases[{index}]".encode() in result.stderr


@pytest.mark.parametrize("side", ["expected", "extracted"])
@pytest.mark.parametrize("problem", ["uncovered", "protected"])
def test_zero_denominators_precede_withholding(shop, tmp_path, side, problem):
    from test_oq4a_question_rules import _fact

    pop = case.load_json(HIRES)
    empty = write(tmp_path / "empty.json", {**pop, "facts": {}})
    if problem == "uncovered":
        pop["population"]["covers"].remove("hire_has_charge")
        del pop["facts"]["hire_has_charge"]
        shop["extracted" if side == "expected" else "expected"] = write(tmp_path / "other.json", pop)
    else:
        model = case.load_yaml(MODEL)
        _fact(model, "hire_has_charge")["redact"] = True
        shop["model"] = write(tmp_path / "m.json", model)
    score(shop, code=1)
    # A visible empty selector proves zero expected units. On the raw side,
    # a protected relation can still supply otherwise invisible instances.
    withheld = side == "extracted" and problem == "protected"
    score(shop, code=1 if withheld else 3, **{side: empty})


def test_source_denominator_requires_one_common_subject(shop, tmp_path):
    pop = case.load_json(HIRES)
    pop["population"]["covers"].remove("hire_has_charge")
    del pop["facts"]["hire_has_charge"]
    spec = {**SPEC, "source_unit": [*SPEC["source_unit"], place("hire_by_customer", "customer")]}
    shop.update(expected=write(tmp_path / "p.json", pop), scoring=write(shop["scoring"], spec))
    score(shop, code=1)
    pop["facts"]["hire_by_customer"] = [{"hire": "other", "customer": "AC-10"}]
    score(shop, expected=write(shop["expected"], pop), code=3)
    del pop["facts"]["hire_by_customer"]
    pop["population"]["covers"].remove("hire_by_customer")
    score(shop, expected=write(shop["expected"], pop), code=1)


@pytest.mark.parametrize("intermediate", [False, True])
def test_inherited_external_identity(shop, tmp_path, intermediate):
    from test_oq4a_question_rules import _ask, _cases, _check, _one_rule

    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    next(obj for obj in model["object_types"] if obj["id"] == "tool")["reference"] = {"mode": "external"}
    external_key(model, pop, "tool")
    if intermediate:
        model["object_types"].append({"id": "equipment", "name": "Equipment", "kind": "entity",
                                      "subtype_of": ["tool"], "inherits_reference": True})
    subtype = {"id": "special_tool", "name": "SpecialTool", "kind": "entity",
               "subtype_of": ["equipment" if intermediate else "tool"], "inherits_reference": True}
    model["object_types"].append(subtype)
    special = {"id": "hire_special_tool", "reading": "{Hire} uses {SpecialTool}",
               "roles": [{"object_type": k, "role_name": k} for k in ("hire", "special_tool")]}
    model["fact_types"].append(special)
    pop["population"]["covers"].append(special["id"])
    facts = pop["facts"]
    facts[special["id"]] = [{"hire": "H-1", "special_tool": "T-drill"}]
    facts["tool_customer"] = [{"tool": r["tool"], "customer": "AC-10"} for r in facts["hire_of_tool"]]
    facts["tool_code"] = [{"tool": r["tool"], "code": str(i)} for i, r in enumerate(facts["hire_of_tool"])]
    key = {"tool_customer": {"customer": "AC-10"}, "tool_code": {"code": "0"}}
    rules = _one_rule(special, {"tool": "special_tool"})
    shop.update(model=write(tmp_path / "m.json", model), expected=write(tmp_path / "gold.json", pop),
                rules=write(tmp_path / "r.json", rules), cases=_cases(tmp_path, _ask([{"tool": key}])))
    for name in ("hire_of_tool", "tool_customer", "tool_code"):
        facts[name][0]["tool"] = "local"
    facts[special["id"]][0]["special_tool"] = "local"
    shop["extracted"] = write(tmp_path / "p.json", pop)
    assert score(shop)["scores"] == ONE
    assert _check(shop["model"], shop["rules"], shop["extracted"], shop["cases"])[0] == 0
    pop["population"]["covers"].remove("tool_code")
    codes = facts.pop("tool_code")
    score(shop, extracted=write(shop["extracted"], pop), code=1)
    pop["population"]["covers"].append("tool_code")
    facts["tool_code"] = codes
    facts[special["id"]][0]["special_tool"] = "T-sander"
    changed = score(shop, extracted=write(shop["extracted"], pop))
    assert changed["scores"]["recall"] == "4/5" and changed["scores"]["answers_right"] == "0"
    subtype["inherits_reference"] = False
    score(shop, model=write(shop["model"], model), code=3)


@pytest.mark.parametrize("member", ["H-6", "H-1"])
def test_known_subtype_membership_is_part_of_description(shop, tmp_path, member):
    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    for name, title, parent in (("lease", "Lease", "hire"), ("casual_hire", "CasualHire", "hire"),
                                ("long_lease", "LongLease", "lease")):
        model["object_types"].append({"id": name, "name": title, "kind": "entity",
                                      "subtype_of": [parent], "inherits_reference": True})
    pop["instances"] = {"lease": [member]}
    shop.update(model=write(tmp_path / "m.json", model), expected=write(tmp_path / "gold.json", pop))
    path = tmp_path / "p.json"
    pop["instances"] = {"casual_hire": [member]}
    report = score(shop, extracted=write(path, pop))
    assert report["scores"]["recall"] == report["scores"]["precision"] == ("5/6" if member == "H-6" else "4/5")
    pop["instances"] = {"long_lease": [member]}
    write(shop["expected"], pop)
    pop["instances"].update(hire=[member], lease=[member])
    assert score(shop, extracted=write(path, pop))["scores"] == ONE
    pop["format_version"] = 2
    pop["instances"]["long_lease"] = [{"$opaque": "PRIVATE"}]
    score(shop, extracted=write(path, pop), code=3)  # Rosters only admit concrete values.
    del pop["instances"]["long_lease"]
    model["fact_types"].append({"id": "extended", "reading": "{LongLease} was extended",
                                "roles": [{"object_type": "long_lease", "role_name": "lease"}]})
    write(shop["model"], model)
    pop["population"]["covers"].append("extended")
    write(shop["expected"], pop)
    pop["facts"]["extended"] = [{"lease": {"$opaque": "PRIVATE"}}]
    for mode in ("customer", "internal"):
        score(shop, extracted=write(path, pop), mode=mode, code=1)


@pytest.mark.parametrize("mode", ["customer", "internal"])
@pytest.mark.parametrize("side", ["expected", "extracted"])
def test_protected_rows_cannot_establish_a_denominator(shop, tmp_path, mode, side):
    from test_oq4a_question_rules import _fact

    model, pop = case.load_yaml(MODEL), case.load_json(HIRES)
    _fact(model, "hire_of_tool")["redact"] = True
    shop["model"] = write(tmp_path / "model.json", model)
    if side == "extracted":
        pop["facts"] = {}
    refusals = []
    for rows in ([], [{"hire": "H-1", "tool": "PRIVATE"}]):
        pop["facts"]["hire_of_tool"] = rows
        shop[side] = write(tmp_path / "candidate.json", pop)
        result = case.gnd("--disclosure", mode, *arguments(**shop))
        assert result.returncode == 1 and not result.stdout and b"PRIVATE" not in result.stderr
        refusals.append(result.stderr)
    assert refusals[0] == refusals[1]


def test_composed_yaml_root_with_a_provenance_date(shop, tmp_path):
    from datetime import date

    from gnd.discover.output import candidate_text

    model = case.load_yaml(MODEL)
    owned = model["fact_types"].pop(0)
    owned["constraints"][0]["provenance"]["recorded"] = date(2026, 3, 2)
    included = write(tmp_path / "included.json", model)
    root = tmp_path / "root.orm.yaml"
    root.write_text(candidate_text({
        "version": 5, "model_id": model["model_id"], "source": model["source"],
        "object_types": [], "fact_types": [owned],
        "includes": [{"id": "shop", "path": included.name, "sha256": case.sha256_file(included)}],
    }), encoding="utf-8")
    assert case.gnd("validate", root).returncode == 0
    assert case.gnd("rules", "check", root, RULES, "--population", HIRES, "--cases", CASES).returncode == 0
    assert score(shop, model=root)["scores"] == ONE
