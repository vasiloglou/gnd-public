---
milestone: source-to-theory
station: phase-ST1
scope: phase-ST1
skill: n/a -- repository development
date: 2026-11-29
gates:
  - command: uv run --no-sync pytest -q tests/test_source_to_theory_examples.py
    exit: 0
  - command: uv run --no-sync pytest -q tests/test_source_to_theory_examples.py tests/test_rule_verbalization.py --tb=short
    exit: 1
  - command: uv run --no-sync pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 1
  - command: uv run --no-sync ruff check
    exit: 1
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
  reason: synthetic data and tests only
evidence:
  - path: .gnd-planning/milestones/source-to-theory/001-plan-gate.md
    sha256: b25764562ac34ed8da98135f555aea0cd9930e470469a5568f4429cfa5b59283
  - path: .gnd-planning/milestones/source-to-theory/notes/phase-ST1-spec.md
    sha256: 70e6b0570219f89b368b9f586914f32e2a73cef0c08f20aaeb1b23ea8ab5e808
  - path: .gnd-planning/milestones/source-to-theory/grading/manifest.json
    sha256: 89f6c14f41dc2fd0b3ab6c2fb2bd9bc035e060d6f8b99a67afbdacd3d121d019
  - path: .gnd-planning/milestones/source-to-theory/grading/tokens.json
    sha256: b0854d170efe3c3bb9a6ce987efab36226e0683145926eda0a5b6574e954fffa
  - path: tests/test_source_to_theory_examples.py
    sha256: ccfb85acacc6a9353dfcba4a6431f5ba7c36e528583fb9bbeae28466a84bc0e8
  - path: .gnd-planning/milestones/source-to-theory/notes/reviews/phase-ST1-r2/review.md
    sha256: c61abf75209d866d4cf3e8c3bb64d5450b3c9494bed784d1a127db0e145614e4
  - path: .gnd-planning/milestones/source-to-theory/notes/reviews/phase-ST1-r2/FINDINGS.md
    sha256: f3ad8d588c970aaadf434ec4e518325cafc083ca6f890ac79ed68c4138973f64
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/base-guard-selection.txt
    sha256: 094282ddf4b1cc860f042af61b66f9913c71e173b83aeb97ef875337dbc76469
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/base-lint.txt
    sha256: e4914c5b7b8b4500d59f70060323070ab2ab2ec4eca5593a2ba426e4187885ba
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/base-rule-selection.txt
    sha256: 3b211bf6acc61537e254aac6cca82a9ffe35255872432d809258051cb2efd035
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/checkout-guards.txt
    sha256: 7975904beb379c66ad6de0142999de889ed68bc275be37ecc08e6c832db93675
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/direct.txt
    sha256: df50fd5a7c3453c6673f5a7e1288e7912a613a53e0542a011b99e7b21c6946aa
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/focused.txt
    sha256: ed66fd26fc1c4b90140c9634f2da4b22b9bb23483a835c505e40d9369c1530db
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/guards.txt
    sha256: b43d130a3151b41a51544bb0693fa41d04ac3accfe7698470b1064b86f817fc0
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/lint.txt
    sha256: e4914c5b7b8b4500d59f70060323070ab2ab2ec4eca5593a2ba426e4187885ba
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/reproduction.txt
    sha256: 47b67f4d7baf93b21a2df0b5266b19bd9494dd68a00db04d3f13a63423f4748b
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/review-status.txt
    sha256: fccfcf3d255083d109a2c20c79c969624aeef87ab7d7f7c560986cf6b8b3ca7e
  - path: .gnd-planning/milestones/source-to-theory/notes/st1-evidence/renderings.json
    sha256: abc00fd14b5f2b82707355a9569739e569fd22591008ac817d5c74258cf4c983
---

# ST1 single-document examples

The 35 direct tests passed for all four development cases. The selected consumer, inventory and lint commands exited 1 on the accepted inherited failures. The approved plan and ST1 spec are bound in [the gate record](001-plan-gate.md).

## Deliverables

The [reader guide](corpus/README.md) reproduces author and reviewer staging. The [key](grading/key.json) keeps evidence and known perturbations outside the staged model inputs. The fixture manifest covers the sources, models, populations, comparison receipt and exact language references. Fourteen model/population render pairs are fingerprinted in notes/st1-evidence/renderings.json. Source documents were written for this phase. The program and data are synthetic, developable examples. The final fixture YAML occupies 963 lines and the focused test module 296 lines. The estimate of 180–350 fixture lines and 60–110 test lines was low because the corpus includes loadable alternate schemas and negative review regressions.

| Case | Measured result |
|---|---|
| A | Disjunctive and factored scheduling yield three distinct subjects, including the overlap once. A rostered poster without an invitation fails. The tested supertype venue rewrite saves 97 schema tokens (1,359 to 1,262) with 504 row tokens in both arms. Lifting the invitation duty to all rostered submissions is smaller still and fails on three bindings. |
| B | The night-shift breach triggers a proposed deontic warning naming Moss at exit 0. The lamp row is absent after checking. The outsider refutes the converse. The broader duty is unsupported. |
| C | The row oracle binds North, the strict threshold 15 and visits, separately from the exact South result. The third line has no cohort. Pooling measurements into one exact count contradicts North while remaining check-valid. Keep the separated representation. |
| D | The inconsistent population passes checking. Its unsupported withdrawal premise affects two rendered rows and loses one dated event. True redactions are unassessable. Both renderer failures yield incomplete packets. |

## Gate output (verbatim)

Full diagnostics are in [the evidence directory](notes/st1-evidence/). Tests ran in the project development environment with GND 0.6.0. UV_PROJECT_ENVIRONMENT pointed at the existing phase environment. The final combined and guard commands ran on the isolated ST1 files, with that checkout on PYTHONPATH. The local working copy also has an unrelated untracked conference paper whose markdown trips the scaffold link scanner. The isolated check passes that node.

    35 passed in 24.29s
    2 failed, 91 passed in 114.04s (0:01:54)
    2 failed, 872 passed, 2 deselected in 202.60s (0:03:22)
    Found 6 errors.

The two observed_region verbalization failures, two growth_rows dynamic-inventory failures and six growth_rows test lint diagnostics reproduced on the approved base 5bc9e014. The owner ruled “Accept inherited failures for ST1,” conditional on passing direct controls and addressing the diff review. No product files changed.

## Independent review and refactoring

One Claude Code (Opus) review, isolated from conference data. The first helper invocation failed before reading a prompt. A stdin transport retried the same authorized review. The successful review requested changes. All eight findings reproduced on the original implementation and have [recorded dispositions](notes/reviews/phase-ST1-r2/FINDINGS.md). Repairs are in dde8437e; 7f273f89 exercises real renderer failures. The reviewer saw the pre-repair diff. The repaired bytes were verified by regression tests and received no second independent opinion.

Refactoring replaced string-based redaction guesses with GND’s effective-role policy and replaced lossy sentence indexing with exact population comparisons and official row locators. Runtime validation, checking and rendering use the public GND commands.

## Boundary and open questions

The fixed comparison receipt and keys are development controls. They establish pipeline behavior on these fixtures. They do not measure a fresh author or reviewer. The supertype rewrite is verified on the documented populations and perturbations; arbitrary future populations are outside this claim. ST2 owns independently sealed reviewer trials, packaged-skill graduation and its own owner gate. The pre-existing gate failures retain their existing product ownership. ST1 added no cross-document growth path.


# ST2 single-document authoring · open

The owner authorized the [ST2 specification](notes/phase-ST2-spec.md) and its bounded experiment in the [phase gate](003-phase-ST2-gate.md). This attempt used 18 of 20 account-backed sessions and launched the separately authorized Claude Code review. T5 remains unmet.

| Criterion | Result of the frozen attempt |
|---|---|
| T1 · Installed product | Fresh wheel install, discovery, doctor, resource checks and official renderings passed. |
| T2 · Walkthrough | The independent grader recovered all four keyed passages. The rule derived Juniper’s eligibility. Removing a necessary premise invalidated that conclusion. |
| T3 · Host controls | All 35 fixture checks passed. Packet audit and reconstruction evidence are archived. |
| T4 · Independent review | Ten of ten trials met their specified criterion. Both faithful trials had zero false contradictions. All ten produced additional flags. The grader accepted the accurate control and rejected both faulty controls. |
| T5 · Compression | Shorter readings saved 16 tokens in the walkthrough. The separate structural rewrite saved 97 schema tokens and matched the tested answers. Two source readers found unsupported membership claims and missing source information. The structural rewrite has no favorable source comparison. |
| T6 · Regression | The focused gate, structure gate, invocation guard and lint reproduce the clean-base failure set. The owner accepted these inherited exceptions for ST2. |

[Walkthrough and reproduction instructions](st2/README.md) · [Blind trial grades](st2/trial-grades.json) · [Verification outputs](st2/verification/) · [Synthetic evidence](st2/synthetic-evidence.zip)

The evidence archive has SHA-256 `6bce475ce047ea81cd580fb6a3a2dffb3b1fa9fc2cd6c461300677f3a0a1b214`. The trial grades have SHA-256 `458e51d9ba31871550c40155dfb1663c96bf933d32e70f2a166b5f86cd9f0a98`.

The five inherited test failures cover two rule renderings, two growth-row inventory checks and one consolidation invocation guard. The six inherited lint findings are in tests/test_growth_rows.py. T5 requires a separate disposition. A further acceptance attempt would first need an accurately grounded baseline, then a new source comparison before attempting and independently reviewing its structural rewrite.

## Independent review and owner ruling

The owner directed “Record ST2 as open” with no further model trials in this run. Claude Code requested changes after verifying the stored grades and walkthrough renderings. T2 demonstrates an author who received extra setup guidance. T3 demonstrates the fixture checks, while the live reader host still accepts stale or empty renderings. The grader controls provide limited evidence about rejecting wrong categories. These gaps remain open alongside T5. The [review findings and dispositions](notes/reviews/phase-ST2-r1/FINDINGS.md) identify all six follow-ups.


# ST2 review repairs and structural replay

The owner requested repairs to the six ST2 findings, source-grounded roster corrections and a fresh structural replay. Subsequent rulings authorized an uncued author, blinded grader, one additional baseline reader and final independent readers on both corrected models. The original open record and the frozen trial scores remain tied to their original bytes.

The [repair evidence](st2/repair/README.md) traces the model versions, findings and concrete counterexamples. Commit fbc276e7 repairs the reader host and authoring guide and records the initial baseline. The installed guide produced a document-bound, checked model from an uncued author. The grader classified all ten balanced controls correctly.

## Refactoring review

The single case-directory input replaces a free-form mapping of attachment paths. Staging owns validation, checking, rendering and digest binding. Dispatch only sees the three verified reader inputs. Both source models share the same proof rules and constraints. The structural rewrite consolidates the two venue predicates on the existing supertype and preserves the separate visible subtype rows.

## Verification

The [focused run](st2/repair/focused.txt) passed 102 tests. The [combined regression run](st2/repair/regression-summary.txt) reproduced the five inherited failures, with 1,255 passing and two deselected. Full lint reproduced the six accepted inherited findings. The new runner, probe scripts and host regression tests passed focused lint. No new live sealed acceptance set was opened or scored. The new comparisons concern the single synthetic roster and the new grader controls concern the five existing variants.

The final executable comparison checks 24 population rows, two nonempty derived predicates, 18 matched probes, the 16 claimed/unclaimed combinations in the scheduling truth table, and both branches of the new-poster counterexample. Strict checking retains one legitimate vacuous roster obligation in the source population. The hypothetical populations exercise that obligation. Both schemas retain the same technical choices for identifiers and storage.

## Result

Both final independent readers supported all 24 rows and reported no source contradiction or substantive omission. They verified the two directions of scheduling and the roster condition. Structural compression saved 97 tokens out of 3,922 (2.5%). The named results and all paired checker probes survived. Both readers found a shared source-attribution issue with the mandatory poster identity assertion. Its enforcement serves the representation, while the quoted passage establishes the invitation obligation. Record the structural result as preservation with this qualification. ST2 remains open for an unqualified source comparison. The historical findings, earlier rejected pair and reviewed final bytes are all retained.


# ST2 closed · single-document GND authoring

The owner authorized closure if fresh readers verified that the roster claims and derivations survived the poster identity attribution correction. Both final models passed that gate. Use the [final compact model](st2/final/compact/model.json) and its [population](st2/final/compact/population.json) for the retained example. The [final baseline](st2/final/baseline/model.json) is the comparison arm.

## Change and evidence

Only the mandatory identity constraint's attribution, status and rationale changed in either model. It now identifies mandatory membership as a proposed encoding rule chosen by the model author and carries no source quotation. The separate invitation constraint still cites the document. The mandatory rule retains hard enforcement. GND emits its expected modality-policy warning because a proposed inference ordinarily defaults to advisory enforcement. The rationale records why a missing membership row makes this encoding invalid.

Two independent fresh sessions compared the four-line source with the complete official schema and row renderings. Both supported all 24 rows, both directions of scheduling and the roster-scoped invitation obligation. Neither found a contradiction or substantive source omission. Both recognized that the document leaves storage types and technical membership representation to the author. The compact reader also questioned the explicit provenance attached to the universal formulations of the exclusive-status constraints. Those constraints implement the meaning of “only” for the named statuses. The reviewer supported the resulting claims and deductions. This is a qualification on those metadata labels, not evidence of a changed conclusion. [Baseline report](st2/final/baseline/review/response.txt) · [Compact report](st2/final/compact/review/response.txt)

| Gate | Final result |
|---|---|
| Model and population | Each validated. Each source check had 11 passes and one vacuous obligation. The text names no roster members. |
| Material claims | The rendered population in each arm was byte-identical to its reviewed predecessor. Elm, Iris and Yew are scheduled. Ash and Rue are known to be unscheduled. |
| Executable proofs | All 18 source and counterfactual probes and all 16 scheduling truth-table verdicts matched the prior results in each arm. |
| Poster identity enforcement | A new rostered poster lacking its identity row fails. Adding that row exposes the missing-invitation warning as expected. |
| Compression | Full schema tokens fell from 3,462 to 3,365. Row tokens were 581 in both arms. Total saving was 97 of 4,043 tokens (2.4%). |
| Host regression | The source-to-theory fixture and live reader host suites passed all 43 tests. The preceding phase regression record covers the five inherited test failures and six inherited lint findings accepted by the owner. |

The final directories contain the exact reader packets and receipts, input digests, official renderings, checker results and probe outputs. The [previous record](005-phase-ST2-repair.md) preserves the rejected versions, six repaired review findings, uncued author test, grader calibration and wider regression run. The [first ST2 record](004-phase-ST2.md) preserves the sealed trial scores.

## Refactoring review and scope

No refactor was needed for this correction. The existing provenance vocabulary expresses the modeling decision, and the existing checker exercises its enforcement. Closure covers ST2 of the single-document authoring milestone.
