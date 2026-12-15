# Phase 6 · Gemini initial review

[Brief](brief.json), [patch](diff.json) and [response](review.md).
Gemini read all 3336 lines of patch
`e168135b811eaff44f46900788805609175387066fab700d051a01d3f667f000`.
The review confirmed the native decisions, multiplicity, exact fractions,
identities, historical label and limits by inspection only.

1. Reproduced exit 3 for pruned vouchers. Resolve case identities against
   accepted data. All six scores now equal 1. Ambiguous raw neighbors
   remain invalid.
2. Reproduced exit 1 before invalid late cases and proven empty denominators.
   Validate structures before evaluation and distinguish empty (3) from
   unavailable evidence (1). Test two selectors on separate instances.
3. Inherited keys failed with exit 3. Direct and multilevel cases including
   renamed surrogates now resolve the identifying ancestor.
4. Reproduced false credit across subtypes. Typed membership changes the
   factless and populated variants to 5/6 and 4/5 respectively.
5. Cycles and changed context were handled. Added negative controls.

Five findings from one seat. Four reproduced defects including the
false credit initially classified as hardening. No previous repair.
G2 separately exposed the missing exact byte comparison inventory.
Register the exact readiness check and prove a whitespace-only edit
invalidates an attachment. All 242 combined tests passed in each order.
Request full repair inspection.
