# pyrel-derivations verification results

Candidate d975034a5ea277739f0f83665e10a65d58a6eded. See [verification](verification.json) for the phase audit, current revision and checks. The historical Ruff baseline matches byte for byte. The full default suite belongs to main push.

## Local PyRel qualification

The two full runs on beast-3 used relationalai 1.30.1 with DuckDB 1.5.5 in an isolated interpreter. See [the workload](../phase-2/workload.json), [small sample ledger](../phase-2/small.json), [large sample ledger](../phase-2/large.json) and [source checksums](../phase-2/sources.sha256). The frozen generator ran all 200 questions at each scale. Python used four ordered requests under one preparation. All supported typed answers matched the independent expected values and Python. Each scale had 168 supported questions, 30 unsupported features and two resource refusals. The fixed timing set covered 15 of 20. No speed claim.

| Rows | Paired repetitions | Python fresh batch median (s) | PyRel fresh batch median (s) | Completed native batches |
|---|---:|---:|---:|---:|
| 6,200 | 5 | 0.439 | 3.643 | 174 |
| 620,000 | 3 | 4.004 | 7.856 | 172 |

Cumulative memory reports are process high-water marks. Internal transfer and process counts are structural estimates. The owner has not approved publication or release. The public name remains reserved pending integration.

The local close run recorded five native timeouts and a standalone smoke timeout. Matched sources on beast-3 passed all 11 native tests and the smoke under the original deadlines. The small and large official runs each had zero missed evaluation deadlines. The observed variability precludes a general latency guarantee. See the retained local failures and remote rerun logs. Other checks ran locally.

## Exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    exit 0
    11 passed, 57 deselected in 38.71s

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    exit 0
    1 passed in 5.16s

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    exit 0
    156 passed, 65 deselected in 15.11s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0
    78 passed in 32.51s

    $ uv run python scripts/test_affected.py
    exit 0
    575 passed, 12 deselected in 402.78s (0:06:42)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0
    940 passed, 2 deselected in 838.76s (0:13:58)

    $ uv run ruff check
    exit 1
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0
    changed against origin/main (b6a9f88): 83 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base b6a9f881 --strict
    exit 0
    changed against b6a9f881 (b6a9f88): 83 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0
    (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0
    204 passed, 1 deselected in 254.17s (0:04:14)
