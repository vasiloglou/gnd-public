## Verdict

**REFUTE (1 blocking finding).** Inspected all 3,872 lines (100%) of `diff.patch` statically without execution.

## Findings

### Blocking

1. **Lazy neighbor-identity and cycle checks bypass structural validation (`src/gnd/score_facts.py:34-76,128-187`, `src/gnd/scoring.py:215,232-235`).**
   `Projection.__init__` validates only `kind` and selector arity; `domain_for(..., nested=True)` and external-key cycle checks run inside `Projection.describe` only after coverage/budget/protection gates and only for populated relations, breaching §4 ("Check all structures first") and §7 D2 (invalid inputs exit `3`, withheld exits `1`):
   - *Untested legal input A:* Clean `shop` inputs plus entities `bay` and `aisle` with mutually cyclic confirmed alethic preferred external keys (same admitted pattern as `tests/test_oq4b_scores.py:520-533`) and asserted fact `hire_in_bay(hire, bay)` covered with `[]` rows in both populations. *Wrong vs expected:* `neighbor()` never runs and `gnd score` exits `0` with all six scores `"1"`, instead of exit `3` without a grade.
   - *Untested legal input B:* The cyclic `tool` <-> `bay` setup from `tests/test_oq4b_scores.py:520-533` (`tool` in `spec.source_unit`, `hire_of_tool` populated), with `hire_has_charge` removed from `expected.population.covers` (or `redact: True`, or 257 set-parameter cases). *Wrong vs expected:* Exits `1` (`Withheld`/`EvaluationLimit`), whereas removing `hire_has_charge` from `extracted` instead exits `3`; expected exit `3` in all cases.

### Hardening

2. **Zero `needs` denominator deferred past withholding (`src/gnd/score_policy.py:54-63`, `src/gnd/scoring.py:204-208,232-250`).**
   Calling `scoring.score` with a `needs` document/reader returning `{"needs": []}`, questions declaring `"needs": []`, and a redacted fact type admits `units == 0` in `links()` and exits `1` at line `234` instead of exit `3` (or runs `checker.check` before `_ratios` fails at `src/gnd/scoring.py:132`).
3. **Stat-only root TOCTOU check (`src/gnd/scoring.py:211-220`).**
   `score()` checks `acceptance._stamp(root)` across `read("model", root)` and `Bound(root, parsed)` rather than re-verifying root bytes (unlike `src/gnd/runrecord.py:816-821`); a same-size overwrite within one timestamp tick records stale `inputs.model` instead of exit `74`.

### Completeness

None beyond regression tests for Finding 1.

## Checks

- **Checked and confirmed:** Native policies (`readiness.orm.yaml`, `scoring.orm.yaml`) and `score_policy.py` ordinal multiplicity, cell-level single-measure credit without cross-product inflation, empty-answer vs zero-value row credit, needs/questions basis, and dangling/unlinked needs; accepted-only case key resolution vs preflight type checks (`Bound.validate`, `Domain.decode`); provably empty population/source denominators preceding withholding (`Projection.subjects`); inherited external IDs (`_reference_owner`); roster/subtype membership tokens; `context_digest` and `runrecord.readiness` historical attachment post-checks; 256 MiB / 2M work / 100k row / 10k selection / 1 MiB sidecar caps; disclosure parity, CLI/skill/component updates, and absence of fitted regexes, splits, or slices.
- **Could not verify by inspection:** Unchanged base helpers outside `diff.patch` (`needs.parse_needs` empty-list handling and `needs.MAX_BYTES` vs `scoring.MAX_BYTES`, `_select_role_refs`, `structured_derivation_ids`, `acceptance._evaluate`, `canonical_json_bytes`, `parse_failures`) and live pytest/ruff/`components_index.py`/`d7.py` execution against `507ee843711a1874e13d95b96a9de3f4b17ac220` and `2e489c8e2517145f5108b4bf84692ffe1e3ab5c3`.
