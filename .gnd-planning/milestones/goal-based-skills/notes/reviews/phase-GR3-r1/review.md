# GR3 r1 review: the six goal-based skill entries

All 37 SHA-256 values in the brief match the files on disk, so I reviewed the bytes the brief names. I changed nothing in the repository. To test some cases I made two throwaway copies under `/private/tmp`: `gr3-base-review` (the base commit) and `gr3-head-shallow` (the current tree without git history). I edited only those copies.

## 1. Findings

**F1 (important): the command fixtures the spec requires are missing, and nothing tests the rules in the six new entries.**
- **Where:** `phase-GR3-spec.md:27-29`; `src/gnd/skills/gnd-build/SKILL.md:10`, `gnd-review/SKILL.md:8`, `gnd-experiment/SKILL.md:8`, `gnd-adopt/SKILL.md:61`.
- **What's wrong:** the spec asks for:
  - command fixtures for adoption validation, a targeted preview, conformance-only against a drifted tree, a nonaccepted session disposition and profile selection;
  - an offline test of review command selection;
  - tests on both sides of every split.

  The only test that mentions the new entries is the link and name inventory in `tests/test_packaged_skills.py`.
- **Consequence:** the rules that define these entries can be deleted without any test noticing.
- **Reproduce:** in the scratch copy I removed four rules:
  - "Report drift and stop. Regeneration needs its own request." from gnd-build;
  - "or explicitly selected `--effort medium`" from gnd-review;
  - the exit-15 sentence from gnd-experiment;
  - the `gnd validate` gate from gnd-adopt.

  Then `pytest tests/test_packaged_skills.py tests/test_skill_prose_sync.py tests/test_skill_migration.py tests/test_goal_knowledge_workflows.py tests/test_adopt_migration.py` gave **233 passed**.

**F2 (important): two fixture tests now need git history and fail on a depth-1 checkout.**
- **Where:** `tests/test_judge_fact_types_skill.py:805-807` and `tests/test_model_multivalued_skill.py:824-828`.
- **What's wrong:** both tests now run `git show 0c2b23fe:…` and `git show b7dfc9b1^:…`. Before this change they read the working tree.
- **Consequence:** `.github/workflows/development.yml:61` checks out with `fetch-depth: 1` on push, then runs the whole `pytest` suite. In that job both tests fail with `fatal: invalid object name`.
- **Reproduce:** in the history-less copy of the current tree, `pytest -k "t13 or t14"` failed both t14 tests. On the same base copy, both t14 tests passed. T13 already failed there at the base, so it is not new.

**F3 (pre-existing, made worse): the pinned list of repository skill links has fallen behind the package.**
- **Where:** `REPOSITORY_LINK_TARGETS` in `tests/test_doctor_uninstall.py`.
- **What's wrong:** GR2 left 5 skills out of that list. GR3 adds 6 more links in each discovery root (12 entries) without updating it. Both roots now carry 11 links each that the list doesn't name.
- **Consequence:** five `test_doctor_uninstall` tests are red, and the "package-link checks" the spec asks for do not pass. None of the goal-based-skills milestone notes mentions this failure.
- **Reproduce:** run `pytest tests/test_doctor_uninstall.py`. The same 5 tests fail at the base and at the current tree. The diff grows from 5 missing names to 11.

**F4 (style, test integrity): T13 now compares two fixed commits, so it can never fail.**
- **Where:** `tests/test_induce_skill.py:453`.
- **What's wrong:** `_frozen_diff(ROOT, "abb86df5")` compares IS1_BASE against abb86df5. No edit to the working tree can change that result.
- **Consequence:** the test is still named "no frozen skill differs from the IS1 base", but no longer checks it. At the base this test was already failing: gnd-extract, gnd-render-doc, gnd-review-panel and gnd-update-review-panel differ from 1e6083f3. This change replaces that failing check with one that always passes instead of retiring it openly. Similarly, the multivalued t14 test is still named "…binds… the current sources" but now binds only historical bytes.

**F5 (style, from the standing check on code fitted to examples): the new anchor test accepts a link to a heading that no longer exists.**
- **Where:** `tests/test_skill_prose_sync.py:58`.
- **What's wrong:** it only checks that the literal `references/review-contract.md#3-the-six-active-reviewer-policies` appears in the full panel's skill file.
- **Input that breaks it:** rename the contract heading to `## 3. Active reviewer policies`.
  - Result: `test_skill_prose_sync.py`, `test_packaged_skills.py` and `test_update_review_harnesses.py` all pass (96 passed).
  - Expected: a failure, because the anchor links in `gnd-review-panel/SKILL.md:17` and `gnd-update-review-panel/SKILL.md:182` now point nowhere.
- **Also:** `RELATIVE_LINK_RE` only captures links that start with `](../`. The new sibling link `references/…` is therefore never added to the link inventory or checked.

**F6 (style): the docs still disagree about MVP-fast.**
- **Where:** `references/csdp-workflow.md:406` and `USAGE.md:45-52`.
- **What's wrong:** in the csdp-workflow table, the output column still says `guided | one-shot` while the next column says MVP-fast opens with a dialogue. In USAGE.md, the new sentence making MVP-fast the default sits under the heading "Guided mode (default…)", and the pivot table still says "Confirm `guided`". No document says which `source.mode` value MVP-fast records.
- **Consequence:** the requirement that the three mode descriptions agree (spec obligation F7) is only partly met.

**F7 (style): the new calendar-day sentence suggests some temporal models are supported.**
- **Where:** the calendar-day sections of gnd-codegen, gnd-conformance, gnd-extract and gnd-render-doc.
- **What's wrong:** "Report exit 3 for an unsupported temporal model" implies these commands accept some temporal models. `representation-format.md` (around lines 1799–1801) says these commands refuse every temporal model at exit 3.
- **Consequence:** none at runtime, because the CLI refuses anyway.

## 2. What I checked and found true

- **Changed tests:** the five changed test files pass (294 passed). The GR1 and GR2 route tests pass (69 passed: `test_skill_migration`, `test_goal_knowledge_workflows`, `test_public_*_routes`, `test_si1_seeded_routes`, `test_public_legacy_codegen_pins`).
- **Broader run:** of about 1,680 related tests, 9 fail. All 9 fail the same way on the base copy (doctor_uninstall ×5, invocation_guards ×3, model_query_migration ×1), so none comes from this change.
- **Commands named in the new entries exist:**
  - `gnd review panel-light --effort {high,medium}`
  - `gnd import rai-orm`
  - `gnd exp init/run/close`
  - `gnd validate`
  - `gnd export ilp`, which `gnd-export/SKILL.md:47` documents
  - `update_harnesses.py --check`, which is an inspection-only mode
- **Anchors:** `#3-the-six-active-reviewer-policies` and `#calendar-day-terms-v71` resolve. The old Step-0 anchor id is kept.
- **Review contract §3 keeps the facts removed from the panel entry:** every model ID, the GLM credential projection (including `ZAI_API_KEY`), the auth-failure envelope and the no-downgrade rule.
- **Provenance:** "first five sources" matches `recovery-contract.md:167`.
- **Legacy entries:** gnd-adopt still has its once-only rule in the body, and gnd-induce still routes to `--type-evidence`.
- **Install state:** `gnd doctor --project` reports `current=33` for both `.claude` and `.codex`. The link targets in the two roots are identical.
- **Matchers from the standing check:**
  - `revision += "^"` for `tools/record_judge_sessions.py` is correct: the test passes and matches the commit message.
  - `_frozen_diff` with fixed revisions is covered in F4.
  - The literal check in prose_sync is covered in F5.
  - `RELATIVE_LINK_RE` against a sibling `references/` link is covered in F5.
  - No new regular expression parses structured text.

## 3. What I could not check

- **Live blind routing:** still pending. The discovery README says no responses have been recorded, and I am not blind to the answer key.
- **A real GitHub depth-1 run:** I simulated it with a copy that has no git history.
- **The full default suite and Linux/macOS CI.**

VERDICT: CHANGES_REQUESTED
