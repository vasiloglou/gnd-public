# NI4 phase review (r1): four-layer example and its docs

The example does demonstrate issue 416. The walkthrough runs. It shows shared and disjoint paper roots, the stale pin, the leaf-outward re-pin and the projection refusal, and it leaves the shipped files unchanged. C1 holds. Four gaps remain: a missing version requirement, checks that match only the rule code, record fields nothing checks, and unclear wording about the projection refusal.

All 14 files match the SHA-256 values in the brief.

**Side effect on the tree:** my first `uv run` created `.venv/` in the review tree. `git status` shows no change because `.venv/` is gitignored. Nothing else in the tree was written; all other runs used temporary directories.

## 1. Findings

**F1: the example states no version requirement, and the released CLI with the same version number fails it.**
- **Where:** `examples/layered-vocabularies/README.md:97` (Run it), `walkthrough.py:326` (calls whatever `gnd` is on PATH), and the links in `docs/how-to/grow-a-model.md:395` and `docs/how-to/share-a-vocabulary.md:13`.
- **Problem:** both the released `~/.local/bin/gnd` and the checkout's `.venv/bin/gnd` report `gnd 0.7.1`. With the released one first on PATH, the walkthrough stops at its first validation: `RuntimeError: gnd validate returned 3 / ERROR at $: include:declaration`.
- **Who sees it:** a reader who follows the link from the published docs with the released CLI. They get a cryptic error, and nothing tells them that v6 includes need an unreleased build.
- **Reproduce:** `PATH=$HOME/.local/bin:/usr/bin:/bin python3 -I examples/layered-vocabularies/walkthrough.py`

**F2 (standing check): the walkthrough matches a substring of the rendered output, not the issue's location.**
- **Where:** `walkthrough.py:328` (`reason not in output`), lines 370 and 383, and lines 386–387. Lines 386–387 report literal `reason` strings rather than observed ones.
- **Problem:** the check confirms only that the rule code appears somewhere in the text. `gnd validate --format json` already gives `issues[].path` and `rule_id` as structured data.
- **Breaking input:** I edited `cluster/cluster.orm.json` and left the general vocabulary untouched. CLI output: `ERROR at includes[["cluster"]]: include:hash-mismatch`. The `gnd()` helper still accepted it, so the run would be recorded as `"stale_leaf": {"exit": 3, ...}`. It should have refused, because the stale edge is the cluster, not `["cluster","area","general"]`.
- **Same weakness for the projection:** the `include:forbidden-section` check does not confirm that the section is `rejected_proposals`.
- **Consequence:** a regression that reported the wrong edge or the wrong section would pass both the walkthrough and the test.

**F3: the walkthrough omits record fields the spec and README promise, and nothing checks them.**
- **Where:** `walkthrough.py:359` and `:385`, and `evidence/NI4/expected.json`.
- **What the spec asks:** the walkthrough should "show the root-relative and declaring-file-relative paths". The exit checks ask to compare "the v6 record fields" with the expected outcomes.
- **What the walkthrough does:** its output never shows `path`, `declared_path` or `owner_sha256`. The key named `declaring_paths` actually holds `id_path` values.
- **What the README claims:** that `owner_sha256` is the digest of the general file and that `declared_path` is relative to the declaring file (README line 113). Both claims are true; I confirmed them by hand. But neither the walkthrough nor `test_layered_vocabulary_example.py` checks them.
- **Consequence:** a regression in `declared_path` or `owner_sha256` would pass the test. Only `includes[].sha256` is checked, against the copied tree, at lines 361–363.

**F4 (docs): the projection is refused only because it contains an empty `rejected_proposals` section.**
- **Where:** `README.md:136`.
- **What I ran:** I removed that key from `paper.orm.flat.orm.json` and pinned the result from a v6 root. `gnd validate` exited 0 and accepted it as a vocabulary, and the ownership record no longer applies to the result.
- **Why it matters:** the README's "Removing fields from that output would change the authenticated bytes" does not say that the stripped file is then *accepted*. A reader may take the refusal as a guarantee.
- **Suggested fix:** state the consequence directly and point readers to binding the authored layer, as the spec says ("Bind the authored layer and its descendants instead").

**Style (no observable consequence):**
- The `refresh()` docstring says "after reviewing its children", but the function re-pins every edge without any review.
- `cluster, area, vocabulary = chain` relies on the record listing includes in order, and on there being exactly three.
- A path through a symlinked ancestor fails with an opaque `include:unreadable`. For example, macOS `/var` links to `/private/var`. This behaviour predates NI4. The README's `pwd -P` step works around it without explaining why.
- The README mixes curly and straight apostrophes.

## 2. Checked and found true

- **Walkthrough:** `uv run python examples/layered-vocabularies/walkthrough.py` exits 0. Its output matches `expected.json`.
- **Focused test:** `uv run pytest tests/test_layered_vocabulary_example.py` gives 1 passed.
- **README inspect commands:**
  - `validate` returns 0.
  - `flatten` writes `paper.orm.flattening.json` in the `gnd-flattening/2` format.
  - The record has three edges.
  - The citation fact's `id_path` is `["cluster","area","general"]` and its `owner_sha256` is `527c2c…`, which is the general file's digest.
  - The repository fact has `id_path` `[]` and the paper's digest.
  - `declared_path` is relative to the declaring file and `path` to the paper.
  - Re-flattening into an existing directory refuses with exit 11, which is why the README says to use a fresh directory.
- **Stale detection:** after editing the general file, validation reports `includes[["cluster","area","general"]]: include:hash-mismatch`, exit 3. Validating `area` alone reports the mismatch at `$.includes[0]`. Leaf-outward re-pinning restores exit 0. The second paper refuses until it is re-pinned. The disjoint copy keeps validating.
- **Shipped files unchanged:** the walkthrough writes only inside a `TemporaryDirectory`. The test compares SHA-256 snapshots of its copied tree before and after.
- **Format limits in the README:**
  - A v5 paper including the v6 cluster gives `include:forbidden-section: includes`.
  - A `../` path gives `include:path`.
  - A diamond gives `include:shared-dependency`.
  - A byte-identical copy of the general file included under another id in the same paper gives `include:collision`.
  - The v5 area including the v4 general file validates.
- **`docs/runtimes/pyrel.md`:** the claim holds. `_included` ids are JSON id paths such as `'["cluster","area"]'`, and paths start at the outer root (`src/gnd/export/include_roots.py:63`).
- **Doc updates:** `documents.md` and `cli.md` now mention both record versions. The README's anchor `#model-includes-version-6` exists at `representation-format.md:2053`.
- **Standing check, matchers tried:**
  - `gnd()` substring check: tried with a non-leaf stale edge. It gave a wrong acceptance (F2).
  - `refresh()` path join `parent.parent / edge["path"]`: uses pathlib and follows the format's rule that paths are relative to the declaring file. Correct on the four-layer tree.
  - `projection.relative_to(shared).as_posix()`: correct.
  - The test's subset comparison of `declaring_paths`: correct for what it checks.

## 3. Not checked

- **GitHub links on `main`:** the `github.com/.../tree/main/examples/layered-vocabularies` links will only resolve after merge. I fetched nothing external.
- **Unattended paragraph (README line 138):** I did not run the claims about unattended mode, evolution re-pin proposals or reference populations.
- **Other gates:** I did not run the docs site build (`tools/check_docs.py` needs a built site), the Ruff gate or the full suite.

VERDICT: CHANGES_REQUESTED
