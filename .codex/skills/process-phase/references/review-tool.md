# The review helper

The milestone workflow requires an independent reviewer in a different harness
for the plan, every phase diff and the milestone close, and allows one over a
spec or a pull request. `scripts/review_tool.py`, beside this skill, is the
default instrument for all of them: it writes the brief, runs the reviewer, and
keeps the findings ledger. A project whose `references/project.md` names an
instrument of its own uses that one; a project that takes this one names it
there, with any settings it changed. Below, `<skill>` is this skill's folder in
the project, for example `.claude/skills/process-phase`. A request to review a
pull request is taken by the `review-pr` skill, which runs these steps in order
and follows this file.

Using the helper is not consent to a review. The owner's choice of instrument,
and of a paid model, still comes first (`review-convergence.md`, the project's
plan-review bar); the helper only makes the chosen review the same every time.

## Projects using the review panel

Set `panel_policy` to `required` in the project's
`.devtools/review_tool.settings.json` to use the shared panel. Configure
`panel_coordinator` with a project ID and absolute database and witness paths.
Required mode checks coordinator evidence and refuses legacy launch, status
and posting. Activation requires live qualification and verification in both
profiles.

### Which assistant answers for a seat

A seat takes part in a project panel only through a coding assistant whose
version, read-only isolation and effort are recorded. A direct chat request
does not qualify.

| Seat | Default route | Project panel |
|---|---|---|
| `codex`, `claude`, `kimi`, `agy` | its own CLI | allowed once qualified |
| `glm`, `qwen`, `deepseek` | direct chat API | refused, `raw_chat_route` |

These results are the same in Light and Full. They come from offline tests and
qualify no live seat. One refused seat stops the round before any launch. Every
seat's outcome is reported and none counts toward the quorum. A model outside
the assistant's families gives `model_incompatible`. A missing version,
digest or effort limit gives `route_evidence_missing`.

To keep a refused seat, pin one of the CLIs for it and qualify that pin in
both profiles. Then have the owner accept it and activate the panel again.
Each seat needs a different model.

```python
pin = old._replace(transport="cli", cli_driver="codex", backend=None,
                   endpoint=PANEL_ENDPOINTS["codex"], model=approved_model,
                   client_version=installed_version)
```

Set the credential mode and the adapter, launcher and policy digests for the new
CLI too. Give the plain version number, such as `2.1.355`. The round's
`routes` and the synthesis then show the seat, the harness and the model
that answered. Single reviews with `run --reviewer glm`, `qwen` or `deepseek`
keep their API route. Qualification and verification rounds can still use one,
and their routes show `chat_api` as the harness.

Set `panel_minimum` to require 3 to 7 distinct valid reviewers (default 3).
For a higher minimum or reserve seats, the trusted runner supplies the budget
when the owner authorizes the exact project grant. This example holds one of
the seven qualified recipients in reserve for a four-review minimum.

```python
budget = PanelBudget(minimum=4, alternates=("deepseek",), max_attempts=7,
                     costs=approved_seat_costs, max_cost=approved_total,
                     seat_seconds=90, total_seconds=240)
coordinator.authorize(grant, owner_ruling=ruling, budget=budget)
```

Supply an enforceable integer cost bound per seat in the same units as the
total. Each start reserves that amount even when it fails. Without a budget
the runner uses the original roster once. With a budget, `run_panel_round`
tries alternates in order only for failed seats while below quorum, before
sealing. Check the retained `replaces` link and the synthesis actions.
Authentication failures, missing gate answers and exhausted limits stop
replacement. A valid critical answer counts toward quorum and keeps its verdict.

Write the ordinary brief first. Then run these local commands with the same
profile, refs and verdict options before and after the separately authorized
panel round. Include the moving refs that pin a diff. For a PR both head and
base must match the reviewed revisions. Use `--verdict READY --verdict REVISE`
when the caller uses those words. The default verdict tokens are `APPROVE` and
`CHANGES_REQUESTED`.

```bash
review_tool.py panel-prepare <dir> --ref refs/heads/<reviewed-branch>
review_tool.py panel-gate <dir> --ref refs/heads/<reviewed-branch> \
    --round-id <round> --driver codex --packet-sha256 <approved-sha256>
```

The second command checks the canonical brief and current coordinator and
returns the different-harness answer. A synthesis report, a legacy review
file, or a synthetic round cannot fill this gate. Use `--purpose
single_reviewer_exception` only for the separately approved exception round.
For Light advisory review use `panel-prepare --profile light`; keep the
synthesis and raw advisory findings separate from the Full gate-bearing answer.

## One round is one folder

Put each round in its own folder under the milestone's notes, named for its
subject and round, for example
`.gnd-planning/milestones/<milestone>/notes/reviews/phase-3-r1/`.
A pull request that belongs to no milestone has its rounds under
`.gnd-planning/reviews/`, for example
`.gnd-planning/reviews/pr-42-r1/`.
`brief` creates the folder, refuses one that already holds files, and nothing
afterwards rewrites the brief: a second round is a second folder.

```bash
.devtools/bin/dvt-python <skill>/scripts/review_tool.py brief <dir> --subject phase \
    --base <the phase's base commit> --question "<the question>" --claim "<a criterion>"
```

| Subject | Needs | The reviewer reads |
|---|---|---|
| `plan`, `spec`, `close` | `--file` for each file | the files named |
| `phase` | `--base`, the commit the phase began from | `diff.patch` (base to the working tree) and every changed or new file |
| `pr` | `--pr N`; `gh` logged in | `diff.patch`, the PR's diff, and its head SHA |

For a managed plan follow [plan rounds and approval](review-convergence.md#plan-rounds-and-approval).
Use the exact committed plan inputs. For example, from the project root with
`NOTES` set to the milestone notes folder and `HELPER` to the installed script,

```sh
.devtools/bin/dvt-python "$HELPER" brief "$NOTES/reviews/plan-r1" --subject plan --file "$NOTES/reader-plan.md" --question "Can the listing check fail on an omitted file?"
```

Keep the configured read-only command and model. For a packet reviewer
retain the transport, packet brief digest, observed model and effort control.
For a required panel use Full with the default verdicts and the committed
plan inputs. Store `round_id` and `packet_sha256` in `panel-round.json` and
the gate seat's exact answer in `review.md`. The helper reads the other
completed seats from the coordinator.

Other subjects also take `--file` for context (the spec beside a phase diff, say)
and `--claim` once per claim the reviewer should try to refute: a phase's
criteria, the plan's completion predicates.

**The question states what to judge, never the answer.** "Can every phase be
implemented and tested as written?" is a question; "check that the plan is
complete" carries the author's conclusion, and a reviewer handed a conclusion
tends to return it confirmed. The brief has no place for the author's opinion,
and none is added by hand.

The brief lists every file with its SHA-256 and tells the reviewer to check
them before relying on one, forbids opening credential files or printing the
environment, and asks for numbered findings with file, line, consequence and
reproduction, what was checked and found true, what could not be checked, and
a verdict line. A file that looks like a credential file (`.env`, keys,
`auth.json`, `secrets.json`; not `.env.example`) is refused when named and left
out of a diff, with a note in the brief saying so. A diff block that names one
on either side is dropped whole, and a credential renamed to an innocent name is
not listed under its new name either. A PR that
moves while its brief is written is refused: the diff must be the head's.

In a later numbered round, the helper references earlier `diff.patch` files
from the same phase or PR instead of nesting their contents. Phase packets
keep their paths and SHA-256 hashes. Previous findings, dispositions and
product changes stay in the diff. Older rounds replay with their original patches.

The phase patch retains Git's bytes, including carriage returns and
non-UTF-8 text. External diff tools and text conversion are disabled.
For a changed product symlink, the digest covers the Git link blob. For
a gitlink it covers the ASCII commit ID without a trailing newline. Use
the mode in the brief and inspect the Git entry. Never follow a link to
read its target. Named evidence must be an ordinary file. Text packet
reviewers still require UTF-8 text without NUL bytes.

**A `phase` or `pr` brief carries one standing check, whatever the question:**
the reviewer looks for code fitted to its examples (`standing-rules.md`, "Code
fitted to its examples"), builds a legal input the tests and fixtures lack, runs
it, and reports a finding only with that input and the wrong result. It needs no
`--claim`. A `plan`, `spec` or `close` brief does not carry it: those subjects
are prose.

## Running the reviewer

```bash
.devtools/bin/dvt-python <skill>/scripts/review_tool.py run <dir>
```

- **The other harness.** With `reviewer = "auto"` (the default setting), Claude
  Code driving gets Codex, read-only (`codex exec --sandbox read-only`), and
  Codex driving gets Claude Code in print mode, in plan mode (`claude -p
  --permission-mode plan`). A fresh session of the same tool is not independent
  (`agent-delegation.md`). `--reviewer` overrides it for one run.
- **Related Codex, Claude and agy rounds.** Use `run reviews/phase-1-r1 --reviewer codex`
  and repeat with a new brief in `phase-1-r2`. For read-only verification
  use `brief reviews/check-r1 --subject verification` with `--file` and
  `--question`. Name the finding IDs and changed files in the follow-up.
  Recheck the current evidence. Numbered rounds start fresh and automatically
  resume the preceding successful saved session for the same checkout,
  branch, subject, series and settings. If its private state is missing or
  mismatched, the run stops without a paid retry. Earlier one-shot or failed
  runs start a new series. Use `--no-reuse-session` for an independent
  replacement and `--reuse-session` to require continuity after round one.
  Claude keeps plan mode with Read, Grep, Glob and Bash. Slash commands,
  Chrome and MCP servers are disabled for automated reviews. agy receives
  a fresh frozen packet on each turn. Never reuse a series across independent subjects.
  Panels, duplication audits and separate usage capture keep their own routes.
  Archive the saved session after the final round. The private thread ID
  stays under the Codex home. When available, `turn_usage` includes cached input
  in total input and covers only that turn.
- **Preconditions first.** The helper checks the brief's file digests before
  launch. The background watcher checks again before dispatch. Codex requires
  its existing CLI login.
- **Explicit provider routes.** Use `--reviewer kimi`, `glm`, `qwen`,
  `agy`, or `deepseek` to send only the listed, digest-verified text to one reviewer.
  Kimi Code and Antigravity CLI run from private temporary directories.
  GLM uses the Z.ai Coding Plan API with `ZAI_API_KEY`. Qwen and
  DeepSeek use OpenRouter with `OPENROUTER_API_KEY`. Supply secrets through the invoking
  environment. The helper does not read a repository dotenv file or record keys.
- **Native phase and close reviews.** Under single-reviewer policy, set
  `kimi_model` to `k3.1-pro` and select Kimi in the protected settings, or
  use `--reviewer kimi` with `reviewer` set to `auto`. Each round needs a
  completed Kimi run with the configured command and output destination,
  matching requested and observed model, session evidence of high effort,
  and hashes for both briefs and the answer. The attestation credits the
  final round's reviewer. A project requiring a Full panel still uses its panel gate.
- **Compact Kimi phase packets.** For a clean milestone phase, add
  `--compact-kimi-phase` to the `brief` command and name the corresponding
  `notes/phase-N-spec.md` with `--file`. For native verification, additional
  phase specs named with `--file` must also be part of the reviewed diff. Kimi receives the question, claims, full committed
  diff, complete named specs, deleted paths and every verified path and hash.
  The helper checks even the files represented only by digest. A close round
  sends the plan, records and exit evidence in full.
- **Effort and identity.** Kimi `k3.1-pro`, GLM `glm-5.4`, Qwen
  `qwen/qwen4-max`, Antigravity CLI `gemini-4-neon-high`, and DeepSeek
  `deepseek/deepseek-v4.1-flash-1017` use the provider's `high` setting. These routes
  require model evidence and a terminal verdict. Antigravity records the model selected
  in the CLI's init event and the effort requested in the launch arguments.
  `max_review_effort =
  "high"` also caps Codex and Claude in the project. An empty setting retains
  legacy defaults for those two routes.
- **Run evidence.** `--wait` keeps the runner in the foreground. The reviewer
  response goes to `review.md`. Installed phase and close rounds discard
  the diagnostic stream. Other rounds can produce a private `review.log`.
  Keep it outside Git even after sanitizing the answer.
  Antigravity's raw stderr stays private. For packet
  reviewers, `run.json` records the route, requested and observed model, and the
  request or session effort control. Failed routes cannot complete a round.

Plugin settings live in `.devtools/review_tool.settings.json`. A synced
runner reads its adjacent `review_tool.settings.json`. The settings are
`reviewer` (default `auto`), `codex_model`, `codex_effort` (default `high`),
`claude_model` (default `opus`), `kimi_model`, `glm_model`, `qwen_model`,
`agy_model`, `deepseek_model`, `max_review_effort`, and `timeout_minutes` (default 60).
Set a model explicitly before selecting a packet reviewer. Use
`reviewer --reviewer <name>` to check model selection and `run --dry-run` to
print the launch recipe without contacting a provider.

For Antigravity, use the existing CLI OAuth login with stock settings. The
helper supplies only `HOME`, `PATH` and a private `TMPDIR`. It refuses ambient
instructions, hooks, agents, plugins and configured MCP servers before launch.
In `~/.gemini/config/config.json` it accepts only the entries Antigravity writes
itself: the built-in `swarm` plugin and its board sidecar without permissions,
the two V2 migration marks, and `useAiCredits` set to `false`. The CLI does not
run sidecars. Any other entry or value is refused.
The sandboxed packet agent allows `finish` and denies file, command, URL and MCP
actions. The helper rejects any observed action and accepts one successful review
from the expected conversation with `dvt-review` identified in the init event.
These controls operate at the CLI boundary.

Migrate `--reviewer gemini` to `--reviewer agy` and replace
`gemini_model` with `"agy_model": "gemini-4-neon-high"`. Historical rounds
remain readable through `status`. In panels, both profiles request high effort
and the new Antigravity route requires fresh qualification.

## Capture reviewer usage

Use the installed coders skill’s “Capture separate helper and reviewer launches” instructions to provision or revoke a private scope. Run from its approved checkout with the normal review brief. [Scope setup and recovery](https://vasiloglou.github.io/dev-tools/coders.html#launch-capture)

```text
review_tool.py run ROUND --reviewer codex --launch-scope FILE --attempt KEY --wait
```

Use `claude` or `agy` for their authorized routes. Omit `--wait` for the background watcher and check `status ROUND` for the result. In either mode the watcher rechecks the brief and claims one private key before dispatch. A dry-run writes no usage. A refused scoped setup stops the launch. With `--usage-journal DRIVER` also present, the scoped route is the sole writer. The legacy journal-only route retains its existing setup fallback.

Read `run.json`’s `usage_capture` alongside the answer digest and verdict. Codex completed turns, Claude’s per-model result and agy’s completed response counters can yield `observed`. A missing measurement, unavailable setup or write failure yields `measurement_unavailable`, `setup_unavailable` or `write_unavailable` as applicable. Older agy streams without usage can report `unsupported` even with a valid verdict. Keep scopes and keys out of the brief and round artifacts. Use receipt recovery for uncertain settlement. Only a new review dispatch gets a new key.

## Optional offline packet review

A subscription, token forecast or CLI spending estimate cannot establish the
maximum charge of an entire launch. Automatic use currently supports only the
explicitly approved local MLX route on macOS. No paid reviewer or controller
qualifies. An unavailable route leaves the action pending. Keep ordinary
one-time consent separate. Never translate refusal into a call to `run`.

Only an independently verified launcher outside Git can use the installed
`review_tool.py` function `run_automatic(request, session=secret, response=buffer)`.
Use the absolute installation containing the selected skill under Codex or the
invoking plugin root under Claude Code. Follow the
[private action contract](https://vasiloglou.github.io/dev-tools/milestone.html#actions).
The call is synchronous. Supply canonical private request bytes and an empty
`io.BytesIO`. Inspect the verified text privately and close the buffer immediately.
Keep every private input out of the round folder and public history.

The adapter accepts a plan, spec, phase or close packet of ordinary text files.
It rechecks the subject, represented brief, inventory, exact packet, effective
settings and separate panel policy. No local answer supplies panel evidence,
qualifies an independent reviewer or approves a gate. Required panels still
need their own authorization and coordinator evidence.

Allow up to 128 KiB including instructions. Generation stops at 1,024 tokens
and the output limit is 64 KiB. The adapter preserves UTF-8 and LF or CRLF
line endings verbatim. End with exactly `VERDICT: APPROVE` or
`VERDICT: CHANGES_REQUESTED` on its own line, with at most one final line
ending. A second `VERDICT:` marker anywhere, even in prose, fails the call.

On resume, a zero dollar balance at either level requires verification of
every signed review alternative against the current offline MLX runtime.
Both levels must have calls left and neither may be over budget. The check
reserves nothing. Dispatch consumes one call at each level and zero provider
micro-USD.

Never start `_watch` directly. The ordinary one-time runner binds the watcher to
its original launch in memory or through a private pipe. Only a matching pending
launch in the `starting` state can record file drift or start a reviewer.
A completed round stays closed. No automatic request,
command or permission can be recovered from `run.json`. Check the private
balances after interruption. A reserved launch remains charged even when the
result is unavailable. A fresh request for another launch needs its own scope
check and available capacity.

## The findings ledger

`FINDINGS.md` is written empty with the brief. The driver fills the ledger. The
reviewer only supplies findings. Add one row per finding, under the reviewer's id.

| Column | Values |
|---|---|
| Reproduced | `yes` or `no`: reproduced against the bytes before it is believed (`review-and-record.md`) |
| Class | `blocking`, `hardening` or `completeness` (`review-convergence.md`) |
| Disposition | `fixed`, `deferred`, `rejected` or `open` |
| Repaired at | for `fixed`: the commit or tag that holds the repaired bytes |
| Notes | the regression test (`fixed`), the target (`deferred`), the reason (`rejected`) |

Managed plan ledgers also carry Seat, Action, Obligation, Target, Why now
and Prior repair. Commit these classifications against the unchanged draft.
An `add` row cites an obligation of the draft the round read: an `O1` row or
a column-one `dvt-obligation` ID, both outside fences. A declaration that
`status --planning` would refuse authorizes no declared ID. `status` and the
plan gate both read the reviewed bytes, not the plan as it is now; when
neither the brief's head nor the disk holds them, `status` says it cannot
verify the obligations. A draft selected by its `dvt-plan-review` line keeps
these checks after it moves. Planning refuses an ID that spans lines, since
no ledger cell can cite it; write a `|` in an ID as `\|` in the cell.

Ask each seat for explicit finding IDs. [Issue #178](https://github.com/vasiloglou/dev-tools/issues/178)
illustrates two of the twelve numbered findings AGY returned. Record
`1. **Title**` as `F1` and `2. **Title**` as `F2` for that seat. Retain the original answer.
Numbered findings start at 1 in column zero, with a dot, a space and a
nonempty bold title on one line. Continue across severity headings and
thematic breaks. Indented numbered bold titles outside a parent list item
are ambiguous. Close each fenced example inside the list item that opened
it. An unclosed fence at the end of the answer or a closing fence outside
its item makes the review ambiguous. Keep the original review and request
a fresh round with explicit IDs if needed.
Continuation prose, indented fixes and fenced examples
consume no numbers. Plain numbered steps can accompany explicit IDs or an
empty approval. Use unnumbered headings for report sections. A numbered bold title
with a heading prefix such as `## 2. **Title**` is ambiguous even under APPROVE.
A numbered explicit label such as `1. F7a. Missing check` keeps its ID.
Mixed explicit and implicit findings, gaps, repeats, malformed items and
competing lists make the answer ambiguous even under `APPROVE`.

A review that found nothing gets the line `No findings.` in place of the table.
The ledger is per round; across rounds over one artifact the convergence ledger
of `review-convergence.md` still decides whether another round pays.

## What is reviewed, and what is not

```bash
.devtools/bin/dvt-python <skill>/scripts/review_tool.py status <the reviews folder>
```

Use `status ROUND --finding-ids` on the current native phase or close round
to compare the digest-bound answer with the ledger before attestation.
It reports ambiguous numbering, duplicate IDs, missing rows and undeclared
IDs. An unfinished ledger still exits 1. Request one `F1: description` per
finding, with any style label after the colon. Mention prior IDs in prose.
The option leaves plan and PR handling unchanged. Plain status retains the
original ledger checks for historical answers. Native attestation always
checks IDs regardless of this option.

`status` reports every round under the path: its run (a round not run or
still running is unfinished), and each ledger row that is incomplete, still
open, fixed without being reproduced, fixed with nothing in Notes, or
fixed at a commit that does not exist. Then, for every file any round read, the latest round that
read it decides: `reviewed` when the file still has those bytes and that round's
review finished, `unreviewed` otherwise. **A repaired file is unreviewed until a
later round's brief lists its new bytes and that round finishes**, which is the
standing rule that repaired bytes carry no review opinion, made mechanical. It
exits 1 while anything is unreviewed or unfinished; a record cites a review
only for the files `status` calls reviewed.

## Committing and posting

The round folder is the retained evidence: commit `BRIEF.md`, `brief.json`,
`diff.patch`, `review.md`, `run.json` and `FINDINGS.md`, and cite them by path
and SHA-256 from the record. Reviewer output names absolute paths of the machine
it ran on; `status` flags it, and `sanitize <dir>` replaces them with `<repo>`
and `<home>` and says so at the top of `review.md`, since retained-verbatim
evidence that was edited must declare the edit. `run.json` keeps the original's
digest.

For a PR round, `post <dir>` prints the comment it would add: the reviewer, the
reviewed head SHA, the review word for word and the ledger, with a warning when
the PR's head has moved since. **Posting is publishing on the owner's behalf:**
show the owner the text, and pass `--yes` only on their approval for this PR.
A round is posted once; `--again` posts it a second time.

### Panel Phase 1 transport

The internal panel entry points freeze the existing bound brief into one
UTF-8 packet and bind the recipient tuples and profile to a single-use
authorization. CLI recipes are configured independently of the existing
single-review routes. The offline macOS boundary probes deny outside reads,
writes, unapproved process execution and network access. The API request
builder sends one packet message without tools, pins the model and high effort
and refuses endpoint redirects or OpenRouter backend fallback.

The coordinator's transactional state has a separate rollback witness.
A verified incident holds the stable seat across both profiles and replacement
pins. Only the owner can readmit a qualified pin at the current generation.
Qualification uses registered synthetic packets, and its evidence cannot be
used as a project review. A panel stays ineligible until its trusted runtime
is qualified and the owner activates it. Phase 1 adds no panel CLI.
