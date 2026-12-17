# Phase 4 independent review

The first attempt produced no terminal verdict. The owner authorized one fresh GLM-5.4 review via Z.AI over the identical diff. It approved the repair by inspection. Only the second review counts for this phase. Neither attempt counts toward the close panel.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Reuse of a process group identifier after the leader is reaped | no | hardening | deferred | — | The reviewer predicted a narrow race without a reproducer. The unrelated child and surviving-descendant tests passed. The process maintainer should revisit identity reuse before broadening group supervision. |
| 2 | No group disappearance check before directory cleanup | yes | hardening | deferred | — | The parent sends SIGKILL and joins the direct child without polling the whole group. Neither surviving descendants nor directory conflicts were observed in the controlled runs. Revisit concurrent descendant file activity before expanding the supervision guarantee. |
| 3 | No transcript for the ten early exits in verification.json | yes | completeness | deferred | — | The supervisor reran the ten trials. The output below provides direct evidence. Attach logs to future measurement records before review. |
| 4 | The large negation input was a separate probe | yes | completeness | deferred | — | The verification record has the input size and result. The committed tests cover equality and overflow. The supervisor ran the full-size control below. Consider a separate large native fixture if the contract changes. |
| 5 | Version grammar | yes | completeness | rejected | — | The shared matcher on beast-3 accepted 2.5 with trailing space or a leading tab and rejected 2.50, lowercase version and a build suffix. The reviewer found no example-specific rule. |

## Phase 3 corrections

The phase 3 ledger describes earlier bytes. Findings 1 and 2 were repaired at 021163c3df34064e1154a94daad7d8f96ca4e8b1. The phase 4 review covers the new worker cleanup, shared version matcher and tests. The old rejection of a response arriving before a deadline without time to validate it still stands.

## Follow-up controls on beast-3

The supervisor ran the early-exit adapter ten times on Darwin. The adapter called os._exit(7) during configure_worker before sending a frame. The last two version lines compare the driver and the bridge on a synthetic version string with trailing whitespace. These probes apply to the reviewed implementation only.

    darwin Counter({'execution-failure': 10})
    driver 2.5
    bridge 2.5
    unreaped direct children after probe 0

The full-size projection controls used a single 400-row atom with long strings, a negation over 100,001 blocked identifiers, and 80,001 rows of five one-digit fields respectively. Columns below give population bytes, rows, encoded cells, refusal and renderer calls.

    bytes 12024141 400 800 resource-limit 0
    rows 3989858 100017 100017 resource-limit 0
    cells 8480357 80001 400005 resource-limit 0
