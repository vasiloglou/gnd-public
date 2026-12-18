# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Assess refusal precedence, structural filter eligibility, YAML scalar handling, count shapes, clause kinds and regression coverage. Focused tests passed. Static review only. Workload measurement is still running and no new speed claim is requested.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair with legal unseen inputs. For each new branch, regex, split or slice consider the input class. Distinguish required correctness defects from private hardening. Return concise numbered findings with severity, input, expected and actual or predicted result, limits and exact final VERDICT line under 450 words.

## The change under review

The work from `7c7de0e904fcc38c69c61fbe5099311ab2a4305e` to the working tree at `4c40eb71ee7b`. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/diff.patch` | `677b12bf2c732ae34672376078af68bb97febf72763858fbd9a07f5d834a0e90` |
| `dev/components/COMPONENTS.md` | `f4de3e146631f8aa08dbd68f96d3b3555e043a832c787da6f2dfb73ac213a093` |
| `dev/components/graph.md` | `fa53f17a053111de56b383f1bace292a64f6948dd89403f123aa2e407978fb5e` |
| `dev/components/modules/_root.md` | `4671953b4bcdfb042af1fe00f12f605b6ee06a539163603cfaa03dfcd93b4dcf` |
| `dev/components/modules/export.md` | `30c2dd886d49ed2c6adf9317e9063cc96edc855b7603dd8a3bff99114c395fc6` |
| `docs/reference/souffle-derivations.md` | `9cb0db21265ced295bbbf94c032200b17ce4215909e325f7a2a044051a35e508` |
| `src/gnd/derivation_backend_souffle.py` | `a0a1c9ed385ed9b13c340c9789f7e5449102810037c70fecd02ea7f194d18457` |
| `src/gnd/derivation_backend_souffle_projection.py` | `78ca4b40c21027e8918034eb2e6d73788528b0b16c987ec54cb0271d6f1a9b26` |
| `src/gnd/export/souffle.py` | `a44716c6e7e9e4a2438c385123d7540d984a4b0ddb0ce41b089b40b3cf4c33c7` |
| `src/gnd/export/souffle_integer.py` | `86521ab1ba1f0f6fe5971a449229506dd17b23574c42d3be2106eb7446c7a07b` |
| `tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json` | `6e2aaf0b582f7fa4029f2a3ec1a294c8b7f9f5249801fda52f9cbb61d6a8077e` |
| `tests/support/pyrel_application_successors.py` | `c56ddb9cf3a8d62e6f7f9b6242558d08ca0ce023dbdf35715af31a2953aafbcf` |
| `tests/test_souffle_derivations.py` | `04919aef938f1c2f036ffc17a67bb7c77b0e6d2db61dd6dd97deeb5dad9d910c` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-6-spec.md` | `9cf628b18591a93d525008fa46b2729491757dba93228c74bcf0ebf1d258c513` |
| `.gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md` | `d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33` |
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/close-r9/FINDINGS.md` | `19c4ccb368295db02ad507109d16f10ee08e15535a08192401f3062a4253e6fb` |
| `src/gnd/derivation_backends.py` | `f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2` |
| `src/gnd/terms.py` | `df6a33a2a747600d4061381527a31411f291c998b00573d9098b05b34e43f095` |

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
