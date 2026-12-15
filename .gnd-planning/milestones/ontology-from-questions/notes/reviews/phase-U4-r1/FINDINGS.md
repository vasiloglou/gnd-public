# Unit U4: the finder, the run tooling and the gap report, review round 1

Reviewer: Codex (`codex exec`, high effort, read-only sandbox), one round,
brief `BRIEF.md`, patch `diff.patch`, output `review.md` (verdict
CHANGES_REQUESTED, 30 findings: 23 High, 7 Medium). The reviewer checked the
24 digests of the brief and ran its probes in-process. It edited nothing.

Classes: **blocking** (a wrong result, a crash, a file written where it
should not be, or a record that can state what did not happen; fixed here
with a test), **hardening** (none deferred in this round), **completeness**
(a test that could pass with its rule broken; rewritten). The brief and the
patch are the bytes the reviewer read; `diff.patch` is not the commit.

How each fix was shown. The fixes were written first and their tests after,
so no test in this table was seen to fail here before its fix. Each test
uses the reviewer's input or one of the same class on the made-up lending
and yard material, and each stands on the reviewer's reproduction of the
defect. Three tests failed on first run for a reason of their own and were
corrected: the narrowed value list of finding 1 is refused only where the
type has rows, the policy test of finding 28 had changed a cue as well as
the spans, and the collision rule of finding 16 was refined (below).

Tests named `test_v*` and `test_l*`/`test_h1*` for findings 1 to 14 are in
`tests/test_oq1d_run.py`; those for findings 15 to 18 and 28 in
`tests/test_oq2b_gap_report.py`; 19 to 21 in `tests/test_oq2c_decisions.py`;
22 to 27 and 29 in `tests/test_oq1a_finder.py`.

| # | Finding | Class | Disposition |
|---|---|---|---|
| 1 | A translated reply can be a proposal the additive preview refuses | blocking | Fixed. `gnd evolve from-reply` loads the candidate model and runs the additive policy before it writes anything, and names the refused operations. Tests `test_v1`, and the undeclared role player in `test_h1_hostile_replies_exit_3_and_write_nothing` |
| 2 | A sample row whose quote does not locate leaves a null span | blocking | Fixed. The row is dropped and logged with kind `rows`; the rows that remain are numbered from 0. Test `test_v2` (the proposal previews and applies) |
| 3 | Elements the root has by an include are unknown to the translation | blocking | Fixed. The command reads the composed model and passes its ids; a repeated included element is dropped as a restatement, and a subtype link or inline rule on one is dropped with the reason that it belongs to an include. Test `test_v3` calls the translation with the composed ids; no test runs the command on a root with an include |
| 4 | A `library` rule lacks `provenance.library_entry` | blocking | Fixed. The reply's constraint entry has a `library_entry` field, required with basis `library` and refused with any other; the page says so. Tests `test_v4` and two hostile cases |
| 5 | Wrong-typed keys raise instead of being refused | blocking | Fixed: `basis` and `subtype_of` are type-checked, and a rule on a fact type the root does not have is dropped and logged. Tests: two hostile cases, `test_v5` |
| 6 | `run round` records an applied round over an unexplained model | blocking | Fixed by a change of interface: an applied round names its proposal (`--proposal`). The proposal's id is the round's, it starts from a digest the record accounts for, and the model must be the one it makes, directly or through the root's own decision log. Test `test_v6` |
| 7 | The record reader accepts histories that cannot have happened | blocking | Fixed. One applied round per document; a rerun names an earlier held round not yet answered; a checkpoint counts no more documents than have an applied round and no fewer than the one before. Hostile cases added to `test_h1_hostile_run_records_exit_3` |
| 8 | A packet that fails to write still records the review | blocking | Fixed. The packet is written first and the review recorded after. Test `test_v8` |
| 9 | An output path can overwrite an input | blocking | Fixed in both commands: `--out` and `--round-file` of `from-reply`, and `--out` of `run checkpoint`, refuse a path that names an input, the record or a file the record names. Test `test_v9` |
| 10 | A symbolic link in an intermediate directory is followed | blocking | Fixed. A recorded path is walked from the run's directory and a link at any step is refused, for the model, the documents and the needs file, at `init` too. Test `test_v10`. The needs file is then read by the needs module's own reader |
| 11 | A record can be written larger than its reader takes | blocking | Fixed. A write over the cap is refused and the record left as it was. Test `test_v11` |
| 12 | A reviewed entity-count imbalance hides a later one | blocking | Fixed by a change of the record: every round entry holds `excess_entities`, and a reviewed imbalance covers the signal only while every round since has kept it. Test `test_v12`. `gnd-run-v1` has not been released, so no earlier record exists to read |
| 13 | Reconciliation trusts a log of another root, and a linked log raises `TypeError` | blocking | Fixed. `root_changes` reads the log as `decide` does, with the root and its reviewed file; a log that does not read explains nothing and breaks no status. Test `test_v13` |
| 14 | `amends: []`, `document: []`, `rerun_of: []` raise | blocking | Fixed; each is read as text before it is looked up. Hostile cases added |
| 15 | The gap report depends on the order of a binding's head | blocking | Fixed. A variable keeps every part bound to it; it is a parameter when any of them is. Test `test_l3_what_a_need_reads_does_not_depend_on_the_order_of_its_head` |
| 16 | Collisions assume a binary fact type with the entity first | blocking | Fixed, with a rule that differs from the reviewer's wording. Every role the entity plays in a fact type of two or more roles is examined and the partner is what the other roles hold. A role is skipped when a uniqueness rule covers it alone (a second partner is then the checker's finding) and also when a uniqueness rule leaves it out: that rule keys the fact type from the other side, so many partners is its declared shape. The reviewer's first case, a book in two loans under a rule on the loan, is therefore not listed; its ternary case is. On the regression case the grown model has no rule on either fact type and both of the shared division's are listed. Tests `test_l3_collisions_follow_the_role_and_the_declared_shape`, `test_g1` |
| 17 | A negated atom is ignored by the unclosed-text check | blocking | Fixed. A negated atom fixes and joins as a positive one does and returns nothing. Test `test_l3_a_negated_atom_filters_as_a_positive_one_does` |
| 18 | An unused constant is taken as proof that a fact type's name holds it | blocking | The contract is revised, not the rule (delegated decision, question U4-Q1 for the owner). The report reads no names, so it cannot prove what a name means. The kind is now defined as a candidate: a fact type a need returns a value from while a constant of that need, listed under `constants`, restricts no role. A reviewer decides whether the name carries the constant or the binding left it out. `run-format.md` and `test_l1_lending_kinds` say so |
| 19 | A `fact_type` key inside provenance is read as a reference | blocking | Fixed in the one walk both callers use: `provenance`, `rationale`, `description` and `sample_population` are not read for names. Test `test_v19` |
| 20 | A fact type named `model` collides with the model's own rules | blocking | Fixed by refusal: a root in which such a fact type holds rules is refused, since `host: model` could then mean either. Test `test_v20`; the decisions page says so |
| 21 | A failed decide may unlink files it did not make | blocking | Fixed. Staging removes only the files this call created, and a rollback withdraws a created file only while it still holds the bytes this call wrote. Test `test_v21` covers the rollback; the staging change has no test of its own |
| 22 | A substitution disappears depending on fact ids | blocking | Fixed. The witness of a player is a fact type the root owns before a pinned one, then the least id, whatever order they arrive in. Test `test_f2_a_witness_is_chosen_by_rule_not_by_the_order_of_fact_ids` |
| 23 | A keep hides a substitution found after it | blocking | Fixed. The entity types folded into a reading-shape group are part of its evidence digest, so a keep given before they were named is stale. Test `test_f3` (extended) |
| 24 | A missing entity may take an occupied id or a blank name | blocking | Fixed. The id is checked against object types, fact types, operations and rule ids; blank or padded ids and roles are refused. Tests `test_f6_*` |
| 25 | The generated schema cannot express fact groups or missing entities | blocking | Fixed for the single-model inventory, where those inputs exist: fact members (never mixed with object types, never `subtype`) and `missing_entities`. The cross-model schema is unchanged. Test `test_f5_the_generated_schema_takes_what_the_finder_takes` |
| 26 | A keep's reason may be text UTF-8 cannot write | blocking | Fixed, for keeps and for a missing entity's texts. Tests `test_f7_a_keep_whose_reason_cannot_be_written_is_refused`, a `test_f6` case |
| 27 | Work is not charged before it is done | blocking | Fixed. Sub-multisets are generated one at a time, distinct, each step charged first. Every search for a match of a quote is a step, the two of a unique lookup included, and the page defines the limit that way. Tests `test_h2_sub_multisets_*`, `test_v27` |
| 28 | The undeclared-document test fails at another gate | completeness | Rewritten. It builds a consistent proposal, asserts the policy admits it with the declaration and refuses `provenance.spans` without it, and then runs the preview |
| 29 | The contained-parts budget test passes with charging removed | completeness | Added `test_h2_each_contained_parts_search_stops_on_its_own_work`: the signal alone, each of its two searches forced, each stopped by its own charge |
| 30 | The lending span test accepts invalid offsets | completeness | Rewritten: bounds, the exact quote and the excerpt digest |

Changes of contract made in this round, each within the unit's delegated
scope and each stated on its page: the `--proposal` argument of `run round`
(6), the `excess_entities` key of a round entry (12), the `library_entry`
field of a reply's constraint (4), the definition of
`constants-named-in-fact-types` (18), the collision rule (16) and the refusal
of a rule-holding fact type named `model` (20).

After these fixes the guard list was run once more, as amendment 5 requires
after a review that changes product code.
