from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import gnd_replay as g
data=json.loads(Path('samples.json').read_text())
def run(c):
    g.facts={f:[] for f in g.roles if f not in g.derived}
    g.task=c["task"]
    for i,e in enumerate(data[g.task]['trace'][:c['step']],1):
        args=dict(e['inputs'])
        if i==c['step']:
            args.update(c['patch'])
            assert e['action']==c['action']
            g.ingest(e['action'],args,None,i,False)
        else:g.ingest(e['action'],args,e['output'],i,e['error'])
    result=g.check()
    assert set(result.values())<={'pass','vacuous','fail'}
    return dict(id=c['id'],verdict=result)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=8) as pool,open('gnd.jsonl','w') as out:
        for row in pool.map(run,json.loads(Path('cases.json').read_text())):
            print(json.dumps(row),file=out,flush=True)
