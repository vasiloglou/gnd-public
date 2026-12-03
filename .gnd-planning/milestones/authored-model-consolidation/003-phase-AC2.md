---
milestone: authored-model-consolidation
station: phase-AC2
skill: "n/a -- repository development"
scope: phase-AC2
date: 2026-11-30
gate:
  command: uv run pytest -q tests/test_consolidation_publication.py tests/test_consolidation_widening.py
  exit: 0
evidence:
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/phase-AC2-spec.md
    sha256: a70263e1d191451649dcf396ea503884cd328dafaa5248b1bb89db8de8d38f27
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC2-r1/review.md
    sha256: 0bd137a933f393c237ad5c0380ef1564ba3591c8abb2fdd0b88c97438392394a
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC2-r1/FINDINGS.md
    sha256: 9b383bd378560b43441395b9d5e643b2e35a8526d710da9a6c537f1d16130061
  - path: .gnd-planning/milestones/authored-model-consolidation/evidence/AC2/dynamic-query-successor.json
    sha256: eb7e153a07e35d2ce5d1fadbfdec6ed1c9ba9957eb98d39365a65aad91d277df
---

# AC2 publication of carried internal uniqueness

Reviewed type equivalence now preserves each source-owned relation and its internal key when publication carries the relation in full. The JSON entity and YAML scalar regressions verify both origin projections, the ordered destination key and the checker verdict after adding conflicting rows. On the compound key, a new category preserves the passing verdict. Scalars with different units refuse preview.

## Gates

- Focused publication and widening suite, 90 passed. Final six-suite consolidation replay, 216 passed in 38.13s.
- Exact-approval probe over the newly admitted case passed. An empty decision directory and an approval bound to a different destination both refused. Source bytes stayed identical and neither destination existed.
- Ordinary 16-file guards, 879 passed, two deselected and one failed in 136.69s. The archived source-to-theory close-review link to 001-plan-gate.md also failed in an independent checkout of efb5e2cd.
- Ruff on the runtime and publication tests and the source whitespace check exited 0. The exact dynamic-query delta records five added occurrences and one removed.
- `python3 scripts/components_index.py changed --base efb5e2cd --strict` exited 0 with zero fixes, warnings or items to reread. Updated the publication and destination entries.
- Independent Claude Opus verdict was APPROVE on the archived patch. The [disposition](notes/reviews/phase-AC2-r1/FINDINGS.md) records the style observation and subsequent guard-driven edit. One reviewer is one reviewer.

## Refactoring review

None needed. Destination owns the selection and scope decision. ModelIndex supplies the declared constraint roles. The existing rule translator, source projections and destination checker exercise the translated model through their normal entry points.

## Boundary

AC3 owns carried derivations and AC4 owns combined publication and issue closure. The broad evidence and census lane was outside the phase gate. The runtime diff adds 50 lines and removes 21. The 279 added regression lines exceed the estimate because the tests construct independent sources and drive nomination, review and exact publication. The staged whitespace gate excludes the byte-pinned unified review patch.

The staged attribution gate, `coders_tool.py check --base efb5e2cd --pending /private/tmp/gnd-ac2-commit-message.txt`, exited 0 with zero refusals.
