---
prove_format: 2
---
# Phase {{PHASE}} — Goals, prototype and scope

## 1. Goals and targets
<!-- Each goal is measurable. Copy this table into CONTEXT "Goals and targets". Verdict comes from §3; a Pivot keeps the original target here and names the measured replacement target in the Verdict cell ("Pivot: <replacement target>"). -->

| Goal id | Goal | Metric | Asset | Target | How measured | Verdict |
|---|---|---|---|---|---|---|
| G1 | | | | | | Go / Pivot / Kill |

## 2. Baseline on the real asset
<!-- Identify the frozen real asset by an immutable revision, content hash or retained snapshot path, not a mutable path alone (for example `data/sample.db sha256:3f9c…`, or a git revision for code or doc assets), the existing tools used, and each goal's metric before any change, with evidence paths. Reuse an existing measurement on the same frozen asset when one exists. If no real asset exists, explain why and cite the user-approved DEC waiver. -->

## 3. Timeboxed prototype
<!-- Register each proposed trial with phase_tool.py trial --new under the trial_home in CONTEXT. Use a two-hour default timebox per trial and record one measurement. Write the frozen asset, question, command, elapsed time and evidence. A paid trial needs a decision id. Cite the kept trial that supports each Go or measured Pivot. Record the reason for each dropped trial. -->

Print the trial summary with `phase_tool.py status --phase NN`. The trial log and experiment files hold the evidence.

## 4. Validated oracle cases
<!-- When the lock relies on existing behavior, link the baseline or oracle here with one dvt-observations line. Retain the authorized result and exact input from CONTEXT. See the Discuss reference. -->
<!-- Each counter, census rule or reference builder the tests will rely on, run once on a known-good and a known-bad real case from the prototype. Helpers cite these case ids in docstrings. -->

| Case id | Check | Real case (good/bad) | Expected | Actual | Evidence |
|---|---|---|---|---|---|

<!-- Only for claim_controls: required, uncomment this block and fill one row
per retained goal with the SHA-256 of the trial's controls.json. See references/trials.md.
### Claim controls
| Goal | Trial id | SHA256 |
|---|---|---|
| G1 | EXP-001-trial | replace with lowercase digest |
-->

<!-- For a challenge, name the kept trial and record required variants,
uncovered counts and reasons. Freeze challenge.json before execution.
See references/trials.md. Generation alone cannot justify Go. -->

<!-- Report executed subjects and required variations per obligation.
Link execution.json, the original discrepancy and its smallest replay.
Keep gaps and observed mismatches visible even when measurement is inadequate. -->

<!-- For a proposed regression, cite trial, rule and variation ID.
Check the replay against the independent expectation. Trace the selected
fixture to its acceptance test in NN-TESTS.md before approval. Follow
references/specify.md for review and lock order. -->

<!-- Verified inheritance uses a new local method row instead of copying
the source trial ID. Record the original revision, the per-obligation links,
changed dimensions, local results and remaining work. See references/trials.md.
The copy instruction below applies only to ordinary narrative inheritance. -->

<!-- For measurement validation, cite fault-plan.json and validation.json.
Report designated detections, individual survivors, missing observations,
withheld controls and reference and candidate mismatches separately. -->

## 5. Smallest outcome contract
<!-- Only the targets that held (Go, or a Pivot whose measured replacement target held in §3) and the observable outcomes the prototype showed matter. Specify locks exactly these; NN-01 automates this prototype on the same asset and metric. -->

### Method record (required)
<!-- One row per goal with verdict Go or Pivot: exactly what the run that met the target used. Every cell is filled (write `none` where a column does not apply, as for a hand-run or $0 script with no model, turns or spend); "To fill" or an empty cell fails `phase_tool check --prove NN`, and the gate from tests_approved on cannot be waived by --override. A promoted step's plan, brief, budget and parity file are taken from its row. For a phase that inherits an earlier proof, copy the earlier row and name its evidence folder. -->

| Goal | Asset (hash) | Metric before → after; items lost | Inputs given (paths) | Tools allowed | Instruction file (path, sha256) | Model, effort | Turns | Wall | Spend | Evidence folder | Trial id |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | | | | | | | | | | | |

## 6. Deferrals
<!-- Every ROADMAP/CONTEXT item the evidence does not need, and every Killed goal: reason and destination (NN.1 or todo). No locked test in this phase. If an item removes or changes a ROADMAP exit criterion, name the user-approved DEC that amends the criterion in CONTEXT and ROADMAP; without it the criterion stays and Specify tests it. -->

| Deferred item | Reason | Destination |
|---|---|---|
