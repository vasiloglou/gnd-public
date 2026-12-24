# Phase 2 spec ruling

December 23, 2026. The owner delegated approvals (`auto=true`), one Codex review per phase, and proceeding past the component-index admission check. That check exited 2 for `trace-policy-coverage/phase-02` and was not passed.

Adopt D1–D4 of the spec. Corrections made before this ruling, while deriving the expected verdicts by hand:

- some formulas imply others, so a case lists the exact failing set and not a single failing rule;
- the reservation-keyed rule must hold for every earlier lookup, otherwise a flight replaced after the check (H07) would still pass;
- three more policy rules were added so that both readings of the frozen labels can be compared.

No GND verdict on these rules or cases existed when this was written. If a run disagrees with `cases.json`, the encoding may be corrected; an expected verdict changes only with the reason written down.

Delegated (auto=true) approved the spec and estimates on these bytes.

## Bound inputs (SHA-256)

    1800ba206acefaf619b9125a2599451ca83a86f54c4dd5cea9ef8fb574094f28  trace-policy-coverage-plan.md
    d3ae145e96b69d527f685b0df91773cf00d6a4b33de23abdba9e3956ef908877  phase-2-spec.md
    ffdc0d64c1dfeec93b2a141635c4067ae595dc699547e1db8f0f1657c4714661  tests/fixtures/trace_policy/cases.json
    6568e049996bccdf12af496dac9a46c20ec09c0485d1121609b0325b84439e0d  tests/fixtures/trace_policy/model.orm.json
