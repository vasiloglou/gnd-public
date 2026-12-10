# Assurance performance for repeated Python checks

Draft, 2026-12-10. No plan review ran because the owner has not selected a panel. No execution delegated. [Issue #424](https://github.com/vasiloglou/gnd-public/issues/424) belongs to [milestone 15](https://github.com/vasiloglou/gnd-public/milestone/15).

**Goal.** A generator can check many small populations in one process without paying for an unnecessary traversal of the installed package on every candidate. Close only with a paired API benchmark, a demonstrated reduction in roster work, unchanged report and assurance behavior, and explicit coverage of the installation modes that benefit.

## 0. Binding rules

Preserve fresh authentication wherever an assurance claim can be made. Never infer unchanged contents from the package directory timestamp. Preserve refusal on unreadable, oversized or unsupported inputs. Retain historical imports and patched lookup sites. Keep execution identities, receipts, trace and model/population binding per call. No certificate issuance.

## 1. Scope, sources and authority

Base inspected at `69abaffb`. The issue reports about 40 ms for plain check and 47 ms for session check on 0.7.1, Python 3.13, macOS arm64. Its 30-call profile attributed 1.63 of 1.86 seconds to assurance. The 5–6 ms figure is the reporter's estimate for the remaining work. These are historical observations. Current timings and the reporter's evidence availability are unknown.

| Obligation and source | Owner and falsifiable result |
|---|---|
| #424, reproduction and request | AP0 reproduces both loops with loaded inputs. AP2 records the before/after cost for each. |
| Producer identity, `assurance/core.py::_mint_execution` and `assurance/_wire.py::production_roster` | AP1 retains current bytes as authority for minted capabilities and each call's own result binding. |
| Positive evidence and dirty second call, `assurance/evidence.py::_cached_load`, `tests/test_v63_phase2_cache.py` | AP1 preserves fresh-reader equivalence for clean, changed, missing and restored evidence. |
| Reuse boundary, `api.py::EvaluationSession.check` and incremental-evaluation/012-milestone-close.md | AP2 compares direct and session results, including different populations. No change to session reuse eligibility. |
| Timing and deterministic work, transition-check-performance/006-milestone-close.md | AP0 separates counters from time. AP2 repeats the same protocol. Neither predecessor is reopened. |
| Project review and gate rules, `.devtools/project.md` | All phases retain focused checks, reviews and owner gates. Closure needs a separate record. |

## 2. Proposed behavior

First establish whether a report-only check can determine that installed evidence is unavailable before it needs a producer identity. Prefer avoiding the scan on that path if the public result equals fresh evaluation and no execution capability is consumed downstream. An unavailable result cannot be remembered across calls without a sound way to notice newly installed evidence. An installed bundle that authenticates remains subject to its independent freshness checks.

For available evidence, investigate sharing a freshly verified digest within a single operation where the existing consistency boundary permits it. Any longer-lived reuse requires a specified trust boundary, lifetime, invalidation, concurrency rules and mutation oracle before approval. Neither unconditional process memoization nor root mtime proves that a nested file is unchanged. Where equivalent reuse cannot be proved, retain fresh reads and publish their cost. If this leaves the reporter's installation mode unimproved, return to the owner for a revised design before closure.

## 3. Dependencies and artifact homes

AP0 → AP1 → AP2 → closure. Keep measurement code under `tools/`, direct tests under `tests/`, results under this milestone's `evidence/AP*/`, and public behavior in `docs/reference/python-api.md`. Reuse the assurance identity and evidence owners described in `dev/components/COMPONENTS.md`. Keep timing instrumentation out of production. No external services or new runtime dependencies.

## 4. Phases and acceptance

| Phase | Deliverable | Gate |
|---|---|---|
| AP0 | [Baseline and equivalence oracle](phase-AP0-spec.md) | Attribute roster walks to minting and evidence authentication separately. Exercise a public check with a genuinely available synthetic bundle and one without evidence. Record the call sites that consume execution. |
| AP1 | Remove avoidable roster work at the proven boundary | On unchanged report-only checks in the optimized mode, zero repeated full producer walks after warm-up over 200 calls per API. Count evidence-reader walks separately and report total work. A fresh run and optimized run agree on complete public payloads. A dirty positive control must lose the old assurance and a repaired installation can recover. |
| AP2 | Public API parity, timing replay and documentation | Both APIs meet AP1, checked against varied populations. Record paired cold and warm distributions for every evidence mode, name the remaining cost, and demonstrate a warm latency reduction beyond run-to-run spread on the reported workload. Document any required opt-in or limits. |

## 5. Compatibility and documentation

AP2 owns the Python API reference, an executable generator-loop example and release note. Report schemas, default assurance meanings, CLI output, public import identities and existing session methods remain compatible. No skill, graphic, distribution format or dependency changes are anticipated.

## 6. Risks and controls

A warm benchmark can hide a permanently unavailable reader. Require an available control before mutating a synthetic installation. Cover nested same-size content changes with restored timestamps, added/removed members, symlinks, root changes, and failure followed by recovery. Check non-filesystem resources using the existing reader fallback. Never share mutable roster rows between callers. AP1 must establish what happens under overlapping calls or a mid-read change before proposing shared state.

## 7. Out of scope

No general checker optimization, cross-process result cache, evidence-bundle generation, certification, release, or reopening of incremental evaluation. A successful synthetic fixture authenticates test data only.

## 8. Execution and review

Default `auto=false`. A separately selected maintained panel meeting the project's four-reviewer bar and an owner plan gate precede phase execution. Each phase needs a concrete approved spec, focused tests, independent diff review, refactoring review and record. Run the affected selector, whole-repository Ruff and project structure guards for changes outside planning. Use ordinary lanes. Submit topic PRs. Merge and certification require their own authorization.

## 9. Verification and closure

AP0 records the exact command, revision, interpreter, package origin, availability and instrumentation controls. AP1 runs direct execution and cache tests including `tests/test_v6_phase6_execution.py` and `tests/test_v63_phase2_cache.py` plus API, receipt and transition consumers. AP2 replays AP0 on paired revisions on the same host and reports the median and range, absolute milliseconds and ratio. Preserve raw results and the full denominator even if a mode is slower. The 5–6 ms estimate is a comparison point. Closure requires all three records, panel review of the closure evidence, a decision on any missed target and owner acceptance.

## 10. Decisions pending

Approve AP0's measurement budget and comparative timing gate. After AP0, decide whether ordinary calls can avoid minting, whether either installation mode needs an explicit snapshot API, and what guarantees such an API would expose. Do not implement a weaker freshness policy under the existing API. Exact AP1 and AP2 commands depend on the selected design.
