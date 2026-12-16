# Close observations after round one

The code at 385d77ac is unchanged. These observations supplement the [integrated results](results.md). They do not extend the frozen admission matrix. Only a private injected adapter was used for the two lifecycle probes. DuckDB is its reserved slot, with no actual DuckDB execution.

The 18 materialized case IDs equal both the frozen manifest and hand-answer sets. Reversing the fact and object declarations and reversing each relation's input rows preserved every expected result on both calculator paths. The negative recursion control stopped at validation. With Python calculation forbidden, the optional adapter rejected the exact Decimal sum on a Rational key before execution. In one request it withheld the opaque head and returned the independently inferred semiderived row. The recorded fallback call count was zero.

The two independent pytest processes ran concurrently. Each reported 33.94 seconds. The 74-test [focused log](direct.txt) has SHA-256 0de478fa1a29dc1d244baa16f4bcecc055f5c525b4f775c0be60427a14ea6f42. The 78-test [consumer log](consumers.txt) has SHA-256 50a1d3516f1b9446291085c3767a86056b2b749d949d0f81a856e41071a17b28. Both match the verification record.

## Observed output

~~~
two-sample complete full-dispatch-v1 selective-v1
domain-zero complete full-dispatch-v1 selective-v1
missing unavailable full-dispatch-v1 selective-v1
join-negative complete full-dispatch-v1 selective-v1
uncovered-negative unavailable full-dispatch-v1 selective-v1
empty complete full-dispatch-v1 selective-v1
union-repeat complete full-dispatch-v1 selective-v1
recursive complete full-dispatch-v1 selective-v1
semi complete full-dispatch-v1 selective-v1
opaque unavailable full-dispatch-v1 selective-v1
unstratified intake-refusal model-validation-v1
div-zero unavailable full-dispatch-v1 selective-v1
wide unavailable full-dispatch-v1 selective-v1
count complete full-dispatch-v1 selective-v1
sum complete full-dispatch-v1 selective-v1
min complete full-dispatch-v1 selective-v1
max complete full-dispatch-v1 selective-v1
avg complete full-dispatch-v1 selective-v1
18 unique materialized IDs equal manifest and answer IDs. Reversed declarations passed.
Injected spy, exact aggregate {'backend': 'duckdb', 'status': 'refused', 'reason': 'unsupported-feature', 'extensions': []}
Injected spy, mixed heads {'backend': 'duckdb', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'obscured', 'status': 'unavailable', 'reason': 'opaque-value'}, {'fact_type': 'result', 'status': 'complete', 'rows': [{'subject': 'a'}]}]}
Reference calculator calls during spy observations 0
~~~

## Reproduction

Save the following as a temporary Python file outside the repository. Run it with uv run python from the checkout root. The file form permits multiprocessing spawn.

~~~python
"""Additional close observations on the committed candidate. Run from repository root."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from copy import deepcopy
import hashlib
import sys
sys.path.insert(0,str(Path.cwd()))
from tests import test_derivation_backend as cases
from tests.support.derivation_backend_spy import SpyAdapter
from gnd import api, derivation_backends as backends, prepared_derivations as service

def verify(root):
    ids=[]
    for key,status in cases.MANIFEST['cases'].items():
        case=cases.materialize(key,root/key)
        ids.append(case['case_id'])
        model,population,head=cases.documents(key)
        model['fact_types'].reverse()
        model['object_types'].reverse()
        for rows in population['facts'].values():
            rows.reverse()
        for name,doc in [('model',model),('population',population)]:
            data=cases.encoded(doc)
            case[name+'_digest']=hashlib.sha256(data).hexdigest()
            case[name].write_bytes(data)
        routes=['model-validation-v1'] if status=='intake-refusal' else ['full-dispatch-v1','selective-v1']
        for route in routes:
            ident=cases._planned_identity(key,route)
            for field in ('model_digest','population_digest'):
                ident[field]=case[field]
            observation=(cases.observe_intake_refusal(case) if status=='intake-refusal'
                         else cases.observe(case,selective=route=='selective-v1'))
            cases.compare_case(cases._expected(key),observation,identity=ident)
        print(key,status,*routes)
    assert len(ids)==len(set(ids))==18 and set(ids)==set(cases.MANIFEST['cases'])==set(cases.ANSWERS)
    print('18 unique materialized IDs equal manifest and answer IDs. Reversed declarations passed.')
    with patch.dict(backends._REGISTERED,duckdb=SpyAdapter()),patch.object(
        service,'_calculate_prepared_relations',side_effect=AssertionError('Python fallback')) as fallback:
        with api.prepare_derivations('tests/fixtures/exact-numeric/integrated.orm.yaml',
                'tests/fixtures/exact-numeric/integrated.json',backend='duckdb') as snapshot:
            exact=snapshot.evaluate_result(fact_types=['reading_sum'])
            assert exact==dict(backend='duckdb',status='refused',reason='unsupported-feature',extensions=[]),exact
            print('Injected spy, exact aggregate',exact)
        model,population,head=cases.documents('semi')
        hidden=deepcopy(model['fact_types'][0])
        hidden['id']='hidden'
        hidden['reading']='{Subject} is hidden'
        derived=deepcopy(model['fact_types'][-1])
        derived['id']='obscured'
        derived['reading']='{Subject} is obscured'
        derived['derivation']='derived'
        derived['derivation_rule']['body'][0]['fact_type']='hidden'
        model['fact_types'].extend([hidden,derived])
        population['population']['covers'].append('hidden')
        population['facts']['hidden']=[{'subject':{'$opaque':'String'}}]
        m=root/'model.orm.json';p=root/'population.json'
        m.write_bytes(cases.encoded(model));p.write_bytes(cases.encoded(population))
        with api.prepare_derivations(m,p,backend='duckdb') as snapshot:
            mixed=snapshot.evaluate_result(fact_types=['obscured',head])
            print('Injected spy, mixed heads',mixed)
            assert mixed==dict(backend='duckdb',status='ok',reason=None,extensions=[
                dict(fact_type='obscured',status='unavailable',reason='opaque-value'),
                dict(fact_type=head,status='complete',rows=[dict(subject='a')])])
        fallback.assert_not_called()
        print('Reference calculator calls during spy observations',fallback.call_count)

if __name__=='__main__':
    with TemporaryDirectory() as d:
        verify(Path(d))
~~~
