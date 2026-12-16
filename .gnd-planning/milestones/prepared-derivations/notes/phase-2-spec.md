# Phase 2 · Prepare one private evaluation snapshot

## 2. Provenance and carryovers

Apply the [approved revision](prepared-derivations-plan.md), [001](../001-plan-gate.md), plan dispositions, [shared gates](../README.md#gates-for-every-phase) and the C1 record. Verify C1 and the milestone's first example again. Keep the loader contract, disclosure and model-specific stamp. Read all of §2, including review amendments, before coding.

## 3. Obligations

| Source | Result and discharge |
|---|---|
| §§0–4, C2 and issue 443 | Open one model and population by path. Count calls and exercise the lifetime in §8. |
| §§2, 5–7 | Compute all structured heads each time. Preserve ordinary, exact, opaque and recursive dispatch and public policy. Separate claims and conformance. |
| §§8–10 | Run the approved ledger, use one measured driver and independent diff review, record evidence and costs. Leave selective execution to C3 and measurement to C4. |

## 4. Standing rules

Use ModelIndex and the actual extension helpers. Keep runtime imports in their mapped layers with zero allowances. Exercise every new refusal and policy branch with a discriminating control. Use parser-generated documents and independent literals for expected results. Preserve output shapes, scalar identity, multiplicity, coverage and warnings. Expose no relation object or mutable internal row.

## 5. Goal

A client can open a validated pair once, evaluate at least 100 times and close it. A second snapshot over changed files must see its own data. No per-query validation, full hashing, base reconstruction or claimed-row comparison.

## 6. Design

- Add api.prepare_derivations(model, population, *, max_input_bytes=None). Accept only str or text PathLike, resolving both and checking the option before file I/O. Refuse unsupported reference contexts. Use load_model and load_population(model=..., max_input_bytes=...), check matches_validation_marker exactly once, then build private typed base relations. Retain only what the snapshot needs. Never share a stamp across models.
- Keep the service private and register its home in tools/gnd_layers.json. Extend the Python reference, public export inventory and disclosure inventory with the actual entry points. The session/check API includes claims and verdicts and cannot implement this contract. Reuse the selection validator and the established disclosure mode gate. Keep extension calculations in extensions.py, sharing the model-wide dispatch and opaque propagation policy with the current calculators. Avoid a second evaluator.
- Support context entry/exit, explicit idempotent close and evaluate(*, fact_types, max_rows=1000, unredacted=False). Fail fast on concurrent/reentrant use, including close during evaluation. Release state on close. A calculation error releases the busy guard and discards only request-local state. Handle invalid requests before calculation. Respect disclosure per call, including strict mode.
- Follow §2's ordered results and reasons exactly, including protected dependencies, possible data, domain errors and budget accounting. No derived cache across calls. Never truncate a relation. Return fresh rows and a stable list in request order. Document exception and lifetime rules.

## 7. Decisions

D1. Own the loaded objects privately instead of copying caller objects on each request. D2. Use the full calculator on each request as a C3 control. D3. Fail fast on contention. Waiting would admit reentrant deadlocks. No CLI, worker, certification or native lane.

## 8. Corpus and verification

Use the public checked-extensions fixture generator for an enabled input, active and eligible heads. With covered rows a and b, expect both IDs on either head, independently of a contradictory claim. With a shared two-row budget, the second head has output-limit. With uncovered inputs expect unavailable/incomplete-coverage. With protected inputs expect protected even when no rows exist. Expect unknown and asserted names to have unavailable/unsupported-head. Replace the pair after open with rows c and prove the first retains a and b. Independently verify a covered empty input, over-budget followed by smaller result, opaque input, exact failure and invalid references. Use file replacements and counters at the actual lookup owners across 100 requests. Demonstrate failures before crediting the comparators.

Check validation/marker/preparation counts, model and population loads and file reads, repeated requests and two separate snapshots, caller result mutation, busy/closed/context/error cleanup and invalid requests. Use both explicit and default disclosure with protected dependencies. Test open with a padded 10485761-byte population, exact and too-small bounds and invalid options. Keep C1 guards green. Exercise real legacy, exact and recursive dispatch. Retain the existing check_with_extensions tests as policy controls.


### Verification ledger

Run each command below under the default filter. Direct and additional tests cover current behavior, public inventory and focused consumers. The impact selector, full issue 171 guards, both base comparisons and strict catalog cover indirect changes. Rerun on any change to implementation, tests, fixtures, configuration or tools. Require exit 0 except the separately approved identical Ruff baseline. Keep the historical and census command on separate owner selection only. Main push owns the integrated default suite.

- `uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short`
- `uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short`
- `uv run python scripts/test_affected.py`
- `uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short`
- `uv run ruff check`
- `python3 scripts/components_index.py changed --base main --strict`
- `python3 scripts/components_index.py changed --base d868fa94c24b7df379762b8395aad5c6e014619f --strict`
- `python3 scripts/components_index.py --check --strict`
- `uv run pytest -q tests/test_prepared_derivations.py::test_raised_json_limit --tb=short`
- `uv run pytest -q tests/test_v61_phase2_api.py tests/test_exact_numeric_aggregates_phase1.py tests/test_incremental_extensions_review.py tests/test_derivation_covers.py --tb=short`

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Use current controls for this scope"}}

## 9. Out of scope

Preserve the exclusions in plan §7. No changes to existing verdicts or downstream contracts.

## 10. Size

dvt-estimate {"source": [190, 350], "tests": [240, 420], "fixtures": [0, 20], "generated": [10, 180]}

## 11. Approval instrument

Bind this corpus, driver, estimate and commands in the separate phase decision. One Kimi k3.1-pro diff review with a 600 second limit. No spec panel. Require measurement, manual staged checks, review dispositions, refactoring review and a numbered record.

dvt-obligation {"id": "C2", "producer": "phase-2", "consumer": "phase-2"}
dvt-premises {"claims": {"before": {"statement": "The approved base lacks a prepare_derivations entry point.", "input": {"revision": "d868fa94c24b7df379762b8395aad5c6e014619f"}, "command": "uv run python -c 'from gnd import api; print(hasattr(api,\"prepare_derivations\"))'", "kind": "measured", "expected": "False\n", "observation": "probe"}}, "depends": ["before"]}
dvt-observations {"probe": {"statement": "The approved base lacks a prepare_derivations entry point.", "input": {"revision": "d868fa94c24b7df379762b8395aad5c6e014619f"}, "command": "uv run python -c 'from gnd import api; print(hasattr(api,\"prepare_derivations\"))'", "claim": "before", "actual": "False\n", "authorized": true, "artifact": {"path": ".gnd-planning/milestones/prepared-derivations/evidence/phase-2/baseline.txt", "sha256": "7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5"}}}
