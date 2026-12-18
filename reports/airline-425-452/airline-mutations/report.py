import json,csv
from collections import Counter
from pathlib import Path
def load(files):
    rows=[json.loads(l) for file in files for l in Path(file).read_text().splitlines()]
    res={r['id']:r for r in rows}
    assert len(res)==len(rows)
    return res
def save(file,rows):
    with open(file,"w") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def names(ids):return ';'.join(sorted(ids))
cases=json.loads(Path('cases.json').read_text())
targets={r['rule'] for r in csv.DictReader(open('coverage.csv')) if r['guard_blocks']=='0'}
sg=load(sorted(Path('.').glob('sg-*.jsonl')))
gnd=load(['gnd.jsonl'])
assert len(cases)==len(gnd)==len(sg) and set(sg)==set(gnd)=={c['id'] for c in cases}
rows=[]; details=[]; seen=set()
for c in cases:
    k=c['id'];s=sg[k];g=gnd[k]['verdict']
    fail={r for r in g if g[r]=='fail'}
    other=set(s['errors'])
    expect=set(c['expected'])
    if c['mutation']=='original':seen.add((c['task'],c['step']))
    assert (c['task'],c['step']) in seen
    first=s['first'][0] if s['first'] else ''
    rows.append(dict(case_id=k,call_id=c['call_id'],action=c['action'],mutation=c['mutation'],expected_targets=names(expect),
        gnd=names(fail),guard_first=first,guard_all=names(other),delta=names(fail^other),
        missing=names(expect-(fail&other)),notes=len(s['notes'])))
    for r in sorted(g):
        details.append(dict(case_id=k,rule=r,expected=r in expect,gnd=g[r],indexed=r in s['indexed'],guard_failure=r in other,guard_first=r==first))
save('cases.csv',rows);save('rules.csv',details)
summ=[]
for r in sorted(targets):
    subset=[q for q in details if q['rule']==r and q['expected']]
    summ.append(dict(rule=r,example=subset[0]['case_id'],targeted=len(subset),
        gnd=sum(q['gnd']=='fail' for q in subset),guard=sum(q['guard_failure'] for q in subset),
        first=sum(q['guard_first'] for q in subset),total=sum(q['gnd']=='fail' and q['rule']==r for q in details)))
save('targets.csv',summ)
print(Counter('original' if r['mutation']=='original' else 'negative' if r['expected_targets'] else 'control' for r in rows))
print('prefixes and trials',len(seen),len({t for t,i in seen}))
print('delta',sum(bool(r['delta']) for r in rows),'missing',sum(bool(r['missing']) for r in rows),'notes',sum(r['notes'] for r in rows))
print('outcomes',Counter((bool(r['expected_targets']),bool(r['gnd']),bool(r['guard_first'])) for r in rows))
print('fails',Counter(q['rule'] for q in details if q['gnd']=='fail'))
print('multiple',sum(';' in r['gnd'] for r in rows))
print('diagnostic extra',Counter((r['mutation'],r['delta']) for r in rows if r['delta']))
