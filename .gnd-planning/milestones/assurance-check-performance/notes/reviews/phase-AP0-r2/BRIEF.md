# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Which of the AP0 measurement and public equivalence claims remain falsifiable after addressing F1 F2 F4 F5? Test the repaired bytes and their neighbors. Separate new blockers from optional extensions. Review only the AP0 workload and contracts in section 11, not future performance results.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The mutation oracle distinguishes a frozen reader from a fresh reader. Each mode rejects missing observations, contradictory labels and incorrect walk attribution.
- C2. The benchmark on wheel and source layouts avoids private paths. All fresh-process batches are accounted for. Totals for warm calls preserve distinct callers. Identify any remaining incorrect answer with a concrete legal input.

## The change under review

The work from `e41250cf52f0c870701a0d94395d89b4100134a0` to the working tree at `81bb99a6171f`. Its diff is `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/diff.patch` | `a2c713ca0fe2df7e1ed2ae296f4299dff572894df28e9b65b4d2bcca38905a93` |
| `.devtools/ontology-policy.json` | `3a1079abff74559414632ae443afbd6d873b6276612ad7d4d6bc5467537ea4d2` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/.gitignore` | `aa9adb63213f35070d57775f0c8b2f2f1a54ccf2b3677848a269d26923fe0715` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/baseline.jsonl` | `977d0dad4f489602d90cfa4e529475afff56e3fc53d38428eaf13389544d6ac0` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/isolated-baseline.jsonl` | `a3e587d1d5bce6e301b3476c35b08c1abf1a5023d3a3f21c95258e6b71131483` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/readiness.json` | `73fcd566c2e18292949cf5f43b136b87375bb9489d3be4928e0189777de72c4a` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py` | `3c4671866c68eef56bb445558796231162747a2f69310dbf722f33490f69870f` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/wheel-check.jsonl` | `4feab67e983258df65ec71cba69b2f3f7c2048392d6dd0c757b9b1adc87d648e` |
| `.gnd-planning/milestones/assurance-check-performance/notes/AP0-baseline.md` | `fd24e952c130dd3a70850ba6fd6ce0f22a64408936e17da01d570953efe089c3` |
| `.gnd-planning/milestones/assurance-check-performance/notes/auto-intake.md` | `f6e3588483c3087fb7585d7ec6974741a9680664d3a7c7328270b7b4e1d3712d` |
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/BRIEF.md` | `7b11f47a60f59052f7edeed055bc49a446b37092a0d358dc2b00b2f456bb7929` |
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/FINDINGS.md` | `2a8670d01bb603dde90b4d51a3935e51d543b6d6e0f25743b5a64cf7c328ea0b` |
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/brief.json` | `74d304cbaee9dc4d3192ba28bb0c0a54f4eb32bc2647ab3f11718ed0c03f4637` |
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/diff.patch` | `d3c2b805aa224d48098b356bd3885c00e1bde9d144fac26064570c3764e605e2` |
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/review.md` | `a3ad9a69a8dd4848cf76e20036ae5da2d33e99450132505f63d25645b1769652` |
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/run.json` | `32f5e739b99dbafc54f7f7ce2970ff531b0b4d8e0bf078a9ecb8374bb152f236` |
| `dev/components/modules/tools.md` | `80c82b3d6025f9008830619dd8419459bee58ea08c8632b35357810fbcba2fc6` |
| `tests/test_assurance_check_measurement.py` | `4ed0feecdd755e536b1f30b5ccbb1dfad05eb8444e1dfb2cb267987e645fcdf1` |
| `tools/measure_assurance_check.py` | `2f901809939cdf30a623bc4dcd4ce647a1f84b660c38059906a5859bd2a82cd8` |
| `.gnd-planning/milestones/assurance-check-performance/notes/phase-AP0-spec.md` | `c5b6901d066338a2bee220844b41e1ab7a0a0caaa99665905373502856005051` |
| `.gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md` | `65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e` |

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
