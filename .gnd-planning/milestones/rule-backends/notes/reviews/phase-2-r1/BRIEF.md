# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does C2 correctly reuse existing PyRel ApplicationOracle/PyrelOracle and profile admission in isolated 2.5.0/1.5.6/ruamel-yaml runtime, preserve stable original selected constraint refs, typed physical rows and covered inputs, guarded and derived claims, native verdict and modality parity/refusal, worker bounds/version/protocol/cleanup and disclosure? Are the five admitted family shapes supported by passing and violating actual native cases? Is the legacy standalone API unchanged and are other shapes explicitly refused? Check concrete incorrect verdicts for legal inputs, prioritize verified blockers and avoid new compiler requirements.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check source against actual GND loaded model and selected stable IDs; use legal discriminating controls for every new special branch, split or pattern. Distinguish verified blockers from hardening and give concise terminal verdict.

## The change under review

The work from `HEAD` to the working tree at `f085a6c72bb9` with uncommitted changes. Its diff is `.gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/diff.patch` | `be5562ff0f534e608628d3244dbaa8d0fe7680dbf265dfc055eb54d08c23cc9e` |
| `dev/components/COMPONENTS.md` | `6d9e4aa36531742eda6f9ead815ff823142d34352559ce0d718a6dab0f500402` |
| `dev/components/graph.md` | `17995c5bb36beee8d718983bf3777af5b75bd8f111c41e09e072aed2224e896b` |
| `dev/components/modules/_root.md` | `3398cad6bf4e31d963da49e2bb5cc22e43dd2c9fda977ca397b59a72d5f37c86` |
| `docs/reference/disclosure.md` | `0c0d1c198a9f81c1fb1665223dd026217f81e086c41cab90c15d0840acb7ba1c` |
| `docs/reference/pyrel-derivations.md` | `54810a67af1bf788d72331bea3bfea21a431e2f6fbb942d6431f9978fbad7394` |
| `docs/reference/python-api.md` | `9292e4f2c7e35ca4f9b8d6cfce50d4e17088317f21708610b2774d0ef642b48c` |
| `docs/runtimes/pyrel.md` | `629a9e6723b3e4e7c1439405f5fd129b7f6e4c1a105c79fda0e3ebec7cfdfa2b` |
| `src/gnd/rule_backend_pyrel.py` | `e005e03354897aff3955d444d6a46d5319a2e5ea08bcb6dc1e949d9eddc71049` |
| `src/gnd/rule_backend_pyrel_worker.py` | `7d2b3296b6ff32d2c0e6d132b31ffb153443109d11ce65ba8ad05b342bca1082` |
| `src/gnd/rule_backends.py` | `4d3145c3e04bef7737b8fb697d173db4dca0a59fa0e757765a2cee8cda57a057` |
| `tests/fixtures/rule_backends/capabilities.json` | `43ccc9182cc193273384b7e06489eb967619b3c60bf953028b9e89bfc19a1a85` |
| `tests/fixtures/rule_backends/phase-2/dynamic-query-successor.json` | `6d05f1467f9090f90e8f7292194aa93aa9e8b10fa5feb69de079871edc06308a` |
| `tests/fixtures/rule_backends/phase-2/query-successor.json` | `e14518ed5a9520e9a37c7efceb7e9d16dabe63d8f01fbc95aa7421cc479bdfc1` |
| `tests/support/pyrel_application_successors.py` | `5975c4a824086e8cc737863d7f2efa6fea1f4972cd8fbc0ac7e7b83f47dc8730` |
| `tests/test_rf7_structure.py` | `fc47d019da80a034c4fa3c398e3879380f34ca2c0722b95cf7876f3b7cc2e4b0` |
| `tests/test_rule_backends.py` | `f37a47cdb9b672108f8c7ec40b298448c223dd4e76b368d07119898ab6886573` |
| `tools/gnd_layers.json` | `20c25f1529007526357d126a697dc32bd2c9183c3540b38366b91233cec54906` |
| `.gnd-planning/milestones/rule-backends/notes/phase-2-spec.md` | `498a5bb6b7fb0a765d5e0e1af931e694562b83fbfa24cfdf1d9c01bbfc28d9dc` |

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
