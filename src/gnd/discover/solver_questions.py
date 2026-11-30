"""Find bounded hypothetical facts that separate two completed conditional rules."""

from copy import deepcopy
from itertools import combinations, product

from gnd import resolve_version
from gnd.checker import check
from gnd.discover.output import induced
from gnd.discover.solver_completion import SolverUnavailable, backend_api, candidates
from gnd.model import ModelLoadError, ModelValidationError, _load_model_document
from gnd.model._authoring import iter_constraint_lists
from gnd.model_index import ModelIndex
from gnd.population import PopulationLoadError, _build_population


def _examples(view, role):
    """Use declared finite values and range endpoints before synthetic defaults."""
    defaults = {
        "Integer": [100, 200],
        "Boolean": [False, True],
        "String": ["example"],
        "Date": ["2000-01-01"],
        "DateTime": ["2000-01-01T00:00:00Z"],
        "Float": [1.0],
        "Real": [1.0],
        "Decimal": [1],
    }
    samples = []
    for _, rule, host in ModelIndex.for_model(view.model).iter_constraints_shared():
        if rule.get("status") != "confirmed" or rule.get("type") != "value":
            continue
        coord = rule.get("role_ref", {})
        if host:
            if host.get("id") != role.fact_type or rule.get("role") != role.name:
                continue
        elif rule.get("object_type") != role.object_type:
            continue
        if coord and (coord.get("fact_type"), coord.get("role")) != (role.fact_type, role.name):
            continue
        samples.extend(rule.get("allowed", [])[:8])
        for interval in rule.get("ranges", [rule.get("range", {})]):
            for side, step in (("min", 1), ("max", -1)):
                value = interval.get(side)
                if type(value) is int and role.primitive == "Integer":
                    samples.append(
                        value if interval.get(side + "_inclusive", True) else value + step
                    )
    samples.extend(defaults.get(role.primitive, []))
    primitive = {"Integer": int, "Boolean": bool, "String": str, "Date": str, "DateTime": str}.get(
        role.primitive
    )
    return list(
        dict.fromkeys(
            v
            for v in samples
            if type(v) in (int, float, str, bool) and (primitive is None or type(v) is primitive)
        )
    )[:8]


def _domain(left, right, hypotheses, samples):
    guards = {p["role"]: [] for p in (left, right)}
    for template in hypotheses:
        for p in template["predicates"]:
            role, value = p["role"], p["equals"]
            if role in guards:
                values = guards[role]
                for v in [False, True] if type(value) is bool else [value]:
                    if v not in values:
                        values.append(v)
    return {**guards, **{fit["base"]: samples[fit["base"]] for fit in (left, right)}}


def _amount(fit, values):
    return values[fit["base"]] + (fit["fee"] if values[fit["role"]] == fit["equals"] else 0)


def _compatible_points(name, backend, domain, left, right):
    with backend_api(name, backend):
        yield from _points(name, backend, domain, left, right)


def _points(name, backend, domain, left, right):
    """Yield solver models of disagreement in stable coordinate order for the evidence."""
    coords = list(domain)
    if name == "z3":
        z3 = backend
        solver = z3.Solver()
        solver.set(timeout=5000)
        symbolic = {role: z3.Int(f"field{i}") for i, role in enumerate(coords)}
        for role, term in symbolic.items():
            solver.add(term >= 0, term < len(domain[role]))

        def total(fit):
            index = domain[fit["role"]].index(fit["equals"])
            return z3.Sum(
                *[
                    z3.If(symbolic[fit["base"]] == i, value, 0)
                    for i, value in enumerate(domain[fit["base"]])
                ]
            ) + z3.If(symbolic[fit["role"]] == index, fit["fee"], 0)

        solver.add(total(left) != total(right))
        while True:
            status = solver.check()
            if status == z3.unsat:
                return
            if status != z3.sat:
                raise TimeoutError
            model = solver.model()
            point = {role: model.eval(term).as_long() for role, term in symbolic.items()}
            yield {role: domain[role][i] for role, i in point.items()}
            solver.add(z3.Or(*(term != point[role] for role, term in symbolic.items())))
    else:
        clauses, variables = [], {}
        next_var = 1
        for role, values in domain.items():
            ids = list(range(next_var, next_var + len(values)))
            next_var += len(ids)
            clauses.append(ids)
            clauses.extend([-a, -b] for a, b in combinations(ids, 2))
            variables.update(((role, value), var) for var, value in zip(ids, values, strict=True))
        # Each rival derives one output from its own base and guard. XOR is
        # encoded on the derived outputs, without enumerating complete records.
        outputs = []
        for fit in (left, right):
            possible = {
                base + premium for base in domain[fit["base"]] for premium in (0, fit["fee"])
            }
            ids = {value: next_var + i for i, value in enumerate(sorted(possible))}
            next_var += len(ids)
            clauses.extend([-x, -y] for x, y in combinations(ids.values(), 2))
            guard_var = variables[fit["role"], fit["equals"]]
            for base in domain[fit["base"]]:
                base_var = variables[fit["base"], base]
                clauses.append([-base_var, -guard_var, ids[base + fit["fee"]]])
                clauses.append([-base_var, guard_var, ids[base]])
            outputs.append(ids)
        for value in outputs[0].keys() & outputs[1].keys():
            clauses.append([-outputs[0][value], -outputs[1][value]])
        with backend(bootstrap_with=clauses) as solver:
            while solver.solve():
                model = set(solver.get_model())
                point = {role: value for (role, value), var in variables.items() if var in model}
                yield point
                solver.add_clause([-variables[item] for item in point.items()])


def _models(view, document, selection, joined, pair, digest, ref):
    models = []
    for fit in pair:
        rules = [
            induced(c, version=resolve_version(), digest=digest, ref=ref)
            for c, _ in candidates(view, selection, joined, fit)
        ]
        doc = dict(document, constraints=[*document.get("constraints", []), *rules])
        start = len(document.get("constraints", []))
        models.append(
            (
                _load_model_document(doc),
                {f"constraints[{i}]" for i in range(start, start + len(rules))},
            )
        )
    return models


def question(name, backend, view, document, s, joined, hypotheses, pair, redacted, digest, ref):
    """Expose a hypothetical only after schema validation and two ordinary checker replays."""
    result = {"kind": "hypothetical", "alternatives": list(pair), "status": "incomplete"}
    if view.model.includes or any(ft in (s.left, s.right) for ft, _ in redacted):
        return dict(result, reason="unsupported-or-protected-facts")
    samples = {f: {r.name: _examples(view, r) for r in view.roles[f]} for f in (s.left, s.right)}
    if any(not vals for roles in samples.values() for vals in roles.values()):
        return dict(result, reason="unsupported-question-role")
    domain = _domain(*pair, hypotheses, samples[s.right])
    result["domain"] = domain
    size = 1
    for values in domain.values():
        size *= len(values)
    if size > 1024:
        return dict(result, reason="question-domain-limit")

    def hypothetical(point, target_fit):
        facts = {
            f: [{role: vals[0] for role, vals in samples[f].items()}] for f in (s.left, s.right)
        }
        facts[s.right][0][s.right_key] = facts[s.left][0][s.left_key]
        facts[s.right][0].update(point)
        facts[s.left][0][s.target] = _amount(target_fit, point)
        return {
            "population": {
                "model": "hypothetical.orm.yaml",
                "source": "synthetic",
                "covers": [s.left, s.right],
            },
            "facts": facts,
        }

    try:
        accepted = deepcopy(document)
        for _, _, rules in iter_constraint_lists(accepted):
            if rules is not None:
                rules[:] = [rule for rule in rules if rule.get("status") == "confirmed"]
        base_model = _load_model_document(accepted)
        models = _models(view, accepted, s, joined, pair, digest, ref)

        def feasible(pop_doc):
            verdicts = check(base_model, _build_population(pop_doc, model=base_model)).verdicts
            if any(v.verdict in ("fail", "warning") for v in verdicts):
                return False
            if any(v.verdict not in ("pass", "trivial") for v in verdicts):
                raise ValueError("inconclusive base")
            return True

        for n, point in enumerate(_compatible_points(name, backend, domain, *pair)):
            if n >= 64:
                return dict(result, reason="question-check-limit")
            for i, fit in enumerate(pair):
                pop_doc = hypothetical(point, fit)
                if not feasible(pop_doc):
                    continue
                decisions = []
                for model, refs in models:
                    verdicts = check(model, _build_population(pop_doc, model=model)).verdicts
                    chosen = [v for v in verdicts if v.constraint_ref in refs]
                    active = [v for v in chosen if v.binding_count == 1]
                    if len(chosen) != 2 or len(active) != 1:
                        return dict(result, reason="checker-inconclusive")
                    decisions.append(active[0].verdict)
                if decisions[i] != "pass" or decisions[1 - i] != "warning":
                    return dict(result, reason="checker-disagreement")
                return dict(
                    result, status="distinguished", facts=pop_doc["facts"], verdicts=decisions
                )
        for n, values in enumerate(product(*domain.values())):
            if n >= 64:
                return dict(result, reason="question-check-limit")
            point = dict(zip(domain, values, strict=True))
            if feasible(hypothetical(point, pair[0])):
                return dict(result, status="equivalent-within-domain")
        return dict(result, reason="no-verified-domain-member")
    except SolverUnavailable:
        raise
    except (ModelLoadError, ModelValidationError, PopulationLoadError, TimeoutError, ValueError):
        return dict(result, reason="checker-or-domain-inconclusive")
