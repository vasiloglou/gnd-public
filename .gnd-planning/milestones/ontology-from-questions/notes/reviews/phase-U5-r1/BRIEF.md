# Review brief: unit U5, specification mode

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Unit U5 adds three things to GND. `gnd needs review` reports a value the questions fix
that its closed list does not allow, and a new skill, `gnd-question-spec`, turns
questions into a needs file and closed vocabularies. The single-model consolidation
driver gains a fifth action, `restructure`, which replaces fact types that hold one
thing in parts with an entity type for that thing. The checkpoint packet of an ontology
run gives each family of overlapping fact types an outcome and holds the checkpoint
while one has none, and `gnd ontology run readiness` reports whether a run answers its
questions. `gnd needs check` now binds a root that includes other files. A live run
depends on each. Is each right for every legal input of its class, and does each test
fail when the behaviour it names is wrong?

## Claims to test

For each, try to show where it is false: a claim is met only if you looked for the case
that breaks it and did not find one.

- C1. `review` in `gnd.needs`: every value a need fixes (a need constant, a constant of a binding clause, an inline value in a body or negated clause) is read with the role its binding gives it, and is reported exactly when that role's object type has a closed list (in the root or an include, on the type or inherited as the model's value rules define) that holds no equal value of the same type. A value on a role without a list, and a listed value, are not reported. A file that does not read exits 3; nothing is fitted to String lists if the page does not say so.
- C2. The change to `check` in `gnd.needs` for a root with includes: the composed binding gives the same outcome for every need as the same model written as one file, an included declaration cannot be shadowed or duplicated by the temporary result fact type, nothing is written beside the user's model, and a root without includes behaves as before.
- C3. `build` in `gnd.evolve.restructure`: for any decision body and model, the result is a proposal whose preview is valid, or a refusal (exit 3, nothing written). Each check `restructuring.md` lists holds: membership and root ownership of removed and rewired fact types, new ids, no sample rows on a removed or rewired member, no confirmed rule removed or added, a rename only when nothing else reads the fact type or role, spans carried onto the introduced entity type. Look for a body that passes the checks and loses a confirmed rule, a sample row, a source span, a subtype link, a derivation rule or a constraint that reads a removed or renamed role (including model-level rules, ring, subset, equality, exclusion and frequency rules, and derivation bodies).
- C4. The driver in `gnd.evolve.consolidation`: `--preview-only` writes nothing at all; a breaking restructuring is applied only with the digest the preview printed; `--group-id` selects exactly that group or refuses; a decision of another action cannot carry a `restructure` body; the journal entry of a completed decision holds the group it changed; an interrupted apply recovers or refuses as the other actions do; decisions made before this unit still read.
- C5. `_families` in `gnd.runrecord`: a family is exactly a finder group with signal `role-players` or `contained-parts`, or a nominated one. Its outcome is `consolidated` only for a completed journal entry that changed that group, `tied by a rule` only for a confirmed rule that names two or more members or a derivation rule of one member that reads another, `kept with a reason` only for a keep with the present evidence. Find a family that gets an outcome it should not have: a journal entry of another model or another group, a `leave`, a proposed or rejected rule, a rule on one member, a derivation that reads a fact type outside the family, a stale keep. Find a real family the packet does not list, in particular when rules were confirmed into an included file.
- C6. The digest rule: `status` accounts for a model digest reached by a completed consolidation decision and for no other. A journal that does not read, a pending entry, an entry of another model and a hand edit each still give `reconcile`.
- C7. `readiness` in `gnd.runrecord`: `ready` is true exactly when every need passes and the checkpoint is not held; a run without a needs file is never ready; the diagnostics cannot change `ready`; a `--kind-report` file of any shape within the cap is read or refused with exit 3 (66 when missing); the exit code is 0 or 1 as the page says. Nothing in the report prints a population value.
- C8. The pages and the skill text say what the code does: `run-format.md` (families, readiness), `restructuring.md`, `needs-format.md` (the review), the "Specification mode" section of the gnd-ontology skill, the gnd-question-spec skill and `docs/how-to/build-a-model-from-questions.md`. Every command line in them runs as written. `examples/specification_replay.py` exits 0 and its steps are the procedure the skill states.
- C9. Each new test would fail if the behaviour in its name were wrong, and each new expected value in the regression ledger (`family_outcomes`, `readiness`) is the right answer, not one fitted to the code. The spec's deviations are sound: a derivation rule ties a family; the restructure body carries model-level rules; a nominated fact group allows `restructure`.

## Standing checks

Code fitted to its examples: read each new regular expression, string split, slice and
special-case branch as a claim that it covers its input class. Build a legal input of
that class that the tests and fixtures lack, run it, and report a wrong result as a
finding that names the input.

Rules fitted to one case: name any rule that works only for the shapes of the regression
case under `tests/fixtures/ontology-from-questions/regression/` (its names, its sizes,
the order of its parts, its primitives). Report it as High.

## The change under review

`.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U5-r1/diff.patch`: the working tree against commit `f969ea73`, without the
planning folder, the generated component index and the generated query inventory. The
spec is the second file below. All fixture material is made up.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U5-r1/diff.patch` | `88d05ca3befa04cea3a16c20bf1cda23130ca49f3c2beb1ce7df51917b78d281` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-U5-spec.md` | `26394c1251f7e60c09da946cc8169d0bd30a916bf79441b4bfdf5749ebca7483` |
| `src/gnd/needs.py` | `c80d5a188c7fc8b1a75e1f17a5c3f72dda3eb086536e60c5c66489bf95e6b651` |
| `src/gnd/evolve/restructure.py` | `ea25dc315ecf1df6d0349a4a17abc530f1119cfe67be3a92f3b17553a283af37` |
| `src/gnd/evolve/consolidation.py` | `48a8bb107b046101348d731baf5882aca8ef4ec058a4b3505330242c1596d903` |
| `src/gnd/evolve/candidates.py` | `12530e173126a0347b008aac9aa1abe6b0647c6d97fa346325537c133be14046` |
| `src/gnd/runrecord.py` | `a90a955f22e8ccfd4cfc4f1438e11b2611a65c9e692b244d4044194921a512a9` |
| `src/gnd/commands/ontology.py` | `0341c46374dafa536c8e4710851dc86c933c46798f843383bc4e9f0f6cf8db0a` |
| `src/gnd/commands/checking.py` | `014990d65290ec91dc9e10eadb30fbe0b621e4c28369718b2f1ddffa5dfbca5b` |
| `src/gnd/disclosure.py` | `804fab69c77409fa79f4a7377ce0ed5084543710ec2f800dcf4062480e4407f8` |
| `src/gnd/skills/gnd-question-spec/SKILL.md` | `87f5b6f18cc2b000d02e7a7a7431d33a6a55dd14488e081b7cf9569e74232dc1` |
| `src/gnd/skills/gnd-ontology/SKILL.md` | `2a3bfbd11d4c7d31f99790a7c7f4780df00808ff7a0b372677ea37c97b90c1b4` |
| `src/gnd/skills/gnd-ontology/references/run-format.md` | `357ba54474f98b775a5a2950f569becb91b26c2adab05db8a900173dd3e82867` |
| `src/gnd/skills/gnd-ontology/examples/specification_replay.py` | `c9051a3228d31287b43f64e9785c393cd6c12e46820276e9641344bb1de3416e` |
| `src/gnd/skills/gnd-consolidate/references/restructuring.md` | `37ce1504696db08b5c9d4fd37c2f07f3014f853c295658887721df7cfa40a780` |
| `src/gnd/skills/gnd-consolidate/references/nominations.md` | `9c9c1b595da8c3f501e1ff95b830f194b38f1cb1ebd2e6f30aa4ff173ed692d0` |
| `src/gnd/skills/gnd-orm-core/references/needs-format.md` | `46f3b365088cae9262fc2a3ad2d2d31fa46941c9590493b1fe0f2f07fc204073` |
| `docs/how-to/build-a-model-from-questions.md` | `e902a0e99b60405ec40fb82aa2175075f1bb415f245744e772e9b1a010625693` |
| `tests/test_oq3a_question_spec.py` | `b7cb9d24e1e4b7090ecbff1335e1d7a3e08432ecd89e22b0c151fa61d9154db6` |
| `tests/test_oq3b_specification_mode.py` | `7f10b4679b8316ce8cc7a2417507962557660e3e67835446d2903e76376712b5` |
| `tests/test_oq3c_restructure.py` | `ef96d2f966299c164bfa313bc1066489920d544bcb101d3971240c488a3b4395` |
| `tests/test_oq2a_needs_check.py` | `34354eb0ab2c3db87a04bbb6898ed928f3aa2f3d6c622e921303352d8832ab9d` |
| `tests/support/oq_run.py` | `3084d563670a7996f633df30ffd1ab2a0345b5c23632d37ce82ef449eaa1fcce` |
| `tests/fixtures/ontology-from-questions/regression/decisions/restructuring.body.json` | `0d811d00cb7fb8ba0c1c26bafc04e428de24d334bdb7a42e4a4da7118ac2fdee` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `a8513d1002bb5be11e49966b025c0d45d0c1f1faa2bb8a140d1c74ea258d128f` |

You may read anything else in the repository. You may run `uv run gnd ...`,
`uv run python` and `uv run pytest -q <file>` on small inputs; write scratch files only
under a temporary directory outside the repository, and change no file of the repository.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each give:
a severity (High, Medium or Low); the file and line; the concrete input or command that
shows it, with the output you observed; and what a fix must do. Say plainly when you did
not run something. Do not report style.
