# Phase 1 · Map existing tools

## 1. Status

Ruled December 23, 2026 under `auto=true` ([ruling](phase-1-gate.md)). Replaces draft r1, which is in history at 92096d86.

## 2. Provenance

[Plan r4](trace-tool-integration-plan.md), sections 0 to 10, and the [plan gate](../001-plan-gate.md). Baseline source: GND 0.7.8 at 92096d86, plus the process cleanup fix merged at 3e9a9bae. No review has run over this spec.

One premise the plan review relied on is refuted. [phase-1-premises.md](phase-1-premises.md) says `gnd export souffle` refuses the expense model. The refusal came from passing `--out` without `--raw`, which `export_souffle` in `src/gnd/export/souffle_io.py` rejects. Without `--out` it exports the model and exits 0. Lean does refuse, with `fragment-unsupported`.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §4 C1 | Owner, version, consumer, negative case, two decisions, evidence and sample for every row | §6 row format, §8 T1 to T9 |
| Plan §2 | Census of modules that load a model | §6 census, T9 |
| Plan §2 | Unknown-rule probe with a control and models A and B, run separately | §6 probe, T2 |
| Plan §0 | No support by shared parser; keep legacy inputs and refusal order | One run per consumer; no source change |
| Plan §6 | No local paths or raw bindings in samples | §6 samples, T9 |
| Plan §9 | Focused command, affected tests, lint, guard list | §8 |
| Plan §5 | List entries needed in shared navigation | Phase record |
| Plan §10 | Which consumers must support trace rules | Decision D1 |

## 4. Standing rules

1. Totality: no new reader. The fixture is trusted test data.
2. Input caps: no new algorithm, so no time-bound test.
3. Validation order: observed and reported, not changed.
4. One walk over all kinds: one table drives every CLI row; no copy per consumer.
5. One home: `notes/tool-compatibility.md` holds the contract. The fixture holds expected observations and the test holds no decisions.
6. Measure contested questions: every decision cites a run.

## 5. Goal

Every B1 to B10 consumer has a row whose observations are repeated by `tests/test_trace_tool_compatibility.py`, which exits 0. Changing any recorded exit or message makes it exit 1.

## 6. Design

No file under `src/gnd` changes.

| Path | Content |
|---|---|
| `tests/fixtures/trace-compatibility/consumers.json` | One entry per CLI consumer: `id`, `boundary`, `argv` with `{model} {pre} {steps} {post} {out} {project}` placeholders, and for `control`, `A` and `B` the expected `exit` and a `contains` string |
| `tests/test_trace_tool_compatibility.py` | Builds the probe models from the expense fixture, runs the table and holds the Python-only cases |
| `evidence/phase-1/samples.json` | Normalized output of the same runs |
| `notes/tool-compatibility.md` | The contract: rows, census, evidence path, gaps, skill impact |

**Probe models.** `control` is the parsed expense model written back as JSON. `A` adds `"trace_rules": [{"id": "read_before_cancel"}]` at the top level. `B` adds the same key to `operations[0]`. Walks against `B` carry an `operations_digest` recomputed with `gnd.transition.operations_digest`.

**Decisions** use the plan's two tables. `silent` and `gap` rows name the owning milestone.

**Samples** replace the repository root and temporary folders with `<repo>` and `<tmp>`, and keep at most 40 lines per stream. The expense data is synthetic.

**Census.** Each module that calls `load_model` or `load_model_bytes` outside `src/gnd/model` gets a row ID or an exclusion with a reason.

**Reuse.** `support.cli_runner` for in-process runs, the expense fixture, and the walk session fixture in `tests/fixtures/public-walk-floor`. No component search is recorded, because no component is added.

## 7. Decisions

| ID | Question | Ruling (delegated, December 23, 2026) |
|---|---|---|
| D1 | Which consumers must support trace rules in the first release? | Plan section 10. Phase 1 records what each does today and changes nothing. |
| D2 | Prose or a fixture corpus as approval instrument? | Prose. The expectations are observations of existing code, not a design. |
| D3 | Should tests pin today's gaps? | Yes. A gap test names the gap, so a repair must update the row. |
| D4 | Run native engines? | No. Lean, Soufflé and PyRel programs are inspected, not executed. Their rows say so. |

## 8. Tests

| ID | Case | Expected |
|---|---|---|
| T1 | Expense walk, audit and plan mode, CLI against `api.transition` | Equal payloads, exit 0, report versions 7 and 8 |
| T2 | Every table row on control, A and B | The recorded exit and text |
| T3 | Malformed bindings (wrong type, missing, extra) and an unknown operation, CLI against Python | Exit 3, equal issues, exact path and rule ID |
| T4 | Unseen input: two approvals in one walk, the second on expense 44 with a boolean where the approver name belongs | Exit 3 at `$.steps[2].bindings.approver`, and no finding on step 1 |
| T5 | Changed operation signature against the old walk | Exit 3, `transition:operations-digest-mismatch` |
| T6 | Receipt: stale population, other model, serialization | `ReceiptRefused` with its reason; `TypeError` |
| T7 | Session with a walk: a denied attempt, then an accepted one, then offline replay | Both attempts retained in order; replay accepts; a tampered attempt is refused |
| T8 | Prepared operation checks on Python, DuckDB and Soufflé | Verdict on Python; `unsupported-operation-backend` on the other two |
| T9 | The fixture covers unique IDs, both decisions' inputs, and samples without local paths; the contract names every fixture ID | Pass |

Focused gate:

```sh
uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short
```

Also `uv run python scripts/test_affected.py`, `uv run ruff check`, and the guard list in the project rules. The slow lane is not run: this phase changes no source. Known red before the first edit, reported by the coordinating session: 116 ruff findings and four failures in `tests/test_rf1_session_pins.py`.

## 9. Out of scope

Repairing gaps, a trace rule format, native engine runs, public documentation, and the phase 2 vectors.

## 10. Size

dvt-estimate {"source":[0,0],"tests":[200,380],"fixtures":[150,450],"generated":[0,0]}

## 11. Approval instrument

This prose, ruled under the delegation. One independent reviewer in another tool reads the diff.
