# Questions feedback · amendment 1 to D7

On December 14, 2026 the owner directed “Amend D7 to require zero new failures against the pinned base and continue in auto.” This replaces the inherited-failure conditions in §§3, 9 and 10 D7 of [r3](questions-feedback-plan.md), SHA-256 `f035c5f1a518167c78287ea9f8ebd4335ef10872a5426f906fcb65af26d2d37a`. The seven phases, product obligations, independent reviews, raw commands, slow cadence and all other gates stand.

## Gate for each phase and close

Pin `BASE` to a clean detached checkout of `507ee843711a1874e13d95b96a9de3f4b17ac220` (PR 441). Never advance this comparison with the branch. Retain the entire lint and structure selections, including the scaffold test. Record their real exits. Apply the following additional command from the candidate checkout, with BASE set to the directory above.

```sh
uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
```

Require exit 0. The command compares the whole repository on both sides with the same tools. Require a valid pin, identical check definitions and complete results. Any inspection or execution error fails the gate.

- Run `ruff check --output-format json` in both roots. Compare multisets by relative path, rule, message, reported source and position within that source. Allow line movement of unchanged code. Any unmatched candidate occurrence fails, even if total failures decrease.
- Use the scaffold's document reader, retained origins, byte pins and exceptions to enumerate every missing local link by referring path and target, including duplicates. Check required files and bootstrap assertions too. Compare the multisets. Only the same missing references may explain failure of `test_reference_closure_and_declared_bootstrap`. Any other failing node, exception, missing input, changed pin or failed assertion blocks the gate.
- Test the comparison with at least one substituted diagnostic and one new broken link in an already failing document. A lower aggregate count cannot cancel either. Recheck on changes to compared files or tooling and on the final integrated tree.

The raw commands `uv run ruff check` and `uv run pytest -q tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short` both exited 1 in the independent pinned worktree. Ruff reported 116 errors. The first scaffold failure points to the predecessor's unpublished intake. Preserve all historical documents. Repository maintenance owns the inherited residuals before release. A passing comparison establishes zero added failures only. It confers no general waiver or publishing authority.
