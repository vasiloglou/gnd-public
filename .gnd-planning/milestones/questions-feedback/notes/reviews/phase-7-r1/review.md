## Verdict

**Changes requested** (2 blocking, 2 hardening, 1 completeness).

## Findings

### Blocking

1. **Relative workspace and external `Path` failures in `gnd()`** (`src/gnd/skills/gnd-ontology/examples/specification_replay.py:133-136, 253, 284, 313`)
   - **Input:** Call `marina(Path("marina"))` on an empty relative directory, or call `answers(folder, "marina", ("--resolutions", folder / "resolutions.json", "--keeps", other_dir / "keeps.json"), 5)` with `other_dir` outside `folder`.
   - **Outcome:** With relative `folder`, `cwd=folder` combines with un-relativized `argv` (`marina/run.json` becomes `marina/marina/run.json`), failing with `SystemExit` while `shown` logs `a.relative_to(folder)`. With an external `Path`, `a.relative_to(folder)` raises `ValueError` after subprocess completion. Expected: resolve `folder` on entry, pass `cwd`-consistent paths, and format external `Path` arguments without crashing.

2. **Reference command writes workspace files inside the installed skill tree** (`src/gnd/skills/gnd-ontology/references/run-format.md:175-177`)
   - **Input:** Run `gnd install --project --symlink` (`docs/how-to/build-a-model-from-questions.md:15`), enter the installed `gnd-ontology` skill directory as instructed, and run `python examples/specification_replay.py marina --marina`.
   - **Outcome:** Creates `marina/` inside the installed skill directory—and via `--symlink`, writes generated files into `src/gnd/skills/gnd-ontology/marina/`, violating Spec §4 isolated files and breaking `gnd doctor` and `tests/test_packaged_skills.py:19`. Expected: run from a separate working directory or pass an external workspace path.

### Hardening

3. **Empty-string CLI workspace targets `cwd`** (`src/gnd/skills/gnd-ontology/examples/specification_replay.py:374, 380-384`)
   - **Input:** Run `python specification_replay.py ""` in an empty directory.
   - **Outcome:** `Path("")` yields truthy `Path(".")`, writing and retaining replay files in `cwd` (or failing with `workspace must be empty` when non-empty). Expected: reject `""` or use a temporary directory.

4. **Exported helpers overfit shipped fixtures** (`src/gnd/skills/gnd-ontology/examples/specification_replay.py:213, 226-242, 260-276`)
   - **Input:** Call `confirm(folder, claims)` when two pending rules share one `host` (e.g., two `"model"` value constraints), or `review(..., family=...)` on non-marina facts.
   - **Outcome:** `{row["host"]: row["rule"]}` overwrites duplicate hosts so `len(pending) == len(claims)` fails; `review()` hardcodes `"name-keyed-entities"`, single-family unpacking, and the marina berth reason. Expected: avoid host-key collision and parameterize family reason.

### Completeness

5. **Missing clean-target install, `doctor`, and installed-replay test for T5** (`tests/test_questions_feedback_workflow.py:17-36`)
   - **Input:** Break installed execution of `.codex/skills/gnd-ontology/examples/specification_replay.py marina --marina` (`docs/how-to/build-a-model-from-questions.md:15-18`).
   - **Outcome:** `test_questions_feedback_workflow.py` still passes because `play()` executes `src/gnd/skills/gnd-ontology/examples/specification_replay.py` directly from the checkout without running `gnd install` or `gnd doctor`. Expected: install into a clean target, run `gnd doctor`, and execute both installed examples.

## Checks

- **Checked and confirmed:** T1–T4 logic (computed need exit 4, held readiness exit 1, `unchecked` subset of `failed`; held gap with unchanged model digest, `--rerun-of`/`--amended-document`/`--amends`, rule decisions, refreshed family `evidence_sha256`, `--record-review`, historical score non-override; marina 4/2 distinct-vessel counts with Gull's repeat North mooring, wrong-count exit 1 vs pass exit 0 with unchanged readiness, tool-hire domain; skill/how-to updates); 4 MiB budgets and structured readers (`run_bounded_process`, `read_bytes_bounded`, `bounded_json`, `load_cases`); `disclosure.forward()` env isolation; no synthesized answer keys; skill file/link counts (+14 files, +1 link); component index/graph; §9 exclusions.
- **Could not verify by inspection:** Subprocess report shapes under active `GND_DISCLOSURE=customer`; whether custom reader exceptions outside `(OSError, ValueError, LookupError, TypeError, AttributeError)` escape `main()`; unchanged test files (`test_oq3b_specification_mode.py`, `test_install.py`, `test_doctor_uninstall.py`); `dynamic-query-successor.json` predecessor SHA-256 and counts; D7 execution against `507ee843711a1874e13d95b96a9de3f4b17ac220`.
