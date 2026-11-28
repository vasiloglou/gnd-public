"""Run with repository test dependencies and the pinned PyRel interpreter as argv[1]."""
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from copy import deepcopy
from pathlib import Path

import duckdb
from gnd import api
from gnd.export.pyrel_rules import render
from gnd.model import load_model
from gnd.model_index import ModelIndex

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tests"))
from test_duckdb_bindings import fixture
from test_duckdb_rule_checking_phase1 import MODEL, population


def direct_case(model, db, bindings, path):
    with duckdb.connect(str(db), read_only=True) as conn:
        pair = conn.execute('SELECT * FROM "Pair.data" ORDER BY ALL').fetchall()
        listed = conn.execute("SELECT id FROM listed ORDER BY ALL").fetchall()
        roster = conn.execute("SELECT id FROM roster ORDER BY ALL").fetchall()
    pop = {"population": {"model": model.name, "source": "fixture", "covers": ["pair", "listed"]},
           "facts": {"pair": [dict(key=k, label=v) for k, v in pair], "listed": [dict(key=k) for k, in listed]},
           "instances": {"key": [k for k, in roster]}}
    path.write_text(json.dumps(pop))
    native = api.check(model, path)
    bounded = api.check_duckdb(model, db, bindings=bindings, max_examples=100)
    assert native["exit_code"] == bounded["exit_code"]
    index = ModelIndex.for_model(load_model(model))
    role_order = index.role_object_types()
    owners = {ref: parent["id"] for ref, _, parent in index.iter_constraints_shared() if parent}
    outcomes = []
    for a, b in zip(native["verdicts"], bounded["verdicts"], strict=True):
        assert a["constraint_ref"] == b["constraint_ref"] and a["verdict"] == b["verdict"]
        samples = []
        for value in a["offending_facts"]:
            if isinstance(value, dict):
                value = [value[role] for role in role_order[owners[a["constraint_ref"]]]]
            elif not isinstance(value, list):
                value = [value]
            samples.append(tuple(value))
        assert Counter(samples) == Counter(map(tuple, b.get("examples", [])))
        outcomes.append({"constraint": a["constraint_ref"], "verdict": a["verdict"], "examples": b.get("examples", [])})
    return {"exit_code": native["exit_code"], "rows": outcomes, "snapshot_sha256": bounded["snapshot_sha256"],
            "projection_sha256": bounded["projection_sha256"], "model_sha256": bounded["model_sha256"],
            "population_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def run(root, interpreter):
    model, db, bindings = fixture(root)
    path = root / "population.json"
    direct = {"duplicate": direct_case(model, db, bindings, path)}
    capped = api.check_duckdb(model, db, bindings=bindings, max_examples=1)["verdicts"][0]
    assert capped["examples"] == [[7, "a"]] and capped["truncated"] and capped["violation_count"] == 3
    altered = deepcopy(bindings)
    del altered["facts"]["listed"]
    unknown = api.check_duckdb(model, db, bindings=altered)
    assert unknown["projection_sha256"] != direct["duplicate"]["projection_sha256"]
    assert unknown["snapshot_sha256"] == direct["duplicate"]["snapshot_sha256"]
    assert [row["verdict"] for row in unknown["verdicts"]] == ["fail", "unchecked", "unchecked"]
    assert [row["reason_code"] for row in unknown["verdicts"][1:]] == ["uncovered-fact"] * 2
    missing_input = json.loads(path.read_text())
    del missing_input["facts"]["listed"]
    missing_input["population"]["covers"].remove("listed")
    path.write_text(json.dumps(missing_input))
    missing_native = api.check(model, path)
    assert [row["verdict"] for row in missing_native["verdicts"]] == ["fail"] * 3
    coverage = {"database": unknown, "native_exit": missing_native["exit_code"],
                "native_verdicts": [{"verdict": r["verdict"], "witness": r["offending_facts"]}
                                    for r in missing_native["verdicts"]]}
    invalid = deepcopy(bindings)
    invalid["facts"]["pair"]["table"] = "absent"
    errors = {"absent_table": api.check_duckdb(model, db, bindings=invalid)["error"]}
    assert errors["absent_table"] == "missing-base-table"
    del invalid["facts"]["pair"]["roles"]["label"]
    errors["partial_projection"] = api.check_duckdb(model, db, bindings=invalid)["error"]
    assert errors["partial_projection"] == "incomplete-role-projection"
    with duckdb.connect(str(db)) as conn:
        conn.execute('DELETE FROM "Pair.data"')
    direct["empty-fact"] = direct_case(model, db, bindings, path)
    with duckdb.connect(str(db)) as conn:
        conn.execute('INSERT INTO "Pair.data" VALUES (7, \'x\'), (11, \'y\')')
        conn.execute("INSERT INTO listed VALUES (7)")
    direct["repaired"] = direct_case(model, db, bindings, path)
    assert direct["repaired"]["snapshot_sha256"] != direct["duplicate"]["snapshot_sha256"]
    assert direct["repaired"]["projection_sha256"] == direct["duplicate"]["projection_sha256"]
    with duckdb.connect(str(db)) as conn:
        conn.execute("INSERT INTO listed VALUES (NULL)")
    errors["null"] = api.check_duckdb(model, db, bindings=bindings)["error"]
    assert errors["null"] == "null-in-bound-column"

    program = root / "guarded.py"
    program.write_text(render(MODEL, "duckdb"))
    cases = {}
    for label, values, active, code in (("matched", ["yes"], ("A",), 0), ("unrelated", ["other"], ("A",), 1),
                                        ("covered-empty", [], ("A",), 1), ("uncovered", None, ("A",), 4),
                                        ("inactive", [], (), 2)):
        path.write_text(json.dumps(population(values, requested=active)))
        native = api.check(MODEL, path)
        generated = subprocess.run([interpreter, str(program), str(path)], cwd=root, text=True,
                                   capture_output=True, timeout=90, check=False)
        assert generated.returncode == native["exit_code"] == code, (label, generated.stdout, generated.stderr)
        if code == 1:
            expected = native["verdicts"][0]["offending_facts"]
            assert expected == [{"$i": "A"}]
            assert generated.stdout.strip() == "has_approved_outcome  violated  " + json.dumps(expected[0], sort_keys=True)
        cases[label] = {"exit_code": code, "native": native["verdicts"][0]["verdict"], "generated": generated.stdout.strip()}
    versions = subprocess.check_output([interpreter, "-c",
        "import json,sys; from importlib.metadata import version; print(json.dumps([sys.version.split()[0],version('relationalai'),version('duckdb')]))"], text=True)
    return {"direct_duckdb": duckdb.__version__, "python": sys.version.split()[0], "direct": direct, "guarded": cases,
            "generated_python_pyrel_duckdb": json.loads(versions), "generated_sha256": hashlib.sha256(program.read_bytes()).hexdigest(),
            "input_errors": errors, "omitted_binding": coverage,
            "bounded": {"rows": capped["examples"], "total": capped["violation_count"], "truncated": capped["truncated"]}}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        print(json.dumps(run(Path(directory), sys.argv[1]), indent=2, sort_keys=True))
