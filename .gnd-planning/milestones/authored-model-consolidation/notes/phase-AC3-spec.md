# AC3 · Carry source-owned derived facts through publication

Draft for owner ruling on the prose and the frozen evaluator cases. Phase base 08701c68. The owner asked to continue implementation after PR #381 merged. The [owner plan gate](../001-plan-gate.md) established the source-owned-input boundary. The [AC1 record](../002-phase-AC1.md) and [AC2 record](../003-phase-AC2.md) establish citation and type-equivalence behavior.

| Obligation from the approved plan | Evidence required for this phase |
|---|---|
| Preserve source-local semantics for future rows, including negative and aggregate inputs | T1–T4 use equal local identifiers, altered assertions and unsafe cross-root dependencies. |
| Recover ordered rule syntax, declared dependencies and cited answers | T5 inverts qualified declaration names and changes one operand to test rejection. |
| Preserve review, atomic publication, work limits and public diagnostics | T6 checks preview refusal, exact approval and published JSON and YAML. |
| Preserve source immutability and complete the shipped reference | Hash input bytes before and after, update cross-model-inputs.md and component inventory. |

## Standalone evaluator

From the repository root run `.venv/bin/python .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/replay.py`. The [frozen YAML model](../evidence/AC3/rate.orm.yaml) has SHA-256 fbfdc74bf83736780412d1487e7ee508f0b1f3ace5873fc3938f4d5bd75fcdf7. The [transcript](../evidence/AC3/results.jsonl) records exact answer tuples, unavailable bindings and checker verdicts. The covered populations supply hand-written expected derived rows independently of the extension calculator.

| Input with numerator 6 | Computed denominator | Computed rate | Checker band |
|---|---|---|---|
| One contribution of 2 | 2 | 3 | 0 |
| No contributions, ordinary grouped sum without an explicit domain | No row | No row | 0 |
| One contribution of 0 | 0 | Unavailable with term:div-zero | 4, rate unchecked |

The model reader requires a round around a floating-point computed head. The validated fixture uses round(div(n,d),2). Preserve that wrapper. Treat an explicit aggregate domain as another relation the rule reads. Its empty-group behavior follows the standalone evaluator for that domain.

## Design and implementability

| Capability searched | Existing code and use |
|---|---|
| Structured rule syntax and dependency graph | orm-meta.schema.json, iter_derivation_clauses, _derivation_atoms and derivation_dependencies in model validation. Read the effective graph for admission. Rewrite a copy of the authored shape to preserve clause boundaries and shared heads. |
| Qualified IDs and whether a relation is carried | Destination.build, Destination.carried and source.aliases. Compute the admitted mapping before visiting any rule so input order cannot affect routing. |
| Projection, validation and evaluator | publication_checks._published_schema, _views and validate_destination, ModelIndex, exact_extension_envelope and check. Use the actual emitted model and population for verification. |

Proposed internal helper signature: `translate_carried_derivation(rule, resolve_fact)`. The resolver accepts a source-local fact ID and returns its one carried destination ID, or raises a diagnostic naming the derived fact, dependency and reason. Public CLI and approval schemas stay compatible.

1. Admit a validated single body and head, a clause union with a shared head, or a union with clause-local heads. Translate only fact IDs in body atoms, negate atoms, aggregate.domain and the declaration's depends_on list. Preserve all bind mappings, role names, head expressions, shared and local comparisons, aggregate arguments and ordered operands. A binding or literal whose spelling matches a fact ID must survive byte-equivalent canonical serialization.
2. Resolve every reachable dependency in the originating root. Traverse with a visited set to terminate on validated recursive components. Admit only source-owned relations carried whole. Refuse mapped dependencies, shared seed dependencies and paths that reach either through an intermediate rule. Keep existing validator refusals for missing or ambiguous declarations and existing refusal of objectification. Refuse opaque rules with the affected fact's identity. No projection of historical samples can substitute for future ownership.
3. Recover the original tree by inverting the emitted declaration map on reference-bearing nodes. Compare it and the declared dependency order against the original, preserving clause order and term operands. Compare computed answers with cited source samples and retain occurrence witnesses. Refuse contradictory cited results before installing the destination or recording an approval.

## Acceptance cases

- **T1 · Joined rates.** Use independent roots A and B with an approved shared individual and identical local fact IDs, including a derived/asserted name collision. For pairs (6,2) and (8,4), require qualified rates 3 and 2 and only A above 2. Exclude mixed rates 1.5 and 4. Change A's numerator to 2 in a fresh population and require rates 1 and 2 and an empty threshold. Test variable-to-variable and variable-to-literal comparisons. Equal rates of 3 must retain both witnesses. Removing the identity license must refuse.
- **T2 · Aggregate and negation.** Run the three standalone cases against the published rules. Include B-only contributors and blockers that would change A's sum and negated answer if scopes leaked. Exercise an explicit domain atom and a multi-step dependency. For each case compare both origin projections and the full destination.
- **T3 · Grammar.** Exercise legacy rules and both union forms. Include clause-local and common comparisons, nested arithmetic, aggregate grouping and an identifier-shaped string literal. Recover the exact ordered source syntax. Check renaming in an aggregate domain even if that relation appears nowhere in the body.
- **T4 · Refusals.** A mapped general input, a shared seed input, transitive access through negation or aggregation, an opaque declaration and objectification each refuse. Record where invalid missing or ambiguous targets first fail validation. For public preview failures expect exit 3, a diagnostic naming the affected fact and reason, no destination and no approval.
- **T5 · Recovery.** On the emitted model change one operand while leaving dependencies intact. Verification must detect the changed rule, including when the original sample answers coincide. Contradict a cited derived row and verify refusal. Compare every recovered assertion, cited derived row and witness against source coordinates.
- **T6 · Public boundary.** A direct builder with no mappings carries an independent derived fact. Public preview with zero reviewed selections still exits 3. With a reviewed selection, preview, exact approval and publication succeed over both YAML and JSON roots. Verify source bytes and per-origin answers after publication.

Run the focused publication and widening suites, affected cross-model, nomination, candidate and decision-loop suites, evaluator aggregate/float tests, ordinary project guards, Ruff and strict component checks against 08701c68. Update exact dynamic-query counts where affected. AC4 owns the three-root, seven-equivalence workload, reversed-order replay and full-suite result. Object types derived by rules, derived subtypes and general objectification remain outside the approved plan.

## Proposed owner ruling

Approve the prose spec and frozen standalone results for implementation. Use the reviewed source-domain boundary for every dependency, including explicit aggregate domains. Preserve evaluator unavailability as a distinct result. Use one Claude Opus diff review after implementation; omit a separate optional spec review unless requested.

Owner approved this spec (prior SHA-256 4a4e9004c033fab668656b8949fd445fd96210e44f62b5ac4aeaa43547bc7e40), AC3 implementation and one Claude Opus diff review, 2026-11-30.

## Implementation findings

Checking every source-owned structured declaration and every authored input edge proves transitive ownership, including cycles, in one pass over the graph. The implementation uses this invariant in place of a separate recursive walk. Mutating a rounding operand from 2 to 3 preserved the fixture's sample rate but failed inverse-rule verification. The public refusal for a missing target begins at model validation (derivation-term-ref), and a duplicate local identifier fails id-unique. A structured rule that consumes an opaque intermediate also fails source validation. A valid opaque leaf reaches the publication refusal.

Opus identified a relation-wide unavailable result caused by a different group's zero denominator. The public reproducer first received the generic missing-sample message. The fix refuses unverifiable citations with the original evaluator reason; a computable relation with a false citation retains its contradiction diagnostic. Additional public controls cover objectification and transitive access to a shared seed through negation and an explicit aggregate domain.
