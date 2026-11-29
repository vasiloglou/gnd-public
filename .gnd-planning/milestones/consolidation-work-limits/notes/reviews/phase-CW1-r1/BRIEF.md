# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Inspect the staged diff, boundary, ranking, streaming and cumulative decisions. Check any new matcher, split or special branch with a legal uncovered input. At most two quick ordinary probes, no full suite or delegates.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Completed searches preserve JSON and exit 0; partial searches expose exit 19 and both independent finite limits, including the cumulative journal path.

## The change under review

The work from `e95e6a74` to the working tree at `e95e6a740f06` with uncommitted changes. Its diff is `.gnd-planning/milestones/consolidation-work-limits/notes/reviews/phase-CW1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/consolidation-work-limits/notes/reviews/phase-CW1-r1/diff.patch` | `24d1ad36121f4cf6c3faa1fa1711d8c2a73936ea8fbe56c8dc61a41d3835cb91` |
| `README.md` | `9534892298ecb57f19533368fe96b0e4e737b4ea139d8a51e76583f174bbdf56` |
| `dev/components/COMPONENTS.md` | `641ed57cfe844fe6d8816f81b1dfe16f124c59218b939090ee13e845b55915e9` |
| `dev/components/graph.md` | `6007d509b82deb5643cd53b0da28495910e1311ebe8ce89e9ae88364c68a920c` |
| `dev/components/modules/_root.md` | `8a3622e3c096954e0989ec652e38747f2a1c840464189f559c7f36f523d51848` |
| `dev/components/modules/commands.md` | `8f950bc39a1edd3d58f42069ea12da42ee3cf71b0f9f12e863defe98ff7f81c7` |
| `dev/components/modules/discover.md` | `1d453346816183fd406cb7944c695cccbdf555f16c1b81351de21ac14c13e442` |
| `dev/components/modules/evolve.md` | `afbb83e722e947898aa2411185873514b5c118e3dd07c808e79442e7803104a8` |
| `docs/reference/cli.md` | `1914701a3569193564f8f98fa6609252d862a5b1ab38dbd844f28ac0e8f70c6c` |
| `src/gnd/cli.py` | `d70580a96af1259984b1e7cecde6d892ea21a07d70567c095945bded761d17ef` |
| `src/gnd/commands/discover.py` | `dcc170a07579b93e39d81276f5118e820d3191d9bedff27c1880f4ca962dcd40` |
| `src/gnd/discover/service.py` | `4130b618d79f6367ae5b1b2e9661e83890346c77dab912f2e495ab8afd3fa509` |
| `src/gnd/evolve/candidates.py` | `9790fb80120045e84e256db0c6e757d3bbde44a0dc341c23a9410ea69a1da0c0` |
| `src/gnd/evolve/consolidation.py` | `d9a56a8ec75990ebe83b7691e68f421c76276b65e61c4f78349ef69681c51ab4` |
| `src/gnd/exits.py` | `d66ea57b3aa99f44463d7f3f422e58aec5c7a9362fa0bf3477c4a9f7deab5a6e` |
| `src/gnd/skills/gnd-consolidate/SKILL.md` | `6d23585bb84b62155fbc8c978d1dd369e35a3a04039d86419046da0599649b06` |
| `tests/test_consolidation_candidates.py` | `f5264dbbc4a93508f94aa97bb27be2db7731153e8553d700212dcf1387f3f975` |
| `tests/test_consolidation_loop.py` | `70a5c7298460d1445d866baf69b9d93f3652aec0ec45a64741499bbd1dcac308` |
| `tests/test_exp_bands.py` | `4c3b5b8b45c861221b1538c909c34e7062e82d742b7f25f486bf979d1ab95ffa` |
| `tests/test_rf1_cli_pins.py` | `3e1c1526b31b450efce99a87ae4071864c98eb20d1031fbdd75ef09c01f955a8` |
| `tests/test_rf2_helpers.py` | `ca0f5cd4b9d82a58ab54e11970417fa1d8e08dc9212c2ca7ab51415d67535563` |
| `tests/test_verification_fixes.py` | `0bc232d0a8f22ae41a0c753db84fe36c3387acf272df83bdad76277bc2dd71df` |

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
