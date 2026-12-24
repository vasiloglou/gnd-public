# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the prepared trial fix its protocol, score sessions correctly, and refuse every run nobody approved, and does the guide say only what is true? Focused tests may run locally with .venv/bin/python -m pytest on one file.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. A task counts as completed only when every rule passes or has nothing to judge and the end state equals the goal; no failed, invalid, undecided or unstarted run leaves the count
- C2. No adapter call can happen without a matching approval, and no call can take a run above its token budget or the trial above its approved cap
- C3. The three arms differ only by whole added sections, and no hint carries a value of the task
- C4. The sample size, power, exact test, planned comparison and cost ceiling are correct
- C5. Nothing the runner or the guide prints can be read as evidence that hints help, and the credit to Soteria is accurate

## The change under review

The work from `d44db9b8` to the working tree at `19820bb86771`. Its diff is `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/diff.patch` | `f287600dd745bbc68f1736c4194b5c905b947d104041802be59c2128406fc95c` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/phase-2-gate.md` | `fff0c5bbd434dfb04d293e9c9d859a3ff02a41f6153e1e50a196f5e6c494b2a2` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/phase-2-spec.md` | `041f1a0071be60f79a16fd51476dedc1cbfdaf880f7aeb05accf55c4beaa8fdb` |
| `dev/components/modules/tools.md` | `7d57b846a085dfe8c21807ccbabe4b05d186f928b4e62003c3a97f7a0b272ddd` |
| `docs/how-to/repair-agent-policy-failures.md` | `9600734a78c1cfed656d43d465972ffcd8f669668f37b9537525ded0e73dee6c` |
| `docs/reference/python-api.md` | `590cda3e31ff4990dbb78ccd5bb27ca9ac69e884a1ed373cad62caad279dc0fe` |
| `tests/test_documentation_tutorials.py` | `866631d5520d57a4560bfd4329c61c3bd897f07ccdfc8cafe5b6cfd25f544524` |
| `tests/test_repair_trial.py` | `4ed88abb44c787a0566930e5f79467bebcb3a54258bda22b92ead6b158e633e9` |
| `tools/repair_trial.json` | `b25bfa5bce0aef0862e50e0f60e211e86506c6e97e4b79fd535c8fe9731d99f5` |
| `tools/repair_trial.py` | `daf02cdcba97091a1172cde5930d7fa97da23526a7f6c40b1c682117bffb03b9` |
| `tools/run_tutorials.py` | `bf64b807ab98092051063a89ac6d0373d05022714375d1b7bdce556519bd2d2b` |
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
