# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the ST1 synthetic corpus and test suite satisfy the approved single-document spec, including provenance, control separation, checking and rendering?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Smallest reproducible counterexamples are required for alleged semantic or test-oracle defects.

## The change under review

The work from `5bc9e014` to the working tree at `5bc9e0141c41` with uncommitted changes. Its diff is `.gnd-planning/milestones/source-to-theory/notes/reviews/phase-ST1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/source-to-theory/notes/reviews/phase-ST1-r1/diff.patch` | `170668ce3ff831f7c655d5234bd0f4f0669919447e2552a0b3ecb0359f3703cb` |
| `.gnd-planning/milestones/source-to-theory/corpus/README.md` | `12157ba8f7a1f0421d3d201d57589368e48a2951641459d1610ab85468ded20c` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/compact-population.yaml` | `5b9b6532eaca15038528ee2e49adabc5532d83be7f8f4d2067a16e65eb96042c` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/compact.yaml` | `67028b5e1bc788c6f20f605fa234edf22f40e8acdfe0d3c976278a065ecdacd7` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/factored-population.yaml` | `af44f88d9557d8f10f79eadcd535c94ae01950f41aaf45fa33fabf9859ac57f0` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/factored.yaml` | `b4ba21321a941b37f52f819732b94652fab39267eb35fbd0f507a10614dd95b6` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/lifted.yaml` | `b533546d7377a2df2f8186ef028be1410652e2492f28d6e62c8fadf479e202bd` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/model.yaml` | `6d860ce497063c84addc71e25d73cde41c222c14b0c2bc8399d5a02b68be27c6` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/population.yaml` | `c1f223bd68b654730d4155730d19877fc2618be80fc36e6d30db872d274da2a9` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/shortened.yaml` | `1240f6dc30543ddea34a60a0ccf76b3c690078afd21dfea2efb1034418d53737` |
| `.gnd-planning/milestones/source-to-theory/corpus/a/source.txt` | `bd51126b414ae5834f3caae4b8ea846a585c102bbfb8091d0cb2008a6efc3b0c` |
| `.gnd-planning/milestones/source-to-theory/corpus/b/broader.yaml` | `c73b0fbf358f0c712e66a28efae842ab46271c5e70501c5c2b7eb1062db7c348` |
| `.gnd-planning/milestones/source-to-theory/corpus/b/converse.yaml` | `a7f9193243ea715527842f671f2f5a899823686a23ea7292fe767ad9cd1cdb0a` |
| `.gnd-planning/milestones/source-to-theory/corpus/b/model.yaml` | `4ce81d953f64c5002a1926f324bf9bc586ed09d3a88c8a46e3008d6bdc1568b7` |
| `.gnd-planning/milestones/source-to-theory/corpus/b/population.yaml` | `65e01169fa901b253b0975c4a38ba98c03cbb6c5a04539e9b786e6d6ee9c7749` |
| `.gnd-planning/milestones/source-to-theory/corpus/b/source.txt` | `075d579668c33ac1fecebbf451f53a962920cbeec2e37004d363e06060c41e04` |
| `.gnd-planning/milestones/source-to-theory/corpus/c/compact.yaml` | `2a4b51ed005b09d41fe68cfc35cb14bbfdba7b171fb3df2fae48a1397f3d0dd4` |
| `.gnd-planning/milestones/source-to-theory/corpus/c/model.yaml` | `54bcc482c170e98a806caaef47f16c9a63544495a6404be4fe84ad8b91f69aa1` |
| `.gnd-planning/milestones/source-to-theory/corpus/c/pooled-population.yaml` | `0d23e9db83fd5946c2f2b2f1ebfb277f9668efaf222c6150b18b1022dd70d0ee` |
| `.gnd-planning/milestones/source-to-theory/corpus/c/population.yaml` | `0877a79dc74c96e431bfdc8cad30f6507c73eace1648d2935792cbac99f19de5` |
| `.gnd-planning/milestones/source-to-theory/corpus/c/source.txt` | `ecf6ecd44a73e795abbfc617e83093d648b24886b029f3a5af1af8c4becdcd89` |
| `.gnd-planning/milestones/source-to-theory/corpus/d/alternative.yaml` | `8fdddecd7e97034554906fd52c98a497bc112f47df11b04d86fe90d645d2d611` |
| `.gnd-planning/milestones/source-to-theory/corpus/d/masked.yaml` | `e2a291437cdc3c6cb235561dc91909acdf547cf45ff02998d03d58cb0726db61` |
| `.gnd-planning/milestones/source-to-theory/corpus/d/model.yaml` | `74e2fcc4bc8fb4c2a5c814dc67f99c39f4d7fa1e9def4755bee6b2e48da00c25` |
| `.gnd-planning/milestones/source-to-theory/corpus/d/population.yaml` | `8ebd708e6939a710ad33e6d2531a51025c8f3fa78dd23d0744de59809f2e230d` |
| `.gnd-planning/milestones/source-to-theory/corpus/d/source.txt` | `4f2bdfaf33cce1a0091b43869f6d8555c4c492f88bd888926dfb7c23f23d4589` |
| `.gnd-planning/milestones/source-to-theory/corpus/stage.py` | `c5041dc6e3e8ca55cca4bd47bb7469ac5faf7e787c5be3e3329f6e544345d9ce` |
| `.gnd-planning/milestones/source-to-theory/grading/comparison.json` | `26b9fd8b7b84327dbd97cdb4262bb7f212e3f51702dc4ece5b18dc4fd730d221` |
| `.gnd-planning/milestones/source-to-theory/grading/key.json` | `f0db7dff45208d522e79fb95c97dbae5345ece88cc93a61ff54ddb931b257463` |
| `.gnd-planning/milestones/source-to-theory/grading/manifest.json` | `0432943fe45e70397c379b846e2c400948fa76ee21d6feb524b32677b17be7b2` |
| `.gnd-planning/milestones/source-to-theory/grading/measure.py` | `8d102e1ce8170cb5d0d9c54526e2af8e49f52a8add93acf64cfbe0a6117e0401` |
| `.gnd-planning/milestones/source-to-theory/grading/tokens.json` | `325e5edf5ca44ee28a1cd5864ba7a871d6fb7033f417c1dd8b81eb28ebc2a0c6` |
| `tests/test_source_to_theory_examples.py` | `b07dc78fb62ca7afc090f6788874ca10f25728d467e97b933016ac688beb1ac6` |
| `.gnd-planning/milestones/source-to-theory/notes/phase-ST1-spec.md` | `70e6b0570219f89b368b9f586914f32e2a73cef0c08f20aaeb1b23ea8ab5e808` |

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
