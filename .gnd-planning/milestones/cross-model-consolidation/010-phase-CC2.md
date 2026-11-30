---
milestone: cross-model-consolidation
station: phase-CC2
scope: phase-CC2
date: 2026-11-30
skill: "n/a -- repository development"
gates:
  - command: "pytest -q tests/test_cross_model_consolidation.py --tb=short"
    exit: 0
  - command: "pytest -q tests/test_rf1_cli_pins.py tests/test_rf6_query_policy.py tests/test_rf9_repairs.py tests/test_cross_model_consolidation.py --tb=short"
    exit: 0
  - command: "project phase guard suite with consolidation and authoring regressions"
    exit: 1
  - command: "ruff check --no-cache"
    exit: 1
  - command: "pytest -q tests/test_rf1_layering.py --tb=short"
    exit: 1
  - command: "python scripts/components_index.py --no-cache changed --base 21a3c761 --strict"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/cross-model-consolidation/009-plan-gate.md
    sha256: 227d73e9fd27d11186f01325b431ea20fea3d55f696820497eb77bef3d6e5126
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/blind/results.json
    sha256: ad5123d69eb2f89d819dec3850d9a4cac164e05b67ba9a06e94eb1add5ed54a7
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/byte-boundaries.json
    sha256: fcaa94f8eba029edf6c7ad384f436377c38dea4819b64a0a10c4cf742ec1b406
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/fable-review/basis.json
    sha256: 49e6baf72fd4abf9c12f964fec1f8b1f51e7aedeccc7426e4bab94377af77347
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/fable-review/disposition.md
    sha256: a7bc3a121441cedd5bed7111cba6674ece2b2af24040811b711f3aa29e5cfd7f
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/verification.json
    sha256: 07f090f744e8b2b500cace52926e25b6597ea272dd381419d85654b89952594e
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/issue-365/role-proposals.json
    sha256: 1658bf6567d9b53e63299947f3d3c83d7e4f9e309d3fdcde0bb826a6a01b68ba
---

# CC2 phase close

**Delegated approval (auto=true).** Commits `994f522f` and `70761702` implement the read-only consolidation and review directory. The product recovered the complete independent origin table and identical groups, role bindings, nominations, work and decisions across A+B, B+A, the reference union and the inline union. The [issue fixture](evidence/CC2/issue-365/README.md) accounts for all seven rows and the unrelated constrained note. The reviewed source replacement and both root/seed and root/root leaves retain their semantic identity across forms.

The [blind trials](evidence/CC2/blind/README.md) returned twelve valid runs. Each of five document-backed issue runs and two held-out model-only runs recovered all three required synonym pairs. Five negative controls returned their expected relations. No completed run introduced a false equivalence. Two earlier provider calls timed out and remain in the [ledger](evidence/CC2/blind/results.json). The retries used identical prompts and schemas. Fable 5.2 high returned **changes required**. Its [disposition](evidence/CC2/fable-review/disposition.md) records the implemented corrections and counterexamples.

    34 passed in 2.48s
    235 passed in 35.81s
    1 failed, 1056 passed, 2 deselected in 155.47s (0:02:35)
    1 failed, 30 passed in 3.08s

The [verification record](evidence/CC2/verification.json) identifies the historical broken link and import cycle. The complete architecture inventory and all fourteen Ruff findings match the authorized baseline. The component index reports zero outstanding changes. The single-model compatibility check reproduced all previously frozen fields and decision identities. The [byte measurements](evidence/CC2/byte-boundaries.json) include the exact 100 MiB logical and 256 MiB transport boundaries, plus their one-byte refusals.

## Refactoring review

The new routes use the existing composed-model and population loaders, ModelIndex, span verifier, and legacy discovery signals. The read-only source view binds exact input bytes. The shared decision journal owns root lineage, evidence, supersession and cumulative work.

## Open questions

CC3 must establish that a published destination recovers source answers and preserves scoped constraints. CC2 verifies the proposed source-side mappings only.
