# Results offered for close

All gates ran on revision `2dec064e`. Full output is in `evidence/phase-1/`, and the [phase record](../002-phase-1.md) binds it by digest.

| Requirement | Observed |
|---|---|
| C1, proof | `prove` exits 0. `∀ p : Population, wellTyped p = true → candidate p = holds (policy p)`. Axioms `propext`, `Classical.choice`, `Quot.sound` |
| C1, control and replay | `refute` exits 1. Lean and `gnd check` both reject `approved_requested` on the population without the REL-103 request. `reviewed_requested` also fails |
| C1, stale evidence | Exit 3 for the reversed rule, whose symbol stays `c2`, and for renamed releases |
| C1, tests | 39 offline and 17 native cases pass, including 13 planted faults |
| C2, tutorial | 22 blocks run as written in the Lean lane |
| Consumers and guards | 138 consumer, 940 guard and 360 affected tests pass. The component check exits 0 |
| Ruff | Exits 1 with 116 findings, byte-identical to the untouched base |
| Site build and link check | Exit 1 at this revision and at the base, on the same two links in pages this work did not change. No output was retained for this packet; it is kept with the close evidence |

These are the results offered to the close panel. The close record has the final revision.

Codex reviewed the diff twice. It returned nine findings: eight in round 1, seven of which were ways to get a wrong success and one a broken pinned file, and one in round 3. All were reproduced and repaired. It did not see the last repair, `faef6c7d`: `read_sources` in `check_decision.py` now refuses a run when the command file differs from the digest taken at load.
