# Evaluate many derivations on one population

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · December 15, 2026 · Six proposed milestones · 16 phases · Planning only

**Start with Python.** The first milestone would let a caller raise the byte limit for one population, validate it once, then ask for successive derived fact types without evaluating unrelated rules. That gives DuckDB a fair baseline for measuring the time spent in joins, filters and aggregates.

| Order | Milestone | Phases | First draft | Entry condition and result |
|---|---|---:|---|---|
| 1 | [Prepared Python derivations](notes/prepared-derivations-plan.md) | 4 | [Population bounds](notes/phase-1-spec.md) | Start with the loader. Finish with a measured, reusable, selective evaluation. |
| 2 | [Backend contract and differential tests](../derivation-backends/notes/derivation-backends-plan.md) | 2 | [Independent comparison](../derivation-backends/notes/phase-1-spec.md) | Freeze the Python query boundary from 1. Require the same results and explicit refusals for every engine. |
| 3 | [DuckDB SQL](../duckdb-derivations/notes/duckdb-derivations-plan.md) | 3 | [First SQL query](../duckdb-derivations/notes/phase-1-spec.md) | After 2. First performance candidate. Load tables once and extend from joins to exact aggregation and recursion. |
| 4 | [PyRel](../pyrel-derivations/notes/pyrel-derivations-plan.md) | 2 | [Compute and return relations](../pyrel-derivations/notes/phase-1-spec.md) | After 2. Reuse existing definitions in an isolated local runtime. |
| 5 | [Soufflé](../souffle-derivations/notes/souffle-derivations-plan.md) | 2 | [Verified execution](../souffle-derivations/notes/phase-1-spec.md) | After 2. Reuse the verified Datalog path and measure which projected inputs fit. |
| 6 | [Constraints and remaining rule kinds](../rule-backends/notes/rule-backends-plan.md) | 3 | [Constraint comparison](../rule-backends/notes/phase-1-spec.md) | After 2 and 3. Start with existing direct DuckDB constraints. Integrate 4 and 5 as each passes its own gates. |

Each milestone has its own review and owner ruling. Phase numbers restart at 1 and run in order. The three engines share the contract, with no dependency on one another. Sequence changes to the backend registry, package metadata, layer map, disclosure inventory and documentation through one writer at a time. Refresh the other branches against those changes before claiming parity. Milestone 6 can open after DuckDB. Its final matrix needs the explicit support decisions from **all three** engine plans.

## Proposed support by engine

All three must demonstrate joins, repeated variables, union, deduplication, closed-world negation, Integer comparison and grouped count. These are targets for the new interface. A backend earns each additional capability through the [same comparison](../derivation-backends/notes/derivation-backends-plan.md#admission-matrix).

| Engine | First additional cases | Where to refuse |
|---|---|---|
| DuckDB SQL | Decimal sums, bounded exact fractions, domain zeros and recursive closure | Intermediate precision or recursive shape cannot be proved safe |
| PyRel on local DuckDB | Computed heads independent of claimed rows, recursive closure | Conversion loses precision or the requested combination lacks a faithful lowering |
| Soufflé | Verified Datalog with recursion and signed Integer filters | Range proof fails or the selected input exceeds the verified limits, including 100,000 rows and 10 MiB per document |

A useful test for all three is a grouped **count of two**. Two distinct sample IDs have the same value, and one sample is reached through two join paths. Counting joined rows gives three. Counting distinct values gives one. GND counts the two distinct sample/value pairs. Add a filter requiring a count of two so either mistake changes the returned relation.

## What the caller should be able to do

1. Compile the questions into distinct heads of one valid model. Select Python or a qualified backend and prepare the model and population once, with an explicit byte allowance if needed.
2. Ask for a head or a batch of heads. Compute shared prerequisites once per request. Keep caller claims separate from inferred rows. Reuse the same snapshot for the next request.
3. Read which backend ran, which heads completed and why any could not be returned. Use a regular check for a conformance report.

One model per question is an important open boundary. Demonstrate the combined-model path on a representative question set in milestone 1. If combining the questions changes their meaning, report the incompatibility and cost separately. Never reuse a population's validation stamp against another model. A new binding protocol would need an explicit design decision.

## Decisions that affect the schedule

- **Where to start** — The reported 11.3 seconds of validation and 13.3 seconds of evaluation are separate costs. Measure both before assigning any speedup to a backend.
- **How much to promise** — Start with an exact subset per engine. DuckDB is the first candidate for bounded Decimal and Rational computation. PyRel and Soufflé start with their existing fragments. Unsupported combinations must refuse before publishing rows.
- **How to judge success** — Require correctness for every admitted case. Publish elapsed time and coverage together, including skips, refusals and timeouts. No universal millisecond promise or downstream acceptance follows from a synthetic run.

The [project roadmap](../../PROJECT.md#derivation-backends) lists GitHub milestones [26](https://github.com/vasiloglou/gnd-public/milestone/26) through [31](https://github.com/vasiloglou/gnd-public/milestone/31). The table above uses positions within this series. All plans are unreviewed drafts against `a0c606c2`. No review panel was selected and no phase has started. Begin with `/dvtm:process-milestone prepared-derivations` for the first plan review and owner ruling. The first phase spec has its own gate.

When preparing phase 2 of the Python milestone, check the [extension selection helpers](../../../src/gnd/extension_selection.py) introduced after the draft baseline. They now own request validation and projection for `check_with_extensions`. Preserve those rules when adding selective evaluation.

## Gates for every phase

These are shared planning obligations for all six plans, subject to the [GND project rules](../../../.claude/skills/process-phase/references/project.md) and [contributor workflow](../../../CONTRIBUTING.md). Bind the reviewed revision of this section at each plan gate. If it changes, resolve the impact before resuming. No selection of native progression, paid work, external execution or delegated approval is implicit.

1. **Review and ruling.** Use the maintained GND full panel for plan and close when authorized, with the four-reviewer bar, digest-bound dispositions and the dvtm review-convergence rule. Record each owner ruling separately. Each numbered phase needs its own spec and decision, including its corpus or prose, driver, verification ledger, slow cadence and any requested spec review. Resolve predecessor evidence and tool availability first.
2. **Implementation entry.** Use the released dvtm phase workflow and ontology admission. Arm private token capture for the exact worktree and phase. Require a fresh live driver check before edits and a successful completed-run check after each turn before recording or advancing. Missing usage blocks completion. No private journals, transcripts, machine paths or downstream facts in Git.
3. **Focused verification.** Run the plan's §9 tests on the default filter, `uv run python scripts/test_affected.py`, the full issue 171 guard command from the project rules for changes outside planning, and `uv run ruff check`. Expect exit 0. Reproduce any existing red on the untouched base and handle it under the project protocol. No inherited lint exception. Update the component index with code, run `python3 scripts/components_index.py changed --base main --strict` on Python 3.11+ and check against the phase base as well. Include layer, RF6 query, disclosure, API inventory, documentation, packaging and install regressions for surfaces changed. Preserve generated discovery links.
4. **Native evidence.** Default tests cover the compiler, admission, normalizer and failure paths without requiring optional runtimes. Separately select real engine runs for each advertised fragment. Pin the tool, version, inputs, configuration, adapter and reference revision. Provide exact commands at the corresponding spec gate. A skip, unavailable tool, fake driver, compiler-only run or historical receipt cannot qualify a backend. Absent authorization leaves that claim pending. Keep historical, census, proof, distribution, provider and certification lanes outside ordinary verification. Main push CI owns the integrated default suite.
5. **Review and record.** Require an independent phase diff review in a different tool, including a new legal input for each parsing shortcut or special case. Reproduce findings before repair, show red then green controls and revisit neighboring cases. Record refactoring decisions, unresolved work with owner, commands, verbatim summaries, evidence paths and digests, known limitations and exact coverage in each numbered phase record. Use a topic branch and PR. No direct main changes.
6. **Close separately.** Rerun the milestone exit selection on the integrated bytes. Reconcile every phase criterion, earlier record and open question with evidence or an explicitly accepted residual and named owner. Require the close review and a separate close ruling and record. A missing mandatory feature needs a scope ruling. Merge, external publication and certification each require separate authority.

The [open-question register](../../open-questions.md) keeps ownership of canonical JSON convergence, import walkers and test helpers. Before touching the named Soufflé digest or CLI display callers, characterize exported bytes and final newlines under OQ-V72-P1-ARTIFACT-COPIES. Preserve prior evidence bytes and do not claim prior parity opinions for new code.
