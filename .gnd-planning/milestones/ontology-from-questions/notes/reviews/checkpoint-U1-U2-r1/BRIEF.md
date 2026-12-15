# Review brief: two units' diff (U1 and U2)

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

This diff holds two units of one milestone. Unit U1 makes the `min` and `max` aggregates
of structured derivations accept Date and DateTime inputs and repairs the documentation of
aggregates; it was reviewed once and repaired, and the repaired bytes have not been
reviewed. Unit U2 adds a needs-file format (`gnd-needs-v1`) and the command
`gnd needs check MODEL NEEDS`, which builds made-up populations for each need, evaluates
the need's binding over them and names one outcome per need. Is the product behaviour
right for every legal input of its class, and does each test fail when the behaviour it
names is wrong?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is met
only if you looked for the case that breaks it and did not find one.

- C1 (U1, repaired). A Date or DateTime aggregate result binds only a head role of the same primitive; `min` and `max` choose by day or instant, never by text; nothing else about aggregates changed. `representation-format.md` states what the code does.
- C2 (U2, reader). `gnd.needs.parse_needs` and `load_needs` are total: any YAML or JSON input either parses to the documented shape or raises `NeedsError`, within the stated limits, with the size cap applied to the read. No input makes the command exit with a traceback, hang, or exit other than 0, 1, 3, 4, 66 or 74.
- C3 (U2, reading a binding). `part-not-bound`, `join-not-connected` and `kind-mismatch` are reported exactly when `needs-format.md` says, for every legal binding: several clauses, `part_roles`, `head_types`, constants written as variables, a part held in several atoms.
- C4 (U2, made-up populations). The neighbour, two-instance and clause checks do what `needs-format.md` says and are general: they do not depend on the names, shapes or sizes of the regression case. A binding that is sound by the page's rules is not reported as failing, and one that is unsound by them is not reported as passing. Look for a small legal model and needs file where either happens.
- C5 (U2, evaluation). The rows come from the existing derivation evaluator over a copy of the model with one derived fact type added; dropping the reference-population declaration and writing the reference rows into the made-up population changes no result; a model the checker cannot evaluate gives `unchecked`, never `pass`.
- C6 (U2, disclosure). `gnd needs check` prints no value of a role that declares `redact`, in any disclosure mode, with or without `--population`; its row in `gnd.disclosure.SURFACES` and in `docs/reference/disclosure.md` is true.
- C7 (U2, gates). Over the grown model of the regression case the command exits 1 with the outcomes of `expected/ledger.yaml` (`counts.c1_outcomes`); over the repaired model every need passes and N08 returns 3 rows over the gold facts. The projection `project_needs` in `tests/support/oq_regression.py` changes nothing of the v0 file but what its docstring says, and renaming N08's part `amount` to `consideration` does not hide a failure the gate should see.
- C8 (U2, tests). Each test of `tests/test_oq2a_needs_check.py` would fail if the behaviour in its name were wrong. The edits to the structure guards (`tests/test_rf1_cli_pins.py`, `tests/test_rf5_commands.py`, `tests/test_disclosure_mode.py`, `tests/test_packaged_skills.py`, `tests/support/pyrel_application_successors.py`, `tools/gnd_entrypoints.json`, `tools/gnd_layers.json`) record the new command and weaken no check.

## Standing check: code fitted to its examples

Read each new regular expression, string split, slice and special-case branch as a claim
that it covers its input class. Build a legal input of that class that the tests and
fixtures lack, run it, and report a wrong result as a finding that names the input.

## The change under review

The work from `4ffe7f0a` to the working tree. Its diff, without the planning folder, is
`.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/diff.patch`. U1 is the part touching `extensions.py`, `model/_validation.py`,
`representation-format.md`, the `gnd-model-from-text` skill, `test_oq1c_date_aggregates.py`
and `test_oq0_regression_case.py`; the rest is U2.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/diff.patch` | `ac865fec26612724d0d801366620e7a677474ef4301235be1aead79195011f1b` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-U1-spec.md` | `b8f82e182a233d7d3adffeb611beeaccde3a3642685be87be589bf0fe45aa5d3` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-U2-spec.md` | `04aedee41730344f3e2d32c1ee21dfc4982a0aa8d72c209c0b86bc7ff53341c8` |
| `src/gnd/needs.py` | `d3de2ff2f0af2c10173178fc7e87ba21881a20a3844db9c2b83d3ecbe9019702` |
| `src/gnd/commands/checking.py` | `a3fd79a244eb7c7b3b8bd6d9494303b6f2296cbe17899f886ba6a8a6c7e03140` |
| `src/gnd/disclosure.py` | `8177b764da5e9ba4fdb4ff430946b3e6208b43fdaecd65aa0c13588979d4bd2e` |
| `src/gnd/extensions.py` | `39bd8c4854b96dca2082d21412e72827ee20733fa9f7c208623f27c41d76bdf7` |
| `src/gnd/model/_validation.py` | `bab42fcaea61167a2972f14c558f1fcd08632e37efccdab771684475b071c21f` |
| `src/gnd/skills/gnd-orm-core/references/needs-format.md` | `baccc96b4a93997685f7714881900adde008db8f57f3796f8c3d0648ddc1efef` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `4350aa154624aa31c8f25b9aa356d977de98f37c4533b899a82fa641cd1c4a26` |
| `docs/reference/disclosure.md` | `e1086c0081d8ed9518771afab5235a54c3b51264d39c8f3294b933b98bdf7e75` |
| `docs/reference/formats.md` | `b2302fcc0dab42d3a71dccf3d2f626c4e001ae8681e65212274e9f149904df56` |
| `tests/test_oq2a_needs_check.py` | `af1d72442f61f5cf8295f986a5998410a9f7d2ba87d8b9eecbfe06fc101e0377` |
| `tests/test_oq1c_date_aggregates.py` | `1c91f8c494119dace2c06b71a0b8f5827f682861dca91a4465ee358fc7555157` |
| `tests/test_oq0_regression_case.py` | `85e59c78ab06e0a4bf99df78682a2ea3a52e01432d0f67bde67fed2ef8417d99` |
| `tests/support/oq_regression.py` | `e5330a4714982e1af45017c3b4ce258223d073d9a53a4fcf50e1d31e0f668b7c` |
| `tests/fixtures/ontology-from-questions/regression/needs.v0.yaml` | `4f280d15a964d088a33cb9b9bcb19aeca3034e39f7c73239472d5c2bc43f0a50` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `9d2f73a1ae381fb03bd686b1d8ed00c0ef4fb5386a16c1c7f30602d00dbb1048` |

You may read anything else in the repository that helps you answer. You may run
`uv run gnd ...`, `uv run python` and `uv run pytest -q <file>` on small inputs; write
scratch files only under a temporary directory outside the repository, and change no file
of the repository. The two gate runs of `tests/test_oq2a_needs_check.py` take about a
minute each.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each
finding give: a severity (High, Medium or Low); the unit (U1 or U2); the file and line;
the concrete input or command that shows it, with the output you observed; and what a fix
must do. Say plainly when you did not run something. Do not report style.
