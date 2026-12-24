import json
from gnd import api
m=json.load(open('m.json'))
for c in m['constraints']:
    if c['id']=='same_lookup_a09':
        c['consequent']={'any_of':[c['consequent'],{'comparison':{'left':'$a','operator':'<','right':0}}]}
json.dump(m,open('m5.json','w'))
for n in('one_profile','split_profiles'):
    p=json.load(open(n+'.pop.json')); h=('unlisted','eligible_profile')
    p['population']['covers']=[c for c in p['population']['covers'] if c not in h]
    for k in h: p['facts'].pop(k,None)
    json.dump(p,open('t.pop.json','w')); r=api.check('m5.json','t.pop.json')
    print(n,'exit',r['exit_code'],r['counts'],[v['verdict'] for v in r['verdicts']],[(d['message'][:70],d['verdict']) for d in r['derivations']])
