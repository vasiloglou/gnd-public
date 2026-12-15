# Entry round before unit U3: the needs module, third review

Reviewer: Codex (`codex exec`, high effort, read-only sandbox), one round,
brief `BRIEF.md`, patch `diff.patch`, output `review.md` (verdict
CHANGES_REQUESTED, 24 findings). The reviewer could not run `uv` in its
sandbox and ran the code in-process; it edited nothing.

Classes: **blocking** (a wrong result, a disclosure or a crash; fixed here
with a test that failed first), **hardening** (a wrong or order-dependent
result in a corner the regression case and the other-domain models do not
reach; deferred), **completeness** (a test that could be stronger;
deferred). "Reproduced" means a test in `tests/test_oq2a_needs_check.py`
failed on the reviewed bytes and passes now. A deferred finding was not
reproduced here: it stands on the reviewer's reproduction.

| # | Finding | Class | Disposition |
|---|---|---|---|
| 1 | A protected need shows through a public neighbour | blocking | Fixed. A protected need is no other need's neighbour. Test `test_e1` (both disclosure modes, with and without a population; no fresh value and no reference fitting for the protected role) |
| 2 | A value of another type uses up an allowed value | blocking | Fixed. Values are taken per object type. Test `test_e2` |
| 3 | Clause matching is not symmetric | blocking | Fixed. Clauses fit together by unification in both directions. Test `test_e3` (both clause orders) |
| 4 | Different literals detach the common subject | blocking | Fixed. Clauses share the need's parameters and entity parts before they are laid over each other. Test `test_e4` |
| 5 | A neighbour that alethic uniqueness rules out is still judged | blocking | Fixed. The neighbour path now respects the chase result, as the other two paths did. Test `test_e5` |
| 6 | An inline literal and a binding constant give different neighbour results | hardening | Deferred (E-Q1) |
| 7 | A repeated fact type makes the neighbour and clause results depend on atom order | hardening | Deferred (E-Q1). The clause half is narrower after 3 and 4; ties among equally large fits are still taken in order |
| 8 | A clause that returns nothing is hidden by another clause | blocking | Fixed. Each clause of several is evaluated alone on its own instance. Test `test_e8` (`where` and `negate`) |
| 9 | A computed part passes when another atom binds its variable | blocking | Fixed. Unfolding records the variables an aggregate fills. Test `test_e9` |
| 10 | `!!omap x` and `!!set x` raise in the reader | blocking | Fixed. The reader's boundary includes that failure. Test `test_e10` |
| 11 | A malformed or oversized population raises | blocking | Fixed. The one read stays; its failures are a refused population (exit 3); a missing file is still exit 66. Tests `test_e11` |
| 12 | A huge integer and a lone surrogate crash later steps | blocking | Fixed. An integer is at most 256 bits and a text is one UTF-8 can write. Test `test_e12` |
| 13 | Reference fitting depends on variable spelling | blocking | Fixed. The next atom is chosen by what is valued so far, never by a name. Test `test_e13` |
| 14 | Unfolding loses some head bindings and can capture a caller's variable | hardening | Deferred (E-Q2) |
| 15 | Head type inference depends on clause order | blocking | Fixed. Every clause has its say; without one widest type the binding is refused and `head_types` is asked for. Test `test_e15` (six orders) |
| 16 | No made-up value for Rational, Float, Number, Duration | hardening | Deferred (was U2-Q4, now E-Q3). Such a need is `unchecked`, never a false pass |
| 17 | `!!str many` is refused | hardening | Deferred (E-Q4). A refusal, not a wrong result |
| 18 | The S1 test does not show that protected values are never compared | completeness | Met in part by `test_e1`, which watches value construction and reference fitting. S1 itself is unchanged |
| 19 | S5 and S17 accept equal but wrong outcomes | completeness | Deferred (E-Q5) |
| 20 | S8 and S9 do not establish what their names say | completeness | Deferred (E-Q5) |
| 21 | S14 accepts a truncated unfolding | completeness | Deferred (E-Q5) |
| 22 | R5, R7, R15, R17 accept contradictory evidence | completeness | Deferred (E-Q5) |
| 23 | T1 can lose question-constant semantics | completeness | Deferred (E-Q5) |
| 24 | The other-domain tests accept invalid report evidence | completeness | Deferred (E-Q5) |

Twelve of seventeen product findings are fixed, each with a test that failed
on the reviewed bytes (19 new test cases failed, 5 passed before the fix: the
passing ones are counterparts that guard behaviour to keep). Both gates of
unit U2 still give the ledger's outcomes after the repair.

No fitting to the regression case: every new test but `test_e1` and
`test_e13` uses the made-up lending model; those two need a reference
population and use the case's repaired model with made-up needs.

The repaired bytes have had no review. Amendment 5 allows no fourth round
over this module unless the owner asks.
