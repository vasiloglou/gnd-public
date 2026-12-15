# Second checkpoint review of U1 and U2: findings and what was done

Round 2 of the checkpoint review, run on 2026-12-14 on the owner's ruling in
[record 017](../../../017-owner-checkpoint.md): one Codex round over the bytes
repaired after round 1, one reviewer, the brief on standard input
([BRIEF.md](BRIEF.md), [diff.patch](diff.patch), [review.md](review.md)). The
verdict was CHANGES_REQUESTED with 24 findings. All 14 file digests of the
brief matched before and after.

Each finding was reproduced and classed under amendment 2, section A4:
**blocking** (a gate passes while the behaviour it names is wrong, or product
behaviour is wrong), **hardening**, or **completeness** (an earlier defect
beyond the unit). Blocking findings were fixed with a regression test. The
tests `test_s1` to `test_s19` were written first: 24 of their cases failed on
the reviewed bytes and pass now. `test_s8` and `test_s17` were written after
their fix. No third round runs: the bytes repaired here are unreviewed.

"New" marks a defect that the repairs of round 1 introduced.

| # | Finding | Class | Disposition | Test |
|---|---|---|---|---|
| 1 | A redacted reference value was compared before protection was decided; the reason showed whether it matched | blocking | Fixed: protection is decided before any instance is built; a protected need builds and compares nothing | `test_s1` |
| 2 | Cross-join detection over a value-constrained type depended on part order | blocking | Fixed: a second instance avoids the values the first holds; no counter is shared between scenarios | `test_s2` (six orders) |
| 3 | New. An instance that needs unifying within itself hid a real cross-join | blocking | Fixed: every instance is made consistent with itself before use; two free variables become one | `test_s3` |
| 4 | New. Clauses with different literals were taken to exclude each other without alethic uniqueness | blocking | Fixed: two atoms with different literals stay two facts; uniqueness decides | `test_s4` |
| 5 | New. A clause written twice, or with repeated fact types, gave a false surplus | blocking | Fixed: a later clause is laid over the body so far by the largest consistent match of atoms, whatever their order or spelling | `test_s5` |
| 6 | An unbound head variable in one clause passed without evaluation, and was refused only with a population | blocking | Fixed: refused in both cases unless no clause binds the part | `test_s6` |
| 7 | New. The neighbour's shared parts depended on part order | blocking | Fixed: sharing is decided over every part held at a place | `test_s7` |
| 8 | New. The population was read twice, once to admit it and once for rows | blocking | Fixed: one bounded read serves both | `test_s8` |
| 9 | A later need the model lacks crashed the check of an earlier one | blocking | Fixed: every need is read against the model before any is checked | `test_s9` |
| 10 | YAML tags whose constructors fail escaped as exceptions | blocking | Fixed: the reader refuses any document its parser cannot build | `test_s10` (eight tags) |
| 11 | The test projection renames a part by need id (deviation D7) | hardening | Deferred: U2-Q1. With another id the gate fails, it does not pass wrongly | none |
| 12 | New. Anchored and specially written integers were refused; an anchored boolean was a constant | blocking | Fixed: the reader's scalars are read by their YAML type | `test_s12` |
| 13 | A model authoring key (`defaults`) was consumed before the unknown-key check | blocking | Fixed: the needs reader does not expand model authoring keys | `test_s13` |
| 14 | New. A finite unfolding of exactly 256 atoms was refused | blocking | Fixed: the limit counts atoms; a rule that leads back to itself is found on the path | `test_s14` |
| 15 | Reference selection depended on atom order under the step limit | blocking | Fixed: most constrained atoms first; a reached limit is reported as such, not as "no row fits" | `test_s15` |
| 16 | Head role types were inferred by variable spelling across clauses | blocking | Fixed: a variable is local to its clause | `test_s16` |
| 17 | A binding constant and the same literal gave different neighbour results | blocking | No longer reproduces after the fix of 7 | `test_s17` |
| 18 | A model with includes is refused (`include:unresolved`) | completeness | Deferred: R2-Q1. Reproduced on two shipped models; the refusal is exit 3 with its reason | none |
| 19 | New. A missing population file exited 3, not 66 | blocking | Fixed by the fix of 8 | `test_s19` |
| 20 | Tests R5, R7, R15 and R17 accepted wrong outcomes | blocking | Fixed: each states its outcome. R5's literal case is `pass` by intent (a head literal is a value the instance holds); the page said `unchecked` and is corrected | the four tests |
| 21 | The size-cap test followed the module's constant | blocking | Fixed: the figure is stated in the test | `test_t6_the_size_cap_is_exact` |
| 22 | The projection test left out `where`; gate 3 accepted a pass with `also` | blocking | Fixed | `test_t1`, `test_g3` |
| 23 | The other-domain tests accepted made-up ids, duplicates and surplus rows | blocking | Fixed: exact rosters against the fixtures, whole row collections | `tests/test_oq_other_domain.py` |
| 24 | The page tests of U1 and U2 accept contradictory text | hardening | Deferred: R2-Q2 | none |

Counts: 21 blocking (all fixed), 2 hardening and 1 completeness (deferred).
Eight of the 21 (3, 4, 5, 7, 8, 12, 14, 19) were defects the repairs of round
1 introduced; two more (2, 15) were earlier defects with a new mechanism.

The reviewer confirmed: both gates give the right result, U1's product code
has no new defect, and gate 4's gold-row comparison is sound.

## Questions this round opens

| ID | Question | Owner |
|---|---|---|
| R2-Q1 | The needs check refuses a model that uses includes. Evaluate inside the model's composition context | the successor milestone's plan |
| R2-Q2 | Page tests that tolerate contradictory text (finding 24) | hardening; the successor milestone |
| R2-Q4 | A public name for the model document parser without authoring-key expansion (record 018, D16) | hardening; the successor milestone |
| R2-Q3 | Two rounds found 19 and then 21 blocking defects in one module of about 1,100 lines, eight of the second set made by the first repairs. The bytes after this round are unreviewed. The successor should decide whether the check's made-up-instance method is kept or replaced by one with a stated completeness argument | the owner, at the successor's plan |
