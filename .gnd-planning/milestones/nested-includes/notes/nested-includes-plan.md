# Nested model includes for layered vocabularies

Draft r2 · 2026-12-03 · baseline `d53a80f1`. The full panel reviewed r1 at `dd2a074e`, SHA-256 `651fd98abb9e63510cb0eb838db2197746fed4ca6febf2de6161e0fa278d9ae3`. Five seats succeeded. Four requested revisions and Codex approved. The revisions below are planning proposals. R2 awaits owner disposition and carries no independent review opinion.

A paper model should be able to include its cluster, which includes its research area, which includes a general vocabulary. Each author writes only the declarations their layer owns. Completion requires a working four-layer example, authenticated pins through the entire chain, diagnostic and replay evidence identifying the declaring layer, and a demonstrated outcome for every existing include route.

## 0. Binding design rules

Use the existing suffix-sensitive model parser, bounded descriptor-relative reader, shared composition and origin walk. Apply budgets before expensive operations and bound total work across the graph. Pin refusal precedence with mixed-fault tests. Maintain one normative format reference. Measure identity and artifact compatibility against existing bytes. Every phase follows the standing rules in the project's process-phase reference, including totality over arbitrary JSON and time-bound tests for new input-dependent work.

## 1. Scope, sources and authority

| Obligation and source | Evidence or proposal | Owner and gate |
|---|---|---|
| [Issue 416](https://github.com/vasiloglou/gnd-public/issues/416), request 1 and questions | Requested nested, digest-pinned reuse. A planning probe at `d53a80f1` reproduced the addendum using the MC1 direct-include fixture. The direct root loaded and `gnd flatten` exited 0. As an include, the emitted v5 file refused `include:forbidden-section: rejected_proposals`. Removing only that empty section and re-pinning exposed `include:invalid-included-model: version`. | NI1 reproduces the baseline. NI2 resolves the example. NI4 publishes the supported workflow. |
| Model composition close, `.gnd-planning/milestones/model-composition/033-milestone-close.md`, boundaries | Historical closure explicitly excluded nesting. The format reference, “Model includes (version 5)”, defines the one-level behavior. | NI1 captures it. NI2 preserves it for existing documents. |
| Same format reference, “Unattended source” and “Extraction flattening record” | An unattended root may import eligible vocabulary. Imported declarations can receive different provenance treatment from owned ones. | NI2 checks the source at each depth. NI3 checks provenance on replay. |
| Include-root-routes close, `.gnd-planning/milestones/include-root-routes/005-milestone-close.md`, outcomes and residuals | Direct-root routes already bind pins. Flat-file references depend on the authored root's location. The assertion example was carried to LH3. | NI3 covers current routes. NI4 documents reference placement. LH3 retains its original assignment. |
| Project workflow, `.devtools/project.md` and its project reference | Focused verification, structural guards, lint, independent review and owner gates apply. | Every phase and close, §§8–9. |

This is framework work. A domain model's experiment-claim census cannot exercise file loading, digest verification or evidence replay. The framework's public entry points and their tests provide the baseline.

## 2. Proposed contract

### Admission and migration

Propose version 6 as an opt-in after NI1 checks every version reader. Choose admission by both the declaring and imported versions.

| Declaring model | Imported model | Proposed behavior |
|---|---|---|
| v5 | Any version | Preserve existing v5 admission, refusal order and wire identities. |
| v6 | v1–4 vocabulary | Apply the existing standalone vocabulary checks. |
| v6 | v5 authored direct-include layer | Resolve the layer under its original v5 rules, including its v1–4 child limit. Apply the imported-layer restrictions below. A paper can thus reuse an existing eligible v5 layer at its current pin. |
| v6 | Standalone v5 or v6 vocabulary | Admit if standalone-valid and eligible under the imported-layer checks. |
| v6 | v6 layer with includes | Resolve its children recursively and validate that subtree independently. |

At every imported node refuse an explicit `source.mode: unattended` or the presence of operations, reference populations or rejected proposals, even if empty, with `include:forbidden-section`. Preserve existing structural and provenance requirements for all other source modes. Allow owned fact-type constraint attachments on include-bearing layers. An unattended outer root can import eligible layers. Reclassifying unattended work as reviewed requires an owner decision on the review process. NI2 tests both the valid root and a forbidden grandchild.

The current flatten output shown in §1 contains a forbidden section and stays ineligible. NI4 demonstrates including the authored model with its pins and reports the exact rejection for the emitted file. Treat source metadata and section contents as authoritative. Stripping fields from a projection is outside the supported migration procedure. To make a v5 paper consume a nested dependency, publish a separate v6 revision, validate it and re-pin its callers. Re-versioning changes the authenticated root bytes. Retain the old root, pins and records to verify old receipts.

### Resolution and composition

Each declaration retains its id, path and raw-byte SHA-256. Require unique include ids within each declaring file. Reuse at different depths or under different parents is legal. Declaration ids in the composed model retain the existing global namespace and collision refusal. An inherited concept is referenced by id wherever used. NI2 tests a legitimate reference, duplicate declaration, duplicate sibling include id and punctuation in include ids.

Confine each path beneath its declaring directory under the trusted root using the existing bounded reader. Two paper files in the same directory may point at one physical vocabulary subtree. Papers in disjoint directory trees need a copy beneath each root under the existing confinement rule. NI4 exercises both layouts and compares pins.

For v6, visit sibling sets breadth-first in authored order. Within each set validate declarations and paths, enforce depth and visit limits, open confined regular files, enforce per-file and cumulative read budgets, verify every sibling pin, then parse and check admission before expanding the next set. A stale pin wins over malformed bytes or a cycle on that edge. Size wins over a stale pin. After authentication compare normalized root-relative paths against the active ancestry and previously visited paths. An ancestor repeat refuses as a cycle, a repeat elsewhere as a shared dependency. For live input reject hard-linked aliases of an already seen file using identity from the opened descriptor. Distinct regular files with identical bytes at distinct paths are separate inputs subject to declaration collision rules. NI2 pins mixed-depth, mixed-sibling and alias outcomes. Retain existing v5 ordering inside v5 inputs.

After discovery, compose each node once from its validated child views. Emit the layer's own declarations followed by its child subtrees in authored order. After its targets exist, append that layer's attachments in authored order. Where three layers attach to one inherited fact, the fact's original constraints come first, then attachments from the nearest declaring layer outward. Keep the authored coordinate of each attachment. Each subtree must validate without declarations supplied by a sibling or ancestor.

Proposed bounds are eight edges per path, eight outgoing edges per file, 64 visited edges per root, 10 MiB per included file and 32 MiB of cumulative included bytes. All limits apply together. A tree with eight children each having eight children uses 72 edges and exceeds the total. NI1 measures headroom on the four-layer example and a wide workload. NI2 tests each exact limit and its first excess independently, counts subtree validations, and times the deepest legal case with a large leaf. Fix the elapsed-time threshold and machine conditions in the NI2 spec before measuring.

## 3. Dependencies and artifact homes

NI1 → NI2 → NI3 → NI4 → milestone close. NI1 owns the compatibility evidence. NI2 owns admission, composition and diagnostic origins in `src/gnd/model/_includes.py`, the rooted loaders and document metadata. NI3 adapts existing flatten, extraction, witness, replay, export and evolution consumers. NI4 owns user documentation and the worked example. Component starting points include `model.loading`, `extract.flatten_service` and `export.include_roots`. Verify call sites against source when harvesting each phase. The index review flagged stale descriptions in the development checkout.

## 4. Phases and acceptance criteria

| Phase | Deliverable | Acceptance |
|---|---|---|
| NI1 · Characterize current behavior | Executable compatibility cases, route inventory and decisions on format and trust | Direct composition succeeds. Genuine nested and flattened intermediates reproduce their current refusals. Publish the source-checked route and version-reader inventory, exact-byte witnesses and one evidence note per §10 decision. Record each ruling or the dependent work it blocks. |
| NI2 · Resolve the tree | Versioned schema and bounded resolver, composition metadata, deterministic refusals and normative admission text | Every unadapted consumer refuses a v6 include root with `include:unsupported-route` before producing any output or interpreting only its direct children. Test every route in the NI1 inventory. A paper uses an inherited fact and adds a constraint. Each layer validates in isolation with its descendants. A stale grandparent pin fails before its bytes are parsed. Cycle, repeated-file, path escape, duplicate id, missing target, budget and unattended cases reach their specified branches. |
| NI3 · Bind consumers to the tree | Versioned flatten record for nested inputs, full edge paths and declaration origins, replay and consumer parity | Re-derive every edge and origin from the authored root. Tampered sidecars, stale descendant pins and substituted historical bytes fail. Legitimate bottom-up re-pinning changes identity. All v5 outputs retain their identities and wire format, including the v5 direct-include fixture. |
| NI4 · Ship a usable example | Four small models, layout and update instructions, documentation links and tested commands | Follow the example from a fresh directory. Validate, flatten and inspect origins. Change a general declaration, observe refusal, update pins from leaf to root and validate again. A second paper can reuse the same vocabulary bytes. |

## 5. Documentation and compatibility

The packaged ORM core representation reference owns the format, limits, merge order, source rules and diagnostics. Update its route table and flatten-record section alongside implementation. NI4 links to those sections from the worked example and relevant authoring/evolution guidance. Keep current v1–5 cases, direct include origins, historical receipts and unsupported-route refusals under regression coverage. Update affected component entries and package inventories with their implementation changes.

Add a “Model includes (version 6)” section beside the existing v5 section of the packaged representation reference. Select the flatten record by outer root version. For v6 records use ordered include-id arrays with an empty path for the root. Capture each edge’s declaring id path, confined file path and raw digest. Bind each declaration and attachment to its declaring path, original coordinate, source mode and declaring-file digest. NI3 checks these fields through flattening, extraction, replay and consolidation, including `owner_sha256` on a grandparent-owned declaration. Compare v5 fixture bytes before and after the change.

Historical capture must retain the authenticated bytes for every edge, keyed by full include-id path, and bind its normalized path and digest. Verify from the rooted capture, including after an intermediate directory is deleted. Reuse the existing historical path check on any components still present. Reject missing or substituted capture entries before emitting an artifact. Preserve the v5 reader. At capture time establish live file alias checks. Offline replay verifies the recorded path topology and pins without pretending to reconstruct historical inode identities. NI3 tests repeated local ids under different parents, a deleted directory, an incomplete capture and attempted substitution.

## 6. Risks and controls

A nested layer can be valid only after its parent vocabulary resolves. Exercise a legal cross-layer reference and an illegal reference to a sibling. A digest match alone grants no new review status. Exercise an unattended intermediate below a supervised one and an unattended root over eligible layers. For cycles, real self-pinned cycles cannot normally be authored with correct cryptographic pins. Exercise the graph guard with a controlled identity/read seam and separately verify deterministic public refusal for a cyclic layout with stale pins. Record which boundary each test proves. Exercise wide and deep trees against fixed caps and time the resolver itself. A symlink or alias must never enlarge the filesystem boundary. Include historical replay and a root-owned attachment on a grandparent fact in the origin tests.

## 7. Scope boundaries

This proposal selects issue 416's nested-include route. Remote dependencies, a snapshot publishing format, automated subtree re-pinning, arbitrary DAG merging and authoring an unattended promotion workflow would each require a separate scope decision. NI4 includes manual re-pinning instructions. Existing unsupported consumers retain their documented refusals.

## 8. Execution, approval and review

On 2026-12-03 the owner selected auto mode for nested-includes. This delegates plan, phase and close rulings within NI1–NI4. Preserve the original unattended scope: allow unattended roots and require eligible imported layers at every depth. The existing full-panel selection covers the plan. The plan review budget is two rounds total. Round two checks the revised admission and replay contract and previously identified blockers. Apply the project review-convergence stop criteria, disposition the results and use phase evidence to resolve implementation facts. Additional paid instruments require their own authorization. Each numbered phase requires its own spec and owner gate, focused verification, independent diff review, refactoring review and phase record. Use topic branches and PRs. Closure requires the project panel and a close record reconciling each criterion with measured evidence or an explicit owner disposition. Release and certification have separate authority.

## 9. Verification and affected consumers

NI1 uses the direct model include, unattended and flatten suites named in its spec. NI2 adds graph admission and performance witnesses and runs the affected loader and provenance suites. NI1 inventories all current accept/refuse routes from the normative table and the actual dispatch, including validate/check/compose, extract/verify, flatten, PyRel modes, judgments, coverage, discovery/evolution and rooted witness/replay. Include consolidation and deontic-note/candidate ownership. NI3 uses that inventory to lift NI2 refusals one consumer at a time. For each applicable route record the public entry point, valid output or intended downstream semantic refusal, stale-pin result, output side effects and applicable identity fields. For evolution, assert preview/apply/finalize preserve imported files and attribute new attachments to the root. For historical operations use the captured dependency bytes for the corresponding path. NI4 runs the published example in a clean directory. Exact new consumer nodes depend on the NI1 inventory. Each implementation phase runs `uv run python scripts/test_affected.py`, adds regressions for indirect effects, and runs the project guard list, focused affected tests under default lane filters and repository-wide Ruff. Check component entries against actual call sites before relying on affected-test selection. Record selected nodes and add direct regressions for missing consumers. Retain verbatim gate summaries. Reserve historical and external lanes for their existing explicit triggers.

## 10. Decisions for the owner

| Decision | Draft recommendation | Needed by |
|---|---|---|
| Compatibility | Opt in through version 6, accept eligible authored v5 layers and preserve v5-root behavior. Inventory all version readers before committing to the number. | NI1 exit |
| Imported unattended layers | Support unattended roots with eligible nested vocabularies. Require a separately specified review/promotion mechanism for distributing unattended-grown vocabularies if that use case is essential to this milestone. | NI1 exit |
| Shared ancestors and packaging | Support a tree per resolution, reject repeated-file diamonds, use paths beneath the declaring file and demonstrate reuse across multiple paper roots. | NI2 spec |
| Bounds | Adopt the proposed depth, edge and byte budgets after NI1 confirms compatibility with existing direct inputs. | NI2 spec |

The next gate is plan review and owner disposition of these proposals. The first [phase spec](phase-NI1-spec.md) covers baseline evidence only.
