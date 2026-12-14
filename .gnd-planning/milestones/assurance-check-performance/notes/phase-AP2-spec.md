# AP2 · Public generator loop, report parity and timing replay

Implementable once the AP1 record and delegated approval are committed.

## Provenance

[Effective plan](assurance-check-performance-plan.md) §§0–11 and
[001](../001-plan-gate.md), [AP0](../002-phase-AP0.md) and
[AP1](../003-phase-AP1.md). AP0 review r1 F6 and r2 F1–4 apply to the
measurement. Earlier reviews cover prior bytes only.

## Obligations

| Source | Discharge |
|---|---|
| #424, §§1, 4, 9 and 11.1–3 | Paired protocol below, using original inputs and both public routes. Separate cold, warm-up and measured counts per mode. |
| §§0, 2, 6 and 11.4 | Repeat varied population parity and positive, dirty, restored controls. Check scope IDs and the complete report digest. No change to execution consumers. |
| §§3, 5 and 10 | Document default behavior and limitations, supply an executable generator example and add a release note. No opt-in. |
| §§7, 8 and 11.5 | Keep current lanes, independent diff review, refactoring review and record. Close panel separately. |
| AP0 r2 F1–4 | Verify input cleanliness externally, validate both available walks, use reverified rows, start from the root and inspect saved import paths. |
| AP1 | Repeat the structural gates and current report tests. Separate timing claims by mode and report the residual cost. |

## Standing rules

1. **Totality belongs to the function, not the caller.** Use public loaders and surface real exit codes, including non-acceptance. No new runtime input.
2. **Input caps do not bound algorithms.** Use a finite generator with two different loaded snapshots. No new readers or unbounded example.
3. **Validation order.** Validate/load under one model before evaluation. Compare complete public payloads with the fresh service. The session closes even on failure.
4. **One walk over all kinds.** Both APIs use the same candidates. No filtering by outcome or scope. Account for every batch and every profile.
5. **One normative home.** The API reference owns the example and operating limits, the release note links there, plan §11 owns acceptance.
6. **Measure contested questions.** Use the schedule below. Preserve the effective comparison threshold and raw results even if performance regresses.

Plan §0 remains binding. No change to authentication, trace, reports, refusals,
dependencies, model queries, schema, canonicalization or dispatch. Test each
route and availability separately. Extract the actual example with the
repository Markdown reader. No matching specific prose or hard-coding the
answer in a fixture. Reproduce any review defect and distinguish later repairs
from reviewed bytes. A single phase reviewer cannot cover close.

## Goal

Exit 0 on the executable example and the reversed replay. Show that each
absent-evidence route's slowest warm batch beats its own fastest baseline
batch with identical report bytes under canonical JSON. Account for all
differences in synthetic fixture digests.

## Design

| Capability | Component searches and fallback | Decision |
|---|---|---|
| Generator loop | `repeated check population session`, `generator loop example`, git grep for EvaluationSession and markdown_blocks | Reuse cli.api and tests/support/markdown_sections.py. No new runner. |
| Timings and parity | `assurance performance benchmark`, `production identity report` and AP0 tool inspection | Reuse AP0 runner and benchmark, AP1 tests and unoptimized checking service. |

- `docs/reference/python-api.md` (~35 lines). A self-contained fenced Python
  example under a named heading. Use importlib.resources for bundled approvals
  files, load one model with its two different populations, then iterate the
  candidates and call the public API with an optional EvaluationSession.
  Document evidence discovery on every check, residual positive costs and
  execution consumers. No guarantee of a particular latency or release.
- `docs/release-notes.md` (~5 lines). An Unreleased entry linking to that section.
- `tests/test_assurance_check_measurement.py` (~35 lines). Execute the extracted
  example and compare its results with independently loaded inputs and ordinary
  reports. Exercise both APIs and guard against a no-op demonstration. Keep
  the pre-existing freshness controls.
- `evidence/AP2/` contains readiness and raw candidate data. `notes/AP2-results.md`
  holds all observations and reproduction commands. Retain the spec, ruling,
  independent review under notes, then a numbered phase record. No runtime edit.

## Decisions

| ID | Options and cost | Ruling |
|---|---|---|
| D1 | Historical run with another interpreter or reverified run under current dependencies with variable background load. | (o) 2026-12-13 delegated. Use the reverified run and keep the entire spread. |
| D2 | Compare only verdicts or compare all fields, accounting for a changed source digest. | (o) 2026-12-13 delegated. Compare full reports with fresh controls. Explain and isolate any version-dependent digest. |
| D3 | Ship a new entry point or a tested example using existing APIs. | (o) 2026-12-13 delegated. Use the tested example. |

## Tests and experiment

- `uv run pytest -q tests/test_assurance_check_measurement.py --tb=short` must
  exit 0. First show that the new example test fails against the old page.
  Repeat AP1 varied-population, missing-evidence, changed nested content and
  recovery checks. The two routes must return the same complete report as
  the fresh service on each input in each state.
- `uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py tests/test_incremental_sessions.py tests/test_release_docs.py tests/test_release_text.py tests/test_release_version.py tests/test_ossie_docs.py tests/test_il6_walk.py` must exit 0 under the ordinary lane. Includes release
  headings, version claims, page links, session behavior and freshness.
- `uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short` must exit 0. Run both strict index checks against the
  AP1 record. Focused Ruff must exit 0. Compare full `uv run ruff check` to
  [the owner exception](auto-intake.md). Only that identical exit 1 is allowed.
- Before other AP2 tests, run from the project root at the AP2 gate with
  byte-identical runtime to AP1 commit 1898ea85. Verify HEAD and clean src/gnd, tools, lock, fixture and replay before
  and after. Check no untracked runtime or tool files and no external origin.
  `uv run python .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl --candidate --reverse`
  must exit 0. Compare against AP0 reverified-baseline.jsonl from 81bb99a6.
  Check identical tool, runner, lock, fixture, interpreter, host and package
  layout. Record five cold calls per default route, each followed by one
  excluded warm-up and 200 measured calls. For each authenticated synthetic
  route use three batches of three, with the same cold and warm-up boundaries.
  Retain the six separate profiles and validate their measured denominators.
  The runner checks all 22 jobs. Verify all default report hashes match.
  Check whether changing just the production roster field on the synthetic
  candidate to the old value reproduces the original report digest.
  Report every mean, range, median, absolute difference and baseline/candidate
  ratio. Apply §11.2 at full precision. Separate the reporter estimate, cold
  costs, authenticated costs and timing noise from the default warm gate.

## Out of scope

No further optimization, cache, certificate, release, broad validation,
API signature change, live feedback emission or publication.

## Size

About 40 documentation and 35 test lines. No new production code.

## Approval instrument

Prose and D1–3 under the owner's named auto=true delegation. An independent
close panel and separate ruling follow this phase.

## Supplemental diagnostic · approved 2026-12-13 under auto=true

The available fixture took longer in the AP2 replay. Check for an effect
of dispatch order without changing any acceptance gate, source, measurement
tool, fixture or default timing budget. This is a local, untimed-setup
diagnostic on the same installed candidate, separate from plan §11. Compare
the original service order to report-only service order with the same
model, population and authenticated fixture. Exclude one warm-up each and
alternate which goes first over 12 adjacent pairs. Assert execution presence
on one side and absence on the other, a real digest and identical payloads.
Retain all 24 calls in evidence/AP2/order.jsonl. Compare medians and
pairwise differences and count slower report calls. Neither a statistical
test nor a substitute for independent public batches. Contention can affect
individual calls. This diagnostic cannot attribute between-run variation.

Run from the repository root with `uv run python -` and the following input.

```python
import json
import sys
import time
from importlib import resources
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path[:0] = ["tests", "tools"]
from support.public_release_fixture import synthetic_release
from measure_assurance_check import digest
from gnd import api, checking_service

files = resources.files
pkg = files("gnd")
source = pkg / "examples/approvals"
model = api.load_model(source / "model.orm.yaml")
pop = api.load_population(source / "state.pop.yaml", model=model)
with TemporaryDirectory() as tmp:
    root, _ = synthetic_release(Path(tmp), pkg)
    with patch.object(resources, "files", lambda name: root if name == "gnd" else files(name)):
        def run(report_only):
            return checking_service.run_check(model, pop, report_only=report_only)

        expected = run(False)
        check = run(True)
        assert expected.execution is not None and check.execution is None
        assert expected.payload == check.payload and check.payload["assurance"]["scope_digest"]
        for pair in range(12):
            for flag in ((True, False) if pair % 2 else (False, True)):
                start = time.perf_counter_ns()
                result = run(flag)
                elapsed = time.perf_counter_ns() - start
                assert result.payload == expected.payload
                assert (result.execution is None) == flag
                print(json.dumps(dict(pair=pair, report_only=flag, ms=elapsed / 1e6,
                                      digest=digest(result.payload))))
```
