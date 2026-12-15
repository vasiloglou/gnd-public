# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the fixture corpus and its test module reproduce each of findings 1 to 15 on the made-up case as the phase spec requires, and can each reproduction and each strict xfail target fail on a fixture or a product that lacks the behaviour it names?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Each reproduction test asserts exact counts or strings, so it fails on a fixture that misses the defect it names.
- C2. The expected values in expected/ledger.yaml and expected/answers.yaml agree with the gold facts, the reports and the models.
- C3. The name check of the test module covers every string of every fixture file and fails on a name outside the roster.
- C4. No test of this module can read a file under the planning folder without failing.
- C5. The needs file's repaired bindings return exactly the rows the questions want, and the as-grown bindings carry the planted errors of spec section 6.4.
- C6. The repaired, gap-declaring and rerun replies are consistent with the specification documents and the repaired model.

## The change under review

The work from `b5d7fe98` to the working tree at `812591c809d7`. Its diff is `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/diff.patch` | `85323839945d83cdbe2acf67e6945424a109ab0cb3bb41eca16eb8e3ebb12590` |
| `tests/fixtures/ontology-from-questions/regression/README.md` | `44be062ff1905b018f063f4118f370014f5cacc5b2beb20f56517e46545a7ae3` |
| `tests/fixtures/ontology-from-questions/regression/expected/answers.yaml` | `eb24c059e5e2df604a595b5fb9a3c63a1ec6b505f2c0ad9577b2924fdadd3e96` |
| `tests/fixtures/ontology-from-questions/regression/expected/facts.yaml` | `f211edf901acbc34c86ddb934bd656813796c12be159a446ccc28bec6c690a71` |
| `tests/fixtures/ontology-from-questions/regression/expected/finder-baseline.json` | `fe5351ce3c533fd8d5d9023f5261b8844d5a67ab01de45cd1c653474bcbf94b9` |
| `tests/fixtures/ontology-from-questions/regression/expected/finder-classification.yaml` | `eb7f145b84903bec96ad6f2ae279e18871d75572eba8655931cafd1314c9ad8f` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `490d639d777c1b4823ef75512dd14427947f47bcd20299cfc582c60a06fae8cd` |
| `tests/fixtures/ontology-from-questions/regression/expected/targets.yaml` | `050e7f25672e2c6435c3af9d821067283ba39ff36134af05d290c515a081f03e` |
| `tests/fixtures/ontology-from-questions/regression/grown/model.orm.yaml` | `2c4c2df57903c11756ea5c52608c944b21a140e6a7d6b4d9a66ceb86b541e438` |
| `tests/fixtures/ontology-from-questions/regression/growth/repaired/round-01.reply.json` | `8332846ce5823ae4967ae6999304bdb104ca2122555707917f6aba8530ade9aa` |
| `tests/fixtures/ontology-from-questions/regression/growth/repaired/round-02.reply.json` | `bbb739cfdd3a026918504122577ca6f576ae97efbc4173e3678a7aeeb2b90cd6` |
| `tests/fixtures/ontology-from-questions/regression/growth/repaired/round-03.reply.json` | `6c0f4ff0df9a5e87921cde64e3a218c58db7f75d4f726b6b0f87373fe19bb873` |
| `tests/fixtures/ontology-from-questions/regression/growth/repaired/round-04.reply.json` | `ebf26b524eb514d237af4387367ed57605922dc6a98d80960d46c0a69c190beb` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-01.proposal.json` | `b6484d54236644b0e00030b3e8ab6c34321085266862f731f1d7234d940351ea` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-01.reply.json` | `b9574e170444e35bbe3a9020cab69716195b58c7e160ea5edb4b6836ae660740` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-02.proposal.json` | `b67570a10b10117e16b1e999c0fbe40877091db4ba177890d897b5ef9e6da281` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-02.reply.json` | `58550fc2b4e7ff92541c8c1529482e00aaba19ec8395438539405373a9aaf5fd` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-03.proposal.json` | `d860b4403c5e3c679eb500fabfe2b0225961c89e4e42b98b85dac0dcc021620e` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-03.reply.json` | `da94278ce6981ca5b802f5f12946e3fcb77a1722a1136e2ab22148afb970e139` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04-gap.reply.json` | `26fffd412b630f632104ae31944c8f7e39e32e1e7c3c2452728a250c41f96223` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04-rerun.proposal.json` | `684b312f87e54f2f14b52234a055c2c1c1f032f534f1894ec868c064d00a056f` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04-rerun.reply.json` | `f491e8a25ef7fb540e2f898b6a44a9197ed1d9c83add63ef37db50bafacdf2ad` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04.proposal.json` | `b7d0abf5ff74b425a84c70f8647e666fc961c8d0f2e1b8eac68bb87ddf160306` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04.reply.json` | `01c19d4830debf73eaa2a4f56ebbc977ddccea1787c1a980101b9e3055df52cd` |
| `tests/fixtures/ontology-from-questions/regression/growth/seed.orm.yaml` | `d2d81059f2d2001911f19340178248336860d8a98c26a6eecdb442010bdab606` |
| `tests/fixtures/ontology-from-questions/regression/names.yaml` | `a3811383738220d717ba9a4dfc9c8404009980fbd4990e5bc68a15bb5e1f5730` |
| `tests/fixtures/ontology-from-questions/regression/needs.v0.yaml` | `a55cc21946de58afbfb3208885a6d9d0ef41b05ecdaaf136c10b617bae9e64b5` |
| `tests/fixtures/ontology-from-questions/regression/nominations/transaction-family.json` | `c421cb2f17e577a89bb75e98ed58d819f36ded2c3cb949667ed211aeea8dd592` |
| `tests/fixtures/ontology-from-questions/regression/pinned/reviewed.orm.yaml` | `e7e24f80c1ec8af15520a4b8922b01c592f4f93314e71d47854f65031e4032de` |
| `tests/fixtures/ontology-from-questions/regression/pinned/root.orm.yaml` | `7c72821956eb1f04fbadae9aaf545eb4330d401dc59e169d230f7c799b0eaeac` |
| `tests/fixtures/ontology-from-questions/regression/populations/acquisitions-grown.pop.json` | `9cef410a7496b47647fe2e22101f480370ffa805ed20fd36f2714b5444f34b7c` |
| `tests/fixtures/ontology-from-questions/regression/populations/figures-grown.pop.json` | `5bff33e8ea4889fd644e4eb240dd8830c67eac6f55b735fd4fcb5878c0769564` |
| `tests/fixtures/ontology-from-questions/regression/populations/gross-bookings.pop.json` | `8fb395b0519c11aaa38635350851e99f23e3841cc478ebd1989e8c86ad76b1fb` |
| `tests/fixtures/ontology-from-questions/regression/populations/no-measure.pop.json` | `6be3611f1f3a18381f237847ec666e310fc3eeb7dc01dc52c3da8d59ba495e5c` |
| `tests/fixtures/ontology-from-questions/regression/populations/periods-grown.pop.json` | `c30fb52cb598b9452ec65f2a197f1e85259c4aa6ed5ec30e0353417e28fc7c27` |
| `tests/fixtures/ontology-from-questions/regression/populations/profit-grown.pop.json` | `111f05614a42c6127e1e59398156abd93119a20b405e457e277022a7a16b69af` |
| `tests/fixtures/ontology-from-questions/regression/populations/repaired.pop.json` | `c4f42cbba4a6dccd16a989cacd64a47935c6b313855148c2f5fdfa7131e6c6a0` |
| `tests/fixtures/ontology-from-questions/regression/populations/retail-grown.pop.json` | `0cffb0e7dd3c1d01cbf99b19d84ef11d6e36342973e0a01e925e11256169fa5d` |
| `tests/fixtures/ontology-from-questions/regression/questions.yaml` | `4c42c44a2900195a69ec5f3f355f98b2d2fa861bc53b9de4d326f27472ee7689` |
| `tests/fixtures/ontology-from-questions/regression/repaired/model.orm.yaml` | `aae7f5fe97f43325703aa1d853b8373e474f763be325175059eb2bb38c621c5c` |
| `tests/fixtures/ontology-from-questions/regression/repaired/references/catalogue.pop.json` | `8c2ddb41cc670c0601665e327aadd6d276fe4781b1d7574f8f1715cac6c5bf3f` |
| `tests/fixtures/ontology-from-questions/regression/repaired/references/tables.pop.json` | `29becb6c6de778c2b6bdfa5941fe856558b9f864157207647ff67be30b475dd3` |
| `tests/fixtures/ontology-from-questions/regression/reports/alderbrook-pantry.md` | `9e2c91fd3a651c94da46b35adef6421d840318051eb679387a4de1682ecbf641` |
| `tests/fixtures/ontology-from-questions/regression/reports/birchmoor-haulage.md` | `7ddce56c4ece48c72745eaae8eadc410c22bad3b31b115fbe001622b8836de8e` |
| `tests/fixtures/ontology-from-questions/regression/reports/cobwell-instruments.md` | `beb4033fbd2078f669531a8757298bef60cff67267c2fa4796ff610bd20082d8` |
| `tests/fixtures/ontology-from-questions/regression/spec/01-measures-amended.md` | `3cf6fcced41040768c2fd71ace356faf685775fd3b076eab074a4931c230a95b` |
| `tests/fixtures/ontology-from-questions/regression/spec/01-measures.md` | `3b4bfa03ba18072d22267d41314786168484597fc1b9882b31db8b9b2258c42a` |
| `tests/fixtures/ontology-from-questions/regression/spec/02-figures.md` | `ea7ae565dbf63abc25fbf034089dd7b67182e05422cc6953c65369964cae5585` |
| `tests/fixtures/ontology-from-questions/regression/spec/03-transactions.md` | `8603ef5348ae8ab66dd6cf7afbc24c9a7162e209a4d165d17e5535900a6b6dbe` |
| `tests/fixtures/ontology-from-questions/regression/spec/04-profit-attribution.md` | `b42e378f55af647a1688c2d8341cbff4afa1fae757acd073da169f22b11df6cc` |
| `tests/support/oq_regression.py` | `7e404f82985b34da2c0d63704b4068b09cb6590fcb32ad0e198e5e9427b865ab` |
| `tests/support/oq_regression_build.py` | `d9a2b7b95ecfecd329899158a7c0cf4ef79328a66a7e2e77d609344730d7b2eb` |
| `tests/test_oq0_regression_case.py` | `0450f2ad838fb3f8a7645abdd517a73a091cb836a2d19d889f1287901ee09b08` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md` | `decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8` |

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
