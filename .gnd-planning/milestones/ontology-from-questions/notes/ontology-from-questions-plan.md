# Ontology from questions

Draft r4, 2026-12-13 · amends r1 (approved in 001-plan-gate.md, sha256
`59673b12…1c86`) with the fixes of three reviews: of r1 (002-plan-gate.md,
applied in draft r2, sha256 `50e81efc…a7ea7`), of r2 (004-plan-gate.md,
applied in draft r3, sha256 `b91244aa…d657`) and of r3 (006-plan-gate.md,
applied here) · the owner chose each amendment on 2026-12-13 · **r4 awaits
the owner's plan gate** · auto=false. Planning only: no phase has started and
no code has changed.

In this plan, "the milestone folder" is
`.gnd-planning/milestones/ontology-from-questions/`; this plan and the specs
live in its `notes/` subfolder.

**Goal.** A person hands GND a set of questions, or their data needs, and gets a
model that is ready for extraction and rules, with evidence for that readiness
produced before any paid extraction ([PP](source-plan-public.md) §2).

**Complete when**

1. Every phase OQ0 to OQ5 has an approved spec, an implementation, a focused
   gate, an independent diff review, a refactoring review and a numbered
   record.
2. OQ5's five cases answer exactly on the made-up reports, end to end (PP §2,
   decision 6).
3. A milestone-close record carries the open-questions sweep and a close review
   at the project bar.
4. Each of the four publication groups (§8) can be built from `main` as one
   commit holding only published files, and that published-only tree passes
   the group's closure gate (§8). Building that tree locally for the check is
   part of the gate; publishing it, pushing and opening a pull request each
   need the owner's separate authorization.

`PP` is the owner's public plan, kept byte-identical in `notes/` as
[source-plan-public.md](source-plan-public.md), SHA-256
`b6cddb9d8e0a6039063d153b743b61db254f0147ee1f3febda12829c255dfb54`. It
came from outside this repository; question 1 asks whether it stays.

## 0. Binding design rules

The six standing rules of [project.md](../../../../.claude/skills/process-phase/references/project.md)
("Standing design rules") bind every phase. A spec discharges each rule by
name. The rules below are specific to this milestone.

| ID | Rule | Why |
|---|---|---|
| B1 | **Made-up material only.** Fixtures, tests, examples and skill text use invented firms, documents and questions. Nothing names the source project, its companies, its documents or its questions. Every proper name in a fixture is listed in the fixture's roster of invented names, and the roster check walks every string scalar of every fixture file (reports, specification documents, replies, proposals, models and their sample populations, question parameters, gold facts, populations), not only the gold facts. The check against the private names happens on the owner's side before a commit; that list can never enter this repository. | Owner ruling (brief); PP §8; review F07 |
| B2 | **Tests do not read `.gnd-planning/`.** Fixtures live under `tests/fixtures/ontology-from-questions/`. A test of this milestone that names or opens a path under `.gnd-planning/` is a defect. OQ0 adds two guards: an `ast` guard over `tests/test_oq*.py` and `tests/support/oq*.py` that refuses a `.gnd-planning` string constant and any import of `tests/support/planning_tree.py` or another support module that reads the planning tree; and a run-time guard, an autouse fixture for this milestone's tests that fails any file open under `.gnd-planning/`. | Owner ruling: specs, reviews and evidence stay private; review F07 |
| B3 | **Successor pins live under `tests/fixtures/`.** When a phase changes a function that a structure guard pins (the successor files read by `tests/test_rf5_commands.py`, `tests/support/rf9_ci_sources.py` and `tests/support/pyrel_application_successors.py`), its successor JSON goes under `tests/fixtures/ontology-from-questions/successors/`. `tests/fixtures/experiment-registry/` is the precedent. It never goes under this milestone's evidence. | Follows from B2; finding (b) |
| B4 | **A published file never links to a private file.** `check_references` in `tests/test_development_scaffold.py` requires every relative link in every `*.md` of the tree to resolve. A published record cites a spec or review in a prose code span with its digest, never as a link, and its frontmatter `evidence:` names only published files. Because the local tree also holds the private files, B4 is proved only on the published-only tree of each group's closure gate (§8). | Finding (b); the published set is smaller than the local set; review F08 |
| B5 | **Every gate is stated on the regression case.** OQ0 ships, for each finding, a reproduction that passes today. Where the target's interface already exists (`gnd validate`, `check`, `verify`, `extract`, `consolidate candidates`), OQ0 also ships the target test, marked strict `xfail`: the owning phase removes the marker and retires the reproduction, and a target that passes early fails the suite. Where the target needs an interface a later phase designs (C1, C4, C6, C8), OQ0 records the expected outcome as data in the defect ledger and the owning phase's test reads it. A target on an existing interface is also a ledger datum, with its reason recorded, when a strict `xfail` could not fail today (finding 3: a hand-confirmed model already blocks), when its mechanism is not yet chosen (finding 1 and the missing-definition half of finding 2: question 6), or when today's behaviour is not yet measured (the widening preview, OQ2b). | PP §5.2 "the regression case"; the defining defect class |
| B6 | **Readiness is a round trip, never a validation.** No new "valid" or "every need is held" exit counts as readiness. Readiness is C1's per-need result, and later OQ4b's scores. | PP §4 principle 1; finding 9 |
| B7 | **One normative home per format.** `representation-format.md` stays the home of derivation and aggregate semantics; `docs/reference/formats.md` cites it. The needs file, the vocabulary catalogue, the run record, the gap report and the confirmation decisions each get one home, named in the phase that adds it. | Standing rule 5; the stale Integer-only statement (§9, intake) |
| B8 | **No ORM format change beyond what a component needs.** Confirmation is a reviewed model file included by pin (decision 2). Definitions are a declared reference population (decision 3). | PP §2 "Not goals"; decisions 2 and 3 |
| B9 | **Agent output is untrusted input.** Growth replies, needs files, nominations and decision files are read by total functions with the cap applied to the read, and each such reader gets a time-bound test over the layer it adds. | Standing rules 1 and 2 |
| B10 | **Execution order is publication order.** Phases run in the order of §4 so that the commit closing a group contains exactly that group and the groups before it (§8). | Delivery ruling: squashed pull requests by group |

## 1. Scope, sources and authority

| Source | What it gives | Authority |
|---|---|---|
| [PP](source-plan-public.md) §1 to §7 | Problem, goal, findings 1 to 15, principles, components C1 to C8, skills, design checks, order of work, unknowns | Proposed targets; the findings are inherited claims (PP §7: three models agree, no person reviewed them) |
| PP §9 | Decisions 1 to 7 | Owner, 2026-12-12. Not reopened. |
| Session brief | Privacy, local-only delivery, the published set, the private set, fixtures under `tests/fixtures/`, no delegated approval | Owner, 2026-12-12 |
| [project.md](../../../../.claude/skills/process-phase/references/project.md) | Standing rules, guard list, review bar, record names, commit grammar | Repository |
| [milestone-record-format.md](../../../../src/gnd/skills/gnd-orm-core/references/milestone-record-format.md) | Record shape, append-only records, plan-gate and close records | Repository |
| Code at `69abaffb` (`main`, GND 0.7.2) | Baseline behaviour, §9 | Observed |

**Why a coverage census does not settle this milestone.** project.md asks a
framework milestone to explain this. `gnd coverage MODEL` reports claims and
cited evidence for the elements of one domain model. This milestone changes
GND's skills and tools; no domain model is its subject, and the defects are in
how a model is built and checked, not in one model's coverage. The regression
case (OQ0) takes the census's place as the instrument.

## 2. Contract proposal and product behaviour

What exists at the end, against what exists now (§9 gives the evidence).

| Unit | At the end | Today |
|---|---|---|
| C1 needs file and round-trip check | Per need: pass, or a named failure from a closed set (part not bound, join not connected, neighbour also matched, instances cross-joined, kind mismatch) | Nothing tests a need against the model; the host's needs accounting checks ids and citations |
| C2 vocabulary catalogue | Each allowed value of a closed list carries a definition, aliases, exclusions and an example in a declared reference population; `--value-lists` renders them; a value without a definition fails the catalogue check at exit 1; reference-owned fact types are removed from the header's `covers` and marked fixed in the verbalization, in every bundle, blind or not | Definitions as sample rows are absent from the bundle; reference-owned fact types leave the projection but stay in the header's `covers` and the verbalization |
| C3 confirmation gate | The owner's decision per proposed rule produces a reviewed model file the growth root includes by pin; a confirmed closed list fails `gnd verify` and joins the strict vocabulary | Unattended rules are all proposed and deontic; an unlisted value is a warning at exit 0 |
| C4 gap report | One machine-readable report the checkpoint must clear, with seven item kinds: unclosed categorical text types a need filters or joins on, name-keyed entities with collision facts, unconstrained fact types with no recorded reason, measures named in fact types, figure needs without a measure, every open question with a status, and figures with no link to the document that printed them (question 17); a reply may declare a specification gap that holds the round | Open questions are written and never read |
| C5 finder v2 | Contained-parts signal, one group per reading pattern, no entity and own-name pairs, remembered keeps; the nomination reader accepts fact-level nominations and missing-entity proposals with located evidence | Fact signals need identical role-player multisets; nominations take entities and value equivalences only |
| C6 run tooling | `from-reply` turns a reply into a proposal; a run record and a checkpoint packet are written by GND | Each host writes its own translator and run record |
| C7a | `min` and `max` over Date and DateTime; the normative home states what the code does | Exact Decimal and Rational sums, min, max and avg already work (milestone `exact-numeric-aggregates`); Date aggregates are refused; the home still says Integer only |
| C7b | Direct forms for combined, largest of, how many and grew fastest over a set of firms | Some are expressible with joins and two rules; not measured |
| C8 | Acceptance marks which observations can be answered with and why; scoring reports extraction and answer quality on development documents | Neither exists |
| `gnd-question-spec` (new skill) | Questions to a typed specification, with a vocabulary completeness review | Does not exist |
| `gnd-ontology` | Specification mode, stop on a gap, open-question list, design checks, a checkpoint that confirms rules, readiness measures for a specification run | Document mode only |
| `gnd-consolidate` and the consolidation driver | Fact-level nominations and restructurings, such as a missing event entity, previewed and applied by an extended decision driver (`evolve.consolidation`) | Entity merges only |
| `gnd-populate`, `gnd-extract` | Catalogue in assisted extraction; acceptance separate from faithful extraction | Names without meanings |
| `gnd-question-rules` (new skill) | One rule per question, reported or computed, tested on made-up cases | Does not exist |
| `gnd-model-from-text` | States what aggregation can express | Says it cannot, in three places |

## 3. Dependencies and artifact homes

### Phase dependencies

The graph is acyclic. An arrow reads "needs".

| Phase | Needs | Group |
|---|---|---|
| OQ0 | nothing | P1 |
| OQ1b | OQ0 | P1 |
| OQ1c | OQ0 | P1 |
| OQ2a | OQ1c | P1 |
| OQ1a | OQ0 | P2 |
| OQ1d | OQ0 | P2 |
| OQ2b | OQ1d, OQ2a | P2 |
| OQ2c | OQ1d | P2 |
| OQ3a | OQ2a, OQ1b | P3 |
| OQ3c | OQ1a, OQ2a | P3 |
| OQ3b | OQ2a, OQ2b, OQ2c, OQ1a, OQ3c | P3 |
| OQ2d | OQ1c | P4 |
| OQ3d | OQ1b, OQ2c | P4 |
| OQ4a | OQ2a, OQ1c, OQ2d, OQ3b, OQ3d | P4 |
| OQ4b | OQ3d, OQ4a | P4 |
| OQ5 | all | P4 |

Every phase depends only on phases of its own or an earlier group, so each
group is closed under its dependencies. Within a group, §4's order runs every
dependency first (OQ1d before OQ2b and OQ2c). r2 adds three edges the gates
use: OQ2b on OQ2a (needs without a measure, and a need's text type, are read
from the needs file), OQ2c on OQ1d (the decisions are taken at OQ1d's
checkpoint), and OQ3c on OQ2a (its gate reruns C1). OQ3d's gate evaluates
hand-written fixture rules, not OQ4a's, so OQ3d needs no OQ4a. r3 adds OQ4a
on OQ3d, whose accepted view OQ4a's rules are gated over; §4 already runs
OQ3d before OQ4a in P4. r4 adds OQ3b on OQ3c, because a family's
"consolidated" outcome is read from OQ3c's driver, and runs OQ3c before OQ3b
in P3. OQ2a sits in
the first group, which protects the central gate (PP §6: "Stage 2a is the one
to protect").

### What already exists (component index)

Searched with `scripts/components_index.py search` on 2026-12-12. The index
covers 375 of 375 modules, and its review reports 96 descriptions older than
their code, so each spec checks a reused component against the code. A review
of the index is offered to the owner (question 15).

| Capability | Component found | Proposed use |
|---|---|---|
| Consolidation signals and nominations | `evolve.candidates`, `evolve.consolidation` | C5 extends; C3 and OQ3c reuse the decision driver |
| Round summary | `evolve.round_summary` | C6 reuses for reuse counts |
| Rejected-row repair | `gnd.growth_rows` | C6 reuses for row repair |
| Extraction bundle and vocabulary disclosure | `subsystem.extract`, `cli.extract_command`, `export.verification` | C2 extends |
| Aggregate analysis and evaluation | `model.validation`, `semantics.extensions` | C7a extends; C1 evaluates a binding as a structured derivation |
| Reference populations | `check.service`, `checker.evaluate`, model loading | C2 and C3 reuse |
| Labelled synthetic populations | `subsystem.synth` | C1 may reuse for near neighbours (OQ2a decides) |
| Evolution policy and preview | `evolve.policy`, `evolve.command`, `evolve.schema` | C3, C4, C6 reuse |

### Artifact homes

| Artifact | Home | Published |
|---|---|---|
| Regression case | `tests/fixtures/ontology-from-questions/regression/` | yes |
| Successor pins (B3) | `tests/fixtures/ontology-from-questions/successors/` | yes |
| Tests | `tests/test_oq*.py` | yes |
| Code | Homes proposed per spec and checked against `tools/gnd_layers.json` | yes |
| New formats (needs file, catalogue, run record, gap report, decisions) | One reference each under `src/gnd/skills/gnd-orm-core/references/` or the owning skill's `references/`, named in the spec | yes |
| Skills | `src/gnd/skills/gnd-question-spec/`, `src/gnd/skills/gnd-question-rules/`, edits to existing skills | yes |
| User documentation | `docs/` pages named in §5 | yes |
| Component index | `dev/components/`, changed in the commit that changes the code | yes |
| Trimmed plan, published plan-gate record, one group record per publication group, close record (§8) | written locally under the milestone folder's `published/`; published in the milestone folder (records at its top level, the trimmed plan in `notes/`) | yes |
| Every other file a group's phases add or change outside `.gnd-planning/` (code, tests and `tests/support/oq*.py`, fixtures, skills with their `.claude` and `.codex` twins, `AGENTS.md`, `tools/gnd_layers.json`, the component index, docs, release notes) | its own path | yes |
| Phase records `NNN-phase-OQ<ID>.md`, local plan-gate records, specs, gate summaries, inventories, reviews, evidence, this draft, `source-plan-public.md` | the milestone folder and its `notes/` and `evidence/` | no |

## 4. Phases, deliverables and criteria

Gates are measured on the regression case of OQ0 (B5). Every gate item names
a command, its exit code and an exact count or keyed value. Exit codes follow
GND's convention: 0 success, 1 a check that ran and failed, 3 invalid or
hostile input, always without a traceback. A count written "the ledger's
count" is a number OQ0 fixes in `expected/ledger.yaml` at its own gate (G0.2);
the phase spec copies that number into its gate, and a spec that leaves one
open is not ready for its gate. Command names are proposals that each spec
confirms (question 10); the exit codes and counts are not.

### OQ0 · The made-up regression case (P1)

**Deliverable.** A small invented world that reproduces every finding of PP §3:
fourteen questions over three invented firms, their data needs, a closed list
of measures with one deliberate gap, four specification documents and one
amendment of the first, four growth rounds with their replies, the grown
model, the finder's current output, three short invented reports,
model-neutral gold facts with located quotes, exact expected answers, and a
defect ledger mapping each finding to its reproduction, its target test and
its owning phase. The answer key is split from the entry `README.md`.

OQ0 also fixes, before any fix is written, the content and the expected
outcome of every input a later gate reads. Where the input's format exists
today, OQ0 authors the file. Where a later phase designs the format, OQ0
records the content and the expected outcome in the ledger, and the owning
phase only transcribes it into its format, as OQ2a does with the needs file
(D3); a phase that changes an expected value needs the owner's ruling. Files
OQ0 authors:

- the repaired replies of the four rounds, in the reply shape, that OQ3b's
  specification-mode replay uses;
- a round-4 reply that declares the specification gap, and the reply of the
  round rerun against the amended document (OQ2b);
- a nominations file holding a fact-level nomination of the transaction
  family and a missing-entity proposal for an acquisition entity, each with
  located evidence, and a reproduction of today's refusal of both by
  `gnd consolidate candidates --nominations`, its exit code recorded (OQ1a);
- a root that includes a pinned reviewed model holding at least one pair of
  elements that today's finder groups (OQ1a);
- a reproduction of what `gnd evolve preview` does today with the amendment
  that widens the populated closed list, its exit code and any refusal code
  recorded (OQ2b);
- P-unlisted split in two: one population holding only the figure whose
  measure is `gross_bookings`, and P-no-measure holding only the observation
  with no measure (OQ2c);
- a fact with a DateTime role, the time each report was published, with
  mixed UTC offsets and fractional seconds (OQ1c);
- two unconstrained fact types that differ only in that one is kept with a
  recorded reason (OQ2b).

Content and expected outcomes OQ0 records in the ledger, for the owning phase
to transcribe:

- OQ2c's decisions at the first checkpoint (four rules, one decision each)
  and at a second checkpoint (the rule kept advisory is then confirmed), with
  the expected reviewed file;
- the repaired run's decisions, the final status of each of the seven open
  questions and what resolves it, and the expected outcome of each
  overlapping family (OQ2b, OQ3b);
- OQ3c's restructuring decision, its expected preview by fact-type name, N07
  rebound to the restructured model, and the acquisitions in the restructured
  shape;
- OQ2d's tie case (which two firms, and the equal value);
- OQ3d's three planted incomplete observations;
- OQ4b's three planted extraction errors and the score key.

The [first draft spec](phase-OQ0-spec.md) gives the design. This plan
requires its revision to r2 for: quarter-end Dates; the wider B1 and B2
guards; located finder triggers for findings 7 and 8; one more planted need
whose binding joins two fact types through no shared variable (join not
connected); at least four proposed rules for OQ2c, among them proposed
required-part rules for a figure's measure, period and scope; the inputs and
ledger content listed above; a share-less acquisition (an invented second
business, acquired by Birchmoor for an amount with no share given), so that
N08's two clauses both have gold facts; findings 1 and 3 moved from strict
`xfail` tests to ledger data (the spec's X1 and X3); R13 restated as a
reproduction of whatever `gnd evolve preview` does today, no longer an
asserted exit 0; a population in the grown shape for case 2 of G0.5; and the
test module named `tests/test_oq0_regression_case.py`, as the spec has it.

**Gates.** Each gate item runs as one named test in
`tests/test_oq0_regression_case.py`,
`uv run pytest -q tests/test_oq0_regression_case.py -k <item>`, exit 0.

- G0.1 `gnd validate` exits 0 on the seed, the grown model, the repaired model
  and the pinned-include root, with every specification document supplied and
  `--require-documents`; the four round proposals applied to the seed end at
  the grown model's SHA-256.
- G0.2 Every finding 1 to 15 has one ledger row: artifact, reproduction,
  today's observed result, target, owning phase, discriminating instance, and
  the exact counts later gates copy (each gap-report kind before repair, noise
  groups, contained pairs, reuse counts, open questions).
- G0.3 Each finding with a tool or model reproduction has a reproduction test
  that passes (exit 0); its target is a strict `xfail` test or a ledger datum,
  as B5 says. Exactly four findings have strict `xfail` targets (7, 8, 10
  and 15), in six tests: one each for 7, 10 and 15, and three for finding 8
  (the finder's noise and pairs, the nomination reader, and groups of pinned
  elements). Eleven findings have ledger data (1, 2, 3, 4, 5, 6, 9, 11, 12, 13
  and 14). The widening of a populated closed list is a ledger datum whose
  reason is that OQ0's reproduction decides what has to change (OQ2b).
  Finding 3 is a datum because a hand-confirmed model already makes
  `gnd verify` exit 1 today, so a strict `xfail` on it would pass early; its
  target is read by OQ2c's decide test. Finding 1 is a datum because its
  catalogue mechanism is chosen in OQ1b's spec (question 6). A test checks
  that every OQ0 `xfail` marker carries `strict=True`. Every part of
  findings 7 and 8 has a passing reproduction, or a ledger datum that says
  why no legal shape reproduces it and carries the owner's ruling (§6.11 of
  the OQ0 spec).
- G0.4 Every gold quote has exactly one NFC match in its report, or a stated
  `quote_occurrence` that selects one match; division, region and
  division-by-region figures add up to the company totals under exact
  `Fraction` arithmetic.
- G0.5 The naive binding of each of the five cases, written as a structured
  derivation over the grown model, returns today's wrong rows, and `gnd check`
  with a claim of exactly the wanted rows exits 1 for cases 1, 2, 3 and 5:
  case 1 returns five rows where one is wanted; case 3 returns
  four where two are wanted; case 5 merges two firms' divisions of one name
  into one thing and returns four rows where two are wanted; case 2 leaves one
  of its two needs empty; case 4, a `max` over each quarter's quarter-end
  Date, is refused (`semantic:aggregate-input-type`, exit 3) and is held as an
  extracted fact. Each quarter carries its quarter-end Date (2026-03-31,
  2026-06-30, 2026-09-30) in the grown and repaired models and in the gold
  facts, so OQ1c's target evaluates on the same population.
- G0.6 Every proper name in every string scalar of every fixture file is in
  the roster (B1); the `ast` guard finds no `.gnd-planning` constant and no
  planning-tree import in `tests/test_oq*.py` and `tests/support/oq*.py`, and
  the run-time guard is active for every test of this milestone (B2). Both
  exit 0.
- G0.7 The guard list and `uv run ruff check` exit 0.

### OQ1b · Vocabulary catalogue, C2 (P1)

**Deliverable.** A closed list's catalogue held as a declared reference
population bound by digest (decision 3). A catalogue check. `--value-lists`
renders each value with its definition, aliases, exclusions and example.
Reference-owned fact types are removed from the extraction header's
`covers` (today they are listed there) and are marked fixed in the verbalization, in every bundle, blind or not, so that the
bundle, `gnd verify` and `gnd codegen` agree on what an extraction covers.

**Gates.** On the repaired model with its catalogue declared:

- `gnd extract --value-lists` exits 0, and for each of the four values of the
  amended closed list the bundle carries its definition, aliases, exclusions
  and example, labelled with status and modality: 16 fields, all present.
- The catalogue check (proposed `gnd catalogue check`) exits 0 on the full
  catalogue and exits 1 on a copy with one definition removed, naming exactly
  that one value; a malformed catalogue exits 3 (question 6, ruled in r3).
- The scale and power tables are absent from `header_template.covers`: 0 of
  2 listed, today 2 of 2. They stay absent from the projection (0 of 2, as
  today with the tables declared). The verbalization marks each of the 2
  tables fixed: 2 of 2, today 0 of 2.
- A blind bundle of each existing fixture model that declares no reference
  population keeps its pinned digest. A pinned bundle of a model that does
  declare one changes in `covers` and in its verbalization file, and the spec
  lists each such pin with both changes and its new digest.

Finding 15 flips (its strict `xfail` target passes); finding 1 flips (OQ1b's
test reads its ledger datum); the part of finding 2 that is the missing
definition flips.

### OQ1c · Date aggregates and the normative home, C7a (P1)

**Deliverable.** `min` and `max` accept Date and DateTime inputs and
materialize the input primitive; `sum` and `avg` over them stay refused.
DateTime values are compared by instant, not as strings; a set that mixes
values with and without a UTC offset is refused; when two inputs denote the
same instant, the result is the one whose text sorts first.
`representation-format.md` ("Exact aggregates in derivation bodies", the
refusal table, the layer-2 table and the `round` paragraph) states what the
code does since `exact-numeric-aggregates`, and `docs/reference/formats.md`
cites it. `gnd-model-from-text` loses its three "aggregation is not
expressible" statements (`SKILL.md`, `references/csdp-workflow.md`,
`references/unattended-growth.md` step 3) and its money guidance names
Decimal.

**Gates.**

- "Latest reported quarter" is a derived fact type whose body is a `max`
  over the quarter-end Date role, the same binding as G0.5's case 4, joined
  back to the quarter. On the repaired population `gnd check` matches the
  three claims of Q09 (Alderbrook 2026-Q3, Birchmoor 2026-Q3, Cobwell 2026-Q2)
  and exits 0; a claim of 2026-Q3 for Cobwell exits 1. This target is a strict
  `xfail` in OQ0 and cannot pass today, because the `max` is refused.
- The comparison-and-negation form, which already works, is pinned as a
  separate test, exit 0.
- `min` over the quarter-end Date role gives each firm's first reported
  quarter, 2026-Q1 for all three, exit 0.
- Over OQ0's publication times, `min` and `max` each match the ledger's
  expected value, exit 0. The values carry different UTC offsets and
  fractional seconds, chosen so that string order and instant order differ.
  A copy with one value lacking an offset is refused, exit 3.
- `sum` and `avg` over a Date and over a DateTime are each refused with
  `semantic:aggregate-input-type`, exit 3: four refusals.
- Q11's combined operating profit, read across three printed scales, is one
  exact Decimal sum equal to 37850000, exit 0 (this already works; the gate
  pins it).

Finding 10 flips.

### OQ2a · Typed needs file and round-trip check, C1 (P1)

**Deliverable.** A versioned needs-file format with a binding per need: the
fact type and role holding each part, constants, join variables, grain and
rows per instance. A command (proposed `gnd needs check MODEL NEEDS`) that,
for each need, builds a small population with one true instance, its near
neighbours and two instances sharing a part, evaluates the binding with the
existing derivation evaluator and compares the rows. A binding may have
alternative clauses, matching structured `derivation_rule.clauses`, so that a
"share or amount" need (N08) can be bound. For such a binding the command
builds one true instance per clause (for N08, an acquisition with a share and
one with only an amount) and a near neighbour that has both a share and an
amount, and checks that the neighbour yields exactly one row, not one per
clause. N08's amount clause therefore applies only where no share fact
exists, written with `negate`, which structured clauses support today. The
repaired model types N08's head roles so that both clauses produce the same
head. The needs format marks which parts are question parameters, such as
the period; OQ2b's gap report reads that mark.

**Gates.** `gnd needs check` over the grown model and OQ0's needs file exits
1 and reports, per need:

- N01 company total: `neighbour-matched`;
- N07, the two transactions: `instances-cross-joined`;
- N04, which drops the region: `part-not-bound`;
- N07a and N07b, two meanings bound to one fact type: each
  `neighbour-matched`;
- N07c, a description forced into the firm role: `kind-mismatch`;
- the planted disconnected need: `join-not-connected`;
- N08 with only its share bound: `part-not-bound`.

The outcome of every other need, and the count per outcome, equal the
ledger's; the needs named above discriminate, and others may fail too (the
grown model has no grain marker anywhere). Over
the repaired model every need passes, N08 through its two clauses, and the
command exits 0, and N08's binding over the repaired gold facts returns
exactly 3 rows for the 3 acquisitions: 2 from the share clause (Alderbrook's
two acquisitions, which also state an amount) and 1 from the amount clause
(Birchmoor's share-less acquisition).
Malformed and hostile needs files exit 3; time-bound tests cover the
needs-file reader and neighbour generation (B9). Findings 4, 5 and 9 flip.

### OQ1a · Finder second version, C5 (P2)

**Deliverable.** A contained-parts signal; one group per reading pattern;
entity and own-name-type pairs dropped; groups made only of pinned root
elements dropped; a reviewed keep remembered until a member's evidence digest
changes. OQ1a owns the product change to the nomination reader
(`evolve.nominations`): it accepts fact-level nominations (a group of fact
types) and missing-entity proposals, each with located evidence.

**Gates.** `gnd consolidate candidates` over the grown model exits 0, and:

- noise groups equal the ledger's post-fix noise count exactly, which OQ0
  fixes at no more than 3, against the ledger's classification;
- each overlapping family in the ledger is exactly one group;
- 7 of the 7 contained pairs of the ledger are grouped (today 0);
- 0 entity and own-name pairs (today 1, `observation` and `observation_id`);
- a keep record suppresses its group, and the group returns once a member's
  span digest changes.

Over OQ0's pinned-include root, groups made only of pinned elements: 0 (today
at least 1, the ledger's count).

`gnd consolidate candidates grown/model.orm.yaml --nominations` with OQ0's
nominations file exits 0 and accepts both the fact-level nomination of the
transaction family and the missing-entity proposal; today it refuses both
(the ledger's reproduction and exit code). A nomination whose evidence does
not locate exits 3. Hostile nominations exit 3, and time-bound
tests cover the contained-parts signal and the nomination reader (B9).
Findings 7 and 8 flip.

### OQ1d · Run tooling, C6 (P2)

**Deliverable.** `gnd evolve from-reply` (proposed name) turns a growth reply
into a proposal: it locates quotes, drops and logs unlocated or repeated
entries, and counts reuse. A run record and `gnd ontology run init | status |
checkpoint` (proposed names) write and read ordered documents with digests,
the model digest per round and the checkpoint state, and produce a checkpoint
packet. The packet carries the finder's groups and the due reason now; OQ2b
adds the gap report and OQ2c the rules awaiting confirmation.

**Gates.**

- `gnd evolve from-reply` turns each of the four regression replies into a
  proposal equal to OQ0's hand-made proposal, exit 0; applied in order they
  end at the grown model's digest. Reuse counts and dropped entries equal the
  ledger's.
- `gnd ontology run init` writes a run record that lists the four
  specification documents with their digests and, after the rounds, four
  model digests, one per round; `run status` exits 0 and reports them.
- `run checkpoint` writes a packet that holds the ledger's due reason and
  finder groups equal to the finder's output, exit 0.
- Hostile replies, run records and packets each exit 3, and time-bound tests
  cover quote location and the run-record reader (B9).

Finding 14 flips.

### OQ2b · Gap report, open-question list, specification gap, C4 (P2)

**Deliverable.** The gap report, one machine-readable document, with the six
item kinds of PP §5.2 C4, a status per open question, and a seventh kind,
figures with no link to the document that printed them (question 17). A reply
may declare a specification gap; the round is then held until an amended
document is admitted and the round rerun. The packet of OQ1d carries the
report.

**Gates.** The report command (proposed `gnd ontology gap-report`) exits 0 on
the regression run and lists, for each of the seven kinds, exactly the
ledger's items and count:

1. unclosed categorical text types a need filters on with a constant or joins
   on across fact types; a text type that is the identifier of a reference
   scheme, or a part the needs file marks as a question parameter, is not
   one;
2. name-keyed entity types with their collision facts (`division` and
   `observation`: 2);
3. unconstrained fact types; one kept with a recorded reason is listed as
   cleared, with the reason;
4. measures named in fact types
   (`firm_reports_profit_attributable_to_owners`: 1);
5. figure needs (needs with an amount part) whose binding has no measure;
6. open questions, each with its status (7);
7. figures with no document link.

`run checkpoint` on that run exits 1 and reports the checkpoint held, naming
the uncleared items; of OQ0's two unconstrained twins, the one with no
reason is uncleared and the one kept with a reason is cleared. On the
repaired model's run, with OQ0's repaired replies and the ledger's decisions
and resolutions transcribed into OQ2b's format, every kind has 0 uncleared
items: kinds 1, 2, 4, 5 and 7 list nothing, kind 3 lists only fact types
cleared with a reason, and kind 6 still lists all 7 open questions, each with
its final status (resolved by a change, kept with a reason, or sent back as
an amendment). The checkpoint exits 0.

Round 4, with OQ0's gap-declaring reply, is held as a specification gap:
`run status` exits 0 and reports it held, and the model digest does not
move. The rerun round, from OQ0's rerun reply against the amended document,
previews with exit 0, applies, and records the amended document's located
spans for the widened list. What OQ2b must change to get there is decided by
OQ0's reproduction: if `gnd evolve preview` refuses the widening today, OQ2b
owns the change in `evolve.policy` and the evolution contract that admits a
weakening from an admitted amended document; if it already admits it, OQ2b
changes no policy and the gate still stands. The owner sees which at OQ0's
gate. A hostile reply
declaring a gap exits 3. Findings 2, 6, 12 and 13 flip, and the document-link
half of finding 5.

### OQ2c · Confirmation gate, C3 (P2)

**Deliverable.** A decisions file (confirm as binding, keep advisory with a
reason, reject) for the proposed rules at a checkpoint. It writes a reviewed
model file holding the confirmed rules, marked `user-supplied` and
`confirmed`, with modality set per decision. Each rule is tied to its proposal,
and the fact types it governs move with it, together with the closure of the
object types and reference schemes they need. Unconfirmed sibling constraints
on a moved fact type stay on the root as fact-type constraints, and the root
keeps its reference populations. The growth root includes the reviewed file
by pin (decision 2). Across checkpoints, the checkpoint tool rewrites the
root's pin itself; it does not emit an include-repin proposal, which the
unattended policy refuses (`evolve:unattended-repin`). OQ2c also adds the
rules awaiting confirmation to OQ1d's checkpoint packet.

**Gates.** The regression decisions file, transcribed from OQ0's ledger, holds
four decisions over rules the grown model proposed: confirm the closed list of measures (alethic), confirm
"every reported figure has a measure" (deontic; proposed in round 2), keep one
rule advisory with a reason, and reject one.

- Before any decision, `run checkpoint` exits 1 and its packet lists the
  ledger's count of proposed rules awaiting confirmation (at least 4). After
  `run decide`, the packet lists 0 and `run checkpoint` raises no pending
  decision.
- Applying it (proposed `gnd ontology run decide`) exits 0 and writes a
  reviewed file holding exactly the 2 confirmed rules, each marked
  `user-supplied` and `confirmed`, with its modality and its proposal id. The
  kept rule stays proposed with its reason recorded; the rejected rule leaves
  the root. The root includes the reviewed file by pin, and `gnd validate`
  on the root exits 0.
- A changed or missing reviewed file makes `gnd validate` exit 3 on the pin.
- At a second checkpoint, the ledger's second decisions file confirms the
  rule kept advisory at the first. `run decide` exits 0; the reviewed file
  then holds exactly 3 confirmed rules, the first 2 unchanged; the root's pin
  equals the new reviewed file's digest; `gnd validate` exits 0. A growth
  proposal that repins the include is still refused with
  `evolve:unattended-repin`, exit 3.
- On the `gross_bookings` population, against the root with the reviewed file produced by
  `run decide`, `gnd verify` exits 1 for `gross_bookings`, and the list
  appears in the strict extraction vocabulary (today, on the grown root: exit
  0 and absent). This test reads finding 3's ledger datum; what it adds over
  a hand-confirmed copy is that the confirmation came through the decisions
  file.
- On P-no-measure, which holds only the observation with no measure,
  `gnd check` against the decided root exits 0 with exactly 1 warning, the
  breach of the confirmed deontic rule (decision 5; question 5). What today's behaviour does
  not show, and the gate observes, is the reviewed file's rule with
  `confirmed` status and `user-supplied` provenance. The "marked unusable"
  half is OQ3d's (question 4).
- The unattended source rules are unchanged. Hostile decisions files exit 3,
  and a time-bound test covers the decisions reader (B9).

Finding 3 flips.

### OQ3a · `gnd-question-spec` skill (P3)

**Deliverable.** A packaged skill that turns questions into a typed
specification: needs (C1 format), closed vocabularies with definitions (C2),
identity of each kind, required parts and computed answers. It reviews the
vocabulary for completeness against the needs before growth and writes the
specification documents in the wording the growth procedure recognizes.

**Gates.** The skill's worked example over the regression questions validates
against the needs schema and the catalogue check (exit 0). The completeness
review flags exactly one item, the deliberate gap (Q06's measure), as a
deterministic check that a need's constant is outside the closed list (exit
1), and flags 0 on the amended list (exit 0). Packaged-skill inventory,
install links and twins pass the guard list (exit 0).

### OQ3c · `gnd-consolidate` changes (P3)

**Deliverable.** Product code and skill text. OQ3c owns the extension of the
consolidation decision driver (`evolve.consolidation`: its decision actions,
preview generation and assessed-mutation checks) so that a fact-level
restructuring, such as a missing event entity, can be previewed and applied.
`gnd-consolidate` gains the procedure, using finder v2 and OQ1a's
nominations.

**Gates.** On the grown model, the decision that introduces an acquisition
entity for the transaction family (acquirer, business, date, share and
consideration roles), run with
`python -m gnd.evolve.consolidation grown/model.orm.yaml --decision <file>`:

- the preview exits 0 and equals the ledger's expected preview (fact types
  added, removed and rewired, by name); today the driver has no action that
  expresses the decision, which OQ0's ledger records;
- the apply exits 0;
- after apply, `gnd needs check` with the ledger's N07 binding for the
  restructured model passes N07, exit 0, and the binding returns the 2 wanted
  rows over the ledger's Alderbrook acquisitions in the restructured shape.

The decision file, the binding and the population are transcribed from OQ0's
ledger; OQ3c changes no expected value.

A hostile decision exits 3, and a time-bound test covers the restructuring
preview (B9).

### OQ3b · `gnd-ontology` specification mode (P3)

**Deliverable.** Specification mode in `gnd-ontology` (decision 1) with the
stop-on-gap outcome, the open-question list, the six design checks of PP §5.3
enforced through C1 and C4, a checkpoint that confirms rules through C3, and
the readiness report of a specification run. OQ3b owns the family outcomes
in the checkpoint packet: for each of the finder's overlapping families, one
of consolidated (read from the consolidation journal, which needs OQ3c), tied
by a rule (a confirmed rule of OQ2c's reviewed file that cites the family's
fact types) or kept with a recorded reason (OQ1a's keep record). OQ3b
therefore runs after OQ3c. OQ3b also owns the readiness report and its
format: its headline is C1's per-need result (needs passed and failed) and
the gap report's uncleared-item count (B6). OQ4b later adds its scores to the
same report and changes no field OQ3b defines. The two document-support
fractions and the freeze fraction move under diagnostics.

**Gates.** The regression run replayed in specification mode with OQ0's
repaired replies: `gnd needs check` exits 0 with every need passed, the gap
report has 0 uncleared items, the checkpoint packet has 0 pending decisions,
and the host-replay example, `examples/specification_replay.py` in the
skill (proposed name), runs with exit 0. The families check is gated: on
that run `run checkpoint` exits 0 and the packet records, for each
overlapping family in the ledger, the outcome the ledger expects, with 0
families lacking an outcome; on the grown model's run the count lacking an
outcome equals the ledger's family count and `run checkpoint` exits 1. The
readiness report (proposed `gnd ontology run readiness`) exits 0, and its
headline holds the need count passed (all of the ledger's needs) and 0
uncleared items. The
freeze fraction and the kind report's "insufficient evidence" verdicts appear
only under diagnostics; a test fails if either appears in the headline.
Finding 11 flips; OQ3b is its one owner.

### OQ2d · Forms over several firms and years, C7b (P4)

**Deliverable.** First, a measurement on the regression case of which of
combined, largest of, how many and grew fastest are expressible today with
joins, negation and aggregates (standing rule 6). Then direct forms for the
rest. The set of firms enters as a role or a parameter (PP §5.2 open design
point; question 8).

**Gates.** Over the repaired population, `gnd check` matches the answer key
(exit 0), and a wrong claim for each exits 1:

- Q11 combined operating profit of the three firms, 2026-Q2: 37850000, one
  sum across printed scales;
- Q12 largest revenue, 2026-Q2: Alderbrook Pantry plc, one row;
- Q13 fastest percentage growth, 2026-Q1 to 2026-Q2: Cobwell Instruments plc,
  one row; ranking by absolute change, which would name Alderbrook, is a
  wrong claim (exit 1);
- Q14 how many divisions, Birchmoor, 2026-Q3: 2.

The tie case comes from OQ0's ledger: a copy of the population in which two
named firms have equal 2026-Q2 revenue, and Q12 over it returns exactly those
2 firms. The measurement records, per question, whether today's joins,
negation and aggregates express it. For each question the measurement sends
to a direct form, the gated rule is written in that form, and a test checks
the rule's structure uses it; a rule written the long way does not pass for
that question. If the measurement finds that no question needs a direct
form, that is a finding for the owner, who rules whether OQ2d reduces to
pinning the four answers.

### OQ3d · Populate, extract and acceptance, C8 first half (P4)

**Deliverable.** Assisted extraction carries the catalogue (`gnd-populate`,
`gnd-extract` text). Acceptance marks, by kind, which observations of a
verified population are complete enough to answer with, and says why the rest
are not. Nothing is removed and no population is blocked (decision 5).

**Gates.** The population is the repaired gold facts plus the ledger's three
planted incomplete observations (one with no measure, one with no period, one
with no scope), each breaching a confirmed required-part rule. The acceptance command (name in the spec) exits 0, marks
exactly those 3 unusable, each with its reason, and every other observation
usable; the verified population is unchanged, byte for byte. The spec names
the mechanism by which rules read only usable observations (an accepted-view
population or a usability relation). Hand-written fixture rules for Q01 and
Q02 over the accepted view return the answer key's rows (exit 0), with the
unusable observations skipped. The assisted extraction text of `gnd-populate`
and `gnd-extract` names the catalogue, checked by the packaged-skill tests.

### OQ4a · `gnd-question-rules` skill (P4)

**Deliverable.** A packaged skill that writes one rule per question, classes
each answer as reported or computed, uses the aggregate forms, reports what
the rule language cannot express and tests each rule on made-up cases.

**Gates.** The worked example's rules for all 14 regression questions
evaluate on the repaired gold population to the answer key, `gnd check` exit
0: 14 of 14. Both runs go through OQ3d's acceptance: the gold population,
where every observation is usable, and OQ3d's population with the 3 planted
incomplete observations, where the same 14 rules also return the answer key,
14 of 14, with those observations skipped. A question found inexpressible is a
finding for the owner, not a pass. The skill passes the guard list (exit 0).

### OQ4b · Scoring, C8 second half (P4)

**Deliverable.** Scoring over development documents with expected facts and
answers: extraction recall and precision, whether equivalent captions land on
one measure, whether needs rejoin, how many rules run, how many answers are
right. These scores are added to OQ3b's readiness report.

**Gates.** The input is a recorded extraction of the three regression
reports with the ledger's three planted errors (one gold fact omitted, one
amount wrong, one caption landed on a second measure) and the ledger's
hand-computed key. The scoring
command (name in the spec) exits 0, and each score equals the key exactly as
a fraction: recall, precision, captions on one measure, needs that rejoin,
rules that run, answers right: six fields. Over the error-free extraction
every score is 1. The readiness report with these scores exits 0, holds the
six fields, and leaves every field OQ3b defined equal to OQ3b's report
before scoring. A hostile extraction file exits 3.

### OQ5 · Prove it (P4)

**Deliverable.** Specification, growth, checkpoint, extraction, acceptance,
rules and scoring end to end on the made-up reports.

**Where the inputs come from.** One live run, by an agent that follows the
new skill text over the made-up material (questions 9 and 19), produces: the
specification, needs file and catalogue (`gnd-question-spec`); the growth
replies (specification-mode `gnd-ontology`); the extraction output
(`gnd-populate`); and the rules (`gnd-question-rules`). The owner's
checkpoint decisions in that run are kept as its decisions file. All are
kept as fixtures with their digests. This is what shows the skill-text fixes work, since PP §3
traces findings 4 to 7, 9, 12 and 13 to skill text and execution.

**Gates.** `uv run pytest -q tests/test_oq5_end_to_end.py` exits 0. It
replays the kept fixtures, named by digest, from the seed, and each stage
exits 0: the catalogue and completeness checks; `run init`; `from-reply`,
`evolve preview` and `apply` for each round; `gnd needs check`, which is the
readiness evidence before any extraction (B6); the gap report; `run decide`
with the kept decisions; `run checkpoint`; `gnd verify` on the kept
extraction; acceptance; the rules; and scoring. It then compares the five
cases of PP §2 with the answer key: 5 of 5 exact. A fixture is never
hand-edited. Acceptance marks only incomplete observations. A fact that is
complete but wrong is caught by the answer comparison and the scores: the
gate fails, and the owner decides whether to rerun. The milestone does not
close on a failing gate.

### Obligations mapped to phases

| Obligation | Source | Phase and gate |
|---|---|---|
| Findings 1, 15 | PP §3 | OQ1b |
| Finding 2 | PP §3 | OQ1b (definitions), OQ2b (measure in a fact type), OQ3a (completeness review) |
| Finding 3 | PP §3 | OQ2c (reads its ledger datum), OQ3d |
| Findings 4, 9 | PP §3 | OQ2a |
| Finding 5 | PP §3 | OQ2a (C1 reports the cross-joined transactions: the price and the parties rejoin wrongly), OQ3c (event entity), OQ2b (document link, question 17) |
| Finding 6 | PP §3 | OQ2b (report), OQ3b (identity check) |
| Findings 7, 8 | PP §3 | OQ1a (finder and nominations), OQ3c (restructuring) |
| Finding 10 | PP §3 | OQ1c, OQ2d, OQ4a |
| Finding 11 | PP §3 | OQ3b (one owner); OQ4b adds scores to its report |
| Findings 12, 13 | PP §3 | OQ2b, OQ3b |
| Finding 14 | PP §3 | OQ1d |
| Principles 1 to 7 | PP §4 | B6; OQ3b; OQ1b; OQ2c; OQ2b; OQ2b; OQ1d |
| Design checks: grain, rejoining, identity, one home for a measure, families, required parts | PP §5.3 | OQ3b text and its families gate, enforced by OQ2a, OQ2b, OQ1a, OQ2c |
| Five end-to-end cases | PP §2, decision 6 | OQ0 (designed), OQ5 (passed) |
| Decisions 1 to 7 | PP §9 | 1: OQ3b; 2: OQ2c; 3: OQ1b; 4: OQ1c, OQ2d; 5: OQ2c, OQ3d; 6: OQ0, OQ5; 7: §7 |
| Privacy, local delivery, published set, fixtures under `tests/fixtures/` | brief | B1 to B4, §8 |
| Guard list and lint gate on every phase that changes a file outside `.gnd-planning/` | project.md | §9 |
| Normative home of exact aggregates says Integer only | residual of `exact-numeric-aggregates` (§9) | OQ1c |
| Header `covers` lists reference-owned fact types | observed (§9) | OQ1b |
| Packaged-skill inventory has one home | `tests/test_inventory_pin_home.py` | OQ3a, OQ4a |
| Component index changes with the code | project.md | every code phase |

## 5. Documentation, skill and compatibility surfaces

- **New packaged skills** (`gnd-question-spec`, `gnd-question-rules`): the
  inventory in `tests/test_packaged_skills.py`, the table in `AGENTS.md`, the
  install links and the `.claude`/`.codex` twins, the `gnd` router's routing
  text. Owners: OQ3a and OQ4a.
- **Changed skills**: `gnd-ontology` (OQ3b), `gnd-consolidate` (OQ3c),
  `gnd-populate` and `gnd-extract` (OQ3d), `gnd-model-from-text` (OQ1c). Each
  change keeps the skill's normative statements in one home.
- **Formats**: each new format gets one reference page (B7); `docs/reference/`
  cites it.
- **User documentation**: a how-to page "Build a model from questions" (OQ3b,
  extended by OQ4a); the formats page for Date aggregates (OQ1c) and the
  catalogue (OQ1b); release notes per group.
- **Compatibility**: a blind extraction bundle of a model with no reference
  population stays byte-identical; a model that declares one loses its
  reference-owned fact types from `covers` and gains the fixed mark in its
  verbalization, a listed and release-noted change (OQ1b); the
  unattended document-corpus procedure keeps working unchanged (PP §2 "Not
  goals"); the unattended source rules are unchanged (decision 2); existing
  aggregate behaviour keeps its pins (OQ1c); new commands add subcommands and
  change no existing exit code.

## 6. Risks and required controls

| Risk | Control |
|---|---|
| Private material leaks into fixtures, tests or skill text | B1 roster test; the owner's private-name scan before each commit; reviewers are told the material is made up |
| A fixture that cannot tell two readings of a rule apart (project.md failure class) | Each defect row names the discriminating instance, and the target test must fail on today's code |
| The regression case is fitted to the fixes | Target tests are written in OQ0, before any fix; the answer key is split from the entry point |
| C1 grows into a second query engine | OQ2a evaluates a binding as a structured derivation with the existing evaluator; a second evaluator is a finding |
| C7b reaches into the evaluator and delays 2a | C7b is OQ2d in the last group, after a measurement (standing rule 6) |
| A published record links to a private spec | B4; each group's closure gate runs `check_references` and the guard list on the published-only tree |
| A guard test needs a successor pin under private evidence | B3 |
| The plan's counts from the private run are copied as thresholds | Gates use the ledger of the made-up case; the private numbers stay background only |
| Phases out of order make a group impossible to squash | B10 |

## 7. Out of scope

- Scoring the full private question set; it runs after the milestone, outside
  this repository (decision 7).
- Changing the ORM format beyond what a component needs; replacing the
  unattended document-corpus procedure; improving extraction quality as such
  (PP §2).
- Choosing small facts or wide facts for figures; either must pass the grain
  and rejoining checks (PP §7).
- Certification, recertification, release scheduling, pushing, pull requests
  and merges, each with its own owner authorization.

## 8. Execution, approval, review and publication

- **Approval.** `auto=false`. The owner approves this plan at the plan gate and
  each phase spec at its own gate; no code before a recorded spec approval. No
  delegated approval is in force for this milestone.
- **Reviews.** Plan and close: the maintained four-reviewer panel, selected by
  the owner, recorded against reviewed SHA-256s. Phase diffs: one independent
  reviewer in a different tool, prompt on stdin. A single reviewer is never
  called a panel. Before any external reviewer sees a file, the owner's privacy
  scan has passed on it.
- **Records.** `NNN-plan-gate.md`, `NNN-phase-OQ<ID>.md` and
  `NNN-milestone-close.md` at the milestone folder's top level, following the packaged record
  format. Commits use `feat(phase-OQ0): ...` and the matching `test`, `fix` or
  `docs` type. A record says
  `skill: "n/a -- repository development, not a gnd-solve station over a domain model"`.
- **Delivery.** All work stays on the local branch `ontology-from-questions`. It
  is never pushed, and no pull request, issue or post is made from it.
- **Publication, later and separately authorized.** Four groups, each built
  fresh from `main` as one squashed commit holding only published files (§3,
  artifact homes):

  | Group | Phases | Title |
  |---|---|---|
  | P1 | OQ0, OQ1b, OQ1c, OQ2a | The regression case and the round-trip check |
  | P2 | OQ1a, OQ1d, OQ2b, OQ2c | Checkpoint tooling |
  | P3 | OQ3a, OQ3c, OQ3b | Specification mode |
  | P4 | OQ2d, OQ3d, OQ4a, OQ4b, OQ5 | Rules, acceptance and the end-to-end proof |

  Phases run in this order (B10). A group's published files are taken from the
  commit that closes its last phase.
- **Published records.** The local phase records `NNN-phase-OQ<ID>.md` stay
  private, because they cite specs and reviews. The published records have
  their own numbering, 001 to 006. On the local branch they are written under
  the milestone folder's `published/` subfolder, so no published record ever
  shares a path with a local record, though a number may repeat across the
  two folders. Each is written before its group's closure gate. The
  publication commit, built from `main`, places the records at the milestone
  folder's top level and the trimmed plan at
  `notes/ontology-from-questions-plan.md`. The local branch is a private
  archive: it is never merged with or rebased onto a `main` that holds the
  published records, so the two sets never meet in one tree; work after
  publication starts on a new branch from `main`. A published record and the
  trimmed plan contain no relative link at all (every reference is a code
  span), so moving them from `published/` to their publication paths cannot
  break a link:

  | Published file | Rides with | Written from |
  |---|---|---|
  | `001-plan-gate.md` and the trimmed plan | P1 | the plan-gate records and this plan, trimmed of private citations |
  | `002-phase-P1.md` | P1 | the P1 phase records |
  | `003-phase-P2.md` | P2 | the P2 phase records |
  | `004-phase-P3.md` | P3 | the P3 phase records |
  | `005-phase-P4.md` | P4 | the P4 phase records |
  | `006-milestone-close.md` | P4 | the local close record |

  A group record states each phase's gate commands and exit codes verbatim,
  cites private specs and reviews only by digest in prose code spans, and
  names only published files in its frontmatter `evidence:` (B4). The group
  ID in `NNN-phase-P<n>.md` is question 20.
- **Group closure gate.** At each group's close, after its published records
  are written, a scratch worktree is cut from `main` and given exactly the
  tree the publication commit would hold: that group's published files (§3)
  and those of the groups before it, with the published records copied from
  `published/` to their publication paths. There, the group's focused tests,
  the guard list with `check_references`, and `uv run ruff check` each exit 0,
  and the result is recorded in the local record of the group's last phase.
  A test there checks that no published record or trimmed plan holds a
  relative link. If a published file changes after the gate, the gate is
  rerun. The scratch
  tree is deleted after the check; it is never pushed. `006-milestone-close.md`
  is checked the same way at milestone close.

## 9. Verification, baseline and affected consumers

### Baseline observed at intake (2026-12-12, `69abaffb`)

Scratch models outside the repository, run with `uv run gnd` in this worktree.

- **(a) Exact decimal aggregation.** C7a's non-whole half exists. The
  `exact-numeric-aggregates` close record accepts native Decimal and Rational
  sums, min, max and Rational averages, and Float and Number sums rounded once
  (`007-milestone-close.md`). The code agrees:
  `src/gnd/model/_validation.py` admits
  `NUMERIC_PRIMITIVES | exact_numbers.KINDS` for non-count aggregates, and
  `src/gnd/extensions.py` folds them exactly (`_aggregate_bindings`).
  Observed: a Decimal `sum`, `max` and a Decimal comparison matched their
  claims (exit 0), a wrong sum failed (exit 1), and a scaled sum across three
  printed scales matched. A `max` over Date is refused with
  `semantic:aggregate-input-type` (exit 3). The latest date is derivable today
  with a comparison rule and `negate` (observed, exit 0). The normative home
  `src/gnd/skills/gnd-orm-core/references/representation-format.md` still
  says Integer only (lines 1207 to 1209, the refusal table and the layer-2
  table), and its `round` paragraph says no rational or decimal wire scalar is
  added (lines 1177 and 1178), which predates the Decimal and Rational
  primitives, while
  `docs/reference/formats.md` ("Exact numeric values") describes the current
  behaviour. Two homes disagree; OQ1c repairs the normative one.
- **(b) Planning files required by tests.** No test or CI check requires a
  milestone to carry specs, reviews or evidence. The 127 test modules that
  name `.gnd-planning/` read named historical bytes by literal path (successor
  pins, retained evidence, inventories). Four readers are generic:
  `check_references` (`tests/test_development_scaffold.py`, in the guard list)
  resolves every relative link in every `*.md` of the tree, which gives B4;
  `tests/support/planning_tree.py` defaults to the tree but is called only on
  fixture roots; `tests/test_public_distribution.py` caps planning bytes in a
  staged distribution, in the opt-in `distribution` lane; the structure guards
  read successor files from named folders, which gives B3. CI
  (`.github/workflows/development.yml`) runs `scripts/test_affected.py`, the
  sharded default suite and four named files, and none of them asks for
  planning content.
- **Claims of the brief.** `gnd extract --value-lists` omits definitions held as
  sample rows: confirmed (no definition text in any bundle file; a proposed
  deontic list appears only as a labelled line). `gnd consolidate candidates`
  compares only fact types with identical parts: confirmed for its fact
  signals (`identical`, and `role-players` keyed by the sorted role-player
  multiset in `src/gnd/refscheme.py`); a fact type and the same one with an
  added part produced no group. Accepts entity nominations only: confirmed,
  with one exception, value equivalences (`src/gnd/evolve/nominations.py`).
  `gnd-model-from-text/SKILL.md` says aggregation is not expressible: confirmed
  at line 238, and also in `references/csdp-workflow.md` line 195 and
  `references/unattended-growth.md` step 3, which sends aggregation to open
  questions.
- **Other observations.** An unlisted value under a proposed deontic list is a
  warning and `gnd check` exits 0 (finding 3). The strict vocabulary admits
  confirmed alethic lists only (`string_code_lists` in
  `src/gnd/extract/guidelines.py`). Declaring fixed tables as a reference
  population removes them from the projection, but `header_template.covers`
  and the verbalization still list them (finding 15, partly addressed). The
  finder paired an entity with its own name type (`near-name`) but formed no
  group from five readings sharing one template, so the trigger of finding
  8's reading-pattern noise is not yet known (OQ0 spec, §6.11).

### Per-phase verification story

Every phase that changes a file outside `.gnd-planning/` records, verbatim:

```bash
uv run pytest -q tests/test_oq<ID>_<slug>.py <affected consumer files> --tb=short
```

```bash
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
```

```bash
uv run ruff check
```

`slow_cadence` names `uv run pytest -q -m "evidence or census"`. Expected
result: the phase's target tests pass with their `xfail` removed, the
remaining OQ0 targets stay strict `xfail`, and nothing else changes.

| Phase | Affected consumers to add to the focused gate (proposed; the spec settles them) |
|---|---|
| OQ0 | none beyond its own tests |
| OQ1b | `tests/test_extract*.py`, `tests/test_fidelity*.py`, reference-population and verification tests |
| OQ1c | aggregate and exact-numeric tests (`tests/fixtures/exact-numeric/` consumers), `tests/test_model_from_text*`, packaged-skill tests |
| OQ2a | derivation and synth tests it reuses |
| OQ1a | `tests/test_consolidation*.py`, nomination tests |
| OQ3c | `tests/test_consolidation*.py`, nomination and consolidation-driver tests, packaged-skill tests |
| OQ1d, OQ2b | evolve preview, apply, summary and growth-row tests |
| OQ2c | include and unattended-root tests, evolve policy tests |
| OQ3a, OQ3b, OQ4a | packaged-skill and install tests |
| OQ2d | aggregate tests |
| OQ3d | extraction, verification and fidelity tests, packaged-skill tests |
| OQ4b | extraction, verification and fidelity tests |
| OQ5 | the whole regression suite |

Closure needs a replay of every phase's focused gate on the integrated branch,
a disposition of every finding, and an inventory of claims still unverified.

## 10. Decisions and open questions

**Made by the owner on 2026-12-12 and not reopened:** PP §9, decisions 1 to 7;
the session brief's privacy, delivery and publication rulings.

**Ruled (o), 2026-12-12.** The owner accepted every proposed answer below
("approve all 3": approve the plan, take the proposed answers, run a plan
review). Each question now reads as its proposed answer. Question 2's
project.md amendment and question 16's alternative stay outside this
milestone; question 14 selects the maintained panel on this plan.

1. **The copy of PP in `notes/`.** It is kept byte-identical so citations can
   be checked. Proposed: keep it locally and leave it out of publication.
2. **Two clauses of project.md disagree.** "There is no component index in this
   repository" and the section "Component index" (`dev/components/`). The
   index exists and the brief lists it among published files. Proposed: follow
   the later section; amend project.md in a maintenance change.
3. **How deep OQ0's replay goes** (blocks OQ0). Either replies plus hand-made
   proposals, so the four rounds replay through `gnd evolve preview` and
   `apply` today, or replies plus the grown model only. Proposed: the replay
   (it reproduces finding 11 through the kind report and gives OQ1d its
   baseline). See D1 of the OQ0 spec.
4. **C3 and C8 order.** PP's C3 test "marked unusable" needs C8 acceptance,
   which is OQ3d. Proposed: OQ2c asserts the reported breach; OQ3d asserts
   the marking.
5. **Modality of confirmed rules.** A confirmed alethic rule blocks (`gnd check`
   exit 1); decision 5 says required-part rules are reported breaches.
   Proposed: closed lists are confirmed alethic, so `gnd verify` exits 1 and
   the list joins the strict vocabulary; required-part rules are confirmed
   deontic, a warning at exit 0 that acceptance reads.
6. **How a reference population is known as a list's catalogue** without a
   format change (decision 3): a documented role-name shape, a declaration in
   a separate file bound by digest, or a link through the value constraint's
   id. The mechanism is settled in OQ1b's spec. **Amended in r3:** a
   missing definition is a check that ran and failed, exit 1; a malformed
   catalogue is invalid input, exit 3 (r2 had said exit 3 for both). Because
   the mechanism waits for OQ1b's spec, finding 1's target is a ledger datum,
   not a strict `xfail`.
7. **C7a after (a).** The non-whole half is done. Proposed: keep `min` and `max`
   over Date and DateTime as one direct form, though the negation pattern
   works today, and repair the normative home in the same phase. The owner
   may narrow OQ1c to the documentation repair.
8. **C7b's scope and the set of firms** (PP §5.2 open point). Proposed: decide
   by OQ2d's measurement.
9. **OQ5's extraction.** A live run with a language model (paid, owner
   authorized, outputs over made-up reports committed as fixtures) or authored
   outputs only. Proposed: one live run, its outputs kept as fixtures.
10. **Command names.** `gnd needs check`, `gnd evolve from-reply`,
    `gnd ontology run`, and names for acceptance and scoring. Proposed in each
    spec; the owner confirms them there.
11. **Record names.** project.md's line on `NNN-plan-gate.md`,
    `NNN-phase-<ID>.md` and `NNN-milestone-close.md` "awaits the owner's
    confirmation". Proposed: use them.
12. **Group boundaries.** Proposed as §8, with OQ2a in P1. The alternative
    follows PP §6's stages literally and puts OQ2a in the second group.
13. **Counts scaled to the made-up case.** The private run's counts (45 noise
    groups, eleven event fact types, 32 open questions) are not reproduced;
    the gates use the ledger's own families and pairs. Proposed: accept.
14. **Plan review.** Which instrument and when. The four-reviewer panel needs
    the owner's credentials and sends the plan to outside providers; the plan
    is made-up material by construction (B1). Proposed: run it once on this
    plan and the OQ0 spec after the owner's privacy scan.
15. **Component index review.** 96 descriptions are older than their code. The
    owner may select a review of the index before OQ0 relies on it; planning
    continues either way.
16. **Where the stale normative statements are fixed.** Proposed: OQ1c. The
    alternative is a maintenance pull request from `main` now, which needs
    the owner's authorization because this work does not leave the local
    branch.
17. **The document link has no enforcing item.** PP §5.3 says a figure is tied
    to the document that printed it, and that each design check is enforced
    by C1 or C4, but C4's list (PP §5.2) has no item for it. Proposed: OQ2b's
    gap report lists figures with no document link.
18. **Strict `xfail` as the target mechanism.** The suite has almost no
    `xfail` today. Proposed: use it for targets on existing interfaces (B5),
    so a premature fix is loud. See D4 of the OQ0 spec.

**Open until the owner's plan gate on r4:**

19. **Where OQ5's inputs come from.** Proposed: the same single live run as
    question 9 also produces the specification, needs file, catalogue, growth
    replies and rules, by an agent following the new skill text, and the
    owner's checkpoint decisions in that run are kept; all are fixtures. The
    alternative, authored inputs played back, would prove the plumbing but
    not the skill text.
20. **The group record's name.** project.md's grammar names
    `NNN-phase-<ID>.md`. Proposed: `NNN-phase-P1.md` to `NNN-phase-P4.md`,
    with the group as the ID, so that no new record kind is needed.
21. **Where published records sit.** Proposed (§8): at the milestone
    folder's top level on `main`, as other milestones have them, with the
    local branch kept as a private archive that never meets `main`. The
    alternative keeps the published records under `published/` on `main` as
    well, which needs no archive rule but departs from where other
    milestones keep their records.

### Changes from r1 (review fixes, 002-plan-gate.md)

| Fix | Where in r2 |
|---|---|
| F01 seven gap-report kinds, the document link | §2 C4; OQ2b; obligations, finding 5 |
| F02 exit codes and counts; question 6 | §4 preamble; every gate; question 6 |
| F03 how many, exact answers, tie | OQ2d; OQ3d; OQ4b |
| F04 quarter-end Dates | OQ0 deliverable and G0.5; OQ1c |
| F05 dependency edges | §3; OQ3d's fixture rules; §9 consumers |
| F06 nominations and restructuring owners | §2 C5 and `gnd-consolidate`; OQ1a; OQ3c; obligations, findings 7 and 8 |
| F07 wider B1 and B2 guards | B1; B2; G0.6 |
| F08 published records and the closure gate | Complete when 4; B4; §3 homes; §6; §8 |
| F09 the confirmation path | OQ2c |
| F10 findings 7 and 8 reproduced, target counts | G0.3 |
| F11 OQ5's command and inputs | OQ5; question 19 |
| F12 join not connected; alternative clauses | OQ0 deliverable; OQ2a |
| F13 one owner for readiness | OQ3b; OQ4b |
| F14 gates for findings 11 and 14 | OQ3b; OQ1d; obligations, finding 11 |
| F15 `covers` in every bundle | §2 C2; OQ1b; §5 compatibility |

Single-reviewer views taken up with these fixes: OQ1c's target is the `max`
form, which cannot pass today, and the negation form is pinned separately;
G0.3 names its target counts and checks `strict=True`; G0.4 admits a stated
`quote_occurrence`; OQ4a requires 14 of 14. The OQ0 spec moves to r2 for F04,
F07, F10 and F12, and must also give OQ2c at least four proposed rules to
decide on.

### Changes from r2 (review fixes, 004-plan-gate.md)

| Fix | Where in r3 |
|---|---|
| F01 every gate input authored in OQ0 | OQ0 deliverable; OQ2b; OQ3b |
| F02 finding 3 and finding 1 become ledger data | B5; G0.3 (four strict `xfail`, eleven data); OQ1b; OQ2c; obligations, finding 3; question 6 |
| F03 published records under `published/`, written before the closure gate; the full published-file list | §3 artifact homes; §8 published records and closure gate |
| F04 verbalization and `covers` both pinned | OQ1b |
| F05 gap-report kinds scoped; open questions kept with zero uncleared | OQ2b |
| F06 the widening rerun owned by OQ2b, today's behaviour reproduced in OQ0 | OQ0 deliverable; OQ2b |
| F07 OQ1a's nominations file and pinned-include root shipped in OQ0 | OQ0 deliverable; G0.1; OQ1a |
| F08 four specification documents plus one amendment; G0.1 and G0.5 | OQ0 deliverable and gates |
| F09 gate commands and exact counts | OQ0 gate command; OQ1a; OQ3c |
| F10 the families design check gated | OQ3b; obligations, design checks |
| F11 N08's two clauses end to end, with a share-less acquisition | OQ0 deliverable; OQ2a |
| F12 OQ4a over OQ3d's accepted view | §3 (OQ4a on OQ3d); OQ4a |
| F13 the catalogue check exits 1 on a missing definition | §2 C2; OQ1b; question 6 |

Single-reviewer views taken up with these fixes: OQ2a's time-bound test also
covers the needs-file reader (B9); OQ3c's after-apply check names its
restructured binding and population. The other single views stay in the r4
report. The OQ0 spec's required r2 changes are listed in OQ0's deliverable.

### Changes from r3 (review fixes, 006-plan-gate.md)

| Fix | Where in r4 |
|---|---|
| F01 the OQ0 spec's change list completed | OQ0 deliverable (X1 and X3 as data, R13 restated, case-2 population, required-part rules, test module name) |
| F02 OQ0 fixes the content of every gate input; later phases only transcribe | OQ0 deliverable; OQ2b; OQ2c; OQ3c; OQ2d; OQ3d; OQ4b |
| F03 N08 gives one row per acquisition; three acquisitions | OQ2a |
| F04 published records: paths, no relative links, the archive rule | header; §3 artifact homes; §8; question 21 |
| F05 OQ5's full replay chain and the source of every input | OQ5; question 19 |
| F06 every target classified; the widening baseline decided by OQ0 | B5; G0.3; OQ2b |
| F07 OQ2c's packet and second checkpoint gated | OQ2c |
| F08 commands and exit codes for the remaining items | OQ3b; OQ2b |
| F09 stale and two-way text | header; §2 C2 and C4; OQ1b; §5; obligations, finding 5; questions 19 and 20 |
| F10 the family outcome owned by OQ3b, which now runs after OQ3c | §3; §4 order; OQ3b; §8 |
| F11 OQ2c's deontic breach on its own population | OQ0 deliverable; OQ2c |
| F12 OQ2d's direct forms gated | OQ2d |
| F13 an unconstrained fact type kept with a reason is cleared | OQ0 deliverable; §2 C4; OQ2b |
| F14 Date `min` and DateTime `min` and `max` gated | OQ0 deliverable; OQ1c |

Single-reviewer views taken up with these fixes: the needs format marks
question parameters, which the gap report reads; OQ4a's two runs both go
through acceptance; OQ4b's gate checks that OQ3b's readiness fields do not
change. The other single views stay in the r5 report: how the closure replay
treats tests a later phase rewrites, the B2 guard's exemption for its own
source, a component-index check at group close, and the baseline count of
test modules.
