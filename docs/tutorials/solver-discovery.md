# Which shipments carry a fee?

Two invoices include an extra 500 cents. Does the fee depend on express shipping or on an international destination? Run the same four orders through SAT (PySAT’s MiniSat22) and SMT (Z3), then change the data so that either explanation fits. A second demo uses the same solver interface to audit a credit policy.

!!! info "Files on GitHub"
    Download the [invoice model](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/solver_discovery/numeric.orm.yaml) and [training data](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/solver_discovery/training.json), or use the setup commands below to copy all four inputs from the installed package.

## Set up

Start in an empty directory with Python 3.11 or newer, Git, and `jq`. Install the GitHub version with the optional solvers and copy its four synthetic demo inputs into the directory. Run the remaining blocks in this shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'get-nick-done[solvers] @ git+https://github.com/vasiloglou/gnd-public.git@main'
python - <<'PYTHON'
from importlib.resources import files
from pathlib import Path

examples = files("gnd").joinpath("examples", "solver_discovery")
for name in ("numeric.orm.yaml", "training.json", "credit.orm.yaml", "credit.json"):
    Path(name).write_bytes(examples.joinpath(name).read_bytes())
PYTHON
```

## The data

`training.json` holds four invoices and four shipments joined on `order_id`. Amounts are in cents.

| order_id | invoice total | shipment subtotal | express | international |
|---|---|---|---|---|
| 1 | 900 | 900 | false | false |
| 2 | 1900 | 1400 | true | false |
| 3 | 2200 | 2200 | false | true |
| 4 | 1610 | 1110 | true | true |

Orders 2 and 4 show a gap of 500 between total and subtotal. Both are express. Order 3 is international only and shows no gap.

## One command, two engines

Every numeric run on this page uses the same flags. Define a shell function once and stay in the same shell for the rest of the page.

```sh
fee() {
  gnd discover numeric.orm.yaml "$2" \
    --families numeric-join \
    --numeric-left invoice order_id total \
    --numeric-right shipment order_id subtotal \
    --numeric-guard express \
    --numeric-guard international \
    --solver "$1" \
    --out "$3.json" \
    --report "$3-report.json" \
    --actor analyst \
    --requested-at 2026-11-29T12:00:00Z
}
```

The first argument is the engine, the second is the data file, and the third is a fresh name for the output and report files. GND writes proposed rules and a separate discovery report. Use a fresh output name for each run.

Run the original data with MiniSat22.

```sh
fee sat training.json fee-sat
jq '.solver.completion' fee-sat-report.json
```

The completion is unique. Within the tested fee template, only `express = true` explains the 500-cent charge. The output proposes two branches, each verified by the checker and each supported by 2 orders.

- Express is true, so total equals subtotal plus 500 (orders 2 and 4).
- Express is false, so total equals subtotal (orders 1 and 3).

Run the same data with Z3 and compare.

```sh
fee z3 training.json fee-z3
jq '.solver.completion' fee-z3-report.json
```

Both engines return the same role, fee and branch counts. Review the proposals before adding either branch to the model.

## Make the answer ambiguous

The original data separates the two guards because orders 2 and 3 set them differently. Remove that separation in a copy by setting `international` equal to `express` in every shipment row.

```sh
python3 - <<'EOF'
import json

with open("training.json") as f:
    data = json.load(f)

for row in data["facts"]["shipment"]:
    row["international"] = row["express"]

with open("training-tied.json", "w") as f:
    json.dump(data, f, indent=2)
EOF

fee z3 training-tied.json tied-z3
jq '.solver.completion.status, .solver.question' tied-z3-report.json
```

Read the report in two steps.

- `solver.completion.status` is `ambiguous`. A fee tied to express and a fee tied to international both fit all four orders.
- `solver.question.status` is `distinguished`, with verdicts `["pass","warning"]`. The solver built a synthetic case on which the competing completions disagree.

In this run, Z3 asked about an international, non-express shipment with a subtotal of 100 cents. An invoice for 100 cents passes the express-fee rule. The international-fee rule expects 600 cents and raises a warning. A real shipment with those flags, or a policy decision from the modeler, would distinguish the explanations. The generated shipment contributes zero observed support.

## Break the fit

Go back to the original data and raise one invoice total by one cent.

```sh
python3 - <<'EOF'
import json

with open("training.json") as f:
    data = json.load(f)

data["facts"]["invoice"][0]["total"] += 1

with open("training-off.json", "w") as f:
    json.dump(data, f, indent=2)
EOF

fee sat training-off.json off-sat
jq '.solver.completion' off-sat-report.json
```

The report now shows `no-fit` and an empty list of alternatives. Orders 2 and 4 still share the express flag, but their fees now differ by one cent. Neither flag explains all four invoices with a single fixed fee.

## Subset rules on the credit example

The credit example works on set membership. The schema has two confirmed subset rules, `strategic` within `net60` and `net60` within `credit_ok`. The data has one observed account that appears in all three.

```sh
gnd discover credit.orm.yaml credit.json \
  --families subset \
  --solver z3 \
  --out credit-z3.json \
  --report credit-z3-report.json \
  --actor analyst \
  --requested-at 2026-11-29T12:00:00Z

jq '.solver.audit.groups[].rules[]
    | select(.left == ["strategic","a"] and .right == ["credit_ok","a"])
    | {status, core, reachable}' credit-z3-report.json
```

The two confirmed rules imply that every strategic account qualifies for credit. The candidate therefore has status `implied`. Its `core` identifies the declarations that imply it. Its `reachable` field gives one possible membership profile in which the account is strategic, showing that the rule can apply.

## Remove the middle link

Delete only the `net60` rows from a copy, leaving the account in `strategic` and `credit_ok`.

```sh
python3 - <<'EOF'
import json

with open("credit.json") as f:
    data = json.load(f)

data["facts"]["net60"] = []

with open("credit-gap.json", "w") as f:
    json.dump(data, f, indent=2)
EOF

gnd discover credit.orm.yaml credit-gap.json \
  --families subset \
  --solver z3 \
  --out gap-z3.json \
  --report gap-z3-report.json \
  --actor analyst \
  --requested-at 2026-11-29T12:00:00Z

jq '.solver.audit.groups[] | {status, core, absence_evidence}' gap-z3-report.json
```

The group reports `conflict`. The population declares that it covers `net60`, so the missing membership counts as evidence. The confirmed policy requires the observed strategic account to have those terms. The `core` identifies the conflicting evidence and declaration, and `absence_evidence` points to the missing projection and the source row for its value.

For the supported guards, fee range, and limits of the membership audit, see the [constraint discovery reference](../reference/discover.md#integer-rules-across-a-join).
