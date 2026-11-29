"""List source coordinates for parser calls, their arguments and enclosing functions."""
import ast
import csv
import sys
from pathlib import Path

from support.scan_scope import module_sources

# Syntactic coverage includes same-named methods. Never infer a byte budget from a call name.
PARSERS = {"load", "loads", "raw_decode", "parse", "model_validate_json", "parse_wire",
           "load_model_bytes", "load_population_bytes", "guard_yaml", "parse_model_document",
           "read_json_document", "parse_architecture_contract_bytes", "parse_rai_model_bytes"}


def census():
    for path, source in module_sources().items():
        tree = ast.parse(source)
        parent = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        for call in sorted((n for n in ast.walk(tree) if isinstance(n, ast.Call)), key=lambda n: n.lineno):
            name = getattr(call.func, "attr", getattr(call.func, "id", ""))
            if name not in PARSERS:
                continue
            scope = call
            while scope in parent and not isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
                scope = parent[scope]
            yield (path, call.lineno, getattr(scope, "name", "<module>"), ast.unparse(call.func),
                   ast.unparse(call.args[0]) if call.args else "")


if __name__ == "__main__":
    with Path(sys.argv[1]).open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("path", "line", "scope", "callee", "input"))
        writer.writerows(census())
