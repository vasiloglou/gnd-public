import json
from gnd import api
T=lambda *r:[dict(role_name=n.rstrip('#'),object_type='integer' if n.endswith('#') else 'text') for n in r]
F={}
def fact(i,*r,**k):
    F[i]=[x['role_name'] for x in T(*r)]
    return dict(id=i,reading=i.replace('_',' ')+' '+' '.join('{Integer}' if n.endswith('#') else '{Text}' for n in r),roles=T(*r),**k)
def A(t,*v): return dict(fact_type=t,bind=dict(zip(F[t],v,strict=True)))
def C(l,o,r): return dict(left=l,operator=o,right=r)
fts=[fact('lookup','trace','step#','reservation','flights'),fact('checked','trace','step#','reservation','flights'),
 fact('check_result','trace','step#','result'),fact('cancel','trace','step#','reservation'),
 fact('book','trace','step#','user'),fact('charge','trace','step#','position#','payment'),
 fact('profile','trace','step#','user'),fact('method','trace','step#','payment')]
fts.append(fact('unlisted','trace','step#','profile_step#'))
b=[A('book','$t','$a','$u'),A('profile','$t','$p','$u'),A('charge','$t','$a','$i','$m')]
fts[-1].update(derivation='semiderived',derivation_rule=dict(head=dict(trace='$t',step='$a',profile_step='$p'),body=b,negate=[A('method','$t','$p','$m')]))
fts.append(fact('eligible_profile','trace','step#','profile_step#'))
fts[-1].update(derivation='semiderived',derivation_rule=dict(head=dict(trace='$t',step='$a',profile_step='$p'),body=b[:2],negate=[A('unlisted','$t','$a','$p')]))
def G(i,ante,cons): return dict(id=i,type='guarded',modality='alethic',source='explicit',status='confirmed',provenance={'user_quote':i},antecedent=ante,consequent=cons)
can=[A('cancel','$t','$a','$r')]
look=[A('lookup','$t','$l','$r','$f')]
cs=[G('printed_a01',can,{'exists':dict(atoms=look+[A('checked','$t','$k','$x','$f'),A('check_result','$t','$k','true')],where=[C('$l','<','$a'),C('$k','<','$a')])}),
    G('strict_a01',can,{'exists':dict(atoms=look+[A('checked','$t','$k','$r','$f'),A('check_result','$t','$k','true')],where=[C('$l','<','$a'),C('$k','<','$a')])}),
    G('per_payment_a09',[b[0],b[2]],{'exists':dict(atoms=[b[1],A('method','$t','$p','$m')],where=[C('$p','<','$a')])}),
    G('same_lookup_a09',[b[0]],{'exists':dict(atoms=[b[1],A('eligible_profile','$t','$a','$p')],where=[C('$p','<','$a')])}),
]
m=dict(version=4,model_id='premise',source={'kind':'fixture'},object_types=[dict(id='text',name='Text',kind='value',primitive='String'),dict(id='integer',name='Integer',kind='value',primitive='Integer')],fact_types=fts,constraints=cs)
json.dump(m,open('m.json','w'),indent=1)
def run(n,covers=None,**fx):
    asserted=[k for k in F if k not in('unlisted','eligible_profile')]
    pop=dict(format_version=2,population=dict(model='m.json',model_id='premise',source='synthetic',covers=covers or asserted),instances={},facts={k:[dict(zip(F[k],['T',*row],strict=True)) for row in fx.get(k,[])] for k in asserted})
    json.dump(pop,open(n+'.pop.json','w'))
    r=api.check('m.json',n+'.pop.json')
    print(n,r.get('exit_code'),{(v.get('constraint_ref')):v['verdict'] for v in r.get('verdicts',[])} or json.dumps(r)[:600])
v=api.validate('m.json'); print('validate',v['exit_code'],str(v)[:500] if v['exit_code'] else '')
print({i:c['id'] for i,c in enumerate(cs)})
L=[(1,'R1','F1')]
run('match',lookup=L,checked=[(2,'R1','F1')],check_result=[(2,'true')],cancel=[(3,'R1')])
run('wrong_resv_same_flights',lookup=L,checked=[(2,'R2','F1')],check_result=[(2,'true')],cancel=[(3,'R1')])
run('late',lookup=L,checked=[(4,'R1','F1')],check_result=[(4,'true')],cancel=[(3,'R1')])
run('flown',lookup=L,checked=[(2,'R1','F1')],check_result=[(2,'false')],cancel=[(3,'R1')])
run('no_result_row',lookup=L,checked=[(2,'R1','F1')],cancel=[(3,'R1')])
run('no_result_uncovered',covers=[k for k in F if k not in('unlisted','eligible_profile','check_result')],lookup=L,checked=[(2,'R1','F1')],cancel=[(3,'R1')])
run('split_profiles',profile=[(1,'U'),(2,'U')],method=[(1,'m1'),(2,'m2')],book=[(3,'U')],charge=[(3,1,'m1'),(3,2,'m2')])

run('one_profile',profile=[(1,'U')],method=[(1,'m1'),(1,'m2')],book=[(3,'U')],charge=[(3,1,'m1'),(3,2,'m2')])
