All 36 files in the brief match their listed SHA-256 hashes, so this review reads the intended bytes. I changed nothing in the repository; the only file I wrote is the plan-mode notes file under `~/.claude/plans/`.

The product guides and packaging are sound, and the ten sealed trials are graded as reported. I'm requesting changes for four reasons: the reader host used for every ST2 live call skips the controls that T3 relies on; the walkthrough author got setup instructions the installed guide lacks; the grader controls are weak; and the steward's reproduction script breaks when run with `python3`.

## 1. Findings

**F1 · `.gnd-planning/milestones/source-to-theory/st2/read_packet.py:51-75` — the ST2 reader host skips the controls T3 relies on.**
- **What's wrong:** T3 requires that stale receipts and failed renderings be blocked. Those controls exist only in ST1's tested staging helper: `test_d_render_failure_leaves_no_reviewable_packet` and `test_reviewed_baseline_gates_compression_staging` in `tests/test_source_to_theory_examples.py`. Every ST2 reader call (the trials, initial, post and control readers) went through `read_packet.py` instead. It reads whatever paths it is given and sends them to the reader. It has no check for an empty or failed rendering, a missing file, or whether the renderings are bound by digest to the reviewed model.
- **Consequence:** An empty `schema.txt`, or one left over from an earlier candidate, would be reviewed. The reader's output would look like a valid comparison. `verification/controls.txt` ("35 passed") tests the ST1 helper, not this host.
- **Reproduce:** read lines 51-56; nothing between the file reads and the `codex exec` call inspects the content. This is read-only evidence; I did not make a live call because it spends account usage.

**F2 · `read_packet.py:84` — attachments are keyed by file basename.**
- **What's wrong:** `{p.name: p for p in a.files}` keeps only the last file with a given name.
- **Consequence:** For the input `/x/packet-a/source.txt /x/packet-b/source.txt /x/packet-a/schema.txt` I got `{'source.txt': '/x/packet-b/source.txt', 'schema.txt': '/x/packet-a/schema.txt'}`. The reader receives a mixed packet (packet-a's schema with packet-b's source), and nothing reports an error.
- **Expected:** reject duplicate attachment names.

**F3 · `src/gnd/skills/gnd-authoring/SKILL.md:42-46`, and the archived `sessions/author/input.txt` — the walkthrough author got setup guidance the installed guide lacks.**
- **What's wrong:** The host's author prompt tells the author to "Use GND v2 one-shot", "Include the population header, all cover declarations including computed heads, and claimed rows for covered conclusions", and not to run shell commands. The installed guide never mentions `covers`, claimed computed rows, or which `source.mode` to use. Its description says "unattended formalization", and step 1 says "For an unattended model bind the source using `--document SOURCE --require-documents`".
- **Consequences:**
  - T2's "uncued author through the installed guide" is overstated. A user with only the document and the guide isn't told how to declare coverage, which they need to avoid the exit-4 `unchecked` result that `witness.json` shows under "partial".
  - On the shipped walkthrough, `gnd validate model.json --document source.txt --require-documents` exits 3 with `unattended:document-undeclared`, because the model's mode is `one-shot`.
  - A user who picks `unattended` because the description says so is subject to the U1–U3 rules: a reviewer-none header, declared documents, and no `confirmed` constraints. The guide never mentions these rules.
- **Reproduce:** run that command in `st2/walkthrough` with the built wheel (`/private/tmp/gnd-st2/install-env/bin/gnd`), then `grep -i cover SKILL.md`.

**F4 · Grader liveness controls (`grading/answers.json`, `README.md:32`) don't test what T4 relies on.**
- **What's wrong:**
  - The "accurate" control is the key's own text pasted in, starting "Exact swatch, unit and actual/expected values required", followed by the key's `official_references` list.
  - The three controls are 65–263 characters long against roughly 5,200–6,900 for real responses, and the grader prompt tells the grader that controls are present.
  - All three controls sit on the contradiction packet.
- **Consequences:** These controls cannot tell "matching by meaning" apart from matching the key's literal text. T4's rule that "a wrong category fails the trial" is never exercised: no control labels the drawer uniqueness as contradicted, or misses the omission or redaction variants. It matters because every faithful trial also flags three items as unsupported (the primitive String/Integer declarations), so precision for the unsupported category is untested. The README's grader claim is literally true but proves less than it implies.

**F5 · `seal/regenerate.py` inside `synthetic-evidence.zip`, around line 41 — the steward's reproduction script breaks under `python3`.**
- **What's wrong:** It finds the `gnd` binary with `sys.executable.replace('python','gnd')`.
- **Consequence:** With the environment's `python3`, which reports `/private/tmp/gnd-st2/install-env/bin/python3`, this gives `.../bin/gnd3`, which doesn't exist, so the subprocess raises `FileNotFoundError`. A path such as `/Users/u/python-envs/gnd/bin/python` becomes `/Users/u/gnd-envs/gnd/bin/gnd`, also missing. So the README's reproduction step ("Run regenerate.py with the GND 0.6 environment Python") fails unless it is run with an interpreter literally named `python`.
- **Expected:** `Path(sys.executable).with_name('gnd')` or `shutil.which`.

**F6 · `read_packet.py:69` — the reader's CLI version isn't recorded.**
- **What's wrong:** Receipts record the model name, effort, exit code, usage and item types, but not the `codex` CLI version. Nothing in `st2/` records it. The spec asks to pin model/version and keep package versions.
- **Consequence:** Someone replaying a trial later can't tell which reader harness produced the stored answers.

**Style, no observable consequence:**
- The walkthrough adopted the compressed version for a saving of 12 schema tokens (0.8%) from shortened wording. "No useful saving" is a judgement call.
- The repeated-role note ("…named reader and proof and easier_stock and comparison_stock") comes from an existing renderer behaviour in `src/gnd/model_verbalization.py:122-124`, which lists all roles. It is outside this diff.

**Known failed acceptance, not an implementation defect:** T5's structural control is still open, as `README.md:36` says.
- The archived probes confirm the venue control: the compact schema saves 97 tokens (1359 → 1262).
- Its complete, near-miss and partial check results match the baseline.
- The lifted version fails on Ash, Elm and Rue.
- The reader inputs match `control-before` and `control-after` byte for byte.
- Both fresh readers found baseline grounding problems, so there is no favourable source comparison and the rewrite is not adopted.

## 2. What I checked and found true

- **Product diff:**
  - Routing to `gnd-model-from-text` and `gnd-model-evolve` is in place.
  - The link set changed by +1 (one removed, two added), matching `RELATIVE_LINK_COUNT` 274.
  - The ST1 prompt snapshots have the same git blob ids as the old files (`26cdbd16`, `0471520f`).
- **Installed copies:** In both installed roots, `SKILL.md` and `review.md` match the source hashes and both new link targets exist. Install and doctor report 76 files per runtime as current.
- **Walkthrough reproduction:** I ran it with the built wheel. `validate` and `check` exit 0. The model and population renderings match `schema.txt` and `rows.jsonl` byte for byte. `walkthrough/` is identical to the archived `proposed/`, and `audit.json` binds the initial review to the archived `original/`.
- **Reader sessions:** All 14 reader sessions used exactly the shipped `review.md` and only `source.txt`, `schema.txt` and `rows.jsonl`. Every receipt shows exit 0 and only `agent_message` items, with no tool use. The answers in `answers.json` equal the session responses, and `trial-grades.json` equals `grading/results.json`.
- **Seal and scoring:** I checked the seal's key, five variants, rotated order and opaque IDs. The faithful trials have zero contradictions, and the 10/10 pass result matches the frozen key.
- **Logs:**
  - **Lint:** the candidate's lint output is identical to the base checkout's (same hash).
  - **`test_rule_verbalization`:** its two failures also occur on the base checkout.
  - **`rf6`:** its two failures also occur on the base checkout.
  - **Invocation guard:** its `gnd-consolidate` failure also occurs on the base checkout.
- **Budget:** 18 of 20 sessions were used, and the owner's ST2 gate (`003-phase-ST2-gate.md`) binds the spec hash.
- **Code-fitted-to-examples check:**
  - `p.name` keying: fails on two packets' `source.txt` (F2).
  - `sys.executable.replace`: fails on `bin/python3` (F5).
  - `line.startswith("{")` over Codex's JSON event lines: a flat per-line check of line-delimited JSON; no breaking input found.
  - The item-type allowlist: I found no breaking case in the recorded traces.

## 3. What I could not check

- **New live reader calls:** they spend account usage, and the stored outputs already decide the result.
- **When the seal was made relative to prompt edits, and whether the steward was independent:** the archive timestamps (seal 23:22, first trial 23:23) can't show this. The grading key was in `/private/tmp/gnd-st2/grading`, readable by the implementer.
- **Re-running pytest or ruff:** that would create a `.venv`, so I relied on the recorded logs.
- **Codex `read-only` sandbox file reads:** it doesn't block them. Isolation rests on the disabled tools, which the receipts support but cannot prove.

VERDICT: CHANGES_REQUESTED
