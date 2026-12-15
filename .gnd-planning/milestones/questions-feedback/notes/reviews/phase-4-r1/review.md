# Phase 4 Diff Review · Question Rules and Cases

## Verdict

**REFUTED (Blocking findings present).**

Two blocking defects in `src/gnd/question_values.py` and `src/gnd/questionrules.py` breach Spec §3 T2, T3, T5, §6, and §7 D1 on legal inputs:
1. Valid wrong answers and genuinely empty lookups involving composite external keys abort the entire run with exit `3` (`EXIT_ILL_FORMED`) instead of producing a report with `fail` (exit `1`) or empty `pass` (exit `0`).
2. Set-evaluation batching deduplicates batches by canonical scalar token while injecting only the first case's raw wire spelling when the scalar is absent from asserted base facts, making case outcomes and reported evidence depend on case ordering.

Two hardening issues and one completeness/ceiling-coupling item are also identified below.

---

## Numbered Findings

### Blocking

1. **Unpopulated external keys in `expect` and scalar `parameters` exit `3` (malformed input) instead of `1` (`fail`) or `0` (`pass`)**
   - **Location**: `src/gnd/question_values.py` lines 62–68 (`Domain.supplied`); called from `src/gnd/questionrules.py` lines 212 and 219 (`Bound._prepare`).
   - **Obligation breached**: Spec §3 T3 (*"Distinguish malformed input (3) from a valid wrong answer (1). Resolve external references by full keys where applicable."*), §3 T5 (*"unavailable versus genuinely empty"*), and §6 (*"Fail, unavailable, protected, untested or inexpressible prevent success (1). Invalid, missing and I/O errors exit 3, 66 and 74."*).
   - **Analysis**: `Bound._prepare` uses only the canonical component token tuple `supplied(value, path)[0]` for scalar `parameters` (line 212) and `expect` cells (line 219); no population surrogate is injected for either. However, `Domain.supplied` raises `RulesError(path, "unresolved external key")` whenever `self.status` is `None` (the identifying fact types are covered and unprotected) and `key not in self.by_key`. Any case whose expected row claims a well-typed external key not present in the population — or whose scalar parameter queries an external key on a genuinely empty covered population, or on a `q.protected` question whose entity key facts are public — aborts all cases with exit `3` and no report.
   - **Legal untested input**:
     - Model: `Company` (`String`), `Label` (`String`), entity `Unit` with a confirmed alethic preferred external uniqueness constraint over `unit_of_company(unit, company)` and `unit_has_label(unit, label)`, asserted `unit_is_active(unit)`, and rules declaring `Q1` (`answer: "reported"`) projecting `unit` from a temporary derived rule over `unit_is_active`.
     - Population: `covers: ["unit_of_company", "unit_has_label", "unit_is_active"]`, containing `u1` with `company: "ACME"`, `label: "North"`, and `unit_is_active(u1)`.
     - Cases: `[{"id": "wrong_unit", "question": "Q1", "parameters": {}, "expect": [{"unit": {"unit_of_company": {"company": "ACME"}, "unit_has_label": {"label": "South"}}}]}]`.
   - **Wrong outcome**: `Domain.supplied` raises `RulesError("$.cases[0]", "unresolved external key")`; `gnd rules check` prints `ERROR: rules or cases refused: $.cases[0]: unresolved external key` to stderr, emits no report, and exits `3`. (Similarly, querying a parameterized `Q2` for `("ACME", "North")` with `expect: []` on a genuinely empty covered population exits `3` instead of `0`.)
   - **Expected outcome**: JSON report emitted with case `wrong_unit` having `outcome: "fail"`, `rows: [{"unit": {"unit_of_company": {"company": "ACME"}, "unit_has_label": {"label": "North"}}}]`, `missing: 1`, `surplus: 1`, and exit `1` (and `outcome: "pass"`, `rows: []`, exit `0` for the genuinely empty covered lookup).

2. **Set batching keys on canonical tokens while caching the first case's unindexed wire spelling, causing case-order-dependent failures and evidence**
   - **Location**: `src/gnd/questionrules.py` lines 206–209 (`Bound._prepare`), lines 247–263 (`Bound.answer`), and `src/gnd/question_values.py` lines 70–86 (`Domain.index_members`, `Domain.member`).
   - **Obligation breached**: Spec §3 T2 (*"Test changed subsets, ties, empty sets, repeated sets, reordering, shared set facts and unrelated cases in both directions."*), §3 T3 (*"equivalent decimal and zoned time"*), and §7 D1 (*"independent cases"*).
   - **Analysis**: `Bound.answer` (lines 249–256) populates `domains[player].by_key` only from unprotected **asserted** facts. Any `Decimal` or `DateTime` value absent from asserted base facts (such as a value produced only by a derived fact type, or echoed from a set fact) is not in `by_key`, so `Domain.member` returns `(canonical_token, raw_case_wire)`. `_prepare` keys `group[fact_type]` solely on `frozenset(members)` (the canonical tokens), while `sets[fact_type]` keeps `members.values()` (the first case's raw wire strings). `groups.setdefault(key, _Batch(sets))` then reuses the first case's wire strings for every later case with an equivalent canonical set. Because ordinary checker joins match by `identity_key` (which distinguishes `"2026-03-02T00:00:00Z"` from `"2026-03-02T01:00:00+01:00"` and `"42.50"` from `"42.5"`, as `index_members` line 74 guards against for asserted facts), swapping the order of two cases changes evaluation results and emitted `rows`.
   - **Legal untested input**:
     - Model and rules: Value type `Instant` (`DateTime`); temporary asserted unary set fact `candidate_time(at: Instant)`; temporary derived helper `cutoff_time(at: Instant)` whose `head` binds constant `"2026-03-02T00:00:00Z"` over an asserted anchor fact; temporary derived result `matched_cutoff(at: Instant)` (`answer: "computed"`) joining `candidate_time(at)` with `cutoff_time(at)` (with `sets: {"times": {"fact_type": "candidate_time", "role": "at"}}`). Population covers the anchor fact and contains no `Instant` rows.
     - Cases:
       - `c_utc`: `question` -> `Q1`, `parameters: {"times": ["2026-03-02T00:00:00Z"]}`, `expect: [{"at": "2026-03-02T00:00:00Z"}]`.
       - `c_offset`: `question` -> `Q1`, `parameters: {"times": ["2026-03-02T01:00:00+01:00"]}`, `expect: [{"at": "2026-03-02T00:00:00Z"}]`.
   - **Wrong outcome**: In order `[c_utc, c_offset]`, both cases pass and `gnd rules check` exits `0`. Reordered to `[c_offset, c_utc]`, `groups.setdefault` injects `"2026-03-02T01:00:00+01:00"` for both cases, failing the `identity_key` join against `"2026-03-02T00:00:00Z"`; **both `c_offset` and `c_utc` return `rows: []` (`fail`) and `gnd rules check` exits `1`**. (Even on a `reported` rule projecting `candidate_time(at)` directly, `c_utc`'s emitted `rows` changes to `[{"at": "2026-03-02T01:00:00+01:00"}]` when placed after `c_offset`.)
   - **Expected outcome**: Case evaluation and reported `rows` are invariant under case reordering (`[c_utc, c_offset]` and `[c_offset, c_utc]` produce identical per-case outcomes and exit codes).

---

### Hardening

3. **Eager `Domain.resolve` aborts the entire run (exit `3`) when an unrelated or untested composite-key surrogate has partial key facts**
   - **Location**: `src/gnd/question_values.py` lines 95–125 (`Domain.resolve`) and `src/gnd/questionrules.py` lines 243–244 (`Bound.answer`).
   - **Analysis**: In ORM, an external uniqueness constraint without mandatory role constraints on every key fact type permits a Band-0 population where an instance `"u_partial"` appears in one key fact (`unit_of_company("u_partial", "ACME")`) and not the second (`unit_has_label`). If an orphan surrogate appears in *zero* key facts, `Domain.resolve` ignores it and only fails in `Domain.produced` if a result row actually outputs it. If `"u_partial"` appears in *one* of two key facts, `Domain.resolve` eagerly raises `RulesError("identity", "incomplete external key")` (exit `3`) for the whole run — even when `"u_partial"` is never queried or returned, or when the question referencing `Unit` has zero cases (`without_a_case`) and all tested questions only touch `Customer`.
   - **Legal untested input**: Valid model with `Customer(id: String)` (`Q1`, 1 passing case) and `Unit` (`Q2`, 0 cases, external key over `unit_of_company` and `unit_has_label`, no m