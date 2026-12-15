# Unit U3 spec: the vocabulary catalogue and the confirmation gate (phases OQ1b, OQ2c)

Governed by plan r4 section 4, "OQ1b" and "OQ2c", and plan amendments 1 to 5.
This spec does not restate them. Dated 2026-12-14.

## Obligations

| # | Obligation | Source | Test |
|---|---|---|---|
| O1 | A closed list's catalogue is a declared reference population; how GND knows it is settled here (plan question 6) | OQ1b | C1 |
| O2 | `gnd extract --value-lists` carries, for each value, its definition, aliases, exclusions and examples, with the list's status and modality: 16 fields for the amended list | OQ1b gate 1 | C2 |
| O3 | `gnd catalogue check MODEL`: exit 0 on the full catalogue, exit 1 naming exactly the value whose definition is missing, exit 3 on a malformed catalogue | OQ1b gate 2 | C3, C4 |
| O4 | Reference-owned fact types leave `header_template.covers` (0 of 2), stay out of the projection, and are marked fixed in the verbalization (2 of 2), with or without `--value-lists` | OQ1b gate 3 | C5 |
| O5 | A bundle of a model with no reference population keeps its bytes; pinned bundles of models that declare one are listed with their changes | OQ1b gate 4 | C6 |
| O6 | Finding 15's strict target passes and loses its mark; findings 1 and 2 (definition half) read their ledger data | B5, A8 | C7 |
| O7 | A decisions file (confirm, keep with a reason, reject) and `gnd ontology run decide ROOT --decisions FILE` | OQ2c | D1 to D3 |
| O8 | The reviewed file holds exactly the confirmed rules, `user-supplied` and `confirmed`, with modality and proposal id; the kept rule stays proposed with its reason recorded; the rejected rule leaves the root; the root includes the file by pin and validates | OQ2c gate 2 | D2 |
| O9 | A changed or missing reviewed file makes `gnd validate` exit 3 | OQ2c gate 3 | D4 |
| O10 | Second checkpoint: 3 confirmed rules, the first 2 unchanged; the pin is the new digest; a growth proposal that repins is refused `evolve:unattended-repin` | OQ2c gate 4 | D5 |
| O11 | `gnd verify` exits 1 on the `gross_bookings` population against the decided root, and the list is in the strict vocabulary | OQ2c gate 5, T03 | D6 |
| O12 | `gnd check` on P-no-measure exits 0 with exactly 1 warning, from a `confirmed`, `user-supplied` rule | OQ2c gate 6 | D7 |
| O13 | Unattended source rules unchanged; hostile decisions files exit 3; a time-bound test on the reader | OQ2c gate 7, B9 | D8, D9 |
| O14 | One normative home per format (B7); a test on an unrelated model per check or reader (C1 of amendment 3); the component index | B7, C1, E2 | C8, D10, G1 |

**Deferred to U4 (A3).** OQ2c's first gate item reads `run checkpoint` and
its packet, which OQ1d delivers in U4. U3 does not pull OQ1d in (A1). U3
ships the function the packet will call and tests its counts (4 pending
before, 0 after); the gate item on the packet is U4's. Open question U3-Q1.

## Today's behaviour (probed by running today's commands, commit `02a411b2`)

| # | Statement | Status | Probe |
|---|---|---|---|
| S1 | On the repaired model `gnd extract --value-lists` exits 0; `covers` lists all six reference-owned fact types; the verbalization lists their readings with no mark; no definition text is in the bundle | measured | `gnd extract repaired/model.orm.yaml --value-lists --out DIR` |
| S2 | `header_template` is the one owner of `covers` for `gnd extract` and `gnd verify`; `gnd codegen` refuses a model with reference populations | measured | read `extract/bundle.py`, `export/verification_service.py`, `codegen/service.py` |
| S3 | A version-4 file whose source is not unattended validates with `provenance.spans`, `added_at_step` and a `proposal` key on a `user-supplied`, `confirmed` rule | measured | a hand-made file, `gnd validate`, exit 0 |
| S4 | The grown root, with `measure`, `observation`, `observation_id` and `observation_has_measure` moved to such a file and included by pin, validates; the INCLUDE line counts 2 confirmed rules | measured | hand-made root, `gnd validate`, exit 0 |
| S5 | Against that root `gnd check` reports 1 fail (value, confirmed) on the `gross_bookings` population, and 0 fails, 1 warning (mandatory, confirmed, user-supplied) on P-no-measure | measured | `gnd check ROOT POP --allow-vacuous --format json` |
| S6 | The grown model proposes exactly 4 rules, none with an `id` | measured | read the model |
| S7 | `evolve apply` writes a model as compact JSON whatever its suffix | measured | first bytes of `grown/model.orm.yaml` |
| S8 | Which pinned bundles belong to models that declare a reference population | assumed | the focused consumer tests decide; the record lists each |

## Design in brief

### The catalogue (module `gnd.catalogue`, checking layer)

**How a catalogue is known (question 6): by role name.** A *catalogue fact
type* of a String value type T is a binary fact type that a reference
population owns, with one role played by T and the other named
`definition`, `alias`, `exclusion` or `example`. No format changes (B8).
A list is each type-wide String value constraint on T, whatever its status.
A list is *catalogued* when T has a `definition` fact type.

**Check.** For each catalogued list: `missing-definition` for an allowed
value with no definition row; `unlisted-value` for a catalogue row whose
value the list does not allow; `several-definitions` for a value with two.
Exit 1 if any, else 0. A list with no catalogue is reported as such and does
not fail. Rows come from the model's bound reference context, read once. A
catalogue role that declares `redact` is reported `protected` and its text
is never read out. Exit 3 when the model or a reference file is refused.

**Bundle.** With `--value-lists` the vocabulary block gains one line per
value of a catalogued list, every string through `json.dumps`:
`String catalogue for "T" value "v" (status S, modality M): definition "..."; aliases [...]; exclusions [...]; examples [...]`.

**Scope.** `fact_type_scope` gains a second reason, for reference-owned fact
types; `header_template` and `applicable.json` follow it. The
population check that reads the scope keeps its present rule for derived
fact types only. The verbalization adds, under a reference-owned reading,
`  Fixed supplied facts: not extracted from documents.`; the guidelines file
adds the same as a bullet.

### The confirmation gate (module `gnd.decisions`, entry layer)

**Proposal id.** A rule's `id` when it has one; else `rule-` and 16 hex
digits of the SHA-256 of the canonical JSON of its host and its defining
fields (all but source, status, modality, rationale and provenance). A rule
that changes gets a new id.

**Decisions file, `gnd-decisions-v1`.** `root_sha256` (the root the
decisions were taken on), and `decisions`: each names one pending rule, by
`proposal` or by a `rule` locator (host and fields that must match exactly
one pending rule), with `decision`; `modality` for confirm; `reason` for
keep.

**Decide.** The root must be unattended. Pending rules are the proposed
rules the root owns (inline, top-level, attached) without a standing keep.

- *confirm*: the rule moves to the reviewed file as `user-supplied`,
  `confirmed`, the decided modality, keeping its spans and adding
  `added_at_step` and `proposal`. Its host moves with it: the fact type of
  an inline rule, the object type of a type-wide rule, every fact type a
  cross-fact-type rule cites; then the closure: role players, reference
  value types, supertypes, and the fact types a moved derivation reads.
  Other proposed inline rules of a moved fact type stay root-owned under
  `fact_type_constraints`. A rule attached to a fact type of another include
  cannot be confirmed here: exit 3.
- *keep*: the rule stays; the reason goes to the decision log.
- *reject*: the rule is removed from the root; the log keeps it.

The reviewed file is `<stem>.confirmed.orm.json` beside the root, include id
`confirmed`, version 4. A later decide appends to it; earlier rules keep
their bytes. An include of that id whose digest the log does not hold is
not overwritten: exit 3. Before anything is written the candidate root and
file are composed in a staging directory and validated; a refusal exits 3
and changes nothing. Then: file, root, log, each by atomic replace. The
tool writes the pin itself. The log, `<stem>.decisions.json`
(`gnd-decision-log-v1`), holds every checkpoint's decisions with ids,
reasons and digests.

**Why the closure is complete.** It is a fixed point over five finite
"needs" relations of the model (role player, reference value type,
supertype, derivation body, cited fact type); the staging validation is
the proof on each run, since an include must validate standalone.

## Decisions (delegated)

| # | Decision | Reason |
|---|---|---|
| D1 | Role names, not a side file, identify a catalogue | No format change and nothing new to pin; the reference population is already bound by digest |
| D2 | Only a missing definition, an unlisted value and a doubled definition fail | The plan names the first; the other two are the same disagreement seen from the catalogue |
| D3 | `covers` follows `fact_type_scope` | One policy walk; `applicable.json` then agrees with `covers` |
| D4 | Rules are named by a content id or a locator | Unattended rules carry no id (S6) |
| D5 | Keep reasons live in a decision log beside the root | The model format has no field for them (B8) |
| D6 | Commands: `gnd catalogue check`, `gnd ontology run decide` | Plan question 10 |
| D7 | A rejected rule is not written to `rejected_proposals` | The plan says it leaves the root; whether growth should read rejections is U3-Q2 |

## Tests

`tests/test_oq1b_catalogue.py` and `tests/test_oq2c_decisions.py`, under the
planning guard.

- C1 catalogue recognition on small made-up models: role order swapped, two lists on one type, a `definition` role beside an unlisted type, a non-reference fact type of the same shape.
- C2 repaired model: 16 fields in the bundle with status and modality; T01's datum.
- C3 full catalogue exit 0; one definition removed, exit 1 naming that value only (T02's datum); unlisted and doubled values.
- C4 malformed catalogue (digest, shape, unknown fact type) exit 3; a `redact` role prints no text.
- C5 covers, projection and fixed marks; blind and disclosed.
- C6 a model without reference populations: bundle bytes equal before and after for the shipped pins.
- C7 OQ0 module: X15 unmarked; ledger rows for findings 1, 2 and 15.
- C8 unrelated models: `tests/fixtures/reference-corpus/dispatch/model.orm.yaml` and `tests/fixtures/v71/phase3/dispatch/model.orm.yaml`: check exit 0, no list catalogued, reference-owned fact types out of `covers` and marked fixed.
- D1 reader: both ways of naming a rule; ambiguous or unknown locator exit 3.
- D2 first checkpoint on the grown root: the gate's counts; pending 4 then 0.
- D3 small made-up roots: cross-fact-type rule, subtype closure, derivation closure, sibling rules attached, sample rows moved.
- D4 changed and missing reviewed file: `gnd validate` exit 3.
- D5 second checkpoint; first two rules byte-equal; repin proposal refused.
- D6, D7 the two populations.
- D8 hostile files exit 3; nothing written on refusal.
- D9 time bound on the reader at its size cap.
- D10 unrelated model: `tests/fixtures/unattended/conforming.orm.yaml` and `tests/fixtures/unattended-model-growth/ug3/models/rounds.orm.yaml`, decisions made up under `other-domain/`.
- G1 reference pages name every key and outcome; `formats.md` links them.

## Size

Estimate, hand-written lines: 1,900 (catalogue 220, extraction changes 70,
decisions 480, commands and registration 140, two reference pages 230,
tests 760). Stop line 3,800 (A5). Record 019's lesson 1 applies: the
estimate is not relied on beyond the stop line.

## Out of scope

The checkpoint packet (U4); acceptance (OQ3d); the completeness review of a
vocabulary against needs (OQ3a).
