# Step 2 — Specify (reference)

Specify writes the phase contract as executable acceptance tests before any implementation. It ends with the tests red, the red run recorded, the files locked in `NN-TESTLOCK.json`, and the user's approval. The thesis "tests are the phase contract" is enforced here.

The `phase-tests` skill has the detailed writing guide. This file covers the process.

## 1. Inputs

- The ROADMAP block's **Acceptance tests (written first)** bullets and **Exit criteria**.
- The `LOCKED` CX decisions from `NN-CONTEXT.md`. Each one either becomes an assertion or is explicitly marked "not testable" in NN-TESTS.md with a reason.
- `NN-EVIDENCE/prove.md`: the targets that held (§5), the validated oracle cases (§4) and the evidence files it cites; the tests lock these numbers and cases.
- Fixtures in `tests/fixtures/`.

For `mvp_version: 1`, make the first example a locked contract test.
Use the same frozen input and compare the observed result with the expected
one. Keep a readable Traceability row for every retained case. Distinguish
guards, which must already succeed, from cases a plan must turn green.

At the spec gate the owner selects new and materially changed decisions against
the approved baseline. Record the paths, decision IDs and all six duties in the
installed components reference, `${CLAUDE_PLUGIN_ROOT}/skills/components/references/rules.md`
under **Selected repairs**. Bind the single guarded decision owner, first real
input and checkpoint, typed reader and consumer audit, reuse choice with evidence,
and any scoped exception. Lock independent expected public results for the allow,
refusal and bypass controls. For a modeled repair plan separate input and model
changes. Unaffected legacy decisions stay outside this selection.

## 2. Who writes

- Small phase: the main context reads `prove.md` and the evidence it cites, then follows the `phase-tests` skill.
- Larger phase: spawn `dvtm:phase-test-writer`. Give it:
  - the ROADMAP block;
  - the CONTEXT;
  - `NN-EVIDENCE/prove.md` and the paths of the evidence it cites;
  - the target directory `tests/acceptance/pNN_<slug_with_underscores>/`;
  - the instruction to return the red log.

## 3. Rules for the tests

| Rule | Why |
|---|---|
| ≥1 test per target that held in `prove.md` §5 (its metric, asset and target from §1) and per retained exit criterion | Specify locks what the prototype proved. A Killed goal or a ROADMAP bullet deferred by `prove.md` §6 gets no locked test in this phase; NN-TESTS.md lists it as deferred, with the reason. An exit criterion is removed or changed only by a user-approved DEC amending it in CONTEXT and ROADMAP before this step (`discuss.md` §5); every exit criterion still in CONTEXT is tested |
| Directory `tests/acceptance/pNN_<slug>/`, files `test_<capability>.py` | The `--phase` plugin selects by directory prefix `pNN_` |
| Basenames unique across `tests/` | `tests/` has no `__init__.py`; pytest's default import mode needs unique module names |
| Helpers in `pNN_helpers.py`, fixtures re-exported from a small `conftest.py` | Avoids clashing helper module names between phases |
| Public API only: the CLI or documented package entry points | Tests must not pin private helpers the plan may reshape |
| Fake or replay providers only; no network; deterministic seeds | Reproducible gates |
| Assertions name the behaviour, e.g. `assert env["error"]["code"] == "UNKNOWN_MEMBER"` | Red and green are both informative |

Each helper's docstring names the `prove.md` §4 oracle case it was validated against. Every helper that can affect a verdict (inputs, expected answers, scoring or reference builders) stays locked.

## 4. Red for the right reason

```bash
.venv/bin/pytest --phase NN -q -rA -p no:cacheprovider 2>&1 | tee .planning/phases/NN-<slug>/NN-EVIDENCE/red.txt
```

`--phase NN` selects one phase's acceptance tests, and keeps the tests of phases that are not complete out of the plain `pytest` run. It comes from the phase-selection plugin shipped beside this skill (`${CLAUDE_PLUGIN_ROOT}/skills/process-phase/pytest/phase_selection.py` in the shared source, used as the project's root `conftest.py` or loaded from it). A project with its own selection mechanism names the command in `.devtools/project.md`.

Classify every failure:

| Outcome | Verdict |
|---|---|
| `ModuleNotFoundError: No module named 'myapp.reports'` (module the phase creates) | Right reason |
| `AssertionError` about missing behaviour, e.g. a result lacks a required field | Right reason |
| The CLI reports a usage error (exit 2) for a command the phase adds | Right reason |
| `SyntaxError`, `ERROR collecting`, `fixture 'x' not found`, `NameError` in the test | Wrong: fix the test |
| Test passes | Wrong, unless it pins existing behaviour that must not regress. Label it as "guard (green at red)" in NN-TESTS.md |

Collection errors are worst, because they hide every other test in the file. Import modules that do not exist yet **inside** the test function or through a helper, not at module top level. Example:

```python
def test_report_totals_match(sample_orders):
    from myapp.reports import totals  # ImportError until the phase lands
    ...
```

## 5. Traceability: NN-TESTS.md

Use `templates/TESTS.md`, one row per criterion:

| Criterion (ROADMAP / CX) | Test ids | Red reason |
|---|---|---|
| Report totals match on 100% of sample orders | `test_reports.py::test_report_totals_match` | ImportError `myapp.reports` |

Every target in `prove.md` §5 (by goal id) and every retained exit criterion has ≥1 test id; Killed goals and deferred ROADMAP bullets are listed with their reasons and no locked tests; an exit criterion removed or changed by a DEC is listed with the reason, the DEC id and its destination. Every test id appears in at least one row.

### Bringing a replay into acceptance

For a proposal from trials.md, trace the trial, original case, variation,
rule and test ID in NN-TESTS.md. Compare the entire fixture to a fresh
proposal from the trusted original trial. Check the manifest and dependency
digests against the reviewed originals. A changed answer can carry a new
matching digest. Judge the reduced input independently before accepting it.

Write a test by hand. Give the subject only the reduced input. Assert the
independent decision and include a contrasting case that rejects a constant
answer. Retain the assertion failure on the faulty subject and review the
test, helper and exact fixture inventory before initial approval. Lock the
test and helper under the phase acceptance directory and declare the fixture
directory with `--fixture`. Keep the product outside the lock. Check the
lock and run the same bytes against the reference. A later edit needs the
decision and approval in section 8. Keep the original trial unchanged.

## 6. Lock

Check the [declared dependencies](discuss.md#which-existing-facts-matter)
with `check --prove NN`. A missing, unauthorized or stale observation
blocks the lock even under `auto=true`. The lock records `premises_sha256`
only for required claims. A re-lock must retain those claims and their
observations. `check --testlock NN` and `advance --to tests_approved` verify
them again. A DEC cannot waive a mismatch. Keep edits to other prose and
unrelated assumptions independent of this binding.

Before locking, apply the vacuity check in `${CLAUDE_PLUGIN_ROOT}/skills/phase-tests/references/checklist.md`: for each test, name the trivial implementation that would pass it and show that it fails.

Review the traceability table, red summary and section 4 classification before the initial write. Under `auto=true`, record the delegated initial Specify ruling. In manual mode, present the same evidence and record the owner's approval. Then write and check the initial lock.

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py testlock --phase NN --write \
    --fixture tests/fixtures/data --fixture tests/fixtures/golds   # every fixture path the tests read
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py check --testlock NN
```

`NN-TESTLOCK.json` has this shape:

```json
{"phase": "02", "created": "2026-10-01",
 "files": {"tests/acceptance/p02_reports/test_reports.py": "<sha256>",
           "tests/acceptance/p02_reports/p02_helpers.py": "<sha256>"},
 "fixtures": {"tests/fixtures/data/orders.json": "<sha256>",
              "tests/fixtures/replay/orders_summary.json": "<sha256>"}}
```

It covers every file in the phase's acceptance directory (data files too, caches excluded) and every declared fixture. A second `--write` refuses (`LOCK_EXISTS`). From now on, `check --testlock NN` (gate PG3) reports file changes under `testlock` and changes to required evidence under `premise`.

## 7. Record the gate and commit

Verify that the lock matches the approved contract. Use the ruling recorded in section 6 to advance without a second approval. Changes to already locked bytes follow section 8.

Where the project takes the coders skill, obtain its stamp first for the driving tool and the model that wrote the tests (the test writer’s model when delegated). On success add `--trailer "$line"` to the commit below and immediately run the coder check with `--base HEAD~1`.

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py advance --phase NN --to tests_approved
git add tests/acceptance/pNN_<slug>/ .planning/phases/NN-<slug>/{NN-TESTS.md,NN-TESTLOCK.json,NN-DEDUP-CONTRACT.json,NN-EVIDENCE/red.txt} .planning/STATE.md .planning/ROADMAP.md
git commit -m "test(NN): acceptance tests (red)"
```

## 8. Changing a locked test later

Only with all of:
1. a DEC entry: the test id, why it is wrong, and what replaces it;
2. the user's approval at a human gate;
3. `testlock --phase NN --write --relock --dec DEC-NNN`;
4. a commit `test(NN): re-lock acceptance tests (DEC-NNN)`.

For version 1, `tests_approved` freezes the lock digest in the phase contract.
A different lock cannot reuse that approval or the prototype proof. Stop for
an owner ruling if the contract must change.

Weakening an assertion so that the implementation passes is never a valid reason.
