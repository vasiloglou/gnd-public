# Multiple projected values per event · [#467](https://github.com/vasiloglou/gnd-public/issues/467)

## Correctness pass against 4e817044

The current `evolve.consolidation` component indexes an added fact by event key. Assigning O1 both 10 and 5 conflicts even without a rule limiting proceeds. Rewiring retains the source rows but cannot replace a removed source with several projections.

**Review boundary.** Add a strict Boolean `multiple` to `Projection` in `restructure_rows.py`. Omission and false mean agreement, with the field omitted from canonical output to keep old decision and movement identities. Only true authorizes distinct tuples. All projections into one destination must agree across source facts, independently of input order. A choice for proceeds cannot relax the issuer link. Unknown targets and malformed flags remain refusals.

**Row identity.** Adapt the existing per-destination index. In agreement mode key by event and compare the typed row on collision. In multiple mode key by `gnd.values.identity_key` of the complete output row, including the event and every named role. The first occurrence allocates the row. Further equal observations reuse that index and contribute evidence. Keep the existing binding and span collection. Separate equal-valued occurrences require a modeled discriminator. Indexes refer to source row numbers within the reviewed model. Reordering a source with its mapping and citations preserves relations, though row numbers and the approval may change.

**Rules and recovery.** This is a procedural choice of projection identity. The model's declared constraints remain authoritative. The ordinary composed-candidate sample check must refuse two proceeds for O1 under event uniqueness even with authorization. No additional rule engine, checker policy change, new journal or inferred permission. Reuse the existing projection dump in `row_mapping`, the `projected_rows` positions and `movement_id`. The approved proposal must change when just the choice or assignment changes, even with identical output bytes. Pending and completed records must retain the same mapping. The change concerns root-owned inline rows only. Confirmed-rule policy (#468), external populations, pins, player compatibility and redaction do not change.

## Regression matrix

| Boundary | Inputs | Independent expectation |
| --- | --- | --- |
| Opt-in | O2→30, O1→10, O1→5, proceeds only | Three tuples, two issuer links, unchanged dates and shares, cited rows, run usable |
| Order and evidence | Permute assignments with their source observations and repeat a citation-bearing amount | Same relation, one primary binding per tuple, all spans and every output position retained |
| Isolation | One shared destination with consistent or mixed choices across sources | Consistent choices use one index. Mixed choices refuse in either order |
| Default and invalid input | Omitted, false, malformed flag, event uniqueness | Exit 3 from preview and apply with a diagnostic and no writes |
| Approval | Change only the choice on a single-valued example or change a reviewed assignment | Different approval required even for identical candidate bytes |
| Recovery | Interrupt publication, retry, replay and check the journal | One completed entry, same positions, no duplicate tuples |
| Compatibility | Old mapped and row-free decisions, rewire, redaction, ownership and query guards | Existing behavior and identities preserved |

## Verification on beast-3

- On the 4e817044 tree, the three-row example without authorization exited 3 with `conflicting values for the same event in proceeds`. The first opt-in test failed because `multiple` was an extra field.
- After the change the CLI preview showed proceeds positions `[0, 1, 2]` and issuer positions `[1, 0, 0]`. Apply and retry both exited 0, the model validated, one journal entry remained and run status returned `grow`. Restoring event uniqueness or dropping authorization refused both preview and apply.
- `uv run --frozen python scripts/test_affected.py --base HEAD` against the clean baseline plus the patch reported **581 passed**. The focused projection, approval, redaction and retry selection reported **22 passed** within that set. The existing `movement_id` consumes the serialized choice without a new digest or recovery path.
- The project guard selection reported **2 failed, 938 passed, 2 deselected**. The historical disclosure check passed on rerun with Git history available. The RF8 runtime cycle check failed on both baseline and patch with the same seven modules. No imports changed.
- The strict component check and Ruff on the changed Python files passed. Repository-wide Ruff reported the same 116 findings on the clean baseline and the patch.
