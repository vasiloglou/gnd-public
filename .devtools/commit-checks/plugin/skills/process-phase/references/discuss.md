# Step 1 — Discuss (reference)

Discuss turns a ROADMAP block into decisions that the tests and plans can rely on. It produces `NN-CONTEXT.md`, `NN-DISCUSSION-LOG.md` and `NN-EVIDENCE/prove.md`. No tests or plans; prototype scripts belong to the evidence gate (§5).

## 1. Find the gray areas

A gray area is a choice where:
- the ROADMAP block, the MANIFESTO and the normative docs do not decide it;
- two reasonable implementations would lead to different acceptance tests or different code structure.

Scout the code before asking. First list the capabilities the phase will need, as verbs and data, and run the `components` skill's Consult steps for each (`${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py search <verbs>`, the matching `docs/components/COMPONENTS.md` entries and `docs/components/external/`). Write the hits into `NN-CONTEXT.md` as a **Components in scope** table (capability, component id or external name, status, reuse / adapt / reject candidate) before any architecture decision. Start from the `subsystem.*` hits: their `flow:` is the call order the phase changes. For each component the phase will change, add its `used_by:` callers (full list in `docs/components/graph.md`) as the blast radius, so the Discuss gate sees what already exists in the project and in its dependencies. Then use Grep and Read on those modules and the ones listed in **Reuses**, or an Explore subagent, so every question comes with concrete options grounded in the current implementation. For example: "`<function>` in `src/<package>/<module>.py` already validates its input; keep that in the new backend?"

## 2. Resolve scope choices

In a delegated phase, record in-scope choices and their rationale in the
discussion log. Continue once the evidence supports the verdict. Use the
following question batches for manual approval.

- Use AskUserQuestion with 3–5 related questions per batch. Each question has 2–4 options, and your recommendation comes first, marked "(recommended)".
- Offer shortcuts: "accept all recommendations", "reject all", "decide individually".
- `--mode fast`: one batch for the whole phase. Anything left unanswered becomes a `DISCRETION` item with your stated default.
- If AskUserQuestion is unavailable (for example in another assistant), write the questions into `NN-DISCUSSION-LOG.md` as a review sheet and stop until the user answers.
- In an eval sandbox (`.planning/.eval-answers.yaml` exists), read answers from that file and append each question to `.planning/.eval-questions.log`.

## 3. Record decisions

Each answer becomes one row in the CX table of `NN-CONTEXT.md`:

| Tag | Meaning | Consequence downstream |
|---|---|---|
| `LOCKED` | Binding for this phase | Specify writes tests that encode it; plans must follow it |
| `DEFERRED` | Explicitly not decided now | Names the phase or the OQ id that will decide it; no test depends on it |
| `DISCRETION` | Implementer's choice within stated bounds | The SUMMARY records what was chosen and why |

Format: `| CX-03 | LOCKED | Record ids use the prefix r: (r:Customer) | Q2 in log |`.

A decision that contradicts a DEC entry, a manifesto thesis or the software contract is not a CX item. It is a proposed amendment: a DEC draft plus a human gate, and it may change the ROADMAP.

## 4. Scope guardrail

Scope follows the MVP direction.

- Discussion clarifies **how** the phase delivers its block. It never decides **whether** to add scope.
- A new capability the user mentions goes to the phase whose block owns it, or to `.planning/todos/NN-<topic>.md` with a one-line pointer in the CONTEXT under "Not in this phase".
- Persistent configuration changes (`.claude/settings.json`, hooks, CI) are separate CX items and need an explicit "yes" in chat.

## 5. Goals, prototype and scope gate

Name the first result the owner can try. Record the input, public action,
expected output, cheap check, time to the first checkpoint and smallest
recovery in CONTEXT. Give each remaining obligation a destination. Keep
required outcomes unless the owner changes the scope.

Phases are prototype-first: goals with measurable targets, a prototype on a real
asset, then straight to locked tests. When `NN-CONTEXT.md` has
`evidence_gate: required` (the template default), this gate is mandatory, not
reserved for a material unknown. Write `NN-EVIDENCE/prove.md` from
`templates/PROVE.md`; approve it under the phase’s selected mode together with CONTEXT, in the same
gate. Older phases without the marker are unaffected; `--override DEC-NNN` waives
the artifact check.

1. **Goals and targets.** Each goal names its metric, the frozen real asset, a
   numeric target and how it is measured. Copy the table into CONTEXT
   "Goals and targets".
2. **Baseline on the real asset.** Freeze the asset and identify it by an
   immutable revision, content hash or retained snapshot path, not a mutable
   path alone (a dataset's sha256; a git revision for code or doc assets).
   Measure each goal's metric with existing tools, or reuse an existing
   measurement on the same frozen asset. No real asset needs a user-approved
   DEC waiver (`advance --to tests_approved --override DEC-NNN`).
3. **Timeboxed trials.** Register each proposed experiment with `trial --new`
   and keep its question, frozen asset and rerun command together under the
   CONTEXT trial home. Use as many zero-cost trials as the question calls for,
   with a two-hour default timebox and one measured result per trial. A paid
   trial requires a recorded decision. Close each trial with its evidence and
   disposition. Record Go, Pivot or Kill per goal. A Pivot needs a measured
   replacement target. Use the kept trial's id in the method record. See
   `references/trials.md` for registration, branches and paid rehearsals.
4. **Validated oracle cases.** Run each check the tests will rely on (counters,
   census rules, reference builders) once on a known-good and a known-bad real
   case from the prototype, and record the expected and actual answers.
   A complete method row can still describe a check that always allows.
   To require a discriminating pair, select `claim_controls: required` in
   CONTEXT and follow “Paired claim controls” in `references/trials.md`.
   For broader coverage, name the required variants and budget before
   generation. Select `challenge: advisory` or `challenge: required` as
   described under “Frozen challenges” in `references/trials.md`.
   Predict which changes should preserve or reverse each decision. Keep
   original inputs and trace each discrepancy to a smaller replay when possible.
   Before running the subjects, name each deliberate fault and the case
   that should detect it. Bind the plan digest independently in CONTEXT.
   See “Validating a measurement” in `references/trials.md`.
5. **Smallest outcome contract.** Only the targets that held and the outcomes
   the prototype showed matter. Specify locks exactly these. Fill the **method
   record**: one row per Go or Pivot goal with the asset hash, metric
   before and after, items lost, the inputs given, the tools allowed, the
   instruction file and its hash, the model and effort, turns, wall time, spend
   and the evidence folder. `phase_tool check --prove NN` checks it; plans,
   briefs, budgets and parity files are taken from these rows.
6. **Deferrals.** Everything in the ROADMAP block or CONTEXT the evidence does
   not need, and every Killed goal, with a reason and destination (`NN.1` or a
   todo); none of it gets a locked test in this phase. When a Killed goal or a
   deferral removes or changes a ROADMAP exit criterion, a user-approved DEC
   amends that criterion in CONTEXT and ROADMAP before Specify; Specify tests
   every retained exit criterion.

Reuse the baseline on the frozen asset. Keep full replays and review rounds on
`prove.md` outside the trial loop. Promote the positive and negative controls
that held into Specify and TDD. A changed product contract needs an owner decision.

When reusing a trial, record the earlier revision and the structured
assumptions that still hold. A new policy can require a new obligation
without changing an earlier one. Freeze the requested rows before focused
measurement. Follow “Reusing scope from an earlier phase” in
`references/trials.md` for a verified import into a new local registration.

### Which existing facts matter

Identify claims that would change the test contract if false. Put the first
line in `NN-CONTEXT.md` and the second in `NN-EVIDENCE/prove.md` beside
the baseline or oracle it reuses. Replace both commit placeholders and
the output digest. A Go verdict alone cannot establish the dependency.

```text
dvt-premises {"claims":{"hidden":{"kind":"measured","statement":"The scanner skips dot files.","observation":"visible","input":{"revision":"<commit>"},"command":"scan frozen","expected":"a.txt\nb.csv\n"},"csv":{"kind":"assumption","statement":"CSV may need quoting."}},"depends":["hidden"]}
dvt-observations {"visible":{"claim":"hidden","statement":"The scanner skips dot files.","input":{"revision":"<commit>"},"command":"scan frozen","actual":"a.txt\nb.csv\n","authorized":true,"artifact":{"path":"listing.txt","sha256":"<digest>"}}}
```

Use one physical line per declaration and exactly these fields. IDs match
`[A-Za-z0-9][A-Za-z0-9_-]{0,63}`, case-sensitive. Use unique JSON keys.
List each needed claim once in `depends`. Only measured claims qualify.
Use a full lowercase Git commit ID in project history or replace both input
objects with `{"path":"scanner.py","sha256":"<digest>"}`. Use literal
repository-relative paths to regular files and lowercase 64-digit SHA-256 hex.
Keep the input and result available in the candidate.

Require an authorized observation. Match the claim ID, statement, input
and command exactly. Use nonblank strings. Compare the expected result
to the actual result and its retained UTF-8 bytes, including the final
newline. A predicted negative result can qualify. Never execute a command
from a note. The owner judges relevance and authorization.

If the result differs or the probe is unavailable, retain the evidence and
name the smallest recovery. Only the dependent lock waits. If the design
filters names independently, explain why and keep the prediction as an
assumption with `"depends":[]`. Independent decisions may omit these
declarations. Put future outcomes in the acceptance tests.

## 6. Write the artifacts

`NN-CONTEXT.md` (from `templates/CONTEXT.md`) must contain:
- Concrete intent
- Expected outputs
- Goals and targets (from `prove.md` §1, with verdicts)
- Time budget (used for Implement scope checkpoints)
- Entry and exit criteria (copied from the ROADMAP, not paraphrased)
- The CX table
- Not in this phase
- Cross-phase dependencies
- Migration impact
- Data and eval impact
- Gates applicable
- Open questions

`NN-DISCUSSION-LOG.md` (from `templates/DISCUSSION-LOG.md`) records each question, the options, the answer, a verbatim quote of the user, and the resulting CX id.

## 7. Gate and commit

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py check --context .planning/phases/NN-<slug>/NN-CONTEXT.md
# Record the owner or delegated ruling on the CX table and NN-EVIDENCE/prove.md.
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py advance --phase NN --to context_approved
git add .planning/phases/NN-<slug>/ .planning/STATE.md .planning/ROADMAP.md
git commit -m "docs(NN): capture phase context"
```

Exactly one commit leaves this step. It takes the whole phase directory: the files `init` created (`NN-TESTS.md` and `NN-DEFERRED.md` are still the unfilled templates) and the prototype scripts and outputs under `NN-EVIDENCE/`, so nothing is left untracked for the coder's scope check to count. No PLAN and no test code exist yet.
