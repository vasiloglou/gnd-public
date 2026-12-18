import json,csv,collections
from pathlib import Path
def rows(p):
    for l in Path(p).read_text().splitlines():yield json.loads(l)
def key(row):return (row["task"],row["step"])
def ids(d):
    assert set(d.values()) <= {"pass","vacuous","fail"},d
    return {k for k,v in d.items() if v=="fail"}
def names(s):return ";".join(sorted(s))
def save(file,data):
    with open(file+".csv","w") as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
samples=json.loads(Path("samples.json").read_text())
guards={key(s):s for i in range(4) for s in rows(f"part-{i}.jsonl")}
steps=[]; rules=[]; seen=set(); coverage=collections.defaultdict(collections.Counter)
first={};previous={};first_block={};examples=[]
for g in rows("gnd.jsonl"):
    t,i=key(g)
    assert (t,i) not in seen
    seen.add((t,i))
    s=guards[t,i]
    event=samples[t]["trace"][i-1]
    a=g["action"]
    assert a==s["action"]==event["action"]
    indexed=set(s["safety"])
    gpre=ids(g["pre"]); scoped=gpre & indexed
    spre=set(s["blocked"])
    gf=ids(g["verdicts"]); sf={e[0] for e in s["prefix"]}
    prior=previous.get(t,set())
    previous[t]=gf
    mismatch=gf^sf
    raw=bool(gpre)!=bool(s["pre"])
    if t not in first_block and (gpre or s["pre"]): first_block[t]=i
    rec=dict(task_trial=t,step=i,action=a,tool_error=event["error"],after_prior_block=i>first_block.get(t,i),
        gnd_whole_pre=bool(gpre),gnd_indexed_pre=bool(scoped),guard_block=bool(s["pre"]),raw_difference=raw,
        indexed_difference=bool(scoped)!=bool(spre),gnd_all=names(gpre),gnd_indexed=names(scoped),
        guard_first=s["pre"][0] if s["pre"] else "",guard_indexed=names(spre),pre_rule_delta=names(scoped^spre),
        guard_commit=s["post"][0] if s["post"] else "",gnd_prefix=names(gf),guard_prefix=names(sf),prefix_delta=names(mismatch),
        indexed=names(indexed),carried=names(gpre&prior),notes=len(s["notes"]),roundtrip=s["inputs_equal"] and s["outputs_equal"],
        simulation=samples[t]["simulation"],call_id=event["call_id"])
    steps.append(rec)
    for r,v in g["verdicts"].items():
        q=coverage[r]
        q['prefix_differences']+=int(r in mismatch)
        if r in indexed:
            q['indexed']+=1
            q['gnd_blocks']+=int(r in scoped)
            q['guard_blocks']+=int(r in spre)
            q['disagreements']+=int(r in (scoped^spre))
            q['first_failure_per_trace']+=int(r not in prior and r in gf)
        rules.append(dict(task_trial=t,step=i,action=a,rule=r,indexed=r in indexed,gnd_pre=g['pre'][r],guard_pre=(r in spre) if r in indexed else "",gnd_prefix=v,guard_prefix_failure=r in sf))
assert len(seen)==len(guards)==1531 and len(samples)==200 and len(rules)==44399
save("steps",steps);save("rules",rules);save("coverage",[dict(rule=r,**q) for r,q in coverage.items()])
for title,selection in [('discrepancies',[x for x in steps if x['raw_difference'] or x["pre_rule_delta"] or x["prefix_delta"]]),('five',[x for x in steps if x['action'] in ('send_certificate','get_flight_status')])]:
    if selection:save(title,selection)
for k in ['tool_error','after_prior_block','gnd_whole_pre','gnd_indexed_pre','guard_block','raw_difference','indexed_difference','pre_rule_delta','prefix_delta','notes','roundtrip','guard_commit','indexed']:
    sel=[r for r in steps if r[k]]
    print(k,len(sel),len(set(r["task_trial"] for r in sel)))
print("preexisting only",all(not x['raw_difference'] or x['after_prior_block'] and x['gnd_all']==x['carried'] for x in steps))
print("post",collections.Counter(r['gnd_prefix'] for r in rules))
print("end",sum(bool(v) for v in previous.values()))
for name in ('send_certificate','get_flight_status'):
    matches=[x for x in steps if x['action']==name]
    print(name,len(matches),sum(x['guard_block'] for x in matches),sum(x['raw_difference'] for x in matches))
