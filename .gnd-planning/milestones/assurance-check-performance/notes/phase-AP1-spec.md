# AP1 · Producer identity for report-only checks

Implementable once the AP0 record and the delegated ruling below are committed.

## Provenance

[Effective plan](assurance-check-performance-plan.md) §§0–11, [plan ruling](../001-plan-gate.md),
[AP0 record](../002-phase-AP0.md) and [AP0 consumer survey](AP0-baseline.md).
AP0 review [F6](reviews/phase-AP0-r1/FINDINGS.md) distinguishes transport from
report work. No review of that earlier code counts as an opinion on this change.

## Obligations

| Source | Discharge |
|---|---|
| #424, §§1–4 and 11.1–3 | Exercise loaded approvals through both APIs. The independent 30 and 200 call profiles count producer, fingerprint and full reads outside the timed calls. |
| §§0, 2, 6 and 11.4 | Retain the evidence reader, complete trace and result identity. Compare full reports for different populations and both installation states against the unoptimized service. |
| §3, AP0 F6 and §9 | Keep explicit receipt, transition, CLI and feedback bindings. Run all consumer tests below. Transport may also call assurance.transport.producer_identity when preparing a live receipt. |
| §§5, 7, 8 and 10 | Decisions D1–3 settle the API and freshness boundary. Keep public schemas, imports, options and refusal behavior. Leave timing and documentation to AP2. |
| Project rules and intake | Retain manual checks, advisory ownership, exact lint comparison, independent diff review, repair review on a blocker only, and the AP1 record. |

## Standing rules

1. **Totality belongs to the function, not the caller.** The same bounded loader handles Path and other resources, failures and recovery. Keep the service's refusal handling and test both states.
2. **An input cap bounds the document, not the algorithm.** Reuse the existing bounded reads and roster limits. No new parsing, directory walk or cache.
3. **Validation order is part of the design.** Keep input checks, evaluation, trace capture and projection. At the report boundary use the order below. Test a real positive followed by mutation and repair.
4. **One walk over all kinds.** Delegate every scope ID to derive_assurance_scope and certify_result. Assert whole payloads, including uncovered IDs, across calls.
5. **Normative prose has exactly one home.** Plan §11 owns the acceptance predicates. The service owns dispatch and core owns identity. AP2 owns public guidance.
6. **Resolve contested representation questions by measurement.** Require positive controls, counts and parity. The paired wall-time decision awaits AP2.

Plan §0 also prohibits timestamp shortcuts, stale evidence, leaked producerless
executions and shared result bindings. Test a same-size edit with restored mtime.
An authenticated fixture with no covered rows must still expose real digests.
Test both directions of availability and both paths of the dispatch. No new
schema, caller-computed digest, policy matcher, operator, family, mapping,
model query or compatibility shim. Keep all current patch sites. Apply the
project's code-fitted-to-examples check to each new branch. For each repair,
first reproduce it, then rerun affected checks and track which bytes were read.
A single phase reviewer cannot discharge the panel gate.

## Goal

Exit 0 on each focused test and profile with no producer walk in 200 warm
absent-evidence report calls per route. Preserve all assurance fields and
fresh producer binding for every execution consumer.

## Design

| Capability | Component searches | Decision |
|---|---|---|
| Report routing | `check population report execution`, `validate public receipt evidence` | Adapt cli.api and check.service. Both ordinary routes end in _check_unresolved. |
| Execution identity | `producer execution receipt`, `assurance evidence identity` | Adapt assurance.policy. Reuse assurance.identity, assurance.evidence and assurance.transport unchanged. |
| Measurement | Same searches plus inspection of AP0's measure_assurance_check.py and test | Reuse AP0's --candidate mode and real fixture. Adapt the tests. |

- `src/gnd/api.py` (~2 lines). Only _check_unresolved opts in with
  `report_only=True`. EvaluationSession.check reuses this route. Keep
  check_with_receipt, extensions and transition calls on their current defaults.
- `src/gnd/checking_service.py` (~18 lines). Add keyword-only
  `report_only: bool = False` to _run_check, _run_check_raw and _certify_assurance.
  For an ordinary report consult load_assurance_evidence once per call.
  If unavailable, skip just producer identity. Otherwise compute independent
  current producer identity. Derive scope, certify with that call's evidence,
  and discard the private execution at the result boundary. Preserve the default
  mint → scope → load → certify order for execution consumers. No absent-state
  memoization. Retain the refusal branches and no producerless capability in
  a returned service result on report-only calls.
- `src/gnd/assurance/core.py` (~8 lines). Add keyword-only
  `require_producer: bool = True` to _mint_execution. Use the existing missing
  producer representation only inside unavailable report work. Keep trace,
  execution completeness, extraction route, model, population, result and band
  validation. Positive claims still require matching digests. Each call owns
  its own values. Concurrent changes have the existing reader's retry and
  fail-closed semantics. No atomic snapshot promise.
- Update the relevant entries in `dev/components/COMPONENTS.md` and affected
  generated index pages. Use `tests/test_assurance_check_measurement.py` for
  candidate tests. Keep AP0's runner, tool, input and lockfile unchanged.
  Retain profiles and inspection under `evidence/AP1/`, decisions, review and
  findings under `notes/`, then the numbered record.

## Decisions

| ID | Options and cost | Ruling |
|---|---|---|
| D1 | Skip all minting and risk losing trace and scope, or keep per-call values and skip only the unused walk. | (o) 2026-12-13, delegated. Keep the values. |
| D2 | Cache a negative result and miss new installations, or run the reader every time. | (o) 2026-12-13, delegated. Read every time. No snapshot API or opt-in. |
| D3 | Reuse a positive fingerprint as the producer and lose the independent comparison, or retain both reads. | (o) 2026-12-13, delegated. Keep both reads and publish the cost. |

## Tests and experiment

Every listed test command must exit 0 after implementation. Before editing
runtime code show a failing producer-count regression against AP0.

- `uv run pytest -q tests/test_assurance_check_measurement.py --tb=short`.
  Both routes, changed populations, available, absent, dirty and restored
  reports against fresh execution. Exercise producer and reader counts and
  prove explicit execution still binds on every call. Keep all AP0 negative
  controls, including suppressed positive producer and frozen evidence.
- `uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py tests/test_public_assurance_feedback.py tests/test_public_assurance_feedback_surfaces.py tests/test_v6_phase6_execution.py tests/test_v6_phase6_transport.py tests/test_v6_phase6_report.py tests/test_tp3_check_receipts.py tests/test_incremental_sessions.py tests/test_v61_phase2_api.py tests/test_public_exact_scope_guards.py tests/test_v62_phase4_assurance.py tests/test_public_transition_api_guards.py`.
  Includes v63 cache roots, file addition/removal, symlinks, special entries,
  read refusal, retry and non-Path fallback. TP3 receipts and incremental
  sessions check branch and reuse behavior. Execution, transport, report,
  feedback, transition and public API modules cover retained consumers.
- `uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short`.
  Use default lane filters. Strict component index against the AP0 record.
  Changed Python files must pass Ruff. Full `uv run ruff check` may exit 1
  only for the [unchanged inherited output](auto-intake.md).
- For each route run `uv run python tools/measure_assurance_check.py --candidate --route ROUTE --mode installed --count 200 --profile`
  and repeat at 30, then available at 3. Require exit 0, all requested calls,
  unchanged report per mode, zero installed producer walks and separate positive
  producer and fingerprint counts. Exclude first call and warm-up. No timing
  conclusion from instrumented calls. A missing counter or unexpected walk
  must fail. Compare with AP0's full denominator.

## Out of scope

No wall-time decision, documentation change, release, distribution change,
new dependency, certification, general optimization or change to session reuse.

## Size

About 28 source and 150 test lines plus affected inventory and evidence.

## Approval instrument

Gate this prose and D1–3 under the owner's named auto=true delegation. AP0
already supplies executable discriminators. A separate digest-bound ruling
must precede implementation.
