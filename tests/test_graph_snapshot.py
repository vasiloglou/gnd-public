import json
from pathlib import Path

from ruamel.yaml import YAML

from gnd import api
from gnd.model import load_model
from gnd.population import load_population

FIXTURE = Path(__file__).parent / "fixtures/bounded-graph"
MODEL, POP = FIXTURE / "model.orm.yaml", FIXTURE / "diamond.json"
EDGE = {"fact_type":"edge", "source":"s", "target":"t", "id":"id"}
END = {**EDGE, "fact_type":"terminal"}


def write(tmp_path, data, name="graph.json"):
    p = tmp_path / name
    p.write_text(json.dumps(data))
    return p


def test_diamond_public_paths_and_ordinary_reachability(tmp_path):
    result = api.graph_paths(MODEL, POP, 1, 4, edges=EDGE, max_hops=2, max_work=4)
    assert result == {"coverage":{"edge":True}, "status":"exact", "reason":None,
                      "work_used":4, "count":2, "shortest_edge_ids":["a","c"]}
    assert api.check(MODEL, POP)["derivations"][0]["verdict"] == "pass"
    assert api.graph_paths(MODEL, POP, 1, 4, edges=EDGE, max_hops=1)["count"] == 0
    exhausted = api.graph_paths(MODEL, POP, 1, 4, edges=EDGE, max_work=3)
    assert exhausted["status"] == "indeterminate" and exhausted["count"] is None
    with_terminal = api.graph_paths(MODEL, POP, 1, 1, edges=EDGE, terminal=END)
    assert with_terminal["count"] == 2 and with_terminal["shortest_edge_ids"] == ["a","c","z"]
    doc = json.loads(POP.read_bytes())
    doc["facts"]["edge"].reverse()
    assert api.graph_paths(MODEL, write(tmp_path, doc), 1, 4, edges=EDGE) == result
    model = YAML(typ="safe").load(MODEL.read_text())
    model["fact_types"][-1]["derivation_rule"]["aggregate"] = {"fn":"count","of":"$s","over":["$s"],"as":"$n"}
    refusal = api.validate(write(tmp_path, model, "recursive.json"))
    assert refusal["exit_code"] == 3
    assert any(i["rule_id"] == "semantic:derivation-unstratified" for i in refusal["issues"])


def test_snapshot_coverage_binding_and_identity(tmp_path):
    raw = json.loads(POP.read_bytes())
    raw["facts"]["edge"] = []
    assert api.graph_paths(MODEL, write(tmp_path, raw), 1, 4, edges=EDGE)["count"] == 0
    raw["population"]["covers"].remove("edge")
    unknown = api.graph_paths(MODEL, write(tmp_path, raw), 1, 4, edges=EDGE)
    assert unknown["coverage"] == {"edge":False} and unknown["count"] is None
    model = load_model(MODEL)
    pop = load_population(POP, model=model)
    assert api.graph_paths(model, pop, 1, 4, edges=EDGE)["count"] == 2
    assert api.graph_paths(load_model(MODEL), pop, 1, 4, edges=EDGE)["reason"] == "unvalidated-snapshot"
    pop.facts["edge"][0]["s"] = 33
    assert api.graph_paths(model, pop, 1, 4, edges=EDGE)["reason"] == "unvalidated-snapshot"
    for bad in ({**EDGE,"target":"bogus"}, {**EDGE,"target":"s"}, {**EDGE,"source":"id","id":"s"}):
        assert api.graph_paths(MODEL, POP, 1, 4, edges=bad)["status"] == "refused"
    assert api.graph_paths(MODEL, POP, True, 4, edges=EDGE)["reason"] == "endpoint-type-mismatch"


def test_protected_opaque_and_parallel_values(tmp_path, monkeypatch):
    raw = json.loads(POP.read_bytes())
    raw["facts"]["edge"].append({"id":"parallel", "s":1, "t":2})
    assert api.graph_paths(MODEL, write(tmp_path, raw), 1, 4, edges=EDGE)["count"] == 3
    raw["facts"]["edge"][0]["id"] = {"$opaque":"hidden"}
    raw["format_version"] = 2
    assert api.graph_paths(MODEL, write(tmp_path, raw), 1, 4, edges=EDGE)["reason"] == "opaque-value"
    model = YAML(typ="safe").load(MODEL.read_text())
    model["fact_types"][0]["roles"][0]["redact"] = True
    withheld = api.graph_paths(write(tmp_path, model, "sensitive.json"), POP, 1, 4, edges=EDGE)
    assert withheld == {"status":"withheld", "reason":"disclosure-policy", "coverage":None,
                        "count":None, "shortest_edge_ids":None, "work_used":None}
    monkeypatch.setenv("GND_DISCLOSURE","customer")
    assert api.graph_paths(MODEL, POP, 1, 4, edges=EDGE) == withheld


def test_cycle_terminal_loop_and_mapping_refusals(tmp_path):
    raw = json.loads(POP.read_bytes())
    raw["facts"]["edge"].append({"id":"back","s":4,"t":1})
    raw["facts"]["terminal"] = [{"id":"loop","s":4,"t":4}]
    path = write(tmp_path, raw)
    assert api.graph_paths(MODEL, path, 1, 1, edges=EDGE)["count"] == 0
    report = api.graph_paths(MODEL, path, 1, 4, edges=EDGE, terminal=END)
    assert report["count"] == 4 and report["shortest_edge_ids"] == ["a","c"]
    assert api.graph_paths(MODEL, path, 1, 4, edges={**EDGE,"fact_type":"absent"})["reason"] == "invalid-binding"
    model = YAML(typ="safe").load(MODEL.read_text())
    model["object_types"].append({"id":"terminal_id","kind":"value","name":"Terminal","primitive":"String"})
    model["fact_types"][1]["roles"][0]["object_type"] = "terminal_id"
    model["fact_types"][1]["reading"] = "{Terminal} closes {N:s} to {N:t}"
    assert api.graph_paths(write(tmp_path, model, "m.json"), path, 1, 4, edges=EDGE,
                           terminal=END)["reason"] == "incompatible-terminal-binding"
    # Enumerate the tiny snapshot independently by extending all vertex-simple prefixes by hop.
    for hops in range(4):
        current = [(1, {1}, [])]
        solutions = []
        for _ in range(hops):
            following = []
            for node, seen, ids in current:
                for row in raw["facts"]["edge"]:
                    if row["s"] == node and row["t"] not in seen:
                        witness = [*ids,row["id"]]
                        if row["t"] == 4:
                            solutions.append(witness)
                        following.append((row["t"],seen | {row["t"]},witness))
            current = following
        actual = api.graph_paths(MODEL, path, 1, 4, edges=EDGE, max_hops=hops)
        assert actual["count"] == len(solutions)
        assert actual["shortest_edge_ids"] == min(solutions,key=lambda ids:(len(ids),ids),default=None)


def test_unsupported_relations_and_structured_endpoint():
    assert api.graph_paths(MODEL, POP, 1, 4, edges={**EDGE, "fact_type": "reach"})["reason"] == "unsupported-relation"
    reference = FIXTURE.parent / "rof3-model-identity/models/reference/model.orm.yaml"
    catalog = {**EDGE, "fact_type": "dispatch_catalog_allows"}
    assert api.graph_paths(reference, POP, 1, 4, edges=catalog)["reason"] == "unsupported-relation"
    assert api.graph_paths(MODEL, POP, {"n": 1}, 4, edges=EDGE)["reason"] == "invalid-scalar"
