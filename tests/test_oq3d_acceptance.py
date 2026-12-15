"""Accepted populations and the independent answer key (questions feedback P5)."""
from __future__ import annotations

import json
from time import monotonic

import pytest
from support import oq_regression as case
from support import oq_rules

from gnd import api, checker, disclosure
from gnd.model import load_model
from gnd.population import MAX_POPULATION_BYTES, load_population

GND = case.REPO_ROOT / "src/gnd"
SKILLS = GND / "skills"
SHOP = SKILLS / "gnd-question-rules/examples"
MODEL = SHOP / "model.orm.yaml"
HIRES = SHOP / "hires.pop.json"
GOLD = case.POPULATIONS / "repaired.pop.json"
DUE = "hire_due_on"
CHARGE = "hire_has_charge"
CUSTOMER = "hire_by_customer"


def write(path, content):
    path.write_text(json.dumps(content), encoding="utf-8")
    return path


def cli(model, population, view=None, *, exit_code=0):
    output = () if view is None else ("--view", view)
    result = case.gnd("accept", model, population, *output)
    assert result.returncode == exit_code, result.stderr
    assert not result.stderr
    return json.loads(result.stdout)


def fact(doc, name):
    return next(f for f in doc["fact_types"] if f["id"] == name)


def required(doc, name, role):
    rule = {**fact(doc, DUE)["constraints"][1], "role": role}
    fact(doc, name).setdefault("constraints", []).append(rule)


def disjunction(doc):
    rule = fact(doc, DUE)["constraints"].pop()
    del rule["role"]
    doc["constraints"] = [{**rule, "type": "mandatory-disjunctive", "role_refs": [
        {"fact_type": name, "role": "hire"} for name in (DUE, CHARGE)]}]


@pytest.mark.parametrize("augmented", [False, True], ids=["gold", "ledger"])
def test_independent_replays(tmp_path, augmented):
    from gnd import questionrules

    ledger = case.load_yaml(case.EXPECTED / "ledger.yaml")
    planted = next(row for row in ledger["inputs"] if row["id"] == "incomplete-observations")
    gold = case.load_json(GOLD)
    population = GOLD
    if augmented:
        parts = {"firm": "observation_of_firm", "period": "observation_for_period",
                 "measure": "observation_has_measure", "scope": "observation_has_scope",
                 "amount": "observation_has_amount", "scale": "observation_in_scale"}
        augmented_doc = case.load_json(GOLD)
        for observation in planted["content"]:
            for part, name in parts.items():
                if part in observation:
                    augmented_doc["facts"][name].append({"observation": observation["id"], part: observation[part]})
        population = write(tmp_path / "extra.json", augmented_doc)
    before = population.read_bytes()
    view = tmp_path / "accepted.json"
    report = cli(case.REPAIRED, population, view)
    assert report["format"] == "gnd-acceptance-v1" and report["unknown"] == 0
    assert population.read_bytes() == before and report["population_sha256"] == case.sha256_file(population)
    kind = report["kinds"]["observation"]
    assert kind["instances"] == (41 if augmented else 38)
    assert kind["usable"] == planted["expected"]["usable"] == 38
    expected = planted["expected"]["unusable"] if augmented else []
    assert report["unusable"] == len(expected)
    assert [(i["instance"], [(r["fact_type"], r["type"]) for r in i["reasons"]]) for i in kind["unusable"]] == [
        (i["id"], [(i["rule"]["host"], i["rule"]["type"])]) for i in expected]
    assert report["view"]["rows_left_out"] == (15 if augmented else 0)
    assert report["view"]["sha256"] == case.sha256_file(view)
    held = load_population(view)
    claims = set(report["view"]["claims_left_out"])
    assert claims and claims.isdisjoint(held.covers)
    assert held.facts == {k: v for k, v in gold["facts"].items() if k not in claims}
    assert set(held.covers) == set(gold["population"]["covers"]) - claims
    cases = oq_rules.question_cases()
    asked = [c for c in cases["cases"] if c["question"] in {"Q01", "Q02"}]
    bound = questionrules.Bound(case.REPAIRED, questionrules.load_rules(oq_rules.RULES))
    assert [r["outcome"] for r in bound.answer(held, asked)] == ["pass", "pass"]
    result = case.gnd("rules", "check", case.REPAIRED, oq_rules.RULES, "--population", view,
                      "--cases", write(tmp_path / "cases.json", cases))
    assert result.returncode == 0, result.stderr
    answers = json.loads(result.stdout)
    assert answers["counts"] == {"pass": 18} and answers["questions"] == 14
    assert answers["without_a_case"] == answers["inexpressible"] == []
    assert {i["question"] for i in answers["cases"]} == {f"Q{n:02}" for n in range(1, 15)}
    rows = [set(row) for i in answers["cases"] if i["question"] == "Q08" for row in i["rows"]]
    assert rows.count({"share_percent", "completed"}) == 2
    assert rows.count({"amount", "completed"}) == 1 and len(rows) == 3


@pytest.mark.parametrize("either", [False, True])
@pytest.mark.parametrize("covered", [True, False])
def test_empty_relation_and_roster(tmp_path, covered, either):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    if either:
        disjunction(model)
    doc["facts"] = {}
    doc["instances"] = {"hire": ["only"]}
    if not covered:
        doc["population"]["covers"].remove(DUE)
    view = tmp_path / "view.json"
    source, pop = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc)
    report = cli(source, pop, view, exit_code=0 if covered else 1)
    kind = report["kinds"]["hire"]
    assert kind["instances"] == 1 and kind["usable"] == 0
    if covered:
        assert kind["unusable"][0]["instance"] == "only"
        assert report["unusable"] == 1 and report["unknown"] == 0
        retained = load_population(view, model=load_model(source))
        assert not retained.instances.get("hire")
        assert set(retained.covers) == set(doc["population"]["covers"])
    else:
        assert report["unknown"] == 1 and report["unusable"] == 0
        assert not view.exists() and cli(source, pop) == report


@pytest.mark.parametrize("modality", ["alethic", "deontic"])
@pytest.mark.parametrize("either", [True, False])
def test_modalities_and_disjunction(tmp_path, either, modality):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    fact(model, DUE)["constraints"][1]["modality"] = modality
    if either:
        disjunction(model)
    source = write(tmp_path / "m.json", model)
    assert cli(source, HIRES)["unusable"] == (0 if either else 1)
    doc["facts"][CHARGE].pop()
    report = cli(source, write(tmp_path / "p.json", doc))
    item, = report["kinds"]["hire"]["unusable"]
    assert item["instance"] == "H-5"
    reason, = item["reasons"]
    assert reason["modality"] == modality and reason["rule"]
    assert reason["type"] == ("mandatory-disjunctive" if either else "mandatory")
    if not either:
        assert reason["fact_type"] == DUE


def test_proposed_value_and_unrelated_breaches_do_not_exclude(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    required(model, CHARGE, "charge")
    fact(model, DUE)["constraints"][1].update(
        status="proposed", source="common-sense", rationale="Usually returned.",
        provenance={"library_entry": "due", "matched_pattern": "a hire and its due date"})
    doc["facts"][CHARGE].append({"hire": "H-5", "charge": "800"})
    source, pop = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc)
    assert case.gnd("check", source, pop).returncode == 1
    view = tmp_path / "retained.json"
    report = cli(source, pop, view)
    assert report["kinds"] == {} and case.load_json(view)["facts"] == doc["facts"]


def test_cascade_does_not_lose_last_evidence_of_subject(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    required(model, CUSTOMER, "customer")
    doc["facts"][CUSTOMER][-1]["customer"] = "alone"
    doc["instances"] = {"hire": ["H-5", "H-4"], "customer": ["H-5"]}
    doc["facts"][CUSTOMER][0]["customer"] = "H-5"
    source, pop = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc)
    view, again = tmp_path / "view.json", tmp_path / "again.json"
    report = cli(source, pop, view)
    assert report["unusable"] == 2
    assert report["kinds"]["customer"]["unusable"][0]["instance"] == "alone"
    retained = load_population(view, model=load_model(source))
    assert retained.instances["hire"] == ["H-4"] and retained.instances["customer"] == ["H-5"]
    assert retained.facts[CUSTOMER][0]["customer"] == "H-5"
    assert cli(source, view, again)["unusable"] == 0 and again.read_bytes() == view.read_bytes()


@pytest.mark.parametrize("evidence", ["uncovered", "protected", "opaque"])
def test_unknown_tools_do_not_stop_customer_exclusions(tmp_path, evidence):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    required(model, CUSTOMER, "hire")
    for name, kind in (("customer_verified", "customer"), ("tool_checked", "tool")):
        model["fact_types"].append({"id": name, "reading": "{" + kind.title() + "} is checked",
                                    "roles": [{"object_type": kind, "role_name": kind}]})
        required(model, name, kind)
    doc["population"]["covers"].append("customer_verified")
    doc["facts"]["customer_verified"] = [{"customer": c} for c in ("AC-10", "AC-20")]
    if evidence != "uncovered":
        doc["population"]["covers"].append("tool_checked")
        if evidence == "protected":
            fact(model, "tool_checked")["roles"][0]["redact"] = True
        else:
            doc["format_version"] = 2
            doc["facts"]["hire_of_tool"][-1]["tool"] = {"$opaque": "unreadable-tool"}
    source, pop = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc)
    view = tmp_path / "view.json"
    report = cli(source, pop, view, exit_code=1)
    assert not view.exists() and report["view"] == {"status": "unknown"}
    assert report["kinds"]["tool"] == {"instances": 5, "unknown": 5, "usable": 0, "unusable": []}
    assert "unreadable-tool" not in json.dumps(report)
    assert report["kinds"]["customer"]["unusable"][0]["instance"] == "AC-30"
    hires = report["kinds"]["hire"]
    assert (hires["usable"], report["unusable"]) == (3, 3)
    assert [(r["instance"], r["reasons"][0]["fact_type"]) for r in hires["unusable"]] == [
        ("H-4", CUSTOMER), ("H-5", DUE)]


def test_unrelated_approvals(tmp_path):
    home = GND / "examples/approvals"
    doc = case.load_yaml(home / "state.pop.yaml")
    doc["instances"] = {"expense": [44]}
    view = tmp_path / "view.json"
    report = cli(home / "model.orm.yaml", write(tmp_path / "p.json", doc), view)
    assert report["kinds"]["expense"]["usable"] == 4
    assert report["kinds"]["expense"]["unusable"][0]["instance"] == 44
    assert case.load_json(view)["facts"] == doc["facts"]


@pytest.mark.parametrize("mode", ["internal", "customer"])
def test_protected_evidence_is_never_published(tmp_path, mode):
    model = case.load_yaml(MODEL)
    fact(model, DUE)["redact"] = True
    view = tmp_path / "view.json"
    with disclosure.invocation(mode):
        source = write(tmp_path / "m.json", model)
        report = cli(source, HIRES, view, exit_code=1)
        assert report == cli(source, HIRES)
        assert report["unknown"] == 5 and report["kinds"]["hire"]["usable"] == 0
        assert all(value not in json.dumps(report) for value in ("H-5", DUE, "deontic"))
        assert not view.exists()


def test_unavailable_or_missing_verdict(tmp_path, monkeypatch):
    original = checker.check
    view = tmp_path / "view.json"

    def without_verdict(model, population, **kwargs):
        report = original(model, population, **kwargs)
        return report.model_copy(update={"verdicts": []})

    monkeypatch.setattr(checker, "check", without_verdict)
    report = cli(MODEL, HIRES, view, exit_code=1)
    assert report["unknown"] == 5 and not view.exists()


def test_invalid_before_evaluation(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(checker, "check", lambda *a, **kw: calls.append(a))
    view, pop = tmp_path / "out.json", tmp_path / "in.json"
    for data in (b"[]", b"NaN", b"1e999", b"[" * 2000, b"9" * 5000, b"\xff",
                 b'{"secret":0,"secret":1}', b" " * (MAX_POPULATION_BYTES + 1)):
        pop.write_bytes(data)
        result = case.gnd("accept", MODEL, pop, "--view", view)
        assert result.returncode == 3 and not result.stdout and b"secret" not in result.stderr
    assert not calls and not view.exists()
    assert case.gnd("accept", MODEL, tmp_path / "missing").returncode == 66
    assert case.gnd("accept", tmp_path / "missing", HIRES).returncode == 66


def test_no_overwrite_or_partial_publication(tmp_path, monkeypatch):
    from gnd import safefs

    source = write(tmp_path / "m.json", case.load_yaml(MODEL))
    pop = write(tmp_path / "p.json", case.load_json(HIRES))
    link, hard = tmp_path / "link", tmp_path / "hard"
    link.symlink_to(source)
    hard.hardlink_to(pop)
    for path in (source, pop, link, hard):
        before = path.read_bytes()
        result = case.gnd("accept", source, pop, "--view", path)
        assert result.returncode in (3, 74) and not result.stdout and path.read_bytes() == before
    view = tmp_path / "view.json"
    publish = safefs.publish_new_files

    def race(outputs):
        view.write_bytes(b"racer")
        publish(outputs)

    monkeypatch.setattr(safefs, "publish_new_files", race)
    result = case.gnd("accept", source, pop, "--view", view)
    assert result.returncode == 74 and not result.stdout and view.read_bytes() == b"racer"
    monkeypatch.setattr(safefs, "publish_new_files", publish)
    result = case.gnd("accept", source, pop, "--view", tmp_path / "missing/view")
    assert result.returncode == 74 and not result.stdout


def test_packaged_policy_conflicting_incomplete_and_conclusive():
    from gnd.acceptance import POLICY
    from gnd.population import load_population_bytes

    policy = POLICY
    assert policy.read_bytes() == (GND / "policies/acceptance.orm.yaml").read_bytes()
    facts = {"requires_check": [{"subject": s, "obligation": s} for s in range(7)],
             "covered": [{"obligation": s} for s in range(6)],
             "passed": [{"obligation": s} for s in (0, 2, 4, 6)],
             "breached": [{"obligation": s} for s in (1, 2, 5)],
             "offender": [{"subject": s, "obligation": s} for s in (1, 2, 4)]}
    model = load_model(policy)
    data = {"population": {"model": policy.name, "source": "fixture", "covers": list(facts)}, "facts": facts}
    pop = load_population_bytes(json.dumps(data).encode(), source="test.json", model=model)
    result = api.check_with_extensions(model, pop, fact_types=["usable", "excluded", "unknown"])
    assert {item["fact_type"]: {r["subject"] for r in item["rows"]} for item in result["extensions"]} == {
        "usable": {0}, "excluded": {1}, "unknown": {2, 3, 4, 5, 6}}


def test_assisted_catalogue_and_format():
    for name in ("gnd-populate", "gnd-extract"):
        text = (SKILLS / name / "SKILL.md").read_text()
        assert "../gnd-orm-core/references/catalogue-format.md" in text and "--value-lists" in text
        assert all(word in text for word in ("definition", "alias", "exclusion"))
    skill = SKILLS / "gnd-question-rules"
    assert "references/acceptance-format.md" in (skill / "SKILL.md").read_text()
    assert (skill / "references/acceptance-format.md").is_file()


def test_recalculate_negation_and_sum_and_drop_claims(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    owes = fact(case.load_yaml(SHOP / "questions.rules.yaml"), "customer_owes")
    free = {"id": "customer_free", "reading": "{Customer} is free of the specified hire",
            "roles": [{"object_type": "customer", "role_name": "customer"}],
            "derivation": "derived", "storage": "computed", "derivation_rule": {
                "body": [{"fact_type": CUSTOMER, "bind": {"hire": "$h", "customer": "$c"}}],
                "negate": [{"fact_type": CUSTOMER, "bind": {"hire": "H-5", "customer": "$c"}}],
                "head": {"customer": "$c"}}}
    model["fact_types"].extend([owes, free])
    source = write(tmp_path / "m.json", model)
    names = ["customer_owes", "customer_free"]
    doc["population"]["covers"].extend(names)
    doc["facts"]["customer_owes"] = [{"customer": "AC-30", "total": "27.00"}]
    pop, view = write(tmp_path / "p.json", doc), tmp_path / "view.json"

    def observe(path):
        extensions = api.check_with_extensions(source, path, fact_types=names)["extensions"]
        return [[row for row in item["rows"] if row["customer"] == "AC-30"] for item in extensions]

    assert observe(pop) == [[{"customer": "AC-30", "total": "27"}], []]
    report = cli(source, pop, view)
    retained = load_population(view, model=load_model(source))
    assert set(report["view"]["claims_left_out"]) == set(names)
    assert set(names).isdisjoint(retained.covers) and set(names).isdisjoint(retained.facts)
    assert observe(view) == [[{"customer": "AC-30", "total": "18"}], [{"customer": "AC-30"}]]
    assert report["view"]["rows"] == 16 and report["view"]["rows_left_out"] == 3
    assert case.load_json(view)["facts"][CHARGE][0]["charge"] == "12.50"
    assert case.gnd("check", MODEL, HIRES).returncode == 0


def test_subtypes_rosters_and_all_role_positions(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    model["object_types"].append({"id": "lease", "kind": "entity", "name": "Lease",
                                  "subtype_of": ["hire"], "inherits_reference": True})
    model["fact_types"].append({"id": "lease_pair", "reading": "{Lease} follows {Lease}",
                                "roles": [{"role_name": role, "object_type": "lease"}
                                          for role in ("later", "first")]})
    doc["population"]["covers"].append("lease_pair")
    doc["instances"] = {"lease": ["H-1", "H-6"]}
    doc["facts"]["lease_pair"] = [{"later": "H-7", "first": "H-1"}, {"later": "H-2", "first": "H-8"},
                                  {"later": "H-1", "first": "H-2"}]
    view = tmp_path / "view.json"
    report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view)
    assert [r["instance"] for r in report["kinds"]["hire"]["unusable"]] == ["H-5", "H-6", "H-7", "H-8"]
    kept = load_population(view)
    assert kept.instances["lease"] == ["H-1"] and kept.facts["lease_pair"] == [doc["facts"]["lease_pair"][-1]]


@pytest.mark.parametrize("fixed", [DUE, CHARGE])
def test_fixed_references_and_includes(tmp_path, fixed):
    part = write(tmp_path / "included.json", case.load_yaml(MODEL))
    doc = case.load_json(HIRES)
    ref = write(tmp_path / "fixed.json", {"population": {**doc["population"], "covers": [fixed]},
                                           "facts": {fixed: doc["facts"].pop(fixed)}})
    doc["population"]["covers"].remove(fixed)
    source = write(tmp_path / "root.json", {
        "version": 5, "model_id": doc["population"]["model_id"],
        "source": {"kind": "text-conversation", "mode": "one-shot"}, "object_types": [], "fact_types": [],
        "includes": [{"id": "shop", "path": part.name, "sha256": case.sha256_file(part)}],
        "reference_populations": [{"id": "fixed", "path": ref.name, "fact_types": [fixed],
                                   "sha256": case.sha256_file(ref)}]})
    pop, view = write(tmp_path / "p.json", doc), tmp_path / "view.json"
    before = {p: p.read_bytes() for p in (part, ref, source, pop)}
    report = cli(source, pop, view, exit_code=1 if fixed == CHARGE else 0)
    assert report["unusable"] == 1
    assert before == {p: p.read_bytes() for p in before}
    if fixed == DUE:
        assert fixed not in load_population(view).facts and cli(source, view)["unusable"] == 0
    else:
        assert not view.exists()


def test_real_opaque_subject(tmp_path):
    doc = case.load_json(HIRES)
    doc["format_version"] = 2
    doc["facts"][DUE][0]["hire"] = {"$opaque": "secret-marker"}
    view = tmp_path / "view.json"
    report = cli(MODEL, write(tmp_path / "p.json", doc), view, exit_code=1)
    assert report["unknown"] and not view.exists() and "secret-marker" not in json.dumps(report)


def test_obligation_product_refused_before_checker(tmp_path, monkeypatch):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    for i in range(100):
        required(model, CHARGE, "hire")
    doc["instances"] = {"hire": [f"new-{i}" for i in range(1000)]}
    view = tmp_path / "view.json"
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("unbounded check"))
    start = monotonic()
    result = case.gnd("accept", write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), "--view", view)
    assert result.returncode == 1 and not result.stdout and not view.exists()
    assert monotonic() - start < 5


def test_in_memory_reuse():
    from gnd import acceptance

    model = load_model(MODEL)
    population = load_population(HIRES, model=model)
    report, retained = acceptance.accepted(model, population)
    assert retained.matches_validation_marker(model) and population.matches_validation_marker(model)
    assert report["unusable"] == 1 and len(retained.facts[CHARGE]) == 4
    assert len(population.facts[CHARGE]) == 5
    assert acceptance.run(MODEL, HIRES) == (0, cli(MODEL, HIRES), None)


@pytest.mark.parametrize("fixed", [False, True])
def test_long_cascade_and_pass_limit(tmp_path, fixed):
    """Only the first hire has no predecessor. Removing it exposes the next one."""
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    follow = "hire_follows"
    model["fact_types"] = [{"id": follow, "reading": "{Hire} follows {Hire}", "roles": [
        {"role_name": name, "object_type": "hire"} for name in ("later", "earlier")],
        "constraints": [{**fact(model, DUE)["constraints"][1], "role": "later"}]}]
    doc["population"]["covers"] = [follow]
    near, over = 63, 64
    if fixed:
        # Two MiB of unchanged fixed input count again with every new candidate.
        ref = write(tmp_path / "fixed.json", {"population": {**doc["population"], "covers": [CHARGE]},
                                               "facts": {CHARGE: []}})
        ref.write_bytes(ref.read_bytes().ljust(2 * 1024 * 1024))
        model["fact_types"].append(fact(case.load_yaml(MODEL), CHARGE))
        model["reference_populations"] = [{"id": "rates", "path": ref.name, "fact_types": [CHARGE],
                                           "sha256": case.sha256_file(ref)}]
        near, over = 58, 63
    source = write(tmp_path / "m.json", model)
    view = tmp_path / "view.json"
    start = monotonic()
    for n in (near, over):
        doc["facts"] = {follow: [{"later": str(i), "earlier": str(i-1)} for i in range(1, n)]}
        pop = write(tmp_path / "p.json", doc)
        if n == near:
            report = cli(source, pop, view)
            assert report["unusable"] == n and load_population(view).facts == {follow: []}
        else:
            result = case.gnd("accept", source, pop, "--view", tmp_path / "over.json")
            assert result.returncode == 1 and not result.stdout
            assert (b"input limit" if fixed else b"check limit") in result.stderr
            assert not (tmp_path / "over.json").exists()
    assert monotonic() - start < 20


def test_visits_near_limit_and_exhaustion(tmp_path):
    start = monotonic()
    doc = case.load_json(HIRES)
    for n in (7000, 8000):
        doc["facts"] = {DUE: [{"hire": str(i), "return_date": "2026-04-05"} for i in range(n)]}
        pop = write(tmp_path / "p.json", doc)
        if n == 7000:
            assert cli(MODEL, pop)["kinds"]["hire"]["usable"] == n
        else:
            result = case.gnd("accept", MODEL, pop, "--view", tmp_path / "out.json")
            assert result.returncode == 1 and not result.stdout and not (tmp_path / "out.json").exists()
    assert monotonic() - start < 12


def test_budget_counts_joins_before_product_materialization(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    model["fact_types"].append({
        "id": "paired", "reading": "{Hire} is paired with {Hire}",
        "roles": [{"object_type": "hire", "role_name": role} for role in ("one", "two")],
        "derivation": "derived", "storage": "computed",
        "derivation_rule": {"body": [{"fact_type": CUSTOMER, "bind": {"hire": f"${role}", "customer": "$c"}}
                                     for role in ("one", "two")], "head": {"one": "$one", "two": "$two"}}})
    doc["facts"] = {CUSTOMER: [{"hire": str(i), "customer": "shared"} for i in range(500)]}
    doc["facts"][DUE] = [{"hire": str(i), "return_date": "2026-04-05"} for i in range(500)]
    view = tmp_path / "view.json"
    result = case.gnd("accept", write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), "--view", view)
    assert result.returncode == 1 and b"work limit" in result.stderr and not result.stdout and not view.exists()


def test_policy_is_authoritative_and_inputs_are_opaque(tmp_path, monkeypatch):
    from gnd import acceptance

    policy = case.load_yaml(acceptance.POLICY)
    # A deliberately stricter policy refuses witnessed breaches as inconclusive.
    fact(policy, "witnessed")["derivation_rule"]["negate"] = [
        {"fact_type": "breached", "bind": {"obligation": "$o"}}]
    monkeypatch.setattr(acceptance, "POLICY", write(tmp_path / "changed.json", policy))
    original = checker.check
    calls = []

    def inspect(model, pop, **options):
        if model.model_id == policy["model_id"]:
            assert all(type(value) is int for rows in pop.facts.values() for row in rows for value in row.values())
            calls.append(pop.facts)
        return original(model, pop, **options)

    monkeypatch.setattr(checker, "check", inspect)
    report = cli(MODEL, HIRES)
    assert len(calls) == 1 and calls[0]["offender"] and calls[0]["breached"]
    assert report["unknown"] == 5 and report["unusable"] == 0


@pytest.mark.parametrize("defect", ["missing", "overlap", "nonmember", "unavailable", "omitted"])
def test_incomplete_policy_never_yields_a_view(tmp_path, monkeypatch, defect):
    from contextlib import contextmanager

    from gnd import acceptance

    original = acceptance.selected_extensions

    @contextmanager
    def incomplete(*args):
        with original(*args) as results:
            yield results
            if defect == "missing":
                results["usable"]["rows"].pop()
            elif defect == "overlap":
                results["unknown"]["rows"].append(results["usable"]["rows"][0])
            elif defect == "nonmember":
                results["usable"]["rows"][0]["subject"] = -1
            elif defect == "omitted":
                del results["unknown"]
            else:
                results["unknown"]["status"] = "unavailable"

    monkeypatch.setattr(acceptance, "selected_extensions", incomplete)
    view = tmp_path / "view.json"
    result = case.gnd("accept", MODEL, HIRES, "--view", view)
    assert result.returncode == 1 and not result.stdout and not view.exists()


@pytest.mark.parametrize("limit", ["MAX_INPUT", "MAX_EVIDENCE"])
def test_budget_bounds_publication(tmp_path, monkeypatch, limit):
    from gnd import acceptance

    view = tmp_path / "view.json"
    monkeypatch.setattr(acceptance, limit, 100)
    result = case.gnd("accept", MODEL, HIRES, "--view", view)
    assert result.returncode == 1 and not result.stdout and not view.exists()


def test_only_owner_can_assert_reference_coverage(tmp_path):
    doc = case.load_json(HIRES)
    ref = write(tmp_path / "ref.json", {"population": {**doc["population"], "covers": []},
                                        "facts": {DUE: doc["facts"].pop(DUE)}})
    model = case.load_yaml(MODEL)
    model["reference_populations"] = [{"id": "due", "path": ref.name, "fact_types": [DUE],
                                       "sha256": case.sha256_file(ref)}]
    source = write(tmp_path / "root.json", model)
    view = tmp_path / "view.json"
    report = cli(source, write(tmp_path / "p.json", doc), view, exit_code=1)
    assert report["unknown"] == 5 and not view.exists()


def test_publication_detects_changed_input(tmp_path, monkeypatch):
    source = write(tmp_path / "in.json", case.load_json(HIRES))
    view = tmp_path / "out.json"
    check = checker.check

    def concurrent_change(model, pop, **kwargs):
        source.write_bytes(b"later")
        return check(model, pop, **kwargs)

    monkeypatch.setattr(checker, "check", concurrent_change)
    result = case.gnd("accept", MODEL, source, "--view", view)
    assert result.returncode == 74 and not result.stdout and not view.exists()
    assert source.read_bytes() == b"later"


def test_report_near_limit_and_refusal(tmp_path):
    from gnd import acceptance

    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    fact(model, DUE)["constraints"][1]["id"] = "r" * 32_000
    source, view = write(tmp_path / "m.json", model), tmp_path / "view.json"
    started = monotonic()
    for n in (1000, 1100):
        doc["instances"] = {"hire": [str(i) for i in range(n)]}
        code, report, message = acceptance.run(source, write(tmp_path / "p.json", doc), view=view)
        if n == 1000:
            assert code == 0 and message is None and view.exists()
            assert 30 * 1024 * 1024 < len(json.dumps(report)) < 32 * 1024 * 1024
            view = tmp_path / "over.json"
        else:
            assert code == 1 and report is None and "output limit" in message and not view.exists()
    assert monotonic() - started < 15


def shared_customer_join(model, doc, relation):
    model["constraints"] = [{
        "type": "guarded", "status": "confirmed", "modality": "alethic",
        "source": "explicit", "provenance": {"user_quote": "One hire per customer."},
        "antecedent": [{"fact_type": relation, "bind": {"hire": name, "customer": "$c"}}
                       for name in ("$a", "$b")],
        "consequent": {"comparison": {"operator": "=", "left": "$a", "right": "$b"}}}]
    doc["facts"][CUSTOMER] = [{"hire": str(i), "customer": "shared"} for i in range(400)]


def test_preflight_guarded_join(tmp_path, monkeypatch):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    shared_customer_join(model, doc, CUSTOMER)
    view = tmp_path / "view.json"
    calls = []

    def unexpected(*args, **kwargs):
        calls.append(True)
        raise ValueError

    monkeypatch.setattr(checker, "check", unexpected)
    result = case.gnd("accept", write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), "--view", view)
    assert (calls, result.returncode, result.stdout, view.exists()) == ([], 1, b"", False)


@pytest.mark.parametrize(("primitive", "one", "same", "other"), [
    ("Number", 1, 1.0, 2),
    ("Decimal", "1.0", "1.00", "2.000"),
    ("String", "1", "1", "1.0"),
])
def test_typed_members_and_multiple_reasons(tmp_path, primitive, one, same, other):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    next(t for t in model["object_types"] if t["id"] == "hire_number")["primitive"] = primitive
    required(model, CHARGE, "hire")
    doc["instances"] = {"hire": [one, other]}
    doc["facts"] = {DUE: [{"hire": same, "return_date": "2026-03-08"}],
                    CHARGE: [{"hire": same, "charge": "1.50"}]}
    view = tmp_path / "view.json"
    kind = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view)["kinds"]["hire"]
    assert (kind["instances"], kind["usable"]) == (2, 1)
    item, = kind["unusable"]
    assert {r["fact_type"] for r in item["reasons"]} == {DUE, CHARGE}
    assert case.load_json(view)["instances"]["hire"] == [one]
    assert case.load_json(view)["facts"] == doc["facts"]


def lease_model():
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    model["object_types"].append({"id": "lease", "kind": "entity", "name": "Lease",
                                  "subtype_of": ["hire"], "inherits_reference": True})
    fact(model, DUE)["roles"][0]["object_type"] = "lease"
    fact(model, DUE)["reading"] = "{Lease} is due back on {ReturnDate}"
    doc["instances"] = {"lease": ["H-5"]}
    return model, doc


def test_protected_ancestor_hides_subtype_identity(tmp_path):
    model, doc = lease_model()
    fact(model, CUSTOMER)["redact"] = True
    view = tmp_path / "view.json"
    report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view, exit_code=1)
    assert report["unknown"] == 5 and "H-5" not in json.dumps(report) and not view.exists()


def test_answer_changes_on_the_reloaded_tool_hire_view(tmp_path):
    from gnd import acceptance, questionrules

    view = tmp_path / "accepted.json"
    report = acceptance.accept(MODEL, HIRES, view=view)
    assert report["kinds"]["hire"] == {
        "instances": 5, "usable": 4, "unknown": 0, "unusable": [{"instance": "H-5", "reasons": [
            {"rule": "fact_types[hire_due_on].constraints[1]", "type": "mandatory",
             "modality": "deontic", "fact_type": DUE}]}]}
    bound = questionrules.Bound(MODEL, questionrules.load_rules(SHOP / "questions.rules.yaml"))
    for path, total in ((HIRES, "27.00"), (view, "18")):
        request = {"id": "owed", "question": "total-owed", "parameters": {"customer": "AC-30"},
                   "expect": [{"total": total}]}
        response, = bound.answer(load_population(path), [request])
        assert response["outcome"] == "pass"


@pytest.mark.parametrize("either", [False, True])
def test_populated_relation_is_not_a_coverage_declaration(tmp_path, either):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    if either:
        disjunction(model)
    else:
        required(model, CHARGE, "hire")
    # H-5 lacks a due date. Its other requirement is unknown, even with a charge row.
    doc["population"]["covers"].remove(CHARGE)
    view = tmp_path / "view.json"
    report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view, exit_code=1)
    assert report["kinds"]["hire"] == {"instances": 5, "usable": 0, "unknown": 5, "unusable": []}
    assert not view.exists()


def test_uncovered_disjunction_does_not_require_a_roster_product(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    disjunction(model)
    doc["population"]["covers"].remove(CHARGE)
    doc["instances"] = {"hire": [str(n) for n in range(400)]}
    report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc))
    assert report["unknown"] == 405


def test_model_rejected_before_checking(tmp_path, monkeypatch):
    from gnd.model import MAX_MODEL_BYTES

    source, view = tmp_path / "broken.json", tmp_path / "output.json"
    monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("checked an invalid model"))
    for data in (b'{"secret":true}', b'{"secret": 1, "secret": 2}', b" " * (MAX_MODEL_BYTES + 1)):
        source.write_bytes(data)
        result = case.gnd("accept", source, HIRES, "--view", view)
        assert result.returncode == 3 and not result.stdout and b"secret" not in result.stderr and not view.exists()


def test_synchronous_publication_failure_rolls_back(tmp_path, monkeypatch):
    import os
    import stat

    original = os.fsync

    def fail_after_link(descriptor):
        if stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise OSError("directory sync failed")
        return original(descriptor)

    monkeypatch.setattr(os, "fsync", fail_after_link)
    result = case.gnd("accept", MODEL, HIRES, "--view", tmp_path / "out.json")
    assert result.returncode == 74 and not result.stdout and not list(tmp_path.iterdir())


@pytest.mark.parametrize("identifier", ["hire_number", "asset_tag"])
def test_protected_identifiers_and_unrelated_types(tmp_path, identifier):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    value = next(t for t in model["object_types"] if t["id"] == identifier)
    model["fact_types"].append({"id": "reserved", "reading": "{" + value["name"] + "} is reserved",
                                "roles": [{"object_type": identifier, "role_name": "key", "redact": True}]})
    doc["facts"]["reserved"] = [{"key": "H-5"}]
    doc["population"]["covers"].append("reserved")
    view = tmp_path / "view.json"
    report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view, exit_code=1)
    assert not view.exists()
    if identifier == "hire_number":
        assert report["unknown"] == 5 and "H-5" not in json.dumps(report)
    else:
        assert report["unusable"] == 1 and report["view"]["status"] == "protected"


@pytest.mark.parametrize("mode", ["internal", "customer"])
@pytest.mark.parametrize("protected", ["tag", "hire", "denoted", "obligation"])
def test_role_protection_on_binary_fact(tmp_path, mode, protected):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    model["fact_types"].append({"id": "hire_tag", "reading": "{Hire} has {AssetTag}", "roles": [
        {"object_type": "hire", "role_name": "hire"}, {"object_type": "asset_tag", "role_name": "tag"}]})
    doc["population"]["covers"].append("hire_tag")
    doc["facts"]["hire_tag"] = []
    fact(model, "hire_tag")["roles"][0 if protected == "hire" else 1]["redact"] = True
    if protected == "obligation":
        # The hire identity is public, but this requirement uses protected evidence.
        required(model, "hire_tag", "hire")
    elif protected == "denoted":
        required(model, "hire_of_tool", "tool")
    view = tmp_path / "view.json"
    with disclosure.invocation(mode):
        report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view, exit_code=1)
    assert not view.exists()
    hires = report["kinds"]["hire"]
    if protected in {"hire", "obligation"}:
        assert hires == {"instances": 5, "unknown": 5, "usable": 0, "unusable": []}
        assert all(token not in json.dumps(report) for token in ("H-5", DUE, "hire_tag"))
    else:
        assert (hires["usable"], hires["unknown"]) == (4, 0)
        assert [r["instance"] for r in hires["unusable"]] == ["H-5"]
    if protected == "denoted":
        assert report["kinds"]["tool"] == {"instances": 5, "unknown": 5, "usable": 0, "unusable": []}
    assert report["view"]["status"] == ("protected" if protected == "tag" else "unknown")


def test_preflight_guarded_join_on_computed_rows(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    model["fact_types"].append({
        "id": "rental", "reading": "{Hire} is rented by {Customer}", "derivation": "derived",
        "storage": "computed", "roles": fact(model, CUSTOMER)["roles"],
        "derivation_rule": {"body": [{"fact_type": CUSTOMER, "bind": {"hire": "$h", "customer": "$c"}}],
                            "head": {"hire": "$h", "customer": "$c"}}})
    shared_customer_join(model, doc, "rental")
    source, pop = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc)
    view = tmp_path / "view.json"
    result = case.gnd("accept", source, pop, "--view", view)
    assert result.returncode == 1 and b"work limit" in result.stderr and not result.stdout and not view.exists()


def test_proposed_disjunction_is_priced_but_never_excludes(tmp_path):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    disjunction(model)
    model["constraints"][0].update(
        status="proposed", source="common-sense", rationale="Often available.",
        provenance={"library_entry": "rental", "matched_pattern": "a due date or a charge"})
    source = write(tmp_path / "m.json", model)
    doc["facts"][CHARGE].pop()
    assert cli(source, write(tmp_path / "small.json", doc))["kinds"] == {}
    doc["instances"] = {"hire": [str(n) for n in range(400)]}
    view = tmp_path / "out.json"
    result = case.gnd("accept", source, write(tmp_path / "large.json", doc), "--view", view)
    assert result.returncode == 1 and not result.stdout and not view.exists()


def second_hire_type(sibling):
    if sibling:
        return {"subtype_of": ["hire"], "inherits_reference": True}
    return {"reference": {"mode": "popular", "value_type": "hire_number"}}


@pytest.mark.parametrize("mode", ["customer", "internal"])
@pytest.mark.parametrize("sibling", [True, False], ids=["sibling", "independent"])
def test_protected_sibling_or_independent_root(tmp_path, mode, sibling):
    model, doc = lease_model()
    model["object_types"].append({"id": "secret_hire", "kind": "entity", "name": "SecretHire",
                                  **second_hire_type(sibling)})
    model["fact_types"].append({"id": "secret_flag", "reading": "{SecretHire} is flagged", "redact": True,
                                "roles": [{"object_type": "secret_hire", "role_name": "hire"}]})
    doc["population"]["covers"].append("secret_flag")
    doc["facts"]["secret_flag"] = [{"hire": "H-5"}]
    source, pop, view = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), tmp_path / "view.json"
    with disclosure.invocation(mode):
        report = cli(source, pop, view, exit_code=1)
        assert report == cli(source, pop)
    assert not view.exists()
    if not sibling:
        assert (report["unknown"], report["unusable"], report["view"]["status"]) == (0, 1, "protected")
        return
    assert all(token not in json.dumps(report) for token in ("H-5", DUE, "deontic")), report
    assert (report["unknown"], report["unusable"]) == (5, 0)
    assert report["kinds"]["lease"] == {"instances": 5, "usable": 0, "unknown": 5, "unusable": []}


@pytest.mark.parametrize("fixed", [False, True])
@pytest.mark.parametrize("sibling", [True, False], ids=["sibling", "independent"])
def test_ungoverned_sibling_or_independent_root(tmp_path, fixed, sibling):
    model, doc = lease_model()
    model["object_types"].append({"id": "insured_hire", "kind": "entity", "name": "InsuredHire",
                                  **second_hire_type(sibling)})
    tag = "insured_tag"
    model["fact_types"].append({"id": tag, "reading": "{InsuredHire} has {AssetTag}",
                                "roles": [{"object_type": name, "role_name": name}
                                          for name in ("insured_hire", "asset_tag")]})
    doc["instances"]["insured_hire"] = ["H-5", "H-6"]
    rows = [{"insured_hire": "H-5", "asset_tag": "A-1"}]
    if fixed:
        ref = write(tmp_path / "fixed.json", {"population": {**doc["population"], "covers": [tag]},
                                               "facts": {tag: rows}})
        model["reference_populations"] = [{"id": "fixed", "path": ref.name, "fact_types": [tag],
                                           "sha256": case.sha256_file(ref)}]
    else:
        doc["population"]["covers"].append(tag)
        doc["facts"][tag] = rows
    source, pop, view = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), tmp_path / "view.json"
    blocked = fixed and sibling
    report = cli(source, pop, view, exit_code=int(blocked))
    assert (report["unusable"], report["unknown"]) == (1, 0)
    assert report["kinds"]["lease"]["instances"] == 5
    if blocked:
        assert report["view"]["status"] == "fixed-reference" and not view.exists()
    else:
        kept = load_population(view, model=load_model(source))
        assert kept.instances["insured_hire"] == (["H-6"] if sibling else ["H-5", "H-6"])
        if not fixed:
            assert kept.facts[tag] == ([] if sibling else rows)
        assert cli(source, view)["unusable"] == 0


@pytest.mark.parametrize("placement", ["roster", "fact", "siblings"])
def test_opaque_occurrences_in_subtype_universes(tmp_path, placement):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    marker = {"$opaque": "same-label"}
    doc["format_version"] = 2
    doc["facts"] = {DUE: [{"hire": "H-1", "return_date": "2026-03-08"}]}
    model["object_types"].append({"id": "lease", "kind": "entity", "name": "Lease",
                                  "subtype_of": ["hire"], "inherits_reference": True})
    model["fact_types"].append({"id": "lease_term", "reading": "{Lease} has a term",
                                "roles": [{"object_type": "lease", "role_name": "lease"}]})
    required(model, "lease_term", "lease")
    doc["population"]["covers"] = [DUE, "lease_term"]
    doc["facts"]["lease_term"] = [{"lease": marker}]
    if placement == "roster":
        doc["instances"] = {"lease": [marker]}
        doc["facts"]["lease_term"] = []
    if placement == "siblings":
        model["object_types"].append({"id": "rental", "kind": "entity", "name": "Rental",
                                      "subtype_of": ["hire"], "inherits_reference": True})
        fact(model, DUE)["roles"][0]["object_type"] = "rental"
        fact(model, DUE)["reading"] = "{Rental} is due back on {ReturnDate}"
        doc["facts"][DUE][0]["hire"] = marker
    source, pop, view = write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), tmp_path / "view.json"
    result = case.gnd("accept", source, pop, "--view", view)
    assert not view.exists() and b"same-label" not in result.stdout + result.stderr
    if placement == "roster":
        assert result.returncode == 3 and not result.stdout
    else:
        assert result.returncode == 1, result.stderr
        report = json.loads(result.stdout)
        assert (report["unknown"], report["unusable"]) == (2, 0), report
        assert report["kinds"]["lease"]["unknown"] == 1
        if placement == "fact":
            assert report["kinds"]["hire"]["unknown"] == 2


def test_zero_remaining_visits_after_policy_facts(tmp_path, monkeypatch):
    from gnd import acceptance

    original = acceptance._policy
    costs = []

    def measure(model, facts, subjects, budget):
        costs.append(acceptance.MAX_VISITS - budget.visits + sum(map(len, facts.values())))
        return original(model, facts, subjects, budget)

    monkeypatch.setattr(acceptance, "_policy", measure)
    assert cli(MODEL, HIRES)["unusable"] == 1
    monkeypatch.setattr(acceptance, "MAX_VISITS", costs[0])
    costs.clear()
    view = tmp_path / "view.json"
    result = case.gnd("accept", MODEL, HIRES, "--view", view)
    assert costs == [acceptance.MAX_VISITS]
    assert result.returncode == 1 and b"limit" in result.stderr and not result.stdout and not view.exists()


@pytest.mark.parametrize("either", [False, True])
def test_yaml_composite_vacuity(tmp_path, either):
    model = case.load_yaml(MODEL)
    key = next(obj for obj in model["object_types"] if obj["id"] == "hire_number")
    del key["primitive"]
    key["components"] = {"region": "String", "id": "Integer"}
    if either:
        disjunction(model)
    source = write(tmp_path / "m.json", model)
    pop, view = tmp_path / "candidate.pop.yaml", tmp_path / "accepted.pop.yaml"
    pop.write_text("""population:
  model: m.json
  source: fixture
  covers: [hire_due_on, hire_has_charge]
instances:
  hire: [{region: east, id: 7}, {id: 7, region: west}]
facts:
  hire_due_on: []
  hire_has_charge: []
""", encoding="utf-8")
    report = cli(source, pop, view)
    assert (report["unusable"], report["unknown"]) == (2, 0)
    assert [item["instance"] for item in report["kinds"]["hire"]["unusable"]] == [
        {"region": region, "id": 7} for region in ("east", "west")]
    kept = load_population(view, model=load_model(source))
    assert not kept.instances["hire"] and set(kept.covers) == {DUE, CHARGE}
    assert cli(source, view)["unusable"] == 0


@pytest.mark.parametrize("either", [False, True])
def test_populated_composite_breach(tmp_path, either):
    model, doc = case.load_yaml(MODEL), case.load_json(HIRES)
    key = next(obj for obj in model["object_types"] if obj["id"] == "hire_number")
    del key["primitive"]
    key["components"] = {"series": "String", "id": "Number"}
    if either:
        disjunction(model)
    kept, missing = {"series": "east", "id": 7}, {"series": "east", "id": 8}
    doc["instances"] = {"hire": [kept, missing]}
    doc["facts"] = {DUE: [{"hire": {"id": 7.0, "series": "east"}, "return_date": "2026-03-08"}]}
    source, view = write(tmp_path / "m.json", model), tmp_path / "view.json"
    report = cli(source, write(tmp_path / "p.json", doc), view)
    kind = report["kinds"]["hire"]
    assert (kind["instances"], kind["usable"], kind["unknown"]) == (2, 1, 0)
    assert [item["instance"] for item in kind["unusable"]] == [missing]
    assert case.load_json(view)["instances"]["hire"] == [kept]
    assert case.load_json(view)["facts"] == doc["facts"]
    assert cli(source, view)["unusable"] == 0


@pytest.mark.parametrize("bridge", [False, True])
def test_only_observed_multiple_inheritance_links_roots(tmp_path, bridge):
    model, doc = lease_model()
    model["object_types"].append({"id": "joint", "kind": "entity", "name": "Joint",
                                  "subtype_of": ["hire", "customer"], "inherits_reference": True})
    required(model, CUSTOMER, "customer")
    doc["instances"]["customer"] = ["H-5"]
    if bridge:
        doc["instances"]["joint"] = ["H-5"]
    view = tmp_path / "view.json"
    report = cli(write(tmp_path / "m.json", model), write(tmp_path / "p.json", doc), view)
    assert report["unusable"] == (1 if bridge else 2)
    assert not load_population(view).instances.get("joint")


def test_ungoverned_subtype_expansion_is_bounded(tmp_path, monkeypatch):
    model, doc = lease_model()
    parent = "hire"
    for i in range(10):
        child = f"insured_{i}"
        model["object_types"].append({"id": child, "kind": "entity", "name": f"Insured{i}",
                                      "subtype_of": [parent], "inherits_reference": True})
        parent = child
    source = write(tmp_path / "model.json", model)
    started = monotonic()
    for size in (7500, 8500):
        doc["instances"][parent] = [f"H-{n}" for n in range(1, size + 1)]
        pop, view = write(tmp_path / "input.json", doc), tmp_path / f"view-{size}.json"
        if size == 7500:
            assert cli(source, pop, view)["unusable"] == 1
            kept = load_population(view).instances[parent]
            assert len(kept) == size - 1 and "H-5" not in kept
        else:
            monkeypatch.setattr(checker, "check", lambda *a, **kw: pytest.fail("unbounded check"))
            result = case.gnd("accept", source, pop, "--view", view)
            assert result.returncode == 1 and b"work limit" in result.stderr and not result.stdout and not view.exists()
    assert monotonic() - started < 10
