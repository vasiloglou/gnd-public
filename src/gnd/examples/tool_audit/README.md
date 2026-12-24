# Judge a log of tool calls

An airline agent with four tools, and three rules about the order of its calls.

| File | What it is |
|---|---|
| `model.orm.yaml` | The tools and the rules |
| `start.pop.yaml` | What was true before the first call |
| `allowed.log.json` | The agent checked, cancelled and looked again |
| `rebooked.log.json` | The flight changed after the check |
| `no_answer.log.json` | The answer of the check was not recorded |

```sh
gnd check model.orm.yaml --pre start.pop.yaml --steps allowed.log.json
```

The guide is [Audit an agent's tool calls](https://github.com/vasiloglou/gnd-public/blob/main/docs/how-to/audit-tool-calls.md).

The quoted sentence of `check_before_cancelling` is from the airline policy of
[τ²-bench](https://github.com/sierra-research/tau2-bench) (Sierra Research, MIT), as copied in
[Soteria](https://github.com/TrustedAgents/Soteria) (Apache-2.0). Rules over the history of tool calls
follow the [Soteria paper](https://arxiv.org/abs/2611.17880). The model and the logs are our own and
invented.
