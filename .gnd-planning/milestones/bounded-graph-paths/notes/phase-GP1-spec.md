# GP1 · Finite path enumeration

Awaiting owner review.

## 2. Provenance

[Plan r1](bounded-graph-paths-plan.md), §§0–10, based on main 83cd4170 and [#335](https://github.com/vasiloglou/gnd-public/issues/335). Draft dated 2026-11-27. Plan and spec have received no independent review.

## 3. Harvested obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §4, GP1 | Implement a bounded simple-path counter over finite directed edges. Return a shortest example with a deterministic tie-break and explicit work consumption. | Design §6 and acceptance §8 |
| Plan §§0, 6 | Cap the number of edge examinations, retain prefix-local visited state, and order edges without relying on Python object ordering across unlike types. | Boundary cases in §8 and focused regression suite |
| Plan §§5, 9 | Preserve current caller behavior and document the new contract | Reference and compatibility control in §§6, 8 |

## 4. Standing rules as applied

The boundary under test is [src/gnd/graphs.py](../../../../src/gnd/graphs.py). Validate structural inputs before computing a result. Cap the number of edge examinations, retain prefix-local visited state, and order edges without relying on Python object ordering across unlike types. Use one traversal for all supported declarations or bindings. Compare the issue fixture and a differently named or reordered equivalent. The normative reference is [docs/reference/python-api.md](../../../../docs/reference/python-api.md). Record measured work in the fixture wherever a budget affects results.

## 5. Goal

Implement a bounded simple-path counter over finite directed edges. Return a shortest example with a deterministic tie-break and explicit work consumption. The focused selection exits 0 with every branch below exercised.

## 6. Design proposal

Proposed internal count_simple_paths(edges, source, target, *, max_hops, max_work, terminal_edges=()). Each edge has identity and two endpoints. Count edge sequences with a vertex-simple prefix, then optionally one distinct terminal edge. Order candidates by stable edge identity. Charge each considered edge before extending a prefix. At exhaustion return indeterminate with no exact count.

Reuse the existing components checker.evaluate, cli.api and add the contract to [docs/reference/python-api.md](../../../../docs/reference/python-api.md). Implement the change at the defining layer and retain existing public call paths. Baseline control: A diamond produces one reachability tuple for its two paths. Validation rejects an aggregate within the recursive dependency component.

`src/gnd/graphs.py` supplies existing graph utilities. Introduce a dedicated bounded path routine after confirming the required edge multiplicity and traversal order. Proposed exact results carry `count`, `shortest_edge_ids` and `work_used`; exhausted results carry status `indeterminate` and `work_used`. A disconnected covered graph returns count 0 and no example. Reject duplicate edge IDs before traversal; parallel edges with different IDs are legal.

## 7. Owner decisions

D1 (open). Approve edge-distinct multiplicity, whether an empty path counts, and whether max_hops includes the terminal edge. Proposed defaults exclude empty paths and include the terminal edge.

## 8. Tests and expected results

The diamond counts two and returns the lexicographically first shortest edge sequence regardless of input order. A cycle terminates; parallel IDs are distinct. A terminal self-loop can close the path once. Exactly sufficient budget yields a count, one less yields indeterminate. Cover absent endpoints and source equal to target.

Add the new cases in `tests/test_bounded_graph_paths_phase1.py`. Preserve [tests/test_derivation_rule.py](../../../../tests/test_derivation_rule.py) as an affected-consumer regression. Proposed command after implementation:

```sh
uv run pytest -q tests/test_bounded_graph_paths_phase1.py tests/test_derivation_rule.py --tb=short
```

Expected pytest exit 0. Compare the old public path on the same unchanged input and record its verdict or emitted bytes.

## 9. Phase boundary

Later phases own snapshot operation and evidence. Unbounded recursion and general recursive aggregation remains outside the milestone.

## 10. Size estimate

Estimated 120–240 source lines and 130–220 test lines. Measure the actual diff in the phase record.

## 11. Approval instrument

This draft and its case expectations are the proposed approval instrument. Record an owner decision on the plan and this spec before phase execution.
## Delegated revision 2

Each directed edge has a globally unique scalar ID, origin and destination. Ordinary and terminal collections are disjoint by edge ID. Count distinct edge-ID sequences; parallel edges are distinct sequences. The ordinary prefix visits each vertex at most once. An ordinary edge that arrives at target counts its prefix as a route; enumeration can continue from it. A terminal edge may be used only as a final hop and counts only when it ends at the target. It can revisit any vertex, including its origin. Ordinary routes and terminal-completed routes are both counted when terminals are supplied. The empty sequence never counts, including when start equals target. A terminal self-loop at the source/target alone counts once. The maximum hop count includes the terminal step. Zero hops gives exact zero on valid complete inputs. Hop limits define the requested set; a work limit can prevent computing it.

Use finite Boolean, integer, finite binary64 number and string IDs. Boolean, numeric and text are distinct domains in that order. Numbers compare by exact value (1 and 1.0 are the same ID); strings by Unicode code points. Compare shortest by length then lexicographically by the entire edge-ID key sequence. Inspect outgoing edges sorted by canonical ID in depth-first traversal, visiting ordinary prefixes independently. Charge each candidate edge before testing its destination or prefix membership, including discarded candidates and terminal edges. With work exactly equal to the charge, return exact count and a shortest sequence (null for zero). If another edge would exceed work, return indeterminate with consumed work and null count and example. An inclusive work ceiling of zero is valid. Bound normalization separately: at most 16,384 total input edges; 4096 UTF-8 bytes per identifier, 4096-bit integers, 16 MiB of total identifier payload. Maximum 64 hops and 1,000,000 examinations, default 16 and 100,000. DFS keeps prefix-local visited state and at most 64 traversal frames. Scalar/edge admission precedes graph search. Refuse improper limits first, invalid source/target next, invalid collection/edge shape or identity next, duplicates before counting. A malformed collection returns no count.

GP1 must prove the diamond count 2 with canonical shortest IDs; zero, one and two hops; ordinary cycles, disjoint IDs for parallel edges, self-loop and terminal return, mixed-domain identities, reversed order and exact-work vs one-less boundaries. Compare a small independent brute-force oracle. GP2 binds asserted edge roles to a validated model/population, refuses stale/mismatched population objects and wrong binding names/types, distinguishes missing coverage from a covered empty relation, and runs the same counting primitive. Project customer or protected outputs before any identifiers or observable work/volume can escape. Redaction never participates in ranking. Pin the existing ordinary reachability claim and recursive aggregate refusal through the same intake fixture. These are native Python operations with no change to recursive evaluator semantics. All phase reviews remain independent and closure requires four valid opinions.
