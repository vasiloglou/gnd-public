# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the four-layer public example demonstrate issue 416 and its documented update workflow? Review the NI4 example and documentation only. Run the walkthrough and its focused test if useful. Evaluate correctness, digest binding and usability.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Shared and disjoint paper roots, stale detection, bottom-up repair and projection refusal are demonstrated without changing the shipped inputs.

## The change under review

The work from `4504a971` to the working tree at `fff345fa47ef`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI4-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI4-r1/diff.patch` | `a5a03f620f66abfedb56ccc5a7f3c9b05b4bd0448dc5749218f14ba9dc898944` |
| `docs/guides/documents.md` | `3e74a532048b64cf3e9154e61b0e0ff908f85cb5b1122fd4ba5f07c9526fc829` |
| `docs/how-to/grow-a-model.md` | `cf49b5378f1623fae017c19a2166304e916db38e39a9446ce8828907725407f7` |
| `docs/how-to/share-a-vocabulary.md` | `54d3e9b9aaec43358213e48424bdf77027f9cccc56c2e9b3777bb59a53341101` |
| `docs/reference/cli.md` | `73176a7de88b669a5b5a680ca554babd575bd0891245a2298b73e7936e600c7a` |
| `docs/runtimes/pyrel.md` | `5f49926701925e7b3ebad2cd45ceb3a32815f1e2b026890f3994b1e294108295` |
| `examples/layered-vocabularies/README.md` | `b87ac45634d199e921d8938aae1ec93106ed71bbc4e104b389453f47ccf7022d` |
| `examples/layered-vocabularies/cluster/area/area.orm.json` | `6984143fb6aeb68f67284c80e786d031cb4ee3309269ce88b0bd013375bac455` |
| `examples/layered-vocabularies/cluster/area/vocabulary/general.orm.json` | `527c2c75e5de206d3d2d076bd2944466a0d62404c4813c66ba5f398d07351227` |
| `examples/layered-vocabularies/cluster/cluster.orm.json` | `2b323fb7ddb8ddcce8336856ddeaec9cf9d8a90693cf90b3ca7f0ef47f5403e7` |
| `examples/layered-vocabularies/paper.orm.json` | `7876755b2a1ed75c494f143ee28242319bc9752ed27287ab3ff7b57ab68a3272` |
| `examples/layered-vocabularies/walkthrough.py` | `5603367421c092a796a386ec64c42263dca0a2d29f281a0838489eed62455736` |
| `tests/test_layered_vocabulary_example.py` | `1ec2b604d230aadaa1a59c8f05efd69fc4cd6f032c6d5c181831924a51d22078` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI4-spec.md` | `1563bfd0c50fbe8edc9481376af84e231d66f6cebe93ea1105b59ca4b6a5077d` |

You may read anything else in the repository that helps you answer.

## A standing check: code fitted to its examples

Whatever the question above, also look in the code this change adds or changes for a
solution that handles the examples in its tests and fixtures, and not the whole class of
input it is given:

- a regular expression, string split, slice or index over structured text (JSON, YAML,
  TOML, source code, paths, command lines) that a parser or an existing reader in this
  repository already reads;
- a pattern over output this project renders itself (a report, a table, a log line), where
  the code could have been handed the data instead;
- a pattern fitted to the fixtures: it matches every committed example and fails on a
  legal input with other whitespace, quoting, casing, nesting, Unicode or a line break;
- a branch on one literal name, file or message, added to make one case pass;
- a second matcher for something an existing helper already does.

A regular expression is not a finding in itself: one that states the whole grammar of a
flat token (an identifier, a version number, a hex digest) is the right tool. For each
suspect, build a legal input that the tests and fixtures lack and run the code on it.
Report a finding only with that input: what the code returned and what it should have
returned. A suspicion with no breaking input is style: label it so. In your list of what
you checked, name each matcher you tried and the input you tried it with.

## Rules

- Read only. Do not edit, create, stage, commit, push or post anything.
- Do not open `.env` files, keys, tokens, `auth.json` or any other credential file, and do
  not print environment variables. If you need one, name it and go on without it.
- A finding names its file and line and the consequence someone would observe. Run what
  you can to show it; where you only read, say so.

## What to return

1. Findings, each with an id (F1, F2, ...), file and line, what is wrong, the observable
   consequence, and how to reproduce it. A finding with no observable consequence is
   style: label it so.
2. What you checked and found true.
3. What you could not check, and why.
4. A last line: `VERDICT: APPROVE` or `VERDICT: CHANGES_REQUESTED`.
