"""Opt-in solver discovery through the public command on independently varied facts."""

import json

import pytest
from test_discover_numeric_join import discover_fee


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
def test_guard_and_fee_completed_and_admitted(tmp_path, name, module):
    pytest.importorskip(module)
    report = discover_fee(tmp_path, extra=("--solver", name))
    assert report["solver"]["completion"] == {
        "status": "unique",
        "alternatives": [
            {
                "base": "subtotal",
                "role": "express",
                "equals": True,
                "fee": 500,
                "active_support": 2,
                "inactive_support": 2,
            }
        ],
    }
    branches = [c for c in report["emitted"] if c["constraint"]["id"].startswith("njc_")]
    assert len(branches) == 2
    assert all(c["support"]["numerator"] == 2 for c in branches)


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
@pytest.mark.parametrize("case", ["ambiguous", "no-fit"])
def test_all_exact_completions(tmp_path, name, module, case):
    pytest.importorskip(module)

    def edit(_, pop):
        data = json.loads(pop.read_bytes())
        if case == "ambiguous":
            for row in data["facts"]["shipment"]:
                row["international"] = row["express"]
        else:
            data["facts"]["invoice"][0]["total"] += 1
        pop.write_text(json.dumps(data))

    report = discover_fee(tmp_path, adjust=edit, extra=("--solver", name))
    solver = report["solver"]["completion"]
    assert solver["status"] == case
    assert [p["role"] for p in solver["alternatives"]] == (
        ["express", "international"] if case == "ambiguous" else []
    )
    assert all(not c["constraint"]["id"].startswith("njc_") for c in report["emitted"])
    if case == "ambiguous":
        question = report["solver"]["question"]
        assert question["status"] == "distinguished", question
        assert question["verdicts"] == ["pass", "warning"]
        receipt = question["facts"]["shipment"][0]
        assert receipt["express"] != receipt["international"]


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
@pytest.mark.parametrize("case", ["implied", "conflict", "unreachable", "absent", "protected"])
def test_credit_policy_audit_on_generated_set_proposals(tmp_path, name, module, case):
    pytest.importorskip(module)
    from gnd.discover.service import discover

    memberships = ["strategic", "net60", "credit_ok"]
    doc = {
        "version": 1,
        "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
        "object_types": [
            {"id": "account", "name": "Account", "kind": "value", "primitive": "String"}
        ],
        "fact_types": [
            {
                "id": f,
                "reading": f + " {Account}",
                "roles": [{"role_name": "a", "object_type": "account"}],
            }
            for f in memberships
        ],
        "constraints": [],
    }

    def relation(kind, a, b, rule_id):
        names = (
            ("subset_role_seq", "superset_role_seq")
            if kind == "subset"
            else ("role_seq_a", "role_seq_b")
        )
        rule = {
            "id": rule_id,
            "type": kind,
            "source": "explicit",
            "status": "confirmed",
            "modality": "alethic",
            "provenance": {"user_quote": rule_id},
        }
        rule.update(
            (key, [{"role": "a", "fact_type": ft}]) for key, ft in zip(names, (a, b), strict=True)
        )
        doc["constraints"].append(rule)

    relation("subset", "strategic", "net60", "strategic_gets_terms")
    relation("subset", "net60", "credit_ok", "terms_require_credit")
    facts = {f: [{"a": "a"}] for f in memberships}
    if case in ("conflict", "unreachable"):
        relation("exclusion", "strategic", "credit_ok", "no_strategic_credit")
        if case == "unreachable":
            facts["strategic"] = []
    if case == "absent":
        facts["net60"] = []
    if case == "protected":
        doc["fact_types"][0]["roles"][0]["redact"] = True
        facts["strategic"] = [{"a": "SENTINEL-7f3a"}]
    model, pop = tmp_path / "credit.orm.yaml", tmp_path / "credit.json"
    model.write_text(json.dumps(doc))
    pop.write_text(
        json.dumps(
            {
                "population": {"model": model.name, "source": "synthetic", "covers": memberships},
                "facts": facts,
            }
        )
    )
    result = discover(
        model, pop, families=("subset",), max_values=20, max_pairs=100, solver_backend=name
    )
    if case == "protected":
        from gnd.discover.output import render_text

        report = dict(result["fields"], proposal=None)
        assert "SENTINEL-7f3a" not in json.dumps(report) + render_text(report)
        assert "constraints[0]" in report["solver"]["audit"]["excluded_declarations"]
        return
    (audit,) = result["fields"]["solver"]["audit"]["groups"]
    if case == "absent":
        assert audit["status"] == "conflict" and audit["absence_evidence"]
        return
    if case == "conflict":
        assert audit["status"] == "conflict"
        assert any(ref.startswith("fact:") for ref in audit["core"])
        assert any(ref.startswith("constraints[") for ref in audit["core"])
    else:
        (row,) = [
            r
            for r in audit["rules"]
            if r["left"] == ["strategic", "a"] and r["right"] == ["credit_ok", "a"]
        ]
        assert row["status"] == case
        assert row["core"] and (case == "unreachable" or ["strategic", "a"] in row["reachable"])


def test_missing_backend_is_actionable(monkeypatch):
    import sys

    from gnd.discover.solver_completion import SolverUnavailable, engine

    monkeypatch.setitem(sys.modules, "z3", None)
    with pytest.raises(SolverUnavailable, match=r"get-nick-done\[solvers\]"):
        engine("z3")


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
@pytest.mark.parametrize("literal", ["rush", "$rush"])
def test_categorical_branches_and_independent_replay(tmp_path, name, module, monkeypatch, literal):
    pytest.importorskip(module)
    monkeypatch.setenv("GND_DISCLOSURE", "internal")

    def edit(model, pop):
        doc = json.loads(model.read_bytes())
        next(obj for obj in doc["object_types"] if obj["id"] == "express")["primitive"] = "String"
        model.write_text(json.dumps(doc))
        data = json.loads(pop.read_bytes())
        for row in data["facts"]["shipment"]:
            row["express"] = literal if row["express"] else "ordinary"
        pop.write_text(json.dumps(data))

    report = discover_fee(tmp_path, extra=("--solver", name), adjust=edit)
    completion = report["solver"]["completion"]
    if literal == "$rush":
        assert completion["reason"] == "unsupported-guard-literal"
        return
    assert completion["status"] == "unique" and completion["alternatives"][0]["equals"] == literal
    rules = [c["constraint"] for c in report["emitted"] if c["constraint"]["id"].startswith("njc_")]
    assert {r["where"][0]["operator"] for r in rules} == {"in", "not in"}


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
def test_equivalent_distinct_express_explanations_under_confirmed_schema(tmp_path, name, module):
    pytest.importorskip(module)

    def adjust(model, pop):
        doc = json.loads(model.read_bytes())
        # This is an accepted restriction on the hypothetical inputs.
        doc["fact_types"][1]["constraints"] = [
            {
                "type": "value-comparison",
                "operator": "=",
                "role_a": {"role": "express"},
                "role_b": {"role": "international"},
                "source": "explicit",
                "status": "confirmed",
                "modality": "alethic",
                "provenance": {"user_quote": "Flags must agree."},
            }
        ]
        model.write_text(json.dumps(doc))
        rows = json.loads(pop.read_bytes())
        for row in rows["facts"]["shipment"]:
            row["international"] = row["express"]
        pop.write_text(json.dumps(rows))

    report = discover_fee(tmp_path, extra=("--solver", name), adjust=adjust)
    assert report["solver"]["question"]["status"] == "equivalent-within-domain"


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
def test_negative_boolean_polarity_and_schema_bounded_question(tmp_path, name, module):
    pytest.importorskip(module)

    def bounded(model, pop):
        doc = json.loads(model.read_bytes())
        doc["constraints"].append(
            {
                "type": "value",
                "object_type": "subtotal",
                "range": {"min": 0, "max": 99},
                "source": "explicit",
                "status": "confirmed",
                "modality": "alethic",
                "provenance": {"user_quote": "Store small base amounts."},
            }
        )
        model.write_text(json.dumps(doc))
        data = json.loads(pop.read_bytes())
        targets = {row["order_id"]: row for row in data["facts"]["invoice"]}
        for i, row in enumerate(data["facts"]["shipment"]):
            row["international"] = row["express"]
            row["subtotal"] = 10 + i
            targets[row["order_id"]]["total"] = 10 + i + (0 if row["express"] else 500)
        pop.write_text(json.dumps(data))

    report = discover_fee(tmp_path, adjust=bounded, extra=("--solver", name))
    solver = report["solver"]
    assert all(f["equals"] is False for f in solver["completion"]["alternatives"])
    assert solver["question"]["status"] == "distinguished"
    assert 0 <= solver["question"]["facts"]["shipment"][0]["subtotal"] <= 99


@pytest.mark.parametrize("name,module", [("sat", "pysat.solvers"), ("z3", "z3")])
@pytest.mark.parametrize("protected", ["international", "total"])
def test_solver_disclosure_in_text_and_json(tmp_path, name, module, protected, monkeypatch):
    pytest.importorskip(module)
    from gnd.discover.output import render_text

    monkeypatch.setenv("GND_DISCLOSURE", "internal")

    def protect(model, pop):
        doc = json.loads(model.read_bytes())
        data = json.loads(pop.read_bytes())
        for ft in doc["fact_types"]:
            for role in ft["roles"]:
                if role["role_name"] == protected:
                    role["redact"] = True
        if protected == "international":
            next(o for o in doc["object_types"] if o["id"] == protected)["primitive"] = "String"
            for row in data["facts"]["shipment"]:
                row[protected] = "SENTINEL-7f3a"
        else:
            data["facts"]["invoice"][0]["total"] = 809132901
        model.write_text(json.dumps(doc))
        pop.write_text(json.dumps(data))

    report = discover_fee(tmp_path, adjust=protect, extra=("--solver", name))
    assert report["solver"]["completion"]["reason"] == "redacted-role"
    assert all(
        s not in json.dumps(report) + render_text(report) for s in ("SENTINEL-7f3a", "809132901")
    )
