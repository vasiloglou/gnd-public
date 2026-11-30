# CC1 — review host-nominated entity synonyms

## 1. Status

Awaiting owner review.

## 2. Provenance

Drafted on 2026-11-30 against `74f423e9` from plan §§2–4, 6, 9–10 and #372. CG2 supplies candidate identities and CG3 supplies the review journal. CW1 supplies finite work limits and exit 19. An independent plan or spec review has yet to run. [Milestone plan](cross-model-consolidation-plan.md) · [Issue #372](https://github.com/vasiloglou/gnd-public/issues/372)

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| #372 request and three-entity control | Let the host nominate differently named types in an already merged model. | §6 input and eligibility, T1–T3 |
| #372 suffix observation | Cover one- and two-letter document tags without teaching the finder those examples. | T2, T4 |
| CG2 and plan §0 | Deterministic groups, located evidence, model and evidence digests, root ownership. | §6 identity and admission, T2–T5 |
| CG3 and plan §§2, 5 | Finder and driver select the same group. Existing review and mutation checks still apply. | §6 driver, T6–T8 |
| CW1 and plan §§6, 9 | Bounded admission and work, cumulative counters, complete-empty versus incomplete. | §6 order, T9–T10 |
| Plan §5 | Default Python and CLI reports, skill instructions and an installed example. | T1, T8, T10 |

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

On a valid merged model and a current nomination naming three root entities, the finder exits 0 with one additional reviewed candidate. A reviewer can leave it and restart without seeing it again on unchanged evidence. An invalid nomination refuses before a decision is published.

## 6. Design proposed for review

| Capability searched in the component index | Observed home | Decision |
|---|---|---|
| “consolidation candidates synonyms” and “group root entity synonymous names reference” | `evolve.candidates` indexes root declarations, builds evidence, charges work and emits stable IDs. | Adapt its existing emitter. The literature name diagnostics consume a domain-specific fixture. |
| “review consolidation group replay transfer samples” and “cross-model consolidation transfer sample rows” | `evolve.consolidation` journals decisions and calls the finder. | Reuse its pending-decision recovery and stale-evidence checks. |
| “compose population explicit mapping lineage” and the catalog entry `model.composition` | Composition consumes population-source manifests. | CC1 needs no population or model transformation. |

**Public input.** Add optional `--nominations FILE` to `gnd consolidate candidates MODEL` and `python -m gnd.evolve.consolidation MODEL`. Use the same file for the decision. Proposed wire version 1 is illustrated below. Replace the example digest with the SHA-256 of the authored model bytes.

```json
{"version":1,"model_sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","groups":[{"members":["work","publication","paper"]}]}
```

Reject unknown fields, duplicate entries, non-string IDs and groups with fewer than two distinct members. Each member must resolve to a root-owned entity. A value type, included declaration or unknown ID refuses the nomination file. An empty list is valid. Permit a member to appear in different proposed groups. A shared key primitive alone creates no nomination. A host can propose a group that the reviewer ultimately declines.

**Identity and ordering.** Emit signal `host-nominated`, kind `object`. Use the established digest of signal, kind and sorted members, and the established digest of the ordered model evidence. Suggested priority 90 is a review-order constant, independent of confidence. Preserve ties by group ID. Deduplicate host groups by canonical member set and refuse duplicate nominations rather than charging or emitting them twice. Existing near-name entity/key suggestions may still be visible in their own signal.

**Module surfaces and estimated change.**

| Home | Proposed interface or change | Size |
|---|---|---|
| `src/gnd/evolve/candidates.py` | Extend `discover_candidates(model, *, max_items=DEFAULT_MAX_ITEMS, max_pairs=DEFAULT_MAX_PAIRS, nominations=())` with validated groups. Index each declared ID once. Reuse charged evidence emission and ordering. | 40–70 lines |
| `src/gnd/evolve/candidates.py` or its existing input helper | `read_nominations(path, *, model_sha256)` returns immutable member groups. Use the bounded reader, existing canonical digest and strict structured input policy. Both entry points supply the digest of the same model bytes they actually loaded. | 35–65 lines |
| `src/gnd/commands/discover.py`, `src/gnd/discover/service.py` | Register the option, load the bound model and nominations, and emit the existing report and exit bands. Avoid a hash/load race if the model is replaced. | 15–35 lines |
| `src/gnd/evolve/consolidation.py` | Add optional keyword `nominations_path=None` to `step` and the CLI. At normal discovery, validate against the already-read model bytes. Finish a previously persisted pending decision using its recorded payload. | 20–40 lines |

**Normative order.** Bound file bytes using the project input policy (10 MiB default). Validate envelope, digest syntax and equality to authored model bytes, member structure and root ownership, in that order. Charge each group/member visit and evidence construction. Count distinct nominated pairs against the existing pair budget, with bound checks before allocating combinations. Pin deduplication of a pair shared with other groups or signals at the same accounting boundary. Test exact cap and one less. A valid but incomplete scan returns 19 and the driver offers no group. Malformed nomination data returns 3. The public finder follows its established missing-file and I/O conventions. The decision driver's existing data/I/O refusals return 3. Recovery of a committed or pending decision retains its existing precedence so the original sidecar cannot prevent recovery after publication.

A mutation changes the model digest. Require a new nomination file for discovery on those new model bytes. A completed decision retry uses its recorded identity. A leave retains the same model digest and suppresses the reviewed group/evidence pair. Binding the envelope to a model digest never grants authority for a mutation.

## 7. Decisions for the owner

| ID | Proposed ruling | Cost of the alternative |
|---|---|---|
| CC1-D1 | Supply exact host-nominated root-entity groups. | Automatic semantic suggestions would need an evidence signal and separate precision and resource gates. |
| CC1-D2 | Reject the full file on a stale digest or ineligible member, exit 3. | Silently skipping a group would make an incomplete review appear complete. |
| CC1-D3 | Use the existing score ordering with priority 90 and the usual minimum threshold. | A separate queue requires new ordering, resume semantics and user guidance. |
| CC1-D4 | Bound aggregate input with the existing byte/item/pair limits, charging work before allocating pairs. | A tighter fixed per-group limit may reduce cost but would refuse otherwise eligible groups. Measure T9 before ratifying a numerical group ceiling. |

## 8. Tests and expected outcomes

| Test | Fixture and observation |
|---|---|
| T1 | `tests/test_consolidation_candidates.py`: with no nominations or an empty valid list, compare the original report, exit 0 and counters against the corresponding legacy invocation. Empty-list envelope admission overhead must not change reported model-discovery work. |
| T2 | Same file: Work/Publication/Paper with three different key names. Compare nominated groups, sorted member IDs and evidence across model declaration order and member order (rebind each model digest). Require exactly one nominated group and exit 0. |
| T3 | Missing/oversize file, malformed JSON, NaN, non-array members, repeated member/group, wrong digest, mixed entity/value, included and unknown IDs. Require the documented exit and no model or journal mutation. Test stale digest with unknown member to pin refusal order. |
| T4 | Unrelated entities share key type and use the same unary reading. A valid nomination for a different group must leave these ungrouped by the new signal. Change document tag lengths and legal labels while retaining explicit memberships. |
| T5 | Change a cited source span, regenerate the manifest, and require unchanged group ID with changed evidence digest. Vary group overlap and duplicate canonical groups. |
| T6 | `tests/test_consolidation_loop.py`: compare finder/driver identities, review a leave, retry and restart. Assert the existing terminal reasons and exactly one decision entry. |
| T7 | Accept a valid merge, restart after publication, retry the same decision, then try a fresh decision on new bytes with old nominations. Recovery completes once; fresh admission refuses the stale digest. |
| T8 | An unrelated entity edit in a nominated merge still refuses with exit 3. A conventional single-model workflow without the option completes unchanged. |
| T9 | Dense overlapping nominations, one-less and exact measured item and pair limits, independent exhaustion of each, a cumulative two-decision run and an oversized adversarial list. Assert deterministic charged counters, bounded wall time calibrated against the existing work-limit fixture, exit 19 on partial discovery and no offered group. |
| T10 | Run the packaged example and both help commands. Verify actual default limits, per-scan and cumulative counters, expected exits, and instructions for stale nominations. |

During execution run `uv run pytest -q tests/test_consolidation_candidates.py tests/test_consolidation_loop.py`, the repository guard selection, Ruff and the strict component-index checks. Capture actual results in the future phase record.

## 9. Phase boundaries

CC2 owns multi-model fact grouping. CC3 owns qualifier preservation and population migration. #371 has its own fix branch. A change to legacy near-name thresholds would require independent controls.

## 10. Size

Estimate 110–210 source lines, 150–240 test lines and one short CLI/skill example. Record actual changes with the phase results.

## 11. Approval instrument

Gate on this spec, the linked plan, and explicit decisions CC1-D1 through CC1-D4 after the selected plan review. Implementation, independent phase review and the numbered record follow phase approval.
