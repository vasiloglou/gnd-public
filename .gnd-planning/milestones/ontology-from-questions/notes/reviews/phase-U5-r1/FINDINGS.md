# Unit U5: specification mode, review round 1

Reviewer: Codex (`codex exec`, high effort, read-only sandbox), one round,
brief `BRIEF.md`, patch `diff.patch`, output `review.md` (verdict
CHANGES_REQUESTED, 18 findings: 9 High, 8 Medium, 1 Low). The reviewer
checked the 25 digests of the brief and ran its probes in-process. It edited
nothing. Its own limits are at the end of `review.md`: it did not run the
whole test files, the replay to its end, or an interrupted apply on disk.

Classes: **blocking** (a wrong result, a crash, a file or a record that can
state what did not happen, or a procedure that cannot be followed; fixed here
with a test), **hardening** (none deferred in this round), **completeness**
(a test or a fixture that could pass with its rule broken; rewritten). The
brief and the patch are the bytes the reviewer read; `diff.patch` is not the
commit.

Timing. The review was started while the affected-tests run on the same
bytes was still going. That run then passed on the reviewed bytes (3453
passed). All gates were run again after the fixes; the record gives them.

How each fix was shown. The fixes were written first and their tests after,
so no test in this table was seen to fail here before its fix. Each test uses
the reviewer's input or one of the same class on made-up material, and each
stands on the reviewer's reproduction of the defect.

Tests named `test_q2_*` are in `tests/test_oq2a_needs_check.py`, `test_x2_*`
in `tests/test_oq3c_restructure.py`, and `test_s1_*` and `test_s6_*` in
`tests/test_oq3b_specification_mode.py`.

| # | Finding | Class | Disposition |
|---|---|---|---|
| 1 | The closed-list review read one model-level list for each object type, so it missed a list inside a fact type, on a supertype or on the identifying value type, took one of two lists by order, and applied a list narrowed to one role to every role of the type | blocking | Fixed. The lists of a role are those on its object type, each supertype, the identifying value type and the role itself, wherever declared; every one must allow the value. Tests `test_q2_a_list_written_inside_a_fact_type_governs_its_type_all_the_same`, `..._on_a_supertype_or_on_the_identifying_value_type_governs_the_role`, `test_q2_every_list_of_a_type_holds_at_once_whatever_their_order`, `test_q2_a_list_narrowed_to_one_role_governs_that_role_only` |
| 2 | After the rules were confirmed the fact types moved to the reviewed include, and the checkpoint's finder, which reads owned fact types only, lost their families | blocking | Fixed. `discover_candidates(..., owned_only=False)` reads the whole composed vocabulary; a group with no owned member is reported with `leave` as its only action. The checkpoint and the readiness report use it; the driver and `gnd consolidate candidates` are unchanged. Test `test_s1_included_fact_types_that_overlap_are_a_family` |
| 3 | The repaired ledger expected no family without an outcome, and its test passed on a packet with one made-up family | completeness | Fixed. The ledger now states five families for the repaired run: two tied by a derivation rule, three kept with a reason, three without an outcome when no keep is given. The test checks each family member by member, checks that the tying derivation reads another member, and checks the run is held without the keeps. Test `test_s1_gate_the_repaired_run_has_an_outcome_for_each_family`. This changes a deviation of the unit: the repaired run needs three keeps to be ready |
| 4 | A quote or a literal that spelled a member's id tied a family | blocking | Fixed. A rule ties members it references as fact types, read with the reference walk the validator uses (`gnd.model_queries.named_fact_types`). Test `test_s1_text_that_spells_a_member_ties_nothing` |
| 5 | A journal with only two digests, or a `leave` entry, accounted for a hand edit of the model | blocking | Fixed. A journal entry counts only when it is a completed merge, supersession or restructuring whose evolution record states the same proposal and the same two model digests. Test `test_s1_a_journal_entry_without_its_record_accounts_for_nothing` (the reviewer's two inputs, a whole forged entry, and a proposal id that leaves the folder) |
| 6 | A restructuring that only rewired a role was not classed as breaking and was applied with no accepted digest | blocking | Fixed. The driver asks for the preview's digest for every restructuring and reports `breaking: true`. Test `test_x2_a_restructuring_is_applied_only_with_the_digest_its_preview_printed` |
| 7 | A body rule that only spelled an added id in its rationale was admitted, and a quote that spelled a fact type's id blocked a rename | blocking | Fixed. A body rule references an added or rewired fact type, or an object type the restructuring adds; a reader of a fact type is a rule or a derivation that references it. Test `test_x2_what_a_rule_reads_is_what_it_references_not_what_its_text_spells`. The second half widens the unit's rule: a value rule on an added value type is now admitted |
| 8 | Removing a computed member dropped its derivation without a word | blocking | Fixed. A removed or rewired member that is computed is refused, and so is the removal of a member another rule or derivation reads. Test `test_x2_a_computation_is_never_dropped_or_broken_in_silence` |
| 9 | Recovery of a pending decision ignored `--group-id` | blocking | Fixed. A pending decision for another group is refused before anything is read further. Test `test_x2_a_recovery_is_for_the_group_the_caller_selected` |
| 10 | The needs check on a root with includes named its probe like a legal included file and could take a rule id an include has | blocking | Fixed. The probe is composed under the root's own path, and every constraint id of the composition is reserved. Test `test_q2_a_root_with_includes_binds_whatever_its_files_and_rules_are_called` |
| 11 | An integer the model wrote in another notation was not equal to the same number, and a value fixed twice was counted twice | blocking | Fixed. Values compare as text, truth value or number by amount; within a need a value is counted once for each object type. Tests `test_q2_a_number_is_one_value_however_the_model_writes_it`, `test_q2_a_value_fixed_twice_in_a_need_is_counted_once_for_its_type` |
| 12 | An added rule could reuse the id of a removed rule or a removed fact type | blocking | Fixed. Ids of rules on added fact types and of body rules are new against the model as it stands and against the decision's own ids. Test `test_x2_an_added_rule_takes_no_id_the_model_or_the_decision_has` |
| 13 | `constraints: 1` on an added fact type raised a `TypeError` | blocking | Fixed. Roles and rules of an added declaration are checked for shape first, and a misshapen one exits 3 with nothing written. Test `test_x2_a_misshapen_declaration_is_refused_with_exit_3` |
| 14 | Journal rows admitted a group reported by wording alone, another model's entry, and a group the finder still reports | blocking | Fixed. A journal row is a completed entry the record accounts for, of a family signal, whose result is a digest of this run and whose group the finder no longer reports. Test `test_s1_a_journal_row_is_a_family_of_this_run_that_is_gone` |
| 15 | The checkpoint and the readiness report could not take a nominations file | blocking | Fixed. Both take `--nominations` and `--document`. Test `test_s1_a_nomination_reaches_the_checkpoint_and_readiness`; the options are in the command-line pin |
| 16 | The how-to recorded a round before its proposal was applied, and said to seed the run with the vocabulary model, which the first round refuses | blocking | Fixed. The how-to gives the empty unattended root, the preview and apply commands before the round, and says that growth declares the vocabulary again from the documents under the same ids. The question-specification skill no longer says to seed the run with the vocabulary |
| 17 | The replay ran no entry check before growth and never ran `gnd catalogue check` | blocking | Fixed. The replay writes a vocabulary with a closed list and its definitions, runs the three entry checks on it, grows the model from one document, and runs the two checks that read the needs again on the grown model. Test `test_s6_the_specification_replay_example_runs` checks the order and the exit of each |
| 18 | The review opened the reference population the model pins, though its page says it reads no population | blocking | Fixed. The review composes the model without binding reference populations. Test `test_q2_the_review_reads_no_reference_population` |

## Found here, not by the reviewer

| # | Finding | Class | Disposition |
|---|---|---|---|
| a | A confirmed rule on a rewired fact type kept its confirmed status while its role changed player, so the model would state a confirmed rule nobody reviewed | blocking | Fixed. A rewired member a confirmed rule reads is refused. Test `test_x2_a_confirmed_rule_is_not_carried_onto_another_role_player` |
| b | In an unattended root the needs check's probe cited only the passage of the first fact type it reads | hardening | Fixed in part. The probe cites the passages of every fact type its clauses read. Where those cite none, in a root that includes reviewed declarations, it cites a passage of the root. A root that is unattended and owns no cited declaration at all still refuses the probe; no test covers that case, and the record lists it as an open question |

## What this round does not show

One round was run, as the amendment sets. The fixes above were not read by
the reviewer. The reviewer's limits stand: it did not run the whole test
files or an interrupted apply on disk; both are covered here by the unit's
own tests and gates.
