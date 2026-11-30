# ST2 · Graduate single-document GND authoring

**Status — awaiting owner review.**

## Provenance

The [approved plan](source-to-theory-plan.md) §§0–10 and [owner gate](../001-plan-gate.md) define the product. The [ST1 record](../002-phase-ST1.md) at commit `0f22fea9` supplies the development controls. The package prototype originated at `8fa20db3`. The earlier light panel reviewed the broader plan; the Claude review covered the ST1 diff. This draft awaits its first ruling.

## Obligations

| Source | Obligation | Evidence required below |
|---|---|---|
| Plan §§0–2, 5, 7 (o) | One source, fresh standalone model, population and passage-to-claim ledger. Existing skills own incremental growth and evolution. | T1 installed routing; T2 uncued walkthrough |
| Plan §§2, 4, 6, 9 | Compare full official verbalizations with the source in a fresh context, in both directions. Control attribution, scope, bounds, warnings, missing output and circular proof. | T2–T4 |
| Plan §§2–4, 9 | Freeze the reviewed program before compression. Preserve supported answers, constraints and coverage. Independently compare changed bytes. | T5 paired alternatives |
| Plan §§4, 8–10 | Graduate installed instructions, verify clean discovery, seal independent synthetic controls before tuning, run two fresh trials per variant, preserve reproducible evidence. | T1–T6 |
| ST1 residuals and review | Keep grader keys private, use exact role bindings, check partial coverage and actual renderer redaction. Public controls and the OMoE-LoRA paper are development material. | T2–T5; separate test and live-review evidence |
| Plan §8 and project hook | Independent phase diff review, focused checks, structure/inventory and lint. ST1's inherited exceptions were scoped to ST1. | T6 and phase record |

## Standing rules

- **One normative home and one policy walk.** The installed author guide owns sequencing and the installed reviewer prompt owns verdict meanings. The ORM references, checker, redaction policy, renderers and installer own their existing semantics. T1 checks the installed copies and links.
- **Validation order and totality.** Validate, check the population and inspect the structured findings, then render. A missing input, failed rendering or obscured binding produces a bounded, explicit outcome. Preserve an attributable exit-zero warning. T3 exercises these paths.
- **Settle representation by measurement.** T5 compares the same source, observations, positive and negative witnesses, partial populations and tokenizer on both sides of each rewrite.
- **Branch reachability and code fitted to examples.** T2 uses unfamiliar vocabulary. T4 scores semantic witnesses with exact coordinates when numbers are involved. An omitted claim, an unsupported addition and a wrong cell must be distinguishable. Include a clean answer and a deliberately wrong answer when testing the grading instrument.
- **Input limits.** A host must record an incomplete pass if the model cannot read the whole authorized packet. Each model context sees only its named attachments. Existing GND syntax and public commands remain the compatibility surface.

## Goal

A user with one document and a clean wheel install can obtain a runnable theory, see which source claims it captures or defers, and independently review what GND says it expresses. ST2 succeeds when the installed walkthrough, all sealed reviewer trials, and the paired compression checks meet T1–T6. Live trials measure performance on these synthetic cases.

## Design

**Product files.** Revise `src/gnd/skills/gnd-authoring/SKILL.md` and its `review.md`. Remove the prototype's optional starting model, extension-focused review and pre-review factoring instructions. Point an explicit growth request to `gnd-model-from-text` and an explicit change proposal to `gnd-model-evolve`. Inspect the backlinks in `gnd-model-from-text/SKILL.md`, `gnd-orm-core/SKILL.md` and the AGENTS.md index. Update wording and package/link pins only where the new contract changes them. No new public command, format or dependency is proposed.

**Author and host.** Give a fresh author one complete synthetic document, the installed guide and its named language references. The author returns a loadable model, source-backed population and ledger mapping each substantive passage to model IDs and row coordinates or an explicit gap. Distinguish observations, reported findings and computed conclusions. The host validates, checks, runs separate positive and perturbed probes for derivations, and produces the full official schema text and JSONL population sentences. Keep the original claim and consequent separate when checking a proof.

**Reader.** Supply the installed reviewer prompt, original document, complete official renderings and neutral locators; keep the ledger, test probes, variants, keys and prior conversations out of reach. The reviewer records source and rendered evidence for supported, contradicted, unsupported and unassessable items, then works from the source back to the rendering to find omissions. An omission can have a source locator alone. Unknown or redacted content cannot receive fidelity credit. A checker failure returns to the author; a deontic warning remains visible to the host even at exit zero. Material source discrepancies return for repair, re-rendering and a fresh comparison before compression.

**Seal and score.** Before editing or tuning the installed prompts, an independent fixture author prepares a new synthetic source family, five neutral variant packets and a separate grading key. Use one faithful packet and one each with a contradiction, unsupported strengthening, omission and obscured evidence. Keep the unassessable case renderable; test the renderer-failure path separately offline. Include an uncued source for the walkthrough distinct from the five variants. Record authorship, content rights, source and semantic-key digests, expected root findings, downstream effects and admissible equivalents. The steward keeps these artifacts outside the implementer's and models' accessible workspaces until needed. Rotate packet ordering; assign opaque IDs and record its seed. For each trial use a fresh sandbox and session with access only to that packet. Pin model/version, settings and the final prompt before releasing the packets to reviewers. A grader applies the frozen key to anonymized responses after both trials. Persist per-item verdicts and evidence. Evaluate the grader on a perfect response and on responses that miss an error or accuse the faithful control. A failed acceptance run remains in the record; subsequent tuning uses development cases and a new sealed set for any new acceptance attempt.

**Compress.** Bind the initial independent comparison to source, model, population and rendering hashes. On a copy revisit type hierarchy, roles, units, exact values versus bounds, constraints and rule heads. Map changed IDs and tuples. Compare both schema and row tokens using full GND verbalizations and `o200k_base`. Replay identical source-backed answers, nonempty derivations, premise perturbations, negative and partial-coverage probes. A smaller schema is eligible for adoption only with preserved answers and checker behavior plus a fresh favorable source comparison of the changed bytes. Keep the reviewed original when a rewrite fails or offers no saving. Record separate outcomes for proposed, rejected, retained and adopted candidates.

## Decisions for approval

| ID | Proposed ruling | Consequence |
|---|---|---|
| D1 | Approve this prose spec and the five-variant design. Keep ST1 solely for development. | Ten scored trials; neither repeated trial may compensate for a miss in the other. |
| D2 | Use independent Codex sessions for the synthetic fixture steward, walkthrough author, source readers and grader. Use an owner-selected Claude Code reviewer for one phase diff. | The phase records role separation and identifies the model shared across trials. One phase review covers the diff it reads. |
| D3 | Bound the live exercise at 20 fresh sessions: one steward, one walkthrough author, one initial reader, one repair plus one reader, one compressor, one post-compression reader, ten sealed reviews, one grader, and up to two readers for the safe compression control when the walkthrough cannot supply its before/after comparison. The diff review is a separate single invocation. | Skip unused repair calls. At the cap, record any unmet criterion; restarting acceptance or adding model calls requires a new ruling. Use existing account-backed sessions; any separate metered API spend requires an explicit ceiling before invocation. |

## Tests and exit gates

| ID | Procedure | Pass condition |
|---|---|---|
| T1 · Installed product | Build a wheel from the ST2 candidate with `uv build --wheel`. Install that wheel in a fresh environment outside the source checkout. Compare both skill resources with their source hashes, run `gnd install --project` and `gnd doctor --project` in an empty disposable project, resolve the installed relative references, and exercise the installed verbalizers. Inspect both authoring and sibling discovery routes. | Build, install, doctor and rendering exit 0. The installed instructions select a fresh model for one document and identify the existing growth owner. |
| T2 · Walkthrough | Run the uncued author and reader through the installed guide. Independently compare the source inventory with the ledger, official rows and rule witnesses. Publish a worked example from source passage to formal statement, verbalization, reviewer locator and final disposition. | Model validation and source-population check exit 0; inspect warnings and unchecked results individually. Every keyed passage has an accurate modeled or deferred disposition. Demonstrate a nonempty source-grounded derivation, a necessary-premise near miss, an attributed finding and a scoped measurement. Resolve material discrepancies within D3 or report failure. |
| T3 · Host controls | Rerun `tests/test_source_to_theory_examples.py`. Reconstruct the ST2 reader packet in an empty directory. Audit filenames, prompt contents, rendered rationale, available tools and permissions for leaked labels. Exercise stale baseline receipt, missing rendering, genuine redaction, marker-like literal and exit-zero obligation warning. | Direct pytest exits 0. Block stale receipts and failed renderings. Obscured evidence yields unassessable, the legal literal remains readable, and warnings remain attributable. |
| T4 · Reviewer acceptance | Run both trials of all five sealed variants against the same pinned prompt and model settings. Match verdict category, source locator and rendered evidence by meaning. Count primary errors separately from affected rows. Report all misses, false flags and abstentions. | Each faithful trial raises zero false contradictions. Each adversarial trial identifies its keyed defect with the right category and evidence, or abstains on the keyed unavailable evidence. A missing result, truncation or wrong category fails the trial. All ten trials must pass. |
| T5 · Compression | Exercise the walkthrough compression or documented retention. Separately replay ST1’s safe venue rewrite and unsafe lifted requirement through the installed workflow. For the safe changed candidate obtain a fresh source review; for the unsafe candidate record the concrete failing binding. Use the walkthrough’s changed program for the live review when it demonstrates the safe case. Otherwise use the two reserved D3 readers to compare the safe control before and after its rewrite; retain the walkthrough original if its rewrite fails. | Safe control reduces schema tokens, preserves the measured answers and checker outcomes and receives a favorable fresh comparison. Unsafe control is rejected even if smaller and structurally valid. Store both renderings, token counts, mappings and witness results. |
| T6 · Regression and evidence | Run `uv run pytest -q tests/test_source_to_theory_examples.py tests/test_rule_verbalization.py tests/test_packaged_skills.py tests/test_install.py tests/test_doctor_uninstall.py --tb=short`, `uv run ruff check`, and the full structure/inventory block in [.codex project rules](../../../../.codex/skills/process-phase/references/project.md). Run the packaged invocation guard for any affected route. Use a clean base checkout for inherited failures. | Expect exit 0. Record any actual nonzero exit with base comparison and request an ST2 disposition. Preserve exact digests, commands, package and renderer versions, sealed trial manifests, sanitized packets/responses, adjudications and reconstruction steps. Record any reproduced gnd-consolidate failure separately. |

**Implementability check.** ST1 established the normal and failure paths for the public GND commands and supplied both a smaller safe case and a smaller rejected case. The live acceptance design supplies five independent failure opportunities with explicit denominators. If isolation, wheel resources or an authorized model are unavailable, finish the independent local checks and record the unmet gate. The broad historical suites and certification lanes retain their separate triggers.

## Out of scope

Cross-document growth, runtime or grammar changes, conference-data replay, generalization claims beyond the sealed cases, milestone close, merge and publication.

## Estimated size

Approximately 70–120 changed lines across the two product guides, up to 30 routing or pin lines, and 60–140 focused test or replay lines. Keep walkthrough and trial evidence under the milestone and measure generated evidence separately.

## Approval instrument

Owner ruling on this spec and D1–D3 before implementation. The independent steward creates the sealed materials after authorization and before prompt tuning. ST2 execution and the live reviews have not begun.
