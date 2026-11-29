# Source to theory with GND

**Status, 2026-11-29.** Draft for owner review. Plan review has not run because the owner has not selected a panel for this milestone. No plan or phase has been approved. PR #366 at `8fa20db3` is a prototype and supplies development examples. The owner asked to keep it unmerged during planning.

**Goal.** Given a document, produce a GND program that preserves its substantive claims, then independently check GND's own account of what that program says. Success requires evidence for three distinct claims: that the program executes as intended, that an independent reader detects departures from the source, and that the method works on previously unseen conference documents. A negative pilot result is a valid research outcome.

### 0. Binding design rules

The author receives the source and optionally an existing model. It needs no user questionnaire. The host supplies GND's language guide, runs the existing toolchain, and starts a fresh comparison call. Preserve observations, reported results, definitions, requirements, conjectures and deductions with their appropriate status. A proof requires premises independent of its conclusion. Seek coverage before simplifying. Preserve answers and counterexamples when reusing types or factoring rules. Use stable IDs for locating errors and accept equivalent formal representations when scoring meaning.

### 1. Scope, sources and obligations

| Evidence or obligation | Source and authority | Owner and gate |
|---|---|---|
| Formalize text richly, including implications, conjunctions, alternatives and findings. Test the actual verbalization in a different call. | Owner's design request, 2026-11-29. Proposed realization in [the prototype](https://github.com/vasiloglou/gnd-public/pull/366). | ST1 executable examples, ST2 independent review |
| Respect rule semantics, evidence and unattended growth limits. | [ORM representation](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md), sections “Guarded constraints” and “ORM++ — derived fact types”; [unattended contract](../../../../src/gnd/skills/gnd-model-from-text/references/unattended-growth.md), “Ground rules” and “The reply shape”; [unattended milestone close](../../unattended-model-growth/007-close.md). | ST1 validates both new and seeded authoring examples. ST2 reports gaps. |
| Keep autonomous schema search and additive evolution available; use the full rendering for comparison. | [Compact growth plan](../../compact-growth-context/notes/compact-growth-context-plan.md), sections 2 and 9, and [its close](../../compact-growth-context/004-milestone-close.md). That milestone already shipped. | ST1 seeded case, ST2 full-render case |
| Reuse existing model and population tooling. | [Public API](../../../../src/gnd/api.py), functions validate, check, verbalize_model and verbalize. Component entries model.validation, model.verbalization, model.population_sentences, cli.api and install.skill_lifecycle. | ST1 executes, ST2 packages and installs |
| Evaluate source fidelity and usefulness independently of exact fact IDs. | Owner's #295 research question. Historical ten replay rounds were selected and inspected during development. | ST3 paired pilot with frozen claims and held-out questions |
| Approval, verification, packaging and close. | [Project workflow](../../../../.codex/skills/process-phase/references/project.md), sections on plan review, test gates and record. | Each phase owns its diff and record; milestone close reconciles all gates. |

### 2. Product contract

**Author.** Produce a loadable model, source-backed population and a mapping from important passages to the statements that express them or a named gap. For an existing model use the growth contract, preserve accepted rows and search for equivalent facts before proposing additions. Record whether a conclusion was reported, computed or left unresolved. For a computed conclusion, run a positive case and perturb a necessary premise. Keep synthetic probes separate from source-backed populations.

**Compare.** Give a fresh reviewer the original source, the actual model verbalization and the population verbalization, with scope and locators. Withhold the author's conversation, claims checklist, answer key and test probes. Judge supported, contradicted, unsupported and unassessable statements, then independently find substantive omissions in the reverse direction. Cite the text and the rendered item when available. A structurally valid model can contradict the source. An empty or redacted rendering cannot earn a clean bill of health.

**Simplify.** After a faithful representation exists, try reusing an existing relation or factoring a definition through a subtype or a value type when warranted. Compare the answers, derivations, counterexamples and qualifications before and after. Measure new types, facts and rules individually. Small size alone cannot justify changing a finding.

### 3. Dependencies and homes

ST1 creates a small executable, shareable source corpus and separate answer key. ST2 builds on ST1 to graduate or revise the two files under `src/gnd/skills/gnd-authoring/`. ST3 uses the ST2 candidate pinned by digest. Put phase evidence under this milestone. Keep restricted corpus bytes in the authorized corpus workspace; retain only suitable hashes and aggregate results in the public project. The host owns model calls. Existing tools own parsing, checking, rendering and evolution. An experiment-claim census cannot establish source fidelity or whether a particular program derives a conclusion.

### 4. Phases and completion predicates

| Phase | Deliverable | Completion predicate |
|---|---|---|
| ST1 · Define what faithful formalization means | Executable examples and adversarial variants, with separate author inputs, reviewer inputs and grader key. [Draft spec](phase-ST1-spec.md) | Each reference program validates; positive and near-miss results match the frozen answers. At least one source-inconsistent candidate passes GND checking. Gold distinctions and independent-call boundaries are reproducible. |
| ST2 · Graduate the two-call skill | Installed authoring skill, reviewer prompt, one reproducible host walkthrough and its independent review record. | A fresh author produces a runnable candidate from an uncued fixture. A fresh reviewer sees the original source and actual renderings. On controlled variants it locates the seeded contradiction, unsupported strengthening and omission, abstains on unavailable evidence and raises zero contradictions on the faithful control. Record misses and repair on development cases only. |
| ST3 · Test transfer to #295 | Paired, frozen conference pilot and cost report. | Every enrolled document gets a paired outcome or a recorded failure. Report absolute numerators, denominators, reversals, uncertainty, and the adoption decision under section 9. |

### 5. Documentation and compatibility

ST1 owns the fixture reader guide. ST2 owns skill discovery, wheel resources, sibling routing, author/reviewer instructions and the walkthrough. Retain ordinary interactive modeling and public command behavior. A text walkthrough with the two call inputs is sufficient. ST3 owns the experiment report and a runnable scoring recipe. An unattended-compatible feature absent from the current reply format is a recorded limitation unless its own language change is separately scoped.

### 6. Risks and controls

Keep the author, reviewer and grader contexts separate. Pin source, model, population, prompts, renderings and scorer revisions. For inherited vocabulary, mark the changed elements and retain definitions needed to interpret them. Require a source quotation for a contradiction and distinguish insufficient evidence. Record truncation, masked content and renderer refusals. Disallow a proof obtained by seeding its conclusion. For aggregate claims test unit, cohort and bound. For a sampled-paper result preserve scope rather than elevating it to a universal rule.

### 7. Outside this milestone

New GND syntax, a general theorem prover, autonomous scientific discovery, a new graph backend, a mandatory user questionnaire and release publishing are outside this proposal. The pilot can identify missing language constructs or hypotheses for subsequent work.

### 8. Execution and review

Default auto=false. After the owner selects the maintained panel, record the reviewed SHA-256, findings, dispositions and owner plan ruling. Before each numbered phase, obtain approval on its concrete spec, implement on a topic branch, run direct and affected-consumer checks, obtain independent diff review, perform refactoring review and record actual outcomes. Apply the project lint and structure/inventory gate whenever the phase touches product files. Keep the existing gnd-consolidate invocation failure visible by comparison with the pinned base; require explicit disposition if it persists. Close through the project's maintained-panel bar and owner decision. The reviewer judging text in the product is separate from the developer reviewing the diff. Earlier #295 delegation applied to its named milestone. Merge, model-provider spend and publication have their own authority.

### 9. Verification and proposed pilot decision

ST1 runs the model and population commands in the draft spec. ST2 verifies wheel bytes, installer discovery and rendering from a clean install; retain sanitized transcripts from its controlled author/reviewer exercise. The existing prototype passed one synthetic and/or example. Its independent reviewer found two contradictory rows caused by one bad input and a missing withdrawal. Count by independent error as well as by affected row. The prototype's 431 passing packaging and installer checks and one pre-existing failure measure packaging, not extraction quality.

For ST3, propose 12 fresh documents, balanced between early and late model snapshots and covering at least two document types. Keep related papers, talks and transcripts together. Exclude the ten diagnostic rounds, their near duplicates and any examples used for tuning. If no clean split can be verified, stop before scoring. Freeze sources, starting models, overlap audit, supported findings, held-out questions, admissible equivalent answers and unknown-answer cases before either arm runs. Grade the baseline starting model to distinguish inherited answers from new information. Randomize anonymous arm order for grading. Neither arm nor its source reviewer sees the key.

Run current unattended growth and ST2 authoring on the same source/snapshot pairs, same provider, model revision and settings. A single author opportunity per arm and a fresh source review for each gives a proposed cap of 48 model calls across 12 pairs. Each opportunity can use deterministic local GND tools. Under this pilot cap there are no extra model repair turns; record invalid artifacts as failed outcomes, including tokens. Review runs on frozen outputs and cannot revise them. Compare original author outputs to isolate the authoring intervention, and independently score the reviewers' findings against blinded adjudication. Set the per-call token limits and monetary ceiling using development sizes and selected pricing before enrolling documents. No paid run during planning.

Primary measure: document-level fraction of held-out answerable findings faithfully represented, including a verified derivation when the source supplies premises and a deductive conclusion. Report unknown-answer accuracy separately, wrong assertions and false contradiction alarms per document, supported off-key claims, duplicate schema additions, net vocabulary growth, and input/output tokens for all attempted calls. Proposed pilot promotion signal: mean paired coverage gain of at least 10 percentage points, no increase in independently adjudicated contradictory claims across the same documents, and total tokens at most 1.5 times baseline. Report paired uncertainty, sensitivity to any single document and scorer disagreements. Meeting the signal warrants a larger replication; otherwise report the tradeoff or stop. The owner may change thresholds before freezing the pilot.

### 10. Decisions for the owner

1. Select the maintained regular or light panel for plan review. No panel has been selected for these bytes.
2. After review, rule on scope, phase sequence and ST1 spec. Approvals and implementation are pending.
3. Before ST3, rule on the proposed split, decision thresholds, provider, permitted data, token limits and spend. The plan can be reviewed without those credentials or corpus files.

The component index review listed 102 descriptions older than their code. Relevant entry points were checked directly. A separate index review is available if the owner wants it; it is independent of this milestone.
