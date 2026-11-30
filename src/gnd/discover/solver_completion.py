"""Complete GND-generated fee hypotheses and lower each branch to an ordinary rule."""

import hashlib
import json
from contextlib import contextmanager
from itertools import combinations

from gnd.discover.candidates import Candidate
from gnd.discover.support import EXAMPLES_MAX, Subjects


class SolverUnavailable(ValueError):
    """An explicitly requested optional backend cannot run."""


@contextmanager
def backend_api(name, backend):
    """Translate binding failures within a solver operation; preserve resource stops."""
    errors = (AttributeError, TypeError, ValueError, ImportError, OSError)
    native_error = getattr(backend, "Z3Exception", None)
    if name == "z3" and isinstance(native_error, type) and issubclass(native_error, Exception):
        errors += (native_error,)
    try:
        yield
    except (MemoryError, TimeoutError):
        raise
    except errors as error:
        raise SolverUnavailable(
            f"The {name} backend API is incompatible. Install get-nick-done[solvers]."
        ) from error


def engine(name):
    try:
        if name == "z3":
            import z3 as backend
        elif name == "sat":
            from pysat.solvers import Minisat22 as backend
        else:
            raise SolverUnavailable("Select sat or z3.")
    except (ImportError, OSError) as error:
        raise SolverUnavailable(f"Cannot load {name}. Install get-nick-done[solvers].") from error

    # An explicit selection must also be usable when no templates are generated.
    with backend_api(name, backend):
        if name == "z3":
            backend.Solver()
        else:
            with backend(bootstrap_with=[]):
                pass
    return backend


def _sat(engine, rows, choices, bounds):
    variables = list(range(1, len(choices) + 1))
    clauses = [variables] + [[-a, -b] for a, b in combinations(variables, 2)]
    fee_bits = [len(variables) + bit + 1 for bit in range(bounds[1].bit_length())]
    for var, (index, value) in zip(variables, choices, strict=True):
        residuals, has_inactive = set(), False
        for delta, guards in rows:
            if guards[index] != value:
                has_inactive = True
                if delta:
                    clauses.append([-var])
                    break
            elif not bounds[0] <= delta <= bounds[1]:
                clauses.append([-var])
                break
            elif delta not in residuals and len(residuals) < 2:
                # Two distinct active residuals suffice to force conflicting bits.
                # SAT, including the choice shared across every row, establishes consistency.
                residuals.add(delta)
                for pos, bit in enumerate(fee_bits):
                    clauses.append([-var, bit if delta & (1 << pos) else -bit])
        if not residuals or not has_inactive:
            clauses.append([-var])
    answers = []
    with engine(bootstrap_with=clauses) as solver:
        while solver.solve():
            model = set(solver.get_model())
            chosen = next(v for v in variables if v in model)
            fee = sum(1 << i for i, bit in enumerate(fee_bits) if bit in model)
            answers.append((chosen - 1, fee))
            solver.add_clause([-chosen])
    return answers


def _smt(z3, rows, choices, bounds):
    solver = z3.Solver()
    solver.set(timeout=5000)
    choice, fee = z3.Ints("predicate fee")
    solver.add(choice >= 0, choice < len(choices), fee >= bounds[0], fee <= bounds[1])
    active, inactive = set(), set()
    for residual, guards in set(rows):
        fired = []
        for i, (j, literal) in enumerate(choices):
            if guards[j] == literal:
                active.add(i)
                fired.append(choice == i)
            else:
                inactive.add(i)
        solver.add(z3.If(z3.Or(*fired) if fired else z3.BoolVal(False), fee, 0) == residual)
    for i in range(len(choices)):
        if i not in active or i not in inactive:
            solver.add(choice != i)
    answers = []
    while True:
        status = solver.check()
        if status == z3.unsat:
            return answers
        if status != z3.sat:
            return None
        model = solver.model()
        chosen = model.eval(choice).as_long()
        answers.append((chosen, model.eval(fee).as_long()))
        solver.add(choice != chosen)


def complete(name, backend, selection, result, templates):
    work = sum(len(result.bindings) * len(t["predicates"]) for t in templates)
    if work > 1_000_000:
        return {"status": "incomplete", "reason": "completion-work-limit", "alternatives": []}
    survivors = []
    for template in templates:
        base = selection.predictors.index(template["base"][1])
        rows = [(target - values[base], guards) for values, target, guards in result.bindings]
        predicates = template["predicates"]
        choices = [(selection.guards.index(p["role"]), p["equals"]) for p in predicates]
        solve = _smt if name == "z3" else _sat
        with backend_api(name, backend):
            fits = solve(backend, rows, choices, template["fee_domain"])
        if fits is None:
            return {"status": "incomplete", "alternatives": []}
        for i, fee in sorted(fits):
            index, literal = choices[i]
            support = sum(guards[index] == literal for _, guards in rows)
            survivors.append(
                {
                    "base": selection.predictors[base],
                    **predicates[i],
                    "fee": fee,
                    "active_support": support,
                    "inactive_support": len(rows) - support,
                }
            )
    status = "no-fit" if not survivors else "unique" if len(survivors) == 1 else "ambiguous"
    return {"status": status, "alternatives": survivors}


def branch_rules(view, s, fit):
    for active in (True, False):
        left = {r.name: f"$left{i}" for i, r in enumerate(view.roles[s.left])}
        right = {r.name: f"$right{i}" for i, r in enumerate(view.roles[s.right])}
        left.update({s.left_key: "$k", s.target: "$target"})
        right.update({s.right_key: "$k", fit["base"]: "$base"})
        literal = fit["equals"]
        rule = {
            "type": "guarded",
            "antecedent": [
                {"fact_type": s.left, "bind": left},
                {"fact_type": s.right, "bind": right},
            ],
        }
        if type(literal) is bool:
            right[fit["role"]] = literal if active else not literal
        else:
            right[fit["role"]] = "$guard"
            rule["where"] = [
                {"operator": "in" if active else "not in", "left": "$guard", "right": [literal]}
            ]
        amount = {"fn": "add", "args": ["$base", fit["fee"]]} if active else "$base"
        rule["consequent"] = {"comparison": {"operator": "=", "left": "$target", "right": amount}}
        identity = [
            s.left,
            s.left_key,
            s.target,
            s.right,
            s.right_key,
            fit["base"],
            fit["role"],
            literal,
            active,
            fit["fee"] if active else 0,
        ]
        rule["id"] = (
            "njc_"
            + hashlib.sha256(json.dumps(identity, ensure_ascii=False).encode()).hexdigest()[:24]
        )
        yield active, rule


def candidates(view, selection, result, fit):
    guard_index = selection.guards.index(fit["role"])
    checked = []
    for active, rule in branch_rules(view, selection, fit):
        indices = [
            i
            for i, (_, _, guards) in enumerate(result.bindings)
            if (guards[guard_index] == fit["equals"]) == active
        ]
        examples = tuple(":".join(result.references[i]) for i in indices[:EXAMPLES_MAX])
        subjects = Subjects(len(indices), 0, examples, ())
        checked.append(
            (
                Candidate("numeric-join", None, rule, subjects),
                sum(result.multiplicities[i] for i in indices),
            )
        )
    return checked
