# Findings ledger: phase-2-r1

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

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Inline lowercase SHA-256 digest matcher duplicates existing helper. | yes | hardening | deferred | — | Same grammar; use `gnd.artifacts.is_sha256_hex` in C3 when sharing native result validation. No semantic difference. |
| 2 | Runtime availability or process helper could raise. | no | hardening | deferred | — | Actual `_run_worker` handles expected OSError spawn, timeout and cleanup status; actual version/missing runtime and worker failure tests pass. Add expected exception normalization to shared C3 native process boundary as warranted. No wrong legal-input result reproduced. |
| 3 | Hypothetical semiderived admission could mislabel refusal. | no | hardening | rejected | — | Existing `_profile_admit` explicitly rejects derivation kinds outside None/asserted/derived before worker. |
| 4 | Mutating instance roster during a request. | no | hardening | rejected | — | Prepared population is owned privately, loaded from bytes, and existing snapshot lock serializes calls. No legal caller mutation route demonstrated. |
| 5 | Optional null might cause selection mismatch. | no | hardening | rejected | — | No legal counterexample. Stable positional selection compares exact validated rule; if equivalence cannot be established, explicit refusal is the contract. |

Reviewer approved the actual candidate (glm-5.4), with no blocking findings. Reviewer could statically inspect the supplied packet, not execute it. Parent separately ran the selected native group (15 passed) on actual 2.5.0/1.5.6/0.19.1, the legacy isolated guard test, 328 affected tests and 971 structural guards including the exact inventory successors. C1 documentation carryovers fixed and reviewed in C2.
