import json
from copy import deepcopy

import duckdb
from test_duckdb_bindings import fixture

from gnd import api


def test_compound_subset_compares_joint_keys_across_both_engines(tmp_path):
    model, db, bindings = fixture(tmp_path)
    doc = json.loads(model.read_text())
    pair = doc["fact_types"][0]
    del pair["constraints"]
    allowed = {**deepcopy(pair), "id": "allowed"}
    doc["fact_types"] = [pair, allowed]
    rule = doc["constraints"][0]
    for key, fact in (("subset_role_seq", "pair"), ("superset_role_seq", "allowed")):
        rule[key] = [{"fact_type": fact, "role": role} for role in ("key", "label")]
    model.write_text(json.dumps(doc))
    bindings["facts"] = {"pair": bindings["facts"]["pair"],
                         "allowed": {"table": "allowed", "roles": {"key": "k", "label": "v"}}}
    with duckdb.connect(str(db)) as conn:
        conn.execute("CREATE TABLE allowed (k INTEGER, v VARCHAR)")
        conn.execute("INSERT INTO allowed VALUES (7, 'b'), (11, 'a')")
    path = tmp_path / "pop.json"
    facts = {"pair": [{"key": 7, "label": s} for s in ("a", "a", "b")],
             "allowed": [{"key": 7, "label": "b"}, {"key": 11, "label": "a"}]}
    for expected in ([[7, "a"]], []):
        path.write_text(json.dumps({"population": {"model": model.name, "source": "fixture", "covers": list(facts)},
                                    "facts": facts}))
        direct = api.check_duckdb(model, db, bindings=bindings)
        native = api.check(model, path)
        assert native["exit_code"] == direct["exit_code"] == int(bool(expected))
        assert native["verdicts"][0]["offending_facts"] == direct["verdicts"][0]["examples"] == expected
        if expected:
            facts["allowed"].append({"key": 7, "label": "a"})
            with duckdb.connect(str(db)) as conn:
                conn.execute("INSERT INTO allowed VALUES (7, 'a')")


def test_large_failure_and_native_witness_sample(tmp_path):
    model, db, bindings = fixture(tmp_path)
    labels = [f"v{n:03}" for n in range(125)]
    with duckdb.connect(str(db)) as conn:
        conn.execute('DELETE FROM "Pair.data"')
        conn.executemany('INSERT INTO "Pair.data" VALUES (7, ?)', [(s,) for s in reversed(labels)])
    pop = tmp_path / "population.json"
    pop.write_text(json.dumps({"population": {"model": model.name, "source": "fixture", "covers": ["pair", "listed"]},
                               "facts": {"pair": [{"key": 7, "label": s} for s in reversed(labels)], "listed": [{"key": 11}]},
                               "instances": {"key": [7, 11]}}))
    wanted = sorted([row["key"], row["label"]] for row in api.check(model, pop)["verdicts"][0]["offending_facts"])
    assert len(wanted) == 125
    for cap in (0, 1, 20, 100):
        got = api.check_duckdb(model, db, bindings=bindings, max_examples=cap)["verdicts"][0]
        assert got["examples"] == wanted[:cap] and got["violation_count"] == 125 and got["truncated"]


def test_engine_memory_error_is_structured(tmp_path, monkeypatch):
    from gnd import duckdb_check

    model, db, bindings = fixture(tmp_path)
    real_open = duckdb_check._open

    def restricted(backend, path):
        connection = real_open(backend, path)
        connection.execute("SET memory_limit='64kB'")
        return connection

    monkeypatch.setattr(duckdb_check, "_open", restricted)
    observed = api.check_duckdb(model, db, bindings=bindings)
    assert observed["error"] == "memory-limit" and observed["verdicts"] == []
