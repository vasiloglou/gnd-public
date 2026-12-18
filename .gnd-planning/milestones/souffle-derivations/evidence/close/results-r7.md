# Soufflé phase 4 repair results

The candidate addresses the two [independent phase 3 findings](../../notes/reviews/phase-3-r1/FINDINGS.md). Review of the repairs was pending at measurement time. See the current delta for the independent review. Phase 3, phase 4 and milestone closure remain open. The public registry still treats Soufflé as unqualified.

## Round six findings

**F1 and F5. Worker cleanup and executable identity.** On Darwin, exit 7 before the first frame raised PermissionError in ten of ten original trials. After the change the same probe returned execution-failure in ten of ten trials. The worker signals creation of its process group. The parent attempts a nonblocking reap before signaling that group, including when descendants outlive the leader. Tests exercise an unrelated process, a surviving descendant, a stalled worker, a partial frame and cleanup of the parent-owned directory. The five-second request deadline and separate one-second cleanup allowance remain in force. The tests observe these scenarios only. They cannot guarantee termination of a group that the OS denies permission to signal.

The bridge and driver now use the same version and word-size checks. A trailing space after 2.5 used to pass only in the bridge. Both accept it now. Wrong versions, wrong widths and executable changes are covered. Both measurement runs used the pinned 64-bit Soufflé 2.5 executable with SHA-256 `0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`.

**F2. Aggregate work.** The stratification check rejects an aggregate dependency inside its own recursive component. It permits a count sourced outside a positive cycle to circulate within that cycle. A plan regression exercises the latter shape with two count values and a downstream join against 6,000 rows. The work estimate now includes those possible values. It also budgets a conservative worst case of n² + 2n for an anchored count helper. A single group of 315 passes and 316 exceeds 100,000. These checks bound potential work. They do not demonstrate that the native optimizer performs a quadratic scan or establish the reviewer's exact 200,000-pair estimate.

**F3. Resource classification.** Using reduced row, cell and byte limits previously produced malformed-result. Equality and one-over tests now exercise each boundary. The additional probes below used the default caps on beast-3. Each returned resource-limit with zero renderer calls.

| Selected input | Population bytes | Input rows | Encoded cells |
|---|---:|---:|---:|
| One body atom with 400 long string values | 12,024,141 | 400 | 800 |
| Negation over 100,001 blocked identifiers | 3,989,858 | 100,017 | 100,017 |
| Five roles with the digits of each zero-padded number from 00000 to 80000 | 8,480,357 | 80,001 | 400,005 |

**F4 and F6. Selection and refusal order.** With more than 12 MB of unrelated instances, the native test produced the expected two-column answer from the selected data. Inheritance and reference dependencies survive projection. The tests cover rejection of a missing objectifying fact, an excluded guard and a crossing constraint, as well as preservation of a selected guard. Unsupported exact expressions and explicit-domain counts take precedence over excessive work in the valid mixed model. Stale model bytes still fail validation. External reference populations remain outside the standalone API.

## Changes during verification

The second measured turn produced a disconnected variable in the precedence test. The requalified turn connected the added atom to the existing binding. In that turn two default regressions failed before the projection repair and passed afterward. A new native test stopped at unqualified-backend both times. The owner authorized an unmeasured change limited to temporary test registration of the private adapter. The before and after test digests are in the verification record. All 43 default and 15 native tests passed after that correction. The source used for the benchmarks was unchanged by the test correction.

The component suggestions were considered individually. Recovery verification checks a different bundle format. Semantic snapshot rows cannot select a source-bound fact and object closure. Artifact removal would mutate the file whose identity the runtime needs to preserve. None provides the operation required here. The bridge reuses the existing Soufflé renderer, bundle verifier and declared reference vocabulary. The inventory adds eight dynamic occurrences. Direct query reads remain at 304 with the same ceiling of 365.

## F7 and F10. Workload and timing

Both scales matched Python and the expected answers for 129 of 200 questions. The other 71 comprised 69 unsupported features, including all 30 explicit-domain aggregate questions, and two resource refusals. There were no mismatches, omitted cases or timed refusals. Each fitting projection used 5 to 72 input rows. No single program processed the entire large snapshot.

| Asserted rows | Repetitions | Timed heads per arm | Soufflé seconds | Python seconds |
|---:|---:|---:|---:|---:|
| 6,200 | 5 | 12 | 7.0828 | 0.0838 |
| 620,000 | 3 | 12 | 16.2515 | 0.0733 |

Each number is the median of the per-repetition sums over the 12 supported queries in the fixed set of 20. Eight were excluded before timing, including both resource refusals. The driver alternated arm order on prepared snapshots and measured each call to evaluate_result. The driver recorded 120 small and 72 large observations across the two arms. Python was faster in both runs. Elapsed time includes projection, worker launch and engine initialization. In the separate coverage pass, each of 129 fitting cases per scale recorded two private child launches. Median combined launch durations were 4.98 ms on small and 9.77 ms on large. Public startup is unknown. Driver and direct-child RSS values are cumulative high-water marks. They exclude engine grandchildren of the public worker and cannot establish a per-query or simultaneous process-tree peak. There was no OS process census.

## F8 and F9. Review status and checks

The final focused run on beast-3 passed 15 native tests, the measurement smoke test, 104 direct tests, 78 consumer tests, 592 affected tests, 940 issue 171 guard tests and 238 additional layer, inventory and export checks. These selections overlap. The first verification wrapper looked for a missing alias of the lint baseline after the checks ran. A direct byte comparison passed. The complete rerun with the corrected baseline filename produced the recorded results. No full-suite pass is claimed.

## Review boundary

Application candidate 021163c3df34064e1154a94daad7d8f96ca4e8b1. The submitted review and evidence revision is 16c25a2bbf26e2b5c1a6c8a67586127ab17cd6df. Only this private adapter is under review. The default backend name remains reserved. There has been no joint admission or cross-engine integration.

The full measured ledgers are [small](../phase-4/repair/small.json) and [large](../phase-4/repair/large.json). The [verification record](../phase-4/repair/verification.json) retains the original digests, the path-normalized ledger digests, tested source hashes, earlier failures and reruns. All tracked source and tools files matched the remote source manifest before and after the final measurements on beast-3. Other jobs ran concurrently. These runs are specific to this workload and machine.

## Frozen exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    15 passed, 43 deselected in 13.57s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 3.39s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    104 passed, 74 deselected in 40.65s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.19s
    exit 0

    $ uv run python scripts/test_affected.py
    592 passed, 75 deselected in 92.51s (0:01:32)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 202.83s (0:03:22)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 141 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base bc455b603db27c455375b266fbe89ee2cb15f377 --strict
    changed against bc455b603db27c455375b266fbe89ee2cb15f377 (bc455b6): 15 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short
    238 passed, 60 deselected in 78.57s (0:01:18)
    exit 0

The narrow owner exception covers the identical pre-existing Ruff output only. The base and current digest is a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. The optional component rules checker did not run because the project does not configure its rules file. No certification was requested.

## Benchmark accounting

    $ python -m tools.measure_souffle_derivations --scale small --out small.json
    exit 0

Small ledger SHA-256 ac72739828a9f75dc4ffa94976867090b76da21345343babbf17c4a8476d0a0e. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population 25850f159927765c5c55e7eccab75676da9f281270a9ccc5ccb33f8e5cc59def. Questions 200. Outcomes {"fit": 129, "resource-limit": 2, "unsupported-feature": 69}. Mismatch count 0. Timed refusals 0. Repetitions 5. Native identity matched before and after. Omitted timing heads q_join_00, q_join_01, q_join_03, q_aggregate_00, q_aggregate_01, q_aggregate_02, q_exact_00, q_exact_01.

    $ python -m tools.measure_souffle_derivations --scale large --out large.json
    exit 0

Large ledger SHA-256 b287ab74d6e7827d2b74e4da9c2f39f31b5d5143cfd92759d59e87f3407ced9e. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population f280c571b585d9606e65daf86907da350c671395e1f67c5bc913a28fd8648f0a. Questions 200. Outcomes {"fit": 129, "resource-limit": 2, "unsupported-feature": 69}. Mismatch count 0. Timed refusals 0. Repetitions 3. Native identity matched before and after. Omitted timing heads q_join_00, q_join_01, q_join_03, q_aggregate_00, q_aggregate_01, q_aggregate_02, q_exact_00, q_exact_01.

## Independent input checks

Run ten supervised workers on Darwin that exit 7 before the first result frame. Require execution-failure and inspect the test parent's direct children. Feed a trailing space on a synthetic 2.5 version line to both private identity checks. Other tests exercise a real native engine, an unrelated process and a live descendant. The checks below have narrower scope.

    darwin Counter({'execution-failure': 10})
    driver 2.5
    bridge 2.5
    unreaped direct children after probe 0

## Regression index

The following case names identify executable controls in tests/test_souffle_derivations.py. The command results above show the selected runs.

    test_first_query
    test_prepared_public_rows_and_disclosure
    test_invalid_native_rows_refuse_without_partial_result
    test_bridge_result_bounds_and_serialization
    test_driver_and_bridge_share_runtime_admission
    test_runtime_identity_rejects_file_drift
    test_missing_tool_width_timeout_and_output_limit
    test_complete_roster_and_unsupported_filter
    test_wrong_declared_role_refuses_before_publication
    test_wrong_returned_primitive_refuses
    test_substituted_valid_bundle_and_unknown_relation
    test_render_budget_and_unsupported_precedence
    test_native_integer_edge_and_empty_head
    test_native_complete_join_cycle_count_and_negation
    test_empty_head_and_incomplete_coverage_are_distinct
    test_preflight_refusals_never_invoke_tool
    test_unlisted_export_code_is_value_free
    test_count_copy_uses_supplying_relation_bound
    test_aggregate_bound_sums_swapped_count_roles_before_join
    test_count_helper_anchor_scan_is_charged_before_native_launch
    test_count_values_circulating_in_positive_component_are_bounded
    test_aggregate_does_not_inflate_independent_recursive_domain
    test_worker_group_and_parent_root_reaped_after_hang
    test_worker_exit_before_frame_reaps_group_without_masking_failure
    test_partial_worker_frame_obeys_deadline
    test_adapter_uses_outer_deadline_at_4999_and_5000_ms
    test_export_refusal_codes_remain_distinct
    test_exact_emission_visit_boundary
    test_deadline_at_4999_and_5000_milliseconds
    test_sigterm_unwinds_worker_bundle
    test_deadline_after_verification
    test_public_membership_refuses_before_worker
    test_native_projected_generator_matrix
    test_projected_irrelevant_and_required_oversize
    test_projected_native_ceiling_equality_and_overflow
    test_original_model_byte_overage_is_resource_limit
    test_unsupported_operation_precedes_excessive_work
    test_projection_guarded_constraint_scope
    test_projection_retains_selected_constraint_and_refuses_crossing_scope
    test_projection_direct_boundary_and_branch_controls
    test_native_projection_excludes_unrelated_instances
    test_projection_retains_inherited_object_references
    test_projection_refuses_excluded_objectifier
    test_benchmark
    test_benchmark_records_public_and_timed_deadlines
    test_native_projection_renamed_symbol_and_role_order
    test_native_bridge_signed_endpoints
    test_native_bridge_one_over_refuses
    test_native_three_proofs_count_two_distinct_values
    test_native_numeric_order_in_whole_model_filter
