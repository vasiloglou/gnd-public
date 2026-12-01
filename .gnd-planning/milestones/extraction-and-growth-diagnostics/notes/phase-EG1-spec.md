# EG1 — String code vocabulary in extraction bundles

**Status — awaiting owner review.**

## 2. Provenance

Drafted 2026-12-01 against c866dbb0 from [the milestone plan, §§0–10](extraction-and-growth-diagnostics-plan.md), [issue 395](https://github.com/vasiloglou/gnd-public/issues/395) and MG-D6/D18 of the [model-growth plan](../../model-growth-guardrails/notes/model-growth-guardrails-plan.md). No review has run over this spec.

## 3. Obligations

| Source | Requirement | Discharge |
|---|---|---|
| #395, two-type model | Extractor can see asserted, negated and speculated before choosing polarity | §§6, 8 cases 1–2 |
| #395, projection rationale | A document can supply an out-of-list value and verify can diagnose it | §8 case 3 |
| MG-D6/D18, plan §§0, 5 | Preserve blind bundles and historical fidelity inputs | §6, §8 cases 1, 4 |
| Bundle service and plan §§3, 6 | Digest-bind changed prose, preserve include resolution, deterministic escaping and read boundaries | §8 cases 4–6 |
| Plan §§8–10 | Affected consumers, documentation and owner gate | §§7–11 |

## 4. Standing rules applied

Read constraints from the validated snapshot through ModelIndex.iter_constraints_shared(), preserving scope and the owner of each declaration. Resolve primitives with the same semantics as the extraction prose. Keep extraction-specific selection in the extract layer. The shared vocabulary renderer serves codegen too. Leave its ordinary call path blind. Test the real CLI and structure guards. Parse the index and projections as JSON. Use the existing checker as the oracle for a wrong code. Compare against the baseline renderer directly for flag-off parity.

## 5. Goal

On the issue's validated two-type model, extract with --value-lists exits 0, and a host using only indexed prose can recover the complete polarity vocabulary with its literal case and spelling. With or without the flag, the same invalid population reaches the same value-constraint finding in verify.

## 6. Design

| Capability | Inspected components and search | Decision |
|---|---|---|
| Vocabulary and role prose | component searches for “extraction vocabulary” and “guidelines” located model.extraction_vocabulary and extract.guidelines | Reuse the blind renderer. Append a typed code-list section inside the extraction service for the opted-in verbalization. Adapt guidelines' role renderer to show the same codes on the corresponding value role. |
| Bundle generation | cli.extract_command and extract.service in the same inventory, confirmed in commands/extract.py and extract/service.py | Extend the existing dispatch, digest calculation and index-last writer. |
| Constraint selection | model_index.py, iter_constraints_shared and primitive | One extraction-local selector serves both outputs. No general verbalizer or code generator needs to read constraints. |

Proposed CLI adds boolean --value-lists with default false. Proposed service signature is
`_cmd_extract(model_path: str, out_dir: str, *, guidelines: bool = False, value_lists: bool = False) -> int`.
Inside extract, compute `string_code_lists(model: Model) -> dict[str, tuple[str, ...]]` once when enabled. Extend `render_guidelines(model: Model, *, code_lists: dict[str, tuple[str, ...]] | None = None) -> str`. Preserve the blind header for None. The empty dict represents requested disclosure with no eligible declarations.

1. Select top-level type-wide constraints whose type is value, whose object_type identifies a value type resolving to String, with a nonempty all-string allowed list, confirmed status and alethic modality. Use validated effective defaults. Exclude role-scoped rules, ranges, mixed lists and rules on other types. Restrict to the explicitly targeted type. Do not propagate a code list down a type hierarchy without a separate checked semantics.
2. Multiple eligible declarations targeting one type apply conjunctively. Intersect their lists, deduplicate exact strings and sort deterministically. Distinguish an empty intersection from an unconstrained type and print the empty array. Preserve case, punctuation and Unicode. This conveys the available codes and never authorizes filling a missing fact.
3. In the extraction verbalization append a line per eligible type in stable id order, e.g. `String codes for "polarity": ["asserted", "negated", "speculated"]`. Render names and codes with reversible JSON string escaping on one physical line, including Unicode line separators. With guidelines enabled, use the same array beside the role's type. Show a neutral vocabulary heading. Omit constraint id, rationale, provenance, modality and numeric bounds.
4. Set the top-level index field `"value_lists": true` only when requested, even with no codes. The existing artifacts map binds the resulting prose bytes. Legacy index absence means blind. Keep the projection, applicable set, header template, flattening bindings and verification semantics. The skill authenticates each artifact it reads as specified by the existing contract.
5. The normative home is the gnd-extract extraction-contract.md section on bundle contents. Update CLI help and the skill's bundle invocation and consumption guidance there and in SKILL.md. Use the flag for ordinary assisted extraction of model labels, retain blind inputs for fidelity and honor caller-selected mode. When the document directly supplies a nonlisted literal, preserve the source value. Do not relabel after verification.

## 7. Decisions

| ID | Open ruling | Consequence |
|---|---|---|
| D1 | Opt-in flag with indexed disclosure, or revise blind defaults | The former preserves existing default bytes and requires ordinary extraction hosts to request vocabulary. |
| D2 | Confirmed alethic type-wide lists only, with exact intersection | Proposed or deontic labels stay hidden. Including them could teach a preference as if it defined the vocabulary. Conflicting confirmed declarations give an explicit empty set. |
| D3 | Render in both extractor-facing prose surfaces | A host reading either surface can recover codes. Maintaining two presentations requires one selection and escaping rule. |

## 8. Verification

| Case | Check and expected outcome |
|---|---|
| 1. Flag matrix | tests/test_extract_cli.py and test_extract_guidelines.py: run the four combinations of --guidelines and --value-lists on #395. All exit 0. Assert exact code array, placement, optional file membership and index mode. |
| 2. Role and type selection | Extend test_extract_vocabulary.py or add a focused selector test. Include two distinct coded types, repeats across roles, no eligible constraint, inherited primitive, multiple lists with disjoint and overlapping values, proposed/deontic, role-scoped, non-String and numeric ranges. Exercise only legal inputs at the CLI. |
| 3. Independent verification | Generate valid and out-of-list populations using the real header. Validate projection acceptance of both, then compare verify exits and findings across modes. The valid control has no value violation. The wrong literal is preserved and reported with the same severity and exit as the blind control. |
| 4. Compatibility | In test_extract_cli.py and test_extract_projection.py compare blind outputs to their pre-change contract. Compare projection, applicability and header across modes. Repeat enabled generation for identical bytes. Recompute each indexed digest. Exercise old indexes and reuse of an output directory. |
| 5. Hostile text and disclosure | In test_extract_guidelines.py exercise quotes, separators, backticks, Unicode, embedded line breaks and case-distinct codes. Decode displayed arrays exactly. Prove an unrelated secret marker in provenance is absent from extractor-facing prose. |
| 6. Resolved inputs | Test both a single-file model and an include-backed type-wide list. Compare loaded effective types, retain existing flattening digest refusal and test ordinary CLI routing with an older caller's invocation. |

Run the focused extraction CLI, vocabulary, projection, guidelines and public extract boundary tests; append direct verify, include, manifest, disclosure, codegen and fidelity consumer nodes identified by the affected-test selector. Run project.md's full guard block and uv run ruff check. Expect exit 0 for these test commands. Record functional verify bands from the fixture at implementation time. No empirical claim about extractor accuracy follows from a deterministic bundle test.

## 9. Scope

EG2–EG4 own model diagnostics. EG1 excludes role-specific code dictionaries, live extraction measurement, historical replay and new projection constraints.

## 10. Size estimate

Approximately 80–140 source lines across command dispatch, extraction service, selection and rendering, 100–170 test lines, and 20–40 lines of contract and skill guidance. Record actual scope at close.

## 11. Approval instrument

The owner gates this prose and D1–D3 after the milestone plan gate. No execution delegation has been given.

## December 1 delegated specification amendment

Adopt D1–D3 under the milestone's auto=true delegation. The plan review identified multiplicative output if many roles share a large vocabulary. Append one type-indexed dictionary to each requested prose surface and use each guideline role's existing object type ID as its reference. Case 1 checks that the dictionary is present exactly once on each enabled surface. The extraction skill authenticates indexed prose and checks the index mode when asked to work blind. Independent verification still reads the same projection. Use the existing truthy primitive resolver variant. Run the checks in §8 and the plan's focused consumer and guard budget.

### Review repairs and inherited guard ruling

December 1, delegated approval (auto=true). EG1 review F1 and F2 refuted the premise that declaration placement or a mixed JSON list removes its narrowing effect. Type-wide confirmed alethic declarations apply wherever housed. Disclose a type only if at least one all-string enumeration declares its vocabulary. Intersect the string members of every eligible list on that target. A role-scoped restriction remains local. The inherited primitive case concerns an entity inheriting a reference, which stays outside the value-type selector. F3 requires disclosed extraction hosts to copy the index mode into the extraction sidecar. Blind fidelity rejects that declaration even if it receives a regenerated blind bundle. A legacy sidecar without the field keeps its old interpretation. This is an assertion by the extraction host.

The owner selected Claude Code Opus for all four phase diffs, accepted exactly 14 inherited lint diagnostics in receipt-owned DVT files with zero new diagnostics, and requested repairs to the inherited RF6 and scaffold guards. The RF6 delta accounts only for observed publications and lookups. The scaffold retains and digest-checks the original historical evidence bytes and resolves their links from the documents they reproduce. The bounded review budget includes one additional focused Opus review of the repaired EG1 diff. Any new functional defect must reproduce at the public boundary before a repair.

The final review also confirmed that type-wide value restrictions are enforced over transitive value subtypes. Delegated ruling on December 1: narrow a directly declared String dictionary by applicable ancestor restrictions through ModelIndex.descendants. A child with no declared dictionary remains undisclosed. The regression fails on the old implementation and passes after 5b359f5c.
