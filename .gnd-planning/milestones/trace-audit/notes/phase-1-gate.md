# Phase 1 decision

December 23, 2026. Authority: `auto=true` ([intake](auto-intake.md)). Rulings D1 to D5 are adopted. Implementability: a schema 1 walk was run over an uncovered precondition and gave `fail`, which confirms the new gate; an operation needs an effect today, which confirms D2. Capture entry check for phase 1: exit 0.

Delegated (auto=true) approved the spec and estimates on these bytes.

## Bound inputs (SHA-256)

    2674aff0c2cc13f6b3431ca55d2ebf2c89efcda6e81d5f3dad91ec791b34c510  trace-audit-plan.md
    b99370d44745c0b7827422aad25518c7cdd84b121dd766f7492b516efe80f9ec  trace-interface.md
    d3c652a412f03bea5817282c21b32cb64a24439b2e3f26a031bd5cd270409cb8  phase-1-spec.md

## Amendment, December 23, 2026

Delegated (auto=true) approved contract r4, sha256 45d6174d75cf29e1a929097b55436b80194441c945aa71f4d66809c6704007ba. It states what phase 1 found while implementing and changes no verdict rule. The bytes above stay the ones that were ruled before implementation.

Two differences from the spec: the semantic checks live in `src/gnd/model/_trace.py`, because the loader package may not import upwards, and `refuse_trace_document` is called through the shared include guard, which every reader without the loader already calls.

## Second amendment, December 23, 2026

Delegated (auto=true) approved contract r6, sha256 8696c66e76381de7c2f4b2942c4f965cf6c55a256542d2c245e1e98c67bb6d32. r5 and r6 add which reason, cause and evidence a finding names, and what the two phase 1 reviews made exact. No verdict changed.

## Third amendment, December 23, 2026

Delegated (auto=true) approved contract r7, sha256 6c69d7e168f4fdbb621bbb75e97447a7410fbe0549fc97ea4b43a7ec3770680e. Milestone 22 asked for `type` on `pending` entries and for a public list of rules and operations. The properties and the report schema are in the code; `pending` entries themselves come with phase 2.
