# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private pyrel-derivations adapter meet all phase 1 spec cases, including resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `314f949759e7e71d048242f5a4a84c7356b8769f` to the working tree at `c8693500f322` with uncommitted changes. Its diff is `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- Current red controls for mandatory repair. RF7 JSON routing and T28 child process inventory fail. The five-second first query timed out under load. Check nested process cleanup and deadlines.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/diff.patch` | `6eaf6c11c1083ff4fba78ddda9a9d3b6a41cda881e3f74a8e3eb13ed6b72d0fd` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-1-gate.md` | `003f094ff8e74666261504a8b8d4d77362eca49d5a109cb2bcdb22dfc694f033` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-1-spec.md` | `0377bec2c24bf34b2e3c6b87373cdc8bda038ff7b50e0f433295ac063713e3d4` |
| `docs/reference/pyrel-derivations.md` | `6bbd69053bbac5538d17f7801dab821befe1b09570ea2621c0e673ff79c910c7` |
| `src/gnd/derivation_backend_pyrel.py` | `34bc684a28becf71f93edc16bb8c44ec39c5b9d2a6e560b5ece85ac4e99c5dfe` |
| `src/gnd/derivation_backend_pyrel_worker.py` | `d703f0d6de275f47bfbd2dce38a4a60c02f598df826a56687d59827f5c00f187` |
| `tests/fixtures/derivation_backends/pyrel/phase-1/dynamic-query-successor.json` | `8ecd0f0052d9f89093c86a87f5f3bc6928947c0a3cdc6b82c15d11a73ed97616` |
| `tests/fixtures/derivation_backends/pyrel/phase-1/query-successor.json` | `2b91d133317dbbe18f883e7fb0c54b0e8def36de18fef9deab81b757fd8045f7` |
| `tests/support/pyrel_application_successors.py` | `bed048d8258c0fa4d4bcdc36f231fe88dca43937eb20e146e7d77d1acf1e69e0` |
| `tests/test_development_scaffold.py` | `cff15e6cb064d62bcc54ee78f50b9a5c59f21ddbf8fbe54a2d649b8955ff68ae` |
| `tests/test_pyrel_derivations.py` | `bd48a80ffa1ecd52f40e52db7d6b0f695d92aee63e33b017886e6d72e6517aab` |
| `tools/gnd_layers.json` | `80e68fe662394a7c69d7c0d083afbdf06d7cda387957df1fcd41dd0bcb6cefa0` |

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
