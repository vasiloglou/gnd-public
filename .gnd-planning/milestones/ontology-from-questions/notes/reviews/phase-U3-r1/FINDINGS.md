# Unit U3: the catalogue and the confirmation gate, review round 1

Reviewer: Codex (`codex exec`, high effort, read-only sandbox), one round,
brief `BRIEF.md`, patch `diff.patch`, output `review.md` (verdict
CHANGES_REQUESTED, 19 findings). The reviewer could not run `uv` in its
sandbox and ran the code in-process with file operations held in memory; it
edited nothing and says it ran no physical symlink or crash test.

Classes: **blocking** (a wrong result, a disclosure, a crash, or files left
apart; fixed here with a test), **hardening** (deferred or declined with the
measurement), **completeness** (a test that could be stronger). The brief
and the patch are the bytes the reviewer read; `diff.patch` is not the
commit. Tests named `test_r*` are in `tests/test_oq2c_decisions.py`, the
others in `tests/test_oq1b_catalogue.py`.

How each fix was shown: finding 1 was reproduced here before the fix (exit
3 on a valid root) and passes after it. Findings 13 and 17 were reproduced
here before their fixes. For the other gate findings the code was rewritten
before their tests were written, so those tests were not seen to fail here:
they stand on the reviewer's reproduction, and each was checked by hand
against the new code with the reviewer's input.

| # | Finding | Class | Disposition |
|---|---|---|---|
| 1 | A valid unattended root with a reference population cannot confirm a rule | blocking | Fixed in the loader, not in the gate: reference validation ran the unattended rules again without knowing which elements came from an include (`src/gnd/model/__init__.py`). It now carries the origins. Test `test_r1` |
| 2 | Two decides at once, or a write that fails, leave a root that pins other bytes | blocking | Fixed. Each file is replaced only if it still holds the bytes read (the writer's own identity check); a failure puts back what was replaced; the log is written first, so a decide that was stopped is seen and dropped by the next. Tests `test_r2_*` (a rival write, a failure at each of the three writes, a checkpoint that did not finish). A process stopped after the reviewed file of a later checkpoint was replaced needs that file put back by hand: the decide names it. This is U3-Q3 |
| 3 | A reason JSON accepts and UTF-8 cannot write leaves two files written and no log | blocking | Fixed. Such text is refused by the reader, and all three files are serialised before the first is written. Test `test_r3` |
| 4 | A foreign reviewed file or log is overwritten | blocking | Fixed. A file at the reviewed file's name that the log does not record, a log of another reviewed file and a symbolic link at any of the three names are refused. Test `test_r4`. A root given as `dir/../a.orm.yaml` still writes beside that root: that is where its files belong, and no change was made |
| 5 | An earlier reviewed digest is accepted and a later confirmation is lost | blocking | Fixed. Only the latest checkpoint's digest is this tool's file. Test `test_r5`. A root and a reviewed file both put back to before the last checkpoint are read as that checkpoint undone, and the log follows |
| 6 | Two rules with one claim change ids between checkpoints | blocking | Fixed by a change of rule: two rules with one host and one claim are one proposal, decided together; there is no order suffix. Test `test_r6` (confirm, reject, keep, and a later confirm of the kept pair) |
| 7 | A keep under an explicit id outlives a change of the claim; a log entry with no reason or claim is honoured | blocking | Fixed. A keep stands only for the claim it was given for; the log reader requires a reason for a keep, a modality for a confirm and a claim for each. Test `test_r7` |
| 8 | The closure misses a partition's types, `depends_on` and what an inline rule names, and follows names under provenance | blocking | Fixed. A confirmed rule takes what its claim names under the keys the validator resolves, at any depth, and nothing under its provenance; a fact type also takes what objectifies it and what it depends on. Test `test_r8` (four models). A name the closure does not know still gives a refusal, never a wrong move |
| 9 | A root whose include has includes cannot be decided | blocking | Fixed. Nothing is copied: the new root and reviewed file are validated under staging names beside the root, every other file read where it is. Test `test_r9` |
| 10 | A decide can write a log its own reader refuses | blocking | Fixed. The new log is read back by the log reader, and checked against its size cap, before anything is written. Test `test_r10` |
| 11 | One protected fact type hides the findings of another of the same field | blocking | Fixed. Protection is per fact type. While a definition fact type is protected no value is called missing; doubled and unlisted values from readable rows are still found. Test `test_c4_one_protected_fact_type_hides_no_finding_of_another` |
| 12 | A list with a value that is not a string is reported as whole | hardening | Fixed, being small. The entry carries `other_values` and its outcome is `unchecked` (exit 4) unless a finding makes it `fail`. Test `test_c3_a_list_with_a_value_that_is_not_a_string_is_not_reported_whole` |
| 13 | Exits 4 and 66 exist though the brief says 0, 1, 3; malformed model bytes raise | blocking (second half) | The brief was wrong: the page documents 4, 66 and 74, and they stay. The traceback is fixed for `gnd catalogue check`, `gnd needs check` and `gnd ontology run decide` by one total loader in `gnd.datafile`. Test `test_c4_bytes_that_are_no_model_are_refused_without_a_traceback` (five byte strings, two suffixes) |
| 14 | The YAML reader copies comment text quadratically | hardening | Declined with the measurement: 60 KB, 120 KB, 240 KB and 480 KB of comment lines parse in 0.09 s, 0.02 s, 0.04 s and 0.12 s here, so about 0.4 s at the 1 MiB cap. The reader is the guarded model reader, shared with every model file; changing it is outside this unit. U3-Q4 |
| 15 | A locator's `true` matches a rule's `1` | blocking | Fixed. Locator values are equal when they are the same JSON. Test `test_r15` |
| 16 | A bare YAML date in a valid root raises `TypeError` | blocking | Fixed as a refusal: a root that holds a value JSON cannot carry exits 3 with nothing written. Test `test_r3`, on a root the loader admits (a date under a rule's provenance) |
| 17 | The regression module still wants finding 15 marked | blocking | Fixed. The expected marks are derived from the ledger's owed targets. The module had not been rerun after the mark was removed; the reviewer found it first |
| 18 | Catalogue tests C1, C4, C5, C6 survive wrong implementations | completeness | Tightened: exact source membership (C1); both streams searched for protected text (C4); each mark tied to the block of a reference-owned fact type, and `applicable.json` parsed and compared with `covers` (C5); the grown model's whole bundle compared with digests computed from the commit before this unit (C6). The reviewer's point that C5's population covers no reference-owned fact is answered by a test that shows such a population is refused by a rule that was already there. Reading the T01 and T02 rows of `expected/targets.yaml` is deferred (U3-Q5) |
| 19 | Decisions tests D1, D5, D8, D9 survive wrong implementations | completeness | Tightened: the parsed decisions compared whole (D1); the new rule's modality, the earlier items in the file's own bytes and the log's digests (D5); the duplicate-key file whole but for its one fault (D8); a whole file near the cap must parse and the cut ones must not (D9). Unnamed duplicates through successive checkpoints are `test_r6` |

Eighteen findings are met and one is declined with its measurement. The
repairs rewrote the gate's identity, closure, staging and publication code
(about half the module) and that code has had no review; amendment 5 gives a
unit one round. The next unit extends this module, so its round reads these
repairs too (record 023, boundary).

No fitting to the regression case: every new test uses the made-up tea shop
or the shipped ledger and rounds models; the case's models appear only where
a gate item names them.
