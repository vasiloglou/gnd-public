# GF4 · Clean preview refusal and portable verifier identity

Spec for #401 and #404, December 1, 2026, from milestone revision 2 §§0, 3–10. Base 275ed6b8. GF2's sidecar schema, evidence counts and checker exits remain compatibility controls. GF3's kind-report flag is an additional preview route. The two GF4 corrections have independent acceptance gates.

| Obligation | Reuse and design | Gate |
|---|---|---|
| GF4a clean, stable no-change refusal | In EvolutionService.preview, after candidate validation, declared-operation replay, D12 and input/policy checks, compare parsed authored documents for canonical content equality before constructing the blast radius. Refuse with exit 3 and stable reason evolve:no-change, including with multiple cancelling operations. Formatting-only rewrites have no semantic effect. Preserve invalid operation/stale-input precedence. Do not stage a preview or decision. | A1–A3 |
| GF4b identify the bundle by digest | Verify the caller's bounded model bytes. For the public verifier select a unique safe index whose recorded model digest agrees. Authenticate its projection and include snapshots as today. Read the recorded extractor spelling as opaque header provenance; independently regenerate source, model_id and covers against the verified model. Check the population's complete header. | B1–B4 |
| Bounded input and compatibility | Reuse the extraction index reader, extraction header owner, root-relative bounded regular-file reader, model loader and verify state machine. Keep extract/fidelity's existing named bundle interface and blind disclosure rules. No file from a header path is opened. Refuse an ambiguous set and unsafe artifact entries. Preserve GF2 feedback, model, population, document and projection checks. | B2–B5 |

### Acceptance corpus and baseline

A four-type model has two entities, Benchmark and CoffeeBench, their identifier types and two unary readings. CoffeeBench already inherits Benchmark. On v0.6.6 (b3083a89) both setting the same declaration and adding then removing one new type returned 70 in default, additive and kind-report modes. The raw error named the empty BlastRadiusReport. The GF2 fixture with a legacy sidecar verified from its original directory at exit 0; the absolute spelling of the same file returned 3 for a header mismatch. These are local command measurements on archived tag source.

| Test | Expected public result |
|---|---|
| A1 | Four-type redundant modify, byte-identical and formatting-only candidate: exits 3 with evolve:no-change in default, additive and kind-report modes. No preview file. |
| A2 | Add/delete cancellation produces the same refusal. A genuine addition produces a valid preview at exit 0. |
| A3 | An inconsistent before value, stale expected digest or candidate that disagrees with the replay retains its own refusal ahead of no-change. |
| B1 | Extract with a relative path and retain the exact population header. Relative, absolute, safe lexical aliases, a byte-identical sibling copy and a renamed copy all verify at exit 0, with the same substantive checker and GF2 feedback results. |
| B2 | A modified caller model at either spelling, changed included bytes, a rewritten header, digest mismatch or altered projection refuses with exit 3. Never follow a path inside the population to resolve identity. |
| B3 | When several digest-matching indexes exist, return a deterministic ambiguity refusal, exit 3. Missing match returns 3. Check symlink model spellings under the existing loader policy; an index or artifact symlink escaping the bundle is refused. Keep directory enumeration and index input bounded. |
| B4 | Verify an include-bearing renamed root against the authenticated flat model and flattening record. Exercise malformed index data and mixed disclosure. |
| B5 | Run verify payload, fidelity, model-evolution, GF1/GF2 and affected tests, structure guards, lint and component index. Document refusal reason and model digest binding in the executing skill references. |

D1 selects ordinary exit 3 for #401. D2 selects unique digest match for #404 and retains the extraction-time path in the header. Limits: no live external corpus, new publication, or change in merge authority. Review the combined GF4 diff independently; preserve separate test evidence for the two should items.

Delegated approval (auto=true), 2026-12-01, under the named milestone invocation. D1–D2 and A1–B5 approved over specification SHA-256 e144046f8b9fccff41959d3ae047feb3dfdf97c3357468016de06af98ab0c935. Use the corpus above as the executable instrument; cap fallback selection at 256 indexes of up to 1 MiB each and cap directory enumeration at 4096 entries. Independent phase diff review remains due.
