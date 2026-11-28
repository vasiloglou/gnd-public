All 18 files named in the brief match their SHA-256 values. The working tree changed while I was reviewing, though. Uncommitted edits to `src/gnd/disclosure.py` and `docs/reference/disclosure.md` appeared, along with untracked files under `evidence/integrated/`, `evidence/GP1/guards.txt` and `notes/close-*.md`. None of them is in `diff.patch` or in `d02d48df`. I reviewed the bytes the brief names and mention the newer files only where they matter.

The traversal code itself held up: no wrong count, leak or escaped exception in any probe. I'm still asking for changes because the reviewed commit misses a disclosure registration and some evidence and tests the spec calls for.

## 1. Findings

**F1 — `src/gnd/disclosure.py` (`SURFACES`, around line 125 at `d02d48df`): `graph_paths` is not registered as a disclosure surface.**
- **What's wrong:** the commit exports a new public function, `api.graph_paths`. But `SURFACES` and the table in `docs/reference/disclosure.md` have no `api:graph_paths` row; `git show d02d48df:<file> | grep -c graph_paths` gives 0 for both.
- **Consequence:** `tests/test_disclosure_mode.py:216` (`test_t13_the_table_is_total_and_live`) requires `SURFACES` to contain exactly the public callables in `api`, and `api.graph_paths` is one. So at the reviewed commit that test fails, and the disclosure reference doesn't describe the operation's withholding behaviour. The GP2 test record (`focused.txt`, 43 passed) doesn't include this test.
- **Reproduce:** I did not run it against the reviewed bytes, because that needs a checkout. On the current tree, which now has the uncommitted fix, the test passes along with `test_disclosure_docs.py`. The fix needs to be committed before this phase closes.

**F2 — `.gnd-planning/milestones/bounded-graph-paths/evidence/GP2/`: the evidence the spec requires is not there.**
- **What's wrong:** the spec says "Retain the runnable model, population, invocation and normal report under the milestone" and asks for phase and close evidence recorded separately. At the reviewed commit GP2 holds only `focused.txt` and the two successor JSON files. `focused.txt` shows a pytest summary with no command or file list.
- **Consequence:** the model and population exist only as test fixtures. No retained invocation or normal report is under the milestone, so the phase evidence can't be re-run from its record. `evidence/integrated/replay.py` and `results.json` would cover this, but they are untracked and appeared during the review.
- **Reproduce:** `git ls-tree -r d02d48df -- .gnd-planning/milestones/bounded-graph-paths/evidence/GP2`.

**F3 — `tests/test_graph_snapshot.py`: several cases the spec lists have no test.**
- **What's missing:**
  - an unknown or missing relation (a fact type the model doesn't have);
  - an ordinary cycle (the diamond has none);
  - a terminal self-loop;
  - the `incompatible-terminal-binding` refusal;
  - an independent enumeration over small samples.
- **Consequence:** the behaviour is currently correct (I ran all of these, see section 2), but a regression in any of them would pass the suite.
- **Reproduce:** read the test file.

## 2. What I checked and found true

I ran everything in memory with `load_population_bytes` and wrote no files.

**Results on the fixture and small variants:**
- **Diamond:** `count` 2, example `[a,c]`, `work_used` 4. Lowering `max_hops` from 2 to 1 gives an exact 0; lowering `max_work` from 4 to 3 gives `indeterminate` with null count and example.
- **Terminal return:** 1→1 gives 2 routes, example `[a,c,z]`.
- **Terminal self-loop** (`z: 4→4`) gives 4 routes with example `[a,c]`, which matches the documented semantics.
- **Parallel edge** gives 3 routes; **reordered rows** give the identical report.

**Coverage:**
- A covered relation with zero rows (edges, or terminal) gives an exact 0.
- A relation left out of `covers` gives `indeterminate` with its coverage shown as `False` (also when `covers` is omitted, since it defaults to empty).
- Covered-empty and uncovered are kept apart, as the spec asks.

**Opaque values:** an opaque value in an unbound relation is ignored. An opaque value in a bound role (format_version 2) gives `indeterminate`/`opaque-value`.

**Refusals, all with fixed reasons and no raw values:**
- `duplicate-edge-id`, both when `terminal` is the same relation as `edges` and when an ID repeats across the two relations;
- `invalid-binding` for a derived relation used without an `id` role, a list instead of a mapping, a role name that doesn't exist, and a repeated role;
- `invalid-limit` for `max_hops=True`;
- `endpoint-type-mismatch` for `True`, `"1"` and `1.0` on an Integer endpoint;
- `unvalidated-snapshot` for a different model object or a mutated population;
- a malformed `GND_DISCLOSURE` value raises `DisclosureRefused`, a `ValueError`, which becomes `refused`/`invalid-input` with no data.

**Withholding:** customer mode, or any model-declared protection, returns `withheld` before any input-dependent work. The result has no coverage, count, work or example, so it is identical whatever the input.

**Independent enumeration:** 300 random small graphs (2–5 vertices, up to 9 ordinary and 3 terminal edges, hop limits 0–5) agreed with a separate brute-force DFS on every count (0 mismatches).

**Standing check (code fitted to its examples):**
- **Opaque test** (`isinstance(value, dict) and set(value) == {"$opaque"}`): this is the same predicate as `popvalidate.py:466`. Validation only admits an opaque cell in format 2 with a string label, so on a validated population it covers the whole class. I tried it with an opaque cell in the terminal relation's source role and got the right result. Not a finding.
- **Binding-key check** is an exact comparison against a fixed set of keys, not a pattern.
- **Type checks** reuse the existing `_PRIMITIVE_PREDICATES` from `popvalidate` rather than adding a new matcher.
- There is no regex, string split or slice in the diff.

**Other checks:**
- Model queries go through `ModelIndex`.
- `gnd.graph_snapshot` is registered in `tools/gnd_layers.json`.
- `__all__` is updated in both inventory tests.
- The documentation example matches the behaviour.
- On the current tree, 50 tests pass: `test_graph_snapshot`, `test_bounded_graph_paths_phase1`, `test_public_api`, `test_v61_phase2_api`, `test_t13` and `test_disclosure_docs`.

**A design note, not a finding:** source and target must have the *identical* object type, so a subtype or supertype endpoint pair is refused rather than treated as compatible. This is conservative and consistent with the documentation, but the spec says "compatible".

## 3. What I could not check

- I didn't run the test suite against the reviewed bytes, because that needs a checkout or worktree and this was a read-only review. F1 is inferred from the `d02d48df` blobs plus the test's set-equality assertion.
- I didn't run the full lane, the layer-import checker or the component-index check.
- I didn't test entity types with reference modes, or the Date, DateTime and Duration primitives, as endpoints.

VERDICT: CHANGES_REQUESTED
