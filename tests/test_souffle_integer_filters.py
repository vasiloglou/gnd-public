"""Offline export checks and opt-in native regressions for issue 417."""
import json
from hashlib import sha256
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from gnd.export.souffle import render_souffle
from gnd.export.souffle_io import verify_souffle_bundle, write_souffle_bundle

FIXTURE = Path(__file__).parent / "fixtures" / "souffle_integer"


def render(filters=None, *, model=None, pop=None, **options):
    if model is None:
        model = YAML(typ="safe").load((FIXTURE / "model.orm.yaml").read_bytes())
    if filters is not None:
        model["fact_types"][1]["derivation_rule"]["where"] = filters
    return render_souffle(json.dumps(model).encode(),
                         (FIXTURE / "base.pop.json").read_bytes() if pop is None else json.dumps(pop).encode(),
                         model_format="json", **options)


def assert_verified(exported, bundle):
    assert exported.exit_code == 0, exported.reason
    assert b"to_number(" in exported.files["program.dl"]
    assert json.loads(exported.files["manifest.json"])["support_profile"] == "souffle-integer-filters-v1"
    assert write_souffle_bundle(exported, bundle, raw=True).exit_code == 0
    verified = verify_souffle_bundle(bundle)
    assert verified.exit_code == 0 and verified.files == exported.files


def test_issue_417_duration_and_bound_variables(tmp_path):
    assert_verified(render(), tmp_path / "duration")
    assert_verified(render([{"left": "$b", "operator": ">=", "right": "$a"}]), tmp_path / "order")


@pytest.mark.parametrize(("primitive", "value"), [
    ("Number", 2), ("Boolean", True), ("Date", "2026-01-01"),
])
def test_equal_noninteger_roles_stay_outside_fragment(primitive, value):
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    model["object_types"][1]["primitive"] = primitive
    pop = json.loads((FIXTURE / "base.pop.json").read_bytes())
    pop["facts"]["item_spans"] = [{"item": "x", "start": value, "end": value}]
    result = render([{"left": "$a", "operator": "=", "right": "$b"}], model=model, pop=pop)
    assert (result.exit_code, result.reason, result.files) == (2, "fragment-unsupported", {})


def test_invalid_operand_membership_and_guard_precedence():
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    membership = [{"left": "$b", "operator": "in", "right": [1000, 2000]}]
    result = render(membership, model=model)
    assert (result.exit_code, result.reason, result.files) == (2, "membership-unsupported", {})

    rule = model["fact_types"][1]["derivation_rule"]
    model["constraints"] = [{
        "id": "interval", "type": "guarded", "modality": "alethic",
        "source": "explicit", "status": "confirmed", "antecedent": rule["body"],
        "consequent": {"any_of": [
            {"comparison": {"left": "$a", "operator": ">=", "right": 1}},
            {"comparison": {"left": "$b", "operator": "=", "right": 0}},
        ]},
        "provenance": {"user_quote": "Start after zero or end at zero."},
    }]
    result = render(membership, model=model)
    assert (result.exit_code, result.reason, result.files) == (2, "guarded-disjunction-unsupported", {})
    malformed = {"left": {"fn": "neg", "args": []}, "operator": "=", "right": 1}
    result = render([malformed], model=model)
    assert (result.exit_code, result.reason, result.files) == (3, "input-invalid", {})


def test_fixed_integer_inputs_control_interval_checks(tmp_path):
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    model.update(version=4, model_id="urn:examples:spans@1")
    reference = json.loads((FIXTURE / "base.pop.json").read_bytes())
    reference["population"]["model_id"] = model["model_id"]
    candidate = {"population": {**reference["population"], "covers": []}, "facts": {}}

    def from_reference():
        raw = json.dumps(reference).encode()
        model["reference_populations"] = [{
            "id": "spans", "path": "references/times.pop.json",
            "sha256": sha256(raw).hexdigest(), "fact_types": ["item_spans"],
        }]
        return render(model=model, pop=candidate, reference_inputs=(("spans", raw),))

    assert_verified(from_reference(), tmp_path / "fixed")
    reference["facts"]["item_spans"][0].update(start=-1, end=2**63 - 1)
    result = from_reference()
    assert (result.exit_code, result.reason, result.files) == (2, "fragment-unsupported", {})
    reference["facts"]["item_spans"] = []
    assert_verified(from_reference(), tmp_path / "empty")


def test_integer_bounds_and_refusal():
    def fn(name, *args):
        return {"fn": name, "args": list(args)}

    for expr in (fn("neg", -(2**63)), fn("abs", -(2**63)),
                 fn("sub", fn("add", 2**63 - 1, 1), 1),
                 fn("mul", "$a", 2), fn("mod", "$a", 3), 2**63):
        result = render([{"left": expr, "operator": ">=", "right": "$a"}])
        assert (result.exit_code, result.reason) == (2, "fragment-unsupported")
    for value in (-(2**63), 2**63 - 1):
        assert render([{"left": "$a", "operator": ">=", "right": value}]).exit_code == 0


def test_witness_refuses_filter_before_executable_lookup(tmp_path):
    from gnd.export.souffle_runtime import native_witness

    bundle = tmp_path / "plain"
    assert_verified(render([{"left": "$b", "operator": ">=", "right": "$a"}]), bundle)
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


def test_join_uses_all_positive_column_ranges_in_either_order():
    from copy import deepcopy

    model = YAML(typ="safe").load((FIXTURE / "model.orm.yaml").read_bytes())
    pop = json.loads((FIXTURE / "base.pop.json").read_bytes())
    wide = deepcopy(model["fact_types"][0])
    wide["id"] = "wide_span"
    model["fact_types"].append(wide)
    pop["population"]["covers"].append("wide_span")
    pop["facts"]["wide_span"] = [*pop["facts"]["item_spans"],
                                 {"item": "x", "start": 0, "end": 10**20}]
    rule = model["fact_types"][1]["derivation_rule"]
    atom = deepcopy(rule["body"][0])
    atom["fact_type"] = "wide_span"
    rule["body"].append(atom)
    for _ in range(2):
        result = render(model=model, pop=pop)
        assert (result.exit_code, result.reason) == (2, "fragment-unsupported")
        rule["body"].reverse()


@pytest.mark.derivation_oracle
def test_native_multiclause_filters_keep_conjunctions_and_shared_bindings(tmp_path):
    from copy import deepcopy

    from gnd.export.souffle_runtime import run_souffle

    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    derived = model["fact_types"][1]
    derived["id"] = "selected_window"
    ordered = derived["derivation_rule"]
    ordered["where"] = [
        {"left": -2, "operator": "<", "right": "$a"},
        {"left": {"fn": "add", "args": ["$a", 8]}, "operator": "<=", "right": "$b"},
    ]
    same = deepcopy(ordered)
    same["body"][0]["bind"]["end"] = "$a"
    same["where"] = [{"left": "$a", "operator": "=", "right": -2}]
    derived["derivation_rule"] = {"clauses": [ordered, same]}
    pop = json.loads((FIXTURE / "base.pop.json").read_bytes())
    pop["facts"]["item_spans"] = [
        {"item": "a", "start": 2, "end": 10},
        {"item": "b", "start": 2, "end": 9},
        {"item": "c", "start": -2, "end": 10},
        {"item": "d", "start": -2, "end": -2},
    ]
    bundle = tmp_path / "windows"
    assert_verified(render(model=model, pop=pop), bundle)
    result = run_souffle(bundle)
    assert result["exit_code"] == 0, result["reason"]
    assert result["extensions"] == {
        "selected_window": [[{"primitive": "String", "value": item}] for item in ("a", "d")]
    }


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("operator", ["=", "!=", "<", "<=", ">", ">="])
@pytest.mark.parametrize("operator_term", ["sub", "add", "abs", "neg"])
def test_native_integer_operator_matrix(tmp_path, operator, operator_term):
    from test_public_derivation_parity_tools import _souffle_extensions

    from gnd.extensions import exact_extension_envelope
    from gnd.model import load_model
    from gnd.population import load_population

    model = YAML(typ="safe").load((FIXTURE / "model.orm.yaml").read_bytes())
    rule = model["fact_types"][1]["derivation_rule"]
    if operator_term in {"abs", "neg"}:
        # Shared operands on both sides exercise native equality grounding.
        left = {"fn": operator_term, "args": [{"fn": operator_term, "args": ["$b"]}]}
    else:
        left = {"fn": operator_term, "args": ["$b", "$a"]}
    rule["where"] = [{"left": left, "operator": operator, "right": "$b"}]
    path = tmp_path / "model.orm.json"
    path.write_text(json.dumps(model))
    m = load_model(path)
    pop = load_population(FIXTURE / "base.pop.json", model=m)
    native = _souffle_extensions(m, pop, "souffle")
    exact = exact_extension_envelope(m, pop)
    assert exact["unavailable"] == {}
    assert {k: [list(row) for row in rows] for k, rows in native.items()} == exact["relations"]


def test_nested_abs_has_bounded_native_expression_size():
    term = "$b"
    for _ in range(20):
        term = {"fn": "abs", "args": [term]}
    result = render([{"left": term, "operator": "=", "right": "$b"}])
    assert result.exit_code == 0
    # The input column is nonnegative, so all twenty abs calls are identities.
    assert b"max(" not in result.files["program.dl"]


def test_legacy_bundle_bytes_still_verify():
    golden = FIXTURE.parent / "v71" / "phase6" / "dispatch" / "golden"
    assert verify_souffle_bundle(golden).exit_code == 0


def mixed_sign_population():
    pop = json.loads((FIXTURE / "base.pop.json").read_bytes())
    pop["facts"]["item_spans"][0]["start"] = -9
    pop["facts"]["item_spans"][1]["start"] = 10
    return pop


def folded_distance(levels):
    term = "$a"
    for _ in range(levels):
        term = {"fn": "abs", "args": [{"fn": "sub", "args": [term, 1]}]}
    return term


def test_native_compilation_work_is_bounded_before_emission():
    from time import monotonic

    # Probe both constraints together as well as equality's two ordered bounds.
    term = folded_distance(7)
    comparisons = [{"left": term, "operator": op, "right": "$a"} for op in (">=", "<=")]
    many = [{"left": {"fn": "sub", "args": ["$b", "$a"]}, "operator": ">=",
             "right": -100 - i} for i in range(1500)]
    for predicates in (comparisons, [dict(comparisons[0], operator="=")], many):
        start = monotonic()
        result = render(predicates, pop=mixed_sign_population())
        assert (result.exit_code, result.reason, result.files) == (4, "work-limit", {})
        assert monotonic() - start < 5


@pytest.mark.derivation_oracle
def test_mixed_sign_absolute_values_execute_on_both_sides(tmp_path):
    from gnd.export.souffle_runtime import run_souffle

    exported = render([{"left": folded_distance(2), "operator": "=", "right": 9}],
                      pop=mixed_sign_population())
    assert exported.exit_code == 0 and b"max(" in exported.files["program.dl"]
    bundle = tmp_path / "bundle"
    assert write_souffle_bundle(exported, bundle, raw=True).exit_code == 0
    result = run_souffle(bundle)
    assert result["exit_code"] == 0
    # abs(abs(-9 - 1) - 1) = 9, abs(abs(10 - 1) - 1) = 8.
    assert result["extensions"] == {"item_is_long": [[{"primitive": "String", "value": "a"}]]}


@pytest.mark.parametrize(("name", "right_nested"), [("add", False), ("sub", False), ("neg", False), ("sub", True)])
def test_deep_arithmetic_budget_is_independent_of_function(name, right_nested):
    term = "$a"
    for _ in range(24):
        args = [term] if name == "neg" else ([1, term] if right_nested else [term, 1])
        term = {"fn": name, "args": args}
    for comparisons in ([{"left": term, "operator": "=", "right": 5}],
                        [{"left": term, "operator": op, "right": 5} for op in ("<=", ">=")]):
        result = render(comparisons)
        assert (result.exit_code, result.reason) == (4, "work-limit")


def test_native_equality_pays_for_both_ordered_bounds():
    from dataclasses import replace

    from gnd.export.souffle_types import DEFAULT_LIMITS

    bound = {"left": "$a", "operator": ">=", "right": "$b"}
    one = render([bound])
    assert one.exit_code == 0
    budget = replace(DEFAULT_LIMITS, emission_visits=one.counts["emission_visits"])
    assert render([bound], limits=budget).exit_code == 0
    equality = render([dict(bound, operator="=")], limits=budget)
    assert (equality.exit_code, equality.reason) == (4, "work-limit")


def test_recursive_clause_expansion_consumes_budget_before_native_execution():
    from copy import deepcopy

    model = YAML(typ="safe").load((FIXTURE / "model.orm.yaml").read_bytes())
    fact = deepcopy(model["fact_types"][0])
    fact.update(id="reach", derivation="derived", storage="computed")
    head = {"item": "$i", "start": "$a", "end": "$b"}
    seed = {"fact_type": "item_spans", "bind": head}
    body = [seed, *[{"fact_type": "reach", "bind": {
        "item": "$i", "start": f"$x{i}", "end": f"$y{i}"}} for i in range(64)]]
    where = [{"left": "$a", "operator": op, "right": sign * (100 + i)}
             for op, sign in (("<=", 1), (">=", -1)) for i in range(160)]
    fact["derivation_rule"] = {"clauses": [
        {"body": [seed], "head": head}, {"body": body, "where": where, "head": head}]}
    model["fact_types"].append(fact)
    result = render(model=model, pop=mixed_sign_population())
    assert (result.exit_code, result.reason) == (4, "work-limit")
    del body[1:]
    assert render(model=model, pop=mixed_sign_population()).exit_code == 0
