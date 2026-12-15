# Unit U4 spec: the finder, the run tooling and the gap report (phases OQ1a, OQ1d, OQ2b)

Governed by plan r4 section 4, "OQ1a", "OQ1d" and "OQ2b", and plan
amendments 1 to 5. This spec does not restate them. Dated 2026-12-14.

## Obligations

| # | Obligation | Source | Test |
|---|---|---|---|
| O1 | A contained-parts signal: a fact type and the fact types whose role players include all of its role players are one group | OQ1a | F1, F2 |
| O2 | One group per reading pattern; no pair of an entity type and its own name type; no group made only of pinned elements | OQ1a | F3, F4, F5 |
| O3 | A reviewed keep leaves its group out until a member's evidence digest changes | OQ1a | F6 |
| O4 | The nomination reader accepts a group of fact types and a missing-entity proposal, each with located evidence; evidence that does not locate exits 3 | OQ1a | F7, F8 |
| O5 | Findings 7 and 8: the four strict targets pass and lose their marks; the reproductions are retired | B5 | F9 |
| O6 | `gnd evolve from-reply` turns each of the four replies into the committed proposal, with the ledger's reuse counts and dropped entries; applied in order they end at the grown model's digest | OQ1d gate 1 | R1, R2 |
| O7 | A run record: `gnd ontology run init`, `round`, `status`; four documents with digests and four model digests | OQ1d gate 2 | R3, R4 |
| O8 | `gnd ontology run checkpoint` writes a packet with the due reason, the finder's output, the gap report and the rules awaiting confirmation (OQ2c gate 1, carried as U3-Q1) | OQ1d gate 3 | R5 |
| O9 | `gnd ontology gap-report`: seven kinds, each with the ledger's items and count; the checkpoint is held, exit 1, while an item is uncleared | OQ2b | G1 to G3 |
| O10 | On the run of the repaired replies, with the ledger's decisions and resolutions, 0 uncleared items and the checkpoint exits 0 | OQ2b | G4 |
| O11 | A reply may declare a specification gap: the round is held, `run status` reports it, the model digest does not move; the rerun round previews with exit 0, applies, and the list cites the amended document | OQ2b, finding 13 | G5, G6 |
| O12 | Hostile replies, run records, packets, keeps, nominations and resolutions exit 3; time-bound tests on quote location, the run-record reader, the contained-parts signal and the nomination reader | B9 | H1, H2 |
| O13 | One normative home per format; a test on an unrelated model per new check or reader; the component index | B7, C1, E2 | X1, X2 |

## Today's behaviour (probed by running today's commands, commit `d9ef15f5`)

| # | Statement | Status | Probe |
|---|---|---|---|
| S1 | The finder gives 8 groups on the grown model, 5 of them noise; 0 of 7 contained pairs share a group; the pinned root gives 1 group of pinned elements | measured | reproductions R7, R8, R17 pass |
| S2 | The nominations file is refused with exit 3, for its `missing_entities` key and, without it, for a group of fact types | measured | R16 passes |
| S3 | `gnd evolve` has no `from-reply`; the committed proposals are made by `tests/support/oq_regression_build.py` | measured | R14 passes |
| S4 | The rerun proposal is refused: `constraint.populated.modify`, `provenance.spans neither` | measured | R13 passes |
| S5 | By the ledger's own rule (a fact type whose role players are all among another's, which has more), the grown model has 8 contained pairs, not 7: `firm_latest_reported_period` is inside `firm_reports_profit_attributable_to_owners` | measured | a script over the model's role players |
| S6 | The ledger holds no due reason, though the plan's gate reads one | measured | read the ledger |
| S7 | The four repaired replies, translated by the support builder and applied to the seed in order, give a model with the repaired model's fact types and 6 top-level rules; no entry is dropped | measured | a script over `growth/repaired/` |
| S8 | On the grown model 23 asserted fact types have no rule; `observation` and `division` are the entity types whose name type has no passage of its own | measured | a script over the model |
| S9 | Of the as-grown bindings, one need has a question constant its binding does not use (N06); one String type without a list is joined across fact types (`scale`) | measured | a script over the projected needs file |

## Design in brief

### The finder (`gnd.evolve.candidates`, `gnd.evolve.nominations`)

**Contained parts.** For each multiset S of two or more role players that
some root-owned fact type has exactly, the group is those fact types and
every root-owned fact type whose role players strictly include S. It is
emitted when it has at least one of each. Signal `contained-parts`, kind
`fact`, score 80. The search goes from each fact type to its sub-multisets,
charged to the item budget, so a wide fact type stops at the budget.

**One group per reading pattern.** The entity types that fill one slot of
one reading template are one `reading-substitution` group, joined through
shared members, where today each pair is a group. When every witness of
such a group lies inside one emitted `reading-shape` group, the pattern is
already reported: the substitution group is not emitted and the
reading-shape group carries the entity types under `substitutions`.

**Dropped.** A `near-name` pair of an entity type and the value type of its
own reference scheme. A group all of whose members belong to pinned
includes.

**Keeps, `gnd-finder-keeps-v1`.** `--keeps FILE` names groups a reviewer has
kept: `group_id`, `evidence_sha256` and `reason`. A group whose id and
evidence digest both match is left out of `groups` and listed under `kept`.
When the digest differs the group is emitted again with `keep_stale: true`.

**Nominations.** A group may name fact types (all members fact types, two
or more, any relation but `subtype`); its citations are resolved as today,
against each member's own located passages. The file may carry
`missing_entities`: `id` (not an element of the model), `rationale`, `roles`
and `evidence` of one or more spans, each of which must lie inside a
document given with `--document`. Accepted entries appear in the output: the
group with signal `nominated`, its `relation` and `allowed_actions:
["leave"]`; the proposals under `missing_entities`. The finder proposes no
change from either.

### From a reply to a proposal (`gnd.evolve.from_reply`)

`gnd evolve from-reply MODEL REPLY --document FILE --proposal-id ID --actor
A --at TIME --out PROPOSAL --round-file FILE`. The translation is the
support builder's, moved into the product: the rules of
`unattended-growth.md`, which stays the reply's normative home. The reply
reader is closed and bounded. The round file is today's `gnd-round/1`. A
reply with `specification_gap` (a note and a quote that locates) yields no
proposal: the command prints the gap and exits 0, and writes the round file.

### The run record (`gnd.runrecord`, commands under `gnd ontology run`)

`gnd-run-v1`, one JSON file beside the model, written whole with an
identity check. `init` records the ordered documents with digests, the
model path and digest, the interval, and optionally the needs file and the
document type. `round` appends one round: the document, the reply digest,
the round file's reuse and drops, the reply's open questions, and either
`applied` with the model digest now, or `held` with the gap, when the model
digest must equal the one before. `--rerun-of N` clears a held round;
`--amends ID` admits the amended document into the list. `status` prints
the documents, the rounds, and the next step by the rule the `gnd-ontology`
skill states (review when the interval is reached, when fact types share
role players, when entity types outnumber fact types, at the end; reconcile
when the model digest is not the recorded one; held while a held round has
no rerun). `checkpoint` writes the packet `gnd-checkpoint-packet-v1` and
exits 1 when the gap report has an uncleared item.

### The gap report (`gnd.gapreport`)

`gnd ontology gap-report RUN [--resolutions FILE] [--population FILE]`
prints `gnd-gap-report-v1`. Each kind is a rule over the model, the needs
file and the run record, stated without reference to the regression case:

1. a String value type with no value list, not the value type of a
   reference scheme, that a binding fixes with a constant or joins across
   two fact types, a parameter aside;
2. an entity type identified by one String whose name type has no located
   passage of its own; with a population, the instances that stand with more
   than one partner in a fact type that reads from the entity and has no
   uniqueness rule;
3. an asserted fact type no rule cites;
4. a fact type from which a need returns a value while a question constant
   of that need is used by no atom: the constant is in the name;
5. the needs of 4;
6. every open question of the run's replies;
7. a fact type from which a need with a question constant returns a value
   held by an entity type, when no fact type links that entity type to the
   run's document type.

An item is *cleared* by a resolution with a reason (`gnd-resolutions-v1`:
kept fact types, and a status per open question: resolved by a change, kept
with a reason, sent back as an amendment). Open questions without a status
are uncleared.

### The additive policy (finding 13)

A constraint MODIFY on a populated fact type that changes
`provenance.spans` is admitted when every span it adds cites a document the
model declares or the same proposal declares, and every other changed key
is admitted as today. The evolution contract's matrix row says so.

## Decisions (delegated)

| # | Decision | Reason |
|---|---|---|
| 1 | The ledger gains the eighth contained pair and its count becomes 8 | S5: the signal follows the ledger's rule, and a rule that left that pair out would be fitted to the list |
| 2 | The ledger gains the due reason `shared-role-players` | S6: the plan's gate reads it; the skill's rule gives it |
| 3 | `run round` is a fourth action beside the plan's three | a record of rounds needs a writer |
| 4 | Kind 4 and kind 5 are read from the needs, not from the wording of a fact type's name | a rule on words would be fitted to the measure names |
| 5 | The document type of kind 7 is named at `init`; without it kind 7 is `unchecked` | no format marks an object type as a document |
| 6 | A folded substitution group gives up its `merge` action; a reviewer who wants the merge nominates the pair | one report per pattern is the obligation |

## Tests

F1 to F9 finder and nominations, on the regression case and small made-up
models; R1 to R5 replies and the run; G1 to G6 the gap report, the held
round and the rerun; H1, H2 hostile inputs and time bounds; X1 unrelated
models (`tests/fixtures/unattended-model-growth/ug3/`, the dispatch models,
the ledger model under `other-domain/`); X2 pages and the index.

## Size

Estimate, hand-written lines: 3,900 (finder 350, nominations 130, replies
320, run record 480, gap report 460, policy 40, commands 220, pages 450,
tests 1,450). Stop line 7,800 (A5).

## Out of scope

The completeness review of a vocabulary (OQ3a); restructuring (OQ3c); the
readiness headline (OQ3b); a live growth run (OQ5).

## Ruling

Delegated approval (auto=true), 2026-12-14, under the owner's instruction
relayed by the starting session on that date ("continue: run units U3 to U7
... auto=true as before"). Scope: this spec for unit U4. It is not the
owner's reading of the spec.
