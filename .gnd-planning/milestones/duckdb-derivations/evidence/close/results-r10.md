# DuckDB 1.5.5 · Phase 7 private qualification

Measured application a2e6b02bd17452fd6df1882e495b4800654a32dd. Source and tools manifest ae95674365abc7451a573ce2db208729fb4d4ad442069c19e25b30720dbb1320 verified before and after runs on beast-3. [Verification](../phase-7/repair/verification.json) includes the approvals’ unchanged Ruff exception. Direct 159, native 105, measurement 1, consumers 78, affected 456, corpus 78, guards 940 and layer and policy tests 204 passed. Counts overlap. Strict component checks passed. Ownership remains advisory.

## Which SQL numeric bounds, recursion forms and performance claims survived differential testing?

The [phase 6 controls](../phase-6/repair/results.md) and repeated native suite cover signed Integers, canonical Decimal and Rational with 38-digit intermediate checks, exact equality pruning through 18 characters with longer operands checked separately, and final-only rounded Float output. Positive binary reachability passed cycle, diamond, empty and negative higher-stratum controls. Broader recursion and arbitrary projection types remain unqualified.

Each of four runs matched all 200 synthetic heads, expected answer digests, generator, inputs, Python oracle, worker and fixed 20 timed heads against phase 6. Zero missing, refused or unsupported cases in this workload. Five paired samples at 6,200 rows and three at 620,000. See [small](../phase-7/repair/small.json) and [large](../phase-7/repair/large.json). Times in seconds. Timing runs used no external observer and followed focused testing. An initial shell expansion error stopped before the timing driver launched. Both observed runs completed separately alongside focused checks.

| Rows | DuckDB warm median | Python warm median | DuckDB fresh | Python prepared | Python repeated | Crossover reported by driver |
|---:|---:|---:|---:|---:|---:|---:|
| 6200 | 0.032759 | 0.017161 | 0.655120 | 0.288826 | 0.347169 | 1 |
| 620000 | 0.039677 | 0.567156 | 2.919105 | 3.114230 | 2.890176 | 1 |

Warm DuckDB was about 14.3 times faster on the large workload and slower on small. Fresh DuckDB also trailed repeated Python in these runs. No general acceleration or break-even guarantee follows from the sampled crossover.

## F5 · Memory

The Darwin observer and summary in [the original memory report](memory-r9/results.md) were reused byte for byte. Trace and process statistics in the adjacent memory directory preserve ordinal identifiers. All memory values below are bytes. Sample gaps are nanoseconds.

| Scale | Polls | Most readable processes | Highest group RSS | Highest group footprint | Driver wait4 RSS | Largest observed child lifetime footprint | Longest gap | Failed reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| small | 7870 | 5 | 371965952 | 248646128 | 127287296 | 80921200 | 1660000 | 16 |
| large | 97529 | 5 | 1562558464 | 1456098016 | 1417592832 | 105906848 | 8993000 | 16 |

The observer enumerates the driver group including helpers and workers. Sequential readings can miss short peaks or exited processes and RSS can double-count shared pages. Cumulative driver and child high-water values need not coincide. The 256MB connection setting with one thread and no spill governs DuckDB allocations. It gives no ceiling for the driver or the process group.

## Round nine repairs and limits

- F1. The [independent probes](../phase-7/repair/probes.txt) used 20,000 six-column rows copied twice. A one-row filter returned 1 and a grouped count returned (1, 20000) at both 1,000 and 10,000. Overflowing prefixes were discarded. In the wide case, ordering the one-row answer first preserved it. A deliverable 110,000-cell first head still incurred resource-limit with no partial rows. The next call succeeded. The 100,000-cell transfer budget remains distinct from proof and caller limits.
- F2 and F3. Empty and populated String sum, bad projection and String post-filter controls all refused before SQL. Missing roles and incomplete components returned controlled refusals. The first implementation exposed a lint issue corrected on turn two. Twelve API cases and one missing-component regression failed before turn three. All 21 API cases and the new regression then passed. Two earlier refused attempts remain in the private ledgers. The new qualified 0.2.91 route completed the repair without another refusal. The three measured turns recorded 23, 25 and 7 observations with no trace issues.
- F4. The owner amended C3 to private testing only. The unmodified registry still returns unqualified-backend. Integration under #443 owns registration, shared plumbing and parity checks before any public use.

Independent GLM-5.4 review approved. Four valid reviews are required on this candidate.

## Scope of the comparison

The synthetic generator contains 200 named cases and 49 distinct rule definitions. Eight core relations together have 120 rows. Only two queries use the expanding archive tables. These counts establish synthetic coverage only. They do not predict downstream business coverage or production latency.

## Owner amendment and verification scope

# Phase 7 · Output budgets and type admission

Apply the [plan](../../notes/duckdb-derivations-plan.md), [prior controls](../../notes/phase-6-spec.md), [series gates](../../../prepared-derivations/README.md#gates-for-every-phase) and [ninth review](../../notes/reviews/close-r9/FINDINGS.md). The owner amended C3 on December 17. This milestone qualifies the private experiment only. Public registration and integrated parity are deferred to #443. Keep the registry disabled and #443 open. Preserve the distinction between the engine setting and measured process memory.

## F1 · Return budgets

Separate requested heads from dependency work and preserve request order. Charge every intermediate proof under the existing limit while transferring only requested, deliverable rows. Never send overflow prefixes. Distinguish empty success, unavailable and output-limit. Preserve validated payloads, canonical values, disclosure, genuine return caps, cumulative caller limits, five-second deadline and reuse. Exercise both one-row reproductions at both limits, mixed requested intermediates, aggregate, recursion, zero, exact and one-over limits and malformed reply controls. Retain the direct private legacy contract where applicable.

## F2 and F3 · Admission

Conservatively preflight projections, grouping and operations against actual roles and bindings. Reject unsupported aggregate operands and post-filters without regard to input size, including empty inputs. Convert malformed private role maps into controlled refusals before SQL. Keep admitted exact domains and valid comparisons, order and failures. Add adversarial variants and supported controls.

Keep edits to DuckDB private modules, tests and reference, plus minimal shared request and response plumbing required because Plan currently carries the whole closure alone. Preserve other engines and interfaces. Serialize shared edits with #443 integration and rerun checks there. Keep 1.5.5 and both workload denominators.

## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}

## Focused exit checks on beast-3

    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    exit 0 · 105 passed, 9 deselected in 77.92s (0:01:17)

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    exit 0 · 1 passed in 0.17s

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    exit 0 · 159 passed, 105 deselected in 22.91s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0 · 78 passed in 7.12s

    $ uv run python scripts/test_affected.py
    exit 0 · 456 passed, 106 deselected in 59.80s

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0 · 940 passed, 2 deselected in 187.48s (0:03:07)

    $ uv run ruff check
    exit 1 · Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0 · changed against main (b6a9f88): 278 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base b42fb5cc917f1205854240b3d856713e67b839ec --strict
    exit 0 · changed against b42fb5cc917f1205854240b3d856713e67b839ec (b42fb5c): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0 · (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0 · 204 passed, 1 deselected in 73.55s (0:01:13)

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    exit 0 · 78 passed in 3.19s

## Evidence digests

- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/large.json · ad5acddd6f00b6b52b8208a3964477efc968c38056850e4adf6fb10bca8af508
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/probes.txt · 32a380dc05ade2ed586c7f93d0a0bcc6dbdb64fdf0da04ed750d28a1f1c64e5e
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/results.md · 9e7319cc1068c85aaa705b0898e563070b844d7441c47a165b3e30185b759b50
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/small.json · 21cecb1e491476d1784eee9946f70cde1e8c5bf679fc2119add1a977a2bd5a1f
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/verification.json · b510819d15b645e1d4ac331a381cf110d809686f69f7bb40e0a204070b0bd8dc
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-large.csv.gz · fe95853077ceb1ba37993a88d053ea5a90c1a8d104f42ffd076f5e5cd3a64244
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-large.json · 65921afda936af6852c8635db36f5bcb0b2b61211c6f91fd44dbc63d29a960e9
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-small.csv.gz · 797c228f0defecc957ad5f7f430551a8c9e716ae08af90567ade9988f7a75d48
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-small.json · 890df3f6e9c496fb37073d27dc09b0d0762bc793d64a3d86a12497e05fd26b16
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/stats-large.json · 606c31f82c1e506dd42a20a28b174fac6206fcf3e617deebf0e5aa6150a9a5ea
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/stats-small.json · 67881a7ea4c550f0fa51d950e48bcf64efc1cf53bb2e4dbb6e59f6e142a85107
- .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt · a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
- .gnd-planning/milestones/duckdb-derivations/notes/phase-7-gate.md · ba87f9c45f21513072b8e0838bfc4e9bc46c83cdd0c0b6ee5083956afffc1c55
- .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/review.md · 67bb3aeee06b55023f393eb6c364c1a23182f16fab3337673f3b373a0d5534c3
- .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/FINDINGS.md · e4e2f8c11d6e7cb2451906fadd30ac7b091bb15d7af857474f51d035acfa5a74
- .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r9/FINDINGS.md · d9112185bd3c5ace98428b1d53537f9a9a0d8834256650747d9def771449671c

## Record audit

- .gnd-planning/milestones/duckdb-derivations/001-plan-gate.md at 0867e9398c7e · 8 references verified at recording, 0 superseded.
- .gnd-planning/milestones/duckdb-derivations/002-phase-1.md at 9329bbc4f328 · 35 references verified at recording, 10 superseded.
- .gnd-planning/milestones/duckdb-derivations/003-phase-2.md at 6685c5571cc2 · 34 references verified at recording, 11 superseded.
- .gnd-planning/milestones/duckdb-derivations/004-phase-3.md at eed8b002195c · 44 references verified at recording, 10 superseded.
- .gnd-planning/milestones/duckdb-derivations/005-phase-4.md at 76d1d3de5735 · 38 references verified at recording, 7 superseded.
- .gnd-planning/milestones/duckdb-derivations/006-phase-5.md at ec6d80d0ecb5 · 35 references verified at recording, 6 superseded.
- .gnd-planning/milestones/duckdb-derivations/007-phase-6.md at 71b4150951a9 · 34 references verified at recording, 6 superseded.
- .gnd-planning/milestones/duckdb-derivations/008-phase-7.md at cbc2ecf80d90 · 44 references verified at recording, 0 superseded.
