# NJ1 verification commands

Commands ran from the repository root with the project virtual environment on PATH. The phase base is `6560f4400d0b8273a8e50cf02494313956f72b7c`. The working checkout also contains changes from other work.

```sh
p=.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python -m pytest -q "$p/test_shipping_scorer.py" "$p/test_calibration.py" tests/test_numeric_join_baseline.py tests/test_discover_guarded_join.py --tb=short
# 155 passed in 19.49s (exit 0)
.venv/bin/python "$p/report.py" "$p/calibration-03" > /private/tmp/nj1-close-aa-report.md
diff -u "$p/calibration-03/REPORT.md" /private/tmp/nj1-close-aa-report.md
# Both exit 0. The regenerated report is byte-identical.
.venv/bin/ruff check
# Found 9 errors. Exit 1. Two in my_rules.py, two in rules.py and five in rules_lqp.py.
.venv/bin/ruff check src/gnd/discover/{numeric_join,numeric_search}.py tests/test_numeric_join_baseline.py "$p"/{evaluation_manifest,shipping_scorer,test_shipping_scorer}.py
# All checks passed! (exit 0)
.venv/bin/ruff check --statistics src/gnd/discover/{numeric_join,numeric_search}.py tests/test_numeric_join_baseline.py "$p"/*.py
# Found 28 errors. Exit 1. Explicit inclusion of the older calibration helpers adds
# 23 unnecessary-collection-call, 3 implicit-string-concatenation and 2 import-order findings.
```

The calibration has already been measured. The audit read its records offline. The held-out packet byte check regenerated inputs and independent certificates. It did not invoke a policy on them.

## Repository guards

```sh
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python -m pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
# FAILED tests/test_disclosure_mode.py::test_t38_parity_holds_with_an_ambient_variable
# FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
# 2 failed, 864 passed, 2 deselected in 426.09s (0:07:06)
# Exit 1
```

The first failure concerns the additional `--for-growth` in the local `gnd verbalize model` help. The second concerns the missing `.agents/skills/process-phase/references/review-tool.md` link target. Both were already recorded in the NJ1 evidence before this review.
