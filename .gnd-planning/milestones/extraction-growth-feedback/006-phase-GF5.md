---
milestone: extraction-growth-feedback
station: phase-GF5
scope: phase-GF5
skill: "n/a -- repository development"
date: 2026-12-01
gates:
  - command: "uv run --no-sync pytest -q tests/test_kind_growth_feedback.py::test_seed_and_replay tests/test_kind_growth_feedback.py::test_rank_distinct_templates tests/test_extract_value_lists.py::test_unattended_declaration_and_digest tests/test_extraction_feedback_growth.py::test_verified_feedback_drives_independent_additions tests/test_packaged_skills.py tests/test_disclosure_docs.py tests/test_skill_prose_sync.py --tb=short"
    exit: 0
    output: "94 passed"
  - command: "python3 scripts/components_index.py changed --base 36d8a5f8 --strict"
    exit: 0
    output: "0 to fix, 0 warnings, 0 to reread"
  - command: "uv run --no-sync pytest -q tests/test_unattended_growth_guidance.py tests/test_kind_growth_feedback.py::test_seed_and_replay tests/test_kind_growth_feedback.py::test_rank_distinct_templates tests/test_extract_value_lists.py::test_unattended_declaration_and_digest tests/test_extraction_feedback_growth.py::test_verified_feedback_drives_independent_additions tests/test_packaged_skills.py tests/test_disclosure_docs.py tests/test_skill_prose_sync.py --tb=short"
    exit: 0
    output: "126 passed in 2.11s"
  - command: ".venv/bin/python -m pytest -q tests/test_unattended_growth_guidance.py tests/test_packaged_skills.py tests/test_skill_prose_sync.py tests/test_disclosure_docs.py tests/test_kind_growth_feedback.py::test_seed_and_replay tests/test_kind_growth_feedback.py::test_rank_distinct_templates tests/test_extract_value_lists.py::test_unattended_declaration_and_digest tests/test_extraction_feedback_growth.py::test_verified_feedback_drives_independent_additions --tb=short"
    exit: 0
    output: "129 passed"
evidence:
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF5-spec.md
    sha256: 82c2b9157cb52129e1bbcad6c206be5abaa30849bcd2326a4a47c1dd249dada1
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r1/brief.json
    sha256: 89982961119808bc9d49e8a3fda352cdeb64612ff07ced94fcfd0af408b84a6f
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r1/run.json
    sha256: 3f6fdeee927ea00e1335a27133c10a67174525827900e5ac48a80992d2dd8459
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r1/review.md
    sha256: 9af121ed60faaaf5744338f164d57e87daf7b9f1828ab165d421ace441d6ef04
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r1/FINDINGS.md
    sha256: 9025d54cd69f64a70dd978817413496a79206fe14f2553913d9f8afa29bdbb4f
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r2/brief.json
    sha256: edd915ff5880a0c5e34fff15ddec68171e21678363f8b5272530e39c5594ee3d
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r2/run.json
    sha256: c7c288611e15b7f2e98280cadb222d67d52fd680f147967464857471a7bf5c6c
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r2/review.md
    sha256: 281607d9c76f750d0b3ac54bc4a8ba3ccfbaa735c655f6fcae1fd601791eebfe
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r2/FINDINGS.md
    sha256: a83fe7668fcacdb7e4e080b7dad92703f5d7405842f4b5af95eda92469285304
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF5/walkthrough.json
    sha256: e2e2a3eba96ba344f79bdc9a8614ea9ba7e470bf83be9886b925e1387ad3471f
---

# GF5 · Return reports to the grower and populate after consolidation

The delegated gate approved the paragraph in the phase spec. Implementation 06d047ef replaces one paragraph at the start of “The consolidation round” in the packaged unattended-growth reference. The host hands shape and kind reports back before the next proposal, chooses an interval around ten documents or acts earlier on the existing triggers, and uses gnd-extract to populate the consolidated model.

The combined preview was reproduced twice at digest 209440eb1242ac60771ef4051993d9c669495b29b5c54492c5c0a4adc27768b1. The shape report names the added reports fact. The seed comparison cites Work and ResearchPaper with usage 1/4. The [walkthrough](evidence/GF5/walkthrough.json) retains both report fields, the consolidation fixture, population and sidecar names, and the two next-round operation IDs. The tests exercise the three handoffs using separate frozen fixtures. The ten-document decision belongs to the host.

## Refactoring review and boundary

No refactor was needed. The skill’s existing consolidation section owns the operating instructions and the existing CLI surfaces supply the reports and extraction bundle. Automatic orchestration, migration and the wider #398 restructuring remain separate. The changed paragraph is packaged source, with no release step.

## Independent review and delegated ruling

One reviewer is one reviewer. The owner selected Claude Opus. Round 1 found the bare extraction flag failed a guidance regression and the walkthrough lacked actual evidence. Commit 8ded3a4b repaired all three findings. Round 2 confirmed those repairs and independently measured 293 passing tests. It requested that omission of each routing action fail a check, that the extraction evidence identify the verify inputs and that the complete-command wording receive a recorded ruling. The final changes at eaa7e742 meet those requirements. Each deletion failed independently, the two original index digests reproduced with relative paths, and 129 targeted tests passed. See the [first ledger](notes/reviews/phase-GF5-r1/FINDINGS.md) and [second ledger](notes/reviews/phase-GF5-r2/FINDINGS.md). The last Opus verdict applies to 8ded3a4b. Its full product paragraph is the final paragraph; the supplemental tests, evidence and ruling came afterwards. Delegated phase acceptance under auto=true.
