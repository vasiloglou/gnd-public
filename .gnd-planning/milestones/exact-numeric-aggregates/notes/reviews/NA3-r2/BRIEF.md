# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

The close panel requested independent verification of the post-review fixes. Audit committed runtime 2ddb6257 versus 01a447b9. These are the final product bytes. Check whole-aggregate partial limits, joins, result type, projected heads, negative tie and signed zero and tests. Use a git archive for any isolated checks. Report any remaining substantive defect.

## The change under review

The work from `01a447b9` to the working tree at `beb44e0b1cdd`. Its diff is `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r2/diff.patch`.
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/close-shared.log (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/request.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/capability.stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/capability.stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/envelope.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/response.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/capability.stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/capability.stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/envelope.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/response.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/capability.stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/capability.stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/envelope.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/response.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/capability.stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/capability.stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/envelope.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/response.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/capability.stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/capability.stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/envelope.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/response.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/capability.stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/capability.stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/envelope.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/response.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/stderr (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/stdout (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/run.json (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r2/diff.patch` | `6555734c9769567122ab1395348e7ce31b8a4dd14bc28f82d6d4c697258ccbf1` |
| `.gnd-planning/milestones/exact-numeric-aggregates/006-phase-NA3.md` | `a8c3b1f7deb866fc4bafef94d49716eed700dc62938ad8f6343e6399400dc2c1` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/bounds.log` | `57769ddb968e18abee44d1a19da3f38dcda7ae508d6cb075effe63187baca3f2` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/final.log` | `4673553d3838303c942c5ab1ed0c20224b2a82a7cae2510452748b4f6c9f9aae` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/legacy-float.log` | `1535d7921b28c1752ebb69da290972ce838194c4689ec8c478dff91f9e1b7fc8` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/post-review.log` | `4c0a630d8fd5751971a4e42cfdae365806a67bebc539d6666ebad169f21e7c5a` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/repair-policies.log` | `6566a5cd6d7a9cdcf2b3094cf89f9e7607f0df3af0500ed96951dbb30ba27212` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/shared.log` | `0323161f8473dc6ea4c499d2dc37ef574a249d73eba7e62f8e34da92d054cd15` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/integrated/legacy-comparison.txt` | `260038be70df44ef90ef9ea083a70a7549ee53f127d19e7671e1eb4f5152e566` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/integrated/replay.py` | `88bd497213c010c4e726d40c9fdebb92ed389d0be89471c9a3c070c3ab03e395` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/integrated/report.json` | `07ef575a249eeb5204edb4c9c9ae40da704f03ec3fdf78b036933605056d8eca` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/integrated/wheel-replay.json` | `07ef575a249eeb5204edb4c9c9ae40da704f03ec3fdf78b036933605056d8eca` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/integrated/wheel.sha256` | `d71b13e4547c9c6fee054a65c91636443902a5b93ad54f17b09c9fd9739c9384` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/close-delta.md` | `7e4aae80772f639270f41e7e5fd3ee8e46ee4cd5b70f506be0a4c1a397fa0ac1` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/close-request-r1.json` | `0ee3cfc045d8d168aae33970dad6acb1d59b2bef0db9e67815c7e3b5e76efba7` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/close-results.md` | `62b11158562b28984560f8586f9ae6a0d83a3da1befa0217c3e04409bb25ffae` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/BRIEF.md` | `f5e879a55df11591d6e986396611d6af8618e4ca3b621dcf2701c7da019e61ff` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/FINDINGS.md` | `a3a510216243e61f81cc358539540536f5fb5cc494c9c4dd4d373abf452c71ec` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/brief.json` | `6a83d92d63dbbdbfa1e47c261ce3018260f9c810712fbdb02b946c42eaa4c537` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/diff.patch` | `4bcac6c4a6d6473c294410afb5198307d51226a1f8d291c313520b1eeb7ef7f2` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/independent-review.md` | `9bb4a32d61b057ee456d99d788d860ea9d6be1595f968be903da4401c77924e0` |
| `dev/components/modules/_root.md` | `d50fe9ed1b287b530ff179de778e8580a78b759287e400b875b5c620ecd300c7` |
| `dev/components/modules/model.md` | `3fd8b98fa732e71871735a2ce124cadfafdf54f219b98057293fb1527d49be81` |
| `docs/reference/formats.md` | `2fe2e91923acec14fb0b76a32aa6078c9d533a9ba3b6e85524a36fbfda7a8a90` |
| `src/gnd/exact_numbers.py` | `3fd724bcf909528ce81296ed052ca2841e4818e42923dd6a9b96d3ec0d192c3a` |
| `src/gnd/extensions.py` | `2bffe09f1bc019c08b86aad77cbc526b6fe3b35165a7574b5e07d72fa70d668d` |
| `src/gnd/model/_validation.py` | `b0ffd3d6723a28119f627c0e27e4836b17c4ea256bc06fd7e12216ae68928440` |
| `tests/fixtures/exact-numeric/integrated.json` | `f48bbf44c977c2d0d6fecfa6ed9cd71d06614d43f516c74c40e3c854d149b414` |
| `tests/fixtures/exact-numeric/integrated.orm.yaml` | `aea15147f3b862728d88a40dc10946e0d2a35e419939dba291417856ef8ffa62` |
| `tests/fixtures/exact-numeric/legacy-tokens.json` | `fba5063dc2b95f7f45f5a322f8c28cfb1bc80c03cf18f8fc0527711970e3bad0` |
| `tests/test_exact_numeric_aggregates_phase2.py` | `ae9ba0a3d780880fe470f0128f64b05f9079e229c66aac558335a5345ace4bf6` |
| `tests/test_exact_numeric_aggregates_phase3.py` | `38bcfcf73daa7abd28fdf0327d90939ae50d88605b9b7d7ceb40d71d9366b8cd` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/close-shared.log` | `dea9d79c9ab1a51f5058b4765fff25da5f6da485848225fd027e39f4ed4151f0` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/request.json` | `93e98ab009b2efa8d5c506a5094bcf79aa0a59b9b36db5614f23a0d5edd26769` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/capability.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/capability.stdout` | `5ca3a9dac2026e56c221fdd34380c7d7d45ebbb51c1d01b7c17c75cb076a0be8` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/envelope.json` | `7a7be8453e9ec59af3b39c49a618236ac64e7b755dcf2164b8c36d6cd8d62f76` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/response.json` | `ae9c8ebc788ba548ffa5487744f639afcfcfb6fd808cb998a1233b383ceac8a1` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/claude/stdout` | `a7e8779ea8e0b8b8b096ec409be727c0f95cc068806a683c1d638440b5cbb42b` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/capability.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/capability.stdout` | `34ddfe0641ace4caaad89106468d9121bfa81978990eba230dc810985d00310d` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/envelope.json` | `1c4c498bff91da3a02d465193c51c7707e8f5b67c235071b958a30f2982f063b` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/response.json` | `c891e27abd308e839b85096671a26dd132f005a50e4a883a56f66f8d8f4dad42` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/stderr` | `ed4e9670c5746a2d5852d4fa48ccd043ec44cdea3767506facdcc6457bef21f4` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/codex/stdout` | `af9b14762a15e1e37a20903c8b9ee35a81f4e6bca283fddb683942b9e4ecc3b9` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/capability.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/capability.stdout` | `b5c6e1af180f48adb3700982e7b06e905f29d2965f047eaeebd0b5c4f676b632` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/envelope.json` | `a0165a087deb6e20d1cdc743aea1332d03daee6e50fd45494673052d5d56f14d` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/response.json` | `9aabc8cc83c8a85b18fb8a8f3bf0c070108d49344324d17d5602aa1059d82e65` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/stderr` | `b57cebcb570e49004344455caeba4a6bc1b028464558a9de3525623a70b550c3` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/gemini/stdout` | `baba5b40f8cb97da87a2520d7c22286abb2e965e8765891b70d1ed16f067c33c` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/capability.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/capability.stdout` | `5ca3a9dac2026e56c221fdd34380c7d7d45ebbb51c1d01b7c17c75cb076a0be8` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/envelope.json` | `2430a7c0637b939811f9e859fe3aa9c41ad568494f9d0ece15084ebfd8f91cd6` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/response.json` | `c97afda83b2b1d89e87d3519aff05afc35a12820183dfd89ae471839961dbfed` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/stderr` | `84a7a92addfe6124967bec188da43c69300fa0c093fdc46484e5700bb5091db1` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/glm/stdout` | `b55f88842716432692dbb8d81a16708ed7d768ff52543aa15eb17d8fcc0a6f0d` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/capability.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/capability.stdout` | `38366cf8f3a746da0527b722bb8f017d5cdcecd16e6885148a05b19794ef0ca0` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/envelope.json` | `eec8f3a0b1a27819d28e5a6d5efe69bd7a420803675ffd590b993b1cb1a2964c` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/response.json` | `dcca1e5ce45f2ae7829b9be18f55cf5993bf1ae28d5203e6a9fc44ffd949f288` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/stderr` | `b352e25b879ae8cb726c9429ab08896025221e61d509ee7f2db2c1656f133985` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/kimi/stdout` | `21530c4fdd5756b4b3651e5a6ac9f8b35f6c36defceb79f2fc67e26bc8a77d2d` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/capability.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/capability.stdout` | `a8b68ecacf715b6c89ced11b02c8f25c46d35117f2eee5782882f2232a2d4c66` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/envelope.json` | `7c6fe2b12cdadacc79a36062b83b6c101a784c3b17d57eb4a91bce2075150eac` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/response.json` | `a91d2fe26668ccc1472bce7f49560c9a7f3a8795a8c541f65098b40e8a42595a` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/stderr` | `7f47e77adae01cdd6d9190bb3a010651b48c47bea02e862f28e3d21f16ac70ab` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/reviewers/qwen/stdout` | `a2d79f2cde39f15cacc72843786f6671349f883be154badc94931d92335de53d` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/close-review-r1/run.json` | `addd2c60e66d6131d5cede9ce2a7d0b88945f0488e0c997f31b914125838b07e` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/phase-NA3-spec.md` | `c893abd9b098e5ba53de6570d7e2dc3086f70329d8d865e231774517479be5db` |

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
