# AP0 — Locate the repeated reads and establish a public oracle

**Status.** Draft, 2026-12-10. Pending plan review and owner approval. No baseline run, review opinion or phase execution.

**Provenance.** [Milestone plan](assurance-check-performance-plan.md), sections 0–4 and 9, draft based on `69abaffb`. No predecessor execution evidence is credited to this benchmark.

## Obligations and standing rules

| Source | Discharge |
|---|---|
| Issue #424, 200-call loops and 30-call profile | Design below measures plain and session checks separately on loaded approvals data. |
| Plan §§0, 2 and 4, production and evidence freshness | Two real evidence states and a dirty second call in the test matrix. Use the existing bounded readers. |
| Plan §3 and §9, downstream consumers | Trace execution through projection, receipt and transition before recommending elision. Record each consumer and why it does or does not need execution. |
| Transition performance close, timing variability | Record multiple samples, machine context and counters. Keep timing and tracing in separate runs. |
| Repository standing rules | Each evidence state and API route has its own test. Compare structured reports using the native data model. Keep protocol prose here and record observations separately. No runtime change, new model query, family dispatch, shim or certification in AP0. |

## Goal and design

Exit 0 only if each route yields a comparable result, the instruments distinguish the two sources of roster reads, and every requested sample is present. An absent authenticating fixture or unreachable branch blocks the relevant result.

Proposed `tools/measure_assurance_check.py` (about 130 lines) exposes `main(argv=None) -> int` and emits JSON to stdout. Use `importlib.resources.files("gnd")` and the same model and state as the issue. Keep model/population loading outside the timer. Each API runs in a fresh subprocess with its own warm-up. Record the first call separately, then one untimed call and 200 measured calls per batch, five independent batches per route. Report wall-clock median and range of batch means in ms/check. Repeat ordering in reverse when comparing revisions. Run the separate 30-call profile once per route. Record Python version, platform, revision, import root, session construction boundary and evidence status. Do not mix counters into timing samples.

Count complete walks at both lookup owners (`_wire.production_roster` and the alias in `assurance.evidence`). Wrappers delegate unchanged, and the harness restores them after each run. Also record calls to the full evidence loader, calls to mint execution, public exit codes and assurance projection. Compare complete payloads against the uninstrumented run on the same inputs. Store raw rows by API, evidence mode, cold/warm and batch, then derive summaries. Run timing on the ordinary installation. Use isolated synthetic positive and unavailable controls to compare work by mode, reporting fixture timings separately if collected. AP2 must obtain representative paired timings for both states.

## Decisions for the owner

| ID | Open ruling | Cost |
|---|---|---|
| AP-D1 | Approve five batches of 200 and a separate profile? | Fewer batches shorten runs but weaken the noise estimate. No paid or reserved lanes. |
| AP-D2 | Use scan counts as the deterministic regression gate and paired timing for workload acceptance? | A fixed 6 ms ceiling ties acceptance to the host. Counts alone can miss a cost shifted into the evidence reader. |

## Tests and expected exits

Proposed `tests/test_assurance_check_measurement.py` (about 90 lines) uses short loops for ordinary tests.

| Case | Expected outcome |
|---|---|
| Direct and session route, unchanged input | Each returns the same complete public payload as its fresh control. Row count and denominator match requested loops. Test exits 0. |
| Genuine available and absent evidence controls | Use `tests/support/public_release_fixture.py` and the positive hit control in `tests/test_v63_phase2_cache.py`. Prove availability first, then verify that both reader and producer counters can increment at their actual lookup sites. Missing evidence remains unavailable. Test exits 0. |
| Change a nested roster member after an available check, then restore the fixture | Public assurance follows the fresh reader on both transitions. Semantic check outcome stays the same. Test exits 0. |
| Broken counter, missing sample or falsely labelled positive control | Harness validation exits nonzero. Negative-control test exits 0. |
| Different valid populations on successive calls | Per-call results agree with independent fresh calls for both inputs. Test exits 0. |

Run `uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py`, `uv run ruff check`, and the project guard list. Record verbatim exits. Preserve raw timing and counter data with hashes in `evidence/AP0/`. If current main differs from 0.7.1, describe that difference and identify which results can transfer. A failure to reproduce is a result requiring a revised AP1 proposal.

## Boundaries, size and approval

No cache, new public parameter, production modification, release or certificate in AP0. Estimate 130 lines of measurement code and 90 test lines. The owner gates this prose and the two open rulings. AP1 depends on its findings.

## Delegated AP0 gate, 2026-12-11

AP-D1 and AP-D2 accepted under the owner's milestone-scoped auto=true instruction. Apply plan §11 to the timing threshold, installation states, named consumer tests and three roster attribution sites. Use a fresh child process for each primary batch and the same measurement program on both runtime revisions. The 30-call profile and counters run outside timed batches. Positive mode uses three batches of three warm calls per API. The broken counter control must catch a missing walk where fresh execution is required, while the candidate may legitimately have zero producer walks for report-only checks without evidence.
