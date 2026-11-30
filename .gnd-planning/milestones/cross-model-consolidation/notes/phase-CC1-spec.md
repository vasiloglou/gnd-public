# CC1 — find and review entity synonyms with gnd-consolidate

## 1. Status

Revised following the [final Fable review](fable-final-plan-review.md). The [earlier delegated ruling](../002-plan-gate.md) binds the spec digest recorded there. The [current delegated plan gate](../007-plan-gate.md) records approval of this revised spec.

## 2. Provenance

Drafted on 2026-11-30 against `74f423e9` from plan §§2–4, 6, 9–10 and #372. CG2 supplies candidate identities and CG3 supplies the review journal. CW1 supplies finite work limits and exit 19. On 2026-11-30 the owner assigned synonym discovery to the packaged skill and specified equivalent behavior for separate models and their lossless union. CC1 establishes the discovery procedure on a combined model. CC2 supplies the multi-file entry point. Fable 5.2 reviewed this revision’s predecessor at `f2279e16`. [Milestone plan](cross-model-consolidation-plan.md) · [Issue #372](https://github.com/vasiloglou/gnd-public/issues/372)

The research revision adds a relation and inspectable evidence to the proposed nomination format. A reviewer can now distinguish an equivalence claim from a subtype claim over the same two entities. [Research report](<../../../../reports/Ontology consolidation and ORM types.md>)

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| #372 request and three-entity control | Have the skill discover differently named types from an already merged model and its evidence. | §6 skill instructions and eligibility, T1–T3, T10 |
| #372 suffix observation | Cover one- and two-letter document tags without teaching the finder those examples. | T2, T4 |
| CG2 and plan §0 | Deterministic groups, located evidence, model and evidence digests, root ownership. | §6 identity and admission, T2–T5 |
| CG3 and plan §§2, 5 | Finder and driver select the same group. Existing review and mutation checks still apply. | §6 driver, T6–T8 |
| CW1 and plan §§6, 9 | Bounded admission and work, cumulative counters, complete-empty versus incomplete. | §6 order, T9–T10 |
| Plan §§5 and 9 | Default Python and CLI reports, blind installed-skill exercise and common comparison inventory for the CC2 parity fixture. | T1, T2, T8, T10 |
| Research report, “A correspondence specifies what travels”, and plan §9 | Score retrieval, relation and direction independently. Preserve the claim and counterevidence through leave, restart and reconsideration. | T2, T5, T6, T11 |
| Research report, “Relational schema integration and logical theory merging”, and plan §2 | Explain the scope of a correspondence using a counterexample. Keep the evidence available for the CC2 fact mapping. | §6 instructions, T12 |

## 4. Standing rules

| Rule | Application and evidence |
|---|---|
| Totality belongs to the reader | Read bounded bytes and validate the closed JSON document before iterating members. T3 includes malformed structures and nonfinite numbers. |
| Bound algorithmic work | Charge listing, sorting and emitted evidence; check the pair bound before materializing pairs. Reject oversized input before building a second representation. T9 covers dense and adversarial shapes. |
| State validation order | File and envelope precede subject identity, membership, work and decision application. T3 and T7 present competing failures. |
| Enforce a shared policy once | Discovery and the decision driver use one admission and grouping path. T2 and T6 compare group and evidence identities from both entry points. |
| One normative home | Put nomination format, eligibility and ordering in the consolidation reference. CLI and skill link there and provide examples. T10 executes the example. |
| Settle representation by measurement | Compare byte-for-byte baseline output and exact-limit charges on fixtures. Keep observed corpus cost separate. T1 and T9 establish denominators. |
| Cover legal variations | T2 and T4 permute identifiers and punctuation, include common-key unrelated types and vary suffix length. Identity depends on member IDs, independent of label spelling. |

## 5. Goal

Given a valid merged model and its supporting evidence, an agent following `gnd-consolidate` finds the three synonymous entities and explains the evidence for each member. The finder admits that skill-generated nomination at exit 0. A reviewer can leave it and restart without seeing it again on unchanged evidence. An invalid nomination refuses before a decision is published.

## 6. Design proposed for review

| Capability searched in the component index | Observed home | Decision |
|---|---|---|
| “consolidation candidates synonyms” and “group root entity synonymous names reference” | `evolve.candidates` indexes root declarations, builds evidence, charges work and emits stable IDs. | Adapt its existing emitter. The literature name diagnostics consume a domain-specific fixture. |
| “review consolidation group replay transfer samples” and “cross-model consolidation transfer sample rows” | `evolve.consolidation` journals decisions and calls the finder. | Reuse its pending-decision recovery and stale-evidence checks. |
| “compose population explicit mapping lineage” and the catalog entry `model.composition` | Composition consumes population-source manifests. | CC1 needs no population or model transformation. |

**Instructions to ship in the packaged skill.** The user gives the skill a model and its available source material. Run the built-in finder first. Use the model’s declaration inventory to examine entities the finder missed as well as the groups it returned.

1. For each root entity and each verified included entity used for comparison, record ownership and its ID, what one instance denotes, its reference scheme, the facts and roles it participates in, and available examples or source passages. Keep original document and declaration identities when comparing across sources.
2. Look for different names used for the same kind of instance. Use definitions, equivalent role readings and observations in context to support a candidate. A shared String key or name suffix alone gives weak evidence. Check distinctions such as a paper versus a particular edition or a paper versus its identifier. Document tags help locate a declaration and do not establish its meaning.
3. For each plausible group, state whether its members are equivalent, one is a subtype of the other, their meanings overlap, they are distinct, or the evidence is inconclusive. For a subtype, name the narrower member first. For an equivalence group, check every member against the shared definition and look for an instance that would break it. A book is such a counterexample when comparing Papers with a vocabulary where Work includes books. Do not infer equivalence through a chain of merely similar terms.
4. Write the proposed relation, rationale and per-member evidence into the model-bound nomination artifact. Cite contradictory passages when available. Present the assessment to the reviewer. Equivalence can lead to a reviewed merge, subtype to a reviewed `link-subtype`, and every assessment can be left separate. Overlap, distinctness and uncertainty only support leaving the entities separate in this workflow. A revised interpretation requires a fresh assessment. Report coverage when the scan stops at a budget. After an unrelated mutation, validate unchanged assessments against the new model, copy their members, evidence selectors, directions and rationale verbatim, and update the envelope digest. Request a fresh assessment when the cited evidence or meaning changes.

Carry any limit on the match into the rationale. For example, if a source records authorship for both papers and books, cite the broader authorship fact and the book witness when proposing `Paper ↪ Work`. A reviewer should be able to see why treating every authored Work as a Paper would change the model. If the only evidence is that both types can have authors, record uncertainty about their relationship.

CC2 must present this same inventory, in canonical source-qualified order, for separate models and their losslessly combined form. It preserves CC1’s evidence and owns executable conditions on fact mappings. CC3 owns reconstruction of source answers after migration. The fixtures in plan §9 check both handoffs.

**CLI handoff and replay.** Add optional `--nominations FILE` to `gnd consolidate candidates MODEL` and `python -m gnd.evolve.consolidation MODEL`. The skill creates this file during ordinary use; a caller may supply a saved file for replay. Keep the rationale and cited evidence with the review materials and use the same file for the decision. Proposed wire version 1 is illustrated below. Replace the example digest with the SHA-256 of the authored model bytes.

```json
{
  "version": 1,
  "model_sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "groups": [{
    "members": ["paper", "work"],
    "relation": "subtype",
    "rationale": "Both have authors. The Work definition also includes books.",
    "evidence": [
      {"member": "paper", "declaration": "paper", "bearing": "supports"},
      {"member": "work", "declaration": "book_is_a_work", "bearing": "supports"}
    ]
  }]
}
```

Use the closed relation vocabulary `equivalent`, `subtype`, `overlap`, `distinct`, `uncertain`. Equivalence accepts two or more distinct members. The other relations are binary. Only subtype uses member order (narrower, broader). Require a nonempty rationale and at least one resolvable citation for every member. Each citation names its member, a model declaration and a bearing of `supports` or `conflicts`. It may additionally select an existing located sample of that declaration by source-document digest and start/end offsets. Require a structural connection to each cited member. A citation may name the member itself, a declared subtype edge involving it, or a fact with a role played by it or inherited by it through a verified subtype path. Retain the connecting role or subtype path in the resolved evidence. A fact from an unrelated part of the model refuses even if its span exists. Reuse the model’s span convention and verifier. Cite the observed material when concluding that it leaves identity uncertain.

Reject unknown fields, duplicate entries, non-string IDs and conflicting assessments for the same member set in one submission. Each member must resolve to an entity and each submitted group must contain a root-owned entity. A verified pinned entity can be compared as read-only evidence. To link a subtype, every changed declaration must be root-owned; a pinned entity can be the broader type. To merge, all removed declarations and rewritten dependants must be root-owned. If a pinned member participates, it must be the unique survivor. Check ownership over the entire preview and verify seed bytes after application. A well-formed claim without an admissible mutation still offers leave and records the reason. The skill puts all-seed comparisons in open questions before submission. A submitted all-seed group, an unverified include, a value type or an unknown ID refuses the entire file. An empty list is valid. Permit a member to appear in different groups. A shared key primitive alone creates no nomination. Refuse inconsistent relations or directions assigned to a pair in overlapping groups. An unreviewed non-equivalence restricts the actions offered for its nomination. A competing legacy merge must show the contrary evidence and require explicit resolution. A reviewed leave persists across runs until explicitly superseded. Changed evidence reopens the review while its recorded restriction remains effective.

**Identity and ordering.** Emit signal `nominated`, kind `object`. Keep the established group ID over signal, kind and sorted members. For this signal, bind the evidence digest to the canonical relation, subtype direction, citations and the following evidence. Hash the member-relevant schema of each cited declaration (its definition, roles, readings, key, subtype relationships and constraints where applicable) and the connection between declaration and member. Use a canonical structured projection that omits sample collections and their locator lists from the schema digest. A span citation adds the verified document digest, half-open offsets, excerpt digest and canonical set of distinct sample bindings attached at that physical location. Declaration-only citations carry schema evidence. Uncited rows and their locators do not affect suppression. Two rows sharing the same physical span resolve one locator, with each distinct cited binding represented once. Canonicalize unordered lists before hashing. Reordering a symmetric group preserves the digest. Reversing a subtype or changing a cited passage changes it and reopens the assessment. Suggested priority 90 orders the review queue. Preserve ties by group ID. Legacy signals keep their current identities and evidence rules.

**Module surfaces and estimated change.**

| Home | Proposed interface or change | Size |
|---|---|---|
| [Packaged skill](../../../../src/gnd/skills/gnd-consolidate/SKILL.md) | Teach the four discovery steps above and give an example that starts from model declarations and source text. | 30–60 lines of instructions |
| `src/gnd/model_verbalization.py` | Extract the structured growth inventory traversal and reuse it in both callers. Pin original UTF-8 bytes including the final LF. | 20–50 changed lines |
| `src/gnd/evolve/candidates.py` | Extend `discover_candidates(model, *, max_items=DEFAULT_MAX_ITEMS, max_pairs=DEFAULT_MAX_PAIRS, nominations=())` with validated groups. Index each declared ID once. Reuse charged evidence emission and ordering. | 40–70 lines |
| `src/gnd/evolve/candidates.py` or its existing input helper | `read_nominations(path, *, model_sha256)` reads immutable assessments. Resolve members and citations against the loaded model. Both entry points supply the digest of the same model bytes they actually loaded. | 35–65 lines |
| `src/gnd/commands/discover.py`, `src/gnd/discover/service.py` | Register the option, load the bound model and nominations, and emit the existing report and exit bands. Avoid a hash/load race if the model is replaced. | 15–35 lines |
| `src/gnd/evolve/consolidation.py` | Add optional keyword `nominations_path=None` to `step` and the CLI. At normal discovery, validate against the already-read model bytes. Finish a previously persisted pending decision using its recorded payload. | 20–40 lines |

**Normative order.** Bound file bytes using the project input policy (10 MiB default). Validate envelope, digest syntax and equality to authored model bytes, member structure, ownership, member-to-citation connections and model locators, then supplied document and excerpt bytes. On any invalid submitted group, refuse the complete file before the budgeted comparison. A stale envelope wins over a missing cited document. A wrong document digest wins over exhaustion at zero pair budget. Charge each group/member visit and evidence construction. Count distinct nominated pairs against the existing pair budget, with bound checks before allocating combinations. Pin deduplication of a pair shared with other groups or signals at the same accounting boundary. Test exact cap and one less. A valid but incomplete scan returns 19 and the driver offers no group. Malformed nomination data returns 3. The public finder follows its established missing-file and I/O conventions. The decision driver's existing data/I/O refusals return 3. Recovery of a committed or pending decision retains its existing precedence so the original sidecar cannot prevent recovery after publication.

A mutation changes the model digest. Require a new nomination file for discovery on those new model bytes. A completed decision retry uses its recorded identity. After rebinding unchanged citations to a new model digest, suppress the same reviewed group and evidence pair. Binding the envelope to a model digest never grants authority for a mutation.

## 7. Decisions for this revision

| ID | Rule in this revision | Cost of the alternative |
|---|---|---|
| CC1-D1 (owner direction, 2026-11-30) | The skill finds and nominates plausible synonyms without a caller-provided list. | The acceptance exercise starts from model and evidence alone. Saved nominations exercise replay separately. |
| CC1-D2 | Reject the full file on a stale digest or ineligible member, exit 3. | Silently skipping a group would make an incomplete review appear complete. |
| CC1-D3 | Use the existing score ordering with priority 90 and the usual minimum threshold. | A separate queue requires new ordering, resume semantics and user guidance. |
| CC1-D4 | Bound aggregate input with the existing byte/item/pair limits, charging work before allocating pairs. | A tighter fixed per-group limit may reduce cost but would refuse otherwise eligible groups. Measure T9 before ratifying a numerical group ceiling. |
| CC1-D5 (plan D5) | Journal the full assessment. Suppress a leave using relation, direction and cited evidence. Enforce the action permitted by the reviewed relation. | A members-only artifact cannot replay the reviewed claim or distinguish a reversed subtype. |

## 8. Tests and expected outcomes

| Test | Fixture and observation |
|---|---|
| T1 | `tests/test_consolidation_candidates.py`: with no nominations or an empty valid list, compare the original report, exit 0 and counters against the corresponding legacy invocation. Empty-list envelope admission overhead must not change reported model-discovery work. |
| T2 | Blind skill exercise: give the agent model declarations and source documents only. Use distinct key names for Work, Publication and Paper, passages describing the same kind of work, and a nearby edition with a different identity. Keep the expected groups outside the input. Require a proposal covering the three synonyms with evidence for each, excluding the edition and keys. Repeat on reordered declarations. Separately feed the resulting nominations to the CLI and compare sorted members and evidence at exit 0. |
| T3 | Missing/oversize file, malformed JSON, NaN, non-array members, repeated member/group, wrong digest, mixed entity/value, all-seed groups, unverified includes and unknown IDs. Require the documented exit and no model or journal mutation. Use an unrelated fact with a genuine located span as the only citation for an otherwise valid member. Require refusal. Test stale digest with an unknown member and with a missing cited document to pin refusal order. |
| T4 | Unrelated entities share key type and use the same unary reading. A valid nomination for a different group must leave these ungrouped by the new signal. Change document tag lengths and legal labels while retaining explicit memberships. |
| T5 | Change a cited source span, regenerate the manifest, and require unchanged group ID with changed evidence digest. Append an uncited sample to the cited fact and require the same evidence digest. Change a cited binding or its schema and require a new digest. Give two rows the same physical span and require one verified locator with both distinct bindings. Vary group overlap and duplicate canonical groups. |
| T6 | `tests/test_consolidation_loop.py`: compare finder/driver identities, review a leave, retry and restart. Leave G1, merge an unrelated G2, copy the unchanged G1 assessment into a new envelope, and require zero G1 re-offers with one leave entry. Alter its cited evidence and require a fresh offer. Assert existing terminal reasons and idempotent restart. |
| T7 | Accept a valid merge, restart after publication, retry the same decision, then try a fresh decision on new bytes with old nominations. Recovery completes once; fresh admission refuses the stale digest. |
| T8 | An unrelated entity edit in a nominated merge still refuses with exit 3. A conventional single-model workflow without the option completes unchanged. |
| T9 | Dense overlapping nominations, one-less and exact measured item and pair limits, independent exhaustion of each, a cumulative two-decision run and an oversized adversarial list. Assert deterministic charged counters, bounded wall time calibrated against the existing work-limit fixture, exit 19 on partial discovery and no offered group. |
| T10 | Run the installed skill from a fresh fixture directory containing no nominations. Retain the starting inputs, generated nominations, rationale, evidence and reviewed decision. The packaging check must exercise the instructions; a test that supplies the answer file covers only transport. Run both help commands. Verify actual default limits, per-scan and cumulative counters, expected exits, and instructions for stale nominations. |
| T11 | Run the separate, blind interpretation cases in plan §9. Report all three required synonym pairs, correct narrower-to-broader direction, and zero false exact matches across the controls. Include partial overlap and insufficient evidence. Attempt a merge on each non-equivalent claim and a reversed subtype edit. Require refusal and unchanged model and journal. Change only a reviewed relation, its direction or a cited counterexample and require a fresh review. Reorder symmetric members and citations and require stable identity. Reject unresolved citations and conflicting overlapping claims before a merge. |
| T12 | Give the installed skill two variants of the authorship fixture. In the first, the definitions establish that Papers are Works and an authored book witnesses the broader scope. Require a directional proposal with citations. In the second, the sources establish only that both types have authors. Require uncertainty when assessing the pair and zero equivalence or subtype claims for it. Retain both assessments for comparison with the CC2 restricted mapping. |

During execution run `uv run pytest -q tests/test_consolidation_candidates.py tests/test_consolidation_loop.py`, the repository guard selection, Ruff and the strict component-index checks. Capture actual results in the future phase record.

### Additional CC1 acceptance cases

| Test | Inputs and observations |
|---|---|
| T13, growth handoff | Submit the same equivalent pair and uncertain pair through unattended growth’s consolidation round and the standalone skill. Use one nominations v1 reader, the reference at `gnd-consolidate/references/nominations.md`, and the existing decision driver. Compare members, relation, citations, actions and journal entries. Additive growth stays additive. Share the structured traversal behind `render_growth_view`, keeping existing growth v1 bytes unchanged. Independently enumerate writable roots, read-only seed entities and excluded value types. Use a root Paper, root Publication and seed Work in the same submission. Admit the root pair and the root-to-seed subtype. In a separate equivalent case merge into the pinned survivor, repoint only local references and verify the seed digest. A reversed subtype requiring a seed edit offers leave only and the independent root pair remains actionable. |
| T14, source freshness | Add repeatable `--document FILE` to nomination-enabled finder and driver calls and equivalent Python document inputs. Reuse the document verifier. Source-based assessments cite resolved document and excerpt digests and offsets. Remove or replace a cited file after leaving the group, with identical model and nomination bytes. With a submitted nominations file, refuse the whole file, indicate the unavailable or changed document, and leave model and journal intact. Test a valid group in the same file and a wrong document digest at zero pair budget. Retain the existing missing-file versus invalid-data exits at each entry point. Exercise a fresh declaration-only nomination with no documents. An unrelated edit to cited document bytes reopens review after explicit rebinding. A paraphrase of the rationale alone preserves suppression. |
| T15, conflicting signals | An unreviewed claim on a competing legacy group presents contrary evidence and requires explicit resolution before a merge. With neither the nominations file nor its source document present, the driver labels the journaled evidence unverified and blocks a contrary near-name merge unless the reviewer explicitly supersedes the restriction. It may still offer unrelated groups. Explicitly supersede it and require a new decision with both reasons retained. T7 also exercises the reference value-type merge and referring entity scheme from #371 on a base containing its fix. |
| T16, independent grader | Score the official finder JSON by an independent comparison with a frozen key outside the generating session. Record all attempts and hashes. Use the plan §9 repetition rule and reserve a fresh held-out vocabulary before running any instruction change. |

## 9. Phase boundaries

CC2 owns multi-model fact grouping. CC3 owns qualifier preservation and population migration. PR #375 merged #371. Capture T7 and the legacy controls at the integration baseline pinned in plan §3. A change to legacy near-name thresholds would require independent controls.

## 10. Size

Estimate 130–260 source lines, 180–280 test lines and 30–60 lines of skill instructions plus a worked example. Record actual changes with the phase results.

## 11. Approval instrument

Record the delegated ruling on this spec’s exact digest and CC1-D2 through CC1-D5 after the selected plan review satisfies the project gate. CC1-D1 is the recorded product direction. Implementation, independent phase review and the numbered record follow phase approval.

### Clarifications from the independent review

The [Fable review](fable-plan-review-r1.md) applies to the previous spec bytes. The following decisions govern CC1 implementation.

- Wire v1 binds one authored root. CC2 owns source-qualified v2 and rebinding. Preserve the full rationale in the journal. Leave suppression excludes free text and root digest, and uses the resolved cited declarations and located samples. A changed rationale alone keeps the same leave. Before applying a pending or completed decision, replay uses the recorded assessment. A saved multi-step replay retains each step’s input-bound nominations.
- An optional citation selector `span` has exactly `document_sha256`, `start` and `end` with a lowercase SHA-256 and nonnegative half-open offsets (`end > start`). Bind the matching excerpt digest from the declaration. Admission verifies the locator in the model and checks the supplied source bytes whenever a text passage supports the claim. Recheck at leave suppression and before a fresh decision. CC3 repeats the check at preview and apply. A declaration citation may refer to an included declaration. Nominations and actions use the root and read-only seed rules in §6. A substantive subtype claim must cite directional evidence, either a defining declaration with the subtype information or another supporting declaration or span. The blind exercise grades evidence quality.
- Validate the bounded file, model digest and schema before comparing or emitting any pair. Unknown members and bad locators refuse even at zero work budget. Use distinguishable refusal reasons in tests. After admission charge each visit to a group, member, citation or pair. Charge each unique pair only once across old and nominated signals. Perform overlapping-pair conflict checks under those bounds. Incomplete discovery offers no group. Reuse the finder’s evidence emission charges.
- Provide an opt-in, deterministic declaration inventory for the skill including eligible origins, roles, constraints and evidence references. Test it against the complete independently enumerated fixture. Keep ordinary finder JSON compatible. Add regression tests for leave, unrelated mutation, reworded rationale and changed citations, and attempting a legacy near-name merge of members assessed as distinct.
