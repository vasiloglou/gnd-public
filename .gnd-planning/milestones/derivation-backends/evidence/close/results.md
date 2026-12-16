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
