## Findings

**F1 — High · Confirmation can accept evidence after the command source changes.**

`src/gnd/examples/release_governance/check_decision.py:25,320,394–401`

The repair caches `COMMAND_SHA256` at module import. Subsequent confirmations use that cached digest without checking the current command file. The new source recheck at lines 364–365 covers the Lean files only.

Reproduce by loading the command, generating valid agreement evidence, appending a comment to `check_decision.py`, and calling `main(["confirm", bundle, evidence])` in the same Python process.

I reproduced this in memory with native execution substituted, preserving the actual binding and confirmation logic.

| Implementation | Observed result |
|---|---|
| `58e694e1` | Exit 3, `evidence-stale` |
| Reviewed revision | Exit 0, `proved` |

The confirmed document's command digest differs from the current file. This affects evidence currency in an already-running process. The running proof implementation remains the previously loaded version.

Recheck the command digest alongside the Lean source snapshots before confirming success.

## What I checked and found true

All 23 supplied SHA-256 identities match. The reconstructed diff and approved baseline plan and spec also match their recorded digests.

| Round 1 | Result |
|---|---|
| F1 | Reviewer-owned statement and audit are independent of `--proofs`. Lean rejected the weakened theorem. |
| F2 | Additional `Helper.olean`, Unicode-named and case-varied files triggered `modules-changed`. |
| F3 | Lean reproduced the compiler replacement. The revised audit rejected its recorded entry. |
| F4 | A raw projection inside an additional helper was detected and rejected. |
| F5 | Only `violated` paired with `fail` passed. GND independently reproduced the original and reversed-rule outcomes. |
| F6 | Editing the candidate during execution triggered `sources-changed`. The command-source regression remains. |
| F7 | Boolean, floating-point, string, null and unsupported versions were refused. |
| F8 | The restored README matches its checkpoint digest. |

Lean 4.34.0 accepted the committed proof and refutation through standard input. The reported axioms matched expectations.

I also checked version-prefix matching with `4.34.10` and `4.34.0-rc2`, constraint-prefix removal with Unicode and repeated prefixes, witness decoding with 100 releases, reordered JSON evidence, renamed releases and reversed constraints. These behaved correctly.

The model owns the subset policy, GND owns replay verdicts, Lean checks the theorems, and the example command owns audit acceptance and evidence currency.

## What I could not check

The read-only restriction prevented a complete native CLI run involving temporary compiled modules and `leanchecker`. I used individual Lean standard-input evaluations, in-memory GND checks and isolated Python probes instead. I ran no suites, used no SSH and changed no files.

VERDICT: CHANGES_REQUESTED