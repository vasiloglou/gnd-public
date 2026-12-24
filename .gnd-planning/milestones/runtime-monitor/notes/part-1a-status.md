# Part 1a: what exists and what is open

December 23, 2026 · Not a phase record. C1 and C2a are open. The gate is not shown to work: every test uses a test double, and the shipped module refuses to open a session because it has no checker.

## Checks

| Check | Result |
|---|---|
| `tests/test_gate_journal.py` | 167 passed: the 86 lifecycle scenarios, the 3 answers without rule types, and races, crashes, checker faults and hostile calls |
| Phase 1a command in plan section 9 | 187 passed at aea69982 |
| `scripts/test_affected.py --base 884fe7ae` | 378 passed at aea69982 |
| Safety checks removed one at a time, 24 in all | Each makes a test fail. The row-9 check (T7) fails 15. Two were not covered at first; tests were added |
| `ruff` on the new files, component index `--check --strict` and `changed --strict` | Nothing to fix |
| Guard list | 940 passed at aea69982 |
| Component admission | Not passed (`ambiguous_scope`); the owner's exception applies |
| Codex review of the diff | **Did not happen**, see below |

## Found while testing

- Two processes that created the same new session at once: one was refused with `busy`. `Gate.open` no longer takes the lock; the create-once file decides.
- A tool could change its result between the check and the record. The gate now records a copy.
- Two mistakes were in the test harness, not in the gate. No expected decision was changed.

## Open for the owner

1. **Review.** The one allowed Codex run ended with exit 1 and no text. The provider's filter reported "possible cybersecurity risk" for an ordinary review request. The account is also at 100% of its weekly limit, so another run may use paid credits. It was not reworded, repeated or sent to another reviewer. Nobody has reviewed this code, plan r6 or spec r6.
2. **Size.** Spec section 10 says: above 650 product lines, stop and move `reconcile` and `recover` to their own phase. It does not say how lines are counted. `gate.py` has 841 lines in all, 640 without comments, docstrings and blank lines. By the first count the limit is passed. The two methods are 30 lines, and without `recover` a crash ends a session for good. Recommended: keep one file and amend the limit. Until the owner answers, nothing is added to the module.

## Differences from the spec

- Too many starting facts refuse `Gate.open` (`max_facts`) instead of making each call `undecided`. The facts never change in a session, so the answer would be the same every time.
- `Decision` also has `cause` and `detail`, which name the checker's own refusal, as the scenario `precondition_facts_not_covered` needs.
- The default limits are guesses. T10 measures them in 1b.

## Component decisions

`changed` listed name matches for `Gate.open`, `preview`, `dispatch`, `recover`, `finish` and `log`. All rejected: they share common words, not the job. Reused: `infra.artifacts` for canonical JSON, digests and create-once files, and `infra.input_policy` for reading JSON.

## An early look at real reports

In a scratch copy of milestone 21's branch, the gate's reader understood five real state reports: an allowed cancellation, a read, a repeated cancellation (`only_booked` fails), and both after an unsettled write. That copy refuses trace rules ("does not evaluate trace rules yet"), so that half has never met a real report.

Continued in [part 1b status](part-1b-status.md).

## Next step

The owner's answers on review and size. Then repairs. Part 1b starts when milestone 21's evaluator is on this branch. Contract r7 answers both requests: [contract check](contract-check.md).
