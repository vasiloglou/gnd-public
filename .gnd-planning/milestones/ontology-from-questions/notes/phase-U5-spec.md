# Unit U5 spec: specification mode (phases OQ3a, OQ3c, OQ3b)

Governed by plan r4 section 4, "OQ3a", "OQ3c" and "OQ3b", and plan
amendments 1 to 5. This spec does not restate them. Dated 2026-12-14.

## Obligations

| # | Obligation | Source | Test |
|---|---|---|---|
| O1 | A packaged skill `gnd-question-spec` with a worked example: a needs file and a vocabulary with definitions that pass the needs reader and `gnd catalogue check` | OQ3a | Q1 |
| O2 | A deterministic completeness review: a need's constant outside the closed list of the type it is bound to. One item, the deliberate gap, on the first list (exit 1); none on the amended list (exit 0) | OQ3a | Q2 |
| O3 | The skill inventory, the install links and the twins pass the guard list | OQ3a | guard list |
| O4 | The consolidation driver previews and applies a fact-level restructuring that introduces an entity type. On the grown model the preview names the ledger's added, removed and rewired fact types | OQ3c | C1, C2 |
| O5 | After the apply, `gnd needs check` passes N07 on the restructured model, and its binding returns the 2 wanted rows | OQ3c | C3 |
| O6 | A hostile decision exits 3; a time-bound test covers the restructuring preview | B9 | C4 |
| O7 | The checkpoint packet holds an outcome for each overlapping family: consolidated, tied by a rule, or kept with a reason. A family without one holds the checkpoint | OQ3b | S1, S2 |
| O8 | `gnd ontology run readiness`: the headline is the per-need result and the uncleared-item count; the document-support fraction and the kind grades appear only under diagnostics | OQ3b, finding 11 | S3, S4 |
| O9 | The repaired replies replayed: every need passes, 0 uncleared items, 0 pending decisions, 0 families without an outcome, readiness exits 0 | OQ3b | S5 |
| O10 | Specification mode in the `gnd-ontology` skill, with a replay example that runs with exit 0, and a how-to page | OQ3b | S6 |
| O11 | A test on an unrelated model for every new check, reader and action; one normative home per format; the component index | C1, B7, E2 | X1, X2 |

## Today's behaviour (probed by running today's commands, commit `a228388f`)

| # | Statement | Status | Probe |
|---|---|---|---|
| S1 | A decision with action `restructure` is refused, exit 3: the driver knows `leave`, `merge`, `demote-to-row` and `link-subtype` | measured | `python -m gnd.evolve.consolidation` on a copy of the grown model |
| S2 | For one model the driver offers the first eligible group, here a reading-shape group of six fact types, and refuses `--group-id`. The nominated group cannot be reached without deciding every group before it | measured | the same run, with the nominations file |
| S3 | On the grown model the finder reports 6 groups of fact types by structure (3 `role-players`, 3 `contained-parts`) and 3 by wording; on the repaired model 5 by structure | measured | `gnd consolidate candidates` on both |
| S4 | The eight fact types of the restructuring carry no sample row. One, `firm_acquired_stake_in_business_on`, carries a proposed uniqueness rule | measured | a script over the grown model |
| S5 | `gnd needs` has one action, `check`. On the repaired model with the projected needs it exits 0, and `gnd catalogue check` exits 0 | measured | both commands |
| S6 | Whether `gnd needs check` notices a constant outside a list | not measured | a copy of the repaired model with a narrowed list does not load: its reference files are pinned |
| S7 | `gnd ontology run` has `decide`, `init`, `round`, `status` and `checkpoint`; the packet has no family outcome and there is no readiness report | measured | `gnd ontology run --help`, unit U4's tests |
| S8 | A model changed by the consolidation driver makes `run status` say `reconcile`: the record follows only the decision log | read | `runrecord._followed` |

## Design in brief

### The question specification (`gnd-question-spec`, `gnd needs review`)

The skill's page gives the procedure: questions to needs, the closed
vocabularies with their definitions, the identity of each kind, required
parts, computed answers, and the wording the growth procedure reads. Its
`examples/` folder holds a small worked case on the regression questions'
made-up firms: a needs file, a vocabulary model with a catalogue, and the
same vocabulary with the amended list.

`gnd needs review MODEL NEEDS` reads each constant of each need, the
question's and the binding's, finds the roles its variable is bound to, and
where the role's player has a closed list reports a value the list does not
allow. The tie is the binding, not the constant's name. Format
`gnd-needs-review-v1`; exit 1 with an item, else 0. Its home is the needs
format page.

### Restructuring (`gnd.evolve.consolidation`)

A fifth action, `restructure`, on a group of fact types. The decision holds
no preview of its own. It holds a `restructure` body: the entity type to
introduce, other new object types, the fact types to add (in the model's
shape), the members to remove, and the members to rewire, each as a role and
its new player. The driver builds the proposal and the preview itself.

The checks: the group is of fact types; every removed or rewired fact type
is a member; every added fact type has a role played by the introduced
entity type, and so has every rewired one afterwards; nothing else changes.
A removed fact type with sample rows is refused: rows of an event entity
need a key the old rows do not hold, and that is a reviewer's work. Every
span of a removed fact type is kept on the introduced entity type. A
confirmed rule on a removed fact type refuses the decision; a proposed one
is dropped and named in the result.

`--group-id` selects a group for one model too (S2). `--preview-only`
prints the preview (`added`, `removed`, `rewired`, `introduced`,
`dropped_proposed_rules`) and writes nothing. A completed restructuring is
journalled with the same lists.

### Family outcomes, readiness and the record (`gnd.runrecord`)

A family is a group of fact types the finder reports by structure
(`role-players` or `contained-parts`), or a nominated group of fact types.
Wording signals are not families. Each family in the packet has one outcome:

- `tied by a rule`: a confirmed rule of the root's reviewed file names two or
  more of its members;
- `kept with a reason`: the keeps file holds the group with its present
  evidence;
- none: the family is listed under `without_outcome` and the checkpoint is
  held.

A completed mutation of a group of fact types in the consolidation journal is
listed as `consolidated`, with what it was consolidated into. Its members
are gone from the model, so the journal is the only place it can be read.
The record follows the journal as it follows the decision log (S8).

`gnd ontology run readiness RUN [--population] [--resolutions] [--keeps]
[--kind-report FILE ...]` writes `gnd-readiness-v1`. `headline` holds the
needs passed, failed and in all, the uncleared-item count and whether the
checkpoint is held. `diagnostics` holds the fact types cited by two
documents over all fact types, and the grades of the kind reports given. It
exits 0 when every need passes and nothing is uncleared, else 1.

The skill gains "Specification mode": the order of work, stop on a gap, the
six design checks and the command that enforces each, and the readiness
report. `examples/specification_replay.py` replays a small made-up run end
to end with the commands.

## Decisions (delegated)

| # | Decision | Reason |
|---|---|---|
| 1 | The completeness review reads a constant's type from the role its binding gives it | a rule on the constant's name would be fitted to the example |
| 2 | The restructuring decision carries the change, and the driver makes the preview | the plan gives preview generation to the driver; a reviewer cannot be asked to write a proposal by hand |
| 3 | The decision's group is a nomination of the eight fact types the ledger's decision touches. The committed nomination has seven; the eighth, `business_acquisition_consideration`, is removed by the decision and so must be a member | the driver changes nothing outside the reviewed group |
| 4 | A family is a finder group, not the ledger's reading of three. The grown run has 6 families without an outcome, and the ledger gains that count | the ledger's three are a person's grouping; no rule of the finder yields them (S3) |
| 5 | `consolidated` is tested on the grown run after the ledger's restructuring, and `kept` and `tied` on the repaired run. The plan asks for all three on the repaired run | the repaired replies grow the event entity directly, so that run has no journal to read (question U5-Q1) |
| 6 | The second document-support fraction is left out of the report | it needs held-out rows, which a specification run does not have |

## Tests

Q1, Q2 the skill's example and the review; C1 to C4 restructuring on the
regression case and on a made-up yard model; S1 to S6 families, readiness
and the replay; X1 unrelated models (the lending library, the yard); X2 the
pages and the index.

## Size

Estimate, hand-written lines: 3,000 (review 150, restructuring 450, families
and readiness 350, commands 120, skill, pages and example 700, tests
1,000, fixtures 230). Stop line 6,000 (A5).

## Out of scope

Forms over several firms (OQ2d); populate and extract (OQ3d); scores in the
readiness report (OQ4b); a live run (OQ5).

## Ruling

Delegated approval (auto=true), 2026-12-14, under the owner's instruction
relayed by the starting session on that date ("carry on with U4 ... and then
go through U5 to U7 under amendment 5 without waiting for me"). Scope: this
spec for unit U5. It is not the owner's reading of the spec.
