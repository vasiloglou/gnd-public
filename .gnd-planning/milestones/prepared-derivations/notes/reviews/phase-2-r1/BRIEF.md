# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does this API preserve result and disclosure policy and avoid repeated validation, hashing, and base construction? Check lifetime, references, exact and opaque outcomes, with novel discriminating inputs. The current opaque fixture fails schema validation. Look for any independent failures.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `d868fa94` to the working tree at `70b4cb1ed3c8` with uncommitted changes. Its diff is `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/diff.patch`.
- new: src/gnd/prepared_derivations.py (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/diff.patch` | `21f9dbf2c7f8a5686396c0febf8614cc393543f713fb4d69900321150c4323ce` |
| `.gnd-planning/milestones/prepared-derivations/evidence/phase-2/baseline.txt` | `7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-2-gate.md` | `ced0266b269ed27021f74fd0b2d20a209bf661ae4747898640c8b07e2d95dc5f` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-2-spec.md` | `36bd1fe3515240225cee58c25a1f0e59c40f954b33d701b4cf33f85ce13c728b` |
| `docs/reference/disclosure.md` | `d4abf33537df01d8301a55fcfd8f952ccadf64d71492aa8e71b8f596bcf48b85` |
| `docs/reference/python-api.md` | `6ef35900ef81f79ec707b0ed7a73436050779c1a07f9553a3ab1eaf8fea64c2e` |
| `src/gnd/api.py` | `cbb7a22853f0882cd2190d3af4418d3d62a4a46aa249bf84bfe2fe3a26fa6b84` |
| `src/gnd/disclosure.py` | `48a26e0f53a488245ccbd1ed0e0212d51c011b501b69541d6cd099922125873a` |
| `src/gnd/extensions.py` | `ec9ce269291434211fc9c57a9a479e8a902fe02a1725f8c9c3ee1dfdacc569a6` |
| `tests/test_prepared_derivations.py` | `a8cbddf771d1c8e58c85b09a5b084dbd1864b652b21e250d605f30ad4e70a5b5` |
| `tests/test_public_api.py` | `849ae232a94480bd9bd103562baa98bf6d83417414ba42c584a4ed1b925ed6ea` |
| `tests/test_v61_phase2_api.py` | `5e2002d1b69c61431bf388f6efc6d46e2b3163db6de1e548baf4f36f05b0a890` |
| `tools/gnd_layers.json` | `a306f2afea84b15132f5050fee913174dcb52f406eccaf6d92eb49131ed07ece` |
| `src/gnd/prepared_derivations.py` | `efeb89c2a0c727b3b0d267c2d243a4022119b853c33b7ce705e6f8025b506317` |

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
