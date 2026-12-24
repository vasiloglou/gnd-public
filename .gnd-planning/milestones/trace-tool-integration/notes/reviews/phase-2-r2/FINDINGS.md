# Findings ledger: phase-2-r2

One reviewer, Codex, fresh session. No further phase review is authorized. The close panel is the next independent reader of these repairs.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Pending refusals omit `evolve`, `exp run` and other in-process consumers | yes | blocking | fixed | d855d973 | |
| F2 | The upgrade gate accepts an unrelated refusal | yes | blocking | fixed | d855d973 | conformance answers any changed model with exit 13 |
| F3 | Unattended models also get the full check in `export pyrel` | yes | hardening | fixed | d855d973 | |
| F4 | Step numbers and the final state are not checked | yes | hardening | fixed | d855d973 | |
| F5 | Verbalization test ignores dynamic rules, frames and visible parameters | yes | hardening | fixed | d855d973 | |
| F6 | Normalizer keeps a collision value and hides fact type names | yes | hardening | fixed | d855d973 | Neither occurs in the samples |
| F7 | A crash in the exported program passes | yes | hardening | fixed | d855d973 | |

| Round | Findings | Blocking | Caused by the previous repair |
|---|---|---|---|
| 1 | 12 | 4 | 5 |
| 2 | 7 | 2 | 6 (all but F3) |
