# Plan amendment 4: the milestone ends at the core, and the statements measurement refuted

Amends [ontology-from-questions-plan.md](ontology-from-questions-plan.md) r4
(SHA-256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc`)
as amendments 1 to 3 left it. The plan's bytes are unchanged; where this
amendment and the plan differ, this amendment governs. Dated 2026-12-14.
Written at the close, as the phase records deferred their plan repairs to it.

**Rulings.** D1 and D2 are the owner's own rulings of 2026-12-14 (record
017); this amendment words them. D3 to D5 are the agent's wording, ruled with
the close under the delegation (auto=true); the close record carries the
ruling and this file's SHA-256. Revised once after the close review of
2026-12-14 (`evidence/close-review-r1`).

## D1. Scope (the owner's ruling, record 017)

This milestone consists of OQ0, U1 (OQ1c) and U2 (OQ2a). Units U3 to U7 of
amendment 1 (phases OQ1b, OQ2c, OQ1a, OQ1d, OQ2b, OQ3a, OQ3c, OQ3b, OQ2d,
OQ3d, OQ4a, OQ4b and OQ5) leave it and are the scope of a successor
milestone, which the owner plans. Their sections in plan r4 section 4 stay as
source text for that plan and bind nothing here.

Prior wording, plan section 9: "Closure needs a replay of every phase's
focused gate on the integrated branch, a disposition of every finding, and an
inventory of claims still unverified." It stands, read over the three phases
above. A finding or obligation whose owning phase left has the disposition
"deferred to the successor".

## D2. The lint gate (the owner's ruling, record 017)

Prior wording, plan section 9, "Per-phase verification story": the gate
`uv run ruff check`. Replaced for this milestone by `uv run ruff check` over
the Python files the milestone changes. The 116 findings in ten files outside
the milestone (record 011, OQ0-Q3) are a residual for a separate maintenance
pass. Raised by: record 011, "Refuted premises", first item.

## D3. Statements that measurement refuted

Every refuted premise of records 011, 013, 015 and 018 has a row. A row
keeps the prior wording, says where it stands (the plan, a spec, or the
project rules), names the record that raised it, and gives what governs. A
statement of the project rules is not this milestone's to change: its row
says what was measured and carries the repair.

| # | Prior wording | Stands in | Raised by | Governs |
|---|---|---|---|---|
| 1 | "G0.7 The guard list and `uv run ruff check` exit 0." | plan r4, OQ0 gates; OQ0 spec T9 | 011 | It exits 1 at the base. D2 |
| 2 | "The review helper can run the selected review" | project rules | 011 | Its `run` passes the prompt as an argument, which the intake rules out. The reviewer is started directly with the brief on standard input. The helper's repair is carried (sweep, with plan question 2) |
| 3 | "A check over three open calls closes the planning folder" | OQ0 spec, section 4, T6b as first written (record 011's paraphrase; the spec's r2 bytes no longer hold it) | 011 | The guard as OQ0 shipped it after two review rounds |
| 4 | "The repaired model's acquisition key follows from the transactions document" | the OQ0 fixture as first authored | 011 | The sentence that states the key was added to the made-up document in OQ0. Nothing remains to repair |
| 5 | A mixed-offset set "is refused, exit 3" | plan r4, OQ1c gate 4 | 013 | An evaluation failure is `unchecked`, exit 4. Whether exit 3 is wanted is U1-Q1, carried |
| 6 | The target is "the same binding as G0.5's case 4" on the repaired population | plan r4, OQ1c gate 1 | 013 | That binding is refused on the repaired model for its `over` variable; U1's gate used the binding record 013 names (D4 there). The limit is U1-Q6, carried |
| 7 | "The whole list takes about two minutes" | project rules (`project.md`, the guard list) | 013 | 9 to 13 minutes in the runs of records 013 and 015, 3 minutes in record 018's; it varies with the machine's load. The project rules' figure is carried for repair |
| 8 | "Findings 4, 5 and 9 flip" | plan r4, OQ2a's gates; U2 spec, O9 | 015 | The ledger's `datum` rows are read by the owning test and do not change (D12 there) |
| 9 | A new command needs one new command module | U2 spec, layout | 015 | The entry-point rules place it in an existing group (D11 there) |
| 10 | The unit is about 1,250 lines | U2 spec | 015, 018 | 2,308 hand-written lines at the checkpoint and 2,724 after the second round. Hand-made estimates of the remaining units are not relied on |
| 11 | The check's rules are general because the unit's tests use a second, made-up model | U2 spec, tests | 015 | Amendment 3, C1: a test on a model unrelated to the regression case |
| 12 | "The guard list runs once per unit" | amendment 2, B1 | 015 | Once per unit, and once more after a review that changes product code |
| 13 | A repair round removes defects. Amendment 1, A4: "Blocking findings are fixed, each with a regression test that fails before the fix ... The record says that the repaired bytes are unreviewed." | amendment 1, A4, by implication | 018 | A repair can add defects: eight of the second round's blocking findings came from the first round's repairs. D4 |
| 14 | The module's run "takes about 4 minutes" | record 015, U2-Q7 | 018 | 58 seconds to 3 minutes, by the machine's load. Neither is a benchmark |

## D4. What the reviews showed about the method

The two checkpoint reviews classed 19 and then 21 findings blocking (records
015 and 018). By place: in the first round 15 in the needs module, 1 in U1's
validation and 3 in tests; in the second 17 in the needs module and its
reader and 4 in tests. Eight of the second round's were introduced by the
first round's repairs. For the successor: a unit whose core is a search over
made-up instances states, in its spec, the argument for why the search is
complete, and its review brief asks for inputs of the class, not of the
example (amendment 3, C3). This is advice to the successor's plan and binds
nothing here.

## D5. The plan's completion criteria and its publication gates

Prior wording, plan header, "Complete when":

> 1. Every phase OQ0 to OQ5 has an approved spec, an implementation, a focused
>    gate, an independent diff review, a refactoring review and a numbered
>    record.
> 2. OQ5's five cases answer exactly on the made-up reports, end to end.
> 3. A milestone-close record carries the open-questions sweep and a close
>    review at the project bar.
> 4. Each of the four publication groups (§8) can be built from `main` as one
>    commit holding only published files, and that published-only tree passes
>    the group's closure gate (§8).

Prior wording, plan section 8, group closure gate: "At each group's close,
after its published records are written, a scratch worktree is cut from
`main` and given exactly the tree the publication commit would hold ...
`006-milestone-close.md` is checked the same way at milestone close."

What governs for this milestone:

1. Item 1 is read over OQ0, OQ1c (U1) and OQ2a (U2). Under amendment 1 a
   unit has one spec, one diff review and one record; amendment 2 moved the
   diff review of U1 and U2 to the checkpoint.
2. Item 2 leaves with OQ5. It is not met and is not claimed.
3. Item 3 stands.
4. Item 4 and the group closure gate are **not run at this close**. The
   owner holds publication (record 017: publication and the push are on
   hold), no published record under `published/` has been written, and group
   P1 of plan section 8 lost a member when OQ1b left. They are deferred to
   the owner's publication request, which decides the groups anew (PA1-Q2).
   Until that gate runs, rule B4 (a published file never links to a private
   file) is unproved, and the close record says so.

## What this amendment does not change

OQ0's spec, fixtures and ledger; the binding rules of plan section 0 as
amendment 1 left them; the privacy rule; local delivery. Publication, merge
and certification each still need their own owner request.
