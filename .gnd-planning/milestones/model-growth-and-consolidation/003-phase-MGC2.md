---
milestone: model-growth-and-consolidation
scope: phase-MGC2
date: 2026-12-01
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
gate:
  command: uv run python scripts/test_affected.py with the issue and structure selections below
  exit: 0
---

# Shared entity publication names

N1–N4 accepted by delegation on the milestone candidate. The [approved spec and amendment](notes/phase-MGC2-spec.md) have SHA-256 `8a93d72aeff4d4630a1d4a2fa8a6760f427a1eeb19e8829480608648e148aea5`. The MGC2 implementation is 367c0e4c with the compatibility repairs at 7030ef83 and exact inventory successor at 5f897627. The phase reviewer approved the repaired product bytes. The documented Unicode display-name residual and historical fixture coverage are in the second review ledger. An exact installed receipt can be replayed after full tree verification. A fresh publication requires the selected v3 choice for differently named entities.

## Verification

The combined selection from the default affected-test selector, plus explicit milestone and guard paths, expanded to the following files. Equivalent explicit replay:

```sh
uv run pytest -q --tb=short tests/test_authored_model_acceptance.py tests/test_carried_derivations.py tests/test_checker_families.py tests/test_conformance_payload.py tests/test_consolidation_loop.py tests/test_consolidation_measurement_review.py tests/test_consolidation_publication.py tests/test_cross_model_consolidation.py tests/test_development_scaffold.py tests/test_disclosure_docs.py tests/test_disclosure_mode.py tests/test_doctor_uninstall.py tests/test_evolve_kind_report.py tests/test_evolve_substitutions.py tests/test_identical_readings.py tests/test_install.py tests/test_inventory_pin_home.py tests/test_packaged_skills.py tests/test_pull_request_policy.py tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_source_scoped_constraints.py tests/test_verification_fixes.py
```

Exit 0, verbatim summary: **1273 passed, 2 deselected in 285.09s (0:04:45)**. Earlier failures identified the mapped-constraint fixture and one unregistered inventory lookup. Both were repaired and this run includes both. Dedicated inventory and scaffold replay: 119 passed, 1 deselected. The whole-tree Ruff check exited 1 with the same 14 findings as the baseline, verified by comparing complete concise diagnostic output. Component index strict check against origin/main exited 0. See the [cross-version results](notes/MGC2-upgrade-results.md) for the independent pre-change install.

## Refactoring and evidence

The single name decision resides in Destination. The existing reader, exact approval and filesystem recovery paths are reused. The existing model writer generates the same target IDs for both input orders. The collision list is derived from final destination types and covered by the existing effects digest. No duplicate source projection or alternate approval store was added. The two independent Claude rounds and their dispositions are in notes/reviews. The final inventory-only successor was verified by the structural gates.
