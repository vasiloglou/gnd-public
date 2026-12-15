# Questions feedback · auto intake

## 2026-12-14 · Owner instruction and pending choices

> I approve the questions-feedback r3 plan. Process the milestone in auto

The owner's message in this chat delegates the seven phases in order and
close under the [plan ruling](../001-plan-gate.md). Preserve that delegation
on resume. Verify any later choices against the owner's own messages.

At intake, no new external calls or setup changes were authorized. The
bundled request covers a GLM diff review via stdin in each phase, a full
GND panel at close, a private measured Codex driver, commit hook handling
and the D7 dependency. These choices are pending. The review ceiling is
one initial and at most one repair round per artifact, subject to convergence.
No new plan panel, helper, version update, broad replay, live host run,
publication, certification or merge was selected.

## 2026-12-14 · Readiness after the plan ruling

The integrated base is `507ee843711a1874e13d95b96a9de3f4b17ac220`.
The approval commit is `22eee898`. No phase has an approved spec, completed
criteria, diff review or completion record yet. The order below applies even
where the product inputs are independent.

| Phase | Product dependencies | Next action once eligible |
|---|---|---|
| 1 | PR 441 integrated | Resolve entry checks and reconcile the draft with the integrated tests |
| 2 | Independent inputs | Specify need probes, limits and evidence after phase 1 |
| 3 | 2 | Specify checkpoint recovery, decisions and growth |
| 4 | 1, 2 | Specify question rules and cases |
| 5 | 4 | Specify acceptance and re-evaluation |
| 6 | 2–5 | Specify the six scores and input identities |
| 7 | 1–6 | Specify the offline proof and author guidance |

### Phase 1 entry and acceptance

- Milestone and phase ontology admissions exited 0 with the advisory
  “missing source scope: supply sources and exclusions”. Ownership is unverified.
- The installed dvtm 0.2.14 commit-checks command
  `install.py --phase-readiness --root . --target origin/main` exited 1.
  The hook is missing. Entry requires installation and a passing recheck
  or a phase-specific owner exception. The original JSON is local only at
  `.venv/qf-entry-1.json`, SHA-256
  `9e1781f16e9d2ec01e69546f90a184eb9dc581edfcf91342bf4ebea415475c9b`.
  The summary below omits machine-specific paths.

```json
{"hook":{"state":"missing","detail":"not installed in this clone"},"checks":{"index":{"configured":true,"installed":true},"project_rules":{"configured":false,"installed":true}},"reachability":{"state":"not_enabled","source":null}}
```

- The preflight `usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-1 --harness codex --session <redacted>`
  exited 1 before arming. The worktree has no matching active phase.
  Arm the exact worktree, require a fresh driver's entry check to exit 0
  before editing, and verify observed usage after each turn with
  `--completed <redacted>`. Controller use needs explicit consent.
- The independent phase diff review and four-reviewer close panel need
  explicit selection before use. Do not reuse plan opinions.
- D7 still blocks phase 1 acceptance and close. On the integrated code,
  `uv run ruff check --statistics` exited 1 with 116 errors and
  `uv run pytest -q tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short`
  exited 1 with `1 failed in 4.24s`. The first failure is the unpublished
  intake linked from the predecessor's 019 close. The scaffold's document
  checker found failures in seven predecessor files and zero in this
  milestone. Require passing integrated checks or a dated D7 ruling and
  corresponding plan and spec updates. Preserve the predecessor records.

### Phase 1 preparation

The [draft](phase-1-spec.md) remains at SHA-256
`86a7a6db931c2a233267d4a8e68a3d4dbbac538989a8dbe91d86815b35f93520`.
Add [the integrated validation module](../../../../tests/test_validation_hints.py)
to G1 at the spec gate. Its SHA-256 is
`0b6276d8f3c99bf8b3c4d7fedca421a743704594608c440e3afcc4817838c547`.
The baseline command `uv run pytest -q tests/test_validation_hints.py --tb=short`
exited 0 with `16 passed in 0.46s`. The planning-only affected selection
`uv run python scripts/test_affected.py` exited 0 with `153 passed in 1.90s`.
Repeat the selections on the implementation diff.

| Cases | Existing evidence in the integrated module | Gap to cover |
|---|---|---|
| T1 | `test_aggregate_where_explains_scope_and_input_filter` covers both forms and nested right operands | Full ordered paths, left operand, CLI text and JSON and API parity |
| T2 | No repaired calculation here | Distinct samples with equal values, filtered sum, legal output comparison |
| T3 | `test_unbound_without_aggregate_has_no_grouping_advice` and `test_malformed_where_is_not_an_input_filter` | Public exits and invalid head without comparison advice |
| T4 | Validator checks only | Repair the full role declarations and validate through the CLI |
| T5 | `test_reading_permutation_suggests_role_names_in_placeholder_order`, `test_reading_does_not_suggest_an_unverified_order`, `test_shared_spelling_is_resolved_only_when_the_other_labels_disambiguate` and `test_invalid_role_does_not_produce_a_suggestion` | Reuse these cases for reservation, ambiguity and malformed roles |
| T6 | `test_many_repeated_roles_do_not_require_permutation_search` checks elapsed time and the end of the suggestion | Check the full order and multiplicity independently of the suffix |
| T7 | No disclosure control here | Verify withholding, a readable control, customer mode and unchanged input bytes |

The existing part of G1 also passed on the integrated code before any
implementation. The following baseline command exited 0 with
`254 passed in 77.43s (0:01:17)`. It excludes the new phase 1 module.

```sh
uv run pytest -q tests/test_validation_hints.py tests/test_model_validation.py tests/test_v62_phase4_validation.py tests/test_v62_phase4_aggregate.py tests/test_oq1c_date_aggregates.py tests/test_disclosure_mode.py --tb=short
```

## 2026-12-14 · Owner selection for all seven phases and close

> I approve GLM phase reviews, the full GND panel at close, the Codex controller and manual commit checks for all seven phases. Amend D7 to require zero new failures against the pinned base and continue in auto.

The owner's message in this chat supersedes the pending intake above.
Use GLM via stdin for each phase diff, then the full maintained GND panel
at close (Gemini via agy, four valid opinions required). Limit each artifact
to the initial round and at most one repair round subject to convergence.
Send only the public spec, diff, tests and supporting evidence. Keep the
plan review closed. No additional external actions were selected.

For phase-1, phase-2, phase-3, phase-4, phase-5, phase-6 and phase-7
individually the owner accepts the missing hook with manual staged checks
before every commit. Retain the original inspection result for each.
Leave the shared Git settings alone.

The owner selected the proposed one-driver Codex App Server controller
with hooks disabled for its own process, private local transcripts and
journal, and no client settings changes. Arm the linked worktree per phase
and check entry and completion for every turn. Codex 0.177.4 verification
in phase 1 returned 0 for arm, live entry and completed checks. The driver
read the history for the integrated validation module. Three observations
covered 10145 fresh and 53282 cached input tokens, 269 output, zero unknown
rows and no trace issues. The earlier unarmed preflight was before capture.
No implementation changes were made in this verification turn.

[Amendment 1](plan-amendment-1.md) replaces D7 for this milestone. Upstream
maintenance retains the inherited failures for resolution before release.
