---
milestone: ontology-from-questions
station: close
scope: close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/close-report.md sha256 c0984dd9c1804acad63080f9b58f14c5b8d5f1c4f20fa38b7125b49868391423"
    exit: "n/a -- ruling"
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-4.md sha256 55fe10688da975c9334364a7a7d25926d1fab02cb345989ce5b02624332bef56 (sections D3 to D5; D1 and D2 are the owner's rulings of record 017)"
    exit: "n/a -- ruling"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g1_"
    exit: 0
    output: "1 passed, 129 deselected in 16.29s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g2_"
    exit: 0
    output: "2 passed, 128 deselected in 14.84s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g3_"
    exit: 0
    output: "1 passed, 129 deselected in 28.00s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g4_"
    exit: 0
    output: "1 passed, 129 deselected in 28.90s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py"
    exit: 0
    output: "41 passed, 5 xfailed in 28.55s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py"
    exit: 0
    output: "33 passed in 45.23s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py"
    exit: 0
    output: "130 passed in 106.40s (0:01:46)"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq1c_date_aggregates.py tests/test_oq0_regression_case.py tests/test_exact_numeric_aggregates_phase1.py tests/test_exact_numeric_aggregates_phase2.py tests/test_exact_numeric_aggregates_phase3.py tests/test_v62_phase4_validation.py tests/test_model_validation.py tests/test_public_aggregate_surface_corpus_controls.py tests/test_rf1_cli_pins.py tests/test_oq_other_domain.py --tb=short"
    exit: 0
    output: "529 passed, 5 xfailed in 126.77s (0:02:06)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 138.44s (0:02:18)"
  - command: "uv run ruff check src/gnd/cli.py src/gnd/commands/checking.py src/gnd/disclosure.py src/gnd/extensions.py src/gnd/model/_validation.py src/gnd/needs.py tests/support/oq_regression.py tests/support/oq_regression_build.py tests/support/pyrel_application_successors.py tests/test_disclosure_mode.py tests/test_oq0_regression_case.py tests/test_oq1c_date_aggregates.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_packaged_skills.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py"
    exit: 0
    output: "All checks passed!"
  - command: "uv run python scripts/components_index.py --check"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/review-request.json --out .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/panel-run --reviewer-timeout 900 --overall-timeout 1200"
    exit: 0
    output: "quorum-established, 6 of 6 seats succeeded"
  - command: "uv run gnd review finalize .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/panel-run .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/synthesis.json --out .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/PANEL-REVIEW.md"
    exit: 0
    output: "7 agreed concerns, 0 divergent, 7 prioritized fixes"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md
    sha256: 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-4.md
    sha256: 55fe10688da975c9334364a7a7d25926d1fab02cb345989ce5b02624332bef56
  - path: .gnd-planning/milestones/ontology-from-questions/notes/close-report.md
    sha256: c0984dd9c1804acad63080f9b58f14c5b8d5f1c4f20fa38b7125b49868391423
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/review-request.json
    sha256: 5a944adb1dafd3788adaaa28f1d3ba2614c767c61e68d7752c563fa579d05fb9
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/panel-run/run.json
    sha256: b8da4bbf5cb7b5f21e1378415e1aa89fdf7f2b40b0558aabcf473d0fedc1c358
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/synthesis.json
    sha256: c681d5493ae97c47c137864e86277b2a53ecd2e9473fdc6e58632b5e38288f8a
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/close-review-r1/PANEL-REVIEW.md
    sha256: ca3cd6b570879ed8df7db37e62a984c3a919fc982c52ef9c99cc794a2094ae61
---

# Milestone close: ontology-from-questions, closed at the core

ruling: delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/close-report.md sha256 c0984dd9c1804acad63080f9b58f14c5b8d5f1c4f20fa38b7125b49868391423

## Claim

The milestone is closed with phases OQ0, OQ1c (unit U1) and OQ2a (unit U2),
on the owner's ruling of 2026-12-14 in [record 017](017-owner-checkpoint.md).
Their gates replay green in one run on the integrated branch. Every finding
1 to 15 and every other obligation of the plan has a disposition; every open
question of records 001 to 018 has a sweep row. Units U3 to U7 are the scope
of a successor milestone. The plan's end-to-end criterion (OQ5's five cases)
is not met and not claimed, and the publication gates did not run.

This is local completion. It is not a merge, a publication or a
certification, and nothing has been pushed.

## The rulings

- **Close at the core** is the owner's own, given in person on 2026-12-14
  and quoted in record 017: "Close at the core (Recommended)". So are the
  second review round and the exclusion of the repository-wide lint.
- **This record's ruling is delegated** (auto=true, the intake's delegation
  for this milestone, [auto-intake.md](notes/auto-intake.md)). It approves
  the close report and plan amendment 4's sections D3 to D5 at the digests
  in the header. It is not the owner's reading of either. Two sweep rows
  are decided under it and say so: U2-Q3 and PA3-Q1. The owner may overrule
  any of this at the successor's plan.

## Gate output (verbatim)

The test lines of the header are from one run on commit `d8dbb658`, started
after the last change to product and test code. The lint and the
component-index check ran after it. The table with the full commands is in
the close report, repeated below.

### Replay of the focused gates

One run, started after the last change to product and test code, on commit
`d8dbb658`. Every line below is from that run.

| Gate | Command | Exit | Output |
|---|---|---|---|
| U2 gate 1 | `uv run pytest -q tests/test_oq2a_needs_check.py -k g1_` | 0 | 1 passed, 129 deselected in 16.29s |
| U2 gate 2 | `uv run pytest -q tests/test_oq2a_needs_check.py -k g2_` | 0 | 2 passed, 128 deselected in 14.84s |
| U2 gate 3 | `uv run pytest -q tests/test_oq2a_needs_check.py -k g3_` | 0 | 1 passed, 129 deselected in 28.00s |
| U2 gate 4 | `uv run pytest -q tests/test_oq2a_needs_check.py -k g4_` | 0 | 1 passed, 129 deselected in 28.90s |
| OQ0, all gates | `uv run pytest -q tests/test_oq0_regression_case.py` | 0 | 41 passed, 5 xfailed in 28.55s |
| U1, all gates | `uv run pytest -q tests/test_oq1c_date_aggregates.py` | 0 | 33 passed in 45.23s |
| U2 module | `uv run pytest -q tests/test_oq2a_needs_check.py` | 0 | 130 passed in 106.40s |
| Focused line of OQ0, U1 and U2 with their consumers | F, below | 0 | 529 passed, 5 xfailed in 126.77s |
| Guard list | G, below | 0 | 937 passed, 2 deselected in 138.44s |
| Lint (amendment 4, D2) | L, below | 0 | All checks passed! |
| Component index | `uv run python scripts/components_index.py --check` | 0 | after the repair of this close |

F: `uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq1c_date_aggregates.py tests/test_oq0_regression_case.py tests/test_exact_numeric_aggregates_phase1.py tests/test_exact_numeric_aggregates_phase2.py tests/test_exact_numeric_aggregates_phase3.py tests/test_v62_phase4_validation.py tests/test_model_validation.py tests/test_public_aggregate_surface_corpus_controls.py tests/test_rf1_cli_pins.py tests/test_oq_other_domain.py --tb=short`

G: `uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short`

L: `uv run ruff check src/gnd/cli.py src/gnd/commands/checking.py src/gnd/disclosure.py src/gnd/extensions.py src/gnd/model/_validation.py src/gnd/needs.py tests/support/oq_regression.py tests/support/oq_regression_build.py tests/support/pyrel_application_successors.py tests/test_disclosure_mode.py tests/test_oq0_regression_case.py tests/test_oq1c_date_aggregates.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_packaged_skills.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py`

The lint and the component-index check ran after the pytest run; the index
was regenerated while that run was under way, and no product or test file
changed after the run started.

The five `xfailed` are OQ0's remaining strict targets.

## Close review

Instrument: the maintained six-seat panel through
`tools/run_gnd_review_panel.py`, kind `spec-results-delta` (plan r4, the
close report, plan amendment 4), reviewer timeout 900 s, overall 1,200 s,
effort xhigh. Run from a throwaway tree, this branch at `d8dbb658` merged
with `review-panel-agy` (`b5570a30`), deleted afterwards
(`evidence/close-review-r1/run-tree.txt`).

Result: quorum established, **six of six seats succeeded**. Dispositions of
the seats: claude, gemini, glm, kimi and qwen "revise"; codex "block". 38
concerns in seven agreed groups, none divergent
(`evidence/close-review-r1/PANEL-REVIEW.md`).

One repair round was made, as the convergence rule allows, and no second
review ran. What was done with each group:

| Group | Severity | Seats | Concern | Disposition |
|---|---|---|---|---|
| G01 | high | 6 | The component-index obligation was excused with a wrong path; `dev/components/` exists and lacked the needs module | Accepted and repaired in code: the entry `check.needs_round_trip` was added to `dev/components/COMPONENTS.md` and the index regenerated; `--check` exits 0. The report states the obligation as unmet until this close. The tool's reread notes are carried |
| G02 | high | 5 | "Complete when" items 1, 2 and 4, the published-only closure gate, rule B4 and the non-finding obligations had no disposition | Accepted: amendment 4 gained D5; the report gained a disposition for every other row of the obligations table and lists B4 as unproved. The closure gate itself is not run: publication is on hold by the owner |
| G03 | high | 2 | The gate replay was record 018's output, from two byte states | Accepted: every gate was replayed in one run on the committed bytes |
| G04 | high | 2 | Claims beyond the records: three shipped models, every grown need failing, defect counts put in one module, the repaired pass resting on a test-only rename, missing limits | Accepted: figures corrected (two shipped models; 12 fail and 3 pass; counts by place), and the limits and the test projection added to the unverified claims |
| G05 | medium | 6 | Sweep rows unsupported by the cited record, a record 019 that does not exist, an incomplete refactoring review | Accepted: U1-Q6, U1-Q7, U2-Q7 and the round-1 evidence row are now carried; U2-Q3 and PA3-Q1 say they are ruled here under the delegation; the range is 001 to 018; the refactoring table has all three deferrals |
| G06 | medium | 6 | Amendment 4 lost prior wording or provenance, omitted one refuted premise, over-attributed review counts, recorded no ruling | Accepted: D3 has a row for each of the fourteen refuted premises with where it stands; D4 counts by place; the rulings are stated |
| G07 | medium | 3 | The successor's scope and lessons were not self-contained | Accepted: the units are tabled, the rules of amendments 1 to 3 are inlined, and the preconditions the carried rows set are listed |

Nothing was rejected. The repaired report and amendment are **unreviewed**:
the digests in the header are of the repaired bytes, not of the bytes the
panel read (report `9b67bd31971c20d1aa738c78391754f78a6491845ccd726597b58276e2bb5ee2`,
amendment `b242a7a579386885505de9ff4e2137353383caa5651da4feb0e0b944587f2510`).

The panel is advisory. The claude and glm seats share one CLI codebase. The
qwen seat reads the artifacts inline and cannot open other files. Each seat
was asked to report text that names a real company, document or person;
none did. A scan of the run's outputs against the private project's own
terms was **not** made in this session, which does not hold that list. The
operator's scratch path was replaced by `<run-tree>` in three retained
files after `finalize` had verified the run; the run's digest is of the
bytes before that replacement.

### Disposition of findings 1 to 15 and of the plan's other obligations

Ownership is plan section 4, "Obligations mapped to phases". "Deferred" means
deferred to the successor milestone, whose plan the owner writes; a deferred
finding stays reproduced by OQ0's regression case, as a strict `xfail`
target or a ledger `datum` row.

| Finding | Owning phases | Disposition |
|---|---|---|
| 1, 15 | OQ1b | Deferred |
| 2 | OQ1b, OQ2b, OQ3a | Deferred |
| 3 | OQ2c, OQ3d | Deferred |
| 4, 9 | OQ2a | Detected: the needs check gives the grown model the ledger's outcomes (12 needs failing, 3 passing) and passes the repaired one (U2 gates 2 and 3). Their ledger rows stay `datum` |
| 5 | OQ2a, OQ3c, OQ2b | The cross-joined transactions are detected by U2 (gate 2). The event entity (OQ3c) and the document link (OQ2b) are deferred |
| 6 | OQ2b, OQ3b | U2's gate 2 reads its `datum` target. The report and the identity check are deferred |
| 7, 8 | OQ1a, OQ3c | Deferred |
| 10 | OQ1c, OQ2d, OQ4a | The Date and DateTime half is met by U1 (target X10 passes unmarked). Forms over several firms and years (OQ2d) and the rules skill (OQ4a) are deferred |
| 11 | OQ3b, OQ4b | Deferred |
| 12, 13 | OQ2b, OQ3b | Deferred |
| 14 | OQ1d | Deferred |

Five of OQ0's six strict `xfail` targets remain, each owned by a deferred
phase.

| Other obligation of the table | Disposition |
|---|---|
| Principles 1 to 7 (B6; OQ3b; OQ1b; OQ2c; OQ2b; OQ2b; OQ1d) | Principle 1 is rule B6, which U2 keeps: the check is a round trip and claims no validity. Principles 2 to 7 are deferred with their phases |
| Design checks: grain, rejoining, identity, one home for a measure, families, required parts | Grain, rejoining and required parts are enforced by U2's outcomes (`neighbour-matched`, `instances-cross-joined`, `part-not-bound`). Identity, one home for a measure and families, and all of OQ3b's text, are deferred |
| Five end-to-end cases | Designed in OQ0. Not passed: OQ5 is deferred |
| Decisions 1 to 7 | 4 in part (OQ1c, by U1) and 6 in part (OQ0). The rest, and the other halves of 4 and 6, are deferred |
| Privacy, local delivery, published set, fixtures under `tests/fixtures/` (B1 to B4, section 8) | B1 to B3 hold: OQ0's roster and planning-folder guards run in the focused line. B4 is unproved: it is shown only on a published-only tree, and that gate is not run (amendment 4, D5) |
| Guard list and lint gate on every code phase | Run for OQ0, U1 and U2 and replayed above; the lint as amendment 4, D2 |
| Normative home of exact aggregates says Integer only | Met by U1 |
| Header `covers` lists reference-owned fact types | Deferred (OQ1b) |
| Packaged-skill inventory has one home | Deferred (OQ3a, OQ4a). U2 added one page to the existing inventory, whose test is in the guard list |
| Component index changes with the code | Was unmet until the close review named it. Repaired at this close: `dev/components/COMPONENTS.md` has the entry `check.needs_round_trip` and the index is regenerated. The tool's six "reread" notes on entries whose modules changed, and its capability matches, are not worked through: carried |

### Claims still unverified

1. The bytes of U1 and U2 as repaired after the second review round are
   unreviewed (record 018). The two rounds classed 19 and 21 findings
   blocking, 15 and 17 of them in the needs module; a third round was ruled
   out by the owner.
2. The needs check has run on the regression case, one made-up lending
   model and two shipped example models (staffing, approvals). U1's date
   tests also use a third model, a test fixture. The check refuses a model
   with includes (R2-Q1).
3. No claim is made that the needs check is complete: a binding that passes
   has survived the made-up instances the check builds, no more (rule B6).
   Its known limits, from records 015 and 018: `negate` and `where` are
   evaluated, not solved for; a derived atom is unfolded by its rule's first
   clause only; neighbours come only from the other needs of the same file;
   a part the model computes by an aggregate is `unchecked`; roles of
   primitive Number, Float, Rational or Duration get no usable made-up value;
   past 100,000 search steps a check is `unchecked`.
4. Every need passes on the repaired model only through the test
   projection: OQ0 authored its needs in an earlier form, the tests project
   them to `gnd-needs-v1`, and the projection renames one part of one need
   by the need's id (U2-Q1). No `gnd-needs-v1` file of the regression case
   is committed, and with another id for that need the gate fails.
5. Consumers of Date aggregates are not gated (record 013): `gnd export
   souffle` and `gnd export pyrel` each exit 3 on the repaired model with a
   Date `max` bound, the cause not isolated; Lean and `why-not` were not
   run. A `where` comparison over DateTime values compares text and can
   return wrong rows with exit 0 (U1-Q2). A claim that writes the result's
   instant in another text form does not match.
6. Nothing reads a needs file except the command: the gap report and the
   growth loop are deferred.
7. The repository-wide lint and the full default suite did not run. The
   lint gate is the milestone's changed files (amendment 4, D2); the suite
   is the push workflow's, and nothing is pushed.
8. `slow_cadence` (`uv run pytest -q -m "evidence or census"`) did not run in
   this milestone.
9. The publication gates did not run and rule B4 is unproved (amendment 4,
   D5).
10. Token use was not measured: capture was off for U1 and U2 and lost most
    of OQ0.
11. The panel's close review is advisory; its claude and glm seats share one
    CLI codebase. The repairs made after it are unreviewed.

## Open-questions sweep

Every record 001 to 018 was re-read. "Successor" is the successor
milestone; its plan is the owner's to start, so the owner of every carried
row is the owner, and the target is that plan unless the row says otherwise.

| Question | Raised in | Disposition |
|---|---|---|
| Rerun the plan review with four seats, or accept three | 001 | Closed by 002: the review was rerun with the claude seat |
| Keep `evidence/plan-review-r1` in history | 001 | Carried: the owner, at the publication request. The folder is kept on the local branch, as every later round's evidence is; no record holds a ruling on it |
| Amend to r2 and gate again | 002 | Closed by 003 |
| `review-panel-agy` as its own pull request; the updater learning `agy` | 002 | Carried: the owner; a maintenance change outside this milestone. The close review again ran from a throwaway merge. With it go the repair of the project rules' review helper and guard-list figure (amendment 4, D3 rows 2 and 7) and plan question 2's amendment of the project rules |
| Approve r2 or review it | 003 | Closed by 004 |
| Questions 19 and 20 of r2; 21 of r4 | 003, 005, 007 | Closed by 009: the owner accepted the proposed answers. 19 concerns OQ5 and goes to the successor with it |
| Amend to r3 | 004 | Closed by 005 |
| Approve r3 or review it | 005 | Closed by 006 |
| Amend to r4 | 006 | Closed by 007 |
| Approve r4 or review it | 007 | Closed by 008 |
| Questions 19, 20, 21: accept the proposed answers | 008 | Closed by 009. 20 (group records) and 21 (where published records sit) are settled again by the owner at publication: carried, the owner, at the publication request |
| Write the OQ0 spec's r2 | 008 | Closed by 009 |
| The spec gate of OQ0 | 009 | Closed by 010 |
| OQ0-Q1: needs for Q12 and Q13, and the scale of N01 | 011 | Carried: the owner; successor (version 2 of the needs format). U2's spec kept the fifteen needs |
| OQ0-Q2: the text that marks a reference-owned table | 011 | Carried: the owner; successor (OQ1b) |
| OQ0-Q3: the 116 lint findings outside the milestone | 011 | Closed by 017: excluded from the exit gate (amendment 4, D2). Residual accepted by the owner: a separate maintenance pass |
| OQ0-Q4: OQ2b's scope includes the additive policy for R13 | 011 | Carried: the owner; successor (OQ2b) |
| OQ0-Q5: the token-capture gap | 011 | Closed by the intake entry of 2026-12-13 cited in 012: the gap for OQ0 is accepted and capture is off from U1 |
| PA1-Q1: continue or close at the core | 012 | Closed by 017: close at the core |
| PA1-Q2: the publication groups | 012 | Carried: the owner, at the publication request. With one group of three phases left, the grouping of plan section 8 no longer applies as written |
| U1-Q1: exit 4 or exit 3 for a mixed-offset group | 013 | Carried: the owner; successor. Exit 4 stands (amendment 4, D3 row 5) |
| U1-Q2: `where` orders DateTime values as text | 013 | Carried: the owner; to be filed against `main` as an earlier defect, not repaired here. The most serious carried row: wrong rows with exit 0 |
| U1-Q3: a `semiderived` fact type with an aggregate exits 70 | 013 | Carried: the owner; to be filed against `main` |
| U1-Q4: the head type check accepts any variable for four primitives | 013 | Carried: the owner; candidate issue. Closed for Date and DateTime aggregate results by U1 and the checkpoint repair |
| U1-Q5: `aggregate:` reasons with their own `reason_code` | 013 | Carried: hardening; successor |
| U1-Q6: an aggregate cannot be `over` an entity with an external reference | 013 | Carried with U1-Q4: the owner; candidate issue; the successor's OQ2d meets it. Record 015 left it standing |
| U1-Q7: the guard list takes 9 to 13 minutes | 013 | Carried: the owner, with the project rules' figure (amendment 4, D3 row 7). No ruling accepts it; the practice is amendment 2's, once per unit |
| U1-Q8: the checkpoint review read U1's repaired bytes | 013 | Closed by 015 and 018: both rounds are recorded; the second found no U1 product defect |
| PA2-Q1: U3 to U6 as one unit | 014 | Retired: the units left this milestone; the successor's plan decides its own units |
| U2-Q1: the part rename in the test projection (D7) | 015 | Carried: the owner; successor. Round 2 named it again (finding 11) |
| U2-Q2: exit 4 for "none failed, some unchecked" | 015 | Carried with U1-Q1 |
| U2-Q3: leave four ledger rows `datum` | 015 | Ruled at this close under the delegation (auto=true): they stay `datum` (amendment 4, D3 row 8). The owner may rule otherwise at the successor's plan |
| U2-Q4: made-up values for four primitives; capture-free variable names | 015 | Carried: hardening; successor |
| U2-Q5: the size overrun | 015 | Answered in effect by 017: the owner, shown the overrun, closed at the core. What it means for estimating is carried as lesson 1 below |
| U2-Q6: evaluate with the loader's reference context | 015 | Carried: hardening; successor, with R2-Q1 |
| U2-Q7: the module's run time | 015 | Carried: hardening; successor. Measured at one to three minutes since (018, and the replay above) |
| U2-Q8: the repaired bytes are unreviewed | 015 | Closed by 017 and 018: the second round ran. Its own repairs are unreviewed: unverified claim 1 |
| U2-Q9: many-to-many joins and part-name discipline | 015 | Carried: the owner; successor. The page states both properties |
| PA3-Q1: apply the size rule's count to U1 and U2 after the fact | 016 | Retired at this close under the delegation (auto=true): record 015 gives both counts and the units it would apply to are closed |
| CP-Q1: probing before a spec without writing the change | 017 | Carried: the owner, at the successor's plan |
| R2-Q1: a model with includes is refused | 018 | Carried: the owner; successor |
| R2-Q2: page tests that tolerate contradictory text | 018 | Carried: hardening; successor |
| R2-Q4: a public name for the unexpanded document parser | 018 | Carried: hardening; successor |
| R2-Q3: keep or replace the made-up-instance method | 018 | Carried: the owner, at the successor's plan |
| Plan questions 1 to 18 | plan section 10 | Closed in the plan itself: ruled by the owner on 2026-12-12 (record 001), each reading as its proposed answer. Those that concern a deferred phase go to the successor with the phase |

## Refactoring review

Records 011, 013, 015 and 018 each carry the section. None executed a
refactor beyond what record 018 names. Three were seen and deferred, and
each has a row here:

| Deferred | Raised in | Target |
|---|---|---|
| `tests/support/oq_regression.py` held five concerns; its target was OQ2a's spec | 011 | The trigger fired and the split was not made: U2 added a sixth concern, the projection `project_needs`. Carried: the owner; the successor's first unit, before it adds to the file |
| `_test_kind` and `_test_number` in `tests/test_oq0_regression_case.py` parse the same token | 011 | Carried: the successor's first unit that adds a test kind |
| `_merged` and `_every_clause` each carried a union-find | 015 | `_every_clause` was rewritten without one (018). `_merged` keeps its own; carried with R2-Q3 |

## The successor milestone

Scope: the thirteen phases of plan r4 section 4 that this milestone did not
run. Amendment 1 grouped them into units; the successor's plan may regroup
them.

| Unit of amendment 1 | Phases | What they deliver |
|---|---|---|
| U3 | OQ1b, OQ2c | the vocabulary catalogue and the confirmation gate |
| U4 | OQ1a, OQ1d, OQ2b | the finder, the run tooling and the gap report |
| U5 | OQ3a, OQ3c, OQ3b | the three skill changes for specification mode |
| U6 | OQ2d, OQ3d, OQ4a, OQ4b | forms over several firms and years, populate and extract, the rules skill, scoring |
| U7 | OQ5 | the end-to-end proof on the five cases |

What a planner needs beyond plan r4:

- **What exists.** OQ0's regression case under
  `tests/fixtures/ontology-from-questions/regression/`, its support code in
  `tests/support/oq_regression.py` and its tests in
  `tests/test_oq0_regression_case.py`. A finding is either a strict `xfail`
  target, which the owning phase makes pass and unmarks (U1 did so for X10),
  or a ledger row of kind `datum`, which the owning phase's test reads and
  which does not change. `gnd needs check` and the format `gnd-needs-v1`
  (page `needs-format.md` in the `gnd-orm-core` skill) are what OQ2b's gap
  report and the growth loop will read.
- **Preconditions the carried rows set.** R2-Q1: the needs check refuses a
  model with includes, so any successor gate that runs it on a composed
  model needs that repaired first. U2-Q1: the regression case has no
  committed `gnd-needs-v1` file; the tests project one, with a rename keyed
  on a need's id. U1-Q6: an aggregate cannot be `over` an entity with an
  external reference, which OQ2d's forms will meet. U2-Q4: no made-up
  values for Number, Float, Rational and Duration roles. OQ0-Q4: OQ2b must
  change the additive policy or the evolution contract to admit an amended
  document's spans on a populated rule (OQ0's R13 measured the refusal).
- **Publication.** Plan section 8's four groups no longer fit: the first
  lost OQ1b. The successor's plan, or the owner's publication request for
  this milestone, defines the groups anew.
- **The rules amendments 1 to 3 added**, in full, since the plan's bytes do
  not hold them: one spec per unit of about 1,500 words, each statement
  about today's behaviour probed by running it; one Codex diff review at a
  checkpoint, one reviewer, the brief on standard input, each finding
  reproduced and classed blocking, hardening or completeness before any
  fix, blocking ones fixed with a test that fails first; the guard list
  once per unit and after a repair only the failed tests; every new check
  or reader has a test on a model unrelated to the regression case, named
  in the spec; the size rule counts hand-written product code, tests and
  reference pages, with generated files, review packets and planning notes
  listed apart; the review brief asks for rules that fit only the regression
  case's shapes, as blocking findings.

What this milestone learned, for that plan:

1. **Hand-written size estimates ran 1.85 times over** at the checkpoint
   (2,308 lines against 1,250), and 2.18 times after the second round. Do
   not stake a stop rule on a hand estimate.
2. **Tests on unrelated models found defects the made-up world hid.** Two
   blocking defects appeared only on shipped models from other domains.
   Every new check or reader gets such a test.
3. **Reviews at checkpoints, not per phase.** One reviewer, the brief on
   standard input, every finding reproduced and classed before a fix. A
   repair round can add defects: eight of the second round's 21 blocking
   findings came from the first round's repairs. A unit built on a search
   should state, in its spec, why the search is complete (R2-Q3).
4. **The guard list once per unit**, and again only after a review that
   changes product code; after a repair, rerun the failed tests only.
5. **No prototype before a spec is ruled.** Record 017 records the breach in
   U2 and CP-Q1 asks how a unit may probe instead.
6. **The component index is part of the code change.** Both units missed
   it; the close review found it. `scripts/components_index.py changed
   --base` belongs in each unit's gate list.

## Plan repairs at close

[Plan amendment 4](notes/plan-amendment-4.md), SHA-256
`55fe10688da975c9334364a7a7d25926d1fab02cb345989ce5b02624332bef56`. The approved plan's bytes are
unchanged (SHA-256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc`). D1
and D2 word the owner's rulings; D3 gives each of the fourteen refuted
premises of records 011, 013, 015 and 018 its prior wording, where it stands
and what governs; D4 is advice to the successor; D5 reads the plan's
completion criteria and defers its publication gates.

## Deviations

| ID | Deviation | Why |
|---|---|---|
| C1 | The close review's subject is a close report under `notes/`, and this record repeats its sections | The panel takes named artifacts with digests; the record did not exist when it ran |
| C2 | Product-adjacent files changed at the close: `dev/components/` | The close review found the unmet component-index obligation (G01) |
| C3 | The run followed the repository's pinned protocol, not the installed plugin's native close (`dvt-close`, `attest-close`) | The intake of 2026-12-13 selected the pinned protocol |

## Boundary -- what this close does NOT establish

- That the needs check is correct or complete. Its repaired bytes are
  unreviewed after two rounds that each classed about twenty findings
  blocking.
- Anything about U3 to U7, the five end-to-end cases, or findings whose
  owning phases are deferred.
- That the published set is self-contained: no publication gate ran and
  rule B4 is unproved.
- That the repository-wide lint or the full default suite pass.
- Acceptance by the owner. The close ruling is delegated.
- Local branch `ontology-from-questions` only. Nothing has been pushed; no
  pull request exists.

## What remains for the owner

1. Publication of this milestone and the push to origin: both on hold, each
   needing its own request. The publication request also settles the groups
   (PA1-Q2), where published records sit, and runs the closure gate.
2. The successor milestone: its plan, with the carried rows above.
3. The carried defects to file against `main`: U1-Q2 (the most serious),
   U1-Q3, U1-Q4 with U1-Q6.
4. The private-term scan of `evidence/close-review-r1`.
5. Two local hooks for token capture remain in this worktree's
   `.claude/settings.local.json` (not committed). Capture is off; the agent
   did not edit its own settings.

## Open questions

None new. Every open row is in the sweep above with its owner and target.
