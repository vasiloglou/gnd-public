---
milestone: ontology-from-questions
station: phase
scope: phase-U3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "uv run pytest -q tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq0_regression_case.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_rf1_cli_pins.py tests/test_vg4_seeded_growth_rounds.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py"
    exit: 0
  - command: "uv run python scripts/components_index.py --check"
    exit: 0
  - command: "uv run python scripts/components_index.py changed --base HEAD"
    exit: 0
  - command: "uv run ruff check <the changed Python files>"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-U3-spec.md
    sha256: c58ab8df4f785ff64db245dbe798feee4d6039f56b0e589e740f67e3b9b036e7
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U3-r1/BRIEF.md
    sha256: c511ff8c9053bfaff6502872efe6ba91d5aa8c046a34d58f7ccabce2a52d3119
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U3-r1/diff.patch
    sha256: ba3da428af493d28c6273dd0fdc9f8025f3e2cedbd0768c993416dd024c3ea28
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U3-r1/review.md
    sha256: 4ff04b5c946699d2011f12c3ffcd3de67c231afb611b0c01fd262ba03c632641
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U3-r1/FINDINGS.md
    sha256: 34665ab871b5951334718fb8909739ba58535434b56f28b82ec661efc93d0a8b
  - path: src/gnd/catalogue.py
    sha256: 89277ba767a9b3a400558ef108858a410cd786a9d5d48c6e4affc8550aeaadad
  - path: src/gnd/datafile.py
    sha256: 61610ac1836394e80275aa8bbc4dae841acb57e8d0b4b165280fbc7303c4e83c
  - path: src/gnd/decisions.py
    sha256: 6682140ed96d1b9b5c668382b39f481522588776c985e94520cd8ccad9df4040
  - path: src/gnd/commands/ontology.py
    sha256: 4e4e07a21cb2c7c4e76705e582719ef9d8748f67d5cb66d98b7b306a6b7463b3
  - path: src/gnd/commands/checking.py
    sha256: fabddcdadddfe036cc4b3cf86a4e9316b4f8d904a826e20ac531c88f153abc50
  - path: src/gnd/extraction_scope.py
    sha256: 00a77cd596792caaa80d42640ff8bf622f67d816c64b836995bc8c62dc4cabc9
  - path: src/gnd/extract/guidelines.py
    sha256: 85a3d996c35dfd7fadc1b3f4292bf5b96d203cac192932c8c8cf9644f57a7d2e
  - path: src/gnd/vocabulary.py
    sha256: 2155a471f71d35bdd4af0f0a65b0851c3ef259a67be88f68851b328c97357cc5
  - path: src/gnd/popvalidate.py
    sha256: 7b377eff27c00abd5ace5122598d88c79967d5f93727d0fbffe96f51f50aad76
  - path: src/gnd/needs.py
    sha256: 6c19e490f1098bf0b14a3dd03747e1137ef7ea19066669d6be589b83ca64a41b
  - path: src/gnd/model/__init__.py
    sha256: c5dfd4f02786072b47c14eb39f198cd69b59483fcd4b6c1f5deb624bc5224377
  - path: src/gnd/skills/gnd-orm-core/references/catalogue-format.md
    sha256: 772a28ba04d8c0924a7d682ac9ccd102d2943d1df734d9d98c6b75d0ea8f011c
  - path: src/gnd/skills/gnd-orm-core/references/decisions-format.md
    sha256: 798aaf6cb0d070265cc2a90f2d200fc932571f1592f538895a81b4486d880817
  - path: tests/test_oq1b_catalogue.py
    sha256: 315a4ca9bdcb31f734362325b527ebba41f1e486075aa73044a55098ddcf91c8
  - path: tests/test_oq2c_decisions.py
    sha256: 9d9bec3f31b161d6db518c657f8e948cfb8500fef28876dc46dcc36cf1acd1f1
  - path: tests/test_oq0_regression_case.py
    sha256: 397d76e1ab7b5adac712cd3c4e8c78b85debb3590fde0de6fb7b4c8cfe262f81
  - path: tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml
    sha256: d3819099fc6462022cda04e2ace4f5d26755b4f1e5ee96acc0f1782bf5c2f329
  - path: tests/fixtures/ontology-from-questions/other-domain/ledger.decisions.yaml
    sha256: 67f7f769f40f0d15a258f624f7e38c8de5361297e31337ea033c64db81223f70
  - path: tests/fixtures/ontology-from-questions/successors/dynamic-query-successor.json
    sha256: f61e3740d8775c0c0affb6b77a3e01f604a84b6d968e998b17e25b782022890f
---

# Phase U3: the value-list catalogue and the confirmation gate (OQ1b, OQ2c)

## Claim

Unit U3 is delivered on the local branch, under the delegated spec ruling of
commit `ce84a8e9` (auto=true). Two things are new.

**The catalogue (OQ1b).** A closed list's catalogue is a declared reference
population, known by role name: a binary fact type that a reference
population owns, with one role played by the list's String value type and
the other named `definition`, `alias`, `exclusion` or `example`. No model
format changed. `gnd catalogue check MODEL` reports a listed value with no
definition, one with several, and a described value no list of the type
allows. `gnd extract --value-lists` carries one line per listed value with
every field, each string written as JSON. Fact types that a reference
population owns leave `header_template.covers`, the projection schema and
`applicable.json`, and are marked fixed in the verbalization and the
guidelines; a model with no reference population keeps its bundle bytes.

**The confirmation gate (OQ2c).** `gnd ontology run decide ROOT --decisions
FILE` reads a `gnd-decisions-v1` file bound to the root's bytes. A confirmed
rule moves, with the root's own elements it needs, into
`<stem>.confirmed.orm.json`, which the root includes by pin; a kept rule
stays proposed and its reason is logged; a rejected rule leaves the root.
The decision log `<stem>.decisions.json` holds every checkpoint. Nothing is
written unless the new root and reviewed file compose and validate.

Gate items, each a test in the two new modules:

| Gate item | Result |
|---|---|
| OQ1b 1: the repaired bundle carries 16 fields with status and modality | pass (`test_c2_t01`) |
| OQ1b 2: full catalogue exit 0; one definition removed, exit 1 naming that value only; a changed reference file exit 3 | pass (`test_c3_gate`) |
| OQ1b 3: reference-owned fact types out of `covers` and the projection, marked fixed, with and without `--value-lists` | pass (`test_c5_gate`, 6 of 6 on the repaired model) |
| OQ1b 4: a model with no reference population keeps its bundle | pass (`test_c6`: the grown model's whole bundle equals digests computed from commit `dd35e950`, blind and disclosed) |
| OQ2c 2: the reviewed file holds exactly the 2 confirmed rules; the kept rule stays with its reason logged; the rejected rule is gone; the root validates | pass (`test_d2_*`) |
| OQ2c 3: a changed or missing reviewed file makes `gnd validate` exit 3 | pass (`test_d4_*`) |
| OQ2c 4: second checkpoint, 3 rules, the first 2 unchanged; a growth proposal that repins is refused `evolve:unattended-repin` | pass (`test_d5_*`) |
| OQ2c 5: `gnd verify` exits 1 on the `gross_bookings` population; the list is strict in the bundle | pass (`test_d6`) |
| OQ2c 6: `gnd check` on P-no-measure exits 0 with exactly 1 warning from a confirmed rule | pass (`test_d7`) |
| OQ2c 7: unattended rules unchanged; hostile files exit 3; time bound on the reader | pass (`test_d8_*`, `test_d9`) |
| Other-domain models (amendment 3, C1) | pass (`test_c8`, two dispatch models; `test_d10`, the ledger and rounds models) |
| OQ2c 1: the checkpoint packet lists the pending rules | deferred to U4 with OQ1d (U3-Q1). U3 ships `pending_rules` and tests its counts, 4 before and 0 after |

Regression case: finding 15's strict target passes and its mark is removed
(`MET_FINDINGS` is now 10 and 15). Four marked targets remain (findings 7
and 8, owned by OQ3a and OQ3c).

**The review.** One Codex round read the unit and asked for changes: 19
findings. Fifteen were blocking and are fixed (one of them carried a wrong
sentence of the brief as its first half), one hardening finding is fixed,
one is declined with its measurement, and two are test findings and are
met. The table is
`notes/reviews/phase-U3-r1/FINDINGS.md`. The repairs changed four rules of
the gate, and the reference page says each:

- two rules with one host and one claim are one proposal, decided together;
- a keep stands only for the claim it was given for;
- the log is written first, then the reviewed file, then the root, each only
  if it still holds the bytes read, and a failure puts back what was
  replaced;
- only the reviewed file of the log's latest checkpoint is added to.

One repair is in the model loader, not in this unit's modules: reference
validation ran the unattended rules a second time without knowing which
elements came from an include, so an unattended root with a reference
population and a reviewed include did not load at all. U5 and U7 need
exactly that root.

## Gate output (verbatim)

```
$ uv run pytest -q tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq0_regression_case.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_rf1_cli_pins.py tests/test_vg4_seeded_growth_rounds.py --tb=short
477 passed, 4 xfailed
$ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
937 passed, 2 deselected
$ uv run python scripts/test_affected.py
2462 passed, 4 deselected, 4 xfailed
$ uv run python scripts/components_index.py --check
(exit 0, no output)
$ uv run python scripts/components_index.py changed --base HEAD
changed against HEAD (dd35e95): 41 file(s) differ; 0 to fix, 0 warning(s), 17 to reread, 8 of them subsystem(s)
$ uv run ruff check <the changed Python files>
All checks passed!
```

The first affected-tests run, on the bytes the reviewer read, failed two
tests: the stale mark expectation (finding 17) and
`tests/test_v51_phase2_extraction_scope.py`, where the population rule no
longer followed a scope owner replaced by a test. That rule now skips the
reference-owned reason only and follows the owner for every other.

## Boundary

- Nothing is pushed. The work is on the local branch `ontology-from-questions`.
- The repaired gate code (identity, closure, staging, publication: about
  half of `gnd.decisions`) and the loader change have had no review.
  Amendment 5 gives a unit one round. U4 extends this module, so U4's round
  is briefed to read these repairs as well.
- Most gate findings were fixed before their tests were written. Finding 1,
  13 and 17 were seen to fail here first; the others stand on the
  reviewer's reproduction and a check by hand of the reviewer's input
  against the new code.
- Size: 3,058 added lines of hand-written product code, tests and reference
  pages, against an estimate of 1,900 and a stop line of 3,800 (amendment 5).
  The first delivery was 2,438; the review repairs and their tests added 620.
- The spec is 1,981 words, over the amendment's guide of about 1,500.
- A delegated change to the regression answer key: ledger row 15 now gives
  the expected counts on the grown model (2 in `covers`) and on the repaired
  model (0 in the projection), with target kind `met`, met by OQ1b. The
  reviewer checked the new values against the bundle bytes and found them
  right (finding 17).
- `gnd extract` is reclassified in the disclosure table from value-free to
  every-mode, because with `--value-lists` it now prints catalogue text. Two
  commands are added to the table.
- Pinned counts that moved: 75 parsers, 61 command leaves, 22 command
  groups in the entry-point scope, 96 packaged skill files. No pinned
  bundle of a model without a reference population changed.
- The component index suggests comparing eleven new functions with existing
  ones by name. Each was read: `reference_owned_ids` wraps the existing
  `reference_fact_ids`; `read_data_file` wraps `read_bytes_bounded`; the
  others share words, not a capability. The needs reader's own copy of the
  data-file reader is removed in favour of `gnd.datafile`.
- Private-term scan: not possible in this session, as before.

## Open questions

- U3-Q1: the checkpoint packet (OQ2c gate item 1) is U4's, with OQ1d.
- U3-Q2: a rejected rule is not written to `rejected_proposals`; whether
  growth should read rejections so it does not propose the rule again.
- U3-Q3: a process stopped between the replacement of the reviewed file and
  the root at a later checkpoint needs the reviewed file put back by hand.
  A backup copy, or a reviewed file named by its digest, would make that
  automatic; the second changes the file's name the plan gives.
- U3-Q4: the guarded YAML reader's copying of comment runs (finding 14):
  0.12 s at 480 KB here. It is the model reader; a change is outside this
  milestone unless the owner asks.
- U3-Q5: the catalogue tests do not read the T01 and T02 rows of
  `expected/targets.yaml`; they compute the same data from the fixtures.
- Two rules of the gate that the owner may want otherwise: a first
  checkpoint must confirm at least one rule; a rule that needs an element of
  another include cannot be confirmed.
- E-Q1 to E-Q5, R2-Q3 and PA5-Q1, PA5-Q2 stand as recorded.
