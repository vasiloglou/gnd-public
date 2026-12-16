# Phase 1 · One population byte bound from read to decoder

Revision 2 · December 15, 2026 · After 001-plan-gate.md. The separate phase ruling binds these bytes.

## 2. Provenance

[Plan r2](prepared-derivations-plan.md) §§0–10 · December 15, 2026 · [#443](https://github.com/vasiloglou/gnd-public/issues/443) · source `a0c606c2`. Plan review and changes are in record 001. No spec review was selected. The [EP2 intake inventory](../../input-and-evidence-portability/notes/EP2-reader-inventory.md) requires bounded acquisition and existing parser protections. The [Ossie import option](../../../../src/gnd/commands/checking.py) supplies precedent for the range. It is scoped to that command.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §§1–4, §9 C1 | Raise or lower the population API limit per call. No override of validation, no stale inner cap and no size error misreported as an invalid number. | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Preserve inherited consumers, ownership, limits and refusals | §§4, 6, 8–9 |
| Plan §§8–10 and [series gates](../README.md#gates-for-every-phase) | Resolve decisions and prerequisites, bind the test selection, independent review, capture and record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Exercise both population entry points and the decoder on invalid UTF-8, hostile JSON, overlong numbers, deep collections, duplicate keys, YAML aliases and nonregular files. Preserve existing domain errors for non-size failures.
- **Bound the algorithm** — Read at most limit + 1 bytes and charge encoded length. Time the new read/parse path on legal padded inputs, independently of the event and depth ceilings.
- **Validation order** — Resolve caller option before I/O. Check regular file, advertised size, actual bytes, syntax and parser guards, layer 1 then optional layer 2. Pin equal-error ordering with a spy or a source-order check.
- **One policy walk** — Resolve one effective bound with the shared validator. Pass it down without changing module constants or duplicating the range.
- **One normative home** — Put Python loader behavior in docs/reference/python-api.md. Link the loader docstrings to it. The existing format and Ossie option contracts stay in place.
- **Measure contested choices** — Test byte counts with multibyte UTF-8 and a real valid JSON document larger than the default. A lowered constant alone cannot demonstrate the fix.

Use the established readers and typed identities. Changes to product code require the component, import, identity, query and disclosure guards. Keep host data private and preserve the independent controls. Each new branch needs an input that distinguishes it from its nearest wrong implementation.

## 5. Goal

Each entry point accepts a valid document of exactly N encoded bytes and rejects N+1 as a size violation. The path and bytes routes agree. The focused checks exit 0. Existing CLI input failures retain band 3 for a valid path containing an oversized population.

## 6. Design

| Capability | Component searches and evidence | Decision |
|---|---|---|
| Acquire and validate | `load_population`, `read_population_bytes` → `model.population_loading`. Source search confirms both readers in `src/gnd/population.py`. | Adapt both path and memory routes. Preserve the sole validation and marker producer. |
| Enforce the range | `byte bound`, `require_byte_bound` → `model.ossie_import`, `export.ossie`. Source search leads to `infra.input_policy` in `src/gnd/input_policy.py`. | Reuse `require_byte_bound` and `load(max_bytes=...)` unchanged. Keep the global defaults. |
| Regular file access | `read_population_bytes`, `load_population` and the existing `open_regular` call → `infra.safe_filesystem`. | Reuse descriptor-bound read. Check the returned length even when stat was small. |

Proposed surfaces in `src/gnd/population.py` (about 45–75 changed lines). Preserve existing positional arguments, imports and return types.

```python
load_population(path: str | Path, *, model: Model | None = None,
                max_input_bytes: int | None = None) -> Population
load_population_bytes(data: bytes, *, source: str | Path, model: Model | None = None,
                      max_input_bytes: int | None = None) -> Population
read_population_bytes(path: str | Path, *, max_input_bytes: int | None = None) -> bytes
_parse_document_bytes(data: bytes, *, suffix: str, source: str,
                      max_input_bytes: int | None = None) -> Any
```

- Omitted or None resolves the existing 10 MiB population default at call time. For JSON preserve any independently lowered decoder default on an omitted bound. Pass an explicit bound through both layers unchanged. Accept integers 1 through 268435456 inclusive using `input_policy.require_byte_bound("max_input_bytes", value)`. Reject Boolean values. Raise ValueError before opening a file or looking at syntax for bad options.
- Retain `safefs.open_regular`, the descriptor size check and bounded binary read. Reject growth beyond the limit at the reader and check bytes supplied directly. Use PopulationLoadError with source and effective byte cap. Avoid unbounded reads even for a changing file. No validation stamp on error.
- Before the JSON parser, enforce the effective byte limit outside the broad numeric ValueError handler. Feed it to `_rf7_input.load` over the existing text stream. Preserve UTF-8 handling, duplicate/constant callbacks, numeric failures, depth and the YAML pre-scan. Do not route error decisions by matching exception prose. Use the existing `_build_population`, including normalization, warnings and validation against the supplied model. No signature change to `input_policy`.
- Add a documented raised-limit example and default behavior to `docs/reference/python-api.md` (about 15 lines). Keep direct byte-reader callers and default CLI invocation working. Recheck public signature, RF7 and component inventories with the changed code.

## 7. Decisions

Delegated decision on December 15, 2026 under auto=true. Adopt the first reading of D1–D3. The invalid option precedes both I/O and malformed data.

| ID | Proposed ruling | Alternative and cost |
|---|---|---|
| D1 | Use the shared range, including lower limits, with None selecting existing defaults. | An increase-only argument loses caller control over smaller intake budgets. |
| D2 | Preserve explicit ValueError for a bad option and PopulationLoadError for excessive data. | A single exception class erases whether the caller or document failed. |
| D3 | Keep the change limited to the three Python population entry points. | Adding a general CLI switch now would require coordinated flag, help, policy and subprocess tests. |

## 8. Tests and verification selection

Add `tests/test_prepared_derivations.py`. Each C1 case below must pass under pytest (exit 0), including the expected rejections. A wrong observation must fail the test. Demonstrate a red control before crediting a new comparator.

1. Load the same valid JSON and YAML by path and bytes at exact size, one below and one above the required bound. Include multibyte characters, suffix routing, zero bytes and the lowest legal limit. Call the reader directly too.
2. Use a padded valid JSON file of 10 MiB + 1 byte. Defaults reject with a cap diagnostic, explicit size and 256 MiB accept, then defaults reject again. Test a deliberately lowered inner default and simultaneous distinct limits. Verify no mutation on exception.
3. Try 0, −1, True, False, a float, string and 268435457 against a missing path or malformed bytes. Require ValueError before I/O. Exercise a nonregular file and small stat followed by a read of N+1. Assert the largest requested read size and the error class.
4. Preserve prior refusals for duplicate keys, NaN, infinity, an overlong integer, nesting, malformed UTF-8, YAML alias/depth/events, invalid shape and wrong model roles. Trace pre-scan → schema → structural validation. Compare successful warnings, stamp and mutated-content refusal. Keep the existing invalid-number diagnostic for actual numeric errors.
5. Check CLI default size band and existing Ossie option independently. Run a fresh-process 1 and 12 MiB whitespace-padded JSON read plus decode with a proposed 30 s timeout each. Keep compiler setup out of the measurement. Force an unbounded-read mutant and a missing max_bytes forward to fail.

### Selection ledger

| Obligation and disposition | Command and expected exit | Inputs, reason and invalidation |
|---|---|---|
| C1 and existing consumers · run | `uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short` → 0 | New cases plus direct regressions. Rerun for changed source, fixtures, filters, dependencies or tools. |
| Impact · run | `uv run python scripts/test_affected.py` → 0 | Smoke and component tests. Recompute for a changed base, catalog or diff. |
| Structure · run | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Use the complete published guard block for changes outside planning. Rerun on any implementation or inventory change. |
| Index and lint · run | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` → 0 | Refresh for base, source or configuration changes. Compare to untouched base if red. |
| Historical · cadence | `uv run pytest -q -m "evidence or census"` only when selected | No inherited historical, certification or native result. Reassess if pinned bytes or replay scope change. Main push owns the default suite. |

Additional run for C1 consumer compatibility — `uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short` → 0. Rerun on signature, parser, default or CLI changes. No 256 MiB allocation is necessary to test the option boundary.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

Model file limits, changing population schema, session or reference loading policies, whole-document diagnostic redesign, new CLI flags or backend execution.

## 10. Size

dvt-estimate {"source":[45,75],"tests":[150,220],"fixtures":[10,25],"generated":[0,100]}

Estimate 45–75 source lines, 150–220 test lines and 15 documentation lines. Record actual source and test deltas separately.

## 11. Approval instrument

Use the committed population_bounds corpus and test_raised_json_limit as the first public example under 001. Retain the failing baseline. The driver is Codex with the measured controller. The phase-1 hook exception applies after readiness exit 1. Require manual staged checks, independent Claude diff review, refactoring review and the numbered record. Preserve each gate in §8 including the known lint baseline.

dvt-obligation {"id":"C1","producer":"phase-1","consumer":"phase-1"}
dvt-premises {"claims": {"bounds": {"statement": "The shared option validator accepts both endpoints.", "input": {"revision": "0aa86b9040e7e06c228ab30d27c66efd5aa68515"}, "command": "uv run python -c 'from gnd.input_policy import require_byte_bound as bound; print(bound(\"max_input_bytes\", 1), bound(\"max_input_bytes\", 268435456))'", "kind": "measured", "expected": "1 268435456\n", "observation": "endpoints"}}, "depends": ["bounds"]}
dvt-observations {"endpoints": {"statement": "The shared option validator accepts both endpoints.", "input": {"revision": "0aa86b9040e7e06c228ab30d27c66efd5aa68515"}, "command": "uv run python -c 'from gnd.input_policy import require_byte_bound as bound; print(bound(\"max_input_bytes\", 1), bound(\"max_input_bytes\", 268435456))'", "claim": "bounds", "actual": "1 268435456\n", "authorized": true, "artifact": {"path": ".gnd-planning/milestones/prepared-derivations/evidence/phase-1/range.txt", "sha256": "bca3e1a919a43cea11937e16b6d0e47b3097548fd2ff08e8e0d1b3540292c859"}}}
