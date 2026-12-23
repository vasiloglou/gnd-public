# Step 5 — Verify

Verify consolidates TDD results and one final full regression run. It requires
`phase_status: implemented`. The supervisor may perform it; a fresh context or
separate reviewer is not required. The validation policy in `../SKILL.md`
supersedes older repeat-run requirements in plans and decisions.

For a declared paid entry point, the transition into Verify reads previously recorded probe evidence for each mode. The launcher checks a matching rehearsal receipt for every paid request. See `references/trials.md`.

1. Check that each approved acceptance outcome has a meaningful test/result.
   Check the original prototype alongside the added outcomes. Keep its
   receipt through gap closure and include any manual acceptance results.
   Reuse results for unchanged tested code. Run only any uncovered required tests
   (including relevant slow tests), rather than rerunning whole phase packages.
2. Run the default full suite **once**, after fixes and focused tests are done.
   Run it with `-rfE` so the log names every failed and errored test even if a
   worker crashes. Keep one log with the command, tested revision/diff, counts
   and failures.
   Golden, architecture and skill tests already covered by that run do not get
   separate duplicate runs.
3. Complete only the remaining static checks in `gates.md`. Reuse valid existing
   results; optional code review is not a blocking gate. Replays may be ordinary
   tests, not a separate validation campaign.
   For a selected structured reader, check the installed
   `phase_tool.py reader-audit --source REL.py --reader NAME --consumer NAME --format json`
   result against the changed file, digest and function names. Retain the
   command and exit with the focused cases. A refusal gives a reason and,
   for a detected call, its line. Take unsupported syntax, indirect calls and
   questions about runtime behavior to the owner.
4. Write `NN-VERIFICATION.md` from `../templates/VERIFICATION.md`: acceptance
   outcomes, commands/results, remaining failures and dispositions. Link the
   focused results and final log; do not create per-round evidence packets or
   independent evidence audits. Keep records sufficient to reproduce a failure.
5. Run the lightweight `evidence-check --phase NN` and `check --ignored` once.
   They check paths/tracking, not test correctness, and do not start a new review.

An advisory check, not a step: `check --scope NN` compares what the phase branch
changed with what the plans declared. It has not yet been run on real projects and
nothing requires it; run it when you write the summaries' Deviations tables, and treat
each line as a place to look.
- A `warning:` names a changed file that is in no task's `files` or `unit_tests` and
  in no row of a summary's Deviations table. If the change belongs to the phase, add
  the row; if it does not, take it out of the branch.
- An issue names a component that is new in the catalog and on no plan's
  `new_component:` line. Confirm it with the user as a deviation.
- Not judged: planning files, this phase's acceptance tests and locked fixtures
  (written before the plans), and the files of the component index.

If final regression fails, reproduce/fix through focused tests and report the
result honestly. Do not automatically start another full run. If code changes
invalidate that run, state the limitation; a second full run requires the user's
instruction. Never label stale full-suite coverage as current.

A gap is only a failing required test, unmet approved exit criterion or actual
blocking check. Everything else is a concise logged finding. A missing fresh
review, replay report or independent audit is not a gap. After gap fixes, run
focused regressions; do not restart verification from PG1 by default.

UAT applies only to genuinely human acceptance criteria. Existing recorded human
decisions remain valid for their unchanged scope. Do not repeat user ceremonies
merely because a report is being finalized.

A missing report row at Close needs a targeted check, not another full test run.

Use `phase_tool.py advance --to verified` only when required results are current
and no unapproved blocker remains. With a failing required test or unmet exit
criterion, use `advance --to gaps_found`. When only a person's decision is
outstanding (a human acceptance criterion, or a failure that cannot be
attributed), leave the status at `implemented`, write `human_needed` and the
open question in `NN-VERIFICATION.md`, and ask the user. A delegated verifier (the `dvtm:phase-verifier` agent) reports the result to the supervisor and
does not change status or fix code.

For an unattended roadmap, the trusted supervisor runs these checks as the installed coders loop’s gates, selected review and refactoring, regression, selected attestation and local close. Return the verified receipt for this full phase identifier. On refusal, reconcile the durable checkpoint before resuming this same phase.

Compare the final changed paths with the owner-approved decisions in Specify.
Verify all six duties with the focused results, including the first action,
reuse evidence, reader audit where selected, and tests of allowed, refused
and bypassed decisions. For each selected modeled repair run the **Selected
repairs** command in `${CLAUDE_PLUGIN_ROOT}/skills/components/references/rules.md`.
Record the exit, rule bindings and observed outcomes beside their independent
expectations. Resolve an uncovered change with the owner. Missing judgments
and reproduced failures hold the affected change.

## Capture at entry and resume

Full status reports `usage.policy`, `DVT_CURRENT_TURN` presence in `binding`,
`verification: unverified` and the next `action`. Git hook readiness is separate.
Offer setup for optional capture. Resolve pending policy before editing.
An external source script using defaults checks the target project's committed
settings. If it has its own settings or the planning directories differ, rerun
with the installed or synced tool from the checkout. A pending result alone
does not imply a missing decision.

A synced script checks its own settings and any project settings in
`.devtools/phase_tool.settings.json`. If the two select different planning
directories, status returns `resolve_policy`. Confirm the intended roadmap
with the owner, align the planning directories through sync and commit the
settings before retrying. Other settings can differ. If the project has
never committed plugin settings, sync alone does not require creating them.

For a governed project, use the installed plugin or set `DVT_GOVERNANCE_RELEASE`
for a synced or source script to the canonical absolute path of the matching
trusted full dev-tools release outside the project. Synced and source status compare the release's
phase tool byte for byte and check the governance reader against the digest
in the running tool. If either differs, policy stays pending. Resync from
the selected release or choose the release that supplied the scripts.
Check for uncommitted
changes to state, roadmap, settings or decisions. Reconcile them with the
owner before retrying.

If a previously committed settings file was removed, restore it and commit
the approved settings. For a custom directory such as `my plans`, preserve
`"planning_dir": "my plans"` and any other approved settings. An empty object
(`{}`) selects `.planning`. Use it only when the owner approved all defaults
and the synced tool also uses `.planning`. Otherwise status stays pending
until the directories agree.

Deleting a selection or governance policy does not revoke it. Restore the
approved input or seek an authorized migration.

### Live checks after passive status

For required or requested measurement, obtain scope and setup consent. Use
the authorized producer and check the current implementation prompt privately
with `usage_capture.py check --milestone roadmap.NN --phase phase-MAJOR --harness HARNESS --session SESSION`.
Keep the full padded NN and its first padded segment MAJOR. Repeat at resume.

| Live evidence | Binding | Verification | Action |
|---|---|---|---|
| Missing or stale turn | missing or mismatch | unverified | arrange_capture |
| Matching fresh entry | bound | pending | implement |
| Matching observed driver stop, checked with `--completed RUN_ID` from entry | bound | verified | report |
| Interrupted or child-only stop | bound | unverified | reverify |

Keep the specific private diagnosis for any other entry failure. Leave verification
unverified and arrange capture. Use a fresh launcher-supplied turn value at each entry. A verified stop
covers that driver turn. Desktop hook delivery and whole-phase totals need
independent evidence.

## Installed selection

An explicit owner decision can require stronger completion evidence.
Commit one selection at the configured planning root before the tested
revision. Use the root Git commit for `project`, the full merge base for
`base`, and the committed context digest. Use canonical phase numbering.

```json
{
  "format":"roadmap-verification/1", "planning_dir":".planning",
  "project":"root commit", "phase":"01", "branch":"phase/01-reader",
  "base_branch":"main", "base":"merge base", "context_sha256":"SHA",
  "dec":"DEC-007", "driver":"codex", "review":true, "capture":false,
  "refactoring":true, "requirements":{"focused":"pytest tests/test_reader.py"},
  "regression":"pytest -rfE"
}
```

In the unique DECISIONS.md row use `verification 01 SHA` as the Decision
with the SHA-256 of the selection, date, reason and `owner approved` in
Approved by. Retain the committed selection. Deleting it blocks completion.
Use the installed process-phase reference `verification-selection.md` for
the verification object. Include the final regression in `gates` and set
`slow` to null. Use null for an unselected refactoring or review round.
A required project panel still applies. For review use the full diff from
`base` and `NN-EVIDENCE/reviews/phase-NN-r1`. For capture use the separate
private binding `--milestone roadmap.NN --phase phase-MAJOR` with the first
padded numeric segment as MAJOR. Retain the full phase in NN, including
insertions. A DEC does not authorize setup, paid work or a reviewer launch.
Restore missing evidence before retrying. Preserve
`NN-EVIDENCE/attestation.json` with the completion commit.
