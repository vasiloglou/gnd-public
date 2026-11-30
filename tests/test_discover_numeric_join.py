"""Numeric discovery through the CLI and ordinary GND checker."""
import json
from pathlib import Path

from support.cli_runner import run_main

from gnd.discover.numeric_join import rule_key

CASE = Path(__file__).resolve().parents[1] / (
    ".gnd-planning/milestones/numeric-join-discovery/notes/nj1-development/conditional-fee.json"
)


def fee_inputs(directory, *, conflicting=False):
    data = json.loads(CASE.read_bytes())["training"]
    fields = {"Invoice": ("order_id", "total"), "Shipment": ("order_id", "subtotal", "express", "international")}
    primitives = {"order_id": "Integer", "total": "Integer", "subtotal": "Integer",
                  "express": "Boolean", "international": "Boolean"}
    doc = {
        "version": 1, "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
        "object_types": [{"id": k, "name": k.upper(), "kind": "value", "primitive": t}
                         for k, t in primitives.items()],
        "fact_types": [{"id": fact.lower(), "reading": " relates ".join("{"+n.upper()+"}" for n in names),
                        "roles": [{"role_name": n, "object_type": n} for n in names]}
                       for fact, names in fields.items()], "constraints": [],
    }
    facts = {fact.lower(): [dict(zip(fields[fact], row, strict=True)) for row in rows]
             for fact, rows in data.items()}
    if conflicting:
        facts["shipment"].append({**facts["shipment"][0], "express": True})
    model = directory / "numeric.orm.yaml"
    model.write_text(json.dumps(doc))
    pop = directory / "training.json"
    pop.write_text(json.dumps({"population": {"model": model.name, "source": "synthetic", "covers": list(facts)},
                               "facts": facts}))
    return model, pop


def discover_fee(directory, *, conflicting=False, families="numeric-join", extra=(), adjust=None):
    model, pop = fee_inputs(directory, conflicting=conflicting)
    if adjust:
        adjust(model, pop)
    report = directory / "report.json"
    result = run_main(["discover", str(model), str(pop), "--families", families, "--numeric-left", "invoice",
                       "order_id", "total", "--numeric-right", "shipment", "order_id", "subtotal",
                       "--numeric-guard", "express", "--numeric-guard", "international",
                       "--out", str(directory / "proposal.json"), "--report", str(report), "--format", "json",
                       "--actor", "development", "--requested-at", "2026-11-29T12:00:00Z", *extra])
    assert result.returncode == 0, result.stderr
    return json.loads(report.read_bytes())


def test_cli_generates_open_template_and_checks_numeric_support(tmp_path):
    report = discover_fee(tmp_path)
    from jsonschema import Draft202012Validator

    schema = Path(__file__).resolve().parents[1] / "src/gnd/discover.schema.json"
    Draft202012Validator(json.loads(schema.read_bytes())).validate(report)
    nj = report["numeric_join"]
    assert nj["status"] == "no-fit" and nj["support"] == 4
    assert nj["references"] == [["ft0#0", "ft1#3"], ["ft0#1", "ft1#0"],
                                ["ft0#2", "ft1#1"], ["ft0#3", "ft1#2"]]
    template, = nj["templates"]
    assert template["base"] == ["shipment", "subtotal"]
    assert template["predicates"] == [{"role": role, "equals": literal}
                                      for role in ("express", "international") for literal in (False, True)]
    assert template["fee_domain"] == [1, 1_000_000] and "fee" not in template
    candidate, = report["emitted"]
    assert candidate["family"] == "numeric-join" and candidate["support"]["numerator"] == 4


def test_conflicting_guard_projection_refuses_only_numeric_family(tmp_path):
    report = discover_fee(tmp_path, conflicting=True, families="value,numeric-join")
    assert report["numeric_join"]["reason"] == "conflicting-projection"
    assert all(c["family"] != "numeric-join" for c in report["emitted"])
    assert report["bounds"]["families"] == ["value", "numeric-join"]


def test_numeric_identity_renaming_and_reversal():
    def rule(x, y, k, op, reverse):
        atoms = [{"fact_type": "a", "bind": {"k": k, "value": x}},
                 {"fact_type": "b", "bind": {"k": k, "amount": y}}]
        lhs, rhs = (y, x) if reverse else (x, y)
        return {"type": "guarded", "antecedent": atoms[::-1] if reverse else atoms, "consequent": {
            "comparison": {"operator": op, "left": lhs, "right": rhs}}}
    base = rule_key(rule("$x", "$y", "$k", "<=", False))
    assert base == rule_key(rule("$n", "$m", "$j", ">=", True))
    assert base != rule_key(rule("$x", "$y", "$k", "=", False))


def test_support_counts_keys_when_ancillary_facts_multiply_bindings(tmp_path):
    def add_ancillary(model, population):
        doc = json.loads(model.read_bytes())
        doc["fact_types"][1]["roles"].append({"role_name": "parcel", "object_type": "order_id"})
        doc["fact_types"][1]["reading"] += " relates {ORDER_ID}"
        model.write_text(json.dumps(doc))
        data = json.loads(population.read_bytes())
        rows = data["facts"]["shipment"]
        for row in rows:
            row["parcel"] = 1
        rows.extend([dict(rows[0], parcel=2), dict(rows[0])])
        population.write_text(json.dumps(data))

    report = discover_fee(tmp_path, adjust=add_ancillary)
    assert report["numeric_join"]["support"] == 4
    assert "checker_bindings" not in report["numeric_join"]
    assert report["emitted"][0]["support"]["numerator"] == 4


def test_categorical_template_obeys_disclosure(tmp_path, monkeypatch):
    def categorical(model, population):
        doc = json.loads(model.read_bytes())
        next(t for t in doc["object_types"] if t["id"] == "international")["primitive"] = "String"
        model.write_text(json.dumps(doc))
        data = json.loads(population.read_bytes())
        for row in data["facts"]["shipment"]:
            row["international"] = "private-route" if row["international"] else "local"
        population.write_text(json.dumps(data))

    monkeypatch.setenv("GND_DISCLOSURE", "customer")
    report = discover_fee(tmp_path, adjust=categorical)
    assert report["numeric_join"]["template_reason"] == "categorical-disclosure"
    assert report["numeric_join"]["templates"] == [] and len(report["emitted"]) == 1
    assert "private-route" not in json.dumps(report)
    monkeypatch.setenv("GND_DISCLOSURE", "internal")
    internal = tmp_path / "internal"
    internal.mkdir()
    report = discover_fee(internal, adjust=categorical)
    assert {"role": "international", "equals": "private-route"} in report["numeric_join"]["templates"][0]["predicates"]


def test_confounded_training_retains_both_open_choices(tmp_path):
    def confound(_, population):
        data = json.loads(population.read_bytes())
        for row in data["facts"]["shipment"]:
            row["international"] = row["express"]
        population.write_text(json.dumps(data))
    report = discover_fee(tmp_path, adjust=confound)
    hypothesis, = report["numeric_join"]["templates"]
    assert {term["role"] for term in hypothesis["predicates"]} == {"express", "international"}


def test_existing_guarded_comparison_is_suppressed(tmp_path):
    report = discover_fee(tmp_path)
    declared = report["emitted"][0]["constraint"]

    def declare(model, _):
        doc = json.loads(model.read_bytes())
        doc["constraints"].append(declared)
        model.write_text(json.dumps(doc))
    second = tmp_path / "second"
    second.mkdir()
    repeated = discover_fee(second, adjust=declare)
    assert repeated["emitted"] == []
    assert repeated["suppressed"]["declared"] == 1
