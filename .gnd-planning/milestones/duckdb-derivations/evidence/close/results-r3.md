# duckdb-derivations verification results

Candidate eed8b002195ca4b84b603424b55c8e61e2f71ff6. See [verification](verification.json) for the phase audit, current revision and checks. The historical Ruff baseline matches byte for byte. The full default suite belongs to main push.

## DuckDB measurements

The private DuckDB 1.5.5 adapter matched all 200 questions at each scale on beast-3. All 20 fixed questions were timed. The ordered answer digest agreed across all four arms on each scale. See the [small](../phase-3/small.json) and [large](../phase-3/large.json) reports, [workload](../phase-3/workload.json) and [source digests](../phase-3/sources.sha256). Each repeat used the same 20 questions.

| Rows | Paired repeats | Warm DuckDB evaluation | Prepared Python evaluation | Fresh DuckDB total | Prepared Python total | Python singles total |
|---|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0852 | 0.0305 | 0.985 | 0.483 | 0.572 |
| 620,000 | 3 | 0.1121 | 1.0593 | 8.123 | 5.107 | 4.753 |

All times are medians in seconds. Warm DuckDB took about one ninth of prepared Python evaluation time at 620,000 rows. At 6,200 rows Python was faster. Fresh DuckDB was slower at both scales. The five-second evaluation deadline excludes document preparation. Memory samples are cumulative process readings. The separate prefix probe first favored DuckDB at one question at both scales. On small inputs it favored Python at prefix lengths of 16 and 20 questions, so the first win gives no general crossover threshold. The large probe favored DuckDB at all six measured sizes. Results are workload-specific and may reflect concurrent host load.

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

## Review evidence for round 3

The owner authorized this additional six-seat round with four valid reviews required. Neither previous round satisfied that threshold. The [intake](../../notes/auto-intake.md) permits only an identical historical Ruff failure. Ruff exited 1 with 116 findings. The [baseline](../ruff-baseline.txt), intake, close run and fresh pre-panel check were compared byte for byte and share SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. This satisfies the owner’s parity exception. Lint itself remains red.

The benchmark sources in the linked manifest match candidate eed8b002195ca4b84b603424b55c8e61e2f71ff6 and were rechecked against the worktree. The supervisor verified the remote source manifest and output hashes on beast-3. Host attribution comes from that check. Raw report SHA-256 values before portable path normalization follow.

- small raw ed9cbcb032e817af3ca228034d3acc64a82ed0d45c02947425a876d6af092197, portable ed9cbcb032e817af3ca228034d3acc64a82ed0d45c02947425a876d6af092197
- large raw f49fdedb3a3b2d1bcd47fd70266b687d5b5d690df49eb1c28b0796175e1a7dc5, portable f49fdedb3a3b2d1bcd47fd70266b687d5b5d690df49eb1c28b0796175e1a7dc5

## Which SQL numeric bounds, recursion forms and performance claims survived differential testing?

Signed 64-bit Integer results, bounded canonical Decimal and Rational values under the proved 38-digit checks, and single binary positive transitive closures passed their selected controls. The tests cover repeated proofs, zero domain members, 1/3, cancellation, cycles and diamonds. Unsupported shapes, precision overflow and partial closures remain refused. Arbitrary recursion and numeric generality remain unqualified. The 20-head warm batch was about 9.4 times faster on the large population. Small and fresh measurements do not support a general speed claim.

The native_stages fields below are individual probes in seconds on 27 compiled clauses each. They are separate from end-to-end medians.

| Scale | Ingest | Compile | Execute | Collect and decode | Validate |
|---|---:|---:|---:|---:|---:|
| small | 0.050780 | 0.000936 | 0.061229 | 0.005086 | 0.001100 |
| large | 2.965969 | 0.000811 | 0.058602 | 0.004484 | 0.000873 |

See the [numeric controls](../../003-phase-2.md), [recursive controls](../../004-phase-3.md) and [reference](../../../../../docs/reference/duckdb-derivations.md). General mixed-failure ordering still needs integrated verification.

The full driver tools/measure_duckdb_derivations.py imports tools/measure_prepared_derivations.py for the frozen generator, expected answers and ordered IDs. Both hashes are in sources.sha256. The test_benchmark smoke checks the generator hash, corpus sizes and group setup. The full runs are separate. Each ledger records all_heads, fixed_timed_heads, timed_supported_heads, answer digests and crossover_samples. Prefix probes took the first 1, 2, 4, 8, 16 and 20 questions in that order, three trials per size.

Ordered timed IDs are q_join_00, q_join_01, q_join_02, q_join_03, q_join_04, q_join_05, q_anti_00, q_anti_01, q_anti_02, q_anti_03, q_filter_00, q_filter_01, q_filter_02, q_filter_03, q_aggregate_00, q_aggregate_01, q_aggregate_02, q_exact_00, q_exact_01, q_recursive_00.
