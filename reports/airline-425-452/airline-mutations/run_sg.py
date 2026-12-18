import guard as g
from pathlib import Path
import json,sys
shard,width=map(int,sys.argv[1:])
cases=json.loads(Path("cases.json").read_text())
data=json.loads(Path("samples.json").read_text())
with open(f"sg-{shard}.jsonl","w") as out:
    for n,c in enumerate(cases):
        if n%width!=shard:continue
        trace=data[c['task']]['trace'][:c['step']]
        a=c['action']
        gate=g.SpecGuard([(s,False) for s in g.specs],g.reg)
        singles={g.byid[id(s)]:g.SpecGuard([(s,False)],g.reg) for s,_,k in gate._action_spec_index[a] if k=="safety"}
        g.notes.clear()
        g.phase="history"
        for e in trace[:-1]:
            action=e["action"]
            x,y=g.typed(action,dict(e["inputs"]),e["output"],e["error"])
            assert gate.check_proposed_action(action,x) is None
            assert gate.commit_action(action,x,y) is None
            for single in singles.values():single.commit_action(action,x,y)
        g.phase="proposal"
        args=dict(trace[-1]['inputs']);args.update(c["patch"])
        x,_=g.typed(a,args.copy(),None,True)
        assert g.plain(x)==args
        first=g.err(gate.check_proposed_action(a,x))
        g.phase="individual"
        errors={name:v.error for name,one in singles.items() if (v:=one.check_proposed_action(a,x)) is not None}
        assert (first[0] if first else None)==next(iter(errors),None)
        print(json.dumps(dict(id=c["id"],first=first,errors=errors,indexed=list(singles),notes=g.notes)),file=out,flush=True)
