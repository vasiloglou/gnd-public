# Phase 3 · Evaluate requested dependencies

## 2. Provenance and carryovers

Apply [plan r2](prepared-derivations-plan.md), 001, C1 and C2 records and [shared gates](../README.md#gates-for-every-phase). Keep all previous gates. Resolve opaque traces before crediting selective parity. A version 2 population can have an opaque entry in the claimed rows for a computed head. Ordinary full dispatch propagates it, even though the typed base omits those rows. Capture the affected set at preparation from the original population, without comparing claims or disclosing the opaque identifier.

## 3. Obligations

| Source | Result |
|---|---|
| §§0–4 and C3 | Take the union of all reachable heads including SCCs. Keep model-wide calculator choice and no unrelated body visits. |
| §§2, 5–7 | Preserve C1/C2, existing full modes, markers, limits, unavailability, possible rows, coverage and disclosure. |
| §§8–10 | Prove equivalence through independent full dispatch and real rule visits on the same documents. Use a counted inventory successor, a measured driver, independent review and record. |

## 4. Standing rules

Use ModelIndex, derivation_dependencies and derivation_strata. Use all clauses and positive, negative and domain atoms. Never infer intermediate heads from a leaf-only coverage closure. Use whole SCCs with the existing ordering and stopping conditions. No user-selected calculator, claim comparison, cached derived rows, relaxed limits or revalidation. Share one union per request. Test successful and refused rows as well as traversal. Document any global preflight and distinguish it from rule visits.

## 5. Goal

Every request returns exactly the requested rows and closed reasons that would survive a fresh full execution on the identical inputs. A request for two consumers of a diamond must visit their shared prerequisite once outside recursive rounds. Unrelated rule bodies must see zero visits, even when expensive. Preserve the prior public interfaces.

## 6. Design

Prepare private dependency data alongside the base and discard it at close. Use an iterative traversal over the dependency mapping to select the reachable structured heads from the validated request, including every member of each reachable recursive component. Build a reduced typed relation map for relevant inputs if compatible. Preserve internal unavailable reasons, relation coverage, empty sets and the model-wide choice of exactness and recursion. Reuse existing selective exact and stratified calculators, add an optional selection to the ordinary path and forward it to stratified execution. Omission retains full calculation. Keep incremental and checker APIs stable. Never filter solely at output. Keep full reference calculation accessible to the measurement code. For the opaque case use default safe semantics and propagate affected sources once across the full graph. Reject public exposure of intermediate rows. Update the reference with the full preflight and per-request work that remain.

## 7. Decisions

D1. Use existing strata and a reachable set. Neither a new compiler nor a per-head evaluation loop is needed. D2. Preserve model-wide calculator choice even if an unrelated branch triggers exact or fixpoint semantics. D3. Allow whole-model metadata checks, with zero visits to unrelated bodies.

## 8. Corpus and verification

Freeze the following examples as prose. Use real loaded models and independent expectations, produced via readers or builders. Combine in one model where compatible and keep separate legal models when needed.

- An asserted source {a,b} feeds a shared projection. Two siblings derive from that lower head. A multiclause head includes a row c obtainable only from an alternative. Query both siblings together. Expect a and b once each in both and one execution of the shared rule. An unrelated covered branch with substantial matching work must remain unvisited. Include empty output and an unrequested dependency.
- A derived blocker removes b by negation, leaving a. A derived domain includes an empty group with zero count. A recursive cycle reaches all expected vertices. Include an exact arithmetic failure and an opaque leaf, uncovered input and protected output. A version 2 opaque claimed row on active with concrete asserted a and b makes active opaque under full dispatch and leaves its sibling eligible complete.
- Compare with freshly loaded full relations, including availability computed separately from claim verdicts. Verify physical multiplicity, disclosure, partial and closed outcomes and full row values, including order where specified. Include a globally exact model requested only for an ordinary branch. Instrument actual clause execution in ordinary, exact and fixpoint paths. Force removal of a required edge in the selected plan and demonstrate comparator failure. Recheck independent calls and changing request order.


### Verification ledger

Run each command below under the default filter. Direct and additional tests cover current behavior, public inventory and focused consumers. The impact selector, full issue 171 guards, both base comparisons and strict catalog cover indirect changes. Rerun on any change to implementation, tests, fixtures, configuration or tools. Require exit 0 except the separately approved identical Ruff baseline. Keep the historical and census command on separate owner selection only. Main push owns the integrated default suite.

- `uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short`
- `uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short`
- `uv run python scripts/test_affected.py`
- `uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short`
- `uv run ruff check`
- `python3 scripts/components_index.py changed --base main --strict`
- `python3 scripts/components_index.py changed --base 44ff71973c12e1e7d3c0c1c8e855cf64a1e9f77d --strict`
- `python3 scripts/components_index.py --check --strict`
- `uv run pytest -q tests/test_prepared_derivations.py::test_raised_json_limit --tb=short`
- `uv run pytest -q tests/test_v70_phase4_fixpoint.py tests/test_v70_phase4_runtime.py tests/test_v70_phase3_opaque.py tests/test_v70_phase3_redaction.py tests/test_incremental_extensions_review.py tests/test_m3_extension_preparation.py tests/test_derivation_rule.py tests/test_exact_numeric_aggregates_phase1.py --tb=short`

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Use current controls for this scope"}}

## 9. Out of scope

Preserve the exclusions in plan §7. No changes to existing verdicts or downstream contracts.

## 10. Size

dvt-estimate {"source": [70, 240], "tests": [250, 530], "fixtures": [15, 170], "generated": [0, 120]}

## 11. Approval instrument

Bind this corpus, driver, estimate and commands in the separate phase decision. One Kimi k3.1-pro diff review with a 600 second limit. No spec panel. Require measurement, manual staged checks, review dispositions, refactoring review and a numbered record.

dvt-obligation {"id": "C3", "producer": "phase-3", "consumer": "phase-3"}
dvt-premises {"claims": {"before": {"statement": "The ordinary calculator has no caller selection before phase 3.", "input": {"revision": "44ff71973c12e1e7d3c0c1c8e855cf64a1e9f77d"}, "command": "uv run python -c 'import inspect; from gnd.extensions import _python_extension_calculator as calc; print(\"heads\" in inspect.signature(calc).parameters)'", "kind": "measured", "expected": "False\n", "observation": "probe"}}, "depends": ["before"]}
dvt-observations {"probe": {"statement": "The ordinary calculator has no caller selection before phase 3.", "input": {"revision": "44ff71973c12e1e7d3c0c1c8e855cf64a1e9f77d"}, "command": "uv run python -c 'import inspect; from gnd.extensions import _python_extension_calculator as calc; print(\"heads\" in inspect.signature(calc).parameters)'", "claim": "before", "actual": "False\n", "authorized": true, "artifact": {"path": ".gnd-planning/milestones/prepared-derivations/evidence/phase-3/baseline.txt", "sha256": "7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5"}}}
