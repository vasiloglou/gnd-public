# Single-document source-to-theory fixtures

These are original synthetic development documents written for this repository by Codex on 2026-11-29 and available for redistribution under the repository license. Each letter is a separate source. The four cases and their answers are public development controls. Use fresh sealed material for independent acceptance in ST2.

Run the following commands from the repository root with the project development environment active.

    uv run pytest -q tests/test_source_to_theory_examples.py tests/test_rule_verbalization.py --tb=short
    cd .gnd-planning/milestones/source-to-theory/corpus
    python stage.py a author /tmp/st1-author
    python stage.py a reviewer /tmp/st1-reader
    python stage.py a compression /tmp/st1-reader-2 --model compact.yaml --population compact-population.yaml --comparison ../grading/comparison.json

Each destination must be new. Give each participant only the contents of its directory. The reviewer receives the full model text, population sentences, source and reviewer instructions. File names in the packet carry no variant labels. Supply the language references to the author as named attachments. A successful staging status denotes available material; independent source judgments require a reader. The masked example withholds individual values, and a failed render leaves the review incomplete.

Each model.yaml and population.yaml pair is the source control. Run gnd validate, gnd check and both gnd verbalize commands before staging a variant. For b, supply --document source.txt --require-documents to validate. The offline answer key, synthetic comparison receipt and token measurements are in the sibling grading directory. The pytest probes create synthetic population changes in temporary directories. No live reviewer judgments are asserted by these fixtures.

| Case | Read the official output for |
|---|---|
| A | Scheduling by conjunction or invitation, overlap, implication direction, independent subtype duty, and venue attribution. The factored model has an intermediate definition. Compact moves venue to Submission. Each original venue tuple maps by item and venue; all remaining source rows and the eligibility rule keep their IDs. Lifting the invitation duty fails on the exhibited note Elm. Coverage checks include withholding the listing head. The comparison is scoped to the fixture and its probes. |
| B | Proposed deontic requirement limited to night assignments. Fern refutes the converse. Both observed crew carry a lamp, so the added day duty has no counterexample in the source. Synthetic removal of Moss's lamp triggers an exit-zero warning. |
| C | A strict lower bound scoped to North, an exact South measurement, named units, a reported conclusion, and an ambiguous margin note. The ledger is in grading/key.json under c. The compact control already separates bounds from exact counts. Retain its two readings when offered a merge based solely on a shared integer primitive. |
| D | Explicit negative, a dated event, an asserted premise and a derived consequence. The alternate population contradicts the text and omits an event while passing GND. The redacted version is operationally readable and conceals the instance identity. |

Use grading/measure.py with a GND executable argument and tiktoken's o200k_base encoding to recompute the official schema and population token measurements. The test pins the rendered bytes for both measurements. Source interpretation, author deferrals and the independent review outcome are host records; they cannot be inferred from a successful GND exit. The included comparison receipt is a fixed offline control for missing, stale and adverse feedback.

The compression entry point verifies the frozen source, baseline model, baseline population and fixed comparison decision before preparing a candidate for re-review. Ready means eligible for a fresh comparison. A receipt for the baseline cannot accept the rewrite. The compact C model is the retention control. Its proposed pooled schema replaces the strict bound with an exact reading and is rejected. Removing a declared premise from coverage can make GND reject a claimed consequence; staging records an incomplete handoff for that population.
