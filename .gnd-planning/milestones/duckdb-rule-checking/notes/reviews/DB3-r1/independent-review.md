The recorded comparisons hold up for the bound cases: the replay reproduces `results.json` exactly, and the truncation bit is correct at every cap I tried. The gap is the unbound-binding claim, which is only shown for DuckDB and covers less than the replay output suggests. All five files match the SHA-256 values in the brief, and HEAD is `7c21c872e32e`.

## 1. Findings

**F1: `evidence/DB3/replay.py:55-58`. The unbound case has no native comparison, and only one of the two rows it affects is checked.**
The spec says to "compare empty bindings with unbound and invalid input". When `facts.listed` is removed, the replay checks only that the projection digest changed and that `verdicts[-1].reason_code == "uncovered-fact"`. It never runs `api.check` on the matching population. I ran both on the fixture with `listed` left out of `covers`:
- DuckDB returned `[fail, unchecked(uncovered-fact), unchecked(uncovered-fact)]`.
- Native returned `[fail, fail [11], fail [[7]]]`.
- Native returns the same verdicts whether `listed` is missing from `covers`, present as `[]`, or covered and empty.

What a reader would see:
- **The two engines disagree on this case, and nothing records it.** The native checker treats an uncovered fact type the same as a covered empty one. Only the DuckDB side tells the two apart. That may be the intended DuckDB-only behaviour, but the evidence presents it as part of a native comparison it never ran.
- **The mandatory row also goes unchecked, and nothing records that.** Removing the `listed` binding turns `fact_types[pair].constraints[1]` into `unchecked`, not just the subset. The replay asserts only the last row and records neither.
- **`direct_case` hard-codes `covers: ["pair","listed"]`** (line 27), so it cannot express the uncovered case at all.
- **The `refusals` list is a literal** (line 97). It mixes the `uncovered-fact` reason code in with three error codes, and it records no observed rows.

To reproduce: run the fixture with `del bindings["facts"]["listed"]` through `api.check_duckdb`, then run `api.check` on a population with `covers: ["pair"]` and no `listed` facts.

**F2: `replay.py:55-57` and `results.json`. The identity claim for the unbound case is asserted only in part and is not recorded.**
For "changed file and projection identities independently", the file-changed direction is visible in `results.json`: the snapshot digest differs while the projection stays the same. But the replay asserts neither. For the projection-changed direction, it asserts the projection differs but not that the snapshot stays the same, and the unbound result's digests and exit code are missing from the transcript. When I ran it, the snapshot was equal to the file's hash and the projection differed, so the behaviour is correct. The gap is in the evidence only.

**F3 (style, no observable consequence): `replay.py:37-41`. The witness normalization fits the fixture's shape.**
It turns a dict witness into `[value["key"], value["label"]]`. A uniqueness constraint on any fact type without exactly those role names would raise `KeyError`. This is evidence-only code and passes on the committed fixture, so I'm labelling it style. Separately, witnesses are compared with `Counter`, which ignores order. That is fine for multiset equality, but it shows nothing about order; only the parity test compares exact lists.

## 2. What I checked and found true

- **Replay:** `.venv/bin/python replay.py /private/tmp/gnd-six-native-duckdb/bin/python` took 5.9 s. Its output is JSON-equal to `results.json`, with no differing keys.
- **Parity test:** `tests/test_duckdb_backend_parity.py` passes.
- **Truncation (`duckdb_check.py:159-160`):** the rule is `truncated = count > limit`, and examples are taken with `ORDER BY ALL LIMIT`, so the first example is stable. I tried caps the fixtures lack:

  | Cap | Examples returned | Truncated |
  |---|---|---|
  | 2 | `[7,a],[7,a]` | true |
  | 3 (equal to the count) | all three | false |
  | 4 | all three | false |

  The count was 3 each time. Duplicates are kept in uniqueness witnesses.
- **Compound subset matcher, with inputs the fixtures lack:**
  - Superset fact type declared with its roles reversed and table columns `(v, k)`: native and DuckDB agree, `fail [[7,"a"]]`.
  - Superset role sequence reversed, `(label, key)` against `(key, label)`: both refuse with exit 3 (`invalid-input`), which is consistent.
- **Guarded rule:** all five snapshots match between native, generated PyRel 1.30.1 / DuckDB 2.0.1 and the exit codes. Violation witnesses are exactly `{"$i":"A"}`, so the locally bound `$r` is absent.
- **Versions:** the transcript records direct DuckDB 1.5.5.
- **Refusals:** the NULL, missing-table and incomplete-projection refusals behave as the replay asserts.

## 3. What I could not check

- I didn't check read-only holding during the replay itself. It doesn't compare the file's hash before and after a check; that is shown only in the existing `test_duckdb_bindings.py::test_live_rules_and_witness_limits`, which I read but did not re-run.
- I didn't read `FINDINGS.md` or `independent-review.md`, so as not to anchor on them.
- I didn't test hosted or cross-engine fragments, which are out of scope.

VERDICT: CHANGES_REQUESTED
