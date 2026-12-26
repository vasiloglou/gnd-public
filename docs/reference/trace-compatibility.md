# Rules over several steps: which tools support them

Some policies are about order. "Cancel a reservation only after checking that
no flight was flown" cannot be judged from one action. You need to know what
happened before it.

GND has two ways to write such a policy:

| Way | Good for | Works in |
|---|---|---|
| A **trace rule** in a version 7 model, judged over a log of tool calls | "This call needs that earlier or later call", or "never after that answer" | `gnd check`, `gnd validate` and Python |
| A **recorded fact**, required by an ordinary rule | Everything else, and models that other GND tools must read | Every tool |

[Audit an agent's tool calls](../how-to/audit-tool-calls.md) explains trace
rules. This page shows the recorded fact, how each tool behaves, and how to
move to trace rules and back.

## Write an order rule as a recorded fact

Record the earlier action as a fact, then require that fact.

| Part | Reservation example |
|---|---|
| Effect of the check | Assert "a check of R01 found F01 not flown" |
| Precondition of the cancellation | Require that fact for the reservation's current flight |

`gnd check` then refuses a cancellation whose check is missing, came too late,
was for another reservation, or was for a flight that has since changed.

The packaged `approvals` example works the same way. An expense can be paid only
after it was submitted, and submitting it records a fact. This plan pays without
submitting first:

<!-- gnd-run expect=0 -->
```python
from importlib.resources import files
from shutil import copytree

copytree(str(files("gnd") / "examples/approvals"), "approvals")
```

<!-- gnd-run expect=1 output=stdout -->
```sh
gnd check approvals/model.orm.yaml --pre approvals/state.pop.yaml --steps approvals/plan-draft-1.steps.json
```

```text
...
STEP 1 (reimburse_expense)
...
  [fail] $.steps[1].preconditions[id=pre_submitted]: step 1 (reimburse_expense) requires expense_submitted_to_workday to hold for {'expense': 41, 'submission': 'WD-8041'}, and it does not
...
```

[Check an agent's plan](../agents/plans.md) repairs the plan and runs it again.

There are two limits.

- **The result is a claim.** Your program types "not flown" into the step. GND
  checks that the claim fits the rule. It does not see the real answer.
- **A missing result cannot be left open.** Every parameter needs a value, so a
  walk with an unrecorded answer is refused with exit 3. A trace rule gives
  `unchecked` there.

## How evidence flows

<div class="app-figure" markdown="1" role="region" tabindex="0" aria-label="From a policy sentence to a finding and back">

![An author writes the policy sentence as a quote on a rule in the model. The calls of a program become a walk. gnd check reads both and writes a report with the step number, rule ID and verdict. gnd exp run can keep the report and replay it offline. The rule ID leads back to the sentence in the model. The program makes the real calls outside GND.](../assets/trace-evidence-flow.svg)
</div>

- **A finding does not quote the policy.** It names the operation and the rule
  ID. Look that rule up in the model to find its quote. A finding about an
  effect, such as removing a fact that is not there, has a location but no rule ID.
- **`gnd check` does not run or block your actions.** It judges what you give it.
  To stop a call, your program must send it through
  [the gate](../how-to/gate-tool-calls.md) first. No command below stops a call.
- **A check receipt is evidence, not permission.** You can reuse it as often as
  you like. Do not treat it as approval for one action.

## What each tool does

"Trace rules" means a version 7 model that has them. "Refused" means exit 3 with
a message that names the rule: the tool would otherwise drop it. An earlier
version with a `trace_rules` key is refused by every tool, because it does not
know that key.

| Tool | Walks and operations | Trace rules |
|---|---|---|
| `gnd check --pre --steps` | Judges the walk | Judged |
| `gnd.api.transition` | Same report as the command | Judged |
| `gnd validate`, `gnd validate --trace` | Checks operations; `--trace` prints the digests a walk needs | Checked; `--trace` prints each as a sentence |
| `gnd check` on one population | Ignores operations without saying so, unless you add `--compiled-operations` | Not judged; a warning says so |
| `gnd coverage` | Lists operations | Refused |
| `gnd coverage --transition` | Reads the walk reports that `gnd check` writes; refuses the report of a call log | Refused |
| `gnd verbalize model` | Describes every operation, with its quote if it has one | Refused |
| `gnd verbalize population`, `gnd why-not`, `gnd verify`, `gnd synth` | Ignore operations without saying so | Refused |
| `gnd diff` | Names each changed operation, precondition and dynamic rule | Refused |
| `gnd compose` | Works on facts only | Refused |
| `gnd evolve` | Adds operations; refuses to change one (exit 18) | Refused |
| `gnd extract`, `gnd codegen` | List operations and parameters; leave out their preconditions and effects without saying so | Refused |
| `gnd conformance` | Reports "no drift" for a project that has no operation rules | Refused |
| `gnd export pyrel` | Carries the operations and never uses them | Refused |
| `gnd export pyrel --rules duckdb` | Writes a program that takes a walk | Refused |
| `gnd export pyrel --rules lqp` | Writes a program that takes no walk | Refused |
| `gnd export souffle` | Leaves operations out; the bundle's manifest says so | Refused |
| `gnd export lean` | Refuses a model with operations (exit 2) | Refused |
| `gnd export ossie` | Leaves operations out; the loss report says so | Refused |
| `gnd export ilp` | Leaves operations out without saying so | Refused |
| `check_operations_result` | Judges on Python; refuses on DuckDB and Soufflé; PyRel needs its own setup and was not tested here | Refused |
| `gnd exp run` | Keeps a rejected walk and an accepted retry; replays them offline | Refused |

The Lean, Soufflé and PyRel engines were not run for this table. It describes
what GND writes for them.

### See a refusal

`gnd diff` cannot compare trace rules, so it does not pretend to:

<!-- gnd-run expect=0 -->
```sh
python -c "import gnd, pathlib, shutil; shutil.copytree(pathlib.Path(gnd.__file__).parent / 'examples/tool_audit', 'tool_audit', dirs_exist_ok=True)"
```

<!-- gnd-run expect=3 output=stderr -->
```sh
gnd diff tool_audit/model.orm.yaml tool_audit/model.orm.yaml
```

```text
ERROR: this command does not support trace rules and would drop trace rule 'check_before_cancelling'; only gnd validate, gnd check and gnd.trace read this model [trace:unsupported-reader]
```

### Programs exported by GND 0.7.8 or earlier

`gnd export pyrel` now runs the same model check as `gnd validate`. If the check
fails, it exits 3 and writes no file.

GND 0.7.8 and earlier skipped that check for most models. They exported a model
with an unknown rule and gave no warning. The exported program does not check
either, so a program from those versions can hold a rule that it never uses. The
same is true if you edit the model inside an exported program.

If you have such a program, run `gnd validate` on its model and export it again.
On 0.7.8 or earlier, always validate first:

```sh
gnd validate model.orm.yaml && gnd export pyrel model.orm.yaml --out rules.py
```

## Move to trace rules

Existing models, walks and reports need no change. Move a model only when you
want a trace rule in it.

1. Keep a copy of the model, the walk files and the generated projects.
2. Set `version: 7` in the model. Version 7 has no `includes` and no
   `reference_populations`; a model that uses them has to stay on its version.
3. Add `results` to the operations, and then the `trace_rules`.
4. Run `gnd validate MODEL --trace` and read each rule as a sentence.
5. Write call logs (`steps_schema: 2`) with the digests it prints. GND refuses an
   older walk file for a model that has trace rules.
6. Look at the table above for every other GND command your project uses. If one
   is refused, keep a second model without trace rules for it.
7. **Delete programs you exported earlier.** An exported program holds its own
   copy of the old model and does not notice the change.
8. Keep the recorded-fact version of a rule until the trace rule gives the same
   answer on your own sessions.

### Roll back

1. Restore the model you kept, or remove `trace_rules` and `results`, give every
   operation an effect, and set the earlier version.
2. Run `gnd validate`. If a trace rule is left, it refuses the model.
3. Run your checks again with the walk files you kept. Call logs cannot be used
   with an earlier GND version.

## Test cases for tool authors

The repository has nine short walks for two rules, with the expected answers:
[`vectors.json`](https://github.com/vasiloglou/gnd-public/blob/main/tests/fixtures/trace-compatibility/v1/vectors.json).

- Each walk runs on a model without the rule, on one that records the earlier
  check as a fact, and on one with a trace rule.
- [`pending.json`](https://github.com/vasiloglou/gnd-public/blob/main/tests/fixtures/trace-compatibility/v1/pending.json)
  lists which tool must refuse a trace rule, and the test that shows it.

Three of the cancellations fail the narrow rule "check first" although the
airline policy allows them, because other evidence already shows that no flight
was flown. A missing check and a wrong action are different findings.

## Where the idea comes from

Rules over the history of an agent's tool calls, and their enforcement while the
agent runs, are the subject of *Soteria: Formally Verified Planning with Runtime
Enforcement for Safe LLM Agents* by Mike He, Ankush Desai, Sharad Malik and Aarti
Gupta ([arXiv:2611.17880](https://arxiv.org/abs/2611.17880),
[code](https://github.com/TrustedAgents/Soteria), Apache-2.0). The cancellation
walks above are our own, written for the airline policy that its benchmark uses.
GND does not include Soteria's code.
