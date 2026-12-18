import json,csv,copy
from pathlib import Path
data=json.loads(Path("samples.json").read_text())
targets=[c['rule'] for c in csv.DictReader(open('coverage.csv')) if c['guard_blocks']=='0']
assert len(targets)==13
cases=[]
def add(label,expected=(),**patch):
    assert set(expected)<=set(targets)
    assert all(x[k]!=v for k,v in patch.items())
    cases.append(dict(id=f"{task}:{i}:{label}",task=task,step=i,action=a,mutation=label,
                      expected=list(expected),patch=patch,call_id=event['call_id'],simulation=data[task]['simulation']))
def pays(ids,amount=1):
    return [dict(payment_id=p,amount=amount) for p in ids]
def fresh(value,known):
    candidate=value+"-unseen"
    assert candidate not in known
    return candidate
for row in csv.DictReader(open("steps.csv")):
    task=row["task_trial"];i=int(row["step"]);a=row["action"]
    if a not in {"update_reservation_flights","update_reservation_baggages","update_reservation_passengers","book_reservation"}:continue
    if row["tool_error"]!="False" or row["gnd_whole_pre"]!="False" or row["guard_block"]!="False":continue
    history=data[task]["trace"][:i-1]
    event=data[task]["trace"][i-1]
    assert event['call_id']==row['call_id'] and a==event['action']
    x=dict(event["inputs"])
    add("original")
    if a=="book_reservation":
        profiles=[e["output"] for e in history if e["action"]=="get_user_details" and not e['error']]
        us=[u["payment_methods"] for u in profiles if u["user_id"]==x["user_id"]]
        assert us
        add("unknown_user",["user_check_before_book","book_uses_user_output"],user_id=fresh(x["user_id"],{u["user_id"] for u in profiles}))
        pm=copy.deepcopy(x["payment_methods"])
        pm[0]["payment_id"]=fresh(pm[0]["payment_id"],{p for methods in us for p in methods})
        add("unknown_payment",["book_payment_from_user_profile","book_payment_ids_in_profile"],payment_methods=pm)
        common=set.intersection(*(set(m) for m in us))
        def of_type(t):return sorted(p for p in common if all(m[p]["source"]==t for m in us))
        gifts=[p for p in of_type("gift_card") if min(m[p]["amount"] for m in us)>=4]
        if gifts:
            add("three_gift_entries",payment_methods=pays([gifts[0]]*3))
            add("four_gift_entries",["book_at_most_three_gift_cards"],payment_methods=pays([gifts[0]]*4))
        credit=of_type("credit_card")
        if credit:
            add("one_credit",payment_methods=pays(credit[:1]))
            add("two_credit_entries",["book_at_most_one_credit_card"],payment_methods=pays([credit[0]]*2))
        if len(credit)>1:add("two_distinct_credit",["book_at_most_one_credit_card"],payment_methods=pays(credit[:2]))
        cert=[p for p in of_type("certificate") if max(m[p]["amount"] for m in us)>0]
        if cert:
            p=cert[0]; limit=max(m[p]["amount"] for m in us)
            assert int(limit)==limit
            if pays([p],int(limit))!=x["payment_methods"]:add("at_balance",payment_methods=pays([p],int(limit)))
            add("over_balance",["book_certificate_within_balance"],payment_methods=pays([p],int(limit)+1))
    else:
        res=[e["output"] for e in history if e["action"]=="get_reservation_details" and not e["error"]]
        refs=[v for v in res if v["reservation_id"]==x["reservation_id"]]
        assert refs
        expected=["reservation_check_before_update","update_uses_reservation_output"]
        if a=="update_reservation_flights":expected+=["change_cabin_no_flown_segments"]
        add("unknown_reservation",expected,reservation_id=fresh(x["reservation_id"],{v["reservation_id"] for v in res}))
        if a=="update_reservation_flights" and all(v["cabin"]=="basic_economy" for v in refs):
            add("keep_basic",["modify_flights_no_basic_economy"],cabin="basic_economy")
        if a=="update_reservation_passengers":
            passengers=x["passengers"]
            assert len(passengers)+1 not in {len(v["passengers"]) for v in refs}
            add("one_more_passenger",["passenger_count_unchanged"],passengers=passengers+[passengers[0]])
        if a=="update_reservation_baggages" and min(v["total_baggages"] for v in refs)>0:
            add("remove_bags",["baggage_only_increase"],total_baggages=0,**({"nonfree_baggages":0} if x["nonfree_baggages"] else {}))
assert set(targets)==set().union(*(set(c['expected']) for c in cases))
Path('cases.json').write_text(json.dumps(cases,indent=2))
from collections import Counter
print(len(cases),Counter(c['mutation'] for c in cases))
