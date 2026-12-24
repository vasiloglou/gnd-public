# Tool-call policy example

Seven short recorded sessions of an airline agent, and three rules over them.
[Check an agent's tool calls against a policy](https://github.com/vasiloglou/gnd-public/blob/main/docs/how-to/check-tool-call-policies.md)
walks through it.

## Where it comes from

- The two sentences quoted in `model.orm.yaml` are from the airline policy of
  [τ²-bench](https://github.com/sierra-research/tau2-bench) (Sierra Research, MIT), as copied in
  [Soteria](https://github.com/TrustedAgents/Soteria) (Apache-2.0).
- The idea of stating a policy as rules over an agent's tool calls, and the
  flown check before a cancellation, follow Mike He, Ankush Desai, Sharad Malik
  and Aarti Gupta, [Soteria: Formally Verified Planning with Runtime Enforcement
  for Safe LLM Agents](https://arxiv.org/abs/2611.17880), 2026.
- The model, the rules in GND's language and the sessions were written for GND.
  The sessions are invented. No Soteria code is included.

The authors of these works have not reviewed or endorsed this example. License
texts are in the `NOTICE` file of GND.
