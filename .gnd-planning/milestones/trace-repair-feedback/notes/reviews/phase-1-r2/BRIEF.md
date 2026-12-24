# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Are the six findings of round 1 repaired at the rule that failed, and do the repairs introduce a wrong or misleading result for any legal report, model or retained session? Focused tests may run locally with .venv/bin/python -m pytest on one file.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. accepted, accepted_attempt, best_attempt and the per-case fields agree with the retained evidence for every legal ranking, judgment gate and ending
- C2. No text that is not registered or model-authored can reach a hint, its rendered text or an error message
- C3. No missing or null part of a report reads as an empty list of findings
- C4. The documentation matches the behaviour

## The change under review

The work from `8086eb1d` to the working tree at `8873fb2dfbcd`. Its diff is `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r2/diff.patch` | `68fd66e58fcaf8ad3b65e3c9815ecca3a96f22d614993fa88fae518758f56daa` |
| `.gnd-planning/milestones/trace-repair-feedback/evidence/phase-1/dynamic-query-successor.json` | `188f4bab428531daa764dcbc5486e5350133e32aaf5df571e9289bcafa006f5c` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/BRIEF.md` | `f6aa2ff49e280764ff6ef042bb54dedbf01a6fadb4a49ed64806f2b954cb0006` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/FINDINGS.md` | `300f2090cd36d5b42aa4718917bee43bbf35456565603dc8afa7fe50d2fd340f` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/brief.json` | `a864bcee35b1acb763f370d74dd6f98b1df0a569a4beb09b1a9d39ad872ad4fe` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/diff.patch` | `aa892405f2446d060e4665f4817647b06d7f9a7ae0a8062e0e1272a0053d6992` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/review.md` | `238a2b9e2801e442487ca6b1d9ff0a69323fccacdc813b0a354696c86bdb075b` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/run.json` | `4e23798d585c18c9f903a1f32baa9001733f27c321e810e845a72129b1ff54e2` |
| `dev/components/COMPONENTS.md` | `4c4ad31734a6144bfdcee6b67f158d77197d8a5c8a754ea0914e08585c57ea34` |
| `dev/components/graph.md` | `c232d3d4ad101b561ee45e5295c5e409bdabc33350c6f0006ff6798485389858` |
| `dev/components/modules/exp.md` | `2d52d6ecb00d9eb3cd3d6986600bbadf51354377d8f3eb58d61ee7fc4d6d94f1` |
| `docs/reference/capabilities.md` | `e474107730b8726d505e38a9cce788ae3f953f473afe2a7f99b3a3b3ed15efac` |
| `docs/reference/formats.md` | `723670600c9f91e78559ca06710ce77869fafa96fa5fc9bfd65766686fcae677` |
| `docs/reference/python-api.md` | `1d54612438dec59f5d017142858c4d212b1c5fa372a9acfacc0d3810dee65214` |
| `src/gnd/exp/incomplete_attempt.py` | `e627fee723b3967ab268704b215bc3d406626f5e8e221aa952c3c4e8b690384e` |
| `src/gnd/exp/repair_hints.py` | `22457026f22dbed0dee233879d74683b5931b40c87fa2dea615df7f2996da233` |
| `tests/support/pyrel_application_successors.py` | `86a8aea69ba4aaf8b7052ebf2df60734f91282944e0dade25c1d765d64803bdb` |
| `tests/test_incomplete_attempt.py` | `a489f30eeb930aa5e1e1275ab9056cdc37f7bf683035fa539e96ab2d085cb17f` |
| `tests/test_repair_hints.py` | `93982efb7e055c1d6a5290e64512713bd72963ff8036b46e57244913b343a940` |
| `tests/test_rof4_accept_identities.py` | `ceda7089e1d0ea98276765124c9d304648e386fda10df56795a7f5de982189fe` |
| `tools/gnd_layers.json` | `6f32ce975f9b62fb1ca1487f98acba08067d01884192b6c479939be03c56799f` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/phase-1-spec.md` | `b348decd73a091dbc42fa9e0352f1e3e58ac0eece3532753b5b8dd208a12502c` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/trace-repair-feedback-plan.md` | `67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386` |

Earlier patches are listed by hash only. Read the current diff and prior findings.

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

Form your initial opinion independently. Compare the diff with its approved baseline.
For each material new or changed decision, check the following evidence.

- GND-first. Name the decision owner and guarded rule for each changed public outcome.
  Trace facts to sources. Unless Legacy applies, compare the diff with the declarations
  even when checks are clean. Challenge a procedural claim. Flag an undeclared policy or
  ignored verdict with an input and consumer. For an external predicate, inspect the unsupported
  capability, input and result contracts, unavailable case, scoped ruling and regression.
- MVP-first. Identify the first real input, public action, expected output and checkpoint.
  Challenge each prerequisite with an omission result or a scoped constraint.
- Structured inputs. Follow the existing reader from source bytes to typed values
  and check each consumer for a second parse of rendered output.
- General repairs. State the failed invariant. Reproduce the original case, then vary
  a legal input with the model fixed. For a modeled decision, try a changed model
  with the original input fixed. Show which public result changes in each challenge.
- Reuse first. Name the existing component, the search or implementation evidence,
  and what the change reuses, adapts or adds.
- Executable evidence. Record independent expected and observed public outcomes for
  the allowed case, refusal and bypass control. Report missing proof, a second decision
  owner or a reproduced failure against the affected change in the existing ledger.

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
