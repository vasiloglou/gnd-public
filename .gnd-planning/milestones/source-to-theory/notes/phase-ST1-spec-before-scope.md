# ST1 · Executable examples for source-to-theory authoring

**Status: awaiting owner review.** Execution depends on the milestone plan gate and approval of this spec.

## Provenance

Derived from the [milestone plan](source-to-theory-plan.md), sections 0–6 and 9, and the source-to-theory prototype at commit `8fa20db3`, based on `80662afc`. The invitation example is a development control whose answer is public. The [light panel](plan-review-r1/OUTCOME.md) reviewed the previous plan at `014efa45` with this spec available as context. This revised spec awaits its first owner ruling. The earlier source comparison evaluated one rendered candidate; it supplies no review opinion on this spec.

## Obligations

| Source | ST1 obligation | Discharge below |
|---|---|---|
| Plan §§0–2, owner request | Represent substantive text without the user's questions, keep reports and derivations distinct, cover implications, conjunctions and alternatives. | Cases A–C; separate source, candidate and key |
| Plan §§2, 4, 6 | Distinguish source contradiction from validation error, unsupported strengthening, omission and missing evidence. | Cases A–D; reviewer input and answer key |
| Compact-growth close and unattended source contract in plan §1 | Seeded reuse under existing evidence rules, including ambiguity and a faithful deferral. | Case C, existing-model interface |
| Plan §§2, 5, 9 | Check that simplification preserves answers, counterexamples and scope. Supply a reusable fixture guide. | Cases A and C; corpus README |
| Plan §§3, 8, 9 | Deterministic reproduction and clean isolation without a provider call. Preserve current public commands and baseline limitations. | Verification and approval instrument |

## Standing rules

| Rule | Application in ST1 |
|---|---|
| Totality belongs to the function | Use existing GND loaders on all model and population inputs. D requires a loud failure or an incomplete review on unavailable input. ST1 adds no public parser. |
| An input cap bounds the document, not the algorithm | Fixed small fixtures, deterministic GND commands, no new traversal or unbounded live call. |
| Validation order | Validate, then check, then render. Capture each exit independently. An intentional checker-negative probe is never supplied to the source reviewer as a faithful candidate. |
| One policy walk over all kinds | Use existing model and population renderers. Do not write a second schema walker or silently select only binary facts. |
| One normative home | The representation and growth references in the plan own syntax and admission. The fixture guide owns replay directions, the private-to-grading key owns expected judgments, the product reviewer prompt owns verdict meanings. |
| Settle representation by measurement | Run the equivalent and simplified forms on the same probes; record witness rows and counterexamples. |
| Branch reachability and code fitted to examples | Give each conjunction arm, alternative, wrong-direction rule and reviewer verdict its own falsifier. Include renamed entities and values. A future driver must read structured artifacts with their normal readers. |

## Goal

A maintainer can reproduce the difference between a document-supported program, a logically inconsistent population, and a source-inconsistent but internally valid program. Faithful controls must validate and check with exit 0. The contradictory-source control must also check with exit 0. A spurious computed row must yield checker exit 1 on the pinned fixture. Reserve semantic verdicts for the later independent source review.

## Design

| Capability | Lookup and decision |
|---|---|
| Load and check typed rules | Searches for “validate model population” and “derived rule verbalization”; reuse model.validation and cli.api. Existing model and population contracts own the grammar. |
| Produce the independent reader's evidence | Searches for “render population sentences” and “derived rule verbalization”; reuse model.verbalization and model.population_sentences through public commands. |
| Install the candidate | “install packaged skills” located install.skill_lifecycle; ST2 owns this work. ST1 uses an identified checkout and records its revision. |
| Source fidelity controls | Existing rule and checker tests exercise model semantics. The prototype is one development control. New paired source/model examples are needed to test the gap between internal consistency and fidelity. |

Use milestone-local `corpus/` with a reader guide, four original synthetic source documents with recorded authorship and redistribution permission, their reference models/populations and deliberately perturbed variants. Keep adjudication keys and descriptions of perturbations in a separate `grading/` directory. The host stages an allowlist of files per recipient in a fresh context. Author gets source, skill and optional seed. Reviewer gets source, actual model rendering and JSONL population rendering. A grader alone gets reference claims, expected answers, expected categories and matching rules. File names presented to a reviewer must be neutral. Do not pass the key indirectly in candidate filenames, source labels, rationale or metadata. Inspect actual renderings for this leak before ST2.

| Case | Program and deliberate alternatives | Expected observation |
|---|---|---|
| A · Defined classification | Use a three-premise vocabulary and two qualifying paths. Exercise both paths, either conjunct alone, and their overlap. Construct an equivalent factored definition and an unsafe variant that drops a necessary conjunct. The grader must distinguish the two on the partial-conjunction probe. | Each qualifying path yields the projected subject once. Partial conjunctions produce no derived row. Materially distinct role bindings remain distinct. Both definitions agree on all probes. A covered population claiming an extra derived row fails checking. |
| B · Conditional requirement | Text limits a requirement to a named group. Include a member with a satisfied obligation, an outsider, and an explicit counterexample to the converse. Produce a faithful candidate, one that reverses the implication, and an overly broad candidate for which the document gives no counterexample. | Checking the faithful rule does not create a missing required fact. Use a proposed deontic guard in unattended mode. The violating member must produce a warning naming that guard and binding, at checker exit 0; the satisfied member and outsider produce no such warning. The key identifies the contradicted converse and the unsupported generalization separately. Use separate control passages/populations if one counterexample would also refute the generalization. |
| C · Scoped experimental result and reuse | Supply a seeded model with a suitable lower-bound fact, a superficially similar exact-count fact and named roles. The source claims a lower bound for one cohort, reports a conclusion and lacks premises for deriving it. Include a second passage whose binding is ambiguous. | Record the bound, units if stated, cohort and attribution. Reuse the eligible seed relation or demonstrate semantic equivalence. A strict bound and an exact value have different consequences; if the source says “over N,” exactly N is contradicted. Omission of a cohort or unsupported claims about other cohorts get separate judgments. The ambiguous binding is deferred. An equivalent compact representation preserves these answers. |
| D · Output limits and omission | One source explicitly negates an event and dates a second event. Submit a check-valid candidate with the opposite event, a consequent derived from it, and the dated event missing. Prepare a second input with essential evidence obscured or rendering unavailable. | The key distinguishes one introduced mistake, two affected statements and a substantive omission. A masked or absent rendering produces an unassessable or incomplete result. A missing positive row alone never proves an explicit negative. |

**Post-comparison ORM fixture.** ST1 stages the sequence offline using a fixed comparison record. Bind that record to the uncompressed model and population; test that a missing, stale or materially adverse comparison blocks compression. In case A, include two submission subtypes that independently declare the same relationship to a venue, with identical role meanings and compatible constraints. On a copy, move that common relationship to the submission supertype, migrate the source-backed rows and keep subtype-specific eligibility rules local. A second rewrite incorrectly lifts an invitation requirement from one subtype to all submissions. Use an instance of the other subtype without an invitation to expose the error. Also examine a pair of scalar roles in C: a shared primitive alone cannot justify merging an exact count and a strict lower bound.

For the safe case, require fewer schema tokens under the pinned rendering and tokenizer, a mapping for every affected row and rule, and the same source-supported answers, derivations and near misses. Re-render both candidates and supply the changed statements and source passages to the ST2 comparison fixture. Reject the unsafe rewrite even if it is smaller and validates. Include an already factored example where retaining the original is the correct outcome. All ST1 fixtures and expected comparison records are local; live independent comparisons belong to ST2.

For case C, freeze a root-owned lower-bound relation. Preview and apply its located sample append on a disposable candidate with the source document supplied to both operations. Independently write the accepted binding under the same fact ID and named roles in a source-backed population file, with document digest and passage span in the host evidence. Check that file against the resulting model and locate that exact row in the JSONL population verbalization presented to the reviewer. An included relation is a separate probe: preserve the include, record the deferred sample append and give no persisted-row credit for the deferral. Keep ambiguous evidence out of the accepted rows.

Use the actual packaged author guide and inspect the full model and population renderings for every required language construct and claim status. Record host-only and unrenderable material as gaps. Give both arms neutral host-generated item or row identifiers and the same source, withholding author mappings. Pin source, prompts, program, population and renderings for reproduction. Case D tests unavailable rendering and a successful but obscured rendering independently; neither can clear the review.

Keep synthetic rule probes separate from source-backed populations. Where GND requires claimed rows to check a covered derived relation, retain that check and independently evaluate or witness the derivation from its premises. Inspect the dependency path for circular use of the conclusion.

## Decisions

| ID | Proposed ruling | Consequence of the alternative |
|---|---|---|
| D1 | Start with these four development cases and independent grading keys. | Starting with the ten explored conference rounds would let earlier fixes determine the acceptance set. |
| D2 | Record both root errors and downstream effects. | Counting rows alone makes one bad premise look like several independent authoring errors. |
| D3 | Gate ST1 on reproducible examples, reserve blind model-call performance for ST2. | Combining them makes fixture correctness depend on a stochastic review. |
| D4 | Use the deontic warning oracle in B and the located root-owned append plus external population in C. | An exit-only test misses the breach; a schema-only check misses a dropped reused row. |

All four rulings are open.

## Tests

In the proposed `tests/test_source_to_theory_examples.py`, parameterize by corpus case and representation. For A–D run `gnd validate MODEL` and `gnd check MODEL POPULATION`, with the source-document flags required by the unattended reference for unattended artifacts. Expect validation exit 0 on all authored reference models, checker exit 0 on faithful controls, and exit 1 on A's spurious row. For B assert exit 0 plus the specific structured warning and its absent counterpart in both controls. Use executable probes with attributable findings. For C, exercise the seeded model with the existing validation and additive preview gates, then inspect the admitted role bindings and deferred ambiguous claim. For A/C verify equivalent forms preserve their complete expected result sets and near misses. For D obtain model and population renderings from real commands; both exit 0 on the internally valid contradiction. A render failure must be observable in the handoff rather than an empty success. Choose the exact redaction fixture and expected diagnostic from the existing renderer during execution and record both. Assert that staged author and reviewer inputs contain no grader-only artifacts.

Run `uv run pytest -q tests/test_source_to_theory_examples.py tests/test_rule_verbalization.py tests/test_growth_view.py --tb=short`, `uv run ruff check` and the project hook's full structure/inventory guard block when product or test files change. Record observed exits and verbatim summaries. Inspect the diff and the falsifiers independently. No paid call or held-out conference material is needed.

## Out of scope for ST1

Changes to the runtime, packaging the prototype as an accepted feature, executing the blind reviewer, the paid replay, and tuning prompts against the answer key.

## Size

Estimate four short source documents, 180–350 lines of fixture data, 40–80 lines of guide/key and 60–110 lines of focused tests. Compare the recorded size at the phase gate.

## Approval instrument

The owner gates on this draft spec after the plan review. Proposed future corpus entry point is `corpus/README.md`; do not expose `grading/` to either model call. No fixture contents or phase approval are implied by this draft.
