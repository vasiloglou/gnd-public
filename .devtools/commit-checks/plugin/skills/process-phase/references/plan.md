# Step 3 — Plan (reference)

Plan runs after the acceptance tests are locked. It turns the red tests into an ordered set of tasks, where every task names the tests it turns green. It needs `phase_status: tests_approved`, or `gaps_found` when writing gap-closure plans.

## 1. Research, only where the plan depends on an unknown

Spawn `dvtm:phase-researcher` subagents (read-only), one topic each. Good topics:

| Topic | Where to look |
|---|---|
| Current behaviour to reuse | The project's source package: the modules listed in **Reuses** and the component index hits |
| Dependency APIs and behaviour | The dependency's source and docs at the pinned version; `docs/components/external/` |

Synthesize the results in `NN-RESEARCH.md` (`templates/RESEARCH.md`): findings with sources (file paths, doc URLs), options, a recommendation, baseline measurements, and open questions marked resolved or deferred. Do not cite academic papers; describe ideas plainly.

## 2. Spikes

Spikes whose verdict changes what the acceptance tests assert already ran in Discuss; their verdicts are LOCKED CX items and Plan does not reopen them. Every other RISKS row this phase owns gets a spike here before the plan relies on it.

- The spike code lives in `.planning/phases/NN-<slug>/spikes/<rk-id>/`, is timeboxed, and is never imported by `src/`.
- The verdict is recorded in NN-RESEARCH.md as **Go**, **Pivot** (with the changed approach) or **Kill** (with evidence).
- A Kill stops the step. Propose a ROADMAP amendment, such as moving the capability or inserting a phase, at a human gate.

## 3. Write the plans

`NN-MM-PLAN.md` from `templates/PLAN.md`. MM is two digits, and plans are ordered by `wave`.

Reuse before build: follow the `components` skill's Consult steps for every capability a task builds. Search the component index by capability (`.venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py search <verbs>`), read the matching `docs/components/COMPONENTS.md` entries and `docs/components/external/` (the project's dependencies), then any capability list the project keeps (`.devtools/project.md`), and `git grep` on earlier phase branches (`git grep <pattern> <branch> -- <paths>`). Every plan needs a `## Reuse` section with a `searched:` line (queries and sources), an `external:` line (dependency names checked), and a `reuse:` line naming existing component ids or a `new_component: <id> because <reason>` line. `check --plan` enforces this section; `check --all` does not recheck historical plans. `reuse:` may also name a `subsystem.*` id when the plan extends a whole flow. For every component a plan changes, read its `used_by:` (and `graph.md`): those callers go into `read_first`, and their tests into the task's focused test run. A plan that adds a module also adds or extends its component entry (`components` Update); a plan that changes the order of an end-to-end flow also updates that subsystem's `flow:`.

**The prove round wins over reuse.** When `prove.md` holds a proven method for a step, the plan implements that method. Existing code is reused only when it does the same thing at about the same cost and time. A same-named, heavier step is not reuse. Every plan task, wave track and coder brief names the `prove.md` section it automates, plus that run's measured cost, time and agent turns as its budget. A plan that automates a step carries `prove_method: <goal id>` and `budget_basis: same-asset | scaled from <goal id> (<formula>)` in its frontmatter: a method-record row measured on a smaller asset is a per-unit rate, never a budget for the larger one. Content the proven run had and the plan drops (an input, a tool, an instruction clause) is listed with a reason. For every plan that carries `prove_method`, write `NN-EVIDENCE/parity/<goal id>.md` before the step's first run, paid or not: inputs, tools, instruction clauses and budget of the proven run and of the automated step side by side, with a reason for every difference; `advance --to implemented` checks that the file exists. A $0 parity check is neither a replay nor a redesign. A wave plan made outside this step still applies this rule before any coder brief goes out.

Required frontmatter keys:
- `phase`, `plan`, `wave`, `depends_on`;
- `requirements[]` (non-empty REQ ids);
- `turns_green[]`: the union of the test ids its tasks claim;
- `manifesto_refs[]` (T ids);
- `skills[]`;
- `migration{shims_added, modules_frozen, modules_deleted}`;
- `golden_impact: none | regenerate(<reason>)`;
- `metrics_expected{}` (mandatory for data phases and numeric exits);
- `llm_dependency: none|fake|replay`;
- `gap_closure: false|true`.

Each task in `<tasks>` has:

| Field | Content |
|---|---|
| `id` | `NN-MM-T<k>` |
| `turns_green` | Locked acceptance test ids, e.g. `tests/acceptance/p01_<slug>/test_<capability>.py::<test>` |
| `unit_tests` | New unit test files written first, e.g. `tests/unit/<package>/test_<topic>.py` |
| `files` | Files created or modified |
| `read_first` | Files to read before editing |
| `action` | What to do, concretely |
| `verify` | A command, e.g. `.venv/bin/pytest tests/unit/<package> -q && .venv/bin/pytest --phase 01 -k <capability>` |
| `acceptance` | Checkable statements (grep-able or test-backed) |
| `type` | `auto`, `checkpoint:decision` or `checkpoint:human-verify` |

**Coverage at approval.** Run `phase_tool.py check --plan PATH` on each plan
and `phase_tool.py check --plans NN` on the full set. A single plan can be
valid while a retained test has no claimant. For `mvp_version: 1`,
`advance --to plan_approved` checks the set again, including after gaps.
Repair every issue before approval. A DEC cannot waive missing coverage.
Unmarked historical phases keep their advisory check.

At gap approval, keep the original prototype if wave 1 has an admission,
acceptance or integration result, including a retry. Restore missing
evidence before continuing. A genuinely unstarted plan can still change.
Put additions after the accepted waves.

Keep one nonempty Traceability table in NN-TESTS.md. Put test IDs in
backticks in the test column. A bare filename uses `test_dir`. Give every
`contract` case a task with a `turns_green` claim, including each parameter
listed in the table. A `guard` needs no task. Check retained criteria against
the table yourself. The command reads declared IDs, requires a task and
phase requirements in every plan, checks requirement coverage and requires
a verification command per task. The following issues also block approval.

- A `depends_on` entry names an unknown plan, forms a loop or points to a later wave.
- A plan lacks a positive integer `wave`.
- The frontmatter `turns_green` differs from the task claims, comparing parameterized tests by name.
- Two plans in one wave name the same file without an ordering dependency.

Two entries name the same file when they are the same path, when one is a folder (ending in `/`) that holds the other, or when a pattern with `*` matches the other. Two patterns, or a pattern and a folder, count when the text before the first `*` of one starts the other's, so a pair that never meets can be listed. A shared generated file is not listed: the component index, the capabilities file, anything under the planning folder, and what the project names in the `shared_files` setting of `phase_tool.settings.json`. To clear a line, name the files more exactly, add the `depends_on` edge, move one plan to a later wave, or put a generated file under `shared_files`. One warning, which fails nothing: a wave with more plans that can start at once than `coder_pool.py show` gives as `effective_tracks` on this machine. A plan's id is the `NN-MM` its file name starts with; `depends_on` may write it in full, as `MM`, or as the file name.

### 3.1 Parallel tracks

Plan for parallelism explicitly. A strictly sequential chain is the most expensive shape a phase can have.
- **Tracks.** Group the work into tracks that touch disjoint files and do not consume each other's outputs. Give each plan a `wave`. Plans in the same wave with no `depends_on` edge between them run in parallel worktrees. `check --plans NN` lists two such plans that name the same file.
- **Split to parallelise.** When a plan mixes a critical-path part with a leaf part, such as a skill, docs, a catalog, or a tool that only needs an earlier plan's data format, split the leaf part into its own plan so it can start earlier.
- **Shared files.** When two tracks must both touch a shared generated file such as a generated index, name the file in both plans and regenerate it after the merge. Do not serialise the tracks for it.
- **Track cap.** A wave never has more parallel tracks than the developer's `effective_tracks` (`implement.md` §1.1; team default 4). Extra independent work goes to the next wave. Implement re-resolves the pool and never runs more tracks than its own cap, so a plan stays valid for any developer.
- **Show the waves.** The plan gate shows the waves and tracks, and the cap they were planned for. Record the owner or delegated ruling on the parallel shape together with the plans. Dispatch still needs the applicable authorization.

### 3.2 Multiscale MVP

- Use `NN-01` in wave 1 for the smallest public result on the asset and metric in `prove.md`. Set one frontmatter field such as `mvp_case: tests/acceptance/p01_scan/test_scan.py::test_lists_files`. Name the exact locked contract node, including any parameter, and claim it in a task of that plan.
- Only independent leaves such as documentation or a catalogue may share wave 1. They have disjoint files, no dependency on the prototype and no product test claims. Keep every later product change in a later wave.
- Show the example at the first checkpoint. On a miss, report the blocker and smallest recovery. Once the case succeeds, choose the smallest ready approved addition and preserve the original example. Keep deferred work and its destination in the plan. Changing a required outcome needs an owner ruling.
- A task should normally land within one to two hours.

Before approving a new plan set, run the delivered `phase_tool.py adoption`
and show the mode and source. GND-first defaults to Native before the first
commit and Incremental thereafter. Legacy requires an explicit selection.
Preview overrides with `adoption --preview incremental` or `--preview native`.
Use the **GND-first** route below for the first example. Review the named
decisions, first consumer, input baseline and application action with the
owner. On resume or gap-plan reapproval, retain the original selection.

For Incremental, Native or a Legacy phase selecting prerequisite checks, put the complete
`dvt-prerequisites` declaration in `NN-CONTEXT.md` using
`${CLAUDE_PLUGIN_ROOT}/skills/components/references/rules.md`. Before approving the plans,
run this check from the project root.

```sh
"${CLAUDE_PLUGIN_ROOT}/bin/dvt-python" "${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py" check --prerequisites --phase NN
```

Defer an unsupported edge or supply bound evidence and recheck.

### 3.3 Retain a comparison

Give each obligation one stable ID across the phase's plans. Name the
producing phase and first mandatory consumer by phase ID or give a
deferral destination. Mark work outside the grant explicitly.
Give each plan one estimate of added lines using integer [low, high]
ranges. Time budgets and per-round limits stay independent. For example,

```text
dvt-obligation {"id":"list","producer":"01","consumer":"01"}
dvt-obligation {"id":"report","producer":"01","consumer":"02","scope":"outside"}
dvt-obligation {"id":"csv","defer":"phase 03"}
dvt-estimate {"source":[20,40],"tests":[10,30],"fixtures":[0,0],"generated":[0,0]}
```

At each retained draft, review and gap amendment run from the project root

```sh
"${CLAUDE_PLUGIN_ROOT}/bin/dvt-python" "${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py" status --planning --phase NN --format json
```

Check `ok` even on exit 0. Compare `data.planning_growth.items.plan`
(the whole set) and each filename. Cite `initial` (first retained Git
bytes), `previous` (last distinct version on first-parent history) and
`current` (worktree) by revision and SHA-256. Keep new, empty, missing
or unknown baselines explicit. Count whitespace-separated words including
Markdown, distinct IDs, verify lines and gate table rows including those
under Verification, Validation or Gates. Count each file separately and
sum the results. Include fenced examples in word counts and digests.
Ignore headings, gates and declarations inside backtick or tilde fences.
Start a declaration in column one with `dvt-obligation` or `dvt-estimate`,
a space and one JSON object. Reserve those prefixes for declarations.
Keep IDs unique across files.

Compare `changes` against both baselines for additions, cuts, deferral
targets and transfers. Assigning a deferred ID to a producer counts as a
transfer. Explain each `early` producer or move its work to its first consumer.

Inspect word growth above 25% from a positive baseline and three or more
distinct transfers to a phase. For 200 → 225 → 250 words neither comparison
warns. At 251 only `initial` warns. Record the explanation outside the plans.
`owner_required` flags explicit outside scope. Seek the owner's ruling for
any work beyond the grant regardless of size. Warnings cannot approve or
block work. Retain every existing plan check and review stop.

## 4. Constitution check

Check each plan against the manifesto's theses and the software contract. Fail the plan if any of these holds:

| Violation | Thesis / rule |
|---|---|
| A locked acceptance test is modified | tests are the phase contract |
| A project invariant is broken | `.devtools/project.md` |

Every touched legacy module (see **Reuses**) needs a MIGRATION row and a strategy: keep, shim, freeze or move.

## 5. Plan review and gate

Plan only tasks that serve the MVP direction. Before any optional review,
compare a real choice with the simplest approach that meets the same locked
criteria. Skip the comparison if only one approach fits. Prefer the simpler
one unless a requirement or demonstrated cost rules it out. Explain the
choice at the existing gate within the owner's delegation.

Independent plan review defaults to zero rounds. If the owner selects one,
put this line in NN-01 with the actual driver and commit all plans first.

```text
dvt-plan-review {"driver":"codex","decision":"owner selected","rounds":[1]}
```

Use `review_tool.py brief` with `--subject plan` and one `--file` per plan in
filename order. Retain `NN-EVIDENCE/reviews/plan-r1`, including the completed
reply and each seat's classifications before editing. Use the shared plan
round rules in `review-convergence.md`. Retain history through gaps. For a
repair, commit `dvt-plan-delta` in `NN-EVIDENCE/plan-ruling.md` with both
plan-set digests and the owner's reason. Keep that regular file unchanged
in the index and working tree at approval. A Full panel counts once. Even in
auto mode another round requires explicit owner selection, remaining budget,
a stop criterion and sufficient evidence that no stop has fired.

1. Run `phase_tool.py check --plan <file>` for every plan (deterministic).
2. Check coverage and scope in the current session. Confirm that every contract test has a claimant, that plans sharing a wave keep their work separate and that tasks respect LOCKED CX decisions. List every affected test file in `files`. If the project keeps plan rules (`"about": "plans"` in `rules.json`) and the owner requested the trial check, run `${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/rules_check.py check --phase NN`. It needs GND and prints `skip:` without it. A separate reviewer or review round is optional. Use focused TDD and one final full regression without repeated evidence reviews.
3. **Gap closure** (`gap_closure: true`): the plan lists every open G-id from NN-VERIFICATION.md with a disposition `fix | DEC | logged`. No code changes while `phase_status` is `gaps_found` until this plan is approved.
4. Show the user waves, tasks, `turns_green` coverage and the prototype verdicts per goal. In auto mode record the delegated planning decision and continue. In manual mode wait for approval:

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py advance --phase NN --to plan_approved
git add .planning/phases/NN-<slug>/ .planning/STATE.md .planning/ROADMAP.md
git commit -m "docs(NN): plan phase (M plans)"
```

A relock needed by a plan is its own `test(NN): re-lock …` commit, never bundled into `feat`.

When the component index requires searches, put receipt ids in the plan's `searched:` line, separated by spaces or commas. The plan check looks up each id under the index's receipts directory.

## Checking proposed additions

Declare each new module and substantive function under its task. For example,
`- **adds:** [{"target":"src/jobs.py","symbol":"submit"}]`.
A new Python module under a configured source root also needs a module row
without a symbol. Under `## Reuse`, include one JSON object per capability.

```text
capability: {"task":"01-01-T1","target":"src/jobs.py","symbol":"submit","candidate":"src/queue.py","line":21,"verdict":"reuses"}
capability: {"task":"01-01-T1","target":"src/jobs.py","candidate":null,"search":"queue submit module","verdict":"new because jobs own the scheduling policy"}
```

Use `moves`, `reuses`, or `new because <reason>`. Inspect the definition in the
Git revision saved at tests_approved. A future producer can be named by plan,
task, target and optional symbol in a candidate object if it belongs to a
transitive prerequisite in an earlier wave. Omit line for future producers.

To add a plan after the plan set was approved, run
`phase_tool.py advance --to gaps_found` from `plan_approved`. This transition
can be used before a verification report exists. Keep approved plans in place
and put the new plans in waves after any accepted waves. Register each new
plan against the full reachable commit it will build on, then use the plan
gate above to approve and commit the updated plan set before dispatch.

For a project upgraded at tests_approved run `phase_tool.py dedup-init NN`.
For a legacy phase at gaps_found use `dedup-init NN --approved-rev COMMIT`
with the full reachable commit containing the approved plans. For each new
or changed gap plan run `dedup-init NN --gap-plan NN-MM --base COMMIT`.
Commit the phase contract, plan and acceptance receipts with the planning
state. Run `check --plan PATH` before requesting approval.
