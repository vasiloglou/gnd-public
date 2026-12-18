# duckdb-derivations verification results

Candidate eed8b002195ca4b84b603424b55c8e61e2f71ff6. See [verification](verification.json) for the phase audit, current revision and checks. The historical Ruff baseline matches byte for byte. The full default suite belongs to main push.

## DuckDB measurements

The private DuckDB 1.5.5 adapter matched all 200 questions at each scale on beast-3. All 20 fixed questions were timed. The ordered answer digest agreed across all four arms on each scale. See the [small](../phase-3/small.json) and [large](../phase-3/large.json) reports, [workload](../phase-3/workload.json) and [source digests](../phase-3/sources.sha256). Each repeat used the same 20 questions.

| Rows | Paired repeats | Warm DuckDB evaluation | Prepared Python evaluation | Fresh DuckDB total | Prepared Python total | Python singles total |
|---|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0852 | 0.0305 | 0.985 | 0.483 | 0.572 |
| 620,000 | 3 | 0.1121 | 1.0593 | 8.123 | 5.107 | 4.753 |

All times are medians in seconds. Warm DuckDB took about one ninth of prepared Python evaluation time at 620,000 rows. At 6,200 rows Python was faster. Fresh DuckDB was slower at both scales. The five-second evaluation deadline excludes document preparation. Memory samples are cumulative process readings. The separate prefix probe first favored DuckDB at one question at both scales. On small inputs it favored Python at 16 and 20, so the first win gives no general crossover threshold. The large probe favored DuckDB at all six measured sizes. Results are workload-specific and may reflect concurrent host load.

## Exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    exit 0
    36 passed, 4 deselected in 30.22s

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    exit 0
    1 passed in 0.61s

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    exit 0
    154 passed, 36 deselected in 55.47s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0
    78 passed in 23.64s

    $ uv run python scripts/test_affected.py
    exit 0
    451 passed, 37 deselected in 194.49s (0:03:14)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0
    940 passed, 2 deselected in 658.03s (0:10:58)

    $ uv run ruff check
    exit 1
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0
    changed against origin/main (b6a9f88): 106 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base b6a9f881 --strict
    exit 0
    changed against b6a9f881 (b6a9f88): 106 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0
    (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0
    204 passed, 1 deselected in 227.59s (0:03:47)

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    exit 0
    78 passed in 11.81s
