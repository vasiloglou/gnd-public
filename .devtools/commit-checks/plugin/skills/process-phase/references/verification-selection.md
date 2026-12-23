# Verification selection and inheritance

Before approving the spec, check each dependency in `dvt-premises` against
the matching authorized result in `dvt-observations` as described in
[the spec contract](spec-note-contract.md#existing-behavior-the-decision-needs).
Reuse a valid measurement. Leave unrelated assumptions out of the gate.
Keep tests for intended changes in the verification selection. A declared
probe grants no execution permission and cannot replace those tests.

## Installed verification

For the installed native commands, commit one `verification.json` per unit.
Use the tested commit for `head` and the committed approval file's SHA-256
for `approval_sha256` (the plan for close, the selection for a roadmap).
The following shows the field shapes. Substitute the observed results.

```json
{
  "head": "full tested commit", "approval_sha256": "SHA",
  "gates": [{"command": "pytest tests/test_reader.py", "exit": 0, "output": "verbatim summary"}],
  "slow": {"command": "pytest tests", "trigger": "separately selected CI", "reason": "phase checks the reader"},
  "refactoring": {"decision": "none needed", "reason": "Rationale from the changed code"},
  "round": 1
}
```

Include each selected command once with its final exit and nonempty output.
Collection flags (`--co`, `--collect-only`, `--collectonly`) cannot establish
a run. Quoting a flag or chaining commands does not change that rule.
Keep prior attempts in the record. Copy the approved cadence verbatim or
give the selected slow run's command, exit and output. An extra `note`
in `slow_gate` is commentary. For multiline output use a literal `|` block
with common indentation. Copy its text into JSON without the record's
indentation or final line break. Keep internal spacing. Record `executed`
or `none needed` with a reason. Carry deferred work into open questions.
The checker reads command strings as data. It checks recorded outcomes,
not the truth of a manually reported observation. Retain the actual logs.
Commit all tested inputs before preparing a clean diff review. Reconcile
project settings with the protected target first. If the review settings
file is absent, the installed defaults apply. Introducing that file on
the unit branch, changing it, deleting it or using an ignored override
blocks verification. Keep private data outside those settings.
After testing only the verification file and its new round can change.

Use the other harness and the configured read-only model and effort.
Check `review_tool.py status ROUND` for a legacy round. Ask for each
finding on a new line starting with its label, such as `F1.` or `F2:`.
Headings, list markers and bold labels are supported. References within
prose do not declare findings. Require a final verdict. A summary can repeat
it, but conflicting verdicts fail. Give each declared finding one disposition.
Record `No findings.` only for an approval without findings.

Keep every numbered round and close its ledger. A fixed finding needs a
repair commit strictly after that round's reviewed head, included in the
later tested revision. After a refusal, commit the repair, then the ledger
with the repair ID. Keep the old verification in place. Test the new head
and obtain the next authorized review against the original base. Commit the
new round with a replacement `verification.json` naming that head and round.
The brief still covers the old verification bytes. Standalone status may
report just that file as changed. The native gate checks both its original
digest and the replacement results. A product change, even a revert, needs
fresh verification. If another review lacks authorization, leave the unit
pending. Never add a private log to the commit. Move older logs outside Git.

For a required Full project panel,
retain the current gate seat answer as `review.md` and use
`panel-round.json` with `round_id`, `packet_sha256` and, for a diff,
`ref` naming the preserved reviewed ref. The installed gate reads the
coordinator. A single review cannot replace a required panel.

For selected capture, pipe a private JSON object with exactly `journal`
(absolute private location), `session` and `completed` from the driver's
entry check into `--usage-stdin`. Never put that object in argv, a log or
the repository. Keep the journal outside every worktree. Use the latest
completed observed implementation turn for the active binding. Retain
interruption gaps and re-verify affected work before retrying. An
attestation reports only the observation result for the unit.

For an unattended walk, the trusted supervisor supplies the latest verified proof to the attest operation. Recheck the native selection, exact reviewed revision and current gate results there. For ordinary milestone verification retain the measured completion and review evidence with the ordinary record.

### Live checks and public replay

Use `milestone attest` for a phase, `milestone attest-close` for close or
roadmap `complete` for a selected roadmap. At that boundary the installed
tool checks the checkout and target, checks the configured review status
or current panel result, verifies selected private driver evidence and runs
configured Python safety and reach gates. Close has its own review and
uses the earlier phases' retained observation results.

Later milestone `complete`, `close` and roadmap `evidence-check` compare
the public claim with the original Git revisions. They check the selection,
gate results, recorded policy, raw patch, rendered brief, answer, verdict,
ledger and repair history for the retained rounds. They reconstruct the
configured command or panel packet. They do not contact reviewers, read
private journals or coordinator state, or execute recorded commands. A
consistent public claim cannot authenticate an actual private observation,
reviewer identity, panel eligibility, gate execution or the origin of an
unsigned attestation. Retain the live result at the trusted boundary.

Use this reference when authoring a phase's verification contract and when
executing step 3. Its purpose is to make the repository health check
proportional to the phase without turning an old green result into evidence for
changed bytes.

Opt-in gates ([`architect-overrides.md`](architect-overrides.md)) are opt-in
here too. Do not add them as `run` or `cadence` merely because a source changed,
a phase or milestone ended, or an older plan prescribed a recurring run.
Only an explicit current owner request for a named subject and scope selects
one. Record the owner ruling as the amendment when an older plan clause would
otherwise mandate a run. This does not waive direct or affected-consumer tests;
earlier evidence continues to describe only its original bytes.

## Focused selection

Ordinary phase verification uses a reduced selection: the phase's direct tests
and focused downstream tests selected by changed behavior, under the project's
default test configuration, run with the project's test command
(`.devtools/project.md`). For example:

```bash
pytest tests/<phase-tests>.py tests/<affected-consumer-tests>.py
```

Do not override the default test configuration to bring excluded lanes — broad
evidence, census, historical or other special lanes the project sets apart —
into an ordinary gate.
If a necessary changed contract has only an excluded historical test, select
a bounded current-behavior successor and record the old claim as unavailable
on changed bytes. Explicitly requested special-lane work retains its own scope.
The owner or a separately configured CI job must explicitly select a full
default run, a broad-lane run or an exhaustive historical replay. Source
changes, phase completion, milestone completion and old plan defaults do not
select those runs; this supersedes automatic broad-run clauses in older plans.

For the owner's selected decisions, reconcile the actual diff with the spec.
Verify each applicable [standing duty](standing-rules.md) on current bytes,
including the first public action, selected reader and reuse evidence, and the
allow, refusal and bypass controls. For a modeled repair run the **Selected repairs**
command in `${CLAUDE_PLUGIN_ROOT}/skills/components/references/rules.md`. Retain
the command, exit, bindings, and independent expected and observed results.
Hold the affected change on a missing judgment or open blocker.

## Required selection ledger

Before the owner gate, the spec records one row per logical verification gate:

| Field | Required content |
|---|---|
| Obligation | The plan clause, phase criterion, changed contract, or downstream risk the gate discharges |
| Disposition | `run`, `inherit`, or `cadence` |
| Command or evidence | Exact command and expected exit for `run`; path, SHA-256, source identity, command, and result for `inherit`; named CI or milestone-close lane for `cadence` |
| Input boundary | Files, schemas, fixtures, configuration, toolchain, environment, and generated inputs whose change can affect the result |
| Justification | Why this gate and the other selected gates close the impact surface without an unlisted replay |
| Invalidation | The concrete changes that force reconsideration or execution of the gate |

An inherited or cadence row is not omitted work. It is an explicit statement of
what the phase is and is not claiming.

## Selection rules

1. **Run plan-mandated gates verbatim unless the owner amends them.** Record an
   explicit owner amendment at the original gate's site in the phase spec,
   marked as [`spec-note-contract.md`](spec-note-contract.md) requires of a
   change made in place after approval. If
   a mandated command is invalid, unavailable, or contradicts the phase,
   record a refuted premise and return to the owner gate. Do not silently
   substitute a narrower command.
2. **Run the phase's direct tests.** Every new or changed branch, refusal,
   serialization, public behavior, and regression finding needs a case capable
   of failing it.
3. **Close the impact surface.** Add focused tests for downstream consumers of
   changed production code, schemas, package data, build rules, shared helpers,
   fixtures, or generated artifacts. Test selection follows dependencies and
   contracts, not filename vintage.
4. **Record the selected gate, not an implicit full-suite replay.** On each
   edit, run the direct tests and affected consumers. A phase record's `gate`
   (or `gates`, when several were selected) names the exact selected command
   and its exit. Use the reduced
   selection above. A full default or broad-lane run requires
   explicit owner or separately configured CI selection. When impact cannot
   be bounded, report the missing assurance and the specific additional gate
   needed; do not automatically launch the broader lane. A phase that does not
   run the broad lane records `slow_cadence` with the command, trigger, and
   reason. If it runs the broad lane, it records `slow_gate` with its actual
   exit. Collection-only checks establish selection, never a run outcome.
5. **Review the claim before moving a test.** Runtime and age alone justify
   neither selection nor removal. Keep direct current-behavior checks in the
   ordinary lane. Reserve the broad lanes for exhaustive tracked-tree
   assertions, historical bytes, fixed-commit replays, and retained-output
   pins. A broad gate omitted from the phase must have a named `cadence`
   disposition, such as milestone close. If one of its tests covers an affected
   contract, include that relevant test in the phase's impact closure even
   when the remainder stays on its broader cadence. Delete or consolidate a
   redundant assertion only after identifying the surviving protective case.

For a changed structured Python reader, name the selected project-relative
file, reader and consumer in the ledger. Run the installed
`phase_tool.py reader-audit --source REL.py --reader NAME --consumer NAME --format json`
on those bytes. Retain the reported names and digest, and the line and reason
for a refusal. Pair the syntax check with a valid input and a mutation that
the reader must refuse. An empty or unsupported inspection leaves the
obligation open for the owner.


## Exhaustive historical replays — explicit request only

An exhaustive historical replay is outside the reduced phase selection. Changes
to its inputs invalidate old evidence; they do not automatically select the
replay. Run focused current-behavior controls from the reduced selection and
state the limits of their current-byte claim.

When a replay is expressly selected, run the whole of it: a refused digest, a
missing or extra job, a malformed observation or a changed mismatch set fails
that explicitly selected claim; do not silently substitute a subset. The
reduced current-behavior gate is a different, narrower claim. Run the replay in
isolation and record worker count, elapsed time, case count, command count and
exit separately.

## Inheritance and invalidation

`inherit` is admissible only when durable evidence identifies the exact prior
command, result, source or artifact identity, and every input in the declared
boundary. Confirm that none of those inputs changed. Cite the evidence by path
and SHA-256.

Never describe inherited evidence as a verdict over changed bytes. When a phase
changes an input to a prior gate, either run that gate, replace it with a
justified current-commit impact closure, or give it a cadence disposition that
makes clear it is not part of phase acceptance.

At minimum, reconsider the selection ledger when the phase changes:

- global test configuration, markers, collection rules, plugins, or shared
  fixtures;
- dependency locks, build backends, package manifests, generated-file rules, or
  supported runtime/toolchain identities;
- a public schema, common loader, shared evaluator, CLI dispatch, or other
  surface with consumers beyond the named phase tests;
- an input, classifier, normalizer, expected-answer source, or environment used
  by inherited evidence.

If those effects cannot be bounded, state the missing assurance and name the
additional gate for explicit selection. A convenient focused set is not evidence
of bounded impact by itself; uncertainty does not authorize a broad replay.

## Parallel execution

Independent gates may run concurrently only when their state is isolated. Use
separate clean checkouts, containers, or CI jobs for tests that can share fixed
paths, caches, ports, mutable environment variables, or load-sensitive timing.
Do not introduce a parallel test runner as a semantic change merely to make a
health check faster.

Keep each gate's exact command, exit, output, duration, and evidence separate.
Dependencies remain serial: a consumer gate cannot begin before the artifact it
consumes exists. Parallel scheduling does not merge unlike claims.

## Phase record

Copy the final selection ledger into the completion record. For every `run`,
record the actual command and exit verbatim. For every `inherit`, record the
evidence digest and the unchanged-input check. For every `cadence`, name the
lane that retains the test and state why it is outside this phase's acceptance
claim.
