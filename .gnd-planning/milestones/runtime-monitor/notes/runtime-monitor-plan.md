# Runtime gate and replay parity

Plan r6 · December 23, 2026 · [Milestone 22](https://github.com/vasiloglou/gnd-public/milestone/22) · [Issue 477](https://github.com/vasiloglou/gnd-public/issues/477) · [First phase](phase-1-spec.md). The [plan panel](reviews/plan-r1/FINDINGS.md) read r5 at e399420d; r6 repairs its findings and no reviewer has read it. The ruling is in the [plan gate](../001-plan-gate.md). Earlier drafts are in Git.

A gate asks GND before each tool call and lets the call run only on a clear yes. After the call it records what really happened. Replaying the record offline gives the same answers for every call that ran. A blocked request is not in the record, so it can be judged again only by a caller who kept it.

**First result.** A program tries to cancel reservation R01 without checking whether a flight was flown. The gate answers `block` and names the rule, and the tool runs zero times. After the check answers "not flown", the same request gets `allow` and the tool runs once.

## 0. Binding design rules

1. **Only `allow` lets a tool run.** `block`, `undecided`, an exception, a refused input, a slow check and a full disk all mean zero calls.
2. The gate has no policy logic of its own. Milestone 21's checker judges; the gate counts, records and dispatches.
3. The gate writes a call down before the tool runs, so a crash can never hide one.
4. The gate never repeats a call by itself and never claims to undo one.
5. Verdicts keep their source, status and modality. Values are withheld from decisions by default.
6. The [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md) apply.

## 1. Scope, sources and authority

| Source | What it gives |
|---|---|
| [Issue 477](https://github.com/vasiloglou/gnd-public/issues/477) | The three completion criteria, C1 to C3 in section 4 |
| [Milestone 19 close](../../trace-policy-coverage/005-milestone-close.md), [cabin ruling](../../trace-policy-coverage/006-cabin-ruling.md), [flown ruling](../../trace-policy-coverage/007-flown-ruling.md) | 66 cases plus 12 history rows, and the gaps for missing answers. Both policy questions are decided |
| τ²-bench (Sierra Research, MIT), Soteria (Apache-2.0) and the [Soteria paper](https://arxiv.org/abs/2611.17880) | The airline policy: its source, an adapted copy, and the 24 specifications. Credits: [fixture README](../../../../tests/fixtures/runtime_gate/README.md) and [`NOTICE`](../../../../NOTICE) |
| [Milestone 20 contract](../../trace-tool-integration/notes/tool-compatibility.md) | G3 (generated projects hold no operation rules) and the refusal `gnd exp run` owes |
| [Request to milestone 21](interface-from-trace-audit.md) | Every fact this plan assumes about the checker |
| [Recorded airline runs](https://github.com/vasiloglou/gnd-public/blob/6ebb5a2dbb60e19b0fefcbcb5a51850cbe72a04d/reports/airline-425-452/airline-200/findings.md) | 200 sessions and 1,531 calls. The whole history has a failure at 281 calls; only 134 calls fail on their own account |

Owner decisions of December 23, 2026: plan, spec and close approvals are delegated (`auto=true`). Pushing, pull requests, merging, posting to GitHub, certification, release and paid model runs are not. Claude writes all code.

## 2. Contract

### Before a call

`preview` answers `allow`, `block` or `undecided`. It changes nothing in the history. The first matching row decides:

| # | Situation | Decision | Reason code |
|---|---|---|---|
| 1 | The journal is damaged, cannot be written, or belongs to another session, model, set of starting facts or gate settings | block | `journal-refused` |
| 2 | The session has ended | block | `session-ended` |
| 3 | An earlier call is still open | block | `call-open` |
| 4 | Unknown tool, wrong or missing arguments, or a call ID already used | block | `invalid-request` |
| 5 | The call may write, and an earlier write has an unknown outcome | block | `unresolved-write` |
| 6 | The call may write, and an earlier call already broke a mandatory rule | block | `earlier-violation` |
| 7 | The session is larger than the gate's size limits, or either check raised an error, reached its limit, took too long, or gave an answer that is incomplete or not understood | undecided | `check-failed`, with the cause |
| 8 | Any mandatory verdict about this call is `fail`: a trace rule, a precondition, a change rule, a state rule, or one of the walk's own checks below | block | `rule-failed` |
| 9 | Any of these is `unchecked` for this call, or a mandatory rule about its own result is `pending` | undecided | `missing-evidence`, or `needs-result` for the pending one |
| 10 | Otherwise | allow | `rules-hold`, `audit-after` when a named rule waits for the result, or `no-rule-applies` when every mandatory rule is known not to apply |

- A **mandatory** rule is alethic. A deontic rule that fails, is `unchecked` or is `pending` gives a warning beside the decision and never changes the decision or the reason code. This keeps GND's existing meaning.
- **The walk's own checks.** For the proposed call GND's state walk also reports mandatory problems that no rule in the model names. Creating something that exists (`create-freshness`) and removing something absent (`retract-target`) fail: row 8, named by these words. A state after the call that cannot be loaded (`intermediate-unloadable`) is `unchecked`: row 9. Asserting a fact that already holds is a warning. The gate reads the modality and verdict of every entry of the call's step, whatever its kind. A kind it does not know is `check-failed`.
- A duty that must be met by the end of the session (a `requires-later` rule) is `pending` until it is met or the session ends. It does not affect a decision, **once the checker says that the pending rule is such a duty**. Contract r4 says neither the type nor the modality of a pending rule. Until the gate has them, every pending rule counts as a mandatory `needs-result`, so a call that starts a duty is `undecided` and does not run. The type is never guessed.
- **The rule list.** To know that a report is complete, the gate needs each trace rule's ID, type and modality, and each operation's name and whether it declares effects or preconditions. Contract r4 keeps the model private and offers no such list. It is requested from milestone 21 and would also answer the point above. **Part 1b cannot start without it.** Without a list no session opens.
- **Two checks, one decision.** Trace rules, preconditions and state rules all come from one `api.transition(policy, pre, log, proposed=...)` call. If either half fails or cannot decide, the call does not run. A missing trace rule is noticed by comparing with the rule list. In the state half a precondition that holds leaves no entry, so the gate cannot notice that one is missing. It requires the call's step to be there and its `start_state` to be `known`, and relies on the checker for the rest.
- **Unknown starting state.** After an unresolved write GND does not know the state. A writing call is blocked by row 5. A read-only call with preconditions is `undecided` (row 9). Once the write is settled, judging resumes.
- **Starting facts that do not cover a precondition** are refused by the checker when such a call is proposed. That is not the agent's mistake, so the answer is `undecided` with `missing-evidence` and the fact type named, and not `invalid-request`.
- **State rules** speak about the whole state, not about one call. For a call whose operation declares no effects they are left out, because it cannot change the state. For any other call, a state rule that holds before and fails after blocks it (row 8). One that failed already is row 6. One that is `unchecked` after the call makes it `undecided`.
- The gate reads verdicts and never the exit code. A session that follows the policy exits 4 when a state rule uses a computed relation, and must still be allowed.
- Row 7's size limits exist because `max_work` bounds trace rules only. Calls in the log and facts in the population are counted **before** the check starts. The default limits are set from phase 1's time test.
- A blocked or undecided request does not use up its call ID.
- A tool counts as writing unless the host program lists it as `read_only`. Forgetting to list one costs a block, never a silent write. Listing an operation that declares effects is refused when the session opens.
- Row 6 applies to writes only, so the agent can still look things up. Judging every call by the whole history would have flagged 281 recorded calls instead of 134.
- `no-rule-applies` is reported and counted apart from `rules-hold`. In the recorded runs, 41,974 of 44,399 rule verdicts did not apply.
- `needs-result` has one exception. The host may name a rule and a `read_only` tool in `audit_after`. The call may then run, and the rule is judged when the result arrives. Naming a writing tool there is refused.

### Permission to run

An `allow` carries a permit for one call. It is tied to the model, the gate settings, the session, the exact history, the call ID, the tool and the typed arguments. `dispatch(permit, call, tool)` then:

1. blocks, checking in this order: a permit from another gate or session (`foreign`), a call that differs from the one previewed (`altered`), a permit already used (`used`), an older history (`stale`). `preview` freezes its own copy of the call, and `dispatch` compares the call it is given with that copy;
2. takes the session's file lock and keeps it until step 4 is done, then creates the next journal entry. The file system lets only one caller create it, so of two racing callers one wins, even if the lock fails. The loser gets `used` for the same permit and `stale` for another one. If the entry cannot be written, nothing runs (`journal-refused`), the permit is spent and the caller previews again;
3. passes the tool the gate's own frozen copy of the arguments, never the caller's object;
4. records the outcome. If that fails, the caller still gets the result, marked as not recorded. The call stays open until `recover`.

The reason codes in the table, plus `foreign`, `altered`, `used` and `stale`, are the whole list. Refused host actions (`open`, `reconcile`, `recover`, `finish`) raise an error that names the cause. Opening a damaged journal is refused as a whole, so no preview takes place. Opening also checks the empty log once, so a starting population that does not cover the facts a computed relation reads is refused then, with those fact types named, and not at the first call.

Every journal entry changes the history, including those of `finish`, `reconcile` and `recover`. A permit from before such an entry is `stale`, so no tool runs after `finish`. These three also need the session's file lock. While a tool runs they are refused, so nobody can take a running call for a crashed one. The operating system frees the lock when the process ends. A child process that inherited it keeps it, which blocks and never allows.

The first journal entry holds the digests of the model, the starting facts and the gate settings. Reopening with a difference in any of them is refused. The exported log always carries the digest of the starting facts.

A permit lives in one process and cannot be saved or sent. GND's `CheckReceipt` can be reused and stays evidence, never a permission.

### After a call

| What the tool wrapper reports | Recorded | Next writes |
|---|---|---|
| A result that fits the model. A declared field may be absent and is recorded as missing | `succeeded`; rules about the result are judged now | allowed, unless a rule now fails |
| "Refused, nothing happened" | `failed`; the state is as before the call | allowed; a retry needs a new call ID and a new preview |
| Timeout, any other exception, or a result with a wrong type or an undeclared field | `unknown` | a write: blocked until settled. A read: allowed, but rules that need the answer are `undecided` |

A failed check after the call never means the effect was undone. The record keeps the effect and later writes stop.

### Missing data, timeouts, races, retries, interruption

| Event | Behaviour |
|---|---|
| Missing answer | Only calls whose rules need it become `undecided`. The reason names the call and field to look up |
| Slow check | Judged late means not judged: even a passing answer after the deadline is `undecided` |
| Tool timeout | The outcome is `unknown`. The gate does not call again |
| Settling an unknown | The host calls `reconcile(call_id, outcome, source)` once. A different second answer is refused. After `finish` it still records what happened but changes no finding. The agent has no way to call it, and text in arguments or results is never an instruction |
| Two calls at once | One runs. The other must preview again and is judged with the first one in the history |
| Retry after a block | Always a new preview |
| Crash before or during the tool | On reopening, the call is open and everything is blocked. A working file that the entry writer left behind is recognised by its exact name pattern and ignored. The host calls `recover`, which records `unknown`. That does not settle the call; `reconcile` still can |
| Late result after a timeout | Settles the unknown, once |
| End of session | `finish` with `completed`, `aborted` or `budget-exhausted`. `completed` is refused while a write is unresolved, and otherwise accepted with a report of duties that were never met. The same call again returns the same report; a different one is refused |

### What the gate cannot see

- Calls the agent makes without the gate. The gate writes its log as a complete history, so such a call makes that statement false.
- Changes other people or other sessions make in the real system. Two sessions acting on one reservation do not see each other.
- Whether a tool's result, a `read_only` entry or a reconciliation is true. The host program is trusted. Above all, "nothing happened" must be certain: a call recorded as `failed` that takes effect later makes the record wrong, and GND cannot notice.

## 3. Dependencies and artifact homes

**Written against milestone 21's contract r4**, kept here as a [pinned copy](inputs/trace-interface-r4.md) with its commit and digest. Our [reading of it](contract-check.md) lists its effects. Milestone 21 has built the loaders, the call log and the state checks. The evaluator for trace rules, `check_trace` and `TraceSession` come in its phase 2. None of that code is on this branch; it arrives when the coordinating session merges milestone 21. A later contract revision sends sections 2 and 3 back for a check.

What exists already (component index and source, at e7549599):

| Need | Reuse |
|---|---|
| Judging | Milestone 21's checker, over `semantics.transitions` in `src/gnd/transition.py` |
| Create a file exactly once, readable by its owner only | `publish_leaf_atomic` in `src/gnd/artifacts.py` with mode 0600: a hard link that fails when the name exists. `publish_new_files` in `safefs.py` was rejected because its files are readable by everyone |
| A lock that ends with its process | `flock`, as in `src/gnd/evolve/publication.py`. It exists on macOS and Linux. Elsewhere the gate refuses to open |
| A token callers cannot forge or save | The `CheckReceipt` pattern in `src/gnd/api.py` |
| A named refusal for a trace model | Milestone 21's `TraceModelUnsupportedError`, which it also calls in `gnd exp run` |

New: `src/gnd/gate.py`, a Python module above the checker in `tools/gnd_layers.json`. No new command: `gnd check` replays the exported log. Scenarios live in [`tests/fixtures/runtime_gate/scenarios.json`](../../../../tests/fixtures/runtime_gate/scenarios.json).

## 4. Obligations and phase ownership

Phase 1 alone delivers the first result. Phases 2 and 3 are additions the issue and milestone 20 require.

### Phase 1 · Gate one tool call

`src/gnd/gate.py` with preview, permit, dispatch, outcome, reconcile, recover and finish. A fake tool with a call counter, failure injection and crash points. Built in two parts:

| Part | Holds | Starts | Ends with |
|---|---|---|---|
| 1a | Journal, locking, permits, size limits, refusals, and the reading of a report into a decision | After the spec ruling | Tests against a **test double** of the checker, marked as such. Without a checker the shipped module refuses to open a session, so it runs nothing |
| 1b | The connection to the real checker | When milestone 21's evaluator and the rule list are on this branch | C1 and C2a, and the first result |

Part 1a proves nothing about policy. No page, record or message may say that the gate works, or count C1 or C2a as met, before part 1b has run with the real evaluator. Phase 1 has one record, written after 1b.

**C1.** Zero tool calls for denied, stale, altered, duplicate and undecided requests. Two callers racing for one permit, in threads and in processes, cause exactly one call. History bytes are unchanged after a denial. **C2a.** For every prefix of every scenario, `gnd check` on the exported log gives the same findings about each call that ran as the gate recorded. Decisions, blocked ones too, are compared with the labels in the scenario file and never with a second run of the gate's own code.

dvt-obligation {"id":"C1","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"C2a","producer":"phase-1","consumer":"phase-3"}

### Phase 2 · Tools that do not go through the gate

| ID | Deliverable | Exit evidence |
|---|---|---|
| G3 | `gnd codegen` and `gnd conformance` name the operations whose rules the generated project does not hold | Both print the list for a model with operations and nothing for one without. Generated files, digests and exit codes stay the same |
| R1 | Test and documentation of the refusal in `gnd exp run`. Milestone 21 ships the refusal itself in its phase 1 | `test_refusal[exp-run]`: exit 3, `trace:unsupported-reader`, the rule named, and no agent process |
| M1 | Milestone 20's pending entries, compatibility page and contract page follow | Its tests pass with the updated entries |

dvt-obligation {"id":"G3","producer":"phase-2","consumer":"phase-2"}
dvt-obligation {"id":"R1","producer":"phase-2","consumer":"phase-2"}
dvt-obligation {"id":"M1","producer":"phase-2","consumer":"phase-2"}

If milestone 21's phase 1 lands without that refusal, both milestones are merged together.

### Phase 3 · Measure and document

| ID | Deliverable | Exit evidence |
|---|---|---|
| C2 | The comparison of C2a on every committed prefix of the scenarios. With the owner's yes to Q5 also on the recorded runs, where the archived per-call verdicts are the reference | Zero differences. A check that missed its deadline is counted apart and is the only accepted reason |
| C3 | One results page: false blocks, missed violations, undecided, unsupported calls, success with and without the gate, sample sizes, p50 and p99 time | Recorded and written cases are counted apart. Each rate has its denominator |
| D1 | The gate guide from the [documentation plan](documentation-plan.md) and its packaged example | Commands run under the tutorial test |
| D2 | The recommendation on milestones 23 and 25 from the [fixed criteria](follow-on-criteria.md) | Every criterion has a number or "not measured" |

dvt-obligation {"id":"C2","producer":"phase-3","consumer":"phase-3"}
dvt-obligation {"id":"C3","producer":"phase-3","consumer":"phase-3"}
dvt-obligation {"id":"D1","producer":"phase-3","consumer":"phase-3"}
dvt-obligation {"id":"D2","producer":"phase-3","consumer":"phase-3"}

"Success without the gate" can only be read from recorded runs. What an agent would have done after a block needs a live model, which is not authorized, so the page says "not measured".

The archive holds call IDs and verdicts but not the arguments and results of the recorded calls. They come from one public file. Fetching it needs the owner's yes (section 10). Without it, C2 and C3 cover the written cases only and the page says so.

## 5. Documentation and compatibility

The [documentation plan](documentation-plan.md) covers the gate guide, the reference updates and the outline of the end-to-end tutorial. The coordinating session owns the tutorial, the site navigation and `PROJECT.md`. Models without trace rules behave as before.

## 6. Risks and controls

| Risk | Control |
|---|---|
| "Cannot decide" turns into allow | One place builds an `allow`, and only from a complete list of understood verdicts. Tests feed it unknown verdicts, missing rules, errors and lateness |
| The gate and the checker drift apart | The gate has no rule logic. Every prefix is replayed |
| Users believe more than is true | "What the gate cannot see" is in the guide, before the first command |
| Blocks everything, so people switch it off | False blocks and `undecided` are reported per rule. There is no switch that turns `undecided` into allow |
| A slow state check cannot be stopped once it runs | Size limits before the check, and the deadline after it. Tested at the limit. If the time at a useful size is too long, run the check in a process that can be killed, as a plan change |
| Full replay is slow on long sessions | Measured in phase 3 before any optimisation. No target until then |
| Milestone 19's policy cases use counting and alternatives, which trace rules do not have | Phase 1 runs the rows that operations, preconditions and state rules can express, and lists the others as unsupported with the reason. None is dropped in silence |
| The journal holds customer data | Owner-only file access, stated in the guide. Decisions and blocked attempts carry no values |
| A test double hides a mismatch with the real checker | It lives under `tests/`, is written from the pinned contract, and its reports are checked again against the real checker in 1b. The shipped module cannot select it |
| Tests fitted to our examples | The diff review must run one legal session absent from the scenarios |

## 7. Out of scope

A network proxy or MCP server, several tools running at once in a session, locks shared between sessions, automatic retry or undo, freshness by clock time, value origin (milestone 23), repair advice (milestone 24) and plan search (milestone 25).

## 8. Execution, approval and review

1. Done: milestone 21's gate is recorded, the coordinating session gave its go, and this plan follows contract r4.
2. Commit, then one light panel. Three valid reviews are enough; below three, stop and ask.
3. Record the delegated ruling. Then phase 1a, and after milestone 21 is merged 1b, 2 and 3. Each phase has a spec ruling, token capture, one read-only Codex review of the diff (one more after a blocking fix), a refactoring review and a record.
4. A light panel at the close.

Phase 2 shares no files with phase 1. It uses `tests/test_runtime_monitor_consumers.py`, updates the pending test names, and also waits for milestone 21's branch. The component admission check (`ontology_admission.py`) is expected to exit 2 with `ambiguous_scope`; every record says it was not passed.

dvt-mvp {"version":1,"outcome":"A blocked cancellation makes zero tool calls, and the same call runs once after its check","core":["phase-1"],"requirement":"first","command":"uv run pytest -q tests/test_runtime_monitor.py -k first_result","expected":"Zero calls and the rule name on the block, then exactly one call","checkpoint":"first focused run of phase 1b, with the real evaluator"}

dvt-plan-review {"driver":"claude","decision":"owner selected","rounds":[1],"budget":1,"stop":"Stop after round 1; below three valid responses ask the owner"}

## 9. Verification

| Phase | Command | Expected |
|---|---|---|
| 1a | `uv run pytest -q tests/test_gate_journal.py tests/test_public_api.py tests/test_public_transition_api_guards.py` | Mechanics with the test double; no criterion is met |
| 1b | `uv run pytest -q tests/test_runtime_monitor.py` | C1 and C2a, with the real checker only |
| 1b | `uv run pytest -q tests/test_gate_journal.py tests/test_public_api.py tests/test_public_transition_api_guards.py` | Nothing else broke; no criterion |
| 2 | `uv run pytest -q tests/test_runtime_monitor_consumers.py tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py` | G3, R1, M1 |
| 3 | the measurement command, fixed in its spec, and `uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py` | C2, C3, D1 |

`test_gate_journal.py` and the two `test_runtime_monitor` files do not exist yet. Only `test_gate_journal.py` may use the test double. Every phase also runs the guard list in the project rules, `uv run python scripts/test_affected.py` and `python3.13 scripts/components_index.py changed --strict`. `uv run ruff check` has 116 known findings on main; a phase may add none.

The line below covers part 1a, the first work to start. It needs the pinned contract and nothing else, so it lists no edges. Part 1b needs milestone 21's evaluator. It also needs the rule list. Both edges are real but cannot be shown yet, because neither exists here. They are checked when 1b starts, before any code of 1b.

dvt-prerequisites {"version":1,"outcome":"Gate mechanics against a test double of contract r4","input":{"revision":"26918a0e96bc53efba8a20d11266473c993b0ade","path":".gnd-planning/milestones/runtime-monitor/notes/inputs","sha256":"6b3bfc5dca9e5663a7014543096509e7da0aab75a2e0a4395df1c665df61f172"},"command":"uv run pytest -q tests/test_gate_journal.py","edges":[],"adoption":{"mode":"incremental","decisions":[],"consumer":"gnd.gate (new)","application":"none"}}

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which result-dependent calls may run under explicit post-execution audit?"],"requirements":{"first":"uv run pytest -q tests/test_runtime_monitor.py -k first_result","exit":"uv run pytest -q tests/test_runtime_monitor.py tests/test_gate_journal.py tests/test_runtime_monitor_consumers.py tests/test_public_api.py tests/test_public_transition_api_guards.py tests/test_documentation_tutorials.py tests/test_release_docs.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Open questions

Each has a cautious answer that the plan uses until the owner says otherwise.

| # | Question | Answer used here |
|---|---|---|
| Q1 | Which result-dependent calls may run under explicit post-execution audit? | None by default. The host may name single rules for tools it lists as read-only. Never a writing tool |
| Q2 | After a broken rule in the past, may the session write again? | No. It can look things up and end. A later version could let a person clear it |
| Q3 | Does an unresolved write block all later writes, or only those on the same object? | All |
| Q4 | Do deontic ("should") rules block? | No, they warn, as everywhere in GND |
| Q5 | With the owner now. May the public τ² airline results file be downloaded for phase 3? It is `gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json` from `AD1024/tau2-bench` at 11f4d1d9 | Not downloaded without a yes |
| Q6 | Is a Python module enough, without a command or server? | Yes. The gate has to sit inside the program that calls the tools |
