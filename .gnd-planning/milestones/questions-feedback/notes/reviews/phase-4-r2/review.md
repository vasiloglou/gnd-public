## Verdict

**REFUTE (Blocking)** — Three blocking defects breach T4, T3/§6, and T5/§4.

## Findings

### Blocking

1. **Hidden `bind` computation accepted as `reported`** (`src/gnd/questionrules.py:74-77`, `174-175`)
   - **Input**: Question with `answer: "reported"` whose derived result (or helper/alternate clause) omits `aggregate`, `where`, and `negate`, computes an arithmetic or constant term in `bind` as variable `v`, and projects `v` in `head`, with matching `expect`.
   - **Outcome**: `variable_name(term)` on `head` is non-`None` and `clause.get("bind")` is unchecked, exiting `0` (`pass`); expected `RulesError` and exit `3` (T4).

2. **Absent composite external key in `expect` or scalar `parameters` exits 3** (`src/gnd/question_values.py:63-69`; `src/gnd/questionrules.py:215`, `222`)
   - **Input**: Entity `Branch` with confirmed alethic preferred external key `(branch_parent.parent, branch_label.label)`; population with only `("North", "Ops")`; case expecting `[{"branch": {"branch_parent": {"parent": "South"}, "branch_label": {"label": "Ops"}}}]` (or filtering `parameters` on that key with `expect: []`).
   - **Outcome**: `Domain.supplied` raises `RulesError("unresolved external key")` and exits `3` without a report, though `_prepare` only uses token `[0]`; expected `fail` report with exit `1` (or `pass` with exit `0` for the empty filter), matching primitive keys (T3, §6).

3. **Unfiltered `public.instances` leaks protected spellings** (`src/gnd/questionrules.py:254-264`; `src/gnd/question_values.py:71-87`)
   - **Input**: `DateTime`-identified `AuditStamp` in redacted `secret_audit` (`redact: true`) and in an unprotected question's `sets` and `returns`; population with `instances: {"AuditStamp": ["2026-01-01T05:30:00+05:30"]}`; case passing `["2026-01-01T00:00:00Z"]` in `customer` or `internal` mode.
   - **Outcome**: `view.model_copy(update={"facts": visible})` retains `instances`, so `index_members` substitutes and outputs `"2026-01-01T05:30:00+05:30"` in `rows` (or exits `3` on two protected spellings); expected `"2026-01-01T00:00:00Z"` with no hidden-value leak (T5, §4).

### Hardening

4. **`inexpressible` cases bypass cumulative row ceiling** (`src/gnd/questionrules.py:196-197`, `217`)
   - **Input**: 10 `inexpressible`-question cases totaling 95,000 `expect` rows plus 1 expressible case producing 8,000 rows (103,000 rows).
   - **Outcome**: Early return skips `budget.rows`, exiting `1` instead of refusing above 100,000 cumulative rows with exit `3` (T6, D2).

### Completeness

5. **Set-free batching blocks full coverage above 64 extensions** (`src/gnd/questionrules.py:269-281`)
   - **Input**: 65 set-free single-projection questions (within D2's 500-question ceiling) and 65 passing cases.
   - **Outcome**: All 65 share one `sets={}` batch and exit `3` (`more than 64 extensions for one set selection`) instead of partitioning within 256 evaluations, making exit `0` unreachable.

## Checks

- **Confirmed**: No regexes, splits, or slices in visible runtime modules; structured readers (`read_data_file`, `validate_json_value`, `input_policy.loads`, `parse_model_document`, `load_population_bytes`) used; special cases (`$opaque`, `Path(model).is_dir()`, unattended provenance, extra-column mismatch) inspected; CLI signature/exits (`0`, `1`, `3`, `66`, `74`), disclosure surface/docs, `TemporaryDeclarations` in `needs.py`, `extension_selection.py` in `api.py`, and component maps verified.
- **Not verifiable by inspection**: 186,041 truncated trailing diff bytes (`gnd-question-rules` skill/examples/`rules-format.md`, tests, fixtures, packaging/installer inventories, `d7.py`), test/command execution, and unattached base modules (`terms.py`, `redaction.py`, `popvalidate.py`, `_unattended.py`).
