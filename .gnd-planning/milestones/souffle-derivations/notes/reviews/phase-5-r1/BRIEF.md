# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the phase 5 candidate prove complete source clause coverage and bound worker cleanup correctly? Check YAML normalization, group disappearance, timeout and refusal precedence. Give a concise verdict. Review code and tests statically. Do not execute commands. Performance measurements are historical observations. The close panel is separate.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair. For each added branch, regex, split or slice consider a legal missing input. Return concise numbered findings with severity, path and line, input, expected and actual or predicted result. Mark evidence limits. Stay under 550 words and finish with exactly one required VERDICT line.

## The change under review

The work from `fc6f1e40f710cca6c31d4d66a368cd478eced2ba` to the working tree at `c3f2373d6c8c`. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/diff.patch`.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- dev/components/COMPONENTS.md is provided as the generated inventory diff.
- dev/components/graph.md is provided as the generated inventory diff.
- dev/components/modules/_root.md is provided as the generated inventory diff.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/diff.patch` | `6e4c796ae33013831878c1531d5f893a5a06261f13fd53f4722654ab2dd24a04` |
| `.gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/results.md` | `8506a1e252b30d7e53daecbcd1ebf544c809cd5ca9327ac2a4add18292c87e12` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-5-gate.md` | `c587d0cfe7896e36d1984f8e552e2926e16677f9c684e2d3c4959baefe374afe` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-5-spec.md` | `76d910df97499aff5bd12aa5f5408be8808de4d0d5ea2ed14de40fbef5825962` |
| `docs/reference/souffle-derivations.md` | `5d6f58aed0f3d18ddcc3121f2a5da5d4a1b80a0ce4c7f426998b12640fdfdb29` |
| `src/gnd/derivation_backend_process.py` | `2eee339375eb3c0f0b45a27ade1837a35488d7a043e095a9d00aeb46dd4a6f52` |
| `src/gnd/derivation_backend_souffle_projection.py` | `8c12362843f14019aab471bf5bac56af1acfebdedfbbd968341d22e390a45243` |
| `tests/fixtures/derivation_backends/souffle/phase-5/dynamic-query-successor.json` | `20c9fd4515ddbf319390d62e3c53340ad2b9056a475c96383f816bf5a0ce89b7` |
| `tests/support/pyrel_application_successors.py` | `c646010a5ec9a53d38e28c3639967caefc2fb13a892daa89ae6b37acd4ca8502` |
| `tests/test_souffle_derivations.py` | `bb06b8d8697c4023960cf4a3c99c7f9f0368ab873149bd3e12934a2ca1d149c0` |
| `.gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md` | `d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33` |
| `src/gnd/derivation_backends.py` | `f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2` |
| `src/gnd/prepared_derivations.py` | `8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de` |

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
