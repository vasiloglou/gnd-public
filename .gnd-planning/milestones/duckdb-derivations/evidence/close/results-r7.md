# DuckDB phase 5 results

The original Decimal example now returns exactly one pair on 100,001 rows. Both scales of the 200-question workload matched Python. The independent review is in the current delta. The close panel is separate. The [sixth attempt](../../notes/reviews/close-r6/FINDINGS.md) yielded two valid reviews and did not meet the four-review gate.

## Work and numeric limits

The private session evaluates the predicates before counting a surviving binding and counts before DISTINCT. It can eliminate false first equality or inequality predicates for same-type, canonical Decimal or Rational columns of at most 18 characters. Each comparison product in that range has at most 36 digits. Longer operands still reach checked arithmetic. The remaining path fetches 1,024 rows at a time, keeps predicate order, enforces the 38-digit proof and charges surviving bindings against the remaining 100,000-row budget. This change does not relax the worker deadline, memory setting, returned-cell limit or disclosure rules.

The first focused run exposed seven native failures on the preceding implementation. All 64 native cases then passed. A separate public comparison with Python returned the same answer twice on each of the original and shifted inputs. The shift added 10^18 to both columns, forcing the longer spelling path. The second measured turn only added or strengthened tests, so there is no separate red stage for it. The 69-case native run on beast-3 covered the public API, 18 and 19 character boundary, overflow, comparison order and distinct input proofs that collapse to the same output. The existing numeric projection is reused through separate predicate and head helpers. The needs round-trip checker evaluates a different kind of binding and provides no equivalent typed predicate execution.

## Measured workload

| Asserted rows | Pairs | Warm DuckDB | Warm Python | Fresh DuckDB | Prepared Python total |
|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0492 | 0.0214 | 0.8281 | 0.3618 |
| 620,000 | 3 | 0.0522 | 0.7096 | 3.4472 | 3.6525 |

Medians in seconds on the same 20 fixed heads. DuckDB 1.5.5 ran every timing question. Warm evaluation was about 13.6 times as fast as Python at 620,000 rows. Python was faster at 6,200. Including preparation substantially reduces the large-scale advantage. The workload has no general crossover guarantee. The memory observations sum live process samples. They do not establish a simultaneous tree peak.

The earlier close report link correction passed all three overlapping checks on unchanged application code. The new repair received its own focused verification. The initial reviewer reports and phase 4 record describe earlier revisions.

## Review boundary

Application candidate a19dfdb0ff85a3b13e35d7e38dae5ed14a566fff. The submitted review and evidence revision is ec6d80d0ecb50034ec1995a910b165efd834f5ef. Only this private adapter is under review. The default backend name remains reserved. There has been no joint admission or cross-engine integration.

The full measured ledgers are [small](../phase-5/repair/small.json) and [large](../phase-5/repair/large.json). The [verification record](../phase-5/repair/verification.json) retains the original digests, the path-normalized ledger digests, tested source hashes, earlier failures and reruns. All tracked source and tools files matched the remote source manifest before and after the final measurements on beast-3. Other jobs ran concurrently. These runs are specific to this workload and machine.

## Frozen exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    69 passed, 8 deselected in 30.49s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.18s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    158 passed, 69 deselected in 24.06s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.71s
    exit 0

    $ uv run python scripts/test_affected.py
    455 passed, 70 deselected in 55.86s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 169.00s (0:02:49)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 172 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base beacd3f191e36d20569a90b36e055a5adddb6ac4 --strict
    changed against beacd3f191e36d20569a90b36e055a5adddb6ac4 (beacd3f): 10 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 53.59s
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 3.25s
    exit 0

The narrow owner exception covers the identical pre-existing Ruff output only. The base and current digest is a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. The optional component rules checker did not run because the project does not configure its rules file. No certification was requested.

## Benchmark accounting

    $ python -m tools.measure_duckdb_derivations --scale small --out small.json
    exit 0

Small ledger SHA-256 1cb2964c56ee5fe87e409b45ddb77d347e766c359f45c3b0f770cf0cc36a83e3. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population 25850f159927765c5c55e7eccab75676da9f281270a9ccc5ccb33f8e5cc59def. Questions 200. Outcomes {"complete": 200}. All 20 timing heads ran. 20 arm samples. 1 distinct ordered answer digest across the four timing arms. Warm medians exclude preparation. Single-call Python median total 0.4297 seconds. Largest sum of sampled process RSS values 264814592 bytes.

    $ python -m tools.measure_duckdb_derivations --scale large --out large.json
    exit 0

Large ledger SHA-256 02bf848d72ef76369f70654ed98b7beec026d63f8a5fb18faabdcbb1e3300636. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population f280c571b585d9606e65daf86907da350c671395e1f67c5bc913a28fd8648f0a. Questions 200. Outcomes {"complete": 200}. All 20 timing heads ran. 12 arm samples. 1 distinct ordered answer digest across the four timing arms. Warm medians exclude preparation. Single-call Python median total 3.4531 seconds. Largest sum of sampled process RSS values 2351038464 bytes.

## Independent input checks

Use 100,027 pairs with floor_value fixed to negative 1,234 and sample_measure from negative 50,327 to 49,699 for Decimal. For Rational divide each operand by three and reduce to lowest terms. Swap the operand order and reset between queries. Each internal native run must admit one intermediate binding, with the same two equal negative values, and load the base just once.

    Rational 100027 -1234/3 two directions, one survivor each, loads 1
    Decimal 100027 -1234 two directions, one survivor each, loads 1

## Regression index

The following case names identify executable controls in tests/test_duckdb_derivations.py. The command results above show the selected runs.

    test_large_selective_base_is_loaded_without_spending_query_work
    test_exact_equality_selects_one_of_100001_bindings
    test_exact_filter_counts_survivors_before_distinct_and_reuses_session
    test_exact_ordering_uses_numeric_comparison
    test_decimal_comparison_18_19_character_boundary
    test_decimal_comparison_overflow_survives_sql_pruning
    test_exact_filter_order_preserves_overflow_and_boolean_short_circuit
    test_large_exact_filter_with_boolean_predicate_in_both_orders
    test_python_reference_selects_one_of_100001_decimal_pairs
    test_exact_candidate_cap_precedes_unavailable_head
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
