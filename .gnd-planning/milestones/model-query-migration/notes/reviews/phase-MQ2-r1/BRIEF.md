# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Inspect the four new lookup contracts and their actual consumer bindings. Can they change malformed-input behavior, identity, freshness, cold imports, or ordering? Check a small sample of the disposition table for misclassified retained reads. Use at most two ordinary targeted probes. Do not rerun suites or delegate.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. 67 migrated reads across 63 policy rows preserve their caller semantics. Three counted owner reads are added. The resulting 227 rows and 287 occurrences match the exact scanner.

## The change under review

The work from `b437e30d` to the working tree at `b437e30d2689` with uncommitted changes. Its diff is `.gnd-planning/milestones/model-query-migration/notes/reviews/phase-MQ2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-query-migration/notes/reviews/phase-MQ2-r1/diff.patch` | `03210a2dacfc4481773ad41d3a78277029cf8ab0ee534f05af8a80d577ff36d9` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ2/cli-successors.json` | `90527a870adfba979d18a36d641b15e38e16a685eb5363ce564891eabc8697e3` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ2/cold-imports.json` | `5b56bea689fc43cdddaf7e1916a7fac9307ac26283d498a0bba73ce2264aac0d` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ2/dispositions.tsv` | `99c25019ef84baecb66f6aec268753813e2613c8443962fba796576a6ecdb1a9` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ2/dynamic-query-successor.json` | `381b9ff93f16753c4bbdf2c95cde027c61045ecbc41d34bc1fe49a28ab6a50cb` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ2/query-successor.json` | `4c321b3519653c88eddee9e3abac8269bc7b036057b594eba611ea7a5321da45` |
| `.gnd-planning/milestones/model-query-migration/notes/MQ2-routing.md` | `c603e12afd21d44179577d635fb84284ada80f55ce0f83c8c08b97e1bbc46908` |
| `dev/components/COMPONENTS.md` | `cdb892e42ff28978086c69d269f3a0c8b5160db2e607bae717a1e1f60f19f4c7` |
| `dev/components/graph.md` | `7e176b2061d4cc052850954a352603a0e04908bce51b93ddc7e00fd3931b5f33` |
| `dev/components/modules/_root.md` | `92af02965eb78c3db3d055fc557320630a5df84ddaaaf47ccb743c3734842609` |
| `dev/components/modules/checker.md` | `78235db481a17121390eb8e4f32ad4076b3f9633260c2a08d2f9d3a1d342ec76` |
| `dev/components/modules/codegen.md` | `7a6482912512c7f028d037a174f93a72ee0111620ed05a24dc3de2678ac43a19` |
| `dev/components/modules/conformance.md` | `6fe22643ee01ceec1f83ef9a526b2cb5ccc206e86859c674867614d7c8c5350a` |
| `dev/components/modules/evolve.md` | `a1e4c902f6a7d97979c0e8304a7fce725b4a65d2adb156236fcbd8ab24a1bcf6` |
| `dev/components/modules/extract.md` | `d0d3b55547759a0ec120f870c504efa018c217ff2bc78398e01431a495d986c1` |
| `dev/components/modules/fidelity.md` | `50331c0ee3a37e5d31f6e2dcd3bac1cbdbe832ac4919ffc86394bb6f17b205f5` |
| `dev/components/modules/recovery.md` | `794f6034992fbc13f4cc0baccc05beffc8da47dc0647aa4e1a83159b84866cec` |
| `dev/components/modules/synth.md` | `5e9a2f49ebc06485848272d22c225f079b2bc7934458a4970ed4d3c44a62b4b1` |
| `src/gnd/admission.py` | `6f159202a6e9aaebdeabbc3a018b3e39d3bd981182a1a968d5f25478a0170e52` |
| `src/gnd/applicability.py` | `c1342b21e049d010b5c5dbdb813bb9a33ef32bf884d6d304b6f51288cb5841c8` |
| `src/gnd/branches.py` | `3f597c33ca14c49ec774c44eb8b56130b311cb472a798446d890296f3e0c504d` |
| `src/gnd/checker/_core.py` | `e1a4d003fbbd1cbf73d52b02ba1ac94108545b34c871c9fe9734f6e7690e9e3b` |
| `src/gnd/codegen/docstrings.py` | `733c87fc0ac4f78bbe2e360ca7717afa2f7957db25a69c5302a10d8b5c864ce3` |
| `src/gnd/codegen/emit.py` | `81d22df3876b219a3792314cdefda58098cba457ff6dd0d55210b297954e11e4` |
| `src/gnd/conformance/structural.py` | `dced9ce599bd5d008781fd827b98e33217c38d813640f436589c74e7e2fb04a5` |
| `src/gnd/correspondence.py` | `fea40f68f506b92f8aeaf46d8bcb56025ada93541411db28aff3bba1af4fc652` |
| `src/gnd/evolve/service.py` | `294f674ca346d3656a566915cb996923b267243c9c1c38484b3e16426c62b323` |
| `src/gnd/extensions.py` | `dcd63f8bc94dfe71479721de2193fa79818cb9a0e94bb41f987aa5bf4d0d3b22` |
| `src/gnd/extract/projection.py` | `79286abb39d908a8b7a08b831eb8f870aadb1aac969caec429500f87ada8c7a8` |
| `src/gnd/fidelity/doccheck_service.py` | `afe837910e125052fe536e7dd70089f7726a3b55b3d0248bd376f9b3519713da` |
| `src/gnd/fidelity/match.py` | `6d0da2682040fac80225dd8aba4492dc1f0e763e3c933bcd8f63339548ca393a` |
| `src/gnd/graph_snapshot.py` | `2c7468fb3739c328bca037808a133e9897e31b069dd5b0a450999a62be3a282c` |
| `src/gnd/model_index.py` | `76b0f8ee1519b70e0572ed46f7825f544fe680febd5c56af7d504a1e027f5523` |
| `src/gnd/model_queries.py` | `6d5f632b8584fe17e90a74b6164d7345c840c1425557404df7e087d090a20afa` |
| `src/gnd/model_verbalization.py` | `e9565f307cc21897b3f35254410842c603e8fb206317743576393041558b9959` |
| `src/gnd/popvalidate.py` | `a32f103ac5768762dfe7d2c935ab79fac90ab70d401d09a5a239951b2a5d8029` |
| `src/gnd/proof_bridge.py` | `a0df787848c62f32315b1f2e57564d02e8e07c98f574ecb8025bad14116ad3d5` |
| `src/gnd/recovery/verify.py` | `db76b75b91f28e291d6e9474e27e81f925e9894746edd8108fd3cc46ecd326c4` |
| `src/gnd/redaction.py` | `e26c5ef7b31d606415ab5bb0d6340d1c1e6726724c42a3fddfcaca5b8cfc3ebc` |
| `src/gnd/refscheme.py` | `ce3fc3ec755641ef5e4526024ad9c921cbf5a1e3a7d80984c91411da3ce26d1c` |
| `src/gnd/semantic_ir.py` | `a01a42547f2345a0636ec3e4fbe0792a29df019984b9d558ebe0d715e6d274c4` |
| `src/gnd/synth/assemble.py` | `7187ccae37a199f7296f3e8f41363fdec249414e8748a98653ff35690081a56c` |
| `src/gnd/synth/boundary.py` | `12f068e69dae72a237e6fe9e1f981c18a6a5463881ea5e982fbabfac85e208c4` |
| `src/gnd/synth/comparison.py` | `e17e555bf1e83a8cfd73b9000a7b187c5874f26ac6e04ad9ae96df89cee2ff15` |
| `src/gnd/synth/oracle/constructive.py` | `ad64e571c4ee0763676118c19fc3e6d3f8a40cbad2c9643537dedb75b8f48154` |
| `src/gnd/synth/oracle/mutations.py` | `e8c44226fab1e5e1eb3bf915a1ff89f4c0f04ce6b729807a1d791830a31735cf` |
| `src/gnd/synth/oracle/state.py` | `f18b80a373b4a7b22fd6338ec00ba3c9e1f8cc742bf3569a60bf363a50401243` |
| `src/gnd/temporal_guarded.py` | `a9b86205d769c49242c5408b52f49642a0911968dbd6478b912cdd9deb2fdd5e` |
| `src/gnd/transition.py` | `e1ed5249474b0b67263f4c10e5cd5f8321d19f3836f73780edabd9e712f2901e` |
| `src/gnd/universe.py` | `b05940ec0dfc86dccf27b23fcfbfeccaa9c9796dc07a25144c05075c402348e1` |
| `src/gnd/vocabulary.py` | `904a8bb8d5852a66a4f9253b325de810532a4a89726b2a568cb68a47027adc4d` |
| `tests/support/pyrel_application_successors.py` | `ba55ebb9a3189cb87b75136cfb86950805ed260332698ba323f061ca58618838` |
| `tests/test_model_query_migration.py` | `e34520081ce09ca538e20c61008e09f9195978b0693ad9952d956fba574e0b30` |
| `tests/test_rf5_commands.py` | `86bc56897e4156696fbc706f554896b7ada426875f8961ac2ed57269831cfe98` |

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
