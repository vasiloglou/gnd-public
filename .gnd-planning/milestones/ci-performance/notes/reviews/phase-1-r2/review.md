### Findings (Testable Implementation Issues)

1. **`compare()` reports equal outcomes when one run exited `1` and the other exited `0` with matching phase rows** — `scripts/ci_shards.py:244-304`, `scripts/ci_shards.py:348-358`
   - `summarize()` accepts `exitstatus in (0, 1, 5)` and builds `outcomes` solely from `capture["phases"]`, discarding whether any capture exited `1`. `compare()` then checks `before == after` without comparing run failure status.
   - **Breaking input**: Using `_timing_inputs()` (`tests/test_pull_request_policy.py:167-182`), let `baseline = [trace]` (`exitstatus=0`, all phases `passed`) and `candidate = [{**trace, "run": "evaluation", "exitstatus": 1}]` (the same `failure="exit"` capture shape exercised in `test_timing_failed_runs_are_diagnostic_only` at `tests/test_pull_request_policy.py:384-385`, e.g., a session/hook/warning-triggered exit `1` without a failed test phase).
   - **Observed vs. expected**: `ci.compare(reference, baseline, candidate)` returns `True` (and CLI prints `{"outcomes_equal": true}` with exit `0`); it should raise `ValueError` (CLI exit `2`) because a passing run and a failing run do not have equal outcomes.
   - **Lean general fix**: In `compare()` after both `summarize()` calls, require:
     ```python
     _require(any(c["exitstatus"] == 1 for c in baseline)
              == any(c["exitstatus"] == 1 for c in candidate),
              "run exit status differs")
     ```
     This still allows an unsharded passing run (`[0]`) to match a 4-shard passing run containing empty shards (`[0, 0, 5, 5]`), and preserves diagnostic comparison when both runs failed (`exitstatus == 1`).

2. **CLI `--other-collection ""` silently falls back to `--collection`** — `scripts/ci_shards.py:385-388`
   - `main()` checks `if args.other_collection else None` instead of `is not None`. If a caller passes `--other-collection ""` (for example from an unset shell variable `--other-collection "$OTHER_COLLECTION"`), truthiness evaluates to `False` and `compare()` silently reuses `reference`.
   - **Breaking input**: `python -m scripts.ci_shards compare --collection collection.json --captures training.json --other evaluation.json --other-collection ""` where `training.json` and `evaluation.json` share the same revision and passing outcomes.
   - **Observed vs. expected**: Prints `{"outcomes_equal": true}` and exits `0`; it should fail closed with exit `2`.
   - **Lean general fix**: Check `if args.other_collection is not None` and validate/read it (e.g., `_require(args.other_collection, "missing --other-collection path")` or passing `""` to `read_json` so `OSError` triggers `parser.error`).

### Non-Blocking / Style Notes

- **Hardcoded shard range upper bound** — `scripts/ci_shards.py:267`: `set(range(1, 5))` hardcodes `5` whereas all other shard bounds use `SHARDS` (`scripts/ci_shards.py:14, 140, 145, 149, 236, 251, 320, 322, 377, 379`). Style/consistency issue today since `SHARDS == 4`; `range(1, SHARDS + 1)` matches the rest of the module.
- **Coverage gaps worth adding with the fixes above** — `tests/test_pull_request_policy.py`:
  - `test_timing_failed_runs_are_diagnostic_only` (`tests/test_pull_request_policy.py:375-397`) tests `compare(reference, [evaluation], [other])` where both have `exitstatus == 1`, but not `compare(reference, [trace], [evaluation])` (0 vs. 1).
  - `refresh`/`replay` with an empty shard carrying `exitstatus == 5` and `replay` refusing legacy `candidate` weights (`scripts/ci_shards.py:333`) are implemented and look sound, but do not have dedicated unit assertions.
  - `test_shard_default_reference_and_missing_identity` (`tests/test_pull_request_policy.py:410-436`) verifies `default_collection` against a mocked `config`; a real `--collect-only` invocation at repo root is not yet exercised in tests.
- **Workflow step condition on cancellation** — `.github/workflows/development.yml:90, 97, 105`: `if: always() && ...` runs collection/upload steps even if a job is cancelled or fails before `uv sync`; harmless for correctness (fails closed), though `!cancelled() && ...` avoids wasted cancellation-time steps.

### What Was Verified (Static / Manual Trace of Packet)

- **Legacy preservation & opt-in behavior**: `module_weights()` (`scripts/ci_shards.py:116-136`) preserves `TYPICAL_SECONDS * count + timings.get(path, 0)` when `"version"` is absent, replaces with measured `entry["seconds"]` only on exact `Counter(entry["nodes"])` match for version-1 timings, and falls back to `0.2 * count` on unseen/changed/duplicate-substituted selections. `pytest_collection_modifyitems()` (`scripts/ci_shards.py:202-223`) returns early when both `--ci-shard` and `GND_CI_CAPTURE` are absent and reads `TIMINGS` only when `--ci-shard` is set. `scripts/ci_module_seconds.json` is unchanged in the diff.
- **Rejection of failed timings**: `_successful()` (`scripts/ci_shards.py:307-311`) rejects `exitstatus == 1`, `exitstatus == 5` with non-empty `selected` (also rejected in `summarize()` at line 259), and any `"failed"` phase outcome across `setup`/`call`/`teardown` before atomic replacement in `refresh()` or scoring in `replay()`. Non-`(0, 1, 5)` exit statuses are rejected in `_capture_header()` (`scripts/ci_shards.py:238-240`).
- **Totality & bounded I/O**: `read_json()` bounds reads to `MAX_BYTES + 1`, rejects duplicate keys, `NaN`/`Infinity`, deep recursion, invalid UTF-8, and non-object roots. `_seconds()` rejects `bool`, strings, negatives, nonfinite floats, and huge integers (`10**400` via `OverflowError`). `module_weights()`, `module_shards()`, `schedule_loads()`, `_groups()`, `_validate_timings()`, and `summarize()` validate container/element types and guard floating-point sums against overflow to `inf`/`OverflowError`. `_atomic_json()` writes to a temp file in `path.parent`, replaces via `os.replace`, and unlinks on failure.
- **Cross-revision two-reference comparison**: `compare()` with `other_reference` binds `candidate` to `other_reference` (`revision`, `profile`, exact order/multiplicity in `summarize()`), requires distinct `run` IDs, equal `profile`, equal `(node, module)` multiset across the two references, and equal per-occurrence phase outcomes (subject to Finding 1 and Finding 2 above).
- **Workflow & docs alignment**: `.github/workflows/development.yml:82-111` captures shard phases on Linux push, collects `ci-default.json` on Linux push shard 1 with the exact `DEFAULT_COLLECTION_ARGS` command, uploads both artifacts with `if-no-files-found: error` and pinned `actions/upload-artifact`, and preserves all existing PR, macOS, candidate, installed wheel, and `phase2` jobs. `CONTRIBUTING.md:30-80` artifact names and `gh run download` paths (`--name` flat into `--dir`, `--pattern` into per-artifact subdirectories matching `*/*.json`) match the workflow, and explicitly withhold any hosted speedup claim.
- **Test coverage retention**: Existing tests in `tests/test_pull_request_policy.py` were preserved (`test_shards_cover_new_modules_and_preserve_order` retains its original legacy case via `_check_shard_membership(..., measured=False)` while adding `measured=True`).
- **Standing check (matchers & inputs tried)**:
  - No regexes or string splits were added in `scripts/ci_shards.py`; node IDs are never split (parametrized IDs like `a::b` and `x[y]` are preserved as `[nodeid, module]` pairs).
  - `DEFAULT_COLLECTION_ARGS` exact tuple match (`scripts/ci_shards.py:19, 176-179`): checked against reordered flags (`-p scripts.ci_shards -q --collect-only` → `False`, intentional per `CONTRIBUTING.md`), extra path/`-k`/`-o` (`False`), `PYTEST_ADDOPTS` set (`False`), subdirectory invocation (`False`), and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (passes as `True` if set externally — style/env note).
  - `if "version" not in timings` (`scripts/ci_shards.py:95`): checked against legacy dicts (`False`) and v1 dicts (`True`); a legacy module literally named `"version"` would hit v1 validation and fail cleanly with `ValueError`.
  - Phase sequence check `["setup", "call", "teardown"] if (rows and rows[0]["outcome"] == "passed") else ["setup", "teardown"]` (`scripts/ci_shards.py:292-294`): checked against passed setup+call+teardown, setup fail+teardown, setup skip/xfail+teardown, setup fail with bogus call (rejected), empty rows (rejected), reordered phases (rejected), duplicate phases (rejected).
  - CLI `--other-collection` truthiness guard (`scripts/ci_shards.py:387`): tried `--other-collection ""` → produced Finding 2.
  - `compare()` outcome check (`scripts/ci_shards.py:357`): tried `exitstatus=0` vs. `exitstatus=1` with identical passed phase rows → produced Finding 1.

### What Could Not Be Checked

- **Live local test/lint execution**: Only the review packet was supplied; `pytest` (`-k timing`, `-k shard`, full `test_pull_request_policy.py`), `scripts/test_affected.py`, `ruff check`, structural guards, and strict index checks could not be executed here.
- **Hosted verification (pending by design per r2 §9 / §10)**: Collecting real four-shard phase traces and default collection references on `main`, qualifying candidate weights on an independent hosted evaluation trace, confirming hosted maximum elapsed Linux job time ≤90% of baseline (with aggregate compute and queue delay reported separately), and confirming `default_collection: true` in the live GitHub Actions runner environment remain pending post-merge integration.

VERDICT: CHANGES_REQUESTED
