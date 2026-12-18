# DuckDB phase 6 · Set semantics and bounded filters

The candidate at 57214a601362d01da72adda7603615327ef83030 repairs the [round-seven findings](../../notes/reviews/close-r7/FINDINGS.md). This is private implementation evidence. Independent repair review and a fresh close panel with four valid reviews remain pending. Leave registration inactive and #443 open.

## Public reproductions

On beast-3 with DuckDB 1.5.5, project the pair (1,1) from distinct Integer proofs after a Decimal equality filter. Each qualifying binding consumes one unit. The temporary relation passed to later strata now contains one tuple. Both a self-join and a grouped sum returned the same single pair as Python at 1, 315, 316 and 10,001 proofs. The [earlier results](../../notes/reviews/close-r7/strata.txt) show the previous false refusal at 316 and the false unavailable sum at 10,001. The native regression also checks multiple distinct tuples after an aggregate projection.

| Public evaluation, seconds | DuckDB | Python | Outcome |
|---|---:|---:|---|
| 100,000 proofs | 1.6958 | 2.3124 | One pair on both |
| 100,001 proofs | 1.6808 | 2.3043 | DuckDB resource-limit with no rows, Python one pair |
| Selective equality first | 1.0053 | 1.3141 | Both return (−2,−2) |
| Selective equality second | 1.0336 | 1.8857 | Both return (−2,−2) |

These are separate observations after snapshot preparation, including initial worker startup. The second row is the required over-limit refusal. The two mixed-filter cases use 100,001 different source values from −50,000 through 50,000 with a fixed target of −2 and a nonnegative proof check. The intermediate candidate before the filter repair timed out at 5.5104 seconds including cleanup when the selective predicate came second. The original public 100,000-proof case timed out in three of three runs. A further native regression verifies worker reuse after a recoverable refusal. No deadline or work limit changed.

## Numeric and ordering controls

The private worker charges proofs before removing duplicate projected tuples. It batches insertion with the typed JSON loader. Repeated pure head inputs can share a projection. It reuses a filter decision only for the same ordered operands on adjacent rows. Direct comparisons can prune within the first eight predicates, stopping at an unproved operation. Long exact operands retain the row for ordered checks. All predicates still run in order on the surviving rows. This bounds the optional SQL optimization without capping the accepted filter count.

For a Decimal value of 1 and a sequence of inequalities against distinct integers encoded as Decimal literals, the provisional implementation produced 1,394,722 SQL bytes and 33,152 parameters at 256 comparisons. At 16, 32, 64, 128 and 256 comparisons the final statement held at 1,954 bytes and 44 parameters. A later false filter still rejects the binding. A private control combined a String containing a quote, newline and non-ASCII characters with Rational −7/11 and the signed 64-bit minimum. Both predicate orders returned exactly one expected tuple. A separate NUL-bearing input was outside the declared String domain and refused as unsupported.

Final rounded Float heads remain supported. The session refused a subsequent self-join and direct comparison on a rounded mean before execution. The existing 38-digit intermediate proof, positive recursive closure, negative higher stratum and failure propagation checks still pass. This evidence does not extend to arbitrary Float intermediates, general recursion or all predicate shapes.

## Fixed 20-head measurements

The [small](../phase-6/repair/small.json) and [large](../phase-6/repair/large.json) ledgers preserve all 200 ordered questions at each scale. All 200 matched Python at each scale with no unexpected outcome. The driver ran five small and three large paired repetitions, with one worker thread, a 256 MB setting and a five-second request deadline. Benchmarks and focused tests used separate processes on the same machine and overlapped. Do not attribute a difference between revisions to a single optimization.

| Seconds | 6,200 rows | 620,000 rows |
|---|---:|---:|
| DuckDB warm evaluation median | 0.02996 | 0.04063 |
| Python batch evaluation median | 0.01608 | 0.61009 |
| DuckDB fresh total | 0.59875 | 3.05041 |
| Python fresh snapshot with one batch | 0.26723 | 3.18858 |
| Python fresh snapshot with 20 single evaluations | 0.32381 | 2.98267 |
| Separate native ingest probe | 0.004746 | 0.013487 |
| Compile 27 clauses | 0.000235 | 0.000280 |
| Execution | 0.022485 | 0.027269 |
| Collection and decode | 0.001739 | 0.001816 |
| Validation | 0.000550 | 0.000567 |
| Group setup at 1, 10, 100 | 0.001245, 0.004657, 0.038649 | 0.001332, 0.004682, 0.041260 |

The large warm batch was about 15 times faster than Python on this selection. Small favored Python at the full batch. Fresh large DuckDB beat the Python batch total but trailed the repeated-call total. The first faster tested warm prefix had size one at both scales. The small wins were 1, 2, 4 and 8, and the large wins also included 16 and 20. No population crossover was measured. Stage probes are independent of total-time samples. The observed RSS samples included two DuckDB-arm processes or one Python process. Maximum sampled aggregate RSS was 238,944,256 bytes on small and 2,876,964,864 bytes on large. These samples do not measure a process-tree peak or the worker memory limit.

## Verification

The [verification record](../phase-6/repair/verification.json) includes source hashes, all red and green summaries, controller checks, supervisor probes and frozen commands. Five native failures preceded each of the first two repairs. The final size regression failed before the pruning cap. After the three measured turns the native module passed 87 tests and the default module passed eight. The complete focused selections passed 158 direct, 78 consumer, 455 affected, 78 parity corpus, 204 additional and 940 guard tests plus the measurement smoke. Counts overlap. The supervisor regenerated the component and dynamic inventories. The direct query count remains 301. Strict component checks passed. The optional rules inventory is unconfigured. Ruff exited 1 with byte-identical output to the [116-finding baseline](../ruff-baseline.txt), within the [owner exception](../../notes/phase-6-gate.md).

## Evidence for the close decision

The preceding phase measurements refer to the application commit above. The independent decisions below supersede any pending status in that snapshot. The panel has a separate threshold of four valid responses in this round. No registration, integration or publication decision is implied.

- small.json SHA-256 314f11c4586087095933f41d910e3bba288eaef56ce3432d7469f47c7d1677da
- large.json SHA-256 56b10a9b4c426c4b50f1de1e2aa83b890e69c277a937adb76496f242a945c27f
- verification.json SHA-256 b3761f6eb169e47d8ad5dce903d299445c3ea01ab406f67e69f37bde9ded761a

The following focused checks ran on beast-3. Selections overlap. The owner exception covers only identical Ruff output. Its SHA-256 was a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.

```text
uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
Exit 0 · 87 passed, 8 deselected in 51.79s
uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
Exit 0 · 1 passed in 0.16s
uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
Exit 0 · 158 passed, 87 deselected in 22.13s
uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
Exit 0 · 78 passed in 6.58s
uv run python scripts/test_affected.py
Exit 0 · 455 passed, 88 deselected in 55.52s
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
Exit 0 · 940 passed, 2 deselected in 152.83s (0:02:32)
uv run ruff check
Exit 1 · Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
python3 scripts/components_index.py changed --base main --strict
Exit 0 · changed against main (b6a9f88): 213 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
python3 scripts/components_index.py changed --base 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 --strict
Exit 0 · changed against 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 (8bce65d): 9 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
python3 scripts/components_index.py --check --strict
Exit 0 · (no output)
uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
Exit 0 · 204 passed, 1 deselected in 48.99s
uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
Exit 0 · 78 passed in 2.71s

```

## Focused case inventory

tests/test_duckdb_derivations.py includes parametrized and optional cases. The command summaries above give actual executed counts.

```text
155 test_public_projected_relation_is_a_set_in_later_strata
179 test_public_duplicate_proof_budget_and_recoverable_reuse
207 test_public_mixed_predicate_selects_one_of_100001_proofs
235 test_public_aggregate_projection_deduplicates_before_join
311 test_rounded_float_is_final_only_even_for_noncomparison_consumers
407 test_derived_batch_codec_preserves_binary_and_exact_identity
435 test_large_selective_base_is_loaded_without_spending_query_work
464 test_exact_equality_selects_one_of_100001_bindings
508 test_exact_filter_counts_survivors_before_distinct_and_reuses_session
550 test_exact_ordering_uses_numeric_comparison
570 test_decimal_comparison_18_19_character_boundary
609 test_decimal_comparison_overflow_survives_sql_pruning
633 test_exact_filter_order_preserves_overflow_and_boolean_short_circuit
666 test_safe_prefix_prunes_mixed_direct_comparisons
714 test_sql_prefix_cost_is_bounded_and_late_filter_still_applies
760 test_long_exact_operand_blocks_later_integer_sql_pruning
793 test_non_total_filter_precedes_later_false_integer_comparison
825 test_constant_only_term_projection_uses_unbound_dummy_column
848 test_large_exact_filter_with_boolean_predicate_in_both_orders
884 test_python_reference_selects_one_of_100001_decimal_pairs
938 test_exact_candidate_cap_precedes_unavailable_head
969 test_mixed_static_refusal_precedes_candidate_work
1013 test_nonaggregate_variable_comparisons
1043 test_scalar_intermediate_width_survives_cancellation_and_filters
1065 test_rational_denominator_and_comparison_cross_products_are_bounded
1093 test_native_scalar_cancellation_refuses_oversized_intermediate
1115 test_one_shot_worker_preserves_safe_refusal
1135 test_first_query
1163 test_union_constants_repeated_roles_and_binary_equality
1200 test_binary_string_equality_is_case_sensitive
1218 test_two_key_absence_and_coverage
1252 test_private_prepared_worker_isolation_and_output_limit
1353 test_persistent_worker_reuses_process_after_refusal_and_cleans_partial_tables
1401 test_hung_compile_is_reaped_and_session_invalidated
1422 test_post_progress_timeout_discards_partial_tables_and_reaps_child
1463 test_unsupported_and_malformed_cells
1506 test_missing_dependency_reserved_names_and_fanout
1555 test_integer_filter_and_result_shape_controls
1589 test_boolean_round_trip_and_strict_cell_types
1622 test_negative_bindings_and_unsupported_terms
1687 test_integer_filter_operators
1722 test_public_duckdb_refusal_and_default_reservation
1749 test_c2_native_distinct_aggregates_and_domain_count
1803 test_c2_candidate_budget_precedes_distinct
1853 test_c2_reference_aggregate_limits_are_unavailable
1906 test_c2_distinct_proof_fanout_matches_reference_limits
1996 test_c2_postfilter_scope_and_average_targets
2051 test_c2_native_exact_values_widths_and_cancellation
2192 test_c2_native_terms_unavailability_and_wire
2309 test_exact_primitive_preflight_requires_adapter_opt_in
2333 test_c2_private_prepared_matches_independent_answers
2428 test_c3_native_diamond_cycle_empty_and_negative_stratum
2459 test_c3_recursive_budget_rejects_prefix_and_unsupported_shape
2495 test_c3_public_recursive_matches_hand_and_python
2519 test_c3_optional_runtime_and_public_head_limit
2545 test_c3_typed_string_filters_and_integer_control
2601 test_c3_recursive_cleanup_reuse_empty_predicates_and_seed_budget
2647 test_c3_recursive_edge_admission_reverse_clauses_and_two_heads
2682 test_c3_public_recursive_protection_precedes_output_limit
2700 test_c3_public_typed_string_filters_match_hand_and_python
2721 test_c3_measurement_helpers_preserve_all_outcomes
2770 test_f4_aggregate_unavailability_dependency_and_independent_result
2830 test_f4_public_unavailable_aggregate_matches_python_with_independent_result
2919 test_f4_chunk_ingest_preserves_exact_cells_across_batches
2939 test_f4_work_cells_caller_boundaries_and_refusal_reuse
2992 test_f4_worker_memory_and_spill_configuration
3021 test_f4_real_duckdb_memory_pressure_with_test_only_cap
3047 test_f4_wire_bytes_at_equality_and_overflow
3070 test_f4_validator_work_and_cell_boundaries
3090 test_benchmark
```
