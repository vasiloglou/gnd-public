# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the version-selected record, capture replay, ownership, evolution and publication meet the NI3 contract? Use defensive code review and existing project tests. Identify incorrect user-visible behavior, with attention to v5 compatibility.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Authenticated closure and authored ownership survive nested flattening and ordinary evolution.

## The change under review

The work from `36ad9a5b` to the working tree at `0c2212b2521d`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI3-r1/diff.patch` | `4dc83f7660a3c6ed58d4099e5de8d3dabd954d86064643a5e637277c510df09f` |
| `dev/components/COMPONENTS.md` | `47bd07ae5bbe414ed1127ca97c5afa6c4aaf4d14f7b25b81027efb6f87502f84` |
| `dev/components/graph.md` | `a3896ceacb2e4677e4af030df07a8f91e2d981425b1a131e9a9a615d33690ab1` |
| `dev/components/modules/_root.md` | `c4b50dea94397fd6649968cebbc5eabe07585c0681d43dcf393641284e78a56c` |
| `dev/components/modules/evolve.md` | `bc31ed87afd13759633bb2d107bf09976bfdb78c4b1c53abd7ced6bc290ff1d3` |
| `dev/components/modules/model.md` | `af7ae5ca71e354d9c738acf9ffc80aab513d15a3fb66a2a4cdf6adf34445638b` |
| `src/gnd/api.py` | `afd21ba8fcd2c4d0a25d0d5fcfaebdf2089e42925813ffe094f22b9accf5a756` |
| `src/gnd/checking_service.py` | `73940f154b9ceeb10e7714d8ed6d74aa7c48a07acf81e2ea84ec27caf097087c` |
| `src/gnd/commands/flatten.py` | `70cec167221a0acf108b17b13fdcabdd6b6fa3ea37ac7e0acdabfaf59ec7a17e` |
| `src/gnd/documents.py` | `1ba92820d9a00bf350ab7482fe8795037fce3311c4cfff6533fb1a6d97952c8e` |
| `src/gnd/evolve/_includes.py` | `44bcf4cd4d8d8004794ecff67f6cde637b7b43a15e29dab9ffaf7ae8d3493d29` |
| `src/gnd/evolve/consolidation_inputs.py` | `d525ee52ba1e07294d95d07bb4df211717a1cf6ffc93db3215bcff09de3c03b0` |
| `src/gnd/evolve/models.py` | `c68237aa3429599577e2d1e3d3a8d7817c81029342256c87fca07a380384c00b` |
| `src/gnd/evolve/publication_checks.py` | `e26c3769b52f14ee56e8a802601067e94e36a748def8518b81a1fa1ff06246d7` |
| `src/gnd/evolve/publication_model.py` | `a9ee0fd25cd91e332b26cd868824b247c1e8336accb31c3a2e9da9c538e1ee38` |
| `src/gnd/evolve/publication_rules.py` | `398e293d824e910af4dbf0ac4b5a0016417032cfc8b5d9baf902c10d176c1584` |
| `src/gnd/model/__init__.py` | `bc54665cfc50c1853ac25d137f2d8ea9a17b508b16e40237fe72d495412cb2c2` |
| `src/gnd/model/_includes.py` | `ebf6892201228a0749209855b5eb06592107c78f57408dbb192d67bdb1b96300` |
| `src/gnd/model/_paths.py` | `20236b15d160606f3ee89a3b0978873b4baacd78d66fe1c9e4b2190ce48eea18` |
| `src/gnd/model/flattening.py` | `5d8dd331dbda51858335aca9c8a8937670879af5b10f282f9eff73cbffd355fa` |
| `src/gnd/model_verbalization.py` | `54751bb1db33a18bb19f121ff2991020415c1d5f3b99975c51a4a68a4e6381bb` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `07922168a75c38b7ff7aad7b3f1aff2e6e7492bcaa2f505a038683ae448b39b8` |
| `tests/test_consolidation_publication.py` | `df59ced1e2c2596491fbf972f408449af7fca005d392cf3f54e9b39db0836423` |
| `tests/test_ir1_judgments_includes.py` | `149a0cbdffd155565ab0917cecdba4a223f6dbf06ddd027a48acfb3e8155642e` |
| `tests/test_mc1_guards.py` | `bff60f43156dbe5304dfa34c5890756da220f2b0e0053900367ef6948001ba66` |
| `tests/test_mc3_evolution.py` | `f509ceec381e4d33674c0b12d5f4233d5b0edd4d86e5b98cd3825c73f7f3aff6` |
| `tests/test_nested_include_consumers.py` | `e7dc9ea3499192296ddb16802749f1310b48419b63a828f3f6fdb61096ab2790` |
| `tests/test_nested_model_includes.py` | `15601bfd52fb47855af66907cb9e9660887dea03658a84eda4bfa081c3a50e44` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI3-spec.md` | `d318b7caae0d616b5fe945e74f53ea7e05c2f02f1ffe9af7be5d7c5467ccb367` |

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
