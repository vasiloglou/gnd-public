# Phase 1 progress · GND CI performance

**Open for Linux timing evidence.** This is an interim record. The [approved scope](phase-1-gate.md), [Ruff ruling](lint-ruling.md) and original scheduling weights remain in force. The change is local.

## Claim

The Linux workflow records a default reference and every selected phase under the original four-shard assignment. Setup, call and teardown are counted once when applicable. Refresh checks a complete default selection before atomically replacing weights. The refreshed path uses a measured total only for identical module membership. A different selection gets the existing per-item estimate. The legacy file and the scheduled commands remain unchanged.

## Coverage and measurement

The macOS default collection retained all 25,243 IDs selected at `19a2ff23` and added 57. The four groups contained 5,377, 6,893, 6,918 and 6,112 items. Each shard preserved collection order. The combined IDs matched the reference by multiplicity. Applying the original scheduler to this same collection gave each shard exactly the same ordered IDs. Checks also exercise real filters, duplicates, swapped outcomes, skips and failure paths.

A size probe with real IDs and artificial phase rows took 85,657,127 bytes unsharded, above the old 64 MiB limit. The bounded 128 MiB reader and writer round-tripped both that document and the four separate documents. This checks capacity only.

An unsharded training run and independent four-way validation covered 493 focused cases on Darwin arm64 with Python 3.11.15. Replay on the validation costs predicted a peak of 48.97 seconds under the original weights and 22.29 under the temporary candidate. Rerunning the four proposed shards gave identical per-node phase outcomes and session success. Their longest observed pytest invocation was 21.49 seconds, versus 49.48 under the original assignment. These were serial local invocations. The temporary override produced a pytest assertion-rewrite warning because the harness imported the plugin early. A filtered refresh was refused and the proposed file stayed outside the repository.

The sample comprised test_rf5_commands, test_rof4_accept_identities, test_rf9_repairs, test_pull_request_policy, test_rf6_query_policy, test_rf8_structure and test_disclosure_docs under tests. The unfiltered reference and coverage checks used the full default selection.

## Gate output

On `148c6275` the focused policy, shard and timing selections, affected test command, structural guard list and strict changed index all returned zero. Commands are in [the spec](phase-1-spec.md) and [the plan](ci-performance-plan.md). The policy command was `uv run pytest -q tests/test_pull_request_policy.py --tb=short`. The broad default lane remains on the integrated main push.

```text
77 passed in 2.46s
18 passed, 59 deselected in 2.19s
43 passed, 34 deselected in 0.09s
210 passed in 3.10s
937 passed, 2 deselected in 181.27s (0:03:01)
changed against origin/main (19a2ff2): 14 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
```

Repository-wide `uv run ruff check` returned 1 at both the pinned base and the candidate. Comparing the complete concise reports returned 0. Both have SHA-256 `9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987`. The two changed Python files passed separately.

```text
Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
```

## Implementation evidence

The measured controller used six turns including the stopped model qualification. Final entry and completion were verified with seven observations and no trace issues. The local commit advanced HEAD before the controller read the parent-bound affected-check receipt. The coordinator checked the parent, staged tree, tested diff and every evidence hash independently after commit. The automated checkpoint remains pending. This note makes no completion or native approval claim.

From `73a8fb907898f51db8af48825712ebdc24242dc7` to `148c6275c9c08a2ecc63d86ec2fadb366e0a81af` the phase reader counted 450 source lines including docs and workflow, 546 test lines, zero fixture and generated lines, and no unknown paths. It reported “missing or stale approval binding at base” and supplied no original or applicable estimate hash or ratio. The ordinary [ruling](phase-1-gate.md) was checked against the spec and plan bytes at the base. Their SHA-256 hashes match. The unchanged prose ranges are 160–365 source and 115–320 tests. The extra tests exercise real pytest invocations, malformed inputs and failure diagnosis. Reuse the existing capture builders on future changes.

## Review and refactoring

[Round 1](reviews/phase-1-r1/review.md) and [round 2](reviews/phase-1-r2/review.md) used the same independent Gemini reviewer via agy. The reviewer traced the selection and scoring logic and the acceptance workflow from the supplied material. Both rounds requested changes. See the [first](reviews/phase-1-r1/FINDINGS.md) and [second](reviews/phase-1-r2/FINDINGS.md) dispositions. Local controls reproduced the problems, including an empty comparison path and a session failure with unchanged phase outcomes. The final corrections have local checks only. The reviewer did not execute the suite.

What did this work reveal about existing structure that should change? The existing shard plugin already sees the post-filter selection. Keep capture and scheduling there. Refresh, comparison and replay share the same partition and phase checks. No change to product code or test fixtures was needed.

## Refuted premises and boundary

The previous top-20 logs cannot populate complete weights. A faster predicted peak in a focused sample does not establish a faster full job. Before changing weights, collect two independent sets of complete Linux 3.11 reports under the same revision and runner profile. Freeze on the first, replay on the second and require a lower peak. For hosted confirmation compare actual per-phase outcomes, elapsed maximum, aggregate compute and queues. The 10% target remains unverified.

## Open questions

- Which two complete Linux captures will support G1 and G2? Retain the current weights pending that evidence.
- Which runs establish actual elapsed time and equal outcomes? Keep the main comparison and Full GND close review pending.

## Evidence digests

SHA-256 for the local implementation and review records follows.

```text
67116fe09e961dab419820785bd2437ecc4f1138628e88a62dc3f26a11895734  scripts/ci_shards.py
9d41c8b753031cf4e80f5bc66ba1b69b2f854e11d6bf080187bf0700f898617b  scripts/ci_module_seconds.json
7c198af51eef6e0de925ebde83a1f11cdde8550427f5e5b4871239ea6ae4bf01  .github/workflows/development.yml
52214fd1bb57de15f3ba1d416ad3861f152ac1a1301c399491057e85cf69951c  tests/test_pull_request_policy.py
558808740979bc943bdbbe5df21dc5939d640975d151ffa3095d2d37fece1b6b  CONTRIBUTING.md
70c3485161ab3a3d35b2114b08d479df643f3c91ec8a7d0d66b220ab2d7f5da1  .gnd-planning/milestones/ci-performance/notes/reviews/phase-1-r1/review.md
2ed7f9dfdcd4f607153a0a3e476a983f351bc79fbee54e2662a50e59c8405d79  .gnd-planning/milestones/ci-performance/notes/reviews/phase-1-r1/brief.txt
9b6d785a2b752767613584615f5c81cf2bc96f139d1de1b4d487589adc438e0f  .gnd-planning/milestones/ci-performance/notes/reviews/phase-1-r1/FINDINGS.md
1b1dd395b17980572b8e326305dc9df2955375303a176d03da1d2004c16a685f  .gnd-planning/milestones/ci-performance/notes/reviews/phase-1-r2/review.md
5cda8cc181c21fbb3f7b509117b2cebf6688472609b741ea7ecee953fd146b83  .gnd-planning/milestones/ci-performance/notes/reviews/phase-1-r2/brief.txt
bd5a0ce79a2ff4da249ba66a2b3e70635db4fbe3cf7910197ea418103e839ced  .gnd-planning/milestones/ci-performance/notes/reviews/phase-1-r2/FINDINGS.md
```
