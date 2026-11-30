# EP1 · Measure session evidence across roots and hosts

Delegated approval (auto=true), 2026-11-28.

## Provenance

Draft of 2026-11-28 against main `28ff001d`, from [the plan, §§0–10](input-and-evidence-portability-plan.md). The [F4 reader inventory](../../refactoring-followups/notes/F4-intake-inventory.md) and [F5 ruling](../../refactoring-followups/007-phase-F5.md) distinguish host-sensitive MIME from the already portable prompt. No independent review has run on this spec.

## Obligations

| Source | Requirement | Discharge |
|---|---|---|
| Plan §§2,4,9, F5 | Inventory persisted digests beyond the three launch hashes | Compare the complete file/field population in each paired run. |
| F4 and #302 | Demonstrate host MIME dependence separately from root dependence | Two forced host tables, fixed roots and candidate bytes. |
| Plan §§0,5–7,10 | Preserve legacy wire rules and refusals and delimit future contract | Legacy fixture, mutation and refusal controls and D1–D2. |

## Standing rules

Totality and bounded work apply to the existing collectors. Run small fixed candidate fixtures through their real bounded reads. Validation order retains the completed-run refusal. Use one recursive walk over parsed JSON for all record kinds. Put the normative profile in the session contract when EP3 implements it. Settle portability by paired measurements.

## Goal

Produce a reproducible comparison that accounts for every digest-bearing field in the exercised record schemas and relative file set. Focused pytest exits 0 when the controls discriminate the known differences.

## Design and reuse

| Capability | Index search terms and source checked | Decision |
|---|---|---|
| Candidate inventory | candidate inventory / session replay. See exp.session_evidence, exp.session_replay | Reuse candidate collection and versioned record models. |
| Input readers | input policy / bounded read. See infra.input_policy, infra.artifacts | Use existing byte and parser contracts. |

Extend `tests/test_refactoring_session_contracts.py` using its offline BUILDERS for versions 6–8 and `run_main`. Vary root alone, MIME table alone, and then one contract byte. Hold permissible clocks, session IDs, candidate bytes and adapter output fixed. List field paths that still vary and trace their actual inputs. Reuse `_classify(path: str, data: bytes) -> tuple[str, str | None]` for the direct legacy control. Cover record shapes beyond the exercised runs by schema inventory. Mark unreachable branches and add a fixture or leave the comparison explicitly incomplete. Preserve the raw evidence. Report field, producer, profile, comparison and observed cause in the phase record.

## Owner decisions

1. **D1 (delegated).** Compare the full evidence set. A prompt-only comparison leaves the #304 residual untested.
2. **D2 (delegated).** Preserve variable run observations in the comparison. Dropping them before measurement could conceal an embedded path.

## Tests

Run `uv run pytest -q tests/test_refactoring_input_boundaries.py tests/test_refactoring_session_contracts.py --tb=short` and expect exit 0. Require equal portable contract/base/controller/effective hashes across roots, their expected changes on a one-byte edit, two distinguishable media values for a fixed filename under legacy tables, and recorded effects on candidate inventory. Check v6 terminal reuse returns 74 with an identical file tree. A removed field in one root must fail the comparison. Pin each version’s ordinary run outcome against its builder’s baseline.

## Outside this phase

Production format changes, wider reader hardening and replay repairs belong to EP2/EP3.

## Size estimate

0 runtime lines, roughly 80–150 test lines plus the comparison table.

## Approval instrument

The owner gates this prose and its listed controls before execution. Record the decision against the spec digest.

## EP1 gate amendment

Apply the six one-factor comparisons in the [amended plan](input-and-evidence-portability-plan.md#delegated-plan-amendment--2026-11-28). Use controlled observations at the adapter and controller boundaries without changing deadlines inside the process runner. Test missing-field detection against both sides and retain raw files for the comparison.
