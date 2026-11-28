All 16 files match the SHA-256 values in the brief, so I reviewed the bytes it names. I found one real semantic bug (F1): DuckDB columns that compare text case-insensitively get through the type check, so the adapter can report a subset rule as passing when native GND fails it.

## 1. Findings

**F1: columns with a collation are accepted, so results differ from native GND.** `src/gnd/duckdb_check.py:66`
- **What's wrong:** `_projection` checks only `information_schema.columns.data_type`. DuckDB reports a column declared `VARCHAR COLLATE NOCASE` as plain `VARCHAR`, so it passes the check. The uniqueness check (`PARTITION BY`) and the subset and mandatory checks (`EXCEPT` / `UNION`) then compare values under that column's collation. Native GND compares strings exactly.
- **What someone would see:**
  - A subset violation is missed: the rule reports `pass` where native reports `fail`.
  - Uniqueness reports a `fail` that native does not report.
- **How to reproduce:** one String value type. Fact `tag` has a uniqueness rule and is bound to `t(l VARCHAR COLLATE NOCASE)` holding `'A'` and `'a'`. Fact `ok` is bound to `o(l VARCHAR)` holding `'a'`. The subset rule is tag ⊆ ok.
  - Native `api.check`: exit 1, uniqueness `pass`, subset `fail`.
  - `api.check_duckdb`: exit 1, uniqueness `fail` (count 2, examples `[['A'], ['a']]`), subset `pass` (count 0).
  - If the subset rule were the model's only constraint, the run would exit 0 instead of 1.
- **Why it's in scope:** this is the standing "fitted to its examples" check. The type check covers the fixtures' plain types but not the whole input class of legal DuckDB VARCHAR columns.
- **Fix direction:** either refuse any column that has a non-default collation, or compare with an explicit binary collation (`COLLATE binary`) in the projection.

**F2: a model with no constraints exits 4; native exits 0.** `src/gnd/duckdb_check.py:219`
- `... else 4 if undecided or not rows else ...` sends an empty verdict list to 4.
- The native `band()` in `checker/_reports.py:144` returns 0 for the same model.
- **Reproduce:** a valid model with no constraints and one bound fact. Native returns `(0, [])`; DuckDB returns `(4, None, [])`.
- The spec asks for "the ordinary modality and outcome order". The tests do not pin this down; if 4 is intended, it should be documented.

**F3: the disclosure registry row doesn't describe what `check_duckdb` does (documentation only, errs on the safe side).** `src/gnd/disclosure.py:121`, `docs/reference/disclosure.md:211`
- `api:check_duckdb` is registered under the "declared" convention: declared roles shown under `internal`, redacted under `customer`.
- What it actually does:
  - Under `internal`, if any role in the model is restricted, it drops counts and examples for every rule, including unrestricted facts. Native redacts only the restricted role: `tag` gets a marker, `ok` still shows `[{'v':2},{'v':2}]`.
  - Under `customer`, it drops counts as well as values.
  - It takes no `unredacted` parameter.
- Nothing leaks. `python-api.md` describes the real behaviour correctly; only the registry and table row are wrong.

## 2. Checked and found true

**Agreement with native `api.check`.** I ran both on the same data:
- **Mandatory:**
  - Roster plus other facts as the universe: offending values `[2,3,4]`, count 3, matches.
  - Empty fact with a non-empty roster: `vacuous`, as native.
  - Both empty: `vacuous`.
- **Uniqueness:**
  - Physical duplicates: count 3 matches native's three `offending_facts`.
  - A key spanning every role with a duplicate row: count 2 matches.
- **Subset:**
  - Empty subset side: `pass`. Empty superset side: `fail`. Both empty: `vacuous`.
  - Duplicate missing keys are deduplicated: count 2 for `{5,5,6}`, matching native.
- **Other cases that agree:**
  - A deontic rule gives `warning` and the band is unchanged.
  - Disjunctive mandatory is `unchecked` with `unsupported-constraint` (exit 4); that is an honest gap.
  - Columns of different integer widths (TINYINT vs HUGEINT) compare correctly.
  - BOOLEAN works.
  - Composed vs decomposed Unicode (é vs e + accent) differ, as native.

**Inspection of the code:**
- Every constraint has a modality and a type, as the meta-schema requires, so the `constraint[...]` lookups can't fail on a valid model.
- Role, primitive and constraint lookups all go through `ModelIndex`.
- Identifiers are quoted correctly (doubled quotes, NUL refused), and the catalog lookup is parameterized.
- `(A UNION B) EXCEPT C` groups as intended; the native comparison confirms it.
- Witnesses come out in role order under `ORDER BY ALL`, and `truncated = count > limit`.

**Standing check (code fitted to its examples):**
- The new code has no regular expressions and no string splits over structured text.
- `_identifier` quoting: correct for the fixture's `a"b` and `Pair.data`, and no breaking input was found.
- The `.wal` name derivation matches DuckDB's naming.
- The `_TYPES` data-type match is the matcher that breaks; F1 gives the input.

**Tests:** `test_duckdb_bindings.py`, `test_public_api.py`, `test_v61_phase2_api.py` and `test_disclosure_docs.py`: 42 passed.

## 3. Not checked
- No attack simulation, per the brief.
- The `query-successor.json` counts (8475/10528) were not recomputed independently; I relied on `pyrel_application_successors` consuming the file.
- Whether DuckDB's session-level `default_collation` can be persisted in a database file. If it can, F1 applies more widely.
- Deadline and memory-limit behaviour under load.

I wrote throwaway fixture scripts and temporary databases to `/private/tmp/db2rev`, outside the repository. Nothing in the worktree was changed. A short copy of this review is in the plan file at `~/.claude/plans/review-brief-a-purring-lemon.md`.

VERDICT: CHANGES_REQUESTED
