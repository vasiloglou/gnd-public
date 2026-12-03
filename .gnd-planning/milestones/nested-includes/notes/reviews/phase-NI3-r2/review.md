# NI3 r2 review: re-pin refusal and deep-path publication repairs

Every file in the brief's table matches its SHA-256. `diff.patch` is byte-identical to `git diff 0c2212b2 HEAD`, and the working tree has no tracked changes.

Both r1 findings are repaired, and each has a focused control:
- **r1 F1:** a v6 re-pin passed with `--previous-include` now gets the right refusal.
- **r1 F2:** a deep but legal v6 tree now consolidates.

The F2 repair adds a new step: it renames the direct pin to `source{N}` and keeps the original suffix only if it lowercases to `.json`. That rename and suffix rule bring in two new regressions, both reproduced below. Both inputs published correctly before this change.

## 1. Findings

**F1: A child file whose name matches the new name except for case makes publish fail on a case-insensitive filesystem.**
- **Where:** `src/gnd/evolve/publication_model.py:996-1002`.
- **What's wrong:** The code renames the direct pin to `source{slot}.json` and checks that name against its children with an exact string comparison (`occupied`). On macOS's default filesystem (case-insensitive APFS), a child named `Source0.json` or `SOURCE0.JSON` is the same file as `source0.json`.
- **What the user sees:** `--preview` exits 0 and `--approve` exits 0, so the user approves the preview. Then `--publish` exits 3 with `consolidation refused: [Errno 17] File exists: 'source0.json'`. No destination is left behind.
- **Before this diff:** The direct pin kept its original name, so this tree published.
- **Reproduce:** Use `test_probe` (`Source0.json` at depth 1, `SOURCE0.JSON` at depth 3) and `test_step` in `/private/tmp/ni3r2probe/test_probe_r2.py`. These are copies of the `nested` case of `test_publication_keeps_review_notes_in_source_views` with the child file renamed. Run with `PYTHONPATH=tests uv run python -m pytest --rootdir=tests -c pyproject.toml <file>`.
- **Control:** The same probe passes with `source0.json` at depth 31 (the committed case) and with `other.json`. The committed collision test covers only the exact-case spelling.

**F2: A YAML direct pin with an uppercase `.JSON` suffix is refused at preview.**
- **Where:** `src/gnd/evolve/publication_model.py:997`.
- **What's wrong:** The new code chooses the published suffix with `original.suffix.lower() == ".json"`. The repository's reader decides whether to parse strictly as JSON with a case-sensitive check (`_strict_json_source` in `src/gnd/model/_parsing.py:53-57`, `Path(source).suffix == ".json"`).
  - At authoring, a YAML file named `higher.JSON` is read as YAML and loads.
  - Publication then writes it as `pins/seed0/source0.json`, and the strict JSON reader can't parse it.
- **What the user sees:** The authored roots pass `load_model`, but `--preview` exits 3 with `consolidation refused: model validation failed: includes[["seed0"]]: include:parse`.
- **Before this diff:** The original file name was kept, so this worked. The v5 branch a few lines below still uses the case-sensitive `endswith(".json")`.
- **Reproduce:** `test_suffix[higher.JSON]` in the same probe file. `test_suffix[higher.yaml]` passes.

**Suggested repair for F1 and F2:** Publish the direct pin as `mount / original.name`. Children always resolve under `original.parent`, because `..` is refused by `_relative`. So the original name can't collide with any descendant on the authoring filesystem (a child at the same path would be a cycle), and the suffix keeps whatever parse mode authoring used. The `occupied` and slot loop can then be removed. A test using `Source0.json` and one using a YAML `*.JSON` pin would cover both.

**S1 (style, no observable consequence): a comment now contradicts the code.**
- `src/gnd/evolve/service.py:1752-1769`: the comment says "nothing reads its parsed form before this line". The new guard now calls `parse_model_document(before_bytes)` before `_load_model_document`.
- `parse_model_document` runs the alias/event guard, and `guard_nested_repin` only calls `.get('version')`, so I found no input this breaks.

## 2. What I checked and found true

- **r1 F1 repair (control: `test_nested_repin_refuses_before_writing`):** On a v6 copy of `tests/fixtures/mc-vocabulary`, I ran `gnd evolve preview` on `repin-only.proposal.json` three ways:
  - with no flag;
  - with `--previous-include components=vocabulary-v1.orm.json` (r1's exact reproduction);
  - with `--previous-include components=missing.json`.

  All three print `include:unsupported-route: nested re-pin` and exit 3, with no `records/` and no `p.json`.
  - In the CLI, the guard runs before `previous_bindings` reads any file.
  - In the service, it runs before `provided_history`.
  - The new test covers both the service call with `previous_includes` and the CLI.
- **r1 F2 repair (control: the `nested` case of `test_publication_keeps_review_notes_in_source_views`):**
  - **Committed case:** 31 `d/` directories plus a child named `source0.json`. It publishes, and the direct pin goes to `source1.json`. It recovers, and the deontic-note owners are correct.
  - **Probe beyond the fixtures:** v6 → v6 → v4, with 31-component edges at two levels. Pin paths in the destination reach 65 components. It publishes, recovers, and reloads.
- **Path assumptions in the new code:**
  - `relative_to(original.parent)` can't raise, because `_relative` refuses `..`, `.`, empty components and absolute paths.
  - Breadth-first pin order means `mounts[outer]` is always set before a descendant is reached.
- **Matchers tried (standing check):**

  | Matcher | Input tried | Result |
  |---|---|---|
  | `occupied` / `source{slot}` name choice | `source0.json` | holds |
  | | `Source0.json` / `SOURCE0.JSON` | broken (F1) |
  | | `other.json` | holds |
  | `suffix.lower() == ".json"` | YAML `higher.JSON` | broken (F2) |
  | | `higher.yaml` | holds |
  | `child.id_path[:1] == (outer,)` | — | read, holds |
  | `json.dumps(id_path, ensure_ascii=True)` key in `nested_snapshot_bytes` | — | read only; identical to the code it replaced |

- **Moved `nested_snapshot_bytes` / `verify_nested_snapshots`:**
  - The limits (64 snapshots, `MAX_MODEL_BYTES`, 32 MiB total) match the resolver's caps.
  - `ValueError` is converted by `_include_input` and by the preview validator.
  - The `TypeError` path can't be reached from a validated preview, because mixed snapshot lists are refused by the validator.
  - The import cycle `models → _includes` is gone, consistent with the component graph update.
- **v5 controls and the versioned wire:**
  - `model_wire` changes only for `version == 6` with notes, so v5 wire output is unchanged.
  - `guard_nested_repin` doesn't fire for v5.
  - The `load_bundle` incompatible-pin check now runs earlier but refuses the same v5 inputs with the same message.
  - No closed schema class or wire version changed.
- **v6 note without a rationale:**
  - `api.validate` exits 0 and `flatten_model` keeps `[{'text': 'x'}]`.
  - The same input on a v5 root still fails with `rationale: None is not of type 'string'`. r1 recorded this as already present before this diff, so it isn't a regression here.
- **Tests:** 307 passed across `test_mc3_evolution`, `test_nested_include_consumers`, `test_consolidation_publication` and `test_rf1_cli_pins`. Another 359 passed across:
  - `test_cross_model_consolidation`, `test_evolve_loading`, `test_ir1_judgments_includes`
  - `test_ir2_flatten`, `test_lx1_flattening`, `test_lx2_witness_flattening`
  - `test_mc1_guards`, `test_nested_model_includes`, `test_public_evolution_legacy_readers`, `test_model_evolution`

## 3. What I could not check

- I didn't run the full suite, `scripts/test_affected.py`, Ruff or the structural guards.
- I didn't run F1 on a case-sensitive filesystem. By reading the code, I expect publish to succeed there, so the failure depends on the platform.
- I didn't check whether the `.gnd-consolidation-lock-*` file left after the refused publish also appears after a successful publish.
- Side effects of running the checks: `uv run` created a gitignored `.venv` in the repository root. My probe files and fixture copies are in `/private/tmp/ni3r2probe`. Nothing tracked was changed.

VERDICT: CHANGES_REQUESTED
