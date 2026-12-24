# Phase 2 · Airline baseline in current GND, and its public guide

## 1. Status

Approved by delegation, December 23, 2026: [ruling](phase-2-gate.md). Expected verdicts are committed before the first run.

## 2. Provenance

[Plan](trace-policy-coverage-plan.md) as amended in [002-plan-gate](../002-plan-gate.md), sections 0–10. Phase 1 inputs, checked in [phase-1-verification](phase-1-verification.md). No review has run on this spec.

## 3. Obligations

| Source | Obligation | Where |
|---|---|---|
| §4 C2 | C1 digest unchanged before any comparison | §8 T1 |
| §4 C2 | All 24 Airline formulas tried, positive and negative histories | §6, §8 T2 |
| §2, §4 C2 | Every cancellation variant, including the successful check on the wrong reservation and the upgrade pair | §6, §8 T3 |
| §4 C2 | Inputs, commands, expected and actual verdicts, unresolved labels, gaps by kind, when observations alone suffice | §6, §8 T4 |
| §2 | 24 printed formulas against 29 registered rules | [formula-rules.tsv](formula-rules.tsv), §8 T5 |
| §5 | Guide, runnable example, unsupported clauses, reference updates | §6, §8 T6 |
| §6, §10 | Ambiguous and unknown labels outside every denominator; cabin question open | §7 D1 |

## 4. Standing rules

- **Totality, input caps:** no new reader of untrusted input. The case file is a repository fixture.
- **Validation order:** unchanged; GND reports first whatever it reports first today.
- **One policy, one walk:** one builder turns every case row into a population. No per-formula population code.
- **One home for prose:** the guide explains; the format reference stays normative. The guide links to it.
- **Measure, don't argue:** each encoding choice below comes from a probe or gets a case.
- **Unfalsifiable rule:** every formula has a case that fails it. Where one formula implies another, both must fail and the case lists the exact set: A01 and A02 imply A19, A09–A11 imply A21, A16 and A17 imply A15, and A04–A06 imply parts of A20.
- **Not-implemented is not violated:** a case GND leaves `unchecked` is reported as unchecked, never as a failure.

## 5. Goal

`tests/test_trace_policy_baseline.py` exits 0: each of the 24 formulas gives its expected verdict on at least one positive and one negative history, the ten frozen cancellation histories give their recorded verdicts, and every difference from the frozen labels carries a named gap. The guide's commands run in the tutorial test.

## 6. Design

### What the probe settled

[probe.py](../evidence/phase-2/premises/probe.py) on GND 0.7.8, [output](../evidence/phase-2/premises/observed.txt):

| Question | Result |
|---|---|
| Can one `gnd check` require an earlier matching call? | Yes: a guarded rule with an `exists` consequent and `<` on the step numbers |
| Printed A01 when the successful check was on another reservation with the same flights | passes, because A01 matches flights and not the reservation |
| The same rule with the reservation as a key | fails, as wanted |
| A check with no recorded result: row left out | `fail` |
| A check with no recorded result: fact type left out of `covers` | `unchecked`, but for the whole fact type and not for the one call |
| "One lookup covers every payment" (A09–A11) through a semiderived helper | `unchecked` in one pass |

The archived two-pass model reproduces its 27 results byte for byte on 0.7.8, so it is the fallback for A09–A11.

### Files

| Path | Content |
|---|---|
| `src/gnd/examples/tool_policy/` | The guide's example: one model with the cancellation rule keyed by reservation, and four populations: matched, wrong reservation, late check, missing result |
| `tests/fixtures/trace_policy/model.orm.json` | The 24 formulas as GND rules, ids `a01`–`a24` (ids must be lower case), plus four rules for the policy text: `keyed_unflown`, `seen_unflown_first`, `covered_eligibility`, `flown_then_transfer`. Written by `evidence/phase-2/build_model.py` |
| `tests/fixtures/trace_policy/cases.json` | One row per case: id, formula, facts, expected verdict, reason. Written and committed before the first run |
| `tests/test_trace_policy_baseline.py` | Builds the populations, runs `gnd.api`, compares |
| `docs/how-to/check-tool-call-policies.md` | The guide, with the clauses GND cannot check |
| `tools/run_tutorials.py` | One line registering the guide as a tutorial group, so its commands are executed |
| `evidence/phase-2/` | Observed verdicts, commands, gap counts |

One rule per formula, one pass, except A09–A11, which also need a derived relation fed back as facts. A20 is three rules. A12–A14 are the count plus `a21`, because each also asks for an earlier lookup of the user. A12–A14 use ordered payment positions for the count. A07's text test and the payment kinds are observations supplied by the adapter.

### Gap kinds

| Kind | Meaning |
|---|---|
| `observation` | GND can check it once the adapter records the fact |
| `two-pass` | GND can check it, but only by feeding a derived relation back in |
| `per-call-unknown` | One call's result is unknown and GND can only answer `fail`, or `unchecked` for every call |
| `formula-weaker` | The printed formula accepts what the policy refuses. Not a GND gap |
| `not-expressible` | No encoding found. The record names what was tried |

Milestone 21 receives only `two-pass`, `per-call-unknown` and `not-expressible` rows that have a failing case.

## 7. Decisions

| # | Question | Conservative delegated answer |
|---|---|---|
| D1 | Original or current cabin after an upgrade? | Keep both readings as separate cases H02a and H02b, outside every denominator. Owner's question |
| D2 | Which verdict counts as "expected" for the ten histories? | Both labels are reported: the strict witness against `keyed_unflown`, the policy witness against `seen_unflown_first`, and the printed formula's own meaning against `a01`. They are never merged into one score |
| D3 | Do archived verdicts count as phase 2 evidence? | No. They are quoted beside new results, through the rule map only |
| D4 | Report an accuracy figure? | No. Counts only |

## 8. Tests

| Id | Case | Expected |
|---|---|---|
| T1 | The five frozen files hash to `2edeec16…` before anything is compared | exit 0; a changed byte fails |
| T2 | Each of a01–a24: at least one passing and one failing case | the exact set of failing and unchecked rules equals `cases.json` |
| T3 | H01–H10, including H06 (wrong reservation) and H02 in both readings | verdicts equal the expected column; differences carry a gap kind |
| T4 | An input the examples lack: two lookups of one user, each listing one of the two payment methods used | printed A09 fails; the per-payment encoding would pass |
| T5 | The rule map covers 24 formulas and 29 distinct registered rules, one of them with no formula | exit 0 |
| T6 | The guide's marked commands | tutorial runner passes; `zensical build --strict` and `check_docs.py` exit 0 |

Gate commands:

```sh
uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short
uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short
uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
uv run ruff check
```

Plus the structure and inventory guard list in `project.md`, because this phase changes files outside `.gnd-planning/`, and `scripts/test_affected.py`. Slow cadence: `uv run pytest -q -m "evidence or census"`, not selected.

## 9. Out of scope

Grammar or checker changes, live agents, blocking a call, Retail and Toolathlon replays, the panel harness defect in `src/gnd/process.py`, and benchmark claims.

## 10. Size

dvt-estimate {"source":[1,20],"tests":[90,180],"fixtures":[900,2200],"generated":[0,0]}

## 11. Approval instrument

`cases.json` with expected verdicts, committed before the first checker run, together with this text.

## Implementation findings

1. **A counting rule is vacuous within its limit.** The first run matched all 62 expected sets and failed one assumption of the test: `a12`–`a14` have nothing to judge until there is one payment too many. The test now says so.
2. **"Two-pass" is not a gap (refutes the probe row on A09–A11 in section 6).** The probe left the helper relation out of `covers`, so a plain `exists` was `unchecked`. Measured afterwards on the same histories:

   | Form | Rule verdicts | Exit on a compliant history |
   |---|---|---|
   | `exists`, helper not in `covers` | `unchecked` | 4 |
   | `exists`, helper in `covers` with no rows | right | 1, because the empty claim differs from the computed rows |
   | `any_of` with the `exists` as one branch, helper not in `covers` | right | 4, because nobody claimed the helper |

   The model now uses the third form in one plain `gnd check`. No expected verdict changed. The gap kind `two-pass` is replaced by `helper-exit-code`: the verdicts are right, but the exit code of a compliant history is not 0.
3. **The first encodings of A10, A11 and the policy rules were wrong in cases nobody had written.** The Codex review built them. Repairs: a payment method missing from a lookup counts as short; the itinerary key keeps everything that identifies a leg; the keyed rule judges the latest itinerary; newer flown evidence denies; the transfer duty starts from any flown evidence once cancellation was asked for. New cases were committed in `c2ac328a` before they ran. Two old expected sets changed, `a01_flown` and H09, and only by gaining the new rule `never_seen_flown`. [old_behaviour.txt](../evidence/phase-2/old_behaviour.txt) puts four of the mistakes back and shows the case that catches each.
4. **`formula-stricter` is a new gap kind.** A printed formula can also refuse what the policy allows, as in H05.
