# Step 6 — Close (reference)

Close turns a verified phase into a completed one. It updates the bookkeeping, checks the manifesto for drift, and merges the phase branch back into `base_branch`. It needs `phase_status: verified`.

Review the summaries' cost questions and the explanations for growth
warnings. Record each answer or its next planning decision. Identify
false alarms and the smallest method that preserves the next outcome.
Only the owner can remove a commitment.

## 1. Bookkeeping through phase_tool

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py complete --phase NN
```

`complete` is the only way to reach `complete`. It:
- sets `**Status:** complete` on the phase in `ROADMAP.md`;
- adds `NN` to `completed_phases` in `STATE.md`, moves `current_phase` to the lowest phase that is not complete and whose dependencies are complete (so after an out-of-order close it goes back to the phase that was skipped), with `phase_status: not_started` and `active_step: null`, and updates `last_activity`. If nothing can start yet, it takes the lowest incomplete phase and prints its `blockers`;
- marks the phase's REQ rows `Validated` in `REQUIREMENTS.md`.

Consequence: from now on the plain `pytest` run collects `tests/acceptance/pNN_*` (the phase-selection plugin, `specify.md` §4, reads `completed_phases`). Phase NN's acceptance tests become part of the regression suite that every later phase must keep green.

Update the rest by hand, and show each change to the user:
- `DECISIONS.md`: append the DEC entries made during the phase, if not already there.
- `MIGRATION.md`: set the status for modules moved, shimmed or frozen.
- `RISKS.md`: record the spike verdicts, and the new status of each RK row this phase owned.
- `STATE.md` digest: add lessons `LS-NN`, one line each, phrased as a rule for the next phases.
- `docs/components/` (`components` skill, Update): every module the phase added is assigned to a component; duplicates found during the phase are marked `duplicate-of` with a consolidation todo; any capability the phase rebuilt by mistake gets its entry's `does` and `verbs` corrected so the search finds it next time. Subsystems whose flow the phase changed get their `flow:` and `components:` updated; a new end-to-end flow gets a `subsystem.*` entry. Regenerate with `${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py`, and confirm `${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py --check --strict` is clean (the index matches the source and every module has a component). Then run `${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py changed --base <base_branch>` on the phase branch: fix every `fail:`, remove or justify each `warn: new caller of` a deprecated or duplicate component, and for each `reread:` line read the entry beside the phase's diff (the end of the line names the public names to look for), then edit its `does` or `verbs` or, when they are still true, add or update the entry's `reread:` line (`components` skill, "Before a PR"), and name those entries in the close commit body. A note in the commit body alone does not answer the line. A subsystem's line (`its members changed`) is advice: answer it the same way when the phase changed the flow. When no `warn:` is left, confirm with `changed --base <base_branch> --strict`, which from plugin 0.1.8 exits 1 while a component's `reread:` line is left and never fails on a subsystem's. A project with rules of its own (`docs/components/rules.json`; `components` skill, "Project rules") then runs `${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/rules_check.py check --base <base_branch>`: fix every `fail:`, and fix or justify each `warn:` in the close commit body. Exit 2 (a line starting `rules_check:`) means the check did not run: fix the cause, it is not a pass. A `skip:` line means the checker is not installed here; say so. A project with another component check of its own (`.devtools/project.md`) runs that as well.

## 1b. Reuse verification

Close does not rerun the full suite, replays or evidence reviews. Reuse current
verification results. If a bookkeeping row is absent, inspect only
the missing item and update the summary; do not restart PG1–PG3. An actual
product failure is reported as a gap and fixed with focused tests.

## 2. Manifesto drift check

Compare the realized shape with `.planning/MANIFESTO.md`:
- package list and layers;
- tools and skills;
- the theses;
- the final repo tree.

| Drift | Action |
|---|---|
| None | Note "no drift" in the close commit body |
| Wording or detail (PATCH) | Amend; bump `x.y.Z` |
| New tool, package or skill within the theses (MINOR) | Amend; bump `x.Y.0`; DEC entry |
| A thesis changes (MAJOR) | Amend; bump `X.0.0`; DEC entry; archive the old version in `.planning/archive/MANIFESTO-<version>.md` |

- Every amendment is a **human gate**.
- `manifesto_version` in STATE changes only as part of an approved amendment.

## 3. Commit

Record on the phase branch that the work returns to the base branch, so the merge in §4 carries it and leaves the base branch clean:

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py branch --set <base_branch>
git add .planning/ docs/components/
git commit -m "docs(NN): complete phase — <one-line outcome>"
```

When the project takes coders, follow its pending-message order for a counted close commit. Run the coder check on the finished phase before merging, with `--phase-dir PHASE_FOLDER` to check each kept task against reachable commits and with `--base` set to the merge base of the phase and base branch. For bootstrap on the base branch use the parent of the phase’s first commit (or `--all` when it starts at the root). Record the command and exit.

## 4. Merge back into base_branch

- Ask the user to approve merging `phase/NN-<slug>` into `base_branch` (STATE frontmatter). On yes: `git switch <base_branch> && git merge --no-ff phase/NN-<slug> -m "merge: phase NN <title>"`. This is local; nothing is pushed.
- For an approved merge in a project using coders, first stamp the driving tool and model. Put that trailer in the final paragraph of a prepared merge message, then use `git merge --no-ff -F MESSAGE_FILE PHASE_BRANCH`. After a conflict resolution keep the trailer in the merge commit. Run the coder check with `--base HEAD^1` immediately after the merge.
- If the user prefers a PR, offer one from `phase/NN-<slug>` to `base_branch` with the summary, tests turned green, gates and evidence links. `git push` and `gh pr create` are deliberately **not** in the skill's `allowed-tools`, so they always prompt. Push only after the user says yes, for this push.

## 5. Release to main (separate gate)

A merge to `release_branch` (STATE frontmatter, normally `main`) is a release, not routine. It requires:
1. PG1 green on the exact merge commit;
2. the user's explicit "yes, release";
3. a release note listing any behaviour change that affects downstream consumers;
4. any release gate in `.devtools/project.md`.

Never propose the release as part of routine closing. Mention it as an option at most.

## 6. Offer the next phase

Show `phase_tool.py status` and finish the named phase. Its auto grant ends here. In manual mode ask whether to start `/process-phase next`. To take a different phase that can start, use `activate --phase NN --dec DEC-NNN`.

## Bootstrap exception

A phase that ran by hand before this skill was in place may have worked on `base_branch` directly. STATE then records `phase_branch` equal to `base_branch`, the one allowed exception to "never commit on base_branch".
- If its red run was not recorded (no `NN-EVIDENCE/red.txt`), `advance --to verified` reports the missing `red.txt`; the verifier states this in `NN-VERIFICATION.md` and waives exactly that artifact with `advance --to verified --override DEC-NNN`. The override cannot waive a dirty lock or a failing `evidence-check`.
- From the next phase on, every phase uses its own `phase/NN-<slug>` branch.
