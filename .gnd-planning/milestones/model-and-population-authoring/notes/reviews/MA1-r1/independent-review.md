All 16 named files match their SHA-256 values, and HEAD is `2188ed6613e3`. I found two real defects and one changed refusal type, so I'm asking for changes.

## 1. Findings

**F1 — An invalid rule in an included file loses its inherited-field context.** `src/gnd/model/_includes.py:238`
- **What's wrong:** `compose` checks each included file and then refuses with only `{rule_id} at {path}` from the first issue. The annotated message from `explain_defaults` never reaches the caller, and the semantic check on included files (line 236) never goes through `explain_defaults` at all.
- **Consequence:** `docs/reference/formats.md` says "errors on an affected rule also identify its inherited fields", and spec §11 requires "report its local or inherited field context". Neither holds for an included file. Tested with a version-5 root that includes `inc.orm.json`, where that file has `defaults.constraints: {status: rejected}` and a rule without `status`:
  - Got: `include:invalid-included-model: semantic:status-source at $.fact_types[id=request].constraints[0]`. It doesn't say the value was inherited or which fields came from defaults.
  - With `defaults: {source: sample}` the result is the same: `jsonschema:required at $.fact_types[0].constraints[0]`.
  - The same rule in the root file is reported as `(rule $.fact_types[0].constraints[0] in x.json; inherited from $.defaults.constraints: ...)`.
- **Tests:** the include test only covers valid files, although spec §8 asks for two included files with conflicting defaults.

**F2 — `constraint_default_origins` lists every attached rule twice.** `src/gnd/model/_authoring.py:32` and `:43`
- **What's wrong:** after composition, each rule in `fact_type_constraints` is present both in `fact_type_constraints[i].constraints` and, merged, in `fact_types[k].constraints`. `_origins` walks both lists, and both copies carry the same `_Inherited.origin`.
- **Consequence:** a root with one attachment holding two rules that inherit defaults returns 4 `DefaultOrigin` entries. Each `$.fact_type_constraints[0].constraints[n]` appears twice. The phase-1 test hides this because it compares a set with `>=`.
- **Reproduce:** a version-5 root that includes a valid file, with `defaults.constraints` set and `fact_type_constraints: [{fact_type: request, constraints: [{type: uniqueness, roles: [id]}, {type: mandatory, role: id, source: sample, rationale: r, provenance: {sample: x}}]}]`. Then `len(load_model(root).constraint_default_origins) == 4`; it should be 2.

**F3 — Invalid defaults now raise a different exception type in two places (low severity).** `src/gnd/model/_parsing.py:135/140` calls `expand`, and `expand` can raise `ModelValidationError`.
- **Evolve:** `evolve/service.py:352` `_parse_model_text` catches only `ValueError`/`ModelLoadError`. Text with `defaults: {constraints: {bogus: 1}}` now escapes as a bare `gnd.model.ModelValidationError` instead of `EvolutionError("candidate model validation failed: …")`.
- **Include guard:** `_includes.py:338` `bytes_declare_includes` is documented to return False for bytes that don't parse. It now raises `ModelValidationError` for the same input.
- **Consequence:** the input is still refused, but through a different exception and message. I observed both directly; I did not trace the CLI exit codes.

**S1 (style; I built no failing input)** `_authoring.py:103–114`: the byte budget compares only the *added* bytes against `MAX_MODEL_BYTES`, not the document size plus the added bytes. An expanded document can therefore approach twice the limit. No fixture records this budget, although spec §4 asks for that.

## 2. What I checked and found true

- **Precedence:**
  - Each absent field gets a deep copy of its default.
  - A local field always wins, including `null`, and is validated as written (a local `modality: null` is refused with the inherited-field annotation).
  - A local provenance mapping replaces the default whole.
  - Each rule is validated against its own evidence policy: `source: sample` without provenance fails per rule.
  - `status: rejected` inherited by an active rule is refused with the annotation at all three sites: inline, top-level and attachment.
  - `rejected_proposals` is not expanded.
- **Defaults structure:**
  - These are refused with the source file named in the message: `defaults: {}`, a non-mapping, an unknown key, `source: False`, a list-valued `status`, and a list for `provenance`.
  - `defaults: {constraints: {}}` is accepted as a no-op.
  - In an included file, a bad key is reported as `inc.orm.json: unknown field…`.
- **Readers:** YAML defaults (block and flow style) load with the correct origin. JSON and YAML both go through the existing `parse_model_document`; nothing is regex-parsed.
- **Raw identity:**
  - `expand` deep-copies, so the document cached in `parse_scope` and its verify snapshot are not mutated.
  - The same bytes loaded under two source names report their own source.
  - The file's bytes and the include sha256 are computed over the raw bytes.
  - The expanded and explicit fixtures give equal `model_dump()` output and equal check verdicts.
- **Include boundary:** defaults never cross an include edge. The root's defaults apply to its own top-level and attached rules, and each included file keeps its own `modality`.
- **Standing check, matcher by matcher:**
  - `explain_defaults` walks issue paths with `rpartition(".")`. I tried paths with suffixes such as `.provenance.user_quote` and `[id=...]` selectors. It is safe because the identifier grammar `^[a-z][a-z0-9_]*$` excludes `.`, and the walk matches whole segments, so `[1]` cannot match `[10]`.
  - The `_lists` selector `$.fact_types[id=X]` is the same form the validators and `remap_issues` write. A grep found no `$.constraints[id=…]` or `fact_type_constraints[fact_type=…]` issue paths anywhere in `src/gnd/model`.
  - No branch fitted to a literal name or file.
- **Tests, all with the worktree `.venv` and 45 s per command:**
  - `test_model_and_population_authoring_phase1.py`: 3 passed.
  - `test_codegen_emit.py` + `test_model_validation.py`: 116 passed.
  - `test_mc1_model_includes.py` + `test_vg3_unattended_includes.py`: 180 passed.
  - `test_evolve_loading.py` + `test_go1_evolve_parse_once.py`: 102 passed, 1 failed (`test_h3_every_homes_outcome_is_unchanged[pyrel/intact]`). The same test fails on base `31ca8845`, run from a scratch export outside the repo, so this change didn't cause it.

## 3. What I could not check

- The full test suite, which doesn't fit the 45 s per-command limit; I ran only the focused selections above.
- End-to-end CLI exit codes for F3.
- Evolve's write-back behaviour on a model that declares defaults, which is outside this phase.
- How codegen or regeneration behaves with authored defaults, beyond the `test_codegen_emit.py` regression run.

VERDICT: CHANGES_REQUESTED
