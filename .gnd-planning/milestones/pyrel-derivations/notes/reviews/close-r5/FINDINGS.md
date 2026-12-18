# Round five findings

Four complete responses requested revision. GND validated the [report](PANEL-REVIEW.md) and [synthesis](synthesis.json) against [the manifest](run-manifest.json). All 12 concerns had anchored evidence. This establishes citation matches. The checks below distinguish reproduced behavior from open allegations.

**Close pending.** The independent review threshold is satisfied. Required repairs remain. No delegated close ruling, public admission, release or merge follows. The milestone owner retains responsibility for authorizing a repair phase. Keep #443 open.

| Fix | Reviewer | Concern | Class | Evidence and disposition |
|---|---|---|---|---|
| F1 | codex | deadline-qualification | blocking | Open. Snapshot preparation lies outside the shared timer. The large fresh median exceeds five seconds. The local required-success failures preclude general qualification. |
| F1 | qwen | five-second-deadline-vs-large-e2e | hardening | Open with F1. Report the two clocks separately and retain the end-to-end result. |
| F6 | qwen | lint-exit-nonzero-at-close | hardening | Accepted exception only for the recorded parity. Recheck the frozen Ruff baseline after any repair. |
| F2 | qwen | local-timeouts-attribution | hardening | Open. Local failures coexist with a passing beast-3 rerun. A cause has not been established. |
| F4 | qwen | counts-are-structural-estimates | hardening | Open. The structural counts multiply successful batches by constants. They cannot establish actual transfer counts. |
| F1 | gemini | five-second-qualification-and-cold-launch-gap | blocking | Open with F1 and F2. The first comparable batch follows coverage. The first supported coverage sample is a different workload. Measure the comparable batch before coverage. |
| F3 | gemini | grouped-count-distinct-over-and-duplicate-proofs-unverified | blocking | Confirmed evidence gap. The tally control in tests/test_pyrel_derivations.py uses the value as both operand and over key with values 7, 7 and 9. This does not distinguish the required two sample keys from one distinct value and three proofs. All 30 aggregate heads were unsupported at each scale. |
| F5 | gemini | recursive-admission-special-case-and-preflight-mismatch | hardening | Investigate. Check equivalent recursion directions and fresh variable names at both admission and execution. |
| F4 | gemini | uncounted-refused-controller-launches-from-incomplete-supports | hardening | Open with F4. Count actual launches on refused requests too. The exact number of extra subprocesses is unverified. |
| F1 | glm | r3-five-second-budget-scope | hardening | Open with F1. The shared outer timer covers process startup but excludes snapshot preparation. |
| F2 | glm | r3-local-timeout-qualification | hardening | Open with F2. The timeout rule still applies to required successes. No host exemption has been granted. |
| F4 | glm | r3-estimated-counts-memory | completeness | Open with F4. Distinguish observed process peaks from estimated events. |

## Independent checks

The following observations use the exact candidate on which the panel ran. They are diagnostic checks outside the frozen packet.

```text
small 30 aggregate heads, 0 supported {'unsupported-feature'}
first comparable total 3.577549958601594
large 30 aggregate heads, 0 supported {'unsupported-feature'}
first comparable total 7.578660666942596
```

Count q_aggregate_ entries by status under coverage in the two phase 2 ledgers. Read first_comparable_fresh_launch.total_seconds independently from the later fresh medians.
