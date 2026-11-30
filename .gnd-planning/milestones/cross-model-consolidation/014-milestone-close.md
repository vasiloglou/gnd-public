---
milestone: cross-model-consolidation
station: milestone-close
scope: milestone-close
skill: n/a -- repository development
date: '2026-11-30'
gates:
- command: gnd review panel (exact launcher, named artifacts and limits in 013-panel.md)
  exit: 0
  output: Four complete and schema-valid responses from six attempted seats.
- command: gnd review finalize (exact paths in 013-panel.md)
  exit: 0
  output: Three agreed groups, ten individual findings, thirteen cited actions.
- command: gnd check DEST/model.orm.json DEST/population.json --format json
  exit: 0
  output: Each of four routes had 1 pass and zero failed, unchecked, warning or vacuous verdicts.
- command: gnd validate DEST/model.orm.json --require-documents --document A.txt --document B.txt
  exit: 0
  output: All four original destinations validated.
- command: python -m pytest -q 'tests/test_consolidation_nominations.py::test_invalid_file_refuses_without_changes[value]' tests/test_consolidation_loop.py::test_merge_reference_value_types tests/test_cross_model_consolidation.py::test_root_to_seed_leave_and_reviewed_successor tests/test_consolidation_publication.py::test_recover_only_exact_atomic_publication --tb=short
  exit: 0
  output: 11 passed in 3.51s
evidence:
- path: .gnd-planning/milestones/cross-model-consolidation/008-phase-CC1.md
  sha256: 28965eaf6fe77ded5620f2f26fc37b6364c072f88bbbef68a08906ee75b8398c
- path: .gnd-planning/milestones/cross-model-consolidation/010-phase-CC2.md
  sha256: eed09f84d90c75969a489667d63f15a44bfdee297e69df5be00ccdb088484894
- path: .gnd-planning/milestones/cross-model-consolidation/012-phase-CC3.md
  sha256: 78e04275edaccb66656fb08a7c51f4a6af1f31db58365e6517f0b3ba101dfe92
- path: .gnd-planning/milestones/cross-model-consolidation/013-panel.md
  sha256: 7b5f4003129297d84bee0d3c0c4e20202de27d148586212dbed87dc93ca845cc
- path: .gnd-planning/milestones/cross-model-consolidation/notes/cross-model-consolidation-plan.md
  sha256: b1562121c957d7982c0353724f5dff696204ed3dce067fa22c3c2a56a5eb4ce0
- path: .gnd-planning/milestones/cross-model-consolidation/notes/close-results.md
  sha256: 256e37d80789f2f61f8710181da8535a52612436ae1f145d476ac4e4e92565b2
- path: .gnd-planning/milestones/cross-model-consolidation/notes/close-delta.md
  sha256: f2746f34e885bc28c26eee851b867dfbc7820fe9fbbb3b81ad55d145f5f93114
- path: .gnd-planning/milestones/cross-model-consolidation/notes/close-panel-disposition.md
  sha256: 2b1c60f3323c339c5e322f66cf9d47e8740497084e78a6fb836c6a55888cf1bb
- path: .gnd-planning/milestones/cross-model-consolidation/evidence/close-controls/post-panel-checks.json
  sha256: 98241a7a6f826c98f78ebea3ec71c45242c99a78ed278d9121687e9431f43b5f
- path: .gnd-planning/milestones/cross-model-consolidation/evidence/close-controls/blind-results.json
  sha256: 50fbb8502e1f8a70e42d35434cd2cad0f74d1fe4a1d0eea28c25e253949b76f9
- path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC3/verification.json
  sha256: e24b149c77145cb0e1ed456258b2bb760720d77367ad1b3388039565f45a2a5e
---

# Cross-model consolidation milestone close

**Delegated ruling on November 30, 2026.** The three planned phases are accepted on the topic branch for the fixture-scoped discovery, publication and recovery claims below. The product implementation is `24926b11`, GND 0.6.0. The panel reviewed the plan, results and delta at `67ca0834`; the supplemental checks and this ruling followed it. The substantive Fable diff review, its bounded repair check, four valid advisory panel responses, and the final ruling are separate decisions. [CC1](008-phase-CC1.md) · [CC2](010-phase-CC2.md) · [CC3](012-phase-CC3.md) · [Panel](013-panel.md) · [Disposition, individual concerns and reproduction](notes/close-panel-disposition.md).

| Issue | Ruling |
| --- | --- |
| #365 | Accept multi-file and lossless-union publication and recovery. All four original routes recover seven observations from the same model and population bytes. They return zero witnesses for zero-shot Recall on Bench2. The unsupported B memberships preclude a full prose-fidelity claim for the original fixture. Accept prose fidelity for the separately frozen measurement case with its five actual decisions, seven observations and nine directly cited memberships. |
| #372 | Accept evidence-guided discovery on the named positive and negative controls. Both original document trials exclude the edition and key types. The additional fresh vocabulary passed both blind trials on the CC2 instruction bytes, with all three required pairs and zero false equivalences. Recall on the reporter’s complete corpus remains unmeasured. |

## Verified publications

The original ORM model SHA-256 is `60f219a05d2bdd06fd600c613df6fb8e7232f5fa50442418c80d712ada756334` on all four routes. Its population SHA-256 is `6cc1bb24d993dd0fa0d0d06cb425bc4127d3c56526bc5a42022316a10f50d199`. The mapped finder charged 755 items and 19 pairs for each route. The archived approvals and receipts stay route-specific. The tests replay fresh publications through the current ledger, and pin the verified outputs to the historical blind artifacts. [Route receipts](evidence/CC3/route-evidence.json) · [Checked outputs and budgets](evidence/close-controls/post-panel-checks.json).

## Question sweep and residuals

The owner retained the original fixture findings and commissioned separate corrected trials. The measurement texts provide neither an exhaustive benchmark catalogue nor a subtype-disjointness rule. Corpus-wide recall, a normalized comparison of the full proposal wrapper, unverifiable private staging residues and conservative refusal of unrepresentable source scopes have the limits stated in the phase ruling. The two rule-verbalization corpus failures reproduce on the starting commit and are carried to that component’s maintainer. The earlier global question register assigns its four transfers to their existing owners. The case results resolve the CC2 question about publication with recoverable source-specific constraints on the named fixtures. [Source-text limits](notes/source-text-limits.md) · [Phase verification](evidence/CC3/verification.json) · [Transferred questions](../../open-questions.md).

The first museum corpus was reused across CC1 and CC2. Its two passes count as cross-file replays only. The new two-session control addresses the fresh-vocabulary requirement. The panel’s three revise opinions and one approval remain on the original reviewed bytes. The verification supplements implement their evidence requests. This ruling covers the topic branch. A pull request and the owner’s merge decision govern integration.
