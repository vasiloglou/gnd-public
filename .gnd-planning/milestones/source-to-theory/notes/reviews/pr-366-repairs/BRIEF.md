# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

What defects remain in this PR repair delta, including source-mode selection, reader trace validation and inventory pins?

## The change under review

The work from `4780d1eb` to the working tree at `4df6ee05c1f3`. Its diff is `.gnd-planning/milestones/source-to-theory/notes/reviews/pr-366-repairs/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/source-to-theory/notes/reviews/pr-366-repairs/diff.patch` | `b03ab5c9ae2d2698dbf0feca71dbcf62dfb4ea9f6c9ccbd3f1e48b8e8066e8b5` |
| `.gnd-planning/milestones/source-to-theory/st2/README.md` | `662e2a434f0ee7225de8bf4fbc1c1031f8180f26ad442ee17d05b10bb604348b` |
| `.gnd-planning/milestones/source-to-theory/st2/read_packet.py` | `78fb1b80b5218c69f4530ceb2a96caa9ac1bf1fe2b8b2075c152814de11ca4c3` |
| `.gnd-planning/milestones/source-to-theory/st2/repair/test_reader.py` | `a594eda37fd248bc84ae5026eade5dc6f47863f67041284a0eb31b9c19ec9467` |
| `AGENTS.md` | `f1854974edc6d015934c3c88306b9cf89cf690d5e04bd18c888852edebef1eff` |
| `src/gnd/skills/gnd-authoring/SKILL.md` | `7d021af07a3c98751761813f0fd4435124b56f46a393cca92c2d7c0faa369a8b` |
| `src/gnd/skills/gnd-model-from-text/SKILL.md` | `15b7e6fb9859f73a368c7c634976052caef4977736ff42d2c7ecf9d6457425c1` |
| `tests/test_doctor_uninstall.py` | `30e4e88b7feccb2cbeafe86eaafffd7ba60a4415ac2dc718229e79d9f1586312` |
| `tests/test_packaged_skills.py` | `ae055eef6d9a70c86b51adb6750925f44daa7ad201ddba9e8daa1db628956dc0` |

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
