I've reviewed PR #408 against issue 398. The PR's tests and builds reproduce. But issue 398 is only partly done: several contradictions it reported are still in the shipped text, and the PR's evidence was gathered on a tree older than current `main`.

Both files named in the brief match their SHA-256 hashes, and my checkout is at `7086e908`. I edited nothing in the repository; scratch builds, a trial merge and venvs went under `/private/tmp`.

## 1. Findings

**F1. The branch is not based on current `main`, so the evidence describes a tree that won't be merged.**
- `d85962d5` (the base, which merged #407 and set v0.6.8) is not an ancestor of HEAD. The merge-base is `48a67056`, and the branch still builds 0.6.7.
- C5, C3–C4 and C6–C8 were all measured on that pre-#407 tree. The tested wheel `99ea4d05…` cannot be what ships: merging bumps the version to 0.6.8 and brings in #407's code.
- I merged `d85962d5` into the head in a scratch clone. It merges with no conflicts, the version becomes 0.6.8, and 557 focused tests pass. The fix is to rebase or merge `main` and re-record the evidence.

**F2. `docs/how-to/grow-a-model.md:7, 90–94, 216` still route corpus growth to `gnd-model-evolve` (this is issue F2).**
- Line 3 now says to use `gnd-ontology`. The worked prompts still say "Use gnd-model-evolve on growth/model.orm.yaml with the additive policy".
- `gnd-model-evolve` is now described as "Legacy model-evolve procedure for gnd-change", which is the targeted-edit route.
- A user who copies the prompt grows the model with no scheduled checkpoint. That is the #396 failure the issue reported. I found this by reading only.

**F3. `src/gnd/skills/gnd-model-from-text/USAGE.md:92` and `:164` contradict the new mode rules (issue F7, quick fix 7).**
- Line 92 still says "Pick Guided or One-shot. Default = Guided." MVP-fast is not offered at Step 0.
- Lines 45–53 of the same file, `csdp-workflow.md:35` and `gnd-model` all say MVP-fast is the default for a prototype slice.
- Line 164 still says "Five-source", while `provenance-and-modality.md` says seven.
- The plan's F7 gate ("verifies interactive mode defaults") misses this. An agent reading USAGE gets two different defaults. I found this by reading only.

**F4. `src/gnd/skills/gnd-adopt/SKILL.md:52` still contradicts `gnd-model-from-code/SKILL.md:95–98` on `imported` (issue F8, quick fix 6).**
- gnd-adopt still says mapped requirements "become `imported` provenance".
- gnd-model-from-code still says `imported` is "forbidden in recovery".
- `gnd-model` now chains the two procedures ("Finish recovery before mapping requirements"), so the conflict now sits inside one route. Neither file says which rule applies to the adopted model. The added `gnd validate` gate (`gnd-adopt:61`) is present and tested. I found the contradiction by reading only.

**F5. `docs/agents/index.md`'s "Every skill, by outcome" table lists none of the 11 new skills (issue F11).**
- It still omits `gnd-authoring` and `gnd-consolidate`, the two the issue named.
- A sentence points readers to `skill-migration.md` instead.
- The issue asked for this catalog to be generated from, or tested against, the descriptions. The new installed check covers only `skill-migration.md`.

**F6. `gnd-update-review-panel` still installs for every user (issue F9, quick fix 8 – a deliberate deviation in the plan's GR4).**
- Its description is still the full maintainer workflow, but its body now only says "From the matching GND checkout, open `tools/review-panel-maintenance.md`".
- In my held-out test, Claude chose this skill for "Upgrade the Codex and Gemini CLIs our panel uses". A user who installed from a wheel has no checkout, so the skill cannot complete for them.
- This is acceptable as an owner decision, but the issue's request is not delivered.

**F7. The C2 routing evidence is a tuned score, not a blind one.**
- The same 46 prompts were used in three rounds while the descriptions were edited between rounds. The GR3 README says so ("after tuning").
- Some description clauses target specific failed cases, for example the "(including schema import in gnd-model)" clause in `gnd` and the "questions about how to import SQL or DDL" clause in `gnd-model`.
- The evaluation instruction also gave hints real hosts don't get: "use 'repository tooling'" for maintainer operations and "canonical skill name".
- Behaviour may still generalise; see section 2. The claim's wording overstates the evidence.

**F8. `docs/release-notes.md` has no entry for the restructure.** The PR adds only an anchor. Users upgrading get 11 new skills and changed legacy texts with no release note. This is minor.

**F9 (style). `tests/test_skill_migration.py:175` (`reference_links`) counts only `blob/main/...` URLs.**
- If a rendered link to a fixture reference target is re-pinned to a tag or SHA, as release notes already do with `blob/v0.6.8/...`, it drops out of the observed set.
- The check would then report "linked reference targets missing" although the anchor still resolves. I found this by reading; I did not run a breaking input.

**F10 (style).**
- `gnd-model-from-text/SKILL.md:12` sends standalone work to the legacy `gnd-authoring` rather than `gnd-formalize`.
- Issue principle 7 ("use when" / "not for" lists, enforced by a test) is not met. The descriptions of `gnd-change`, `gnd-build`, `gnd-review`, `gnd-learn` and `gnd-experiment` name no sibling to use instead, and no test enforces it.

## 2. What I checked and found true

- **C1:** 33 directories ship, the 22 baseline names are a subset, and `test_packaged_skills` pins exactly 33.
- **C3/C4:** I built v0.6.5 from its tag and the HEAD wheel, then ran `tools/check_skill_upgrade.py`. Copy and symlink modes both went 22→33 on the Claude and Codex trees. A local edit survived install, a repeated install wrote nothing, uninstall with an edit exited 10, and clean uninstall left only unmanaged content. I did not rerun the trial from `48a67056` (the JSON records it).
- **C5:** I built a wheel from `git archive HEAD` and got the recorded SHA `99ea4d05…` exactly (subject to F1).
- **C6:** the `zensical build --strict` passed; `check_docs` reported "20595 local links/assets/anchors checked"; and `python -O -m tests.test_skill_migration . --installed` exited 0 against a non-editable install.
- **C7:** the 17 affected test files gave 1191 passed and 1 deselected.
- **C2, beyond the tuned corpus:** I gave Claude Opus 12 new prompts with a neutral instruction and the same catalog. All 12 routed sensibly. "Build an ontology from these 200 conference papers" went to `gnd-ontology`, two separate models to `gnd-merge`, a Postgres dump to `gnd-model` via rai-orm, and bare "Use gnd-model-from-text on these meeting notes" to the `gnd` router with a clarifying question.
- **Code fitted to its examples:**
  - `CatalogTables`: link-wrapped code cells are still collected.
  - `GuidePage`: the code-line anchor exclusion works, per the included fixture test.
  - `host-replay.md` `next_round`:
    - an overdue count returns `incomplete`;
    - a final partial interval returns `review`, then `verify`;
    - a completed list longer than the inputs returns `reconcile`.
  - `reuse_counts`: duplicate support digests are deduplicated by set intersection.
  - None of these broke on the inputs I tried. The only matcher problem found is F9.
- The `publication.py` and `publication_model.py` "removals" only show up in a two-dot diff against `main`. They are not in the PR's own diff.

## 3. What I could not check

- **C8** (66 failures also present at `48a67056`): I did not run the full suite on either tree.
- **Codex routing:** I did not run the held-out prompts on Codex.
- **Upgrade trial from `48a67056`:** I did not rerun it.
- **Upgrades on the merged tree:** there is no 0.6.8-based wheel or upgrade trial (F1).

VERDICT: CHANGES_REQUESTED
