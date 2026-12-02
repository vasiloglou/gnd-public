# GR2 r1 review: two defects in the checkpoint replay; changes requested

**File hashes.** At the start, all 22 files listed in the brief matched their SHA-256. During the review, another session edited three of them: `src/gnd/skills/gnd/SKILL.md`, `gnd-merge/SKILL.md` and `gnd-ontology/SKILL.md`. Only their `description:` lines changed, and those edits are not staged. The staged copies still match the brief's hashes, so this review covers those staged bytes, which are the ones in `diff.patch`.

## Findings

**F1 — The run moves to held-out verification without reviewing the model it freezes.**
- **Where:** `src/gnd/skills/gnd-ontology/references/host-replay.md:15-16`.
- **What's wrong:** `next_round` returns `"verify"` as soon as `count == len(inputs)`, even when documents were grown after the last review. `gnd-ontology/SKILL.md` (Frozen-model verification) says to "Freeze the reviewed model digest for held-out extraction". The spec says to pause after due work until a reviewed decision.
- **Consequence:** A host following the replay freezes and measures a model that includes documents nobody reviewed.
- **Reproduce:** I loaded the replay code from the markdown fence and called it:
  - 12 inputs, last review at document 10: returns `('verify', None)`. It should return `review`.
  - A 5-document corpus with no review at all: returns `('verify', None)`.
  - The tests only cover 12 documents with `reviewed_count=10`, and they assert `verify` for it.

**F2 — The "more entity types than fact types" trigger never clears after a reviewed keep.**
- **Where:** `host-replay.md:13`, together with `gnd-ontology/SKILL.md` step 3.
- **What's wrong:** This condition describes the whole model. The kind report only covers added entities (evolution-contract.md:771), so the count isn't proposal-scoped. Keeping the existing declarations doesn't change the counts, so `excess_entities` stays true. Every later round then returns `review`. Neither the SKILL nor the replay says when the trigger is satisfied.
- **Consequence:** After the first early trigger, the ten-document interval effectively becomes one document.
- **Reproduce:**
  - Review at 3, `count=4`, `excess_entities=True`: returns `('review', None)`.
  - Review at 4, `count=5`, same condition: returns `('review', None)`.
  - Tests only check that the trigger fires once (count 4, no prior review), never what happens after a keep.

**F3 — The test parses the ORM model with the JSON reader (low).**
- **Where:** `tests/test_goal_knowledge_workflows.py:96`.
- **What's wrong:** It calls `json.loads(model.read_bytes())` on `model.orm.yaml`. That works only because the fixture `tests/fixtures/extraction-feedback/model.orm.yaml` is written as JSON. Any legal YAML model would raise `JSONDecodeError`. The spec's standing rule is to parse ORM through the established readers. I only read this; there's no user-visible effect beyond the test being tied to that fixture.

**F4 — Part of spec obligation F4/F7 has no test (low, coverage).**
- The obligation asks for three cases: an authored computed claim, a located growth sample, and a held-out extraction.
- Only the held-out extraction is tested (`test_verify_population_from_disjoint_document`).
- The other two exist only as prose in gnd-formalize and gnd-ontology step 1, and nothing tests the difference between them.

## What I checked and found true

**Tests.** I ran them read-only with `-p no:cacheprovider`. The five affected files passed: 208 tests. `test_skill_migration.py`, `test_cross_model_consolidation.py` and `test_consolidation_publication.py` also passed: 104 tests.
- `test_install_places_both_runtimes_at_project_scope` fails unless `.venv/bin` comes first on PATH. On this machine `shutil.which("gnd")` finds an older `~/.local/bin/gnd`. That's the environment, not this change.

**Checkpoint replay.**
- The default ten-document checkpoint, both early triggers, a pending checkpoint, and a declined apply that stays pending all behave as specified.
- A reviewed keep or apply resumes at document 11 and gives the same answer on repeated calls.
- A renamed ID with the same bytes returns `reconcile`.
- A pending checkpoint that is also overdue (11 documents) returns `incomplete`.

**Measurement.**
- Support is counted per distinct digest, so a repeated digest counts once.
- An empty measurement returns `(0, 0)`.
- A held-out document that also appears in training raises an error.
- Support recorded for the held-out digest is excluded because the code intersects with the training digests.

**Receipt-only inspection.** The new snapshot in `test_merge_sanity` confirms the published destination is byte-identical after a trace.

**Legacy entries.** Each legacy entry still works and points to its canonical home:
- authoring → formalize
- extract and render-doc → populate
- merge-sanity → merge
- consolidate → ontology or merge, or the router when the scope is unclear

The check-only operation is still callable without starting publication. Every linked anchor resolves. The cross-model contract really does contain the preview, approve, publish and `--recover` steps that gnd-merge refers to. `gnd import rai-orm` exists.

**Routing (static only).** I compared all 46 labelled GR1 prompts with their answers against the new descriptions and table rows. Every in-scope case has a matching destination and operation. That includes the ambiguous cases 06, 10 and 32 and the declined case 11. Destinations GR3 hasn't created yet fall back to the legacy entries, as the spec allows.

**Matchers tried (the standing check):**
- **`test_install` exemption:** it matches on the function name, the unparsed call target, and a constant equal to `install.__package__`. A different call shape would only make the guard stricter, so I found no breaking input. Style at most.
- **`markdown_blocks` with fence info `python`:** a fence tagged `py` would leave the examples undefined, so the tests would fail loudly rather than pass. Safe.
- **`json.loads` on the YAML model:** this one breaks on any YAML model; that is F3.
- **Installer and skill name `gnd`:** the installer has no `gnd-` prefix logic, so a skill named plain `gnd` installs like the others.

## What I could not check

- **Live routing on Claude and Codex:** the brief says those discovery evaluations are waiting on separate approval to send data out.
- **The three newer description edits:** they appeared after the brief and I did not review them.
- **The extraction and authoring checks:** I only read the formalize and populate procedures that agents would follow. Nothing in the repo runs them, so I didn't execute them.

VERDICT: CHANGES_REQUESTED
