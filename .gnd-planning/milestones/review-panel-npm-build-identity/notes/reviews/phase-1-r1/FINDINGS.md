# Findings ledger for phase 1, round 1

The author reproduced all three observations on `85f9ab53`. The original
review is retained in [review.md](review.md). Claude Code approved the
reviewed bytes. The delegate treats F1 as blocking because it demonstrates
a needless reinstall following an ordinary punctuation mark.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | The banner reader includes a sentence period in a build token. | yes | blocking | fixed | 8084ced6 | With inventory `2.1.0+abc.1`, banner `Claude Code version 2.1.0+abc.1.` and advertised `2.1.0`, the original diff installed Claude and exited 1 with a mismatch. The new regression requires the unverified status and zero installs. |
| F2 | A simulated keyboard interrupt during npm escapes the JSON handler. | yes | hardening | deferred | n/a | The stub raised KeyboardInterrupt with no JSON. A signal-handling decision belongs to the updater maintainer's next CLI interruption review. This phase preserves cancellation semantics. The command failure, timeout and read error paths have a separate contract. |
| F3 | Missing local build evidence can coincide with a different advertised release. | yes | completeness | rejected | n/a | For inventory `1.2.3+b5`, banner `kimi 1.2.3` and registry `1.2.4`, a simulated ineffective install retained all three strings and explained the executable discrepancy. This satisfies D1. The updater makes no claim about version ordering. |

## Convergence decision before round 2

The agreed maximum is two rounds. Stop if more than half of the findings
come from the prior repair, or same-seat counts stay flat or increase for
two consecutive rounds while severity falls. Round 1 has no prior repair.
The F1 change affects the comparison on legal banner text and warrants
one fresh independent review of the complete phase diff.

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| 1 | Claude Code | 3 | 0/3 | 1/3 | low | APPROVE |
