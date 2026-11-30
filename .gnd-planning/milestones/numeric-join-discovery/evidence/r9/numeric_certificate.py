"""Independent semantic reference for numeric observation and checker replay.

The custodian supplies the certified optimum (including certified no-fit) from the
independent generator. Rule identities in this protocol are join coordinates and
signed coefficients, so an installed adapter must decode its actual emitted rules.
"""
import json
from collections import defaultdict
from itertools import product


def reference(training, populations, optimum, selector, *, fact_order, guards=()):
    left, lk, target, right, rk, predictors = selector
    coordinates = [[left, lk, target], [right, rk, *predictors]]

    def joined(facts, *, training_rows=False):
        columns = {}
        for side, key, roles in ((left, lk, [target]), (right, rk, predictors)):
            rows = defaultdict(dict)
            for position, row in enumerate(facts[side]):
                identity = json.dumps(row, sort_keys=True, allow_nan=False)
                rows[row[key]].setdefault(identity, (position, tuple(row[r] for r in roles),
                                                    tuple(row[g] for g in guards) if side == right else ()))
            columns[side] = {k: list(group.values()) for k, group in rows.items()}
            if training_rows:
                for k, group in columns[side].items():
                    if len({(values, conditions) for _, values, conditions in group}) != 1:
                        raise ValueError("conflicting-projection")
                    columns[side][k] = group[:1]
        for k, lgroup in columns[left].items():
            for (lp, (value,), _), (rp, values, _) in product(lgroup, columns[right].get(k, [])):
                yield k, lp, rp, value, values

    def refusal(reason):
        return {"discovery": {"status": "refused", "reason": reason, "rules": []},
                "replay": {"checks": []}}

    try:
        rows = list(joined(training, training_rows=True))
    except ValueError as exc:
        if exc.args != ("conflicting-projection",):
            raise
        return refusal(str(exc))
    if len(rows) < 3:
        return refusal("insufficient-support")
    if len({r[3] for r in rows}) == 1:
        return refusal("constant-target")
    varying = [i for i in range(len(predictors)) if len({r[4][i] for r in rows}) > 1]
    if not varying:
        return refusal("constant-predictors")
    direct, rules = [], []
    for predictor in varying:
        diffs = [target_value - values[predictor] for _, _, _, target_value, values in rows]
        unit = [int(j == predictor) for j in range(len(predictors))]
        for operator, holds in (("=", min(diffs) == max(diffs) == 0),
                                ("<=", max(diffs) <= 0), (">=", min(diffs) >= 0)):
            if holds:
                direct.append([predictor, operator])
                rules.append([operator, unit])
    if optimum is not None and (len(optimum) != len(predictors)
                                or any(v and i not in varying for i, v in enumerate(optimum))):
        raise ValueError("invalid certificate for varying predictors")
    if optimum is not None and ["=", list(optimum)] not in rules:
        rules.append(["=", list(optimum)])
    left_position, right_position = fact_order.index(left), fact_order.index(right)
    discovery = {"status": "fit" if optimum is not None else "no-fit",
                 "direct": direct, "coefficients": optimum, "support": len(rows),
                 "references": [[f"ft{left_position}#{i}", f"ft{right_position}#{j}"] for _, i, j, _, _ in rows[:256]],
                 "coordinates": coordinates, "rules": rules}
    checks = []
    for label, facts in populations.items():
        bindings = list(joined(facts))
        for operator, vector in rules:
            offending = []
            for key, _, _, value, values in bindings:
                diff = value - sum(a * b for a, b in zip(vector, values, strict=True))
                holds = {"=": diff == 0, "<=": diff <= 0, ">=": diff >= 0}[operator]
                if not holds:
                    offending.append(key)
            checks.append({"population": label, "rule": [operator, vector],
                           "verdict": "warning" if offending else "pass",
                           "binding_count": len(bindings), "offending_keys": sorted(set(offending))})
    return {"discovery": discovery, "replay": {"checks": checks}}


def read_discovery(report, selection):
    """Decode the emitted constraints and their actual bindings for comparison with the oracle."""
    nj = report["numeric_join"]
    left, lk, target, right, rk, predictors = selection
    emitted = [item["constraint"] for item in report["emitted"] if item["family"] == "numeric-join"]
    if nj["status"] == "refused":
        return {"status": "refused", "reason": nj["reason"], "rules": emitted}

    def evaluate(term, environment):
        if type(term) is int:
            return term
        if isinstance(term, str):
            return environment[term]
        first, second = (evaluate(arg, environment) for arg in term["args"])
        if term["fn"] == "mul":
            if not any(type(a) is int for a in term["args"]):
                raise ValueError("nonlinear rule")
            return first * second
        if term["fn"] == "add":
            return first + second
        if term["fn"] == "sub":
            return first - second
        raise ValueError("unknown arithmetic operator")

    rules = []
    for rule in emitted:
        atoms = {atom["fact_type"]: atom["bind"] for atom in rule["antecedent"]}
        if (rule["type"] != "guarded" or rule.get("where") or rule.get("negate")
                or len(rule["antecedent"]) != 2 or atoms[left][lk] != atoms[right][rk]):
            raise ValueError("unexpected join")
        comparison = rule["consequent"]["comparison"]
        if comparison["left"] != atoms[left][target]:
            raise ValueError("unexpected target")
        env = {atoms[right][p]: 0 for p in predictors}
        if len(env) != len(predictors) or evaluate(comparison["right"], env) != 0:
            raise ValueError("unexpected predictor or intercept")
        vector = [evaluate(comparison["right"], {**env, atoms[right][p]: 1}) for p in predictors]
        rules.append([comparison["operator"], vector])
    return {"status": nj["status"], "coordinates": [[left, lk, target], [right, rk, *predictors]],
            "direct": list(map(list, nj["direct"])),
            "coefficients": None if nj["coefficients"] is None else list(nj["coefficients"]),
            "support": nj["support"],
            "references": list(map(list, nj["references"])), "rules": rules}
