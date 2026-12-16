# GND · ci-performance

**Draft 2 · 2026-12-15 · Codex · auto=false.** The Full GND panel requested changes to draft 1 (SHA-256 `94ab57b80fe3420cac6d7dd26b3d3a208f2c5d3f2c5e0b0fd82bd5cf902d77d4`). This amendment awaits review and an owner ruling.

**Goal** — Reduce the longest Linux regression job on main by at least 10% with identical test coverage. Only observed job times establish the gain.

## 0. Binding design rules

Change scheduling only. Preserve pytest filters, assertions and fixture scopes. Keep modules intact and retain original collection order within each shard. Follow the [project rules](../../../../.claude/skills/process-phase/references/project.md). An experiment census cannot establish runtime coverage.

## 1. Scope, sources and authority

The owner requires full coverage. [Main CI](https://github.com/vasiloglou/gnd-public/actions/runs/49624305180) at `19a2ff23` recorded four Linux jobs of 47.8, 49.7, 39.2 and 58.9 minutes. Its 25,193 passes and 50 skips describe that run. Compare identities on the pinned workload.

## 2. Contract proposal and product behavior

Keep `--ci-shard` 1–4 and longest-first assignment, breaking ties by module path then lowest runner number. Use the measured module total once for a matching selection. Fall back to the existing per-item estimate for new, filtered or changed selections. Never add the estimate to a measured total.

## 3. Dependencies and artifact homes

Reuse `scripts/ci_shards.py` and `scripts/ci_module_seconds.json`. Keep timing capture in that pytest integration. The indexed `exp.junit` serves experiment acceptance.

## 4. Phases, deliverables, named criteria and inherited residuals

### Phase 1 — Balance the four jobs

Within two implementation hours, extend the shard tests using more modules than workers, including an unseen module and a measured baseline imbalance. Score both assignments on identical durations. Require a repeatable lower peak and zero gain for an unchanged assignment.

| ID | Source and deliverable | Gate |
|---|---|---|
| G1 | `module_shards` and `CONTRIBUTING.md` · refresh and validate weights | Complete timing data and §9 comparison |
| G2 | `tests/test_pull_request_policy.py` · exercise real default and filtered selections | Exact partition and execution outcomes |
| G3 | `.github/workflows/development.yml` · check commands and dependencies | Preserve all acceptance lanes |

dvt-obligation {"id":"G1","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"G2","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"G3","producer":"phase-1","consumer":"phase-1"}

## 5. Documentation and compatibility

Phase 1 documents refresh and reproduction in `CONTRIBUTING.md`. Extend PR smoke checks to protect affected tests, main regression commands, macOS cases, retained candidate identity, release and sdist-built wheels on both OSes, and the `phase2` conjunction.

## 6. Risks and controls

**Refresh.** Validate the complete default collection against one unsharded report or all four shards from one revision. Sum applicable setup, call and teardown costs once. Test rejection of incomplete, duplicate or unexpected records and invalid durations, including negative and nonfinite values. Preserve the last valid file. Top-20 logs cannot supply a refresh.

**Coverage.** Match the four shards’ combined node IDs and multiplicities to the unsharded collection after normal filters. Compare actual baseline and candidate outcomes by node and phase, including errors, skips, xfails and xpasses. Require equality. Test that replacing a test with a duplicate or swapping two outcomes fails even at equal counts.

## 7. Out of scope

No additional runners, cached results, reduced lanes, witness shortcuts or unrelated test cleanup.

## 8. Execution, approval and review

Commit before formal Full review and the plan ruling. Gate the v2 spec, driver, checks and cadence. Arm private usage capture, verify it live and confirm completion before recording. Test first, review the diff independently, review refactoring and record. Close separately with evidence, question sweep, Full panel and owner ruling. PR and merge remain separate.

## 9. Verification and affected consumers

**Before merge.** Pin the current scheduler and weights as baseline. Hold the Linux 3.11 suite revision, selection and runner profile fixed. Freeze proposed weights from one complete run. Score both schedules on a second common trace with matching IDs and multiplicities. Require a lower predicted peak. Extend policy tests for committed weights (proposed `-k timing`), full partition, changed selections and workflow wiring. Run structure guards, `uv run ruff check` and strict index checks.

**Hosted confirmation.** Compare the actual four-shard runs on main with only scheduling varied. Require §6 outcome equality and maximum elapsed job time including setup and collection ≤90% of baseline. Report aggregate compute and queue delay separately. Local close requires replay, partition and focused outcome checks. Record hosted verification as pending until integration.

dvt-mvp {"version":1,"outcome":"Balance a skewed Linux collection","core":["phase-1"],"requirement":"G2","command":"uv run pytest -q tests/test_pull_request_policy.py -k shard","expected":"Repeatable lower peak on common costs, zero gain against itself and exact unsharded membership","checkpoint":"First two implementation hours"}
dvt-plan-review {"driver":"codex"}
dvt-close {"phases":["phase-1"],"questions":["Which complete traces prove the replay and partition?","Which actual outcomes and elapsed times are verified or still pending?"],"requirements":{"G1":"uv run pytest -q tests/test_pull_request_policy.py -k timing","G2":"uv run pytest -q tests/test_pull_request_policy.py -k shard","G3":"uv run python scripts/test_affected.py"},"slow":{"command":"uv run python -m pytest -p scripts.ci_shards --ci-shard \"$CI_SHARD\" -q -ra --tb=short --durations=20","trigger":"Integrated main push, CI_SHARD from 1 through 4","reason":"Full default suite stays in CI"}}

## 10. Owner decisions and open questions

The target is proposed. Gather missing traces on normal main runs under the current schedule first. Withhold the gain claim until hosted confirmation. Propose a rollback PR for coverage regressions and return missed targets to the owner. Resolve the installed reader’s rejection of the tracked `.planning` link before native execution.
