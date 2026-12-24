# Airline policy fixtures

`model.orm.json` states the 24 Airline specifications of the Soteria paper as
GND rules, plus six rules for the policy text. `cases.json` holds invented
sessions with their expected verdicts. The build script is
`.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/build_model.py`.

## Sources and changes

| Source | What is used | Changes |
|---|---|---|
| Mike He, Ankush Desai, Sharad Malik, Aarti Gupta, [Soteria: Formally Verified Planning with Runtime Enforcement for Safe LLM Agents](https://arxiv.org/abs/2611.17880), arXiv:2611.17880, Appendix C.2.1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | the one-line statement of each specification, quoted as `user_quote` in rules `a01`–`a24` (except `a05`); the meaning of each formula | formulas rewritten as GND rules; specification 20 split into three rules; calls recorded as facts |
| [Soteria](https://github.com/TrustedAgents/Soteria) at `63fa3b38`, Apache-2.0 | its copy of the airline policy, quoted in `a05` and the six policy rules | single sentences only |
| [τ²-bench](https://github.com/sierra-research/tau2-bench), Copyright (c) 2025 Sierra Research, MIT | the original airline policy | quoted through Soteria's copy |

No program code from these projects is copied. Their authors have not reviewed
or endorsed these files. License texts are in the root `NOTICE`.
