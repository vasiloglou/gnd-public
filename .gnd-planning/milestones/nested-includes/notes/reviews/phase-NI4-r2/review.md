All four NI4 repairs hold up, and claim C1 is true. I found one remaining problem: a new sentence in the README is factually wrong. All five files the brief names match their SHA-256 values, so I reviewed the right bytes.

## 1. Findings

**F1 — `examples/layered-vocabularies/README.md:20` (documentation, minor but false).**
- **What's wrong:** The new sentence says "The CLI requires a physical path without symlinked ancestors, which is why the example uses `pwd -P`." But `pwd -P` is applied only to the `--out` directory, and `--out` doesn't need it.
- **Reproduce the `--out` case:** `gnd flatten examples/layered-vocabularies/paper.orm.json --out "$(mktemp -d)/flat"` uses `/var/folders/…`, which reaches `/private/var` through a symlink. It exits 0. Using `--out /tmp/ni4-probe/viatmp` also exits 0.
- **Where the rule actually applies:** to the model path. `gnd validate /tmp/ni4-probe/s/paper.orm.json` exits 3 with `include:unreadable`, and so does validating `$PWD/examples/…` after `cd /tmp/ni4-confirm…/tree`. The README's commands avoid this only because they give the model as a relative path.
- **Consequence:** a reader is told the wrong reason. Someone who passes an absolute model path through `/tmp` gets an `include:unreadable` refusal that the README doesn't explain.
- **Fix:** reword the sentence so it names the model path, not the output directory.

## 2. Checked and found true

- **C1, exact refusals:** `refusal()` in `walkthrough.py` parses the `validate --format json` output. It requires exactly one issue and an exact match on `path`, `rule_id` and `message`. That holds for the stale leaf (`includes[["cluster","area","general"]]`), the second paper (`includes[["cluster"]]`) and the projection (`include:forbidden-section: rejected_proposals`). I confirmed the stale-leaf output shape independently.
- **C1, authored ownership:**
  - Each `owner_sha256` value in `expected.json` equals the SHA-256 of the authored file: paper `7876…`, cluster `2b32…`, area `6984…`, general `527c…`.
  - Each `id_path` matches the include chain.
  - `edge_paths` correctly separate the path relative to the paper from the path relative to the declaring file.
- **Test run:** `tests/test_layered_vocabulary_example.py` passes against the checkout's CLI. A separate walkthrough run matched every key in `expected.json`.
- **Checkout version guidance:** the standalone `~/.local/bin/gnd` reports 0.7.1, the same as `pyproject.toml`. It rejects `paper.orm.json` with `include:declaration` and exit 3, so the README's warning is accurate.
- **Stripped projection:** I removed `rejected_proposals` from the flat file, pinned the edited file and validated it: exit 0. Flattening that consumer gives every element `id_path` `["projected"]`, so the original layer ownership is lost, as the README says.
- **Removed key:** nothing else reads the NI4 `declaring_paths` key. The use at `tests/test_nested_model_includes.py:51` reads the NI2 corpus.
- **Standing check (code fitted to its examples):** the change adds no regular expression, string split or slice over structured text.
  - `refusal()` compares fields of the parsed JSON for exact equality. It compares the rendered `path` string, but the JSON output has no structured location field to compare instead.
  - The owner and edge reads are plain key lookups on the parsed flattening record.

## 3. Not checked

- Linux behaviour: I only tested symlinked paths on macOS (`/tmp` and `/var`).
- Whether a projection with several forbidden sections reports one issue or several. That doesn't affect this example.
- The full test suite: per the brief, I ran only the affected test.

I made no changes to the repository. My out-of-tree scratch files (`/private/tmp/ni4-review-venv`, `/private/tmp/ni4-probe`, `/private/tmp/ni4-review-out.json`) can be deleted.

VERDICT: CHANGES_REQUESTED
