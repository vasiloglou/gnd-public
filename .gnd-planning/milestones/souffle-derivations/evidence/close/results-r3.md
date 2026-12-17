# souffle-derivations verification results

Candidate d4e0225de16630fcc25098349477650d508db121. See [verification](verification.json) for the phase audit, current revision and checks. The historical Ruff baseline matches byte for byte. The full default suite belongs to main push.

## Soufflé 2.5, 64-bit

The two runs on beast-3 each produced 129 matched answers, 69 unsupported features and two resource refusals across the same 200 questions. No mismatches or timed refusals. Twelve of 20 fixed timing questions were supported. Reported times are medians of the sum of 12 single-question calls per repetition under one prepared snapshot per arm. Worker startup, verification and decoding are included. The median totals were 6.541 seconds against Python's 0.098 on 6,200 rows and 19.936 against 0.093 on 620,000 rows. Five and three paired repetitions yielded 120 and 72 arm samples respectively. No speed claim. Reported memory is the parent process cumulative high-water mark.

See the [workload](../phase-2/workload.json), [source checksums](../phase-2/sources.sha256), [small ledger](../phase-2/small.json) and [large ledger](../phase-2/large.json). The raw sample and refusal records retain the actual denominators. Only the executable path was normalized to its name.

## Exit checks

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    exit 0
    9 passed, 26 deselected in 57.15s

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    exit 0
    1 passed in 16.56s

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    exit 0
    87 passed, 68 deselected in 170.16s (0:02:50)

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0
    78 passed in 34.84s

    $ uv run python scripts/test_affected.py
    exit 0
    575 passed, 69 deselected in 415.18s (0:06:55)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0
    940 passed, 2 deselected in 819.22s (0:13:39)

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
    204 passed, 1 deselected in 279.89s (0:04:39)

## Review evidence for round 3

The owner authorized this additional six-seat round with four valid reviews required. Neither previous round satisfied that threshold. The [intake](../../notes/auto-intake.md) permits only an identical historical Ruff failure. Ruff exited 1 with 116 findings. The [baseline](../ruff-baseline.txt), intake, close run and fresh pre-panel check were compared byte for byte and share SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. This satisfies the owner’s parity exception. Lint itself remains red.

The benchmark sources in the linked manifest match candidate d4e0225de16630fcc25098349477650d508db121 and were rechecked against the worktree. The supervisor verified the remote source manifest and output hashes on beast-3. Host attribution comes from that check. Raw report SHA-256 values before portable path normalization follow.

- small raw d2ebb935069c5740122830f39b644abb3eb1657174093ad33d110e41b31d71a3, portable f60a41b3eadb0e072fce3e8df56d1a9c29ef7cca4b90d2f02565e7bbac6deff9
- large raw 34a778c784ada6fa0efee4b9f3f6a9ae9755990f156fd123ca387f48e1043229, portable f8fef895518e1675baa3fd01cc04a8a5db4a352961a66b29a738f96611136116

## Runtime and test identity

Both raw ledgers name the same beast-3 executable. The retained binary at that path was rechecked after the runs. Its banner reported Version 2.5, Word size 64 bits, with ffi, ncurses, sqlite and zlib enabled. SHA-256 was 0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c. This is a retrospective check. The original ledgers did not hash the executable at launch.

The owner-approved unmeasured fixture correction is in commit 82072c6e, tests/test_souffle_derivations.py, SHA-256 a96169b4c580f9c17baa5e94b486e129a67be8cf18bea38fa2f8a4df548408da. The retained test_projection_direct_boundary_and_branch_controls at lines 910–977 loads independent objects from JSON before dumping YAML and requires projection to succeed. This exercises the previously failing path with alias rejection enabled. See [direct checks](direct.txt) and [native checks](native.txt).

The measurement files predate the fixture edit. The benchmark driver does not consume that test fixture. The final production and measurement sources were checked against the benchmark manifest after the edit. The recorded partitions and medians apply to those unchanged sources. The tests were rerun separately with the repaired fixture.
