# EG3 review, round 1 (`14ac031c` to `9e832d38`)

Claim C1 holds, but legal models do refute the kind report: a complete report can call an entity `insufficient` when it has sample rows, and can count one reference as two. All 22 SHA-256 values in the brief match the files I read. I made no edits; the only file I wrote was the plan-mode scratch file, outside the repository. I ran every probe below in memory against the working tree.

## 1. Findings

**F1 — A complete report says "insufficient, 0 references" for an entity that has sample rows.** `src/gnd/evolve/kinds.py:133`
- **What's wrong:** the scan skips any binding whose identity isn't `direct` or `composite`, and line 140 then grades the empty set as `insufficient`. Unit-based entities, and subtypes with no reference that don't set `inherits_reference`, resolve to `unmatchable`. Both kinds of model pass `gnd validate`.
- **What a user sees:** the report is complete and says nothing was observed, which looks like a proven absence. The spec calls for "Count absence and incomplete coverage explicitly", and says missing evidence and an incomplete scan are separate grades; an unreadable reference is neither. Consolidation reads the same model as a singleton.
- **Reproduce (unit-based):** add `WeightLb` with reference `{mode: unit-based, unit: lb, measure_type: mass}` and sample rows `[5, 5]` to the `_doc()` fixture (alongside an existing `WeightKg`).
  - `gnd validate` returns `accepted`.
  - `kind_evidence` returns `complete=True`, `('weight_lb', 'insufficient', 0)`.
  - `discover_candidates` on the same model emits `('singleton', ['weight_lb'])`.
- **Reproduce (subtype):** add `GoldCustomer` with `subtype_of: [customer]`, no `inherits_reference`, and sample row `"C1"`. The model is `accepted` and the report says `insufficient, 0`. Adding `inherits_reference: true` gives `singleton, 1`.

**F2 — The report doesn't use the repository's typed identity, so `1` and `1.0` count as two references.** `src/gnd/evolve/kinds.py:137`
- **What's wrong:** distinct references are keyed by `canonical_json_bytes(value, exact_numbers=True)`. The spec asks for "typed structural identity", and the existing helper is `gnd.values.identity_key`, which `candidates.py:242` already uses for the same singleton question. Its docstring says Float/Number roles deliberately accept both `1` and `1.0`. This is also the standing check's "second matcher" case.
- **What a user sees:** take an entity identified by a `Float` value type with samples `[1, 1.0]`. The model is `accepted`. The kind report says `multiple, 2`, while consolidation on the same model says `('singleton', ['seat'])`. Two tools disagree on whether the kind has one instance.

**F3 — Renames and deletes are diffed by ID only, so a rename shows up as an added kind.** `src/gnd/evolve/kinds.py:108-124, 148-154`
- **What a user sees:** renaming `customer` to `client` (same name, retained rows) produces:
  - `('client', added=True, 'multiple', 2, sample_source='proposed')`, although those samples are retained rows, not proposal samples;
  - the alternative `client resembles customer: near-name`, i.e. the entity's own former ID, which no longer exists;
  - for an existing subtype `vip` whose parent was renamed, `new_supertypes=['client']`, although the edge is unchanged.
- **How to reproduce:** call `kind_evidence(base, renamed)` with the ID replaced throughout the document.
- **Also affected:** a deleted entity is still offered as an alternative, because `old` keeps every base entity.
- **Why it matters:** the spec ("Compare final entity IDs with base IDs") tolerates this literally. But EG2 deliberately keeps rename membership for reading collisions, and EG4 will build substitutions from these alternatives. I list it as a finding because the `proposed` sample source is factually wrong for a renamed entity.

**F4 — Punctuation and digits make the "modifier" grade weaker than "exact".** `src/gnd/evolve/kinds.py:46-53`
- **What's wrong:** the exact test compares the joined tokens, but the modifier test compares token lists. `_tokens` keeps letter+digit runs together in identifiers (`GPT4` → `gpt4`), while punctuation in the reference splits them (`GPT-4` → `gpt`, `4`). The spec says "Normalize… compare alphanumeric text".
- **What a user sees:**

| Type name | Reference | Grade |
|---|---|---|
| `GPT4` | `"GPT-4"` | exact |
| `GPT4Benchmark` | `"GPT-4"` | singleton |
| `GPT4Benchmark` | `"GPT4"` | modifier |
| `Llama3Model` | `"Llama 3"` | singleton |
| `Llama3` | `"Llama 3"` | exact |
| `COVID19Dataset` | `"COVID-19"` | singleton |

  None of these input shapes appear in the fixtures.

## 2. What I checked and found true

- **C1, partial scans:** I swept every limit from 24 to 33 on a CoffeeBench model.
  - While bindings are still being scanned, every entity is `incomplete` with a lower-bound count.
  - When only comparisons run out (limits 31 and 32), the finished sample grade is kept and `complete=False`.
  - Results are deterministic. I found no partial scan that reaches a singleton or exact grade.
- **C1, structural distinctions:** composite references are separated from direct ones by `isinstance(dict)`, and canonical bytes are insensitive to dictionary key order. The only distinction-handling defect I found is F2, which over-separates.
- **CLI replay:** apply reuses `reviewed.kind_report.limit` and compares the whole model (`reviewed != fresh`). Shape and kind reports together survive preview and apply (`test_kind_cli_and_apply`). Historical v1/v2 previews have `kind_report=None`, the field is added to the V3 reader only, and an unset field is omitted from the bytes.
- **Signals:**
  - `near-name` uses the same trigram Dice ≥ 0.85 as consolidation.
  - The `unit` key is `(primitive, measure_type)` with differing units, matching consolidation.
  - `counted-noun` is limited to unit-based entities, which matches consolidation's eligibility for entities.
  - The whole-token suffix requires an extra modifier token.
  - The `counted_noun` and `name_grams` refactor in `candidates.py` preserves consolidation's behaviour.
- **Standing check — matchers I tried:**
  - `_sample_grade`'s modifier slice against `GPT-4`, `Llama 3`, `COVID-19`, `Coffee-Bench` and `ＰＡＩＮＴ`; the first three break it (F4).
  - `_signals`' suffix slice against `GoldCustomer` / `Customer`; correct.
  - The identity key against `1` / `1.0`; breaks it (F2).
  - The role key: the schema requires `role_name`, so `role["role_name"]` is safe.
- **Tests:** `tests/test_evolve_kind_report.py` passed (12), and `test_rf1_cli_pins`, `test_rf5_commands` and `test_evolve_shape_matches` passed (442).

## 3. What I could not check

- I did not run the full suite or `scripts/test_affected.py`, only the focused files above.
- I reproduced F3 at the `kind_evidence` level with a simulated rename (ID replaced throughout the document), not through a real `rename` operation in `gnd evolve preview`. Writing a CLI workspace would have broken the read-only rule.
- I did not exercise a partial-limit replay through the CLI, because the CLI has no limit flag. That path is reachable only through the service API.
- The EG4 spec is a draft with no code. I only noted that it consumes these alternatives, so F3 would carry into EG4's substitutions.

VERDICT: CHANGES_REQUESTED
