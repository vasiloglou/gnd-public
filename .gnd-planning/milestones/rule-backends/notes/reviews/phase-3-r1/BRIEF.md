# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does C3 correctly reuse GND ordered transition state, existing PyRel _plan_checks and _compiled_checks query results, stable operation and step identity, correct precondition/dynamic/standing parity and compiled opt-in, safe results on coverage, malformed/missing state/native output and deadline, with legacy transitions and constraints preserved? Review only concrete correctness failures of the qualified public scope. User requested focused verification, not historical PyRel case lane. Concise verdict.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check actual source against legal alternatives for new special cases and typed refs. Actual focused operations default 12 passed and native selected 5 passed (3 operation tests + 2 uniqueness parity). Report only concrete blockers, distinguish hardening, put required terminal verdict last.

## The change under review

The work from `HEAD` to the working tree at `274e6f1bf476` with uncommitted changes. Its diff is `.gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/diff.patch` | `7feab63e34763446ae6420553f894163e63cf9e0afec229c4a13d901b37c066c` |
| `dev/components/COMPONENTS.md` | `29bc6541d2b1ea71fc87137a4f7d47fb96c0c4c0462a5cffbc1508b9b7e94fbd` |
| `dev/components/graph.md` | `3da7d75ce31113d28f5ce46de2fec25210bf930e87c85e2fdcbb92b183b6fa42` |
| `dev/components/modules/_root.md` | `34efdc9c9da8762cb928ce28cd2c3c4b4bb9dcaabd7ca56ee648c921c220875b` |
| `dev/components/modules/export.md` | `bcb2769db4e0002ec08ad4c30ce81750db26f97253bed7dff99e6e66e5cf0a30` |
| `docs/reference/disclosure.md` | `096c0e350b429a3c269e18f1b7c8c93ea16a3c0aae454ce4b81a8542c686ced2` |
| `docs/reference/pyrel-derivations.md` | `96dabba812564cc8399ea08851867ed556a642aad93a984cbeb425fa59f04109` |
| `docs/reference/python-api.md` | `a3fbb7adfabb9f54dbbd0e637226b7f087883c61be171638c23a396df7312c07` |
| `docs/runtimes/pyrel.md` | `af152c02c22f93c1f3e15b977ad28465d1ec9dfc11d4affc0d5945c36e959c98` |
| `src/gnd/export/pyrel_rules.py` | `ae7d23e3665c94957d09805981889c8750b26135a90847db6511364d77be666c` |
| `src/gnd/operation_backends.py` | `3a7dcd2e4ea255d290fed60b15244744cd91bc9504a9b19787fb4676e146c3e9` |
| `src/gnd/prepared_derivations.py` | `c94891671f40081a71c3d592b963ef68b3b765d4d5080de020f495d321a43644` |
| `src/gnd/rule_backend_pyrel.py` | `e65750f90682a1364355c92c254246a6698b921aa2dcdd6f8e5cd69bdd18acb8` |
| `src/gnd/rule_backend_pyrel_operations.py` | `1e97e48ed9d2ca1b6c7d4551a756204f3fef10d579e2d198e5c11ac3ba384fbe` |
| `src/gnd/rule_backend_pyrel_operations_worker.py` | `d3dd7c542956c940e049acca02c7d4da7bbdb3fb6f5bbe1d807faf6c38eef1a1` |
| `src/gnd/transition.py` | `cf8e656cf3d177685bdd8d53c6997eb7282109b8bfc1825134f08415ef473762` |
| `tests/fixtures/rule_backends/operation-capabilities.json` | `4c35b8067965fb5189621c14f4d9259a584e88b422938bcb8b997e120d072ad0` |
| `tests/fixtures/rule_backends/phase-3/dynamic-query-successor.json` | `749124d7773992a62ee3c63646f2d87b22472af95c8bd1ccbb7381d298d46878` |
| `tests/fixtures/rule_backends/phase-3/query-successor.json` | `62411d6f018a7df379c66c2d74d293c1c2fadeaeb0f11c07e9b5a7af89526c4c` |
| `tests/support/pyrel_application_successors.py` | `43dd7d7f693885900412167185f10edd54980e449977ec86a0e33292c8187a2f` |
| `tests/test_rf7_structure.py` | `025f17e5e05534405a60c6da3e792497c24d6b0103ef2f9b3e1b5ce1cba5f423` |
| `tests/test_rule_backends.py` | `6cef2eeddd950d8507f33ec39ccc6553f1a3e2c9af0a0d76a0f95c4573ad33fe` |
| `tools/gnd_layers.json` | `291ed823672180586cf6d209d1ab13cbca1b90600e99a444842e60728f047107` |
| `.gnd-planning/milestones/rule-backends/notes/phase-3-spec.md` | `11f9849dd0270d2d9c0b9c50480ed9bcdbc690cdc90ff76c64ae96621386cde6` |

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
