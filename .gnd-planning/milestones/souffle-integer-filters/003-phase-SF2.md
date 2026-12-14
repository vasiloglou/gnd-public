---
milestone: souffle-integer-filters
station: phase-SF2
skill: n/a -- repository development, not a gnd-solve station over a domain model
scope: phase-SF2
date: '2026-12-13'
gates:
  - command: <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/install.py --phase-readiness --root . --target origin/main
    exit: 1
    output: not installed in this clone
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py arm --repo <repo> --milestone souffle-integer-filters --phase phase-2 --journal <private>
    exit: 0
    output: ''
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py check --repo <repo> --milestone souffle-integer-filters --phase phase-2 --harness codex --session <private> --journal <private>
    exit: 0
    output: Live implementation run ID retained privately.
  - command: <plugin>/bin/dvt-python <plugin>/skills/coders/scripts/usage_capture.py check --repo <repo> --milestone souffle-integer-filters --phase phase-2 --harness codex --session <private> --journal <private> --completed <private>
    exit: 0
    output: 107 observed implementation rows, no unknown rows and no trace issues.
  - command: uv run pytest -q tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_external_runtime_tutorials.py tests/test_documentation_tutorials.py --tb=short
    exit: 0
    output: 169 passed, 59 deselected, 13 warnings in 469.80s (0:07:49)
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 0
    output: 937 passed, 2 deselected in 630.14s (0:10:30)
  - command: uv run python scripts/test_affected.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name
    exit: 0
    output: 260 passed, 59 deselected in 72.74s (0:01:12)
  - command: uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short
    exit: 0
    output: 59 passed, 22 deselected in 19.66s
  - command: uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short
    exit: 0
    output: 59 passed, 22 deselected in 20.06s
  - command: uv run python scripts/test_affected.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name
    exit: 0
    output: 260 passed, 59 deselected in 87.48s (0:01:27)
  - command: uv run pytest -q tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_external_runtime_tutorials.py 'tests/test_documentation_tutorials.py::test_documented_learning_path[runtime-souffle]' tests/test_disclosure_docs.py tests/test_tutorial_output_blocks.py --tb=short
    exit: 0
    output: 77 passed, 59 deselected in 31.20s
  - command: uv run pytest -q tests/test_inventory_pin_home.py tests/test_verification_fixes.py --tb=short
    exit: 0
    output: 16 passed in 19.85s
  - command: uv run python tools/run_tutorials.py --group runtime-souffle --lane offline
    exit: 0
    output: 8 tutorial blocks passed
  - command: uv run python tools/run_tutorials.py --group runtime-souffle --lane souffle
    exit: 0
    output: 18 tutorial blocks passed
  - command: zensical build --strict
    exit: 0
    output: No issues found
  - command: python tools/check_docs.py <temporary-site>
    exit: 0
    output: 20895 local links/assets/anchors checked
  - command: uv run ruff check tests/test_souffle_integer_filters.py
    exit: 0
    output: All checks passed!
  - command: uv run ruff check
    exit: 1
    output: Found 116 errors.
  - command: uv run ruff check --output-format concise
    exit: 1
    output: Found 116 errors.
    note: The accepted concise baseline was identical at 12309b26 and b1a2baec.
  - command: <plugin>/bin/dvt-python scripts/components_index.py changed --base 8cd758c9 --strict
    exit: 0
    output: 'changed against 8cd758c9 (8cd758c): 16 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/check.py --root . --staged
    exit: 0
    output: component index exited 0
    note: Manually run for implementation, follow-up and evidence.
  - command: <plugin>/bin/dvt-python <plugin>/skills/process-milestone-phase/scripts/review_tool.py run .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1 --reviewer claude --wait
    exit: 0
    output: 'VERDICT: APPROVE'
  - command: <plugin>/bin/dvt-python <plugin>/skills/process-milestone-phase/scripts/review_tool.py status .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1
    exit: 1
    output: Three files changed since the independent reading.
  - command: 'ruling: delegated (auto=true) approved .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-spec.md sha256 b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef'
    exit: n/a -- ruling
    output: SF2 accepted with the recorded exceptions and review boundary.
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately selected CI.
  reason: The public export, opt-in native and affected consumer selections address this change. No exhaustive historical replay was selected.
evidence:
  - path: .gnd-planning/milestones/souffle-integer-filters/001-plan.md
    sha256: 148d155e94861b816575411aad4d2cef051cec19518079fb25fc87bdf4162ca7
  - path: .gnd-planning/milestones/souffle-integer-filters/002-phase-SF1.md
    sha256: 26f89e6ecb4a5131a3d9e03bba5e2a5cdffb8c0d43ddd508a422b3e7d4739103
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/lint-baseline.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/verification-89e09907.md
    sha256: 8421cbb27398f7e4bc995e5827a372e4adaa15f2142d46fc0733f15496b6055b
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf2/readiness.json
    sha256: 03f77ae8b9f86d8ad70311e3a52acc1cf090613e710ad5a21c5ac0fad9acce79
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf2/verification-b1a2baec.md
    sha256: d458ba7d404c229471856a23f8f8c12ea27769d753954c7521e75d5a9da1d9f8
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/auto-intake.md
    sha256: ae96067a519bfc68745dd997427ab578636ac852abfa2c314bacbe7d42b94899
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-approval.md
    sha256: 0b968867d7434b1293b96af3ce4a42d051a9ae228b3c5d7530d8586e05ebfa63
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-spec.md
    sha256: b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/BRIEF.md
    sha256: bd717442c79b8267f8d92f916f935badbea8027a3041dd1d7181dae200b97948
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/FINDINGS.md
    sha256: 4894540fb1592c1a2de85a5e71cd5155f00e1d6de650e1d7e41b43e51cfcc3a6
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/brief.json
    sha256: da6dfa6cf91241db89b1eebf2179822177408aa20c398fd331f636cfce900d3d
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/diff.patch
    sha256: 82dcfe494cdc79d5d77d9b3eea1ad9aef3b8916e72a471339774f04c07fc4029
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/review.md
    sha256: 382771366f3dd1d764bd6bf740ab12ea71753a04b171ae5844c8f70cf090e691
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/run.json
    sha256: 69bfd508ae0584e8f4aa04ddead80151d3830664afff5461e73d8e8a04742ecb
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/souffle-integer-filters-plan.md
    sha256: 1ce76663f671e92af829f95f3c25246619f1d295f1ce8772b06ea92c52b17456
  - path: dev/components/COMPONENTS.md
    sha256: ba8d43e9defaa3b86680b48cf98b02b3f48414a54ad469690b80d0f7ed549441
  - path: docs/guides/exports.md
    sha256: 4cefcd8c432c076c18928e8183936082a112e4081d7097f75143be73e2ba5b82
  - path: docs/runtimes/souffle.md
    sha256: a61f1144f6604b2e98fe206ec12f6625f4a15c517cce5a29c910ad0b515fea94
  - path: src/gnd/export/service.py
    sha256: a531b8ac6b82d8b2b3111b4fdc59f8761725b5c665b1a7672d04814dd280d598
  - path: src/gnd/export/souffle.py
    sha256: c4d1726c4426850c77761c8aa1c26ffc4c86a275ee800bae2aa8aa049db3eaa4
  - path: src/gnd/export/souffle_integer.py
    sha256: 39c9509605e9c918a495cd49e7b5acf05654e079d91a87e41006ba2339f83fe5
  - path: src/gnd/export/souffle_io.py
    sha256: 6ca9e0ad74c45436ed2fd2b4ef724c90b61687e8af4c5c36261a1acaec66847e
  - path: src/gnd/export/souffle_runtime.py
    sha256: 8de395ceab954255ed915a2bb1361171fd0eb95d50eca1d5d96d6c7ee315a1f0
  - path: src/gnd/extensions.py
    sha256: dcd63f8bc94dfe71479721de2193fa79818cb9a0e94bb41f987aa5bf4d0d3b22
  - path: src/gnd/skills/gnd-export/references/export-contract.md
    sha256: 1b335ea9014bf0d7a5d062dcf609e2cab5ae0f7eb270f3d8d0eea106056051c6
  - path: tests/fixtures/souffle_integer/base.pop.json
    sha256: 74541fe00c51ba26aa199bcc63f3b2ae12f1c2ecd1f098fa0f9f7a4019e3b969
  - path: tests/fixtures/souffle_integer/model.orm.yaml
    sha256: 7cadd984bdaa8cc04023dd3ce3ccdbf99270cc321453fb52e98f6a7c6e7c2c12
  - path: tests/support/v71_souffle_cases.py
    sha256: 0987df15f26b2d76f1f93ea2591749d8f5a4462ea8fb3bfca3b1adb0ce160361
  - path: tests/test_public_derivation_parity_corpus.py
    sha256: 69dff429138f118d5a3d3a4552040f97855e6f9c5b7cdff26bb283424b92ecc9
  - path: tests/test_souffle_integer_filters.py
    sha256: 0ca3018913705a7a1192b5a7906f54009518d7587ca093e24fac8b2315870757
  - path: tools/run_tutorials.py
    sha256: 339e268774b73dc63e51d1f4a89aa0c895e22c435df91971ef465c649dfe4bf3
---

# SF2 · Native verification and the delta from SF1

The issue examples exported, verified and ran at exit 0. The final native
selection passed 59 tests with no skips. SF2 is complete on the topic branch.
The milestone close review and ruling are separate.

## What shipped

[Gate 001](001-plan.md) approves the [plan](notes/souffle-integer-filters-plan.md)
at its recorded digest. Its initial draft status and outstanding-decision
language describe the original proposal. The [SF1 record](002-phase-SF1.md)
covers the implementation and the [SF2 ruling](notes/phase-SF2-approval.md)
assigns the verification and documentation work here. The owner renewed
auto=true for this milestone and selected native execution and one independent
Claude diff review. The full GND panel is reserved for close.

The exporter code is unchanged since SF1. The focused test module now
invokes the public export, verification, execution and witness interfaces.
It binds the same fixed reference snapshots for GND, requires a complete
exact extension with no unavailable heads and compares every returned row
and primitive. It sorts identity tokens while preserving public row counts.
The executable example demonstrates a one-millisecond difference at the
threshold. The guide links it, the contract separates execution from proof,
and the component index directs affected checks to the suite.

Against the SF2 gate at `12309b26`, the tests added 297 lines and removed
52. Additions exceeded the 280-line estimate by 17 because the original
matrix was retained alongside nontrivial comparisons, composition and
independent row controls. The runtime page added 66 lines, one over its
estimate. The guide added five, the contract seven and the index four.

## Measured criteria

| Obligation | Observation |
|---|---|
| T1 · Issue 417 | On the two-row issue fixture, `sub(end,start) >= 3000` returned a. The plain `end >= start` returned a and b. With additional inputs the latter kept ties and 2 to 10, and rejected 10 to 2. |
| T2 · Terms | 48 matrix cases cover six comparisons and add, sub, neg and abs for shared and varied operands. Every varied predicate has matches and nonmatches. All six comparisons on varied subtraction have direct expected rows. Four further native cases check signed endpoints, nested mixed signs, multiple clauses, repeated bindings and conjunction. Offline controls cover unsafe intermediates and work limits. |
| T3 · Composition | Two reference cases kept a or an empty relation. In two recursive body orders, reachability counts were A=4, B=1, C=4 and E=1. A copied count filter selected B and E. Their missed requests were B→D and E→D after joining and negation. |
| T4 · Integrity | All 36 files across four unfiltered bundles matched the pre-SF1 copies. A valid but different program with its manifest length and hash updated failed verification and execution at exit 3. Membership and guarded disjunctions still refuse at exit 2. |
| T5 · Public boundary | The CLI withheld the rows, executable path and digest by default. Direct and transitive filtered targets refused at exit 2 before executable lookup. An unrelated target was proved and its certificate replayed at exit 0. |
| T6 · Guide | Eight offline blocks and 18 blocks including native execution passed. The 3000 ms example included a and excluded b at 2999 ms. A strict site build passed and 20,895 local links, assets and anchors checked. |

The 59 native cases comprise one issue case, 52 term cases, four composition
cases and two disclosure and replay cases. The 22 default-lane cases are
separate. Deselections are outside each reported count. The [verification
report](evidence/sf2/verification-b1a2baec.md) contains the complete selection,
timings, sensitivity trials, original and repaired revisions and file identities.
The executable was POSIX Soufflé 2.5 with 64-bit words, SHA-256
`0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`.

## Gate output (verbatim)

    169 passed, 59 deselected, 13 warnings in 469.80s (0:07:49)
    937 passed, 2 deselected in 630.14s (0:10:30)
    260 passed, 59 deselected in 87.48s (0:01:27)
    59 passed, 22 deselected in 20.06s
    77 passed, 59 deselected in 31.20s
    16 passed in 19.85s
    8 tutorial blocks passed
    18 tutorial blocks passed
    All checks passed!
    Found 116 errors.

The broadest focused selection and the guard list started before the
review follow-up. All 13 warnings concerned pytest cleaning old temporary
directories. The two guide pages and the native test changed after review.
The final native, affected, documentation, inventory and verification
selections covered those changes, including both tutorial invocations.
Other tutorial groups and the unchanged runtime were outside the repair.
The full default suite stays with the main push.

The owner accepted the inherited Ruff diagnostics for this milestone.
The concise output at `b1a2baec` matches the [original baseline](evidence/sf1/lint-baseline.txt)
byte for byte. A disposable clone at the phase start `12309b26` reproduced
the same output and exit 1. The [readiness inspection](evidence/sf2/readiness.json)
returned 1 for the missing Git hook. Manual staged checks passed under the
owner's SF2 exception. Advisory admission still reports missing source scope.

The local observer was armed as `phase-2` before the implementation prompt.
Entry and the matching completed-run check both exited 0. The completed
turn had 107 observations, zero unknown rows in all five categories and no
trace issues. Run identifiers, transcripts and the journal remain private.

**Delegated approval (auto=true), 2026-12-13.** Under the owner's named
delegation in this conversation I accept the evidence for D1 and D2 of the
approved SF2 specification, with the scope and limitations below.

    ruling: delegated (auto=true) approved .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-spec.md sha256 b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef

## Independent review and refuted premises

One reviewer is one reviewer. Claude Opus [approved](notes/reviews/phase-SF2-r1/review.md)
`91cb63c6` and raised three nonblocking points. The reviewer exercised native
and offline checks, a self-join, Integer entity keys, duplicate projections
and unusual numeric orderings. Claude did not run the structure suite,
affected selection, lint or full suite.

Agreement with the exact evaluator alone could miss a shared operator
substitution. Replacing `>` with `>=` or `!=` with `>` on the input to both
engines showed this gap. Direct expected rows now catch both mutations.
The guide clarifies nonaggregate scope and refusal of the entire export.
[All three findings](notes/reviews/phase-SF2-r1/FINDINGS.md) have reproductions
and repairs at `b1a2baec`. The round status exits 1 for those three changed
files. Their new bytes have targeted tests and no further diff review.
The agreed budget was one round. No plan repair is needed.

## Refactoring review

**Refactors EXECUTED.** The same public parity helper now handles the
old matrix, compound expressions and new composed rules. The fixed-input
builder serves offline and native cases. Reuse of the typed identity encoder,
reference binding and tutorial runner kept these checks independent of the
exporter's predicate translation. No deferred refactor.

## Boundary

No new operator, constraint projection, general coercion, aggregate redesign,
proof axiom, supported tool version, release or certification. The observed
fixtures do not prove parity on every model or guarantee a wall-clock bound.
Conservative intervals can still reject safe correlated spans. Public rows
are already subject to the runtime's set semantics. Verification checks
deterministic reconstruction. Successful computation makes no constraint
or proof claim. SF1's original capture gap and final compiler repair review
boundary remain. The owner's Ruff exception covers only the matched baseline.

## Open questions

- Carry the two related issue requests to the milestone sweep. Membership
  support and a mode for projecting away constraints remain separate decisions.
- At close, retain the documented limits on review coverage, capture,
  advisory ownership and lint. The phase introduces no further product
  questions.
