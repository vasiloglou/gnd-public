## Review of PR #366 at `820beb06`

I checked both hashes in the brief and they match. `HEAD` is `820beb063d1f…`. While I was reviewing, another process changed three tracked files: `st2/read_packet.py`, `st2/repair/test_reader.py` and `tests/test_doctor_uninstall.py`. I did not make those edits. Everything below refers to the committed bytes at `HEAD`. The only thing I added is an ignored `.venv`, created by `uv run`.

### Findings

**F1 (medium). The skill's standalone mode lets an unreviewed model claim the user confirmed it.**
- **Where:** `src/gnd/skills/gnd-authoring/SKILL.md:60`, which says "For a standalone one-shot exercise use `source.mode: one-shot`".
- **The conflict:** the skill describes itself as "unattended formalization" with no user. But `gnd-model-from-text/SKILL.md` says One-shot "still assumes a reviewer edits the YAML afterwards and auto-confirms library-tier constraints". One-shot also switches off the unattended checks U1–U8.
- **Evidence in the PR's own fixture:** `corpus/a/model.yaml:66-81`, a one-shot model written without a user, has two constraints marked `source: explicit, status: confirmed, modality: alethic`, one carrying `provenance: {user_quote: "Notes and posters are submissions."}`. `provenance-and-modality.md:15,131,195` defines `explicit` as "The user stated it directly", which makes it hard-fail by default.
- **What you'd see:** `gnd validate model.yaml` prints "OK", so a model nobody reviewed claims user-confirmed hard constraints. Under `unattended`, U2 (no `confirmed`) and U3 (no `explicit`) would reject it. That part comes from the rule table at `representation-format.md:1733-1740`; I couldn't run it because plan mode stopped me writing a scratch copy and `gnd validate` won't read stdin.
- **Effect on the claims:** C1 holds in the sense that no questions are asked. But the mode the skill picks for that case assumes a reviewer exists.

**F2 (low). The packaged reader script can miss tool use and accept an empty answer.**
- **Where:** `st2/read_packet.py:58` at `HEAD`, which keeps only output lines that start with `{`.
- **Input I tried:** a valid JSONL line with leading whitespace, ` {"type":"item.completed","item":{"type":"command_execution"}}`. The filter drops it, so the "unexpected tool use in reader trace" check (line 74) never fires.
  - At `HEAD`: items = `['agent_message']`, check fires: False.
  - Parsing every non-blank line: items = `['command_execution', 'agent_message']`, check fires: True.
- **Second gap:** an empty `response.txt` passes. Only `is_file()` is checked, so a reader that answered nothing still counts as a completed trial.
- **Status:** the uncommitted edit made during my review fixes both. It is not in the PR.

**F3 (low). Routing from the older skill comes after its questionnaire.**
- **Where:** `gnd-model-from-text/SKILL.md:115`. The new pointer to gnd-authoring sits after Step 0's "Before eliciting examples, ask the user:" block.
- **Effect:** an agent that enters model-from-text and reads it in order asks the mode question before it learns about the questionnaire-free route. The frontmatter `description` still claims "from a natural-language domain description" without excluding the single-document case. This is mostly a routing problem with a mild effect on C1.

**F4 (style). Stale wording and two undeclared tools.**
- In `tests/test_packaged_skills.py`, the comment on `EXPECTED_SKILL_FILE_COUNT` and the message on the 21-skill assertion still name `gnd-induce` as "the latest".
- In `AGENTS.md`, the `gnd-authoring` row sits above `gnd-adopt`, out of order.
- `grading/measure.py` imports `tiktoken` and `read_packet.py` calls the `codex` CLI with a fixed model. Neither is declared anywhere: there is no PEP 723 header and nothing in `pyproject.toml`. Running them needs software nobody listed. The package itself is not affected (see C2).

### What I checked and found true

- **C2 holds for the package.** `pyproject.toml` and `uv.lock` are unchanged. No packaged skill file or test imports a provider SDK. The only provider-specific code is in the planning evidence scripts (F4).
- **C3 holds as instruction text.**
  - The ledger must "name the missing evidence or language capability" for a gap (`SKILL.md:64`).
  - Unavailable coverage is kept separate from empty coverage (`SKILL.md:62`).
  - Compression must replay witnesses, counterexamples, premise perturbations and partly covered populations on both versions, then get a fresh comparison before it is adopted (`SKILL.md:77-79`).
  - Fixture tests cover an unsafe rewrite (`test_a_unsafe_rewrites`), compression blocked until the baseline review is bound by digest (`test_reviewed_baseline_gates_compression_staging`), and a bound turned into an exact value (`test_c_shared_primitive…`).
  - Nothing in the product enforces any of this; the gate in `stage.py` is a fixture oracle.
  - The walkthrough ledger records no gap entry, so the gap instruction is never exercised end to end.
- **C1:** neither `SKILL.md` nor `review.md` asks the user anything, and "A user can supply just the document" is stated. The caveats are F1 and F3.
- **Tests:** `pytest tests/test_source_to_theory_examples.py tests/test_packaged_skills.py tests/test_doctor_uninstall.py` gave 174 passed.
- **Component index:** `components_index.py --check` exits 0, and `changed --base 80662afc` reports 0 to fix and 0 warnings.
- **Discovery links:** both `.claude/skills/gnd-authoring` and `.codex/skills/gnd-authoring` are symlinks to `../../src/gnd/skills/gnd-authoring`.

**Matchers I tried:**
- `read_packet.py`'s `startswith("{")` filter, with a whitespace-prefixed JSONL line: breaks (F2).
- `stage.py` reads the model through `load_model` and `RedactionPolicy`, and the rows through `json.loads`. It has no regex or split over structured text.
- `regenerate.py:65` rotates a list with a slice, which is not a text matcher.
- The test helpers' `name.split("/")` over the keys of `tokens.json` is a flat token the project writes itself; nothing to report.

### What I could not check

- I couldn't run `gnd validate` on a copy of fixture a switched to `mode: unattended`: plan mode stopped me writing a scratch file, and `gnd validate` won't read stdin. The F1 result for that case comes from the rule table.
- I did not re-run the live reader and author sessions. They need the `codex` CLI and account credentials.
- I didn't open `synthetic-evidence.zip`, and didn't run the full test suite, only the affected tests.

VERDICT: CHANGES_REQUESTED
