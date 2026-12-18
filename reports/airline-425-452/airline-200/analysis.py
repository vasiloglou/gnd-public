import csv,json
from pathlib import Path
from collections import Counter
def read(name):return list(map(json.loads,Path(name+".jsonl").read_text().splitlines()))
def key(row):return (row["task"],row["step"])
def save(name,data):
    with open(name+".csv","w") as out:
        w=csv.DictWriter(out,fieldnames=list(data[0]))
        w.writeheader();w.writerows(data)
m=json.loads(Path("model.orm.json").read_text())
triggers={"cancel_reservation":"cancel","update_reservation_flights":"change","update_reservation_passengers":"passengers","update_reservation_baggages":"bags","book_reservation":"book","send_certificate":"certificate","transfer_to_human_agents":"transfer","get_flight_status":"flight_status"}
updates=next(t for t in m["fact_types"] if t["id"]=="update_call")
actions={q["body"][0]["fact_type"] for q in updates["derivation_rule"]["clauses"]}
samples=json.loads(Path("samples.json").read_text())
guards={key(r):r for i in range(4) for r in read("part-"+str(i))}
probes={key(r):set(r["failures"]) for r in read("probe")}
assert len(probes)==281
rows=list(csv.DictReader(open("steps.csv")))
for row in rows:
    k=(row["task_trial"],int(row["step"]))
    s=guards[k]
    t=triggers.get(row["action"])
    roots={t}
    if t in actions:roots.add("update_call")
    rules={c['id'] for c in m['constraints'] if c["antecedent"][0]["fact_type"] in roots}
    assert rules==set(s['safety'])
    fresh=probes.get(k,set())
    assert fresh<=set(s["blocked"])
    row["current_call_failures"]=";".join(sorted(fresh))
    row["current_only_difference"]=bool(s['pre'])!=bool(fresh)
    row["prior_only_rules"]=";".join(sorted(set(s["blocked"])-fresh))
    if row["action"] in {"send_certificate","get_flight_status"}:
        events=samples[k[0]]["trace"][:k[1]]
        calls=[e for e in events if e['action']=="get_flight_status"]
        prior=[e["output"] for e in events if e["action"]=="get_reservation_details"]
        if row["action"]=="get_flight_status":
            f=dict(events[-1]["inputs"])["flight_number"]
            valid=any(seg["flight_number"]==f for r in prior for seg in r["flights"])
            assert valid==(not fresh)
        else:
            print(k,dict(events[-1]["inputs"])["amount"],'pax',[len(r['passengers']) for r in prior],set(e["output"] for e in calls),row["current_call_failures"])
save("steps",rows)
save("five",[r for r in rows if r["action"] in {"get_flight_status","send_certificate"}])
save("discrepancies",[r for r in rows if r["raw_difference"]=="True" or r["current_only_difference"]])
for label,filtered in [('whole',[r for r in rows if r["raw_difference"]=="True"]),('current',[r for r in rows if r["current_only_difference"]]),('rules',[r for r in rows if r['prior_only_rules']])]:
    print(label,len(filtered),len({r["task_trial"] for r in filtered}),Counter(r["action"] for r in filtered))
for r in rows:
    if r['action']=="get_flight_status" and r["guard_block"]=="True":print(r['task_trial'],r['step'],r['current_call_failures'])
print('fresh',Counter(k for f in probes.values() for k in f))
print('tool errors',Counter(r['guard_block'] for r in rows if r["tool_error"]=="True"))
print('raw unindexed',sum(not r['indexed'] and r['raw_difference']=='True' for r in rows))
print('total indexed',sum(len(s["safety"]) for s in guards.values()))
