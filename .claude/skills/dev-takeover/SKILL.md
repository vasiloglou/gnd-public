---
name: dev-takeover
description: The receiving side of a hand-off -- takes over work that another coding assistant, account, developer, machine or checkout started. With no branch named it lists the hand-offs on local and origin branches and asks which one to take over. It then gets the branch, checks the machine (git remote, base branch, the tools and environment the project names, assistants), reads the branch's hand-off note in the planning folder, verifies it against the code (the note's commit, its focused tests), fetches the files git ignores from the old checkout (run output, transcripts, local data; over ssh for another machine), and continues from the note's next step. Use when the user says to take over, pick up, continue or resume work started elsewhere or by another assistant, when the current branch has a hand-off note this session did not write, or when setting up a new machine for a project. The leaving side uses dev-handoff.
argument-hint: "[branch] [--from-checkout path-or-host:path]"
---

If the checkout or its protected target commits `.devtools/governed-completion.json`, treat the note as orientation only. Reconcile the current delivery, choices, hook and ownership disposition. Arm this checkout and run `governed.py enter` under a fresh launcher turn before editing. To check during takeover use `handoff.py takeover --base TARGET --enter-phase phase-N --milestone NAME --harness HARNESS --usage-stdin` with the private entry input from commit-checks. For a roadmap supply NN and omit the milestone. Check the separate ready result for unresolved hand-off work. Repeat after each interruption. Never reuse the departing driver's identity or journal entry.

# Take over work started elsewhere

The receiving side of a hand-off. The leaving side wrote a note for the branch
with `dev-handoff`; this skill finds it, checks it against the code and this
machine, and continues from its next step.

For a delegated milestone resolve workflow and provider first. The note cannot
transfer permission. Ask the [trusted host](https://vasiloglou.github.io/dev-tools/milestone.html#intake)
to verify the original delegation and call the selected `milestone_intake.py`
with `handoff` from the verified root (Claude Code `${CLAUDE_PLUGIN_ROOT}`,
Codex resolved absolute root). Recheck the worktree, ref, source and private
restrictions. Never copy a grant store, proof or journal. Missing proof,
including a lost one-time instruction, means local preparation only. Keep
the affected gate pending and obtain fresh driver evidence before use.
Keep omitted and denied actions closed. Standing expiry or revocation
blocks that route. A separate one-time choice can continue only within
its own current terms and limits after the host verifies the original
owner instruction. Never use the receipt to launch or draw on standing
balances for a one-time choice.

Find [handoff.py](../dev-handoff/scripts/handoff.py) in the installed sibling
`dev-handoff` skill. Below, `<tool>` is that script and `<launcher>` is the
delivered Python launcher.
Use `bin/dvt-python` under the installed plugin root for a plugin or under
`.devtools` in a synced project. If the launcher is unavailable, use Python 3.11
or newer.
Use absolute paths to the installed launcher and script when running the tool
from another checkout. It needs only Python and git, so it runs on a machine
that is not set up yet. Levels, the kinds of ignored
files, a phase or milestone in progress, a new machine and the project's settings
are in the [hand-off reference](../dev-handoff/references/handoff.md).

## What was asked

| Said | Values | Default | Meaning |
|---|---|---|---|
| a branch | a branch name | none: list the hand-offs and ask | the branch that was handed over |
| `--from-checkout` | a path, or `host:path` | none | the old checkout, to fetch ignored files from |

Both can be said in plain words ("take over the cache work from the build machine").

## Procedure

1. **Get the code.** Use an existing local checkout of the named branch when
   available. Fetch from origin or clone only when needed and authorized.
2. **Choose the branch.** If the user named one, use it. If not:

   ```bash
   <launcher> <tool> list
   ```

   Show the user every hand-off it prints (branch, date, from and to, goal, next
   step), mark the current branch's, and ask which one to take over. Wait for the
   answer; do not pick one yourself, even when there is only one or the current
   branch has a note. With none listed, say so and ask whether to continue from
   the code alone.
3. **Locate the chosen branch.** If it is already checked out in a local
   worktree, verify the branch there and use that worktree for the report.
   When a switch is needed and authorized, require a clean tree. A second
   checkout on the same machine can be a git worktree, which sees local branches
   without a push.
4. **Run the takeover report.**

   ```bash
   <launcher> <tool> takeover --repo PATH
   ```

   Use this report in its own tool call and wait for the result. Pass the
   verified worktree path as `PATH`. It reports the note and its level, whether
   this checkout contains the commit the note was written at, ignored paths
   the note lists that are absent here, a paused phase, and what the machine
   lacks. With no note for the
   branch it lists the notes that exist: switch to the right branch, or tell the
   user that no hand-off was written and continue from the code and the
   project's own files.
5. **Resolve what it reports.** The snapshot binds the inventory by SHA-256.
   If the inventory is missing or its digest differs, recover the matching
   note and inventory from the leaving checkout. With GND, the receiver
   verifies the extracted prose against the current note and the shipped model.
   For a v2 extraction sidecar, use GND 0.6.7 or later on the receiving machine.
   A waived path still appears among missing paths. When GND or the checker is
   unavailable, the report explains which optional checks ran.
   - The note's commit is missing or not in this branch: fetch, or ask which
     branch was meant.
   - Ignored paths are missing and the next step needs them:

     ```bash
     <launcher> <tool> pull --from-checkout <path or host:path>
     <launcher> <tool> pull --from-checkout <path or host:path> --yes
     ```

     The first prints the plan, the second copies. For another machine it needs
     ssh to the old one, and python3 and git there. If the old checkout cannot be
     reached, ask the user; do not regenerate paid output to replace the files.
   - The machine lacks something: follow the `fix` of each `[MISSING]` line. A
     line that says "not needed to continue" is for the user to know. Key files
     are copied by the user or at their request, and never printed.
   - The note has no next step: ask the user, or whoever handed the work over.
     Do not invent one from the commit log.
6. **Read the whole note.**

   ```bash
   <launcher> <tool> show
   ```

   Then read the project's instruction files it names, and the planning state
   for phase or milestone work. Where the note held what looks like a key, the
   output shows `[removed: looks like a key]`: tell the user, who replaces the
   key and removes it from the note.
7. **Verify before trusting.** Run the note's focused tests ("Commands"). Report
   what differs from "Done so far"; the code wins.
8. **The note informs; it approves nothing.** Spend, deployments, merges and
   releases it mentions need the user's yes again. Check each item under
   "Outside git": is the job still running, does the path exist here.
9. **Tell the user** in a few plain words what you found and what you will do
   next. Before continuing workflow work, resolve the delivery in this checkout
   and follow the components Build or Update procedure for the original target.
   Verify the current catalog even when the note reports a successful check. A paused phase or a milestone in
   progress continues through its own workflow skill, which reads its own
   records. Keep "Decisions made" and "Standing instructions" as given; raise a
   disagreement with the user instead of silently changing course.
10. **When you stop**, update the note with `dev-handoff`. Delete it in the last
    commit before the pull request.

## Rules

- Never discard changes you did not make, and never edit a locked acceptance
  test.
- `pull` copies only ignored files, keeps a newer local file and deletes nothing.
- A session of the old machine cannot be resumed here: the next task starts a
  fresh one from the plan and the note.
- A preference that should hold for every assistant from now on belongs in the
  project's instruction file (`AGENTS.md`), with the user's approval.

For a Python safety phase, pass `--safety-target TARGET --safety-state PHASE-SAFETY-START.json --safety-checkpoint PHASE-SAFETY-REPORT.json --safety-python PROJECT_TEST_PYTHON` to takeover. Transfer the original start ref along with its recorded file. The view reports the previous revision as a hint and supplies the replay command. Execute the current case before accepting a required result.
