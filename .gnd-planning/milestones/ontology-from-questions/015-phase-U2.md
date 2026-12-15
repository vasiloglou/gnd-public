---
milestone: ontology-from-questions
station: phase-U2
scope: phase-U2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/phase-U2-spec.md sha256 04aedee41730344f3e2d32c1ee21dfc4982a0aa8d72c209c0b86bc7ff53341c8"
    exit: "n/a -- ruling"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g1_"
    exit: 0
    output: "1 passed, 84 deselected in 33.68s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g2_"
    exit: 0
    output: "2 passed, 83 deselected in 30.19s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g3_"
    exit: 0
    output: "1 passed, 84 deselected in 72.81s (0:01:12)"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g4_"
    exit: 0
    output: "1 passed, 84 deselected in 61.64s (0:01:01)"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py"
    exit: 0
    output: "85 passed in 179.60s (0:02:59)"
  - command: "uv run pytest -q tests/test_oq_other_domain.py"
    exit: 0
    output: "6 passed in 22.49s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq1c_date_aggregates.py tests/test_oq0_regression_case.py tests/test_exact_numeric_aggregates_phase1.py tests/test_exact_numeric_aggregates_phase2.py tests/test_exact_numeric_aggregates_phase3.py tests/test_v62_phase4_validation.py tests/test_model_validation.py tests/test_public_aggregate_surface_corpus_controls.py tests/test_rf1_cli_pins.py tests/test_oq_other_domain.py --tb=short"
    exit: 0
    output: "484 passed, 5 xfailed in 338.64s (0:05:38)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 772.42s (0:12:52)"
  - command: "uv run ruff check src/gnd/needs.py src/gnd/commands/checking.py src/gnd/cli.py src/gnd/disclosure.py src/gnd/model/_validation.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_oq1c_date_aggregates.py tests/support/oq_regression.py tests/support/pyrel_application_successors.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py tests/test_disclosure_mode.py tests/test_packaged_skills.py"
    exit: 0
    output: "All checks passed!"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-U2-spec.md
    sha256: 04aedee41730344f3e2d32c1ee21dfc4982a0aa8d72c209c0b86bc7ff53341c8
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/BRIEF.md
    sha256: 38bf3162f5e09f3c83431c8931a2911374616578f2bc101b2f6d1f40605565be
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/diff.patch
    sha256: ac865fec26612724d0d801366620e7a677474ef4301235be1aead79195011f1b
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/review.md
    sha256: 46dead429b07ac9e01bb30663e55ee46a6debd954b28fa3ede9dc2fb343253b8
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/FINDINGS.md
    sha256: 953a54028d5164e3f568046bad08bb325020424a33a709689984a7e7c2a81700
---

# Unit U2 (phase OQ2a): the needs file and its round-trip check

## Claim

`gnd needs check MODEL NEEDS` reads a typed needs file (`gnd-needs-v1`),
builds made-up populations for each need, evaluates the need's binding over
them with the derivation evaluator and names one outcome per need. Over the
grown model of the regression case it exits 1 with the outcome of every need
and the count per outcome that the ledger holds; over the repaired model
every need passes, and N08 returns its three rows over the gold facts. A
malformed or hostile needs file exits 3.

This record also holds the one review round of the checkpoint after U2,
which read U1's repaired bytes and U2 together (plan amendment 2, B2).

## What shipped

- `src/gnd/needs.py` (new, entry layer): the reader `parse_needs` and
  `load_needs`, the reading of a binding (`part-not-bound`,
  `join-not-connected`, `kind-mismatch`), the made-up instances, neighbours,
  two instances sharing a part, the clause check, and `check` and `run`.
  Model queries go through `ModelIndex`; rows come from
  `gnd.api.check_with_extensions`.
- `gnd needs check`, registered in the `checking` command group
  (`src/gnd/commands/checking.py`, `src/gnd/cli.py`); its row in
  `gnd.disclosure.SURFACES` and in `docs/reference/disclosure.md`.
- The normative home `gnd-orm-core/references/needs-format.md`, cited from
  the skill's reference table and from `docs/reference/formats.md`.
- `tests/test_oq2a_needs_check.py` (new, 85 tests) and the projection
  `project_needs` in `tests/support/oq_regression.py`.
- Structure records of the new command: the layer map, one entry-point
  exception, the dynamic-read successor under
  `tests/fixtures/ontology-from-questions/successors/` (plan rule B3), the
  parser counts, the CLI pin successor, the disclosure leaf count and the
  packaged file inventory.
- From the review: one repair to U1's product code
  (`src/gnd/model/_validation.py`) and two to U1's tests.
- From the owner's request on generality (2026-12-14):
  `tests/test_oq_other_domain.py` (6 tests) and two made-up needs files
  under `tests/fixtures/ontology-from-questions/other-domain/`, over models
  the repository already ships.

## Gate output

The header holds each command with its exit and summary line. All ran
after the review repairs and the cross-domain repairs. The guard-list line
and the lines of gates 1 to 3 ran one edit before the others: after them
one expected value in `test_g4_...` was corrected (the test compared with
the printed figure `3,400` where the stored one is `3400`), a test-file
edit that the guard list does not read. Per plan gate (plan r4, OQ2a):

| Plan gate (OQ2a) | Test selection | Result |
|---|---|---|
| 1. Over the grown model exit 1, with N01 `neighbour-matched`, N07 `instances-cross-joined`, N04 `part-not-bound`, N07a and N07b `neighbour-matched`, N07c `kind-mismatch`, the planted need `join-not-connected`, N08 `part-not-bound` | `-k g1_` | pass |
| 2. Every need's outcome and the count per outcome equal the ledger's; the `datum` targets of findings 4, 5, 6 and 9 | `-k g2_` | pass |
| 3. Over the repaired model every need passes, exit 0 | `-k g3_` | pass |
| 4. N08 over the repaired gold facts returns 3 rows, 2 by share and 1 by amount | `-k g4_` | pass; the rows are compared with the gold acquisitions |
| A malformed or hostile needs file exits 3 (B9) | `-k t6_`, in the module line | pass |
| Reader and neighbour generation bounded (B9) | `-k t7_` and `-k r2_`, in the module line | pass |

The guard list ran in full twice to the end. The first run, on the bytes
before the review, failed 27 tests: `27 failed, 910 passed, 2 deselected in
579.52s (0:09:39)`. All 27 were inventories and structure rules that a new
command and a new module have to meet: the dynamic-read inventory, the
entry-point scope (the command moved from a module of its own into the
`checking` group), the JSON routing rule (`json.loads` removed from the
module), the parser counts, the disclosure table, the CLI pins and the
packaged file inventory. After those repairs the 27 and their neighbours
were rerun alone (`202 passed in 127.59s (0:02:07)`), as amendment 2 says.
Because the review and the cross-domain check then changed product code,
the guard list ran in full once more; that is the header's line. Two
further runs of the final script were started and stopped part-way when a
later repair made them stale.

## Models from other domains

Asked by the owner on 2026-12-14, before the checkpoint. The models are
ones the repository ships for other purposes; nothing in them was written
for this milestone. `tests/test_oq_other_domain.py`:

| Unit | Model | What the test does | Result |
|---|---|---|---|
| U2 | `src/gnd/examples/staffing/model.orm.yaml` (version 1, entities only, no uniqueness constraint) | 8 made-up needs: 2 sound, 2 bound to one fact type under two grains and part names, 1 with a part no head role holds, 1 whose atoms share no variable, 2 that put two lists in one row | each gets the outcome its id names, after two repairs (below) |
| U2 | `src/gnd/examples/approvals/model.orm.yaml` (version 2, operations, a three-role fact type, a Date role, uniqueness) | 3 needs, with the example's own population `state.pop.yaml` | 2 pass and return exactly the population's rows; 1 `kind-mismatch` |
| U1 | the approvals example | `min` and `max` of the payment day per approver, through `check_with_extensions` | right day for each approver |
| U1 | `tests/fixtures/public-semantic-shapes/model.orm.yaml` (version 1, a DateTime role) | `min` and `max` of instants written with three offsets, where the latest instant is the least text | chosen by instant |

Before this, every test of U1 used the regression case's repaired model,
and U2's tests used that case and a lending model written for the unit.

The first run on the staffing example found two defects, both blocking and
both fixed with that run as the failing test:

1. **A version-1 model was refused** (`jsonschema:enum`, exit 3). The check
   rewrote the model with every optional key present, and version 1 does
   not allow an `operations` key. It now rewrites the document as it was
   written (unset keys stay out). This is review finding F17 a, which had
   been deferred as hardening; it is fixed.
2. **A wrongly bound entity part was not caught.** "Where a staff member
   parks", bound to the fact type of "where a staff member is based",
   passed: a neighbour's instance took over all of this need's entity
   parts, so it was the same instance. A neighbour now keeps its own value
   where it holds a part of another name; the page says so. The regression
   case did not show this because its wrongly bound parts are dates.

Two things the run showed that are the rule working, not defects, and that
the owner may want to weigh (U2-Q9): on a model with no uniqueness
constraint every join of two many-to-many fact types is
`instances-cross-joined`, because a team's members and a team's sites are
two lists; and the outcome of a need depends on part names being used with
one meaning across the file, so a needs file that calls the same thing
`team` in one need and `own_team` in another gets `neighbour-matched`.

A binding atom must bind every role of its fact type; one that leaves a
role out is refused by the model's validator (exit 3,
`semantic:derivation-role-claim`). That is the derivation grammar, not this
unit's rule, and the page's exit table covers it.

## Size against the estimate

Counted as plan amendment 3, C2, counts: lines written by hand.

| Part | Estimate (spec) | At the first green gates | Final |
|---|---|---|---|
| Module `needs.py` | 600 | 803 | 955 |
| Command and registration (command group, parser, disclosure, layer and entry-point maps, hand-edited pins) | 80 | 79 | 79 |
| Reference page and citations | 170 | 178 | 188 |
| Tests and projection (the unit's module, the projection, the other-domain tests and their two needs files) | 400 | 574 | 1,086 |
| Total written by hand | 1,250 | 1,634 | 2,308 |
| Repairs to U1 from the review | -- | -- | 20 |
| Generated: `dynamic-query-successor.json` | not estimated | 803 | 983 |

1.3 times the estimate when the gates were first green, 1.85 times at the
end; the stop line of A5 is 2,500. The growth after the gates is the
review's repairs (the module by 152 lines, the tests by 256) and the
cross-domain tests (256 lines with their needs files).

`tests/fixtures/ontology-from-questions/successors/dynamic-query-successor.json`
is generated and was not in the spec. The repository keeps an inventory of
every place in `src/gnd` that reads a mapping by a key that is not a
literal (`tests/test_rf6_query_policy.py`,
`test_dynamic_candidate_inventory_is_complete_and_live`): the guard exists
so that model documents are read through `ModelIndex`, and each new such
read has to be listed with a reason. The inventory is a chain of JSON
files, each naming its predecessor by digest and the rows it adds or
removes; `tests/support/pyrel_application_successors.py` lists the chain.
`needs.py` reads needs documents and made-up rows by key in 162 places, so
it adds 162 rows, about six lines each. A script written for this unit
computes the difference between the chain and the source and writes the
file; it is rerun after every edit of `needs.py`. Plan rule B3 puts this
milestone's successor files under `tests/fixtures/`. The file's `reason`
says none of the rows reads a model document, and the review found no
structure guard weakened.

## Elapsed time

About 2 hours 40 minutes of work between 23:34 on 2026-12-13 and 02:27 on
2026-12-14, by the machine's clock, with the owner's pause from about 00:35
to 01:02 taken out. Roughly: one hour to the first green gates; 25 minutes
on the first guard-list run and its 27 repairs; 6 minutes for the Codex
round; 30 minutes on its repairs; 20 minutes on the cross-domain tests and
their two repairs; 40 minutes waiting on final runs (the guard list took
12 minutes 52 seconds beside other work, the unit's module about 4
minutes).

## Deviations from the spec and the plan

| ID | Deviation | Why |
|---|---|---|
| D7 | The gate reads OQ0's needs file through a projection that renames N08's part `amount` to `consideration` (spec decision, delegated) | N07 and N08 read one quantity from one role under two names, and the page's rule makes differently named parts in one role neighbours. The review (F7) showed the first implementation hid an order dependence behind this rename; that is repaired, and the rename is still needed. The owner may overrule (U2-Q1) |
| D11 | The command lives in the `checking` command group, not in a module of its own | the entry-point rules bind each command module to lane services; a new command module needed more exceptions than one |
| D12 | The ledger rows of findings 4, 5, 6 and 9 stay `datum`; spec O9 and T8 said they flip | OQ0's design has the owning phase's test read a `datum` row, and `test_g2_datum_targets_of_findings_4_5_6_and_9` does. OQ0's module and ledger are unchanged (F21, U2-Q3) |
| D13 | Exit 4 when no need fails and one could not be checked | the plan names exits 1 and 3 only; 4 is what `gnd check` uses for unchecked work (compare U1-Q1) |
| D14 | `--population` prints the rows, not only their count (spec D8 said the count) | gate 4 names which clause gives each row |
| D15 | A text constant that starts with `$` is refused; a head role that holds no part and takes an unbound variable is refused; a binding that reads a `redact` role is `unchecked` in every mode | review findings F12, F6 and F1 |
| -- | A prototype of the check existed before the spec was ruled | it measured the spec's probes S1 to S8 |

## Review

One Codex round at the checkpoint, one reviewer, prompt on stdin, over U1's
repaired bytes and U2 together; verdict CHANGES_REQUESTED, 21 findings, all
reproduced. Detail in
[FINDINGS.md](notes/reviews/checkpoint-U1-U2-r1/FINDINGS.md).

| Class | Count | Findings |
|---|---|---|
| Blocking, fixed, product code | 16 | U2: F1 (redacted values printed in internal mode), F2 (a self-copying rule never ended), F4 (reader crashed or accepted malformed keys), F5 (crash on a computed value), F6 (an unevaluated binding passed), F7 (outcome depended on part order), F8 (value-constrained parts: a missed cross-join and a false one), F9 and F10 (a refused population accepted), F11 (kind check depended on atom order), F12 (a `$` constant became a variable), F13 (a neighbour overrode a question constant), F14 (equal clauses reported as overlapping), F15 (reference row choice depended on atom order), F17 b and c (name collision, head type from a later clause). U1: F3 (a Date or DateTime result entered a role without a primitive) |
| Blocking, fixed, tests | 3 | F18 (projection and repaired gates accepted wrong reports), F19 (cardinality, size-cap and unfolding tests did not tell right from wrong), F20 (page tests of both units accepted contradicting text) |
| Hardening, not fixed | 2 and one remainder | F16 (four primitives get made-up values the model refuses: `unchecked`), F17 d (a variable name captured), and of F10 the reference files read a second time without an equivalence test. F17 a (a version-1 model refused) was deferred here and then fixed by the cross-domain check |
| Completeness, not changed | 1 | F21 (the ledger's target kinds; D12) |

26 new test cases failed on the reviewed bytes and pass now. F2's test was
not run before its repair (it would have run to its time limit), F13 has no
test of its own, and the strengthened tests of F18 to F20 pass on right
product code, so they were not seen failing.

No second round ran. **The repaired bytes of both units are unreviewed**,
and the repair was not small: the instance builder and the uniqueness chase
of `needs.py` were rewritten after the review.

## Refactoring review

Nothing moved or renamed; no shim. The module reuses the bounded reader
(`safefs.read_bytes_bounded`), the model document parser with its alias and
event guard, `ModelIndex`, the population loader and the public check API.
It writes no second parser and no second evaluator. One thing to look at
again: `_merged` and `_every_clause` each carry a small union-find.

## Boundary -- what this unit does NOT establish

- The check is not a proof. `negate` and `where` are evaluated, not solved
  for; a derived atom is unfolded by its rule's first clause only; neighbours
  come only from the other needs of the same file.
- Bindings with an aggregate are evaluated, but a part the model computes is
  `unchecked`, not checked.
- Roles of primitive Number, Float, Rational or Duration get no usable
  made-up value (F16).
- Nothing reads a needs file except this command: the gap report (OQ2b) and
  the growth loop are later units.
- No exporter or other consumer of a model is touched.
- The repository-wide lint is not a unit gate (A7).
- Nothing was pushed. No certification, publication or merge.

## Open questions

| ID | Question | Owner |
|---|---|---|
| U2-Q1 | D7: keep the rename of N08's part `amount` to `consideration` in the test projection, or change OQ0's needs file itself (an amendment of OQ0), or change the neighbour rule | the owner |
| U2-Q2 | D13: exit 4 for "none failed, some unchecked" | the owner, with U1-Q1 |
| U2-Q3 | D12 and F21: leave the four ledger rows `datum`, or add a transition as U1 did with `met` | the owner; the close |
| U2-Q4 | F16 and F17 d: made-up values for four primitives, capture-free variable names (F17 a was fixed by the cross-domain check) | hardening; a later unit or the close |
| U2-Q5 | The unit is 1.85 times its size estimate by hand-written lines (1.3 times before the review); the estimates of U3 to U7 were made the same way | the owner, at this checkpoint |
| U2-Q6 | F10's remainder: evaluate with the loader's bound reference context instead of inlined reference rows, or keep the inlining with an equivalence test | hardening |
| U2-Q7 | The module's full run takes about 4 minutes; both gates evaluate 15 needs over hundreds of made-up populations through the full checker | hardening; OQ0-Q3 and U1-Q7 |
| U2-Q9 | Two properties of the rule seen on the staffing example: every join of two many-to-many fact types is `instances-cross-joined`, and outcomes depend on part names being used with one meaning across a file. Accept as the plan's rule, or soften | the owner, at this checkpoint |
| U2-Q8 | The repaired bytes of U1 and U2 are unreviewed, and U2's repair rewrote the instance builder. A second round is outside A4 | the owner, at this checkpoint |

U1's open questions U1-Q1 to U1-Q7 stand as record 013 writes them. This
round adds nothing to U1-Q2 (DateTime `where` comparisons as text) or U1-Q3;
its one U1 finding, F3, narrows U1-Q4 for Date and DateTime results.

## Refuted premises

| Premise | Where | Measured |
|---|---|---|
| "Findings 4, 5 and 9 flip in the ledger" | spec U2, O9 | the ledger's `datum` rows are read by the owning test and do not change (D12) |
| A new command needs one new command module | spec U2, layout | the entry-point rules place it in an existing group (D11) |
| The unit is about 1,250 lines | spec U2 | 2,308 by hand, and a generated inventory of 983 |
| The check's rules are general because the unit's tests use a second, made-up model | spec U2, tests | two defects appeared only on a shipped model from another domain |
| The guard list runs once per unit | plan amendment 2, B1 | once before the review and once after it, because the review changed product code |

No plan bytes were changed. The repairs to the plan are for the close.

## Token capture

Off, by the owner's amendment of 2026-12-13. The two hooks are still in the
worktree's local settings file: this session does not edit its own
configuration on another session's message.
