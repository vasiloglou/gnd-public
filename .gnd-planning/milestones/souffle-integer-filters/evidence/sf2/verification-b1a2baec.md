# SF2 verification on 2026-12-13

This report covers [T1–T6](../../notes/phase-SF2-spec.md) on reviewed
revision `91cb63c65f8e34b6cd21195dd368ca400df63eb9` and the follow-up
`b1a2baec74a296035e521e118c31b3ad5961658d`. The phase adds tests,
a runnable example and documentation. The exporter is unchanged. See
[the review brief](../../notes/reviews/phase-SF2-r1/brief.json) for the
original SHA-256 values and the table below for the three changes. The initial measurement check passed. The phase
record requires a separate completed-turn check.

## Native checks

The executable was the arm64 macOS Homebrew bottle of Soufflé 2.5 extracted
outside the checkout and selected through PATH. Its SHA-256 was
`0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`.
The version probe reported 64-bit words.

    uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short
    59 passed, 22 deselected in 19.66s
    exit 0

After the review, the same command with an isolated temporary directory
returned `59 passed, 22 deselected in 20.06s` and exit 0. The final varied
subtraction cases pin the expected rows independently for all six comparisons.

| Selection | Cases | Observations |
|---|---:|---|
| T1 · Issue | 1 | On the original input, the duration rule returned a and the order rule returned a and b. The order control admitted equal endpoints and 2 to 10, and excluded 10 to 2. |
| T2 · Operator matrix | 48 | Six operators × four functions × two populations. The varied cases each selected a proper nonempty subset. The shared cases include nested unary terms and empty results. |
| T2 · Other terms | 4 | Both signed endpoints matched their own rows. The multiclause selection returned a and d. Nested absolute values returned a. |
| T3 · References | 2 | The fixed snapshot returned a. A snapshot with no spans still produced the named empty relation. |
| T3 · Composition | 2 | Both body orders produced reachable counts A=4, B=1, C=4 and E=1. The copied count filter kept B and E. The downstream join and negation returned only B→D and E→D. |
| T5 · Disclosure and replay | 2 | Default CLI output withheld extensions and tool path and digest. The unrelated target produced a positive certificate that replayed at exit 0. |

The parity helper checks all public relation names, the primitive sequence
of each row and sorted identity tokens against the independent evaluator.
It requires an empty unavailable map. It preserves multiplicities in the
public result. The native reader itself implements set semantics before
returning that result.

T4 and the refusal part of T5 ran in the default lane. Swapping in a valid
program with a different predicate and updating its byte length and SHA-256
still gave exit 3 for verification and execution. The legacy bundle verified
at exit 0. With a nonexistent executable, a plain filtered target and a
positive copy of it each gave exit 2, `fragment-unsupported`. Neither
wrote a proof. SF1's membership, guarded constraint, overflow and work-limit
controls remained in the selection.

The [SF1 four-bundle comparison](../sf1/verification-89e09907.md#compatibility)
also ran against the retained pre-implementation copies on this machine.
Every export and verification exited 0. All 36 relative paths and payloads
matched those copies. The four manifest digests match the SF1 table.

## Sensitivity checks

These extra controls used temporary files and process-local patches with
the same interpreter and inputs. No tracked implementation was changed.

- After a clean duration run, change one result at a time in the return
  from `api.run_souffle`. Removing a head, removing the only row, duplicating
  it, changing the primitive, adding a cell or replacing a with b each
  raised an assertion inside `native_parity`.
- Temporarily return an empty condition list from `IntegerFilters.compile`
  for the indicated operator, preserving all other cases. Omitting `>=`
  from the issue fixture failed at `item_is_long`. In the dispatch fixture,
  omitting `>=` failed at `dispatch_reachable` and omitting `<` failed at
  `small_count`. The first dispatch probe used a symlinked temporary root
  and returned input-invalid. Using the physical path made the intended
  comparisons reachable.
- In a separate cross-zero case, a String key containing π, a tab and 4
  spanned −2999 to 1. A key containing a double quote spanned −2999 to 0.
  The key `007` spanned −3000 to 1. Both evaluators selected the first and
  third identities exactly.

## Independent review and follow-up

One reviewer is one reviewer. [Claude Opus](../../notes/reviews/phase-SF2-r1/review.md)
returned APPROVE, exit 0. The reviewer ran both filter selections and both
tutorial lanes, plus six new cases including an Integer entity key and a
self-join of spans. Claude checked the proof boundary, tamper refusal and
redaction. The reviewer did not run the affected suite, lint, structure
guards or full suite. See the [three dispositions](../../notes/reviews/phase-SF2-r1/FINDINGS.md).
No item blocked the demonstration.

For F1 and F2, inspect the rendered tutorial for the refusal code and
no-bundle outcome and the guide for the nonaggregate restriction. Both
checks failed on the reviewed text. With `M = 2**63 - 1`, spans
`(-1, M-1)` and `(0, M)` each have duration M. An equality comparison
against M still returns exit 2 with no bundle because independent column
bounds allow the intermediate M+1. The guide and example now identify the
scope and the consequence of this refusal.

For F3, substitute `>=` for `>` and then `>` for `!=` immediately before
`check_spans` passes the varied subtraction fixture to both engines. Each
test passed with this shared mistake, so both expectations of an assertion
failed. After repair, each substitution raised the intended assertion.
The two rendered-page checks also passed. The temporary regression harness
went from exit 1 (four failed assertions) to exit 0. No production mismatch
was observed.

| Rechecked file at `b1a2baec` | SHA-256 |
|---|---|
| `docs/guides/exports.md` | `4cefcd8c432c076c18928e8183936082a112e4081d7097f75143be73e2ba5b82` |
| `docs/runtimes/souffle.md` | `a61f1144f6604b2e98fe206ec12f6625f4a15c517cce5a29c910ad0b515fea94` |
| `tests/test_souffle_integer_filters.py` | `0ca3018913705a7a1192b5a7906f54009518d7587ca093e24fac8b2315870757` |

The round's status command exited 1 after repair. All three ledger rows
are resolved. Those three files have since changed and carry no second
independent opinion. Milestone-wide status also identifies the earlier
SF1 compiler repair. The close panel remains a separate gate. The raw
patch is retained with its 39 single-space Git context lines to preserve
its reviewed digest. Source and authored documentation passed
`git diff --check 12309b26..b1a2baec`.

## T6 · Executable guide

    uv run python tools/run_tutorials.py --group runtime-souffle --lane offline
    8 tutorial blocks passed
    exit 0

    uv run python tools/run_tutorials.py --group runtime-souffle --lane souffle
    Native lanes executed: souffle
    18 tutorial blocks passed
    exit 0

Both commands passed before and after the documentation edits. The example starts at 2500 ms. The endpoint at 5500 qualified and the one
at 5499 did not. The offline total covers prerequisites only. The native
total includes them. An isolated build of the tracked documentation,
overrides, example sources and configuration with the locked docs group
also passed.

    zensical build --strict
    No issues found
    exit 0

    python tools/check_docs.py <temporary-site>
    20895 local links/assets/anchors checked
    exit 0

The four files in the spec's pin inventory had five matching lines for
`export-contract.md`. The skill, migration fixture and witness corpus
helper each had one. The packaged-skills test had two. The file retained
its path. No historical certificate or manifest was refreshed.

## Development checks

    uv run python scripts/test_affected.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name
    260 passed, 59 deselected in 72.74s (0:01:12)
    exit 0

    uv run pytest -q tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_external_runtime_tutorials.py tests/test_documentation_tutorials.py --tb=short
    169 passed, 59 deselected, 13 warnings in 469.80s (0:07:49)
    exit 0

    uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 630.14s (0:10:30)
    exit 0

The 13 warnings concerned pytest removing old temporary directories.
The initial focused and structure runs began before the follow-up.
The changed inputs are the native assertions and two prose passages.
Recheck those surfaces and their consumers on the final tree using a
private temporary directory. The exporter, CLI, packaged contract, fixtures,
inventory configuration and other tutorials did not change in the follow-up.

    uv run python scripts/test_affected.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name
    260 passed, 59 deselected in 87.48s (0:01:27)
    exit 0

    uv run pytest -q tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_external_runtime_tutorials.py 'tests/test_documentation_tutorials.py::test_documented_learning_path[runtime-souffle]' tests/test_disclosure_docs.py tests/test_tutorial_output_blocks.py --tb=short
    77 passed, 59 deselected in 31.20s
    exit 0

    uv run pytest -q tests/test_inventory_pin_home.py tests/test_verification_fixes.py --tb=short
    16 passed in 19.85s
    exit 0

    uv run ruff check tests/test_souffle_integer_filters.py
    All checks passed!
    exit 0

    uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    uv run ruff check --output-format concise
    exit 1

The concise output matched the [accepted baseline](../sf1/lint-baseline.txt)
byte for byte. The inherited diagnostics are the full extent of the owner's
lint exception.

    <plugin>/bin/dvt-python scripts/components_index.py changed --base 8cd758c9 --strict
    changed against 8cd758c9 (8cd758c): 10 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/check.py --root . --staged
    changed against 12309b2686f7ba9492fca332ab8e6f1d84751fdc (12309b2): 5 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    component index exited 0
    exit 0

The first component check preceded review. The staged check covered the
exact implementation tree under the [hook exception](readiness.json).
Project rules were not configured in that helper and its optional branch
checker was absent. Advisory ownership remains unverified.

    <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/check.py --root . --staged
    changed against 91cb63c65f8e34b6cd21195dd368ca400df63eb9 (91cb63c): 3 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    component index exited 0
    exit 0

    <plugin>/bin/dvt-python scripts/components_index.py changed --base 8cd758c9 --strict
    changed against 8cd758c9 (8cd758c): 16 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

Both committed trees matched the respective staged trees. The last strict
component check included the untracked review folder. The full default
suite stays on the main push. No release or certification gate ran.
