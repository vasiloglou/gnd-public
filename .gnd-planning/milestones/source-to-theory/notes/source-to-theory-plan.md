# Single-document GND authoring

**Scope decision, 2026-11-29.** The owner selected one document per invocation and assigned cross-document growth to the existing skills. This revision and its [ST1 specification](phase-ST1-spec.md) are ready for the owner gate. [Previous proposal](source-to-theory-plan-before-scope.md) and [light-panel dispositions](review-dispositions.md) preserve the earlier plan and review history.

## 0. Goal

Produce a standalone, executable GND model, source-backed population and claim ledger from one complete document. Preserve the difference between an observation, an attributed finding and a conclusion a program actually derives. The author can begin without questions from the user.

## 1. Ownership

The authoring guide and its independent reviewer prompt live in src/gnd/skills/gnd-authoring. GND's existing validators, checker, renderers and ORM grammar own language behavior. An existing ontology plus a new document belongs to gnd-model-from-text's unattended growth workflow. gnd-model-evolve owns application of explicit model changes. Selection of either workflow is a separate user action.

## 2. Deliverable

1. The author works from the whole document and the language references. Map substantive claims, tables and qualifications to source locations and modeled statements or explicit gaps. Include the population and executable rules when warranted.
2. Validate and check the candidate, with source-backed rows and separate synthetic witnesses. For computed claims include a positive witness and a near miss or premise perturbation. Track findings, unchecked coverage and unrenderable material.
3. A fresh reader compares the original source with the full official schema and row verbalizations in both directions. Withhold the author's ledger and reasoning. Cite contradictions, unsupported statements, substantive omissions and unavailable evidence. Repair material discrepancies and review the new bytes.
4. After comparison, freeze the reviewed candidate and try compressing this document's program. Examine type hierarchy, ORM relations, identity, units and coverage. Record the rewrite and mapping or why the original is preferable. With a fixed renderer and tokenizer measure schema and row tokens separately. Check the same positive, negative and partial populations and independently compare the new verbalization with the document. Keep the reviewed original when a smaller rewrite loses meaning or changes observable checks.

## 3. Dependencies

ST1 supplies reproducible single-document examples. ST2 graduates prototype 8fa20db3 using the ST1 controls, packages the guide and records a walkthrough. The prior light panel reviewed a different draft. The OMoE-LoRA single-document experiment provides development evidence for this contract. It recovered 64/64 keyed claims and 241/241 cells and exercised 21 computed heads. Only the compatible rewrite preserved separate coverage checks while saving 993 full-verbalization tokens. This is one development case.

## 4. Phases

| Phase | Acceptance evidence |
|---|---|
| ST1 | See the [single-document fixture spec](phase-ST1-spec.md). Reproduce positive and near-miss derivations, exit-zero obligation warnings, scoped measurement rows, a source-inconsistent but check-valid candidate, omitted content and incomplete renderings. Exercise safe and unsafe compression. |
| ST2 | Package and install the skill, verify resource discovery and sibling routing, and run an uncued fresh-author and fresh-reader walkthrough. Use independently sealed synthetic source variants, two fresh reviewer trials per variant, with the same contradiction, unsupported-strengthening, omission, abstention and faithful-control checks as the earlier ST2 proposal. Verify safe and unsafe compression and preserve hashes and reproducible sanitized evidence. |
| ST3 (retired from proposed scope) | The paired conference replay compared authoring against incremental ontology growth. No enrollment, paid replay, or transfer-performance claim is needed to deliver this skill. |

## 5. Compatibility

Keep the public CLI, GND language and sibling workflows compatible. The authoring workflow works on a single document with a fresh model. Changes to its reviewer evaluate the complete document and the complete candidate.

## 6. Verification risks

Check formal behavior and source fidelity independently. Keep paper conclusions separate from synthetic proof inputs. Preserve the passage's cohort, direction, bounds and units. Count root errors and affected statements separately. Missing or redacted material leaves the relevant review incomplete.

## 7. Scope boundaries

Cross-document search, replay, retry, merging and ontology evolution remain with the existing workflows. The two-paper experiment informs that boundary. A new theorem prover, runtime changes and release publishing are separate work.

## 8. Review and closure

Use the project phase protocol with auto=false. Record plan/spec rulings, independent phase diff reviews, affected checks and the independent close review. A prior panel opinion is bound to its reviewed bytes. The experimental results and prototype PR do not establish that the phase gates have passed.

## 9. Exit checks

ST1 uses its specified GND commands and control expectations. ST2 verifies packaged files, clean install, reviewer performance on the frozen fixtures, source regrade, derivation and partial-coverage preservation, and measured compression or documented retention. Report the existing gnd-consolidate baseline failure separately if reproduced. At close record each phase, exact evidence and remaining limitations.

## 10. Decisions and readiness

**Milestone close, 2026-11-30.** ST1 and ST2 have completed their approved scope. The [close record](../007-milestone-close.md) records the independent reviews, reproduced repairs, owner decision and residuals. The paragraph below preserves the original gate-time status.

The single-document boundary is settled. ST1 awaits the owner's ruling on this concrete plan and spec. ST2 follows the ST1 record and its own spec gate. The earlier 12-document pilot and its provider, spend and split decisions retire with ST3. No phase or close acceptance is recorded yet.
