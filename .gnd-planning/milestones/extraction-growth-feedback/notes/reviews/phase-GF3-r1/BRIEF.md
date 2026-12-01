# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the single-model candidate and seed-reuse report satisfy the phase spec across supported readings, provenance states and replay versions?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Distinct one-slot reading templates support a cited, bounded suggestion.
- C2. Seed neglect uses cited seed/grown origin and distinct fact usage independently of reading overlap.

## The change under review

The work from `8b06be44` to the working tree at `275ed6b8c2a1`. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r1/diff.patch` | `d907f91f80b103c1cdafaa4c9c72b5dea6f14cbcaea8b6cc1ddd987e7aa86cbd` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF3/cli-successors.json` | `9e2646752aece8f0fd88784da85101fd8648011541f0971fed01520bbfee4d19` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF3/dynamic-query-successor.json` | `404c4c7d0ac46310be9ccf4e333a763541198f4d5941af1f7f347a4692a09d2b` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF3-spec.md` | `652d0baf3fb6e63f58a93869d63bad332d84fa45af736eb8d18f85551e276855` |
| `dev/components/COMPONENTS.md` | `d41f177fbc018a2ebc4add94b38865f79feba91c644526e6f23e848cf00756c7` |
| `dev/components/graph.md` | `bed60094742f1091c7661d36ddc48319118a556f0132e71c8a5edf4f51be4919` |
| `dev/components/modules/commands.md` | `e1ea178b3d706533257012d98033c40a4f928820ca571222f9b987f900f5d83a` |
| `dev/components/modules/evolve.md` | `bfdeebd509d4826d2b747209d59e9202ee7a2ab0931ef2853ee9bb3c2870daa9` |
| `src/gnd/commands/evolve.py` | `a4cf68a60aa028ec802dfbbd82b338c18955e56e1259b3f086c58822d4f8b502` |
| `src/gnd/evolve/candidates.py` | `95f300f45a441e31ac8e344979b371ec7dfef8fe8a81f137d82b08e401007538` |
| `src/gnd/evolve/cli_service.py` | `447b6bf036b81e3eae842f1a5065244352a786e4ccdfafd08afd59e987bcfa50` |
| `src/gnd/evolve/kinds.py` | `f0b6802b28a6648c7a5c4c2bb0f3d8f627f5fd90693e994fa03e52abe8da6652` |
| `src/gnd/evolve/models.py` | `49ca86f567e2f2fa9cc8d61eaca4269c5e3999a47dc0ef04b0e72dda7b0a7ce1` |
| `src/gnd/evolve/service.py` | `4196d509d9b6fd81e1cba502f91c675bde19cc5aa8428c4b07aaf6346d236255` |
| `src/gnd/skills/gnd-consolidate/SKILL.md` | `eecdcef1fb8e285646dc037cb801a1a6f5226543f0c99a32c4fbc2c4a06bfd29` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `16e6d4b07a07cd46bd544f62c38ed58c992664ffedc8921dfb0575af20a07117` |
| `tests/fixtures/kind-growth-feedback/expected.json` | `751868d1fc549d12c2c5e35fecaed8f7cc12486da03747f35410ef6791336327` |
| `tests/fixtures/kind-growth-feedback/grown.orm.json` | `c59b2e0fbcdce7172754662c0948a5bf630edf45a9628993491d3ec9d9e14e80` |
| `tests/fixtures/kind-growth-feedback/seed.orm.json` | `6371518f01090338184e0ac41cceeb4476de67b3a3f7631b15c6b2a2b1e18f3a` |
| `tests/support/pyrel_application_successors.py` | `ec8ab37a84dccde9a7e514bc78753fffb8e5b16482a2b8766b869afd5c55f4be` |
| `tests/test_consolidation_loop.py` | `df9e25afee5f56f1c28d3739529456b11c62b2009d36ab702e444ebe9fda8f38` |
| `tests/test_evolve_substitutions.py` | `d102916627355f87ae042882a30248ff02f6737211021e61889b09c397b720e6` |
| `tests/test_kind_growth_feedback.py` | `db77529c6c9043d020c3ca2585f09a8992408d301c8e6e0294e541694b05bd3f` |
| `tests/test_rf1_cli_pins.py` | `1722cf95699dd3dd97741e155765e79ec8fc1a08d296c8e05aae3c87c42e1c78` |
| `tests/test_rf5_commands.py` | `fc92a8e6e0269d3b710a2b4fb9f80e601f96baf208cb60f54d0b70082b8b04ab` |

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
