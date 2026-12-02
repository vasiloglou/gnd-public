---
milestone: model-growth-and-consolidation
scope: milestone-close
date: 2026-12-01
skill: dvt-milestone:process-milestone
gate:
  command: delegated approval (auto=true) following combined verification and light panel
  exit: n/a
---

# Local milestone close

Both phases are accepted on product candidate 5f897627. [MGC1](002-phase-MGC1.md) verifies the shipped diagnostics. [MGC2](003-phase-MGC2.md) implements the new publication contract. The combined gate exited 0 with **1273 passed, 2 deselected in 285.09s (0:04:45)**. Its expanded command and baseline lint comparison are in the MGC2 record. The 14 inherited Ruff diagnostics remain with the external workflow maintainers. [PR #407](https://github.com/vasiloglou/gnd-public/pull/407) carries the integration change.

## Review and delegated ruling

The owner authorized auto for this milestone and selected the maintained light panel for plan and close and Claude for phase reviews. The plan and close panel commands used high effort for Claude and Codex, with 600-second seat and 900-second shared limits. Other seats have no per-run effort setting. Vendor CLI effects are not sandboxed by GND. The launcher and both finalizers exited 0. Plan review had five valid seats, with Kimi nonzero. Close review had four complete valid responses from Claude, Codex, Qwen and GLM. Gemini returned malformed output; Kimi exited nonzero. Codex approved; the other three asked for revisions. The close bar is four opinions. Five of Qwen's eight concerns were unanchored by the quote verifier. They were checked separately below. The [finalized report](notes/close-review.md) accounts for all 14 concerns under two agreed groups and nine divergent views.

The panel was offered the files at b714721a. [Request](evidence/close-review/request.json), [synthesis](evidence/close-review/synthesis.json), and [phase results](notes/close-results.md) preserve that boundary. The close ruling accepts the measured controls, inventory-only successor and the post-panel evidence below. The plan status amendment and this record carry the delegated ruling; the panel opinions apply to their original bytes.

## Concern dispositions and issue-by-issue sweep

- **#394, N2 identity audit and merged view.** Two fresh publications on b714721a (identical production bytes to 5f897627) used the same accepted group and distinct exact approvals, one for Language Model and one for Language System. Both merged renderings were inspected. Each rendered its selected label. Target ID, member aliases, typed fact rows and four audit files matched exactly; the [retained comparison values](evidence/close-review/two-label-audit.json) give all IDs and SHA-256s. The separate public test verifies the original and published source views in both root orders. A conflicting display label can still be approved; its affected target IDs are disclosed in effects. Reusing an approval after changing the label refuses.
- **#394, N4 cross-version evidence.** On b714721a the actual prior v2 installation recovered unchanged (26 files); a modified rendering refused. An absent destination with a v2 durable intent freshly produced by c22b795c refused legacy recovery. Migrating the choice required a fresh preview, exact approval and explicit publish. Earlier on the same production bytes, idempotent publish of the intact v2 installation returned its original receipt. This resolves the final-byte attribution question.
- **#394, declaration-name fallback, migration and component ownership.** A direct Destination control on admitted source models without entity names used the common local ID as the shared name. Changing the other member's effective name caused the missing-display-name refusal. The [publication guide](../../../src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md) describes the v3 example, v2 migration and recovery. The evolve.consolidation component entry and its generated module index changed with the implementation. The strict index check passed.
- **#396, exhausted budget and host routing.** A bounded CulturalDataset/Dataset control spent 27 units (26 declarations, one binding). It returned incomplete evidence, zero alternatives and no substitutions. The three supplemental controls for this report (two publications, budget, name fallback) passed in 14.14 seconds. The public suite also checks deterministic prefixes and witness text. The guide routes the partial kind report to the host and contrasts instance and legitimate subtype evidence. The reporter independently confirmed the v0.6.6 behavior on their data.
- **#397.** Text and JSON validation, new-collision detection at preview, positive apply and strict exact ranking all passed. The two-member exact group stays ahead of the 42-member loose group. The optional verbalization marker remains with the diagnostics maintainers pending demand.
- **Independent review coverage and document status.** The last MGC2 Claude round covered product commit 7030ef83 and approved both repairs. The later 5f897627 successor registered one existing runtime lookup in the test inventory; it changed no production bytes. The independent review requirement is discharged for the product diff. The inventory addition passed its exact structural check, its 119-test dedicated replay and the 1,273-test combined gate. The amended plan heading and its section 12 resolve its stale status and preserve historical wording. The MGC1 table's editorial correction remains unreviewed independently.

The remaining hardening decisions are explicit. The collision warning compares exact names. Unicode canonical equivalence and visual confusables are a potential separate publication policy. Broader portable historic replay fixtures belong to the publication maintainers. Original spelling is retained. No private-corpus performance claim or release decision is made.

## Artifact SHA-256s

- notes/model-growth-and-consolidation-plan.md — `1c9337c4c1c17b031f9d4bbfcbeb1a28c311f4114ad1cfe4bec8709d26a5fe9a`
- 001-plan-gate.md — `a84fec81eac988bbb75f7dfe64a1eeb4d4a01608dea6fe6b55ff56a5801c42c3`
- 002-phase-MGC1.md — `2ea331201deeab5c5e8d6743d289f26cbe965e5dabaa48db562c07b378c0e839`
- 003-phase-MGC2.md — `e8dde5dc21d1fb123b3d0e512b507eb7275fae481a546a33098c06f07f09ab0a`
- notes/close-results.md — `91fb26c923cc23fb86e4ac5c94a8d9ff96196093ee0851397c80f775b176dc37`
- notes/close-delta.md — `0b97bd6a0ca855e2349406a127b56f5b238247fe7bbaefce43084454510503ac`
- evidence/close-review/panel-run/run.json — `eda9eab3461f56ded221e8c89b588d2f15a817c0dc619db0e17753579f37ea7f`
- notes/close-review.md — `282d770c08aa37e239c1b2e45f8f41b09b0a7f51780cbfce2a311387c95a07aa`
- evidence/close-review/two-label-audit.json — `d22da7c376cbb3f3ccfb7558994fd383e9a3417cef68b510d0df5782bf32bc65`
