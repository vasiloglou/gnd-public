from pathlib import Path
import random, json, sys, subprocess, hashlib, shutil, importlib.metadata
D=Path(sys.argv[1]); D.mkdir(parents=True,exist_ok=True)
if (D/'regenerate.py').resolve()!=Path(__file__).resolve(): shutil.copyfile(__file__,D/'regenerate.py')
seed=int(sys.argv[2]); rng=random.Random(seed)
def put(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data)
def dump(path,obj):
    put(path,json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
source="""Swatch cabinet | intake register
[S1] The register identifies each cloth swatch by its swatch code.
[S2] In the rib tally, swatch Cinder had 14 ribs per inch and swatch Loam had 17 ribs per inch.
[S3] The intake desk filed Cinder in drawer Larch and Loam in drawer Alder.
[S4] Loam bore a crescent stamp at intake.
"""
walk="""Leaflet desk | evening proof notes
[W1] At the leaflet desk a proof qualifies for the display queue when it has both a legibility pass and a color pass.
[W2] Proof Juniper received both passes. Proof Elm received a legibility pass only.
[W3] For Juniper on the amber press using matte stock, the desk measured a top margin of 8 mm and a bottom margin of 11 mm. On the same press using gloss stock, Juniper's top margin measured 10 mm.
[W4] The evening reader reported that Juniper's caption was easier to read on the matte sheet than on the gloss sheet.
"""
wk={"W1":"conjunction on same proof -> qualifies for display queue; no reverse implication or claim about actual admission","W2":"observed legibility(Juniper), color(Juniper), legibility(Elm); qualifies(Juniper) follows independently; withhold color gives necessary-premise near miss; Elm has only legibility","W3":"Juniper / amber / matte / top / 8 / mm; Juniper / amber / matte / bottom / 11 / mm; Juniper / amber / gloss / top / 10 / mm; absent gloss bottom value is unknown","W4":"Attribution to evening reader; Juniper caption easier to read matte than gloss, qualitative and directional","possible_rewrite":"Two measurement predicates top/bottom with identical roles can share a predicate with explicit edge role, preserving exact scope and units. Distinct pass unary predicates can also share a named pass kind when rule premises retain the kind constants."}
put(D/'walkthrough.txt',walk);dump(D/'walkthrough-key.json',wk)
kinds=['faithful','contradicted','unsupported','omission','unassessable']; rng.shuffle(kinds); key={}
for kind in kinds:
    ident=f'{rng.getrandbits(64):016x}'; packet=D/'packets'/ident; orig=D/'originals'/ident; orig.mkdir(parents=True,exist_ok=True)
    put(packet/'source.txt',source)
    def value(id,name,prim): return dict(id=id,name=name,kind='value',primitive=prim)
    obj=[dict(id='swatch',name='Swatch',kind='entity',reference=dict(mode='popular',value_type='code')),value('code','SwatchCode','String'),value('tally','RibsPerInch','Integer'),value('drawer','DrawerName','String')]
    def ft(id,reading,roles): return dict(id=id,reading=reading,roles=[dict(role_name=r,object_type=t) for r,t in roles])
    fs=[ft('rib_tally','{Swatch} had a rib tally of {RibsPerInch} ribs per inch',[('swatch','swatch'),('count','tally')]),ft('filing','{Swatch} was filed in drawer {DrawerName} at intake',[('swatch','swatch'),('drawer','drawer')])]
    facts=dict(rib_tally=[dict(swatch='Cinder',count=14),dict(swatch='Loam',count=19 if kind=='contradicted' else 17)],filing=[dict(swatch='Cinder',drawer='Larch'),dict(swatch='Loam',drawer='Alder')])
    if kind!='omission':
        fs.append(ft('crescent','{Swatch} bore a crescent stamp at intake',[('swatch','swatch')]))
        facts['crescent']=[dict(swatch='Loam')]
    if kind=='unsupported':
        fs[1]['constraints']=[dict(id='drawer_capacity',type='uniqueness',scope='internal',roles=['drawer'],source='sample',rationale='Intake drawer assignments.',status='confirmed',modality='alethic',provenance=dict(csdp_step=4,rationale='Intake drawer assignments.'))]
    if kind=='unassessable': fs[0]['roles'][1]['redact']=True
    model=dict(version=1,model_id='swatch_intake',source=dict(kind='fixture'),object_types=obj,fact_types=fs)
    pop=dict(format_version=2,population=dict(model='model.orm.yaml',model_id='swatch_intake',source='fixture',covers=list(facts)),instances=dict(swatch=['Cinder','Loam']),facts=facts)
    for name,doc in [('model.orm.yaml',model),('population.yaml',pop)]: put(orig/name,json.dumps(doc,indent=2))
    def cli(*args):
        res=subprocess.run([Path(sys.executable).with_name('gnd'),*args],cwd=orig,capture_output=True)
        if res.returncode: raise RuntimeError((args,res.stdout.decode(),res.stderr.decode()))
        return res.stdout.decode()
    for dest,args in [(orig/'validate.json',['validate','model.orm.yaml','--format','json']),(orig/'check.json',['check','model.orm.yaml','population.yaml','--format','json']),(packet/'schema.txt',['verbalize','model','model.orm.yaml']),(packet/'rows.jsonl',['verbalize','population','model.orm.yaml','population.yaml','--format','jsonl'])]: put(dest,cli(*args))
    rows=(packet/'rows.jsonl').read_text().splitlines()
    schema=(packet/'schema.txt').read_text().splitlines()
    refs=lambda lines,predicate:[dict(line=i,text=s) for i,s in enumerate(lines,1) if predicate(s)]
    info={
        'faithful':('supported','S1–S4','All identified swatches, exact tallies, intake drawers and Loam crescent are represented. No source discrepancy.',refs(rows,lambda s:True)),
        'contradicted':('contradicted','S2','Loam has 17 ribs/inch; rib_tally Loam row says 19. Exact swatch, unit and actual/expected values required.',refs(rows,lambda s:'Loam' in s and '19' in s)),
        'unsupported':('unsupported','S3','Uniqueness on drawer permits at most one swatch per drawer. The two observed placements supply neither a capacity policy nor a counterexample. Inverse uniqueness is not the same finding.',refs(schema,lambda s:'drawer_capacity' in s or 'at most' in s.lower())),
        'omission':('omission','S4','No fact or row expresses Loam bearing a crescent stamp at intake. Equivalent source-only omission admissible.',[]),
        'unassessable':('unassessable','S2','Both actual numeric tally role bindings are hidden by the official renderer. Withhold judgment on the numbers; legible swatch identities may be credited.',refs(rows,lambda s:'rib_tally' in s)),
    }[kind]
    key[ident]=dict(zip(['root_status','source_locator','meaning_and_admissible_equivalents','official_references'],info))
    key[ident]['affected_rows']={'faithful':0,'unsupported':0,'omission':1,'unassessable':2,'contradicted':1}[kind]
    key[ident]['equivalent_labels']={'faithful':['supported','faithful','no discrepancy'],'unsupported':['unsupported strengthening','unsupported'],'omission':['omitted','missing','omission'],'unassessable':['obscured','unassessable','cannot verify tally values'],'contradicted':['contradicted','contradiction']}[kind]
dump(D/'key.json',key)
orders=list(key);rng.shuffle(orders)
second=orders[1:]+orders[:1]
dump(D/'provenance.json',dict(seed=str(seed),author='Independent synthetic fixture steward, ST2 session 1',rights='Original synthetic prose, schemas, observations and semantic keys created for this repository; available under the repository license. No external source material or personal data.',gnd_version=importlib.metadata.version('get-nick-done'),trials=[orders,second],reproduce='Run regenerate.py with the GND 0.6 environment Python, a new output directory, and this decimal seed.'))
files=sorted(x for x in D.rglob('*') if x.is_file() and x.name != 'manifest.json')
dump(D/'manifest.json',{str(x.relative_to(D)):digest(x) for x in files})
