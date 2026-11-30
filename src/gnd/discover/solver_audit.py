"""Explain unary projection rules in the bounded Boolean theory of set membership."""

from collections import defaultdict

from gnd.discover.solver_completion import backend_api
from gnd.model_index import ModelIndex

KINDS = {"subset", "equality", "exclusion"}


def _relation(core):
    kind = core.get("type")
    if kind not in KINDS:
        return None
    keys = (
        ("subset_role_seq", "superset_role_seq")
        if kind == "subset"
        else ("role_seq_a", "role_seq_b")
    )
    coords = []
    for name in keys:
        roles = core.get(name, [])
        if len(roles) != 1 or not isinstance(roles[0], dict):
            return None
        coords.append((roles[0].get("fact_type"), roles[0].get("role")))
    return kind, *coords


def _clauses(relation, bits):
    kind, left, right = relation
    a, b = bits[left], bits[right]
    if kind == "subset":
        return [[-a, b]]
    if kind == "equality":
        return [[-a, b], [-b, a]]
    return [[-a, -b]]


def _witness(name, engine, bits, claims, assumptions=()):
    clauses = [clause for group in claims.values() for clause in group] + [[x] for x in assumptions]
    if name == "sat":
        with engine(bootstrap_with=clauses) as solver:
            if not solver.solve():
                return None
            chosen = set(solver.get_model())
    else:
        z3 = engine
        variables = {i: z3.Bool(f"membership_{i}") for i in bits.values()}
        solver = z3.Solver()
        solver.set(timeout=1000)
        for clause in clauses:
            solver.add(z3.Or(*(variables[x] if x > 0 else z3.Not(variables[-x]) for x in clause)))
        status = solver.check()
        if status == z3.unsat:
            return None
        if status != z3.sat:
            raise TimeoutError
        model = solver.model()
        chosen = {
            i for i, v in variables.items() if z3.is_true(model.eval(v, model_completion=True))
        }
    return [list(coord) for coord, bit in bits.items() if bit in chosen]


def _core(witness, claims, assumptions=()):
    remaining = dict(claims)
    for ref in claims:
        saved = remaining.pop(ref)
        if witness(remaining, assumptions) is not None:
            remaining[ref] = saved
    return sorted(remaining)


def _analyze(name, engine, view, roles, declarations, candidates, charge):
    bits = {coord: i for i, coord in enumerate(sorted(roles), 1)}

    def witness(claims, assumptions=()):
        charge()
        with backend_api(name, engine):
            return _witness(name, engine, bits, claims, assumptions)

    claims = {ref: _clauses(rule, bits) for ref, rule in declarations}
    if len(claims) > 32 or len(bits) > 12 or len(candidates) > 64:
        return {"status": "incomplete", "reason": "audit-domain-limit"}
    # A membership profile is an observed scalar identified by the checker. Carry row
    # references, never the value itself. Equal profiles satisfy the same formulas.
    samples = defaultdict(dict)
    for coord, role in roles.items():
        for pos, _, key in view.column(role):
            if key is None:
                return {"status": "incomplete", "reason": "unrepresentable-projection"}
            samples[key].setdefault(bits[coord], view.fact_id(role.fact_type, pos))
    patterns = {}
    for facts in samples.values():
        patterns.setdefault(tuple(sorted(facts)), facts)
    if len(patterns) > 64:
        return {"status": "incomplete", "reason": "audit-profile-limit"}
    for pattern, facts in patterns.items():
        absent = {
            bit: coord
            for coord, bit in bits.items()
            if coord[0] in view.population.covers and bit not in facts
        }
        assumptions = [*pattern, *(-bit for bit in absent)]
        if witness(claims, assumptions) is None:
            with_facts = dict(claims)
            for number, ref in facts.items():
                with_facts.setdefault("fact:" + ref, []).append([number])
            evidence = {}
            for number, coord in absent.items():
                ref = f"absence:{number}"
                with_facts[ref] = [[-number]]
                evidence[ref] = {
                    "absent_from": list(coord),
                    "value_from": next(iter(facts.values())),
                }
            core = _core(witness, with_facts)
            return {
                "status": "conflict",
                "core": core,
                "absence_evidence": {k: v for k, v in evidence.items() if k in core},
            }
    results = []
    for kind, a, b in candidates:
        directions = [(a, b), (b, a)] if kind == "equality" else [(a, b)]
        for left, right in directions:
            guard = bits[left]
            violation = bits[right] if kind == "exclusion" else -bits[right]
            row = {"rule": kind, "left": list(left), "right": list(right)}
            reachable = witness(claims, [guard])
            if reachable is None:
                row.update(status="unreachable", core=_core(witness, claims, [guard]))
            else:
                counter = witness(claims, [guard, violation])
                if counter is None:
                    row.update(
                        status="implied",
                        reachable=reachable,
                        core=_core(witness, claims, [guard, violation]),
                    )
                else:
                    row.update(status="independent", counterexample=counter)
            results.append(row)
    return {"status": "consistent", "rules": results}


def audit(name, engine, view, generated, redacted):
    roles = {(ft, r.name): r for ft, rows in view.roles.items() for r in rows}
    declarations, selected = defaultdict(list), defaultdict(list)
    excluded = []
    rule_ids = {}
    for ref, core, _ in ModelIndex.for_model(view.model).iter_constraints_shared():
        relation = _relation(core)
        if core.get("status") != "confirmed":
            continue
        if (
            not relation
            or any(c in redacted or c not in roles for c in relation[1:])
            or roles[relation[1]].object_type != roles[relation[2]].object_type
        ):
            excluded.append(ref)
            continue
        declarations[roles[relation[1]].object_type].append((ref, relation))
        rule_ids[ref] = core.get("id", ref)
    withheld = False
    for candidate in generated:
        rel = _relation(candidate.core)
        if rel:
            if any(c in redacted for c in rel[1:]):
                withheld = True
                continue
            selected[roles[rel[1]].object_type].append(rel)
    groups = []
    remaining = 1024

    def charge():
        nonlocal remaining
        if remaining <= 0:
            raise TimeoutError("audit-work-limit")
        remaining -= 1

    for domain in sorted(selected.keys() | declarations.keys()):
        proposed = selected[domain]
        rules = declarations[domain]
        relevant = {c for rel in [*proposed, *(r for _, r in rules)] for c in rel[1:]}
        try:
            result = _analyze(
                name, engine, view, {c: roles[c] for c in sorted(relevant)}, rules, proposed, charge
            )
        except TimeoutError as error:
            result = {"status": "incomplete", "reason": str(error) or "solver-unknown"}
        groups.append({"object_type": domain, **result})
    return {
        "scope": "unary projection membership for one typed value; absence is closed only on covered facts",
        "candidate_stage": "generated before admission",
        "rule_ids": rule_ids,
        "excluded_declarations": excluded,
        "protected_proposals_withheld": withheld,
        "groups": groups,
    }
