"""Diagnostic on Soteria's actual encoded profile snapshots. No change to either checker."""
import json,csv,z3
from pathlib import Path
import guard as g
from soteria.verify import proj
from soteria.utils.z3_types import dict_get,has_key
from soteria.verify.trace import _to_z3_value
def solve(expr):
    s=z3.Solver(); s.set(timeout=5000); s.add(expr); return str(s.check())
traces=json.loads(Path("samples.json").read_text())
rows=[]
for c in json.loads(Path("cases.json").read_text()):
    if c["mutation"]!="unknown_payment":continue
    tr=traces[c["task"]]["trace"][:c["step"]]
    uid=dict(tr[-1]["inputs"])["user_id"]
    for step,e in enumerate(tr[:-1],1):
        if e["action"]!="get_user_details" or dict(e["inputs"])["user_id"]!=uid or e["error"]:continue
        _,user=g.typed(e["action"],dict(e["inputs"]),e["output"],False)
        methods=proj(_to_z3_value(user,g.reg.typing_ctx),"payment_methods")
        for idx,kind in [(1,"gift_card"),(2,"certificate")]:
            raw=[]; guarded=[]
            for j,p in enumerate(c["patch"]["payment_methods"]):
                key=z3.StringVal(p["payment_id"]); present=has_key(methods,key)
                value=dict_get(methods,key); sort=value.sort()
                wrong=z3.And(sort.recognizer(idx)(value),proj(sort.accessor(idx,0)(value),"amount")<p["amount"])
                if j==0:
                    assert solve(present)=="unsat"
                    assert solve(wrong)=="sat" and solve(z3.Not(wrong))=="sat"
                raw.append(wrong); guarded.append(z3.And(present,wrong))
            rows.append(dict(case=c["id"],lookup_step=step,kind=kind,unguarded=solve(z3.Or(*raw)),presence_guarded=solve(z3.Or(*guarded))))
assert {r["case"] for r in rows}=={c["id"] for c in json.loads(Path("cases.json").read_text()) if c["mutation"]=="unknown_payment"}
print(len(rows),set((r["unguarded"],r["presence_guarded"]) for r in rows))
with open("missing-key.csv","w") as out:
    w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
