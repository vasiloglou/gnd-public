"""Offline regression and representation checks for issue 417."""
import json
from pathlib import Path

from ruamel.yaml import YAML

from gnd.export.souffle import render_souffle

FIXTURE = Path(__file__).parent / "fixtures" / "souffle_integer"


def render(filters=None, *, model=None, pop=None, **options):
    if model is None:
        model = YAML(typ="safe").load((FIXTURE / "model.orm.yaml").read_bytes())
    if filters is not None:
        model["fact_types"][1]["derivation_rule"]["where"] = filters
    return render_souffle(json.dumps(model).encode(),
                         (FIXTURE / "base.pop.json").read_bytes() if pop is None else json.dumps(pop).encode(),
                         model_format="json", **options)


def test_issue_417_duration_and_bound_variables():
    for exported in (render(), render([{"left": "$b", "operator": ">=", "right": "$a"}])):
        assert exported.exit_code == 0, exported.reason
        assert b"to_number(" in exported.files["program.dl"]


def test_integer_bounds_and_refusal():
    def fn(name, *args):
        return {"fn": name, "args": list(args)}

    for expr in (fn("neg", -(2**63)), fn("abs", -(2**63)),
                 fn("sub", fn("add", 2**63 - 1, 1), 1),
                 fn("mul", "$a", 2), 2**63):
        result = render([{"left": expr, "operator": ">=", "right": "$a"}])
        assert (result.exit_code, result.reason) == (2, "fragment-unsupported")
    for value in (-(2**63), 2**63 - 1):
        assert render([{"left": "$a", "operator": ">=", "right": value}]).exit_code == 0


def test_witness_refuses_filter_before_executable_lookup(tmp_path):
    from gnd.export.souffle_io import verify_souffle_bundle, write_souffle_bundle
    from gnd.export.souffle_runtime import native_witness

    bundle = tmp_path / "plain"
    assert write_souffle_bundle(render([{"left": "$b", "operator": ">=", "right": "$a"}]),
                                bundle, raw=True).exit_code == 0
    assert verify_souffle_bundle(bundle).exit_code == 0
    result = native_witness(bundle, {"version": 1, "targets": [
        {"fact_type": "item_is_long", "tuple": [{"primitive": "String", "value": "a"}]}
    ]}, executable=str(tmp_path / "absent"))
    assert (result.exit_code, result.reason) == (2, "fragment-unsupported")


def test_filter_budget_and_determinism():
    from dataclasses import replace
    from time import monotonic

    from gnd.export.souffle_types import DEFAULT_LIMITS

    filters = [{"left": "$b", "operator": ">=", "right": "$a"}] * 100
    started = monotonic()
    result = render(filters)
    assert result.exit_code == 0 and monotonic() - started < 5
    assert render(filters).files == result.files
    cap = result.counts["emission_visits"]
    limited = render(filters, limits=replace(DEFAULT_LIMITS, emission_visits=cap - 1))
    assert (limited.exit_code, limited.reason, limited.files) == (4, "work-limit", {})


def test_transitive_count_operands_preserve_the_full_numeric_range(tmp_path):
    from copy import deepcopy

    from support.v71_souffle_cases import load, source, write

    from gnd.export.souffle_io import export_souffle

    base = source("dispatch", "count", tmp_path)
    path = base / "model.orm.json"
    model = load(path)
    count = next(fact for fact in model["fact_types"] if fact["id"] == "dispatch_count")
    parent = count["id"]
    for name in ("copied_count", "filtered_count"):
        fact = deepcopy(count)
        fact["id"] = name
        roles = {"source": "$s", "count": "$n"}
        rule = {"body": [{"fact_type": parent, "bind": roles}], "head": roles}
        if name == "filtered_count":
            rule["where"] = [{"left": "$n", "operator": ">", "right": 0}]
        fact["derivation_rule"] = rule
        model["fact_types"].append(fact)
        parent = name
    write(path, model)
    result = export_souffle(path, base / "candidate.pop.json", reference_root=base)
    assert result.exit_code == 0, result.reason
    # A copied count can occupy the entire nonnegative signed range.
    rule["where"][0]["left"] = {"fn": "add", "args": ["$n", 1]}
    write(path, model)
    result = export_souffle(path, base / "candidate.pop.json", reference_root=base)
    assert (result.exit_code, result.reason) == (2, "fragment-unsupported")
