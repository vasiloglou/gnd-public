"""Synthetic development pilots. Run with python-sat and z3-solver installed."""

import itertools
import json
from importlib.metadata import version

import z3
from pysat.solvers import Minisat22


POLICIES = ("gold", "large_order", "either", "both")
REGIONS = tuple(itertools.product((False, True), repeat=2))


def discount_verdict(policy, gold, dollars):
    large = dollars >= 10_000
    return {"gold": gold, "large_order": large, "either": gold or large,
            "both": gold and large}[policy]


def sat_regions(left, right):
    # Variables 3 and 4 encode disjunction and conjunction of tier and size.
    logic = [[-1, 3], [-2, 3], [1, 2, -3], [1, -4], [2, -4], [-1, -2, 4]]
    a, b = POLICIES.index(left) + 1, POLICIES.index(right) + 1
    with Minisat22(bootstrap_with=logic + [[a, b], [-a, -b]]) as solver:
        return {region for region in REGIONS
                if solver.solve(assumptions=[i if value else -i
                                             for i, value in enumerate(region, 1)])}


def smt_questions(left, right):
    gold, hundreds = z3.Bool("gold"), z3.Int("hundreds")
    large = hundreds >= 100
    formulas = dict(zip(POLICIES, (gold, large, z3.Or(gold, large), z3.And(gold, large))))
    opt = z3.Optimize()
    opt.add(hundreds >= 1, hundreds <= 200, formulas[left] != formulas[right])
    # Choose ordinary round amounts when several witnesses realize the same split.
    target = z3.If(large, 120, 80)
    opt.minimize(z3.If(hundreds >= target, hundreds - target, target - hundreds))
    questions = {}
    for region in REGIONS:
        opt.push()
        opt.add(gold == region[0], large == region[1])
        status = opt.check()
        assert status in (z3.sat, z3.unsat)
        if status == z3.sat:
            dollars = 100 * opt.model().eval(hundreds).as_long()
            assert discount_verdict(left, region[0], dollars) != discount_verdict(right, region[0], dollars)
            questions[region] = dollars
        opt.pop()
    return questions


def question_pilot():
    # All decisions concern the same requested 18% discount.
    examples = [(False, 8_000, False), (True, 12_000, True)]
    for policy in POLICIES:
        assert all(discount_verdict(policy, g, d) == allowed for g, d, allowed in examples)
    candidates = {}
    pair_count = 0
    for left, right in itertools.combinations(POLICIES, 2):
        oracle = {(g, d >= 10_000) for g in (False, True) for d in range(100, 20_001, 100)
                  if discount_verdict(left, g, d) != discount_verdict(right, g, d)}
        found = smt_questions(left, right)
        assert set(found) == sat_regions(left, right) == oracle
        candidates.update(found)
        pair_count += 1
    # Negative control: a hypothesis compared with itself yields no question.
    assert not smt_questions("gold", "gold") and not sat_regions("gold", "gold")
    traces = {}
    for simulated_policy in POLICIES:
        remaining = list(POLICIES)
        trace = []
        while len(remaining) > 1:
            options = []
            for (gold, _), amount in candidates.items():
                yes = sum(discount_verdict(p, gold, amount) for p in remaining)
                options.append((max(yes, len(remaining) - yes), gold, amount))
            worst, gold, amount = min(options)
            assert worst < len(remaining)
            answer = discount_verdict(simulated_policy, gold, amount)
            remaining = [p for p in remaining if discount_verdict(p, gold, amount) == answer]
            trace.append(dict(tier="Gold" if gold else "Silver", dollars=amount,
                              simulated_allows_18_percent=answer, remaining=remaining.copy()))
        assert remaining == [simulated_policy]
        traces[simulated_policy] = trace
    return dict(training_decisions=examples, pairs_checked=pair_count,
                enumerated_orders_per_pair=400, simulated_interviews=traces)


def credit_pilot():
    strategic, terms, review = z3.Bools("strategic net60 review")
    score = z3.Int("score")
    domain = z3.And(score >= 600, score <= 750)
    accepted = {"strategic_gets_net60": z3.Implies(strategic, terms),
                "net60_requires_700": z3.Implies(terms, score >= 700)}
    base = z3.And(*accepted.values())
    records = list(itertools.product((False, True), (False, True), (False, True), range(600, 751)))

    def query(formula, predicate):
        solver = z3.Solver()
        solver.add(domain, formula)
        status = solver.check()
        assert status in (z3.sat, z3.unsat)
        expected = sum(predicate(*r) for r in records)
        assert (status == z3.sat) == bool(expected)
        result = {"status": str(status), "enumerated_matches": expected}
        if status == z3.sat:
            m = solver.model()
            flags = [z3.is_true(m.eval(x, model_completion=True)) for x in (strategic, terms, review)]
            point = (*flags, m.eval(score, model_completion=True).as_long())
            assert predicate(*point)
            result["generated_witness"] = dict(zip(("strategic", "net60", "review", "score"), point))
        return result

    def allowed(s, t, n):
        return (not s or t) and (not t or n >= 700)

    checks = {
        "base_consistent": query(base, lambda s,t,r,n: allowed(s,t,n)),
        "reachable_strategic_account": query(
            z3.And(base, strategic), lambda s,t,r,n: allowed(s,t,n) and s),
        "counterexample_to_strategic_requires_700": query(
            z3.And(base, strategic, score < 700), lambda s,t,r,n: allowed(s,t,n) and s and n < 700),
        "reachable_guard_strategic_below_680": query(
            z3.And(base, strategic, score < 680), lambda s,t,r,n: allowed(s,t,n) and s and n < 680),
        "counterexample_to_net60_requires_720": query(
            z3.And(base, terms, score < 720), lambda s,t,r,n: allowed(s,t,n) and t and n < 720),
    }
    # Add one synthetic account separately so an inconsistent base cannot make every rule follow.
    claims = {**accepted, "account_is_strategic": strategic, "account_score_640": score == 640,
              "account_under_review": review}
    solver = z3.Solver()
    solver.add(domain)
    for name, formula in claims.items():
        solver.assert_and_track(formula, name)
    assert solver.check() == z3.unsat
    core = sorted(str(tag) for tag in solver.unsat_core())
    assert set(core) == set(claims) - {"account_under_review"}
    for name in core:
        assert z3.sat == z3.Solver().check(domain, *(claims[k] for k in core if k != name))
    assert not any(allowed(s,t,n) and s and n == 640 and r for s,t,r,n in records)
    return dict(enumerated_states=len(records), queries=checks, deletion_checked_conflict=core)


if __name__ == "__main__":
    print(json.dumps(dict(versions={p: version(p) for p in ("z3-solver", "python-sat")},
                          question_pilot=question_pilot(), credit_pilot=credit_pilot()), indent=2))
