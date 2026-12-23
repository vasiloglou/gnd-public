# Register a trial

The registrations below use roadmap state. With selected native milestone
`dvt-execution`, use the approved `trial_of` track as the registration,
the committed asset and code inventory from `milestone wave-rehearse` and
the separate human spend marker. Inspect the project's named no-cost rerun
and both modes before recording its actual result. Compare the same inputs
at `wave-start` and `wave-resume`. Keep every write in that wave outside
the rehearsed code and assets. Keep trial work in its own clone.
Only a reviewed substitution with `wave-audit --adopt` and an exact adoption
decision can enter the combined result. Both candidates remain reachable
as parents of the landing. Confirm permission to share them before selecting
a trial. Keep private observations and logs outside the commits.

When a trial is proposed, record its question, the frozen asset it uses and
the command that reruns it. New phase contexts declare `trial_home`, relative
to the project root. Register a trial with the phase tool from the project
root. The response gives the experiment id.

```sh
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py trial --new --phase 04 \
  --question "Does the replay produce the expected report?" --asset data/sample.json \
  --rerun "${CLAUDE_PLUGIN_ROOT}/bin/dvt-python scripts/replay.py"
```

Add `--branch` when the trial needs its own branch. A paid trial needs
`--paid --decision DEC-NNN` referencing an existing project decision.
For a GND experiment, put the evidence and `CONCLUSIONS.md` in the trial
folder. Resolve the questions, cite files within that folder and declare
the disposition. Record the close with `trial --close EXP-ID --phase 04`.
A native close records the question outcomes as its result unless you supply
your own `--result`.
A kept method cites that trial id and an evidence folder inside the home.
`status --phase 04` lists trials and branches. `check --prove 04` checks
the method record against registration and close evidence.

Keep one visible `### Method record` with one pipe table. For example, a
sample inside a tilde fence used to hide a later failed method. Now both
checking and trial facts select the visible method. Fences, HTML comments
and four-column indentation keep examples out of the record. Escape a
literal pipe with a backslash or put it inside a matched code span. Keep
each row on one line with exactly the header's number of cells. Required
controls reject competing records. Put claim controls under section 4 and
keep nested goal tables within Goals and targets.

Native experiments and the rule judge use the components checker's
`gnd_command` setting. Install the pinned GND release for these checks.
Without GND, a trial
uses a marked plain folder and a local registration. Give its result and
disposition on close. The plain-folder digest covers the recorded result text.
Other files in the folder can change independently. Native conclusions carry
the question resolutions and evidence references that GND validates.
In an unpaid, plain-folder phase, `check --prove` checks the method table
and prints a note when GND is unavailable to judge the trial rules.
Existing contexts without a trial home retain their old method-record format.

Trial writers share `.trials.lock` in the trial home. Leave the file in
place between commands so concurrent writers use the same lock. To keep
it out of Git status, add `/.trials.lock` to that directory's `.gitignore`.

## Prove configuration

Use UTF-8 with LF or CRLF. Put an exact `---` on the first line and another
on its own line before the body. Body examples cannot turn a check on or off.
Write each setting once at the left margin. Spaces and tabs around the colon
are optional. A space or tab before `#` starts a comment outside quotes.
A hash inside a path such as `data/#04` stays in the path.

Keys and values may be plain, single quoted or double quoted. Double a
single quote inside single quotes. Inside double quotes, escape only a
double quote or backslash with a backslash. Use one flat scalar per line.
Lists, aliases, block values and continuations are unsupported for these
settings. Unrelated metadata may have indented continuations.

In CONTEXT use `trial_home`, `claim_controls: required`, `challenge: advisory`
or `challenge: required`, and `challenge_replays: propose` as needed. In
prove.md use `prove_format: 2` for trials. A duplicate, misplaced or malformed
selector stops the check even if one spelling is quoted.

In CONTEXT append a registered trial ID to `fault_plan_` or `inheritance_`.
Use `EXP-`, three ASCII digits, a hyphen and a lowercase ASCII letter or
digit, then lowercase ASCII letters, digits or hyphens. Supply exactly 64
lowercase hexadecimal digits. Reserve every fault plan key. After
`inheritance_`, reserve EXP in any case followed by a nonletter or the end
of the key. Names like `inheritance_notes` remain ordinary metadata.

An invalid or repeated binding prevents support and replay proposals for
that trial. An unrecognizable trial ID blocks all proposals. Advisory mode
reports binding problems in notes. Required mode exits 1.

## Frozen challenges

A matched pair can miss every branch boundary. List variants before
generation. Use `trial_home`, format 2 and a separate registered trial
for each seed. Close the trial as kept with its result unchanged. The
following setting in CONTEXT is independent of claim_controls.

- Omit `challenge` or use `challenge: advisory` to report supplied evidence
  in notes without changing the prior exit. No report is needed.
- Set `challenge: required` to require each method's report. Missing,
  invalid or incomplete evidence exits 1. Other mode values exit 1.
  Use one flat setting. The key and value may each have matching single
  or double quotes. Separate a trailing comment with whitespace.
- A frozen corpus has zero executed cases. Even full variant coverage
  reports `inadequate_measurement`. No product comparison is possible.

Freeze these regular UTF-8 JSON files in the trial directory before any
subject runs. Use unique keys and finite numbers. Never overwrite a run.
Retain the original report digest separately for replay. The reader checks
bindings within the supplied files. It cannot detect a coordinated rewrite.

1. In `manifest.json` set version 1, nonnegative integer seed, obligations,
   cases and uncovered arrays. Each obligation has a unique id, rule_sha256,
   a nonempty scope object, a required list of distinct variant names and
   dependencies with model, generator, adapter, decisions and gnd digests.
2. Each case has id, obligation, variant, origin (authored or generated)
   and input_sha256 of the canonical input object. Generated cases also
   have constraint, class (conforming or violating), population_sha256
   and sidecar_sha256. Bind one pair of files per class, named after the
   class with .json and .meta.json suffixes. Preserve the GND population
   and sidecar. Check the constraint independently before admission.
3. Hash the canonical case object without id or either raw artifact digest,
   adding seed and the obligation's dependencies, to derive id. Normalize
   fact rows by sorting canonical bytes with duplicates retained. Canonical
   means UTF-8 JSON with sorted keys, compact separators and literal Unicode.
   All digests are lowercase SHA-256. Keep timing and paths out of IDs.
4. For each missing variant include one uncovered entry with obligation,
   variant, reason, count 0 and denominator equal to the number required
   for that obligation. Record time and truncation outside the manifest.
5. Key `challenge-inputs.json` and `challenge-expectations.json` by exactly
   those case IDs. Only the first supplies subject inputs. The second
   holds independent allow, deny or unknown answers. A constraint violation
   alone says nothing about the application outcome.
6. Write `challenge.json` last with version 1, trial and the raw file hashes
   manifest_sha256, inputs_sha256 and expectations_sha256. Check the method
   and kept close first, then hashes, IDs, coverage and measurement adequacy.
   The reader never runs the generator or application.

## Measuring variations

An unchanged decision can mean that the adapter discarded the variation.
Freeze distinct rendered bytes and the predicted relation before measuring.
Never send an answer, an oracle observation or a class label to the subject.

1. Keep the frozen challenge unchanged. In the same trial freeze
   `experiment.py` (adapter) and `subjects.py` (subject source). Write
   `variation-inputs.json` and independent `variation-expectations.json`
   keyed by variation ID. Apply the frozen challenge file and digest rules.
2. In `variations.json` record version 1, manifest_sha256, adapter_sha256,
   inputs_sha256, expectations_sha256, required and cases. The nonempty
   required list names the transformations per obligation. Each row has id,
   source (original case ID), variant, relation and canonical input_sha256.
   Use base with identity for every original, then distinct transformations
   with preserve (same answer) or reverse (allow swaps with deny). Derive id
   by hashing the canonical row without id plus manifest_sha256 and
   adapter_sha256. A dropped variant remains in the denominator.
   Within each source, the base and every variation must have distinct
   rendered input digests.
3. Write `observations.json` with a rows array of id, subject, manifest_sha256
   and observed (allow, deny or unknown). The first two subjects are
   reference and ignore-branch. Count one result per case and subject.
   Missing execution never means unknown. Count every candidate against the
   budget. A run cut short must retain what it observed.
4. For every mismatch preserve the original. Recompute the expectation
   independently for each candidate. Keep the shortest canonical input
   reproducing the same subject and expected and observed answers, breaking
   ties by canonical bytes. Enumerate deletions of optional note and events
   within the declared bound. A crash cannot substitute for the discrepancy.
   Write `reductions.json` with rows containing id, source, original_input_sha256,
   subject, transformations, reduced, expected and observed. Replay remove-note
   and remove-event-N in sequence with zero-based indices. Keep an empty
   sequence if the original is minimal. If the search runs out of budget,
   keep the best replay so far, mark its row with `incomplete: true` and
   mark execution truncated. Exclude it from the completed reduction count.
5. Write `execution.json` last with version 1, trial, manifest_sha256,
   variations_sha256, subjects_sha256, observations_sha256, reductions_sha256,
   truncated (boolean) and seconds including generation. Do not overwrite.
   The checker verifies file links, identities, relations, result counts
   and reduction lineage without executing saved files. It cannot certify
   that a subject actually ran or that a reduction was minimal.
6. Report inadequate_measurement before judging a product when coverage,
   execution or fault validation is incomplete. Keep mismatches visible.
   Execution alone still lacks fault validation. Advisory preserves prior
   exits. Required exits 1 while any of these obligations remain.

## Validating a measurement

A faulty subject can disagree on a case unrelated to its intended fault.
That difference earns no credit. Before execution, designate the exact
case, its independent answer and the predicted faulty decision. Keep the
same case set across subjects and never give them the key. Work on
isolated fixtures. Never change a user's application to simulate a fault.

1. After freezing the variations and before measuring, write
   `fault-plan.json` in the trial directory. Include version 1, trial,
   manifest_sha256, variations_sha256 and subjects_sha256 as for execution,
   candidate (reference or a distinct product name) and a nonempty controls
   list. Each row contains a unique fault name, case (variation ID),
   expected and faulty. The independent answer must equal expected and
   differ from faulty. No fault can also be the reference or candidate.
   Retain the plan's raw digest outside the run before using results.
   In CONTEXT front matter bind it under `fault_plan_<trial-id>`, for
   example `fault_plan_EXP-001-trial: <lowercase SHA-256>`.
   Use a flat key and digest. Either may have matching single or double
   quotes. Separate a trailing comment from the digest with whitespace.
   A conflicting binding invalidates its own trial. Other trials retain
   their own bindings. Required mode still refuses the phase.
2. Keep the execution and reductions intact. Supply `fault-observations.json`
   with a rows list of id, subject and observed for each additional
   subject and case. Reuse the original reference and ignore-branch rows.
   Keep each pair once. Never convert a missing result or crash to unknown.
3. Write `validation.json` last with version 1, trial, execution_sha256,
   plan_sha256, observations_sha256 (of fault-observations.json) and
   withheld (distinct variation IDs to exclude in a separate negative
   control, or an empty list). Use the same file and digest rules as the
   frozen challenge. No report field supplies a trusted score.
4. Verify earlier gates, trial, links, IDs, roles and the independent plan
   digest. A designated fault is detected only when the reference agrees
   and that fault produces the exact predicted difference on its case.
   Report survivors, untested cases and mismatches. Recompute the withheld
   view without shrinking the denominator or changing the primary score.
5. Report inadequate_measurement first for incomplete coverage, missing
   results or plan binding, truncation, reference errors or undetected
   faults. Otherwise a wrong candidate yields product_defect, and full
   agreement yields supported within the declared scope. Unknown agreement
   establishes uncertainty handling only. Advisory preserves prior exits.
   Required exits 1 on malformed evidence or any outstanding obligation.
   Only supported results for every method can leave an earlier exit 0
   unchanged. An earlier refusal always stands.

## Proposing a regression

Two different cases can shrink to identical input. Keep both origins so a
reviewer can trace either failure to the rule it tested. To request suggestions,
add one flat `challenge_replays: propose` line to phase CONTEXT frontmatter.
Omit it for ordinary checks. A duplicate or unsupported value exits 1.

Run `check --prove NN` with JSON output. Read `data.notes` even on failure.
Each `replay proposal ` prefix introduces one compact sorted JSON object,
ordered by trial, variation ID and subject. The check only reads evidence.
It keeps its advisory or required verdict and all prior issues. A gap in
another case can still withhold support.

The trial must be local, registered, kept and unchanged. The checker verifies
the manifest, execution, saved transformations and any validation report
before offering a case. It requires a completed reduction of a mismatch
with a distinct subject and an agreeing reference on that input. A reduction
can need zero deletions. Truncation, missing reference observations, reference
errors and unverified reductions cannot supply that replay. Additional fault
observations by themselves have no reduction.

Version 1 records `trial`, `seed`, `obligation`, `rule_sha256` and the original
`dependencies` (model, generator, adapter, decisions and GND). The separate
`adapter_sha256` identifies the variation adapter. File digests
`manifest_sha256`, `variations_sha256`, `subjects_sha256`, `reductions_sha256`
and `expectations_sha256` bind the original manifest, variations, subjects,
reductions and variation expectations. Keep the complete reduction as
`replay`, including its original identifiers, input digest, transformation
list, reduced input and both decisions. `replay_sha256` and `expected_sha256`
hash the replay and expected decision respectively as compact, sorted JSON
in UTF-8 without ASCII escaping. File digests hash the original bytes.

Check the source and decision independently before copying the reviewed
object into a fixture. Follow the regression procedure in specify.md.
Proposals grant no approval and never edit a lock.

## Reusing scope from an earlier phase

Copying a method row cannot show whether a new rule was measured. For
ordinary narrative inheritance keep the existing procedure. For verified
reuse, use a fresh format 2 method with its own registration in the new
phase. Never put a foreign trial ID in the local method table. Keep any
local claim controls, conclusions, paid decisions and approval gates.

1. Choose one reviewed, kept source trial per import. Verify its Git
   revision, recorded plan pin and original results. Copy the original
   challenge, execution and validation files and every linked input, sidecar,
   subject and adapter intact to `inherited/<source-trial-id>/` within the
   new trial. The name must be the original trial ID. Never follow links
   or chain imports. Local IDs can recur across phases.
2. Freeze `inheritance.json` in the new trial before any focused measurement.
   Use version 1, the local `trial`, a `source` object and a nonempty
   `obligations` array. Use the frozen challenge JSON rules above. In
   `source` put the earlier canonical numbered `phase` (such as `"04"`),
   original `trial`, full lowercase Git object ID `revision` (40 or 64 hex
   digits), and raw SHA-256 digests `challenge_sha256`, `validation_sha256`
   and `plan_sha256` of challenge.json, validation.json and fault-plan.json.
3. Each requested row has the exact manifest obligation fields plus
   `source_sha256`. For a matching ID, hash the canonical JSON object with
   keys `source` (the entire source object) and `obligation` (the original
   manifest row). For an ID absent in the original use JSON null. The
   linked roots bind both the original observations and the control plan.
   Change the rule or dependency digests when product behavior, transformations
   or controls change. A revision alone cannot establish equivalence.
4. In CONTEXT frontmatter set `inheritance_<local-trial-id>` to the raw
   SHA-256 of inheritance.json. Use the flat quoting rules for fault plans.
   To measure a new or changed obligation, put its ordinary challenge and
   measurement files in the local trial root. Give the local fault plan its
   own pin. Close the local trial as kept and run `check --prove NN`.
   This command reads supplied data only. It cannot authenticate a source
   revision or detect replacement of the trusted pins.

The checker verifies registrations, roots, row links and the original
measurement before comparing IDs. It reports the prior classification for
each request, local verdict, reused fraction and remaining IDs.

- **unknown** means a scope contains a null dimension. Clarify it first.
- **untested** means no source row or an inadequate matching measurement.
- **changed** names differences in the rule digest, dependencies, required
  variant set or scope. Compare complete structured values. Object key order
  is immaterial. Array order and JSON types matter.
- **covered** means the matching scope was adequately measured. A defect
  remains a defect. A joint measurement verdict applies conservatively to
  each matching row.

A valid focused measurement can discharge just the named obligations.
Unrelated local rows and conflicts are invalid. Missing or inadequate
evidence takes precedence over defects. Only full agreement earns support.
Advisory mode reports problems without changing prior exits. Required mode
refuses missing, invalid or unsupported methods. Only local reductions can
supply local replay proposals. Without import files or bindings, existing
challenge checks continue unchanged. Upgrade both the reader and instructions
before selecting import checks. Earlier readers cannot enforce this format.

## Paired claim controls

A lending check that always allows can look right on an active member.
Before measuring, write down a case that must fail too. To require this
pair, set `claim_controls: required` alongside `trial_home` in the phase
CONTEXT front matter. Omit the setting for existing behavior. Use
`prove_format: 2` in prove.md. Under §4 add the template's single
`### Claim controls` table. For each Go and measured Pivot in the Goals
and targets section of CONTEXT, including its subsections,
supply exactly one method row and one binding with the same goal and
registered trial id. Use the lowercase SHA-256 of the exact controls.json
bytes. A shared trial repeats that digest for all its retained goals.

For example, save these three UTF-8 JSON objects in the kept trial's own
directory. Use regular files without links. Replace each digest placeholder
with the lowercase SHA-256 of the named file's raw bytes. Keep only these
fields, with unique keys and nonblank text.

1. Write opaque case inputs in `inputs.json` before running the subject.

   ```json
   {"a":"active member","b":"inactive member"}
   ```

2. Record independent answers in `expectations.json` before measuring.

   ```json
   {"a":"allow","b":"deny"}
   ```

3. Write the observed results in `controls.json`.

   ```json
   {
     "version": 1, "trial": "EXP-001-trial",
     "inputs_sha256": "<inputs digest>",
     "expectations_sha256": "<expectations digest>",
     "claims": [{
       "goal": "G1", "hypothesis": "Only active members may borrow",
       "scope": "One available copy at one branch",
       "falsifier": "An inactive member borrows", "limits": "No renewals",
       "controls": [{"id":"a","observed":"allow"},{"id":"b","observed":"deny"}]
     }]
   }
   ```

Use one claim per retained goal, both labels per claim and each case id
exactly once across the trial's claims. The same ids must appear in all
three files. Keep failed explorations and killed goals in raw results and
conclusions. For a Pivot, bind the measured replacement and preserve the
earlier evidence separately. Keep the usual deferrals and owner decisions.

`check --prove NN` checks registration, kept close, file bindings and
agreement even for a plain folder. Missing evidence, a mismatch or an
inconclusive `unknown` observation exits 1. The oracle summary cannot
override the files. This checks structure only. It neither runs the subject
nor establishes who wrote the answers or when.

## Rehearse a paid launch

A project that declares paid entry points configures a zero-cost rehearsal
command, its code paths, a minimum number of distinct assets, and a safe probe
command for each launch mode. Start and resume are distinct modes. Run a
rehearsal from its registered trial. Supply the same structured request to
the check in the launcher before dispatch.

The declared paths follow Git's inventory. Track every input whose changes
must invalidate a receipt. Nonignored, untracked files in a declared
directory make it dirty. Git-ignored, untracked files are outside the digest.

```sh
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py rehearsal --record \
  --phase 04 --entry report --request '{"report":"sample"}' --asset data/sample.json \
  --mode start --mode resume --trial EXP-ID
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py rehearsal --check \
  --phase 04 --entry report --request '{"report":"sample"}' --mode start
```

Use `--asset` for each distinct input required by the configured minimum.
The rehearsal command receives the invocation metadata in
`DVT_REHEARSAL_INPUT`. Rehearsal receipts are bound to the phase, request,
modes, assets and declared code. Recording another mode keeps the earlier
receipt. A launch needs one receipt that covers its request, mode, code and
asset minimum together. Before Verify, pass `--dec DEC-NNN` to the launch
check with the id of the decision that authorizes the early launch.

When the owner authorizes a launch with a missing receipt, commit a JSON
file under the phase directory's `rehearsals/overrides/`. For example,
this record covers the start mode for one report request. Set `files` to
the entry's declared paths and `decision` to an existing decision id.

```json
{
  "version": 1,
  "phase": "04",
  "entry": "report",
  "request": {"report": "sample"},
  "mode": "start",
  "files": ["scripts/replay.py"],
  "reason": "The owner approved this sample run while its rehearsal fixture is unavailable.",
  "decision": "DEC-001"
}
```

The checker prints the record, decision and reason when it uses an override.

Explicitly run `check --probe 04` to exercise the configured launch modes.
Each command must call the check and propagate its refusal. The transition
into Verify requires a matching recorded probe for every mode. The probe
observes the call and exit status. The adopter supplies the no-cost
rehearsal and a safe probe command.

The JSON envelope for `facts --trials --phase NN` holds the trial population
in `data.facts`. To inspect a paid request, use `rehearsal --facts` with
the same entry, request and mode as the launcher. The `data` object can be
given to `rules_check.py check --trials FILE --format json`. Run
`rules_check.py test --trials --require` to judge every shipped example.

## Identifier and replay syntax

Use ASCII digits for Prove phase identifiers, trial numbers, branch counters and decision identifiers.
For example, a register row beginning with `| DEC-００７ |` previously looked like
a decision to the facts reader. Use `| DEC-007 |` to name the decision.
Use a canonical earlier phase such as `03.1` for inheritance. Pins have
64 lowercase hexadecimal characters. Revision identifiers have 40 or 64.
A replay deletion such as `remove-event-0` addresses the current list
after earlier deletions. A leading zero in a longer index is invalid.
The installed checks compare the reported detection count and exercise
both advisory and required inheritance.
