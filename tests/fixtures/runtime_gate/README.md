# Runtime gate scenarios

`recorded.json` holds the expected decisions for 13 recorded τ²-bench sessions, committed before the gate ran on them. The recordings stay outside Git. Without the file their test is skipped.

`scenarios.json` holds the expected answers of the runtime gate, written before any checker ran on them. The decision rules are in section 2 of the [milestone plan](../../../.gnd-planning/milestones/runtime-monitor/notes/runtime-monitor-plan.md).

- `policy_calls` names 33 calls from the airline cases in [`../trace_policy`](../trace_policy/README.md).
- `lifecycle` holds 86 invented sessions about timeouts, races, crashes and altered requests. They use a small booking with invented tools.

## Sources

The airline policy behind `policy_calls` is not ours:

- **τ²-bench** by Sierra Research, MIT, is the original source of the policy.
- **Soteria**, Apache-2.0, holds an adapted copy of it.
- Mike He, Ankush Desai, Sharad Malik and Aarti Gupta, [Soteria: Formally Verified Planning with Runtime Enforcement for Safe LLM Agents](https://arxiv.org/abs/2611.17880), CC BY 4.0, states the 24 specifications behind the rule names `a01` to `a24`.

No text or code is copied here. Revisions, changes and quotations are listed in [`../trace_policy/README.md`](../trace_policy/README.md), and the license texts in the root [`NOTICE`](../../../NOTICE). The authors have not reviewed or endorsed these files.
