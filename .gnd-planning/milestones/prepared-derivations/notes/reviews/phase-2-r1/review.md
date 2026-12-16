## Findings

### PD-1 — Medium: exact failure preempts the established opaque-result policy

**Code:** `src/gnd/prepared_derivations.py:71-72,88-91`; `src/gnd/extensions.py:2872-2913,2953-2985`

`_calculate_prepared_relations` returns both the safe calculator’s `unavailable` mapping and the set of heads affected by opaque inputs. However, `evaluate` checks:

1. `key in unavailable`, returning the calculator’s exact reason;
2. only afterward, `key in affected`, returning `opaque-value`.

This differs from the existing safe opaque dispatch in `_evaluate_derivations_dispatch`, which replaces the safe verdict for **every affected head** with `opaque-value`, including when the safe calculation produced another failure.

A discriminating legal input that does not reuse the schema-invalid opaque fixture:

- Use a covered, unprotected numeric derived head with two clauses.
- One clause reads an asserted relation containing a schema-valid opaque entity value and emits a valid numeric literal.
- The other clause computes an exact division from a covered concrete row whose denominator is zero.
- Request that head with the default budget.

Predicted calculation state: the head is in `affected` because of the first clause, and in `unavailable` with `term:div-zero` because of the second.

Predicted new-API result:

```python
{"fact_type": "out", "status": "unavailable", "reason": "term:div-zero"}
```

The existing safe opaque policy instead requires:

```python
{"fact_type": "out", "status": "unavailable", "reason": "opaque-value"}
```

Thus the new API exposes a different closed outcome for mixed opaque/exact inputs. Checking `affected` before the safe calculator’s `unavailable` entry would preserve the existing policy. This is independent of the committed opaque fixture’s schema failure.

### PD-2 — Low: population path resolution occurs after model file I/O

**Code:** `src/gnd/prepared_derivations.py:116-127`

The opening contract requires resolving both paths and checking the byte option before file I/O. The implementation validates the option first, but then executes:

```python
loaded_model = load_model(Path(model_path).resolve())
```

before resolving the population path inside the later `load_population` call.

Discriminating input: a valid standalone model and a text population path whose resolution fails, such as a symlink loop. Predicted behavior is one model load/read followed by the population-resolution failure; the specified ordering requires the resolution failure before any model load. Resolve both paths into local variables before calling either loader.

## What I verified statically

- `prepare_derivations` performs the model/population loads, marker check, and `_base_relations` construction only during open (`src/gnd/prepared_derivations.py:122-133`). `evaluate` contains no population validation marker call, content digest, file read, or base reconstruction.
- Every evaluation selects the ordinary or exact full calculator again. The helper clears and restores both borrowed calculation contexts in `finally`, preventing an enclosing check/session from supplying a derived cache (`src/gnd/extensions.py:2901-2913`).
- Disclosure is resolved per call through `values_allowed`; protection precedes coverage and budget projection. `unredacted=True` is refused under customer mode by the shared gate (`src/gnd/prepared_derivations.py:69-70,81-83`).
- Output-limit results consume no budget, complete rows are deep-copied, and relations are never returned directly (`src/gnd/prepared_derivations.py:94-103`).
- Busy/closed handling uses nonblocking acquisition with `finally` release. Close is idempotent and releases retained model, base, index, closures, and policy state (`src/gnd/prepared_derivations.py:33-60,62-107`).
- Unsupported include/reference model and reference-combined population states have explicit refusals (`src/gnd/prepared_derivations.py:123-129`).
- Public export and disclosure inventories include `prepare_derivations` consistently.

## Example-fitting and matcher checks

- No new regular expression, string splitting, or structured-text parsing was added. Fixtures are generated with JSON and read through the existing loaders.
- `_opaque_cell` was checked against the exact sentinel `{"$opaque": "String"}` and an ordinary record such as `{"code": "x"}`; it implements the pre-existing exact-sentinel predicate rather than a fixture-specific text matcher. PD-1 supplies the required novel breaking input.
- Path dispatch was checked with strings, text `PathLike` values, bytes, arbitrary objects, and byte-returning `PathLike` values; the non-text forms are rejected. No fixture-name or example-specific branches were found.

## Limits

I could not execute the tests or inspect the referenced recursive, exact, include, and disclosure fixtures from this packet. I also could not inspect the implementations of `extension_selection`, `redaction`, `ModelIndex`, or the loaders beyond their supplied call sites. Consequently, fixture validity and runtime exception text remain unverified, and the outcomes above are static predictions. The known schema failure of the committed opaque fixture was excluded as a separate finding.

VERDICT: CHANGES_REQUESTED