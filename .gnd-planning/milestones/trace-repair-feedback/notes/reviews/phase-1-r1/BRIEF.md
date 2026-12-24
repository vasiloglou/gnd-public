# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the diff deliver the phase 1 contract, and can any legal report, model or retained session make it produce a wrong or misleading result?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. No population value, closed transition feedback or rule with another owner can reach a candidate hint, its rendered text or an error message
- C2. An undecided finding is never presented as a violation, and a rejected or unfinished session is never presented as accepted
- C3. Every finding kind of a real check or transition report is joined to the right rule or operation, or refused
- C4. describe_run writes nothing and refuses evidence that does not agree with its terminal result
- C5. The documentation matches the behaviour

## The change under review

The work from `8086eb1d` to the working tree at `5df60b7f480f`. Its diff is `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/diff.patch` | `aa892405f2446d060e4665f4817647b06d7f9a7ae0a8062e0e1272a0053d6992` |
| `dev/components/COMPONENTS.md` | `3f6b9a4fad9c7f3ea06e098dad51ad54120324350f93ccc880d70afc01984010` |
| `dev/components/graph.md` | `9f9b9ab64050dcc3d5de56d8a4f09f96ca4d508a1e7abdfd84a5448c79e3dd7e` |
| `dev/components/modules/exp.md` | `dbf9e3d59e16edc6da5f83533316113d2402e93d0e959b8de2e88e86b8f56fdf` |
| `docs/reference/capabilities.md` | `e474107730b8726d505e38a9cce788ae3f953f473afe2a7f99b3a3b3ed15efac` |
| `docs/reference/formats.md` | `723670600c9f91e78559ca06710ce77869fafa96fa5fc9bfd65766686fcae677` |
| `docs/reference/python-api.md` | `fe8c7e9da5e0324c034997fc06edc3e7d7e25f198d9250d595670569409f19bd` |
| `src/gnd/exp/incomplete_attempt.py` | `8efbb9eebfc1e68b67dedf4de55b3eb8b003b0811cc3849826052f81bd38c4df` |
| `src/gnd/exp/repair_hints.py` | `2ad33d3723bfe707c4de6cdeaef3cde0fc1c042ae7259318303ec4371eec6939` |
| `tests/test_incomplete_attempt.py` | `bcda2f674218a05f836fc2fa377d2e1fdeaffef6ae2358c90af14e9eabd8db67` |
| `tests/test_repair_hints.py` | `7480191cfe2af4384503cae8ab6a42d1741921c4162385c2bd13ad783634f37c` |
| `tools/gnd_layers.json` | `6f32ce975f9b62fb1ca1487f98acba08067d01884192b6c479939be03c56799f` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/phase-1-spec.md` | `b348decd73a091dbc42fa9e0352f1e3e58ac0eece3532753b5b8dd208a12502c` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/trace-repair-feedback-plan.md` | `67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386` |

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
