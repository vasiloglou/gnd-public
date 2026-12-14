# Plan review round 1 · 2026-12-13

The [request](plan-request-r1.json) bound plan r1 at `6b53afcf`. GND 0.7.2
attempted six reviewers with its Full profile. Five responses met the GND
quorum of three and the repository minimum of four. All five requested
revision. Gemini's invocation exited 1 and contributed no opinion. Only
Claude and Codex request xhigh effort. The runtime checks capabilities
before invocation and rechecks the plan digest after the run. It does not
sandbox the tools. The working tree had no unrelated changes.

All ten concerns were anchored and all five responses complete. See the
[validated synthesis](plan-synthesis-r1.json) and [report](plan-panel-r1.md).
The private run in `evidence/plan-review-r1` is outside version control.
Its canonical SHA-256 is
`6aaf3841b801c5dd41c47039dc576d27e4eb26058382f003eb7f73688f0eb81d`.
Only the local holder can revalidate the raw evidence.

## Decisions for r2

- **Lint** · All five reviewers identified the conflict in §§6 and 9.
  Repository Ruff exited 1 with 116 diagnostics. A comparison of concise
  output against the pinned baseline exited 0, as did targeted lint. R2
  adopts the owner's exact-match exception and retains the underlying exit.
- **Partial install** · Claude and Codex identified an ambiguous boundary.
  With the #431 script at `b5d35ff5`, a temporary stub changed Codex to
  2.0.0 then raised an npm error before updating Kimi. Apply exited 1 after
  one inventory read and one two-package call. It did not select a route.
  Only schema version and error survived. Keep that failure envelope, warn
  about possible partial changes and direct the operator to inspect again.
  A fresh automatic execution of binaries from the failed transaction
  would add risk. Require both snapshots after successful execution.
- **Local evidence** · Claude identified the untested inverse of N08. With
  inventory `1.2.3+build.5`, banner `kimi 1.2.3` and advertisement `1.2.3`,
  the same script tried one Kimi installation. With unchanged observations
  it reported mismatch and exited 1. Keep repair eligibility, explain the
  local discrepancy and add that control. Suppressing repair requires both
  local observations to establish the same version.
- **Authority** · Claude and Qwen identified the old manual default. Apply
  the [explicit delegation and phase exception](auto-intake.md) in §8.
  The two added controls and changed lint selection supersede those parts
  of the draft spec when reconciled at the phase gate.

## Convergence

Use the DVTM review-convergence stop rule and the owner's two-round cap.
R2 is the final authorized plan round. The counts below use the retained
reviewers' classifications. The first round had no preceding repairs.

| Round | Valid seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdicts |
|---|---|---|---|---|---|---|
| 1 | 5 | Claude 4, Codex 2, Qwen 2, Kimi 1, GLM 1 | 0/10 | 0/10 | medium | 5 revise |
