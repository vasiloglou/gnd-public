# NI1 gate summary

2026-12-03. Candidate `e248cd83`. NI1 has 69 added regression-test lines and zero production lines. This is an interim record pending the repository lint disposition.

The decisions due at NI1 exit are ruled under the [delegated plan gate](../001-plan-gate.md). Version 6 is the opt-in. An unattended outer root can reuse eligible vocabularies. Unattended intermediate layers are refused. NI1-inventory.md maps acceptance cases A–H to fixtures and entry points. The proposed NI2 corpus verifies at its current pins. The v5 area loads, while the v6 paper currently exits 3 with include:declaration.

## Measured gates

The final runs used the worktree's locked virtual environment and TMPDIR=/private/tmp. The direct selector and structural selector ran separately in the default pytest lane.

| Gate | Measured output |
|---|---|
| pytest over test_mc1_model_includes.py, test_ir2_flatten.py and test_vg3_unattended_includes.py | 202 passed in 32.59s |
| python scripts/test_affected.py | 289 passed in 14.33s |
| Structural guard command from the project reference | 889 passed, 2 deselected in 202.46s (0:03:22) |
| ruff check tests/test_mc1_model_includes.py | All checks passed! |
| ruff check --output-format concise over the repository | Exit 1, Found 16 errors. Output compares byte-for-byte equal to evidence/NI1/baseline-ruff.txt. The affected files are identical to origin/main at d53a80f1. |
| python evidence/NI1/static_shapes.py from the milestone directory | chain 3 3 1 413 and wide 64 2 8 11024 |

Two earlier combined runs failed T22's existing timing ratio (6.32 and 6.42 versus a ceiling of 6); its assertions and thresholds were preserved. T22 subsequently passed alone, within the direct suite and within affected tests. The scope of the passing structural result is its exact selector.

## Independent review and refactoring

One reviewer is one reviewer. Claude Code verified the six initial repairs on the confirmation round. The confirmation identified incomplete evidence for deterministic exports, the final gate summary, case A and downstream ownership. The final test and inventory edits are newer than that opinion. Their focused and affected checks passed. The latest tests re-derive the record fields from input bytes, confirm the host and attachment owners, and compare two separate flatten commands.

No production refactoring was needed for this baseline-only phase. The test reuses the existing fixture builder and CLI helper. The static workload generator stays with the milestone evidence.

## Remaining gate

Whole-repository Ruff is still red. Fourteen diagnostics occur in the receipt-managed dev-tools scripts. The current upstream release is already installed, and the upstream default branch had no later commits when checked. Two other diagnostics are in tools/check_skill_upgrade.py. No lint exclusions or phase-completion ruling have been added.
