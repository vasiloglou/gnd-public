# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the souffle-derivations phase 3 implementation repair the fifth close-panel findings without regressions? Investigate aggregate cardinality bounds, scope projection, refusal order, partial response handling, the request deadline and child cleanup. Check the actual diff, tests and spec. This is a phase code review. The separate close panel reviews the raw benchmark ledgers.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute each substantive repair. For each added branch, regular expression, split and slice consider a legal input missing from the fixtures. Give distinct numbered findings, severity, path and line, input, expected and observed or predicted result, evidence limits and remaining risks. Distinguish predictions from executed tests.

## The change under review

The work from `f100d0901fcf24beb680312583b2f56c189df034` to the working tree at `cef36e2aabe0`. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-3-r1/diff.patch`.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-3/repair/large.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-3/repair/small.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/export.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/tools.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-3-r1/diff.patch` | `ae1827abcd064b634d5ce6651391204ff89587d55d79ff35d68c28e151e0e00b` |
| `.gnd-planning/milestones/souffle-derivations/evidence/phase-3/repair/results.md` | `d172a88429efc556581dff3729df26c2c8050adf5e7181dccb259dec0bc29564` |
| `.gnd-planning/milestones/souffle-derivations/evidence/phase-3/repair/verification.json` | `ecc17d14ca15064729829069cdb43b29afdcf47ae1ce9863a53612ebc04baebd` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-3-gate.md` | `fefe490aa2388fa66d53682ff094e109ddd0a47c5bd7a606d2748c23537135de` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-3-spec.md` | `91b3ba27543de5ce0430b099f11b500deb66de9d7d1d355b9e70c0feae9c6919` |
| `docs/reference/souffle-derivations.md` | `1dc6d8edf36bfac65447659afb38ec813f43beb304931b165948429ae3502fba` |
| `src/gnd/derivation_backend_process.py` | `743418fd1350be1a5b712acb2b0729484b9210568515e44dca8ee1d05be263e2` |
| `src/gnd/derivation_backend_souffle.py` | `6ea3476f3a29fc1411d2d4251608fe2f367eed52791354d778947b135c106fab` |
| `src/gnd/derivation_backend_souffle_projection.py` | `6de3af01170223c5e6f1d743a36cbbf04390b758a5b2034d0bce8f1d7d3c3dc1` |
| `src/gnd/export/souffle_runtime.py` | `30e665775b8943d7d7e05e40ab04c74291c54badf299c493134b9cbea39f6075` |
| `tests/fixtures/derivation_backends/souffle/phase-3/dynamic-query-successor.json` | `50a77324ed14c7780b33686dfba22743e44dd8a278aa0963ad5ed37821b33ba9` |
| `tests/fixtures/derivation_backends/souffle/phase-3/query-successor.json` | `567a6e6ee3a73c425284763f8ccb32624aa56ccb5614b144128e21ff6ddf474e` |
| `tests/support/pyrel_application_successors.py` | `69d681614a252be1583577e0a6094257837ba5eabce5b711ee7aaefd364e0787` |
| `tests/test_souffle_derivations.py` | `a2b94248229e40fb309d3bfd90d731051681aeec5dbb0b89c8b5d94624778a26` |
| `tools/measure_souffle_derivations.py` | `3c1d90ba380944c596bf55f892b1da5121b77f31c879151b4082d17f81dcd9d8` |
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/close-r5/FINDINGS.md` | `1fe0b2147f9add306703af1309562e5328a2cd3d45324c445c2e7e94cff68a9d` |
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
