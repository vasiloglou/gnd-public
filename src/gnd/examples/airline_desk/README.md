# Airline desk example

An agent at an airline service desk, five tools and five rules about the order
of its calls. The rules use every rule type that judges earlier calls: one
that requires an earlier answer, one that forbids one, one that accepts any of
three reasons, and one that compares an answer with an argument.
[Guard an airline agent](https://github.com/vasiloglou/gnd-public/blob/main/docs/tutorials/guard-an-airline-agent.md)
walks through it.

| File | What it is |
|---|---|
| `model.orm.yaml` | The tools and the rules |
| `start.pop.yaml` | Four reservations at the start |
| `desk.py` | A stand-in for the airline's system, and the gate helpers |
| `agent.py` | A scripted agent: `python airline_desk/agent.py no-reason` |
| `ungated.log.json` | The calls of an agent that ran without a gate; three of them break a rule |

```sh
gnd check model.orm.yaml --pre start.pop.yaml --steps ungated.log.json
```

## Where it comes from

- Enforcing rules over an agent's tool calls while it runs follows Mike He,
  Ankush Desai, Sharad Malik and Aarti Gupta, [Soteria: Formally Verified
  Planning with Runtime Enforcement for Safe LLM
  Agents](https://arxiv.org/abs/2611.17880), 2026.
- The policy sentences were written for this example, after the airline policy
  of [τ²-bench](https://github.com/sierra-research/tau2-bench) (Sierra
  Research, MIT).
- The model, the reservations and the Python code were written for GND and are
  invented. No Soteria code is included.

The authors of these works have not reviewed or endorsed this example. The
`NOTICE` file of GND names these sources and their licences.
