"""Deterministic input documents for the frozen derivation controls.

These constructors encode rules and facts only. Expected rows live in the
read-only corpus, so a changed evaluator cannot rewrite its own oracle.
"""

from __future__ import annotations


def _object(identifier, primitive):
    return {"id": identifier, "name": identifier.title(), "kind": "value", "primitive": primitive}


def _fact(identifier, roles, rule=None, derivation="derived"):
    labels = {"subject": "Subject", "sample": "Sample", "proof": "Proof",
              "number": "Number", "count": "Count", "ratio": "Ratio",
              "decimal_number": "DecimalNumber",
              "float_number": "FloatNumber"}
    fact = {
        "id": identifier,
        "reading": " ".join("{" + labels[object_type] + "}" for _, object_type in roles),
        "roles": [{"role_name": name, "object_type": object_type} for name, object_type in roles],
    }
    if rule is not None:
        fact.update(derivation=derivation, derivation_rule=rule)
    return fact


def _atom(fact_type, **bindings):
    return {"fact_type": fact_type, "bind": bindings}


def _aggregate_case(case_id):
    domain = _atom("subject_base", subject="$subject")
    body = [_atom("proof_base", subject="$subject", sample="$sample", proof="$proof"),
            _atom("measure_base", sample="$sample", number="$number")]
    if case_id in {"count", "sum", "min", "max", "avg"}:
        body = [_atom("rational_base", subject="$subject", ratio="$number")] if case_id == "avg" else [
            _atom("single_base", subject="$subject", number="$number")]
    function = case_id if case_id in {"count", "sum", "min", "max", "avg"} else "count"
    aggregate = {"fn": function, "of": "$number", "over": ["$sample", "$number"]
                 if case_id not in {"count", "sum", "min", "max", "avg"} else ["$number"],
                 "as": "$result"}
    if case_id in {"two-sample", "domain-zero", "missing"}:
        aggregate["domain"] = domain
    head_type = "ratio" if function == "avg" else "count"
    rule = {"body": body, "aggregate": aggregate,
            "head": {"subject": "$subject", "result": "$result"}}
    if case_id in {"two-sample", "join-negative", "uncovered-negative", "empty"}:
        rule["where"] = [{"left": "$result", "operator": "=", "right": 2}]
    if case_id in {"join-negative", "uncovered-negative", "empty"}:
        rule["negate"] = [_atom("excluded_base", subject="$subject")]
        if case_id == "empty":
            rule["body"] = [_atom("empty_base", subject="$subject"), *body]
    facts = [
        _fact("subject_base", [("subject", "subject")]),
        _fact("proof_base", [("subject", "subject"), ("sample", "sample"), ("proof", "proof")]),
        _fact("measure_base", [("sample", "sample"), ("number", "number")]),
        _fact("single_base", [("subject", "subject"), ("number", "number")]),
        _fact("rational_base", [("subject", "subject"), ("ratio", "ratio")]),
        _fact("excluded_base", [("subject", "subject")]),
        _fact("empty_base", [("subject", "subject")]),
        _fact("result", [("subject", "subject"), ("result", head_type)], rule),
    ]
    if case_id in {"count", "sum", "min", "max", "avg"}:
        population = (
            {"rational_base": [{"subject": "a", "ratio": "2/1"},
                               {"subject": "a", "ratio": "4/1"}]}
            if case_id == "avg" else
            {"single_base": [{"subject": "a", "number": 2},
                             {"subject": "a", "number": 4}]}
        )
    else:
        population = {
            "subject_base": [{"subject": "a"}, {"subject": "b"}],
            "proof_base": [
                {"subject": "a", "sample": "x", "proof": "p1"},
                {"subject": "a", "sample": "x", "proof": "p2"},
                {"subject": "a", "sample": "y", "proof": "p3"},
            ],
            "measure_base": [{"sample": "x", "number": 2}, {"sample": "y", "number": 2}],
        }
        if case_id in {"join-negative", "uncovered-negative", "empty"}:
            population["excluded_base"] = [{"subject": "b"}]
        if case_id == "join-negative":
            population["proof_base"].append(
                {"subject": "b", "sample": "z", "proof": "p4"})
            population["proof_base"].append(
                {"subject": "b", "sample": "w", "proof": "p5"})
            population["measure_base"].extend([
                {"sample": "z", "number": 2}, {"sample": "w", "number": 2}])
        if case_id == "empty":
            population["empty_base"] = []
        if case_id == "missing":
            del population["measure_base"]
        if case_id == "uncovered-negative":
            del population["excluded_base"]
    return facts, population


def _simple_case(case_id):
    base = _fact("seed", [("subject", "subject")])
    result_roles = [("subject", "subject")]
    rule = {"body": [_atom("seed", subject="$subject")],
            "head": {"subject": "$subject"}}
    facts = [base]
    population = {"seed": [{"subject": "a"}]}
    derivation = "derived"
    if case_id == "union-repeat":
        facts = [_fact("pair", [("left", "subject"), ("right", "subject")])]
        same = {"body": [_atom("pair", left="$subject", right="$subject")]}
        reverse = {"body": [_atom("pair", left="$other", right="$subject")]}
        rule = {"clauses": [same, reverse],
                "head": {"subject": "$subject"}}
        population = {"pair": [{"left": "b", "right": "a"}]}
    elif case_id == "recursive":
        facts = [_fact("edge", [("left", "subject"), ("right", "subject")])]
        result_roles = [("left", "subject"), ("right", "subject")]
        rule = {
            "clauses": [
                {"body": [_atom("edge", left="$x", right="$y")]},
                {"body": [_atom("result", left="$x", right="$z"),
                          _atom("edge", left="$z", right="$y")]},
            ],
            "head": {"left": "$x", "right": "$y"},
        }
        population = {"edge": [{"left": "a", "right": "b"},
                               {"left": "b", "right": "c"}]}
    elif case_id == "semi":
        derivation = "semiderived"
        population["result"] = [{"subject": "b"}]
    elif case_id == "opaque":
        population["seed"] = [{"subject": {"$opaque": "String"}}]
    elif case_id == "unstratified":
        rule["negate"] = [_atom("result", subject="$subject")]
    return [*facts, _fact("result", result_roles, rule, derivation)], population


def _term_case(case_id):
    rule = {
        "body": [_atom("input_base", subject="$subject", number="$number",
                       count="$count")],
        "head": {
            "subject": "$subject",
            "result": {"fn": "round", "args": [
                {"fn": "div", "args": ["$number", "$count"]}, 2]}
            if case_id == "div-zero"
            else {"fn": "mul", "args": ["$number", {"fn": "mul",
                   "args": ["$number", {"fn": "mul", "args": ["$number",
                   {"fn": "mul", "args": ["$number", "$count"]}]}]}]},
        },
    }
    rows = [
        {"subject": "good", "number": 2, "count": 1},
        {"subject": "bad", "number": 2, "count": 0}
        if case_id == "div-zero"
        else {"subject": "bad", "number": 10**300, "count": 10**300},
    ]
    if case_id == "wide":
        rows = [{"subject": "good", "number": "2", "count": "1"},
                {"subject": "bad", "number": "1" + "0" * 500,
                 "count": "1" + "0" * 500}]
    number_type = "decimal_number" if case_id == "wide" else "number"
    count_type = "decimal_number" if case_id == "wide" else "count"
    result_type = "decimal_number" if case_id == "wide" else "float_number"
    return [
        _fact("input_base", [("subject", "subject"), ("number", number_type),
                             ("count", count_type)]),
        _fact("result", [("subject", "subject"), ("result", result_type)], rule),
    ], {"input_base": rows}


def documents(case_id):
    """Return independent model/population JSON-ready documents and head ID."""
    if case_id in {"two-sample", "domain-zero", "missing", "join-negative",
                   "uncovered-negative", "empty", "count", "sum", "min", "max", "avg"}:
        facts, rows = _aggregate_case(case_id)
    elif case_id in {"union-repeat", "recursive", "semi", "opaque", "unstratified"}:
        facts, rows = _simple_case(case_id)
    elif case_id in {"div-zero", "wide"}:
        facts, rows = _term_case(case_id)
    else:
        raise ValueError("unknown case ID")
    model_id = "derivation-backend-" + case_id
    model = {
        "version": 2,
        "model_id": model_id,
        "object_types": [_object("subject", "String"), _object("sample", "String"),
                         _object("proof", "String"), _object("number", "Integer"),
                         _object("count", "Integer"), _object("ratio", "Rational"),
                         _object("float_number", "Float"),
                         _object("decimal_number", "Decimal")],
        "fact_types": facts,
    }
    population = {
        "format_version": 2,
        "population": {"model": "model.orm.json", "model_id": model_id,
                       "source": "fixture", "covers": list(rows)},
        "facts": rows,
    }
    return model, population, "result"
