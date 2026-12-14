# Close review for issue 430

The approved [plan](review-panel-npm-build-identity-plan.md) and [phase record](../002-phase-1.md) cover one phase. The owner delegated approval of the reviewed plan, spec, and close within milestone 18. The earlier draft labels describe the original submissions. Gate 001 and the phase ruling apply to the exact plan and spec digests. Approval covers neither merging the pull request nor publishing a release.

## Changes and evidence

The inventory, original banner and registry version remain visible. Confirmation requires an exact token match. When inventory and banner agree on a build and the registry omits only its build suffix, apply skips that package. It still leaves the result unresolved until reinspection confirms the build. A missing local confirmation remains repairable. The updater selects Qwen independently, verifies native installer bytes before changing anything and distinguishes a complete noncurrent result from a failed update.

The five proposed #431 scenarios were subsumed by the 17 two-mode cases and additional regressions. The extra cases include a route change between reads, malformed inventory, loss of executable ownership, sentence punctuation and malformed continuations. The larger-than-estimated test diff reflects these controls. The phase result includes the correction to version token boundaries. The product files are identical to the tested implementation commit.

## Review coverage and repair

All six measured implementation turns passed their entry and completion checks. Claude Code approved the third phase diff at `bd38793b`. Two RF6 tests then rejected the computed slices in the banner reader. In `bac7493b` the sole source edit replaced `prefix, suffix = token[:match.start()], token[match.end():]` with `prefix, _, suffix = token.partition(match.group())`. The accepted prefixes and suffixes are unchanged. A component reread note was added. No inventory exception was taken. The two readers returned identical results on 15,288 generated banners. All 1,728 combinations of observed versions retained their expected classification.

The phase review status exited 0 before that refactor and 1 afterward. It marks the final updater and catalog unreviewed. The three phase reviews exhaust the owner grant. Assess the evidence and its limits for milestone close. This panel is separate from the phase diff review. No independent opinion on the full final diff is claimed.

Forced terminal colors may hide a version and lead to a redundant install. Avoid forcing colors. A keyboard interrupt can propagate without JSON. The updater maintainer owns these two follow-ups. A reason for a missing build in the banner may also leave a difference in the release number for the operator to see in the raw fields.

## Close checks

The seven required checks ran again at `4bfd7c0462df0e77bf7d50790a6b51a15e70439c`. The [verification file](../evidence/close/verification.json) binds the plan, individual results and question sweep. Each relative output filename in that file is under `evidence/close/`.

- [DIRECT](../evidence/close/direct.txt) exited 0. 106 passed in 0.95s
- [COMPAT](../evidence/close/compat.txt) exited 0. 1 passed in 0.21s
- [AFFECTED](../evidence/close/affected.txt) exited 0. 259 passed in 2.40s
- [GUARDS](../evidence/close/guards.txt) exited 0. 937 passed, 2 deselected in 319.18s (0:05:19)
- [INDEX](../evidence/close/index.txt) exited 0. changed against origin/main (c8223fc): 52 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
- [LINT](../evidence/close/lint.txt) exited 0. Repository Ruff exit 1
- [ruff-concise](../evidence/close/ruff-concise.txt) exited 1. [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
- [TOUCHED](../evidence/close/touched.txt) exited 0. All checks passed!

## Offline observations

The separate [CLI replay](../evidence/close/observations.json) at the recorded revision ran both modes on temporary stubs. Every check exited 0, returned the inventory, banner and registry observations and made no installation. Apply results below name npm arguments after `install -g`. Each nonempty batch was a single call. Reads count apply inventory snapshots. The final status refers to the target version. A command error returns only the error envelope without a final snapshot.

| Case | Target | Check status | npm arguments | Final status | Apply exit | Reads |
|---|---|---|---|---|---|---|
| N01 | kimi | build-unverified | none | build-unverified | 1 | 2 |
| N02 | kimi | current | none | current | 0 | 2 |
| N03 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N04 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N05 | gemini | build-unverified | @openai/codex@latest | build-unverified | 1 | 2 |
| N06 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N07 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N08 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N09 | kimi | mismatch | @openai/codex@latest, @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N10 | qwen | current | none | current | 0 | 2 |
| N11 | kimi | build-unverified | none | current | 0 | 2 |
| N12 | kimi | mismatch | @moonshot-ai/kimi-code@latest | mismatch | 1 | 2 |
| N13 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N14 | kimi | mismatch | @moonshot-ai/kimi-code@latest | current | 0 | 2 |
| N15 | kimi | mismatch | @moonshot-ai/kimi-code@latest | mismatch | 1 | 2 |
| N16 | kimi | mismatch | @openai/codex@latest, @moonshot-ai/kimi-code@latest | command error | 1 | 1 |
| N17 | codex | mismatch | @openai/codex@latest | command error | 1 | 1 |

For N01 the local inventory and normalized banner both supplied `1.2.3-rc.1+build.5`. The registry supplied `1.2.3-rc.1`. N02 returned the exact build, N03 advertised `+build.6` and N04 advertised `1.2.4`. The N05 unresolved result is for Gemini after a Codex update. N10 required route repair only. In N11 the advertised build became available on the second read. N15 continued to lack executable confirmation after a repair. N16 simulates npm failure after the first change. N17 fails the native step after npm succeeded. Both failures preserved the error and warned to run `--check`.

## Lint comparison

Repository Ruff itself exited 1 with 116 existing diagnostics. The concise file exactly matched the archived output and a clean export of the phase base, SHA-256 `9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987`. The separate comparison exited 0. The touched Python files lint cleanly. The owner allowed manual staged checks and these exact lint diagnostics. Neither changes the phase criteria.

## Question sweep

### How does inspection identify an unverified npm build?

N01 and N05 keep all three original observations. An omitted advertised build qualifies only when both local sources agree, leaving current false. The inventory-only N15 stays a mismatch. See phase record 002, C1 and C3, and the direct CLI regressions.

### Which packages are installed and how does verification determine the exit?

The N05 mixed run updates only Codex. N09 batches both mismatches, N10 repairs only routing, N11 and N12 test fresh observations. Final unresolved verification exits 1 with both snapshots. N16 and N17 exercise early failures. See 002 C2 and the retained direct test summary.

### What evidence covers the behavior proposed in PR #431?

The compatible work from b5d35ff5 was adapted in 3faf1f89 after the red commit 1f6545ec. The expanded tests in 85f9ab53, punctuation repair in 8084ced6, boundary fix in bd38793b and single-line refactor in bac7493b supersede the earlier candidate. Both CLI modes passed for all 17 cases on the final updater. See 002 regression evidence, independent reviews and the retained check outputs.

### Should a keyboard interrupt during installation emit JSON as well as signal cancellation? The updater maintainer owns this separate CLI decision.

User cancellation keeps the existing KeyboardInterrupt behavior. A signal during installation can leave changes without a JSON warning. Check the installation again after cancellation. Responsibility rests with the review-panel updater maintainer at the next CLI signal-handling review.

## Limits

The supported CLI reports observed version identity. A registry string alone cannot prove that installed bytes equal a tarball. A successful inventory read does not guarantee that any later command will succeed. No live package, installer, release, certification, broad historical lane or merge was part of verification.

The close review is limited to two full rounds, 600 seconds per reviewer and 900 seconds overall per round. Stop if more than half of new findings target a repair, or if same-seat counts stay flat or rise across two consecutive rounds while severity falls. Require four valid responses.
