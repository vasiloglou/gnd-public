I'm requesting changes. The typed-rows code mostly holds up, but by default it can't find its own model from any other working directory, which breaks the documented way of using it. All 20 brief SHA-256 values matched. The session was read-only, so every probe ran in memory: generated source was executed directly and test models were loaded from bytes, with nothing written to disk.

## Findings

**F1 — the default model path only works from the directory where codegen ran** (`src/gnd/codegen/typed_rows.py:122`, also `:93`)
- **What's wrong:** `_model = str(model_path)` copies the path exactly as typed on the command line. `make_population` and `read_population` then open that path relative to whatever the current directory is when they're called.
- **Consequence:** after `gnd codegen tests/fixtures/typed-populations/events.orm.yaml --out P --typed-rows`, a client run from any other directory fails with `FileNotFoundError: ... 'tests/fixtures/typed-populations/events.orm.yaml'`.
- **Repro:** render with that relative path and run the generated source. `make_population` works in the repo root. After `os.chdir('/private/tmp')` the same call raises the error above.
- The test misses this because it passes an absolute `MODEL`. `formats.md` suggests the default keeps working until the project is moved.

**F2 — the typed reader rejects a legal format-version-2 value that native loading accepts** (`typed_rows.py:32-42`, `:69`)
- **What's wrong:** in a `format_version: 2` document, native validation (`popvalidate.py:463-470`) accepts `{"$opaque": "tok"}` as a role value. `_decode` passes native validation and then fails when it builds the row.
- **Consequence:** a valid population can't be read, and the error message is misleading: `ValueError: event.key requires String`.
- **Repro:** decode `{"format_version":2, "population":{…,"covers":["event"]}, "facts":{"event":[{"key":{"$opaque":"tok"},"seq":1}]}}`. Native loading accepts it; the typed reader raises the ValueError.
- **Fix options:** support opaque values, refuse them explicitly with a clear message, or document that they're excluded. The builder also cannot produce a format-version-2 document.

**F3 — plausible, not run: roles named `str`, `int`, `float` or `bool` probably break mypy on the generated module** (`typed_rows.py:117-118`)
- **What's wrong:** these are legal role ids. The generated class gets `str: str`, `int: int`, `float: int | float`, and then a later field `d: str`.
- **Consequence:** at runtime it works; I checked. mypy, though, very likely reads the later `str` as the field just declared rather than the builtin type, and reports "Variable … is not valid as a type".
- **Why unconfirmed:** mypy isn't installed in `.venv`, and installing it would have broken the read-only rule.

**F4 — low: the builder can't supply rosters or most header fields** (`typed_rows.py:83-95`)
- **What's wrong:** the spec says a typed bundle keeps the header, coverage, rows and rosters. The reader does keep them, in the raw document, but `make_population` has no way to pass `instances`, `model_id`, `label` or `format_version`.
- **Consequence:** native warnings, such as the missing-`model_id` warning, are dropped silently.

**Style, no observable consequence:** `read_typed` (`:73-80`) repeats the size cap and parse from `load_population_bytes` instead of reusing it. Its own size check after `read_population_bytes` is redundant.

## Checked and found true
- **Default output:** `typed_rows` is only passed to `emit_project` when the flag is set, so default codegen is unchanged. The CLI pin test adds the matching successor for the new option.
- **Symbol mapping:** it reuses `symbol_table`, so collisions are still refused. `from` becomes `from_`, roles named `self` and `cls` work, and a model with no fact types gives `Row = TypedRow` and an empty registry.
- **Runtime checks:**
  - `True` is refused for an Integer role, including an entity referenced by an Integer.
  - A string is refused for an Integer role, and a dict is refused in any scalar role.
  - Extra or missing keys are refused, and so are rows from a different generated module.
- **Native and typed reader agree on all of these:**
  - unknown or duplicate covers, and non-string covers
  - rows for a fact that isn't covered, and very large integers
  - `1.0` in an Integer role, and `facts: null`
  - rosters (`instances`)
  - YAML dates, which both refuse
  - YAML `0x10`, `1_000` and `yes`
- **Matchers:** the diff adds no regular expressions or string splits. The one special case is the guard rejecting a bare string for `covers`. I tried a tuple, an iterator and `[1]` against it, and all were handled correctly.
- **Regeneration:** running codegen without the flag leaves `typed_rows.py` in place as a recorded but unused file; codegen never deletes. If the model changed, that file refuses to run because the model's digest no longer matches.
- **Duration:** codegen refuses temporal models, so the `Duration` annotation can never be generated.

## Not checked
- **mypy:** not installed.
- **pytest, the CLI end to end, and `gnd conformance` on a typed-rows project:** all of these write files, and the session was read-only.

VERDICT: CHANGES_REQUESTED
