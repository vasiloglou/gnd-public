The wider consolidation and validation test sweep is running in the background. So far I've confirmed one regression (an existing consolidation-loop test now fails) and one change to the legacy reader contract. I'll finish the review when the sweep completes.

# EG2 r1 review: identical forward readings

**Request changes.** One existing test now fails because of this change, and the old preview formats now accept a field they used to reject. Exact grouping, the preview deltas, ranking under budgets and apply all held up against legal models I built.

All 22 SHA-256 values in the brief match the files on disk, and HEAD is `32e2e564`. There's another review's `FINDINGS.md` and `review.md` in the review folder; I didn't read them.

## 1. Findings

**F1 — an existing test now fails (`tests/test_consolidation_loop.py:396`)**
- **What's wrong:** the test's model has two facts that both read `{Code} is listed`. Its first consolidation group is now `identical` with score 100; before EG2 the first group scored 90. The test then calls `step(path, minimum_score=score + 1)`, which is now 101. `src/gnd/evolve/consolidation.py:376-377` rejects scores above 100 and raises `ValueError("invalid consolidation limits")`.
- **What you'd see:** the full default suite fails on the integrated commit. The phase's focused tests didn't include this file.
- **Reproduce:** `uv run pytest tests/test_consolidation_loop.py::test_score_and_positive_decision_boundaries`. Across all 21 test files that touch consolidation or validation (949 tests), this is the only failure.

**F2 — the old schema-1 and schema-2 preview formats now accept `reading_collisions` (`src/gnd/evolve/models.py:843` and `:859`)**
- **What's wrong:** the diff added the field to `_EvolutionPreviewV1` and `_EvolutionPreviewV2`. These are meant to be fixed, read-only formats for old previews, and no schema-1 or schema-2 writer ever produced this field. By contrast, `shape_matches` was only ever added to the current format, so it is still refused.
- **What you'd see:** I took the committed schema-1 preview (`legacy-preview.json` in `tests/fixtures/public-legacy-readers/closure.json.gz`), added a `reading_collisions` entry and recomputed `preview_sha256`. The reader at `d862427e` refuses it; the new reader accepts it and keeps the field. The same document with `shape_matches` instead is still refused.
- **Fix:** add the field only to the current-format reader and leave V1/V2 unchanged. The EG3 draft spec (line 15) says to "configure the sibling optional field for each supported preview version", which would repeat this. That line should say current version only.

**F3 (low) — renaming one member of an existing duplicate pair produces an advisory (`src/gnd/vocabulary.py:681-686`)**
- **What's wrong:** a renamed ID isn't in the old model, so it is counted as `added`.
- **What you'd see:** with the issue-397 fixture as the before model, renaming `research_paper_introduces_shopgym` to `renamed_twin` gives a group with `added=('renamed_twin',)`. The pair was already indistinguishable, and the spec says an unchanged group should produce no advisory. I showed this by calling the function directly, not through the CLI.

**F4 (low; a design question rather than a code bug) — converse ring facts are ranked as `identical` with score 100**
- **What's wrong:** two facts that both read `{ResearchPaper} cites {ResearchPaper}`, with their role names (`citing`/`cited`) in opposite orders, are opposite relations. They get the same exact key, a validate warning, and the top consolidation rank as `identical`.
- **Why it's only low:** this matches the approved key (rendered reading plus ordered player IDs), and the validate message is literally true. The consolidation label "identical" overstates it, though.

**F5 (test coverage)** — the spec asks for validate to be exercised in independent identity mode and redacted JSON. `tests/test_identical_readings.py` only covers text and plain JSON. When I ran them by hand, both behaved correctly: `--identity` output is unchanged, and `--disclosure customer` JSON carries the warning.

## 2. What I checked and found true
- **Exact equality:** a role qualifier makes the readings differ. Reordered and repeated players and changes of case are kept apart (from the committed test). A fact type can't omit `reading` (the loader requires it), so indexing it directly is safe.
- **ID types:** model IDs must match `^[a-z][a-z0-9_]*$`, which is a subset of the preview's `StableId` pattern. Building a `ReadingCollision` therefore can't turn an accepted preview into a refused one.
- **Admission is unchanged:** the collision check runs after the operations gate, candidate validation, replay equality, D-12 and the policy/population checks, and nothing afterwards reads it.
- **Preview deltas:** I worked through new IDs, members joining, old groups merging, unchanged groups and groups that only lose a member. The rule "has added IDs or more than one prior group" is exactly "contains a new pair". A group that only loses a member gives `[]`.
- **Apply and replay:** CLI apply recomputes the advisory exactly when the reviewed preview has it, and a historical preview without it still applies. `EvolutionService.apply` doesn't recompute. The idempotent-retry comparison can't diverge on this field.
- **Ranking under budgets:** I ran the code at `d862427e` and the new code on the same models, including the gnd-consolidate SKILL example. Every old group ID is preserved. In a sweep over every items budget from 0 up to full work, a loose fact group never appears without all exact groups. Partial runs report `complete=false`.
- **Standing check (code fitted to its examples):** the diff adds no regular expression, string split or slice. `exact_reading_key` reuses the existing `reading_text` / `_PLACEHOLDER`, and the new code reads facts through `ModelIndex`.
- **Validate output:** text, JSON and customer-disclosure JSON each carry one warning naming both IDs.
- `tests/test_identical_readings.py` and `tests/test_rf5_commands.py`: 268 passed. `tests/test_rf6_query_policy.py`, which reads the new successor evidence, passed.

## 3. What I couldn't check
- **`tests/test_rf2_pre_move_pins.py::test_standalone_pyrel_output_bytes` also fails** (sha `a3da46…`, expected `60a263…`). The diff doesn't touch PyRel export, and the test doesn't read the successor list EG2 extended, so I believe the failure is environmental or pre-existing. I couldn't confirm that, because comparing against the base commit would have meant writing a checkout.
- **Preview byte cap:** the extra collision bytes could push a preview of almost 10 MiB past the reader's limit. I didn't try it; that would take a very large model written to disk.
- **The full default suite:** not run.

VERDICT: CHANGES_REQUESTED
