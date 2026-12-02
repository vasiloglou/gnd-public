---
milestone: extraction-growth-feedback
station: phase-GF1
scope: phase-GF1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-01
gates:
  - command: uv run pytest -q tests/test_extract_value_lists.py
    exit: 0
  - command: uv run --no-sync python scripts/test_affected.py tests/test_rf6_query_policy.py tests/test_public_extraction_prose_policy.py tests/test_rf5_review_regressions.py tests/test_extract_vocabulary.py tests/test_verify_cli.py tests/test_fidelity_stub_gate.py
    exit: 0
  - command: python3 scripts/components_index.py changed --base b89afca1 --strict
    exit: 0
  - command: .venv/bin/ruff check src/gnd/commands/extract.py src/gnd/extract tests/test_extract_value_lists.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py tests/support/pyrel_application_successors.py
    exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
evidence:
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF1-spec.md
    sha256: 1e3a143ecf75a68d6f5ebbba888caea7c9b4d62f5fe809b637953149abd80044
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/cli-successors.json
    sha256: 0e11403398478158125de29df8dfe5cb5c314ba7df3d7ec7c50a33295d3939bc
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/dynamic-query-successor.json
    sha256: 790bc5b15f12d086c0fd5a70033f899de3647e2e987fb188fe918eeb7fdb75d9
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r1/run.json
    sha256: 514375be2bc6013ff0c63176a104afc2d19077c006fbdcbdd416ffe1ebecab4d
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r1/brief.json
    sha256: 652e99278496c85f022eb3961d8782802627778ccdeb29eeb00e2af616e232ac
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r1/review.md
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r1/FINDINGS.md
    sha256: d5367cb028fc34badf9523f3f1535963701c57edbb376594d006eda6f2aa28c4
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r2/run.json
    sha256: cec94fe7533a7fc044ca7a2581ffc7f4e5f68fbd58f2192bbd37fea8bfc432ac
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r2/brief.json
    sha256: 77194e9d5499ca0c3e3282a67378ac2604771037d986346b14c9c4a93257f2b1
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r2/review.md
    sha256: 3a7b9ead4983ae0a30c0e233a766a331dbd46cf5cdf07c2dd0aacc4fc7c6bdf6
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r2/FINDINGS.md
    sha256: 4952ca64766e7e577c6633580b4f0696df43da0383700c73f46f36bf41cf58da
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r3/run.json
    sha256: 61d3479e634038947c88d54ca30f6222476a5f699b7ee18718aca9c42dd6498e
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r3/brief.json
    sha256: 15dfe6d184495fb6570457606a8b6c57e517c9083cf13ba838ce24293377751c
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r3/review.md
    sha256: 68502a49d02944708821c426221583f6d775ed9db37b00e772770b417e5cd8d8
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r3/FINDINGS.md
    sha256: 4fa3b63e7c4e863407f5ae165a294f1671eb19485d7af36f145556253b6a4b17
  - path: src/gnd/extract/guidelines.py
    sha256: fc3bdc74df6dfd9a031eea7fdbebd0d4b88f97b4d49e8c7f359658bfeca3c558
  - path: src/gnd/extract/service.py
    sha256: 8a4f6eea656486104092db4959773f20416d1abbd221b2154d55306fa846cbcf
  - path: src/gnd/skills/gnd-extract/references/extraction-contract.md
    sha256: f1a865507465ed836c3115b16b8a96eca9884771eb8ce56434246aa7d05f1d1d
  - path: tests/test_extract_value_lists.py
    sha256: 079efe79c8ce9b6476f05dd3b16bb7fab1b03c59167cd63c53af8bec1641e1fa
---

# GF1 · Labelled vocabulary in unattended extraction

The owner approved the per-declaration format and T1–T4 on December 1. The [phase spec](notes/phase-GF1-spec.md) records the ruling. Implementation is in c2c9593c and the final fact-local documentation and regression in f337175a.

## Gate output (verbatim)

    23 passed in 1.48s
    689 passed in 42.40s
    All checks passed!

T1 validates a source-grounded unattended root and checks proposed/deontic labels on each requested prose surface. T2 keeps declarations separate and tests exclusions, include origins, escaping and strict intersections. T3 authenticates every artifact against its index and compares the indexes for four flag combinations with the tagged v0.6.6 values. T4 preserves the source literal and compares verifier results in blind and disclosed modes. On the confirmed fixture the two literals give exits 0 and 1. On the proposed/deontic fixture both give exit 0. A sidecar with the wrong disclosure mode gives exit 3.

## Independent review and dispositions

The first attempt exited 1 before producing a review. The installed 0.1.24 helper corrected the Claude CLI argument handling. Claude Opus then approved in [round 2](notes/reviews/phase-GF1-r2/review.md) and [round 3](notes/reviews/phase-GF1-r3/review.md). These were two passes by the same independent reviewer. The round 2 ledger records the two reproduced wording findings. The round 3 ledger records the fact-local address clarification. All three were fixed.

Round 3's only finding concerned text added for round 2 (1 of 1). The convergence rule ends prose review here. The final reference wording and additional test case have executable coverage in the 23-test gate. The final runtime code has the bytes reviewed in round 3. The earlier review manifests name the original local commit IDs. Attribution was repaired in local commit metadata, preserving both trees byte-for-byte and retaining the original refs.

The pending attribution check (coders_tool.py check --base b89afca1 --pending /private/tmp/gf1-result-commit.txt) exited 0 with four commits checked and zero refused.

## Refactoring review

The strict dictionary and labelled disclosure share the type-wide String selector and the existing ModelIndex resolver. The extraction service computes the labelled lines once and hands them to both indexed prose writers. No additional module or checker dependency was needed.

## Boundary and open questions

All GF1 gates ran. This record covers GF1 only. The full default suite and publication remain separate. Four additional diagnostic tests failed identically in this checkout and in a Git checkout of v0.6.6 (b3083a89): the RF2 standalone PyRel output pin and MC1 T49, T50 and T51. These concern PyRel bytes, legacy exception spelling, runtime source identity and export identity. The failures are recorded as pre-existing, outside the GF1 acceptance suite. There are no outstanding GF1 findings.
