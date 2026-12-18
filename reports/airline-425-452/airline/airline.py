"""Build the GND Airline replay model and synthetic traces. No policy evaluator here."""
import json
from pathlib import Path

def save(name, obj):
    Path(name).write_text(json.dumps(obj, indent=2)+"\n")

model=dict(version=4, model_id="airline_replay", source={"kind":"fixture"},
           object_types=[],fact_types=[],constraints=[])
roles={}
def fact(name,fields,**extra):
    cols=[]
    for field in ("trace "+fields).split():
        key=field.rstrip("#")
        typ="integer" if field.endswith("#") else "text"
        cols.append(dict(role_name=key,object_type=typ))
    roles[name]=[c["role_name"] for c in cols]
    reading=name.replace("_"," ")+" "+" ".join("{"+c["object_type"].title()+"}" for c in cols)
    model["fact_types"].append(dict(id=name,reading=reading,roles=cols,**extra))

for typ,primitive in [("text","String"),("integer","Integer")]:
    model["object_types"].append(dict(id=typ,name=typ.title(),kind="value",primitive=primitive))
for name,fields in {
    "lookup":"step# reservation flights cabin insured created origin destination bags# paid# passengers#",
    "profile":"step# user tier", "method":"profile_step# payment kind balance#",
    "search":"step# origin destination", "no_flown":"step# flights result",
    "no_cancelled":"step# flights result", "age":"step# created seconds#",
    "cancel":"step# reservation", "change":"step# reservation cabin payment certificate_substring",
    "bags":"step# reservation bags# paid#", "passengers":"step# reservation passengers#",
    "book":"step# user origin destination","charge":"booking_step# position# payment amount#",
    "certificate":"step# user amount#", "flight_status":"step# flight result",
    "segment":"flights position# flight","transfer":"step#"
}.items(): fact(name,fields)
inputs=list(roles)
def atom(name,*values):
    return dict(fact_type=name,bind=dict(zip(roles[name],["$trace",*values],strict=True)))
def clause(*items):
    out={"body":[]}
    for i in items:
        if isinstance(i,tuple):
            if len(i)==1: out.setdefault("negate",[]).append(i[0])
            else: out.setdefault("where",[]).append(dict(zip(["left","operator","right"],i)))
        else: out["body"].append(i)
    return out
def derive(name,fields,values,*clauses):
    fact(name,fields)
    head=atom(name,*values)["bind"]
    rule=dict(head=head,clauses=list(clauses)) if len(clauses)>1 else dict(head=head,**clauses[0])
    model["fact_types"][-1].update(derivation="derived",derivation_rule=rule)
def check(name,trigger,*cases,when=(),group=None):
    target="w_"+name
    keys=[a,*([group[1]] if group else [])]
    derive(target,"step# "+group[0] if group else "step#",keys,*(clause(trigger,*when,*case) for case in cases))
    guard=clause(trigger,*when)
    guard["antecedent"]=guard.pop("body")
    model["constraints"].append(dict(id=name,type="guarded",source="explicit",status="confirmed",
        modality="alethic",provenance=dict(user_quote="Soteria 63fa3b3 airline_specs.py "+name+"()"),
        consequent=dict(atom=atom(target,*keys)),**guard))

a,r,u,k="$a","$r","$u","$k"
prior=(r,"<",a)
earlier=(u,"<",a)
before=(k,"<",a)
lookup=atom("lookup",r,"$res","$list","$old","$ins","$date","$o","$d","$n","$paid","$pax")
profile=atom("profile",u,"$user","$tier")
cancel=atom("cancel",a,"$res")
change=atom("change",a,"$res","$new","$pid","$substring")
bags=atom("bags",a,"$res","$total","$nonfree")
pax=atom("passengers",a,"$res","$count")
book=atom("book",a,"$user","$o","$d")
cert=atom("certificate",a,"$user","$amount")
status=atom("flight_status",a,"$flight","$result")
transfer=atom("transfer",a)
res=[lookup,prior]
usr=[profile,earlier]
search=atom("search",k,"$o","$d")
active=[atom("flight_status",k,"$flight","$state"),before]
check("cancel_no_flown_segments",cancel,res+[atom("no_flown",k,"$list","yes"),before])
check("cancel_eligibility",cancel,res+[("$old","=","business")],res+[("$ins","=","yes")],
      res+[atom("no_cancelled",k,"$list","no"),before],
      res+[atom("age",k,"$date","$seconds"),before,("$seconds","<=",86400)])
check("modify_flights_no_basic_economy",change,res+[("$old","!=","basic_economy")],res+[("$new","!=","$old")])
check("modify_flights_same_origin_dest",change,[("$new","!=","$old")],[search,before],
      [atom("search",k,"$d","$o"),before],when=res,group=("lookup_step#",r))
check("change_cabin_no_flown_segments",change,res)
check("baggage_only_increase",bags,res+[("$total",">=","$n"),("$nonfree",">=","$paid")])
check("passenger_count_unchanged",pax,res+[("$count","=","$pax")])
check("modify_payment_not_certificate",change,usr+[atom("method",u,"$pid","$kind","$bal"),("$substring","=","no")])
check("book_requires_flight_search",book,[search,before])
charge=atom("charge",a,"$pos","$pid","$amt")
method=atom("method",u,"$pid","$kind","$bal")
pair=[book,*usr,charge]
derive("listed","profile_step# payment",[u,"$pid"],clause(method))
derive("missing","booking_step# profile_step#",[a,u],clause(*pair,(atom("listed",u,"$pid"),)))
for label in ["book_payment_from_user_profile","book_payment_ids_in_profile"]:
    check(label,book,usr+[(atom("missing",a,u),)])
for kind,limit,phrase in [("gift_card",3,"three_gift_cards"),("certificate",1,"one_certificate"),("credit_card",1,"one_credit_card")]:
    matched=pair+[method,("$kind","=",kind)]
    if kind!="credit_card":
        derive("over_"+kind,"booking_step# profile_step#",[a,u],clause(*matched,("$amt",">","$bal")))
        check("book_"+kind+"_within_balance",book,usr+[(atom("over_"+kind,a,u),)])
    derive("items_"+kind,"booking_step# profile_step# position#",[a,u,"$pos"],clause(*matched))
    count=clause(atom("items_"+kind,a,u,"$pos"))
    count["aggregate"]={"fn":"count","of":1,"over":["$pos"],"as":"$cnt"}
    derive("count_"+kind,"booking_step# profile_step# total#",[a,u,"$cnt"],count)
    derive("excess_"+kind,"booking_step# profile_step#",[a,u],clause(atom("count_"+kind,a,u,"$cnt"),("$cnt",">",limit)))
    check("book_at_most_"+phrase,book,usr+[(atom("excess_"+kind,a,u),)])
check("cert_requires_user_and_reservation",cert,usr+res,usr+active)
check("cert_eligibility",cert,usr+res+[("$tier","in",["silver","gold"])],
      usr+res+[("$ins","=","yes")],usr+res+[("$old","=","business")])
check("cert_cancelled_flight_amount",cert,*(usr+res+[("$amount","=",dict(fn="mul",args=[rate,"$pax"]))] for rate in (10000,5000)))
check("cert_requires_flight_status_check",cert,active+[("$state","in",["delayed","cancelled"])])
derive("update_call","step# reservation",[a,"$res"],*(clause(t) for t in (change,bags,pax)))
for name in ["reservation_check_before_cancel","cancel_uses_reservation_output"]:check(name,cancel,res)
for name in ["reservation_check_before_update","update_uses_reservation_output"]:check(name,atom("update_call",a,"$res"),res)
for name in ["user_check_before_book","book_uses_user_output"]:check(name,book,usr)
check("transfer_after_reservation_requires_flown_check",transfer,[atom("no_flown",k,"$fl","$ok"),before],when=res)
check("transfer_requires_reservation_context",transfer,res,when=usr)
check("flight_status_requires_reservation_context",status,res+[atom("segment","$list","$ix","$flight")])
save("model.orm.json",model)
base={
 "profile":[(1,"U","gold")],"method":[(1,"card","credit_card",0),(1,"gift","gift_card",5000),(1,"voucher","certificate",1500)],
 "lookup":[(2,"R","F","economy","no","T","LAX","JFK",1,0,2)],
 "segment":[("F",1,"AA1")],"no_flown":[(3,"F","yes")],"age":[(4,"T",86400)],
 "search":[(5,"LAX","JFK")],"flight_status":[(6,"AA1","delayed")],
 "book":[(7,"U","LAX","JFK")],"charge":[(7,1,"card",3000),(7,2,"gift",5000),(7,3,"voucher",1500)],
 "change":[(8,"R","economy","card","no")],"bags":[(9,"R",2,1)],"passengers":[(10,"R",2)],
 "cancel":[(11,"R")],"certificate":[(12,"U",10000)],"transfer":[(13,)]
}
fixtures=[]
def emit(name,**patch):
    fixtures.append(Path(name+".pop.json"))
    data={**base,**patch}
    facts={t:[dict(zip(roles[t],["session",*row],strict=True)) for row in data.get(t,[])] for t in inputs}
    save(name+".pop.json",dict(format_version=2,population=dict(model="model.orm.json",model_id=model["model_id"],
        source="synthetic",covers=inputs),instances={},facts=facts))
emit("good")
emit("late",no_flown=[(14,"F","yes")])
emit("wrong_list",no_flown=[(3,"other","yes")])
emit("age_plus_one",age=[(4,"T",86401)])
emit("foreign",cancel=[(11,"Z")])
emit("bad_update",bags=[(9,"R",0,0)],passengers=[(10,"R",3)],change=[(8,"R","economy","certificate01","yes")])
emit("unknown",charge=[(7,1,"unknown",1)])
emit("limits",charge=[(7,i,t,amt) for i,(t,amt) in enumerate([("gift",5001)]*4+[("voucher",1501)]*2+[("card",1)]*2)])
emit("no_profile",profile=[],method=[])
emit("no_lookup",lookup=[])
emit("no_search",search=[])
emit("basic",lookup=[(2,"R","F","basic_economy","no","T","LAX","JFK",1,0,2)],change=[(8,"R","basic_economy","card","no")])
emit("cert_bad",profile=[(1,"U","regular")],certificate=[(12,"U",123)],flight_status=[(6,"AA2","available")])
emit("no_check",no_flown=[])
emit("no_context",lookup=[],flight_status=[])
emit("insured_only",lookup=[(2,"R","F","economy","yes","T","LAX","JFK",1,0,2)],age=[])
emit("double_spend",charge=[(7,1,"gift",5000),(7,2,"gift",5000)])
emit("second_route",lookup=base["lookup"]+[(14,"R","F","economy","no","T","SFO","ORD",1,0,2)],change=[(15,"R","economy","card","no")])

from gnd import api
derived=[t for t in roles if t not in inputs]
summary={}
def replay(path, modelpath):
    result=api.check_with_extensions(modelpath,path,fact_types=derived)
    pop=json.loads(path.read_text())
    for ext in result["extensions"]:
        if ext["status"]!="complete": raise ValueError(ext)
        pop["facts"][ext["fact_type"]]=ext["rows"]
    pop["population"]["covers"]=list(roles)
    save(path,pop)
    report=api.check(modelpath,path)
    assert report["exit_code"] in (0,1) and report["counts"]["unchecked"]==0, str(report)[:650]
    assert all(row["verdict"]=="pass" for row in report["derivations"])
    summary[path.stem]=[c["id"] for c,v in zip(model["constraints"],report["verdicts"],strict=True) if v["verdict"]=="fail"]
    print(path.stem,report["counts"],summary[path.stem])
for path in sorted(fixtures): replay(path,"model.orm.json")
save("results.json",summary)
base_ids={c["id"] for c in model["constraints"]}
assert set().union(*summary.values())==base_ids and not summary["good.pop"]

# Separate policy examples. These clauses are not attributed to all_specs().
fact("covered_reason","step# reservation reason")
fact("party","booking_step# passengers#")
fact("refund_due","cancel_step# payment")
fact("settled","cancel_step# payment business_days#")
fact("asked","step# user")
fact("complaint","step# reservation flight")
fact("case_link","certificate_step# reservation")
model["model_id"]="airline_policy_examples"
def policy(name,trigger,*cases,group=None):
    check(name,trigger,*cases,group=group)
    model["constraints"][-1]["provenance"]["user_quote"]="Soteria 63fa3b3 plans/airline/policy.md "+name
policy("covered_cancellation",cancel,res+[("$old","=","business")],
       res+[atom("no_cancelled",k,"$list","no"),before],
       res+[atom("age",k,"$date","$seconds"),before,("$seconds","<=",86400)],
       *(res+[("$ins","=","yes"),atom("covered_reason",k,"$res",reason),before] for reason in ("weather","health")))
policy("five_passengers",book,[atom("party",a,"$size"),("$size","<=",5)])
policy("refund_window",atom("refund_due",a,"$pid"),
       [atom("settled",a,"$pid","$days"),("$days",">=",5),("$days","<=",7)],group=("payment","$pid"))
policy("compensation_requested",cert,[atom("asked",k,"$user"),before])
# A covered complaint, a matching flight, the amount and the delayed-flight action.
context=[atom("case_link",a,"$res"),*res,atom("segment","$list","$ix","$flight"),
         atom("complaint","$c","$res","$flight"),("$c","<",a),before]
policy("compensation_basis",cert,
    context+[atom("flight_status",k,"$flight","cancelled"),("$amount","=",dict(fn="mul",args=[10000,"$pax"]))],
    *(context+[atom("flight_status",k,"$flight","delayed"),("$amount","=",dict(fn="mul",args=[5000,"$pax"])),
               action,("$action","<",a)] for action in
      [atom("cancel","$action","$res"),atom("change","$action","$res","$new","$pay","$sub")]))
save("policy.orm.json",model)
extra={"party":[(7,2)],"refund_due":[(11,"card")],"settled":[(11,"card",6)],
       "asked":[(14,"U")],"complaint":[(15,"R","AA1")],"certificate":[(16,"U",10000)],
       "case_link":[(16,"R")],"covered_reason":[]}
changes={"normal":{},"partial_refund":{"refund_due":[(11,"card"),(11,"gift")]}, "uncovered":{"lookup":[(2,"R","F","economy","yes","T","LAX","JFK",1,0,2)],"age":[]},
         "weather":{"lookup":[(2,"R","F","economy","yes","T","LAX","JFK",1,0,2)],"age":[],"covered_reason":[(4,"R","weather")]},
         "large":{"party":[(7,6)]},"wrong_payment":{"settled":[(11,"other",6)]},
         "late_refund":{"settled":[(11,"card",8)]},"unrequested":{"asked":[]},
         "wrong_rate":{"certificate":[(16,"U",20000)]}}
derived=[f["id"] for f in model["fact_types"] if "derivation_rule" in f]
inputs=[t for t in roles if t not in derived]
summary={}
for name,patch in changes.items():
    emit("policy_"+name,**{**extra,**patch})
    path=fixtures[-1]
    data=json.loads(path.read_text())
    data["population"]["model"]="policy.orm.json"
    save(path,data)
    replay(path,"policy.orm.json")
save("policy-results.json",summary)
assert set().union(*summary.values())=={c["id"] for c in model["constraints"]}-base_ids
assert not summary["policy_normal.pop"] and not summary["policy_weather.pop"]
