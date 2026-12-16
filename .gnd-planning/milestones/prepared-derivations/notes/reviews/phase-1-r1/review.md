## Findings

### C1-1 — High: the decoder-default regression test cannot reach its explicit-bound assertions

**Location:** `tests/test_prepared_derivations.py:107-120`, especially line 111; supporting code at `src/gnd/population.py:266-270` and `src/gnd/population.py:342-357`.

The test monkeypatches:

```python
monkeypatch.setattr(input_policy, "MAX_BYTES", len(raw) - 1)
```

As noted in the question, this places the global decoder default below the bundled population schema’s size. The explicit population bound only overrides `_parse_document_bytes`; it does **not** override schema acquisition. Every successful parse subsequently reaches `_schema_issues()`, whose `_load_population_schema()` still calls:

```python
_rf7_input.loads(schema_text)
```

without an explicit limit.

**Discriminating input and predicted outcome:** using the test’s valid `café` JSON, with `MAX_BYTES = len(raw) - 1` and `max_input_bytes = len(raw)`:

1. The omitted-bound path and bytes calls correctly refuse the population with `PopulationLoadError` mentioning the byte cap.
2. `load_population(path, max_input_bytes=len(raw))` at line 117 successfully applies the explicit population limit, but then refuses while decoding the bundled schema.
3. Consequently, the expected `.source == "fixture"` result is never returned, and the subsequent explicit bytes assertion is not reached.

This is a defective test setup rather than evidence that the explicit population override itself is wrong.

**Required correction:** make the valid population larger than the bundled schema and choose a decoder default between their sizes. For example, pad the JSON to 1 MiB and use `MAX_BYTES = len(raw) - 1`, provided the schema is smaller—as it is expected to be—or derive the separation explicitly from the encoded schema size. Then retain all three distinctions: omitted path/bytes loads refuse, explicit path/bytes loads accept, and the schema remains readable.

### C1-2 — Low: the YAML corpus helper is fitted to the fixture’s byte presentation

**Location:** `tests/test_prepared_derivations.py:33-39`; contradicted recipe at `tests/fixtures/population_bounds/README.md:3`.

The JSON branch parses and serializes its document, but the YAML branch performs:

```python
path.read_bytes().replace(b"model.orm.yaml", "café.orm.yaml".encode())
```

**Legal discriminating input:** take an otherwise valid population whose semantically identical header uses a folded quoted scalar:

```yaml
population:
  model: "model.orm.\
    yaml"
  source: fixture
facts: {}
```

YAML reads that model value as `model.orm.yaml`. The helper returns the bytes unchanged because the contiguous byte substring is absent; its documented transformation should instead produce a document whose model is `café.orm.yaml`. The subsequent `café.orm.yaml` assertion would therefore fail without demonstrating a loader defect.

This does not affect production loading and is low severity because the helper currently serves two committed fixtures. Nevertheless, it does not implement the README’s parser-roundtrip recipe. Parse and serialize the YAML as the JSON branch does, or explicitly narrow the helper and recipe to the committed byte representation.

## Other behavior verified statically

- **Option failure ordering:** `_population_byte_limit()` runs before path conversion, file opening, supplied-byte inspection, or parsing (`src/gnd/population.py:408-413`, `603-618`, `621-669`). Thus `max_input_bytes=0` with a missing path, or `True` with malformed bytes, predictably raises `ValueError` before I/O or syntax handling on all three public routes.
- **Encoded bounds:** all routes use byte length and reject only `size > limit`. An N-byte document with limit N−1 receives `PopulationLoadError`; limit N accepts it if otherwise valid; the raw reader returns exactly N bytes. Explicit bounds are forwarded unchanged to the JSON decoder (`src/gnd/population.py:424-450`, `588-600`).
- **Default behavior:** omitted bounds still resolve `MAX_POPULATION_BYTES` at call time. A valid 10 MiB + 1 JSON document is refused with the 10,485,760-byte cap, while an explicit 10,485,761-byte allowance permits acquisition and decoding. A separately lowered JSON decoder default affects omitted-bound path and bytes loads, but not `read_population_bytes`, which performs no decoding.
- **Regular-file and growth guards:** the path reader retains `open_regular`, checks advertised size before reading, requests at most `limit + 1`, and checks actual returned length (`src/gnd/population.py:672-685`). A file advertising N bytes but returning N+1 is therefore refused after a bounded read.
- **Parser and validation ordering:** JSON size refusal occurs outside the numeric `ValueError` handler; UTF-8 decoding, duplicate-key and constant hooks, numeric/depth handling, YAML alias/event/depth guards, schema validation, optional model validation, warnings, and validation stamping remain in their previous order. I found no additional runtime guard or ordering regression in the supplied implementation.

## Limits of review

No code was executed. The packet omits `gnd.input_policy`, the bundled schema and skeleton fixtures, and the pre-change full source, so I could not independently confirm exact validator diagnostics, actual byte sizes, existing-suite compatibility, CLI exit behavior, or timing. The recorded range and baseline evidence predate this candidate and are not a passing candidate test run.

I also checked the added code for other structured-text matchers and literal-example branches. Besides the YAML replacement above, I found no new production regex, split, slice, or fixture-name dispatch requiring a separate finding.

VERDICT: CHANGES_REQUESTED