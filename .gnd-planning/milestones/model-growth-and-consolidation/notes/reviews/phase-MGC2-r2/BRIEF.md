# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the exact-name disclosure and installed legacy replay repairs discharge F1 and F2 while keeping fresh publication and changed approvals fail-closed? Focus on these two repairs and their tests.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Only a verified installed destination may reconstruct the legacy display name.

## The change under review

The work from `367c0e4c` to the working tree at `7030ef8329fe` with uncommitted changes. Its diff is `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r2/diff.patch` | `73336517163d9bd206b0a555a0f7e3456c445c1a2d93c37f9769dcc8b7f563f0` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/MGC2-upgrade-results.md` | `54b5247f4441c54cf686205e25563be7dbd42f9e861c904c8563f1cc2011c8df` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/phase-MGC2-spec.md` | `8a93d72aeff4d4630a1d4a2fa8a6760f427a1eeb19e8829480608648e148aea5` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/BRIEF.md` | `a42cd6f07f7acb2e28ae8c8aa30cc6090ffec7ac17309052efd611d5312eb2ca` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/FINDINGS.md` | `0a1f8af8ce4da5dddf44bf67f7c00800c33677980c909d00877ab3a000b718a6` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/brief.json` | `bf1e8294514f1f1385b2739e601f635aaf092ec4c9b5c467548c6f0305beeb0f` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/diff.patch` | `055964702375d9828d11d6e659c754cc53dd4f919b4cddcaa496a4b2390adeb1` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/review.log` | `aa78bc55de72191c0a45955300164f0c1d3c9f4a53ab8999d6e8650e85a8e13b` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/review.md` | `8549978fec535af253c2719c0e88af7e108980270132073b079faf1290c040bb` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/run.json` | `b462edff99c2c62162967cb0b953fadadd2ddf5a7cad0871bf2428878e0fb6d0` |
| `dev/components/modules/evolve.md` | `45e7964e3366abc9dc2f393734a6ecaab3ac8e42c6ca478628e0bbe37faa8370` |
| `src/gnd/evolve/publication.py` | `d06d136ac39b59371d34859cde5f825863ca5cbf9876959818d2cdf520f047cb` |
| `src/gnd/evolve/publication_model.py` | `b7a139254486120cf2e1d3e24f6ba398a1fec414a4a370e6baa0a8faab2b59df` |
| `src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md` | `622e97471e687ad2a03f68577d50aa6ff8bcac6285fc26f5395a4a9bb9694c8b` |
| `tests/test_authored_model_acceptance.py` | `0f87d600511a85250ac08f7ff657beb5d299f25c6e7b17d740da0cb75fb66db2` |
| `tests/test_source_scoped_constraints.py` | `38b0f3f6b456f8934a48a9a9dd987782d7138c87e6ebfd7439cb7ff419ef33e0` |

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
