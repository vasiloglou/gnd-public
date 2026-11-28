"""Cross-phase path replay on the checked-in directed diamond."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from gnd import api
from gnd.graphs import count_simple_paths

fixture = Path("tests/fixtures/bounded-graph")
model, population = fixture / "model.orm.yaml", fixture / "diamond.json"
raw = json.loads(population.read_bytes())
binding = {"fact_type":"edge", "id":"id","source":"s","target":"t"}
last = {**binding,"fact_type":"terminal"}
rows = [(r["id"],r["s"],r["t"]) for r in raw["facts"]["edge"]]
terminal = [(r["id"],r["s"],r["t"]) for r in raw["facts"]["terminal"]]
reports = {}
for label, target, hops, work, append in (
    ("diamond",4,2,4,False),("one-hop",4,1,4,False),("budget",4,2,3,False),
    ("terminal-return",1,3,50,True),("absent",9,3,50,False)
):
    direct = count_simple_paths(rows,1,target,max_hops=hops,max_work=work,terminal_edges=terminal if append else ())
    report = api.graph_paths(model,population,1,target,edges=binding,terminal=last if append else None,
                             max_hops=hops,max_work=work)
    assert direct == {key:value for key,value in report.items() if key != "coverage"}
    reports[label] = report
assert reports["diamond"]["count"] == 2 and reports["diamond"]["shortest_edge_ids"] == ["a","c"]
assert reports["budget"]["status"] == "indeterminate"
assert reports["terminal-return"]["count"] == 2
with TemporaryDirectory() as temporary:
    path = Path(temporary) / "population.json"
    raw["facts"]["edge"].reverse()
    path.write_text(json.dumps(raw))
    assert api.graph_paths(model,path,1,4,edges=binding,max_hops=2,max_work=4) == reports["diamond"]
    raw["facts"]["edge"] = []
    path.write_text(json.dumps(raw))
    reports["covered-empty"] = api.graph_paths(model,path,1,4,edges=binding)
    raw["population"]["covers"].remove("edge")
    path.write_text(json.dumps(raw))
    reports["uncovered"] = api.graph_paths(model,path,1,4,edges=binding)
assert reports["covered-empty"]["count"] == 0 and reports["uncovered"]["count"] is None
ordinary = api.check(model,population)
assert ordinary["exit_code"] == 0 and ordinary["derivations"][0]["verdict"] == "pass"
extension = api.check_with_extensions(model, population, fact_types=["reach"])["extensions"][0]
assert extension["status"] == "complete"
target_rows = sum(row == {"s": 1, "t": 4} for row in extension["rows"])
assert target_rows == 1
print(json.dumps({"fixture_hashes":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (model,population)},
                  "reports":reports,"ordinary_reachability":ordinary["derivations"][0]["verdict"],
                  "ordinary_target_rows":target_rows},indent=2))
