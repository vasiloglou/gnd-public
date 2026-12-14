---
milestone: souffle-integer-filters
station: phase-SF1
skill: n/a -- repository development, not a gnd-solve station over a domain model
scope: phase-SF1
date: '2026-12-13'
gates:
  - command: <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/install.py --phase-readiness --root . --target origin/main
    exit: 1
    output: not installed in this clone
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py arm --repo <repo> --milestone souffle-integer-filters --phase phase-1 --journal <private>
    exit: 0
    output: ''
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py check --repo <repo> --milestone souffle-integer-filters --phase phase-1 --harness codex --session <private>
    exit: 1
    output: 'usage capture: start a fresh driver prompt after arming; verify the submit hook and journal path'
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py check --repo <repo> --milestone souffle-integer-filters --phase phase-1 --harness codex --session <private>
    exit: 0
    output: Live implementation run ID retained privately.
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py check --repo <repo> --milestone souffle-integer-filters --phase phase-1 --harness codex --session <private> --completed <private>
    exit: 0
    output: 61 observed implementation rows, zero unknown rows in each counter, no trace issues.
  - command: uv run python scripts/test_affected.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name
    exit: 0
    output: 258 passed, 26 deselected in 79.66s (0:01:19)
  - command: uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short
    exit: 0
    output: 26 passed, 20 deselected in 7.24s
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 0
    output: 937 passed, 2 deselected in 528.73s (0:08:48)
  - command: uv run ruff check src/gnd/export/souffle.py src/gnd/export/souffle_integer.py src/gnd/export/souffle_runtime.py tests/test_souffle_integer_filters.py tests/support/pyrel_application_successors.py
    exit: 0
    output: All checks passed!
  - command: uv run ruff check
    exit: 1
    output: Found 116 errors.
  - command: uv run ruff check --output-format concise
    exit: 1
    output: Found 116 errors.
  - command: cmp <baseline> <current>
    exit: 0
    output: ''
  - command: <plugin>/bin/dvt-python scripts/components_index.py changed --base 91edba82 --strict
    exit: 0
    output: 'changed against 91edba82 (91edba8): 95 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: <plugin>/bin/dvt-python <plugin>/skills/process-milestone-phase/scripts/review_tool.py status .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r*
    exit: 1
    output: Three files changed after the last independent reading.
  - command: <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/check.py --root . --staged
    exit: 0
    output: component index exited 0
  - command: <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/check.py --root . --range 31e4505c..HEAD
    exit: 0
    output: component index exited 0
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/coders_tool.py check --base de9a08ee --pending <message-file>
    exit: 0
    output: 'check: 4 commit(s) checked after de9a08ee, 0 refused'
  - command: 'ruling: delegated (auto=true) approved .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF1-spec.md sha256 b41599493b8052ae54c931c4c8b23277948bbd4e25029bed93869a25197ab0bb'
    exit: n/a -- ruling
    output: SF1 accepted within the scope of gate 001 and the owner exceptions documented below.
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately selected CI.
  reason: Focused export, native, inventory and compatibility checks cover this phase. No historical replay was selected.
evidence:
  - path: .gnd-planning/milestones/souffle-integer-filters/001-plan.md
    sha256: 148d155e94861b816575411aad4d2cef051cec19518079fb25fc87bdf4162ca7
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/souffle-integer-filters-plan.md
    sha256: 1ce76663f671e92af829f95f3c25246619f1d295f1ce8772b06ea92c52b17456
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF1-spec.md
    sha256: b41599493b8052ae54c931c4c8b23277948bbd4e25029bed93869a25197ab0bb
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/auto-intake.md
    sha256: ae96067a519bfc68745dd997427ab578636ac852abfa2c314bacbe7d42b94899
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/verification-89e09907.md
    sha256: 8421cbb27398f7e4bc995e5827a372e4adaa15f2142d46fc0733f15496b6055b
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/lint-baseline.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/readiness-resume.json
    sha256: 079329269aaf467f53a0e6bfe6b2ee41837f67b173849a745b643901be3f18e8
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r1/run.json
    sha256: 1844ed6570cf1af33fdb1d182b1ca66f22b918f8053027bd4f677e7bc8491293
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r1/review.md
    sha256: d84a1287d2becb3251d8c38931e194fa3f842bb349fbd8aed0d7daaae8a3f08a
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r1/FINDINGS.md
    sha256: 1cad7c75771923603d18a7dd22ccb4bc552899561301069efc3bec17b0f29d09
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/run.json
    sha256: 1f3d1c0efff7c96c67e5988eff643ec7b60329b1363e41b3e76ca427aa772470
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/review.md
    sha256: 7a1e63678c2920edf0b8be9cbc944b617985603e17cb2386172753713414e4d1
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/FINDINGS.md
    sha256: 751d2cd4b2ca8289e542c498749dd9e3257bf746904b184b1a869e390354b277
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r3/run.json
    sha256: 98dd7b65a55c60063554191f72ba233a1d114982f1b91b774bd9f7ee7a90e199
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r3/review.md
    sha256: de239f9068b200c6daabb2a5cb7f59f4750fb23c2762857aa49e05baa87addd1
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r3/FINDINGS.md
    sha256: 99355519810e972a0fcb8c859c4a8606e262c31f98470379cfb72eb9aee89b3e
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r4/run.json
    sha256: beb3c3cd085e74a3ec6f0e0bedb41d291195504a47b0b7376ffc9dbe306238ee
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r4/review.md
    sha256: 1d99038043845a1b2dfbb0b96be71aac69607e58ef318545767778bb541ba32d
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r4/FINDINGS.md
    sha256: 80e6f85b601e67d2fd07532f7f95bf9a3e72aaec1391a65253b8823d846c017b
  - path: .devtools/ontology-policy.json
    sha256: 3a1079abff74559414632ae443afbd6d873b6276612ad7d4d6bc5467537ea4d2
  - path: dev/components/COMPONENTS.md
    sha256: 25743f399dc1b25029c820d57d1465ca583423912edad3beb6fb08426b15c84a
  - path: dev/components/graph.md
    sha256: 2e9adca296ee2967d0472440e77373c93cc571ebf7f4709c57a69c14e37678c9
  - path: dev/components/modules/export.md
    sha256: 09415a76226aba1a2e19f2fa708350357afd02b4ecc164e26e61b9c59c791795
  - path: src/gnd/export/souffle.py
    sha256: c4d1726c4426850c77761c8aa1c26ffc4c86a275ee800bae2aa8aa049db3eaa4
  - path: src/gnd/export/souffle_integer.py
    sha256: 39c9509605e9c918a495cd49e7b5acf05654e079d91a87e41006ba2339f83fe5
  - path: src/gnd/export/souffle_runtime.py
    sha256: 8de395ceab954255ed915a2bb1361171fd0eb95d50eca1d5d96d6c7ee315a1f0
  - path: src/gnd/skills/gnd-export/references/export-contract.md
    sha256: 31689e04529b28304cd5ca1c5c7c12e95dac5b757be64d3038981445654cb9b7
  - path: tests/fixtures/souffle_integer/base.pop.json
    sha256: 74541fe00c51ba26aa199bcc63f3b2ae12f1c2ecd1f098fa0f9f7a4019e3b969
  - path: tests/fixtures/souffle_integer/dynamic-query-successor.json
    sha256: 2e7c34dfb579a5bdcb1d1657366d342e6d9c617446662d6d34ffa9c79a94b867
  - path: tests/fixtures/souffle_integer/model.orm.yaml
    sha256: 7cadd984bdaa8cc04023dd3ce3ccdbf99270cc321453fb52e98f6a7c6e7c2c12
  - path: tests/support/pyrel_application_successors.py
    sha256: 995b3aeefc18f2928ed8e930db70733a3aebc23e538de7f207c1db229279872c
  - path: tests/test_souffle_integer_filters.py
    sha256: 98f454879e6e2eab48951c82872e60fad66fb3da2e81dcef575e3dc69eabe7a7
  - path: tools/gnd_layers.json
    sha256: a56b266325554770a3601e811452819fae744cd0a31f69547d6859b20bf78f88
---

# SF1 · Bounded Integer derivation filters

The affected, native and guard selections exited 0. Repository Ruff exited
1 with the owner's accepted baseline. SF1 is complete on the topic branch.

## What shipped

The [approved scope](001-plan.md) covers comparisons over Integer operands
in nonaggregate rules. The exporter keeps ordinal identifiers and the
original token format. It selects a separate support profile only when a
filter uses the new compiler. The compiler propagates column intervals
through positive bindings, head literals and count results. It checks
every intermediate before emission. Unprovable ranges return 2. Exhausted
compilation budgets return 4 without publishing files. The native witness
path checks the target's dependencies before executable lookup.

Relative to `91edba82`, the three exporter modules added 205 lines and
removed five. The focused test file added 355 lines, 95 above the high
estimate, because the four repair rounds and the added reference, overlap
and multi-clause controls required distinct failing examples. The export
contract, layer map, component descriptions and query inventory successor
track the changed behavior. The owner separately selected advisory ownership.
Its missing source scope still prevents an ownership claim.

## Gate output (verbatim)

    258 passed, 26 deselected in 79.66s (0:01:19)
    26 passed, 20 deselected in 7.24s
    937 passed, 2 deselected in 528.73s (0:08:48)
    All checks passed!
    Found 116 errors.
    changed against 91edba82 (91edba8): 95 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

[Verification](evidence/sf1/verification-89e09907.md) records the selections,
the executable identity and the baseline comparisons. The final index
rerun above includes the verification and intake changes. The range check
used HEAD `89e09907`. Staged checks ran separately before each resumption
commit. The [readiness inspection](evidence/sf1/readiness-resume.json)
found no installed hook and no enabled reachability policy. The owner
authorized manual checks for SF1 and SF2 on December 13.

The owner's December 13 instruction was “I accept the 116 inherited Ruff
diagnostics for this milestone.” The [concise output](evidence/sf1/lint-baseline.txt)
matched the detached pre-implementation checkout and the measured revision
byte for byte. This acceptance excludes new diagnostics.

**Delegated approval (auto=true), 2026-12-13.** The owner renewed the named
milestone delegation in this conversation. Gate 001 binds the plan and
SF1 prose. I accept SF1 under D1 and D2, with the existing conservative
range and work limits and the review boundary below. This ruling covers
the verified SF1 implementation and tests only.

    ruling: delegated (auto=true) approved .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF1-spec.md sha256 b41599493b8052ae54c931c4c8b23277948bbd4e25029bed93869a25197ab0bb

## Capture and recovery

The original work predates this checkout's measured turn. The initial
entry checks exited 1 before setup and on the arming prompt. The subsequent
implementation turn passed entry and rechecked that work. Its completed
check exited 0 with 61 observations, no unknown rows in any counter and no
trace issues. This establishes coverage for the recheck only. The earlier
gap remains. The observer uses `phase-1` for SF1. Session and run identifiers,
raw counters and traces remain private. This record is written in the
following coordination turn.

## Measured criteria

Both issue cases exported and verified. Native execution returned only
a for the duration predicate and both a and b for the ordered endpoints.
The 24 operator/function combinations agreed with GND. Two further native
cases discriminated mixed signs, conjunctions and repeated bindings.
All 36 files in four legacy bundles matched. Eleven current regression
cases failed as intended on earlier source revisions. This reconstruction
shows sensitivity. The history does not establish a red-only commit before
implementation, since the first tests landed alongside the compiler.

## Independent review and refuted premises

One reviewer is one reviewer. Claude returned 5, 3, 2 and 2 findings
in [round 1](notes/reviews/phase-SF1-r1/FINDINGS.md),
[round 2](notes/reviews/phase-SF1-r2/FINDINGS.md),
[round 3](notes/reviews/phase-SF1-r3/FINDINGS.md) and
[round 4](notes/reviews/phase-SF1-r4/FINDINGS.md). All twelve have recorded
repairs. Round 2 had two repair-generated findings out of three and reached
the convergence stop. Two further rounds had already run before resumption.
The [intake](notes/auto-intake.md) preserves that deviation. No further
SF1 round ran. Review status exited 1 for the compiler, contract and tests
changed since review. The last repair and additional tests have regression
evidence without an independent opinion on those bytes.

The first round disproved direct equality as a safe translation for shared
operands. Two ordered comparisons preserve numeric equality without cyclic
aliases. The next rounds showed that linear emitted text alone does not
bound optimizer work. The budget now charges expansion depth, interactions
between comparisons and possible recursive specialization. The four ledgers
and negative controls above identify the failing inputs and repairs.

## Refactoring review

**Refactors EXECUTED.** The focused tests use a shared verification helper
for profile, write, reconstruction and byte equality checks. The same
default and native selections passed after the change. The compiler keeps
range propagation and charge accounting together. The product writer and
verifier remain shared. No production refactor was deferred.

## Boundary — what this result does not establish

Intervals can reject safe expressions over correlated columns. The work
budget is conservative and provides no universal wall-time guarantee.
Membership and guarded disjunctions remain unsupported. Computed rows
provide no constraint verdict or new witness axiom. The two deselected
guard cases were outside this gate. No merge, release or certification
was performed.

## Open questions

- SF2 owns full composition parity, fixed inputs, tamper and disclosure
  checks, witness boundaries and runnable documentation.
- At close, disposition the two additional requests from issue 417 with
  the export maintainer. Membership and constraint projection remain
  separately scoped. Retain the inherited lint and review limitations.
