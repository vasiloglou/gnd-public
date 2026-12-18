import json
from pathlib import Path
from decimal import Decimal
from gnd import api
model=Path("model.orm.json")
m=json.loads(model.read_text())
roles={f["id"]:[r["role_name"] for r in f["roles"]] for f in m["fact_types"]}
derived=[f["id"] for f in m["fact_types"] if "derivation_rule" in f]
ids=[c["id"] for c in m["constraints"]]
def cents(n):
    d=Decimal(str(n))*100
    assert d==int(d)
    return int(d)
def flights(rows):
    return json.dumps([row["flight_number"] for row in rows],separators=(",",":"))
def add(t,*args):
    row=dict(zip(roles[t],[task,*args],strict=True))
    if row not in facts[t]: facts[t].append(row)
def ingest(action,x,y,i,failed):
    if action=="get_user_details" and failed:return "failed_read"
    if action in {"list_all_airports","calculate"}:return "unmodeled"
    if action=="send_certificate":add("certificate",i,x["user_id"],cents(x["amount"]))
    elif action=="get_flight_status":add("flight_status",i,x["flight_number"],y)
    elif action=="get_user_details":
        add("profile",i,x["user_id"],y["membership"])
        for pid,v in y["payment_methods"].items():
            add("method",i,pid,v["source"],cents(v.get("amount",0)))
    elif action=="get_reservation_details":
        key=flights(y["flights"])
        add("lookup",i,x["reservation_id"],key,y["cabin"],y["insurance"],y["created_at"],y["origin"],y["destination"],y["total_baggages"],y["nonfree_baggages"],len(y["passengers"]))
        for j,flight in enumerate(y["flights"]):add("segment",key,j,flight["flight_number"])
    elif action=="check_no_flown":add("no_flown",i,flights(x["flights"]),"yes" if y else "no")
    elif action=="hours_difference":
        sec=Decimal(str(y))*3600
        assert abs(sec-round(sec))<Decimal("0.000001")
        add("age",i,x["date_from"],round(sec))
    elif action=="cancel_reservation":add("cancel",i,x["reservation_id"])
    elif action in ("search_direct_flight","search_onestop_flight"):add("search",i,x["origin"],x["destination"])
    elif action=="book_reservation":
        add("book",i,x["user_id"],x["origin"],x["destination"])
        for j,p in enumerate(x["payment_methods"]):add("charge",i,j,p["payment_id"],cents(p["amount"]))
    elif action=="update_reservation_flights":add("change",i,x["reservation_id"],x["cabin"],x["payment_id"],"yes" if "certificate" in x["payment_id"] else "no")
    elif action=="update_reservation_baggages":add("bags",i,x["reservation_id"],x["total_baggages"],x["nonfree_baggages"])
    elif action=="update_reservation_passengers":add("passengers",i,x["reservation_id"],len(x["passengers"]))
    elif action=="transfer_to_human_agents":add("transfer",i)
    elif action=="noop" or action.startswith(("$llm_eval_","__invoke_")):return "internal"
    else:raise ValueError(action)
    return "tool"
def check():
    pop={"format_version":2,"population":{"model":model.name,"model_id":m["model_id"],"source":"synthetic","covers":list(facts)},"instances":{},"facts":facts.copy()}
    path=Path(f"prefix{os.getpid()}.pop.json")
    path.write_text(json.dumps(pop))
    for e in api.check_with_extensions(model,path,fact_types=derived)["extensions"]:
        assert e["status"]=="complete",e
        pop["facts"][e["fact_type"]]=e["rows"]
    pop["population"]["covers"]=list(roles)
    path.write_text(json.dumps(pop))
    report=api.check(model,path)
    assert all(v["verdict"]=="pass" for v in report["derivations"])
    return dict(zip(ids,[v["verdict"] for v in report["verdicts"]],strict=True))
import os
from concurrent.futures import ProcessPoolExecutor
def execute(item):
    global facts,task
    task,tr=item
    facts={f:[] for f in roles if f not in derived}
    last=check()
    rows=[]
    for i,event in enumerate(tr["trace"],1):
        action=event["action"]
        x=dict(event["inputs"])
        if action=="get_flight_status":
            ingest(action,x,"pending",i,False)
            proposal=check()
            facts["flight_status"].pop()
        kind=ingest(action,x,event["output"],i,event["error"])
        current=check() if kind=="tool" else last
        if action!="get_flight_status":
            proposal=last if action in {"get_user_details","get_reservation_details"} else current
        rows.append(dict(task=task,step=i,action=action,kind=kind,pre=proposal,verdicts=current))
        last=current
    return rows
if __name__=="__main__":
    data=json.loads(Path("samples.json").read_text())
    with ProcessPoolExecutor(max_workers=12) as pool,open("gnd.jsonl","w") as out:
        for group in pool.map(execute,data.items()):
            for row in group:print(json.dumps(row),file=out,flush=True)
