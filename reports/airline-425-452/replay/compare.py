import json,csv
from pathlib import Path
def rows(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines()]
def failures(d):
    assert set(d.values()) <= {"pass","vacuous","fail"}
    return sorted(k for k,v in d.items() if v=="fail")
def fmt(names):
    return ", ".join(names) or "—"
records=[]
allrows=[]
for g,s in zip(rows("gnd.jsonl"),rows("guard.jsonl"),strict=True):
    assert all(g[k]==s[k] for k in ["task","step","action"])
    assert s["inputs_equal"] and s["outputs_equal"] and not s["notes"]
    pre=failures(g["pre"])
    final=failures(g["verdicts"])
    sgpre=[s["pre"][0]] if s["pre"] else []
    sgpost=[s["post"][0]] if s["post"] else []
    sgfinal=sorted(v[0] for v in s["prefix"])
    delta=sorted(set(sgfinal)^set(final))
    rec=dict(trace=g["task"],step=g["step"],action=g["action"],kind=g["kind"],
             indexed=len(s["safety"]),gnd_pre="block" if pre else "clear",
             guard_pre="block" if sgpre else "clear",guard_commit="flag" if sgpost else "clear",
             gnd_prefix=fmt(final),guard_prefix=fmt(sgfinal),difference=fmt(delta),
             gnd_vacuous=list(g["verdicts"].values()).count("vacuous"),
             pre_z3=s["counts"].get("pre_solver_unsat",0))
    records.append(rec)
    for k,v in g["verdicts"].items():
        allrows.append(dict(trace=g["task"],step=g["step"],rule=k,gnd_pre=g["pre"][k],gnd_prefix=v,
            guard_indexed=k in s["safety"],guard_prefix_violation=k in sgfinal))
    assert pre==sgpre and not delta,(g["task"],g["step"],pre,sgpre,delta)
for file,items in [("steps.csv",records),("rules.csv",allrows)]:
    with open(file,"w") as out:
        w=csv.DictWriter(out,fieldnames=list(items[0]))
        w.writeheader()
        w.writerows(items)
with open("steps.md","w") as out:
    print("| Trace | Step | Action | Indexed | GND pre | Guard pre | Guard commit | Both prefix checks, failing ID | Pre Z3 calls |",file=out)
    print("|---|---:|---|---:|---|---|---|---|---:|",file=out)
    for r in records:
        print("| {trace} | {step} | `{action}` | {indexed} | {gnd_pre} | {guard_pre} | {guard_commit} | {gnd_prefix} | {pre_z3} |".format(**r),file=out)
print(len(records),len(allrows),sum(r["guard_pre"]=="block" for r in records))
