# Soufflé phase 5 · Clause identity and worker cleanup

The candidate at 7b0461342e5984b152b14d6094529822bfe81cf7 addresses the [round seven findings](../../notes/reviews/close-r7/FINDINGS.md) on the private backend. The [phase gate](../../notes/phase-5-gate.md) covers measured implementation and local verification.

## Clause coverage

Before bounding work, compare selected components and normalized clauses with the source model. A repeated, missing or altered clause causes refusal. On beast-3 two input edges and the forward and reverse branches produced four rows in the public control and four in the native bundle, with a work bound of four. Removing the second branch from the private plan previously gave a bound of two and four results. The same partial plan now refuses with malformed-result.

Two default tests failed before the first change. The first candidate passed 46 default tests but failed four signed endpoint cases because the validated YAML reader represents zero with an Integer subclass. The second change compares scalar categories and values, retaining Boolean, Integer and Float distinctions. The final selection passed 54 default and 15 native tests.

## Process supervision

The supervisor waits for group disappearance within the remaining one-second allowance after reaping the leader, then attempts directory cleanup. A failed cleanup overrides an otherwise successful result. Parent-side cleanup preserves an earlier refusal. A worker close error can replace a compile refusal with close-failure. The tests exercise a surviving group through the deadline and verify that an absent group receives no further signal. The separate five-second request deadline is unchanged.

The supervisor repeated the early exit probe six times with a sleeping descendant and six times with one that acknowledged ignoring SIGTERM before its leader exited 7. No descendant PID was visible on entry to directory cleanup or after the allowance in any run. All requests returned execution-failure. Previously the resistant PID was visible at cleanup six times. A PID can denote a zombie. These checks do not establish behavior under every scheduler or after loss of the parent itself.

## Measurements on beast-3

[Small](../phase-5/repair/small.json) and [large](../phase-5/repair/large.json) retain every one of the 200 generated questions per scale. Both runs used the same 64-bit Soufflé 2.5 binary with SHA-256 0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c. The driver observed no mismatches or omissions. The timing columns are medians in seconds over individual successful head requests, pooled across repetitions of the eligible subset of 20 selected questions. Neither column estimates a 20-head batch.

| Base rows | Fit | Unsupported | Resource refusal | Timed heads | Repetitions | Python | Soufflé |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 129 | 69 | 2 | 12 | 5 | 0.005848 | 0.546401 |
| 620,000 | 129 | 69 | 2 | 12 | 3 | 0.004834 | 1.090773 |

Other checks ran concurrently. RSS reports are cumulative high-water marks. Direct child accounting omits grandchildren. No process census or general speedup is inferred. Source and executable hashes were checked before and after measurement. The ledger replaces the runtime directory with $RUNTIME and retains raw and normalized digests in [verification.json](../phase-5/repair/verification.json).

## Verification and scope

The [verification record](../phase-5/repair/verification.json) includes intermediate failures, exact focused check results, supervised turns and probe output. The final selections overlap. Strict component checks passed. The snapshot projection helper returns existing fact rows and cannot verify the selected derivation clauses. The new projection uses the same clause iterator as plan construction. The optional rules inventory is absent. Four dynamic lookups were recorded. Direct reads stayed at 304 against a ceiling of 365.

Ruff exited 1 with output identical to the [116-finding baseline](../ruff-baseline.txt) under the approved exception. The phase review is recorded in the delta. This close review remains pending. Shared supervisor integration and registration remain with #443.

## Evidence for the close decision

The preceding phase measurements refer to the application commit above. The independent decisions below supersede any pending status in that snapshot. The panel has a separate threshold of four valid responses in this round. No registration, integration or publication decision is implied.

- small.json SHA-256 61e8cdc456b4742eca670909d74d456601f340292521eeb11f4922f3f86acdaf
- large.json SHA-256 dc3947e3c7a5e900c18362f867cb66036698d9ec0068c63a9a2289d771ac9451
- verification.json SHA-256 08d6000265ad13d81c9b0a8a1d259750acffaf260ac5547bd92c8321f127d1fe

The following focused checks ran on beast-3. Selections overlap. The owner exception covers only identical Ruff output. Its SHA-256 was a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.

```text
uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
Exit 0 · 15 passed, 54 deselected in 14.01s
uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
Exit 0 · 1 passed in 3.48s
uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
Exit 0 · 115 passed, 74 deselected in 45.41s
uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
Exit 0 · 78 passed in 8.16s
uv run python scripts/test_affected.py
Exit 0 · 603 passed, 75 deselected in 115.32s (0:01:55)
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
Exit 0 · 940 passed, 2 deselected in 203.45s (0:03:23)
uv run ruff check
Exit 1 · Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
python3 scripts/components_index.py changed --base main --strict
Exit 0 · changed against main (b6a9f88): 196 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
python3 scripts/components_index.py changed --base fc6f1e40f710cca6c31d4d66a368cd478eced2ba --strict
Exit 0 · changed against fc6f1e40f710cca6c31d4d66a368cd478eced2ba (fc6f1e4): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
python3 scripts/components_index.py --check --strict
Exit 0 · (no output)
uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short
Exit 0 · 238 passed, 60 deselected in 75.40s (0:01:15)

```

## How much of the workload fits the verified limits and what happens beyond them?

129 of 200 matched at both scales. The other 71 returned explicit refusals. The following are the 20 fixed timing candidates. Only rows marked fit contribute timings.

| Head | Small | Large |
|---|---|---|
| q_join_00 | resource-limit | resource-limit |
| q_join_01 | resource-limit | resource-limit |
| q_join_02 | fit | fit |
| q_join_03 | unsupported-feature | unsupported-feature |
| q_join_04 | fit | fit |
| q_join_05 | fit | fit |
| q_anti_00 | fit | fit |
| q_anti_01 | fit | fit |
| q_anti_02 | fit | fit |
| q_anti_03 | fit | fit |
| q_filter_00 | fit | fit |
| q_filter_01 | fit | fit |
| q_filter_02 | fit | fit |
| q_filter_03 | fit | fit |
| q_aggregate_00 | unsupported-feature | unsupported-feature |
| q_aggregate_01 | unsupported-feature | unsupported-feature |
| q_aggregate_02 | unsupported-feature | unsupported-feature |
| q_exact_00 | unsupported-feature | unsupported-feature |
| q_exact_01 | unsupported-feature | unsupported-feature |
| q_recursive_00 | fit | fit |

The approved exception is limited to byte-identical Ruff output. Phase 5 owner gate SHA-256 c587d0cfe7896e36d1984f8e552e2926e16677f9c684e2d3c4959baefe374afe.

## Focused case inventory

tests/test_souffle_derivations.py includes parametrized and optional cases. The command summaries above give actual executed counts.

```text
176 test_yaml_zero_clause_matches_validated_plan
196 test_source_clauses_bound_private_work
302 test_source_clause_check_accepts_multi_head_recursion
355 test_first_query
409 test_prepared_public_rows_and_disclosure
449 test_invalid_native_rows_refuse_without_partial_result
462 test_bridge_result_bounds_and_serialization
493 test_driver_and_bridge_share_runtime_admission
529 test_runtime_identity_rejects_file_drift
545 test_missing_tool_width_timeout_and_output_limit
565 test_complete_roster_and_unsupported_filter
586 test_wrong_declared_role_refuses_before_publication
612 test_wrong_returned_primitive_refuses
631 test_substituted_valid_bundle_and_unknown_relation
671 test_render_budget_and_unsupported_precedence
703 test_native_integer_edge_and_empty_head
718 test_native_complete_join_cycle_count_and_negation
828 test_empty_head_and_incomplete_coverage_are_distinct
849 test_preflight_refusals_never_invoke_tool
872 test_unlisted_export_code_is_value_free
881 test_count_copy_uses_supplying_relation_bound
923 test_aggregate_bound_sums_swapped_count_roles_before_join
962 test_count_helper_anchor_scan_is_charged_before_native_launch
993 test_count_values_circulating_in_positive_component_are_bounded
1098 test_aggregate_does_not_inflate_independent_recursive_domain
1131 test_worker_group_and_parent_root_reaped_after_hang
1152 test_worker_exit_before_frame_reaps_group_without_masking_failure
1190 test_ready_resistant_descendant_is_gone_before_root_cleanup
1225 test_group_cleanup_waits_within_one_allowance
1281 test_private_cleanup_error_is_reported
1308 test_disappeared_group_receives_no_second_signal
1340 test_cleanup_failure_preserves_refusal_precedence
1363 test_partial_worker_frame_obeys_deadline
1379 test_adapter_uses_outer_deadline_at_4999_and_5000_ms
1414 test_export_refusal_codes_remain_distinct
1444 test_exact_emission_visit_boundary
1486 test_deadline_at_4999_and_5000_milliseconds
1517 test_sigterm_unwinds_worker_bundle
1557 test_deadline_after_verification
1577 test_public_membership_refuses_before_worker
1602 test_native_projected_generator_matrix
1654 test_projected_irrelevant_and_required_oversize
1686 test_projected_native_ceiling_equality_and_overflow
1757 test_original_model_byte_overage_is_resource_limit
1777 test_unsupported_operation_precedes_excessive_work
1842 test_projection_guarded_constraint_scope
1881 test_projection_retains_selected_constraint_and_refuses_crossing_scope
1943 test_projection_direct_boundary_and_branch_controls
2033 test_native_projection_excludes_unrelated_instances
2081 test_projection_retains_inherited_object_references
2130 test_projection_refuses_excluded_objectifier
2177 test_benchmark
2207 test_benchmark_records_public_and_timed_deadlines
2245 test_native_projection_renamed_symbol_and_role_order
2292 test_native_bridge_signed_endpoints
2316 test_native_bridge_one_over_refuses
2341 test_native_three_proofs_count_two_distinct_values
2399 test_native_numeric_order_in_whole_model_filter
```

## Round nine · interpretation and outstanding risks

The application and verification inputs are unchanged since [round eight](verification-r8.json). That round had three valid responses. Four distinct valid reviews in this run are required. The question for this private milestone is how much of the workload fits the verified limits and what happens beyond them.

Each scale has 200 generated cases with 49 distinct rule definitions, many varying only in thresholds. This measures synthetic coverage. No estimate of downstream business coverage follows. Only two queries involve the growing archive relations. Of the 129 fitting cases per scale all 129 have the same projected row count, encoded cell count, work bound and bundle size as their counterparts at the other scale. The [per-case analysis](../../notes/reviews/close-r8/fit.csv) is bound below.

| Cases per scale | Projected rows | Encoded cells | Work bound |
|---:|---:|---:|---:|
|40|24|48|24|
|30|15|15|24|
|20|64|112|2,304|
|19|72|120|6,924|
|10|19|19|60|
|9|9|14|26,933|
|1|5|10|26,717|

The fixed core has 120 rows. At small scale each of the first two archives contains 94 rows. With 12 categories the conservative join product is 106,032, over the 100,000 limit. At large scale the two factors of 9,537 already suffice. Both archive questions refuse safely. The large run exercises handling and projection of a 31,761,809-byte source. Successful requests never send more than 72 input rows to native computation. The lower Python median on large reflects pooled timings of the same small selected relations after loading, with concurrent checks and different repetition counts. No general scaling claim is justified.

The [private probes](../../notes/reviews/close-r8/controls.txt) show that empty excluded assertions and absent assertions give identical projected bytes. A populated assertion fails validation. A worker close error during a compile refusal hides the original reason and still returns no payload. The parent cleanup path preserves an earlier refusal even when removal fails. A directory may remain. Track private diagnostics, worker double faults and forged private kind tags with the integration maintainer under #443. Any evidence that these change valid answers or violate a required public guarantee remains blocking.

- fit.csv · SHA-256 3d218fef410d35d2098ebd62b6f8eab0221f4a0e7b327dcd377c3dab4b1e7e05
- controls.txt · SHA-256 c948fcb7543e1e4ddbdc782c1c71a1417141f1a37ea18912e0748b86beddb66a
- FINDINGS.md · SHA-256 4bc8db425f314ca34d5f2e0d48f6a6f514eba3fe7c9ac67e1ae2c068f9518535
