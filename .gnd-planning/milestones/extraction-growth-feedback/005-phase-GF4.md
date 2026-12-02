---
milestone: extraction-growth-feedback
station: phase-GF4
scope: phase-GF4
skill: "n/a -- repository development"
date: 2026-12-01
gates:
  - command: ".venv/bin/python -m pytest -q tests/test_growth_feedback_repairs.py tests/test_lx1_flattening.py"
    exit: 0
    output: "42 passed"
  - command: "python3 scripts/components_index.py changed --base 20457ea6 --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: ".venv/bin/ruff check . --output-format concise"
    exit: 1
    output: "14 baseline diagnostics in receipt-managed scripts; identical to pre-milestone baseline"
  - command: ".venv/bin/python -m pytest -q tests/test_growth_feedback_repairs.py tests/test_lx1_flattening.py tests/test_go2_operation_outcomes.py tests/test_lx4_literature_interop.py tests/test_rf5_commands.py tests/test_rf6_query_policy.py --tb=short"
    exit: 0
    output: "406 passed"
evidence:
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF4-spec.md
    sha256: 8a542b5da38a4452489281b1e1eec4354321624cb31a443d3a42aadbbd875c24
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r1/brief.json
    sha256: f58507a8da71f998aa6d9269e1dc90db1f83fd779304d3a608cc76054e52da43
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r1/run.json
    sha256: 8409babf9f125d0939d9d40565f55eb9b7c83190ea315fd878ea5311ebc5adf5
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r1/review.md
    sha256: d938558099786d4a6dbec4d235a7bda277ae402bfb81c32727902c905fd02f7d
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r1/FINDINGS.md
    sha256: 0f8c1c4d7e27b4d4c462c0739a56ad7d9c011211d8fa9c569f526bff7956a3d9
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r2/brief.json
    sha256: 016edef64f408a295b8b22c1d742d185639ed0e7a748c2991fd2f14f684bbc4a
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r2/run.json
    sha256: fd76f8d58842d3f874271bf86cd11bf223e3efadc0bf438d4ed2a437b4545c89
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r2/review.md
    sha256: a3142f7432d2dd8319ee70f0625f419e2619da9a5489fda5c8db62b8cce99965
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r2/FINDINGS.md
    sha256: b3650a4726e2374b71b6dd787251c33c4d6ee8178c98aebf8661f2801dd07298
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/cli-successors.json
    sha256: 78c07325ce431793614be9871cf5bf718684605a2baf414760c110c7b37a1bd6
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/dynamic-query-successor.json
    sha256: ca513a100f2ec53567c9ca41bb194258ff76e8aac5c1b4665e069c77a11065be
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/local-verification.md
    sha256: 7dfae3a380a590028b18fc3ce188bce3f4ae385b2db1cb4ca734929a85dbad50
---

# GF4 · Ordinary no-change refusal and digest-selected verification

The delegated spec covers D1–D2 and A1–B5. Implementation e4d7b31c addresses both should items. The public comparison is in [local verification](evidence/GF4/local-verification.md).

For #401, redundant changes, serialization differences and cancelling operations refuse with exit 3 before blast-radius construction. Genuine changes still preview and invalid preimages retain their earlier diagnostic. When requested, the operation report identifies the whole-proposal refusal and retains the individual policy verdicts.

For #404, verification uses the root digest to select a unique index; relative, absolute and renamed same-byte roots verify identically. Two matching indexes refuse. Composed and reference-bearing models retain the ordinary loader policy, and pinned dependencies and projection bytes remain checked. The population's model field is compared to the extraction-time spelling in the verified header.

One reviewer is one reviewer. The owner selected Claude Opus. [Round 1](notes/reviews/phase-GF4-r1/review.md) requested changes. The original 1,134-test affected selection missed the LX4 temporal regression. The [ledger](notes/reviews/phase-GF4-r1/FINDINGS.md) documents all five repairs in 00291b4c. The expanded repair selection passed 406 tests. The first launcher attempt produced no review. The released helper successfully launched both reviews.

## Refactoring review

The preview and no-change paths share the same operation verdict calculation. Composed byte verification reuses the ordinary path-aware model loader and the existing digest capture. The named artifact route continues to use bounded reads. No additional structural change is required.

## Boundary

The unique-index search is bounded to 4,096 directory entries and 256 indexes of up to 1 MiB each. Corrupt or oversized evidence can still refuse. An identical root with changed included bytes is insufficient to verify. This work gives no release or publication authority.

## Final repair ruling

[Round 2](notes/reviews/phase-GF4-r2/review.md) approved the runtime repairs, exercised include and reference-population paths and measured the distinct policy outcomes of a cancelling proposal. The [ledger](notes/reviews/phase-GF4-r2/FINDINGS.md) records the final wording fix at 0bdfb3b3, the bounded-file policy and deferred diagnostic and narrowing work. The final sentence correction is verified against the executable outcomes and received no further Opus opinion. Both #401 and #404 pass their public gates. Delegated acceptance under auto=true.
