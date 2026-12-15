# GND · ci-performance

**Draft 1 · 2026-12-15 · Codex · auto=false.** Independent review has not run. The owner has not selected the Full GND panel for this milestone. Plan ruling pending.

**Goal** — Cut the longest Linux test job on main by 10% at identical coverage. Close on §9 evidence and an owner ruling.

## 0. Binding design rules

Change scheduling only. Preserve filters, fixtures, relative order and assertions. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) on totality, bounded work, validation order, one policy, one source and measurement. An experiment census cannot prove test execution.

## 1. Scope, sources and authority

[Main CI](https://github.com/vasiloglou/gnd-public/actions/runs/49624305180) at `19a2ff23` took 59 minutes. Four Linux jobs ran for 47.8, 49.7, 39.2 and 58.9 minutes. The owner requires all coverage preserved. The 25,193 passes and 50 skips are observations, never fixed quotas.

## 2. Contract proposal and product behavior

Keep `--ci-shard` 1–4. Replace partial top-20 timing estimates with complete per-module setup, call and teardown totals. Use each cost once. Retain count estimates for unseen modules.

## 3. Dependencies and artifact homes

Reuse the longest-first scheduler in `scripts/ci_shards.py` and checked-in `scripts/ci_module_seconds.json`. Neither has an indexed runtime owner. `exp.junit` handles experiment acceptance. No new dependency.

## 4. Phases, deliverables, named criteria and inherited residuals

### Phase 1 — Balance the four jobs

In the first two implementation hours, extend the shard tests below. Replay a small real collection with a slow module and an unseen module. Require a lower peak and repeatable assignments.

| ID | Observed source and obligation | Gate |
|---|---|---|
| G1 | `CONTRIBUTING.md` Linux runners and `module_shards` · document reproducible timing refresh | Budget in §9 |
| G2 | `tests/test_pull_request_policy.py` shard tests · extend to real filtered collections | Exact partition and negative controls |
| G3 | `.github/workflows/development.yml` candidate, regression, installed and phase2 · preserve all lanes | Workflow and contribution checks |

dvt-obligation {"id":"G1","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"G2","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"G3","producer":"phase-1","consumer":"phase-1"}

## 5. Documentation and compatibility

Phase 1 documents refresh and reproduction in `CONTRIBUTING.md`. Keep PR smoke and affected tests, macOS cases, both OSes for release and sdist-built wheels, artifact checks and final conjunction.

## 6. Risks and controls

Reject invalid or partial timing updates. Compare combined node IDs, including multiplicities, with the filtered unsharded collection on the same revision. Replacing a missing ID with a duplicate must fail. Preserve per-lane outcomes, skips and expected failures.

## 7. Out of scope

No worker expansion, result caching, witness shortcuts, release changes or helper consolidation from `.gnd-planning/open-questions.md`. Hosted macOS queue delays remain separate.

## 8. Execution, approval and review

Commit before one authorized Full panel round. Classify findings and obtain the plan ruling. Gate the v2 spec, driver, checks and cadence. Arm private usage capture, verify it live and require completion before recording. Test first, review the diff independently, review refactoring and record. Close separately with evidence, question sweep, Full panel and owner ruling. PR and merge remain separate.

## 9. Verification and affected consumers

Gather complete pytest reports on a pinned revision. Freeze weights from one run before scoring both schedules on another at equal capacity. Require **10% lower maximum summed test time** across four shards. Report total compute and queue delay separately. Keep the replay estimate distinct from hosted results.

Run `uv run python scripts/test_affected.py`, project structure guards, `uv run ruff check` and strict index checks. Verify actual outcomes on the next normal main run. Until then, hosted verification remains pending.

dvt-mvp {"version":1,"outcome":"Balance a skewed Linux collection","core":["phase-1"],"requirement":"G2","command":"uv run pytest -q tests/test_pull_request_policy.py -k shard","expected":"Lower peak in the example, stable module ownership and every selected node exactly once","checkpoint":"First two implementation hours"}
dvt-plan-review {"driver":"codex"}
dvt-close {"phases":["phase-1"],"questions":["What improved at equal coverage and what remains unverified on hosted runners?"],"requirements":{"G2":"uv run pytest -q tests/test_pull_request_policy.py -k shard","policy":"uv run pytest -q tests/test_pull_request_policy.py"},"slow":{"command":"uv run python -m pytest -p scripts.ci_shards --ci-shard \"$CI_SHARD\" -q -ra --tb=short --durations=20","trigger":"Integrated main push, CI_SHARD from 1 through 4","reason":"Full default suite stays in CI"}}

## 10. Owner decisions and open questions

The target is proposed. Keep the baseline pending a ruling if evidence or gains fall short. Resolve the installed reader’s rejection of the tracked `.planning` link before native execution. The plan lives in `.gnd-planning`.
