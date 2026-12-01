# GF3 · Kind substitution and neglected seed kinds (#402)

**Awaiting owner review.** December 1, 2026. Specification only. Base `934fad43`. The owner approved revision 2 of the [milestone plan](extraction-growth-feedback-plan.md) in [001-plan-gate.md](../001-plan-gate.md). Its light panel reviewed the earlier plan. This GF3 draft has had no independent review.

## Obligations and provenance

| Source | Obligation | Demonstration |
|---|---|---|
| [#402](https://github.com/vasiloglou/gnd-public/issues/402), plan §§2–4 | On one grown model, show which two entities fill the same slot in otherwise identical forward readings. Rank by distinct templates. | T1–T3 |
| Plan §§0, 4, 6, 10 and the [plan-review findings](plan-review-r1.md) | Authenticate the original seed, distinguish origin from round membership, count distinct using facts, and cite a basis for comparing purpose even with zero reading witnesses. A rare unrelated seed and a popular unrelated addition are controls. | T4–T6 |
| Plan §§0, 3, 5, 7–9 | “GF3 runs candidates against a grown fixture and checks the grower's seed comparison independently of reading overlap.” Preserve prior kind reports, include ownership, advisory authority and bounded partial results. Document each denominator beside its signal. | T3, T6–T8 |
| [GF1](../002-phase-GF1.md), [GF2](../003-phase-GF2.md) and corrected #396 | No extraction artifact is a GF3 input. Round-level subtype findings already exist. Cross-model nominations, feedback routing cadence, automatic evolution and release belong to their existing owners. | T7–T8 |

The reporter counted 23 Framework/Method fact pairs and four Benchmark/Dataset pairs. Work appeared in one fact type and ResearchPaper in 70. A generic reading also admitted unrelated kinds. The pair counts motivate the design. The smaller examples below have independently enumerable answers.

## Worked acceptance cases

**Single-model consolidation.** Use independently declared Framework, Method, Benchmark and Dataset entities. Declare these six forward readings as six different fact types. The slot index is zero-based.

| Left reading | Right reading | Result |
|---|---|---|
| `{Framework} uses {Method}` | `{Method} uses {Method}` | Framework ↔ Method, slot 0. The Method at slot 1 is fixed. |
| `{Paper} implements {Framework}` | `{Paper} implements {Method}` | Framework ↔ Method, slot 1. Paper is fixed. |
| `{Framework} is evaluated on {Benchmark}` | `{Framework} is evaluated on {Dataset}` | Benchmark ↔ Dataset, slot 1. Framework is fixed. |

On the unmodified phase base, a temporary model containing these six readings validated at exit 0. The existing single-model candidates command also exited 0 and returned an empty groups list. The target below changes that observable result.

Framework/Method ranks first with **2** templates. Benchmark/Dataset has **1**, including after adding ten fact IDs that repeat the Dataset reading. A single generic witness remains inspectable with support 1. For a shifted-slot control, compare `{Framework} precedes {Paper}` with `{Paper} precedes {Method}`. For a fixed-player control, compare `{Paper} cites {Framework}` with `{Author} cites {Method}`. Each comparison changes two bindings and contributes zero. Run these as isolated controls so an incidental third fact cannot explain a result.

**Next growth report.** The original seed declares Work, identified by a PublicationId, and the seed declaration says in `description.row` what one row denotes: “One published research paper.” In a later round, ResearchPaper independently declares the same row meaning and reference. The candidate contains one Work fact, `{Work} has {Title}`, and four ResearchPaper facts using different predicates, such as introduces, evaluates, cites and reports. One of these uses ResearchPaper twice with distinct roles. The seed also contains Archive, whose single fact and reference to PublicationId are accompanied by the row meaning “One archive holding a paper.” Include a popular grown kind sharing only the identifier type. Keep the two consolidation examples above entirely grown.

| Observation on a complete scan | Expected report |
|---|---|
| Work in 1 fact and ResearchPaper in 4, including a ResearchPaper already present before this round | One seed-reuse finding. Cite both declarations and usage lists. Shared substitution templates for this pair = 0 in the separate candidates output. |
| Rare Archive or the popular unrelated grown kind | No seed-reuse finding for either control. |
| Framework and Method, both introduced after the seed | Consolidation support 2. No seed-reuse finding for the pair. |

The claim is deliberately narrower than detecting every synonymous description. A grower can inspect the kinds' original declarations, roles and facts before changing the model.

## Design and reuse

| Capability | Component-index searches and inspected owners | Decision |
|---|---|---|
| Single-model substitution | “consolidation candidates”, “reading shapes”; `evolve.candidates`, `cross_candidates._reading_slots`, `ordered_declared_roles`, forward placeholder validation | Adapt the forward slot reader to emit literal segments and typed slots. Reuse `ModelIndex` and the existing discovery meter. The round-level `substitutions.fact_witnesses` searches proposal lineage and unordered signatures, which answer a different question. |
| Growth evidence | “kind evidence”, “reference semantics”; `evolve.kinds.kind_evidence`, `KindReportV2`, `cli_service` preview/apply, the bounded composed model loader and object declaration schema | Extend the versioned report. Reuse existing declaration fields, workspace path policy, digest and include validation, kind meter and deterministic preview replay. |

### D1 · Discover and rank one-player substitutions

Use the existing `gnd consolidate candidates GROWN` interface. Over the resolved single model, visit valid forward readings in fact-ID order. Preserve the exact NFC literal segments, including case, punctuation and internal whitespace. Preserve arity, slot order and explicit role qualifiers, including the distinction between qualified and unqualified slots. Resolve the placeholder to the ordered declared role's object ID using the existing validated reading grammar. Use tagged literal, player and hole tokens so literal text cannot collide with a marker. Local fact IDs and unauthored role qualifiers contribute no template identity. Compare entity players only, allowing fixed roles of any kind. Inverse readings supply no extra vote.

For each occurrence, mask that occurrence alone. Group by the entire resulting token sequence and slot index. Within each bucket, retain the lexicographically smallest fact ID per player as its representative. Emit each distinct unordered entity pair once for that template. Repetition of a player elsewhere in the reading remains significant. The denominator for a pair is the number of distinct masked keys supporting it. Use raw stable ID Unicode code-point order for pair orientation and ties. Order witnesses by canonical JSON bytes of the tagged key and then representative IDs.

Extend existing object groups with `signal="reading-substitution"`. Example additional fields for the first pair are `distinct_templates=2` and a `witnesses` array. Each witness contains `slot`, `template` (tagged token array), `left_fact`, `right_fact`, and both original readings. Members align with left/right facts. Keep the existing group ID recipe and bind the evidence digest to the member evidence and ordered witnesses. Use score 90 for these groups alongside the existing 90-point signals. Within an equal score, preserve the relative order of legacy groups, place the new groups after them, then sort new groups by descending support and ascending member IDs. This preserves support ranking even for counts above 100. Changing a representative changes its evidence digest. Read-only include members retain existing ownership restrictions. Discovery emits advice only; an accepted mutation still needs the existing reviewed decision and preview.

Charge items **before** parsing readings, constructing keys, retaining evidence and producing witnesses, including work proportional to text/key size. Charge pairs before enumerating distinct player combinations in a bucket, including repeat visits across templates as item work. Avoid a Cartesian product of duplicate fact IDs. On exhaustion preserve the existing items/pairs counters, partial warning and reason (`items-limit` or `pairs-limit`), exit 19. Return deterministic evidence collected so far as a lower bound. Partial discovery cannot authorize a decision. A complete scan exits 0.

### D2 · Establish the seed baseline and preserve replay

Proposed public entry point: `gnd evolve preview MODEL PROPOSAL --workspace DIR --records RECORDS --out PREVIEW --kind-report --seed-model seed.orm.yaml --seed-sha256 HEX`. The grower supplies the original seed file and an independently retained SHA-256 of its exact bytes. Both options together request comparison; a lone option or seed flags without `--kind-report` are usage errors (64). Without seed flags, an otherwise successful kind report gives `seed_reuse.status="unavailable"`, reason `seed-not-supplied`, and empty findings. Single-model consolidation has no seed prerequisite.

Resolve the seed path relative to the workspace using the existing bounded regular-file and symlink policy. Validate the raw digest, complete model, and included files against their digest pins. Cite the workspace-relative path, root digest and resolved declaration origins. On both before and candidate models, require every seed entity ID to survive as an entity with the same declared reference and the same normalized row meaning (including both absent). A supplied model ID must agree across roots when present on the seed. Missing or repurposed seed IDs yield an explicit unavailable finding set with reason `seed-lineage-mismatch`. A supplied false digest or invalid model is a named input refusal (proposed exit 3), with no successful preview. A missing path and unsafe path retain the existing CLI exits 66 and 74. Matching declarations corroborate the grower's baseline selection; historical ancestry is the grower's provenance claim.

Measure growth against the **original seed**, including kinds grown in earlier rounds. Persist the seed locator and expected digest in the versioned preview for deterministic apply replay. Reopen and revalidate the seed and its includes through the same safe reader before any mutation. A missing or tampered pinned input refuses replay. V1/v2 kind reports continue to deserialize and replay using their original version and inputs. Preview without the kind flag keeps its existing wire shape and exit behavior.

### D3 · Decide when usage warrants a seed-reuse advisory

For every entity in the resolved candidate, collect distinct fact IDs in which the entity directly plays a declared role. Each fact counts once for that entity regardless of role multiplicity, readings, rows or samples. Include inherited-source declarations in the resolved model, and use actual role players without expanding their supertype closure. Proposed rarity threshold: seed count **0 or 1**. The grown count must be **at least 2** and strictly exceed the seed count. Counts are computed over all candidate facts, independent of which operations the current proposal adds.

Require two independent declarations to agree on both (1) a nonblank `description.row`, normalized to NFC, casefolded and with runs of whitespace collapsed, retaining punctuation, and (2) the explicit direct `reference.mode="popular"` and identical `reference.value_type` stable ID. Compare seed bytes to the grown declaration. This is a conservative, advisory comparison of the authored text. Primitive type agreement, name resemblance, missing row prose, or frequency alone supplies insufficient evidence. Unmatched, indirect or other reference modes yield no pair. If all eligible pairs lack usable declarations, a complete report with no findings means no match by this stated rule. Do not require overlapping readings or a fresh addition in this round.

Extend `kind_evidence(before, candidate, proposal=None, *, limit=DEFAULT_KIND_LIMIT, version=3, seed=None)` with a validated seed snapshot; retain versions 1 and 2 on replay. Version 3 preserves the existing report fields and adds this block (locator and example digest abbreviated here):

```json
{"seed_reuse":{"status":"complete","reason":null,"seed":{"path":"seed.orm.yaml","sha256":"<64 lowercase hex>"},"findings":[{"seed_kind":"work","grown_kind":"research_paper","seed_uses":1,"grown_uses":4,"seed_fact_ids":["work_title"],"grown_fact_ids":["cites","evaluates","introduces","reports"],"basis":{"reference_mode":"popular","value_type":"publication_id","row_meaning":"one published research paper."}}]}}
```

Each finding additionally carries `seed_declaration` and `grown_declaration` citations identifying the snapshot digest, object ID, field paths and include origin when applicable. The candidate citation uses the preview's exact candidate digest. Text output identifies both kinds, both counts and the shared purpose. Order findings by descending count difference then ascending seed and grown IDs. Charge declarations, role visits, text normalization, comparisons and retained lists to the existing kind-report limit. Exhaustion yields `complete=false`, `seed_reuse.status="incomplete"`, reason `kind-limit`, and empty seed findings. Preserve ordinary advisory preview exits. With no seed, the seed block remains unavailable even if other kind evidence runs out of budget.

## Verification and fixture approval

| Test | Public behavior and falsification |
|---|---|
| T1 · Ranking | On the six readings above, assert the exact two groups for the new signal, support 2 then 1, ordered slots, both fact IDs and original readings. Add ten copies and permute declarations. Counts and ranking stay fixed. Exercise equal-support lexical ties and representative replacement. Complete candidates exit 0. |
| T2 · Grammar and scope | Exercise reversed slot, changed fixed player, two simultaneous differences, repeated players, named roles, different arity, literal case/space/punctuation, NFC-equivalent literals and a literal marker lookalike. A value/entity substitution and an inverse-only match produce no pair. Check a single generic witness remains advisory. |
| T3 · Bounds and authority | Exhaust each consolidation counter separately, including a large duplicate-heavy bucket. Repeat with identical limits and compare order, counters, stderr, reason and exit 19. Check no decision or model write on partial results. Rerun with sufficient budget, exit 0 and full evidence. An included entity and a stale witness digest exercise the reviewed mutation guards. |
| T4 · Seed input | Test authentic seed, absent seed, missing flag partner, digest mismatch, unknown/repurposed seed ID, missing file, unsafe path, invalid seed and altered include. Assert the D2 states and exits. Test seed-free substitution independently. |
| T5 · Independent diagnoses | Reproduce the 1/4 fixture with zero reading witnesses and two grown/grown witnesses with no seed finding. A second role in one fact, duplicate samples and a prior-round introduction leave the expected counts unchanged. Assert sorted distinct fact IDs and independently dereference both declaration citations. |
| T6 · Negative and boundary controls | Change only the shared row meaning, then only the value-type ID. In each replay the Work finding disappears while counts stay fixed. Exercise seed counts 0, 1 and 2 and grown counts 1 and 2; rare Archive, popular unrelated entity, missing/blank prose, indirect reference, and exhausted kind meter. A tight budget cannot present an ordinary empty complete result. |
| T7 · Compatibility and readers | Replay old v1/v2 previews and a new seeded preview through apply in isolated workspaces. Check ordinary preview and prior round evidence, single- and cross-model nomination controls, pinned include ownership, text and JSON. Mutate seed bytes before replay and verify refusal before writes. |
| T8 · Impact | Add cases to the consolidation candidates and evolve kind report suites; run adjacent consolidation-loop, cross-model, bounded substitutions, preview/apply and packaged-skill tests, affected tests, project structure guards, lint and component-index checks. Record commands and exit codes; isolate known base failures. The full historical census and live 200-round corpus are outside the phase gate. |

Document the substitution denominator and limits beside the single-model candidate procedure in `gnd-consolidate`. Document seed input, purpose evidence, unavailable and incomplete states beside the existing kind-report passage in the unattended-growth reference. GF5 owns the cadence paragraph. Check packaged-skill and prose pins where the wording changes. Anticipated homes are `evolve/candidates.py` and a shared forward slot helper (roughly 80–150 lines), `evolve/kinds.py`, report models and preview/replay plumbing (roughly 120–220), plus fixtures, tests and docs. Estimates are planning inputs.

## Owner gate

| Decision | Proposed ruling |
|---|---|
| D1 | Rank single-model entity pairs by distinct ordered templates with one differing player. Retain one reproducible witness per template, including weak one-template suggestions. |
| D2 | Use an explicit digest-pinned original seed and versioned, replayable kind report. Distinguish absent provenance, incompatible lineage, invalid input and budget exhaustion. |
| D3 | Flag a 0–1-use seed against a grown kind used in at least two facts only when the row meaning and direct reference agree. Different wording can miss a genuine competitor; the evidence explains every positive. |
| D4 | Approve the worked examples, thresholds, public states and T1–T8 as the fixture specification. Freeze executable inputs and independent expected answers before implementation; retain the normal independent diff review after verification. |

**Approval requested for D1–D4 and T1–T8.** GF3 implementation begins after the owner's decision.

## Delegated ruling (2026-12-01)

Delegated approval (auto=true) under the owner’s explicit extraction-growth-feedback milestone invocation. Approved D1–D4 and T1–T8 over SHA-256 e8db0f7db514eeff40ac165569c14b5d425bf77d109c904ada0d567167f98adc. Freeze the credential-free corpus before runtime edits, keep the existing item/pair and kind meters, and use independent phase diff review. Instrument selection for external review is scoped separately.
