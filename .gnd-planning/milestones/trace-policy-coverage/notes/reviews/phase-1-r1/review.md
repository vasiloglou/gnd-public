# Phase 1 diff review, round 1 (recovered)

Reviewer: `gemini-4-neon-high` through the AGY CLI, one read-only round on December 21, 2026, over `84b0fa5e..d82e0cac`.
One reviewer is one reviewer. This is not a panel.

The review ran before this session and was never committed. Its working folder is gone. The text below was recovered on
December 23, 2026 from two excerpts printed in the local driver log and edited only to remove local file links.
The log had cut the text at the two places marked `[… lost in the log …]`. The rest is verbatim.

---

### Verdict on C1

**No Blocker refutes C1 on the committed Phase 1 data itself**, subject to the parent verifying the concatenated freeze SHA-256 (`2edeec169c9fe9b453deab867dbdb245d8e8a2a2ae49c81853972576226c7bd8`) via `test_freeze` on `beast-3`. However, **three reproducible Medium gaps in the submitted tests** (including two standing-check violations) and **one Low schema/doc mismatch** allow broken inventories, disagreeing/renamed blind-reader files, and post-replay edits to `policy-map.md` to pass silently.

---

### Reconciliation Summary

- **98 formulas ([formulas.tsv] vs `c2.txt`):** Exact match — Airline `A01`–`A24` (24: pp. 26–28, excluding the illustrative value-flow refund example), Retail `R01`–`R33` (33: pp. 28–29), Toolathlon `T01`–`T41` (41: pp. 29–30). Every printed ordinal, page, and formula summary reconciles.
- **Normative policy spans ([clauses.tsv] vs `policy.md`):** Exact line-by-line match for all 128 clauses across lines 3–163 (31 `definition` rows; `4` covered, `36` partial, `66` unsupported, `22` unobservable — matching [policy-map.md]). Omitted lines are headings, subheaders, and bare schema field lists (lines 17–23, 30–33, 46–55).
- **Many-to-many mapping:** 19 Airline formulas (`A01`–`A07`, `A09`, `A12`–`A22`) are linked from `clauses.tsv`; the 5 unlinked Airline formulas (`A08`, `A10`, `A11`, `A23`, `A24`) are explicitly justified in [policy-map.md].
- **Duplicate ordinal / missing span when totals match:** `check_inventory` ([test_trace_policy_inventory.py]) enforces `len(formulas) == len(pages)` with `{row["id"]: int(row["page"]) for row in formulas} == pages` and `len(clauses) == len(spans) == 128` with `{row["id"]: int(row["line"]) for row in clauses} == spans`. By pigeonhole principle, any duplicate ID or missing span at fixed totals drops a key from the dict and raises `AssertionError`. (It does *not*, however, catch duplicate [… lost in the log …]

---

### Reproducible Findings

#### 1. `check_inventory` accepts broken clause-to-formula disposition mappings and within-row duplicate links
- **Severity:** Medium
- **File:** [test_trace_policy_inventory.py]
- **Unseen legal input (focused example for `beast-3`):**
  ```python
  import copy
  from tests.test_trace_policy_inventory import check_inventory, rows

  formulas = rows("formulas.tsv")
  clauses = copy.deepcopy(rows("clauses.tsv"))
  by_id = {row["id"]: row for row in clauses}
  # Move A13 off a "covered" clause onto an "unsupported" clause, leaving totals & link set identical.
  by_id["L074a"]["formulas"] = "-"        # disposition == "covered"
  by_id["L003a"]["formulas"] = "A13,A13"  # disposition == "unsupported", plus duplicate link
  check_inventory(formulas, clauses)
  ```
- **Wrong result:** Returns `None` (passes), because `check_inventory` only checks the flat set union `links` across all rows and never checks `disposition`, `modality`, per-row link presence/uniqueness, or non-empty `clause`/`observation`/`shape`/`encoding`/`loss`.
- **Expected result:** Raises `AssertionError` because a `covered` clause lacks any formula link, an `unsupported` clause carries a link, and `"A13,A13"` duplicates an ordinal.
- **Smallest correction:** In `check_inventory`, assert per row that `disposition in {"covered", "partial", "unsupported", "unobservable"}`, `modality in {"must", "must_not", "should", "should_not", "may", "definition"}`, `(row["disposition"] in {"covered", "partial"}) == (row["formulas"] != "-")`, no duplicate IDs in `row["formulas"].split(",")`, and required text columns are non-empty.

#### 2. Standing check: `test_blind_cases` branches on a literal filename and leaves cross-reader agreement and half the label tuple unchecked
- **Severity:** Medium
- **File:** [test_trace_policy_inventory.py] (specifically line 94 and lines 80–95)
- **Unseen legal inputs:**
  1. Copy [reader-a.json] verbatim to a third legal blind-reader file `reader-c.json` and call `test_blind_cases("reader-c.json")`.
     - **Wrong result:** Crashes with `KeyError: 'cabin_at_booking'` because line 94 hardcodes `original = "cabin_at_original_booking_or_request" if reader == "reader-a.json" else "cabin_at_booking"`.
     - **Expected result:** Passes on any valid reader file following the same schema regardless of filename.
  2. Mutate `reader-b.json` so `H08["transfer"] = "required"` and `H04["witness"] = "absent"` (creating a disagreement with `reader-a.json` and `policy-map.md`).
     - **Wrong result:** `test_blind_cases` passes for both readers because `transfer` is unchecked on `H01`–`H08`/`H10`, `witness`/`eligibility` are unchecked on `H02`/`H04`/`H08`/`H09`/`H10`, and `reader-a.json` is never compared against `reader-b.json`.
     - **Expected result:** Raises `AssertionError`.
- **Smallest correction:** Remove the filename branch on line 94 (assert `len(readings) == 2`, `"cabin_at_cancellation" in readings`, and verify the single remaining original-cabin branch denies cancellation without requiring transfer), assert all 4 label fields `(witness, eligibility, cancellation, transfer)` for `H01`–`H [… lost in the log …]  because `policy-map.md` is neither hashed nor parsed beyond `.count(digest) == 1`.
- **Expected result:** Fails whenever any `observed` field in the Phase 1 ledger is not `"pending"` or any ledger row disagrees with the frozen histories and blind labels.
- **Smallest correction:** Parse the fenced `csv` block in `policy-map.md` with `csv.DictReader` inside `test_freeze()` (or a companion test) and assert `observed == "pending"` for all 10 cases, `policy_witness`/`cancellation`/`transfer` match the frozen readers, and the freeze digest appears on the `SHA-256` line.

#### 4. `policy-map.md` claims `revision` identifies rows in `clauses.tsv`, but `clauses.tsv` has no `revision` column
- **Severity:** Low
- **File:** [policy-map.md] and [clauses.tsv]
- **Example:** `policy-map.md` line 15 says `"In clauses.tsv, revision, source line and ID identify each clause"` (echoing [phase-1-spec.md]: `"Key policy entries by revision and span"`), but `clauses.tsv`'s header is `id\tline\tclause\tmodality\tdisposition\tformulas\treason`; the commit `63fa3b383c8a13d1124f055dc51f052ec7ef7ab4` appears only in `policy-map.md` outside the 5-file freeze digest.
- **Wrong result:** A reader keying `clauses.tsv` rows by `(row["revision"], row["id"])` hits `KeyError: 'revision'`.
- **Smallest correction:** Either add a `revision` column (`63fa3b383c8a13d1124f055dc51f052ec7ef7ab4`) to `clauses.tsv` and update the freeze SHA-256, or reword `policy-map.md` line 15 to state that `policy-map.md` pins the revision while `clauses.tsv` keys each row by `id` and `line`.

---

### Standing Check: Matchers & Readers Checked

| Matcher / Reader | Location | Unseen Input Tried | Outcome |
|---|---|---|---|
| `csv.DictReader(..., delimiter="\t")` | [test_trace_policy_inventory.py] | Standard TSV rows | Clean (uses stdlib CSV reader) |
| `{row["id"]: int(row["page"/"line"]) ...}` + `len(...)` | [test_trace_policy_inventory.py] | Duplicate `A01` / missing `A02` (len 98); duplicate `L003a` / missing `L005a` (len 128) | Clean (raises `AssertionError`) |
| `row["formulas"].split(",")` into set `links` | [test_trace_policy_inventory.py] | `L074a` (`covered`) -> `"-"`, `L003a` (`unsupported`) -> `"A13,A13"`; also `"A01, A02"` (spaced) | **Finding 1** (first passes wrongly; spaced `"A01, A02"` fails strict equality — style note) |
| `policy-map.md.read_text().count(digest) == 1` | [test_trace_policy_inventory.py] | Mutated `policy-map.md` with `observed=allow` and flipped `strict_witness` | **Finding 3** (passes wrongly) |
| `json.loads(...)` | [test_trace_policy_inventory.py] | Standard JSON objects | Clean (uses stdlib JSON parser) |
| `if reader == "reader-a.json" else "cabin_at_booking"` | [test_trace_policy_inventory.py] | Copy of `reader-a.json` named `reader-c.json` | **Finding 2** (`KeyError: 'cabin_at_booking'`) |
