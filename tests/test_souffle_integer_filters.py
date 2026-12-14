"""Offline export checks and opt-in native regressions for issue 417."""
import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

import pytest
from ruamel.yaml import YAML
from support.v71_souffle_cases import load, source, write

from gnd import api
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


def fixed_spans():
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    model.update(version=4, model_id="urn:examples:spans@1")
    reference = json.loads((FIXTURE / "base.pop.json").read_bytes())
    reference["population"]["model_id"] = model["model_id"]
    candidate = {"population": {**reference["population"], "covers": []}, "facts": {}}

    return model, reference, candidate


def bind_spans(model, raw):
    model["reference_populations"] = [{
        "id": "spans", "path": "references/times.pop.json",
        "sha256": sha256(raw).hexdigest(), "fact_types": ["item_spans"],
    }]


def test_fixed_integer_inputs_control_interval_checks(tmp_path):
    model, reference, candidate = fixed_spans()

    def from_reference():
        raw = json.dumps(reference).encode()
        bind_spans(model, raw)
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


def publish(bundle, model_path, pop_path):
    result = api.export_souffle(model_path, pop_path, reference_root=model_path.parent,
                                out=bundle, raw=True)
    assert result["exit_code"] == 0, result
    assert api.verify_souffle(bundle)["exit_code"] == 0


def native_parity(bundle, model_path, pop_path):
    """Compare public results with GND on the same candidate and any fixed inputs."""
    from test_public_derivation_parity_corpus import _oracle_identity_token

    from gnd.extensions import exact_extension_envelope
    from gnd.model import bind_population, bind_references, load_model
    from gnd.population import load_population
    from gnd.witness.io import roster

    publish(bundle, model_path, pop_path)
    native = api.run_souffle(bundle, raw=True)
    assert native["exit_code"] == 0, native
    tool = native["tool"]
    assert (tool["version"], tool["word_size"], tool["native_exit"]) == ("2.5", 64, 0)
    assert tool["path"] and tool["sha256"]

    model = load_model(model_path)
    pop = load_population(pop_path, model=model)
    if model.reference_populations:
        refs = bind_references(model, root=model_path.parent)
        pop = bind_population(model, pop, references=refs).combined
    expected = exact_extension_envelope(model, pop)
    assert expected["unavailable"] == {}
    roles = roster(model)
    extensions = native["extensions"]
    assert extensions.keys() == expected["relations"].keys()
    for name, rows in extensions.items():
        primitives = [primitive for _, primitive in roles[name]]
        actual = []
        for row in rows:
            assert [cell["primitive"] for cell in row] == primitives
            actual.append([_oracle_identity_token(c["value"], c["primitive"]) for c in row])
        assert sorted(actual) == expected["relations"][name], name
    return extensions


def check_spans(root, model, pop):
    model_path, pop_path = root / "model.orm.json", root / "base.pop.json"
    write(model_path, model)
    write(pop_path, pop)
    return native_parity(root / "bundle", model_path, pop_path)


def values(rows):
    return sorted(tuple(c["value"] for c in row) for row in rows)


@pytest.mark.derivation_oracle
def test_native_issue_duration_and_order(tmp_path):
    model_path, pop_path = FIXTURE / "model.orm.yaml", FIXTURE / "base.pop.json"
    duration = native_parity(tmp_path / "duration", model_path, pop_path)
    assert values(duration["item_is_long"]) == [("a",)]
    model = YAML(typ="safe").load(model_path)
    model["fact_types"][1]["derivation_rule"]["where"] = [
        {"left": "$b", "operator": ">=", "right": "$a"}
    ]
    pop = load(pop_path)
    ordered = check_spans(tmp_path / "ordered", model, pop)
    assert values(ordered["item_is_long"]) == [("a",), ("b",)]
    pop["facts"]["item_spans"].extend([
        {"item": "reverse", "start": 10, "end": 2},
        {"item": "equal", "start": -7, "end": -7},
        {"item": "forward", "start": 2, "end": 10},
    ])
    ordered = check_spans(tmp_path / "control", model, pop)
    assert values(ordered["item_is_long"]) == [("a",), ("b",), ("equal",), ("forward",)]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize(("operand", "endpoint", "item"), [
    ("$a", -(2**63), "min"), ("$b", 2**63 - 1, "max"),
])
def test_native_signed_endpoints(tmp_path, operand, endpoint, item):
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    model["fact_types"][1]["derivation_rule"]["where"] = [
        {"left": endpoint, "operator": "=", "right": operand}
    ]
    pop = load(FIXTURE / "base.pop.json")
    pop["facts"]["item_spans"] = [
        {"item": "min", "start": -(2**63), "end": 0},
        {"item": "max", "start": 0, "end": 2**63 - 1},
    ]
    assert values(check_spans(tmp_path, model, pop)["item_is_long"]) == [(item,)]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("empty", [False, True])
def test_native_fixed_integer_input(tmp_path, empty):
    model, reference, candidate = fixed_spans()
    if empty:
        reference["facts"]["item_spans"] = []
    path = tmp_path / "references/times.pop.json"
    write(path, reference)
    bind_spans(model, path.read_bytes())
    result = check_spans(tmp_path, model, candidate)
    assert values(result["item_is_long"]) == ([] if empty else [("a",)])


@pytest.mark.derivation_oracle
def test_native_multiclause_filters_keep_conjunctions_and_shared_bindings(tmp_path):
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
    assert values(check_spans(tmp_path, model, pop)["selected_window"]) == [("a",), ("d",)]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("operator", ["=", "!=", "<", "<=", ">", ">="])
@pytest.mark.parametrize("operator_term", ["sub", "add", "abs", "neg"])
@pytest.mark.parametrize("shared", [True, False], ids=["shared", "varied"])
def test_native_integer_operator_matrix(tmp_path, operator, operator_term, shared):
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    rule = model["fact_types"][1]["derivation_rule"]
    pop = load(FIXTURE / "base.pop.json")
    if operator_term in {"abs", "neg"}:
        left = {"fn": operator_term, "args": ["$b"]}
        if shared:
            left = {"fn": operator_term, "args": [left]}
    else:
        left = {"fn": operator_term, "args": ["$b", "$a"]}
    rule["where"] = [{"left": left, "operator": operator, "right": "$b" if shared else "$a"}]
    if not shared:
        # For each function exercise <, = and >, including negative operands.
        pop["facts"]["item_spans"] = [
            {"item": str(i), "start": a, "end": b}
            for i, (a, b) in enumerate([(0, 0), (2, 10), (10, 2), (2, -10), (-9, -10)])
        ]
    rows = check_spans(tmp_path, model, pop)["item_is_long"]
    if not shared:
        assert 0 < len(rows) < len(pop["facts"]["item_spans"])
        if operator_term == "sub":
            # end - start is 0, 8, -8, -12, -1. Compare each with its own start.
            expected = {
                "=": ["0"], "!=": ["1", "2", "3", "4"],
                "<": ["2", "3"], "<=": ["0", "2", "3"],
                ">": ["1", "4"], ">=": ["0", "1", "4"],
            }
            assert values(rows) == [(item,) for item in expected[operator]]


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
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    model["fact_types"][1]["derivation_rule"]["where"] = [
        {"left": folded_distance(2), "operator": "=", "right": 9}
    ]
    result = check_spans(tmp_path, model, mixed_sign_population())
    assert b"max(" in (tmp_path / "bundle/program.dl").read_bytes()
    # abs(abs(-9 - 1) - 1) = 9, abs(abs(10 - 1) - 1) = 8.
    assert values(result["item_is_long"]) == [("a",)]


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


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("counts_first", [False, True])
def test_native_filtered_recursion_and_downstream_rules(tmp_path, counts_first):
    base = source("dispatch", "count", tmp_path)
    path = base / "model.orm.json"
    model = load(path)
    facts = {fact["id"]: fact for fact in model["fact_types"]}
    legs = base / "references/links.pop.json"
    fixed = load(legs)
    # A and C can extend a route. B and E have only one outgoing leg.
    fixed["facts"]["dispatch_leg"] = [
        {"source": start, "target": end}
        for start, end in [("A", "B"), ("A", "C"), ("B", "C"), ("C", "A"), ("C", "D"), ("E", "F")]
    ]
    write(legs, fixed)
    model["reference_populations"][0]["sha256"] = sha256(legs.read_bytes()).hexdigest()
    candidate = base / "candidate.pop.json"
    pop = load(candidate)
    # A cannot reach F either, but the join on small_count excludes its request.
    pop["facts"]["dispatch_request"] = [
        {"source": start, "target": end}
        for start, end in [("A", "D"), ("A", "F"), ("B", "D"), ("B", "C"), ("E", "D"), ("E", "F")]
    ]
    write(candidate, pop)

    counts = {"source": "$x", "count": "$n"}
    pair = {"source": "$x", "target": "$y"}
    reach = facts["dispatch_reachable"]
    step = reach["derivation_rule"]["clauses"][1]
    step["body"].append({"fact_type": "dispatch_count", "bind": counts})
    if counts_first:
        step["body"].reverse()
    step["where"] = [{"left": "$n", "operator": ">=", "right": 2}]

    count = facts["dispatch_count"]
    copied = dict(count, id="copied_count", derivation_rule={
        "body": [{"fact_type": count["id"], "bind": counts}], "head": counts,
    })
    small = dict(count, id="small_count", derivation_rule={
        "body": [{"fact_type": copied["id"], "bind": counts}], "head": counts,
        "where": [{"left": "$n", "operator": "<", "right": 2}],
    })
    reachable = {"fact_type": reach["id"], "bind": pair}
    totals = dict(count, id="total_reachable", derivation_rule={
        **count["derivation_rule"], "body": [reachable],
    })
    missed = dict(reach, id="missed_request", derivation_rule={
        "body": [{"fact_type": "dispatch_request", "bind": pair},
                 {"fact_type": small["id"], "bind": counts}],
        "negate": [reachable], "head": pair,
    })
    model["fact_types"].extend([copied, small, totals, missed])
    write(path, model)
    result = native_parity(tmp_path / "bundle", path, candidate)
    assert values(result["small_count"]) == [("B", 1), ("E", 1)]
    assert values(result["total_reachable"]) == [("A", 4), ("B", 1), ("C", 4), ("E", 1)]
    assert values(result["missed_request"]) == [("B", "D"), ("E", "D")]


def test_rehashed_filter_change_fails_before_execution(tmp_path):
    bundle = tmp_path / "bundle"
    publish(bundle, FIXTURE / "model.orm.yaml", FIXTURE / "base.pop.json")
    # Swap in a valid program with different semantics, then repair its file record.
    changed = render([{"left": "$b", "operator": ">=", "right": "$a"}])
    program = changed.files["program.dl"]
    assert (bundle / "program.dl").read_bytes() != program
    (bundle / "program.dl").write_bytes(program)
    manifest = load(bundle / "manifest.json")
    entry = next(f for f in manifest["files"] if f["path"] == "program.dl")
    entry.update(bytes=len(program), sha256=sha256(program).hexdigest())
    write(bundle / "manifest.json", manifest)
    for result in (api.verify_souffle(bundle),
                   api.run_souffle(bundle, executable=str(tmp_path / "absent"))):
        assert (result["exit_code"], result["reason"]) == (3, "input-invalid")


@pytest.mark.derivation_oracle
def test_native_cli_disclosure(tmp_path, monkeypatch):
    from support.cli_runner import run_main

    monkeypatch.delenv("GND_DISCLOSURE", raising=False)
    bundle = tmp_path / "bundle"
    publish(bundle, FIXTURE / "model.orm.yaml", FIXTURE / "base.pop.json")
    args = ["export", "souffle-run", str(bundle), "--json"]
    default = run_main(args)
    raw = run_main([*args, "--raw"])
    assert default.returncode == raw.returncode == 0
    redacted, disclosed = json.loads(default.stdout), json.loads(raw.stdout)
    assert values(disclosed["extensions"]["item_is_long"]) == [("a",)]
    assert redacted["extensions"] is None
    for key in ("path", "sha256"):
        assert disclosed["tool"][key] and redacted["tool"][key] is None


@pytest.fixture
def witness_cases(tmp_path):
    model = YAML(typ="safe").load(FIXTURE / "model.orm.yaml")
    filtered = model["fact_types"][1]
    rule = filtered["derivation_rule"]
    positive = dict(filtered, id="known_item",
                    derivation_rule={"body": rule["body"], "head": rule["head"]})
    rule["where"] = [{"left": "$b", "operator": ">=", "right": "$a"}]
    copied = dict(filtered, id="copied_item", derivation_rule={
        "body": [{"fact_type": filtered["id"], "bind": rule["head"]}], "head": rule["head"],
    })
    model["fact_types"].extend([positive, copied])
    path = tmp_path / "model.orm.json"
    write(path, model)
    requests = {}
    for fact in (filtered, positive, copied):
        name = fact["id"]
        requests[name] = tmp_path / f"{name}.json"
        write(requests[name], {"version": 1, "targets": [
            {"fact_type": name, "tuple": [{"primitive": "String", "value": "a"}]}
        ]})
    return path, requests


def test_public_witness_refuses_filtered_dependencies(tmp_path, witness_cases):
    path, requests = witness_cases
    bundle = tmp_path / "bundle"
    publish(bundle, path, FIXTURE / "base.pop.json")
    for name in ("item_is_long", "copied_item"):
        out = tmp_path / "proof.json"
        result = api.souffle_witness(bundle, requests[name], executable=str(tmp_path / "absent"),
                                     raw=True, out=out)
        assert (result["exit_code"], result["reason"]) == (2, "fragment-unsupported")
        assert result["certificate"] is None and not out.exists()


@pytest.mark.derivation_oracle
def test_native_unrelated_witness_replays(tmp_path, witness_cases):
    path, requests = witness_cases
    bundle, proof = tmp_path / "bundle", tmp_path / "proof.json"
    pop = FIXTURE / "base.pop.json"
    native_parity(bundle, path, pop)
    result = api.souffle_witness(bundle, requests["known_item"], raw=True, out=proof)
    assert result["exit_code"] == 0, result
    assert result["results"][0]["status"] == "proved"
    assert api.replay(path, pop, proof)["exit_code"] == 0
