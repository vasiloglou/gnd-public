# Nested model includes for layered vocabularies

Draft r1 · 2026-12-03 · baseline `d53a80f1` on main. Awaiting owner decisions and plan review. The owner has selected planning only. Panel selection is pending, so this draft carries no review opinion.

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

Use a new opt-in model format version (proposed 6, subject to the NI1 compatibility inventory). A v6 root can include a standalone v1–4 vocabulary or a v6 intermediate layer. Existing v5 roots retain their published contract. As a first scope, intermediate layers own vocabulary and may attach constraints to imported facts. Operations, reference populations, rejected proposals and unattended sources remain root-only under existing admission rules. An unattended paper root can reuse eligible research-area and cluster layers. A vocabulary produced unattended needs a separate owner decision before it can become an imported layer.

Each edge retains the current id, relative path and SHA-256 of exact bytes. Resolve from the declaring file's parent under the original trusted root. A portable layout places the paper at the root, with its parent vocabularies successively below that directory. Keep the ban on parent traversal and symlinks. Check all siblings' paths, reads and pins before parsing any sibling at that level. Validate each intermediate against its own descendants, then validate the complete root. Sibling declarations cannot repair an independently invalid intermediate.

Proposed traversal emits owned declarations first and then included subtrees in declaration order. Attachments apply after their targets exist and retain the attaching layer's coordinate. Duplicate declaration ids refuse. Use ordered arrays of include ids for origin paths so punctuation in a legal id cannot alias another path. Detect active-ancestor re-entry before further descent. For the first version, refuse repeated files reached along separate paths with a distinct diagnostic. Document that diamonds are outside this tree contract.

Proposed limits are eight edges along a path, eight outgoing edges per document, 64 total edge visits, 10 MiB per file and 32 MiB cumulative included bytes. Charge reads against remaining budget and count visits before descent. Pin exact at-limit and one-over behavior in NI2. These graph limits are proposed design budgets.

## 3. Dependencies and artifact homes

NI1 → NI2 → NI3 → NI4 → milestone close. NI1 owns the compatibility evidence. NI2 owns admission, composition and diagnostic origins in `src/gnd/model/_includes.py`, the rooted loaders and document metadata. NI3 adapts existing flatten, extraction, witness, replay, export and evolution consumers. NI4 owns user documentation and the worked example. Component starting points include `model.loading`, `extract.flatten_service` and `export.include_roots`. Verify call sites against source when harvesting each phase. The index review flagged stale descriptions in the development checkout.

## 4. Phases and acceptance criteria

| Phase | Deliverable | Acceptance |
|---|---|---|
| NI1 · Characterize current behavior | Executable compatibility cases, route inventory and decisions on format and trust | Direct composition succeeds. Genuine nested and flattened intermediates reproduce their current refusals. Existing output identities and failure ordering have reusable witnesses. |
| NI2 · Resolve the tree | Versioned schema and bounded resolver, composition metadata, deterministic refusals and normative admission text | A paper uses an inherited fact and adds a constraint. Each layer validates in isolation with its descendants. A stale grandparent pin fails before its bytes are parsed. Cycle, repeated-file, path escape, duplicate id, missing target, budget and unattended cases reach their specified branches. |
| NI3 · Bind consumers to the tree | Versioned flatten record for nested inputs, full edge paths and declaration origins, replay and consumer parity | Re-derive every edge and origin from the authored root. Tampered sidecars, stale descendant pins and substituted historical bytes fail. Legitimate bottom-up re-pinning changes identity. Existing one-level outputs retain their identities and wire format. |
| NI4 · Ship a usable example | Four small models, layout and update instructions, documentation links and tested commands | Follow the example from a fresh directory. Validate, flatten and inspect origins. Change a general declaration, observe refusal, update pins from leaf to root and validate again. A second paper can reuse the same vocabulary bytes. |

## 5. Documentation and compatibility

The packaged ORM core representation reference owns the format, limits, merge order, source rules and diagnostics. Update its route table and flatten-record section alongside implementation. NI4 links to those sections from the worked example and relevant authoring/evolution guidance. Keep current v1–5 cases, direct include origins, historical receipts and unsupported-route refusals under regression coverage. Update affected component entries and package inventories with their implementation changes.

## 6. Risks and controls

A nested layer can be valid only after its parent vocabulary resolves. Exercise a legal cross-layer reference and an illegal reference to a sibling. A digest match alone grants no new review status. Exercise an unattended intermediate below a supervised one and an unattended root over eligible layers. For cycles, real self-pinned cycles cannot normally be authored with correct cryptographic pins. Exercise the graph guard with a controlled identity/read seam and separately verify deterministic public refusal for a cyclic layout with stale pins. Record which boundary each test proves. Exercise wide and deep trees against fixed caps and time the resolver itself. A symlink or alias must never enlarge the filesystem boundary. Include historical replay and a root-owned attachment on a grandparent fact in the origin tests.

## 7. Scope boundaries

This proposal selects issue 416's nested-include route. Remote dependencies, a snapshot publishing format, automated subtree re-pinning, arbitrary DAG merging and authoring an unattended promotion workflow would each require a separate scope decision. NI4 includes manual re-pinning instructions. Existing unsupported consumers retain their documented refusals.

## 8. Execution, approval and review

Default `auto=false`. The owner selects the maintained plan-review panel, considers its findings and gates the plan. Each numbered phase requires its own spec and owner gate, focused verification, independent diff review, refactoring review and phase record. Use topic branches and PRs. Closure requires the project panel and a close record reconciling each criterion with measured evidence or an explicit owner disposition. Release and certification have separate authority.

## 9. Verification and affected consumers

NI1 uses the direct model include, unattended and flatten suites named in its spec. NI2 adds graph admission and performance witnesses and runs the affected loader and provenance suites. NI3 inventories all current accept/refuse routes from the normative table and the actual dispatch, including validate/check/compose, extract/verify, flatten, PyRel modes, judgments, coverage, discovery/evolution and rooted witness/replay. For each applicable route record the public entry point, valid output or intended downstream semantic refusal, stale-pin result, output side effects and applicable identity fields. For evolution, assert preview/apply/finalize preserve imported files and attribute new attachments to the root. For historical operations use the captured dependency bytes for the corresponding path. NI4 runs the published example in a clean directory. Exact new consumer nodes depend on the NI1 inventory. Each implementation phase runs `uv run python scripts/test_affected.py`, adds regressions for indirect effects, and runs the project guard list, focused affected tests under default lane filters and repository-wide Ruff. Retain verbatim gate summaries. Reserve historical and external lanes for their existing explicit triggers.

## 10. Decisions for the owner

| Decision | Draft recommendation | Needed by |
|---|---|---|
| Compatibility | Opt in through version 6 and keep existing v5 behavior. Inventory all version readers before committing to the number. | NI1 exit |
| Imported unattended layers | Support unattended roots with eligible nested vocabularies. Require a separately specified review/promotion mechanism for distributing unattended-grown vocabularies if that use case is essential to this milestone. | NI1 exit |
| Shared ancestors and packaging | Support a tree per resolution, reject repeated-file diamonds, use paths beneath the declaring file and demonstrate reuse across multiple paper roots. | NI2 spec |
| Bounds | Adopt the proposed depth, edge and byte budgets after NI1 confirms compatibility with existing direct inputs. | NI2 spec |

The next gate is plan review and owner disposition of these proposals. The first [phase spec](phase-NI1-spec.md) covers baseline evidence only.
