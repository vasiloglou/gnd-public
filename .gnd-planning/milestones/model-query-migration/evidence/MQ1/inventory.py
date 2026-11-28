"""Rebuild the pre-migration inventory at the MQ1 source revision (run from the repository root)."""

import ast
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "tests"))
from test_rf6_query_policy import assert_policy, effective_policy, reads, sources

COPIED = {
    "export/pyrel_runtime.py",
    "export/souffle_runtime.py",
    "skills/gnd-adopt/scripts/verify_migration.py",
}
IR = {"semantic_spec.py", "correspondence.py", "temporal_guarded.py"}
ROLE_VARIABLES = {"ft", "fact", "fact_type"}
REFERENCE_SITES = {"graph_snapshot.py", "extract/projection.py", "model_verbalization.py"}


def classify(file, owner, node, parent, layer):
    """Distinguish the format at each receiver and the access operation at this site."""
    expr = ast.unparse(node)
    if file in COPIED:
        return (
            "standalone runtime",
            "",
            "Independent installed consumer or distributed executable; no GND import",
        )
    if file == "semantic_spec.py":
        return (
            "proof-bound SnapshotIR",
            "",
            "Semantic clause binds the exact executable AST; requires the proof provider's revision",
        )
    if file in IR:
        if isinstance(parent, ast.comprehension) and owner in {
            "_indexed_guarded_exists_verdict",
            "evaluate_temporal_guard",
        }:
            return (
                "SnapshotIR",
                "IR fact map",
                "Last duplicate ID wins; retain original typed objects and first insertion order",
            )
        return (
            "SnapshotIR",
            "",
            "Positional typed tuple, availability or coverage operation; a last-by-ID map loses positions or multiplicity",
        )
    if file in REFERENCE_SITES and expr == "declaration['fact_types']":
        return (
            "raw reference declaration",
            "required reference facts",
            "Required array; preserve sequence, duplicates, element identity and KeyError",
        )
    if file == "model_verbalization.py" and expr == "loaded.fact_types":
        return (
            "validated Model",
            "verbalization facts",
            "Stable live fact order for rendering; retain row identity, duplicate order and subsequent caller edits",
        )
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        return (
            "optional model protocol",
            "",
            "getattr supports absent attributes on non-Model callers and uses the stated fallback",
        )
    if file in {"export/applications.py", "export/emit.py"}:
        return (
            "export representation",
            "",
            "This receiver holds export-index/admission data tied to emitted source and its public evidence",
        )
    if (
        "fact_key" in expr
        or (file.startswith("fidelity/") and "applicable[" in expr)
        or file
        in {"commands/checking.py", "ossie_import.py", "duckdb_check.py", "evolve/policy.py"}
        or (file == "redaction.py" and expr.startswith("row"))
    ):
        return (
            "wire or importer metadata",
            "",
            "Selects a field of a report, input dialect or manifest; consult its own schema",
        )
    if isinstance(node, ast.Attribute):
        return (
            "live domain model",
            "",
            "Caller directly traverses live rows; switching to a detached index changes reference ownership or scope freshness",
        )
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value == "roles"
    ):
        receiver = ast.unparse(node.func.value)
        fact = receiver in ROLE_VARIABLES or (
            file == "model_verbalization.py"
            and owner in {"_fact_type_cnl", "render_model_verbalization"}
        )
        if (
            fact
            and isinstance(parent, ast.BoolOp)
            and isinstance(parent.op, ast.Or)
            and len(parent.values) == 2
        ):
            fallback = parent.values[1]
            if (
                parent.values[0] is node
                and isinstance(fallback, ast.List)
                and not fallback.elts
                and layer != "infrastructure"
            ):
                return (
                    "raw fact declaration",
                    "ordered declared roles",
                    "Truthy role sequence retains identity; absent, null and empty get a fresh empty list",
                )
        if fact:
            return (
                "raw fact declaration",
                "",
                "Retain this site's exact missing-field default, observation or dependency layer",
            )
        return (
            "raw role-bearing record",
            "",
            "Receiver or fallback differs from the ordered fact-role selector; preserve the exact local expression",
        )
    if isinstance(node, ast.Subscript):
        return (
            "required raw field",
            "",
            "Requires a key and preserves the type, order and identity of the stored object",
        )
    return (
        "optional raw field",
        "",
        "Uses the indicated mapping and local missing-field behavior before validation or projection",
    )


def write(output):
    all_sources = sources()
    policy = effective_policy()
    assert_policy(reads(all_sources), policy)
    by_file = defaultdict(dict)
    for row in policy["rows"]:
        by_file[row["path"]][row["owner"], row["expression"]] = row
    layers = json.loads(Path("tools/gnd_layers.json").read_bytes())["modules"]
    out = []
    for path, wanted in sorted(by_file.items()):
        tree = ast.parse(all_sources[path])
        parents = {
            child: owner for owner in ast.walk(tree) for child in ast.iter_child_nodes(owner)
        }
        found = defaultdict(list)
        module = path.removeprefix("src/").removesuffix(".py").replace("/", ".")
        layer = layers.get(module, {}).get("layer", "standalone")
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Call, ast.Attribute, ast.Subscript)):
                continue
            if hasattr(node, "ctx") and not isinstance(node.ctx, ast.Load):
                continue
            expr = ast.unparse(node)
            owner = node
            while owner in parents and not isinstance(
                owner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            ):
                owner = parents[owner]
            key = getattr(owner, "name", "<module>"), expr
            if key in wanted:
                found[key].append(node)
        for (owner, expression), row in sorted(wanted.items()):
            nodes = sorted(found[owner, expression], key=lambda n: (n.lineno, n.col_offset))
            assert len(nodes) == row["count"], (path, owner, expression)
            for ordinal, node in enumerate(nodes, 1):
                parent = parents[node]
                representation, group, boundary = classify(
                    path.removeprefix("src/gnd/"), owner, node, parent, layer
                )
                context = (
                    type(parent).__name__ if isinstance(parent, ast.stmt) else ast.unparse(parent)
                )
                out.append(
                    {
                        "path": path,
                        "owner": owner,
                        "expression": expression,
                        "count": row["count"],
                        "occurrence": ordinal,
                        "line": node.lineno,
                        "column": node.col_offset,
                        "layer": layer,
                        "representation": representation,
                        "enclosing_expression": context,
                        "proposed_route": group,
                        "boundary": boundary,
                        "predecessor_reason": row["reason"],
                    }
                )
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(out[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(out)
    print(
        len(policy["rows"]),
        "rows,",
        len(out),
        "occurrences",
        Counter(r["proposed_route"] for r in out),
    )


if __name__ == "__main__":
    write(Path(sys.argv[1]))
