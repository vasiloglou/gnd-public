# Plan: making gnd-ontology fit for building a model from questions

Status: the owner decided the open points on 2026-12-12 (section 9). Nothing is started and no
piece is sized.

This is the public copy of the plan. It comes from one run of `gnd-ontology` (GND 0.7.2) on a
private project, and from three independent critiques of that run. The project, its documents, its questions, the run and the
critiques are private and are not part of this repository. This copy names none of them. Every
test below is stated against made-up material built for the purpose.

## 1. The problem in one paragraph

The owner expected this chain to work: give `gnd-ontology` a set of questions, get a model that
holds every fact the questions need, extract documents into it in one standard form, and answer
the questions with rules. On a question set over company financial reports the skill did build a
valid model that accounts for every data need of the questions. But nothing in the skill tests
whether a fact survives the trip from a document, through the model, to a question's answer. The
run passed every gate GND has and still produced a model on which the extractor is not told what
the standard names mean, missing parts of a fact are not errors, a company total cannot be told
apart from a breakdown figure, and split-up facts can be joined back together wrongly.

## 2. Goal and what "fixed" means

**Goal.** A person hands GND a set of questions (or their data needs) and gets a model that is
ready for extraction and rules, with evidence for that readiness produced before any paid
extraction.

**The test of the whole plan.** Five representative cases answer correctly end to end on made-up
reports. That is the milestone's exit.

1. a company total against its breakdowns by division and by region;
2. one printed line that is two measures at once (a profit figure and the part of it
   attributable to the owners);
3. two transactions that involve the same business;
4. the latest reported quarter (a computed answer);
5. the same division or asset name under two companies, which must stay two things.

Scoring the full private question set comes after the milestone, outside this repository. What
is reported back from it is the owner's decision.

**Not goals.** Changing GND's ORM format beyond what the components below need; replacing the
unattended growth procedure for document corpora; improving extraction quality as such.

## 3. What the three critiques found

Items marked *checked* were verified against the model or the skill text.

| # | Finding | Where the fault lies |
|---|---|---|
| 1 | The extractor gets the names of a closed list of standard measures without their definitions. The definitions are sample rows, which the extraction bundle does not carry. *Checked.* | Tooling, skill text |
| 2 | The closed list was incomplete for a few needs. The grower worked around it by naming the measure in the fact type, so a figure's measure is said in two different ways. | Inputs, skill text |
| 3 | Every rule is advisory and none is a "must have" rule. A figure with no measure, period or company passes `gnd verify`. The strict extraction vocabulary takes only confirmed, hard lists, so the closed list is not in it. *Checked.* | Skill text, tooling |
| 4 | A company total cannot be told apart from a breakdown. The need for a company total uses the same fact types as the need for a division figure minus one, so a rule for the total also matches every division figure. *Checked.* | Skill text, execution |
| 5 | Splitting a need into small facts loses which facts belong together. A transaction's parties and date are in one fact and its price in another, joined only by the business; two transactions of one business pair every price with every transaction. No figure is linked to the document that reported it. *Checked.* | Skill text, execution |
| 6 | Things are identified by a bare name. The same division or asset name under two companies is one thing in the model. How period and figure keys are built is unspecified. | Inputs, execution |
| 7 | Overlapping fact types remain: one relationship held four ways, eleven fact types for one kind of event, three date facts for one role, and a registry number held both as an identifier and as a figure. | Skill text, execution |
| 8 | The redundancy finder is noisy and misses the real overlaps. Most of its groups were noise (45 of 58, of which 36 came from one reading pattern and 3 paired an entity with its own name type). It compares fact types with identical parts only, so it never groups a fact type with the same one plus an added part. It accepts nominations of entities only, so the grower's fact-level nominations have nowhere to go. | Tooling |
| 9 | "Every need is held" proves little. The checker tests ids and citations. Reviewers found wrong mappings by reading: a need that drops one of its parts, a need for "share or amount" that keeps only the share, two needs of different meaning bound to one fact type, a text forced into another role. | Scope, execution |
| 10 | Computed answers have no owner. The growth procedure sends sums and maximums to open questions, although the rule format has `count`, `sum`, `min`, `max`, `avg`. Those work on integers only, so a maximum over dates (the latest quarter) is not expressible, and the grower stored it as a fact to extract. One skill file still says aggregation is not expressible. *Checked.* | Skill text, tooling |
| 11 | The skill assumes documents that state facts. On a specification its kind report reads "insufficient, 0 distinct" for every new kind, its rule inference finds no cue words, and its headline freeze measure is zero by construction. | Scope |
| 12 | The doubts the grower records have no reader. It wrote 32 open questions; no step of `gnd-ontology`, `gnd-consolidate` or `gnd-populate` consumes them. | Skill text |
| 13 | A later document cannot amend an earlier one. The grower believed it could not widen the closed list; the evolution contract in fact admits a wider list as a weakening. Either way the skill has no "the specification is incomplete, stop and amend" outcome. *Checked.* | Skill text, execution |
| 14 | Each host rebuilds the plumbing. The grower wrote 272 lines to turn its reply into a proposal (GND "does not read the reply"), and that script under-reported reuse. The run record and the checkpoint packet were written by hand. | Tooling |
| 15 | The fixed arithmetic tables the figure rules depend on (scale exponents, powers of ten) are sample rows, not declared reference populations, so extraction is asked for them. | Inputs, tooling |

## 4. Principles the fix follows

1. **Readiness is shown by a round trip, not by validation.** A model is ready when each need
   can be written as facts and read back as exactly the intended answer, on small made-up cases,
   before any document is extracted.
2. **Building from a specification is its own mode.** Its inputs are requirements, not documents
   that state facts, and its checks and measures differ.
3. **A closed vocabulary travels with its meaning.** Wherever the allowed names go, the
   definitions, aliases and exclusions go with them.
4. **Rules become binding through one owner gate.** Unattended growth proposes; the checkpoint
   confirms. After that a value outside a confirmed closed list fails `gnd verify`, and a fact
   that lacks a required part is reported and kept out of answers.
5. **A gap in the specification stops the round.** The grower reports it and the specification
   is amended. It does not invent structure to get past it.
6. **Every doubt is closed by someone.** Open questions are a tracked list with an outcome each.
7. **GND ships the plumbing.** A host should not write a translator, a run record or a review
   packet.

## 5. What exists at the end

### 5.1 Skills

| Skill | New or changed | What it does |
|---|---|---|
| `gnd-question-spec` | New | Turns questions into a typed specification: the needs, the closed vocabularies with definitions, how each kind of thing is identified, which parts of a fact are required, and which answers are computed. Reviews the vocabulary for completeness against the needs before any growth. Writes the specification as documents the growth procedure can cite, in the wording it recognizes ("every", "exactly one", "one of"). |
| `gnd-ontology` | Changed | Gains a specification mode, the stop-on-gap outcome, the open-question list, design checks for grain, identity and rejoining, a checkpoint that also confirms rules, and readiness measures for a specification run. |
| `gnd-consolidate` | Changed | Reviews fact-level nominations and restructurings (a missing entity for an event or a disclosure), not only entity merges. Uses the improved finder. |
| `gnd-populate`, `gnd-extract` | Changed | Assisted extraction receives the vocabulary catalogue. A population is checked for use in answering, separately from faithful extraction. |
| `gnd-question-rules` | New | Writes one rule per question. Classifies each answer as reported or computed, uses the aggregate forms, reports precisely what the rule language cannot express, and tests each rule on made-up cases. |
| `gnd-model-from-text` | Small fix | Remove the sentence that says aggregation is not expressible. |

The specification mode lives inside `gnd-ontology` (decision 1), because the round, checkpoint
and freeze machinery is the same and a second skill would copy it.

### 5.2 Software components

Each line gives what goes in, what comes out, and the test that shows it works. "The regression
case" is the made-up case of stage 0.

**C1. Typed needs file and the round-trip check** (findings 4, 5, 9; the centre of the plan)
- In: the model; a needs file where each need lists its parts and kinds, and a *binding*: which
  fact type and role holds each part, the constants (the measure is a named one), the join
  variables, the grain (company total, division, division by region) and how many rows one
  instance yields.
- What it does: for each need it builds small made-up populations (`gnd synth` already builds
  labelled populations) holding one true instance, the near neighbours that share its fact
  types, and two instances that share a part. It runs the binding as a query and checks that it
  returns exactly the intended rows.
- Out: per need, pass or a named failure: part not bound, join not connected, neighbour also
  matched, instances cross-joined, kind mismatch.
- Test: on the regression case it fails the company-total need against the division need (the
  total matches division figures), the two-transactions need (cross-join), a need with an
  unbound part, and two needs of different meaning bound to one fact type. It passes after the
  model is repaired.

**C2. Vocabulary catalogue** (findings 1, 2, 15)
- In: a closed list whose values each carry a definition, aliases, exclusions and an example,
  held as a declared reference population bound to the model by digest (decision 3).
- Check: every allowed value has a definition; a value without one fails the catalogue.
- Out: `gnd extract --value-lists` renders every value with its meaning in the bundle; fixed
  arithmetic tables are declared the same way and are no longer asked of the extractor.
- Test: the bundle for the regression model contains every definition of its closed list; the
  scale and power tables are absent from the extraction header.

**C3. Confirmation gate** (finding 3)
- In: the unattended model at a checkpoint and the owner's decision per proposed rule
  (confirm as binding, keep advisory with a reason, reject).
- Out: a reviewed model file in which confirmed rules are `user-supplied`, `confirmed` and,
  where the owner says so, `alethic`, each tied to the proposal it came from. The fact types a
  confirmed rule governs move to the reviewed file with it. Further growth includes the file by
  pin, which is the arrangement GND already documents for a reviewed vocabulary (decision 2).
- Test: after the closed list is confirmed as binding, `gnd verify` exits 1 on a population with
  an unlisted name, and the list appears in the strict extraction vocabulary. After "every
  reported figure has a measure" is confirmed, a figure without one is reported as a breach and
  marked unusable; the population is not blocked (decision 5).

**C4. Gap report and open-question list** (findings 2, 6, 11, 12, 13)
- In: the model after a round, the round's reply, the needs file.
- Out, as one machine-readable report the checkpoint must clear:
  - text value types that a need filters or joins on and that have no closed list;
  - entity types identified by a bare name, with the facts in which that could collide;
  - fact types with neither a uniqueness nor a required-part rule and no recorded reason;
  - measures named in a fact type instead of in the vocabulary;
  - needs whose figure has no measure;
  - every open question, with a status: open, resolved by a change, kept with a reason, or
    sent back as a specification amendment.
- A reply may also declare a **specification gap**; the round is then not applied until the
  specification is amended and the affected round rerun. Widening a closed list in an amended
  document is already admitted by the evolution contract.
- Test: on the regression case the report lists the measure-named fact types, the free-text
  types that needs filter on, the name-keyed entity types and every open question; the round
  whose needs the closed list cannot cover is held back as a specification gap.

**C5. Finder, second version** (findings 7, 8)
- Adds a contained-parts signal: fact types whose parts include all the parts of another.
- Reports one group per reading pattern, not one per pair.
- Drops pairs of an entity and its own name type, and groups made only of pinned root elements.
- Remembers a reviewed "keep" until the evidence changes.
- Accepts fact-level nominations and proposals for a missing entity, with located evidence.
- Test: on the regression model the noise groups fall to at most 3, each overlapping family
  appears as one group, and every pair of a fact type and the same one with an added part is
  grouped. (In the private run the noise was 45 groups, and the current finder grouped 2 of 18
  such pairs in an earlier hand-built model.)

**C6. Run tooling** (finding 14)
- `gnd evolve from-reply`: turns a growth reply into a proposal, locating quotes, and reports
  reuse correctly.
- `gnd ontology run init | status | checkpoint`: writes and reads the run record (ordered
  documents with digests, model digest per round, checkpoint state) and produces the checkpoint
  packet: what is due and why, the finder's groups, the gap report, the rules awaiting
  confirmation, and a decision template.
- Test: the regression run is reproduced from its replies with no host script, and the packet
  lists its pending decisions.

**C7. Rule language** (finding 10; decision 4)
- C7a: `min` and `max` over dates; sums and comparisons over figures that are not whole numbers
  (through a figure's mantissa and places, or a decimal type).
- C7b: direct forms for answers over several companies and years: combined (one sum over a set
  of companies), largest of (the company that holds the maximum, not only the maximum), how
  many, and grew fastest (the company with the largest change between two periods).
- Evidence for C7b's scope: in an earlier set of question rules for the same private questions,
  nearly every aggregation rule returned one row per company with no sum, maximum or count. One
  rule did add two companies' figures with a self-join, so part of this is expressible today.
- Open design point for C7b: a question rule does not name a company, so the form has to take
  the set of companies as a role or a parameter.
- Test: "latest reported quarter" is a derived fact type and evaluates; a combined profit of
  three companies is one sum, correct when the reports print different scales; "which of these
  companies had the largest revenue" and "which grew fastest" each return one company.

**C8. Population acceptance and end-to-end scoring** (findings 3, 11)
- Acceptance: given a verified population, mark which observations are complete enough to
  answer with, by kind, and say why the rest are not. Question rules read only the marked ones.
  Nothing is removed from the population and no population is blocked (decision 5). Faithful
  extraction and its warnings stay.
- Scoring: given development documents with expected facts and expected answers, report
  extraction recall and precision, whether equivalent captions land on the same measure,
  whether needs rejoin correctly, how many question rules run, and how many answers are right.
  These replace the two document-support fractions as the readiness measures of a
  specification run; the fractions stay as diagnostics.

### 5.3 Design checks added to the growth procedure

These are text in the specification mode of the procedure, each enforced by C1 or C4.

- **Grain.** Every observation says what it is a figure *of*: the whole company, a division, a
  division within a region. A query for the least specific need must not match facts of a more
  specific one.
- **Rejoining.** When a need of three or more parts is split across fact types, something must
  tie the pieces of one instance together: a shared figure, or an entity for the event (a
  transaction, a disclosure). Two instances that share a part must come back as two.
- **Identity.** For each kind of thing the specification says what identifies it (a division by
  its company and its name) and how the key is built. A figure is tied to the document that
  printed it.
- **One home for a measure.** What a figure measures is said by its measure name and never by
  the fact type; if the vocabulary lacks the measure, that is a specification gap.
- **Families.** Fact types over the same pair of things that differ by one added part are
  either one fact type, or tied by an explicit rule, or justified as different facts.
- **Required parts.** For each fact type the specification says which parts every instance
  must have; the grower proposes the rule and the checkpoint confirms it.

## 6. Order of work

| Stage | Work | Depends on | Why this order |
|---|---|---|---|
| 0 | Build a made-up regression case that reproduces each defect above: a small question set with its needs, a closed list with a deliberate gap, the grown model, the growth replies, the finder output and the expected results. No private material goes into it. | Nothing | Every later test is stated against it. |
| 1a | C5, finder second version. | 0 | Independent; the checkpoint needs it. |
| 1b | C2, vocabulary catalogue in the model and the bundle. | 0 | Independent; closes the most direct cause of the original failure. |
| 1c | C7a, dates and non-whole figures in aggregates; the one-sentence fix in `gnd-model-from-text`. | 0 | Independent; C1 and the rules skill use it. |
| 1d | C6, `from-reply` and the run record. | 0 | Independent; removes per-host scripts before the skills are rewritten. |
| 2a | C1, typed needs file and round-trip check. | 1c | The central gate; needs the evaluator from 1c for computed needs. |
| 2b | C4, gap report, open-question list, specification-gap outcome. | 1d | Reads replies in the packaged form. |
| 2c | C3, confirmation gate. | 0 | The reviewed, pinned file needs no change to the model format (decision 2). |
| 2d | C7b, forms over several companies and years. | 1c | A larger change to the evaluator, kept off the path to 2a so the central gate is not delayed. |
| 3a | `gnd-question-spec` skill. | 2a, 1b | Produces the needs file and the catalogue. |
| 3b | `gnd-ontology` specification mode with the design checks and the new checkpoint. | 2a, 2b, 2c, 1a | Wires the gates together. |
| 3c | `gnd-consolidate` changes. | 1a | Uses fact-level nominations. |
| 3d | `gnd-populate` and `gnd-extract` changes; acceptance half of C8. | 1b, 2c | Needs the catalogue and binding rules. |
| 4a | `gnd-question-rules` skill. | 2a, 1c, 2d, 3b | Writes rules against a model that passed C1. |
| 4b | Scoring half of C8. | 3d, 4a | Needs populations and rules. |
| 5 | Prove it: specification, growth, checkpoint and the five cases end to end on the made-up reports. | All | The milestone's exit. |

Stages 1a to 1d can run in parallel. Stage 2a is the one to protect: without it the rest
improves the model's hygiene but still cannot say whether the questions are answerable.

## 7. What is not known

- **No extraction and no rule had run on the grown model** when the critiques were written.
  Findings 4, 5 and 9 were read from the model and its needs accounting, not observed in an
  answer.
- **The two outside reviewers could not run GND.** They worked from files.
- **Three language models agree; no person has reviewed the findings.** Agreement between them
  is evidence, not proof. The driving agent checked twelve of the other reviewers' claims and
  all held; the rest are unchecked.
- **The size of each piece is not estimated.** C1, C3 and C7b touch GND's core and are the
  largest.
- **C7b's forms are not designed.** How a rule receives the set of companies is open, and so is
  which forms questions really need.
- **The made-up regression case is not designed.** It has to reproduce each defect with no
  private question, company or document.
- **Whether small facts or wide facts suit figures better is undecided.** The plan requires
  either to pass the grain and rejoining checks and does not pick one.

## 8. Source and privacy

The run, the critiques and the question set behind this plan belong to a private project. They
stay in that project's repository. Nothing that names the project, its companies, its documents
or its questions is to be added to this repository, its issues or its pull requests. Phases of
this milestone state their tests on the made-up regression case only.

## 9. Decisions (owner, 2026-12-12)

| # | Decision | Chosen |
|---|---|---|
| 1 | Specification-driven growth: a mode of `gnd-ontology` or a separate skill | A mode of `gnd-ontology`. |
| 2 | How a model leaves unattended mode | A reviewed model file that later growth includes by pin. The unattended source rules are unchanged. |
| 3 | Where definitions live | A declared reference population. No change to the model format. |
| 4 | How far the rule language goes | Dates and non-whole figures, and also direct forms over several companies and years (C7a and C7b). |
| 5 | Incomplete facts in a population | Marked; question rules skip them; no population is blocked. Required-part rules are reported breaches, not hard failures. |
| 6 | The test cases | Five: the four first proposed, plus one for identity. |
| 7 | The full private question set | Scored after the milestone, outside this repository. The milestone exits on the five cases. |
