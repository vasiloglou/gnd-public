All 14 SHA-256 checks match the brief. The diff from `8086eb1d` to `5df60b7f480f` also matches the supplied patch exactly.

I found six actionable defects. Their consequences below are established by source inspection. Runtime verification was blocked.

## 1. Findings

### F1 — High — Valid accepted sessions are refused

[incomplete_attempt.py:74](src/gnd/exp/incomplete_attempt.py#L74)

`describe_run` calculates acceptance from the highest-ranked attempt. The session controller determines acceptance from the current attempt. Custom ranking can legitimately select an earlier, rejected attempt.

**Reproduction:** Use the version-7 dispatch fixture with `ranking=[{"metric":"alethic_failures","direction":"min"}]`.

- Attempt 1 contains one valid dispatch fact and fails the three-fact coverage requirement.
- Attempt 2 contains three valid facts and meets the contract.
- Both attempts have zero alethic failures. The existing `best_key` selects attempt 1 on the tie.

The controller records an accepted session. `describe_run` raises `RunRefused` because the best attempt fails its contract.

The existing acceptance and ranking decisions are owned by `contract_accepts` and `best_key`. The new reader conflates them.

### F2 — High — Contradictory terminal dispositions are accepted

[incomplete_attempt.py:85](src/gnd/exp/incomplete_attempt.py#L85)

The new result checks distinguish accepted from rejected dispositions. Existing reconstruction makes the same distinction at [session_replay.py:493](src/gnd/exp/session_replay.py#L493).

**Reproduction:** Generate the `same-candidate` session from `tests/test_incomplete_attempt.py`, whose disposition is `stagnation`. Change only the terminal result's disposition to `budget-exhausted`.

Both acceptance comparisons remain false, so the reader returns the edited disposition. It should refuse the contradiction with the retained attempt feedback.

Editing `terminal_reason` independently also succeeds.

### F3 — High — An unvalidated reason reaches candidate output

[repair_hints.py:208](src/gnd/exp/repair_hints.py#L208)

`_reason` checks character syntax and then copies the supplied string into the hint and rendered prompt. It does not establish that the reason is a registered checker reason.

**Reproduction:** Take the report for `answer_unknown.pop.yaml` and substitute a synthetic population identifier such as `reservation-314159` into an unchecked finding's `reason_code`. This remains a string permitted by the report schema and passes `_reason`.

The identifier appears in `where.reason` and the rendered missing-evidence message. The phase's arbitrary-JSON boundary should refuse the unrecognized reason.

This contradicts C1 and the documentation's value-free guarantee.

### F4 — High — Malformed reports can render as passed checks

[repair_hints.py:131](src/gnd/exp/repair_hints.py#L131), [repair_hints.py:216](src/gnd/exp/repair_hints.py#L216)

The report shape check accepts a null `verdicts` member. `_rows` subsequently converts it to an empty list, although the report schema requires an array.

**Reproduction:** Take a successful snapshot report with a valid model digest and replace `verdicts` with `null`.

`build_hints` returns an empty hint document with exit code 0. `render_hints` says the check found nothing to repair. The phase's totality requirement calls for `HintError`.

The established report schema and verifier readers already provide shape-validation evidence.

### F5 — Medium — Evaluated plans with an unloadable final state cannot be described

[repair_hints.py:143](src/gnd/exp/repair_hints.py#L143), [repair_hints.py:164](src/gnd/exp/repair_hints.py#L164)

A computed transition can legally have `evaluated: true` and `post_snapshot: null` when its final population cannot be loaded. The existing producer explicitly emits this shape at [payloads.py:688](src/gnd/payloads.py#L688), and the session verifier accepts it.

**Reproduction:** Adapt `test_an_unloadable_intermediate_is_band_4_and_the_walk_continues` in `tests/test_public_transition_contract.py` to the computed-post API.

The hints reader encounters the null post snapshot and raises `HintError`, discarding the available `intermediate-unloadable` feedback. A retained session containing this report also becomes unreadable through `describe_run`.

### F6 — Medium — A rejected version-8 judgment case is described as accepted

[incomplete_attempt.py:120](src/gnd/exp/incomplete_attempt.py#L120)

The per-case description uses `case_decision`, which evaluates mechanical acceptance. The contract additionally requires judgment admission at [session_eval.py:2046](src/gnd/exp/session_eval.py#L2046).

**Reproduction:** Use the existing `dispatch-J19-policy-negative` fixture from the version-8 judgment corpus. Its two facts satisfy the mechanical constraint and coverage floor, but its saved judgments reject admission.

The description reports the overall session as rejected while reporting its required case as accepted, with empty hints and no explanation of the unmet judgment gate.

## 2. Checked and found true by inspection

| Claim | Review result |
|---|---|
| C1 | Genuine snapshot findings use model-owned quotes and remedies. Foreign-owned constraints are filtered, and candidate transition reports are refused. F3 breaks the arbitrary-JSON guarantee. |
| C2 | `unchecked` maps to `undecided`. A missing terminal result produces `accepted: false`. F1 and F6 expose session acceptance inconsistencies. |
| C3 | All eight declared transition finding kinds have dispatch paths. Precondition and dynamic rule lookup uses operation and obligation identity. F5 exposes an unsupported legal report shape. |
| C4 | Ordinary reconstruction reuses bounded evidence readers and checks retained digests, ranking, launch records and feedback. F2 breaks terminal-result correlation. |
| C5 | The reference documentation generally describes the new interfaces accurately. Its guarantees about values, accepted sessions and changed evidence are contradicted by the findings above. |

The implementation reuses `ModelIndex`, the declared-address helpers, `compiled_entries`, model identity matching and session reconstruction. The diff contains no changes to the existing report or session-feedback producers.

For the first public use case, I traced `later_no.pop.yaml` through the snapshot report to `never_cancel_after_no`, including its declared quote and remedy. I also inspected the owner-filtering, prerequisite ordering and recurrence controls.

**Standing matcher review**

- `_reason`: inspected the registered `transition:intermediate-state-unloadable` token and the synthetic identifier from F3.
- Compiled locator lookup: inspected exact declared locators and a changed locator, with no parsing of rendered diagnostic text.
- Address prefix removal: inspected `constraint:a09` and `derivation:ready` against the model identifier grammar.
- Run-directory validation: inspected `../runs/run-0001`, `a/b` and an embedded NUL.
- `_walk_findings`: inspected the legal null post-snapshot variant in F5.

## 3. Verification limitations

SSH to beast-3 failed because its hostname could not be resolved. The escalation request also failed. In accordance with the owner's compute instructions, I kept runtime tests off this Mac.

The counterexamples are source-traced and remain to be executed. I could not independently verify timing, report-byte equivalence, feedback-byte equivalence or filesystem immutability under execution.

No repository files were changed.

VERDICT: CHANGES_REQUESTED