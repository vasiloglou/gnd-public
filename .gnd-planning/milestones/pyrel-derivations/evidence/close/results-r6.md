# PyRel 2.5.0 on DuckDB 1.5.6

The private candidate at 678877167af469257f71a3b3954daddf9213f98e met the five-second target in the final run. This demonstrates the timing of the tested inputs on beast-3. Python was faster on both scales. Earlier misses remain evidence against unconditional qualification. The [phase specification](../../notes/phase-5-spec.md) and [prior measurements](../phase-4/repair/results.md) remain in force. Independent repair review and four valid close reviews are still required. No registration, publication or closure of #443.

## Runtime and input checks

The [installation guide](../../../../../docs/reference/pyrel-derivations.md) uses a dedicated interpreter. The [2.5.0 distribution](https://pypi.org/project/relationalai/2.5.0/) requires DuckDB at least 1.5.6 and below 2. The selected isolated pair ran on Python 3.13.18. The historic 1.30.1 and 1.5.5 tutorial environment is unchanged. The worker checks both distributions before executing generated code. With the old pair the private worker reports missing-runtime. The public supervisor reports execution-failure with no extensions. Removing the deployment configuration selected an incompatible engine. The working local configuration sets the internal and public schemas with an in-memory connection. The initial installation compatibility probe took about 8.86 seconds and is separate from request timing.

The compiler now passes explicit .json model buffers to GND's strict JSON reader. It preserves mapping, depth, finite number, duplicate key, size and integer checks. YAML and untagged inputs retain the exporter reader. Three same-buffer probes on the 82,455-byte corpus model took 0.115–0.121 seconds through the YAML parser versus about 0.002 seconds for JSON decoding alone. The candidate also walks the decoded values to enforce exporter bounds. Preparation and native runtime costs vary between runs. The reader measurement alone cannot explain the end-to-end difference.

## Workload

The [small](../phase-5/repair/small.json) and [large](../phase-5/repair/large.json) ledgers preserve source and population hashes, exact questions, outcomes, launch timestamps, process observations and samples. Each retains 200 questions, 168 supported with matching answers, 30 unsupported domain counts and two joins refused for resources. The same 15 of the fixed 20 timing heads ran before the coverage sweep and in later fresh batches. No fallback. The first comparable request starts a fresh interpreter. Later requests also use separate interpreters.

| Seconds | 6,200 rows | 620,000 rows |
|---|---:|---:|
| First preparation | 0.2477 | 2.3158 |
| First evaluation and cleanup | 1.5651 | 1.5022 |
| First total | 1.8127 | 3.8180 |
| Later PyRel totals | 1.6846, 1.6993, 1.6841, 1.6812, 1.6871 | 3.9915, 4.0136, 3.9894 |
| Later median total | 1.6846 | 3.9915 |
| Median preparation | 0.2419 | 2.4182 |
| Median evaluation and cleanup | 1.4448 | 1.5781 |
| Paired Python median total | 0.2566 | 2.4432 |

The request deadline covers compilation through validated return. The separate end-to-end measurement includes snapshot preparation and cleanup. Neither clock missed in the final run. Median columns are calculated independently. Of 206 and 204 public calls, 176 and 174 started a compiler, respectively. The 174 and 172 launched workers each recorded a request read, response write and successful return. These counts exclude internal engine copies. Parent peak RSS was 89,145,344 and 2,022,096,896 bytes, respectively. The child high-water readings of 333,529,088 and 333,905,920 bytes do not measure a simultaneous process-tree peak.

## Earlier attempt and verification

Before the reader change, the isolated 2.5.0 pair at small scale had a first total of 1.8137 seconds. The large first batch took **5.0682 seconds** including 2.8372 seconds of preparation and 2.2310 seconds for evaluation and cleanup. The later large totals were 4.8448, 4.9982 and 4.8732. Its large driver exited 1. No results were discarded. See before_json_reader in the [verification record](../phase-5/repair/verification.json) for both earlier reports and the source digests. Host workloads differed. The earlier environment also missed several deadlines.

The first pin tests failed six times on the prior code. The initial port passed 78 default tests but failed 20 of 21 native cases. Correcting the deployment schema and testing refusal at the appropriate boundary brought all 21 to green. Four new strict-reader regressions failed against the prior compiler. The revised module passed 82 default and 21 native tests. The final selections passed 181 direct, 78 consumer, 600 affected, 204 additional and 940 guard cases plus the measurement smoke. Selections overlap. Strict component checks passed. The dynamic inventory records one return annotation and no direct query changes. The optional rules inventory is unconfigured. The only nonzero frozen check was the owner-approved byte-identical [116-finding Ruff baseline](../ruff-baseline.txt).

The original controller's third work reservation stopped on a rejected write. No candidate file changed, as confirmed against all seven earlier file hashes. The audit retained the charge and gap. A separately authorized qualification and one measured turn supplied the strict-reader change. The supervisor regenerated inventories. The verification record includes observed counts for all three completed implementation turns. No further reviews were included.

## Evidence for the close decision

The preceding phase measurements refer to the application commit above. The independent decisions below supersede any pending status in that snapshot. The panel has a separate threshold of four valid responses in this round. No registration, integration or publication decision is implied.

- small.json SHA-256 6e5c9d9eb6ed7a5497217ef6bb8d0fa9a629c990001e7e8df438b2d9f7d0031d
- large.json SHA-256 c7b4d94fff0324842eb5596f6e4868c86f6a833a3a288ef6bfb8ae2f9b4baa29
- verification.json SHA-256 39202175539a3a829b717a4068270c8bd363c8a1192a688f357cb0327999322b

The following focused checks ran on beast-3. Selections overlap. The owner exception covers only identical Ruff output. Its SHA-256 was a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.

```text
uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
Exit 0 · 21 passed, 82 deselected in 30.69s
uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
Exit 0 · 1 passed in 2.66s
uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
Exit 0 · 181 passed, 75 deselected in 7.66s
uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
Exit 0 · 78 passed in 6.49s
uv run python scripts/test_affected.py
Exit 0 · 600 passed, 22 deselected in 87.38s (0:01:27)
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
Exit 0 · 940 passed, 2 deselected in 176.28s (0:02:56)
uv run ruff check
Exit 1 · Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
python3 scripts/components_index.py changed --base main --strict
Exit 0 · changed against main (b6a9f88): 129 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
python3 scripts/components_index.py changed --base ab695d332ae0f57e668d8db707d2c45f41e10779 --strict
Exit 0 · changed against ab695d332ae0f57e668d8db707d2c45f41e10779 (ab695d3): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
python3 scripts/components_index.py --check --strict
Exit 0 · (no output)
uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
Exit 0 · 204 passed, 1 deselected in 60.45s (0:01:00)

```

## Focused case inventory

tests/test_pyrel_derivations.py includes parametrized and optional cases. The command summaries above give actual executed counts.

```text
101 test_first_query
124 test_native_two_batches_claims_and_empty
142 test_native_candidate_pin_is_installed
156 test_native_old_tutorial_pin_refuses_without_fallback
195 test_native_frozen_semiderived_hand_answer
214 test_incomplete_coverage_stays_unavailable
254 test_tagged_json_compiles_without_yaml_parser
265 test_yaml_and_untagged_models_still_compile
286 test_tagged_json_refuses_malformed_and_nonfinite_model
302 test_tagged_json_preserves_unused_metadata_limits
328 test_compiler_groups_matching_primitive_signatures_without_losing_heads
362 test_compile_selects_computed_relation_and_bounds_fanout
403 test_wire_faults_refuse_without_fallback
455 test_unknown_interpreter_refuses_before_launch
465 test_native_typed_cells_and_inert_names
511 test_worker_rejects_version_mismatch_before_generated_code
523 test_worker_rejects_old_requested_pair_before_lookup
538 test_worker_version_and_import_failures_are_distinct
562 test_worker_emits_bounded_malformed_result
576 test_integer_outside_signed_range_is_refused_before_launch
585 test_doubled_definitions_compile_within_phase_budget
606 test_returned_cells_are_bounded_before_engine_work
631 test_high_fanout_is_refused_before_small_projection
650 test_generated_program_has_an_independent_byte_cap
667 test_generated_namespace_collision_is_refused
684 test_unproved_rule_forms_are_refused
720 test_structural_limits_refuse_before_lowering
740 test_digest_is_included_in_request_byte_limit
759 test_stalled_worker_process_group_is_reaped
773 test_exited_leader_eperm_probe_is_reaped
796 test_direct_parent_timeout_reaps_worker_and_next_call_is_clean
857 test_deadline_boundary_includes_decode_and_validation
885 test_exited_root_cannot_orphan_group_or_stop_unrelated_process
932 test_parent_deadline_covers_compilation_and_closes_adapter
951 test_stalled_compiler_is_interrupted_before_native_launch
961 test_worker_bounded_read_and_duplicate_rejection
975 test_worker_main_emits_typed_error_envelopes
990 test_supports_uses_normalized_aggregate
1005 test_admitted_rule_forms_compile_through_shared_lowering
1164 test_native_distinct_over_count_through_both_apis
1212 test_native_tagged_selection_keeps_renamed_joins_and_independent_empty_heads
1241 test_native_mandatory_nonrecursive_fragment
1274 test_native_linear_transitive_closure
1294 test_native_equivalent_linear_closures
1335 test_native_empty_recursive_relation
1342 test_recursive_admission_refuses_nonlinear_and_negative
1365 test_native_integer_endpoints_remain_exact
1391 test_integer_arithmetic_overflow_refuses_before_launch
1418 test_benchmark
1455 test_worker_counts_distinct_output_cells
1472 test_isolated_interpreter_without_pyrel_refuses
1484 test_sum_overflow_refuses_before_launch
1518 test_integer_interval_operations_and_overflow
1537 test_static_refusal_precedes_controller_start
1571 test_recursive_atom_order_and_preflight
1598 test_worker_resource_refusal_transport
1622 test_worker_trace_keeps_build_milestones_and_typed_rows
1656 test_measurement_driver_invocation_forms
1677 test_measurement_timeline_keeps_incomplete_attempts
1705 test_measurement_event_counts_include_refused_attempts
1728 test_worker_lifecycle_events_on_refusals
1756 test_compiler_start_counts_success_and_failure
1778 test_measurement_reference_groups_and_error_path
1823 test_work_bound_equality_is_admitted
```
