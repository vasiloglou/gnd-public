# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review ordinary catalog counts, dependency availability, caching, budgets, model binding and compatibility. Exercise legal instances. Report defects and precise fixes.

## The change under review

The work from `69d1788f` to the working tree at `86443a2e93f9`. Its diff is `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA1-r1/diff.patch`.
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/NA1/shared.log (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA1-r1/diff.patch` | `27aaa7fb465a618fb278697c4bf157d01b971e045ed0b3792e7e70497b73d66b` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA1/dynamic-query-successor.json` | `cc356fe63ff34708415c5e5c71b75c38114bfb7904ef170d5985169fe608229a` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA1/focused.log` | `36af35a7d7a9618cc1ec09b389c7c17c5e822818f1cde6f40328fcb0bd16d584` |
| `dev/components/modules/_root.md` | `d4ebf2ef898bd1d0ec23099403d623624376f004f2a946e29da84c295bc94370` |
| `dev/components/modules/model.md` | `fddc36aace24a01c803fd2ae548e6a7b36ee87582cae9080a2a6f4047307c6b1` |
| `docs/reference/formats.md` | `bea50ced014a83d7acd26b846d41bb8dcb7cfe4048d8676bb4864e2ecb3d90b0` |
| `src/gnd/extensions.py` | `ba457eba2ede916a6a822501beb77f77413f62757c5c58238af1e4498e32a313` |
| `src/gnd/model/_validation.py` | `50d35514aa44d1e862be7c213d268eecdb2f2ac97a3e57639d185f2615e5b627` |
| `src/gnd/schema/orm-meta.schema.json` | `faf99ad72e8c311380719ce32921dbccd32212072d3739745bbed9e0e500c9a8` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `faf99ad72e8c311380719ce32921dbccd32212072d3739745bbed9e0e500c9a8` |
| `tests/fixtures/exact-numeric/count.orm.yaml` | `8a74315f543600c88577291de2356f5817a95e447e6b5fc6b55da860961e7055` |
| `tests/fixtures/exact-numeric/legacy-decimal.orm.yaml` | `916f75aa2398ff16c83de7e186c296f16473bd86905f9563f8e4c8abcb877207` |
| `tests/support/pyrel_application_successors.py` | `f03dc55af820d2df669e3024366828712613f61d1f620cf3eaef4800b40bc88e` |
| `tests/test_exact_numeric_aggregates_phase1.py` | `2a98f74e462a0b4f2a130d046819b9a1df67e2ffbebfe24588a5eb7016be8c92` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA1/shared.log` | `fc2b0ecc5f159655202ff8c11630727405c0c80ae37bbb746ad3b72e94c1ce86` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/phase-NA1-spec.md` | `c001ebf1d31463769dd207d0f7a9e07119d91893326791292bbaee1010558a02` |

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
