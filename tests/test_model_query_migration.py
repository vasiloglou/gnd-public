"""Behavioral pins at the lookup expression taken from each qualified caller."""

import ast
import csv
import importlib
from collections import Counter
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_rf6_index import built

from gnd.model_verbalization import _constraint_cnl, _fact_type_cnl, render_model_verbalization

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / ".gnd-planning/milestones/model-query-migration/evidence/MQ1/occurrences.tsv"
with INVENTORY.open(newline="", encoding="utf-8") as stream:
    QUALIFIED = [row for row in csv.DictReader(stream, delimiter="\t") if row["proposed_route"]]


@lru_cache
def tree_for(path):
    tree = ast.parse((ROOT / path).read_text())
    return tree, {child: n for n in ast.walk(tree) for child in ast.iter_child_nodes(n)}


ROUTES = {
    "ordered declared roles": "ordered_declared_roles",
    "required reference facts": "reference_fact_ids",
    "IR fact map": "fact_types_by_id",
    "verbalization facts": "ModelIndex.ordered_fact_declarations",
}


def expected_binding(row):
    original = ast.parse(row["expression"], mode="eval").body
    receiver = original.func.value if isinstance(original, ast.Call) else original.value
    return row["owner"], ROUTES[row["proposed_route"]], ast.unparse(receiver)


@lru_cache
def caller_bindings(path):
    tree, parents = tree_for(path)
    found = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or ast.unparse(node.func) not in ROUTES.values():
            continue
        owner = node
        while not isinstance(owner, (ast.FunctionDef, ast.AsyncFunctionDef)):
            owner = parents[owner]
        (arg,) = node.args
        key = owner.name, ast.unparse(node.func), ast.unparse(arg)
        found.setdefault(key, []).append(node)
    return {
        key: sorted(nodes, key=lambda n: (n.lineno, n.col_offset)) for key, nodes in found.items()
    }


def test_all_mq1_qualified_sites_are_routed():
    expected = Counter((row["path"], *expected_binding(row)) for row in QUALIFIED)
    owners = {(row["path"], row["owner"]) for row in QUALIFIED}
    actual = Counter(
        {
            (path, *key): len(nodes)
            for path in {r["path"] for r in QUALIFIED}
            for key, nodes in caller_bindings(path).items()
            if (path, key[0]) in owners
        }
    )
    # New consumers may reuse the helpers. Each inventoried caller must retain
    # precisely the recorded lookups, including repeated expressions.
    assert actual == expected


def lookup_for(row):
    path = row["path"]
    key = expected_binding(row)
    peers = sorted(
        (r for r in QUALIFIED if r["path"] == path and expected_binding(r) == key),
        key=lambda r: (int(r["line"]), int(r["column"])),
    )
    node = caller_bindings(path)[key][peers.index(row)]
    module = importlib.import_module(
        path.removeprefix("src/").removesuffix(".py").replace("/", ".")
    )
    code = compile(ast.Expression(node), path, "eval")
    return lambda value: eval(code, vars(module), {key[2]: value})


@pytest.mark.parametrize(
    "row", QUALIFIED, ids=lambda r: f"{r['path']}:{r['owner']}:{r['line']}:{r['column']}"
)
def test_qualified_lookup(row):
    observe = lookup_for(row)
    group = row["proposed_route"]
    if group == "ordered declared roles":
        roles = [{"role_name": "z"}, {"role_name": "a"}, {"role_name": "z"}]
        for value in (roles, tuple(roles), {"z": "a"}, "za", 1):
            assert observe({"roles": value}) is value
        for doc in ({}, {"roles": None}, {"roles": []}, {"roles": ()}, {"roles": 0}):
            first = observe(doc)
            assert first == [] and first is not observe(doc)
            assert first is not doc.get("roles")
    elif group == "required reference facts":
        ids = ["Z", "A", "Z"]
        assert observe({"fact_types": ids}) is ids
        assert observe({"fact_types": None}) is None
        with pytest.raises(KeyError) as failure:
            observe({})
        assert failure.value.args == ("fact_types",)
    elif group == "IR fact map":
        first, middle, last = (
            SimpleNamespace(id=i, roles=(name,))
            for i, name in (("z", "old"), ("a", "other"), ("z", "latest"))
        )
        answer = observe(SimpleNamespace(fact_types=(first, middle, last)))
        assert list(answer) == ["z", "a"]
        assert answer["z"] is last and answer["a"] is middle
        assert observe(SimpleNamespace(fact_types=())) == {}
    else:
        model = built()
        model.fact_types[:] = [{"id": "Z", "tag": 3}, {"id": "A", "tag": 2}, {"id": "Z", "tag": 1}]
        first, middle, last = model.fact_types
        sorted_facts = observe(model)
        assert [row["tag"] for row in sorted_facts] == [2, 3, 1]
        assert all(
            actual is source
            for actual, source in zip(sorted_facts, (middle, first, last), strict=True)
        )
        first["id"] = "0"
        assert observe(model)[0] is first


def test_render_preserves_order_and_strict_reference_access():
    model = built()
    model.reference_populations.append({"id": "R", "fact_types": ["Z", "F", "Z"]})
    fact = model.fact_types[0]
    fact["roles"] = [{"role_name": name, "object_type": "Child"} for name in ("z", "a")]
    rendered = render_model_verbalization(model)
    assert "Reference R owns Z, F, Z" in rendered
    assert "Repeated object-type roles are named z and a" in rendered
    assert rendered.index("[role:F:z]") < rendered.index("[role:F:a]")
    del model.reference_populations[0]["fact_types"]
    with pytest.raises(KeyError) as error:
        render_model_verbalization(model)
    assert error.value.args == ("fact_types",)


def test_raw_role_readers_preserve_distinct_fallbacks():
    for optional in ({}, {"roles": None}, {"roles": []}):
        assert _fact_type_cnl(optional, built()) == "This fact type has no declared reading."
        constraint = {
            "type": "uniqueness",
            "role_refs": [{"fact_type": "F", "role": "z"}],
            **optional,
        }
        assert "F:z" in _constraint_cnl(constraint, "F")
    constraint["roles"] = ["a", "z", "a"]
    assert "a, z, a" in _constraint_cnl(constraint, "F")
