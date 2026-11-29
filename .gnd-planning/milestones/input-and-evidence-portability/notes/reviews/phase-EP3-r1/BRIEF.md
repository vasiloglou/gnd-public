# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do portable-v2 publication and replay select the same format and preserve both historical formats? Inspect the staged diff and use at most three small discriminating ordinary controls, including a legal suffix or path the fixtures omit. Do not run test suites or launch subagents. Identify actionable defects and cite file and function.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. With fixed clock and inputs, v6-v8 portable-v2 raw trees match across root and host. Relabeling or changing a retained best candidate is detected on close.

## The change under review

The work from `54596e25` to the working tree at `54596e250ae4` with uncommitted changes. Its diff is `.gnd-planning/milestones/input-and-evidence-portability/notes/reviews/phase-EP3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/input-and-evidence-portability/notes/reviews/phase-EP3-r1/diff.patch` | `e75cffaefcecbdeda20876d54b3ff43cbeca6f8505490ded6255a6bd0b546031` |
| `.gnd-planning/milestones/input-and-evidence-portability/evidence/EP3/cli-successors.json` | `b9f53075748d70d2c547d7c56a44dd8cd2abf7fd7716418475e6ac4403040174` |
| `.gnd-planning/milestones/input-and-evidence-portability/evidence/EP3/session-body-successors.json` | `34c0a6bbe47ebe77286f9738b2fc8a0ccd7dad4fd51893023df3f35e9bf7cef4` |
| `dev/components/modules/exp.md` | `960e986f0c62e677f312cda2c37dd0f741af15d98861b68a84fe2eed66a48568` |
| `src/gnd/commands/exp.py` | `05b1d5e5353ec3e7cce502a03f451a66e5f97c8f407c5d68ed2bddea593642df` |
| `src/gnd/exp/close.py` | `47157c21cebd295317f684760e518d19e09ffb2360503d0da82174d5b7505846` |
| `src/gnd/exp/session.py` | `4769ebca1dc5997a28abb9bf072ea84b0d4401c1fc6b5d86e074bdf9f3c342e2` |
| `src/gnd/exp/session_contract.py` | `8d5c293ebf35ef64446369585283b1e669cd57171df93d2543fcad2d5cb0e76a` |
| `src/gnd/exp/session_judgments.py` | `292f9a5e51e9fd0a239cd615ecab8cd8c4a4de202c1cbd607746a237c3e23222` |
| `src/gnd/exp/session_patch.py` | `231489a833d5ae5fa8924c11cc510d13f38393effa6623b261fa1b50219db9a2` |
| `src/gnd/exp/session_records.py` | `c9240f0ac5159619b37f7eeed22a32ee79c934164ed142109f0a04a2d1fc24fe` |
| `src/gnd/exp/session_replay.py` | `4a5a941a92e358fdfa903d26861c607c10bc3fd1d4ace5bd8a9f891743753ea2` |
| `src/gnd/exp/session_runtime.py` | `92d36f93767d473526621c5cdbe331aef963bcab8b68410cc159f9c82d0db9ce` |
| `src/gnd/exp/session_store.py` | `16e4debb6428405fbb49ed336e0beb907bbdbf1d2e390de36784556d6ce77a59` |
| `src/gnd/skills/gnd-dev-session/SKILL.md` | `1422c49df9664d83ffdf797169fe0b02b2da50e2521eda2a81dc1982ae17f0df` |
| `tests/support/rf8_sources.py` | `272059f6d225a54f582fbab819693bb0c64f4dcd0f78f4e98825fe31f7b2ebda` |
| `tests/test_refactoring_session_contracts.py` | `565cef22ac2ee6a427765044648398b3919a006d03a7de9b8d6c976acbbe46e8` |
| `tests/test_rf5_commands.py` | `459835da31530417fce553c0a92186d6901d0bffe4caf178c27a760bb32a89d6` |
| `tests/test_rf8_structure.py` | `0cab813c3ba0f957aa532477072fad0ef168a33746b828c8bee68388a086cfa2` |
| `tests/test_session_evidence_portability.py` | `015844168c7b82dec53907374a9f889166601ed6cad96ef1738e9e2a95a834e5` |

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
