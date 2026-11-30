# CC1 independent diff review disposition

Fable 5.2 high returned **changes required** on the patch digest in [basis.json](basis.json). Its [review](review.md) was a static review. These dispositions follow local checks and changes to the reviewed bytes. Fable has not issued a subsequent approval.

| Finding | Disposition and evidence |
|---|---|
| 1. Global constraints and key types | Fixed. A valid global cardinality changes the evidence of its role-bearing fact. Changing the key primitive changes it again. Schema evidence now binds relevant global scopes, role players and the member's key. |
| 2. Two legal documents exceed the combined limit | Fixed. Each read enforces the per-file cap. The reader streams documents, hashes them by identity, and decodes text only for outstanding passage checks. Two six-MiB inputs pass in either order. |
| 3. Inherited citation cost | Fixed the repeated full paths. Direct ownership avoids graph construction. For inherited roles the finder caches compact deterministic path proofs once per ancestor, caps admission edge visits, and charges those visits against the scan. A returned proof identifies the role, its player and the path length and digest. |
| 4. Host inventory | Fixed. Growth and consolidation share the ordered traversal and core projection. Consolidation adds descriptions, sample bindings, locators and ownership, including the defining pin digest. Replayed the frozen growth bytes. |
| 5. Zero-width excerpt | Rejected for the public entry points. Both the anchor sidecar parser and unattended-model span validator require the end to exceed the start before hashing. The focused anchor and unattended suites cover the public readers. |
| 6. A leave can disappear on a later merge | Fixed. After an accepted merge the journal follows each endpoint of an active leave to surviving members. Updates finish with the pending decision. The three-entity regression verifies that the subsequent contrary decision still points to the original leave. |
| 7. Unverified seed | The composed loader verifies the include hash before constructing ownership records. Added a public test for an all-seed group and a replaced include at zero work budget. The accepted seed-survivor test compares the original bytes after interrupted publication and retry. |
| 8. Supersession mislabels compatible evidence | Fixed. The journal preserves the records the reviewer explicitly superseded. |
| 9. Admission diagnostics | Added distinct digest-syntax, stale, unknown member, value-type and all-seed diagnostics, field locations for malformed wire data, and a reason for leave-only groups. The whole-file refusal remains intact. |
| 10. CLI | Document-only submissions now report the missing nominations argument. Recovery still precedes fresh input. An empty group list has no passage to verify. The CLI reference describes the admission order. |
| 11. Freshness fixtures | Present at commit `27f5e9f5`, before the review base. The tests read the committed fixtures. The query inventory also follows the existing repository chain of phase deltas. |
| 12. Large group measured the wrong loop | Fixed. The model now has distinct single-character name tokens. The control proves zero legacy pairs before the nominated run exhausts its one-pair allowance. |
| 13. Competing refusals | Added missing, malformed, nonfinite, oversize and non-array inputs at finder and driver entry points. The freshness case asserts stale-envelope precedence and the seed case asserts failed binding before budget exhaustion. |
| 14. Missing execution evidence | Retained positive and negative blind trials, actual finder and driver replays, source-freshness and stable leave tests, interrupted mutation and baseline report bytes. [Trial index](../blind-runs.json) · [Compatibility controls](../compatibility.json) |
| 15. Relative links | The regenerated package inventory and its targeted tests pass with the new cross-skill edges. |
| 16. Guidance | The instructions distinguish candidate spelling from identity, require checking counterexamples, explain directed subtypes, and bind each nomination to its model. The CLI guide links the wire reference. The 550,000-item illustration comes from the issue reporter's workload. |

The shared span reader now serves both inventory and nomination evidence. The journal keeps the legacy decision hash when supersession fields are absent. The parser retains Pydantic as the wire authority and provides its schema to structured-output hosts. The input reader remains next to nominations because both callers require the same bounded missing-file and invalid-input semantics.
