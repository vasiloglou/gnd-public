import copy
import json

from gnd.checker import check
from gnd.discover.numeric_join import Selection
from gnd.discover.service import discover
from gnd.model import _load_model_document
from gnd.population import _build_population
from numeric_certificate import read_discovery, reference


def test_public_result_and_keyed_replay_against_independent_certificate(tmp_path):
    predictors = [f"x{j}" for j in range(5)]
    selector = ("l", "k", "y", "r", "k", tuple(predictors))
    model = {"version": 1, "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
             "constraints": [], "object_types": [{"id": n, "name": n.upper(), "kind": "value", "primitive": "Integer"}
                                                  for n in ("k", "y", *predictors)], "fact_types": []}
    for fact, names in (("l", ["k", "y"]), ("r", ["k", *predictors])):
        model["fact_types"].append({"id": fact, "reading": " relates ".join("{"+n.upper()+"}" for n in names),
                                    "roles": [{"role_name": n, "object_type": n} for n in names]})
    right = [{"k": i, **{p: int(i == j) for j, p in enumerate(predictors)}} for i in range(5)]
    training = {"r": list(reversed(right)), "l": [{"k": r["k"], "y": r["x4"]} for r in right]}
    valid = {s: [dict(r, k=r["k"]+10) for r in rows[:]] for s, rows in training.items()}
    pops = {"valid": valid}
    for tag, delta in (("low", -1), ("high", 1)):
        pops[tag] = copy.deepcopy(valid)
        pops[tag]["l"][2]["y"] += delta
    case = {"population": {"model": "n.orm.yaml", "source": "synthetic", "covers": ["l", "r"]}, "facts": training}
    model_path, pop_path = tmp_path / "n.orm.yaml", tmp_path / "t.json"
    model_path.write_text(json.dumps(model))
    pop_path.write_text(json.dumps(case))

    def run(s):
        return discover(model_path, pop_path, families=("numeric-join",), max_values=20, max_pairs=100,
                        numeric_selection=Selection(*s))["fields"]

    cert = reference(training, pops, [0, 0, 0, 0, 1], selector, fact_order=["l", "r"])
    report = run(selector)
    actual = read_discovery(report, selector)
    assert actual == cert["discovery"]
    shortened = (*selector[:-1], tuple(predictors[:-1]))
    assert read_discovery(run(shortened), shortened) != cert["discovery"]
    checked = _load_model_document(dict(model, constraints=[item["constraint"] for item in report["emitted"]]))
    observations = []
    for label, facts in pops.items():
        pop = _build_population(dict(case, facts=facts), model=checked)
        for rule, verdict in zip(actual["rules"], check(checked, pop).verdicts, strict=True):
            observations.append({"population": label, "rule": rule, "verdict": verdict.verdict,
                                 "binding_count": verdict.binding_count,
                                 "offending_keys": sorted(f["$k"] for f in verdict.offending_facts)})
    assert observations == cert["replay"]["checks"]
