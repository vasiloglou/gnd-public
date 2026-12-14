# SF1 verification on 2026-12-13

The exporter and contract are unchanged from `cdd8591c`. The tests in
`89e099074ae86bf22fc4d81a7c6283074353bbec` have SHA-256
`98f454879e6e2eab48951c82872e60fad66fb3da2e81dcef575e3dc69eabe7a7`.
This is evidence for [SF1 §8](../../notes/phase-SF1-spec.md), pending the
completed-turn check and phase record.

## Native execution

The local runtime was the arm64 Tahoe Homebrew bottle of Soufflé 2.5,
extracted outside the checkout and added to PATH for testing. The executable
reported a 64-bit word size and had SHA-256
`0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`.

    uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short
    26 passed, 20 deselected in 7.24s
    exit 0

All 24 operator/function combinations ran against the exact evaluator.
The two further tests check mixed-sign nested absolute values and a
two-clause filter. The latter returns a and d. Dropping either conjunct
would also admit b or c. Ignoring the repeated binding in the second
clause would admit c.

The CLI checks used the following commands with fresh output directories.

    gnd export souffle MODEL POPULATION --raw --out BUNDLE --json
    gnd export souffle-verify BUNDLE --json
    gnd export souffle-run BUNDLE --raw --json

All five invocations of each command exited 0. Each bundle had seven files.
Each result contained exactly one derived relation, `item_is_long`, with the
listed String values. Sizes include the manifest and the original input bytes.

| Input | Predicate | Values | Bytes |
|---|---|---|---:|
| Original issue fixture | end − start ≥ 3000 | a | 5134 |
| Same population | end ≥ start | a, b | 5070 |
| Two endpoint rows | start = −2⁶³ | min | 5158 |
| Two endpoint rows | 2⁶³ − 1 = end | max | 5155 |
| x spans 2 to 10 and y spans 10 to 2 | start < end | x | 5056 |

The endpoint rows were min spanning −2⁶³ to 0 and max spanning 0 to
2⁶³ − 1. The first two cases returned exit 2 and `fragment-unsupported`
without a bundle from the pre-implementation renderer at `91edba82`.

## Compatibility

In a detached worktree at `91edba82`, the same locked dependencies ran
`export_souffle` and `verify_souffle_bundle` on four inputs. The current
exporter repeated both calls. Both revisions returned exit 0 throughout.
The relative file names and bytes agreed for all 36 files. The last
column records the SHA-256 of the manifest alone.

| Dispatch case | Files | Bytes | Manifest SHA-256 |
|---|---:|---:|---|
| base | 9 | 9162 | `940137e9f2ef80f0b15c2e231fdd89cd70b97e9fcb526854f7bbf91fcb279e6f` |
| negation | 9 | 9406 | `0f5b40055779e7c5c71a08ec5fdad2c2c7f72061bccda901666527fe168a7bd3` |
| count filter | 9 | 11385 | `fc0f4b3949759d5dd7bfdd1acb5239d13d786a401eb83f3d189777b3e55fd115` |
| count-join | 9 | 12249 | `63fbbe03d51cafdb38cb3d44d96c9dd5e1ebc1cec6c20ecd30a55e847a621dc2` |

Use the `tests/fixtures/v71/phase6/dispatch` inputs, retaining the source
bytes for base and count-join. For negation, copy base and add a single
`negate` atom over `dispatch_request` with the first reachable clause's head
bindings to that clause. For the count filter, copy count and add
`where: [{left: "$n", operator: ">=", right: 1}]` to `dispatch_count`.
Serialize those two edited models with `gnd.export.souffle.wire`. Use a
resolved directory as the reference root. The initial probe correctly
refused the macOS /var symlink, so the comparison used physical paths.

## Regression sensitivity

For each revision below, extract `src/gnd` with `git archive`, prepend
its src directory to the interpreter search path and check that the imported
exporter resolves under that directory. Run the named current tests from
`tests/test_souffle_integer_filters.py` with pytest `-q --tb=short`.
Only the equality case selects `-m derivation_oracle`. Each of the six
selections exited 1 for the stated reason. The same eleven cases pass on
the current source. This reconstructs the earlier failures after the fact.

| Revision | Test names without the test_ prefix | Failures and observed behavior |
|---|---|---|
| 91edba82 | issue_417_duration_and_bound_variables, fixed_integer_inputs_control_interval_checks | 2 refused filters |
| bc0a02e3 | nested_abs_has_bounded_native_expression_size, join_uses_all_positive_column_ranges_in_either_order | 2 failures from redundant expansion and unsound admission |
| bc0a02e3 | native_integer_operator_matrix[neg-=] | 1 native tool-error |
| a42a1227 | native_compilation_work_is_bounded_before_emission | 1 admission over budget |
| 95e46f7e | deep_arithmetic_budget_is_independent_of_function | 4 admissions over budget |
| 068df4a5 | recursive_clause_expansion_consumes_budget_before_native_execution | 1 admission over budget |

## Scope of the review

The prior review ledgers and their dispositions stand. The status helper
exited 1 for the Integer compiler, export contract and tests. The last repair
and these added tests have no independent review opinion. The prior
[convergence decision](../../notes/auto-intake.md) ends repeated SF1 review.

The tests share one bundle verification helper and continue using the
product writer and verifier. The implementation keeps the interval analysis
and expression work budget together in `IntegerFilters`. No additional
production refactor was needed to cover the remaining cases. These checks
leave the broader composition matrix, guide and close review to their
assigned gates.

## Development checks

The following affected selection includes both named guarded refusals.

    uv run python scripts/test_affected.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name
    258 passed, 26 deselected in 79.66s (0:01:19)
    exit 0

The native selection above ran the 26 cases omitted here. The structure
and inventory gate retains the default lane filter.

    uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 528.73s (0:08:48)
    exit 0

    uv run ruff check src/gnd/export/souffle.py src/gnd/export/souffle_integer.py src/gnd/export/souffle_runtime.py tests/test_souffle_integer_filters.py tests/support/pyrel_application_successors.py
    All checks passed!
    exit 0

    uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

The last two lines summarize repository lint. The full diagnostic list from
`uv run ruff check --output-format concise` (exit 1) is byte-identical to
[the accepted baseline](lint-baseline.txt), independently reproduced at
`91edba82` using the same command in the detached worktree. The owner
accepted those exact diagnostics on 2026-12-13.

    <plugin>/bin/dvt-python scripts/components_index.py changed --base 91edba82 --strict
    changed against 91edba82 (91edba8): 93 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

The component command ran via the plugin's Python launcher before the test
commit. Manual staged checks ran under the [scoped hook exception](readiness-resume.json).
The advisory ownership warning remains in [the intake](../../notes/auto-intake.md).
