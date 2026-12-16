## Findings

### PD3-01 — High — Exact-path visit counter includes the full reference run

**File:** `tests/test_prepared_derivations.py:325-353`, especially `345-353`

`counted()` is installed before both the reference calculation and the selective evaluation. After the first ordinary case, `calls` is cleared at line 338, but it is not cleared after:

```python
full = extensions._calculate_prepared_relations(...)  # lines 345-347
```

That full calculation also calls the instrumented `extensions._clause_bindings`. The subsequent assertion that `full.unavailable["out_mod"].reason == "term:mod-zero"` confirms that the reference evaluated `out_mod`; the selective evaluation then evaluates it again.

**Discriminating input and predicted outcome:** using the test’s existing `fu1-term-reasons/models/terms.orm.yaml` with `populations/mod-zero.pop.yaml`, the final assertion

```python
assert calls == [("in_mod",)]
```

cannot hold: the reference and selective runs each contribute at least `("in_mod",)`, and the full reference can additionally visit other derived rules such as `out_div`. Thus this is a statically predictable test failure, not merely weak instrumentation.

Move the reference calculation before installing `counted`, or clear `calls` immediately after the reference assertions and before `api.prepare_derivations(...)`. Until then, the test neither passes nor provides clean evidence that selective exact execution visits only the requested body.

No production-code semantic regression was established from the supplied packet.

## What I verified by inspection

- **Selection and pruning:** `src/gnd/prepared_derivations.py:65-79` computes one dependency closure per request and reduces both selected heads and typed base relations. The ordinary calculator skips unselected strata at `src/gnd/extensions.py:1235-1242`; selection is forwarded to stratified evaluation, which expands selected recursive components.
- **Model-wide dispatch:** `_calculate_prepared_relations` still chooses exactness from the complete model, while `_python_extension_calculator` still checks fixpoint requirements model-wide. Pruning therefore does not let a requested ordinary branch avoid the model’s exact or recursive semantics.
- **Opaque claims:** `src/gnd/extensions.py:2863-2903` now obtains opaque sources from the original population, including claimed rows, before prepared evaluation prunes the base. The affected set is propagated over the full dependency graph. The supplied opaque-claim test correctly expects `active` to be `opaque-value` while the independent `eligible` sibling remains complete.
- **Edge-deletion control:** at `tests/test_prepared_derivations.py:315-317`, removing `extra` only from the snapshot’s dependency metadata excludes the `extra` base relation while leaving the rule unchanged. The predicted result is consequently a **complete** `active` relation containing only `a` and `b`, rather than the reference `a`, `b`, and `c`; restoring the edge restores the reference result. The control is therefore meaningful, although asserting that exact reduced result would be stronger than the current broad `!=` assertion.
- The diamond and recursive reference calculations are performed before their visit counters are installed; the pollution is specific to PD3-01.
- **Example-fitting check:** the new production code uses parsed model/population data and graph lookups, not regular expressions, string splitting, fixture-name branches, or output-text matchers. I found no legal breaking input for an example-fitted matcher; none was added.

## What I could not check

- I could not execute pytest or inspect the actual runtime visit lists, so PD3-01’s failure is a code-derived prediction.
- `gnd.model.derivation_dependencies`, `derivation_strata`, and the referenced external fixtures were not supplied. Consequently, I could not independently confirm that every positive, negative, and domain atom is represented in the dependency mapping, nor validate the recursive fixture’s complete expectations.
- I could not run the exact, opaque, negative, domain, recursive, disclosure, output-limit, or concurrency cases; their preservation above is limited to control-flow inspection.
- The dynamic-query successor’s predecessor bytes and complete chain were unavailable, so its counts and digest chain were not independently verified.

VERDICT: CHANGES_REQUESTED