# Prepared Python derivations · proposed close

Review the integrated result at 0c7e9c03b23ae2bd9b6978d23b4a9dcd42034469. This is a proposal for a local milestone decision. The release, production workload, backend choices and publication remain outside scope.

## Acceptance evidence

| Criterion | Evidence | Result |
|---|---|---|
| C1 · Byte allowance | [002](../002-phase-1.md) | JSON at 10485761 bytes is refused by default, accepted at the explicit limit and refused again under defaults. Path, bytes and regular-file reads preserve parser protections. |
| C2 · Prepare once | [003](../003-phase-2.md) | Across 100 requests, one model read, one population read, one structural validation, one marker check and one typed base. A replacement pair opens independently. |
| C3 · Requested dependencies | [004](../004-phase-3.md) | One shared body for the diamond, no unrelated branch visit in the measured cases. The selected exact example visited one input instead of five. The covered empty group survived, and opaque claimed rows now withhold only affected heads. |
| C4 · Measured comparison | [005](../005-phase-4.md) and [table](../evidence/phase-4/comparison.md) | All 200 answers matched at each scale. On 20 timed questions, the median prepared batch was faster than repeated loading at both scales. Prepared single calls were fastest on the larger input. |

## What changed during execution

- The C1 label field is an enum. The UTF-8 control uses the opaque model header. The expected byte counts are unchanged.
- GND admits only asserted catalogues for aggregate domains. The domain test retains counts zero and two. Derived negation and the multiclause diamond exercise intermediate rules. No change to model admission.
- The original C2 preparation discarded opaque markers in claimed rows. C3 captures their sources before projection.
- The pilot included unused recursive work in individual models. The final generator selects only the actual dependencies before compiling and hashing each model. The comparison measures shared setup and pruning together. It cannot isolate one optimization or predict downstream performance.
- Independent reviewers examined phase diffs before repairs. Kimi reviewed the first three. Its last attempt timed out and the owner separately selected GLM-5.4 for phase 4. No phase opinion certifies later changes.

## Integrated checks

The [verification ledger](../evidence/close/verification.json) records the exact selections, earlier record digests at their original commits and the question sweep. The installed wheel example returned all three recursive pairs. The full default suite belongs to main-push CI. Historical, census, production and certification lanes were not selected.

- uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short exited 0 — 186 passed in 40.89s
- uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short exited 0 — 184 passed in 74.07s (0:01:14)
- uv run python scripts/test_affected.py exited 0 — 866 passed in 161.68s (0:02:41)
- uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short exited 0 — 937 passed, 2 deselected in 248.42s (0:04:08)
- uv run ruff check exited 1 — Found 116 errors.
- python3 scripts/components_index.py changed --base main --strict exited 0 — changed against origin/main (b6e27ec): 134 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
- python3 scripts/components_index.py changed --base b6e27ecb --strict exited 0 — changed against b6e27ecb (b6e27ec): 134 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
- python3 scripts/components_index.py --check --strict exited 0 — (no output)
- uv run pytest -q tests/test_derivation_covers.py tests/test_derivation_rule.py tests/test_exact_numeric_aggregates_phase1.py tests/test_incremental_extensions_review.py tests/test_incremental_session_measurement.py tests/test_m3_extension_preparation.py tests/test_package_description.py tests/test_v61_phase2_api.py tests/test_v70_phase3_opaque.py tests/test_v70_phase3_redaction.py tests/test_v70_phase4_fixpoint.py tests/test_v70_phase4_runtime.py tests/test_prepared_derivations.py::test_raised_json_limit --tb=short exited 0 — 279 passed in 10.17s

The owner explicitly allowed only the byte-identical 116 Ruff findings. The [baseline](../evidence/ruff-baseline.txt) matches the integrated output. The owner approved manual staged checks for each missing-hook exception. No hook was installed.

## Questions for the closing review

Does the evidence justify all four criteria within the stated boundaries? Check especially the distinction between the 20-question timing cohort and all 200 individual references, the meaning of the memory measurements and whether the policy and coverage controls support the claimed behavior.

## Focused controls

The integrated direct command runs tests/test_prepared_derivations.py. In test_prepared_budget_coverage_and_unsupported a two-row answer exceeds a one-row budget. A later single row still fits. A covered empty answer is complete under a zero budget. An uncovered input yields incomplete-coverage.

In test_prepared_disclosure_is_per_call_and_precedes_budget only the input role carries a redact marker. Its derived head is protected under customer policy with zero budget, and unredacted=True is refused. The same open snapshot gives a and b under internal policy, rejects an invalid policy and honors a nested customer context. The uncovered empty protected variant also yields protected.

The 100-call control changes an id in each returned row set. On replacement of both files the open snapshot still reports a and b. A later snapshot sees a different model id and only c. The counters reach two reads of each file after the second open.

## Phase evidence from the numbered records

The following extracts preserve the observations at each phase, including interim failures. Relative links inside extracts refer to their source records. The integrated results above apply to the repaired candidate.

### 002-phase-1.md · SHA-256 9db52fa7b146c583db66d65c55ce2ccd23b6f8bb595c1e0b710669c9ace40d7d

~~~text
## What shipped

The three Python population entry points accept max_input_bytes. The default remains 10 MiB and the highest explicit limit is 256 MiB. An invalid option raises ValueError before file access. Size refusals use PopulationLoadError before JSON numeric handling. The descriptor size and the returned bytes both count. [Python reference](../../../docs/reference/python-api.md) describes the call contract. The CLI default and Ossie policy remain separate.

The first reviewed test set produced 16 failures and 14 passes before runtime changes. After implementation the direct selection returned 1 with `1 failed, 157 passed in 5.69s`. The impact run returned 1 with `1 failed, 262 passed in 5.21s`. Both reached the same schema read. The 10 MiB + 1 example exited 0 with `1 passed in 0.27s` before repair. The final selection includes that default refusal, exact-bound acceptance and default refusal again.

## Review and measurements

The owner chose one independent Kimi k3.1-pro review for this diff. The [opinion](notes/reviews/phase-1-r1/review.md) requested changes. The reviewer read the supplied packet without executing it. See [dispositions](notes/reviews/phase-1-r1/FINDINGS.md). The reviewed diff is stored as diff.patch.gz. Decompress it in the review directory to verify the original packet digest. The review covered implementation and initial tests. Catalog regeneration and the test repairs received local checks only. No rerun was authorized. The controller observed 36 usage events for implementation and 15 for repair. Both completed-run checks exited 0 with no reported trace issues. No private traces are published.

Three local fault injections made the corresponding tests exit 1. Removing the forwarded decoder limit broke the raised-size example. Removing the returned-byte check or replacing the bounded read with read() broke the file-growth control. A fourth probe used a combining mark, a non-BMP character, quotes and a backslash in a JSON header and a multi-dot Unicode path. Simultaneous path and bytes calls refused a byte short and accepted at exact length. Fresh-process tests enforce 30 seconds for each of 1 and 12 MiB. These are functional ceilings.

The hook readiness probe returned 1 with no installed hook. The owner approved a phase-specific exception with manual staged checks. Reachability was disabled. A clean detached checkout at 0aa86b90 reproduced the same Ruff output as the base and final candidate. [Owner selection](notes/auto-intake.md) permits only the identical baseline. The [lint output](evidence/ruff-baseline.txt) remains red.
~~~

### 003-phase-2.md · SHA-256 ef7c5713ea8e9ed61a04a8bed75f683f7248cf552ac50057eadec710d51d8470

~~~text
## What shipped

The public prepare_derivations factory takes two paths. A context-managed snapshot returns bounded computed relations from its privately validated base. It applies disclosure on every request, rejects busy and closed use and discards failed request state. The extensions module shares opaque-source propagation, filters opaque asserted rows once and isolates calculation from existing session caches. The API and disclosure references, layer map, inventories and component index describe the new call.

The test-first run returned `12 failed, 65 passed in 2.77s` before the API edits. Initial direct and impact runs failed at an opaque value in a version 1 population. Version 2 is required. Both dynamic query controls initially rejected new annotations and dictionary lookups. The authenticated delta records only the new counted expressions, with no allowance for direct model queries. The guard selection includes both negative and positive controls.

## Review and measured criteria

The [Kimi opinion](notes/reviews/phase-2-r1/review.md) requested changes. See [reproductions](notes/reviews/phase-2-r1/FINDINGS.md). Three repair tests failed before the runtime fixes. A covered opaque ticket plus modulo by zero returned term:mod-zero while full evaluation withheld the affected output. Both now yield opaque-value. A looping population symlink previously caused one model read and now causes zero. A JSON alias of YAML data now gives the same refusal as the population reader. Decompress diff.patch.gz in the review directory to verify the original packet. The later repairs, index and generated evidence were checked locally without another external review.

Across 100 requests the observed model and population reads, loads, structural validation, marker verification and typed base construction were each one. The ordinary calculator ran 100 times. Mutation of output rows did not affect later queries. A second snapshot loaded the replacement. Both measured turns completed with 41 and 30 observations respectively and no reported trace issues. The owner authorized the phase-2 missing-hook exception after readiness exit 1. Manual staged checks applied with reachability disabled. A clean detached checkout at d868fa94 reproduced the identical repository lint output.
~~~

### 004-phase-3.md · SHA-256 c4d28a3827a1fbafec65b42ee52d14ff540b1bff231dcac546ee407ae56f0133

~~~text
## What shipped

Store dependencies with the snapshot. Traverse the union iteratively, select complete reachable components and pass their typed inputs and head set to the ordinary, exact or stratified calculator. Keep global dispatch. Gather opaque sources before dropping claimed rows. In the version 2 claim case the affected head is unavailable with opaque-value and the independent sibling still returns its complete rows. This resolves C3-opaque.

The first test run against the earlier implementation gave `5 failed, 79 passed in 1.45s`. The first candidate returned `1 failed, 177 passed in 3.44s` on the direct selection. A single instrumentation error affected both this and the impact selector.

## Review and measured criteria

The [independent Kimi review](notes/reviews/phase-3-r1/review.md) requested a change to the visit counter. [PD3-01](notes/reviews/phase-3-r1/FINDINGS.md) reproduced with five full visits plus one selected visit. Resetting the counter after the reference isolates the single in_mod execution. Both results carried term:mod-zero. The diamond executes its shared prerequisite once per batch, omits the unrelated 200-row input and includes the alternative c. Removing the extra edge loses c. Restoring the metadata restores equality. Covered negative, domain and recursive queries retained their expected rows. The duplicate asserted a remains in the base. A globally exact model still invokes exact calculation when the selected head is ordinary.

Decompress diff.patch.gz in the round folder to verify the original review packet. The later test corrections and generated catalog received local checks without another external opinion. Measured implementation and repair checks reported 42 and 19 usage observations and no trace issues. Readiness exited 1. The owner granted the phase-3 exception with manual staged checks. Reachability was disabled.
~~~

### 005-phase-4.md · SHA-256 b2245ceb477cff3610620637c47af281d69ff0a8ac31fd64248894d530c4803c

~~~text
## What shipped

The measurement runner creates the frozen workloads, computes independent answers, times four arms and records hashes, latency samples, wall time and process RSS. The public example batches requested heads and uses an explicit byte allowance. The Python reference links to the measured table. The release note is local. A wheel installed in an isolated environment returned the three expected reaches pairs with the example under Python isolated mode.

The [comparison](evidence/phase-4/comparison.md) shows the full table, stage medians, raw samples, interpretation and limits. The large population has 620000 rows across 73 asserted types. All individual references use the entire population and only necessary derived prerequisites. Neither timing nor correctness depends on a production dataset. Separate controls observed output-limit and term:float-overflow.

## Independent review

One reviewer is one reviewer. Kimi reached its 600-second limit with no verdict. The owner authorized a single additional GLM-5.4 attempt through Z.AI. Its [opinion](notes/reviews/phase-4-r2/review.md) requested changes. The [eight dispositions](notes/reviews/phase-4-r2/FINDINGS.md) cover model scope, timing, negative controls, reporting, documentation and reproducibility. GLM reviewed the draft before the repair and the final measurements. Decompress diff.patch.gz in each round folder to recover the original packet. Only local checks covered the repairs before close review.

The test-first run returned three failures and 50 passes without the new tool. The initial guard run had 936 passes, two deselections and one failure for the pending report link. The repair controls returned seven failures and 51 passes before the tool changes and 58 passes afterwards. The phase-4 implementation and repair completed with 42 and 41 observations, respectively, without reported trace issues. Readiness exited 1. The owner approved the phase-4 missing-hook exception with manual staged checks. Reachability was disabled.
~~~
