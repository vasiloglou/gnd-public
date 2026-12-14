# PR 434 · Phase 1 banner hardening

## Owner direction on 2026-12-14

The owner asked to repair the three open hardening findings from the
[second PR review](https://github.com/vasiloglou/gnd-public/pull/434#issuecomment-7688419911)
using DVTM and leave the PR unmerged. Under the existing [milestone 18
delegation](auto-intake.md), the following cases extend the
[original spec](phase-1-spec.md) and [first repair](pr-434-repair.md)
at `eb4af323dd0444d514f7f69de709895323037f3f`. The 17 original cases
and existing malformed-token checks remain binding. F2 and F3 were
rejected as change requests. The original review and ledger digests are
`0f6ca38c1ea21ba8501762fdeb558fdda063b8065dbf39e083e815709b683856` and
`049305dfe164b35a4a6c5be16496480ba33eff06e31931f51cce8d18e6326c5c`.

## Additional offline acceptance cases

- **F1.** With a banner such as `Node v20.1.0 kimi 1.2.3` or
  `Built 2024.01.02 kimi 1.2.3`, compare the tool's `1.2.3`.
  When both npm sources say `1.2.3`, apply skips npm and exits 0.
  When both say `20.1.0`, the first banner is a mismatch. Apply
  attempts a repair and exits 1 if the mismatch persists. The label
  must identify the target independently of the inventory, runtime name
  or candidate order. Reject conflicting target versions and malformed
  target evidence. Check other harnesses and native Kimi too.
- **C-A.** An invisible format control such as a Unicode word joiner
  before `+linux.5` or within a build cannot confirm a shorter prefix.
  Treat ambiguous formatting as unreadable. Do not skip a mismatch as
  `current` or `build-unverified`. Preserve ordinary SGR styles.
- **C-B.** A dotted executable name with a hyphen or underscore separator,
  such as `kimi.exe-1.2.3`, can identify the complete version. Exact
  agreement means no installs on repeated applies. Keep rejecting
  four-part versions and unsupported joins.

In both modes retain the original banner. Check mode never installs.
Demonstrate failing regressions first. Rerun the seven [plan checks](review-panel-npm-build-identity-plan.md#9-verification-and-close)
and the DVTM index against the reviewed revision. Retain the approved
manual staged checks and exact Ruff baseline comparison. Record the
changed bytes separately from the earlier reviews.

For future independent reviews of this work the owner selected Gemini
4 Neon in place of Claude. DVTM 0.2.14 names that model
`gemini-4-neon-high` on its Antigravity CLI route. This preference does
not launch a review or authorize posting.
