import json
from pathlib import Path
data=json.loads(Path("sot/tests/fixtures/trace_samples.json").read_text())
sigs=[["get_reservation_details",a] for a in ["cancel_reservation","transfer_to_human_agents"]]+[["get_user_details","get_reservation_details","update_reservation_passengers"]]
for sim in json.loads(Path("official.json").read_text())["simulations"]:
    calls=[c for m in sim["messages"] for c in (m.get("tool_calls") or [])]
    if [c["name"] for c in calls] not in sigs: continue
    results=[m for m in sim["messages"] if m["role"]=="tool"]
    rows=[]
    for c,m in zip(calls,results,strict=True):
        assert c["id"]==m["id"] and not m["error"]
        action=c["name"]
        y=m["content"]
        if action!="transfer_to_human_agents":
            y=json.loads(y)
            y["__type__"]="User" if action=="get_user_details" else "Reservation"
        rows.append(dict(action=action,inputs=list(c["arguments"].items()),output=y))
    data[f'tau-{sim["task_id"]}-{sim["trial"]}']=dict(trace=rows,simulation=sim["id"])
Path("samples.json").write_text(json.dumps(data))
