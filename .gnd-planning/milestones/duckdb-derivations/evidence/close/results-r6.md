# DuckDB repair candidate

Both scales matched the Python evaluator on all 200 questions. Every fixed timing question ran. Warm evaluation on 620,000 rows was about 11.9 times as fast as Python on the same 20 questions. Loading the snapshot narrowed that difference substantially. At 6,200 rows Python was faster on both comparisons.

| Asserted rows | Paired repetitions | Warm DuckDB | Warm Python | Fresh DuckDB | Prepared Python total |
|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0618 | 0.0242 | 0.9121 | 0.3854 |
| 620,000 | 3 | 0.0686 | 0.8168 | 3.8352 | 4.0935 |

Times are medians in seconds. Warm columns use evaluation only. Fresh totals include setup. See the ledgers for other arms and per-group setup. Memory fields are cumulative high-water observations or point samples in bytes. Adding samples from separate processes does not establish a simultaneous peak. A count at sampling time can miss short-lived processes.

## Changes against the fifth review

- F1 and F2. The selective 100,001-row case initially refused. Chunked loading keeps input size separate from the candidate work limit. Both orders of the mixed failure now refuse the unsupported selection before execution.
- F3 and F6. Intermediate bounds apply before cancellation. The new Decimal, Rational and Boolean comparisons uncovered a second problem with incompatible operand types. The negative binding and type controls pass after preflight validation.
- F4 and F5. The first caller-overflow test expected a worker refusal. The worker returns one extra row so the public API can report output-limit. The revised tests check both layers. Other cases cover work, cells, wire bytes, actual engine memory pressure under a smaller test cap, aggregate unavailability, independent answers, session reuse and cleanup after a partial table. Ordinary recoverable refusals reset the worker. Interruption or cleanup failure still invalidates it.
- F7 through F10. The full ledgers below are separate from the smoke check. The [adapter reference](../../../../../docs/reference/duckdb-derivations.md) traces the historical String join refusals. Both earlier 19-refusal results remain historical. The current benchmark used the final worker changes. The first component check required a description of session reuse and the query checks required the new counted inventory. Both passed on rerun.

Only the persistent snapshot protocol changed in the shared worker module. Integration with the one-shot worker changes on the Soufflé branch remains pending.

## Review boundary

Application candidate ebe457f91b888dff46723c6e97527afc862e9969. The submitted review and evidence revision is 76d1d3de573597cdaab0107b2eef853bc1bbb6b6. Only this private adapter is under review. The default backend name remains reserved. There has been no joint admission or cross-engine integration.

The full measured ledgers are [small](../phase-4/repair/small.json) and [large](../phase-4/repair/large.json). The [verification record](../phase-4/repair/verification.json) retains the original digests, the path-normalized ledger digests, tested source hashes, earlier failures and reruns. All tracked source and tools files matched the remote source manifest before and after the final measurements on beast-3. Other jobs ran concurrently. These runs are specific to this workload and machine.

## Frozen exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    53 passed, 8 deselected in 10.92s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.29s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    158 passed, 53 deselected in 30.73s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 11.27s
    exit 0

    $ uv run python scripts/test_affected.py
    455 passed, 54 deselected in 105.67s (0:01:45)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 299.42s (0:04:59)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 136 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base a94caee670f46af973353b169dba19a56a0c05da --strict
    changed against a94caee670f46af973353b169dba19a56a0c05da (a94caee): 13 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 115.29s (0:01:55)
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 5.41s
    exit 0

The narrow owner exception covers the identical pre-existing Ruff output only. The base and current digest is a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. The optional component rules checker did not run because the project does not configure its rules file. No certification was requested.

## Benchmark accounting

    $ python -m tools.measure_duckdb_derivations --scale small --out small.json
    exit 0

Small ledger SHA-256 b4461a331a767a8f0e8265470acd3416f9c7f15d898594a5458d89766f9695fa. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population 25850f159927765c5c55e7eccab75676da9f281270a9ccc5ccb33f8e5cc59def. Questions 200. Outcomes {"complete": 200}. All 20 timing heads ran. 20 arm samples. 1 distinct ordered answer digest across the four timing arms. Warm medians exclude preparation. Single-call Python median total 0.4606 seconds. Largest sum of sampled process RSS values 273530880 bytes.

    $ python -m tools.measure_duckdb_derivations --scale large --out large.json
    exit 0

Large ledger SHA-256 6c3dc1e3010eebcb56471dd1b8c76941121418c260a7f23cdecd22650b3b96da. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population f280c571b585d9606e65daf86907da350c671395e1f67c5bc913a28fd8648f0a. Questions 200. Outcomes {"complete": 200}. All 20 timing heads ran. 12 arm samples. 1 distinct ordered answer digest across the four timing arms. Warm medians exclude preparation. Single-call Python median total 3.7821 seconds. Largest sum of sampled process RSS values 2323202048 bytes.

## Independent input checks

An extra private session check selected the last Integer rank in four distinct populations. Only this row carried the String containing a backslash, Greek letter, tab, quotation mark, emoji, newline and carriage return. Each call returned the exact pair with one intermediate row. Reset and run again on the same session. Each population needed just one load. This exercises selection across chunk boundaries independently of the benchmark generator.

    9999 selected final row exactly twice, one load 1
    10000 selected final row exactly twice, one load 1
    10001 selected final row exactly twice, one load 1
    100003 selected final row exactly twice, one load 1

## Regression index

The following case names identify executable controls in tests/test_duckdb_derivations.py. The command results above show the selected runs.

    test_large_selective_base_is_loaded_without_spending_query_work
    test_mixed_static_refusal_precedes_candidate_work
    test_nonaggregate_variable_comparisons
    test_scalar_intermediate_width_survives_cancellation_and_filters
    test_rational_denominator_and_comparison_cross_products_are_bounded
    test_native_scalar_cancellation_refuses_oversized_intermediate
    test_one_shot_worker_preserves_safe_refusal
    test_first_query
    test_union_constants_repeated_roles_and_binary_equality
    test_binary_string_equality_is_case_sensitive
    test_two_key_absence_and_coverage
    test_private_prepared_worker_isolation_and_output_limit
    test_persistent_worker_reuses_process_after_refusal_and_cleans_partial_tables
    test_hung_compile_is_reaped_and_session_invalidated
    test_post_progress_timeout_discards_partial_tables_and_reaps_child
    test_unsupported_and_malformed_cells
    test_missing_dependency_reserved_names_and_fanout
    test_integer_filter_and_result_shape_controls
    test_boolean_round_trip_and_strict_cell_types
    test_negative_bindings_and_unsupported_terms
    test_integer_filter_operators
    test_public_duckdb_refusal_and_default_reservation
    test_c2_native_distinct_aggregates_and_domain_count
    test_c2_candidate_budget_precedes_distinct
    test_c2_reference_aggregate_limits_are_unavailable
    test_c2_distinct_proof_fanout_matches_reference_limits
    test_c2_postfilter_scope_and_average_targets
    test_c2_native_exact_values_widths_and_cancellation
    test_c2_native_terms_unavailability_and_wire
    test_exact_primitive_preflight_requires_adapter_opt_in
    test_c2_private_prepared_matches_independent_answers
    test_c3_native_diamond_cycle_empty_and_negative_stratum
    test_c3_recursive_budget_rejects_prefix_and_unsupported_shape
    test_c3_public_recursive_matches_hand_and_python
    test_c3_optional_runtime_and_public_head_limit
    test_c3_typed_string_filters_and_integer_control
    test_c3_recursive_cleanup_reuse_empty_predicates_and_seed_budget
    test_c3_recursive_edge_admission_reverse_clauses_and_two_heads
    test_c3_public_recursive_protection_precedes_output_limit
    test_c3_public_typed_string_filters_match_hand_and_python
    test_c3_measurement_helpers_preserve_all_outcomes
    test_f4_aggregate_unavailability_dependency_and_independent_result
    test_f4_public_unavailable_aggregate_matches_python_with_independent_result
    test_f4_chunk_ingest_preserves_exact_cells_across_batches
    test_f4_work_cells_caller_boundaries_and_refusal_reuse
    test_f4_worker_memory_and_spill_configuration
    test_f4_real_duckdb_memory_pressure_with_test_only_cap
    test_f4_wire_bytes_at_equality_and_overflow
    test_f4_validator_work_and_cell_boundaries
    test_benchmark
