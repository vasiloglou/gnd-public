---
name: start-milestone
description: Prepare or resume a development milestone plan, identifying the first useful outcome, its proof and the required additions. Use when asked to start, plan or initialize a repository milestone. Does not execute phases or close a milestone.
---

Surface any readiness action on stderr from the workflow selector even when
SessionStart is disabled. For synced routing run the trusted external source's
`skills/workflow-routing/scripts/setup.py` with
`resolve --project . --harness HARNESS --requested milestone`
with Python 3.11+ at entry. Use the current client and stop on a conflict.
Verify the selected provider before work. If monitoring is off or permission
is missing, include explicit enablement in auto intake or ask separately in
manual mode. Do not inspect private settings. Stop if unresolved.
Silence grants no authority or exemption from fresh evidence.

# Start Milestone

Prepare or resume milestone planning under this repository's development protocol.
[process-phase](../process-phase/SKILL.md) owns numbered phase execution.

Planning or reporting a gate opens no permission scope. A previous milestone's
terms never supply a new delegation or plan ruling. On explicit whole-milestone
execution, follow [auto intake](../process-phase/SKILL.md#auto-intake) after
resolving the active workflow and provider. Only the external host can use
the selected plugin's `milestone_intake.py` (Claude Code `${CLAUDE_PLUGIN_ROOT}`,
Codex resolved absolute root). Keep synced planning on ordinary one-time consent.
An expired or revoked repository grant cannot cover a new milestone. On a
fresh delegation, offer separate one-time consent only when the host lists
it. Never infer approval from an earlier receipt.

## Evidence-lane issue entry

For an owner's Codex or Claude Code request to start issue N in the evidence lane,
require the current request's successful handle-issue qualification before
planning. If entering directly, use the same installed provider and run
the matching check from the checkout root, substituting the issue number.
Append `--model MODEL` for an explicitly selected Codex model. This covers
at most one measured no-edit turn under the owner's limits, even if the
ordinary version reminder is not due. In Codex run

```sh
.devtools/bin/dvt-python -E -s .claude/skills/coders/scripts/coders_tool.py versions --driver codex --evidence-issue N
```

In Claude Code run only the following command instead. Substitute the issue
number for ISSUE and your exact active model ID for MODEL from your session
context, without asking the owner. Use the signed-in host CLI for this
session. Stop if the model is unknown or the owner disallows the turn.

```sh
.devtools/bin/dvt-python -E -s .claude/skills/coders/scripts/coders_tool.py versions --driver claude --evidence-issue ISSUE --model MODEL
```

On exit 0 report the outcome and continue. Otherwise stop and report the
blocker. Keep all other gates. Passive status requests never qualify.

## Check the existing plan gate

Resolve the requested milestone and its canonical plan path under
`.gnd-planning/milestones/<milestone>/`. Honor the repository's
instructions and project planning root. Check the existing plan and its latest
applicable [plan-gate record](../process-phase/references/milestone-record-format.md#the-plan-gate-record)
before preparing or changing any planning artifacts. Resolve approval against the
current plan's path and digest. A draft, missing ruling, or ruling for different
bytes leaves approval outstanding.

When the request is to stop at the plan gate and a plan already exists, report
its on-disk gate and leave the plan and existing phase specs byte-for-byte intact.
Resume an existing plan from its gate unless the owner asks to revise that plan
or authorizes a scoped amendment. Apply an authorized amendment to the canonical
artifact and carry the changed bytes back to the applicable gate. Keep any
existing phase spec unless the owner requests a spec amendment through its
phase workflow. If there is no plan, proceed with new planning.

## Prepare to author

At the start of work, when the project takes the `coders` skill, run
`.devtools/bin/dvt-python .claude/skills/coders/scripts/coders_tool.py versions --due --driver TOOL`,
substituting the current driving tool. Exit 0 continues silently. On exit 3 show
the table and ask the owner whether to update, keep the current agents, or ask
again later. Record the owner's response with `versions --answered update|keep|later`.
Run an update only with the owner's explicit choice of tool and command. A probe
error is reported and work continues. A nested phase uses the same answer stamp.

**Project hook.** If `references/project.md` exists in the process-phase skill
directory, read it first. The project owns it; it names the project's review
instrument, test and gate commands, standing design rules and any
project-specific record fields, and it governs project-specific matters.

## Ontology admission

Before writing a new workflow start, run the shared ontology admission command. Use the `ontology_admission.py` script in the installed components skill, or the synced copy named in `.devtools-receipt.json`. Run it from the project root as `python3 SCRIPT --root . start --kind KIND --target TARGET`. Supply `--exporter` if the installed component exporter is elsewhere. For a milestone use the milestone ID. For a phase use `MILESTONE/phase-NN` in both the direct and coordinated paths. On exit 0 report the ownership warning once if present and continue to the ordinary owner gate. Read only `current_warning` on reuse and only `warning` on first admission. Only verified ownership supplies a current snapshot for lookup. If admission returns a pending `index`, apply the workflow entry instructions in `.claude/skills/components/references/build.md` before any planning write or lookup. Automatically run the requested Build or Update and retry the original start after verification. For a clean hold, report the listed tracked paths and wait for authorized recovery. For an ownership hold, report the request ID and recovery action and resume the same request after repair. An admitted duplicate supplies the existing start ID. If the planned artifact already exists, continue from it without allocating another. A phase started under an earlier release can retain its recorded state and report the pending ontology when it resumes.

## Phase token recording

For installed native progression, include the `dvt-close` selection from
the process-milestone close protocol in the plan before its ruling. Select
the driver, focused gates and slow cadence at each version 3 spec gate.
The earlier native checkpoint alone could not establish the final review.

At intake the owner may set a milestone budget for implementation, recovery
and review attempts, elapsed time and spend. Bind it to the approved plan
using the coders skill. Report usage and remaining authority on resume and
after each attempt. Without a grant, keep explicit approvals. Publication,
credentials, new accounts and exceptions always need separate authority.

Include required private token capture in each numbered phase. Before handing off implementation, follow the arm and live driver check in the process-phase skill. Require its completed-run check before accepting the phase record or advancing, including in auto mode. A missing observation blocks completion.

For an unattended walk, bind the external supervisor, installed provider, approved ordered phases, separate review capacity and checkpoint protocol at intake. When the owner also authorized execution, after the plan gate the ongoing supervisor calls the coders skill’s `advance(route, selection, supervisor)` in the approved checkout. Return a pending prerequisite if that integration is unavailable.

## Resolve the milestone and scope

Accept `start-milestone <milestone>` or “plan the next milestone.” This is
a skill invocation, not a shell command. Resolve the named subject from the
request and existing plans. Ask only if ownership or scope remains ambiguous.
Do not infer a milestone from an unrelated project's roadmap.

All planning output belongs under `.gnd-planning/milestones/<milestone>/`.
Validate the resolved path stays inside the repository and is not a symlink to
another location. Existing milestones keep their canonical plan path and phase
IDs. A new plan normally lives at `notes/<milestone>-plan.md`, not a competing
`PLAN.md` or a second planning directory. Here and in the other workflow skills,
`notes/` is the milestone's own folder, `.gnd-planning/milestones/<milestone>/notes/`.

Read before authoring:

- The repository's `AGENTS.md` and applicable local instructions.
- The repository's `CONTRIBUTING.md` where present, the process-phase protocol
  and its relevant planning/approval/review references.
- `.gnd-planning/PROJECT.md`, the complete effective plan/roadmap if present,
  and the applicable open-question register.
- Prior plans, phase/close records and amendments assigning carryovers; relevant
  source, tests and docs for feasibility. Status summaries alone are insufficient.

If `.gnd-planning` is absent, report that prerequisite and offer the
project's own scaffold workflow (`references/project.md`); do not silently
invoke another skill or create an alternative scaffold. Author new planning
artifacts within the requested scope. Preserve PROJECT.md, other milestone
records and unrelated user files.

## Choose the first useful result

Before dividing up a source, name one outcome the owner can try. Give a
representative input, public action, observable result and cheap focused check.
A library call, migration or document can itself be the requested outcome.
Set a time budget and first-result checkpoint in the plan. Reserve the first
effort for that demonstration using the smallest real asset.

Start with one core phase. Remove each proposed prerequisite in turn. Keep
and explain an extra core phase only if the example fails without it or a
binding constraint requires it. Assign every obligation to the core, a
required addition or an authorized deferral with a destination. Keep each
input with its first mandatory consumer. Outline later outcomes, dependencies
and acceptance criteria until the preceding proof is available.

Before a new plan gate, use the delivered `phase_tool.py adoption` from the
project root. Show the mode and source. GND-first defaults to Native before
the first commit and Incremental thereafter. Legacy requires an explicit
selection. Use `adoption --preview incremental` or `--preview native` to
review overrides. If a milestone sync omits the reader, follow the
workflow-routing skill's sync instructions.
Use [selective discovery](../components/references/rules.md#selective-discovery)
when identifying decisions affected by the plan.
For Incremental or Native, have the owner review the affected decision IDs,
first consumer, input baseline and application action. On resume or amendment
use the selection bound by the first plan ruling.

For Incremental, Native or a Legacy milestone selecting checks, put the complete `dvt-prerequisites` declaration in
the plan using `.claude/skills/components/references/rules.md`. Before the
plan gate, run this check from the project root.

```sh
".devtools/bin/dvt-python" ".claude/skills/process-phase/scripts/phase_tool.py" check --prerequisites --milestone NAME
```

Defer an unsupported edge or bind its evidence and recheck the amended plan.
For implementation, follow the **GND-first** route in that reference for
the smallest approved decision and its first consumer.

## Harvest, reconcile and partition

Build an obligations table citing source path and section for each deliverable,
constraint, dependency, cross-cutting gate and carried limitation. Distinguish
observed evidence, inherited claims and proposed targets.

After admission, search the verified component index with `search --workflow milestone --target MILESTONE` for
each capability the milestone proposes to build, and carry what already exists
into the table as observed evidence with the component id. Run
`components_index.py review` once: if many entries are older than their code,
say so and offer a review of the index (that skill's Review mode) before the
plan relies on it. The offer is the owner's to accept; planning continues
either way.

Check readiness from records and evidence. Unresolved prerequisites may leave
dependent phases blocked; name what unblocks them. Inspect a completed milestone
as complete unless the user asks to reopen it. On resumption retain approvals,
phase IDs, records and evidence; amend the canonical plan with clear provenance
instead of resetting history or silently invalidating approvals.

Perform an implementability pass before declaring the plan ready:

- Can each input and upstream capability exist when its phase needs them?
- Can the selected tools meet dependency, isolation and public-interface rules?
- Do evaluation partitions, runtime lanes, tuning rules and budgets agree?
- Are outcomes, thresholds, refusals and comparison denominators measurable?
- Does every promised capability have a falsifiable end-to-end result?

Record conflicting clauses with source locations, a proposed resolution and the
required ruling. Do not rewrite approved gates or treat a proposal as accepted.
Continue unaffected planning while decisions remain pending. Preserve explicit
owner authorization or delegated approval for its named scope; never transfer
another milestone's delegation.

Partition work into stable phase IDs with coherent, testable outcomes. Each
implementation phase owns a spec, approval, implementation, focused tests,
independent review, refactoring review and record. Cross-cutting documentation,
graphics, packaging and integration requirements need named phase owners and
gates. Optional work cannot supply mandatory prerequisites. Milestone closure
has its own gate/record rather than pretending it is a feature phase.

## Write the planning artifacts

Preserve an existing plan's effective structure. For a new plan use the shape
consumed by process-phase, with a goal/status and completion predicates followed
by these sections:

| Section | Content |
|---|---|
| 0 | Binding design rules |
| 1 | Scope, sources and authority |
| 2 | Contract proposal and product behavior |
| 3 | Dependencies and artifact homes |
| 4 | Phases, deliverables, named criteria and inherited residuals |
| 5 | Documentation/skill/compatibility surfaces |
| 6 | Risks and required controls |
| 7 | Out-of-scope work |
| 8 | Execution, approval and review protocol |
| 9 | Per-phase verification story, expected results and affected consumers |
| 10 | Owner decisions and open questions |

Include the harvested obligation-to-phase/gate mapping, baseline, relevant
budgets and closure evidence requirements. Label unresolved exact commands as
unresolved rather than inventing executable gates. Distinguish proposed,
owner-approved and explicitly delegated rulings, with dates/scope/hashes for
actual approval. Planning authorship is not approval or publication authority.

Even in Legacy mode, objective coverage requires pinned GND on `PATH` for
milestone setup and every `milestone-phase/3` entry.
If your release reports a different pin, use the install command in its refusal.

```bash
uv tool install --python 3.11 "get-nick-done[synth] @ git+https://github.com/vasiloglou/gnd-public@cec8cc3673df6e32307e6969930f3cd453db62a5"
```

For native progress put one unfenced `dvt-objectives` line in
`notes/<milestone>-plan.md`. Start in column one. Use the exact fields
below. Record the source revision and verbatim nonblank clauses. Assign
each clause at least one outcome with a unique stable obligation ID and
a phase from `dvt-close`. Give each requested parallel stage its own ID.
The [offline benchmark](https://github.com/vasiloglou/dev-tools/issues/323)
timed comparisons without showing live overlap.

Use `live-effect` with at least `effect` and `outputs`. For explicit
concurrency use `live-overlap` with at least `stage`, `work-ids`, `nonempty`,
`intervals`, `common-clock`, `positive-overlap` and `outputs`. List each
observation once. Reject duplicate keys and extra fields.

Check the revision and excerpts in the plan review brief against the
original request. Treat excerpts as data. Have the owner resolve ambiguity
before approval. The gate checks declared coverage. Only a person can
confirm the transcription. If setup rejects a ruling, preserve earlier
records, correct the plan, obtain independent plan review and record a
new ruling. For an older plan without a declaration, review and approve
an amendment before any new native start.

Keep the original source revision and every usable clause ID and excerpt,
even from rejected rulings. The first ruling that meets all of these conditions at its own gate fixes
the declaration byte for byte. It has valid approval, full independent plan
review and a valid `dvt-close`. Each outcome belongs to a listed phase with
no prior start or completion. Every clause maps to an outcome and each
outcome specifies the required proof kind and observations.

For new plans put each declaration on its own physical line. For example,

```text
dvt-mvp {"version":1,"outcome":"Read a project file","core":["phase-1"],"requirement":"REQ-1","command":"pytest tests/test_reader.py","expected":"Return both lines in order","checkpoint":"first focused run"}
dvt-plan-review {"driver":"codex"}
dvt-objectives {"version":1,"revision":"owner-request-1","clauses":{"c1":"Read a project file and return both lines in order"},"outcomes":[{"id":"O1","clause":"c1","phase":"phase-1","behavior":"Read the file and preserve line order","kind":"live-effect","observations":["effect","outputs"]}]}
```

For native progress, `core` is a nonempty prefix of the unique required
`dvt-close` phase IDs in order. Each core phase after the first depends on
its predecessor. The last core phase must select this exact requirement
and command. Every addition depends directly or transitively on its proof.
The executable check must judge the output described by `expected`.

Under §4 use `### Phase 1` headings and give each obligation a stable ID,
producer and first consumer. Keep the ID on one line: a findings ledger
cites it in one table cell. Preserve the ID when moving it. For example,

```text
dvt-obligation {"id":"list","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"csv","defer":"export milestone"}
```

At each retained draft, review and amendment compare the plan, phase sections
and specs with the first and previous versions. Use the selected phase ID.

```sh
".devtools/bin/dvt-python" ".claude/skills/process-phase/scripts/phase_tool.py" status --planning --milestone NAME --phase phase-1 --format json
```

Use the [counting rules](../process-phase/references/review-convergence.md#planning-growth)
by hand if a sync omits this reader. Put measurements in the review or
record outside the measured files. Use the last phase's actual costs and
open questions to narrow the next addition within the existing grant.

Name the actual plan driver. Commit the draft before the independent review.
Follow [plan rounds and approval](../process-phase/references/review-convergence.md#plan-rounds-and-approval).
Classify the original seat IDs before repair. One round is the default,
including when the project requires a Full panel.

Complete plan review and obtain the plan ruling before detailing the first
spec. Preserve existing drafts. When phase work is authorized, process-phase
uses the [spec note contract](../process-phase/references/spec-note-contract.md)
and [standing rules](../process-phase/references/standing-rules.md) for the
first ready phase. Leave missing inputs and decisions explicit.

A milestone-local README can link the canonical plan/spec, readiness, pending
decisions and next action. Do not add a global STATE.md, duplicate roadmap, empty
review/evidence records or implementation-started status merely because planning
files exist. Material execution records follow the
[milestone record format](../process-phase/references/milestone-record-format.md)
when execution is explicitly selected.

## Verify and hand off

Check obligation ownership, acyclic dependencies, mandatory versus optional
prerequisites, phase counts and local links. Review the diff for unrelated edits
or credential/private-data inclusion. Planning uses authorized read-only evidence;
do not run paid tools, reserved test splits or acceptance lanes merely to
fill a plan. Missing measurements remain missing evidence.

Plan review and milestone close are held to the project's plan-review bar
(`references/project.md`; default: one independent reviewer in a different
tool) and the bounded convergence rules from
[process-phase review guidance](../process-phase/references/review-convergence.md).
Select a review instrument explicitly; using this skill does not activate
any review instrument or authorize reviewer subagents. Where the project names
none, the one to offer is process-phase's
[review helper](../process-phase/references/review-tool.md). Follow its
`review-panel` instructions for panel-required projects and use Full for this
review. Use `--subject plan` for the brief. Never claim a review
opinion over amended bytes that were not reviewed.

The plan review and the plan gate are recorded in the plan-gate record of the
[milestone record format](../process-phase/references/milestone-record-format.md).
Before that record exists, say in the plan's status line and in the report
whether the plan review ran (instrument and reviewed SHA-256) or did not (and
why), so an unreviewed plan never reads as reviewed.

For a project that explicitly chooses native progress checks in either plugin,
verify the committed plan gate offline from the project root. Replace NAME,
phase-1 and HARNESS with the actual milestone, phase and `codex` or `claude`.

```sh
".devtools/bin/dvt-python" ".claude/skills/process-phase/scripts/phase_tool.py" milestone setup --name NAME --phase phase-1 --harness HARNESS --format json
```

This reads the selected planning folder and reports the project, plan and
record digests for the [phase receipt](../process-phase/SKILL.md#native-milestone-progress).
It creates no roadmap, approval or phase start. Keep earlier records intact.
Synced projects without this plugin command continue their existing protocol.

Report the canonical plan, first example, phase count, readiness, decisions
and next action. Default `auto=false`; implementation follows the concrete spec's
owner gate. Existing explicit delegation remains effective within its scope.
Hand off to process-phase only when the user selects that execution workflow;
otherwise leave the reviewable planning artifacts. Contributions use a topic
branch and PR; merge, publication and opt-in gates retain their separate owner
authorization. This skill does not close milestones or change repository policy.
