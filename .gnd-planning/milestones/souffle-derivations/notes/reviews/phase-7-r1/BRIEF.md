# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Assess range proof before join work, typed support before compile budget, complete role source validation, the shared optional callback and regression controls. Focused checks passed. Static review only. Process-tree measurement runs separately. Distinguish legal validated model counterexamples from private hardening. Component graph presents the first three examples; full component facts retain every import.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair with legal unseen inputs. For each branch, regex, split or slice consider the input class. Return concise numbered findings with severity, input, expected and actual or predicted result, limits and exact final VERDICT line under 450 words.

## The change under review

The work from `d30e348ec4de445abbb2d5791dbed2165d3ab731` to the working tree at `fe3d238031e0`. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/diff.patch` | `460d44fcd1dbe25a1223d3f7944793da14d8c7cf39471e01d7e2d67a400d101c` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-7-gate.md` | `9b21c285e1f1203cb14aa340d4bf2a579a47b8d2a30d07a2bfe67fd1fe7806a9` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-7-spec.md` | `d326c883e1b124e9a89c3860e04ba673849778ab598f8a8c5443c7d83e4d87d3` |
| `dev/components/COMPONENTS.md` | `46e8c35bedfa851e9a407e55781c68f5e5a0ec45e3dd706a1bd1e577439270f2` |
| `dev/components/modules/_root.md` | `7986394486484b5335261a714ac8fad80bc1833312b7fd00578e8e8d257d2d99` |
| `dev/components/modules/export.md` | `b821b6d714c22e2585b0271b915bbddbfeb3790d581261176534b949b4ffbd70` |
| `src/gnd/derivation_backend_souffle.py` | `1ee1b3fb66af3414eef463221c4a5ea96720157b544dc7a046b31e18fd21a632` |
| `src/gnd/derivation_backend_souffle_projection.py` | `b91067de0782974cfb57c1c9dc0350350eda42985725de7b86a4237442a69fb1` |
| `src/gnd/export/souffle_integer.py` | `725d4b5188c4365c048ba8348fd89a7e37ef2e71fde7716b64d2a09bab40c4b1` |
| `src/gnd/prepared_derivations.py` | `df73c17ea7afd1676008066e0f99b2485b3cb49ca9bd113a3bc86d87cbb210c8` |
| `tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json` | `e27fb1f9e8704521fa0b7aa79c5b2dbb09e881cfae4cd49991bee85cb776ef58` |
| `tests/support/pyrel_application_successors.py` | `04bee1ebbb0109d50bbf7d3334784e3829eb73b7dd70a32cfc27294b56d44dc3` |
| `tests/test_souffle_derivations.py` | `ce15069d7bbba59025f33eae9b6477198c74b79795e1a2be2bbd1f9d81b56a01` |
| `.gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md` | `d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33` |
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/close-r10/FINDINGS.md` | `9d64ced05db51d0b0b4c9f5832ec0ae2a16b2ca905887a25d9009f712caad1ee` |
| `src/gnd/derivation_backends.py` | `f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2` |
| `src/gnd/model_queries.py` | `0caa8a3082e1c1efbe9b82d02c2c778e38a3e6b43ab29cc90aba7a7c27ca3512` |
| `src/gnd/export/souffle.py` | `a44716c6e7e9e4a2438c385123d7540d984a4b0ddb0ce41b089b40b3cf4c33c7` |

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
