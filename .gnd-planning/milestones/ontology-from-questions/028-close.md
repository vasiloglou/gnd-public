---
milestone: ontology-from-questions
station: close
scope: close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: owner said \"pause and cut it to the minimum. Then merge it to gnd-public and create a new milestone\" (relayed); short close under plan amendment 6, F5, delegated (auto=true)"
    exit: "n/a -- ruling"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py tests/test_oq1a_finder.py tests/test_oq1b_catalogue.py tests/test_oq1c_date_aggregates.py tests/test_oq1d_run.py tests/test_oq2a_needs_check.py tests/test_oq2b_gap_report.py tests/test_oq2c_decisions.py tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_oq3c_restructure.py tests/test_oq_other_domain.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "1712 passed, 2 deselected in 977.33s (0:16:17)"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/file-inventory.md
    sha256: 7c78bab82f1200f9d71a6f627826927414335f7e38d5b3d4ae4ad06c59e7323d
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-6.md
    sha256: dc427b020ca361d555567237c4d189105d1252c819ab41c2f3bc284191048d1b
  - path: .gnd-planning/milestones/ontology-from-questions/027-phase-U7.md
    sha256: f6f38d5d7bdca5e233d59c88754b482a1d4ac62d3772a33f692bc1f89457aa1b
  - path: .gnd-planning/milestones/ontology-from-questions/026-plan-amendment.md
    sha256: c5f7f7e5a9208e9c9f9cfab7c72c4652c89dfa736100dde251a1c4b1f627fb85
  - path: .gnd-planning/milestones/ontology-from-questions/025-phase-U5.md
    sha256: 7bac18ca0cafe266fdf96ba213cf2d6dc5b7db1567ba8ef30b15481833c09eba
  - path: .gnd-planning/milestones/ontology-from-questions/024-phase-U4.md
    sha256: 510cec513c13b71a32ca8e7efe6ed90500e2ab74bf02991f5b1e2990408696e5
  - path: .gnd-planning/milestones/ontology-from-questions/023-phase-U3.md
    sha256: 63635a3924f746e9900859c4e092f3960b1f400a426107ab10ebfe0ee0cebbca
  - path: .gnd-planning/milestones/ontology-from-questions/019-close.md
    sha256: cac5668c3cc84ebc6d02b10bfd88d5094ace6105139f0d5754c0a336d3f05fc4
  - path: .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md
    sha256: 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc
---

# Milestone close: ontology-from-questions, cut to the minimum

## Claim

The milestone ends here, on the local branch `ontology-from-questions` at
commit `804d06c2` plus this record. It holds the made-up regression case
(OQ0), units U1 to U5 and one U7 run. Unit U6 is not in it. The milestone's
tests and the guard list pass on this code. This is a short close under
amendment 6: it replays no unit gate one by one and had no close review.
Record 019 stands as the close at the core; this record closes what
amendment 5 reopened.

## What the milestone delivers

| Unit | Plan phases | What it added | Record |
|---|---|---|---|
| OQ0 | OQ0 | A made-up regression case: specification, questions, gold facts, answer key, ledger | 011 |
| U1 | OQ1c | `min` and `max` over dates in aggregates; one normative home for the rule language | 013 |
| U2 | OQ2a | The needs file and `gnd needs check`, the round-trip check of a binding | 015, 018, 022 |
| U3 | OQ1b, OQ2c | The catalogue of a closed list and `gnd catalogue check`; `gnd ontology run decide`, the confirmation gate | 023 |
| U4 | OQ1a, OQ1d, OQ2b | The finder's groups of overlapping fact types; the run record and checkpoint packet (`gnd ontology run`); `gnd ontology gap-report`; `gnd evolve from-reply` | 024 |
| U5 | OQ3a, OQ3b, OQ3c | The `gnd-question-spec` skill and `gnd needs review`; specification mode, family outcomes and `gnd ontology run readiness`; the restructuring decision | 025 |
| U7 | OQ5, as cut | One run on made-up material, from four questions to a ready run, with seven findings | 027 |

## What it does not deliver

- Unit U6 (OQ2d, OQ3d, OQ4a, OQ4b): rules for the questions, acceptance and
  scoring. Implemented, unreviewed, parked on the local branch
  `ontology-from-questions-u6-parked` (commit `9d71afeb`); see amendment 6.
- The five end-to-end cases of OQ5 and the completion criterion that rested
  on them.
- A workflow that closes for a computed question (record 027, finding 1).
- The publication groups and the group closure gate of the plan.

## Gate output (verbatim)

The milestone's twelve test modules and the guard list, run once on the
final code (the code of commit `67abdf70`; later commits changed planning
files only):

```
1712 passed, 2 deselected in 977.33s (0:16:17)
exit 0
```

No expected-failure test remains: the four test targets of findings 7, 8,
10 and 15 were met by U1, U3 and U4, and the other eleven findings are
ledger data. The targets that would have been met by U6 and by the five
cases of U7 were never written as tests; they are the dropped scope above.

Not run at this close: the affected-tests script (last run at U5: 3521
passed), the component index check (last run at U5), ruff (last run at U5).
No product file changed since.

## Open-questions sweep

Questions for the owner, with options. None blocks the merge unless the
owner says so.

| ID | Question | Options | Behaviour today |
|---|---|---|---|
| PA6-Q1 | U5 landed in full before the cut, which asked for skill text only | merge as it is; or reduce it first | in full |
| PA6-Q2 | The parked U6 commit | the next milestone takes it up with its review; or discard it | parked, local |
| U7-Q1 | How a computed question passes the needs check | evaluate computed parts in the check; take up the parked rules check; or say in the skill that such a question returns the rows to count | such a need is `unchecked`; the run is never ready |
| U7-Q3 | Whether an unchecked need holds readiness, and how the headline counts it | hold and count apart; hold and count as failed (today); do not hold | held, counted as failed |
| U4-Q1 | The gap-report kind `constants-named-in-fact-types` cannot see that a name carries a constant | keep it as a candidate list (today); rename it; drop it for `needs-with-unused-constant` | candidate list, labelled as one |
| U4-Q2 | Which roles candidate collisions read | skip a role a uniqueness rule leaves out (today); or read every role without a rule of its own | the narrower rule |
| U5-Q1 | The three keeps of the repaired regression run and their reasons | accept the reasons; or consolidate a pair in the replies | kept with the written reasons |
| U5-Q2 | A restructuring refuses a member a confirmed rule reads | keep refusing (today); or carry the rule over as proposed | refuses |
| U5-Q5 | Whether the packet names the file that owns a family's members | add it; or leave as is | not named |
| R2-Q3 | The made-up-instance method of the needs check; three review rounds each found wrong results in it | keep it; or replace it | kept |
| U3 gate rules | A first checkpoint must confirm at least one rule; a rule that needs an element of another include cannot be confirmed | keep; or relax | both in force |
| PA5-Q1 | A second panel run at the final close | moot: amendment 6 asks for no close review | none run |
| PA5-Q2 | Whether the code branch on origin is updated | the owner's, with the merge | not updated |

Carried to the next milestone, no owner decision needed now:

| ID | Item |
|---|---|
| PA6-Q3 | Error-message hints: `semantic:aggregate-where-scope` and `semantic:derivation-term-unbound` on a `where` term of an aggregating rule should name the two-rule form; `semantic:reading-placeholders` should say when placeholders are in another order than the roles. Not reproduced in this repository: the cut moved it before a test was written |
| U7-Q2 | The text repairs of record 027, findings 2 to 6 |
| E-Q1 | The neighbour join depends on order where a fact type repeats; an inline literal and a binding constant are treated differently |
| E-Q2 | Unfolding a derived fact type loses equal head positions and can capture a caller's variable |
| E-Q3 | No made-up values for Rational, Float, Number and Duration; such a need is `unchecked` |
| E-Q4 | Explicitly tagged YAML strings are refused |
| E-Q5 | Seven tests of the needs check accept more than they should |
| U3-Q2 | A rejected rule is not written where growth could read it |
| U3-Q3 | A process stopped between two file replacements at a later checkpoint needs a file put back by hand |
| U3-Q4 | The guarded YAML reader copies comment runs (0.12 s at 480 KB) |
| U3-Q5 | The catalogue tests compute their expected data and do not read two rows of the targets file |
| U4-Q3 | No test runs `gnd evolve from-reply` on a root with an include |
| U4-Q4, U5-Q4 | The run tooling and specification mode were driven by a host once (record 027), on the plain path only |
| U5-Q3 | The needs check's probe is refused in an unattended root where no visible declaration cites a passage |

## The file inventory

[notes/file-inventory.md](notes/file-inventory.md) lists every file under
this folder, one line each, with a suggested flag. 360 files: 108 suggested public, 252 suggested private.
The suggestion is by kind of file: what was written for a reader is public,
raw tool output is private, the intake note is private. This session does
not know the private project's terms and could not scan for them. That scan
is needed before anything is published.

## Boundary -- what this close does NOT establish

- No close review ran, and no review ran on records 026 to 028.
- Unit gates were not replayed one by one; one combined run stands for them.
- The U7 run is one run on one domain. It shows the plain path works and
  where it stops; it proves no more.
- Nothing is pushed, no pull request is open and nothing is merged. The
  code branch on origin (record 020) holds U1 and U2 only.
- Token capture stayed off for the whole run. Its two hooks are still in
  the machine-local `.claude/settings.local.json`; this session does not
  edit its own settings.

## What remains for the owner

1. Choose which planning files go public, from the inventory, after a scan
   for private terms.
2. Answer the owner questions of the sweep, or leave their present
   behaviour in place.
3. Authorize the merge. The starting session carries it out.
4. Open the next milestone. Its first issue is PA6-Q3; U7-Q1 is the one that
   decides whether the workflow closes for computed questions.

## Open questions

None new. Every open row is in the sweep above.
