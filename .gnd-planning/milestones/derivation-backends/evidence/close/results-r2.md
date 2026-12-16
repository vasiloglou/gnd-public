# Derivation backend results

Integrated candidate b1e177fd79a691ad5d4d15f9977de5a0d8e79f99. CPython 3.14.7, GND 0.7.4, Python adapter revision python-v1. The same hand answers were checked through fresh full dispatch and selective evaluation. Intake refusal is a single shared validation control included in each denominator. The two rows are alternative observations of the same cases.

| Route | Planned | Executed | Complete matches | Semantic unavailable | Intake refusal | Wrong reasons, skipped, errors or mismatches |
|---|---|---|---|---|---|---|
| full-dispatch-v1 | 18 | 18 | 12 | 5 | 1 | 0 |
| selective-v1 | 18 | 18 | 12 | 5 | 1 | 0 |

Only these Python cases qualify. The raw relation comparison uses the full calculator or selective calculator respectively. Public projection uses the prepared API checked independently against the labels. The reference validates negative recursion at load. Correct unavailability is a negative control. No engine receives credit for computing an unavailable relation. The two-sample aggregate has two sample IDs measuring 2 and three proof paths. Only count two survives. Injecting one or three fails. Check the real aggregate, arithmetic width and division, role order, private reasons, unavailable projection, coverage and digest mutation controls in tests/test_derivation_backend.py. No native version is admitted. The comparator timings below are local observations only.

## Phase 1 output

~~~
.....................mutation control: 18 changed observations rejected
..C1 route {'backend': 'python', 'version': '3.14.7', 'evaluator': 'full-dispatch-v1', 'qualified': True, 'planned': 18, 'executed': 18, 'matched': 12, 'refused': 6, 'missing': 0, 'errored': 0, 'mismatched': 0, 'features': {'two-sample': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'domain-zero': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'missing': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'join-negative': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'uncovered-negative': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'empty': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'union-repeat': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'recursive': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'semi': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'opaque': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'unstratified': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'div-zero': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'wide': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'count': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'sum': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'min': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'max': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'avg': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}}}
C1 features [('two-sample', 'complete'), ('domain-zero', 'complete'), ('missing', 'unavailable'), ('join-negative', 'complete'), ('uncovered-negative', 'unavailable'), ('empty', 'complete'), ('union-repeat', 'complete'), ('recursive', 'complete'), ('semi', 'complete'), ('opaque', 'unavailable'), ('unstratified', 'intake-refusal'), ('div-zero', 'unavailable'), ('wide', 'unavailable'), ('count', 'complete'), ('sum', 'complete'), ('min', 'complete'), ('max', 'complete'), ('avg', 'complete')]
C1 route {'backend': 'python', 'version': '3.14.7', 'evaluator': 'selective-v1', 'qualified': True, 'planned': 18, 'executed': 18, 'matched': 12, 'refused': 6, 'missing': 0, 'errored': 0, 'mismatched': 0, 'features': {'two-sample': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'domain-zero': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'missing': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'join-negative': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'uncovered-negative': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'empty': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'union-repeat': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'recursive': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'semi': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'opaque': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'unstratified': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'div-zero': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'wide': {'planned': 1, 'executed': 1, 'matched': 0, 'refused': 1, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'count': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'sum': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'min': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'max': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}, 'avg': {'planned': 1, 'executed': 1, 'matched': 1, 'refused': 0, 'missing': 0, 'errored': 0, 'mismatched': 0}}}
C1 features [('two-sample', 'complete'), ('domain-zero', 'complete'), ('missing', 'unavailable'), ('join-negative', 'complete'), ('uncovered-negative', 'unavailable'), ('empty', 'complete'), ('union-repeat', 'complete'), ('recursive', 'complete'), ('semi', 'complete'), ('opaque', 'unavailable'), ('unstratified', 'intake-refusal'), ('div-zero', 'unavailable'), ('wide', 'unavailable'), ('count', 'complete'), ('sum', 'complete'), ('min', 'complete'), ('max', 'complete'), ('avg', 'complete')]
.comparator 5000 rows 0.051 seconds
.comparator 10000 rows 0.103 seconds
......
31 passed in 12.31s
~~~

## Phase 2 installed wheel smoke

~~~
Resolved 37 packages in 3ms
duckdb BackendRefused derivation backend duckdb: unqualified-backend
pyrel BackendRefused derivation backend pyrel: unqualified-backend
souffle BackendRefused derivation backend souffle: unqualified-backend
get_nick_done-0.7.4-py3-none-any.whl 7e2b032d8c0d48ae09b10ed463b261e66d5018456935023f52163d4d872db0b6
Default and explicit Python, three recursive rows, same structured and list results. No optional imports.
~~~

## Integrated rerun

    $ uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short
    exit 0
    74 passed in 33.94s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0
    78 passed in 33.94s

    $ uv run python scripts/test_affected.py
    exit 0
    485 passed in 112.59s (0:01:52)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0
    937 passed, 2 deselected in 170.88s (0:02:50)

    $ uv run ruff check
    exit 1
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0
    changed against origin/main (a7d148c): 82 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base a7d148c4 --strict
    exit 0
    changed against a7d148c4 (a7d148c): 82 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0
    (no output)

    $ uv run pytest -q tests/test_derivation_backend_api.py tests/test_v61_phase2_api.py tests/test_disclosure_docs.py tests/test_disclosure_mode.py tests/test_package_description.py --tb=short
    exit 0
    127 passed in 30.06s

Ruff alone has an owner-approved byte-identical baseline of 116 findings. The complete default suite belongs to main push. No publishing, certification or native benchmark was selected.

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
