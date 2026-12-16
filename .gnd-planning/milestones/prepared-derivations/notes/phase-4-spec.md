# Phase 4 · Compare like-for-like workloads

## 2. Provenance

Apply plan r2 §§0–10, records 001–004 and [shared gates](../README.md#gates-for-every-phase). Answer the plan's close question with reproducible results. Retain any failed comparison. Use the C1, C2 and C3 regression suite. Keep issue 443 figures separate from this synthetic study.

## 3. Obligations

| Source | Deliverable |
|---|---|
| C4, plan §§4, 6, 9 | Deterministic compiler, public independent expected answers, 20-question comparison at both scales, 200 individually compiled references plus combined and prepared parity at each scale, raw sample evidence and threshold. |
| §§2, 5 | Runnable batch example with explicit allowance, Python reference table, release note, installed-package check. |
| §§7–10 | No backend or downstream claim, broad lanes or external publication. One measured driver and independent diff opinion. |

## 4. Standing rules

Check every result including row values, status, count and order of heads, with independently generated expected answers and a mutation that fails the comparator. Compare complete row identities without unsound type coercion. Distinguish empty, missing, refused, oversized and timed-out answers. Read documents through parsers. Keep raw samples, checksums and aggregate reproduction separate from product semantics. All timers use monotonic time. Record resource units per platform.

## 5. Goal

Every one of the 200 questions must agree across individual models, the combined model, repeated prepared calls and batches of up to 64. For the preselected 20 at each scale, median elapsed time for prepared batches including setup must be lower than repeated loading. Report the comparison even on a miss. No other performance threshold applies.

## 6. Frozen comparison

Use tools/measure_prepared_derivations.py, examples/prepared_derivations.py, docs/reference/python-api.md and docs/release-notes.md. Keep workload tests in the ordinary selection. Programmatically generate deterministic JSON, with seed 443 and counted base rows. Use 73 asserted types at both scales. Use 6200 and 620000 rows. Cap all population reads at 64 MiB. Include skew, bounded joins with maximum fanout 8, shared prerequisites, empty answers and a recursive graph of depth at most 6. Keep the outputs small enough to fit the shared 10000-row limit. Use common-core projections, multiple-path joins, anti-joins, Integer filters and counts, exact numeric terms and bounded recursion. Use a range of asserted inputs in real queries. Include selective and nonselective joins. Keep the independent expected results separate from the evaluator. Demonstrate overflow separately.

Use 60 join/projection, 40 anti-join, 40 filter, 30 aggregate, 20 exact and 10 recursive questions. Select the first 6, 4, 4, 3, 2 and 1 respectively for timing. Construct the exact same base and necessary rules in each timed arm. Build a combined model only for those 20 plus prerequisites. Separately use one combined 200-head model plus prerequisites for correctness. Keep all models individually valid. Never reuse validation stamps between models.

Run on beast-3 (Apple M5 Pro, arm64, 18 cores, 64 GiB, macOS 27.0.1) with the locked development environment. Time first, in one process with no concurrent comparison work. Alternate forward and reverse arm order. Use five repetitions on small and three on large. Each cold repetition loads the 20 individual models and whole population anew per question, constructs the typed base, computes all relations and projects each result. The combined arm uses one load and full calculation, prepared singles use one preparation and 20 calls, prepared batch uses one preparation and one call. Include setup, projection and teardown, exclude corpus generation and answer checks. Exclude constraint checking and claim comparison. Also check ordinary full dispatch outside timing. Collect stage durations, setup cost, wall time, nearest-rank p95 query latency, peak RSS, row counts, errors and hashes. Keep single-process high water distinct from per-arm attribution. For correctness only, after timing, allow up to four parallel independent jobs for the 200 individual references. Never report that throughput as timing. Combined and prepared correctness stay serial.

Use one four-hour large-run ceiling from the first invocation, including compilation, 60 timed cold calls and 200 independent references. Record the elapsed time and retain partial evidence if stopped. Never select or tune on final results. Smoke tests may use smaller inputs outside that set. Freeze input digests before evaluating. Keep raw evidence free of machine paths, temporary files, secrets or untrusted data.

## 7. Decisions

D1. Report single-process paired elapsed times, no eight-process claim. D2. Use public synthetic data and exact parity across all questions. D3. Require both thresholds, preserve every arm, and make no production speed claim. Use one pilot on an independent tiny corpus if needed.

## 8. Corpus and verification

Use the above frozen recipe. Test the generator, oracle and reporter at tiny scale. Require mutation of a result and rejection of an invalid timing data set. Show the legal terminal example can run from an isolated wheel installation in a temporary environment, without a release. Measure with the commands below in the locked remote checkout. Each must exit 0 and report complete data.

    uv run python tools/measure_prepared_derivations.py --scale small --out small.json
    uv run python tools/measure_prepared_derivations.py --scale large --out large.json


### Verification ledger

Run each command below under the default filter. Direct and additional tests cover current behavior, public inventory and focused consumers. The impact selector, full issue 171 guards, both base comparisons and strict catalog cover indirect changes. Rerun on any change to implementation, tests, fixtures, configuration or tools. Require exit 0 except the separately approved identical Ruff baseline. Keep the historical and census command on separate owner selection only. Main push owns the integrated default suite.

- `uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short`
- `uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short`
- `uv run python scripts/test_affected.py`
- `uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short`
- `uv run ruff check`
- `python3 scripts/components_index.py changed --base main --strict`
- `python3 scripts/components_index.py changed --base b40431aa20778abf21faf29636b545ec71ef21cd --strict`
- `python3 scripts/components_index.py --check --strict`
- `uv run pytest -q tests/test_prepared_derivations.py::test_raised_json_limit --tb=short`
- `uv run pytest -q tests/test_package_description.py tests/test_v61_phase2_api.py tests/test_incremental_session_measurement.py tests/test_m3_extension_preparation.py --tb=short`

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Use current controls for this scope"}}

## 9. Out of scope

Preserve the exclusions in plan §7. No changes to existing verdicts or downstream contracts.

## 10. Size

dvt-estimate {"source": [400, 900], "tests": [75, 240], "fixtures": [0, 20], "generated": [0, 100]}

## 11. Approval instrument

Bind this corpus, driver, estimate and commands in the separate phase decision. One Kimi k3.1-pro diff review with a 600 second limit. No spec panel. Require measurement, manual staged checks, review dispositions, refactoring review and a numbered record.

dvt-obligation {"id": "C4", "producer": "phase-4", "consumer": "phase-4"}
dvt-premises {"claims": {"before": {"statement": "The approved base lacks the frozen comparison tool.", "input": {"revision": "b40431aa20778abf21faf29636b545ec71ef21cd"}, "command": "uv run python -c 'from pathlib import Path; print(Path(\"tools/measure_prepared_derivations.py\").exists())'", "kind": "measured", "expected": "False\n", "observation": "probe"}}, "depends": ["before"]}
dvt-observations {"probe": {"statement": "The approved base lacks the frozen comparison tool.", "input": {"revision": "b40431aa20778abf21faf29636b545ec71ef21cd"}, "command": "uv run python -c 'from pathlib import Path; print(Path(\"tools/measure_prepared_derivations.py\").exists())'", "claim": "before", "actual": "False\n", "authorized": true, "artifact": {"path": ".gnd-planning/milestones/prepared-derivations/evidence/phase-4/baseline.txt", "sha256": "7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5"}}}
