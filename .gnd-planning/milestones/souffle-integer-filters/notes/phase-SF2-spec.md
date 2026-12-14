# SF2 · Verify native Integer derivations

## 1. Status

Delegated approval (auto=true), 2026-12-13. See the [ruling](phase-SF2-approval.md).
Implementation requires a fresh measured turn for SF2.

## 2. Provenance

The [plan](souffle-integer-filters-plan.md) at [gate 001](../001-plan.md)
covers [issue 417](https://github.com/vasiloglou/gnd-public/issues/417).
The panel reviewed only the plan (SHA-256
`1ce76663f671e92af829f95f3c25246619f1d295f1ce8772b06ea92c52b17456`).
This completes the [original draft](../evidence/sf2/draft.md) from
`8cb0bc3d` under the scoped delegation. No reviewer has assessed these spec bytes.
The [SF1 record](../002-phase-SF1.md) at `8cd758c9` closes the prerequisite.
Keep its review limitation on repairs after round four and the original
measurement gap. SF1's tests provide controls to repeat against the SF2 tree.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§0–3, issue 417 | Typed comparisons, both reported forms, six operators and four functions | §4 and T1–T2 |
| §4 and [SF1 decisions](phase-SF1-spec.md) | Native parity across references, joins, counts, recursion, negation and empty outputs | T1–T3 |
| §5 and SF1 open questions | Verify old and new bundles, protect disclosure and positive replay, teach the example | T4–T6 |
| §6 | Token order, overflow, accidental weakening, time and size limits | T2–T4 and SF1 refusal regressions |
| §§7, 10 | Keep membership and guarded disjunction refusals and carry both requests to close | D2, T4 and §9 |
| §§8–9, project rules | Separate the native gate, audit actual outcomes, review changed bytes, document residuals | §8 and §11 |

> SF2 repeats the public compatibility tests and separately records the explicit native execution requested for the milestone gate. For the issue fixture, subtraction returns only item a, while end >= start returns a and b. Native skips cannot satisfy that gate. Closure records all discrepancies, artifact identities and outstanding related requests.

T1 pins the row expectations. T4 repeats compatibility. Record native evidence
for T1–T3, T5 and T6 separately from the default lane, including every skip,
the executable digest, version, word size, revision, test totals and elapsed time.

## 4. Standing rules

- **Totality.** Parse structured files with the existing loaders. Check status
  before reading extensions. Retain invalid-input and tamper cases in T4.
- **Bound the algorithm.** Use small finite populations with a cycle and a
  disconnected component. Keep native process limits, time the matrix and
  retain the work-limit controls in T2–T3.
- **Validation order.** T4 rejects edited bytes before execution. T5 refuses
  unsupported proofs before executable lookup. Keep overlapping refusal tests.
- **One policy walk.** Exercise the public exporter throughout. Compare its
  results with the evaluator. Do not parse generated Datalog to infer results.
- **One normative home.** The packaged export contract owns the rules.
  T6 demonstrates them with a runnable example and a link from the guide.
- **Measure contested representations.** T1–T3 compare complete typed rows,
  including empties. T4 checks exact reconstruction and the legacy profile.

## 5. Goal

Export, verify and run each admitted fixture with exit 0 on POSIX Soufflé
2.5 with 64-bit words. Require identical derived relations and an empty
unavailable map. A missing tool, a skipped case or a partial comparison leaves
this gate open. Keep the refusal bands in T2, T4 and T5.

## 6. Design

| Capability | Component searches and source checks | Decision |
|---|---|---|
| Export, verify, run and explain | `souffle`, `native witness`, public service and runtime tests | Reuse `export.service`, `export.souffle_bundle` and `export.souffle_runtime` |
| Compare all typed rows | `exact extension`, `derivation parity`, parity corpus and reference tests | Reuse `semantics.extensions`, reference binding and the independent scalar encoder |
| Check public output | `redaction`, `disclosure`, service and CLI handlers | Reuse `export.command` and service projections |
| Run the example | `tutorial`, `runnable example`, Git searches in tools and tests here and at `91edba82` | Adapt the runtime page for the existing `tools/run_tutorials.py` group |

The index lists no external component for these operations. Soufflé is the
external executable. Use the existing runtime probe and tutorial preflight.
No dependency, product entry point or serialized format changes.

**Tests.** Extend `tests/test_souffle_integer_filters.py`. Use the public
`gnd.api` aliases with their existing signatures.

- `export_souffle(model_path, population_path, *, reference_root=None, out=None, raw=False)`
- `verify_souffle(bundle_path)`
- `run_souffle(bundle_path, *, executable="souffle", raw=False)`
- `souffle_witness(bundle_path, targets_path, *, executable="souffle", raw=False, out=None)`

Publish into fresh directories with explicit raw permission. Read the same
model and candidate independently. For fixed inputs use `bind_references(model,
*, root)` and the combined view from `bind_population(model, candidate, *,
references)`. Compare to `gnd.extensions.exact_extension_envelope(model,
population)`. Check cell primitives against model roles, then use
`_oracle_identity_token(value, primitive)` in
`tests/test_public_derivation_parity_corpus.py` to compare sorted row lists.
The older transport in `tests/test_public_derivation_parity_tools.py` converts
rows to a set. Preserve duplicates in this comparison so excess rows fail.
Compare every key and position, including empty lists and repeated values.

**Documentation.** Use `docs/runtimes/souffle.md` for executable blocks in
a fresh working directory. Link the example from `docs/guides/exports.md`
and retain its contract link. Clarify the execution and proof boundary in
`src/gnd/skills/gnd-export/references/export-contract.md` and update
`dev/components/COMPONENTS.md` for the tests. Check actual references in
`src/gnd/skills/gnd-export/SKILL.md`, `tests/test_packaged_skills.py`,
the migration fixture and `tests/support/public_v71_witness_corpus.py`.
Measure live pin sites before changes. Keep historical evidence intact.

## 7. Decisions

| Decision | Delegated ruling (auto=true), 2026-12-13 |
|---|---|
| D1 · Native parity | Compare all derived rows to the independent exact evaluator and pin the issue results explicitly. Accept the extra native calls. A successful tool exit alone misses elided predicates and missing outputs. |
| D2 · Compatibility | Check verification, CLI disclosure and witness eligibility independently. Preserve refusal of unproved ranges, membership and guarded disjunctions. Supporting a broader fragment or proof kernel would need separate design and evidence. |

## 8. Tests and verification selection

T1–T5 use the focused test module above and existing public suites. Each
pytest selection must exit 0. The following exit codes describe the operations
asserted by those tests.

| Case | Required observation |
|---|---|
| T1 · Issue | Use `tests/fixtures/souffle_integer`. Export, verify and execute with exit 0. For `sub(end,start) >= 3000` require only a. For `end >= start` require a and b. Include a reversed span as a negative control for the latter. |
| T2 · Terms | Exit 0 for the six comparisons with add, sub, neg and abs. Distinguish equal and unequal operands, 2 and 10, negative values, nested expressions, signed endpoints, reordered or repeated bindings, both conjuncts and an empty result. Keep unsafe intermediate and signed-minimum negation/abs at exit 2 and exhausted work at exit 4. |
| T3 · Composition | Exit 0 for fixed Integer reference input and empty input. Reuse the dispatch count case and fixture helpers for direct and copied count operands, downstream joins and counts. Test filtered recursive reachability and stratified negation with included and excluded rows. Preserve exit 2 for unproved arithmetic on the full count interval. |
| T4 · Integrity | Verify legacy goldens and intact filtered bundles at exit 0. Edit a filtered program and update its manifest size and digest. Require verification and run to reject at exit 3 before execution. Retain membership and guarded-disjunction precedence at exit 2. |
| T5 · Disclosure and witnesses | Default CLI run exits 0 with null extensions, executable path and digest. Check against the raw result. Direct and transitive filtered targets return 2 and `fragment-unsupported` before tool lookup with no certificate. A supported unrelated positive target in the same bundle remains provable and independently replayable at exit 0. |
| T6 · Tutorial | Export and verify the duration example offline. Execute it explicitly, assert the returned item and show the limits. Both tutorial invocations exit 0. |

- **Direct and impact.** Run `uv run pytest -q tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_external_runtime_tutorials.py tests/test_documentation_tutorials.py --tb=short`. Run `uv run python scripts/test_affected.py` with the guarded membership and disjunction nodes from SF1. Include any additional consumers found during implementation.
- **Native, separately authorized.** Run `uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short` and `uv run python tools/run_tutorials.py --group runtime-souffle --lane souffle`. Run the same tutorial group with `--lane offline` for the offline gate.
- **Structure and lint.** Repeat the project's complete structure and inventory guard list recorded in SF1. Run focused Ruff, strict component checks against `8cd758c9` and manual staged checks. Require exit 0. Also run `uv run ruff check` and compare concise output to the [accepted baseline](../evidence/sf1/lint-baseline.txt). Only the identical 116 inherited diagnostics at exit 1 are covered.
- **Broader suites.** The main push owns the full default suite. No additional historical, distribution, proof, census or certification lane is selected.

## 9. Outside SF2

No new operator, constraint projection, general coercion, aggregate redesign,
proof axiom, supported tool version, release or certification. Reopen the
affected decision and identify invalidated evidence if a regression demands
a product change.

## 10. Size

The draft estimated 100–180 test lines and 20–40 documentation lines.
Allow roughly 180–280 test lines for separate reference, recursion, witness
and CLI checks, 35–65 lines on the executable page, 2–6 in the guide and
up to 10 each for contract and component descriptions. Record actual sizes.

## 11. Approval instrument and review

Use this prose with the retained issue, dispatch and legacy fixtures.
The behavior, failure codes and serialized forms were fixed in SF1. This
phase checks them through independent execution. No separate spec review.
Use one independent Claude diff review on the implementation, reproduce
findings, check neighboring cases and record a refactoring review. Keep the
full GND panel for milestone close after both records.
