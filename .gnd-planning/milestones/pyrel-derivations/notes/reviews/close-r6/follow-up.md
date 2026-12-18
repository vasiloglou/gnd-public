# PyRel · Post-panel evidence

The following audit supplements the panel packet. Reviewers have not assessed this supplement.

## Which local runtime pair and rule combinations produced complete typed relations?

On beast-3 the isolated relationalai 2.5.0 and DuckDB 1.5.6 interpreter returned complete typed relations for the following focused controls in tests/test_pyrel_derivations.py. The historical 1.30.1 and 1.5.5 tutorial environment remains separate. Results for one pair do not qualify the other.

| Rule combination | Observed outcome |
|---|---|
| Projection and join, union, covered negation and Integer filtering | selected, either, allowed and large matched Python on both populated and empty inputs. |
| Count with distinct over keys and repeated proofs | tally returned two. The distinct-over test exercises both public and private calls. |
| Exact Integer sum, min and max | total 23, minimum 7 and maximum 9. |
| Linear transitive closure over asserted edges | Four-hop, cyclic, empty and equivalent directions matched Python. Derived-edge admission has the separate open bound defect below. |
| Grouped selection | Renamed joins and independent empty typed heads remained distinct. |
| Frozen domain counts | All 30 refused as unsupported at each scale. No domain count contributes timing. |
| Two high-fanout joins | Resource limit at each scale. |

## Timing population

- [small ledger](../../../evidence/phase-5/repair/small.json) · 6,200 base rows, 168 supported with matching answers out of 200. First comparable batch 1.8127 seconds. SHA-256 6e5c9d9eb6ed7a5497217ef6bb8d0fa9a629c990001e7e8df438b2d9f7d0031d.
- [large ledger](../../../evidence/phase-5/repair/large.json) · 620,000 base rows, 168 supported with matching answers out of 200. First comparable batch 3.8180 seconds. SHA-256 c7b4d94fff0324842eb5596f6e4868c86f6a833a3a288ef6bfb8ae2f9b4baa29.

Both scales used the same 15-head selection from the fixed 20. Only this selection on the measured lowercase JSON paths is covered by the final timing result. The 5.0682-second pre-optimization miss and earlier failures remain in the [phase results](../../../evidence/phase-5/repair/results.md).

| Timed head | Disposition |
|---|---|
| q_join_02 | Timed |
| q_join_03 | Timed |
| q_join_04 | Timed |
| q_join_05 | Timed |
| q_anti_00 | Timed |
| q_anti_01 | Timed |
| q_anti_02 | Timed |
| q_anti_03 | Timed |
| q_filter_00 | Timed |
| q_filter_01 | Timed |
| q_filter_02 | Timed |
| q_filter_03 | Timed |
| q_exact_00 | Timed |
| q_exact_01 | Timed |
| q_recursive_00 | Timed |
| q_join_00 | Omitted · resource-limit |
| q_join_01 | Omitted · resource-limit |
| q_aggregate_00 | Omitted · unsupported-feature |
| q_aggregate_01 | Omitted · unsupported-feature |
| q_aggregate_02 | Omitted · unsupported-feature |

The one-time 8.86-second installation compatibility exercise preceded the experiment. The installed worker checks distribution versions before generated code on each call. Request timing includes that worker check. A first install plus evaluation has no demonstrated five-second bound.

## Follow-up probes

The existing fixture helper supplied a chain of asserted edges. Rename the asserted relation to arc. Define edge as its identity projection. Leave reach as the same two-clause transitive closure over edge. Use a temporary private registration, construct the ordinary request and inspect the plan. Only the four-edge case ran natively. The 50-edge case stopped after compilation.

```text
4 heads {'edge', 'reach'} base [('edge', 0), ('reach', 0), ('arc', 4)]
estimate (4, {'edge': 4, 'reach': 0, 'arc': 4})
compiled work 4 asserted-equivalent recursive charge 100
native ok None [10]
Python ok [10] equal True
50 heads {'edge', 'reach'} base [('edge', 0), ('reach', 0), ('arc', 50)]
estimate (50, {'edge': 50, 'reach': 0, 'arc': 50})
compiled work 50 asserted-equivalent recursive charge 130050
```

The edge base relation has zero asserted rows. The preceding stratum produces nonempty rows. The recursive calculation reads the empty base, bypassing the intended work and cell bounds. The observed 130,050 is the conservative charge for an equivalent asserted chain of 50 edges on 51 nodes. It is not an observed count of native operations.

Join two independent one-row Integer relations on a common variable. For add use the signed maximum and 1. For subtraction use 1 and the signed minimum. Project the shared value plus or minus 1.

```text
add range {'n': (9223372036854775808, 2)}
{'backend': 'pyrel', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'copied', 'status': 'complete', 'rows': []}]} {'backend': 'python', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'copied', 'status': 'complete', 'rows': []}]}
sub range {'n': (0, -9223372036854775809)}
{'backend': 'pyrel', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'copied', 'status': 'complete', 'rows': []}]} {'backend': 'python', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'copied', 'status': 'complete', 'rows': []}]}
```

The intermediate ranges invert. Both real engines returned the empty relation. No actual numeric mismatch was observed.

## Historical lint exception

The [owner decision](../../phase-5-gate.md) has SHA-256 99e686ce66ac72005ec1741c9e4d942521f4a32b7e4ed7c46f79a2b7abcd73fa. The 116-finding baseline and the final Ruff output share SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. Only identical output was authorized.
