### Audit Tokens (in order)

1. `p4-01.txt`: `READ-041b27c8cc`
2. `p4-02.txt`: `READ-bd25021da8`
3. `p4-03.txt`: `READ-9a52b9e82d`
4. `p4-04.txt`: `READ-ca30af4efb`
5. `p4-05.txt`: `READ-3106c53408`
6. `p4-06.txt`: `READ-d2793d0533`
7. `p4-07.txt`: `READ-fabb8f38f1`
8. `p4-08.txt`: `READ-6cf8f13203`
9. `p4-09.txt`: `READ-2465caef3a`
10. `p4-10.txt`: `READ-b96709129c`
11. `p4-11.txt`: `READ-ab897cca7b`
12. `p4-12.txt`: `READ-e287e346d8`
13. `p4-13.txt`: `READ-466e27b89d`
14. `p4-14.txt`: `READ-cef20a3b17`
15. `p4-15.txt`: `READ-bdd4b45dd6`
16. `p4-16.txt`: `READ-67039cd977`
17. `wide-01.txt`: `READ-bf08cd9351`
18. `p5-01.txt`: `READ-f90b4df78d`
19. `p6-01.txt`: `READ-da7dcfa89d`
20. `context-01.txt`: `READ-7bd66f2a2f`

---

### Verdicts

- **Phase 4 (`42707b10`..`b4ae3cc5`, assessed with `context-01.txt`)**: **APPROVE** (zero blocking defects).
- **Phase 5 repair (to `2e489c8e`)**: **APPROVE** (zero blocking defects).
- **Phase 6 repair (to `5f93955e`)**: **APPROVE** (zero blocking defects).

---

### Findings by Category

#### Blocking
None across Phase 4, the Phase 5 repair, or the Phase 6 repair.

#### Hardening
1. **Nested `Decimal`/`Rational` normalization inside `CompositePrimitive` set parameters**
   - *Location*: `src/gnd/question_values.py`, `Domain.members` (`if self.primitive in exact_numbers.KINDS:`).
   - *Unseen legal input*: A model with a structured value type (`CompositePrimitive`, e.g., `components: {tag: String, amount: Decimal}`), a question rule taking a `sets` list over that type without matching population instances, and 257 cases passing trailing-zero equivalents `[{"tag": "A", "amount": "12.5" + "0" * n}]` (`0 <= n < 257`).
   - *Actual outcome*: `self.primitive` is a `CompositePrimitive` rather than `"Decimal"`, so component-level exact-number normalization is skipped before `canonical_json_bytes(wire)`; each spelling forms a separate batch and case 257 fails with exit 3 (`more than 256 distinct evaluations`), unlike top-level `Decimal` which collapses all 257 into 1 evaluation.
   - *Expected outcome*: Recursively normalize `exact_numbers.KINDS` fields inside `CompositePrimitive` wires before computing `spelling`, matching `rules-format.md` ("after population number normalization") and top-level `Decimal`/`Rational` batching.
2. **Poison-sentinel guard in `Domain.index_members`**
   - *Location*: `src/gnd/question_values.py`, `Domain.index_members` (`previous = self.by_key.setdefault(token, wire); if identity_key(previous) != identity_key(wire): self.by_key[token] = None`).
   - *Observation*: When three or more distinct wire representations of one typed value (e.g., three timezones of the same `DateTime` instant) exist in unprotected asserted facts or rosters, the second sets `self.by_key[token] = None` and the third passes `previous = None` into `identity_key(previous)`. Guarding with `if previous is not None and identity_key(previous) != identity_key(wire):` avoids relying on `identity_key` accepting the internal `None` sentinel.
3. **Case-insensitive `.json` suffix check in `TemporaryDeclarations`**
   - *Location*: `src/gnd/question_binding.py`, `TemporaryDeclarations.__init__` (`self.path.suffix != ".json"`).
   - *Observation*: Using `self.path.suffix.lower() != ".json"` avoids rendering YAML via `candidate_text` (`needs.py`) if an included root file carries an uppercase `.JSON` suffix and the model loader selects strict JSON case-insensitively.
4. **Private cross-module helper imports**
   - *Location*: `src/gnd/extension_selection.py` (`_derivation_dependency_closures`), `src/gnd/questionrules.py` (`_declared_spans`), and `src/gnd/question_values.py` in `context-01.txt` (`_select_role_refs`), plus `scoring.py`/`score_facts.py` calling `acceptance._stamp` and `acceptance._coverage`.
   - *Observation*: All edges are declared in `COMPONENTS.md`, `graph.md`, and `tools/gnd_layers.json`, but promoting these shared internal hooks to module-public names would harden component boundaries.

#### Completeness
- All Phase 4 obligations T1–T7, delegated limits D1–D3, CLI/disclosure/packaged-skill/component-graph pins, and successor ledgers are present and covered by tests (`test_oq2d_rule_forms.py`, `test_oq4a_question_rules.py`, `test_disclosure_mode.py`, `test_doctor_uninstall.py`, `test_packaged_skills.py`, `test_rf1_cli_pins.py`, `test_rf5_commands.py`).
- Marketplace manifests were not modified in Phase 4; `test_packaged_skills.py` and `test_doctor_uninstall.py` confirm the repository's skill inventory and `.claude`/`.codex` symlink targets (`36` packaged skills, `111` files, `387` relative links).
- Phase 5 repair (`p5-01.txt`) and Phase 6 repair (`p6-01.txt`) update runtime logic, format documentation (`scoring-format.md`), component/module tables, dynamic-query successor pins, and targeted regression tests in lockstep.

---

### Refactoring Assessment

- **Shared capabilities and deduplication**: Extracting `src/gnd/extension_selection.py` (`check.extension_selection`) cleanly removed duplicated derived-row capture, closure completeness, redaction gating, and joint row-budget logic from `src/gnd/api.py` while giving `questionrules.py` identical single-run checker semantics. Extracting `src/gnd/question_binding.py` (`check.question_binding`) unified bounded shape helpers and root-only `TemporaryDeclarations` across `needs.py` and `questionrules.py`, preserving `NeedsError` compatibility, included-file provenance ownership, and reference binding while replacing raw `model_dump` scans with `ModelIndex`.
- **Module decomposition and Phase 5–6 extensibility**: Splitting `check.question_rules` into `question_inputs.py` (schema and size ceilings), `question_values.py` (typed scalar tokens, set member identity matching, external key resolution), and `questionrules.py` (single-pass stratified policy propagation, temporary binding, batching, comparison, exit mapping) kept runtime size compact (~713 lines in Phase 4, plus 50 lines in `tests/support/oq_rules.py` separated from `oq_regression.py`). The subsequent `context-01.txt` extensions (`EvaluationLimit`, `Bound.validate`/`reserve`/`prepare`, `Domain.decode`, `_reference_owner`, `nested=True` / `nested_key`) integrated Phase 6 scoring cleanly without a second evaluator or duplicated value comparison.

---

### Checks Confirmed & Inspection Limits

- **Checks confirmed**:
  - *Recognition & generality*: No regexes, string splits, slices, or message-parsing heuristics in runtime code. All four OQ2d forms (`sum`, `count`, max with ties via negation, relative-growth cross-multiplication with positive-base guards) and all 14 regression questions (18 cases, including multi-projection Q08 and need-free Q12/Q13) use standard GND rules over the independent answer key without mutating models or populations.
  - *Typed semantics*: Exact set equality over `(column, canonical_token)` frozensets; distinct `Boolean`/`Integer`/`String` domains; leading-zero preservation; zoned `DateTime` instant equivalence; exact `Decimal`/`Rational` comparison; `CompositePrimitive` full-field checks; confirmed alethic preferred external keys (including single-owner explicit subtype inheritance in `context-01.txt`); renamed surrogates resolved without leaking internal IDs.
  - *Bounded work & precedence*: Guarded reader (`explicit_strings=True`, 4 MiB cap, alias/tag/NaN/Inf rejection), structural validation of all declarations (including untested questions) and preflight validation of all cases before evaluation; explicit budgets for 256 evaluations, 64 extensions and 10,000 joint rows per call, 100,000 cumulative rows, 2,000,000 work units (pre-pricing case-by-row products), 128 MiB repeated input/reference work, and 32 MiB serialized evidence.
  - *Disclosure & error handling*: `gnd rules check` registered as `every-mode` while enforcing `raw=False` role/derivation/aggregate-domain/external-key protection in both `customer` and `internal` modes; protected external keys skip population existence checks in `Domain.supplied` and `Domain.resolve`, preventing exit-code oracle leaks; `$opaque` inputs yield `unavailable` rather than empty answers; zero `RulesError` diagnostics interpolate population or case values; exits `0`/`1`/`3`/`66`/`74` match contract.
  - *Phase 5 & 6 repairs*: `p5-01.txt` prevents `$opaque`/hidden member restoration into rosters, narrows identity hiding to `redaction.effective_roles` + `denoted_by`, and cascades independent exclusions to fixed point when unknown subjects exist. `p6-01.txt` validates transitive asserted-neighbor external keys and cycle-freedom via `TopologicalSorter` before withholding/batch limits (exit 3 over exit 1), and rereads root model bytes post-bind under budget to catch same-stamp edits (exit 74).
- **Skipped lines**: **0** (all 20 files read end-to-end in exact listed order: 8,165 lines total including all 20 terminal `READ-` audit tokens).
- **Inspection limits**: Static inspection of the supplied patch slices only. No commands, pytest suites, ruff checks, or `d7.py` comparisons were executed. Phases 5 and 6 were inspected strictly from their repair diffs (`p5-01.txt`, `p6-01.txt`) plus `context-01.txt`; unpatched bodies of `acceptance.py`, `score_facts.py`, `score_policy.py`, `scoring.py`, packaged native GND policy files, and pre-existing base modules (`values.py`, `refscheme.py`, `redaction.py`, `datafile.py`) lie outside the supplied text.
