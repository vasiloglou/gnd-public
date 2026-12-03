# AC2 — Publish type equivalences across carried facts with internal uniqueness

Owner-approved, 2026-11-30. The owner approved the prose spec (SHA-256 1f7c37c3ad27d59295e51dfec6c0efd25074c4b7828ddd74a3e8f4aa895bc83f), decisions AC2-D1 through AC2-D3, and AC2 implementation.

## Provenance

The [approved plan](authored-model-consolidation-plan.md), sections 2, 4, 5, 6 and 9, assigns the constrained-player part of issue #379 to AC2. The [owner gate](../001-plan-gate.md) accepted the plan and authorized AC1. The [public baseline](../evidence/public-baseline/results.txt) reached the constrained-player refusal after a successful nomination and review decision. The AC1 [phase record](../002-phase-AC1.md) supplies YAML locator support. This spec was prepared against efb5e2cd.

## Obligations and standing rules

| Obligation | Enforcement and evidence |
|---|---|
| Preserve the source relation, role key and checker verdict after a reviewed player-type merge | T1–T3 below. Test new population rows after publication. |
| Preserve individual identity and declaration compatibility | T4. Use SourceIdentities and existing reference-scheme and scalar declaration comparisons. |
| Preserve full protection for mappings, other rule families, source scopes and pins | T5–T7. Use ModelIndex, registered scope resolution, structured role references and the current rule translator. |
| Preserve public review, exact approval, atomic installation and document provenance | T1 and T8 through the public driver. Reuse the current approval subjects and per-source views. |
| Maintain shipped documentation, dependency homes and regression controls | Edit the cross-model input reference and component entry. Run the focused, consumer and ordinary guard suites. |

## Goal

A reviewed equivalence between compatible source-owned types can publish when one type plays a role in a separately carried fact with internal uniqueness. A second tuple that violates the original key must produce an alethic uniqueness failure on that same destination fact.

## Design and execution order

| Existing capability | Home and use |
|---|---|
| Identify accepted mappings and type decisions | gnd.evolve.publication._accepted supplies selected groups before constructing Destination. Use these groups to distinguish a carried relation from one feeding a mapping. |
| Resolve every touching rule | Destination currently populates protected with _scope_fact_types and _constraint_role_refs across ModelIndex.iter_constraints_shared(). Preserve the complete protection set for other consumers. Retain rule and host identity for the equivalence decision. |
| Carry and verify a rule | Reuse Destination.carried, its existing rule translation, validate_destination and the ordinary checker. Preserve the declared role sequence, modality, status and provenance. |
| Resolve key collisions | Reuse SourceIdentities and its licensed pairs. A type correspondence cannot license an individual identity. |

Proposed internal constructor extension: `Destination(bundle, choices, equivalents=(), *, mapped_fact_aliases=())`. The publication driver supplies the qualified source fact aliases of accepted fact mappings. Existing direct callers default to the empty set. Ensure the selection used for admission agrees with the groups eventually passed to build; an internal caller must not be able to obtain the exception for a fact that it later maps.

In _merge_equivalent, retain the existing type, provenance and reference checks. For each touching rule, allow the exception only for an internal uniqueness constraint with an unambiguous key of declared roles over one root-owned, wholly carried relation. Check all touching rules even when the first one qualifies. Preserve the blanket refusal for a mapped fact, shared seed fact, external uniqueness, widened mandatory or type-range scope, and any unclassified or guarded constraint whose domain cannot be established. Follow the existing validated constraint representation for host and root rule references. A root-level rule referencing the same fact still participates in the decision. Preserve direct constraints on the merged type and current refusal ordering for other inputs.

## Proposed decisions

| ID | Ruling requested | Observable consequence |
|---|---|---|
| AC2-D1 | Apply the exception only to source-owned relations fully carried into a separate destination fact. | Mapping any part of that source fact excludes it, including restricted mappings with residual rows. |
| AC2-D2 | Require every touching rule to qualify or to pass an already supported scope-preservation path. | Adding mandatory or external uniqueness can change a positive preview into a refusal. |
| AC2-D3 | Keep shared type identity and individual identity independently reviewed. | Distinct keys can publish. Unlicensed colliding keys refuse preview. A compatible common reference scheme is still required. |

## Verification

Use the public finder, nomination, review, preview, approval and publication path for positive fixtures. Start with a type-only control that already publishes at the phase base. Add only the internal uniqueness rule and reproduce the constrained-player refusal before changing admission. The original unary reproducer is useful for reproducing the refusal, but cannot by itself demonstrate a violated key: duplicated identical unary tuples collapse under set semantics.

| Case | Fixture and expected outcome |
|---|---|
| T1 · Single-role key | Carry A’s assignment(entity, value) with uniqueness on entity. B contributes another instance to the shared type through a different fact. Publish exits 0 with fresh approval. Inspect both origin projections, ordered role names and destination rule. Add a different value for A’s same entity; the checker must report a uniqueness failure. |
| T2 · Compound key | Carry a ternary fact with key (entity, category). An additional row with the same entity and a different category passes. Sharing both key roles with a different third value fails. Preserve the source key and row provenance after recovery. |
| T3 · Formats and compatible scalars | Exercise both JSON and YAML publication. A separate pair of simple scalar players with matching complete declarations must publish. Verify the same per-source observations and checker outcomes. |
| T4 · Compatibility and identity | Change the reference scheme or scalar units, or introduce an equal entity key without a licensed pair. Each preview exits 3. Verify a correctly licensed identity through the existing identity regression. |
| T5 · Rule interactions | Combine admissible uniqueness with mandatory participation, an external cross-fact constraint, or a widened type-level range. Cover a root-level reference and both enumeration orders. Each unsafe preview exits 3 and leaves the destination absent. |
| T6 · Mapping ownership | Select a mapping for the very fact supplying the internal key, including a restricted mapping. The AC2 exception must refuse. A mapping on an unrelated fact must leave T1 eligible. Include a direct-caller control for selection agreement. |
| T7 · Existing lifts and seed protection | Replay test_reviewed_mandatory_lift_preserves_source_obligations in tests/test_consolidation_widening.py, including its violating case. Replay the source-attached seed rule and entity-scope refusal tests in tests/test_consolidation_publication.py. |
| T8 · Approval and effects | Preview without the reviewed nomination, then publish against a different destination approval. Both must refuse, install nothing and preserve the original models. Verify the successful route with a fresh exact approval. |

Run `uv run pytest -q tests/test_consolidation_publication.py tests/test_consolidation_widening.py`. Include the affected cross-model and nomination suites, the repository’s ordinary guard list, Ruff on changed Python files and the strict component-index check against the phase base. Record diagnostics and checker verdicts by rule and source. The AC1 record identifies the pre-existing scaffold link failure; verify its status against the actual AC2 base.

## Scope, size and gate

AC3 owns derived fact translation. AC4 owns combined three-root publication and issue-level closure. Estimated AC2 change is 25–65 implementation lines and 100–180 test lines, depending on existing fixture reuse. The phase record will report actual size and evidence. Owner approval of this spec and AC2-D1 through AC2-D3 precedes implementation.

## Implementation findings

The type-only JSON control published at the phase base. Adding internal uniqueness made both publication fixtures stop at the constrained-player check. A separate test showed that simple scalars with different units passed the old declaration comparison. AC2 now compares the reference declaration, resolving its value type through the destination names where present. Public JSON and YAML regression tests exercise both outcomes. A separate exact-approval probe over the newly admitted JSON fixture refused preview without the decisions, refused the approval for a second destination, left both destinations absent and preserved the source bytes.

The first ordinary guard run flagged a direct role-list read and a stale inventory. The final implementation reuses ModelIndex.constraint_roles, and the inventory records five added lookup occurrences and one removed occurrence.
