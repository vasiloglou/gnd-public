# Review brief: unit U4, the finder, the run tooling and the gap report

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Unit U4 adds four things to GND. The single-model finder (`gnd consolidate candidates`)
gains a signal for fact types whose role players contain another's, joins entity
substitutions, accepts nominations of fact types, proposals of a missing entity and
reviewed keeps. `gnd evolve from-reply` translates a growth reply into an additive
proposal. `gnd ontology run init|round|status|checkpoint` keep a run record and apply the
checkpoint rule of the gnd-ontology skill. `gnd ontology gap-report` lists what a model
still leaves open, and holds a checkpoint while an item is uncleared. The additive policy
now admits a rule whose spans follow a declared document. Later units and a live run
depend on each. Is each right for every legal input of its class, and does each test fail
when the behaviour it names is wrong?

## Claims to test

For each, try to show where it is false: a claim is met only if you looked for the case
that breaks it and did not find one.

- C1. `_contained_parts` in `gnd.evolve.candidates` reports exactly the groups the page and spec define: a part is a multiset of two or more role players that some fact type has exactly and some other fact type strictly includes. Both search branches (sub-multisets of the whole; scan of shorter signatures) give the same groups, the work is charged so a limit stops it, and no group is annotated with another group's `parts` or `substitutions` when `emit` declines a group.
- C2. Joining substitution pairs, folding a joined set into a reading-shape group, dropping the near-name pair of an entity type and its own reference value type, and dropping a group whose members and witnesses are all pinned each lose no finding a reviewer needs. Name a model where a real candidate disappears.
- C3. Nominations: an all-fact group, a missing-entity proposal and a keeps file are each accepted exactly when well formed and connected, and every other input exits 3 (66 for a missing file) with no traceback. A keep hides a group only while the group's evidence digest is the one kept.
- C4. `gnd.discover.from_reply`: for any reply within the cap, the result is a proposal that previews under the additive policy or a refusal with exit 3; nothing is written on a refusal; quote location is the rule of `unattended-growth.md` (NFC text, one match or a 0-based `quote_occurrence`), bounded by `MAX_LOCATE_STEPS`; an entry is dropped only for the two logged reasons; a `specification_gap` yields no proposal. Offsets are code points of the NFC text for documents with combining characters and astral characters.
- C5. `gnd.runrecord`: the record reader is total (any bytes within the cap parse or exit 3); every path stays inside the run's directory and no symbolic link is followed; a document is counted once; a held round leaves the model's digest unchanged and is answered only by a rerun; the record is written whole and only over the bytes that were read. `status` gives `next` and `due` exactly as `run-format.md` and the skill's "Document rounds" state, including after a recorded review, a decide between rounds (the digest is followed through the decision log) and a model changed outside a round.
- C6. `gnd.gapreport`: each of the seven kinds lists exactly the items `run-format.md` defines, for any model and needs file, not only the regression case. Look hardest at `name-keyed-entities` (the passage rule), `constants-named-in-fact-types`, `figures-without-document-link` and candidate collisions. A resolution clears only the item it names; the checkpoint is held exactly while an item is uncleared; an unchecked kind is said to be unchecked.
- C7. The policy change in `gnd.evolve.policy` (`_spans_follow_documents`) admits no change it should refuse: a span of an undeclared document, a removal of every span, a span list that is not a list, and a change of spans together with a strengthening each stay refused or are judged by the other keys.
- C8. Unit U3's repairs, made after its review and not reviewed since: in `src/gnd/decisions.py`, the proposal identity of a rule, the closure of elements a confirmed rule takes with it, the staging and publication of the root, the reviewed file and the log; and the loader change in `src/gnd/model/__init__.py`. Also the two functions this unit adds there, `named_fact_types` and `root_changes`.
- C9. Each new test would fail if the behaviour in its name were wrong, and each changed expected value in the regression ledger (`contained_pairs`, the eighth pair, `checkpoint_due`, the `document` item of the repaired gap report, findings 7, 8, 13 and 14) is the right answer, not one fitted to the code.

## Standing checks

Code fitted to its examples: read each new regular expression, string split, slice and
special-case branch as a claim that it covers its input class. Build a legal input of
that class that the tests and fixtures lack, run it, and report a wrong result as a
finding that names the input.

Rules fitted to one case: name any rule that works only for the shapes of the regression
case under `tests/fixtures/ontology-from-questions/regression/` (its names, its sizes,
the order of its parts, its primitives). Report it as High.

## The change under review

`.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U4-r1/diff.patch`: the working tree against commit `d03dd45f`, without the
planning folder, the generated component index and the generated query inventory. The
spec is the second file below. All fixture material is made up.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U4-r1/diff.patch` | `a54442a32771522d459df2507c05ea5195ac837ef071462f229f35c2081d8fa5` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-U4-spec.md` | `44e12d8d64fc17d7d69658723a9d45b32a642fcce9ccd52a28b07ff9c0a01e12` |
| `src/gnd/evolve/candidates.py` | `dad31450cab04ca9138f03ae36beea92f7f582b9257e82b77e7d49cdaf2a9988` |
| `src/gnd/evolve/nominations.py` | `3f3ddd57260b563a9b5b1d333007b8b3e540d4dfd86432fa2f58561cafce9e1b` |
| `src/gnd/evolve/policy.py` | `79d0d2af42b507b89964320f663a3880695ff59f8c580c8078177097221493f5` |
| `src/gnd/discover/from_reply.py` | `06a93436512ed11cc9d2c80902158c1cdace66a6561854bb8e181518800ebe2e` |
| `src/gnd/runrecord.py` | `98acf5d8be982ad1cb6cdd29d3f67209c7ff4b343c3a8abce932c9aa6ecc1b7e` |
| `src/gnd/gapreport.py` | `e73f6b6414b6aa11899f6c1dba8f10f163cffa4622dbcd5021523ea13ea8de92` |
| `src/gnd/decisions.py` | `5da8a95c9e5e41802dad717d4a19194014c8d5120c1799f75a17b4e5d7558e97` |
| `src/gnd/model/__init__.py` | `c5dfd4f02786072b47c14eb39f198cd69b59483fcd4b6c1f5deb624bc5224377` |
| `src/gnd/commands/ontology.py` | `4ed73c41b7039b15e0dab9a600d0703fee3380ca525c001c86ccabfed1ebb1cc` |
| `src/gnd/commands/evolve.py` | `5787cc2832441b1a23b916d268cf2396bf2001ffae185da98c761c938c87ffbd` |
| `src/gnd/skills/gnd-ontology/references/run-format.md` | `dcdd61806a63adf27b8cfd3de330eed91ee3101e69934bd7d86d19c10e5e0edf` |
| `src/gnd/skills/gnd-ontology/SKILL.md` | `55730c6950a38a3bc7ab6eeb4d3632ae4953c54b855fee804eb4f8dc1a3a61f1` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `fd35bf48cbeae7d6d3fec8339a403f9f05ff7355b33ea64f980d3425c724a64c` |
| `src/gnd/skills/gnd-consolidate/references/nominations.md` | `67ca945ebe4291e1f65111a724d0c0cc944f4aaa3d252d2b20cb96b65369b20a` |
| `src/gnd/skills/gnd-orm-core/references/decisions-format.md` | `798aaf6cb0d070265cc2a90f2d200fc932571f1592f538895a81b4486d880817` |
| `tests/test_oq1a_finder.py` | `6afa3bc73987aeb4b86d33880356819d09b99d4daeb944960021f26ad83abd65` |
| `tests/test_oq1d_run.py` | `7bda839b3d57cd8cd2814bc294075367dea4890dbd538521203b396163d52d24` |
| `tests/test_oq2b_gap_report.py` | `fb94bdcd14aa8556a708ddb41cc8db26b96131df883feb757917e43ef05497c1` |
| `tests/test_oq2c_decisions.py` | `9d9bec3f31b161d6db518c657f8e948cfb8500fef28876dc46dcc36cf1acd1f1` |
| `tests/test_oq0_regression_case.py` | `95b1f69c0aab932ff055419e6a989d815f2a8b3e70107ab5f8f2fd6cfa70837b` |
| `tests/support/oq_run.py` | `5fc650c98018b679916d4282ab799512422daa00c6ef945c167282f428c1f837` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `3eede262008ee675f2c92c5619520031c51239601a58c19c261b2c93451b940b` |

You may read anything else in the repository. You may run `uv run gnd ...`,
`uv run python` and `uv run pytest -q <file>` on small inputs; write scratch files only
under a temporary directory outside the repository, and change no file of the repository.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each give:
a severity (High, Medium or Low); the file and line; the concrete input or command that
shows it, with the output you observed; and what a fix must do. Say plainly when you did
not run something. Do not report style.
