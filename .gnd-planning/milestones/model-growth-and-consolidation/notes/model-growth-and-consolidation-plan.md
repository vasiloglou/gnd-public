# Model growth and consolidation

Closed locally under the delegated December 1 ruling. Sections 0–10 preserve the original proposal, including its once-pending decisions. Section 11 contains the accepted compatibility ruling. The [close record](../004-milestone-close.md) records the exit evidence and review limits.

Close when the three issue contracts below have public evidence on the final candidate, the independent close review is dispositioned, and the issue-by-issue question sweep and delegated close ruling are recorded. Baseline is main at `48a67056` (v0.6.7 release preparation).

## 0. Binding rules

Apply the six project design rules in [.devtools/project.md](../../../../.devtools/project.md) and its project reference. Use validated data and the existing review and publication readers. Keep candidate search bounded, preserve ordered refusal behavior and use a single naming choice per equivalent entity group. Verify rendering through the public commands. A domain population census does not exercise these framework interfaces.

## 1. Scope, sources and obligations

| Source | Obligation | Phase and evidence |
|---|---|---|
| [#396, Asked for](https://github.com/vasiloglou/gnd-public/issues/396) | Show singleton reference/name evidence, plausible existing kinds and existing fact signatures with their readings under substitution. Preserve the host's decision. | MGC1, K1–K3 |
| [#397, Asked for](https://github.com/vasiloglou/gnd-public/issues/397) | Warn in validation and newly colliding previews. Rank exact groups ahead of loose candidates. | MGC1, F1–F2 |
| [#394, published readings](https://github.com/vasiloglou/gnd-public/issues/394) | Prevent another source's role-specific name from becoming the shared meaning by accident. Preserve the per-source definitions. | MGC2, N1–N3 |
| [EG close, acceptance and question sweep](../../extraction-and-growth-diagnostics/007-milestone-close.md) | Preserve EG2–EG4 advisory, legacy-reader and bounded-output contracts. The optional verbalization marker remains deferred. | MGC1 and final regression |
| [GF close](../../extraction-growth-feedback/008-milestone-close.md) and the unattended-growth guide | Preserve host access to shape and kind feedback, including its partial-result semantics. | MGC1, K2–K3 |
| [Cross-model close](../../cross-model-consolidation/014-milestone-close.md) and the cross-model inputs reference | Preserve nomination, source scope, destination approval and recovery checks. | MGC2, N2–N3 |

The issue authors report private paper runs. The acceptance fixtures use public models. No corpus-level reuse or accuracy threshold follows from those reports.

## 2. Proposed behavior

Retain the shipped advisory contracts for #396 and #397. For #394, propose a reviewer-supplied shared **display name** in publication choices, bound to the exact accepted entity group. Preserve its destination ID, source aliases, descriptions and individual identity decisions. A shared label is a semantic choice by the reviewer.

For a new preview with unequal effective entity names, require an explicit choice and explain which group needs one. Identically named entity groups keep their implicit label. Scalar equivalences retain their current behavior. The new name must survive the ordinary model and reading validation rules, including repeated or qualified roles. MGC2 must specify the exact versioned wire shape and migration examples before implementation.

## 3. Dependencies and artifact homes

[First phase spec](phase-MGC1-spec.md). MGC1 uses existing public cases and may finish as a verification record. MGC2 follows it in the execution order and owns the only proposed new product behavior. Its implementation homes are the choice reader and equivalence evidence in `src/gnd/evolve/publication.py`, the destination declaration in `src/gnd/evolve/publication_model.py`, and the existing rendering and receipt consumers. Use the evolve component index to find those consumers. Keep phase records and the final close record in this milestone directory.

## 4. Phases and criteria

| Phase | Criteria |
|---|---|
| MGC1 — Verify round feedback and exact duplicates | K1 distinguishes exact, modifier, singleton and insufficient evidence. K2 identifies existing kinds and exposes partial search. K3 returns existing fact IDs, mappings and readings, preserving preimage identity. F1 names distinct colliding IDs at validate and distinguishes new from historical collisions at preview. F2 gives exact groups higher rank than loose groups even with a large loose bucket. |
| MGC2 — Name shared entities at publication | N1 merged model and source-scoped published readings use the chosen name for both sources, in either input order. N2 original names, definitions, rows, roles, source scope and shared destination ID survive publication. N3 missing, malformed, stale or ambiguous choices cannot publish or reuse approval for different output. Existing same-name, scalar, source integrity and atomic recovery controls pass. |

## 5. Documentation and compatibility

MGC1 checks the shipped unattended-growth instructions for both preview flags and the host's response to an apparent instance. MGC2 owns the versioned choices example and migration instructions in `src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md`. Cover a previously valid version 2 unequal-name group and distinguish new preview from recovery of already approved, installed bytes. Check published reading templates, rendered model and source views separately from the original source rendering.

## 6. Risks and controls

A singleton may be a valid subtype. Test a negative control and an exhausted comparison budget. Distinct facts can legitimately read alike. Keep both fact IDs and ensure apply can succeed. Shared naming can change more than a displayed sentence if it leaks into identifier allocation or projection. Compare destination IDs, typed rows and audit links before and after the label change. Reject conflicting bindings through the current approval path.

## 7. Scope boundaries

The optional verbalization marker, synonym inference, automatic merging, issue #398, release operations and the reporter's 200-round replay are outside this milestone.

## 8. Execution and review

Review the plan and final close with the repository's maintained panel, with at least four valid independent opinions. Select the instrument before spending. Phase reviews follow the project's independent diff review protocol. Record artifact hashes and review dispositions before the delegated rulings. Use the selected light profile at its default high effort, with one bounded run per review subject and the project convergence rules. No implementation begins before the plan and applicable spec gates.

## 9. Verification

MGC1 uses the three pytest modules in its spec. MGC2 uses `uv run pytest -q tests/test_consolidation_publication.py --tb=short` plus directly affected consumer cases selected in its spec. Run the development feedback command `uv run python scripts/test_affected.py` and add regressions for indirect effects. Any implementation also runs the full named structure/inventory guard set and whole-repository Ruff in the project reference. Compare any failures with the same base before claiming a regression or a pass. At close rerun the combined focused gates, inspect two independent source renderings and a merged rendering, and retain the chosen label, source names, projected row identities and approval/recovery results. Update the component index with any changed component.

## 10. Decisions pending

1. Resolved by the owner on December 1. Use the maintained light panel for plan and close and Claude for phase reviews.
2. Proposed for #394: require an explicit shared name for unequal entity names in new previews, including migration from version 2. This changes previously successful previews. The alternative in the issue, source-local rendering, leaves the global model's shared name unresolved. Rule on this compatibility choice at the plan gate.
3. Preserve the EG close's optional marker deferral. Reopen it only on demonstrated demand. MGC1 should record any actual uncovered requirement before proposing a product change.

## 11. December 1 review dispositions and delegated decisions

The [panel report](plan-review-r1.md) applies to revision 1. The following amendments supersede the open choices above. The named milestone's auto delegation covers these decisions.

- **Compatibility and refusal order (decision 2).** Require an explicit reviewer label for unequal entity names in fresh previews, whether the old choices file used v2 or the new version omitted the label. Resolve the current accepted nomination and structural compatibility before the missing-name check. Compare the source declaration name (falling back to its local ID when absent) by exact string equality. Same-name entities and scalar groups keep their previous default. Keep each source description under its original name, and retain the existing summary-selection rule.
- **N4, installed recovery.** Recover an intact, installed v2 unequal-name destination using its recorded intent and receipt. Assert byte-for-byte inventory stability and refusal of a tampered tree. An interrupted unpublished v2 intent needing a new name requires a fresh preview and approval. Exercise this distinction at the public interface. The label changes presentation only. Compare audit aliases and rows across two choices. Exercise duplicate display names and the existing model validation rules for ambiguous bindings. Any affected duplicate-reading report remains advisory.
- **H1, EG preservation and host decision.** MGC1 owns positive apply with advice, historical previews, a legitimate singleton counterexample, partial discovery with exhausted budget, unchanged reading text on witnesses and host routing. At close repeat K1–K3, F1–F2 and H1. F2 uses the public 42-member loose group with a two-member exact group ranking first and the strict score assertion in the small fixture.
- **Phase boundaries.** MGC1 records verification without product changes when all controls pass. A failed or missing control requires a failing example, amended spec and affected implementation gates. Both paths require the independent phase review. MGC2's gate instrument is its concrete prose spec at `notes/phase-MGC2-spec.md`; hash and rule on it before coding.
- **Review and close.** The six fixed light seats are Claude, Codex, Qwen, Gemini, Kimi and GLM. Four valid opinions are required by this project. Below four, record evidence and hold the gate. An exhausted time or work budget cannot establish a pass. Include the H1 evidence and N2 audit comparison at close.

The plan review covered the prior bytes. This amendment records the resolutions of all four agreed and nine divergent findings. Independent opinions remain bound to the original reviewed digest.

## 12. Close reconciliation, December 1

The close panel identified the stale heading and pending-decision wording. Section 10 is historical and section 11 supersedes it. The prior status at plan review was:

> Draft, 2026-12-01. Plan review has not run as of this revision. The owner selected the light panel for plan and close and Claude for phase reviews. The owner delegated plan, phase and close rulings with `process-milestone model-growth-and-consolidation auto`.

The MGC1 record corrected the pre-existing coverage premise for subtype grades. MGC2 added exact name-collision disclosure and verified repeat publish of installed legacy approvals. Both changes were dispositioned within the issue scope. The close record resolves the remaining questions.
