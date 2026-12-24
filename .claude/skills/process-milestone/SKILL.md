---
name: process-milestone
description: Execute or resume a named development milestone through its phases, required reviews and closure evidence. Supports auto=true for explicitly delegated milestone approval gates. Use for whole-milestone execution; use process-phase for a single phase and start-milestone for planning only.
---

Surface any readiness action on stderr from the workflow selector even when
SessionStart is disabled. For synced routing run the trusted external source's
`skills/workflow-routing/scripts/setup.py` with
`resolve --project . --harness HARNESS --requested milestone`
with Python 3.11+ at entry. Use the current client and stop on a conflict.
Verify the selected provider before work. If monitoring is off or permission
is missing, ask the developer to confirm enablement without inspecting private
settings. Stop if unresolved. Silence grants no authority or exemption from fresh evidence.

When `.devtools/governed-completion.json` is committed, require the phase guide's `governed.py enter` on every implementation turn and after takeover. Planning may precede capture. Require the companion and independent protected range replay for every new phase record. A handwritten claim cannot replace the proof.

# Process Milestone

For a named run, start with [readiness](#resolve-readiness-before-execution).
When asked to stop at the next pending owner gate, inspect the existing plan,
spec and ruling evidence in read-only mode. Report the first outstanding
gate. Leave existing planning files intact and defer workflow actions,
including intake writes, until the request permits them.

Resolve auto intake before optional coder maintenance. In auto mode, skip the version
probe unless maintenance was selected. Nested phases reuse the milestone's choice
and probe result. In manual mode, or for selected maintenance when due, run
the following if the project takes the `coders` skill:
`.devtools/bin/dvt-python .claude/skills/coders/scripts/coders_tool.py versions --due --driver TOOL`,
substituting the current driving tool. Exit 0 continues silently. In auto mode on exit 3, follow the selected limits,
otherwise keep the installed version without recording an owner answer. In manual mode, on exit 3 show
the table and ask the owner whether to update, keep the current agents, or ask
again later. Record the owner's response with `versions --answered update|keep|later`.
Run an update only with the owner's explicit choice of tool and command. A probe
error is reported and work continues. A nested phase uses the same answer stamp.

Coordinate a whole milestone using [process-phase](../process-phase/SKILL.md).
The phase skill remains the normative execution protocol; this skill selects
ready phases, preserves milestone-wide authorization and owns the final question
sweep and close record. This is a development-process skill, not a product
command.

**Project hook.** If `references/project.md` exists in the process-phase skill
directory, read it first. The project owns it; it names the project's review
instrument, test and gate commands, standing design rules and any
project-specific record fields, and it governs project-specific matters.

## Phase token recording

Include required private token capture in each numbered phase. Follow [required phase token recording](../process-phase/SKILL.md#required-phase-token-recording) for source reuse, explicit owner consent for setup even under `auto=true`, and the live entry check before implementation. Require its completed-run checks and gap recovery before accepting the phase record or advancing.

## Invocation and authority

Invoke `process-milestone MILESTONE [auto=true|auto=false]`. Accept the shorthand
`process-milestone MILESTONE auto` as `auto=true`, including an `@` mention or
natural-language request with the same explicit delegation. Omission defaults
to `auto=false`. A request to create/install this skill does not invoke it.

Resolve the named scope from the user's request and existing conversation. A
whole-milestone execution request selects this coordinator and process-phase
for that milestone; no further sibling handoff permission is needed between its
phases. It does not select a paid review instrument or authorize reviewer
subagents.

With `auto=false`, prepare concrete artifacts and stop at outstanding owner
gates required by the effective plan or process-phase. Honor already recorded
approval rather than asking again for the same scope and bytes.

With `auto=true`, complete the [auto intake](../process-phase/SKILL.md#auto-intake)
once for the named milestone and pass that decision to each nested phase.
Resolve the active provider first. A new delegation may reuse matching signed
terms through the [external host](https://vasiloglou.github.io/dev-tools/milestone.html#intake).
Use its installed `milestone_intake.py` from the selected root (Claude Code
`${CLAUDE_PLUGIN_ROOT}`, Codex resolved absolute root). Use `decide` in
`fresh` mode only on a new start. Have the host `record` the private choice
before acting. Repeat `decide` with `nested`, `resume` or verified `handoff`
as appropriate. Ask only for the returned differences. Keep technical
diagnostics, each driver's two usage checks and each owner gate separate.
Carry forward only matched actions. A total decline on a fresh run keeps
it local-only. A later grant cannot enable omitted actions in that run.
Standing expiry or revocation blocks reuse. A fresh delegation can still
ask for separate one-time consent. Recheck its original proof and limits
on resume. Never switch automatically, spend a standing balance under a
once marker or treat the receipt as authority to launch.
If a required action lacks proof, continue local preparation with that gate
pending. Never repeat a full questionnaire to repair a missing installation.
Explicit owner delegation covers plan/spec/close approval
rulings and amendments within this named milestone. Complete each artifact's
implementability/verification sweep before recording a **delegated approval
(auto=true)** with date, authorization source, exact SHA-256, scope, decisions,
budget and review instrument. Retain prior rulings when amending them. Never
describe delegated rulings as the owner's personal reading of the artifact.
This delegation persists across phases and resumed turns until revoked; another
milestone's delegation never transfers.

Auto advances through satisfied owner gates; it does not manufacture evidence,
skip required reviews, waive stricter scope limits or authorize paid calls,
reserved data, broad historical suites, publication, opt-in gates or PR merge.
Follow the repository's `AGENTS.md` and `CONTRIBUTING.md` where present. An
[opt-in gate](../process-phase/references/architect-overrides.md) needs
its own explicit current owner request for subject and scope.

## Resolve readiness before execution

Read `.gnd-planning/PROJECT.md`, the whole effective canonical milestone plan,
amendments, the plan-gate record
([milestone record format](../process-phase/references/milestone-record-format.md))
and any retained plan-review notes, applicable question registers and prior
phase/close records. Resolve all output beneath
`.gnd-planning/milestones/<milestone>/`; reject paths escaping the repository or
symlinks redirecting planning elsewhere. Preserve canonical plan paths and IDs.

If the plan or scaffold is missing, report the prerequisite and offer
[start-milestone](../start-milestone/SKILL.md) or, for a missing scaffold, the
project's own scaffold workflow (`references/project.md`). Do not invent a plan
or invoke planning or other workflow skills automatically.
A draft plan may be prepared for its required review and owner/delegated gate;
implementation cannot begin before that gate is satisfied. Once ruled, the gate
is recorded as that format's plan-gate record.

Build a phase readiness table from records: phase ID, dependencies, approved
spec/gate, completed criteria, review/record evidence and next action. Completion
labels alone do not establish readiness. Verify cited artifacts/digests; changed
bytes invalidate only affected claims and controls. Preserve historical records
and make missing/stale evidence explicit instead of silently replacing it.
Read the first unfinished phase's existing spec and its ruling evidence before dispatching
`process-phase`. If the plan gate is outstanding, surface it first. If the ready
phase's existing spec awaits approval, keep its bytes and follow the spec gate
in the phase protocol. A phase with no spec can still prepare one when the
request authorizes drafting.

If the branch has a hand-off note (a file named after the branch, with each `/`
written `-`, in the `handoffs` folder of the planning folder the hand-off
settings name; written with the dev-handoff skill by an assistant or machine
that worked on the milestone before), read it and verify it against the records, as the
dev-takeover skill says. It tells you where the work stopped; it is not a
record, a gate or an approval. When the work moves on to another assistant or
machine before the milestone closes, write that note with dev-handoff, where
the project has it.

Check the plan's required plan/close review instrument. The project's
plan-review bar (`references/project.md`; default: one independent reviewer in
a different tool) remains binding where the plan or protocol requires it.
Explicitly selected review tools/delegation can be used within their scope and
credential contract.
Where the project names none, the instrument to offer is process-phase's
[review helper](../process-phase/references/review-tool.md) (`--subject plan`,
`phase`, `close` or `pr`).
If a required instrument is missing after auto intake, report the affected gate
as blocked and continue independent preparation. In manual mode request the missing choice. Follow the
[review convergence rules](../process-phase/references/review-convergence.md)
and never relabel one reviewer as a multi-reviewer review.
On resume preserve every `plan-rK` and check the ruling against its review.
Even with `auto=true`, an additional round requires explicit owner selection,
a remaining budget, a stop criterion and evidence that no stop has fired.

## Ontology admission

Before writing a new workflow start, run the shared ontology admission command. Use the `ontology_admission.py` script in the installed components skill, or the synced copy named in `.devtools-receipt.json`. Run it from the project root as `python3 SCRIPT --root . start --kind KIND --target TARGET`. Supply `--exporter` if the installed component exporter is elsewhere. For a milestone use the milestone ID. For a phase use `MILESTONE/phase-NN` in both the direct and coordinated paths. On exit 0 report the ownership warning once if present and continue to the ordinary owner gate. Read only `current_warning` on reuse and only `warning` on first admission. Only verified ownership supplies a current snapshot for lookup. On exit 3 keep the request pending and perform no start writes. Report the request ID and recovery action. Resume with the same kind and target after repairs. An admitted duplicate supplies the existing start ID. If the planned artifact already exists, continue from it without allocating another. A phase started under an earlier release can retain its recorded state and report the pending ontology when it resumes.

Use the same phase target as the direct phase workflow for each dispatched phase. Check admission before each dispatch or resume. On an index hold, follow the components [workflow entry](../components/references/build.md) procedure and retry that same phase only after verification.

## Run the ready phases

Default to focused checks during development. At integration, combine the
required regression checks into one run on the integrated revision. Preserve
stricter plan and project gates. Reuse a result only while its code, inputs,
environment and policy match. A restart alone does not invalidate it.

When the project selects [native milestone progress](../process-phase/SKILL.md#native-milestone-progress),
check each unit offline with the selected plugin. Substitute the actual NAME,
phase-1 and HARNESS (`codex` or `claude`). Use the same planning_dir as the plan.

```sh
".devtools/bin/dvt-python" ".claude/skills/process-phase/scripts/phase_tool.py" milestone status --name NAME --phase phase-1 --harness HARNESS --format json
```

Use `setup` for a plan awaiting its first spec. A missing receipt leaves
execution pending. After both approvals, run `check` and `branch`, then
`start` with the current token. Use `pause` and `resume` across interruptions.
Observe `complete` after the record commit before dispatching dependents.
Keep all independent admission, capture, review and close gates. Installation
alone changes no existing project or synced workflow.

When the approved plan selects `dvt-prerequisites`, recheck the selected
milestone with `phase_tool.py check --prerequisites --milestone NAME` before
an addition. Hold entry if the approved selection, input or evidence changed.
Verify the terminal core proof and execution authority separately.

Start or resume with the approved `dvt-mvp` core. Finish plan review and
the plan ruling before detailing the first spec. Preserve prior drafts.
Before selecting an addition, verify the terminal core record and its
prerequisites against the approved example. In sync-only or other prose
runs the driver checks the ruling, exact command, exit and observed output.
Native progress checks the declared links and evidence. The owner judges
usefulness and the test judges the output.

Feed the approved real example's expected and observed public result into
existing supervisor progress. Count completed outcomes separately from
synthetic checks. Resolve the first failed dependency before broadening work.

At the checkpoint report the input, action, expected and observed results,
evidence, elapsed time if measured and outstanding commitments. On a miss
or a failed example, hold additions. Show the blocker and shortest recovery.
Repair the core, simplify the method or seek a scope ruling. Extra reviews
and speculative preparation cannot supply missing evidence.

Read the last record's original estimate, actual additions and open cost
questions before planning the next addition. Narrow the method where costs
grew, preserving the promised outcome. An outside-scope change needs the
owner. Carry unresolved questions to the close sweep, including any false
alarms from growth, transfers or estimates.

After success choose the smallest ready required addition. Give it one
observable change and retain the earlier example as a regression. Reuse
current proof within the existing grant, including under `auto=true`.
Optional work needs separate selection. Only the owner can narrow remaining
commitments. One proof can cover the whole scope. Keep the final gates.

Select the first unfinished phase whose hard prerequisites are discharged.
Follow the plan's dependency order; do not launch parallel implementation merely
because phases look independent. Optional phases cannot supply required inputs.
For a completed requested milestone, report its recorded result unless the owner
explicitly asks to reopen it.

When process-roadmap selects this milestone, its worker runs the same ordered walk in
a separate checkout process. Check its own plan, grants and remaining effect limits.
Reconcile each phase receipt before exchanging paths and check close admission before
any close effect. Keep ownership until the host verifies the receipt and confirms stop.
See the dispatch contract, `references/dispatch.md` in the `process-roadmap` skill.

For an authorized unattended milestone, the ongoing trusted supervisor calls the installed
coders `advance(route, selection, supervisor)` once for the walk. Its callbacks carry
out the plan, nested phase and close operations below. On hand-off, reconcile the
last effect and check the saved selection before resuming. A missing controller
grant or measured completion leaves the phase pending. On fresh measured state,
`advance` qualifies Codex on first use. A compatible result from another branch
saves that turn. Preview the work and reserve each milestone's own capacity.

For each phase, follow `process-phase PHASE MILESTONE` with the effective auto setting:

1. Harvest all phase, cross-cutting and carryover obligations, including the
   plan's sections 0, 4, 9 and 10 and relevant review/compatibility inventories.
2. Prepare the spec and implementability sweep before its owner/delegated gate.
3. Implement, run focused affected gates, review the diff independently, review
   refactoring, and record/commit under process-phase's contracts.
4. Audit every criterion against measured evidence. Skipped lanes,
   collection-only checks and missing reviewer results are not completed gates.
5. Recompute readiness from the committed phase record and verified receipt.
   In explicitly manual native capture, start a fresh implementation prompt
   after arming the target checkout for the next eligible phase.

If a phase is blocked, name the exact missing input/decision/evidence and continue
independent work the plan authorizes. Do not bypass a dependency or mark a phase
complete to keep the walk moving. Record refuted premises and scope-changing
findings through the phase protocol; do not silently rewrite the accepted plan.
Any approved plan repair must identify its new bytes, invalidated claims and
required rechecks before dependent execution resumes.

Use topic branches and explicitly staged commits. Push, open or update a PR only
when the owner authorized that action for this scope. A local-only run ends with
the local record and commits. In every mode, never push directly to main or merge
without explicit owner authorization for that action. Preserve unrelated user changes.

## Close the named milestone

For installed native progress the phase record alone cannot establish
closure. Bind the required phases in order, inherited questions, exit gates
and slow selection to the approved plan with one line of this form.

```text
dvt-close {"phases":["phase-1"],"questions":["Who maintains the reader?"],"requirements":{"exit":"pytest tests/test_reader.py"},"slow":{"command":"pytest tests","trigger":"separately selected CI","reason":"bounded exit checks"}}
```

Use the completed terminal phase, its branch and driver. Commit only
`evidence/close/verification.json` after testing. Use the phase format with
the plan digest and add `sweep`. Map each plan question and each nonempty
open-question line from earlier records (except `None.`) to an object with
`answer` and its evidence in the text, both `residual` and `owner` for an
accepted residual, or all three of `deferred`, `owner` and `target`.
Use one question per line. Record new product work in a phase before
the close checks. Leave no unanswered question in the close record.
Give the distinct `close-r1` round `--subject close` and one `--file` for
the plan, every earlier numbered record and the verification file. Commit
the finished round under `notes/reviews/`. Run `milestone attest-close`
with the same selectors and a fresh `--expect TOKEN`. It reads existing
review evidence. It grants no authority.

For each close finding extend the existing `FINDINGS.md` row with a stable
`Key`, the exit requirement ID in `Criterion`, `Reproducer`, `Owner`,
`Target` for a deferral, and `Artifact` and `Evidence` as tracked
`path@sha256` at the reviewed revision. Set `Impact` to `none` or one of
`wrong-answer`, `data-loss`, `safety`, `resource`, `missing-evidence`.
These impacts block close until fixed. Cite the successful regression
command in `Notes` and verify the repair commit. Keep deferred hardening
with its owner and target unless evidence changes or required impact is
demonstrated. Use `No findings.` for a clean round.

For each later round include the original inputs and one `--file` for
each earlier ledger with findings. Summarize changes, verified repairs
and remaining risks in `--question`. Require the full independent review
on every fresh candidate. Stop and escalate unresolved blockers when the
grant runs out. A timeout never authorizes close.

Obtain the separate ruling. End `notes/close-ruling.md` with `dvt-decision`
and a JSON object containing `project`, `planning_dir`, `milestone`, `scope`
set to `close`, `plan_sha256`, `attestation_sha256` and `decision` set to
`owner approved`. For delegated close retain the same object with decision
`owner delegated (auto=true)` in `notes/close-delegation.md` under its own
`dvt-decision` line. Use `delegated (auto=true) approved` and include that
file's `delegation_sha256` in the ruling. Cite all inputs and evidence.
Commit just the ruling, applicable delegation, close attestation and
numbered close record on the attested parent. Verify with `milestone close`.

After all mandatory phases have their own completed gates and records, evaluate
the milestone's actual exit predicates and impact closure. Perform the required
independent close review; phase reviews do not substitute for it. Before
citing any legacy review, run the helper's `status` over the milestone's review
rounds where they exist. Use current coordinator evidence for the panel. Review only within explicitly selected instrument/credential/agent
authority.

For a panel-required project, use `review-panel` with Full for the plan and
close review. Verify each named round with the shared `panel-gate` helper
before citing it. Retain the separate owner ruling on the close.

Sweep inherited and newly discovered questions. Every row is resolved with
evidence, accepted as an explicit residual, or deferred to a named owner/target.
Record missing acceptance evidence honestly; a successful sequence of activities
does not establish closure. A separately required human acceptance or external
prerequisite remains pending unless the effective authorization satisfies it.

Repair the plan. Phases defer plan repairs to this point: for every refuted
premise or open-questions row in which a phase record names a plan repair,
amend the canonical plan with provenance (the raising record's path, the date,
the prior wording retained), or disposition the row in the sweep as carried or
retired with its reason. A repair is a plan amendment and falls under the close
ruling; the close record cites the amended plan's SHA-256.

Write the next numbered milestone close record using the
[milestone record format](../process-phase/references/milestone-record-format.md).
Include phase
record references, exact exit-gate commands/results, artifact SHA-256s, review
scope/findings/dispositions, refuted premises, question sweep, residuals and
boundaries. Record the owner or delegated close ruling distinctly from tests and
review. Update milestone-local navigation with that record; preserve history.

Report the phase count completed, remaining blockers, close status, evidence and
PR. Distinguish local completion, recorded acceptance and merge/publication.
Stop at the named milestone; do not automatically start a successor.
