# Gated agent example

An airline agent may cancel a reservation only after a check has shown that none
of its flights has been flown. GND decides before each call.
[Stop a tool call that breaks a policy](https://github.com/vasiloglou/gnd-public/blob/main/docs/how-to/gate-tool-calls.md)
walks through it.

## Where it comes from

- The sentence quoted in `model.orm.yaml` is from the airline policy of
  [τ²-bench](https://github.com/sierra-research/tau2-bench) (Sierra Research, MIT), as copied in
  [Soteria](https://github.com/TrustedAgents/Soteria) (Apache-2.0).
- Enforcing rules over an agent's tool calls while it runs, and the flown check
  before a cancellation, follow Mike He, Ankush Desai, Sharad Malik and Aarti
  Gupta, [Soteria: Formally Verified Planning with Runtime Enforcement for Safe
  LLM Agents](https://arxiv.org/abs/2611.17880), 2026.
- The model, the facts and the Python code were written for GND. The
  reservations are invented. No Soteria code is included.

The authors of these works have not reviewed or endorsed this example. License
texts are in the `NOTICE` file of GND.
