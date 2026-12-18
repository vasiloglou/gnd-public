"""Diagnostic only. Omit blocked calls and retain all other recorded observations."""
import csv,json
from pathlib import Path
from guard import SpecGuard,reg,specs,typed,err
traces=json.loads(Path("samples.json").read_text())
with open("retry.jsonl","w") as out:
    for row in csv.DictReader(open("steps.csv")):
        if row["current_only_difference"]!="True": continue
        t=row["task_trial"]; i=int(row["step"])
        trial=SpecGuard([(s,False) for s in specs],reg)
        dropped=[]
        for j,e in enumerate(traces[t]["trace"][:i],1):
            a=e["action"]
            args,result=typed(a,dict(e["inputs"]),e["output"],e["error"])
            v=err(trial.check_proposed_action(a,args))
            if j==i:
                print(json.dumps(dict(task=t,step=i,omitted=dropped,blocked_by=v)),file=out)
            elif v:
                dropped.append(j)
            else:
                trial.commit_action(a,args,result)
