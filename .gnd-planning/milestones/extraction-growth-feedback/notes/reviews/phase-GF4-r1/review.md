All 17 SHA-256 values in the brief match, so I reviewed the bytes the brief names. Nothing in the repository was edited. My probes, a copy of `20457ea6` made with `git archive` (the "base" below), and a virtual environment all live outside the repo under `/private/tmp/` (`gf4probe`, `gf4base`, `gf4rev-venv`).

## 1. Findings

**F1 — The change leaves a committed test failing.** The failing test is `tests/test_lx4_literature_interop.py:279` (`test_temporal_constraint_distinguishes_checking_model`). The code change is in `src/gnd/extract/service.py:93`.
- **What's wrong:** when no index matches, verify now says "no extraction bundle index matches the root model sha256". It no longer names `checking.orm.artifacts.json`. The exit code (3) and `rule_id` are unchanged.
- **Consequence:** the test passes at base and fails at HEAD. The user also loses the name of the index they were expected to supply. `local-verification.md` says "the affected suite … passed 1,134 tests", but this test file wasn't in that run.
- **Reproduce:** `pytest tests/test_lx4_literature_interop.py::test_temporal_constraint_distinguishes_checking_model` fails with `AssertionError: assert 'checking.orm.artifacts.json' in 'no extraction bundle index matches the root model sha256'`.

**F2 — The no-change refusal writes no outcome report.** Location: `src/gnd/evolve/service.py:1835-1836`.
- **What's wrong:** the refusal is raised outside the `try` block that attaches `outcome_refusal`. The evolution contract says a refusal by any gate after the current model is read sends a report to `--outcome-report FILE`. This refusal happens after that read.
- **Consequence:** `evolve preview … --operation-outcomes --outcome-report outcome.json` on the four-type redundant modify exits 3 with `evolve:no-change`, but `outcome.json` is never created. A control case (a modify whose `before` value doesn't match the model) does write the report.
- **Reproduce:** `/private/tmp/gf4probe/test_probe_evolve.py`.

**F3 — A symlinked include-bearing root now verifies, although the existing loader refuses it.** Location: `src/gnd/extract/service.py:108,147,159`.
- **What's wrong:** the root bytes are read with `resolve()`, which follows the symlink. The model is then built with `load_model_bytes_composed(root=Path(model_path).parent)` instead of `load_model`.
- **Consequence:** in the `test_lx1_flattening` handoff, I created `alias.orm.json -> project.orm.json` in the same directory. `gnd verify alias.orm.json …` exits 0 with the extraction marked as ran. `load_model(alias)` refuses the same file with `ModelValidationError … $.includes: include:unreadable`. Spec B3 asks for symlink spellings to be checked "under the existing loader policy". Models that declare reference populations go through the same new path, so the same bypass probably applies to them; I didn't run that case.
- **Reproduce:** `/private/tmp/gf4probe/test_probe_verify.py` and `test_probe_loader.py`.

**F4 (minor) — Any symlink inside the bundle is now refused, including on the fidelity and doccheck path.** Location: `src/gnd/extract/service.py:116,178`.
- **What's wrong:** the index and artifacts are now read through `read_regular_bounded` in both modes. The spec only asks to refuse symlinks that escape the bundle, and to keep fidelity's named-bundle interface.
- **Consequence:** with `bundle/model.applicable.json` as a symlink to a file of the same bytes, `_artifact_index_issue(...)` returns `None` at base. At HEAD it returns `(3, '… is a symlink')`.

**F5 (minor) — An unrelated sibling file can block a valid match.** Location: `src/gnd/extract/service.py:78-87`.
- **What's wrong:** any entry named `*.artifacts.json` that isn't a valid index aborts the digest selection, even when a unique valid index is present.
- **Consequence:** `bundle/other.artifacts.json` containing `[]` gives exit 3 ("invalid extraction bundle model binding"). A directory named `zzz.artifacts.json` gives exit 3 ("not a regular file"). Both cases exit 0 at base.

## 2. What I checked and found true

- **C1 holds, apart from F2.**
  - The no-change check runs after the operations gate, candidate validation, replay equality, D-12 and the policy/population checks, and before any shape report, kind report or blast radius is built.
  - For models with includes, `_include_candidate` returns the parsed root document, so both sides of the comparison are authored root documents.
  - The dedicated tests cover identical, formatting-only and add/delete-cancelling proposals in default, additive and kind-report modes. A mismatched `before` value keeps its own refusal ahead of no-change.
- **C2 mostly holds, apart from F3.**
  - Byte-identical copies verify with the same results under these spellings: relative, `./`, absolute, a renamed copy, a symlink to a renamed copy, and a renamed root with includes.
  - These refuse with exit 3: a modified root, a changed included file, a rewritten population header, a duplicate matching index (ambiguous), a symlinked index or artifact, and an artifact named `../outside`.
  - The digest set the sidecar is checked against is the same one as before.
  - The new projection-against-model check also applies to models without includes, and value-lists bundles still pass because the comparison is canonical JSON.
- **Behaviour change the spec asks for:** if the same model bytes are extracted under two names into one bundle, verify now refuses as ambiguous (base: exit 0). Spec B3 requires this, and the contract text documents it.
- **Standing check (code fitted to its examples):** the new matchers are `entry.name.endswith(".artifacts.json")`, `removesuffix(".artifacts.json")`, and the reason string `evolve:no-change` matched only in tests. Each is a flat filename-suffix or identifier token, not structured text, and none branches on a fixture name.
  - I tried the suffix match with a directory named `zzz.artifacts.json` and with a malformed sibling file; both are reported under F5.
  - `header_template` is reused instead of being reimplemented.
- **Tests:**
  - The two dedicated test files pass (42 tests).
  - The broad affected set gave 1637 passed and 3 failed:
    - `lx4` is F1.
    - `test_evolve_population_check::…float_overflow…` also fails at base.
    - `test_rf5_handler_pins[exp close]` also fails at base.

## 3. What I could not check

- **The full default suite, lint and the structure guards:** I didn't run them. That's out of scope for a review limited to reading and running things.
- **No-change on a model with includes, run through the CLI:** I only confirmed this by reading the code; I didn't run it.
- **The two failures that also occur at base:** I didn't look into their cause. They may depend on the environment, since `gf4base` is a `git archive` copy.

VERDICT: CHANGES_REQUESTED
