# pyrel-derivations verification results

Candidate d975034a5ea277739f0f83665e10a65d58a6eded. See [verification](verification.json) for the phase audit, current revision and checks. The historical Ruff baseline matches byte for byte. The full default suite belongs to main push.

## Local PyRel qualification

The two full runs on beast-3 used relationalai 1.30.1 with DuckDB 1.5.5 in an isolated interpreter. See [the workload](../phase-2/workload.json), [small sample ledger](../phase-2/small.json), [large sample ledger](../phase-2/large.json) and [source checksums](../phase-2/sources.sha256). The frozen generator ran all 200 questions at each scale. Python used four ordered requests under one preparation. All supported typed answers matched the independent expected values and Python. Each scale had 168 supported questions, 30 unsupported features and two resource refusals. The fixed timing set covered 15 of 20. No speed claim.

| Rows | Paired repetitions | Python fresh batch median (s) | PyRel fresh batch median (s) | Completed native batches |
|---|---:|---:|---:|---:|
| 6,200 | 5 | 0.439 | 3.643 | 174 |
| 620,000 | 3 | 4.004 | 7.856 | 172 |

Cumulative memory reports are process high-water marks. Internal transfer and process counts are structural estimates. The owner has not approved publication or release. The public name remains reserved pending integration.

The local close run recorded five native timeouts and a standalone smoke timeout. Matched sources on beast-3 passed all 11 native tests and the smoke under the original deadlines. The small and large official runs each had zero missed evaluation deadlines. The observed variability precludes a general latency guarantee. See the retained local failures and remote rerun logs. Other checks ran locally.

## Exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    exit 0
    11 passed, 57 deselected in 38.71s

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    exit 0
    1 passed in 5.16s

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    exit 0
    156 passed, 65 deselected in 15.11s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0
    78 passed in 32.51s

    $ uv run python scripts/test_affected.py
    exit 0
    575 passed, 12 deselected in 402.78s (0:06:42)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0
    940 passed, 2 deselected in 838.76s (0:13:58)

    $ uv run ruff check
    exit 1
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0
    changed against origin/main (b6a9f88): 83 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base b6a9f881 --strict
    exit 0
    changed against b6a9f881 (b6a9f88): 83 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0
    (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0
    204 passed, 1 deselected in 254.17s (0:04:14)

## Review evidence for round 3

The owner authorized this additional six-seat round with four valid reviews required. Neither previous round satisfied that threshold. The [intake](../../notes/auto-intake.md) permits only an identical historical Ruff failure. Ruff exited 1 with 116 findings. The [baseline](../ruff-baseline.txt), intake, close run and fresh pre-panel check were compared byte for byte and share SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. This satisfies the owner’s parity exception. Lint itself remains red.

The benchmark sources in the linked manifest match candidate d975034a5ea277739f0f83665e10a65d58a6eded and were rechecked against the worktree. The supervisor verified the remote source manifest and output hashes on beast-3. Host attribution comes from that check. Raw report SHA-256 values before portable path normalization follow.

- small raw a9a402be4638b5d1db8bafed164e4ccff251405bf2bed6f0edaae3c8fba68c08, portable a470af6e01c117345239e0c7f7c66d5c5ada2fe651ef245d6909d29aba0bc94b
- large raw c6dc5a4fb8f464fd7d5ba9538d2f7e1f0536ec17471b5339fd78f5e8445849be, portable 7be8fc8037d24fa72e093776c16bc1a79f9413c3944e18563c175da6f343a73e

## Deadline and qualification boundary

The shared five-second evaluation limit applies unchanged at both scales. In src/gnd/prepared_derivations.py lines 33–38, preflight precedes dispatch to src/gnd/derivation_backend_process.py lines 58–99. That outer clock starts before process.start(), covering controller startup, input transfer, compilation, the isolated interpreter, return transfer, join and result validation. The inner worker clock in derivation_backend_pyrel.py lines 444–514 starts after serialization and cannot extend the outer deadline. Snapshot preparation is outside both. The fresh large median of 7.856 seconds exceeds five seconds end to end. No five-second fresh-call guarantee is supported.

[Local native failures](local-native.txt) affected test_native_two_batches_claims_and_empty, both populated and empty-typed mandatory nonrecursive cases, the four-edge-four-hop closure and test_benchmark. The [standalone smoke](local-measurement.txt) also timed out. Those runs failed qualification locally. Contention is plausible but unproven. The [native rerun](native.txt) and [smoke rerun](measurement.txt) on beast-3 used [matching tests](native-tests.sha256) and unchanged limits. Qualification evidence is confined to those successful host runs. Local reliability remains unresolved.

## Counts and selection

Each scale had 168 successful single-head evaluations plus one first comparable 15-head batch plus five or three later batches, yielding 174 or 172 completed native batches. Counts in structural_counts are estimates from tools/measure_pyrel_derivations.py lines 123–133. Each success implies a controller, one engine worker, two input transfers and one program creation, staging, initialization and compute. These estimates exclude failed attempts and cannot quantify extra internal copies. The paired comparison uses only the same 15 supported heads in each arm. The first comparable launch follows coverage and may benefit from host caches. Every later launch uses a fresh process.

The small first supported coverage attempt (q_join_02) took 3.730033 s. First comparable fresh total was 3.577550 s, including 3.147700 s evaluation and cleanup.

The large first supported coverage attempt (q_join_02) took 2.776584 s. First comparable fresh total was 7.578661 s, including 3.730255 s evaluation and cleanup.

small excluded q_join_00 (resource-limit), q_join_01 (resource-limit), q_aggregate_00 (unsupported-feature), q_aggregate_01 (unsupported-feature), q_aggregate_02 (unsupported-feature).
- Repetition 0 took 0.405467 s preparation and 3.259251 s evaluation with cleanup, totaling 3.664718 s.
- Repetition 1 took 0.426830 s preparation and 3.238161 s evaluation with cleanup, totaling 3.664991 s.
- Repetition 2 took 0.411609 s preparation and 3.100446 s evaluation with cleanup, totaling 3.512056 s.
- Repetition 3 took 0.414827 s preparation and 3.227849 s evaluation with cleanup, totaling 3.642677 s.
- Repetition 4 took 0.441391 s preparation and 3.114492 s evaluation with cleanup, totaling 3.555883 s.

large excluded q_join_00 (resource-limit), q_join_01 (resource-limit), q_aggregate_00 (unsupported-feature), q_aggregate_01 (unsupported-feature), q_aggregate_02 (unsupported-feature).
- Repetition 0 took 4.008799 s preparation and 3.940022 s evaluation with cleanup, totaling 7.948821 s.
- Repetition 1 took 4.011440 s preparation and 3.844316 s evaluation with cleanup, totaling 7.855757 s.
- Repetition 2 took 4.025222 s preparation and 3.736194 s evaluation with cleanup, totaling 7.761416 s.

## Phase 1 changes and rechecks

The [phase audit](verification.json) records these changes since phase 1.

- dev/components/COMPONENTS.md
- dev/components/modules/_root.md
- docs/reference/pyrel-derivations.md
- src/gnd/derivation_backend_pyrel.py
- src/gnd/derivation_backend_pyrel_worker.py
- tests/support/pyrel_application_successors.py
- tests/test_pyrel_derivations.py

The component index and reference describe the expanded scope. Candidate checks supersede historical execution evidence for the adapter, worker and controls. See [direct tests](direct.txt), [affected tests](affected.txt), [guards](guards.txt), [catalog](catalog.txt) and native reruns above. No claim of identical phase 1 code is made.
