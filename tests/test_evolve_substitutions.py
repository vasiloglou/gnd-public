import json
from collections import Counter
from itertools import product
from types import SimpleNamespace

import pytest
from support.cli_runner import run_main
from test_evolve_kind_report import entity
from test_evolve_shape_matches import (
    _apply_argv,
    _cli_workspace,
    _doc,
    _fact_type,
    _op,
    _preview_argv,
    _rewrite,
)

from gnd.evolve.kinds import _Exhausted, _Meter
from gnd.evolve.substitutions import fact_witnesses


def table(identifier, players):
    return _fact_type(identifier, "a reading", *((f"r{i}", p) for i, p in enumerate(players)))


def scan(new, old, choices, limit=100_000):
    fact = table("added", new)
    ops = (_op("add", "fact_types", "added", after=fact),)
    report = {
        "entities": [{"added": True, "id": x} for x in choices],
        "alternatives": [{"added": x, "existing": v} for x in choices for v in choices[x]],
        "fact_matches": [],
    }
    meter = _Meter(limit)
    meter.work["substitutions"] = 0
    identities = {x: x for x in old}
    facts = [(x, table(x, old)) for x in ("first", "second")]
    try:
        fact_witnesses(facts, [("added", fact)], SimpleNamespace(operations=ops), identities, report, meter)
    except _Exhausted:
        complete = False
    else:
        complete = True
    return complete, meter.work["substitutions"], report["fact_matches"]


@pytest.mark.parametrize(("new", "old"), [
    (("n", "m"), ("a", "b")), (("n", "m"), ("a", "a")), (("n", "n"), ("a", "b")),
    (("n", "n", "fixed"), ("a", "a", "fixed")), (("n", "m", "fixed"), ("a", "b", "other")),
    (("n", "m"), ("a",)), (("n", "unmapped"), ("a", "b")),
])
def test_product_oracle(new, old):
    choices = {"n": ["a", "b"], "m": ["a", "b"], "unmapped": []}
    variables = sorted(set(new) & choices.keys())
    expected = set()
    for selected in product(*(choices[p] for p in variables)):
        mapping = dict(zip(variables, selected, strict=True))
        if Counter(mapping.get(p, p) for p in new) == Counter(old):
            expected.update((i, tuple(sorted(mapping.items()))) for i in ("first", "second"))
    complete, _, matches = scan(new, old, choices)
    got = [(m["existing"], tuple(sorted(m["substitutions"].items()))) for m in matches]
    assert complete and set(got) == expected and len(got) == len(expected)


def test_prefix_preserved_when_budget_expires():
    args = (("n", "m"), ("a", "b"), {"n": ["a", "b"], "m": ["a", "b"]})
    complete, total, expected = scan(*args)
    assert complete and len(expected) == 4
    prefixes = []
    for limit in range(total + 1):
        done, work, rows = scan(*args, limit=limit)
        assert done == (total == limit) and work <= limit and rows == expected[:len(rows)]
        assert (done, work, rows) == scan(*args, limit=limit)
        prefixes.append(len(rows))
    assert set(prefixes) == set(range(5))


@pytest.mark.parametrize("version", [1, 2])
def test_public_substitution_and_historical_apply(tmp_path, version):
    doc = _doc()
    c, o = entity("gold_customer", "GoldCustomer"), entity("large_order", "LargeOrder")
    existing = _fact_type("customer_prepares_order", "{Customer} prepares {Order}",
                          ("customer", "customer"), ("order", "order"))
    doc["fact_types"].append(existing)
    added = _fact_type("customer_collects_order", "{GoldCustomer} collects {LargeOrder}",
                       ("customer", c["id"]), ("order", o["id"]))
    ops = tuple(_op("add", coll, item["id"], after=item, operation_id=item["id"])
                for coll, item in (("object_types", c), ("object_types", o), ("fact_types", added)))
    paths = _cli_workspace(tmp_path, ops, before_text=json.dumps(doc))
    result = run_main(_preview_argv(paths, "--shape-report", "--kind-report"))
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(paths["preview"].read_bytes())["kind_report"]
    assert report["version"] == 2 and report["complete"]
    match, = report["fact_matches"]
    assert match == {"existing": existing["id"], "added": added["id"], "reading": existing["reading"],
                     "substitutions": {c["id"]: "customer", o["id"]: "order"}}
    if version == 1:
        def downgrade(doc):
            kind = doc["kind_report"]
            kind["version"] = 1
            del kind["fact_matches"], kind["work"]["substitutions"]
        _rewrite(paths, downgrade)
    result = run_main(_apply_argv(paths))
    assert result.returncode == 0, result.stdout + result.stderr
