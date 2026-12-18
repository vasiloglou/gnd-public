"""Separate diagnostic: constrain each guard to the proposed step, retaining history."""
import gnd_replay as g
from pathlib import Path
import json,os
from concurrent.futures import ProcessPoolExecutor
def run(pair):
    task,tr=pair
    g.task=task
    g.facts={f:[] for f in g.roles if f not in g.derived}
    out=[]
    for i,event in enumerate(tr["trace"],1):
        a=event["action"]
        x=dict(event["inputs"])
        if a=="get_flight_status":
            g.ingest(a,x,"pending",i,False)
        else:
            g.ingest(a,x,event["output"],i,event["error"])
        if (task,i) in targets:
            model=json.loads(Path("model.orm.json").read_text())
            for c in model["constraints"]:
                step=c["consequent"]["atom"]["bind"]["step"]
                c.setdefault("where",[]).append(dict(left=step,operator="=",right=i))
            g.model=Path(f"probe{os.getpid()}.orm.json")
            g.model.write_text(json.dumps(model))
            verdict=g.check()
            assert set(verdict.values())<={"pass","fail","vacuous"}
            out.append(dict(task=task,step=i,failures=[k for k,v in verdict.items() if v=="fail"]))
        if a=="get_flight_status":
            g.facts["flight_status"].pop()
            g.ingest(a,x,event["output"],i,event["error"])
    return out
targets={(r['task'],r['step']) for r in map(json.loads,Path("gnd.jsonl").read_text().splitlines()) if 'fail' in r['pre'].values()}
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=8) as pool, open("probe.jsonl","w") as out:
        for rows in pool.map(run,json.loads(Path("samples.json").read_text()).items()):
            for r in rows:print(json.dumps(r),file=out,flush=True)
