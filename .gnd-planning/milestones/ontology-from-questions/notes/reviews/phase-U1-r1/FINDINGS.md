# Unit U1, review round 1: findings and what was done

Reviewer: Codex, one reviewer, prompt on stdin (`codex exec ... - < BRIEF.md`),
read-only sandbox. Verdict: CHANGES_REQUESTED, nine findings. The reviewed
bytes are `diff.patch` in this folder. The round holds no `run.json`, for the
reason record 011 gives.

Classes are those of plan amendment 1, section A4: **blocking** (a gate
passes while the behaviour it names is wrong, or product behaviour is
wrong), **hardening**, **completeness**. A finding that shows wrong product
behaviour which this unit did not introduce and which reaches beyond the
unit is classed **earlier defect**: it is reproduced and reported, not fixed
here.

Every finding was reproduced before it was classed. F1 to F4 were reproduced
with the reviewer's own construction (the `count.orm.yaml` fixture through
`api.check_with_extensions`); F5 to F9 by reading the named lines and, for
F6 to F8, by the new tests below.

| # | Reviewer's severity | Finding | Reproduced | Class | Done |
|---|---|---|---|---|---|
| F1 | High | A `semiderived` fact type with a Date or DateTime aggregate makes the check exit 70 (`derived origin lineage missing`) | yes; the same exit 70 with an Integer `max`, on bytes this unit did not change | earlier defect | not fixed; open question U1-Q3 |
| F2 | High | Validation lets a DateTime result into a Date head role, and the reverse; the extension then holds a value its own role refuses | yes | blocking | fixed: a Date or DateTime aggregate result binds only a head role of the same primitive (`semantic:derivation-head-term-type`). Test `test_a_date_or_time_result_needs_a_head_role_of_its_own_primitive`, four cases, failed before the fix. The same check lets an Integer variable into a Date role today; that wider hole is U1-Q4 |
| F3 | High | A `where` comparison after the aggregate compares DateTime values as text, so `>` and `<` can give the wrong rows with exit 0 | yes | earlier defect | not fixed: `compare_terms` orders every DateTime pair as text, with or without an aggregate, and spec D9 left it out. Open question U1-Q2, raised to the owner as the most serious row |
| F4 | Medium | The mixed-offset reason is in the message but the report's `reason_code` is `term:dependency-unavailable`; a redacted role hides the message | yes | hardening | not fixed; U1-Q5. No other `aggregate:` reason has its own code either |
| F5 | Medium | The home still said every `avg` needs `round`, that only non-empty groups exist, and listed nine primitives | yes | blocking for the documentation deliverable | fixed in `representation-format.md`: both rounding rows say Integer `avg`, the group sentence names the `domain` exception, the primitive list names Decimal and Rational. The home test now reads those rows and failed before the fix |
| F6 | Medium | The `min` tests passed with a lexical `min` | yes: in the fixture the earliest instant is also the least text | blocking (gate 4 passed while `min` could be wrong) | fixed: `test_g4_the_earliest_instant_is_not_the_least_text`. Product code was right, so the test passed when added; it fails on a lexical `min` by construction (it asserts exit 1 for the least text) |
| F7 | Medium | The Q11 test passed with a binary64 round trip | yes: all its values are exact in binary64 | blocking (gate 6 names an exact sum) | fixed: the test adds a population whose total is 2**53 + 1 and refuses 2**53. Product code was right |
| F8 | Medium | The documentation tests accepted contradictory wording (`Date` found inside `DateTime`; a restored stale cell; money as Float) | yes | blocking (the tests of O8 and O9 passed on wrong text) | fixed: the tests read the Markdown tables cell by cell and compare whole words |
| F9 | Medium | Retiring X10's reproduction also dropped the check of the half of finding 10 that OQ4a owns | yes | blocking (a check of a finding still open was weakened) | fixed: `test_g03_r10_latest_quarter_is_stored_and_extracted` keeps that half; the ledger row names it and every row again needs a reproduction |

Counts by class: blocking 6 (F2, F5, F6, F7, F8, F9), of which one in product
code; earlier defect 2 (F1, F3); hardening 1 (F4); completeness 0.

No second round ran (A4). The repaired bytes are unreviewed.
