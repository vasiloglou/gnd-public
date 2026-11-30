# Bounded graph paths

Draft r1, 2026-11-27 · awaiting plan review and owner decisions · auto=false. The owner requested planning. No panel was selected or run. Completion requires the phase results below and a separate milestone-close ruling.

## 0. Binding design rules

Cap the number of edge examinations, retain prefix-local visited state, and order edges without relying on Python object ordering across unlike types. Use existing loaders, ModelIndex for model queries and the defining component for policy. State validation order at each public boundary and test both sides of every refusal.

## 1. Scope, sources and authority

Issue requirements come from [#335](https://github.com/vasiloglou/gnd-public/issues/335), including their proposed changes and reproduction examples. Implementation baseline 83cd4170. The [predecessor close](../../aggregate-count-certificates/006-milestone-close.md) records the inherited capability and the limits of its evidence. These are framework features; a domain experiment census cannot establish API or evaluator behavior.

## 2. Proposed behavior

Implement a bounded simple-path counter over finite directed edges. Return a shortest example with a deterministic tie-break and explicit work consumption.

Bind edge and optional terminal relations to a snapshot. Return coverage, count and example or an indeterminate result. Exercise cycles, parallel edges and a terminal return or self-loop.

## 3. Dependencies and artifact homes

GP1 is independent of numeric aggregates. GP2 consumes its result and the existing coverage/disclosure conventions. A standalone path example carries no derivation certificate. Start with [src/gnd/graphs.py](../../../../src/gnd/graphs.py). The component index identifies `checker.evaluate`, `cli.api`. Its November 27 review flagged 105 descriptions older than their source; resolve contract details against code and tests.

## 4. Obligations and completion criteria

| Phase | Issue and deliverable | Observable exit criterion |
|---|---|---|
| GP1 | [#335](https://github.com/vasiloglou/gnd-public/issues/335) Finite path enumeration | Implement a bounded simple-path counter over finite directed edges. Return a shortest example with a deterministic tie-break and explicit work consumption. |
| GP2 | [#335](https://github.com/vasiloglou/gnd-public/issues/335) Snapshot operation and evidence | Bind edge and optional terminal relations to a snapshot. Return coverage, count and example or an indeterminate result. Exercise cycles, parallel edges and a terminal return or self-loop. |

The [first draft spec](phase-GP1-spec.md) expands GP1. Later specs follow the preceding decisions. Carry the predecessor’s documented limits into each new public claim.

## 5. Documentation and compatibility

GP1 owns edge identity and counting semantics. GP2 owns the public API, disclosure of example edges, work limits and a runnable diamond example. Start from [docs/reference/python-api.md](../../../../docs/reference/python-api.md). Run existing examples and compare the observable result for a caller using the previous interface.

## 6. Risks and controls

Cap the number of edge examinations, retain prefix-local visited state, and order edges without relying on Python object ordering across unlike types. Vary identifiers, declaration order and input cardinality in the acceptance fixtures. Record work counters and the first refusal where limits apply.

## 7. Outside this milestone

Unbounded recursion and general recursive aggregation. Release scheduling belongs to the owner.

## 8. Execution and review

Each phase needs its own spec and owner ruling, implementation, focused tests, independent diff review, refactoring review and numbered record. Plan and close require the project’s four-reviewer bar, recorded against the reviewed bytes. The owner selects the panel. Merge and release have separate authority.

## 9. Verification and baseline

Observed at intake: A diamond produces one reachability tuple for its two paths. Validation rejects an aggregate within the recursive dependency component.

Run the first spec’s focused selection and retain its verbatim pytest summary. For each later phase, use the issue reproduction and the criterion in §4 as an acceptance pair, pin the old behavior on unextended inputs and record the public entry point and result. Milestone closure requires a replay across phases, a disposition for each issue and an inventory of unverified claims. Native backend claims require native execution.

GP2: project a model-bound directed edge relation and exercise disconnected, covered-empty and uncovered cases. Reverse input order and retain the same shortest edge sequence. Test the maximum-hop and work cutoffs separately. Check that disclosure policy governs every node and edge identifier in the example.

## 10. Open decisions

Approve edge-distinct multiplicity, whether an empty path counts, and whether max_hops includes the terminal edge. Proposed defaults exclude empty paths and include the terminal edge. These are proposals for the owner. Resolve the first-phase decision before implementation; later choices may remain open through earlier phases.
## Delegated revision 2

Each directed edge has a globally unique scalar ID, origin and destination. Ordinary and terminal collections are disjoint by edge ID. Count distinct edge-ID sequences; parallel edges are distinct sequences. The ordinary prefix visits each vertex at most once. An ordinary edge that arrives at target counts its prefix as a route; enumeration can continue from it. A terminal edge may be used only as a final hop and counts only when it ends at the target. It can revisit any vertex, including its origin. Ordinary routes and terminal-completed routes are both counted when terminals are supplied. The empty sequence never counts, including when start equals target. A terminal self-loop at the source/target alone counts once. The maximum hop count includes the terminal step. Zero hops gives exact zero on valid complete inputs. Hop limits define the requested set; a work limit can prevent computing it.

Use finite Boolean, integer, finite binary64 number and string IDs. Boolean, numeric and text are distinct domains in that order. Numbers compare by exact value (1 and 1.0 are the same ID); strings by Unicode code points. Compare shortest by length then lexicographically by the entire edge-ID key sequence. Inspect outgoing edges sorted by canonical ID in depth-first traversal, visiting ordinary prefixes independently. Charge each candidate edge before testing its destination or prefix membership, including discarded candidates and terminal edges. With work exactly equal to the charge, return exact count and a shortest sequence (null for zero). If another edge would exceed work, return indeterminate with consumed work and null count and example. An inclusive work ceiling of zero is valid. Bound normalization separately: at most 16,384 total input edges; 4096 UTF-8 bytes per identifier, 4096-bit integers, 16 MiB of total identifier payload. Maximum 64 hops and 1,000,000 examinations, default 16 and 100,000. DFS keeps prefix-local visited state and at most 64 traversal frames. Scalar/edge admission precedes graph search. Refuse improper limits first, invalid source/target next, invalid collection/edge shape or identity next, duplicates before counting. A malformed collection returns no count.

GP1 must prove the diamond count 2 with canonical shortest IDs; zero, one and two hops; ordinary cycles, disjoint IDs for parallel edges, self-loop and terminal return, mixed-domain identities, reversed order and exact-work vs one-less boundaries. Compare a small independent brute-force oracle. GP2 binds asserted edge roles to a validated model/population, refuses stale/mismatched population objects and wrong binding names/types, distinguishes missing coverage from a covered empty relation, and runs the same counting primitive. Project customer or protected outputs before any identifiers or observable work/volume can escape. Redaction never participates in ranking. Pin the existing ordinary reachability claim and recursive aggregate refusal through the same intake fixture. These are native Python operations with no change to recursive evaluator semantics. All phase reviews remain independent and closure requires four valid opinions.
