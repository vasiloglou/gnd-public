# Phase 2 review ledger

The initial [GLM inspection](review.md) received the public implementation diff from f2efa44c
(SHA-256 `0dfe8809993292234b7a96294eec21ec7bf88ef61df847bcf75254269564b406`),
the spec and D7 via stdin. The [brief](brief.json) and output preserve the original bytes. Concatenate the JSON lines in order to reconstruct stdin.
One blocking issue, three hardening items and one completeness question.
The authorized repair round checked the full revised diff, including the
negative cases beside the repair.

| Finding | Reproduction and disposition |
|---|---|
| F1 | The exact two-clause example lacked a type for the literal head. Adding head_types alone left a part unbound. A third clause binding the date through the member, with date marked as a parameter, reproduced a false pass in all six orders. Shared variable equivalence now precedes literal assignment. Distinct dates stay distinct and the combined probe detects three rows instead of one. A fourth clause verifies shared equality. An actual uniqueness conflict excludes the witness. |
| F2 | Two 128-atom bodies produced unchecked (4), without adding another atom for the replaced caller. Two 129-atom bodies refused (3). Keep static work accounting over all alternatives. Documented and tested both sides. |
| F3 | The guarded reader in explicit-string mode accepted int 1, bool true and float 1.5 with their standard explicit tags. A tagged 007 stayed text. No change for this allegation. |
| F4 | Reference binding reads twice for one clause and four times for two in the driver probe. At most 128 needs and eight individual clauses each plus a whole binding per need. Preserve loader ownership and per-read limits. The coordinator must consider repeated reads when budgeting phase 4. |
| F5 | The attended compatibility probe passed with original source spans intact. Temporary probe declarations omit attended provenance. No persisted model changes. |

The [final inspection](../phase-2-r2/review.md) received [the complete repair brief](../phase-2-r2/brief.json).
It passed the revised diff, SHA-256 `a31141aeaca125bfc134d7f890dca5875f2c470d49adaede232702b878243f0c`.
It confirmed the clause repair, safety limits, disclosure and outcomes.
Its three hardening points concerned attended provenance (F5), reliance on
the loader context and dependency closures (F4), and collisions between
non-string keys. The latter are invalid in the string-key schema. The
validation layer publishes the closure for each member of the composed
model. Keep the existing loader and query inventory checks. No new wrong
result was substantiated. Round budget exhausted. Both rounds were
read-only inspections by one reviewer without execution.
