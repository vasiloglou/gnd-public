# NI1 · Characterize include compatibility

Awaiting owner review.

## 2. Provenance

Draft r2, 2026-12-03, based on main at `d53a80f1`, [milestone plan](nested-includes-plan.md) §§0–4 and 9–10, issue 416 and its addendum. The full panel reviewed the r1 plan. This updated spec implements its NI1 inventory and evidence recommendations and awaits owner approval.

On the planning baseline, a temporary directory under `/private/tmp` held the pair created by `test_mc1_model_includes.write_case`. The public loader accepted that pair. A fresh v5 wrapper pinned to its root refused `include:forbidden-section: includes`. Running `python -m gnd flatten ROOT --out OUT` returned 0. Pointing the wrapper at the emitted flat bytes with a fresh SHA-256 refused `include:forbidden-section: rejected_proposals`. Removing just the empty rejected-proposals list from the emitted JSON and re-pinning refused `include:invalid-included-model: version`. These are planning observations. NI1 will turn them into regression cases.

## 3. Obligations

| Source | Assigned obligation | Discharge |
|---|---|---|
| Issue 416, L0–L3 and addendum | Separate present-day direct success, nested refusal and flat-output re-entry | Cases A–D |
| Model composition close, scope and format reference “Model includes” | Capture exact raw pins, error precedence, declaration ownership and supported entry points | Cases A, E–G and route inventory |
| Include-root-routes close, IR2/IR3 and reference-coordinate residual | Characterize published record and preserve root-relative references | Cases C–D and H |
| Plan §§4, 9–10 | Record format-reader inventory, unattended decision, tree limits, unresolved questions and affected consumers | Inventory and exit record |

## 4. Standing rules applied

**Totality.** Use the existing hostile composer/declaration tests alongside the baseline cases. NI1 adds tests and inventory text only. **Bounded work.** NI1 introduces no production traversal. Record the current per-file and set caps for NI2's at-limit and timed cases. **Order.** A stale digest over malformed bytes must report the digest failure. **One walk.** Characterize public origins including anonymous inline constraints without constructing a second classifier. **One normative home.** Cite the representation reference in the inventory. **Measurement.** Actually flatten, hash, include and validate through public entry points. Derive the expected hashes independently from the authored bytes and compare with the published record.

## 5. Goal

Capture executable evidence on the pre-feature baseline and make the version, provenance and route decisions reviewable before introducing a recursive resolver. The focused tests return 0 when the current successes and refusals match the expected outcomes.

## 6. Design

| Capability | Existing source or test | Use |
|---|---|---|
| Compose and diagnose a pinned pair | `tests/test_mc1_model_includes.py`, `src/gnd/model/_includes.py` | Reuse existing fixture shape, refusal ids and public loader; add the minimum three-layer control. |
| Exercise real flatten output | `tests/test_ir2_flatten.py`, component `extract.flatten_service` | Extend the existing suite with re-inclusion of both emitted bytes and a controlled derivative. |
| Distinguish root/descendant provenance | `tests/test_vg3_unattended_includes.py`, `model.loading` | Reuse proven fixtures for source status and attachment ownership. |
| Trace consumers | Representation reference route table, `export.include_roots`, actual Python call sites and CLI dispatch | Record route, version checks, identity/record reader, historical input, existing test and proposed NI3 test for each. |

Add test functions to the two existing direct/flatten suites as needed. Inputs use the current entry shape `{"id":"area","path":"vocab/area.orm.json","sha256":"<64 lowercase hex>"}`. Construct every real digest after serializing bytes. The in-memory derivative for D changes one field at a time, is written as a new test input, and receives a fresh pin. Use existing public loader and CLI signatures. Inventory the format schema, version bounds, version defaults, standalone skill readers, digest producers, validators and consumer refusals in a milestone-local NI1 note. Track unsupported entry points explicitly. Include consolidation ownership and every consumer of origin paths and owner digests. Reconcile the component index with actual call sites. For every route record its current version behavior, wire identity, existing witness, interim v6 refusal and the NI3 test that would authorize support.

Commit the exact fixture bytes or a deterministic generator with pinned byte hashes for cases A–D, the literal edit, CLI invocations and verbatim refusal output. Record a v5 input/record pair for replay. For each §10 decision link evidence and label the ruling or dependency still open. Report observed bytes, depth, fan-out and total edges for the four-layer layout and a representative wide layout. Separate workload measurements from proposed limit tests. NI1 exits when another contributor can regenerate the hashes and refusals, reproduce the route inventory and locate the evidence for each owner decision.

## 7. Decisions

Proposed test instrument is real temporary files and the existing public APIs. No new command or production schema is required for NI1. Owner rulings on the new version number and reuse of unattended-grown vocabularies belong in the NI1 exit record. Record the chosen behavior and its impact on NI2 and NI3.

## 8. Test cases and gates

| Case | Discriminating input | Expected baseline |
|---|---|---|
| A | Valid v5 root includes a confirmed v1–4 leaf and attaches to its fact | Load succeeds. Host fact and owned attachment map to their respective authored coordinates. |
| B | A second root includes the exact v5 root from A | Input band 3, forbidden includes. The inner file works by itself. |
| C | Run flatten on A, then pin the exact emitted flat file beneath a new root | Flatten exits 0. Re-inclusion exits 3. Record actual refusal id, section and version. The planning probe observed forbidden rejected proposals on the MC1 fixture. |
| D | From C remove the reported forbidden section, preserve version and re-pin | If it is the final forbidden section, the version check rejects the file. Pin the first observed reason and isolate further preconditions if it differs. |
| E | Unattended root imports eligible vocabulary, then an otherwise valid vocabulary declares unattended mode | First succeeds with the existing required root evidence. Second refuses forbidden source. |
| F | Wrong pin on malformed child versus correct pin on the same malformed child | Hash mismatch versus parse refusal, in input band 3. |
| G | Unrooted input declares includes | Existing unresolved refusal. Inventory routes that must refuse before work or publication. |
| H | Same authored root flattened twice to separate directories | Flat bytes and record bytes match. Compare sidecar root and include digests against independent SHA-256. Check existing reference-coordinate test. |

Run `uv run pytest -q tests/test_mc1_model_includes.py tests/test_ir2_flatten.py tests/test_vg3_unattended_includes.py --tb=short` and the full structural guard command from the project reference. Also run `uv run python scripts/test_affected.py` and `uv run ruff check`. Record exact outcomes and test paths for A–H. If a prediction disagrees with main, record the command, commit and observed result and amend the proposed NI2 contract before approval.

## 9. Phase boundaries

Production admission, recursive traversal, wire-format changes, evidence publication and CLI additions belong to later phases.

## 10. Size estimate

Approximately 50–100 new test lines across the two suites, zero production lines and one route/compatibility inventory. Reuse matching existing nodes for A and E–H. Measure the actual diff in the phase record.

## 11. Approval instrument

The owner gates this prose spec and the enumerated expectations after plan review. The phase record will link the inventory, case-to-test mapping and measured baseline.
