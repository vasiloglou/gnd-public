---
milestone: authored-model-consolidation
station: phase-AC1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: phase-AC1
date: 2026-11-30
gate:
  command: uv run pytest -q tests/test_consolidation_candidates.py
  exit: 0
evidence:
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/phase-AC1-spec.md
    sha256: 446ef45c961833931fcd276022308a6dbb31f36cd9b10c8923af583c34bd0f30
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC1-r1/review.md
    sha256: e590a6005137f7c613e591a7a8d10869b5831156abaef050bd72958185341ddb
  - path: .gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC1-r1/FINDINGS.md
    sha256: 47b955ea6447b8cdb89fcb95231f42899544363b033e74de98cf772a1298c1ff
---

# AC1 sample locator intake

The issue #378 YAML and JSON reproducers each exit 0. Each reports both source citations at row zero. The approved implementation reuses the validator’s integer predicate in bundle intake, discovery evidence and reviewed citation transfer.

## Gates

- Candidate suite: 32 passed.
- Consolidation candidate, cross-model, publication, nomination, widening and decision-loop suites: 203 passed in 48.08s.
- Ordinary guards: 1 failed, 879 passed, 2 deselected in 133.77s. The source-to-theory archived link fails independently on the base commit.
- Strict component index against ec8bf7bc, Ruff on changed runtime and regression tests, and git diff --check: exit 0.
- Independent Opus review: CHANGES_REQUESTED. The [disposition](notes/reviews/phase-AC1-r1/FINDINGS.md) records both findings, the doc clarification and the deferred compatibility question.

## Refactoring review

The intake, evidence and transfer readers share the existing model validator’s integer predicate. JSON-only decision and wire fields retain their exact integer contracts.

## Boundary

Publication of constrained equivalences and carried derivations remains assigned to AC2 and AC3. Ordinary model inventory still admits malformed span mappings. This phase’s structural refusal evidence covers unattended inputs. Raw plan-panel process logs remain local. The separate broad evidence and census lane was not run.

The staged attribution check, `coders_tool.py check --base ec8bf7bc --pending /private/tmp/gnd-ac1-commit-message.txt`, exited 0 with zero refusals. The final staged whitespace check excludes the digest-pinned review patch, whose blank context lines contain the unified-diff space marker.
