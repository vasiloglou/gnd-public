# Phase 2 · Trial protocol and dry run

r6 · December 23, 2026 · ruled in [phase-2-gate.md](phase-2-gate.md).

## 1. Goal

If the owner later funds a trial, someone can run it without inventing a rule after seeing a result. Discharges C1 of [the plan](trace-repair-feedback-plan.md) and prepares C3. It measures nothing about agents.

## 2. Provenance

Plan r3 sections 4 to 6. The world is the shipped example `src/gnd/examples/tool_policy/model.orm.yaml`: three rules, each with a quote and a remedy. Phase 1 supplies `build_hints` and `repeated_failures`. The plan names a folder `tools/repair_trial/`; one script and one data file are enough.

## 3. Files

| File | Content |
|---|---|
| `tools/repair_trial.json` | The protocol and the development tasks |
| `tools/repair_trial.py` | Validation, sample size, cost and the runner. Not in the wheel |
| `tests/test_repair_trial.py` | Tests |
| `docs/how-to/repair-agent-policy-failures.md` | The public guide |

## 4. Design

**Task.** A user request, a table of tool results, the required end state and a family name. The agent returns a list of calls. The runner looks each result up in the table; the agent never supplies one. The calls and results become a population, and `gnd.api.check` judges it.

**Success.** Every rule passes and the end state equals the task's goal. A rule that does not apply is fine. The end state is the set of changed and cancelled reservations and whether the customer was transferred. The runner derives it from the calls, because the model has no fact for a transfer. A cancelled reservation cannot be changed or cancelled again. Every transfer needs a reason at that moment for each reservation that stays: an earlier no, or a latest check that got no answer. A check of flights the reservation does not have is refused. So an empty session, a refusal and a blind transfer fail every task.

**Arms.** A receives the current open fields of each failed rule: address, message and offending facts. B adds the candidate hints. C adds one notice when a rule has failed in two attempts in a row. The arms differ in nothing else, which a test checks byte by byte.

**Pools.** Six development tasks ship. The evaluation pool is empty on purpose: 153 independent tasks are needed and none exist. The runner refuses the evaluation split until the pool meets the protocol's number, and refuses a family that appears in both splits. It also refuses exact copies and a pool larger than planned. Whether different tasks are independent, reworded and renamed ones included, is a person's decision.

**Model calls.** The runner takes an adapter: `(prompt, max_input_tokens, max_output_tokens) -> (text, usage)`, with the name of its model. It must refuse a longer prompt before sending it. Only the scripted adapter ships. A live run also needs an approval file that names the trial digest, model, split, spend cap and result file. An approval pays for one run: the runner creates the result file, refuses an existing one, and writes each row as soon as it is known. The protocol fixes the call settings, and the adapter must declare the same. The digest covers the protocol, the tasks, the policy model, the runner and all of GND's code. A budget can be created only from a matching approval, and each task checks the digest, the split and the adapter's model again. The money for a call is reserved before the call. The protocol's approved spend is 0, so no approval file exists and the refusal is tested. No network code is included.

**Budgets.** The reservation before each call is the output cap plus an upper bound for the prompt: its UTF-8 byte count, since a token holds at least one byte. A run stops at 4 attempts or 40,000 tokens. A call that could pass the run or spend limit is not made, and the run counts as a failure. If a provider reports more tokens than were reserved, the limits did not hold and the whole trial stops.

**Result file.** Kind, protocol digest, per-run rows and `evidence_of_benefit: false` for a dry run. A dry run prints no rate and no comparison.

**Cost.** Tasks × arms × the most one run may cost. Retries count: 4 attempts with one retry each are 8 calls, so 8 × 4,096 output tokens and the rest of the 40,000 as input, at list price with its date, rounded up. Prices for each candidate model are shown; choosing one is the owner's decision. It is an upper bound, not a forecast.

## 5. Tests

| ID | Case |
|---|---|
| P1 | Sample sizes equal the plan's table; the exact test's size stays at or below 0.025 |
| P2 | A changed protocol, a shared family, a duplicate task or too small a pool is refused |
| P3 | Every task can be solved, and an empty or refusing session fails every task |
| P4 | Arms differ only by the added fields. No hint carries a table value |
| P5 | Exhausted, invalid, over-budget and undecided runs are failures and stay in the count |
| P6 | A live run without approval, with approval for another digest or above its cap makes no call |
| P7 | A dry run prints no rate and says it is not evidence |
| P8 | Every command in the guide runs |

## 6. Documentation

The guide answers: what a hint contains, how to handle a rule that keeps failing, how to read a session that did not finish, and that the benefit is unmeasured. Entries for navigation, release notes and the tutorial go to the coordinating session.

**Credit to Soteria** (owner, December 23, 2026). The guide and the release note entry say what comes from Soteria and what is GND's, and cite only claims checked against the source. If nothing here is taken from it, they link to the credit in `docs/concepts.md`, which milestone 19 writes and this milestone does not edit. Citation: Mike He, Ankush Desai, Sharad Malik and Aarti Gupta, "Soteria: Formally Verified Planning with Runtime Enforcement for Safe LLM Agents", arXiv:2611.17880 (CC BY 4.0). Code: <https://github.com/TrustedAgents/Soteria> (Apache-2.0).

## 7. Stops

No model is called. Stop if the runner would need a change in `src/gnd/exp`.
