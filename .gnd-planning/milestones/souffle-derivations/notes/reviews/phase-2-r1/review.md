# Review: souffle-derivations phase 2 packet

**Method and hard limit:** This is a paper review of the supplied packet only. I could not execute pytest, Soufflé 2.5, the measurement CLI, the component-index check, or the Ruff baseline. All "predicted outcome" statements below are derived from reading the code; the discriminating inputs are constructed so CI can run them. `gnd/derivation_backends.py` (build_plan, `Clause.source_rule`), `gnd/export/souffle.py` (`parse`/`wire`/`render_souffle` error taxonomy), `gnd/prepared_derivations`, `tools/measure_prepared_derivations.py`, and the fixture bytes are **not in the packet**, so several claims below are conditional on those sources.

## What I verified by inspection

- **Whole-model byte preservation (C1 regression check).** `project()` returns the original snapshot bytes when `set(plan.heads) == original_heads and selected == set(by_id)` (`derivation_backend_souffle_projection.py:79-83`), so `test_first_query`'s byte-identity assertions remain meaningful. `verify_souffle_bundle` and the export CLI are untouched; `run_souffle`'s new `timings=None` default preserves legacy callers (`souffle_runtime.py:356`).
- **Identity pin.** `projection_identity` (`projection.py:35-39`) length-prefixes the model digest input (no concatenation ambiguity); `execute_bundle` recomputes it from `bundle.source` and binds `files` to `projection.model/population` before verification (`derivation_backend_souffle.py`, `execute_bundle`, diff hunk `@@ -241,15 +245,24 @@`). The matrix test mutates only `identity` and expects `malformed-result` — consistent with the code path.
- **Ceilings kept.** Only `document_bytes` is raised, and only for parsing already-admitted originals (`projection.py:47-52`); the projected render runs with the unraised limits, so 10 MiB/100k rows/400k cells still bind projected input. Required-oversize refuses via `_work_bound` or render exit 4 → `resource-limit`; irrelevant-oversize drops whole relations. `_work_bound` is unchanged.
- **Guarded-constraint scope.** Top-level guard touching a retained fact (or with unidentifiable refs) refuses `unsupported-closure`; guards touching only excluded facts are dropped (`projection.py:86-89, 96-101`). The paired test (`q_join_02` refuse / `q_filter_00` drop) discriminates correctly.
- **Successor fixtures.** Counted by inspection: `model['fact_types']` ×1 in `project` (:53); `by_id[clause.head]` ×2 (:63-64); `by_id[head]` ×1 (:76-77); `population.get('facts', {}).get(name)` ×1 (:110); `set[str]` ×1 (:35); `model.get('fact_types')` removed from `prepare_bundle`. Totals (12383/10004, 303/244) and predecessor hashes are unverifiable without the base ledger.
- **Disclosure/isolation.** Pre-worker disclosure and `supports()` gates unchanged (tests preserved); worker JSON is value-free; measurement report stores only counts, digests, and timing floats — no row content. The driver registers the reserved name only via a restored in-process mutation (`tools/measure_souffle_derivations.py`, `monkey`/`finally`).
- **Standing check (example-fitted code).** No new regex or string-scan over rendered output. `_references` is a generic tree walk keyed on the schema field `fact_type` (`projection.py:23-32`) — the right tool. The only duplicated matcher is the suffix→format mapping `{".yaml",".yml"}→yaml else json`, repeated four times in `project` (:51-52, :81-82) instead of reusing `_format` (which lives in the bridge; importing it would be circular). Legal input tried on paper: `.yml` model + `.json` population, strict subset — mapping is consistent in all four sites, so no breaking input; **style only.**

## Findings

**P2-R1 — Medium — bridge-boundary error mapping narrowed vs phase 1 (regression).**
`src/gnd/derivation_backend_souffle_projection.py:116` catches only `(KeyError, TypeError, ValueError, OverflowError, RecursionError)`. Phase 1's `prepare_bundle` wrapped document parsing in `except Exception → malformed-result`. `run_souffle` elsewhere treats `(artifacts.ArtifactError, *souffle.INPUT_ERRORS)` as the parse failure set, which suggests parse can raise types outside the new tuple. Discriminating input: direct `prepare_bundle` with `model_format=".yaml"` and `model=b"a: [unclosed"`. Predicted: phase 1 → `BackendRefused("malformed-result")`; phase 2 → raw parser exception from `prepare_bundle` (public worker path degrades to `execution-failure` instead of `malformed-result`). Unreachable through admitted snapshots, but it is a contract regression at the same boundary phase 1 hardened. Caveat: if `parse` normalizes all failures to `ValueError`, this is inert — that taxonomy is not in the packet.

**P2-R2 — Medium — new refusal reason `unsupported-closure` does not cross the worker boundary.**
`src/gnd/derivation_backend_process.py:17-20` allowlists six codes; `unsupported-closure` (new in phase 2) and `missing-runtime` map to `execution-failure` at `:29-30`. Discriminating legal input: population asserting one row for an excluded derived head (e.g., a `spare` head) while requesting another head. Direct bridge: `unsupported-closure` (`projection.py:110-111`). Public `evaluate_result`: `refused/execution-failure`. The measurement driver's own parity check (`"private/public refusal mismatch"`) would then **abort the census** rather than record the case, and the spec requires "the full plan controls including unsupported reasons" to stay visible. Precedent exists (`missing-runtime` had the same phase-1 mapping), but phase 2 adds a reason whose public vocabulary is now misleading.

**P2-R3 — Medium — mandated special branches with no test (predicted outcomes below).**
(a) Excluded-derived-head assertions refusal, `projection.py:109-111` — the silent-wrong-answer guard; a bug here (e.g., inverted condition) would silently drop asserted rows. Legal input: add one asserted row for an unselected derived head to the guard-scope fixture, request `q_join_02` → predicted `unsupported-closure` (privately), `execution-failure` (publicly, per R2). Empty assertion lists are correctly allowed and dropped.
(b) Fact-level guarded constraint on a retained fact, `projection.py:90-95` — legal input: `"constraints": [{"type": "guarded", ...}]` on the retained `link` fact, select `q_join_02` → predicted `unsupported-closure`. Note: this branch only changes the refusal *code* (the constraint would otherwise be retained and refused by the exporter), so the spec obligation itself is met; the gap is coverage, not semantics.
(c) Changed-source-clause branch, `projection.py:63-68` — legal input: plan built against a model whose rule literal differs from the documents → predicted `malformed-result`, or `unsupported-feature` if the true rule uses membership. Untested.
(d) YAML model/population through the projection branch (`:51-52, :81-82, :112-113` re-wires to JSON) — untested; predicted correct render.
(e) Guard with no `fact_type` refs → refused as applicable (`:88`) — I could not construct a schema-legal input; treat as defensive.

**P2-R4 — Low — inventory drift.** `dev/components/graph.md` adds projection edges to `derivation_backends.py`, `export/souffle.py`, and `terms.py`, but omits `src/gnd/derivation_backend_souffle_projection.py -> src/gnd/export/souffle_types.py` although the module imports `SouffleLimits` (`projection.py:9`). The spec mandates updated inventories and a strict component-index check; if that check regenerates this file, CI should fail — I could not run it.

**P2-R5 — Low — unmapped `AttributeError` on malformed direct input.** `constraints: ["x"]` (`projection.py:86-88`) or population `"facts": []` (`:104`) raise `AttributeError`, outside the `:116` tuple, escaping `prepare_bundle` raw instead of `malformed-result`. Unreachable via admitted snapshots; worker still collapses to `execution-failure`.

**P2-R6 — Low — driver aborts on private/public timeout asymmetry.** Private `execute_bundle` uses the 5 s request budget; the public worker uses `min(4.0, native_seconds)` (`SouffleAdapter.execute`). A large-scale head finishing in 4–5 s fits privately and times out publicly → `AssertionError("public refusal after private fit")` kills the census (`tools/measure_souffle_derivations.py`, case loop) instead of recording a refusal, in tension with "keep every refused or omitted case visible."

**P2-R7 — Low — test names overclaim projection coverage.** `test_native_numeric_order_in_projected_filter` uses the single-derived-head fixture, so the selection equals the whole model and takes the fast path (`projection.py:79`); numeric-through-projection is actually covered by `q_filter_00` in the matrix test. Similarly, whether `test_native_projection_renamed_symbol_and_role_order` exercises the projection branch depends on `corpus.model_document([name])` breadth — unverifiable here. Cosmetic, but it weakens the claimed C2.1 mapping.

**P2-R8 — Info — identity pin scope.** The pin binds source bytes + selected set + stored projected bytes, but projected bytes are not recomputed from the identity; a fully consistent in-memory + on-disk substitution with a canonical manifest would pass. Same threat model as phase 1 (accidental-mutation defense), so noted, not requested.

**P2-R9 — Info — refusal records are thinner than the ledger obligation.** Refused cases record only `reason` and total `seconds`; setup/verification/decoding/emission-visit fields exist only for fits. "Record setup, verification, execution, decoding, emission visits and refusal counts" is met for successes and counts, partially for refusals.

## Special-branch matrix (branch → covered? → another legal input → prediction)

| Branch | Tested? | Another legal input | Predicted |
|---|---|---|---|
| Whole-model fast path (:79-83) | Yes (`test_first_query`) | two derived heads, both selected, all facts closed | original bytes, `selected=False` |
| Strict projection, no guards | Yes (matrix, spare-head test) | select `degree_copy` only in the complete test model | projected, `selected=True` |
| Guard refs ∩ selected ≠ ∅ → refuse | Yes | guard on `edge`+`reach`, select `clear` | `unsupported-closure` |
| Guard refs ⊆ excluded → drop | Yes (`q_filter_00`) | guard on `archive_00` only, select `q_join_02` | dropped, proceeds |
| Excluded derived assertions → refuse (:110) | **No** | one asserted row for unselected `spare` | `unsupported-closure` / public `execution-failure` (R2) |
| Fact-level guarded on retained fact (:90-95) | **No** | guarded entry in `link.constraints`, select `q_join_02` | `unsupported-closure` |
| Changed source clause (:63-68) | **No** | plan from a threshold-3000 model, documents from threshold-1000 | `malformed-result` |
| Missing dependency / aggregate domain (:69-74) | No (likely unreachable via `build_plan`) | hand-built plan omitting a negated fact | `malformed-result` |
| Multi-clause rule through projection | Only via the modified oracle test | `reach` (2 clauses) with `spare` excluded | correct rows — **this test is the control that `Clause.source_rule` equals the head's full `derivation_rule`; if it is per-clause instead, every multi-clause head would refuse `malformed-result` here. It must actually run (native lane), per the zero-unexpected-skips requirement.** |

## What I could not check

- No execution of any kind: the two spec verification commands, `-m derivation_oracle` (needs Soufflé 2.5 64-bit), the strict component index, Ruff baseline, and beast-3 heavy runs are all unverified.
- `build_plan`/`Clause` semantics, `parse`/`wire` error taxonomy and counts, `PreparedDerivations` coverage/`_selection` behavior (projection-path incomplete-coverage semantics untested), corpus internals (`SCALES`, `MIX`, `timed_heads` ∩ smoke-selected overlap — `test_benchmark`'s `assert report["samples"]` depends on it), `tests/test_souffle_integer_filters.py` (signed endpoints/one-over), fixture bytes, and the successor hash chain.
- Operational obligations (620k census completeness, grouped-count and recursive hand-answer descriptions) are documentation claims in this packet, not verifiable evidence.

The design is conservative in the right directions (no silent wrong-answer path found; ceilings, disclosure, and C1 byte identity preserved), but the strict phase gate's own bar — discriminating negative controls for each mandated refusal, preserved refusal reasons across the boundary, and no regressions — is not yet met on paper.

VERDICT: CHANGES_REQUESTED