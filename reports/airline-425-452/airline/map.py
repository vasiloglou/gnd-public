import ast,json
from pathlib import Path
fns={f.name:f for f in ast.parse(Path("airline_specs.py").read_text()).body if isinstance(f,ast.FunctionDef)}
ids={c["id"] for c in json.load(open("model.orm.json"))["constraints"]}
groups=[n.func.id for n in ast.walk(fns["all_specs"]) if isinstance(n,ast.Call)]
rows=[]
for group in groups:
 for call in fns[group].body[-1].value.elts:
    name=call.func.id
    rows.append((group,name,fns[name].lineno))
assert len(rows)==len(ids)==29 and {r[1] for r in rows}==ids
out=json.load(open("results.json"))
for group,name,line in rows:
 print(f'| {group} | [{name}](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L{line}) | {min((p for p,v in out.items() if name in v),key=lambda p:len(out[p]))} |')
