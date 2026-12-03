# GR1 r1 review: does the baseline cover both issue 398 revisions?

**Short answer: not yet.** The package side is solid and the test cases are well grounded. But the documentation baseline is mostly theme noise, and the focused test run never checks it. The comparator also can't be trusted to report what is missing.

All nine SHA-256 values match the brief, so I read the bytes it names. The focused run `uv run pytest -q -p no:cacheprovider tests/test_skill_migration.py tests/test_packaged_skills.py` passes (65 tests).

## 1. Findings

**F1 — `tests/fixtures/skill_migration/48a67056-bookmarks.json` and `v0.6.5-bookmarks.json`; reader at `tests/test_skill_migration.py:28-33`.**
- **What's wrong:** 8,814 of the 9,702 IDs in the 48a67056 snapshot are IDs the theme generates, not reader bookmarks: `__nav_4_7_label`, `__codelineno-3-1`, `__palette_0`, `__drawer`, `__search` and similar. `bookmarks()` keeps every `id` that `Page` finds. `check_release_tree` then requires exact equality in both directions (lines 107-108). The spec asks to "distinguish public guide bookmarks from internal build files"; this does not.
- **Consequence:** Adding one page to the navigation or one code block renumbers these IDs. The exact replay then fails even though no public bookmark broke. The subset check planned for GR5 has the same problem: it would demand theme counters that nobody links to.
- **Reproduce:** The diff between the two snapshots already shows it. On `release-notes/index.html` the two snapshots differ in `__codelineno-3-1` and `__codelineno-4-1` (only in 48a67056), alongside the real heading changes. To count: in the 48a67056 file, total the IDs that start with `__`.

**F2 — `tests/test_skill_migration.py` (whole file).**
- **What's wrong:** No pytest test reads either bookmark fixture or calls `check_release_tree`. The only bookmark test (line 90) uses a synthetic two-entry tree.
- **Consequence:** The roughly 20,000 lines of fixture could be replaced with `{}` and the focused run would still pass. The spec's "compare manifests and documented targets against independent sources" is not covered by the gate it names. Whether the snapshots reproduce depends only on the manual steps in the README.
- **Reproduce:** Search the file for `bookmark_files` or `check_release_tree`. Both appear only inside the `__main__` path.

**F3 — `tests/test_skill_migration.py:96-118`.**
- **What's wrong:** The replay command checks everything with bare `assert` statements.
- **Consequence, run here:**
  - `PYTHONPATH=. uv run python -O tests/test_skill_migration.py /private/tmp/does-not-exist-gr1 48a6705606107cb9e826bff7dda1bd8209710087` exits 0, so a missing tree passes.
  - The same command with `-O` on this checkout, which has no `site/`, also exits 0.
  - Without `-O`, a failure prints a bare `AssertionError` and never names the missing entry. That falls short of "identifies the exact omission".
- **Fix:** Raise an error, or print the result of `missing_bookmarks`, and exit non-zero.

**F4 — `tests/test_skill_migration.py:78-87`.**
- **What's wrong:** The omission controls apply `missing()` to `set(required) - {x}` and assert it returns `[x]`. That is plain set difference checked against itself.
- **Consequence:**
  - None of these controls passes through `catalog()`, the file walk, the plugin-root read or `bookmarks()`.
  - No helper-omission control exists, although the spec requires one "for each missing name, mode, helper and fragment".
  - Only `union` is tried as a missing mode.
  - A bug in `catalog()`, for example a frontmatter `name` that differs from its directory, or a wrong glob, would not be caught by any control.
- **Reproduce:** Read only. The function bodies show that no temporary candidate tree is built except the HTML one at line 90.

**F5 — documentation targets not covered.**
- **What's wrong:** Pages under `docs/` link to 12 heading fragments inside packaged reference markdown. Examples:
  - `src/gnd/skills/gnd-orm-core/references/representation-format.md#guarded-constraints`
  - `gnd-model-from-text/references/unattended-growth.md#starting-from-a-reviewed-vocabulary`
  - `gnd-extract/references/extraction-contract.md#5-failure-semantics`
  
  The fixture freezes those files' paths but not their headings. `check_docs` skips links that have a scheme, so it doesn't check them either.
- **Consequence:** If GR2 or GR3 moves or retitles `unattended-growth.md` (likely, since unattended growth goes to the new ontology skill, `gnd-ontology`), these documented anchors break without any GR1 baseline catching it.
- **Reproduce:** `grep -rhoE "src/gnd/skills/[A-Za-z0-9_./-]+#[A-Za-z0-9_-]+" docs README.md | sort -u`

**F6 — the baseline revision predates the v0.6.8 release; `package.json:2-5` and the README.**
- **What's wrong:** v0.6.8 (`d85962d5`, PR #407) landed on `origin/main` about two minutes before `4689199b`, and this branch does not contain it. That release adds:
  - version 3 publication choices with `display_name` in `gnd-consolidate/references/cross-model-inputs.md`, a documented interface;
  - a new heading in `release-notes` and a new line in `compatibility`.
- **Consequence:** After the branch merges main, the v3 publication interface and the v0.6.8 anchors are protected by no frozen baseline. Choosing the two revisions follows the plan as written. This finding asks the owner to either add v0.6.8 or record that it is deliberately excluded.

**F7 — `answers.json`, every case (spec conformance, low).**
- **What's wrong:** The spec's Design section asks for "the baseline revision … for each case". The cases carry no revision field.
- **Consequence:** None observed. I checked that the modes I tried exist in both revisions; for example, the "entity count outgrows" trigger is in v0.6.5's `unattended-growth.md:356`. Without the field, though, GR4 cannot tell which revision a case belongs to.

## 2. What I checked and found true
- **Revisions:** `c866dbb0` resolves to `v0.6.5` and `48a67056` to `v0.6.7`.
- **Package inventory:** The 22 names and 80 files match `EXPECTED_SKILL_NAMES` and `EXPECTED_SKILL_FILES` in `tests/test_packaged_skills.py`. Both plugin manifests have `"skills": "./src/gnd/skills/"`.
- **Helper examples:** The argument names in the examples match each script's argparse (`verify_migration.py` `--migration/--requirements/--model/--root`, `trace_row.py`, `validate_model.py`, `update_harnesses.py --check`). The examples are only checked for being non-empty, never run.
- **Cases against skill text:**
  - consolidate: union envelope at a single file argument (`gnd-consolidate/SKILL.md:8`)
  - model-from-code: the `gnd import rai-orm` handoff
  - model-from-text: the shape and kind triggers and the "about every ten documents" cadence
  - review-panel-light: high by default, medium only on request
  - export: the full set of export operations
- **Prompts and answers:** Prompts are unique and match answers key for key. Every `legacy_modes` entry has a case. The destinations match the spec's mapping table.
- **Bookmark snapshots:** 107 pages in each, matching the README.
- **Standing check (code fitted to examples):**
  - Reuse: `read_frontmatter` reads the frontmatter and `tools.check_docs.Page` (an HTMLParser) reads the HTML, rather than a regex.
  - `glob("*/SKILL.md")` and `rglob("*.html")`: path globs, correct for their input.
  - `"/scripts/" in p` (line 81): only picks which test element to remove, not a matcher over input.
  - `f"{page}#{anchor}"`: formatting output, not parsing it.
  - I found no matcher that breaks on a legal input.

## 3. What I could not check
- I did not rebuild either historical site with Zensical. Plan mode allows only read-only actions, and a build writes a scratch tree and installs dependencies. So I could not confirm that the snapshots reproduce byte for byte, nor the README's claim of three strict-mode warnings.
- I did not run the helper scripts.
- I did not test installer placement (`install.skill_lifecycle`), the wheel, or the marketplace version.

VERDICT: CHANGES_REQUESTED
