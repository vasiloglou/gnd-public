# Assurance performance milestone decisions

## 2026-12-13 · Resume of issue #424

The owner invoked `@dvtm:process-milestone assurance-check-performance auto=true`
in the #424 conversation. This delegates plan, spec, amendment and close
rulings within this milestone. The [plan and AP0 ruling](../001-plan-gate.md)
matches the current plan and AP0 spec. The earlier light panel read the
prior draft. Section 11 of the [plan](assurance-check-performance-plan.md)
governs the measurements. No earlier external authorization is assumed.

The owner chose the following actions in the same conversation.

- Apply the advisory policy from `fd1981fd`. Commit `56aea0f4` supplies it.
  AP0 admission request `85522ca9ab4693457dba9a1d6d8e680a3bebf53b3fb750f7e466d11c8052e96a`
  initially exited 3. Resuming the same request exited 0. Ownership is
  unverified because source scope and exclusions are missing. Use ordinary
  component lookup and checks.
- Allow the missing commit hook for AP0, AP1 and AP2 only. Run the checks
  manually and keep each inspection result. The [AP0 inspection](../evidence/AP0/readiness.json)
  exited 1. No clone-wide hook was installed.
- Send each phase spec and diff to Claude Code and close evidence to the
  full maintained GND panel using configured accounts. One round per gate.
  Only a blocking fix permits a second round. Apply the DVT review convergence
  rule before spending that round. No other provider work is selected.

Keep commits local. Push, PR edits, merge, publication, certification, broad
historical tests, coder updates and a stream controller remain outside this grant.

## Readiness on resumption

| Phase | Depends on | Evidence and next step |
|---|---|---|
| AP0 | Approved plan and [spec](phase-AP0-spec.md) | [Baseline](AP0-baseline.md) and 22 isolated rows committed. Finish the independent review, measured re-verification, component inventory and refactoring review before the record. |
| AP1 | AP0 record | Prepare a spec for removing producer scans from report-only calls with absent evidence. Preserve fresh binding on execution paths. |
| AP2 | AP1 record | Compare both APIs and evidence states on paired runtimes. Verify public parity and docs before the separate close review. |

## Entry and evidence gaps

The original AP0 work predates this capture run. Record the gap and verify
the affected work again in a measured turn. DVT 0.2.14 accepts numeric
capture labels only. Use `phase-0`, `phase-1` and `phase-2` in the private
journal for AP0, AP1 and AP2 respectively. Keep canonical phase IDs in the
plan, review, admission and records. The initial arm with `phase-AP0`
exited 1, and arming `phase-0` on this linked checkout exited 0. The check
in the arming turn exited 1 with no matching submission. Require a fresh
Codex prompt here, an entry check at exit 0 and a matching completed check
at exit 0 with observed implementation usage before closing AP0.

The manual component check against `e41250cf` exited 1 on the generated
tools inventory. Regenerate it with the benchmark changes and recheck.
The affected selection with the benchmark and cache tests exited 0
(`205 passed in 56.15s`). This preparatory check excludes the separate
structure guard selection.

Ruff 0.16.2 on the isolated pre-implementation worktree at `e41250cf` and
the resumed branch at `56aea0f4` returned exit 1 with identical standard
output from `uv run ruff check` (116 diagnostics, SHA-256
`a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`).
The benchmark, its test and the replay script passed the focused lint check.
Keep the full nonzero result visible in the record.

On 2026-12-13 the owner accepted only these 116 inherited diagnostics for
this milestone. Rerun the full gate and compare the diagnostics in each
phase. Any new diagnostic blocks completion, even if the total stays the same.

## AP0 review status · 2026-12-13

The authorized [first independent review](reviews/phase-AP0-r1/review.md)
returned CHANGES_REQUESTED. The [findings ledger](reviews/phase-AP0-r1/FINDINGS.md)
records the reproductions. The review helper's status exited 1 with F1,
F2, F4 and F5 open. Reproduce them as failing tests in a measured turn,
repair the harness and controls, repeat affected checks, update the ledger
and use the reserved second round on the repaired diff. Keep the old raw
rows as historical observations. No new speedup or phase completion is claimed.

The 16 structure and inventory guard modules in the project rules ran
under the default filter before repairs and exited 0 with
`937 passed, 2 deselected in 442.62s (0:07:22)`. Run them again on the
measured changes. The two deselections supply no acceptance evidence.

## 2026-12-13 · Local controller authorization

The next owner prompt arrived in the original checkout and had no matching
run in this linked checkout. The entry check exited 1 and no implementation
ran there. In the #424 conversation the owner then explicitly authorized
one local Codex App Server controller and driver in the issue-424 worktree
for AP0 through AP2. This supersedes the earlier exclusion of that controller.
The sole event producer for that driver sends real turn boundaries to DVT
0.2.14. The private journal and driver transcripts stay outside Git.
The read-only probe on CLI 0.177.4 passed entry and completed checks with
two observations and no trace issues. A probe does not establish phase work.

## AP0 repair scope · delegated approval (auto=true), 2026-12-13

Under the owner's named delegation, retain the approved AP0 spec
`c5b6901d066338a2bee220844b41e1ab7a0a0caaa99665905373502856005051`
and plan `65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e`.
Use the original prose and discriminating regression tests for F1, F2, F4
and F5. No change to the quantities, predicates or timing budget in §11.
The pre-fix probes in the ledger establish feasibility. Exercise failures
first, including an evidence-only mutation and a profile with a missing
counter. Preserve the previous raw data, require all samples and distinguish
the selected baseline and candidate modes. Use the existing measurement
tool and its tests, the AP0 replay and associated evidence, and the generated
tools inventory. No runtime edits. The remaining authorized Claude round
reviews the repaired AP0 diff. The project guards, affected tests, strict
index check and the full lint comparison remain required.
