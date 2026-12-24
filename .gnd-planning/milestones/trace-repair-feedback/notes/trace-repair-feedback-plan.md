# Repair feedback and partial results

Draft r3 · December 23, 2026 · [Milestone 24](https://github.com/vasiloglou/gnd-public/milestone/24) · [Issue #479](https://github.com/vasiloglou/gnd-public/issues/479) · [First phase](phase-1-spec.md). Replaces draft r1 of December 13 (Git history, e7549599). r3 answers the [first review round](reviews/plan-r1/FINDINGS.md).

A failed check tells an agent what broke. It does not tell the agent which policy sentence it broke, or that the same rule failed last time. This milestone builds that feedback for open sessions, reports an incomplete attempt without softening its rejection, and prepares, but does not run, the trial that would show whether the feedback helps.

**The benefit will not be measured here.** The owner approved zero spend for the live trial. This plan also shows that too few independent tasks exist for a reliable answer (section 6).

## 0. Binding design rules

- Preserve three-valued verdicts, source, status, modality and provenance.
- Report and feedback formats keep their bytes. New information goes into a separate document.
- Hints carry model text and positions, never population values.
- Use the established readers and `ModelIndex`. Keep the refusal order of existing commands.
- The [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md) apply.

## 1. Scope and sources

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this work (issue items G8 and G9). Inputs delivered since r1:

| Source | What it gives |
|---|---|
| [Milestone 19 close](../../trace-policy-coverage/005-milestone-close.md), [cabin ruling](../../trace-policy-coverage/006-cabin-ruling.md) | `tests/fixtures/trace_policy/cases.json`: the exact failing rules per case. An unlisted payment method fails the membership rule and the balance rule, and feedback should name the missing method first |
| [Milestone 20 contract](../../trace-tool-integration/notes/tool-compatibility.md) | Gap G5: a finding on a step carries no source, status or quote, and a finding about an effect has no rule ID |

## 2. Contract

What exists today, read from the code at e7549599:

- A constraint may declare `remedy` and `provenance.user_quote`. `gnd check --rule-ids` prints the remedy. No session feedback carries the remedy or the quote.
- Preconditions and dynamic rules have a source, status and provenance, but the schema gives them no `remedy`. An effect has none of these; its operation has a source and status.
- Session feedback for a transition case is closed. A step row holds step, operation and outcome (`TransitionStepFeedback`); the case row adds the band and, in version 7, unmet walk floors. Constraint feedback is open: it names the rule and the offending facts.
- The model digest does not cover operations. A transition report carries a separate `operations_digest`.
- `best_key` ranks attempts and breaks ties by the earliest attempt. A session stops when the same candidate returns with the same verifier signature (`RecurrencePair`). The same rule failing on a *different* candidate is not detected.

What this milestone adds:

| Part | Contract |
|---|---|
| **Sourced hints** | `build_hints(report, model, audience=...)` takes the JSON document of `gnd check` or `gnd.api.check`, not the internal `CheckReport`, and returns a separate document, `gnd-repair-hints/1`. It refuses a report whose model digest is missing or differs, and a transition report whose `operations_digest` is missing or differs. The document repeats the check's exit code, so an empty hint list cannot look like a pass. Each hint names the rule, verdict, modality, source, status, quote and declared remedy |
| **G5** | A precondition or dynamic-rule finding is joined to its rule by operation and rule ID. A finding about an effect has `rule: null` and carries its operation's source and status, marked `basis: operation`. A frame finding has no source and says so |
| **Three values** | `fail` and `warning` are violations. `unchecked` is `undecided`, asks for the missing evidence and never claims a violation |
| **Audience** | `candidate` accepts snapshot check reports only, and omits rules the model assigns to another owner without saying so. It refuses transition reports, because that feedback is closed. `operator` sees all. Customer disclosure mode refuses both |
| **Order** | Model order, unless the caller declares that one rule comes before another. A dependent hint then names the rule to repair first. No order is guessed. For a candidate, a prerequisite owned by someone else is dropped, and no error names it |
| **Repeated failure** | Counts how many attempts in a row the same rule failed, whatever the candidate. An undecided or unevaluated attempt neither adds to the count nor clears it. It changes no verdict, ranking or stop |
| **Incomplete attempt** | A read-only view of a session whose attempts are all committed. It replays the evidence, then reports the disposition, the best attempt and that attempt's unmet rules. `accepted` is true only when the terminal result says so and the replay agrees. A session stopped between attempts has no terminal result: disposition `null`, `accepted: false`, and a null best attempt if none qualified. A session stopped *during* an attempt is refused with that reason, because its evidence is not committed. An unknown run is refused before any directory could be created |

## 3. Files

New modules hold the work: `src/gnd/exp/repair_hints.py`, `src/gnd/exp/incomplete_attempt.py`, `tools/repair_trial/`. No command is added, because no one has shown that agents benefit; the parts are Python functions marked experimental.

Shared files that must change, with milestone 21 editing nearby:

| File | Change | Overlap with milestone 21 |
|---|---|---|
| `tools/gnd_layers.json` | Two module rows | Possible, additive |
| `dev/components/**` | Regenerated index and new entries | Certain; regenerate after a merge |
| `docs/reference/python-api.md`, `capabilities.md`, `formats.md` | One section, one row, one row | Possible, additive |
| Import, identity and disclosure inventories, if a guard test names the new modules | Rows for the new modules | Possible, additive |

Not touched: `transition.py`, `checker`, `payloads.py`, report schemas, the model schema, `session_*.py`. If the work turns out to need one, the coordinating session is told first.

## 4. Phases and criteria

The IDs follow the three criteria of issue #479.

| Phase | Deliverable | Criterion |
|---|---|---|
| 1 · Sourced hints, repeats and incomplete attempts | The two modules, tests and their reference section | **C2.** Ranking on ties is stable and unchanged. Closed feedback and existing report bytes are unchanged. No population value, and no rule of another owner, reaches a candidate hint. A rule failing on changing candidates is detected. An incomplete attempt stays rejected |
| 2 · Trial protocol and dry run | Protocol, task set, runner, cost estimate, the public guide | **C1.** Splits, outcomes, budgets, stopping rules and the minimum useful gain are fixed and bound by digest before any run. The sample-size calculation is published with its stop recommendation |
| none | | **C3.** Compare the three arms on authorized matched attempts. **Not dischargeable now**: no spend is approved |

Phase 2 needs phase 1. A dry run uses a scripted stand-in to test the runner. Its output is labelled as such, reports no rate and is not evidence about agents.

## 5. Documentation

Phase 2 ships a how-to guide: read a hint, handle a repeated failure, inspect an incomplete attempt, and what is not known about the benefit. Phase 1 adds the reference section and the format row. Every documented command runs in a test. The coordinating session owns `PROJECT.md`, navigation, release notes and the tutorial, and receives the entries for them.

## 6. The trial, fixed before any evaluation

| Item | Value |
|---|---|
| Unit | One task. All its attempts and all three arms stay in one split |
| Arms | A: current open constraint feedback. B: A plus hints. C: B plus an escalation notice once a rule has failed in two attempts in a row |
| Primary outcome | Compliant completion within budget: every policy rule passes **and** the task's required end state is reached. A refusal to act, an exhausted budget, an invalid reply and an undecided verdict all count as failure |
| Primary comparisons | B against A and C against A, paired by task, exact McNemar test, two-sided, 0.025 each |
| Secondary | Repeated violations, attempts, tokens, undecided results. Reported with intervals, no claim |
| Minimum useful gain | 15 percentage points in compliant completion |
| Harm limit | Zero unauthorized acceptances and zero disclosure leaks. One of either stops the trial |
| Per run | At most 4 attempts, 4,096 output tokens an attempt, 40,000 tokens in total |
| Stopping | Harm, the spend cap, or all assigned tasks done. No early look at benefit |
| Missing data | Every assigned task is counted. A provider error is retried once, then counts as failure |

**Sample size.** With 35% of tasks changing outcome between two arms, 153 independent tasks give 80% power for a 15-point gain (exact test). That becomes 108 tasks if the share is 25%, and 197 if it is 45%. The 35% is an assumption; nothing has measured it.

**What exists.**

| Pool | Independent tasks | Use |
|---|---:|---|
| τ²-Airline recordings on the local branch `codex/airline-research-archive` | 50, of which 34 broke a rule in at least one of four runs | A recorded run cannot be continued with new feedback. The simulator is outside this repository |
| Failing cases in `tests/fixtures/trace_policy/cases.json` | 47 written cases over 31 rules | Written to test rules, and related to each other. Development only |
| Six failures reported by Soteria | 6 | Pilot anecdotes only |

Fifty tasks reach 80% power only for a gain of about 26 points. **Recommendation: do not run a confirmatory trial until about 153 independent tasks exist.** A small paid pilot could measure the share of tasks that change and the real token use. It could not show that hints help.

## 7. Exclusions

Changing acceptance, default disclosure, ranking or stopping. Executing any part of an incomplete attempt. New model syntax for remedies or rule order. Hints for transition cases inside a session. A command-line surface.

## 8. Approval and close

Approvals are delegated under `auto=true` ([limits](auto-intake.md)). Each phase has a spec ruling, a token-capture check, focused tests, one Codex diff review with an unseen legal input, a refactoring review and a record.

The milestone closes only when C1, C2 and C3 have evidence, or when **the owner personally** rules on C3. The delegation does not cover that ruling, because it would convert an unmeasured benefit into a finished milestone. When phases 1 and 2 are done, a light panel reviews the readiness package and the record offers the owner two choices: close with the benefit unmeasured, or keep the milestone open until a trial is funded. Until then the milestone stays open.

## 9. Verification

Each phase runs its own tests, `uv run python -m pytest -q tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py`, the structure guards of the project rules and `uv run python scripts/test_affected.py`. `uv run ruff check` reports 116 findings on main; the number must not grow.

| Risk | Control |
|---|---|
| A value leaks through a message, binding, locator or model text | Hints never read messages, facts, bindings or values. A test plants a marker in every value slot of real reports and searches the output |
| Hint and report disagree about the model or its operations | Both digests are checked before a finding is read. A test edits only a precondition's quote |
| A repeat counter is taken for the session's own stop | Separate name, no import from the runner, a test that dispositions do not change |
| A dry run is quoted as evidence | The result file carries `evidence_of_benefit: false` and no rates |

dvt-close {"phases":["phase-1","phase-2"],"questions":["What improvement, sample size and spend would justify enabling hints?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_repair_hints.py tests/test_incomplete_attempt.py tests/test_repair_trial.py tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Questions for the owner

| Question | Conservative answer used here |
|---|---|
| What improvement, sample size and spend would justify enabling hints? | 15 points, 153 independent tasks, spend not approved. Hints stay opt-in |
| Should reports themselves carry source, status and quote (G5)? | No. A separate document; report bytes unchanged |
| May a candidate see hints for transition cases? | No. That feedback stays closed |
| Should the model declare that one rule comes before another? | Not now. The caller declares it |
| Close with the benefit unmeasured, or keep open? | Keep open until the owner decides |
