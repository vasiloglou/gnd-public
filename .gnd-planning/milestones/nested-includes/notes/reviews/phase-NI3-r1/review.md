# NI3 r1 phase-diff review

All 29 files in the brief's table match their SHA-256 values. The diff file is byte-identical to `git diff 36ad9a5b 0c2212b2`.

I found two problems you can see from the CLI, both reproduced: the v6 re-pin refusal gives the wrong reason when `--previous-include` is passed, and a deep but legal v6 tree can't be consolidated. C1 otherwise held under every probe I ran.

## 1. Findings

**F1: A v6 re-pin with `--previous-include` refuses with the wrong reason.**
- **Where:** `src/gnd/evolve/cli_service.py:630-653`, `src/gnd/evolve/_includes.py:368-379` (`provided_history`), and `src/gnd/model/_includes.py:486-488`.
- **What's wrong:** The spec asks for an explicit, deterministic refusal of v6 re-pin proposals. That only happens when no previous-include bytes are passed. Users who follow the v5 re-pin workflow pass `--previous-include ID=PATH`.
  - In that case, `provided_history` returns the bytes keyed by the bare include id (`components`).
  - The preview then loads the current model with that history before `enforce_ownership` gets a chance to run.
  - The v6 resolver looks the capture up by its full id-path key (`["components"]`), doesn't find it, and refuses.
- **What the user sees:** `EVOLUTION PREVIEW REFUSED (3): model validation failed: includes[["components"]]: include:unresolved: missing captured dependency`. That tells them a dependency is missing, not that nested re-pin is unsupported. The same proposal without the flag gives `include:unsupported-route: nested re-pin`. Nothing is written in either case.
- **Reproduce:**
  1. Copy `tests/fixtures/mc-vocabulary` and set `project.orm.json` to `"version": 6`.
  2. Set `expected_model_sha256` in `repin-only.proposal.json` to the new hash.
  3. Run `gnd evolve preview <project> <proposal> --workspace W --records W/records --out W/p.json --format json --previous-include components=vocabulary-v1.orm.json`.
- **Coverage gap:** `test_nested_repin_refuses_before_writing` only covers the call without previous includes.

**F2: Consolidation refuses a valid v6 tree whose direct child path is deep.**
- **Where:** `src/gnd/evolve/publication_model.py:986-998`.
- **What's wrong:** For v6, the published root declares each direct pin at `"pins/seed{i}/" + pin.path`. That string concatenation adds two components to the authored path.
  - Each edge may have up to 32 path components (`_relative`, `model/_paths.py:13-22`).
  - So a direct child path with 31 or 32 components becomes 33 or 34 in the published declaration, and the destination's own resolver refuses it.
  - The 4096-character limit is breached the same way.
  - v5 isn't affected, because it publishes to the fixed-length `pins/<sha>.yaml`.
- **What the user sees:** The authored roots pass `load_model`, but `--preview` fails with `consolidation refused: model validation failed: includes[["seed0"]]: include:path`.
- **Reproduce:** I ran `/private/tmp/ni3probe/probes/test_probe_pub.py`. It is a copy of the `nested` case of `test_publication_keeps_review_notes_in_source_views`, with the middle file placed under `d/` repeated N times.
  - `depth=1`: passes.
  - `depth=31` (authored path has 32 components, which is legal): fails as above.
- **Note:** This is the standing "fitted to examples" check: the string concatenation only works for the shallow paths in the fixtures.

**Pre-existing, not introduced here (for information only):** `flatten_model` fails on any include root whose included file has a deontic note without a `rationale`. The error is `flattening:re-entry … rationale: None is not of type 'string'`. It reproduces the same way for a v5 root and a v6 root, so this diff didn't cause it.

## 2. What I checked and found true

- **Focused tests:** 279 passed across `test_nested_include_consumers`, `test_nested_model_includes`, `test_mc3_evolution`, `test_consolidation_publication`, `test_ir1_judgments_includes` and `test_mc1_guards`.
- **CLI on a copy of the four-layer corpus:** `validate`, `coverage --format json`, `diff` and `flatten` all succeed. Flatten writes `gnd-flattening/2`.
- **v5 compatibility (by reading the code):**
  - A v5 root still goes through the original `compose` path.
  - `direct_declarations` returns the same `{id, path, sha256}` rows for a v5 root as before, so v5 records are unchanged.
  - A v5 preview's `IncludeSnapshot` rows can only validate as `IncludeSnapshot`, because the closed models forbid extra keys. Its serialisation and `preview_sha256` are therefore unchanged.
  - A v5 seed still loads through `load_model_bytes`.
  - The publication-rules loop builds the same `positional_constraint_ref` strings as the old `iter_constraints_shared`.
  - In `load_bundle`, v5 incompatible-pin detection is equivalent. Only the order of diagnostics differs when a second root also has an unreadable pin.
- **Ownership in evolution on the four-layer corpus (C1):**
  - A root-owned `add` on the inherited fact previews, survives a JSON round trip of the preview, applies and finalizes.
  - Trying to modify `cluster_no_loops` (owned by an intermediate) through an `included_fact_type` locator is refused: "stable locator has no owned attachment occurrence".
  - After the edit, the flattening record gives each declaring file's id path and digest: paper `[]`, cluster `[parent]`, area `[parent,parent]`.
- **Captured history:**
  - It must be the complete closure: an extra, missing or substituted capture is refused (existing test).
  - A hand-built preview with mixed snapshot types is refused by the validator.
  - In apply, the "before" model loads from authenticated captures and the candidate is still authenticated live, as the representation reference says.
- **Consolidation with a three-level chain (v6 → v5 → v4 leaf, all edge ids `x`):**
  - Publish and `--recover` succeed.
  - The published layout keeps child-relative paths: `pins/seed0/sub/{upper,area,leaf}.json`.
  - Deontic-note owners are the upper and leaf digests respectively.
- **Flatten metadata producer:** Total for these leaf `source` values: string (refused upstream by the schema), no mode, `mode: null`, and absent (all three give `null`).
- **Unrooted v6 bytes:** Refused with `include:unresolved`.
- **Matchers I checked (standing check):**
  - `prefixes[outer] + pin.path`: broken by a 32-component path (F2).
  - `_seed_model` key choice `pin.version == 5`: holds for a v5 intermediate under v6 (the chain probe).
  - `json.dumps` id-path keys in `_nested_history` and `_seed_model`: both use `ensure_ascii=True`, matching `_Layer.key` (read, not run with non-ASCII ids).
  - `f"includes[{p.id}]"` owner strings: built the same way as the resolver's origin names, and I found no code that parses these strings back out.
  - `direct_declarations` filtering on `len(id_path) == 1`: correct for breadth-first pins.

## 3. What I couldn't check

- I didn't run the full suite, the affected-test selector or the Ruff baseline comparison.
- I didn't run CLI-level evolution replay after deleting an intermediate directory. The documented contract requires the live candidate to exist, so apply needs the files present.
- I didn't run PyRel against a live engine.
- Running `uv run` created a `.venv` (gitignored) in the repository root. My probe files and a copy of the corpus are in `/private/tmp/ni3probe`. Nothing tracked was changed.

VERDICT: CHANGES_REQUESTED
