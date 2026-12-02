# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review issue 398 public migration guide and CI checks for catalog coverage, operational accuracy and old URL and fragment compatibility. Reproduce any regression. The full suite is running.

## The change under review

The work from `aded50cd` to the working tree at `e6a9150e7eff`. Its diff is `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR5-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR5-r1/diff.patch` | `6469c7cfd7e13219824f30d7382652e5abe6fdbdeebeecb50f904c57f2606d33` |
| `.github/workflows/docs.yml` | `919a1b7161ac5b87ec596a107f820b9ad815633a6f96b5f90c5c7b9ed2eb83e8` |
| `.gnd-planning/milestones/goal-based-skills/notes/phase-GR5-spec.md` | `ff313749c2f233c997d56a19c155c30c75199f3ed61936a13bfc8f76763b4400` |
| `.gnd-planning/milestones/source-to-theory/st2/st1-prompt-snapshot/representation-format.txt` | `39d642fe09b277fb8b4f7ea7b326219bb9472b5d6f8c0144279c55b358e6d344` |
| `CONTRIBUTING.md` | `19ab5befc5490b3ebf6ab5087bffc9de97e3c8c1d46689953d0f603e681240e0` |
| `README.md` | `c2fabdf031800b13a0c7b2e41fda35603484e141ccf197cb37f4860671d41476` |
| `docs/agents/codegen-conformance.md` | `cca6725004bb0599d59ae26f0691506c2e00288a4fe9fcccfb0470a5b666d734` |
| `docs/agents/dev-session.md` | `c2c442d8aeb2a8974d763df2b20256e5c42177b961f5973a75052896dbcec538` |
| `docs/agents/documents.md` | `1816fc16b6b60b118b47523fba53b286c1252328ebebb09f443c31104840e544` |
| `docs/agents/evolve.md` | `915559c0302d295c813793ad8cbafa846cd86ad39202fe47e608c0a1e02debe4` |
| `docs/agents/export-and-review.md` | `d2ce8a8b617fa23cf18885e010fdf7a3f2757be4deb9023589fdffa244f8a16e` |
| `docs/agents/index.md` | `c139dfb775f0570efcce3c2c048d7d4d100dbe4e21a796bdd909fe00cf13b3d9` |
| `docs/agents/install.md` | `cc8937bbb734f460fbb632149369a9dacd1a2b2f6584ff4ef8cabe4b5fca90ec` |
| `docs/agents/model-from-text.md` | `684949ecd3569ca8082cd65a5205b0eada788f5a89b65bfa0930f28f782b7b23` |
| `docs/agents/skill-migration.md` | `590993ecff2cb95ff03f4c22f9e5b6a9ecc8af3770c51d740c6d305f9d880f29` |
| `docs/how-to/grow-a-model.md` | `b6027d09dcd8457728d738dab86cf119bc612d95b3652381ae3fe674a372c0e0` |
| `docs/marketplace-plugins.md` | `c485d99a805030a1885d29e0087d2f397221a2dae344d01451517f78add84986` |
| `docs/reference/cli.md` | `d3ca7426b9cb98efc019ff305950929a50ff5c2056cf438f64a92d4c68ca60f0` |
| `docs/release-notes.md` | `8471564775fb9e15193b0df151a6ce49ec237b8ca2a90b1b6812b86b1a62881b` |
| `tests/test_skill_migration.py` | `426ec7d38370a84403fd1e858a1a947cdfc6e3bdacb5512e60d4caea6592e7ea` |
| `tests/test_source_to_theory_examples.py` | `9fc539aa1a9c5110fa660c411330316be5a70d2760951c95b6bbaf55d99039ad` |
| `zensical.toml` | `d7769dbef3c38426e3f3fd3384b18abb3d20ec590f9e785764a193a3bd990c7f` |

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
