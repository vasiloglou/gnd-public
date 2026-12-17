# Soufflé repair candidate

Both scales produced 129 matches, 69 unsupported features and two resource refusals over 200 questions. No answer mismatched. Twelve of the 20 fixed questions could run on both engines. Each repetition sums 12 separate calls on prepared snapshots. No timed request was refused.

| Asserted rows | Repetitions | Median summed Soufflé time (s) | Median summed Python time (s) |
|---:|---:|---:|---:|
| 6,200 | 5 | 7.211 | 0.080 |
| 620,000 | 3 | 26.967 | 0.114 |

These are totals for 12 calls. The five-second deadline applies to each individual request. The current invocation strategy showed no speed advantage.

## Changes against the fifth review

- F1. The swapped-count projection previously allowed an oversized join while an unrelated recursive domain was rejected. Each aggregate clause now has its own contribution to the head bound. Independent recursion retains its own domain. Both regressions pass.
- F2. The parent owns the request directory and supervises the process group. The native invocation uses the remaining request deadline. Controls cover a hung child, a partial response frame, the 4,999 and 5,000 ms boundary and cleanup. The persistent DuckDB session is outside this change.
- F3, F7 and F8. The full driver checks identity before and after execution and records native launch observations when available. The executable SHA-256 is `0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`. Startup durations, child counts and memory high-water marks have distinct scopes. Missing observations are unknown. Child high-water marks do not establish a simultaneous tree peak.
- F4 and F5. Tests retain a selected constraint, exclude unrelated constraints and reject an unproved crossing. An intermediate revision accepted a malformed local guard. The final regression also checks changed bindings, changed filters, changed asserted rows and re-preparation of a legal edit.
- F6. Native controls cover signed endpoints, one beyond each bound and three proofs over two distinct keys.
- F9 through F11. The default, native and additional selections exercise the adapter, shared process, exporter, public consumers, layer and query checks. See the exact test commands and hashes below. The earlier alias-free YAML fixture remains covered by the direct projection test. An interim benchmark used an earlier projection module. Its final comparison to the working copy detected that edit, so only fresh runs with matching source hashes are reported here.

The capability matches with recovery verification, application execution and semantic projections were considered. Those routines operate on recovery artifacts, application commands and semantic rows respectively. They cannot supply source-bound bundle admission, typed native decoding or closure validation. The adapter continues to use the existing Soufflé exporter and verifier.

## Review boundary

Application candidate 4bf128526a5c4397f5cd3798575b695f5df080f5. The submitted review and evidence revision is b59f0f0ec5310c3fa4a84fad87231503d7a42615. Only this private adapter is under review. The default backend name remains reserved. There has been no joint admission or cross-engine integration.

The full measured ledgers are [small](../phase-3/repair/small.json) and [large](../phase-3/repair/large.json). The [verification record](../phase-3/repair/verification.json) retains the original digests, the path-normalized ledger digests, tested source hashes, earlier failures and reruns. All tracked source and tools files matched the remote source manifest before and after the final measurements on beast-3. Other jobs ran concurrently. These runs are specific to this workload and machine.

## Frozen exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    14 passed, 32 deselected in 21.62s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 5.60s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    93 passed, 73 deselected in 60.23s (0:01:00)
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 11.02s
    exit 0

    $ uv run python scripts/test_affected.py
    581 passed, 74 deselected in 171.57s (0:02:51)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 313.89s (0:05:13)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 116 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base f100d0901fcf24beb680312583b2f56c189df034 --strict
    changed against f100d0901fcf24beb680312583b2f56c189df034 (f100d09): 17 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short
    238 passed, 60 deselected in 118.00s (0:01:58)
    exit 0

The narrow owner exception covers the identical pre-existing Ruff output only. The base and current digest is a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. The optional component rules checker did not run because the project does not configure its rules file. No certification was requested.

## Benchmark accounting

    $ python -m tools.measure_souffle_derivations --scale small --out small.json
    exit 0

Small ledger SHA-256 b542ddc57d0cc65ec8cad1caa26fefa93293d03581db4c5cd5e219262d17238a. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population 25850f159927765c5c55e7eccab75676da9f281270a9ccc5ccb33f8e5cc59def. Questions 200. Outcomes {"fit": 129, "resource-limit": 2, "unsupported-feature": 69}. Mismatch count 0. Timed refusals 0. Repetitions 5. Native identity matched before and after. Omitted timing heads q_join_00, q_join_01, q_join_03, q_aggregate_00, q_aggregate_01, q_aggregate_02, q_exact_00, q_exact_01.

    $ python -m tools.measure_souffle_derivations --scale large --out large.json
    exit 0

Large ledger SHA-256 feaf2f077b552a49dc002ec8eb911b635e4e5d63258f49f6cd76420de7035a95. Generator 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34. Model 8c360676917e8eb883b140fbdf5038e1caba941f676df50c4417a4d8bc3c103d. Population f280c571b585d9606e65daf86907da350c671395e1f67c5bc913a28fd8648f0a. Questions 200. Outcomes {"fit": 129, "resource-limit": 2, "unsupported-feature": 69}. Mismatch count 0. Timed refusals 0. Repetitions 3. Native identity matched before and after. Omitted timing heads q_join_00, q_join_01, q_join_03, q_aggregate_00, q_aggregate_01, q_aggregate_02, q_exact_00, q_exact_01.

## Independent input checks

A separate work-bound check used distinct keys from 30 upward, their negative samples and a code domain starting at zero. Two count clauses swap the count and group roles. There are two distinct orientations per group because each count equals one. Joining with all codes gives twice the square of the domain size. These are preflight checks only.

    4 accepted, bound 48 pairs 32
    227 swapped grouped arms, refused 103058 pairs

## Regression index

The following case names identify executable controls in tests/test_souffle_derivations.py. The command results above show the selected runs.

    test_first_query
    test_prepared_public_rows_and_disclosure
    test_invalid_native_rows_refuse_without_partial_result
    test_bridge_result_bounds_and_serialization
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
    test_aggregate_does_not_inflate_independent_recursive_domain
    test_worker_group_and_parent_root_reaped_after_hang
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
    test_projection_guarded_constraint_scope
    test_projection_retains_selected_constraint_and_refuses_crossing_scope
    test_projection_direct_boundary_and_branch_controls
    test_benchmark
    test_benchmark_records_public_and_timed_deadlines
    test_native_projection_renamed_symbol_and_role_order
    test_native_bridge_signed_endpoints
    test_native_bridge_one_over_refuses
    test_native_three_proofs_count_two_distinct_values
    test_native_numeric_order_in_whole_model_filter
