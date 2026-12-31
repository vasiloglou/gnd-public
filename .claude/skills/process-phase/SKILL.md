---
name: process-phase
description: Executes one phase of a milestone plan under that milestone's own protocol -- harvest obligations, author the spec and record its owner or delegated gate, implement and verify, review the diff and refactoring, then record and commit. Use for requests to run, process, execute, specify, review, or close a numbered or multi-part phase, and for deciding whether another review round is warranted. It accepts auto=true for explicitly delegated approval, otherwise stops at owner gates, writes no code before recorded spec approval, and treats findings as unproved until reproduced. Opt-in gates run only on explicit owner request; earlier evidence remains tied to its original bytes. Not for authoring the milestone plan, work owned by a project's own workflow skills, or the milestone-close record.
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

In a project with committed `.devtools/governed-completion.json`, leave planning available. Before editing on each prompt, including hand-off, arm and check the driver as below and run the commit-checks skill's `governed.py enter`. For native start, resume, amend and wave entry also pass `--usage-stdin` with the private journal and session. The trusted launcher must supply `DVT_CURRENT_TURN` independently of the journal. Refuse a missing binding. After measured stop, run native attest with the same binding and completed run. Prepare the numbered record, run `governed.py attest --record PATH` with the full scope, then include completion.json in the record commit. Replay the public proof before reporting completion. Procedural projects follow the same entry and record checks using the approved procedural format in commit-checks.

For an authorized routine, reversible edit outside a phase, use the project's
[fast lane](references/milestone-record-format.md#when-a-record-is-due--the-two-lanes)
when allowed. Make the edit and run focused checks without starting a phase.
Governed entry still applies. Keep requested and active phases under their existing gates.

For an explicit plugin upgrade, finish in-flight commands on their original
release. At the next compatible boundary use the selected root for the launcher,
instructions and phase tool. Pass `--expect-plugin PROVIDER@VERSION` before
`milestone`, including on resume. Confirm a real status or work command
returns `ok: true` and the requested `plugin` before reporting activation.
Keep embedded project verifiers pinned and report any compatibility hold.

## Native milestone progress

Roadmap status reads STATE.md. For offline checks of a native milestone in
either plugin, use the explicit command below only when the project adopts it.
The existing protocol below still applies, including in sync-only projects.
Run at the project root. Substitute the installed plugin root in Codex or
use Claude Code's plugin root, and replace HARNESS with `codex` or `claude`.

```sh
".devtools/bin/dvt-python" ".claude/skills/process-phase/scripts/phase_tool.py" milestone status --name NAME --phase phase-1 --harness HARNESS --format json
```

Use a full Git history with one root commit. Use the project's configured
`planning_dir` and a local topic branch with its base present locally. Use the
canonical plan and spec paths. After the plan gate commit, replace `status`
with `setup` for a read-only plan check. Copy its identity and digests into
`notes/phase-N-approval.json` **only at an authorized spec ruling**. For prior
notes, have the owner explicitly adopt the exact bytes under the current gates.
Keep the old evidence. Leave already recorded or incompatible units on their
original protocol. Never infer a ruling from prose or convert automatically.

For a new plan bind the [first example](../start-milestone/SKILL.md#choose-the-first-useful-result)
with `dvt-mvp` alongside `dvt-close`. Cite the preceding core record in
`dependencies` for each successive core phase. Map the terminal requirement
to the exact focused command. Later phases need the verified terminal
record directly or through completed dependencies.

If the plan selected `dvt-prerequisites`, check the bound edges before
detailing an addition with `phase_tool.py check --prerequisites --milestone NAME`.
Resolve any refusal against the approved plan and check the current core proof
and spec approval before entry.

Follow [plan rounds and approval](references/review-convergence.md#plan-rounds-and-approval)
for `dvt-plan-review`. Verify the retained round and any `dvt-plan-delta`
before proceeding. Preserve review history through resume and amendments.

For an existing native plan only the owner can pin the last
pre-upgrade commit once in `.gnd-planning/PROJECT.md`. Commit
one line `dvt-legacy-base {"commit":"<full Git commit ID>"}` alone as the
project change. Keep the original pin and history. Report `legacy` for
unchanged unmarked plan and ruling pairs at that ancestor. A pair that
already declared the MVP can still predate plan review. Report
`legacy_plan_review` for either exception. An old receipt permits
only the pin addition. New approvals bind the current project exactly.
Use the current contract for amendments. Replay old records at their own
revisions. Never strip a declaration or rewrite an approval to qualify.

### Bind the planned proof

Even in Legacy mode, objective coverage requires pinned GND on `PATH` for
milestone setup and every `milestone-phase/3` entry.
If your release reports a different pin, use the install command in its refusal.

```bash
uv tool install --python 3.11 "get-nick-done[synth] @ git+https://github.com/vasiloglou/gnd-public@cec8cc3673df6e32307e6969930f3cd453db62a5"
```

If setup rejected an invalid declaration, correct the plan and obtain a
new independently reviewed plan ruling before entry. Preserve the first
valid approved declaration byte for byte and leave earlier records intact.

Require independent plan review comparing the clauses to the original
source for both manual and delegated milestone rulings. Never infer a
change of owner intent from intake, a review exception or a residual.
For an explicit change, have the owner rule separately on each affected
outcome. Before the amended plan ruling commit a unique `DEC-NNN` row for
each in the planning root's `DECISIONS.md`. Replace OLD and NEW with the
successive whole plan SHA-256 digests. Copy exact behavior text, using
`absent` before an addition or `removed` after a deletion.

`| DEC-009 | 2026-12-30 | objective-change O1 OLD NEW | old: Read the file and preserve line order -> new: Read only the first line | owner approved |`

Retain every ruling unchanged. Require fresh approval and current proof
and results for all remaining and revised outcomes. In whole-milestone
auto intake cover missing permissions once, including retries and every
plan, phase and independent close review. Within the grant and budget,
keep a failed gate pending, repair the gap, reverify and repeat required
reviews on the corrected revision. Continue through verified close
without another owner prompt or wait.

Before personal or delegated approval compare the spec with the approved
`dvt-objectives` and the original excerpts. Put one unfenced `dvt-proof`
line in `notes/phase-N-spec.md` at column one. Use exactly these fields.
Include one row per assigned outcome and no others. Repeat its ID, phase,
kind and all observations in any order without duplicates. Put the exact
command on its own line too. For the reader example exercise a real file
and assert both lines in order.

```text
dvt-proof {"version":2,"rows":[{"id":"O1","phase":"phase-1","kind":"live-effect","path":"src/reader.py","entry":"read_lines","requirement":"REQ-1","command":"pytest tests/test_reader.py","observations":["effect","outputs"]}]}
pytest tests/test_reader.py
```

Include the repository-relative implementation path in `paths` even if
the file is planned. Map the outcome ID to the requirement in `obligations`
and the requirement to the exact command in `requirements`. A dry run
cannot demonstrate a live effect. For each `live-overlap` stage require
two distinct nonempty work items, start and finish times on one clock,
positive overlap and checked outputs.

In [#323](https://github.com/vasiloglou/dev-tools/issues/323) simulated
comparisons labeled live could satisfy the timer. Set `entry` to the qualified
name of the Python function in `path` that does the requested work. Never
choose a wrapper that takes the operation as an argument because it can
also run a substitute.

Report the outcome and missing proof before approval.
This check establishes planned assertions only. Execution remains unproven.

Use exactly these fields, replacing example values with the approved inputs.
For `objectives_sha256` and `proof_sha256` hash the respective UTF-8
declaration line including its label and spaces, excluding the line ending.
Use lowercase SHA-256 throughout. For file digests use the committed blob bytes
when Git checks out LF as CRLF. The check allows that exact text expansion
under the checkout settings. It does not run clean or smudge filters or
normalize other edits. Commit the receipt with or after its inputs and
before starting.

```json
{
  "format": "milestone-phase/3", "project": "root Git commit", "project_sha256": "PROJECT.md SHA",
  "objectives_sha256": "dvt-objectives line SHA", "proof_sha256": "dvt-proof line SHA",
  "planning_dir": ".planning", "milestone": "reader", "phase": "phase-1",
  "branch": "topic/reader", "base_branch": "main", "paths": ["src/reader.py"],
  "plan_record": "001-plan.md", "plan_record_sha256": "record SHA", "plan_sha256": "plan SHA",
  "spec_sha256": "spec SHA", "ruling_sha256": "phase-1-ruling.md SHA",
  "decision": "owner approved", "delegation_sha256": null, "hook_exception": null,
  "previous": null, "dependencies": {}, "obligations": {"O1": ["REQ-1"]},
  "requirements": {"REQ-1": "pytest tests/test_reader.py"},
  "verification": {"driver":"codex","slow":{"command":"pytest tests","trigger":"separately selected CI","reason":"phase checks the reader"}}
}
```

### Verified completion in an installed plugin

For changes to public pipeline behavior, require the driver handoff check in
the approved phase spec and verification requirements. Follow
`.claude/skills/process-phase/references/verify.md` under Driver handoff.
Check changes to defaults, decision waits, recovery, dependent work and
external effects. Block completion on missing or failed coverage even if
reachability succeeds. Reuse existing focused results.

The earlier checkpoint proved approval and progress but could reach a record
without checking the final review or observed driver turn. New native starts
require version 3. Replay committed version 1 and 2 starts and records on
their original protocol. An old approval alone cannot start work. If the plan lacks objectives, obtain a reviewed plan amendment first.
Keep the original source revision and every usable clause ID and excerpt, even from rejected rulings. The first ruling that meets all of these conditions at its own gate fixes the declaration byte for byte. It has valid approval, full independent plan review and a valid `dvt-close`. Each outcome belongs to a listed phase with no prior start or completion. Every clause maps to an outcome and each outcome specifies the required proof kind and observations.
Renew a pending spec approval under version 3 and cite the previous receipt.
Add one line to the spec matching the receipt exactly.

```text
dvt-verification {"driver":"codex","slow":{"command":"pytest tests","trigger":"separately selected CI","reason":"phase checks the reader"}}
```

Use the actual driver. Keep the focused selection ledger and list each run
in `requirements`. For a separately selected slow run keep just `command`
in `slow`. This declaration grants no permission to run it. Retain the
selection across amendments. Commit any numbered SAFETY and REACH start
files under `notes/` with the checkpoint. Keep their original Git refs.

Before running checks and on resume, follow
[verification during repairs](references/verification-selection.md#verification-during-repairs).
Carry the phase budget and convergence stop across rounds. For a single
reviewer ask for unique `F1: description` labels and run
`review_tool.py status ROUND --finding-ids` before starting repairs or
repeating the installed matrix.

1. Commit the tested work, including selected locks and wave evidence.
   For assigned outcomes run `observe` as described below before writing
   review files. Save the reply outside the checkout. On this clean revision,
   use the installed review helper's
   `brief notes/reviews/phase-N-r1 --subject phase --base BASE --file SPEC --question QUESTION`
   with repository-relative paths including the milestone folder, the full
   `review_base` from status and the approved spec. Obtain the independently
   authorized review. Keep the brief, patch, answer and completed ledger.
2. For assigned v3 outcomes, [record objective results](https://vasiloglou.github.io/dev-tools/milestone.html#objective-results) in `evidence/phase-N/objective-results.json`. Bind each live stage or effect to the clean reviewed commit. Retain actual output for independent comparison.
   Renew active version 1 proofs with version 2 before collecting evidence.
   Completed version 1 history replays under its original protocol.
   On the clean tested commit, run
   `phase_tool.py observe --phase NN [--milestone NAME] [--timeout SECONDS]`
   with `--milestone NAME`. Only `observe` runs the approved objective commands.
   Check `ok`. Write `objective-results.json` version 2 as one UTF-8 JSON object.
   Set `version` to 2, `witness` to the entire unchanged `data` object and
   `head` to its tested commit. Set `objectives_sha256` to the digest of the
   exact approved `dvt-objectives` line including the label, without its line
   ending. Use lowercase SHA-256 hex for all digests. In the `rows` array include
   one object per outcome assigned to this phase.

   Copy only `id`, `phase`, `kind`, `path` and `command` from each approved
   proof row. Add `stage` equal to `id`, `mode` set to `"live"` for real work,
   integer `exit` 0 for a successful command, `implementation_sha256` of the
   Git blob bytes at `head` for `path` and an `items` array. Give each item a
   distinct `work` ID, `input_sha256` for nonempty input, `expected_sha256`,
   `output_sha256`, `clock` set to `"monotonic_ns"` and integer `start` and
   `finish` enclosing a distinct completed call to the approved entry.
   Check nonempty output against independently expected bytes. Omit extra fields.

   For `live-effect` use one item and add `readback_sha256` from the actual
   effect. It must match both output and expected digests. For `live-overlap`
   use at least two distinct nonempty inputs. The latest witnessed start must
   precede the earliest witnessed finish. Only for a serial dependency allowed
   by the request and marked `dependency-allowed` in both declarations, use
   exactly two items and add a row `constraint` with `reason`, `producer` and
   `consumer`. Name both by work ID. The producer call must finish by the
   consumer's start and its output digest must match the consumer's input digest.

   A committed witness can be edited by hand. A stub inside the entry still
   counts as a call. Code that forges the entry's file path and qualified name
   also counts. Only the outermost call to the same entry on a stack counts.
   If the entry starts a worker that calls it again, both calls count.

   The reporter sets each item's time window. A real call elsewhere in the
   same command can fall inside that window and back a simulated item.
   Give each objective command only the work it proves.
   The independent reviewer checks the entry, item windows, inputs, outputs
   and readback. They verify that the command runs only the claimed work.
   They can repeat `observe` on the clean tested commit.
   Commit `evidence/phase-N/verification.json`, the final round and any required report together. Follow the [verification contract](references/verification-selection.md#installed-verification). For active v3 work run `phase_tool.py check --objective-evidence --phase NN --milestone NAME` before attestation. Keep missing outcomes pending.
   After the measured driver stops, run the same milestone command with
   `attest --expect TOKEN --usage-stdin` and fresh status. Supply the private
   check on stdin. Use `--safety-python PYTHON` for the project interpreter
   when needed. This reads existing observations and runs configured safety
   and reach checks. It never starts capture, buys a run or launches a reviewer.
3. Cite every returned evidence path, the attestation and ordinary phase
   artifacts. Copy the gate outputs and refactoring rationale into the
   record. Commit **only** the new numbered record and
   `evidence/phase-N/attestation.json` together on that exact parent.
   Run `complete`. A later status or dependency check replays the public
   evidence without the journal. Inspect an interrupted write before retrying.
   Changed inputs need new evidence and any required new authorization.
   For a manual implementation in a checkout previously armed for automatic reporting, wait for all final checks, native or governed attestation and record acceptance. If a roadmap worker needs the private proof, let the worker consume it first. Then run `usage_capture.py restore --repo DIR --journal FILE --milestone NAME --phase phase-N --harness HARNESS --session SESSION_ID --completed RUN_ID` with the final check’s identity and run ID. Stop on failed or stale proof. Never call restore on a controller journal.
   Finalize from a terminal outside hooked prompts after all administrative turns stop. Never release with an open implementation turn. In legacy work, start no new prompt after the measured driver stops. In governed work, completed unadmitted administrative prompts preserve the accepted admission and still count as manual implementation rows. A later admission, failure or interruption blocks release with the old proof. Measure reviews in a separate review journal. Never toggle roles in the implementation journal.
   If a client exits without a stop, pause new prompts. Use `usage_capture.py check --runs` with the lost turn's original milestone, phase, harness and session. This read-only lookup includes older open implementation turns after a change of phase in the same opted-in worktree. `check` never edits the journal. `restore --abandon-open` writes an interruption. Wait for any live driver. Only after the owner confirms that the named turn was abandoned, run `usage_capture.py restore --repo DIR --journal FILE --milestone NAME --phase phase-N --harness HARNESS --session SESSION_ID --abandon-open RUN_ID` from a terminal. Use the lost turn's identity and the opted-in manual journal. This records an interruption and leaves the assignment in place. Never use this on controller state. Retry normal restoration with valid final proof. If the interrupted turn invalidated that proof, repeat verification in a fresh measured turn first. Re-arming cannot certify completion.

**Decisions.** A refusal can mention the right hash or quote `auto=true`.
Keep the normal dated ruling and authorization evidence. End
`notes/phase-N-ruling.md` with one unindented line of this form, using the
exact values from this unit. Then hash the whole note for `ruling_sha256`.

```text
dvt-decision {"project":"root Git commit","planning_dir":".planning","milestone":"reader","phase":"phase-1","scope":"spec","plan_sha256":"plan SHA","spec_sha256":"spec SHA","decision":"owner approved","delegation_sha256":null,"hook_exception":null}
```

For a delegated spec, first end the authorized `notes/auto-intake.md` entry
with the same line through `spec_sha256`, followed by
`,"decision":"owner delegated (auto=true)"}`. This must be the final line
of the note at the ruling. Use `delegated (auto=true) approved` and the
whole intake's SHA in `decision` and `delegation_sha256` of both the ruling
and receipt. For a delegated **plan** gate, use the intake line with
`"scope":"plan"`, omitting `phase` and `spec_sha256` at the plan record commit.
Each object has exactly the named keys. Keep the existing intake and guard
conventions. Check the owner's actual instruction, scope and revocation on
every resume. These lines record existing decisions and grant no consent.
Only an explicit phase-scoped owner exception to the missing commit hook
permits `"hook_exception": "owner approved"` in the ruling and receipt.

Adopt earlier prose only with explicit authorization for the exact unit and
bytes. Preserve it, append the new decision and commit the first receipt
before starting. Never backdate decisions or replace recorded evidence.
Changed active inputs, including a later intake entry, need a fresh ruling.
Map each prerequisite phase ID to its verified native phase record SHA. List
literal project-relative paths. Brackets and question marks in evidence names
are literal on filesystems that allow them. Keep the planning directory free
of glob characters and colons. Map all harvested obligations to requirements and each
requirement to an exact command on its own line in the spec, for example
inside a shell code fence. Omit prompts, bullets and line continuations.
Only surrounding spaces and tabs on that line are ignored. Include IDs
as alphanumeric words, optionally joined by hyphens, periods or underscores.
The check reads these strings as data. Audit completeness against the plan.

`check` validates the binding and coverage. `branch` checks local ownership.
For `start`, `pause`, `resume` or `amend`, append `--expect TOKEN` from fresh
`status`. Each writes `notes/phase-N-progress.json` in the planning tree.
Commit it and any configured start anchors on that head. After interruption, check the diff
against the last returned checkpoint digest before committing. If that result
was lost, inspect the pending change before restoring and retrying.
If a first write left two names for one file, stop writers. Verify the named
`.progress-*` sibling is untracked, both names are regular files with the
same device and inode, and the link count is exactly two. Preserve the
checkpoint. Unlink only that verified temporary name and rerun `status`.
If anything differs, stop and investigate. Never delete by wildcard.
For an approved amendment, cite the prior receipt SHA in `previous`, retain
all mappings and paths, renew the ruling and use a new numbered plan gate if
the plan changed. Recheck affected evidence. A token grants no authority.

After verification and the record commit, `complete` checks the numbered
record without writing. Cite the spec, receipt, committed active checkpoint
and fresh output under `evidence/phase-N/` by path and SHA. Retain new output
after the start or amendment checkpoint commit. Use the
[phase record](references/review-and-record.md) with a single `gate` or
ordered `gates`, each with command, numeric exit and output. Keep earlier
red attempts. The last exit of **each exact selected command** must be zero.
Include exactly one `slow_gate` with its own successful run and output or
`slow_cadence` with command, trigger and reason. Neither can stand in for
missing focused evidence. Use two-space block indentation, plain,
single-quoted or JSON-quoted strings, and scalar project fields. Notes and
output also accept indented blocks. Quote values containing a colon followed
by a space or a comment marker. Fence verbatim headings. Flow collections,
aliases, duplicate keys, multiple records for one phase and external-only
evidence cannot establish completion here.

**History.** Keep each receipt, checkpoint and record commit intact. Merging
the phase branch preserves the proof. For completed units, including every
prerequisite, the check replays the original approvals and checkpoint
sequence at the record commit and verifies retained evidence in the current
checkout. Keep the original intake intact and append later entries. A later
approved plan or project edit leaves completed receipts alone. Use the latest
plan gate for new units. Use `branch` and transitions
only on the approved branch.

For a squash, retain the original branch history under a durable Git ref.
If it is missing locally, restore that history from a trusted copy. After
verifying the match, commit `notes/phase-N-origin.json` with these fields.

```json
{
  "format": "milestone-origin/1", "project": "root Git commit",
  "planning_dir": ".planning", "milestone": "reader", "phase": "phase-1",
  "revision": "full original record commit ID", "record_sha256": "numbered record SHA"
}
```

The original commit must introduce the same record in this project after
the active checkpoint. The squash must preserve its evidence and approval
inputs exactly. A pin alone proves nothing. If the original history is lost,
leave the unit on its original protocol. Never reconstruct a checkpoint.
Keep the independent review, capture and close requirements in force.

### Optional locked acceptance

Roadmap phase numbers repeat across milestones. When the owner selects this
gate in either installed plugin, use the native unit above and the
protocol in the `phase-tests` skill. Keep all other gates.
Without explicit selection, omit both the spec declaration and the receipt
field. Older approvals and records continue unchanged.

Before the spec ruling, include one unindented line like this. Copy its
JSON object exactly to the additional `acceptance` field of the approval.
Keep the marker and JSON on that line. Bullets, blockquotes, inline code
and duplicate declarations make the selection ambiguous and are refused.
Ordinary prose about the option leaves the gate unchanged.

```text
dvt-acceptance {"base":"full Git merge base ID","acceptance_dir":"tests/acceptance","golden_dir":"tests/golden","cases":{"tests/acceptance/milestones/reader/phase-1/test_reader.py::test_total":{"requirement":"REQ-1","red":"wrong total"}},"fixtures":["tests/data/reader"],"goldens":["tests/golden/total.txt"]}
```

Use the full merge base of the registered local base branch and topic at
start. Keep the base available. Match both roots to the phase settings.
Each node names an approved requirement. Use the expected first line of
the call failure described in phase-tests, or JSON null for a guard. At least one case must
fail as planned. Include every implementation input in the approval's
`paths`. Keep external helpers and data in `fixtures`, listing a directory
to freeze all its members. Declare each golden the unit consumes. Every
changed golden since the base must be declared by this unit or another
approved unit sharing the topic, base and golden directory. Declare shared
goldens in each consumer. Changing a shared locked input requires fresh
evidence and a human re-lock for each affected active unit. Use literal
project-relative paths and separate ordinary directories. Commit all selected
inputs, including ignored sources. Untracked bytecode files under
`__pycache__` stay outside the run.

After committing `start`, follow the phase-tests instructions for `red`,
`lock`, `check-lock`, `green` and `verify`. A replacement requires a new
human decision and DEC even under delegation. In addition to the usual
phase output, cite all four committed notes by path and digest in the
numbered record, namely `phase-N-red.json`, `phase-N-tests.md`,
`phase-N-testlock.json` and `phase-N-green.json`. Completion and dependency
checks validate the observed pytest reports at the recorded revision. Preserve
the unit's test directory, all cited evidence and decisions, including the
history of earlier locks. Later shared settings, fixtures, goldens and product
changes leave that historical claim intact. Only with separate authorization
to execute both trusted snapshots may you add `--run-pytest` to `verify` or
`complete` for a fresh replay of this unit. See phase-tests for runner limits.

## Supervise selected execution waves

The roadmap wave commands read numbered plans. In either installation, use
the native progress command above for NAME/phase-N. Leave execution unselected
unless the owner chooses it. At the spec gate add exactly one literal line
like this and copy its object into `execution` in the approval. Use real
values and a fresh ruling. Never infer a grant from an installed tool.

```text
dvt-execution {"base":"full merge base ID","waves":[[{"id":"reader","role":"phase-implementer","coder":"codex/model","account":"default","requirements":["REQ-1"],"paths":["src/reader.py"],"max_added":40,"search":"decision-id"}]]}
```

The outer array runs in order starting at wave 1. Group independent tracks
in one inner array, each with a unique ID, exact approved files, requirement
IDs and added-line budget. Use one track per wave for serial work. Never
share a writable path. Keep the test lock, planning and settings out of scope.
Use a single physical line for each JSON declaration. Raw Unicode separators
inside JSON strings and their escaped forms have the same meaning.
Reserve an independent reviewer in the opposite harness from the driver.
Keep both the reviewer and the supervisor out of the coder's work.
Before selecting execution, confirm the owner permits retaining **every**
candidate commit in project history, including an unchosen trial or primary.
Inspect the files, commit messages and authorship for private data before
integration. Keep raw logs, prompts, credentials and capture files private.
Stop if a candidate cannot be shared with everyone who can clone the branch.

Use the installed components script to `search --record WORDS` and `decision
--action adapt --reason REASON --file FILE --receipt ID`
for the declared files before approval. Commit the search receipts and
decision with or before the approval. Set `search` to the decision ID. Have
the researcher report competing implementations and the test writer map each
requirement to cases. Commit the active checkpoint and any selected test lock
before work. The implementer handoff belongs to the supervisor. The retired
delegate stays retired. An advisory code reviewer cannot provide the
independent audit. The verifier checks actual results against the spec.

Use the same name, phase, harness and `--format json` throughout. Append
`--wave W` to each wave action and supply a fresh `--expect TOKEN` from
`status` for both writes. Work from the approved topic branch. The installed
`.claude/skills/process-phase/references/implement.md` describes the
isolated supervisor loop and the coders skill gives the capture boundaries.

1. Check the explicit pool, trial consent, any rehearsal and remaining
   authority. Run `wave-start` once. Only a fresh `dispatch: true` reserves
   work. Commit the returned admission file alone before any worker starts.
   Obtain its committed `base` using `wave-resume`. This read checks the
   reservation and current consent. It never permits a second launch.
2. For each assignment use a separate disposable clone at that exact base.
   Give the coder the verified brief and run the authorized focused checks.
   Retain one candidate commit per assignment with a message line
   `dvt-track SHA256` using its returned digest. Preserve each object under
   a temporary private ref outside `refs/heads` in the checking clone. Build a
   single combined commit on the same base in another isolated copy. Include
   exactly the primary changes. To propose a trial replacement, substitute
   that track for its primary and add `--adopt TRIAL_ID` below.
   If the tracks changed indexed source, refresh the component index in that
   combined commit: its generated pages and its proof, `verification.json`.
   No track needs to declare them. A change to `COMPONENTS.md` still needs a
   track that does. A combined commit whose index is not current is refused.
3. Run `wave-audit --candidate COMBINED_SHA --track ID=SHA`, repeating
   `--track` even for discarded trials. Save its `data.packet` object as
   `packet.json` under `data.folder`. Use the same installed review helper
   with `brief FOLDER/review --subject dedup --file FOLDER/packet.json
   --question QUESTION` and the exact `data.question` as one argument.
   Admission pins that question and the versioned brief template. Python
   files have a `<module>` row and rows for their definitions. Each non-Python
   `<file>` row requires a `definitions` array, even when empty. Preserve the
   original brief and answer byte for byte across installations.
   Supply arguments as data. Never evaluate generated command strings.
   Obtain the separately authorized other-tool review or required panel.
   Retain the packet, brief and independent answer in Git. A refusal needs
   a corrected candidate and fresh audit. Never waive a duplicate.
4. Run `wave-review`. Check each track and combined result, then obtain
   the owner's separate adoption decision. Commit one row in the planning
   folder's `DECISIONS.md` in the form
   `| DEC-001 | DATE | MARKER | REASON | owner approved |` using the exact
   marker. With separate integration permission, use the decision tip as
   the landing commit's first parent and every ID in `packet.retain` as
   the remaining parents, in order. Apply exactly the combined file changes
   on top of the decision tip. See the implementation reference for the
   Git procedure. Run `wave-accept --dec DEC-001` at that commit. Commit
   the returned acceptance file alone. The tool never merges, switches
   branches or starts a coder.
5. On interruption check `status`, the committed receipts, the original
   clone's reservation and private worker history. Restore an interrupted
   receipt before continuing. If `wave-resume` returns `restore`, save
   that string verbatim at `path` and commit it alone, without dispatch.
   Keep the original Git common directory and its wave reservations while
   work is pending. A missing branch does not cancel a reservation. Restore
   the named branch at its verified tip and use `wave-resume` there.
   Keep completed tracks, retry acceptance at the original integration and
   stop on uncertain dispatch. Never replay an accepted wave. Append a new
   approved wave for a gap. Cite every start and acceptance receipt in the
   numbered record. Preserve the landing's parents through integration.
   An unsquashed single-branch clone can verify accepted work without
   private refs or worker checkouts. Keep the existing capture, independent
   review, required panel and completion gates.

An amendment leaves the original start boundary in force. Reconcile
unadmitted changes even if a later commit reverted them. Finish pending
work before amending. For a wording-only clarification end the revised
spec with `dvt-clarification SHA256` using the previous approval file's
digest. Obtain a new ruling, link the new approval to that same digest
and run `amend`. Keep all scope, authority, requirements, paths, test
cases and execution inputs identical. Preserve the original lock and
obtain fresh green evidence if selected. After the last accepted wave,
a material change needs an additional approved wave.

For a requested comparison put a second track after its primary with the
same requirements, paths and budget, a different configured coder and
`"trial_of":"reader"`. Honor local consent and the cap across waves.
For a measured comparison, lock the acceptance cases before admission.
Give each isolated candidate the approved spec and the same scoped
requirements, paths and line limit. Retain each assignment, candidate
commit and observed exit for every locked case. Wave audit requires a
changed path even if the line count is zero. The private candidate's
`dvt-track` line binds its assignment. Check counted commits separately
for `Coded-By` attribution. Follow the coders skill
for private wave observations and `coders report --wave PATH/packet.json --json`
after committing the packet. A missing test or an unlocked wave cannot
support a matched comparison. Reporting gives no permission to launch
or adopt a trial.

For a declared cost boundary also include, on the affected track,
`"rehearsal":{"entry":"report","request":{"count":1},"assets":["data/sample"],"modes":["start","resume"],"dec":"DEC-010"}`.
Keep one such entry per wave. Keep every track's writes clear of the
rehearsed code and assets, including entire declared directories. Use
`wave-rehearse` before admission, run the
trusted no-cost rehearsal separately on those inputs and commit its returned
request fields with integer `exit` and nonempty observed `output` at the
returned path. Obtain the separate owner decision for its spend marker in
the same row format. A receipt checks the declared scope only. No launch,
payment, setup change or resumption follows automatically.

# Process Phase

## Check the existing spec gate

Resolve the named phase in its canonical milestone plan and check the plan gate.
If the plan gate is outstanding, report it and stop at that gate.
Retain each `plan-rK` and the prior classification commit. A review stop
cannot discharge a blocker or authorize another round.
On direct entry and resume, follow the [core checkpoint](../process-milestone/SKILL.md#run-the-ready-phases).
Before detailing an addition, verify the prior proof. Without native progress
check the ruling, recorded command, successful exit and actual result yourself.
Preserve these checks under delegation. At the first focused run show the
example, time if known, evidence and remaining work. If it fails or the
budget expires without proof, hold additions and report the smallest repair.
Keep earlier examples green and complete all mandatory checks.
Before intake writes, drafting or implementation, read the existing spec and
its owner or delegated ruling evidence for the current bytes.
Preserve existing spec bytes while its owner gate is pending. On a request to stop at that gate,
report it with the current spec intact. A request to complete a draft or amend
the spec authorizes that scoped edit after inspection. Review and gate the
revised bytes under this protocol. If a spec is absent, prepare it under step 1
when the request authorizes drafting.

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

**Project hook.** If `references/project.md` exists in this skill's directory,
read it first. The project owns it; it names the project's review instrument,
test and gate commands, standing design rules and any project-specific record
fields, and it governs project-specific matters.

**Component index.** Before drafting, resuming or briefing a coder, run
`workflow-check --workflow milestone --target MILESTONE/phase-NN` with the selected
components reader. Follow [workflow entry](../components/references/build.md)
for Build or Update. Keep existing approvals. Record searches and decisions in
the spec, update the index with the code and check it against the phase base.

## Required phase token recording

Before the implementation driver's first prompt, identify the active client, exact worktree and candidate submit and stop source. An existing native hook or a supported stream controller explicitly authorized by the owner for this scope can supply capture. For the installed unattended loop, leave arming, fresh entry and the matching stop check to its controller in the approved checkout. For a configured manual source, run the coders skill's `scripts/usage_capture.py arm --repo DIR --milestone NAME --phase phase-N` with the plugin Python launcher, then check a fresh driver prompt as below. Exit 0 reuses the source without a setup question. Use the same private journal for arm, hooks and checks. The default is `~/.local/state/dev-tools-usage/journal.json`. Pass `--journal FILE` throughout to select another private journal. Arm again on each phase or worktree switch.

If entry refuses, diagnose before proposing setup. Confirm that the event cwd and `--repo` resolve to the same Git worktree, including when the main and linked checkouts share Git history. Reopen the requested worktree if they differ. Confirm the canonical private journal, current binding, actual driver session and configured submit and stop handlers. Use the canonical path throughout if a symlinked journal directory is refused. Verify the resolved interpreter and script and the client's reload and trust status. Correct the session or invocation and retry on a fresh prompt where possible.

After a move, inspect the effective sources with the owner using the coders skill. Distinguish routing from capture. Include inherited Codex hooks across checkouts, both Claude Code settings files, external sources and controllers. Never run a stale command or add a second producer. Resolve incomplete visibility in the client before proposing an edit. One-time setup and synced use need no grant. For an enrolled identical move, the [private owner procedure](https://vasiloglou.github.io/dev-tools/milestone.html#capture-repair) uses the selected verified installation's `milestone_grants.py capture-preview` and a separately signed `capture-apply`. Keep all writers stopped during the edit. Neither a routing receipt nor a grant approves a settings change. Require separate client reload and review, then both measured checks. A repair cannot fill earlier gaps.

**Check existing permission before asking, including in manual mode.** Reuse matching explicit launch permission within its scope. A grant cannot approve setup changes. Get explicit permission for any changed setup. Check the client and version, account, model, worktree, source, commands, private data paths and remaining limits. Reuse the controller state and preserve the shared budget across covered phases, resumes and repairs. Do not ask again for a replacement ledger when standing owner instructions cover the same measured work and private state. Follow the coders skill’s batch procedure. Re-arm for each phase and verify each turn without repeating the setup question. A missing turn ID calls for the approved controller when available. A journal alone proves no permission.

If permission is missing, include this in auto intake or ask directly in manual mode. In either case offer one bounded capture choice for the named milestone, including resumes and repairs, a phase-only choice, or **Skip setup**. Include qualification, corrective turns and replacement directories under the named private parent in the initial controller choice through completion. Require explicit approval before setup or the first controller launch. Honor narrower choices. Stop on expiry, revocation or exhaustion of an explicit limit. When scope changes, explain the difference and ask only for the missing authority. Keep each spec ruling separate.

Name the active client and its version, every affected checkout, the settings file and what will be added or replaced, both events and their actual commands with quoted executable, script, journal and trace-root paths, the single producer, and the owner action for reload or trust. Explain that the observer reads the driver's transcript under the authorized local trace root and retains observed token counters, run metadata and coverage issues in the named private journal outside the project's Git worktrees. Explain how you will arm that worktree and journal, require an entry `check` exit 0 in a fresh verification turn, and require the matching `check --completed RUN_ID` exit 0 with observed usage after it ends. Use the coders skill's native setup instructions. An existing supported stream controller may be offered with its actual launch command and the same worktree, data and verification scope. When neither is supported, ask whether to move to a supported client or skip, and keep entry blocked in the current client.

Apply only the approved setup, obtain any required client trust or reload action, arm and require a fresh entry check. If the owner skips or declines setup, or required trust or support is unavailable, report the missing prerequisite. Implementation stays blocked at entry and phase completion stays pending. Continue independent preparation within the authorized scope.

For manual native capture, inside each implementation turn and before editing, run `usage_capture.py check --repo DIR --milestone NAME --phase phase-N --harness HARNESS --session SESSION_ID` with the actual driver's session ID and harness (`codex` or `claude`). For Claude Code the check reads the current prompt from the session transcript its submit hook recorded, so no `DVT_CURRENT_TURN` launcher is needed. Require exit 0 and retain the returned run ID privately. After each implementation turn ends, repeat the check with `--completed RUN_ID`. Exit 0 with observed implementation usage satisfies the check. On refusal, keep completion pending and diagnose the stop event, worktree, journal, trace root or writer version. Resolve gaps as described below before recording phase completion. Record commands with private identifiers redacted and their exits. For unattended work use the coders skill’s installed `advance(route, selection, supervisor)` from the ongoing trusted supervisor. A direct invocation selects only its named phase. A nested phase retains its approved milestone selection. On return from each worker, the supervisor verifies fresh private completion before gates and independent review. Missing authority or evidence returns a pending boundary. For explicitly manual native capture, arm before starting a fresh implementation prompt in the bound checkout.

A phase switch takes effect at the next submit. Recheck on resume or hand-off with the new driver's identity. Get the session ID from the controller's thread/session ID or the matching driver's `CODEX_THREAD_ID` or `CLAUDE_CODE_SESSION_ID`. Use the same check arguments with `--runs` to recover lost run IDs and inspect run status and coverage. The listing is diagnostic. Record interrupted, failed and superseded turns and completed turns with unavailable usage as gaps. Correct the source, obtaining revised approval if setup changes, and re-verify the affected work in a fresh measured driver turn. Repeating `Stop` for an already completed run cannot supply missing usage. Keep the original gap in the record and require the new run's `check --completed RUN_ID` to exit 0 with observed implementation usage before advancing. The completion report includes observed counters, unknown rows and trace-level issues that can cover other turns in the same trace. Verify before changing the milestone or phase binding.

### Driver evidence for a private action

The [installed action helper](https://vasiloglou.github.io/dev-tools/milestone.html#actions)
requires the verified launcher to observe the open implementation run before
work. It checks the same producer and latest completed observation again at
dispatch. An approved grant or a repaired command cannot supply missing usage.
Keep the session, request and result private. No automatic controller qualifies.
Continue ordinary one-time capture independently. The local MLX packet route
does not replace a required independent or panel review.

## Reachability evidence for enabled projects

Use the project's commit-checks companion when the cumulative base enables `.devtools/reachability.json`. At phase entry, record the target and starting revisions with `.devtools/bin/dvt-python <commit-checks>/scripts/reach_gate.py begin --target <target-ref> --state <phase-notes>/reach-start.json`. Retain this file and its phase-specific Git ref under `refs/devtools/reach-start/` through merges and rebases. The ref follows the phase path across branch renames. On hand-off transfer the original ref from the originating checkout. Each independent phase uses its own state path. Before recording completion, stage the proposed changes and run `.devtools/bin/dvt-python <commit-checks>/scripts/reach_gate.py phase --target <target-ref> --state <phase-notes>/reach-start.json`. Record its exit and retain its investigation report with phase evidence. The phase-state workflow's first advance and complete commands perform these checks automatically with the numbered phase anchor.

A growing existing function requires head evidence at the configured threshold (30 added code lines by default). Investigate deleted definitions, modules and changed function arms at base. Supply a disposition and behavioral replay for each required relationship. Use the verifier's returned obligation IDs. Missing or stale evidence refuses phase completion. Reachability gaps and dead-code candidates inform the owner's decision. The standalone PR uses the same cumulative obligations; phase-local removals also need the recorded phase-start comparison.

## Python safety contract evidence

For projects with an enabled `.devtools/python-safety.json`, run the delivered `python_contracts.py begin --target TARGET --state PHASE-SAFETY-START.json --trusted` before edits. Retain the exact start file and its Git ref with the phase. Stage the intended product and verification inputs before `python_contracts.py phase --target TARGET --state PHASE-SAFETY-START.json --output PHASE-SAFETY-REPORT.json --trusted`. Use the project test interpreter through `--python`. List this command and its exit in the phase record.

A previous report is a recovery hint. A fresh checkout can inspect it with `--inspect --prior REPORT`; inspection does not execute the cases and cannot satisfy the phase gate. Restore a missing start ref from the originating checkout. A standalone PR uses its own cumulative merge base.

## Summary

**What:** one phase of a milestone, executed end to end under the plan's
own section 8 execution protocol. Six numbered steps, an owner gate before any
code, and a record that binds the result to bytes on disk.

**The protocol, in one table.** Each step's detail lives in the reference it
names; this table is the contract.

| # | Step | Produces | Stops? |
|---|---|---|---|
| 0 | **Harvest** the phase's obligations from every source that assigns one | the obligations table that opens the spec note | no |
| 1 | **Spec** | `notes/phase-N-spec.md` | STOP in manual mode |
| 2 | **Owner gate** — approve or amend; optional review over the spec bytes | owner decisions, recorded in the spec with a mark | STOP in manual mode |
| 3 | **Implement + verify** | code + tests; the plan's section 9 row and the phase's impact-closure gates run | fresh submit after arming for manual native capture |
| 4 | **Adversarial review of the diff** | the review round (`notes/reviews/phase-N-r1/`: brief, review, findings ledger) + one regression test per finding | no |
| 5 | **Refactoring review** | the record's `Refactoring review` section | no |
| 6 | **Record + commit** | `milestones/<milestone>/NNN-phase-N.md` + a commit in the record contract's grammar | measured turn must finish first; then done |

`notes/` is the milestone's own folder, `.gnd-planning/milestones/<milestone>/notes/`
([record format](references/milestone-record-format.md)).

**When to use:**
- The owner says "phase N", "the next phase", or "process this phase"
- A phase's spec needs writing, or a written spec needs executing
- A finished phase needs its review, its refactoring review, or its record

**When NOT to use:**
- Revising the milestone plan itself — that is a separate artifact held to the
  project's plan-review bar (`references/project.md`; default: one independent
  reviewer in a different tool), and this skill consumes the plan, never edits
  it. A phase that finds the plan wrong records a **refuted premise** and an
  open-questions row naming the repair; the plan is repaired at milestone close
  ([process-milestone](../process-milestone/SKILL.md))
- The milestone-close record — it cites every phase record and performs the
  open-questions sweep, which is not a phase's work
- Work that one of the project's own workflow skills owns
  (`references/project.md` names any). A phase record's `skill:` field says so
  explicitly

## Auto intake

Resolve the named milestone or standalone phase and read the owner’s current
instructions. An existing intake for that scope, or evidence the scoped run already
started, makes this a resume. Use the resume rule below even in a new chat.

**Ask once for the remaining work.** Before starting work, including when
switching to auto mid-milestone, read the plan, project rules, prior stops,
review history and current permissions. For a milestone, cover everything
through close. For a direct phase, cover only that phase. Reuse verified
choices within their limits. Propose concrete terms for all gaps together.

- List any outstanding plan review, each remaining phase review and independent
  close review. Include other required reviews or panel seats. Name the tool,
  recipient, model, effort and packet contents. Request explicit permission to
  send the packets and launch the reviews. Propose rounds per subject,
  a stop criterion, total calls and spend limits. Count retries and failed launches.
  Reserve capacity for required reviews after corrections and at close.
  Apply convergence even with calls left.
- Include required monitoring, capture and setup, supervisor and controller
  launches, qualification, implementation, repairs, verification and local
  commits. Specify checkout, branch, data access, limits and expiry. Resolve
  conflicts with earlier stops explicitly in the same question. Include
  project-specific permissions needed for the planned gates. Leave unrelated
  options off.

Use the applicable route below to ask **one question** covering only missing
permissions. Offer the proposed terms, narrower limits and a local-only
option. Include separate explicit choices where required. Ask nothing
when fully covered. Never reset a prior refusal. Flag known gaps before
promising unattended execution. Silence and `auto=true` alone grant no
external permissions.

**Installed milestone permission.** A wider invocation needs its own delegation.
A missing capture command needs its own diagnosis even when the owner’s
choices still apply. After the read-only workflow and provider check, use the
[trusted host procedure](https://vasiloglou.github.io/dev-tools/milestone.html#intake)
for an explicitly delegated whole milestone when available. In either plugin
the host loads `skills/process-milestone-phase/scripts/milestone_intake.py`
or its stable `skills/process-phase/scripts/` copy from the verified root
(`${CLAUDE_PLUGIN_ROOT}` in Claude Code, the resolved absolute root in Codex).
Only the external host may call these installed Python functions. Never
construct private requests, sign terms or infer authority from this checkout.

1. Ask the host to call `decide` with the current delegation, exact checkout,
   ref and complete requested terms. Use `fresh` only for a new named run,
   `nested` for its phases, `resume` on return and `handoff` after an
   independently authenticated transfer. A missing note never resets a scope.
   If the installation, delegation, prior marker on resume or hand-off proof
   is missing, keep covered actions pending and continue local preparation.
2. Show actions, exclusions, tree/ref pairs, recipient and model, source,
   data read, sent and retained, UTC expiry, both call and spend balances and
   inspect/revoke commands privately. Ask only the single group in `questions`,
   showing old and requested values together. No differences means no repeat
   question. Explain denied dependencies and technical diagnostics separately.
   Use the capture repair procedure above for a stale command.
3. Offer **Approve once** by default, **Remember for this repository** only
   when available, **Prepare locally only** and **Never remember**. Silence
   permits preparation alone. Require independent owner signing and apply
   for enrollment or expansion. Have the host `record` the initial marker
   or a restriction and reread the decision. Prior signed coverage can open
   a separately delegated fresh run without another signature. A decline
   survives a worktree switch. Never remember suppresses future standing
   reuse. A once marker requires the original verified instruction again on
   resume and never permits fallback to standing terms.
4. Append only the host's public `receipt` to the existing intake history.
   Preserve earlier entries and usage evidence. End a delegated gate with
   its independently verified `dvt-decision` and renew the whole intake
   digest for the current ruling and receipt. Keep prior bindings intact.
   Revalidate each effect with the private action helper. No comparison
   replaces driver evidence, a required reviewer, a ruling or a reservation.

**Limits on reuse.** A fresh standing choice needs at least one signed
match and full coverage of every requested action still allowed, including
the worktree, branch and expiry. A first decline without that coverage keeps
the run local-only. Omitted and denied actions stay off for that milestone
across resumes and ordinary grant amendments.

Revoking a repository grant or reaching its expiry blocks standing use.
For a distinct fresh delegation the host can still offer **Approve once**.
For a one-time resume, verify the original instruction and its own current
terms again. Honor every owner refusal, host and project restriction.
An emergency hold, uncertain ledger or missing proof stops covered use.

One-time consent has separate limits. Never infer it from an exhausted
balance. A once marker cannot use the standing dispatcher. The receipt
reports consent only. Keep any controlled launch pending until its own
enforceable call and spend limits, reservation and driver evidence are
verified independently.

**Ordinary intake.** Keep one-time choices for sync, standalone phases and
work without a trusted host. Manual and planning requests gain no automatic
scope. Never treat a refusal as a reason to switch routes.

For a fresh scope, take intake once. On resume, include any required
permissions never offered in the original intake in one question before
continuing. Do not ask again about declined or unanswered choices. A project
default suggests an instrument. Only explicit owner authorization permits
its use. Continue independent local work while waiting.

Keep the decision in the milestone's `notes/auto-intake.md`. Append the date,
scope, owner instruction or verifiable source, selected actions and limits, and
any declined actions. Omitted optional actions stay off. Honor a later owner
amendment or revocation immediately and append it. On handoff or resume use the
latest applicable decision and check its scope and limits against the owner’s
message in the chat or an owner-authenticated handoff containing that message.
An agent-written note or a commit alone cannot grant permission. Without a verifiable prior choice on resume,
continue local-only. A milestone intake covers nested phases; a direct phase
intake ends with that phase. A new, wider invocation gets its own intake.

**After intake.** Recheck proof and remaining limits silently at each action.
Use the approved reviewer and [capture setup](#required-phase-token-recording).
Resolve delegated rulings and in-scope corrections without further prompts,
including those in linked references. Work sequentially if optional helpers were omitted.
If a required action remains blocked after authorized recovery, continue
independent work and leave that gate pending. Record the gate, cause and
missing evidence once in `notes/auto-intake.md`, preserving active ruling
bindings. Report unresolved blockers together. Do not repeat an unchanged
request on resume or takeover. Only the owner can expand permission.

## Invocation and delegated approval

Invoke as `process-phase PHASE MILESTONE [auto=true|auto=false]`; omission means
`auto=false`. Natural-language authorization to auto approve supplies `auto=true`
for the named scope. This is a skill argument, not a command-line flag.

With `auto=true`, the user's explicit delegation supplies approval at steps 1
and 2. Complete the spec and implementability sweep before recording each
ruling as **delegated approval (auto=true)** with date, authorization, chosen
instrument, exact artifact SHA-256, budget and compatibility decisions. Continue through the workflow gates under that delegation and use the selected capture path above. Capture setup requires its own explicit owner consent, including under `auto=true`. Never label these agent decisions a
human reading of the artifact. Apply the same recorded delegation to amendments
and changed corpus answers within the authorized scope; retain the prior answer
and explain the change. The default instrument still follows
`references/review-convergence.md`. Optional spec reviews default to omitted
unless needed to settle a concrete uncertainty or expressly requested.

The STOP rows and owner-gate asks below apply when `auto=false`; with `auto=true`
they are recorded transitions, preserving spec-before-implementation ordering.
Delegation does not waive required reviews, falsifiable cases, reproduction,
compatibility, verification, evidence, convergence or commits. It neither
fabricates passing results nor authorizes unrelated destructive/external work,
broad suites or opt-in gates. A technical refusal remains a refusal; continue
independent authorized work and report any genuine unmet prerequisite.

A milestone-wide auto instruction persists across its phases until revoked.
Required plan and close reviews still run under their own protocol. Record their
delegated owner dispositions separately; this skill remains a phase workflow.

## Ontology admission

Before writing a new workflow start, run the shared ontology admission command. Use the `ontology_admission.py` script in the installed components skill, or the synced copy named in `.devtools-receipt.json`. Run it from the project root as `python3 SCRIPT --root . start --kind KIND --target TARGET`. Supply `--exporter` if the installed component exporter is elsewhere. For a milestone use the milestone ID. For a phase use `MILESTONE/phase-NN` in both the direct and coordinated paths. On exit 0 report the ownership warning once if present and continue to the ordinary owner gate. Read only `current_warning` on reuse and only `warning` on first admission. Only verified ownership supplies a current snapshot for lookup. On exit 3 keep the request pending and perform no start writes. Report the request ID and recovery action. Resume with the same kind and target after repairs. An admitted duplicate supplies the existing start ID. If the planned artifact already exists, continue from it without allocating another. A phase started under an earlier release can retain its recorded state and report the pending ontology when it resumes.

## Step 0 — Harvest the obligations

Before phase work, run the delivered commit-checks inspector with
`.devtools/bin/dvt-python .devtools/commit-checks/scripts/install.py --phase-readiness --root . --target <target-ref>`.
Use the configured sync destination if it differs. In a plugin installation use
`.devtools/bin/dvt-python <release>/skills/commit-checks/scripts/install.py` with the same arguments.
Record its JSON and exit in the phase evidence. Exit 0 permits entry. Exit 1 requires installation
or a phase-scoped owner exception. Exit 2 requires fixing the inspection error. Record an exception
beside the original exit. Before completion, report reachability readiness and retain any required gate result.

**A phase's obligations are not in one place, and the plan is deliberate about
that.** A spec that reads only the phase's own bullets in section 4 will ship
missing half of what binds it. Collect all of it, by name, before writing prose.

| Source | What it assigns | How it must appear in the spec |
|---|---|---|
| §4, the phase's own section | the deliverables and the **Criteria** list | each criterion becomes a named test with an expected exit |
| §4, the phase's **Residual** paragraph (when present) | an accepted risk, stated in the reviewers' own terms | copied forward verbatim into the spec and then into the record's boundary |
| §9 verification story, this phase's row | the proof obligation | the row is quoted; the spec says which test discharges each clause |
| §0 design rules | rules earlier phases already paid for, binding every remaining phase | each rule bound to this phase's work **by name**, or argued inapplicable |
| §10 open-questions ledger | rows whose owner column names this phase | each becomes a **decision** the owner rules on at step 2 |
| §5 skill-surface table | skill edits and their **pin sites** | pin sites listed; counts measured at execution time, never derived |
| §6 risk register | the failure classes this phase can re-commit | named in the spec's own coverage argument |
| §7 out of scope | what a reviewer must not ask for | a short "out of scope for this phase" section |
| prior phase records | boundaries, open questions and refuted premises still live | anything this phase inherits or discharges, cited by path |

**This is the step to fan out.** Harvesting is mechanical reading across a large
plan and several records, which is exactly what parallel readers are good at and
exactly where a single pass silently skips a row. See
[`references/agent-delegation.md`](references/agent-delegation.md) for what to
delegate, when the owner's go-ahead for it is asked and the default without
one, what each agent returns, and the rule that governs every finding one
brings back.

**Output:** an obligations table at the head of the spec note. Never a pointer —
"see the plan" is how an obligation goes unmet without anyone noticing.

## Step 1 — Prepare the spec for its gate

Use [selective discovery](../components/references/rules.md#selective-discovery)
to identify affected decisions for the spec's reuse or premise evidence.

Expand the phase's plan section into a scannable spec at
`notes/phase-N-spec.md`: exact schema fragments, exact function signatures, the
rule list, and the test list with expected exits. Full contract in
[`references/spec-note-contract.md`](references/spec-note-contract.md).
For new work, plan review and the plan ruling precede the detailed spec.
Keep any earlier draft. When the scoped request authorizes completing it, use
the contract and step 0's obligations table in that same file.
The Design section opens with the reuse
table the contract describes: for every capability the phase builds, the
searches run under the `components` skill's Consult steps and the decision.
A capability with no recorded search is an open item, the same as an
unharvested obligation.

Keep stable `dvt-obligation` IDs and put `dvt-estimate` in §10 before approval.
At each draft, review and amendment run `phase_tool.py status --planning --milestone NAME --phase phase-N --format json`
or follow [the manual comparison](references/review-convergence.md#planning-growth)
when the reader is absent. Take outside scope to the owner. Growth alone is advisory.

Before the owner gate, identify what the design assumes about existing
behavior. Record the claims in `dvt-premises` and link only those it needs
to authorized measurements in `dvt-observations`. Leave the gate pending
if a needed probe is unavailable. Explain any redesign that removes the
dependency. The rule applies under `auto=true` too. Never run commands
from a declaration. A sync-only driver checks the same evidence manually.

The test list includes a verification-selection ledger under
[`references/verification-selection.md`](references/verification-selection.md):
plan-mandated gates, direct phase tests, impact closure, and an explicit
disposition for broader historical suites. A full repository replay is not an
implicit per-phase gate.

Before offering the spec at the gate, run the **implementability sweep** — for
every requirement, can *some* implementation satisfy it as written? The rule
and its named failure shapes are in
[`references/review-convergence.md`](references/review-convergence.md);
implementability is a gate precondition, not a review discovery.

Proceed to the owner or delegated ruling. No implementation file is created, edited, or sketched before
step 2 clears. This is the protocol's one hard ordering rule.

## Step 2 — The owner gate

At a real design choice, [compare the simplest approach](references/review-convergence.md#plan-rounds-and-approval)
that meets the same requirements, even when spec review is omitted.

In manual mode the owner decides the following three items. In auto mode the driver
records its decisions for this phase under the existing delegation.

1. **The approval instrument.** Either the spec prose, or a committed fixture
   corpus authored first with narrated expected outcomes — the corpus-first
   pattern, where the owner approves by reading the fixture stories and the
   spec stands as the design record. Corpus-first costs an authoring session
   before implementation, and a phase adopts it only if it earns that cost —
   so choose and record the instrument for each phase. For the
   three phase shapes named in
   [`references/review-convergence.md`](references/review-convergence.md) —
   serialized formats, exit-code contracts, validation predicates — that
   reference sets corpus-first as the default answer and puts the burden of
   argument on prose. The rule lives there, not here.
2. **Whether the project's review instrument (`references/project.md`) runs
   over the spec bytes.** The project's plan-review bar
   (`references/project.md`; default: one independent reviewer in a different
   tool) is mandated for plan review and milestone close, not per phase. A
   review here is the owner's call. If one runs, note the standing hazard: a
   repair pass introduces defects of its own, so any repair round re-checks the
   neighbours of every edit, and repaired bytes carry no review opinion until
   re-reviewed. **Repeated rounds over one artifact are bounded, and the bound
   is declared before round two** — fill the convergence ledger each round, and
   when the stop rule of
   [`references/review-convergence.md`](references/review-convergence.md) fires,
   the next instrument is implementation, not another review round. That
   reference is the rule's one home; do not paraphrase its conditions here or
   anywhere. The instrument's invocation, preconditions and credential handling
   are the project's (`references/project.md`); a precondition that fails stops
   the run before any reviewer is launched.
3. **Every ledger row harvested at step 0.** Each gets a ruling, marked in the
   spec with the owner or delegated mark and a date, so a later reader can tell a decision
   from a draft.

**Opt-in gates.** Read
[`references/architect-overrides.md`](references/architect-overrides.md) when
an opt-in gate or a repeat of one is proposed. A phase end, milestone close,
changed source, or historical plan clause does not itself authorize or require
a new run. The owner must explicitly request one for a named subject and
scope. Focused verification still follows the phase's impact boundary; earlier
evidence never becomes evidence about changed bytes.

In manual mode, wait for the owner’s go-ahead. In auto mode, record the delegated ruling. In either mode, use [required phase token recording](#required-phase-token-recording) before implementation. For manual native capture, begin the fresh turn in the armed checkout. For supervised progress, return control to the authorized supervisor.

## Step 3 — Implement + verify

Apply **GND-first** in `.claude/skills/components/references/rules.md`.
Before coding or dispatch, bind approved decisions to rules or explain the
procedural scope. Reconcile the final diff and require verification of the
named consumers before acceptance. Keep the approved scope on resume.

- If corpus-first was chosen: the harness lands **red** first — every case
  failing because the lane does not exist — and each subsequent commit names the
  cases it turns green.
- Keep the owner-approved corpus's meanings stable. Add implementation and
  adversarial regression cases as separately identified successors and bind
  their results in the completion record; changing an approved expected answer
  returns that answer to the owner gate.
- Implement lane by lane, not file by file. A lane is a boundary a test can sit
  on (loader → evaluator → CLI → report), so each lane ends green.
- In either mode, compare the handwritten production diff with the original
  estimate and planned components as you work, including after the first
  green test. Exclude generated copies, tests and evidence. If the change
  grows materially or the owner asks to simplify, look for what you can
  remove before extending it. Preserve the approved behavior. Use
  judgment rather than a line limit.
- Even without a review, [reconsider the method](references/review-convergence.md#relevance-is-not-severity--triage-every-finding-before-fixing-any)
  before another patch if a repair introduced a blocker or a reproduced failure
  exposes the same faulty decision, even on a different input or after unrelated
  fixes. Keep the approved scope and required checks.
- The section 9 row runs as written. Its clauses are the gate, not a summary of
  the gate.
- Apply [verification during repairs](references/verification-selection.md#verification-during-repairs)
  before each repeat and on resume. Separate diagnostics from fresh gates.
- Run the verification-selection ledger from the approved spec. Select tests by
  changed inputs and downstream contracts, not by age or runtime, and apply the
  inheritance, invalidation, cadence, and isolation rules in
  [`references/verification-selection.md`](references/verification-selection.md).
- A selected test that already fails on the base tree, before the phase's first
  edit, is a known red. The known-red rule in
  [`references/review-and-record.md`](references/review-and-record.md) (the
  phase extensions) applies here, at step 3; its proof goes in with the
  implementation findings.
- Use the reduced test selection for ordinary phase work: direct phase
  tests and focused affected-consumer tests under the project's default test
  configuration. Preserve the configured exclusions; do not launch an
  exhaustive historical replay merely because its inputs changed. The exact
  selection and explicit-request rule live in the verification-selection
  reference. An invalidated old claim becomes unavailable until its selected
  current-byte controls run; it does not authorize a broad replay.
- **The shipment rule applies without exception: a declared branch that has no
  case which can fail it does not ship.** This is the protocol's defining defect
  class, and a careful spec draft still commits it. Count coverage per
  **branch**, not per class: a finding class whose second half is unreachable
  with the chosen fixtures is half-covered, and closing it may mean editing the
  fixtures themselves rather than adding cases.
- **Solve the class of input, not the examples in the tests.** A matcher that
  holds for the committed fixtures only is the failure class "Code fitted to
  its examples" in [`references/standing-rules.md`](references/standing-rules.md),
  which says what to use instead and where a regular expression is the right
  tool. Step 4's reviewer is told to look for it.
- Commit index updates with the code. Follow the `components` Update rules
  after each source change, including edits inside existing functions.
- Record implementation findings **as they are found**, in the spec's own
  findings section, including the ones that refute the spec. A finding discovered
  and then quietly designed around is the same as one never found.

## Step 4 — Adversarial review of the diff

A single reviewer is admissible for a phase diff **and the record must say
"one reviewer is one reviewer"**; the project's plan-review bar
(`references/project.md`; default: one independent reviewer in a different
tool) remains the bar for plan review and milestone close. Invocation, prompt
shape, the reproduce-before-believe rule, the retained-evidence sanitization
trap, and what a review that finds nothing still owes are in
[`references/review-and-record.md`](references/review-and-record.md). For a
panel-required project, use `review-panel` for independent spec and phase diff
reviews, with Full and the current `panel-gate` result before using the ledger.
Where the project names no instrument of its own, the review helper
([`references/review-tool.md`](references/review-tool.md)) writes the brief,
runs the reviewer in the other harness and keeps the findings ledger.

Every finding is reproduced before it is believed, every fix carries a
regression test **proven to fail against the pre-fix code**, and the reviewer's
findings are retained verbatim.

Every finding is then **triaged for MVP relevance before any of it is fixed** —
blocking, hardening, or completeness, with completeness deferred by default. The
classes, the default handling, and why a reviewer's severity rating cannot do
this job are in
[`references/review-convergence.md`](references/review-convergence.md).

## Step 5 — Refactoring review

After the code and its adversarial review land, ask one question explicitly:
**what did this phase's work reveal about existing structure that should
change?**

The record carries a `Refactoring review` section with one of exactly two honest
answers:

- **Refactors EXECUTED** — each named, behavior-preserving, landed behind the
  same green gates as the phase's own work.
- **"None needed"**, argued from what the phase actually touched. An asserted
  negative fails record review the same way an unfalsifiable gate does.

A refactor **seen but deferred** is an open-questions row with a named target
milestone. Never silent debt.

## Step 6 — Record + commit

Use the same planning command with `--base BASE --candidate TIP` for
committed work. Cite the frozen digest, original and revised ranges,
actuals and questions as described in [the record guide](references/review-and-record.md#measured-cost).
Keep approval and execution checks in force.

Run the completed-turn checks from [required phase token recording](#required-phase-token-recording) before writing the record. Include each command’s exit, the observed coverage and any gaps with their re-verification results. A failed or missing check blocks the record until the affected work has a successful completed check under the gap rule.

The record is the phase's completion. Contract, scope tokens, the phase-specific
extensions to the base record format, and the commit grammar are in
[`references/review-and-record.md`](references/review-and-record.md). In short:
gate commands and exits **verbatim**, evidence bound by path + sha256, a
mandatory boundary section, open questions, refuted premises when a belief died,
and the refactoring-review section from step 5.

Run the strict component check against the phase's base
before writing the record, and list it among the record's gates with its
command and exit verbatim:

```bash
.devtools/bin/dvt-python scripts/components_index.py changed --base <the phase's base commit> --strict
```

Fix every `fail:`. For each `reread:` line, read the entry beside the diff; the
end of the line names the public names to look for. If
the phase changed what the component does, edit the entry's `does` or `verbs`;
if it did not, add or update the entry's `reread:` line (the `components` skill,
"Before a PR"). Name those entries in the record too. A sentence in the record
alone does not answer the line: the index keeps no trace of it, and from plugin
0.1.8 `--strict` exits 1 while a component's `reread:` line is left. A
subsystem's line (`its members changed`) is advice and never fails: answer it
the same way when the phase changed the flow. For a `warn:` (a new
caller of a retired component), call the replacement, or record the reason in
the boundary section and, once no component's `reread:` line is left, rerun
without `--strict`, saying so. In a
project with rules of its own (`docs/components/rules.json`), also run
`.devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py check --base <the phase's base commit>`
and list it the same way: fix every `fail:`, record the reason for a `warn:`
that stays, and record a `skip:` (the checker is not installed) or an exit 2
(the check did not run) as not run, never as passed. Duplicates
and tangles the phase exposed in code it did not touch go to the step 5 answer
as deferred refactors, not into this phase.

When the project takes the `coders` skill, stamp every counted commit with the driving tool and session model. Follow that skill’s record-commit order, quote the pending check in the record and run `check --base <phase-base>` on the resulting HEAD before reporting completion.

The commit uses the record contract's grammar with a phase scope token, an
evidence-bearing body, `--` rather than em-dashes, **no backticks anywhere in
the message**, and the record path on its own closing line. Stage by explicit
path — never `git add -A`.

This step has no STOP while the commit stays inside what the gate at step 2
approved. The go-ahead rule, and the case in which the commit does stop for the
owner, are in
[`references/milestone-record-format.md`](references/milestone-record-format.md)
(When a record is due).

## Phase shapes this protocol has to cover

The six steps do not change. What changes is where the difficulty sits, and a
spec that misreads its own shape discharges the wrong obligations.

| Shape | Example work | Where the difficulty sits |
|---|---|---|
| **Schema / loader** | a format version, a new reader | backward compatibility pinned by identity tests; old readers frozen, and any admitted exception named |
| **Evaluator** | new checking semantics | the branch table and its coverage; the fixtures' reachability; a normative order with exactly one home |
| **Enablement** | a new input kind, a subprocess runner, a hardened parser | trust boundaries -- every refusal exercised, and an accepted **residual** restated in the reviewers' own terms rather than softened |
| **Harness / orchestration** | a step harness, a skill rewritten as a thin wrapper | the order pinned as a **literal**; fake-step tests for the branches; and at least ONE real end-to-end run, since a walk of fakes proves the harness, not the walk |
| **Read-only view** | a coverage or report surface | criteria that are **absences** -- no aggregate number, no file written, no command consuming the output. An absence is pinned field-for-field, because an absence test that cannot fail is the protocol's defining defect wearing its most convincing disguise |
| **Dogfood** | a migration run over this repository | the gate output **is** the artifact. Criteria must be predicates a run can fail -- "the tool shows an honest wall of open work" is not one; "the committed output is cited by digest and its uncovered count is strictly greater than zero" is |

Two structural notes:

- **Multi-part phases** (a tool plus its dogfood run, say) get one spec covering
  both parts and one record per part, numbered monotonically. A part that lands
  separately gets its own gate output; neither part's record claims the other's.
- **A criterion may not depend on a phase the plan calls optional.** If this
  phase's criteria need an earlier phase's output, that dependency is **hard**,
  and if the plan's header says otherwise the plan is wrong -- record it as a
  refuted premise with an open-questions row, and say so before implementing
  against a dependency that might not be there.

## The rules that bind every phase

The plan's section 0 design rules, the project's standing design rules
(`references/project.md`), and the failure classes a phase can re-commit bind
every phase; their format and the protocol's own failure classes are in
[`references/standing-rules.md`](references/standing-rules.md). A spec discharges
each **by name** or argues it inapplicable; silence on one is a review finding.

## Limits — what this skill does not establish

- **A completed walk of these six steps is not an acceptance claim.** Each step
  has its own gate and each gate speaks for itself; running them in order adds
  no authority to any of them.
- **The adversarial review is one reviewer's reading**, usually without the
  ability to run the full suite. It is evidence, not a proof of correctness.
- **An independence pass, where one runs, is a disagreement locator.** An
  agreeing reader and an agreeing implementation can be wrong together, and
  nothing in this protocol separates that case.
- **Repeated review rounds are not monotone improvement.** Same-reviewer
  finding counts need not fall from round to round, because each repair round
  can open the next round's findings and an adversarial reviewer rarely comes
  back empty. Only the convergence measures in
  [`references/review-convergence.md`](references/review-convergence.md)
  distinguish progress from churn; a finding count alone never does.
- **This skill never edits the milestone plan.** Record the owner decision or delegated
  ruling before proceeding beyond its gate.
