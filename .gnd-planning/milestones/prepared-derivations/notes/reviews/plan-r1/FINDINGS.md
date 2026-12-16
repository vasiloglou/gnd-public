# Findings ledger: plan-r1

One row per finding the review returned, under the reviewer's own id. Fill every cell:

- Reproduced: yes or no. A finding is believed only once it is reproduced against the bytes.
- Class: blocking, hardening or completeness, assigned here, not by the reviewer
  (review-convergence.md).
- Disposition: fixed, deferred, rejected or open.
- Repaired at: for a fixed finding, the commit or tag that holds the repaired bytes. Those
  bytes are unreviewed until a later round reads them; `review_tool.py status` says which.
- Notes: the regression test for a fixed finding, the target for a deferred one, the reason
  for a rejected one.

If the review returned no findings, replace the table with the line: No findings.

Keep every Seat and Id. Classify before repair. Use add, simplify, cut, defer or reject.
For add cite an Obligation. Name the Target for defer. Explain Why now for immediate completeness.
Prior repair is none or the previous fixed row, e.g. plan-r1/claude/F1.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes | Seat | Action | Obligation | Target | Why now | Prior repair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| prepared-api-bound-default | None default for max_input_bytes leaves the prepared loader bound ambiguous | yes | hardening | fixed | cb2e7276 | None must retain the population cap. Test explicit and default limits on open. | qwen | add | C2 | — | Addresses the named acceptance test | none |
| c2-post-open-mutation-observation | C2 verification omits the post-open source-file mutation its exit criterion claims | yes | hardening | fixed | cb2e7276 | A lazy file handle can evade call counts. Change both files and count physical reads. | qwen | add | C2 | — | Addresses the named acceptance test | none |
| c4-control-work-equivalence | C4 timing arms do not pin model scope or entry point, so controls can run unequal work | yes | blocking | fixed | cb2e7276 | Two independent heads became two calculations even when selecting one. Freeze the control model and exclude checker work. | kimi | add | C4 | — | Addresses the named acceptance test | none |
| unavailable-reason-oracle | Reason-preservation contract has no defined oracle against full dispatch and existing selection policy | yes | blocking | fixed | cb2e7276 | An unclaimed computed head returned complete despite a derivation-not-covered verdict. Compare availability independently. | kimi | add | C3 | — | Addresses the named acceptance test | none |
| snapshot-object-input-isolation | Snapshot isolation and max_input_bytes scope are unspecified for in-memory Model/Population inputs | yes | hardening | fixed | cb2e7276 | A live population has mutable facts and lacks original byte length. Refuse instances before I/O. | kimi | add | C2 | — | Addresses the named acceptance test | none |
| prepared-base-dispatch-seam | Named dispatch reuse seam rebuilds the typed base and re-walks population content on every request | yes | hardening | fixed | cb2e7276 | Two fresh dispatches caused two base builds. Reuse calculators on private relations. | kimi | add | C2 | — | Addresses the named acceptance test | none |
| c4-large-run-budget-margin | Four-hour C4 budget leaves narrow margin once warm arms and all-200 sweeps are included | yes | hardening | fixed | cb2e7276 | The cold estimate omits other arms. Budget their wall time and bound join fanout. | kimi | add | C4 | — | Addresses the named acceptance test | none |
| pd-plan-default-bound-rejects-flagship-population | Kept 10 MiB default bound rejects the plan's own 35 MB flagship population | yes | hardening | fixed | cb2e7276 | The reported 35 MB exceeds 10485760. Use an explicit allowance in every large arm. | glm | add | C4 | — | Addresses the named acceptance test | none |
| pd-plan-no-truncation-contradicts-borrowed-limit-semantics | 'No truncation' is ambiguous against the output-limit omission semantics the plan borrows | yes | hardening | fixed | cb2e7276 | A two-head one-row budget omits all rows of the second result. Specify that status. | glm | add | C2 | — | Addresses the named acceptance test | none |
| pd-plan-max-input-bytes-scope-across-both-inputs | Scope of max_input_bytes across the two privately loaded inputs is unspecified | yes | hardening | fixed | cb2e7276 | The model parser has its own size guard. Keep it independent. | glm | add | C2 | — | Addresses the named acceptance test | none |

## Reproduction and convergence

At a93ba742 the fixture in tests/test_checked_extensions.py with heads active and eligible and default covers produced two typed base builds for two calls to evaluate_derivations_dispatch. Both claims had reason derivation-not-covered. Selecting active, eligible and missing with max_rows=1 produced complete with id a, output-limit and unavailable respectively. This demonstrates the distinction between claims and availability. The checker invokes its constraint walk after observing extensions. Including that path on only one arm changes the work measured.

The loader rejected the new keyword on all three entry points. With the decoder limit lowered from 557 to 556 bytes on the 557-byte skeleton JSON, the outer message reported an invalid number for a byte cap refusal. The model parser has a separate limit. The plan needs explicit tests for changes to open files, absent byte provenance on live objects and the 35 MB case. The large-run estimate covers 260 cold calls but leaves the other arms unpriced. These are design gaps in the reviewed text.

| Round | Valid seats | Counts | Prior repairs | Blocking | Highest severity | Verdicts |
|---|---|---|---|---|---|---|
| plan-r1 | 4 of 6 | Codex 0, Qwen 2, Kimi 5, GLM 3 | 0/10 | 2/10 | high | approve, revise, revise, revise |

All four responses were complete. Qwen's second concern lacked an automatic quote match. Compare plan §4 C2 with §9 C2 directly. Claude and Gemini returned nonzero and supplied no opinions. The authorized single round is spent. The GND launcher and finalizer both exited 0. The four-reviewer project threshold exceeds the three-reviewer runtime quorum. The manifest and successful responses are retained here. Raw streams remain private, including machine paths. The shared coordinator is unconfigured in this project, which selects the GND instrument in its own project rules. The shared panel-gate refused with exit 2 and provides no evidence for this review.
