# AP0 independent phase review, round 1

Claude Code (Opus) reviewed the diff from `e41250cf` to `56aea0f4` against
the approved AP0 spec and plan. The reviewer read the files in plan mode
and ran in-memory probes. The driver performed the reproductions below
on 2026-12-13. No repair is attributed to this review.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | A stale reader passes the mutation test | yes | blocking | fixed | 9b91c222 | Returning the first positive result forever from `evidence._cached_load` left the entire existing session test green. A same-size edit of the first byte in the bundle's `semantics.md` with its mtime restored left the frozen reader reporting a scope digest. The real reader cleared it and recovered on restoration. Require a reader-independent control.  Regression coverage in test_frozen_reader_is_detected and test_session_matches_fresh_across_populations_and_evidence_changes. |
| F2 | The harness can report success with no usable measurements | yes | blocking | fixed | 9b91c222 | With constant producer identity a three-check installed profile returned 0 with zero walks. Suppressing just the producer count in an authenticated profile also returned 0. Replaying child rows with timing fields removed and empty profile objects produced 22 accepted rows, zero warm samples and zero nonempty profiles. Require mode-specific negative tests and a complete sample check.  Regression coverage in test_reject_broken_producer, test_reject_false_availability, test_reject_changed_middle_report and test_reject_bad_replay. |
| F3 | No producer-only timing or AP1 target | yes | completeness | rejected | — | The profile does omit time columns. Plan §11.2 already sets a measurable target for each default API. Section 11.3 sets AP1's walk budget. Only the paired, uninstrumented AP2 run can establish the wall-time result. The isolated minima are 40.8031 and 45.3701 ms rounded to four decimals. Keep full precision for comparisons. |
| F4 | Missing wheel comparison and invalid external path assumption | yes | blocking | fixed | 9b91c222 | The replay's relative path calculation raised ValueError for the cached 0.7.1 install outside the repo. See the wheel check below. Retain installation provenance and distinguish the workload from the paired source-tree timings.  Regression coverage in test_replay_external_wheel and the retained wheel-check.jsonl profiles. |
| F5 | Same-name callers lose walks | yes | blocking | fixed | 9b91c222 | Two distinct Python functions named `production_identity` in `one.py` and `two.py` invoked the actual roster once and twice. The profile counted two walks instead of three. Preserve distinct caller identities and reconcile totals.  Regression coverage in test_profile_distinguishes_callers and test_profile_rejects_unattributed_walk. |
| F6 | Scope of the counts | yes | completeness | deferred | — | Two measured calls plus the first and warm-up calls made four walks. Only the two measured walks appear in the profile as required by §11.3. Directly invoking transport's `producer_identity` added one walk. AP1 owns documenting the separate live transport boundary and AP2 owns explicit cold, warm-up and measured denominators. |

## Wheel comparison

The driver ran `uv run --offline --no-project --python 3.13 --with get-nick-done==0.7.1 python -I -`
on a cached distribution installed outside the checkout. Python 3.13.15
reported version 0.7.1 under `site-packages`, no evidence directory and
unavailable evidence. On loaded approvals inputs both public routes made
two producer walks for two calls, returned exit 0 with 61 uncovered scope
IDs and matched the recorded default report digest
`a5b97335cde99d66b91999d1f5a88973731ee13976ad3b574e8b62a7b74757f6`.
The installed assurance core, wire and evidence modules and both example
files matched the checkout byte for byte.

The 0.7.2 source baseline differs from v0.7.1 in 26 files under `src/gnd`.
The API and checking service changes concern validation and resolution
of composed models. This probe supports the shared workload, report and
walk count. Latencies do not transfer across interpreters or installations.
No independent distribution provenance check or timed wheel run is claimed.

## Convergence

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdicts |
|---|---|---|---|---|---|---|
| 1 | Claude Code | 6 | 0/6, initial review | 4/6 | Unrated | CHANGES_REQUESTED |

One further independent round is authorized only after blocking repairs.
Apply DVT's review convergence stop rule before dispatch. Keep this review
bound to its original bytes.
