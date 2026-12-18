# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the measured C1 prepared constraints adapter correctly reuse the existing DuckDB SQL and checker, preserve physical typed rows, covered scope, request validation, stable reference, verdict modality, bounded examples, disclosure, native/refusal distinction and legacy direct API? Confirm concrete errors with legal inputs. Review the actual changed code and tests, and prioritize verified correctness issues. Do not require new compilers or coverage outside C1.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check actual new regex/splits/slices/special branches against a different legal input. Report only concrete wrong results, distinguish blockers from hardening, use concise final verdict in required format.

## The change under review

The work from `HEAD` to the working tree at `75333b890a50` with uncommitted changes. Its diff is `.gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/diff.patch` | `238a7e16425d8d01b764f856c59e4b0bc88c4080eca3e61a1232527b26626776` |
| `dev/components/COMPONENTS.md` | `8f2323ea2a8f8bd974b4f0e09b71ed32a44d9110d1073c395de955c21951ebc8` |
| `dev/components/graph.md` | `0d944b02e18110f51dba6f55e1b94723ff2c4eab531e7dd33f95e71f5af9899f` |
| `dev/components/modules/_root.md` | `3adb11da76a44cbf456f3ba18c306b19b996e95073041ff4ef2d8a12f0836890` |
| `docs/reference/disclosure.md` | `30e803fdd263c065231d14670a959065013451569c05b06c341e194f5e1a1974` |
| `docs/reference/python-api.md` | `0e86aefb569fbbb95f3b4b8240b6943655d936f46c672c22982ab56baf4541b5` |
| `src/gnd/duckdb_check.py` | `c80d75557a8e239c37a9ee08753fc518a1d1bbb8b9b0ceedb22c9e23fb3f8365` |
| `src/gnd/prepared_derivations.py` | `90f4876ce8956e767c4ab6273ba03b89a46a6f4ecc8a39aa4304f2da404b086e` |
| `src/gnd/rule_backends.py` | `e85d4295b70de7f44468780383b23669bad4344c7be0101efeed0df0012bff2b` |
| `tests/fixtures/rule_backends/capabilities.json` | `b1eb5e29e12a84d197bd377887815081a263c44e6f89ec866d329598bf608c0d` |
| `tests/fixtures/rule_backends/phase-1/dynamic-query-successor.json` | `548ddc5ee3d24fbfab4bc6d5b1030406d39b1f40e51173b1184520639b6c9e4b` |
| `tests/support/pyrel_application_successors.py` | `79c4589043d3cf1921b8fa0b6f06ee5ef928189a248cc6f49ccf2badaf868349` |
| `tests/test_rule_backends.py` | `47c4916968c4eb0a8f72d78927d2f9560cb13b1aa3320c7622031da42952c0e1` |
| `tools/gnd_layers.json` | `208f12504495fdfb23017138ebb252a954a9669aaab05d7f34474da4d5ceb718` |
| `.gnd-planning/milestones/rule-backends/notes/phase-1-spec.md` | `3cc5b582ad89c966345256e413bf1dddec86f043c707db045cbff60b03ceaf5a` |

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
