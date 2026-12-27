# Soteria and verified agent plans: what gnd is missing

Comparison of gnd with *Soteria: Formally Verified Planning with Runtime Enforcement for Safe LLM Agents* ([arXiv 2611.17880](https://arxiv.org/abs/2611.17880)). Tracking issue: #425.

**This is a snapshot from December 9, 2026.** It describes gnd at `69abaffb`, before any of the work it proposes. GND 0.8.0 has since added trace rules over the history of tool calls, an audit of a call log and a gate that decides before each call, so the "gnd today" and "missing" sections below no longer describe the current release. See the [0.8.0 release notes](../docs/release-notes.md) for what shipped.

**How this was produced (2026-12-09).** The paper's abstract and HTML version were read through Section 6 and the start of Appendix A; Appendix B–C numbers came from summaries. Code read: [TrustedAgents/Soteria](https://github.com/TrustedAgents/Soteria) at `63fa3b3` and [alok/soteria-lean](https://github.com/alok/soteria-lean) at `95d943d`. gnd was read at `69abaffb`. Nothing was run. Key claims were checked against the source: Soteria's `STATUS.md` (specs hand-written, policy-to-spec "Not started"), `verify/spec_guard.py` and `verify/dafny/emitter.py`; gnd's `representation-format.md` (positive conjunctive preconditions, "audits a log") and `src/gnd/exp/session_eval.py` (`required_ops`, `forbidden_ops`).

## Code

- **[TrustedAgents/Soteria](https://github.com/TrustedAgents/Soteria)**: the authors' code (Apache-2.0, v0.1.0, one squashed commit `63fa3b3` dated 2026-12-07). About 35k lines of library code and 31k lines of benchmark harness for τ²-Airline, τ²-Retail and Toolathlon. It uses Z3 4.15, Dafny 4.10 and DSPy 3.0, and has about 880 tests.
- **[alok/soteria-lean](https://github.com/alok/soteria-lean)**: a third-party Lean 4 port, unrelated to the authors (one commit, 2026-11-18). It proves 282 theorems with no `sorry`, including that blocking or approving a call before it runs is sound and that the strict monitored mode stays safe. Its `docs/PAPER_MAP.md` cites modules and theorems that are not in the repository (`Verify/VCGen`, `Soundness`, `static_policy_soundness`). Its useful part is the "eight formal tensions" section, which lists weak points in the paper.

## What Soteria does

1. **Policy specs over the agent's trace.** These are first-order formulas over the tool-call log: `ForAll`/`Exists` over calls, `HappensBefore`, `ValueFlows` (provenance: "the refund amount must come from a `get_reservation` output"), and relational constraints. Specs are classified as **safety** (checkable before a call) or **liveness** (checked at the end, e.g. "re-read the file after writing it"). Each spec carries a `desc` (the policy text) and a `fix` (a repair hint for the LLM). The paper used 24, 33 and 41 specs per domain.
2. **Tool contracts.** Each tool has `requires`/`ensures`.
3. **Plans as guarded transition systems.** These are written in a restricted Python DSL with `@state`, `call`, `goto`, `if/elif` guards, `accepting(...)` and `halting(...)` terminals, `llm_eval(..., ensures=...)`, `for_each`, and `match invoke(subplan)` returning `accepted(out)` or `halted()`. Plans must be acyclic; loops are unrolled (bound 5).
4. **A library of pre-verified sub-plans** (cancel, refund, and so on) with contracts. The planner composes them like tools. Sub-plans raised the share of plans that verify on the first attempt from 23% to 48.5%.
5. **Static verification before anything runs.** The plan is compiled to Dafny (Z3 as fallback). It checks three things: each call's precondition holds under its guard; progress (every state is reachable and its guards cover every case); and policy compliance, expressed as assertions over ghost state (call logs, a step counter and a provenance map). Each verification condition is tagged so a failure maps back to a state, action, spec and fix hint.
6. **A repair loop.** Formatted diagnostics go back to the LLM, with escalation when the same error repeats, for up to 8 retries. When no plan verifies, it keeps **the plan with the most verified specs** and shows the unverified specs to the executor as warnings.
7. **Runtime enforcement.** `SpecGuard` evaluates every safety spec on the concrete trace plus the proposed call **before the call runs**. A blocked call returns feedback, and a "worklist" view of the plan steers the executor to another branch. Liveness specs are checked at the end, with up to 5 recovery steps. A strict mode allows only transitions the plan enables.

**Results (Table 2 of the paper):** 100% policy conformance with 0 violations on all 12 model and benchmark cells. Success gated on zero violations averages 1.7× the best baseline (NeMo Guardrails, AgentSpec, Agent Behavioral Contracts, no guardrail). For example, Airline with Opus 4.6 scores 88% against 56%, and Retail with Opus 4.6 scores 90.4% against 46.5%. The ablation shows that most of the conformance gain comes from the runtime monitor, which takes it from 80% to 100%.

**What the code does not deliver yet**, per `STATUS.md` and `improvements.md`:
- **Specs are hand-written.** The repository has no policy-to-spec LLM pipeline, although the paper describes one. It also has no clause-to-spec traceability and no coverage report. All three are listed as "Not started".
- **Value-flow failures only warn.** In the worklist mode they are logged and never block.
- **Provenance is tracked per action, not per call**, so one lookup's value can pass for another's.
- **Dafny cannot prove** preconditions that depend on fields of opaque tool results.

## What gnd does today (gnd-public `69abaffb`)

- **Plan mode** (`gnd check --pre --steps`, `api.transition`). This is a concrete, linear list of operations with `preconditions`, `effects` (`create`, `assert`, `retract`), `dynamic_rules` and `frame`. Every intermediate state is checked against all invariants.
  - Preconditions are positive conjunctive atoms only. Comparison and absence move to `guarded` constraints over states.
  - "No step aborts": gnd *audits a log* and does not execute anything.
  - The evaluator is gnd's own; no SMT solver checks plans.
- **Sessions** (`gnd exp run`): a bounded generate → check → feedback loop with named outcomes. `required_ops` and `forbidden_ops` test only whether an operation is present, not the order of operations.
- **Spec authoring that is stronger than Soteria's code:**
  - The CSDP dialogue never asserts on its own behalf: every constraint carries `source`, `status`, `modality` (alethic or deontic) and `provenance`.
  - `gnd-formalize` builds a **claim ledger** that ties document spans to constraints, with an independent reviewer.
  - Other tools: `gnd coverage`, anchors, `gnd evolve preview`.

## What gnd is missing

| # | Soteria capability | gnd today | Gap |
|---|---|---|---|
| G1 | Trace specs: happens-before, ∀/∃ over calls, relational | Ordering only through state (a precondition needs a fact that an earlier step asserted); presence-only `required_ops`/`forbidden_ops` | **Large.** There is no trace logic. A policy like "every cancel is preceded by a no-flown check *on the same reservation* that returned true" must be modelled as fabricated state facts. |
| G2 | Value flow / provenance ("amount derives from `get_resv` output") | Provenance only for data (document anchors, composition lineage), not for values passed between steps | **Large.** A walk binds literal scalars and records no origin for them. |
| G3 | Liveness obligations ("read back after write") | None | **Medium.** These can be checked at the end of a walk. |
| G4 | Plans with guards, branches, terminal `accepting`/`halting` states | Linear walk only | **Large.** gnd checks one path. Soteria proves every path of a plan before any tool runs. |
| G5 | Static or symbolic verification over all inputs (Dafny/Z3) | Concrete evaluation from one pre-state | **Large.** gnd cannot say "this plan is safe whatever the tools return". |
| G6 | Sub-plan library with contracts, verified modularly | None (operations are atomic) | **Medium.** Composite operations with pre/post contracts are missing. |
| G7 | Runtime gate before each call, with recovery to another branch | `api.check` gates final outputs; no gate per call | **Large for agent use.** The pieces exist (`transition` on a one-step walk), but there is no streaming monitor API. |
| G8 | Partial verification with ranked fallback | Accept or a named failure | **Small.** Add "best partial plan, with unmet rules listed". |
| G9 | Repair hint attached to each rule (`fix=`) and escalation when an error repeats | Rule ids and remedies (report v15); `feedback.json` is closed by design | **Small.** gnd's recordings show that no small model fixed a band-1 failure from feedback, which is evidence that richer hints help. |
| G10 | Safety vs liveness classification per action | — | Follows from G1 and G3. |

**Where gnd is ahead, and should stay ahead:** the source-to-constraint claim ledger and coverage; alethic and deontic grading with a provenance that cannot be defaulted; the three-valued *indeterminate* band (Soteria's code has no equivalent in its public API); multi-backend export (Lean, PyRel, Soufflé); and a checker kernel verified with Nagini. Soteria's own roadmap asks for policy-to-spec translation with human review and a coverage metric, which is what gnd's authoring stack already does.

## Proposed improvements, in order of priority

1. **Trace predicates in the walk grammar (G1, G2, G10).** Treat the walk as a trace: steps are numbered, and each step records its operation, bindings and, optionally, its result. Add a constraint family `trace` with `forall_step`/`exists_step`, `before(a, b)`, binding equality across steps, and `derived_from(binding, step.result)` once results are recorded. Keep it finite and decidable, since a walk is a finite log, and keep it three-valued. Verbalize these constraints like any other. Classify each one as safety or liveness automatically.
2. **A runtime gate API (G7).** Add `gnd.api.Monitor(model, pre)` with `check_next(op, bindings) -> verdict` (no state change), `commit(op, bindings, result)` and `finish() -> liveness findings`. It reuses the transition kernel one step at a time, uses the same bands, and is cheap because it uses no SMT. This turns gnd from a log auditor into a guardrail that an agent harness or an MCP proxy can call.
3. **Liveness at the end of a walk (G3).** Add `eventually` and `after(a) eventually(b)` obligations, reported as their own finding kind.
4. **Rule-level repair hints and escalation (G9).** Add an optional `remedy` text per constraint (with provenance), shown in open-mode feedback. Add escalation when the same finding repeats across attempts. Measure it on the recorded small-model sessions, where 6 of 20 rejections were band 1 and none were fixed.
5. **Composite operations (G6).** An operation whose body is a walk over other operations, with declared preconditions and effects. Check it once, then reuse its contract in parent walks. This is the gnd form of Soteria's sub-plan library.
6. **Branching plans and symbolic checking (G4, G5): research, last.** Either enumerate the paths of a small guarded plan concretely (cheap, finite), or export walk and trace constraints to Lean or Dafny or Z3 for all-input proofs. Start with path enumeration. Full symbolic verification is where Soteria's own code is weakest (opaque tool results, no counterexamples from Dafny).
7. **Partial-verification fallback (G8):** in sessions, return the best attempt together with its unmet rules when the budget runs out.

## Suggested next steps

- Read the paper's Sections 2–4 and Table 1, and the code in `src/soteria/verify/language/core.py`, `verify/spec_guard.py`, `verify/trace.py` and `benchmarks/tau2-bench/airline_specs.py`.
- Prototype at no cost: hand-encode the τ²-Airline policy (`benchmarks/tau2-bench/plans/airline/policy.md`) in gnd today. Record which clauses need trace predicates, value flow or liveness. That count sizes G1–G3.
- After items 1 and 2 exist: replay Soteria's recorded τ² traces through a gnd monitor and compare block decisions with `SpecGuard`.
- Keep gnd's own strengths in any design: provenance and status on every new constraint, three-valued verdicts, and claim-ledger coverage from policy text to trace constraints.

## Z3 and Dafny verification: what to copy, and what not to

**Recommendation: copy it last, and not as Dafny.** In the paper's own ablation, static verification adds little. The runtime monitor does most of the work.

### What Soteria does

- **Compilation** (`src/soteria/verify/dafny/emitter.py`). Each plan becomes one Dafny method, `ExecutePlan`.
  - Tools become `{:axiom}` methods with `requires` and `ensures`. Their contracts are trusted, not proved.
  - Ghost state (`ghost_state.py`) holds per-action call logs, a step counter and a provenance map.
  - The plan is one `if cur_state == N` block per state, in topological order.
  - Policy specs become quantified assertions over the call logs at accepting states. `HappensBefore` compares `.step` fields, and `ValueFlows` checks membership in the provenance map.
- **What Dafny/Z3 proves for every tool result.**
  - Each call's precondition holds under its guard.
  - Progress: every state is reachable, and its guards are exhaustive.
  - Policy compliance on accepting paths.
  - When the Dafny binary does not start, plain Z3 is the fallback (`verify/progress.py`).
- **Diagnostics.** Each assertion carries a `// @vc{spec, state, action, msg, fix}` tag. `driver._parse_dafny_errors` maps Dafny error lines back to these tags, so the LLM gets the state, the spec and a fix hint.

### What it buys (paper Table 3, τ²-Airline, 8 retries)

| Configuration | GPT success / conformance | Gemini success / conformance |
|---|---|---|
| Flat plan | 44 / 74 | 32 / 54 |
| + static verification | 46 / 80 | 32 / 56 |
| + sub-plans | 50 / 80 | 38 / 58 |
| + runtime monitor | 60 / 100 | 62 / 100 |

Static verification adds 0–2 points of success and 2–6 points of conformance. The monitor takes conformance to 100%. These figures come from the paper's HTML version; check them against the PDF before quoting.

### Where it is weak in the code

- Dafny cannot prove preconditions that depend on fields of opaque tool results (`CLAUDE.md`). The τ² `book_flight`, `cancel_flight` and `update_flights` plans fail for this reason, and these are the hard cases.
- The Dafny path gives no counterexamples. Only the Z3 fallback does.
- Provenance is tracked per action, not per call. A value from one lookup can pass for a value from another.
- Loops are unrolled to depth 5. Soundness depends on faithful tool contracts.
- The third-party Lean port (`alok/soteria-lean`) proves the runtime monitor sound, not the static verifier. The verifier proofs listed in its `docs/PAPER_MAP.md` are not in the repository.

### Where gnd stands

- Walks are checked by gnd's own concrete evaluator from one pre-state.
- Z3 and MiniSat appear only in rule discovery (`src/gnd/discover/solver_completion.py`).
- The checker kernel was verified with Nagini. That guarantees the checker is correct, not that a plan is safe for every input.
- The Lean export emits obligations as `sorry` templates.

### If gnd adds it

1. **Use bounded Z3 checking, not Dafny.** gnd's world is finite populations and finite walks, which suits bounded model checking.
   - Encode one operation as a relation from the state before a step to the state after it: preconditions, retracts before asserts, and a frame for everything else.
   - Unroll the relation to the length of the walk.
   - Ask Z3 for a pre-state, or for tool results, that breaks an invariant or a trace rule.
   - The result is a concrete counterexample population. That fits gnd's reports and `why-not` better than Dafny's pass/fail.
2. **Add it after trace predicates and branching plans exist** (items 1 and 6 of the proposal). Until then, little remains for it to prove that concrete walk checking does not already cover.
3. **Keep three-valued verdicts.** A Z3 timeout or `unknown` maps to band 4, *indeterminate*, never to a pass. Soteria has no equivalent.
4. **Start with path enumeration.** For small branching plans, checking each path concretely gives the same answer at no solver cost. Use Z3 when tool results must stay symbolic.
