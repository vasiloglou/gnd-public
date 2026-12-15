# Phase 6 Diff Review

**Verdict:** REFUTE (three blocking mismatches). Statically inspected all 3,336 lines of `diff.patch` in seven chunks; no commands were executed.

## Findings

### Blocking

1. **Case key resolution runs on raw extraction before acceptance** (`src/gnd/scoring.py`, `score`, line 231; `src/gnd/questionrules.py`, `Bound.prepare`, lines 238–288).
   - **Input:** Extend the shop model (`kind: "hire"`) with externally identified entity `Voucher` (confirmed alethic preferred external uniqueness on `(voucher_customer, voucher_code)`, confirmed alethic mandatory `voucher_due`), a question returning `Voucher`, one complete `Voucher` in both populations, and an incomplete `Voucher` in `extracted` lacking `voucher_due` with two conflicting `voucher_code` rows.
   - **Wrong vs expected:** `bound.prepare(found, ...)` resolves `Voucher` keys on raw `found` before `acceptance._evaluate` prunes the incomplete `Voucher`, exiting `3` instead of answering on `retained` and exiting `0` with all scores `"1"` (breaches T1, D2).

2. **Budget and withholding exits (`1`) preempt structural and zero-denominator exits (`3`)** (`src/gnd/questionrules.py`, `Bound.prepare`, lines 277–282; `src/gnd/scoring.py`, `score`, lines 231–236).
   - **Input A:** 257 distinct valid `owes-most` case evaluations followed by case 258 with `"parameters": {"customers": [True]}`.
   - **Wrong vs expected A:** `Bound.prepare` raises `EvaluationLimit` on case 257 before validating case 258, exiting `1` instead of `3` (breaches §4 "Check all structures first", D2).
   - **Input B:** `expected` with `facts: {}` (zero `source_units` denominator) paired with `extracted` omitting `hire_has_charge` from `population.covers` (or `redact: true` on the model).
   - **Wrong vs expected B:** `score` raises `Withheld` (exit `1`) before rejecting `expected`'s zero denominator with exit `3` (breaches D2).

3. **Subtypes inheriting external identification fail neighbor/question binding** (`src/gnd/question_values.py`, `domain_for`, lines 147–177).
   - **Input:** Add `SpecialTool` (`subtype_of: ["tool"]`, `inherits_reference: True`) to the external-key `Tool` model (`reference: {"mode": "external"}`) and asserted fact `hire_special_tool(hire, special_tool)` with one valid row in `expected` and `extracted`.
   - **Wrong vs expected:** `index.primitive("special_tool", variant="strict")` is `None`, and `domain_for` requires `obj == player` (`"tool" != "special_tool"`), raising `RulesError` (exit `3`) instead of resolving `Tool`'s external key and exiting `0` with `"1"`.

### Hardening

4. **Subtype roster membership is omitted from descriptions** (`src/gnd/score_facts.py`, `Projection.describe`, lines 110–113).
   - **Input:** `Hire` model with subtypes `Lease` and `CasualHire`; factless `H-6` is in `instances.lease` in `expected` but `instances.casual_hire` in `extracted`.
   - **Wrong vs expected:** Both yield `frozenset()`, matching `H-6` across subtypes (`"1"` instead of `"0"`).

### Completeness

5. **Untested paths** (`tests/test_oq4b_scores.py`): Cyclic external keys (`src/gnd/score_facts.py`, line 90) and `readiness --scores` refusal when only an include or reference snapshot (`inputs.context`) changes.

## Checks

- **Checked and confirmed:** All 3,336 diff lines; native policies (`scoring.orm.yaml`, `readiness.orm.yaml`); exact `Fraction` ratios; multiset ordinal matching; cell vs line pooling; SHA-256 input/answer/context digests; `historical` readiness attachment invariance; disclosure registration and constant refusal messages; 1 MiB, 256 MiB, 2M-op, 100k-row, and 10k-selection ceilings; structured readers (no regexes, splits, or slices); 596 net runtime lines.
- **Not verifiable by inspection:** `diff.patch` SHA-256; commits `2e489c8e...` and `507ee843...`; unchanged helpers outside the diff (`_select_role_refs`, `structured_derivation_ids`, `_model_digest`, `needs.parse_needs`, `runrecord.run_command`); pytest, ruff, index, and `d7.py` execution.
