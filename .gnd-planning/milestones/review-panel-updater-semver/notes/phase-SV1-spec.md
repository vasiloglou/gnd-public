# SV1 · Preserve the full updater version

Awaiting owner review.

## 2. Provenance

Derived from sections 0–10 of the [draft milestone plan](review-panel-updater-semver-plan.md), issue 427 and main at 69abaffb. No preceding phase or review round.

## 3. Obligations

| Plan obligation | Discharge |
|---|---|
| C1, both readers and four suffix combinations | Section 6 shared grammar and section 8 reader matrix |
| C2, exact build identity | Section 8 native and npm snapshots |
| C3, compatibility | Section 8 refusals and vendor banners |
| C4, verification | Section 9 selection and phase record |

## 4. Standing rules

1. Totality. No recognizable version yields None from _normalized_version. Invalid native endpoint input retains UpdateError.
2. Algorithm cost. The matcher scans one command banner. Avoid nested unbounded alternatives. No graph or document traversal changes.
3. Validation order. Decode and trim the native response before whole-value validation. Extract from command text before comparison.
4. Shared policy. Define the common version token once. Leave harness ownership and routing checks in _snapshot.
5. Normative prose. The existing updater skill remains the user-facing home for its behavior.
6. Measurement. Use the offline snapshot cases to distinguish exact equality from truncation. No performance experiment is proposed.

## 5. Goal

The section 8 tests exit 0 and expose the entire release identifier for native and npm paths when the command includes both suffixes.

## 6. Design

In update_harnesses.py (estimated 5–15 changed lines), adapt the duplicated token expression. Express optional pre-release followed by optional build. Keep the signatures _native_kimi_latest() -> str and _normalized_version(raw: str) -> str | None. Use whole-value validation for the former and search for the latter. Preserve the existing first-version convention for banners. Keep npm's JSON reader and _snapshot equality contract. Leave the pinned installer and network transport unchanged.

In tests/test_update_review_harnesses.py (estimated 40–90 lines), use the existing updater fixture and substitute source responses. Exercise the real readers and _snapshot decision without fetching or installing anything.

## 7. Decision

| ID | Proposed ruling | Consequence of the alternative |
|---|---|---|
| D1, open | Compare complete installed and advertised strings. | Ignoring build metadata would report a different installed build as current. |

## 8. Tests

All cases belong in tests/test_update_review_harnesses.py. Each test is expected to exit 0 after the fix.

- C1. Feed plain, pre-release only, build only and combined versions through native whole-value and banner extraction. Assert exact strings. Include a legal combined value beyond the issue example, such as 10.20.30-beta-2.7+linux-x86.001.
- C2. Exercise supported native Kimi and npm-owned command paths with mocked source data. Identical combined versions report current=true. Changing only the build identifier across installed and latest reports current=false. Assert installed, command_version and latest independently.
- C3. Reject non-ASCII bytes, a suffixless non-version, and a valid native version followed by whitespace and extra text. Keep banner prefix, parenthesized vendor suffix and no-version tests.
- C4. Use the commands below. Capture the actual outcomes and any unrelated failures.

## 9. Verification and record

Run uv run pytest -q tests/test_update_review_harnesses.py --tb=short, uv run python scripts/test_affected.py and uv run ruff check. Run the project structure and inventory guard block in .claude/skills/process-phase/references/project.md under “Test and gate commands”. Record focused regressions before and after repair, command summaries, independent diff review and refactoring disposition. Do not contact live endpoints to grade these tests. No tests or reviews have yet been claimed for SV1.
