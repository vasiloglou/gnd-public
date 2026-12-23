## Native milestone supervisor

Roadmap wave identifiers repeat across milestones. For an explicitly
approved `dvt-execution` unit, follow the milestone phase guide before the
roadmap instructions below. Resolve `coder_pool.py show --json` privately.
Match each unrestricted tool/model and account explicitly, including on
resume. Keep trials inside both caps. Never use implicit defaults or a
fallback as consent. The examples below describe CLI syntax only.

After the one-use admission, use `git clone --no-local --no-checkout
SOURCE SCRATCH` and `git -C SCRATCH switch --detach BASE` in each authorized
disposable copy. Use separate directories even for a trial of the same
assignment. Give each supervised turn its own required capture and check.
Stamp the brief with `components_index.py brief --write` and guard the
send with `brief --check` as described below. Include NAME/phase-N, the
wave, assignment digest, exact requirements, decisions, lock and limits.
Use only separately authorized tools and commands. For each result run
`codex_gate.py --base BASE --allow FILE --max-added N`, repeating the allow
argument, then the approved focused tests. Reject scope, search or test
failures. Record actual exits privately. With permission, commit the clean
candidate and retain it locally using `git fetch --no-tags SCRATCH
HEAD:refs/dvt-candidates/UNIT/WAVE/TRACK` with a unique destination.
Audit the exact union before landing. Inspect the existing clones on
interruption. A missing result alone cannot establish that work never ran.

For native milestone waves, private refs protect work in progress only.
The independent audit covers every track and the combined candidate. The
owner's adoption marker covers the exact ordered `retain` list. Every
listed commit becomes visible in branch history, including rejected
alternatives. Keep raw sessions and logs out of all candidates. Confirm
permission to retain their contents and metadata before proceeding.

With separate integration permission, start at the clean tip containing
the committed adoption decision. Check the IDs against the reviewed packet.
Use `git merge --no-ff --no-commit -s ours ID...` with the IDs from
`retain` in order. This prepares parents while keeping the decision tree.
Use `git restore --source=COMBINED --staged --worktree -- ':(literal)FILE'`
for each changed file in `results.combined.files`. Supply each literal path
as data. Inspect the staged changes, including deletions and modes, then
commit through the project's normal gates. Check `git show -s --format=%P HEAD`
for the decision tip followed by the exact list. Preserve those parents
through delivery. A squash or cherry-pick loses the candidate proof.
Run `wave-accept` on the landing and commit its receipt separately. A
fresh clone can then check the original trees, assignments, scope, line
budgets, audit answers and decision without the private refs.

# Step 4 — Implement (reference)

Implement makes the locked acceptance tests pass without changing them. It needs `phase_status: plan_approved`, and no code is written while `phase_status` is `gaps_found` until the gap plan is approved.

**Roles.** The supervisor coordinates the resolved coder pool (§1.1), scope and commits.
Use focused red/green results directly; a supervisor, reviewer or handoff does
not rerun the same tests merely to establish independence. Independent code
review is optional, not part of every write round. The validation policy in
`../SKILL.md` supersedes older review/rerun requirements.

## First result on a version 1 roadmap

After the audits below, use `phase_tool.py wave-accept NN 1 --candidate FULL_SHA --run-pytest`
with the required tracks and explicit permission to execute project tests.
The tool runs only the locked `mvp_case` with `--phase NN` in a temporary copy
of the committed candidate. It needs exit 0 and a successful call. A skip,
collection alone or a missing case blocks the fast-forward. Approval, a
review, delegation and an override each leave execution permissions unchanged.

The wave snapshot copies regular tracked files. It omits inherited symbolic
links without reading their targets. Adding, removing or changing a link blocks
the run. Links in tests, the acceptance tree, the current phase or locked inputs
also block it, as do linked Python modules and pytest configuration files.
A project-owned `--phase` selector can use the default planning and acceptance
directories without registering the two plugin settings. The snapshot exposes
its own project root and `src` directory for imports.

At the first checkpoint show the input, action, expected and observed result,
elapsed time, evidence and outstanding obligations. On failure or a missed
checkpoint stop expansion, report the blocker and try the smallest authorized
repair. Audit the repaired candidate before retry. After success, commit
the integration and acceptance receipts. They bind the candidate, first plan,
lock and node. Reuse the proof on retries and gap approval. Add one approved
outcome at a time and keep the original example green.

## 1. Orchestration

- **Test-driven, no replanning.** Implement to the locked tests and approved plan. Simplify the method within those limits. Do not rewrite plans, reopen approved design decisions or change scope or invariants. When a plan detail turns out wrong (a file list, a home, a task split), take the smallest change that turns the locked tests green, and record it as a deviation in the SUMMARY. Only a **critical** issue — a locked test that cannot go green as written, or an invariant (goldens, locked CX, or a project invariant in `.devtools/project.md`) that the plan would break — goes to the user, as one short question with a recommendation, before anything else changes.

- **Budget checkpoint.** At 50% of the phase's time budget (set in CONTEXT), and at every subsequent 25%, stop starting new plans and report: the metric now against `prove.md`, the plans still open, and the proposed deferrals. The user decides. The exemption for work a locked test needs no longer applies: a locked test whose plan is deferred moves to `NN.1` under a DEC. This scope review is the sanctioned exception to the no-replanning rule; record deferrals in `.planning/todos/NN.1-<topic>.md` and the SUMMARY.

- For every declared paid entry point, the launcher calls `rehearsal --check` before it dispatches, including on resume. Compare actual spend with the trial cited by the proven method. See `references/trials.md`.
- **3× stop rule.** If a paid run of a step exceeds its proven `prove.md` cost or time by more than 3×, stop fixing forward. Compare the implemented method with the proven one, replace or simplify it, and tell the user in one line. After any failed paid run, and before the second fix to the same step, write one retro line: "is this still the proven method?" The budget is the method-record row on the same asset; a step also stops with a retro line when it used under a third of that budget while items it was given stayed unprocessed (the driver records `coverage = items reviewed / items given`), and when any previously passing item is lost.

- Plans run in `wave` order; tasks within a plan run strictly in sequence.
- **Optional before admission.** Only on explicit request, use the [dependency-exposure skill](../../dependency-exposure/SKILL.md) on the committed roadmap plans. Ask about shared interfaces, including readers a solo plan may have missed. Check the preview against the actual admission before relying on it. Skip it to continue the usual caller search and manual checks. A refusal ends only the preview. Native milestones keep their own assignments.

- **Hidden forecasts.** If the owner separately selects the [offline experiment](../../dependency-exposure/references/forecast.md), a separate operator keeps the preview and forecasts hidden from the supervisor and workers. Never start a trial, call a model or change dispatch on this instruction. For a renamed sync locate the skill by source in `.devtools-receipt.json`.
- **Admit work before dispatch.** Run `phase_tool.py wave-start NN W` from the registered phase checkout before any adopted plan, direct supervisor task or coder starts. Commit approved plans, their contract and acceptance receipts first. The command creates and names the integration branch. Check out that branch for a solo plan. For parallel plans start tracks from the admitted base, then cherry-pick their commits onto the integration branch. Where branch registration is enabled, register each local integration and track branch with `branch --register NAME --phase NN` before dispatch. Registration-only edits to STATE can remain pending during acceptance. Keep concurrent work within the admitted wave and its track limit. A later-wave task waits even if its inputs appear ready. Never commit provisional work to the phase branch.
- **Optional at first integration.** Only on explicit request, follow the [comparison instructions](../../dependency-exposure/SKILL.md#compare-the-first-candidate-or-a-repair). Before repairs, keep the assembled commit and each track tip with the original preview and admission. Use the supervisor's pinned manifest. Append `--candidate FULL_SHA --stage first --manifest FILE --manifest-sha256 HEX` to the same `wave-exposure` command. Use a separate pin and `--stage repair` for a later observation. If the first evidence is unavailable, append only `--missing-first` and keep it unknown. A refusal ends only this check. Check readers separately and continue normal audits and acceptance.
- When Verify finds a gap, commit the active phase’s `NN-VERIFICATION.md`, enter `gaps_found`, register the added plan and approve the expanded plan set. For that boundary, `wave-start` accepts a new or updated report and a new or appended `NN-DISCUSSION-LOG.md`. Preserve the log’s existing bytes. Commit new search receipts directly under the configured component index’s `receipts/` directory with the exact IDs and contents recorded in the added plan’s approval. Where the index does not set `require_search`, approval binds no receipt. A new receipt named on the added plan’s `searched:` line is then admitted when it was committed with or before the plan’s approval and is unchanged since. Use ordinary, non-executable files for these artifacts. Unrelated product edits block the wave.
- Between waves, `wave-start` also admits append-only edits to the phase's own `NN-CONTEXT.md`, `NN-TESTS.md`, `NN-INVENTORY.md` and `NN-DISCUSSION-LOG.md`. Keep their existing bytes; a rewrite of an earlier line blocks the wave. To amend an approved plan whose wave is not admitted yet (for example to add a file its track needs), edit it, enter `gaps_found`, run `dedup-init NN --gap-plan NN-MM --base COMMIT`, re-approve and commit; the plan-set manifest then records the new digest. A plan of an admitted or accepted wave stays fixed: add a gap plan instead. `wave-start` refuses a wave already admitted with other plan bytes, wave 1 included, and a plan already admitted in another wave. A plan approved before fenced `searched:` examples stopped counting keeps its recorded evidence: approvals replay it as it was read then.
- When `advance --to implemented` reports `dedup: phase branch moved after reviewed integration` and the movement since the last accepted integration touches only the planning folder, test locks and acceptance-test packages, the owner may waive it: record a DEC row and pass `--override DEC-NNN`. The output's `moved_override` and STATE's `dedup_moved_overrides` record the DEC, the two commits and the unadmitted paths. Movement of any product path is never waivable; reconcile it through a wave.
- From the phase checkout, prepare and check each plan audit against the admitted base and its candidate. For parallel plans also audit `NN-wave-W` at the integrated candidate. Run `phase_tool.py wave-accept NN W --candidate FULL_SHA`; for a parallel wave pass a separate `--track NN-MM=FULL_SHA` for each plan. The phase ref moves only after the checks succeed, to that exact commit. Commit the evidence and SUMMARY. Retry interrupted acceptance with the same inputs. If the candidate is already installed, finish acceptance with the original candidate. A subsequent supervisor-only commit is preserved during recovery. To rebuild an unaccepted wave after an empty commit, evidence, branch registration, or a supervisor decision and test re-lock, run once `wave-start NN W --restart` and audit the new candidate against its recorded base. A direct product change must be reconciled before restarting. Each explicit restart retains the previous admission. Keep the candidate branch and reviewed commits available through Verify.
- For an exact rename of another phase’s ordinary Markdown or a duplicate finding from a verified audit, run `wave-accept` with `--propose-override` and the candidate and tracks. It returns the refusal and a `wave-override` marker without moving the branch. Put the exact marker once in the DEC row along with the owner’s reasoning. Use an uncrossed marker in visible prose, inline code, or emphasis. With an existing decision, use the reviewed candidate. To add a decision after admission, append only that row to the integration candidate and audit the resulting commit. Then supply its SHA and `--override --dec DEC-NNN` to accept. The scope covers the phase, wave, admitted base, exact changes apart from the ruling, and the findings. Keep both the integration and acceptance receipts with the audit evidence. Each later wave supplies its own audits. The project’s recovery process handles older hand-advanced branches.
- If the default reviewer is unavailable, follow [the owner substitution procedure](#substitute-reviewer) before accepting the wave. A required panel still requires its own evidence.
- **Parallel plans.** Two or more remaining plans may run concurrently when they are independent: no shared files, and no task in one names a file, module or tool another produces. Each has its own coder session and scope/testlock check restricted to its own files; commits stay one per task.
- **What a plan's `files` may also touch.** A task's `files` list is its scope at `wave-accept`. Before approval, derive a "may also touch" list from a caller grep (`git grep -n '<changed function or module>'`) and put the callers, their unit tests and any shared registry or index the change regenerates into `files`. A hand-written list that misses callers forces a gap plan or a plan amendment later.
- Before the first task resolve the coder pool (§1.1). The supervisor never writes task code itself.

### 1.1 Coder pool and limits

Coders and parallelism are per developer. Resolve them once per Implement session with `${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/coder_pool.py show` (`--json` for a script). A project with neither file below gets the team defaults at the end of this list. The command merges the team file `.devtools/coders.toml` with the developer's local, gitignored `.devtools/coders.local.toml` (a worktree without one reads the main checkout's) and prints:

- **`coders:`** the pool, one line per selected model and account, in preference order, with its `model`, `effort`, `risk` and `env`, and its `stuck_model` when it has one. Each line is a pool you can send tracks to. Prefix the account's `env` to every command of that pool, resume included; a track keeps its account for all its rounds.
- **`parallel:`** `max_tracks`, `max_sessions_per_account`, `capacity` and `effective_tracks = min(max_tracks, capacity)`. Models on the same tool/account share its limit. At most `max_sessions_per_account` concurrent sessions per account and at most `effective_tracks` tracks in total.
- **Assignment.** High-risk and critical-path tracks (goldens, project invariants) go to the first pool entry with `risk = any`; a pool with `risk = medium` takes medium-risk tracks only, and a task stuck there after 2 rounds moves to the first `any` pool (record the move in the SUMMARY).
- **Fallback.** When no configured coder is on PATH, the pool is `claude`. Tell the user in one line and continue with §2.2's Claude Code coder. When the pool is empty (`claude` missing too), stop and ask the user. Check each coder once before its first task with its `--version` flag.
- Team defaults: `coders = ["codex"]`, 4 tracks, 4 sessions per account. Accounts, homes and other personal paths go in the local file only.

In `roles.coders`, use a tool name for its configured default or `tool/model` for a specific model. An explicit model uses the Coded-By model grammar and inherits its tool’s accounts, effort and risk. Repeating the same selection produces one entry per account. An invalid model suffix on a known tool exits 1 as a configuration error. Both files have the same shape, and every part is optional. Tables merge; a value or a list in the local file replaces the team's. The two paths are settings in `.devtools/coder_pool.settings.json` in the project. Never put keys or tokens in either file.

```toml
[roles]
coders = ["codex", "agy"]     # in preference order

[parallel]
max_tracks = 4
max_sessions_per_account = 4

[coders.codex]
model = "<model id>"
effort = "medium"
stuck_model = "<model id>"       # for a round on a stuck task (§2.2)
risk = "any"                     # "medium": medium-risk tracks only
accounts = [                     # local file only; without it, one account named "default"
  { name = "A" },
  { name = "B", env = { CODEX_HOME = "~/.codex-b" } },
]
```

## 2. Per-task loop (red → fix → focused green → commit)

### 2.1 Prompt

Every coder brief names the admitted wave, its base and isolated track, the relevant capability rows, candidate definitions, and the search evidence. Reuse the existing behavior or explain the difference. List each actual new definition for independent audit. Report a competing path to the supervisor before integration.

A coder has no Skill tool and no session context: inline or point to everything. Keep every coder or agent brief under `NN-EVIDENCE/briefs/<task>-<round>.md`, secrets excluded; a brief for a promoted step quotes its method-record row and lists each proven input or tool it drops, with a reason. One task is one red test: the brief names the test, a file allowlist and a line budget, and `${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/codex_gate.py` rejects a round of any coder that touches other files or exceeds the budget (rejected, not repaired). Forbidden in a task unless listed: new flags, config keys or environment variables; fallbacks and broad `try/except`; new helper modules; edits to other tests; refactors. The supervisor never codes a promoted step without a parity test.

1. **Orientation:** "You are implementing task `NN-MM-Tk` of roadmap phase NN. Read the files below before writing anything."
2. **Required reading:** the project's required reading (`.devtools/project.md`), `NN-CONTEXT.md`, `NN-MM-PLAN.md`; plus the `components` skill's `SKILL.md` and the plan's `## Reuse` component ids, with their module paths, so the coder calls them instead of rewriting them, and the `duplicate-of` modules it must not import; for a component the task changes, its `used_by:` callers, which must keep working. A task that adds a module to the project's source package lists `docs/components/COMPONENTS.md` in `files` and assigns the module to a component.
3. **The task** verbatim: `action`, `files`, `read_first`, `acceptance`.
4. **Locked tests** it must turn green (`turns_green` ids and paths): read-only; if one looks wrong, stop and explain.
5. **Hard rules:**
   - unit tests first in `tests/unit/<package>/test_<topic>.py`, seen failing, then the smallest implementation;
   - touch only `files` plus new `tests/unit/**` files; edit an existing unit test file only if it is in `files`;
   - no `importlib.import_module` or `__import__` to route around layering;
   - never touch `pyproject.toml`, `uv.lock` or extras: codex runs offline, the supervisor makes those changes;
   - never edit `tests/acceptance/pNN_*/` or `NN-TESTLOCK.json`;
   - no `TODO`, `FIXME`, `NotImplementedError` or stubs (PG14);
   - solve the class of input, not the examples in the tests: read structured text (JSON, YAML, TOML, source code, paths, command lines) with its parser or an existing reader; keep a regular expression for a flat token whose whole grammar it states (an identifier, a version number); add no branch on one literal name, file or message to turn a test green;
   - the project's hard rules (`.devtools/project.md`);
   - do not commit.
6. **Report back:** the exact output of `verify` and the `turns_green` run.

### 2.2 Invoke the coder

This file is the only owner of the coder command lines. Use the line for the pool's tool, with the pool's `model`, `effort` and `env` from §1.1. Every coder gets the same brief (§2.1) and the same scope check (§2.3).

When the project enables `require_search`, stamp the finished prompt for each
round with the decisions and files it covers. Use the script path from the
project's index settings or the installed components skill. The command lines
below use the synced path. Projects with the check disabled or an older
component index can invoke the coder directly with the same prompt file.

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --write <scratch>/NN-MM-Tk-round1.prompt.md \
  --decision <decision-id> --file <project-relative-path>
```

Put follow-up instructions in the next round's prompt and stamp that file too.
The guard checks the entire prompt, prints its SHA-256 to stderr when enabled
and passes those bytes to the coder. The coder's transcript goes to stdout.
Keep the pipeline's exit status with
`set -o pipefail` when collecting a log with `tee`.

#### codex

```bash
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check <scratch>/NN-MM-Tk-round1.prompt.md --run codex exec -m <model> \
  -c model_reasoning_effort=<effort> \
  -c sandbox_workspace_write.network_access=false \
  --approve-for-me \
  -C <repo-root> --json \
  -o <scratch>/NN-MM-Tk-round1.last.txt \
  - \
  | tee .planning/phases/NN-<slug>/NN-EVIDENCE/codex/NN-MM-Tk-round1.jsonl

${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check <scratch>/NN-MM-Tk-round2.prompt.md --run codex exec resume --last -c model_reasoning_effort=<effort> \
  -c sandbox_workspace_write.network_access=false - \
  | tee .planning/phases/NN-<slug>/NN-EVIDENCE/codex/NN-MM-Tk-round2.jsonl
```

- Network stays off. Relaxing it for one task needs the user's sign-off, noted in the SUMMARY. Pass the `network_access=false` override on every call, resume included: `resume` does not inherit the first round's `-c` flags and falls back to `config.toml`.
- **Stuck task.** A task is stuck when it cannot resolve the same failing focused test, or when codex asks for help. **Ask the user before any round on the stuck-task model** (show the task, the failure and the rounds so far); never start one without their explicit yes. With approval, start a *fresh* round with `-m <stuck_model> -c model_reasoning_effort=<effort>` (`resume` keeps the original model), then return to the pool's `<model>` for the next task. Record the approval and the switch in the SUMMARY rounds table.
- Model ids: the coding model is the pool's `model` and the stuck-task model is its `stuck_model` (§1.1). A pool with no `stuck_model` has none: ask the user which model to use when you ask for the round.
- **More accounts.** A second codex account is a pool entry whose `env` sets its own `CODEX_HOME` (a separate CLI home); it runs the same line with that prefix and the same model. `resume` needs the same `CODEX_HOME`. No other coding CLI writes project code unless the user explicitly asks.

#### agy

  ```bash
  cd <track-worktree> && ${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check <scratch>/NN-MM-Tk-round1.prompt.md --run agy --model <model> --effort <effort> --sandbox --disable-slash-commands \
    -p '{brief}' \
    | tee .planning/phases/NN-<slug>/NN-EVIDENCE/agy/NN-MM-Tk-round1.log
  ```

  - Select an available model with `agy models`. Omit the model or effort flag when the corresponding pool field is empty. Keep the sandbox and the per-round scope check (§2.3).
  - Use a fresh checked prompt for each round. Include the original assignment and the latest failures. If the CLI requests a permission it cannot obtain, report the blocked action to the supervisor.
  - Use `risk = "medium"` to limit Antigravity CLI to medium-risk work (§1.1).

#### qwen

In the track worktree, use the selected provider's trusted environment for the OpenAI-compatible route (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_MODEL` equal to the pool model). The prove runs set `QWEN_HOME` to an isolated directory for each coder. Set `brief` to this round's stamped prompt file. The guard supplies the checked bytes on standard input.

```sh
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check "$brief" --run qwen --bare --auth-type openai -m "$model" --approval-mode auto-edit \
  --max-session-turns 8 --max-wall-time 240s --output-format stream-json \
  -p "Complete the brief on standard input." > "$transcript" 2>&1
```

This route ran with DeepSeek, Qwen and GLM models. Qwen reports exit 55 when its wall-time budget expires. A follow-up is a fresh invocation with the original brief and the focused failure in the input file. Record the model from the stream's initialization event. The process needs provider network access. Run the scope gate and the brief's tests after it exits.

#### kimi

Run in the track worktree using the CLI's configured provider. Set `brief` to this round's stamped prompt file. The guard passes the complete checked prompt as one argument, including trailing newlines.

```sh
${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check "$brief" --run kimi --output-format stream-json -p '{brief}' > "$transcript" 2>&1 </dev/null
```

The measured run used the configured default model. Use this invocation for a Kimi entry selecting the CLI default. A named Kimi model needs its own successful prove run before using that route. Record the actual model when reported, or `default` when unknown. Omit interactive approval flags in prompt mode. Use a fresh prompt containing the brief and failure for a corrective round. The CLI has network access. Check scope and run the task's tests before retaining the work.

#### Claude Code (fallback, or when configured)

```bash
cd <track-worktree> && ${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check <scratch>/NN-MM-Tk-round1.prompt.md --run claude -p --model <model> --effort <effort> \
  --permission-mode acceptEdits \
  --allowedTools "Read Edit Write Bash(.venv/bin/python -m pytest *) Bash(git status *) Bash(git diff *)" \
  --output-format json \
  | tee .planning/phases/NN-<slug>/NN-EVIDENCE/codex/claude-NN-MM-Tk-round1.json

cd <track-worktree> && ${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py brief --check <scratch>/NN-MM-Tk-round2.prompt.md --run claude -p --resume <session_id> --permission-mode acceptEdits \
  --allowedTools "…same…" --output-format json \
  | tee .planning/phases/NN-<slug>/NN-EVIDENCE/codex/claude-NN-MM-Tk-round2.json
```

- A fresh process in the track worktree, never the supervisor session; drop `--model`/`--effort` when empty (CLI default). Take `session_id` from round 1's JSON for `--resume`.
- It has network access (the API needs it), so the per-round scope check (§2.3) is the guard, as for agy. It does not commit.
- Its transcripts go under `NN-EVIDENCE/codex/` (gitignored, listed in `MANIFEST.md`, §5).

### Optional trials beside a primary task

If the owner wants matched measurements, follow the coders skill before
either run. Lock a comparison contract in the common base and keep both
tested edits isolated. Check both tools against the project's enabled
tools and the local pool. Use `--contract PATH` on the authorized trial.
Omit it at import and supply `--primary-tree` with `--primary-test-exit`.
Retain each patch even when it is empty. Read `comparison`
from `coders report --phase-dir FOLDER --json`. A shared task ID alone
does not establish a matched brief.

At the start of Implement, read the developer-local trials table from `coder_pool.py show --json`. Preview the task ids with `coders trial --phase-dir FOLDER --task ID --primary TOOL/MODEL` and tell the owner which tasks, coders and evidence directories were selected. With no trial roster, continue directly to the primary round. A local selection within the cap authorizes the run.

Give the trial the same frozen base, unchanged brief, allowlist, added-line budget and focused test as the primary. Use the trial invocation in the coders skill with this section's coder argv. For Qwen use `{model}` as the argument to `-m` and feed the brief on stdin. For Kimi's proved default use `{brief}` as its prompt argument. A trial may run beside the primary while its reservation counts against the phase cap. After the primary is between tasks, import the result with `trial --phase-dir FOLDER --import-result PATH` and record the manifest. Primary rounds and task commits use only retained primary work. The trial's patch is evidence and is never applied or merged.

Apply the six duties selected in Specify to the actual changed paths. Start
with the first public action and its checkpoint. Reuse the selected component,
parse input once and pass the typed facts to the guarded rule. Exercise the
public consumer on the original case, a legal changed input, and a changed
model with the original input. Record observed outcomes against the locked
expectations, including the bypass control. An external predicate needs the
approved contracts and unavailable-case regression in **Selected repairs** in
`${CLAUDE_PLUGIN_ROOT}/skills/components/references/rules.md`.

### 2.3 Focused verification and scope

For each fix, first reproduce the defect with a focused failing test. Run that
test and directly affected tests after the smallest implementation change.
Reuse the result while relevant code/inputs are unchanged; record command,
result and tested diff/revision. Do not run whole phases, earlier phases or the
full suite automatically after each task, merge or handoff.

Before accepting a delegated fix, read the round's diff, including untracked files. Run `${CLAUDE_PLUGIN_ROOT}/bin/dvt-python ${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/codex_gate.py --base <round-start-commit> --allow <file> … --ignore '.planning/phases/NN-<slug>/NN-EVIDENCE/*' --max-added <budget>` in the track worktree. For a synced project in a subdirectory, run the gate from the project directory and give repository-relative allow and ignore patterns. The scope and line-budget checks honor those patterns (`*` also matches `/`). The component catalog, required searches and configured project rules check the working tree, including unstaged files. The gate prints their outcomes and appends the same line to the active phase's `NN-EVIDENCE/round-checks.log` when project checks apply. Then run `git status --short` and `check --testlock NN`. Preserve unrelated work.
An unexpected edit needs inspection, not an indiscriminate reset or cleanup.
The only full regression run belongs at the end of Verify, after focused fixes.

When the project takes coders, also run the scope gate with the same allowlist, budget and ignore patterns and add `--json`. This read-only measurement supplies the scope exit and `added` count for attribution, including on refusal. Use the full round command above to decide acceptance and record the project checks. Measure seconds from the start of the coder round. After its focused test and the decision about retaining edits, the supervisor runs this command from the phase worktree for every round, including corrective and stuck-task rounds:

```sh
coders round --phase-dir "$phase_folder" --task "$task_id" --coder "$actual_tool_model" \
  --round "$round_number" --outcome "$outcome" --scope-exit "$scope_exit" \
  --added "$added" --seconds "$seconds" --kept
```

Use a project-unique id such as NN-MM-T1 in every round and commit for that task. Choose accepted, scope-refused, test-failed or failed. Use `--discarded` when none of the round's edits survive. If later work discards an earlier round's edits, repeat that row with `--replace --discarded` before the task commit. If the supervisor edits the task itself, including when it takes over discarded work, treat that edit as the next primary round. Measure elapsed seconds, run the same scope gate and focused tests, and log the supervisor's actual tool/model and retention decision before committing. Include its trailer alongside any earlier coder whose edits survived. Stage the phase's coders-rounds.jsonl after collecting the track results. SUMMARY still records stuck-task approvals.

When changing a structured Python reader, identify the reader and its direct
consumer in the diff. Use one reader for the body. For example, exercise a
heading inside captured output, then remove the fence to expose a duplicate.
For an owner-selected pair, run the installed
`phase_tool.py reader-audit --source REL.py --reader NAME --consumer NAME --format json`
from the project root with the actual relative path and module function names.


### 2.4 Corrective work

Reconsider the method before another patch if a repair introduced a blocker
or a reproduced failure exposes the same faulty decision, even on a different
input or after unrelated fixes. Compare the earlier code and trace the rule
to its effect. Check the smallest correction against the failure and a known
good case. Stop expanding once the requirement is met and finish verification.

A failing test drives the next focused fix. Normal fixes within approved scope
do not require escalation because a write-round counter was reached. Escalate
an unresolved repeated cause or a real scope, locked-contract, cost or safety
decision, with a concise failure and proposed action. Never weaken tests.

If the final full regression finds a defect, return to focused tests and report
that result. Do not silently run another whole suite or claim stale coverage.

### 2.5 Optional review

For adopted plans the duplication audit below is mandatory. Additional general code review is optional. If the
user requests review, or there is a concrete correctness concern that inspection
can resolve, use Light advisory review of the scoped diff through
`review-panel` in a panel-required project. In legacy projects, use
`dvtm:phase-code-reviewer` once on the relevant diff. Reuse valid
test results; reproduce only the uncertain behavior with a focused test.

Only actual correctness/acceptance failures need fixes. Style, size and speculative
hardening are logged briefly. Code that breaks §2.1's hard rule on the class of
input is a correctness failure once the reviewer shows one legal input the
tests lack and the wrong result; the fix is the parser, the reader or the
general rule, with that input as its focused test, never a wider pattern.
Without such an input it is style. A reviewer must not create another full-suite,
replay, oracle-validation or evidence-review round.

When a project uses coders, a commit fixing a reproduced review finding carries the trailer from `stamp --repairs ROUND/FN` alongside its coder trailer. Repeat the option for each finding repaired in the commit.

In the ordinary diff inspection, and in any selected independent review,
challenge all six duties against the approved baseline. Trace the first
checkpoint, reader, reuse choice and single decision owner. Compare the
changed-input and changed-model evidence with the independent expected
results. Record each reproduced failure with its public consequence in the
existing findings ledger when reviewing. Resolve missing proof, duplicate
decisions and open blockers before accepting the affected change.

### 2.6 Commit

Commit after the focused tests and the round check in §2.3 exit 0. Cite the round check log in the SUMMARY, including any optional checks it reported as skipped. Stage the task files and new unit tests with `git add <task files + new tests/unit/**>`, then run `git commit -m "feat(NN-MM): <task>"`. Types: `feat|fix|refactor|test|perf|chore|docs`. Never `--no-verify`, never `git add -A`.

When the project takes the coders skill, the supervisor obtains `line` first with `stamp --from-pool TOOL/ACCOUNT`. Add `--pool-model CONFIGURED_MODEL` when multiple models share the account. Use `--model ACTUAL_MODEL` when the round ran a different model. For supervisor edits, use `stamp --tool TOOL --model MODEL`. For each coder whose primary work was kept, add its stamped line with a separate `--trailer` argument. Add the line from `stamp --task TASK_ID` as one more trailer on the task commit. Immediately run the coder check with `--base HEAD~1`. Follow the coders skill if it refuses.

## 3. Locked acceptance tests

`check --testlock NN` covers every file in `tests/acceptance/pNN_<slug>/` (helpers too) and every declared fixture. If a locked test looks wrong, stop and show the evidence. The only way forward: a DEC (test id, problem, replacement) → the user approves → you (not codex) edit the test → `phase_tool.py testlock --phase NN --write --relock --dec DEC-NNN` → its own commit `test(NN): re-lock acceptance tests (DEC-NNN)`, never bundled into a `feat` commit.

In an adopted phase, commit the approved decision and re-lock on the registered phase branch. Restart an outstanding admission at that commit and audit the candidate against the new base. After acceptance, the next wave may start directly. Keep fixture directories declared with --fixture when authoring the lock. Re-locks recognize their new members. If a fixture also counts as product (for example a file under an external oracles directory), record the approved DEC first, put the fixture change on the integration branch, audit and accept it, then write and commit the updated lock on the phase branch before the next wave. A fixture declaration alone cannot authorize product movement.

When a gap plan changes another phase's locked test (phase MM), put the test change on the integration branch and accept the wave. Then, on the phase branch, record the owner-approved DEC row and commit `phase_tool.py testlock --phase MM --write --relock --dec DEC-NNN`. The next `wave-start` and `advance --to implemented` admit that commit when it only appends relock rows naming DEC rows in DECISIONS.md, keeps `created` and `phase`, hashes every listed file and fixture to its committed bytes, and changes no file outside phase MM's acceptance package and declared fixtures. A re-lock inside the track is still refused as a supervisor-owned planning input.

For a project using coders, the supervisor stamps the re-lock commit with its own tool and model, adds the resulting trailer, then checks `--base HEAD~1`.

**Oracle correction.** When an independent check shows that a locked test's helper or expected value is wrong while the product is right (a counterexample run on real data, attached), the supervisor writes the DEC with the counterexample. Such DECs are batched: the user approves them together at the next status line, then there is one re-lock and one commit. A change to what the product must do (a contract change) is never an oracle correction. It keeps the per-DEC gate.

## 4. Project-specific steps

- Steps that depend on the project's own tooling (for example regenerating a generated index and committing it with the change that caused it) follow `.devtools/project.md`.

## 5. LLM, network, secrets, spend

- LLM and other external-service calls take an injected provider; tests use `fake` or replay cassettes, recorded once with the user's approval.
- Never put a secret in a codex prompt or log; keep transcripts under `NN-EVIDENCE/codex/` local and git-ignored. Never force-add transcripts.
- Maintain `.planning/phases/NN-<slug>/NN-EVIDENCE/codex/MANIFEST.md` instead: one row per transcript with its file name relative to the manifest, size in bytes, SHA-256 of the exact file bytes, and task id.
- Sort manifest rows by file name, refresh them after each round, and commit the manifest. For historical files whose names encode no task id, record `unspecified (historical)` rather than guessing. Previously committed transcripts remain in history; do not rewrite it.
- Spend beyond codex and review runs (paid APIs, paid compute) is a `checkpoint:decision` task.

## 6. Summary, pausing, leaving

For committed work, use the full IDs of the approved set before the work
and its measured descendant. Run from the project root

```sh
"${CLAUDE_PLUGIN_ROOT}/bin/dvt-python" "${CLAUDE_PLUGIN_ROOT}/skills/process-phase/scripts/phase_tool.py" status --planning --phase NN --base BASE --candidate TIP --format json
```

Check `ok` and copy `data.estimate_actual` into the summary outside the
plans. Cite `base`, `candidate`, `original_sha256`, `estimate_sha256` and
`approvals`. The state pointer and manifest at BASE must match every plan.
Use the sum across that set, including later waves. A missing range in
one plan leaves that category unestimated. Label partial work. Cite a
shared observation once across summaries and avoid adding it twice.

For each category give `original`, applicable `estimate`, `added`, `paths`
and `ratio`. Check the classification against the project. Git numstat
counts added lines once per destination, including edits in detected
renames (50% similarity). Pure renames and deletions add zero. Separate
the planning folder. Generated, build, dist and plugins directories and
`.generated.` filenames take priority over fixture or fixtures directories,
then test or tests directories and `test_` files. The remainder is source.
Preserve `reason` and `unknown` paths. A ratio requires complete counts
and a known positive ceiling.

Copy `questions` with IDs and consumers for results above twice a positive
upper bound. For example, 9,500 fixture lines against 2,700 raise
`cost-fixtures`. Exactly 5,400 do not. At the next planning decision or
close, explain the difference and how to narrow the method, for example
by reusing a representative fixture. Keep the approved contract and
budget checkpoints intact.

- Record material deviations briefly. One that changes a LOCKED CX, a thesis or a test needs a human gate. DISCRETION choices get a one-line rationale.
- Per plan, write `NN-MM-SUMMARY.md` (`templates/SUMMARY.md`): commits, focused tests/results, material deviations and unresolved failures. Do not create per-round evidence packets. Commit `docs(NN-MM): summary`.
- For a counted WIP commit in a project using coders, stamp the coder or coders who wrote the staged work and immediately check `--base HEAD~1`. Resolve unknown authorship with the owner before committing.
- To pause, fill `.continue-here.md` (include the coder session id and its pool) and commit `wip(NN): pause at NN-MM-T<k>`.
- When the phase continues with another assistant, on another machine or in a later session, also write the branch's hand-off note with the `dev-handoff` skill, where the project has it: a coder session id does not resolve elsewhere, so the note carries the running jobs, the spend so far and the user's instructions for this phase.
- To leave: required acceptance/focused results are current and green, `check --testlock NN` clean, then `advance --to implemented`. Verify reuses these results and performs the one final full regression run; no fresh verifier is mandatory.

### Independent duplication audit for adopted plans

In a panel-required project, the returned command prepares a Full panel digest.
Use `review-panel` with the existing structured audit brief and packet.
Once the coordinator has current evidence from a project-panel round, write
`review/panel-round.json` beside its brief with `round_id` and
`packet_sha256` from that panel round. The checker recomputes the brief's
digest and reads the independent answer directly from the coordinator before
validating the existing audit schema and inventory.

Prepare a fresh round with `phase_tool.py dedup-audit NN-MM --base BASE_SHA --candidate CANDIDATE_SHA --driver codex` (use claude when Claude Code implements). Run the returned argv in the project root. Use full Git commit IDs. The reviewer receives the product diff, inventory and component index. Never forward an implementation conversation. Inspect candidate definitions at the named commit. Use `--round 2` to preserve the original review after a repair. The checker trusts the local review runner and the recorded implementer identity. Commit the full audit directory with its plan.

Run `phase_tool.py check --dedup NN-MM --base BASE_SHA --candidate CANDIDATE_SHA`. A true empty Python inventory records a deterministic result without a model. Other changed product languages require per-file review and explicit definitions, including a reason for a no-additions verdict. Any outstanding duplicate or parallel path requires a repaired candidate and fresh review or a one-line disposition in the plan SUMMARY. Use `dedup-retain: PACKET_SHA256/FINDING_ID reason`; for an individual non-Python definition append its one-based position to the finding ID, for example `FINDING_ID.1`.

### Substitute reviewer

When a project permits single reviews, the owner can approve a specific receipt from a different packet reviewer. Keep the original duplication packet, its brief and the real reviewer identity. A completed review by the default reviewer cannot be displaced.

1. Use a finished `review_tool.py` spec round under this phase’s `NN-EVIDENCE` directory. The brief must name the clean candidate and include the original packet, or a JSON file containing its `base`, `candidate`, `scope`, `packet_sha256`, `inventory` and `files` alongside a file containing its exact product diff. Keep every input available. The reviewer must return the candidate commit, packet digest and complete audit rows in one fenced JSON object, followed by `VERDICT: APPROVE`.
2. On the original candidate, run `wave-accept` with `--propose-override --review-receipt SCOPE=DIR`. Use the plan ID or combined wave ID as the scope and the repository-relative review directory as DIR. Repeat the option for each substitution. Show the owner the proposed reviewer, evidence and any duplicate findings.
3. After approval, append just the DEC row with the exact marker in one commit on the integration branch. Run `wave-accept` again on that commit with the same receipt arguments and `--override --dec DEC-NNN`. Retain the review files. Later waves recheck the recorded receipt automatically.

When upgrading during implementation, identify the reachable commit with the owner-approved plans and run `dedup-init NN --approved-rev FULL_SHA` at plan_approved. Commit the contract. Identical legacy plans can continue without recreating old wave evidence. For an additional plan, run `phase_tool.py advance --to gaps_found` and follow the plan reference to register it, get reapproval and admit its wave. An edited plan also requires a plan-specific base, reapproval and a new admission. An adopted wave can use an earlier producer only after the checker resolves the actual definition in its integrated source.

### Adopt work that predates wave admission

On the active registered phase branch, commit the implementation and approved plans.
Run `phase_tool.py wave-adopt NN --propose` to get the reviewed head and decision
marker. Put that exact marker in the Decision cell of a new owner-approved DEC
in `.planning/DECISIONS.md`. Commit just the added DEC row.

Use `phase_tool.py wave-adopt NN --head FULL_REVIEWED_SHA --dec DEC-NNN`.
For version 1, add `--run-pytest` with separate permission to observe the case
on the reviewed head. A retry can reuse the bound receipt. Then run
`phase_tool.py advance --to implemented` before making any further commits.
Commit the adoption receipt with the state transition. The receipt binds the
reviewed commit, approved plan set and DEC and states that adoption ran no wave
audits. Verify and Close require the committed receipt to remain intact.
