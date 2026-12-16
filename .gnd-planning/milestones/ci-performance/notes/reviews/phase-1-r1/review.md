### Findings

#### 1. High — `compare()` and CLI `compare` cannot compare outcomes across revisions where only scheduling changed
- **Location**: `scripts/ci_shards.py:246-248`, `scripts/ci_shards.py:330-335`, `scripts/ci_shards.py:349-364`, `CONTRIBUTING.md:47-63`
- **Issue**: Plan §9 ("Hosted confirmation") requires comparing actual four-shard runs on `main` with only scheduling varied and verifying §6 outcome equality. On `main`, the baseline run (legacy `scripts/ci_module_seconds.json`) records `GND_CI_REVISION=${{ github.sha }}` (`rev-base`), while the candidate run (after updating `scripts/ci_module_seconds.json`) records a different commit (`rev-sched`). Because `compare(reference, baseline, candidate)` validates both sides via `summarize(reference, ...)` against the same single `reference`, and `summarize` requires `capture["revision"] == reference["revision"]` (`scripts/ci_shards.py:247`), cross-revision comparison unconditionally fails.
- **Concrete legal input (traced)**:
  - `reference`: `revision="rev-base"`, `profile="Linux-x86_64-3.11.9"`, `collection=[["a.py::t1", "a.py"], ["b.py::t1", "b.py"]]`, `collection_only=True`, `shard=None`, `exitstatus=0`, `phases=[]`.
  - `baseline`: 4 shards with `revision="rev-base"`, `run="100-1"`, matching `profile`, `collection`, and phase outcomes.
  - `candidate`: 4 shards with `revision="rev-sched"`, `run="101-1"`, identical `profile`, `collection`, and phase outcomes.
  - **Returned**: `ValueError("capture identity mismatch")` (CLI exits 2).
  - **Expected**: `True` (CLI `{"outcomes_equal": true}`) when `candidate` matches its own revision's complete unsharded collection reference and both references share identical `profile` and `collection`.
- **Lean fix**: Add an optional `other_reference=None` parameter to `compare(reference, baseline, candidate, other_reference=None)` (defaulting to `reference` so same-revision comparisons stay fail-closed) and optional `--other-collection` on the CLI `compare` subcommand. Validate `candidate` against `other_reference` and require `other_reference["profile"] == reference["profile"]` and `other_reference["collection"] == reference["collection"]`. Document `--other-collection` in `CONTRIBUTING.md` and add positive/negative tests (different revision with matching `other_reference` passes; mismatched `other_reference` collection/profile or missing `other_reference` fails).

#### 2. High — `refresh()` and `replay()` accept failing runs (`exitstatus == 1` / setup errors where `call` never ran)
- **Location**: `scripts/ci_shards.py:226-228`, `scripts/ci_shards.py:249`, `scripts/ci_shards.py:279-283`, `scripts/ci_shards.py:297-300`, `scripts/ci_shards.py:316-327`, `.github/workflows/development.yml:90`
- **Issue**: `.github/workflows/development.yml:90` uploads captures with `if: always()`, so red/failing CI runs also retain all four `ci-phases-*` artifacts. `_capture_header` permits `exitstatus in (0, 1, 5)` so `compare()` can compare failure/error outcomes, and `summarize()` accepts `[setup(failed), teardown(passed)]` without a `call` phase (`scripts/ci_shards.py:281-283`). Because `refresh()` and `replay()` call `summarize()` without disallowing failures, a broken run where a fixture fails in `setup` (never running test bodies) or fails early inside `call` passes validation and overwrites weights with understated durations or skews replay scoring.
- **Concrete legal input (traced)**:
  - `reference`: unsharded collection containing `["slow.py::test_big", "slow.py"]`.
  - `trace`: `exitstatus=1`, `phases=[{"index": 0, "nodeid": "slow.py::test_big", "when": "setup", "outcome": "failed", "xfail": None, "duration": 0.001}, {"index": 0, "nodeid": "slow.py::test_big", "when": "teardown", "outcome": "passed", "xfail": None, "duration": 0.001}]`.
  - **Returned**: `refresh(reference, [trace], dest)` succeeds and atomically writes `{"slow.py": {"nodes": ["slow.py::test_big"], "seconds": 0.002}}` even though `call` never executed.
  - **Expected**: `ValueError` (leaving previous bytes in `dest` untouched); only `compare()` should permit failed executions.
- **Lean fix**: Add `allow_failures=False` to `summarize(reference, captures, allow_failures=False)`. When `not allow_failures`, require `capture["exitstatus"] in (0, 5)` and reject any phase with `row["outcome"] == "failed"`. Have `compare()` pass `allow_failures=True` while `refresh()` and `replay()` default to `False`, and add negative tests in `test_timing_refresh_rejects_damage_without_replacing`.

#### 3. Medium — Untested new production paths (CLI `main()`, version-1 `TIMINGS` inside `pytest_collection_modifyitems`, and `pytest_configure` missing-identity guard)
- **Location**: `scripts/ci_shards.py:153-162`, `scripts/ci_shards.py:201-208`, `scripts/ci_shards.py:338-368`, `tests/test_pull_request_policy.py:113-408`
- **Issue**:
  1. `main()` (`refresh`, `replay`, `compare` CLI subcommands documented in `CONTRIBUTING.md:45-47`) has no tests at all (neither exit-0 JSON output nor exit-2 error paths).
  2. Every test calling `pytest_collection_modifyitems` (`tests/test_pull_request_policy.py:87-108`, `300-367`) uses legacy weights or `{}`; the `"version" in timings` path with `capture is None` (`scripts/ci_shards.py:202-203`) and real pytest sharding against a refreshed version-1 `TIMINGS` file (including fallback on changed/new modules) are never exercised.
  3. `pytest_configure` raising `pytest.UsageError` when `GND_CI_CAPTURE` is set without `GND_CI_REVISION` or `GND_CI_RUN` (`scripts/ci_shards.py:155-158`) is untested.
- **Lean fix**: Add focused tests in `tests/test_pull_request_policy.py` covering CLI `refresh`/`replay`/`compare` (positive + negative), real/plugin `pytest_collection_modifyitems` with a refreshed version-1 `TIMINGS` file (with `capture is None` and a changed/new module fallback), and `pytest_configure` missing-identity refusal.

#### 4. Low — Minor totality and documentation edge cases
- **Location**: `scripts/ci_shards.py:117`, `scripts/ci_shards.py:126`, `scripts/ci_shards.py:305`, `scripts/ci_shards.py:319-320`, `CONTRIBUTING.md:43-44`
- **Issues**:
  - **Oversized `count` in `module_weights` (`scripts/ci_shards.py:126`)**: Passing `counts={"a.py": 10**309}` raises uncaught `OverflowError` on `TYPICAL_SECONDS * count` before `_seconds(weight)` is reached (instead of `ValueError`).
  - **Non-dict mapping arguments (`scripts/ci_shards.py:117`, `305`)**: Passing a non-dict (e.g. `list` or `None`) for `counts`, `assignments`, or `costs` raises `AttributeError` instead of `ValueError`.
  - **Version-1 `baseline` self-evaluation in `replay()` (`scripts/ci_shards.py:319-320`)**: `replay` checks `candidate["run"] != measured["run"]` but does not reject a version-1 `baseline` whose `run == measured["run"]` (harmless for the current legacy baseline, minor gap for future refreshes).
  - **Multi-attempt `gh run download` example (`CONTRIBUTING.md:43-44`)**: `gh run download TRAIN_RUN --pattern 'ci-phases-*'` downloads all attempts of a re-run workflow into one directory (8 JSON files instead of 4), causing `ci_shards` to reject `--captures /tmp/ci-train/*/*.json`. Including the attempt in the pattern (e.g., `'ci-phases-*-RUN_ID-ATTEMPT-*'`) aligns the command with the prose on lines 49-50.

---

### Testable Implementation Issues vs. Hosted Verification Still Pending
- **Testable locally now (blocking approval)**: Findings 1–3 above (cross-revision `compare`, `refresh`/`replay` failure rejection, missing tests for CLI / v1 plugin sharding / `pytest_configure` guard) and the lean totality/doc cleanups in Finding 4.
- **Hosted verification still pending (expected per D1, D2, Plan §9–§10 — not a Phase 1 defect)**:
  - Collecting complete 4-shard phase captures from normal `main` pushes under the preserved legacy `scripts/ci_module_seconds.json` (appropriately left untouched in this diff).
  - Running `refresh` and independent `replay` on two separate hosted Linux 3.11 runs on the pinned revision to qualify a scheduling PR.
  - Measuring hosted maximum elapsed Linux job time (including setup and collection) ≤90% of baseline, aggregate compute, queue delay, and cross-revision outcome equality after integration on `main`.

---

### What Was Verified (Static Inspection & Manual Tracing)
- **Legacy compatibility & opt-in behavior** (`scripts/ci_shards.py:115-150`, `153-216`): Verified legacy additive weights (`0.2 * count + slow_seconds.get(path, 0)`), longest-first sorting `(-weights[path], path)`, lowest-runner tie-breaking, zero file reads when neither `--ci-shard` nor `GND_CI_CAPTURE` is set, and preservation of committed `scripts/ci_module_seconds.json` (unchanged in diff).
- **Selection-aware cost fallback** (`scripts/ci_shards.py:115-134`): Verified version-1 weights replace `0.2 * count` once only on exact node multiset match (`Counter(entry["nodes"]) == Counter(groups.get(path, []))`), and fall back to `0.2 * count` on unseen modules, changed/duplicate-substituted node IDs at equal count, or `selection=None`.
- **Validation order, complexity, and atomic writes** (`scripts/ci_shards.py:43-69`, `219-300`): Verified bounded `MAX_BYTES + 1` reads (`64 MiB`, sufficient for ~25k tests), single-pass O(N) phase/module aggregation, validation order matching spec §6 (identity/shape -> partition/coverage -> phases/durations -> sum -> atomic temp-file + `os.replace` with cleanup).
- **Workflow wiring & artifact identity** (`.github/workflows/development.yml:82-96`): Verified push-only Linux capture env (`GND_CI_CAPTURE`, `GND_CI_REVISION`, `GND_CI_RUN`), pinned `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`, collision-free artifact naming including `github.run_attempt`, `if-no-files-found: error`, and preservation of PR affected tests, macOS subset, candidate build/checksums, both wheel lanes on Linux/macOS, and `phase2` conjunction.
- **Test integrity** (`tests/test_pull_request_policy.py`): Confirmed no existing tests were deleted or weakened.
- **Standing check — matchers, discriminators, and branches checked**:
  1. `"version" not in timings` / `"version" in timings` (`scripts/ci_shards.py:94, 205`): Tried legacy dict `{"version": 1.5}` — enters v1 branch and raises `ValueError`; style/schema-versioning note only because real pytest module paths end in `.py`.
  2. `expected = ["setup", "call", "teardown"] if (rows and rows[0]["outcome"] == "passed") else ["setup", "teardown"]` (`scripts/ci_shards.py:281-283`): Tried `teardown` skipped, `xfail=""` (no-reason xfail), out-of-order phases, missing `setup`, impossible `call` after failed `setup` (all handled properly); tried `setup` failed + `teardown` passed in `refresh()` (accepted when it should fail -> Finding 2).
  3. `all(capture[key] == reference[key] for key in ("revision", "profile"))` (`scripts/ci_shards.py:247`): Tried cross-revision `compare()` with `rev-base` vs `rev-sched` (fails with `ValueError` -> Finding 1).
  4. `item.path.relative_to(config.rootpath).as_posix()` and `[nodeid, path]` pairs (`scripts/ci_shards.py:176, 200-203, 255`): Tried node IDs with `::`, `[]`, spaces, quotes, newlines, Unicode, and interleaved module ordering — no fragile string splitting or regexes over `nodeid`/paths; all preserved cleanly.
  5. `read_json` (`scripts/ci_shards.py:43-54`): Uses stdlib `json.loads` with `object_pairs_hook` and `parse_constant`; tried nested duplicate keys, `NaN`/`-Infinity`, invalid UTF-8/BOM, deep nesting, oversized payload — all rejected as `ValueError`.
  6. `_seconds` and `TYPICAL_SECONDS * count` (`scripts/ci_shards.py:26-32, 126`): Tried `True`, `-1`, `NaN`, `inf`, `-0.0`, `10**400` in durations (handled); tried `counts={"a.py": 10**309}` (uncaught `OverflowError` -> Finding 4).
  7. `test_shard_workflow_preserves_acceptance_and_capture_identity` (`tests/test_pull_request_policy.py:371-372`): Uses `ruamel.yaml.YAML(typ='safe')`, not regex over YAML; no breaking input.
  8. `gh run download TRAIN_RUN --pattern 'ci-phases-*'` (`CONTRIBUTING.md:43-44`): Tried a workflow run with 2 attempts (8 matching artifacts -> rejected by `ci_shards` -> Finding 4).

---

### What Could Not Be Checked
- **Live execution**: No execution tools were available in this review environment, so `uv run pytest`, `uv run python scripts/test_affected.py`, `uv run ruff check` (base `19a2ff23` vs candidate per `lint-ruling.md`), structural guards from `project.md`, and strict index checks were not run. All inputs above were traced statically.
- **Unincluded files**: `scripts/ci_module_seconds.json`, `scripts/test_affected.py`, `project.md`, and `AGENTS.md` were not in the supplied packet.
- **Hosted CI runs**: Actual four-shard Linux captures and elapsed times on `main` are pending integration.

VERDICT: CHANGES_REQUESTED
