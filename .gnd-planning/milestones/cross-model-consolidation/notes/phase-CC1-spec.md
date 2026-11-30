# CC1 — find and review entity synonyms with gnd-consolidate

## 1. Status

Awaiting owner review.

## 2. Provenance

Drafted on 2026-11-30 against `74f423e9` from plan §§2–4, 6, 9–10 and #372. CG2 supplies candidate identities and CG3 supplies the review journal. CW1 supplies finite work limits and exit 19. On 2026-11-30 the owner assigned synonym discovery to the packaged skill and specified equivalent behavior for separate models and their lossless union. CC1 establishes the discovery procedure on a combined model. CC2 supplies the multi-file entry point. An independent plan or spec review has yet to run. [Milestone plan](cross-model-consolidation-plan.md) · [Issue #372](https://github.com/vasiloglou/gnd-public/issues/372)

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| #372 request and three-entity control | Have the skill discover differently named types from an already merged model and its evidence. | §6 skill instructions and eligibility, T1–T3, T10 |
| #372 suffix observation | Cover one- and two-letter document tags without teaching the finder those examples. | T2, T4 |
| CG2 and plan §0 | Deterministic groups, located evidence, model and evidence digests, root ownership. | §6 identity and admission, T2–T5 |
| CG3 and plan §§2, 5 | Finder and driver select the same group. Existing review and mutation checks still apply. | §6 driver, T6–T8 |
| CW1 and plan §§6, 9 | Bounded admission and work, cumulative counters, complete-empty versus incomplete. | §6 order, T9–T10 |
| Plan §§5 and 9 | Default Python and CLI reports, blind installed-skill exercise and common comparison inventory for the CC2 parity fixture. | T1, T2, T8, T10 |

## 4. Standing rules

| Rule | Application and evidence |
|---|---|
| Totality belongs to the reader | Read bounded bytes and validate the closed JSON document before iterating members. T3 includes malformed structures and nonfinite numbers. |
| Bound algorithmic work | Charge listing, sorting and emitted evidence; cap group cardinality before pair accounting. Reject oversized input before building a second representation. T9 covers dense and adversarial shapes. |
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

1. For each root-owned entity, record its ID, what one instance denotes, its reference scheme, the facts and roles it participates in, and available examples or source passages. Keep original document and declaration identities when comparing across sources.
2. Look for different names used for the same kind of instance. Use definitions, equivalent role readings and observations in context to support a candidate. A shared String key or name suffix alone gives weak evidence. Check distinctions such as a paper versus a particular edition or a paper versus its identifier. Document tags help locate a declaration and do not establish its meaning.
3. For each proposed group list all member IDs, cite the declarations, facts or spans that support the interpretation, and state any conflicting evidence. Compare every member with the proposed meaning of the group. If the sources support materially different meanings, keep the declarations separate; if evidence is missing, record the uncertainty for review. Where a scan stops at a budget, report the remaining coverage.
4. Write the supported groups into the model-bound nomination artifact and pass it to both the finder and the decision driver. Present proposals and their reasons to the reviewer; obtain the normal reviewed decision before applying a change. After a mutation, reassess outstanding nominations against the new model.

CC2 must present this same inventory, in canonical source-qualified order, for separate models and their losslessly combined form. It must preserve the evidence the agent used to form each group. The paired fixture in plan §9 checks this property.

**CLI handoff and replay.** Add optional `--nominations FILE` to `gnd consolidate candidates MODEL` and `python -m gnd.evolve.consolidation MODEL`. The skill creates this file during ordinary use; a caller may supply a saved file for replay. Keep the rationale and cited evidence with the review materials and use the same file for the decision. Proposed wire version 1 is illustrated below. Replace the example digest with the SHA-256 of the authored model bytes.

```json
{"version":1,"model_sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","groups":[{"members":["work","publication","paper"]}]}
```

Reject unknown fields, duplicate entries, non-string IDs and groups with fewer than two distinct members. Each member must resolve to a root-owned entity. A value type, included declaration or unknown ID refuses the nomination file. An empty list is valid. Permit a member to appear in different proposed groups. A shared key primitive alone creates no nomination. A reviewer can decline a group proposed by the skill.

**Identity and ordering.** Emit signal `nominated`, kind `object`, for groups passed through this interface, including the skill’s own nominations. Use the established digest of signal, kind and sorted members, and the established digest of the ordered model evidence. Suggested priority 90 is a review-order constant, independent of confidence. Preserve ties by group ID. Detect duplicate nominations by canonical member set during admission and refuse repeated groups. Existing near-name entity/key suggestions may still be visible in their own signal.

**Module surfaces and estimated change.**

| Home | Proposed interface or change | Size |
|---|---|---|
| [Packaged skill](../../../../src/gnd/skills/gnd-consolidate/SKILL.md) | Teach the four discovery steps above and give an example that starts from model declarations and source text. | 30–60 lines of instructions |
| `src/gnd/evolve/candidates.py` | Extend `discover_candidates(model, *, max_items=DEFAULT_MAX_ITEMS, max_pairs=DEFAULT_MAX_PAIRS, nominations=())` with validated groups. Index each declared ID once. Reuse charged evidence emission and ordering. | 40–70 lines |
| `src/gnd/evolve/candidates.py` or its existing input helper | `read_nominations(path, *, model_sha256)` returns immutable member groups. Use the bounded reader, existing canonical digest and strict structured input policy. Both entry points supply the digest of the same model bytes they actually loaded. | 35–65 lines |
| `src/gnd/commands/discover.py`, `src/gnd/discover/service.py` | Register the option, load the bound model and nominations, and emit the existing report and exit bands. Avoid a hash/load race if the model is replaced. | 15–35 lines |
| `src/gnd/evolve/consolidation.py` | Add optional keyword `nominations_path=None` to `step` and the CLI. At normal discovery, validate against the already-read model bytes. Finish a previously persisted pending decision using its recorded payload. | 20–40 lines |

**Normative order.** Bound file bytes using the project input policy (10 MiB default). Validate envelope, digest syntax and equality to authored model bytes, member structure and root ownership, in that order. Charge each group/member visit and evidence construction. Count distinct nominated pairs against the existing pair budget, with bound checks before allocating combinations. Pin deduplication of a pair shared with other groups or signals at the same accounting boundary. Test exact cap and one less. A valid but incomplete scan returns 19 and the driver offers no group. Malformed nomination data returns 3. The public finder follows its established missing-file and I/O conventions. The decision driver's existing data/I/O refusals return 3. Recovery of a committed or pending decision retains its existing precedence so the original sidecar cannot prevent recovery after publication.

A mutation changes the model digest. Require a new nomination file for discovery on those new model bytes. A completed decision retry uses its recorded identity. A leave retains the same model digest and suppresses the reviewed group/evidence pair. Binding the envelope to a model digest never grants authority for a mutation.

## 7. Decisions for the owner

| ID | Proposed ruling | Cost of the alternative |
|---|---|---|
| CC1-D1 (owner direction, 2026-11-30) | The skill finds and nominates plausible synonyms without a caller-provided list. | The acceptance exercise starts from model and evidence alone. Saved nominations exercise replay separately. |
| CC1-D2 | Reject the full file on a stale digest or ineligible member, exit 3. | Silently skipping a group would make an incomplete review appear complete. |
| CC1-D3 | Use the existing score ordering with priority 90 and the usual minimum threshold. | A separate queue requires new ordering, resume semantics and user guidance. |
| CC1-D4 | Bound aggregate input with the existing byte/item/pair limits, charging work before allocating pairs. | A tighter fixed per-group limit may reduce cost but would refuse otherwise eligible groups. Measure T9 before ratifying a numerical group ceiling. |

## 8. Tests and expected outcomes

| Test | Fixture and observation |
|---|---|
| T1 | `tests/test_consolidation_candidates.py`: with no nominations or an empty valid list, compare the original report, exit 0 and counters against the corresponding legacy invocation. Empty-list envelope admission overhead must not change reported model-discovery work. |
| T2 | Blind skill exercise: give the agent model declarations and source documents only. Use distinct key names for Work, Publication and Paper, passages describing the same kind of work, and a nearby edition with a different identity. Keep the expected groups outside the input. Require a proposal covering the three synonyms with evidence for each, excluding the edition and keys. Repeat on reordered declarations. Separately feed the resulting nominations to the CLI and compare sorted members and evidence at exit 0. |
| T3 | Missing/oversize file, malformed JSON, NaN, non-array members, repeated member/group, wrong digest, mixed entity/value, included and unknown IDs. Require the documented exit and no model or journal mutation. Test stale digest with unknown member to pin refusal order. |
| T4 | Unrelated entities share key type and use the same unary reading. A valid nomination for a different group must leave these ungrouped by the new signal. Change document tag lengths and legal labels while retaining explicit memberships. |
| T5 | Change a cited source span, regenerate the manifest, and require unchanged group ID with changed evidence digest. Vary group overlap and duplicate canonical groups. |
| T6 | `tests/test_consolidation_loop.py`: compare finder/driver identities, review a leave, retry and restart. Assert the existing terminal reasons and exactly one decision entry. |
| T7 | Accept a valid merge, restart after publication, retry the same decision, then try a fresh decision on new bytes with old nominations. Recovery completes once; fresh admission refuses the stale digest. |
| T8 | An unrelated entity edit in a nominated merge still refuses with exit 3. A conventional single-model workflow without the option completes unchanged. |
| T9 | Dense overlapping nominations, one-less and exact measured item and pair limits, independent exhaustion of each, a cumulative two-decision run and an oversized adversarial list. Assert deterministic charged counters, bounded wall time calibrated against the existing work-limit fixture, exit 19 on partial discovery and no offered group. |
| T10 | Run the installed skill from a fresh fixture directory containing no nominations. Retain the starting inputs, generated nominations, rationale, evidence and reviewed decision. The packaging check must exercise the instructions; a test that supplies the answer file covers only transport. Run both help commands. Verify actual default limits, per-scan and cumulative counters, expected exits, and instructions for stale nominations. |

During execution run `uv run pytest -q tests/test_consolidation_candidates.py tests/test_consolidation_loop.py`, the repository guard selection, Ruff and the strict component-index checks. Capture actual results in the future phase record.

## 9. Phase boundaries

CC2 owns multi-model fact grouping. CC3 owns qualifier preservation and population migration. #371 has its own fix branch. A change to legacy near-name thresholds would require independent controls.

## 10. Size

Estimate 110–210 source lines, 150–240 test lines and 30–60 lines of skill instructions plus a worked example. Record actual changes with the phase results.

## 11. Approval instrument

Gate on this spec, the linked plan, and owner rulings on the remaining decisions CC1-D2 through CC1-D4 after the selected plan review. CC1-D1 is the recorded product direction. Implementation, independent phase review and the numbered record follow phase approval.
