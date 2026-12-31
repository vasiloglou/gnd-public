# Review convergence — when repeated review stops paying

Repeated review rounds over one artifact are not monotone improvement: each
repair round can manufacture the next round's findings. `standing-rules.md`
records the repair-round hazard among its failure classes; this file is the
*quantified* version, and the stop rule it buys. A **seat** below is one
reviewer in the review instrument; a single reviewer is one seat.

## Planning growth

Before review and after each retained draft or amendment, use
`phase_tool.py status --planning --phase NN --format json` for a roadmap.
For a milestone replace `--phase NN` with `--milestone NAME --phase phase-N`.
Check `ok` even on exit 0. Without this reader use the same comparison by hand.

- In `data.planning_growth.items`, compare `current` worktree bytes with
  `initial` (first retained Git version) and `previous` (last distinct
  digest on the first-parent history). Cite each revision and SHA-256.
  A return to the original bytes keeps the intervening version visible.
  Report new, missing, empty and unknown inputs. Null means unavailable.
- `plan` covers the whole milestone plan or every roadmap plan in the phase.
  The roadmap digest hashes the sorted filename-to-SHA-256 map as Python
  JSON with default spacing. Read each file or milestone phase separately.
  Start each phase with `### Phase N`. Keep numbered details such as
  `### 1. Detail` inside it. The next phase or a level-one or level-two
  heading ends it, including `## Appendix`. The unnumbered headings
  `## Verification`, `## Validation` and `## Gates` stay in the phase.
  Closing hashes separated by whitespace, as in `## Verification ##`,
  count toward words and the digest but leave the heading name unchanged.
  Specs have their own totals.
- Count whitespace-separated words including Markdown, unique
  `dvt-obligation` IDs and gates. Count task verify lines and table body
  rows under Verification, Validation or Gates or with a Gate, Command,
  Verification, Verify or Exit column. A row counts once. Include fenced
  examples in word counts and digests. Ignore headings, gates and
  declarations inside backtick or tilde fences. Start a declaration in
  column one with `dvt-obligation` or `dvt-estimate`, a space and one JSON
  object. Reserve those prefixes for declarations.
- Compare `changes.initial` and `changes.previous` for additions, removals,
  deferral destinations and transfers. Assigning a deferred ID to a producer
  counts as a transfer. Inspect `early` producers with their first consumers.
  Explain why they must start early or move them later.
  Check `growth_warnings` above 25% word growth from a positive baseline
  and `transfer_warnings` at three distinct transfers to one phase against
  either baseline. For 200 → 225 → 250 words there is no warning. At 251
  the initial comparison warns. Keep the explanation outside the draft.
- Mark work outside the grant with `"scope":"outside"` on its declaration.
  Hold it for an owner ruling even on a one-word change. `owner_required`
  reports explicit declarations only. Check the actual grant and every
  retained requirement. Warnings neither grant scope nor block approved
  work. Preserve review stops and report false alarms at close.

## Plan rounds and approval

In either mode, compare designs at the first plan or spec gate with a real
choice. Consider the simplest alternative that meets the same acceptance
criteria. Skip the comparison when only one approach fits.
Prefer the simpler approach unless a requirement or demonstrated cost
rules it out. Present the choice to the owner at a manual gate. With
`auto=true`, decide within the delegation. Give the reason in the existing ruling.

A new milestone plan needs one independent review. Roadmap approval under
delegation and legacy migration also require independent review. Only manual
roadmap approval without a required, selected or prior review may use the
owner's explicit source confirmation. Commit the exact final `dvt-decision`
in the discussion log and the unique `objective-source` register row with
the same DEC ID, phase and objectives digest. Never infer authority from
prose. Follow the roadmap plan reference for the format.
Have the independent reviewer compare the brief's verbatim excerpts with the
original at the recorded revision and trace every requested stage to its
outcome and proof. Keep the existing permissions for the tool, packet and
cost. Neither selection nor `auto=true` authorizes a launch or spending.

Commit the draft and any review settings first. A synced helper uses its
own settings. The project can also require a panel and select the coordinator.
Keep that policy in effect through approval.

Include exactly one line for the actual driver.
For example, a Codex driver using the default milestone allowance writes

```text
dvt-plan-review {"driver":"codex"}
```

For a roadmap review put the line in the first plan only, with
`"decision":"owner selected","rounds":[1]` alongside the driver. Before a
second round the owner must explicitly select it, give a total round budget
and state when to stop. Replace the line in the draft before that review.
For example, with a Claude Code driver and two authorized rounds, write

```text
dvt-plan-review {"driver":"claude","decision":"owner selected","rounds":[1,2],"budget":2,"stop":"Stop on majority completeness or a repeated blocker"}
```

Keep all rounds in order through amendments, gaps and resumes. Use
`notes/reviews/plan-r1` beside the milestone plan or
`NN-EVIDENCE/reviews/plan-r1` in the roadmap phase. Increment the number
only within the grant, even under `auto=true`. A Full panel counts once.
The owner judges any additional stop criterion and changes in scope.

1. Use the [review helper](review-tool.md) with `--subject plan`. Name
   exactly the plan, or every roadmap plan in filename order, with one
   `--file` each. Keep the rendered brief and JSON, completed run and
   answer. For Full keep the panel binding and gate answer. Exclude logs.
2. Before changing the draft commit the classification in `FINDINGS.md`.
   Keep one row per original `Seat` and `Id`, even for duplicates. A
   reviewer reports each ID once and ends with one verdict. Only approval
   without findings permits the line `No findings.` instead of the table.
3. Reproduce each accepted report. Record `Action` separately from
   `Disposition`. Use `add` only with an existing `Obligation`: an `O1`
   row or a `dvt-obligation` ID of the reviewed draft, such as `list`, or a
   declared roadmap requirement. For `add`, `simplify` or `cut`,
   start `open`, explain immediate completeness work under `Why now`,
   then record `fixed`, the later repair commit under `Repaired at` and
   the regression in Notes. For `defer` use `deferred` and name the
   `Target`. For `reject` use `rejected`, `Reproduced` = `no` and a reason.
   Leave no open rows or deferred blockers at approval.
4. Set `Prior repair` to `none` or cite a fixed row in the immediately
   preceding round, for example `plan-r1/claude/F1`. Stop above half
   completeness or above half attributed to repairs. Also stop when the
   same seat's count holds or rises across two successive transitions while
   its highest class falls both times. That needs three observations.
   Counts alone cannot supply classes or attribution. Missing evidence
   blocks further review. A stop leaves every blocker to be resolved.
5. Commit the dispositions. If the ruled bytes differ from the latest
   reviewed draft, the owner must account for the change. Put one line in
   the numbered plan ruling or in `NN-EVIDENCE/plan-ruling.md`. Commit the
   ruling as a regular file and keep it clean at approval, including after
   gaps. Replace both placeholders with full SHA-256 values. For a roadmap use the
   existing plan-set digest over the sorted filename-to-digest mapping.

```text
dvt-plan-delta {"reviewed":"<draft SHA-256>","ruled":"<approved SHA-256>","reason":"F1 clarifies listing order under O1"}
```

A ruling can accept a repair within scope. Only the original bytes have
that reviewer's opinion. Native milestone setup reports the measured stop
separately from approval. Sync-only milestone users inspect the same Git
history and ruling manually.

A phase or PR repair uses the authorized diff round. Enter a reproduced input
failure and a reproduced model failure as separate findings in its ledger.
Link the observed and expected results and the regression for each. A round
budget exhausted with an open blocker leaves the affected decision held.
Only the owner can authorize further review.

## The stop rule

Track two numbers across repeated review rounds over one artifact, and compute
them — never estimate them:

- **the self-inflicted ratio** — findings attacking text the previous repair
  round created, over total findings;
- **the same-seat trend** — one seat's finding count, round over round.

**Stop when the self-inflicted ratio exceeds one half, or when same-seat counts
are flat-to-rising for two consecutive rounds while severity falls.** These
signals measure review convergence. A finding about repaired code alone
does not establish that the repair caused the defect. When the stop rule
fires, the next instrument is code. End the review rounds.

A falling severity ceiling over flat-or-rising counts is the *signature* of the
stop condition, not a reason to continue. It means the design has stopped yielding and the prose has
not — and prose defects that only reading finds slowly are exactly the ones
implementation finds immediately.

A repeated review loop is a bounded search like any other and deserves the same
discipline: **declare the round budget and the stagnation criterion before
round two, in the artifact's own bytes.** A stop condition adopted after seeing
a round's results is the review-side twin of a ceiling changed after seeing a
measurement.

## Specify decisions, discover facts

A spec exists to pin **decisions** — an order, a schema, an exit band, a
boundary someone must own. **Facts about the runtime are not decisions**: what
an OS call does to an open file descriptor, which process group a signal
reaches, which exception a library raises, what an argument parser exits.
Reading is a bad instrument for facts: each is answerable by one test in
seconds, and neither assertion nor refutation settles it until one runs.

- When a review finding turns on a runtime fact, its discharge is a **test
  row**, never more prose. Do not adjudicate a fact by argument.
- Prefer stating the *required outcome* and letting the test list carry the
  mechanism; a spec sentence asserting a runtime mechanism is a liability
  whichever way the fact turns out.

This is where "how specific should the spec be" bottoms out: **the spec stops
where the runtime starts answering.**

## Every restatement is a staleness site

Disposition tables, decision rows, and review records restate rules in order to
discuss them, and each restatement can go stale when the rule moves — a rule
changed in its home, copies left behind. The one-home rule (each normative
statement has exactly one home; everything else cites it) applies to review
scaffolding with full force:

- discussion **cites by anchor**, never by copy;
- when a rule is retired, its exact wording is grepped over the artifact before
  the revision ships;
- a checker built for this must **assert, not print** — see the instrument rule
  below.

## A review that cannot come back empty measures nothing

An adversarial reviewer asked to find defects will find defects; at the margin
the review *generates* findings rather than detecting them. Consequences:

- a raw finding count is not a quality metric — only its trend, its severity,
  and the self-inflicted ratio are;
- reproduce-before-believe (`review-and-record.md`) is not optional at any
  round;
- a finding that names no observable consequence is style, and is triaged as
  style.

## Implementability is a gate precondition, not a review discovery

Before the owner gate is offered, walk the requirements once asking one
question: **can SOME implementation satisfy this as written?** A guard that
must red on content the same spec mandates, an injection that physically cannot
fire, a recomputation whose inputs the artifact does not carry — each takes
minutes to check, and each invalidates an approval retroactively when found
later, at a cost greater than the sweep.

## The instrument gets the artifact's treatment

Any checker, corpus, or harness a phase builds to verify itself is believed
**only after a negative control**: feed it a known-dirty artifact and watch it
red. A checker that reports clean without asserting launders an
unverified claim into a mechanical-sounding one — strictly worse than no
checker, because prose invites doubt and tool output does not.

## Prefer the executable instrument when bytes are in scope

When a phase's deliverables include a **serialized format, an exit-code
contract, or a validation predicate**, the approval instrument defaults to
corpus-first — golden bytes and expected exits authored, approved, and committed
RED before code — and choosing spec prose instead requires stating why. Writing
the expected bytes forces every value prose can leave vague: a version field's
value, a null's representation, an encoder's failure mode, a first index.

This does not repeal the owner-gate rule that the instrument is asked, never
inherited; it sets the default answer for these three phase shapes.

## Relevance is not severity — triage every finding before fixing any

**The standing priority: work that moves the product toward a demonstrable MVP
outranks work that increases completeness.** A defect that stops the software
from doing what it claims is not the same kind of thing as a defect that makes
the artifact more complete, and reviewers do not distinguish them — a
reviewer's severity rating (`low|medium|high|critical` or the instrument's
equivalent) rates *how bad the flaw is*, never *whether fixing it proves
anything works*.

Every finding is assigned one of three classes at disposition time, by whoever
dispositions it, not by the reviewer:

| Class | Test | Default handling |
|---|---|---|
| **blocking** | unfixed, the software does not demonstrably do what it claims — it crashes, computes a wrong answer, silently accepts bad input, or the claim cannot be run at all | fixed in-phase |
| **hardening** | a real defect with a real consequence, but the demonstration still stands: an unexercised branch, a reader untotal over bytes nobody sends yet, a race under conditions not yet reached | fixed in-phase **only** when this phase's own deliverable is the thing it hardens; otherwise an open-questions row with a named target |
| **completeness** | the artifact becomes more complete or more consistent, and no user-observable behaviour changes: wording normalized, a table restated, a census recounted, a boundary rephrased in the contract's exact words | **deferred by default**, batched to milestone close; fixing one in-phase costs a sentence saying why it could not wait |

In either mode, including during PR review, reconsider the method before
another patch if a repair introduced a blocker or a reproduced failure
exposes the same faulty decision after repair, even on a different input.
Compare the earlier code to distinguish a residual from a regression.
Trace the rule, where it is applied and the observed effect. Two findings
in the same file can have unrelated causes. Recurrence does not require
consecutive review rounds.

Use the [standing rules](standing-rules.md) to check a nearby input and a
known-good case. Explain in the existing `Notes` cell whether to remove,
replace or retain the mechanism. A sound rule applied incorrectly may need
only a local fix. Respect the review stop rule, resolve blockers and keep
all required checks. Reconsideration grants no new permission to edit,
change approved scope or alter approved behavior.

Three consequences:

- **A round whose findings are majority completeness has hit the stop rule from
  the other side.** The artifact stopped yielding defects that matter and the
  reviewers kept finding text to improve. That is not a signal to repair and
  re-round; it is the same "next instrument is code" verdict the trend rule
  reaches by a different route.
- **Severity does not substitute for this.** A `critical` naming a doc
  inconsistency and a `critical` meaning the command exits 0 on invalid input
  arrive identically. Sort by class first, severity second.
- **The structural pressure runs the wrong way.** A reviewer who
  found nothing blocking and does not wish to approve must produce *something*,
  and completeness findings are the cheapest thing to produce. Expect the class
  to be over-represented, and triage before counting.

The same triage governs work the reviewers never touched. **A phase ships when
its deliverable is demonstrably working, not when every artifact around it is
internally consistent.** Completeness work is real work and it is not free; it
competes with the next thing that would prove the system does something it
could not do before, and it loses that competition by default.

## The convergence ledger

For plan review derive these values from the retained seat rows. For other
artifacts, when contemplating a second round add this table to the
artifact's review disposition and keep it current — the stop rule is computed
from it, and a round that cannot fill its row has not measured convergence and
does not get to claim it:

| Round | Seats | Per-seat counts | Self-inflicted / total | **Blocking / total** | Severity ceiling | Verdicts |
|---|---|---|---|---|---|---|

**`Blocking / total` is the column that decides whether the round paid.**
A round returning many findings and no blocking ones measured the prose,
not the product.
