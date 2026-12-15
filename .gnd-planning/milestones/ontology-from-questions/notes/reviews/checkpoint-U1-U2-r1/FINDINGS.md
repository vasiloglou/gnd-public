# Units U1 and U2, checkpoint review round 1: findings and what was done

Reviewer: Codex, one reviewer, prompt on stdin (`codex exec ... - < BRIEF.md`),
read-only sandbox, 01:10 to 01:16 on 2026-12-14. Verdict: CHANGES_REQUESTED,
21 findings: 1 on U1's repaired bytes, 19 on U2, 1 on both. The reviewed
bytes are `diff.patch` in this folder (the work from `4ffe7f0a`, without the
planning folder); all 18 file digests of the brief matched. The round holds
no `run.json`, for the reason record 011 gives. This is the one round plan
amendment 2, section B2, places at the checkpoint after U2.

Classes are those of plan amendment 1, section A4: **blocking** (a gate
passes while the behaviour it names is wrong, or product behaviour is
wrong), **hardening**, **completeness**.

Every finding was reproduced before it was classed: for each blocking
finding a regression test was written from the reviewer's construction and
run before any repair. 26 new test cases failed on the reviewed bytes and
pass on the repaired ones. Three were not seen failing and are marked.

| # | Sev. | Unit | Finding | Reproduced | Class | Done |
|---|---|---|---|---|---|---|
| F1 | High | U2 | With `GND_DISCLOSURE=internal`, `--population` printed the values of a role that declares `redact` | yes | blocking | fixed: the check asks the model's redaction policy itself and reads no row of such a binding in any mode; the need is `unchecked` and `population_rows` is `{"status": "protected"}`. `test_r1_a_redacted_role_is_never_printed`, 3 modes, each with and without the population and the `--disclosure` flag; failed before |
| F2 | High | U2 | A rule whose first clause copies itself never finished unfolding | by the reviewer (one-second alarm); here the test was not run before the repair, because it would have run to its 60 s limit | blocking | fixed: unfolding counts its steps and refuses past `256` (exit 3). `test_r2_a_rule_that_copies_itself_ends_in_a_refusal` runs the command in a subprocess with a timeout |
| F3 | High | U1 | A Date or DateTime aggregate result validated into a head role that has no primitive (an entity with an external reference) | yes | blocking | fixed in `model/_validation.py`: the result needs a role of its own primitive, resolved. `test_a_date_or_time_result_cannot_fill_a_role_without_a_primitive`, 4 cases, failed before |
| F4 | High | U2 | The reader raised `TypeError` on `part_roles: 1` and `head_types: 1`; took `constants: []`, `part_roles: false`, `head_types: 0` and `rows_per_instance: 1.0` as valid; a YAML anchor without an alias is accepted though the page said "without anchors" | yes, all seven | blocking (six); hardening (the anchor) | fixed: an absent key and a malformed one are told apart, a mapping is checked before it is read, `rows_per_instance` is the integer `1` or the text `many`. 7 new cases of `test_t6_a_malformed_needs_file_exits_3`, failed before. The page now says "without aliases": an anchor nothing refers to is plain data and the shared guard refuses only aliases |
| F5 | High | U2 | A need that returns a value a derived fact type computes (a literal in a rule's head, an aggregate result) raised `KeyError` | yes, both | blocking | fixed: a head literal of an unfolded rule is carried into the instance; a part the instance does not hold gives `unchecked`. `test_r5_...`, 2 cases, failed before |
| F6 | High | U2 | An extra head role with a variable no body atom binds made the whole evaluation skip, and the need passed | yes | blocking | fixed: such a binding is refused, exit 3; a part in that state is still `part-not-bound`. New case of `test_t6_...`, failed before |
| F7 | High | U2 | With N08's two parts held by one head role, the result of N07 and N08 depended on the order of N08's parts | yes | blocking | fixed: a role holds a set of parts, not the last one; two needs are neighbours by role when the sets share no part. `test_r7_...` runs both orders; failed before. The rename of spec decision D7 is still needed and still the owner's to overrule (U2-Q1): with the v0 name `amount` the two needs hold differently named parts in one role and are neighbours by the page's rule |
| F8 | High | U2 | A value-constrained part: with two allowed values two instances got the same value and a cross-join was missed; with three, uniqueness was not applied and a sound binding failed | yes, 2 of the 4 cases failed | blocking | fixed: successive instances of a type take successive allowed values; the chase now follows variables (a value an instance chose freely gives way, whatever its type), and where uniqueness leaves no second instance none is built. `test_r8_...`, 4 cases |
| F9 | High | U2 | A population with another `model_id`, or with an Integer in a String role, was accepted | yes | blocking | fixed: the caller's population is first admitted by `gnd.api.check` against the model as written; exit 3 otherwise. `test_r9_...`, failed before |
| F10 | High | U2 | Because the reference declaration is dropped for evaluation, a population that supplies reference-owned facts was accepted where `gnd check` refuses it | yes | blocking | fixed by the same admission step; third case of `test_r9_...`. Not done: reusing the loader's bound reference context instead of reading the reference files again, and an equivalence test of the two evaluation routes (hardening, U2-Q6) |
| F11 | Medium | U2 | `kind-mismatch` read only the first role holding a part's variable, so the outcome depended on atom order | yes, one of two orders | blocking | fixed: every role that holds the variable is read. `test_r11_...`, both orders |
| F12 | Medium | U2 | A text constant that starts with `$` became a variable | yes | blocking | fixed by refusal, stated in the page: a constant is a value. New case of `test_t6_...`, failed before |
| F13 | Medium | U2 | A neighbour's fixed constant overrode this need's question constant, against the page | yes, by reading the ranking | blocking | fixed: the question's constants rank first. Not seen failing: no new test was written for it; the existing neighbour tests and both gates pass with the new ranking |
| F14 | Medium | U2 | Two clauses that say the same thing with other variable names were reported as overlapping | yes | blocking | fixed: the clause check joins the clauses on the fact types they share, as a neighbour is joined, not on variable spelling. `test_r14_...`, failed before |
| F15 | Medium | U2 | A reference row was chosen per atom, so the outcome depended on atom order | yes, one of two orders | blocking | fixed: reference rows are chosen for the whole body together, within a step limit. `test_r15_...`, both orders |
| F16 | Medium | U2 | Number, Float, Rational and Duration roles get a made-up value the model refuses; the need is `unchecked`, exit 4 | yes, all four | hardening | not fixed: no need is reported wrongly, but a sound binding over those primitives cannot be checked. U2-Q4 |
| F17 | Medium | U2 | Names the check makes: (a) a version-1 model is refused for an empty `operations` key; (b) a fact type named `need_binding_0` collides; (c) a head role typed only by a later clause is refused; (d) a caller's variable named like an unfolding variable is captured | (b) and (c) yes; (a) and (d) not rerun | (b), (c) blocking; (a), (d) hardening | (b) and (c) fixed, `test_r17_...`, failed before. (a) and (d) were deferred: each refuses or leaves `unchecked` a legal input, neither passes a wrong one. (a) was then met and fixed when the check was run on a shipped version-1 model (record 015, "Models from other domains"); (d) is U2-Q4 |
| F18 | Medium | U2 | The projection test passed a projection with every grain changed and `part_roles` dropped; gates 3 and 4 passed a made-up report with one need | yes, by reading the assertions | blocking | fixed: the projection test compares kind, primitive, parameter mark, grain, rows, `head_types` and `part_roles`; gate 3 needs the 15 ids of the needs file in order, each `pass`, and counts that equal the outcomes; gate 4 compares the three rows with the gold acquisitions. These pass on right product code, so they were not seen failing |
| F19 | Medium | U2 | `test_t10_one_row_per_instance` passed with `many`; the size-cap test passed with a larger cap; the unfolding test measured time after the call | yes | blocking | fixed: a binding that passes with `1` and is `instances-cross-joined` with `many`; `test_t6_the_size_cap_is_exact` reads a valid file of exactly the cap and refuses one byte more; F2's test has an outside timeout |
| F20 | Low | U1, U2 | Page tests accepted contradicting text: U1's with the Float and Number row changed and with `open_questions` added; U2's with keys removed and a limit changed | yes | blocking, as in U1's round | fixed: U1's test reads the Float and Number row whole and keeps an underscore inside a word; U2's reads each key's table row and each limit in the sentence of what it limits |
| F21 | Low | U2 | The ledger still classes findings 4, 5, 6 and 9 as `datum`; the spec's O9 said they flip | yes | completeness | not changed: OQ0's design has the owning phase's test read a `datum` row, and this unit's tests do. Recorded as deviation D12 of record 015 and U2-Q3 |

Counts by class: blocking 19 (F1 to F15, F17 in part, F18, F19, F20), of
which 16 in product code (15 in U2, 1 in U1) and 3 in tests; hardening 2
whole or in part (F16, and F17's case d; case a was fixed afterwards) plus two remainders of
blocking findings (the anchor wording of F4, the unshared reference context
of F10); completeness 1 (F21). No finding is classed "earlier defect":
every one is in bytes these two units wrote.

The reviewer's verification section also confirms both gates and U1's
evaluation of Date and DateTime extrema, and found no structure guard
weakened.

No second round ran (A4). **The repaired bytes of both units are
unreviewed.** They are larger than the reviewed ones by about a fifth of
the product module: the instance builder and the chase were rewritten.
