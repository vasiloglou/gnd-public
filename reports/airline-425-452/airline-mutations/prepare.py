import json
from pathlib import Path
src=json.loads(Path("official.json").read_text())["simulations"]
data={}
for sim in sorted(src,key=lambda s:(int(s['task_id']),s['trial'])):
    calls=[c for m in sim["messages"] for c in (m.get("tool_calls") or [])]
    results=[m for m in sim["messages"] if m["role"]=="tool"]
    rows=[]
    for c,m in zip(calls,results,strict=True):
        assert c["id"]==m["id"]
        action=c["name"]
        y=m["content"]
        if not m["error"]:
            try:y=json.loads(y)
            except json.JSONDecodeError:pass
        rows.append(dict(action=action,inputs=list(c["arguments"].items()),output=y,error=m["error"],call_id=c["id"]))
    key=f'{sim["task_id"]}/{sim["trial"]}'
    assert key not in data
    data[key]=dict(trace=rows,simulation=sim["id"])
assert len(data)==200 and sum(len(t['trace']) for t in data.values())==1531
Path("samples.json").write_text(json.dumps(data))
