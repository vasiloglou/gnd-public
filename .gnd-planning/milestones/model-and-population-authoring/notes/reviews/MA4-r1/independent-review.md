All 26 files in the brief matched their SHA-256, so I reviewed the bytes the brief names. I edited nothing in the repository. My probes used throwaway temp directories outside it, and the only file I wrote is the plan-mode notes file, `~/.claude/plans/review-brief-a-partitioned-robin.md`.

## 1. Findings

**F1 — `gnd export ossie` crashes on a composite model instead of refusing it** (`src/gnd/export/ossie_relational.py:156`)
- **What's wrong:** `DATATYPES[column.datatype]` gets the new type string `Composite:key` and raises a `KeyError`. That error falls into the catch-all handler at `src/gnd/commands/export.py:106`. The spec says "Give unsupported consumers a refusal where a composite cannot be evaluated correctly."
- **What a user sees:** `gnd export ossie tests/fixtures/typed-populations/structured.orm.yaml --out o.yaml --loss-report l.json` prints `Ossie export failed: 'Composite:key'` and exits 70 (internal error), not the exit 3 or loss-report refusal path. The run shows the traceback ending at line 156.
- `--ontology-only` succeeds. Other exporters refuse cleanly: `souffle` with exit 2 `fragment-unsupported`, `lean` with exit 3.

**F2 — a scalar value constraint on a composite type is accepted and then fails every fact** (model validation; reproduced through `api.check`)
- **What's wrong:** the fixture model plus `constraints: [{type: value, object_type: key, allowed: ["eu"], …}]` loads without complaint. A list of scalars can never match a record, so the constraint can never be satisfied.
- **What a user sees:** `gnd check` on the ordinary fixture population exits 1. It reports `Each key value must be one of ['eu'] — violated: '{'id': 3, 'region': 'eu'}', …`. A model that can't be evaluated gets a confident violation instead of a model-time refusal or `unchecked`.
- **Mitigation:** the same validator also accepts an Integer type with `allowed: ["eu"]` (my control). So this belongs to a gap that already exists; the composite case is new reach for it.

**F3 — refusals report the wrong cause** (low)
- **`gnd verbalize population`:** on the fixture model and a population that `check` and `verify` accept, it exits 3 with `invalid model, population, anchors, or document` (`src/gnd/api.py:1063`). The real cause is `PopulationVerbalizationError("unsupported role value")` at `src/gnd/verbalize_population.py:89`. A scalar control model verbalizes fine.
- **`gnd export pyrel`:** it prints `invalid model: unsupported primitive: None` (`src/gnd/export/pyrel_runtime.py:1009`) for a valid composite model.
- Both refusals are safe, but they tell the user their valid input is invalid.

**Style (no observable consequence found):**
- **Record wording in messages:** verdict text renders records as Python repr with escaped quotes (`key '{\'id\': 3, …}'`).
- **Operation counter:** `terms.py:687-692` returns `operations + 1` without updating the shared `operations` counter, so later budget accounting skips that step.
- **Projection audit special case:** `projection.py:98-102` (`segs[:3]`, `segs[4:6]`) matches on position in a schema the project builds itself. It derives `required` from the node's own `properties`, which makes that audit check circular for composite nodes. Fact-type and role ids named `items` or `properties` still land in the right slots. I found no breaking input.

## 2. What I checked and found true

- **Population validation:** missing, extra and ill-typed components are reported at the field path. A mapping on a scalar role is rejected. Without a model, a composite population is refused by the standalone schema.
- **Order-independent identity:** reordered keys match in a mirror derivation, and a different `id` fails it.
- **Uniqueness:** a reordered duplicate row counts as two facts, but an exact scalar duplicate does too, so this is consistent, not a finding.
- **Scalar compatibility inside records:** `record_token` keeps the scalar rules. Float `1` equals `1.0`, Integer `3` equals `3.0`. `DateTime` `Z` vs `+00:00` and `Duration` `P1D` vs `PT24H` differ inside a record exactly as they do as plain scalars.
- **Component terms:** in `where`, `{of:$k, component:id} > 2` passes at `id`=3 and fails at 1. An unknown component name is refused at model load in `where` (`semantic:term-shape`) and in the head (the existing test).
- **Model schema:** `primitive` together with `components` is refused (oneOf). An uppercase component name is refused by the pattern.
- **Extraction projection:** it accepts the valid population and rejects a missing field and a mapping on a scalar role.
- **Other readers:** `gnd verify --no-extraction` passes, and `why-not` works. `witness` refuses with `fragment-unsupported`.
- **Typed codegen with awkward names:** components named `class`, `str`, `field` and `id` map to `class_`, `str`, `field` and `id`. Building a population, `gnd check`, and reading it back give equal rows. The row constructor rejects a raw dict, and `Value_key(id=True)` is rejected (the existing test).
- **Entity identified by a composite value** (`reference: {mode: popular, value_type: key}`): it now takes the record as its identifier and rejects a plain string. That is coherent, but it isn't documented or tested.

Standing check — matchers I tried and the inputs I used:

| Matcher | Input I tried | Result |
|---|---|---|
| `is_component_term` | exact key-set dispatch | flat-token check, fine |
| `set(v) == {"$opaque"}` filters in `extensions.py` | composite rows mixed with opaque rows | derivation pass/fail correct |
| `primitive.startswith("Composite:")` in `values.py:409` | — | scalar primitives are an enum, so no collision |
| `_expected_required` segment slices | ids `items` / `properties` (reasoned, not run) | no breaking input |
| codegen `annotation.split(" \| ")` | — | splits text this project generates; style |

## 3. What I could not check

- **Static typing:** mypy isn't installed in this checkout's environment, so I couldn't reproduce `evidence/MA4/mypy-valid.txt`.
- **Lean:** I didn't run `lean` with a real toolchain; its refusal may have been caused by the `--toolchain none` argument.
- **DuckDB:** I didn't test the DuckDB checking path; I found no `gnd check` option that selects it.
- **Test suite:** I didn't run the full suite or the phase guard.

VERDICT: CHANGES_REQUESTED
