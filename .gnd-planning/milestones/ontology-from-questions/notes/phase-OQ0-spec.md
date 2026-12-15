# Phase OQ0 · The made-up regression case

## 1. Status

Draft r2, 2026-12-13 · written against the approved plan r4 (008-plan-gate.md)
· D1 to D6 ruled by the owner on 2026-12-12 (o) · D7 to D10 are new and
proposed · **awaiting the owner's spec gate; not implementable until that
gate approves these bytes.** No review has run on this spec. Authoring it did
not start the phase.

Changes from r1 are marked (r2). They are the changes plan r4's OQ0
deliverable lists; §12 maps each one to its place here.

## 2. Provenance

- Plan: [ontology-from-questions-plan.md](ontology-from-questions-plan.md),
  r4, approved, SHA-256
  `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc`: §0 (B1,
  B2, B4, B5), §4 "OQ0" and every later gate that reads an OQ0 input, §9 and
  §10.
- Source: [source-plan-public.md](source-plan-public.md) (PP), SHA-256
  `b6cddb9d8e0a6039063d153b743b61db254f0147ee1f3febda12829c255dfb54`:
  §2 (five cases), §3 (findings 1 to 15), §5.2 (each component's test "on the
  regression case"), §6 stage 0, §7 ("The made-up regression case is not
  designed").
- Baseline: `main` at `69abaffb`, GND 0.7.2. The observations quoted in §6.11
  come from scratch models outside the repository on 2026-12-12 (plan §9),
  and from reading the code on 2026-12-13 where marked "read".
- Reviews: none of this spec. Three plan reviews (002, 004 and 006 plan-gate
  records) read r1 of this spec as context, and their fixes shaped r2.

## 3. Obligations

| # | Obligation | Source | Discharged in |
|---|---|---|---|
| O1 | Reproduce each of findings 1 to 15 with no private material | PP §6 stage 0; plan G0.2 | §6.11 ledger; §8 T7, R1 to R15 |
| O2 | A small question set with its needs | PP §6 stage 0 | §6.3, §6.4 |
| O3 | A closed list with a deliberate gap | PP §6 stage 0 | §6.5 |
| O4 | The grown model and the growth replies | PP §6 stage 0 | §6.6, §6.7 |
| O5 | The finder output | PP §6 stage 0 | §6.11 F8; §8 R8 |
| O6 | The expected results | PP §6 stage 0 | §6.10, §6.11, `expected/` |
| O7 | The five end-to-end cases, designed | PP §2; decision 6 | §6.3 Q01 to Q10; §6.10 |
| O8 | Inputs every later component test needs | PP §5.2 C1 to C8 tests | §6.4 to §6.10 |
| O9 | Made-up names only, with a roster, checked over every string of every fixture (r2) | plan B1; brief | §6.2; §8 T5 |
| O10 | Tests read nothing under `.gnd-planning/`: static and run-time guards (r2) | plan B2; brief | §8 T6, T6b |
| O11 | Fixtures under `tests/fixtures/` | brief | §6.1 |
| O12 | Answer key split from the entry point | spec-note contract §11 | §6.1, §11 |
| O13 | Guard list and lint on a change outside `.gnd-planning/` | project.md | §8 T9 |
| O14 | Gates G0.1 to G0.7, each a named test | plan §4 | §8 (gate column) |
| O15 | (r2) The content and expected outcome of every input a later gate reads is fixed here, before any fix | plan r4, OQ0 deliverable | §6.13; §8 T10 |

## 4. Standing rules bound to this phase

| Rule | Binding in OQ0 |
|---|---|
| 1 Totality belongs to the function | Inapplicable: OQ0 adds no product code and no consumer of untrusted input. Test helpers read committed fixtures with `yaml.safe_load` and `json.loads`. |
| 2 An input cap bounds the document | Inapplicable for the same reason. The finder and kind-report runs in R8 and R11 stay under their existing caps; a partial search (exit 19) fails the test instead of passing quietly. |
| 3 Validation order is stated | Inapplicable: no new boundary. |
| 4 One walk over N kinds | The ledger is walked by one parametrized test per section: findings (T7) and inputs (T10). There are no hand-written completeness checks per finding. |
| 5 One home | `expected/ledger.yaml` is the one home of the finding-to-test mapping, the counts later gates copy, and the content of later gates' inputs. The gold facts are the one home of expected values; the answers are derived from them and checked (T4). |
| 6 Measurement, not argument | The finder's groups (F8), the kind report (F11), the naive-binding row counts (G0.5), today's refusal of the nominations (R16) and today's preview of the widening (R13) are measured on the authored fixture and recorded. Their classification is written after the measurement, with a reason per item. |
| B1 made-up material (r2) | §6.2 roster; T5 walks every string scalar of every fixture file with the detection rule of D7. |
| B2 no `.gnd-planning` reads (r2) | T6: an `ast` walk over `tests/test_oq*.py` and `tests/support/oq*.py` that refuses a string constant holding the planning folder's name and any import of the six support modules that name the planning folder today: `planning_tree`, `pyrel_application_successors`, `rf1_pins`, `rf5_sources`, `rf8_sources` and `rf9_ci_sources` (the list is one constant in the guard; a test recomputes it by scanning `tests/support/` and fails if a new reader is missing from it). The guard writes its own needle as two joined pieces, so its source holds no such constant. T6b: an autouse fixture in `tests/support/oq_regression.py` wraps `builtins.open`, `io.open` and `pathlib.Path.open` and fails any open whose resolved path lies under the planning folder; it also catches a path a test assembles in pieces. Tests of this milestone that start a subprocess pass an explicit `cwd` under `tmp_path` and no planning path in `argv`, which T6 checks for the literal case. |
| B5 reproduction and target | §6.12. |
| Failure class: a fixture that cannot tell two readings apart | Every ledger row names its discriminating instance, such as the Retail divisions of two firms or the two Juniper Lane acquisitions. |
| Failure class: fixtures are fixture models | The deontic half of the closed list (an unlisted value as a warning) and its alethic half (the confirmed list blocking) are both reachable; §6.9 carries the unlisted value in its own population. |

## 5. Goal

A committed fixture corpus and one test module such that, on `main` plus this
phase: `gnd validate` exits 0 on the seed, the grown model, the repaired model
and the pinned-include root with every specification document supplied; each
reproduction test passes; each of the six strict `xfail` targets fails as
expected (reported `xfailed`); the ledger walks find a reproduction and a
target for findings 1 to 15 and a fixed content and outcome for every later
gate's input; the gold quotes locate; the arithmetic checks hold under exact
`Fraction`; and the guard list and `uv run ruff check` exit 0.

## 6. Design

### Reuse

| Capability | Searches run | Found | Decision |
|---|---|---|---|
| Run GND commands in a test | `git grep "from gnd.cli import main"` (82 files) | `gnd.cli.main` in process; `subprocess.run([sys.executable, "-m", "gnd", ...])` (42 sites) | reuse `gnd.cli.main` with captured output; subprocess only where a command needs a clean process |
| Model queries in assertions | `components_index.py search model queries` | `model.query_index` (`ModelIndex`) | reuse; no second matcher (project.md) |
| Quote location | `components_index.py search growth reply proposal`; `git grep NFC src/gnd` | the host locating rule in `unattended-growth.md` ("The reply shape") | reuse the stated rule (NFC, exactly one match or `quote_occurrence`) in a test helper; the product locator is OQ1d's |
| Consolidation baseline and nominations | `components_index.py search consolidation candidates` | `evolve.candidates` (`discover_candidates`), `evolve.nominations` | reuse through `gnd consolidate candidates`, with `--nominations` for R16 |
| Exact arithmetic oracle | `components_index.py search aggregate` | `semantics.extensions` uses `Fraction` | the test uses Python's `fractions.Fraction` independently, never the product evaluator |
| Evolution replay (D1) | `components_index.py search kind report` | `evolve.command`, `evolve.policy` | reuse `gnd evolve preview` and `apply` |

### 6.1 Layout

```
tests/fixtures/ontology-from-questions/regression/
  README.md                 entry point: the world, the inputs, how to run; no answers
  names.yaml                roster of every invented proper name, by kind, and
                            the allowlist of ordinary capitalized words (D7)
  questions.yaml            Q01 to Q14, templated, with parameters per instance
  needs.v0.yaml             data needs per question (provisional format, §6.4)
  spec/01-measures.md       the closed list document (with the gap)
  spec/02-figures.md        needs written as specification text
  spec/03-transactions.md
  spec/04-profit-attribution.md
  spec/01-measures-amended.md   the amendment that widens the list
  growth/seed.orm.yaml      empty unattended root (version 5)
  growth/round-01.reply.json ... round-04.reply.json        the defective replies
  growth/round-01.proposal.json ... round-04.proposal.json  (D1)
  growth/repaired/round-01.reply.json ... round-04.reply.json   (r2) repaired replies
  growth/round-04-gap.reply.json      (r2) round 4 declaring the specification gap
  growth/round-04-rerun.reply.json    (r2) round 4 rerun against the amended document
  grown/model.orm.yaml      result of the four defective rounds
  repaired/model.orm.yaml   the same world modelled to pass the design checks (D2)
  repaired/references/catalogue.pop.json, tables.pop.json
  nominations/transaction-family.json   (r2) fact-level nomination and missing-entity proposal
  pinned/root.orm.yaml, pinned/reviewed.orm.yaml   (r2) a root with a pinned include
  reports/alderbrook-pantry.md, birchmoor-haulage.md, cobwell-instruments.md
  populations/              small populations for the reproductions (§6.9)
  expected/                 the answer key, split from the entry point
    facts.yaml              gold observations, model-neutral, with quotes
    answers.yaml            exact answers for each question instance
    ledger.yaml             sections: findings, counts, inputs (§6.11, §6.13)
    finder-baseline.json    gnd consolidate candidates output on grown/
    finder-classification.yaml   each group: real overlap or noise, with reason
    targets.yaml            data for targets that are not strict xfail tests
tests/support/oq_regression.py   paths, helpers and the run-time guard
tests/test_oq0_regression_case.py
```

### 6.2 The invented world

Roster (`names.yaml`). Every proper name below is invented for this fixture.

| Kind | Names |
|---|---|
| Firm | Alderbrook Pantry plc, Birchmoor Haulage plc, Cobwell Instruments plc |
| Division | Retail (Alderbrook), Wholesale (Alderbrook), Retail (Birchmoor), Contract Logistics (Birchmoor), Sensors (Cobwell), Services (Cobwell) |
| Region | North, South, West |
| Business | Juniper Lane Bakeries Ltd; (r2) Fennick Yard Storage Ltd |
| Other party | "the founding shareholders" of Juniper Lane; (r2) "its former owner" for Fennick Yard (descriptions, not names) |

Printed scales differ on purpose: Alderbrook reports in millions, Birchmoor in
thousands, Cobwell in units. Periods are quarters `2026-Q1` to `2026-Q3`;
Cobwell has reported only `2026-Q1` and `2026-Q2`.

(r2) Each quarter carries its quarter-end Date: 2026-03-31, 2026-06-30 and
2026-09-30. Each report states the time it was published, as a DateTime with
a UTC offset:

| Report | Published | Instant in UTC |
|---|---|---|
| Alderbrook | `2026-10-21T08:30:00.250+01:00` | 2026-10-21 07:30:00.250 |
| Birchmoor | `2026-10-21T07:45:00+00:00` | 2026-10-21 07:45:00 |
| Cobwell | `2026-07-30T18:00:00.5-04:00` | 2026-07-30 22:00:00.5 |

The latest by instant is Birchmoor's; the greatest as a string is
Alderbrook's. This is the instance that tells instant order from string
order. `popvalidate` accepts these literal forms today (read:
`_ISO_DATETIME`).

### 6.3 Questions

Templates hold no firm name (questions are company-agnostic templates);
`questions.yaml` gives the instances tested.

| ID | Template | Case or component |
|---|---|---|
| Q01 | What was {firm}'s total revenue for {quarter}? | case 1, company grain |
| Q02 | What was {firm}'s revenue for each division for {quarter}? | case 1, division grain |
| Q03 | What was {firm}'s revenue for each region for {quarter}? | case 1, region grain |
| Q04 | What was {firm}'s revenue for each division within each region for {quarter}? | case 1, division-by-region grain |
| Q05 | What was {firm}'s profit for the period for {quarter}? | case 2 |
| Q06 | What profit for {quarter} was attributable to owners of {firm}'s parent? | case 2; the gap measure |
| Q07 | In which businesses did {firm} acquire stakes, from whom, when was each acquisition announced and completed, and for what consideration? | case 3 |
| Q08 | What share of {business} did {firm} acquire in each transaction, or, where no share is given, for what amount? | finding 9, "share or amount" |
| Q09 | What is the latest quarter for which {firm} has reported results? | case 4, computed |
| Q10 | What was the revenue for {quarter} of each division named {division}, and which firm does each belong to? | case 5, identity |
| Q11 | What was the combined operating profit of {firms} for {quarter}? | C7b combined, across scales |
| Q12 | Which of {firms} had the largest revenue for {quarter}? | C7b largest of |
| Q13 | Which of {firms} grew revenue fastest, in percentage terms, between {quarter1} and {quarter2}? | C7b grew fastest; absolute change gives a different firm |
| Q14 | How many divisions does {firm} report for {quarter}? | C7b how many |

### 6.4 Needs (provisional format v0)

OQ0 owns a minimal format; OQ2a designs version 1 and converts this file (D3).
One entry per need. `as_grown` is the needs accounting the defective growth
produced, with five planted errors. `repaired` binds the same need to the
repaired model. (r2) A part may carry `parameter: true`: the question supplies
its value. OQ2a's format keeps this mark, and OQ2b's gap report reads it.

```yaml
format: oq-needs-v0
needs:
  - id: N01-total-revenue
    question: Q01
    parts:
      - {name: firm, kind: entity, parameter: true}
      - {name: period, kind: value, primitive: String, parameter: true}
      - {name: amount, kind: value, primitive: Decimal}
    constants: {measure: revenue}
    grain: company
    rows_per_instance: 1
    as_grown:
      fact_types: [observation_of_firm, observation_for_period, observation_has_measure, observation_has_amount]
    repaired:
      fact_types: [observation_of_firm, observation_for_period, observation_has_measure, observation_has_amount, observation_has_scope]
      constants: {scope: company}
```

The five planted errors in `as_grown` (finding 9):

| Need | Error | What a reader would notice | C1 outcome wanted |
|---|---|---|---|
| N04 division within region | drops the region part | the binding has no region role | `part-not-bound` |
| N08 share or amount | keeps only the share | the amount alternative is unbound | `part-not-bound` |
| N07a completion date and N07b announcement date | two needs of different meaning bound to one fact type | both bind `business_acquisition_dated` | `neighbour-matched`, each |
| N07c seller | a description forced into the firm role | "the founding shareholders" bound as a `firm` | `kind-mismatch` |
| (r2) N03 region revenue | reaches the firm through `division_of_firm`, which shares no variable with the observation facts | two groups of fact types with nothing joining them | `join-not-connected` |

(r2) N08's `repaired` binding has two clauses. The share clause reads the
acquisition's share. The amount clause reads its consideration and applies
only where the acquisition has no share fact, written with `negate`. Over the
repaired gold facts it returns exactly 3 rows: Alderbrook's two acquisitions
through the share clause (both also state an amount) and Birchmoor's through
the amount clause.

### 6.5 Specification documents and the closed list

Four specification documents and one amendment of the first.

`spec/01-measures.md` states, in the cue wording the growth procedure
recognizes, "The reported measure is one of: revenue, operating profit, profit
for the period", with a definition, aliases, an exclusion and an example for
each, and the scale table ("thousands means times 10 to the power 3; millions
means times 10 to the power 6"). **The gap:** it lacks "profit attributable to
owners of the parent", which Q06 needs. `spec/01-measures-amended.md` adds it,
with its definition, aliases, exclusion and example.

The other three documents state the needs. `spec/02-figures.md` says "every
reported figure has exactly one measure and one period", "a division belongs
to exactly one firm", and that a figure is tied to the document that printed
it. `spec/03-transactions.md` covers acquisitions. `spec/04-profit-attribution.md`
covers the attributable profit.

### 6.6 Growth rounds and replies

Four rounds, one document each, in the reply shape of `unattended-growth.md`.
The replies are authored to behave as the defective growth did.

| Round | Document | What the reply does (defects) |
|---|---|---|
| 1 | 01-measures | closed list as a proposed deontic `value` constraint (3); definitions as sample rows of `measure_has_definition` (1); scale and power tables as sample rows (15) |
| 2 | 02-figures | split observation facts with no grain marker (4); `division` and `observation` identified by bare strings with no key rule (6); "every figure has a measure" and "every figure has a period" each as a proposed deontic `mandatory` (3); no link from a figure to its document (5); two many-to-many name facts with no constraint (C4 kind 3) |
| 3 | 03-transactions | parties and date in one fact, price in another, joined by the business (5); the relationship held four ways, three date facts for one role, a registry number as identifier and as figure (7); a proposed uniqueness "a business is acquired at most once", which the two Juniper Lane acquisitions contradict (3) |
| 4 | 04-profit-attribution | the measure is missing from the list, so the reply names it in a fact type, `firm_reports_profit_attributable_to_owners` (2, 13); "latest reported quarter" sent to open questions and also stored as an extracted fact (10) |

(r2) The four rounds propose exactly four rules: the closed list, the measure
rule, the period rule and the acquired-once rule. The uniqueness "a division
belongs to exactly one firm" is in the document and absent from the reply,
which is part of finding 6.

The replies carry seven open questions in all (12):

| # | Round | Open question | Final status in the repaired run |
|---|---|---|---|
| 1 | 1 | Is "operating profit" before or after exceptional items? | resolved by a change (the catalogue's definition) |
| 2 | 2 | Can one division belong to two firms? | resolved by a change (division keyed by firm and name) |
| 3 | 2 | What identifies a figure when a report restates it? | resolved by a change (observation keyed by document and line) |
| 4 | 3 | Is the seller always a firm? | resolved by a change (seller as a described party) |
| 5 | 3 | Is the registry number ever printed as an amount? | kept with a reason |
| 6 | 4 | Where does "profit attributable to owners of the parent" belong? | sent back as an amendment (the widened list) |
| 7 | 4 | How is the latest reported quarter computed? | resolved by a change (a derived fact type) |

(r2) Three more reply sets, authored here before any fix:

- `growth/repaired/`: four replies that grow the repaired model's shape from
  the same documents, round 1 using the amended measures document. They
  propose the rules of §6.8, carry the seven open questions with the statuses
  above, and are what OQ3b's specification-mode replay and OQ2b's repaired
  run use.
- `growth/round-04-gap.reply.json`: round 4 against the unamended list. It
  declares a specification gap for the missing measure and proposes no fact
  type that names the measure. The field that declares the gap is OQ2b's to
  design; here it is an entry in the reply's `open_questions` whose text
  begins "SPECIFICATION GAP:", and the ledger records that this entry is the
  declaration OQ2b transcribes.
- `growth/round-04-rerun.reply.json`: round 4 after the amended measures
  document is admitted. It weakens the closed list by adding the fourth
  value, citing the amended document, and stores the attributable profit as
  an ordinary observation.

### 6.7 The grown model

`grown/model.orm.yaml` is a version-5 unattended root. Its declarations, each
with the finding it reproduces:

| Element | Shape | Findings |
|---|---|---|
| `measure` | String value; closed list {revenue, operating_profit, profit_for_period}, proposed deontic | 1, 2, 3 |
| `measure_has_definition` | measure, definition; definitions as sample rows | 1 |
| `scale_has_exponent`, `exponent_has_power` | fixed tables as sample rows | 15 |
| `observation` | entity, popular reference on a bare `observation_id` String | 6 |
| `observation_of_firm`, `observation_for_period`, `observation_has_measure`, `observation_has_amount`, `observation_in_scale` | binaries off `observation` | 4 |
| (r2) `observation_for_period_ending` | observation, Date (the quarter end) | 10 |
| `observation_for_division`, `observation_for_region` | binaries off `observation` whose readings, "{observation} is for {division}" and "{observation} is for {region}", differ only in one entity slot | 4, 8 |
| `division`, (r2) `region` | entities, popular reference on a bare name | 6, 8 |
| `division_of_firm` | division, firm | 6 |
| (r2) `firm_has_trading_name`, `firm_has_former_name` | firm, name; many-to-many, no constraint | C4 kind 3 |
| `firm_reports_profit_attributable_to_owners` | firm, period, amount | 2, 13 |
| `firm_latest_reported_period` | firm, period; asserted | 10 |
| `firm_acquired_stake_in_business_on` | firm, business, date | 5, 7 |
| `business_acquisition_consideration` | business, amount | 5 |
| `firm_acquired_share_of_business` | firm, business, share | 7, 9 |
| `firm_holds_stake_in_business`, `business_is_investee_of_firm` | firm, business (the relationship four ways with the two above) | 7 |
| `acquisition_announced_on`, `acquisition_completed_on`, `business_acquisition_dated` | business, date (three dates for one role) | 7, 9 |
| `business_has_registry_number`, `business_registry_number_figure` | identifier and figure for one thing | 7 |

Contained-parts pairs the finder must group after OQ1a (listed in the ledger):
`firm_holds_stake_in_business` and `business_is_investee_of_firm` each inside
`firm_acquired_stake_in_business_on` and `firm_acquired_share_of_business`
(four pairs), and each of the three date facts inside
`firm_acquired_stake_in_business_on` (three pairs): seven in all. Today's
finder groups none of them; one such pair was observed at intake to produce no
group.

(r2) **Where finding 8's noise comes from** (read: `src/gnd/evolve/candidates.py`).

- *Reading-pattern noise.* `_substitution_pairs` takes every pair of fact
  types of one arity whose readings are identical except for one slot held by
  an entity type, and emits a `reading-substitution` group of the two entity
  types. `observation_for_division` and `observation_for_region` are such a
  pair, so the finder proposes `division` and `region` as candidates to
  merge. At intake, five readings sharing one template produced no group
  because the differing players were value types; that is why `region` is an
  entity here.
- *Entity and own-name noise.* The `near-name` signal pairs `observation`
  with `observation_id` (observed at intake).
- *Pinned-only groups.* An `identical` group whose members all belong to a
  pinned include is still emitted, with `allowed_actions: ["leave"]`. The
  grown model has no include, so this is reproduced on `pinned/root.orm.yaml`
  (§6.13).
- *Finding 7.* The identifier-and-figure overlap and the four-way
  relationship are not grouped by any signal today unless their role players
  are identical; R7 records which subsets are.

R8 measures all of this on the authored fixture. If a named noise kind does
not appear, the rule of §6.11 applies.

### 6.8 The repaired model (D2)

`repaired/model.orm.yaml` models the same world so that every need passes,
using only today's format:

- an `observation_has_scope` fact with a confirmed closed list {company,
  division, region, division_by_region}, so the company-total binding cannot
  match a breakdown (grain);
- an `acquisition` entity with acquirer, business, seller, announced date,
  completed date, share and consideration roles; share is optional
  (rejoining);
- `division` identified by firm and name through an external uniqueness
  (`reference.mode: external`), and `observation` keyed by document and line
  with the key rule in the specification (identity);
- `observation_reported_in` linking each figure to its document, and (r2)
  `document_published_at` (document, DateTime);
- (r2) `observation_for_period_ending` (observation, Date), with "latest
  reported quarter" derived by today's comparison-and-negation pattern;
  OQ1c's target replaces that body with `max` over the Date role;
- the amended closed list of four measures, confirmed alethic, with the
  catalogue and the fixed tables as declared reference populations bound by
  digest (decision 3). How the catalogue is tied to its list is plan question
  6, settled in OQ1b's spec; here it is a reference population whose rows
  name the measure, and OQ1b may reshape it;
- (r2) confirmed deontic `mandatory` rules: every observation has a measure,
  a period and a scope. OQ3d's three planted incomplete observations each
  breach one of them;
- (r2) `firm_has_trading_name` kept with no constraint, and
  `firm_has_former_name` given a uniqueness. The reason for the first is
  recorded in the ledger (§6.13), because the model format has no field for
  it (plan B8).

### 6.9 Reports, gold facts and populations

Three short reports, one per firm, each with its publication time, a quarterly
table and a few sentences of narrative. They hold every figure the questions
read; the two Juniper Lane acquisitions (Alderbrook); (r2) Birchmoor's
acquisition of Fennick Yard Storage Ltd from its former owner, announced
2026-04-09 and completed 2026-05-01 for 3,400 thousand, with no share stated;
and Cobwell's single line "Profit for the period, attributable to owners of
the parent: 1,402,500", with "The group has no non-controlling interests."

`expected/facts.yaml` holds the gold observations in a model-neutral table:
firm, measure, period, period end, scope, division, region, printed amount,
printed scale, report, quote and `quote_occurrence` where needed.
Acquisitions, publication times and the latest period are stated the same
way.

Small populations for the reproductions:

| Population | Holds | Used by |
|---|---|---|
| P-figures-grown | Alderbrook Q3 revenue: the total, two divisions, two regions, in the grown model's shape | R4 |
| P-acquisitions-grown | the two Juniper Lane acquisitions in the grown shape | R5 |
| P-retail-grown | both Retail divisions with their Q3 revenue in the grown shape | R6 |
| (r2) P-profit-grown | Cobwell's 2026-Q2 profit as the grown model holds it: one `firm_reports_profit_attributable_to_owners` fact and no observation with measure `profit_for_period` | R2, G0.5 case 2 |
| (r2) P-periods-grown | every firm's reported quarters with their quarter-end Dates, in the grown shape | R10 |
| (r2) P-gross-bookings | one figure whose measure is `gross_bookings` | R3; finding 3's datum |
| (r2) P-no-measure | one observation with no measure fact | R3; OQ2c's deontic breach |
| P-repaired | the gold facts in the repaired shape, with the publication times | repaired bindings (T8) |

r1's P-unlisted is split into P-gross-bookings and P-no-measure, so that the
alethic breach (exit 1 after confirmation) and the deontic breach (a warning
at exit 0) are measured apart.

### 6.10 Expected answers (answer key)

This section is the answer key; it is repeated only in `expected/answers.yaml`,
never in the README or the inputs.

| Question instance | Answer |
|---|---|
| Q01 Alderbrook, 2026-Q3 | 410.0 million (410000000) |
| Q02 Alderbrook, 2026-Q3 | Retail 300.0 million; Wholesale 110.0 million |
| Q03 Alderbrook, 2026-Q3 | North 250.0 million; South 160.0 million |
| Q04 Alderbrook, 2026-Q3 | Retail North 180.0; Retail South 120.0; Wholesale North 70.0; Wholesale South 40.0 (millions) |
| Q05 Cobwell, 2026-Q2 | 1402500 |
| Q06 Cobwell, 2026-Q2 | 1402500 (the same printed line) |
| Q07 Alderbrook | Juniper Lane Bakeries Ltd, both times from the founding shareholders: announced 2026-01-20, completed 2026-02-14, for 12.0 million; announced 2026-07-15, completed 2026-08-03, for 20.5 million |
| (r2) Q07 Birchmoor | Fennick Yard Storage Ltd, from its former owner: announced 2026-04-09, completed 2026-05-01, for 3,400 thousand (3400000) |
| Q08 Alderbrook, Juniper Lane | 40 per cent on 2026-02-14; 60 per cent on 2026-08-03 |
| (r2) Q08 Birchmoor, Fennick Yard | no share given; 3400000 on 2026-05-01 |
| Q09 | Alderbrook 2026-Q3; Birchmoor 2026-Q3; Cobwell 2026-Q2 |
| (r2) first reported quarter (OQ1c's `min`) | 2026-Q1 for each firm |
| (r2) latest and earliest publication (OQ1c) | latest: Birchmoor's, `2026-10-21T07:45:00+00:00`; earliest: Cobwell's, `2026-07-30T18:00:00.5-04:00` |
| Q10 Retail, 2026-Q3 | Alderbrook Pantry plc 300.0 million; Birchmoor Haulage plc 41,200 thousand |
| Q11 all three, 2026-Q2 | 37850000 (29.0 million + 6,900 thousand + 1,950,000) |
| Q12 all three, 2026-Q2 | Alderbrook Pantry plc (395.0 million) |
| Q13 all three, 2026-Q1 to 2026-Q2 | Cobwell Instruments plc (+5.785 per cent); by absolute change it would be Alderbrook (+15.0 million) |
| Q14 Birchmoor, 2026-Q3 | 2 |

Consistency the gold facts must satisfy (T4): the Alderbrook divisions and
regions each sum to 410.0 million, and the four division-by-region cells sum to
their division and region totals.

### 6.11 The defect ledger: findings

`expected/ledger.yaml`, section `findings`, one row per finding. "Kind" says
how it reproduces: *tool* (a GND command shows it), *model* (a query over the
grown model shows it), *process* (the fixture carries the input; the target
is a later interface's output).

| F | Kind | Reproduction today (test) | Observed at intake | Target and owner |
|---|---|---|---|---|
| 1 | tool | `gnd extract grown/model.orm.yaml --value-lists`: no definition text in any bundle file (R1) | confirmed on a scratch model | (r2) datum: every definition in the bundle, labelled; the mechanism is plan question 6 (OQ1b) |
| 2 | model | `gnd validate` exits 0 while Q06's measure is outside the list and held in `firm_reports_profit_attributable_to_owners`; on P-profit-grown the profit-for-period need returns no row (R2) | not yet run on the fixture | datum: the gap report lists the fact type (OQ2b); the missing-definition half follows finding 1 (OQ1b) |
| 3 | tool | `gnd check` on P-gross-bookings exits 0 with one advisory warning; on P-no-measure exits 0 with one; the bundle's strict vocabulary omits the list (R3) | warning and exit 0 confirmed on a scratch model | (r2) datum, because a hand-confirmed model already makes `gnd verify` exit 1: after `run decide`, `gnd verify` exits 1 on P-gross-bookings and the list is strict (OQ2c) |
| 4 | model | the naive N01 binding as a derivation over P-figures-grown returns 5 rows; `gnd check` with the one-row claim exits 1 (R4) | not yet run | datum: C1 reports `neighbour-matched` for N01 (OQ2a) |
| 5 | model | the naive N07 binding over P-acquisitions-grown returns 4 rows where 2 are wanted, and the two-row claim exits 1; no role links a figure to a document (R5) | not yet run | datum: C1 reports `instances-cross-joined` (OQ2a); restructuring (OQ3c); the gap report lists figures with no document link (OQ2b) |
| 6 | model | P-retail-grown holds one `division` named Retail for two firms; the N10 binding returns 4 rows where 2 are wanted, and the two-row claim exits 1 (R6) | not yet run | datum: the gap report lists `division` and `observation` as name-keyed, with collision facts (OQ2b); C1 instance check (OQ2a) |
| 7 | tool | the grown model holds the families of §6.7; the current finder groups only the identical-parts subsets (R7) | identical parts only, confirmed | strict `xfail` X7: each family one group (OQ1a) |
| 8 | tool | `gnd consolidate candidates grown/model.orm.yaml` exits 0; its output equals `finder-baseline.json`; the `reading-substitution` group of `division` and `region` and the `near-name` group of `observation` and `observation_id` are present; 0 of 7 contained pairs grouped (R8). The nominations file is refused (R16). The pinned root yields a group of pinned elements only (R17) | 0 of 1 contained pair grouped; the `near-name` pair seen; the substitution trigger read from the code, not yet run | (r2) three strict `xfail` tests: X8a the ledger's post-fix noise count (at most 3) and 7 of 7 pairs; X8b the nominations accepted, exit 0; X8c 0 groups of pinned elements only (OQ1a) |
| 9 | model | an id-and-citation check (every bound fact type exists, every need cites a question) passes on `as_grown` with its five planted errors (R9) | not yet run | datum: C1 names each error with the outcome of §6.4 (OQ2a) |
| 10 | tool | a `max` over the quarter-end Date role on P-periods-grown is refused with `semantic:aggregate-input-type`, exit 3; `firm_latest_reported_period` is in the extraction header's `covers` (R10) | refusal confirmed on a scratch model | strict `xfail` X10: the Date `max` derivation evaluates and matches Q09 (OQ1c); rule (OQ4a) |
| 11 | tool (D1) | the kind report of each round reports insufficient evidence for every new kind; the first freeze fraction is 0 by construction (R11) | not yet run | datum: the readiness headline of a specification run, from C1 and C4 (OQ3b) |
| 12 | process | seven open questions in the replies; no GND input accepts them (fixture content, T7) | n/a | datum: the gap report lists all seven with the statuses of §6.6 (OQ2b) |
| 13 | tool | (r2) what `gnd evolve preview --policy additive` does today with a proposal that widens the populated closed list from the amended document: its exit code and any refusal code, recorded as measured (R13) | not yet run. The evolution contract documents a weakening as admitted; a plan reviewer read `constraint.populated.modify` in `evolve/policy.py` as refusing the span update | datum: round 4 held as a specification gap, and the rerun applies with the amended document's spans (OQ2b). R13's result decides whether OQ2b changes the policy; the owner sees it at this phase's close |
| 14 | process | applying the rounds needs the hand-made proposals of D1; no command reads a reply | n/a | datum: `from-reply` reproduces the four proposals and the grown digest (OQ1d) |
| 15 | tool | `gnd extract`: `header_template.covers` lists both tables; with the tables declared as a reference population they leave the projection but stay in `covers` and the verbalization (R15) | confirmed on a scratch model | strict `xfail` X15: absent from `covers` and marked fixed (OQ1b) |

Each row also names its discriminating instance and the exact expected strings
or counts, so the reproduction cannot pass on a fixture that misses the defect.

(r2) Section `counts` holds the numbers later gates copy, each measured here:
the items of each gap-report kind on the grown run (seven kinds), the finder's
noise groups today and the post-fix count OQ1a must reach, the contained
pairs (7), the overlapping families and their members, the reuse counts and
dropped entries of each reply, the open questions (7), the proposed rules
(4), and C1's wanted outcome per need with the count per outcome.

**A defect the fixture does not reach is extended, not assumed.** If the
authored grown model does not produce a noise kind with today's finder, the
implementer extends the fixture with a legal shape that triggers it and
records the shape in the ledger. If no legal shape triggers it, the ledger
marks that part of finding 7 or 8 as not reproduced, with the reason, and the
owner rules before OQ1a's gate counts it (plan G0.3).

### 6.12 Reproductions and targets

- A reproduction test pins today's defective behaviour and names its finding
  (`test_g03_r04_total_binding_matches_breakdowns`). The owning phase deletes
  it when it makes the target pass.
- (r2) Four findings have strict `xfail` targets, in six tests: X7, X8a, X8b,
  X8c, X10 and X15. Each is
  `@pytest.mark.xfail(strict=True, reason="F8 -- owned by OQ1a")`. If a later
  phase fixes the behaviour early, the unexpected pass fails the suite. T11
  checks that every `xfail` marker in the module carries `strict=True` and
  that there are exactly six.
- (r2) Eleven findings have their targets as data in `expected/targets.yaml`:
  1, 2, 3, 4, 5, 6, 9, 11, 12, 13 and 14. A row gives the need or element,
  the expected outcome, the owner, and, where the interface exists today, the
  reason it is not a strict `xfail`: finding 3 would pass early on a
  hand-confirmed model; finding 1 and the missing-definition half of finding
  2 wait for question 6's mechanism; finding 13's widening is decided by
  R13's measurement. The owning phase's test reads the row, so the expected
  result is fixed before the interface is designed.

### 6.13 Inputs for later gates (r2)

Plan r4 has OQ0 fix the content and the expected outcome of every input a
later gate reads. Where today's format can hold the input, OQ0 authors the
file. Where a later phase designs the format, the content is a row of
`ledger.yaml`, section `inputs`, and that phase only transcribes it; changing
an expected value needs the owner's ruling.

Files authored here:

| Input | File | Read by |
|---|---|---|
| Repaired replies, gap-declaring reply, rerun reply | `growth/` (§6.6) | OQ2b, OQ3b |
| Fact-level nomination of the transaction family (the four relationship fact types and the three date fact types) and a missing-entity proposal for an acquisition entity, each member with located evidence in `spec/03-transactions.md` | `nominations/transaction-family.json`, in today's nomination shape as far as it goes; the members are fact types, which today's reader refuses | OQ1a; R16 reproduces the refusal and records its exit code and message |
| A root that includes a pinned reviewed model in which two fact types have identical parts, so that today's finder emits an `identical` group of pinned elements only | `pinned/root.orm.yaml`, `pinned/reviewed.orm.yaml` | OQ1a; R17 records the count (expected 1) |
| The split populations, the publication times, the unconstrained twins | §6.9, §6.2, §6.7 | OQ2c, OQ1c, OQ2b |

Content recorded in the ledger, for the owning phase to transcribe:

| Input | Content | Expected outcome | Transcribed by |
|---|---|---|---|
| First checkpoint decisions | closed list of measures: confirm, alethic. "Every figure has a measure": confirm, deontic. "Every figure has a period": keep advisory, reason "an interim table may state its period only in its heading". "A business is acquired at most once": reject | reviewed file holds exactly the 2 confirmed rules with their proposal ids; the kept rule stays proposed with its reason; the rejected rule leaves the root | OQ2c |
| Second checkpoint decisions | "Every figure has a period": confirm, deontic | reviewed file holds exactly 3 confirmed rules, the first 2 unchanged; the root's pin equals the new file's digest | OQ2c |
| Repaired run: decisions | every rule the repaired replies propose (§6.8), each confirmed with the modality stated there | 0 pending decisions | OQ2b, OQ3b |
| Repaired run: open questions | the seven statuses of §6.6 and what resolves each | 7 listed, 0 uncleared | OQ2b |
| Repaired run: unconstrained fact type | `firm_has_trading_name` kept with the reason "a firm may trade under several names, and two firms may share one" | listed as cleared; on the grown run `firm_has_former_name` and `firm_has_trading_name` are both uncleared, and the decision clears only the one with a reason | OQ2b |
| Family outcomes in the repaired run | relationship family and date family: consolidated (into `acquisition`). Registry number as identifier and as figure: kept with the reason of open question 5 | one outcome per family, 0 without | OQ3b |
| Restructuring decision | introduce `acquisition` for the transaction family, with the roles of §6.8 | preview by fact-type name: added, removed and rewired, as the repaired model has them; N07 rebound to `acquisition`; the two Alderbrook acquisitions in that shape; N07 returns 2 rows | OQ3c |
| Tie case | a copy of P-repaired in which Birchmoor's 2026-Q2 revenue is 395,000 thousand, equal to Alderbrook's 395.0 million | Q12 returns exactly Alderbrook Pantry plc and Birchmoor Haulage plc | OQ2d |
| Planted incomplete observations | three extra Cobwell 2026-Q2 observations: one with no measure, one with no period, one with no scope | exactly these 3 marked unusable, each with the rule it breaches | OQ3d |
| Planted extraction errors | Alderbrook's Wholesale North 2026-Q3 revenue omitted; Birchmoor's 2026-Q2 operating profit recorded as 9,600 thousand instead of 6,900; Cobwell's attributable-profit line landed on both `profit_for_period` and the attributable measure | the six scores as exact fractions, computed by hand from the gold facts when the corpus is authored and recomputed by T10 with `Fraction` | OQ4b |

## 7. Decisions

Ruled (o), 2026-12-12: the owner accepted each proposed reading of D1 to D6
(D1 a, D2 a, D3 a, D4 a, D5 a, D6 accept).

| ID | Question | Readings | Cost |
|---|---|---|---|
| D1 | How deep the replay goes | (a) replies plus hand-made proposals, replayed through `gnd evolve preview` and `apply` to the grown digest; (b) replies plus the grown model only | Ruled (a). |
| D2 | Whether the repaired model is in OQ0 | (a) OQ0 authors it in today's format; (b) OQ2a authors it | Ruled (a). |
| D3 | Needs format | (a) a provisional v0 here, converted by OQ2a; (b) OQ0 waits for OQ2a's format | Ruled (a). |
| D4 | Target mechanism | (a) strict `xfail` for existing interfaces plus ledger data for future ones; (b) only ledger data; (c) only reproductions | Ruled (a); plan r4 B5 adds the three reasons for a datum on an existing interface. |
| D5 | Reports | (a) one report per firm with quarterly columns; (b) one report per firm and quarter | Ruled (a). |
| D6 | Counts | The private run's counts are not reproduced | Ruled: accept. |

New in r2, proposed, for the owner's spec gate:

| ID | Question | Readings | Cost |
|---|---|---|---|
| D7 | How T5 finds a proper name in free text | (a) every run of capitalized words in a fixture string must be in the roster or in an allowlist of ordinary words kept in `names.yaml`, and a planted unlisted name must fail the test; (b) only fields known to hold names are checked | (a) covers reports and replies, at the cost of an allowlist of perhaps 150 words that grows with the prose. (b) is r1's check, which plan B1 now rejects. Proposed: (a). |
| D8 | Which four rules the grown model proposes | (a) the list, the measure rule, the period rule and a wrong acquired-once rule, giving one confirm-alethic, one confirm-deontic, one keep and one reject; (b) the document's own rules only, with no wrong rule to reject | (b) leaves OQ2c's reject branch without a discriminating case. Proposed: (a). |
| D9 | How a "kept with a reason" unconstrained fact type is carried | (a) two name facts on `firm`, the reason held in the ledger for OQ2b to transcribe; (b) a note inside the model file | (b) needs a model-format field, which plan B8 rules out. Proposed: (a). |
| D10 | The DateTime instance | (a) a publication time per report with mixed offsets and fractional seconds, on a `document` entity in the repaired model only; (b) timestamps on acquisitions | (a) adds three values and one fact type, and reuses the document link the repaired model already has. (b) changes the transaction family that findings 5 and 7 are measured on. Proposed: (a). |

## 8. Tests

`tests/test_oq0_regression_case.py`; expected result under the default lane.
(r2) Every test's name begins `test_g0N_` with its gate's number, so each
gate item of the plan runs as
`uv run pytest -q tests/test_oq0_regression_case.py -k g0N`, exit 0.

| Test | Case | Expected | Gate |
|---|---|---|---|
| T1 | `gnd validate` on `growth/seed.orm.yaml`, `grown/model.orm.yaml`, `repaired/model.orm.yaml` and `pinned/root.orm.yaml` with every spec document and `--require-documents` | exit 0 each | G0.1 |
| T2 | (D1a) apply round proposals 1 to 4 to the seed in a temporary workspace | the result's SHA-256 equals `grown/model.orm.yaml`'s | G0.1 |
| T3 | every quote in `expected/facts.yaml` | exactly one NFC match in its report, or a stated `quote_occurrence` that selects one | G0.4 |
| T4 | division, region and division-by-region sums against the totals; Q11 and Q13 recomputed from the gold facts with `Fraction`; the publication instants compared as instants | equal to `answers.yaml` | G0.4 |
| T5 | (r2) every string scalar of every fixture file, with D7's rule; and a planted unlisted name in a temporary copy | every name in the roster; the planted copy fails | G0.6 |
| T6 | (r2) `ast` walk of `tests/test_oq*.py` and `tests/support/oq*.py` | no planning-folder constant, no import of a planning reader | G0.6 |
| T6b | (r2) the run-time guard: opening a path under the planning folder inside a test | the open fails; the guard is active for every test of the module | G0.6 |
| T7 | walk of `ledger.yaml`, section `findings` | rows for 1 to 15; each reproduction names a test in this module; each target names a strict `xfail` test or a `targets.yaml` row with a reason; owners are phases of the plan; every count of section `counts` is present | G0.2, G0.3 |
| T8 | repaired bindings for N01, N07, N08 and N10 over P-repaired, as derivations checked by `gnd check` | claims of exactly the wanted rows match, exit 0; N08 returns 3 rows | G0.5 (contrast) |
| T9 | guard list and `uv run ruff check` | exit 0 | G0.7 |
| T10 | (r2) walk of `ledger.yaml`, section `inputs` | every input of §6.13 has its content and expected outcome; every file it names exists; the repaired, gap and rerun replies parse in the reply shape and their quotes locate; the score key equals its recomputation | G0.2 |
| T11 | (r2) the module's `xfail` markers | exactly six, each `strict=True` | G0.3 |
| R1 to R15 | the reproductions of §6.11 | pass, each with its exact counts or strings; R13 passes on whatever it measures and writes nothing | G0.3, G0.5 |
| R16 | (r2) `gnd consolidate candidates grown/model.orm.yaml --nominations nominations/transaction-family.json` | refused; the exit code and message equal the ledger's | G0.3 |
| R17 | (r2) `gnd consolidate candidates pinned/root.orm.yaml` | the ledger's count of groups whose members are all pinned (expected 1) | G0.3 |
| X7, X8a, X8b, X8c, X10, X15 | the six strict `xfail` targets | `xfailed` | G0.3 |

G0.5's five cases: R4 (case 1, five rows), R2 on P-profit-grown (case 2, the
profit-for-period need returns no row), R5 (case 3, four rows), R10 (case 4,
refused, exit 3) and R6 (case 5, four rows). For cases 1, 2, 3 and 5,
`gnd check` with a claim of exactly the wanted rows exits 1.

Branches with a case that can fail them: R4, R5 and R6 assert exact row counts
(5, 4, 4), so a fixture missing the neighbour, the second acquisition or the
second Retail division fails them; R8 asserts 0 of 7 pairs and the presence of
each noise kind, so a fixture without noise fails it; T2 fails on any drift
between the proposals and the grown model; T5's planted name fails a check
that walks too little; T11 fails on a seventh marker or a missing `strict`.

R13 is the one reproduction with no asserted value at write time. Its test
compares the command's exit code and refusal code with the ledger, and the
ledger is written from the first run. That is a measurement, recorded with
its date; it is flagged at the phase's close for the owner, because it
decides OQ2b's scope.

## 9. Out of scope for this phase

Any change under `src/`; any fix to a finding; the version-1 needs format
(OQ2a); the formats of the decisions file, the gap declaration and the family
outcomes (OQ2c, OQ2b, OQ3b), whose content only is fixed here; a live run of
a language model; a reviewer's opinion on the later phases; publishing
anything.

## 10. Size

Estimate at write time: fixtures about 2,700 lines (YAML, JSON and Markdown,
mostly data; r1 estimated 1,800 before the three extra reply sets, the
nominations, the pinned root and the ledger's inputs section),
`tests/support/oq_regression.py` about 220 lines with the run-time guard, the
test module about 650 lines. No product code.

## 11. Approval instrument

The owner gates on this prose for the design. The corpus is the phase's
deliverable and is read in the diff review. Its entry point is
`tests/fixtures/ontology-from-questions/regression/README.md`; the answer key is
split out under `expected/`, which the README names but does not quote, so a
later blind reader can work from the inputs alone.

## 12. Changes from r1 (r2)

Each change plan r4 requires of this spec, and where it is.

| Required change | Where |
|---|---|
| Quarter-end Dates | §6.2; §6.7 and §6.8 (`observation_for_period_ending`); P-periods-grown; R10, X10 |
| Wider B1 and B2 guards | §4; D7; T5, T6, T6b |
| Located finder triggers for findings 7 and 8 | §6.7 "Where finding 8's noise comes from"; `region` as an entity; R8, R17 |
| A need whose join is not connected | §6.4, N03 |
| At least four proposed rules, with required-part rules | §6.5, §6.6 (four rules), §6.8 (measure, period and scope); D8 |
| Repaired replies, gap-declaring reply, rerun reply | §6.1, §6.6; T10 |
| Nominations file and the refusal's reproduction | §6.13; R16; X8b |
| A root with a pinned include | §6.13; T1; R17; X8c |
| Today's preview of the widening, reproduced | §6.11 F13; R13 |
| P-unlisted split | §6.9 |
| A DateTime fact with mixed offsets | §6.2; §6.8; D10 |
| Two unconstrained fact types, one kept with a reason | §6.7; §6.8; §6.13; D9 |
| A share-less acquisition | §6.2; §6.9; §6.10 (Q07 and Q08 for Birchmoor); §6.4 (N08) |
| Findings 1 and 3 as ledger data | §6.11; §6.12; T11 |
| A grown-shape population for case 2 | §6.9, P-profit-grown |
| The test module's name | §6.1; §8 |
| Content of later gates' inputs in the ledger | §6.13; T10 |
