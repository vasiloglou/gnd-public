# Round five findings

Four complete responses requested revision. GND validated the [report](PANEL-REVIEW.md) and [synthesis](synthesis.json) against [the manifest](run-manifest.json). All 14 concerns had anchored evidence. This establishes citation matches. The checks below distinguish reproduced behavior from open allegations.

**Close pending.** The independent review threshold is satisfied. Required repairs remain. No delegated close ruling, public admission, release or merge follows. The milestone owner retains responsibility for authorizing a repair phase. Keep #443 open.

| Fix | Reviewer | Concern | Class | Evidence and disposition |
|---|---|---|---|---|
| F3 | codex | runtime-identity-at-execution | blocking | Confirmed historical gap. Original ledgers identify the path, without launch-time digests. Keep the supplemental rerun separate. |
| F3 | qwen | executable-identity-not-frozen-at-launch | hardening | Confirmed historical gap with F3. A post-run digest alone cannot establish earlier bytes. |
| F8 | qwen | benchmark-wall-time-vs-reported-medians | hardening | Clarify. The smoke is separate from the two full driver executions. See supplemental measurement evidence. |
| F11 | qwen | lint-exit-nonzero-against-exit-0-criterion | hardening | Accepted exception only for the byte-identical Ruff baseline under the recorded intake. |
| F9 | qwen | phase-1-evidence-drift-not-reclosed | completeness | Open. The record audit lists changed paths. Map each one explicitly to rerun coverage before closing. |
| F1 | gemini | work-bound-unsound-and-overrefusing | blocking | Reproduced at the private Plan boundary. Two 500-group aggregate clauses with swapped count positions followed by a Cartesian join returned a total bound of 3,000 for 500,000 possible join pairs. Test the full public path separately. |
| F2 | gemini | worker-supervision-cleanup-and-deadline-split | blocking | Confirmed design gap. prepare_bundle creates its own temporary directory and the adapter starts a four-second inner budget. The outer process supervisor terminates the direct worker. Parent ownership and descendant cleanup under a hang remain unproven. No live leak is claimed. |
| F4 | gemini | projection-constraint-stripping-and-guard-overrefusal | hardening | Investigate. Test the treatment of constraints within and across the selected closure. |
| F5 | gemini | projection-example-fitted-membership-branch | hardening | Investigate. Vary the clause edits and snapshot identity while keeping the input legal. |
| F7 | gemini | benchmark-parent-only-memory-and-process-count | hardening | Confirmed measurement limitation. The driver reports a constant process count and samples only parent high-water memory. |
| F6 | gemini | missing-bridge-signed-endpoints-and-multipath-count-evidence | hardening | Open. Demonstrate bridge-specific numeric boundaries and the two-sample three-proof case through both interfaces. |
| F3 | glm | runtime-identity-retrospective | hardening | Confirmed historical gap with F3. Retain separate identities for historical and supplemental evidence. |
| F10 | glm | measurement-predates-final-test-bytes | hardening | Clarify. The alias-free fixture postdates the original ledgers. The measurement driver does not import it. The repaired test was rerun independently. |
| F7 | glm | c2-metric-recording-missing | completeness | Open with F7. Capture per-case startup and process metrics in the measurement driver. |

## Independent checks

The following observations use the exact candidate on which the panel ran. They are diagnostic checks outside the frozen packet.

```text
private plan arithmetic 3000 predicted total vs 500000 Cartesian pairs
```

The synthetic _work_bound probe uses groups 2 through 501, one contribution per group and count columns in opposite positions. The union has 1,000 distinct rows. Pairing those with a separate 500-row input yields 500,000 pairs. This probes private arithmetic, independently of public eligibility.

The [supplemental runs](runtime-check.md) reproduce both partitions with runtime identity checks at launch and completion. They address F3 for the fresh runs only. The historical gap and the independent F1 and F2 blockers remain.
