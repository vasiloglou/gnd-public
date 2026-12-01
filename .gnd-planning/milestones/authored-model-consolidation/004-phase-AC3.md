---
milestone: authored-model-consolidation
station: phase-AC3
skill: "n/a -- repository development"
scope: phase-AC3
date: 2026-11-30
gate:
  command: .venv/bin/pytest -q tests/test_carried_derivations.py --tb=short
  exit: 0
evidence:
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/phase-AC3-spec.md
    sha256: 6105a618a9a25b66d9c4e8b608987fb10c3cc273a8301397b5ddbc44209075b4
  - path: .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/rate.orm.yaml
    sha256: fbfdc74bf83736780412d1487e7ee508f0b1f3ace5873fc3938f4d5bd75fcdf7
  - path: .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/results.jsonl
    sha256: a1b852de3ea2392ef0664c4fa0cdbdc52fdfbb15bab65e81d786ab706abebd0f
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC3-r1/review.md
    sha256: 78dc5088037c22a1cf5632204507783b2bb2c12eb6a69650b444d2e71d83c019
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC3-r1/FINDINGS.md
    sha256: ad7d80ad5377a97db33cd562d25160bea8dce7d33c71b01ce3ad194dda63ac0d
---

# AC3 · Carry and verify source-owned derived facts

The owner approved the phase spec and its evaluator fixture and selected one Claude Opus diff review. Source-owned rules retain their authored syntax, signed dependencies, explicit aggregate domains and origin after publication. Recovery inverts the destination fact names, checks the ordered rule tree and explicit dependencies, and compares claimed samples with computed answers. An operand mutation that preserves a sample's answer fails recovery.

## Gates

- The direct public and builder regression suite passed 17 cases. The builder regression independently reproduced the blanket refusal at 08701c68.
- Nine consolidation and evaluator test files passed all 260 cases on the corrected code. The frozen standalone replay produced byte-identical evidence.
- JSON and YAML publication preserved source rates 3 and 2, then 1 and 2 after updating A. When both rates were 3, each origin retained its own row. The checker verified the original issue fixture's derived citation, and preview refused a contradictory citation. An uncomputable relation with a cited claim reports its original evaluator reason.
- Ordinary guards reported 879 passes, one failure and two deselections. The archived source-to-theory reference failed independently at 08701c68. The separate standalone PyRel byte pin flagged by the reviewer also failed with identical bytes at the base and on this branch.
- `python3 scripts/components_index.py changed --base 08701c68 --strict` exited 0. Ruff on the changed runtime and regression file and the staged whitespace check exited 0. The whitespace check excludes the digest-pinned unified patch.
- Independent Opus verdict was CHANGES_REQUESTED. The [findings ledger](notes/reviews/phase-AC3-r1/FINDINGS.md) records both dispositions. The corrected diagnostic and supplemental tests were verified locally. One reviewer is one reviewer.

## Refactoring review

Reference populations now bind once during destination validation. Measurement, derived sample verification and reference-row rendering reuse that binding. The implementation reuses the grammar's atom iterator and existing typed row identity. No new module or public API was needed.

## Boundary

AC4 owns the three-root, seven-equivalence workload, reversal checks and full-suite result. Private reporter data was unavailable. The release tag and milestone close remain pending. The optional evidence and census lane was outside the AC3 gate.

The staged attribution check `coders_tool.py check --base 08701c68 --pending /private/tmp/gnd-ac3-commit-message.txt` exited 0 with zero refusals.
